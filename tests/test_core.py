import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from deprecation_debt.core import (classify_edges, declaration_state,
                                  frame_pairs, parse_abandoned,
                                  representative_version, residual_share,
                                  valid_package_name, ParseError)


def test_valid_name():
    assert valid_package_name("symfony/mailer")
    assert valid_package_name("Vendor/Package-Name_1.2")
    assert not valid_package_name("https://github.com/a/b")
    assert not valid_package_name("single")
    assert not valid_package_name("a/b/c")
    assert not valid_package_name(None)
    assert not valid_package_name("")


def test_parse_abandoned():
    assert parse_abandoned(False) == ("not_abandoned", None)
    assert parse_abandoned(None) == ("not_abandoned", None)
    assert parse_abandoned(True) == ("abandoned_no_replacement", None)
    assert parse_abandoned("Symfony/Mailer") == (
        "abandoned_with_replacement", "symfony/mailer")
    assert parse_abandoned("https://example.com/x")[0] == \
        "abandoned_nonpackage_replacement"
    assert parse_abandoned("use the native function")[0] == \
        "abandoned_nonpackage_replacement"
    try:
        parse_abandoned(42)
        assert False, "non-bool/string abandoned must raise"
    except ParseError:
        pass


def test_frame_pairs_funnel():
    pkgs = {
        "a/old": {"abandoned": "b/new"},
        "b/new": {"abandoned": False},
        "c/self": {"abandoned": "c/self"},
        "d/miss": {"abandoned": "e/gone"},
        "f/chain": {"abandoned": "g/also"},
        "g/also": {"abandoned": True},
        "h/true": {"abandoned": True},
        "i/url": {"abandoned": "https://example.com"},
        "j/live": {"abandoned": False},
        "k/bad": "not-a-dict",
    }
    pairs, funnel = frame_pairs(pkgs)
    assert pairs == {"a/old": "b/new"}
    assert funnel["self_replacement"] == 1
    assert funnel["replacement_missing"] == 1
    assert funnel["replacement_abandoned"] == 1
    assert funnel["abandoned_no_replacement"] == 2
    assert funnel["abandoned_nonpackage_replacement"] == 1
    assert funnel["not_abandoned"] == 2
    assert funnel["unparseable_entry"] == 1
    assert funnel["frame_pairs"] == 1


def test_classify_edges():
    meta = {d: {"abandoned": False} for d in
            ("x/only-old", "y/both", "z/only-new", "old/down", "new/down")}
    meta["w/dead"] = {"abandoned": True}
    e = classify_edges("old/pkg", "new/pkg",
                       ["x/only-old", "y/both", "w/dead", "old/down",
                        "old/pkg", "q/unknown"],
                       ["y/both", "z/only-new", "new/down"], meta)
    assert e["old_only"] == ["x/only-old"]
    assert e["co_declared"] == ["y/both"]
    assert e["new_only"] == ["z/only-new"]
    assert e["abandoned_downstream"] == [("w/dead", "old_only")]
    assert sorted(e["same_vendor"]) == [("new/down", "new_only"),
                                         ("old/down", "old_only")]
    assert e["self_edge"] == [("old/pkg", "old_only")]
    assert e["unknown_meta"] == [("q/unknown", "old_only")]


def test_residual_share():
    assert residual_share({"old_only": 1, "co_declared": 1,
                           "new_only": 2}) == 0.25
    assert residual_share({"old_only": 0, "co_declared": 0,
                           "new_only": 0}) is None


def test_representative_version():
    vs = {"v1.2.0": {"time": "2020-01-01"}, "1.10.0": {},
          "2.0.0-beta1": {}, "dev-master": {}}
    assert representative_version(vs)[0] == "1.10.0"
    assert representative_version(vs)[2] == "stable"
    assert representative_version({"dev-main": {}})[2] == "default_branch"
    dev = {"dev-feature": {"time": "2024-01-01"},
           "1.x-dev": {"time": "2023-01-01"}}
    assert representative_version(dev)[0] == "dev-feature"
    assert representative_version(None) is None
    assert representative_version({}) is None
    assert representative_version("nope") is None


def test_declaration_state_fields():
    v = {"require": {"old/pkg": "^1.0", "php": ">=8.1"},
         "require-dev": {"new/pkg": "^2.0"},
         "replace": {"old/pkg": "self.version"},
         "suggest": {"new/pkg": "use this"},
         "conflict": {"new/pkg": "<1.0"}}
    s = declaration_state(v, "old/pkg", "new/pkg")
    assert s["require"]["old"] and not s["require"]["new"]
    assert s["require-dev"]["new"]
    assert s["replace"]["old_constraint"] == "self.version"
    assert s["suggest"]["new"] and s["conflict"]["new"]
    assert declaration_state(None, "a/b", "c/d")["require"]["old"] is False
    assert declaration_state({"require": "junk"}, "a/b", "c/d")[
        "require"]["old"] is False


def test_classify_edges_orthogonal_tags():
    # same-vendor AND abandoned: appears in both lists, one excluded row
    meta = {"old/dead": {"abandoned": True}, "y/dead": {"abandoned": 1},
            "old/live": {"abandoned": 0}, "z/unk": {},
            "w/bad": {"abandoned": "yes"}}
    e = classify_edges("Old/Pkg", "NEW/pkg",
                       ["old/dead", "y/dead", "old/live", "z/unk", "w/bad"],
                       [], meta)
    assert ("old/dead", "old_only") in e["same_vendor"]
    assert ("old/dead", "old_only") in e["abandoned_downstream"]
    assert ("y/dead", "old_only") in e["abandoned_downstream"]
    assert ("old/live", "old_only") in e["same_vendor"]
    assert ("old/live", "old_only") not in e["abandoned_downstream"]
    assert ("z/unk", "old_only") in e["unknown_meta"]
    assert ("w/bad", "old_only") in e["unknown_meta"]
    rows = {d: tags for d, cls, tags in e["excluded"]}
    assert set(rows["old/dead"]) == {"same_vendor", "abandoned_downstream"}
    assert rows["old/live"] == ("same_vendor",)
    assert e["old_only"] == []


def test_frame_pairs_case_and_empty_abandoned():
    pkgs = {"A/Old": {"abandoned": "B/New"}, "b/new": {"abandoned": False},
            "c/empty": {"abandoned": ""}, "d/space": {"abandoned": "  "},
            "e/chain": {"abandoned": "f/empty"}, "f/empty": {"abandoned": ""}}
    pairs, funnel = frame_pairs(pkgs)
    assert pairs == {"a/old": "b/new"}
    assert funnel["unparseable_entry"] == 3  # c/empty, d/space, f/empty
    assert funnel["replacement_abandoned"] == 1
    try:
        parse_abandoned("")
        assert False, "empty abandoned must raise"
    except ParseError:
        pass
