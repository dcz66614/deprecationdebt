#!/usr/bin/env python3
"""Fail-closed verification: offline reclassification from snapshot,
summary closure, text/figure-caption counts vs summary.json, audit
integrity, tests. Any failure exits 1."""
import hashlib, json, re, subprocess, sys
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from deprecation_debt.core import classify_edges, frame_pairs

fails = []
def check(name, ok, extra=""):
    print(("PASS" if ok else "FAIL"), name, extra)
    if not ok:
        fails.append(name)

summary = json.loads((ROOT / "results/summary.json").read_text())
frame = json.loads((ROOT / "data/frame.json").read_text())
pairs = frame["pairs"]
snap = (ROOT / "data/dependents_snapshot.jsonl").read_bytes()
check("snapshot_sha256",
      hashlib.sha256(snap).hexdigest() == summary["snapshot_sha256"])
deps = {}
for line in snap.decode().splitlines():
    if line.strip():
        r = json.loads(line); deps[r["name"]] = r["dependents"]
check("census_complete", set(pairs) | set(pairs.values()) <= set(deps),
      f"targets={len(set(pairs) | set(pairs.values()))} fetched={len(deps)}")
check("funnel_frame_pairs", frame["funnel"]["frame_pairs"] == len(pairs)
      == summary["funnel"]["frame_pairs"])
headline = Counter(); excluded = Counter()
edge_sets = {"old_only": set(), "co_declared": set(), "new_only": set()}
sens_sets = {k: {"old_only": set(), "co_declared": set(), "new_only": set()}
             for k in ("include_abandoned_downstream",
                       "include_same_vendor", "include_both")}
sens_tags = {"include_abandoned_downstream": {"abandoned_downstream"},
             "include_same_vendor": {"same_vendor"},
             "include_both": {"abandoned_downstream", "same_vendor"}}
excluded_keys = {}
for old, new in pairs.items():
    meta = {e["name"]: {"abandoned": e["abandoned"]}
            for e in deps[old] + deps[new]}
    e = classify_edges(old, new, [x["name"] for x in deps[old]],
                       [x["name"] for x in deps[new]], meta)
    headline.update({c: len(e[c]) for c in
                     ("old_only", "co_declared", "new_only")})
    for d in e["old_only"]:
        edge_sets["old_only"].add((d, old))
    for d in e["co_declared"]:
        edge_sets["co_declared"].add((d, old, new))
    for d in e["new_only"]:
        edge_sets["new_only"].add((d, new))
    excluded.update({c: len(e[c]) for c in
                     ("abandoned_downstream", "same_vendor", "self_edge",
                      "unknown_meta")})
    def key(cls, d):
        return ((d, old, new) if cls == "co_declared"
                else (d, old) if cls == "old_only" else (d, new))
    for cls in edge_sets:
        for d in e[cls]:
            for name in sens_sets:
                sens_sets[name][cls].add(key(cls, d))
    for down, cls, tags in e["excluded"]:
        excluded_keys.setdefault(key(cls, down), (cls, set()))[1].update(tags)
        for name, allowed in sens_tags.items():
            if set(tags) <= allowed:
                sens_sets[name][cls].add(key(cls, down))
h = summary["headline"]
dedup = {c: len(edge_sets[c]) for c in edge_sets}
check("offline_reclassification_counts",
      dedup == h["counts"] and dict(headline) == summary["pair_edge_share"]["counts"]
      and {k: excluded.get(k, 0) for k in summary["excluded_pair_edge"]}
          == summary["excluded_pair_edge"],
      f"{dedup} vs {h['counts']}")
headline_keys = set().union(*edge_sets.values())
excl_unique = Counter()
for kkey, (cls, tags) in excluded_keys.items():
    if kkey not in headline_keys:
        for tag in tags:
            excl_unique[tag] += 1
check("excluded_unique_edge_counts",
      {k: excl_unique.get(k, 0) for k in summary["excluded_unique_edge"]}
      == summary["excluded_unique_edge"], str(dict(excl_unique)))
for name, blk in summary["sensitivities"].items():
    got = {c: len(sens_sets[name][c]) for c in sens_sets[name]}
    check(f"sensitivity_{name}_orthogonal_recompute", got == blk["counts"],
          f"{got} vs {blk['counts']}")
for dim, cats in summary["subgroups_unique_edge"].items():
    tot = Counter()
    for blk in cats.values():
        tot.update(blk["counts"])
    check(f"subgroup_partition_{dim}", dict(tot) == h["counts"], str(dict(tot)))
tot = Counter()
for blk in summary["union_size_bins_unique_edge"].values():
    tot.update(blk["counts"])
check("bin_partition_unique_edge", dict(tot) == h["counts"], str(dict(tot)))
denom = sum(dedup.values())
check("headline_pct_direct_kn",
      h["denominator"] == denom
      and abs(h["residual_pct"] - round(100 * dedup["old_only"] / denom, 2)) < 1e-9)
check("composition_closure",
      abs(sum(h["composition_pct"].values()) - 100.0) <= 0.05,
      str(sum(h["composition_pct"].values())))
for name, blk in summary["sensitivities"].items():
    check(f"sensitivity_{name}_closure",
          blk["denominator"] == sum(blk["counts"].values())
          and blk["old_only_k"] == blk["counts"]["old_only"])
# audit integrity
audit = json.loads((ROOT / "data/manual_audit.json").read_text())
cases = audit["cases"]
check("audit_unique", len({(c["old"], c["downstream"]) for c in cases})
      == len(cases), str(len(cases)))
check("audit_notes_present",
      all(c.get("manual_note") and len(c["manual_note"]) >= 40 for c in cases))
check("audit_summary_matches",
      summary["audit"]["n"] == len(cases)
      and summary["audit"]["agree"] == sum(c["agree"] for c in cases))
# text counts vs summary (paper + results summary + figure captions in tex)
def fmt(n):
    return f"{n:,}"
needles = [
    f"{h['residual_pct']:.2f}\\%", fmt(h["old_only_k"]), fmt(h["denominator"]),
    fmt(h["counts"]["co_declared"]), fmt(h["counts"]["new_only"]),
    fmt(summary["funnel"]["frame_pairs"]),
    fmt(summary["pair_level"]["pairs_with_old_only"]),
    fmt(summary["pair_level"]["pairs_with_union_edge"]),
    f"{summary['pair_edge_share']['residual_pct']:.2f}\\%",
    fmt(summary["pair_edge_share"]["denominator"]),
]
for rel in ("paper/paper.tex", "RESULTS_SUMMARY.md"):
    text = (ROOT / rel).read_text()
    for nd in needles:
        plain = nd.replace("\\%", "%")
        check(f"text_count_{rel}_{plain}",
              nd in text or plain in text)
    # every percentage with 2dp in text must exist in summary percentages
    summary_pcts = set()
    def collect(o):
        if isinstance(o, dict):
            for v in o.values():
                collect(v)
        elif isinstance(o, list):
            for v in o:
                collect(v)
        elif isinstance(o, float):
            summary_pcts.add(f"{o:.2f}")
    collect(summary)
    for m in re.findall(r"(\d+\.\d\d)\\?%", text):
        check(f"text_pct_in_summary_{rel}_{m}", m in summary_pcts)
# hygiene: no internal names / placeholder contacts / unescaped >100 bin
for rel in ("paper/paper.tex", "RESULTS_SUMMARY.md", "SPEC_FREEZE.md"):
    text = (ROOT / rel).read_text()
    check(f"no_internal_name_{rel}", "Dot" not in text and "dot_claim" not in text)
check("no_placeholder_email",
      "example.invalid" not in (ROOT / "src/deprecation_debt/fetch.py").read_text())
check("paper_gt100_math",
      "$>100$" in (ROOT / "paper/paper.tex").read_text())
check("audit_upper_bounds_in_summary",
      summary["audit"]["disagreement_upper95_pct"] == 4.87
      and summary["audit"]["by_class_disagreement_upper95_pct"]["old_only"] == 7.22
      and summary["audit"]["by_class_disagreement_upper95_pct"]["co_declared"] == 25.89)
# tests
r = subprocess.run([sys.executable, str(ROOT / "scripts/run_tests.py")],
                   capture_output=True, text=True)
check("unit_tests", r.returncode == 0,
      r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-200:])
print("ALL PASS" if not fails else f"FAILURES: {fails}")
raise SystemExit(1 if fails else 0)
