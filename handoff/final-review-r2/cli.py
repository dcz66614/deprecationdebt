"""deprecation-debt CLI.

Pair mode (default): given an abandoned-with-replacement package, fetch
direct runtime dependents of it and of its replacement and print the
residual old-edge share (same classify_edges as the paper;
self-replacement and itself-abandoned replacements are exit 2).
Exit 1 iff old_only > 0, 0 iff old_only == 0, 2 on fetch/parse/usage
error (including HTTP 429; never a silent fallback).

Downstream mode (--downstream): inspect a downstream package's
representative-version direct requirements; report abandoned-with-
replacement requirements not co-declared with their replacement.
Exit 1 iff any such requirement, 0 iff none, 2 on error.
"""
import argparse
import json
import sys

from .core import (classify_edges, declarations, normalize_name,
                   parse_abandoned, representative_version, residual_share,
                   valid_package_name, ParseError)
from .fetch import FetchError, dependents, new_session, package_info



def _meta_from_dependents(entries):
    """{downstream: {"abandoned": bool|None}} from dependents entries.

    The live dependents endpoint carries ``abandoned`` as int 0/1
    (verified 2026-12-24 on two packages, first page each) and the
    census snapshot stores bool. A missing/unusable value, or
    conflicting values for the same downstream, becomes None (unknown)
    and classify_edges excludes it as unknown_meta -- it is never
    silently treated as not abandoned.
    """
    meta = {}
    for e in entries:
        name = e["name"].lower()
        v = e.get("abandoned") if isinstance(e, dict) else None
        flag = v if isinstance(v, bool) else (
            bool(v) if isinstance(v, int) and v in (0, 1) else None)
        if name in meta and meta[name]["abandoned"] is not flag:
            meta[name] = {"abandoned": None}
        else:
            meta[name] = {"abandoned": flag}
    return meta


def _pair_report(name, session, info_fn, dep_fn):
    pkg = info_fn(name, session)
    state, repl = parse_abandoned(pkg.get("abandoned"))
    if state != "abandoned_with_replacement":
        raise FetchError(f"{name} is {state}; pair mode needs an "
                         f"abandoned package naming a replacement")
    if repl == name:
        raise FetchError(f"{name} names itself as its replacement; "
                         f"self-replacement pairs are outside the frame")
    repl_pkg = info_fn(repl, session)
    repl_state, _ = parse_abandoned(repl_pkg.get("abandoned"))
    if repl_state != "not_abandoned":
        raise FetchError(f"replacement {repl} is {repl_state}; pair mode "
                         f"needs a replacement that is not itself abandoned")
    old_deps = dep_fn(name, "require", session)
    new_deps = dep_fn(repl, "require", session)
    meta = _meta_from_dependents(old_deps + new_deps)
    edges = classify_edges(name, repl,
                           [e["name"] for e in old_deps],
                           [e["name"] for e in new_deps], meta)
    counts = {c: len(edges[c]) for c in
              ("old_only", "co_declared", "new_only")}
    excluded = {c: len(edges[c]) for c in
                ("abandoned_downstream", "same_vendor", "self_edge",
                 "unknown_meta")}
    return {"mode": "pair", "old": name, "new": repl, "counts": counts,
            "excluded": excluded,
            "excluded_note": "exclusion tags are independent and overlap "
                             "(a same-vendor abandoned downstream counts "
                             "in both); do not sum them",
            "residual_old_edge_share": residual_share(counts),
            "old_only_downstream": edges["old_only"][:50]}


def _downstream_report(name, session, info_fn, dep_fn):
    pkg = info_fn(name, session)
    rep = representative_version(pkg.get("versions"))
    if rep is None:
        raise FetchError(f"{name} has no usable version metadata")
    vname, version, kind = rep
    decl = declarations(version)
    # Direct requirements = valid package names only: platform entries
    # (php, ext-*, lib-*, composer-*-api, ...) have no vendor/package
    # form and never count; a self-requirement does not count either.
    direct = [d for d in sorted(decl["require"])
              if valid_package_name(d) and d != name]
    findings, skipped = [], []
    for dep in direct:
        info = info_fn(dep, session)
        state, repl = parse_abandoned(info.get("abandoned"))
        if state != "abandoned_with_replacement":
            continue
        if repl == dep or repl == name:
            skipped.append({"dependency": dep, "replacement": repl,
                            "reason": "self_replacement"})
            continue
        repl_info = info_fn(repl, session)
        repl_state, _ = parse_abandoned(repl_info.get("abandoned"))
        if repl_state != "not_abandoned":
            skipped.append({"dependency": dep, "replacement": repl,
                            "reason": f"replacement_{repl_state}"})
            continue
        findings.append({
            "dependency": dep, "replacement": repl,
            "constraint": decl["require"][dep],
            "replacement_co_declared": repl in decl["require"],
            "replacement_in_require_dev": repl in decl["require-dev"],
            "replacement_in_suggest": repl in decl["suggest"]})
    unmigrated = [f for f in findings if not f["replacement_co_declared"]]
    return {"mode": "downstream", "package": name, "version": vname,
            "version_kind": kind, "direct_requirements": len(direct),
            "abandoned_with_replacement": findings,
            "skipped_abandoned_requirements": skipped,
            "unmigrated_count": len(unmigrated)}


def main(argv=None, info_fn=package_info, dep_fn=dependents,
         session_factory=new_session):
    ap = argparse.ArgumentParser(
        prog="deprecation-debt",
        description="Residual direct-dependency edges on abandoned "
                    "Packagist packages that name a replacement. "
                    "Exit 1 iff residual/unmigrated found; 2 on error.")
    ap.add_argument("spec", help="vendor/package")
    ap.add_argument("--downstream", action="store_true",
                    help="check this package's own direct requirements")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        name = normalize_name(args.spec)
    except ParseError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    session = session_factory()
    try:
        if args.downstream:
            out = _downstream_report(name, session, info_fn, dep_fn)
            bad = out["unmigrated_count"] > 0
        else:
            out = _pair_report(name, session, info_fn, dep_fn)
            bad = out["counts"]["old_only"] > 0
    except (FetchError, ParseError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(out, indent=1))
    elif out["mode"] == "pair":
        c, share = out["counts"], out["residual_old_edge_share"]
        share_s = "n/a (no eligible edges)" if share is None else f"{share:.1%}"
        print(f"{out['old']} -> {out['new']}: old_only={c['old_only']} "
              f"co_declared={c['co_declared']} new_only={c['new_only']} "
              f"residual_old_edge_share={share_s} "
              f"excluded={out['excluded']}")
        print("Note: residual share of direct runtime declaration edges, "
              "not a migration rate of former users.")
    else:
        print(f"{out['package']}@{out['version']} ({out['version_kind']}): "
              f"{out['unmigrated_count']} unmigrated abandoned "
              f"requirement(s) of {out['direct_requirements']} direct")
        for f in out["abandoned_with_replacement"]:
            mark = "co-declared" if f["replacement_co_declared"] else "UNMIGRATED"
            print(f"  {f['dependency']} {f['constraint']} -> "
                  f"{f['replacement']} [{mark}]")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
