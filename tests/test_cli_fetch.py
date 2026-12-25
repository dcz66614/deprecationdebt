import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from deprecation_debt import cli
from deprecation_debt.fetch import FetchError, dependents, package_info


class FakeResp:
    def __init__(self, status=200, payload=None):
        self.status_code = status
        self._payload = payload
    def json(self):
        if isinstance(self._payload, Exception):
            raise self._payload
        return self._payload


class FakeSession:
    def __init__(self, routes):
        self.routes = routes
        self.seen = []
    def get(self, url, headers=None, timeout=None):
        self.seen.append(url)
        return self.routes[url]


def test_dependents_pagination_and_429():
    base = "https://packagist.org/packages/a/b/dependents.json?order_by=none&requires=require"
    nxt = "https://packagist.org/packages/a/b/dependents.json?after=9&order_by=none&requires=require"
    s = FakeSession({base: FakeResp(200, {"packages": [{"name": "x/one"}],
                                          "next": nxt}),
                     nxt: FakeResp(200, {"packages": [{"name": "y/two"}]})})
    assert [e["name"] for e in dependents("a/b", session=s)] == ["x/one", "y/two"]
    s429 = FakeSession({base: FakeResp(429, {})})
    try:
        dependents("a/b", session=s429)
        assert False, "429 must hard-stop"
    except FetchError as e:
        assert "429" in str(e)


def test_fetch_defends_non_dict():
    url = "https://packagist.org/packages/a/b.json"
    for payload in (None, [], "junk", {"package": None}, {"package": []}):
        s = FakeSession({url: FakeResp(200, payload)})
        try:
            package_info("a/b", session=s)
            assert False, f"payload {payload!r} must raise"
        except FetchError:
            pass
    s = FakeSession({url: FakeResp(200, ValueError("bad json"))})
    try:
        package_info("a/b", session=s)
        assert False
    except FetchError:
        pass


def _info(name, session):
    data = {
        "old/pkg": {"abandoned": "new/pkg"},
        "new/pkg": {"abandoned": False},
        "live/pkg": {"abandoned": False},
        "down/app": {"versions": {"v1.0.0": {
            "require": {"old/pkg": "^1.0", "live/pkg": "^2.0"}}}},
        "down/clean": {"versions": {"v1.0.0": {
            "require": {"old/pkg": "^1.0", "new/pkg": "^2.0"}}}},
    }
    if name not in data:
        raise FetchError(f"HTTP 404 for {name}")
    return data[name]


def _deps(name, requires, session):
    data = {"old/pkg": [{"name": "x/only-old", "abandoned": 0},
                        {"name": "y/both", "abandoned": 0}],
            "new/pkg": [{"name": "y/both", "abandoned": 0},
                        {"name": "z/only-new", "abandoned": 0}]}
    return data[name]


def test_cli_pair_exit_codes():
    assert cli.main(["old/pkg"], info_fn=_info, dep_fn=_deps,
                    session_factory=lambda: None) == 1
    assert cli.main(["live/pkg"], info_fn=_info, dep_fn=_deps,
                    session_factory=lambda: None) == 2
    assert cli.main(["not-a-name"], info_fn=_info, dep_fn=_deps,
                    session_factory=lambda: None) == 2


def test_cli_pair_no_residual():
    def deps(name, requires, session):
        return [{"name": "z/only-new", "abandoned": 0}] if name == "new/pkg" else []
    assert cli.main(["old/pkg"], info_fn=_info, dep_fn=deps,
                    session_factory=lambda: None) == 0


def test_cli_downstream_exit_codes():
    assert cli.main(["--downstream", "down/app"], info_fn=_info,
                    dep_fn=_deps, session_factory=lambda: None) == 1
    assert cli.main(["--downstream", "down/clean"], info_fn=_info,
                    dep_fn=_deps, session_factory=lambda: None) == 0


def test_cli_fetch_error_exit_2():
    def boom(name, session):
        raise FetchError("HTTP 429 rate limited; hard stop")
    assert cli.main(["old/pkg"], info_fn=boom, dep_fn=_deps,
                    session_factory=lambda: None) == 2
    assert cli.main(["--downstream", "down/app"], info_fn=boom,
                    dep_fn=_deps, session_factory=lambda: None) == 2


def test_fetch_user_agent_has_no_placeholder_email():
    from deprecation_debt.fetch import UA
    assert "@" not in UA["User-Agent"]
    assert "example" not in UA["User-Agent"]


def test_cli_pair_rejects_self_and_abandoned_replacement():
    def info_self(name, session):
        return {"abandoned": "self/pkg"}
    assert cli.main(["self/pkg"], info_fn=info_self, dep_fn=_deps,
                    session_factory=lambda: None) == 2
    def info_dead(name, session):
        return {"old/pkg": {"abandoned": "new/pkg"},
                "new/pkg": {"abandoned": True}}[name]
    assert cli.main(["old/pkg"], info_fn=info_dead, dep_fn=_deps,
                    session_factory=lambda: None) == 2


def test_cli_pair_unknown_abandoned_meta_excluded():
    def deps(name, requires, session):
        if name == "old/pkg":
            return [{"name": "x/no-field"},               # missing -> unknown
                    {"name": "y/conflict", "abandoned": 0},
                    {"name": "z/live", "abandoned": 0}]
        return [{"name": "y/conflict", "abandoned": 1}]   # conflict -> unknown
    out = cli._pair_report("old/pkg", None, _info, deps)
    assert out["counts"]["old_only"] == 1                 # only z/live
    assert out["excluded"]["unknown_meta"] == 2


def test_cli_downstream_platform_and_bad_replacements():
    def info(name, session):
        data = {
            "down/app": {"versions": {"v1.0.0": {"require": {
                "php": ">=8.1", "ext-json": "*", "lib-curl": "*",
                "old/pkg": "^1.0", "selfy/pkg": "^1.0",
                "deadend/pkg": "^1.0", "down/app": "^1.0"}}}},
            "old/pkg": {"abandoned": "new/pkg"},
            "new/pkg": {"abandoned": False},
            "selfy/pkg": {"abandoned": "selfy/pkg"},
            "deadend/pkg": {"abandoned": "gone/pkg"},
            "gone/pkg": {"abandoned": True},
        }
        if name not in data:
            raise FetchError(f"HTTP 404 for {name}")
        return data[name]
    out = cli._downstream_report("down/app", None, info, _deps)
    assert out["direct_requirements"] == 3   # old/selfy/deadend only
    assert [f["dependency"] for f in out["abandoned_with_replacement"]] == ["old/pkg"]
    reasons = {s["dependency"]: s["reason"]
               for s in out["skipped_abandoned_requirements"]}
    assert reasons == {"selfy/pkg": "self_replacement",
                       "deadend/pkg": "replacement_abandoned_no_replacement"}
    assert out["unmigrated_count"] == 1
