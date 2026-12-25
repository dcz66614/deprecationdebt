# P082 DeprecationDebt — Unit test report (2026-12-24, R2)

19 tests passed, 0 failed (`python3 scripts/run_tests.py`, plain-assert
runner; tests are also pytest-collectable). Full test sources ship in
the release zip under `tests/`; this report lists every test and its
key assertions so the coverage is auditable without the sources.

## tests/test_core.py (9)
- test_valid_name: valid vendor/package; URL, single-segment,
  multi-slash, None, empty rejected; case-insensitive.
- test_parse_abandoned: false/None -> not abandoned; true -> no
  replacement; package string normalised lower-case; URL/free text ->
  non-package replacement; non-bool/string (42) raises ParseError.
- test_frame_pairs_funnel: self/missing/abandoned replacement,
  abandoned-no-replacement, non-package string, not-abandoned, and
  non-dict entry each counted in the funnel; only the clean pair enters.
- test_classify_edges: old-only/co-declared/new-only split;
  abandoned-downstream, same-vendor (both sides), self-edge, and
  unknown-meta exclusions.
- test_classify_edges_orthogonal_tags (R2): a same-vendor abandoned
  downstream appears in BOTH exclusion lists with one `excluded` row
  carrying both tags (so +same-vendor cannot re-admit it); int 0/1
  abandoned flags accepted; missing/unusable flag -> unknown_meta;
  old/new arguments lower-cased before matching.
- test_frame_pairs_case_and_empty_abandoned (R2): replacement lookup
  is case-insensitive on both keys and replacement strings; empty /
  whitespace `abandoned` raises ParseError and is counted unparseable;
  a replacement whose own `abandoned` is empty is excluded as
  replacement_abandoned.
- test_residual_share: k/n value; zero denominator -> None.
- test_representative_version: highest stable tag (v-prefix, numeric
  ordering, pre-release excluded), default-branch fallback, dev-by-time
  fallback, None/empty/non-dict -> None.
- test_declaration_state_fields: require/require-dev/replace
  (self.version)/suggest/conflict read per field; junk fields -> empty.

## tests/test_cli_fetch.py (10)
- test_dependents_pagination_and_429: follows `next` verbatim across
  pages; HTTP 429 raises FetchError (hard stop).
- test_fetch_defends_non_dict: None/list/string payloads, missing or
  non-dict `package`, and bad JSON all raise FetchError.
- test_cli_pair_exit_codes: exit 1 with residual, 2 on not-abandoned
  package and on invalid name.
- test_cli_pair_no_residual: exit 0 when old_only == 0.
- test_cli_downstream_exit_codes: exit 1 unmigrated, 0 co-declared.
- test_cli_fetch_error_exit_2: fetch error -> exit 2 in both modes.
- test_fetch_user_agent_has_no_placeholder_email (R2): User-Agent is a
  plain project identifier, no `@`, no placeholder domain.
- test_cli_pair_rejects_self_and_abandoned_replacement (R2): pair mode
  exit 2 when the replacement is the package itself, and when the
  replacement (fetched via info_fn) is itself abandoned.
- test_cli_pair_unknown_abandoned_meta_excluded (R2): dependents entry
  with no `abandoned` field, and conflicting 0/1 values for the same
  downstream, are excluded as unknown_meta — never treated as live;
  only the known-live downstream counts as old_only.
- test_cli_downstream_platform_and_bad_replacements (R2):
  direct_requirements excludes php/ext-*/lib-* platform entries and
  self-requirements (3 of 7 require keys counted); self-replacement
  and itself-abandoned replacement are skipped with reasons reported,
  not counted as unmigrated findings.

## Beyond unit tests
`scripts/verify_all.py` (fail-closed) reclassifies the full snapshot
offline and checks headline/pair-edge counts, dual-basis excluded
counts, orthogonal sensitivity recomputation, subgroup/bin partition
closure against the headline, audit integrity and upper bounds, and
every 2-decimal percentage in paper/RESULTS against summary.json.
