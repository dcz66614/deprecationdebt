# P082 DeprecationDebt — Unit test report (2026-12-24)

13 tests passed, 0 failed (`python3 scripts/run_tests.py`, plain-assert
runner; tests are also pytest-collectable).

Coverage:
- core: package-name validation (URL/single-segment/multi-slash/None),
  abandoned parsing (false/true/package-name/URL/free-text/non-bool),
  frame funnel (self/missing/abandoned replacement, non-dict entry),
  edge classification (old-only/co-declared/new-only, abandoned downstream,
  same-vendor, self, unknown meta), residual share incl. zero denominator,
  representative version (stable ordering v-prefix, pre-release excluded,
  default branch, dev-by-time, None/empty), declaration fields
  (require/require-dev/replace self.version/suggest/conflict, junk fields).
- fetch: dependents pagination following next verbatim, HTTP 429 hard
  stop, non-dict/None/list payloads and bad JSON defended as FetchError.
- CLI: pair mode exit 1 with residual / 0 without / 2 on not-abandoned,
  invalid name, and fetch error; downstream mode exit 1 unmigrated /
  0 co-declared / 2 on fetch error.
