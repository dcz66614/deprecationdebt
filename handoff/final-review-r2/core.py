"""DeprecationDebt classification core. Shared by CLI, analysis, verification.

Definitions (SPEC_FREEZE.md incl. addenda 1-2): a frame pair is (old, new)
where old's Packagist ``abandoned`` field is a valid package name ``new``,
new exists, new is not itself abandoned, and new != old. For each pair,
direct runtime dependents (``requires=require``) of old and new form
(pair, downstream) pair-edges classified old_only / co_declared / new_only.
The headline residual_old_edge_share deduplicates those to unique edges --
old_only (downstream, old), co_declared (downstream, old, new), new_only
(downstream, new) -- so a replacement shared by many abandoned packages is
counted once per downstream, not once per pair; the pair-edge share is a
labelled sensitivity only. Headline-eligible edges are those whose
downstream is not itself abandoned, is not same-vendor with old or new,
is not old/new itself, and has known abandoned metadata. Exclusion reasons
are independent tags (an edge can be both same-vendor and abandoned);
sensitivities relax exactly one tag at a time. This is a residual share of
direct declaration edges, not a migration rate of former users.
"""
import re

_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_.-]*/[a-z0-9][a-z0-9_.-]*$")
_VERSION_RE = re.compile(r"^v?(\d+)(?:\.(\d+))?(?:\.(\d+))?(?:\.(\d+))?$")

EDGE_CLASSES = ("old_only", "co_declared", "new_only")
DECL_FIELDS = ("require", "require-dev", "replace", "provide",
               "suggest", "conflict")


class ParseError(ValueError):
    pass


def valid_package_name(value):
    """True iff value is a syntactically valid vendor/package name."""
    return isinstance(value, str) and bool(_NAME_RE.match(value.strip().lower()))


def normalize_name(value):
    if not valid_package_name(value):
        raise ParseError(f"invalid package name: {value!r}")
    return value.strip().lower()


def vendor_of(name):
    return name.split("/", 1)[0] if isinstance(name, str) and "/" in name else None


def parse_abandoned(value):
    """Return (state, replacement).

    state: not_abandoned | abandoned_no_replacement |
    abandoned_with_replacement | abandoned_nonpackage_replacement.
    replacement is the normalised package name or None.
    """
    if value is None or value is False:
        return "not_abandoned", None
    if value is True:
        return "abandoned_no_replacement", None
    if isinstance(value, str):
        v = value.strip()
        if not v:
            raise ParseError("abandoned: empty string is not a valid state")
        if valid_package_name(v):
            return "abandoned_with_replacement", v.lower()
        return "abandoned_nonpackage_replacement", None
    raise ParseError(f"abandoned: expected bool/string, got {type(value).__name__}")



_BAD_ENTRY = object()


def frame_pairs(packages):
    """Build frame pairs + funnel counts from list.json packages dict.

    packages: {name: {"abandoned": ..., "type": ...}}. Keys are matched
    case-insensitively (Packagist names are lower-cased; a replacement
    naming "Vendor/Pkg" must find key "vendor/pkg" and vice versa).
    Duplicate keys after lower-casing and non-dict entries are counted as
    unparseable, never silently treated as not abandoned. A replacement
    whose own ``abandoned`` value is truthy or unparseable (including the
    empty string) is excluded as replacement_abandoned, conservatively.
    """
    if not isinstance(packages, dict):
        raise ParseError("packages is not an object")
    funnel = {"total_packages": len(packages), "not_abandoned": 0,
              "abandoned_no_replacement": 0,
              "abandoned_nonpackage_replacement": 0,
              "replacement_missing": 0, "replacement_abandoned": 0,
              "self_replacement": 0, "unparseable_entry": 0,
              "frame_pairs": 0}
    by_lower = {}
    for name, entry in packages.items():
        if not valid_package_name(name):
            funnel["unparseable_entry"] += 1
            continue
        key = name.strip().lower()
        if key in by_lower:
            funnel["unparseable_entry"] += 1
            continue
        by_lower[key] = entry
    pairs = {}
    for old, entry in by_lower.items():
        if not isinstance(entry, dict):
            funnel["unparseable_entry"] += 1
            continue
        try:
            state, repl = parse_abandoned(entry.get("abandoned"))
        except ParseError:
            funnel["unparseable_entry"] += 1
            continue
        if state != "abandoned_with_replacement":
            funnel[state] += 1
            continue
        if repl == old:
            funnel["self_replacement"] += 1
        elif repl not in by_lower:
            funnel["replacement_missing"] += 1
        else:
            repl_entry = by_lower[repl]
            try:
                repl_state, _ = parse_abandoned(
                    repl_entry.get("abandoned")
                    if isinstance(repl_entry, dict) else _BAD_ENTRY)
            except ParseError:
                repl_state = "unparseable"
            if repl_state != "not_abandoned":
                funnel["replacement_abandoned"] += 1
            else:
                pairs[old] = repl
    funnel["frame_pairs"] = len(pairs)
    return pairs, funnel



def _abandoned_flag(meta_entry):
    """True/False if meta carries a usable abandoned flag, else None.

    Accepts bool and int 0/1 (the live dependents endpoint returns int
    0/1, verified 2026-12-24; the census snapshot stores bool). Anything
    else -- missing key, None, other types -- is unknown, never False.
    """
    if not isinstance(meta_entry, dict) or "abandoned" not in meta_entry:
        return None
    v = meta_entry["abandoned"]
    if isinstance(v, bool):
        return v
    if isinstance(v, int) and v in (0, 1):
        return bool(v)
    return None


def classify_edges(old, new, old_dependents, new_dependents, meta):
    """Classify (pair, downstream) edges with independent exclusion tags.

    old/new and meta keys are lower-cased before matching.
    old_dependents/new_dependents: iterables of downstream names.
    meta: {downstream: {"abandoned": bool|int}}; a downstream missing
    from meta, or whose abandoned flag is unusable, is tagged
    unknown_meta -- never silently treated as not abandoned.

    Returns headline-eligible per-class downstream lists
    (old_only/co_declared/new_only) plus orthogonal exclusion lists
    abandoned_downstream / same_vendor / self_edge / unknown_meta, each
    entry (downstream, edge_class). The exclusion lists overlap by
    design: a same-vendor abandoned downstream appears in both
    same_vendor and abandoned_downstream. ``excluded`` lists each
    non-headline edge once as (downstream, edge_class, tags) with tags a
    tuple drawn from the four exclusion reasons; self edges carry only
    the self_edge tag. Sensitivities relax tags from ``excluded``:
    +same-vendor keeps edges tagged only same_vendor (abandoned stays
    excluded), +abandoned keeps only abandoned_downstream, +both keeps
    tags subset of {same_vendor, abandoned_downstream}; self_edge and
    unknown_meta stay excluded in every sensitivity.
    """
    old = old.strip().lower() if isinstance(old, str) else old
    new = new.strip().lower() if isinstance(new, str) else new
    meta_l = {}
    if isinstance(meta, dict):
        for k, v in meta.items():
            if isinstance(k, str):
                meta_l[k.strip().lower()] = v
    old_set = {d.strip().lower() for d in old_dependents
               if valid_package_name(d)}
    new_set = {d.strip().lower() for d in new_dependents
               if valid_package_name(d)}
    result = {c: [] for c in EDGE_CLASSES}
    result.update({"abandoned_downstream": [], "same_vendor": [],
                   "self_edge": [], "unknown_meta": [], "excluded": []})
    for down in sorted(old_set | new_set):
        cls = ("co_declared" if down in old_set and down in new_set
               else "old_only" if down in old_set else "new_only")
        if down in (old, new):
            tags = ("self_edge",)
        else:
            tags = []
            if vendor_of(down) in (vendor_of(old), vendor_of(new)):
                tags.append("same_vendor")
            flag = _abandoned_flag(meta_l.get(down))
            if flag is None:
                tags.append("unknown_meta")
            elif flag:
                tags.append("abandoned_downstream")
            tags = tuple(tags)
        if not tags:
            result[cls].append(down)
        else:
            result["excluded"].append((down, cls, tags))
            for tag in tags:
                result[tag].append((down, cls))
    return result


def residual_share(counts):
    """old_only / union from a counts dict; None if denominator is 0."""
    denom = sum(counts.get(c, 0) for c in EDGE_CLASSES)
    if denom == 0:
        return None
    return counts.get("old_only", 0) / denom


def _version_key(vname):
    m = _VERSION_RE.match(vname.strip())
    if not m:
        return None
    return tuple(int(g) if g is not None else 0 for g in m.groups())


def representative_version(versions):
    """Pick (version_name, version_dict, kind) from package versions dict.

    Highest stable tagged version (plain numeric, optional v prefix);
    else dev-master/dev-main; else most recent dev version by time.
    kind: stable | default_branch | dev. Returns None if no usable version.
    Pre-release tags (alpha/beta/RC/dev suffixes) are not stable.
    """
    if not isinstance(versions, dict) or not versions:
        return None
    stable = []
    for vname, v in versions.items():
        if not isinstance(v, dict) or not isinstance(vname, str):
            continue
        key = _version_key(vname)
        if key is not None:
            stable.append((key, vname, v))
    if stable:
        stable.sort(key=lambda t: (t[0], t[1]))
        _, vname, v = stable[-1]
        return vname, v, "stable"
    for cand in ("dev-master", "dev-main"):
        v = versions.get(cand)
        if isinstance(v, dict):
            return cand, v, "default_branch"
    devs = [(str(v.get("time") or ""), vname, v)
            for vname, v in versions.items()
            if isinstance(v, dict) and isinstance(vname, str)]
    if devs:
        devs.sort(key=lambda t: (t[0], t[1]))
        _, vname, v = devs[-1]
        return vname, v, "dev"
    return None


def declarations(version):
    """{field: {package_lower: constraint}} for DECL_FIELDS of a version.

    Non-dict version/fields yield empty dicts (caller decides error vs
    empty); non-string keys are dropped, constraints stringified.
    """
    out = {f: {} for f in DECL_FIELDS}
    if not isinstance(version, dict):
        return out
    for field in DECL_FIELDS:
        raw = version.get(field)
        if isinstance(raw, dict):
            for k, v in raw.items():
                if isinstance(k, str):
                    out[field][k.strip().lower()] = (
                        v if isinstance(v, str) else str(v))
    return out


def declaration_state(version, old, new):
    """Where old/new are declared in a downstream version, per field."""
    decl = declarations(version)
    return {f: {"old": old in decl[f], "new": new in decl[f],
                "old_constraint": decl[f].get(old),
                "new_constraint": decl[f].get(new)}
            for f in DECL_FIELDS}
