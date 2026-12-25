"""deprecation-debt CLI.

Pair mode (default): given an abandoned-with-replacement package, fetch
direct runtime dependents of it and of its replacement and print the
residual old-edge share (same classify_edges as the paper).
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


def _pair_report(name, session, info_fn, dep_fn):
    pkg = info_fn(name, session)
    state, repl = parse_abandoned(pkg.get("abandoned"))
    if state != "abandoned_with_replacement":
        raise FetchError(f"{name} is {state}; pair mode needs an "
                         f"abandoned package naming a replacement")
    old_deps = dep_fn(name, "require", session)
    new_deps = dep_fn(repl, "require", session)
    meta = {}
    for e in old_deps + new_deps:
        meta[e["name"].lower()] = {"abandoned": bool(e.get("abandoned"))}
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
            "residual_old_edge_share": residual_share(counts),
            "old_only_downstream": edges["old_only"][:50]}


def _downstream_report(name, session, info_fn, dep_fn):
    pkg = info_fn(name, session)
    rep = representative_version(pkg.get("versions"))
    if rep is None:
        raise FetchError(f"{name} has no usable version metadata")
    vname, version, kind = rep
    decl = declarations(version)
    findings = []
    for dep in sorted(decl["require"]):
        if not valid_package_name(dep) or dep == name:
            continue
        info = info_fn(dep, session)
        state, repl = parse_abandoned(info.get("abandoned"))
        if state == "abandoned_with_replacement":
            findings.append({
                "dependency": dep, "replacement": repl,
                "constraint": decl["require"][dep],
                "replacement_co_declared": repl in decl["require"],
                "replacement_in_require_dev": repl in decl["require-dev"],
                "replacement_in_suggest": repl in decl["suggest"]})
    unmigrated = [f for f in findings if not f["replacement_co_declared"]]
    return {"mode": "downstream", "package": name, "version": vname,
            "version_kind": kind, "direct_requirements": len(decl["require"]),
            "abandoned_with_replacement": findings,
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
