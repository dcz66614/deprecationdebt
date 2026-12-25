# P082 DeprecationDebt — Final review R1 brief

You are the independent final reviewer. Think independently; do not
accommodate the authors. If this is packaging — a trivial ratio dressed as
a finding, an inflated/deflated denominator, or a CLI that does not match
the paper — please FAIL it. Verify claims by live web browsing where
needed: every number, date, or API-semantics claim you check must cite a
live URL and the date you read it; anything you cannot verify online,
list as unverified rather than assuming.

## What was built
Census of Packagist abandoned-with-replacement pairs (9,261 pairs;
17,160 dependents lists fetched 2026-12-24, <=10 concurrent, no HTTP 429).
Headline residual old-edge share 4.29% (18,784/438,003 unique direct
runtime declaration edges, deduplicated by (downstream, package),
SPEC addendum 1; frozen pair-edge share 0.92% retained as sensitivity).
Composition old-only 18,784 / co-declared 306 / new-only 418,913.
Co-declaration among old edges 1.60% (306/19,090). Pairs with old-only
edge 944/3,309 union pairs (28.53%); project-level 13,619/215,399 (6.32%).
Manual audit 60 edges (40/10/10), 60/60 agreement, single annotator.
13 unit tests passed; verify_all ALL PASS; paper 5 pages, 0 overfull.

## Claims to attack
1. Denominator honesty: new-only edges include new adopters; is the
   residual share nevertheless a meaningful, non-packaged quantity, and
   is it ever mislabelled as a migration rate?
2. Addendum legitimacy: headline changed post-census from pair-edge to
   unique-edge counting. Is that a disclosed correction or
   result-shopping? Check SPEC_FREEZE.md addendum against summary.json.
3. Frame funnel: 484,492 listed -> 9,261 pairs. Are exclusions
   (non-package replacement strings, missing/abandoned/self replacements,
   abandoned/same-vendor downstream) justified and counted?
4. Dependents-index semantics: Packagist does not document which
   downstream version it indexes. Does the 60-case audit bound this?
5. Novelty: check NOVELTY_REVIEW.md against live sources, including the
   corrected arXiv:2504.04266 citation (BlockingPy, not npm deprecation)
   and Cogo et al. / Miller et al. / Mujahid et al. / Decan et al.
6. CLI/paper same-source classification and exit-code contract
   (1 residual, 0 none, 2 error incl. 429 hard stop).
7. Dot pilot irreproducibility claim (5,502 / 18,796 / 18.80%).

## Unverified list (authors' disclosure)
- Dependents-index version semantics (undocumented; audit-bounded only).
- Whether named replacements are semantically good successors.
- Require-dev/transitive exposure (excluded by design, not measured).
- No same-calibre Packagist study found by search; absence not proven.
- Frame drift during the ~31-minute census fetch.

## Attachments (10)
paper.pdf, paper.tex, RESULTS_SUMMARY.md, summary.json, SPEC_FREEZE.md,
NOVELTY_REVIEW.md, UNIT_TEST_REPORT.md, core.py, cli.py, fetch.py.

## Verdict format
End with exactly one literal line:
FINAL_VERDICT: PASS
or FINAL_VERDICT: REVISE
or FINAL_VERDICT: FAIL
preceded by findings graded P0/P1/P2 with evidence.

请使用谷歌云盘以及任何需要的插件，如果有了的话就算了。
