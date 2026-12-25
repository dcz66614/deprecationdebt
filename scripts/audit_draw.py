#!/usr/bin/env python3
"""Draw audit sample (seed 8202): 40 old_only + up to 20 co_declared/
new_only edges; fetch downstream metadata + declaration state.
Manual notes are written separately after reading each case."""
import json, random, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from deprecation_debt.core import (classify_edges, declaration_state,
                                   frame_pairs, representative_version)
from deprecation_debt.fetch import FetchError, new_session, package_info
import threading
_local = threading.local()
def info(name):
    if not hasattr(_local, "s"):
        _local.s = new_session()
    return package_info(name, _local.s)

def main():
    pkgs = json.loads((ROOT / "data/list_abandoned_raw.json").read_text())["packages"]
    pairs, _ = frame_pairs(pkgs)
    deps = {}
    for line in (ROOT / "data/dependents_snapshot.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line); deps[r["name"]] = r["dependents"]
    pools = {"old_only": [], "co_declared": [], "new_only": []}
    for old, new in sorted(pairs.items()):
        meta = {e["name"]: {"abandoned": e["abandoned"]}
                for e in deps[old] + deps[new]}
        e = classify_edges(old, new, [x["name"] for x in deps[old]],
                           [x["name"] for x in deps[new]], meta)
        for cls in pools:
            pools[cls] += [(old, new, d) for d in e[cls]]
    rng = random.Random(8202)
    sample = ([("old_only", x) for x in rng.sample(pools["old_only"], 40)]
              + [("co_declared", x) for x in
                 rng.sample(pools["co_declared"],
                            min(10, len(pools["co_declared"])))]
              + [("new_only", x) for x in rng.sample(pools["new_only"], 10)])
    if len([1 for c, _ in sample if c != "old_only"]) < 20:
        extra = 20 - len([1 for c, _ in sample if c != "old_only"])
        chosen = {x for _, x in sample}
        rest = [x for x in pools["new_only"] if x not in chosen]
        sample += [("new_only", x) for x in rng.sample(rest, extra)]
    def fetch_case(item):
        cls, (old, new, down) = item
        case = {"edge_class": cls, "old": old, "new": new, "downstream": down}
        try:
            pkg = info(down)
        except FetchError as e:
            case["fetch_error"] = str(e); return case
        rep = representative_version(pkg.get("versions"))
        if rep is None:
            case["fetch_error"] = "no usable version"; return case
        vname, version, kind = rep
        case.update({"version": vname, "version_kind": kind,
                     "downstream_abandoned": pkg.get("abandoned"),
                     "declarations": declaration_state(version, old, new)})
        return case
    with ThreadPoolExecutor(max_workers=8) as ex:
        cases = list(ex.map(fetch_case, sample))
    (ROOT / "data/audit_cases.json").write_text(json.dumps(cases, indent=1))
    from collections import Counter
    print(Counter(c["edge_class"] for c in cases),
          "fetch_errors", sum("fetch_error" in c for c in cases))
    for i, c in enumerate(cases):
        d = c.get("declarations", {})
        req = d.get("require", {})
        others = [f for f in ("require-dev", "replace", "provide",
                              "suggest", "conflict")
                  if d.get(f, {}).get("old") or d.get(f, {}).get("new")]
        print(i, c["edge_class"], c["downstream"], "@", c.get("version"),
              c.get("version_kind"), "| old", c["old"], "new", c["new"],
              "| require old", req.get("old"), req.get("old_constraint"),
              "new", req.get("new"), req.get("new_constraint"),
              "| other fields", others,
              "| err", c.get("fetch_error"))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
