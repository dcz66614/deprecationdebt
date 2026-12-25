# P082 DeprecationDebt

Census of Packagist abandoned-with-replacement packages: what share of
direct runtime declaration edges still points only at the abandoned
package rather than its named replacement? See RESULTS_SUMMARY.md and
paper/paper.pdf. Headline is a residual old-edge share, not a migration
rate of former users.

## CLI
    pip install .
    deprecation-debt swiftmailer/swiftmailer
    deprecation-debt --downstream <vendor/package>
Exit 1 iff residual/unmigrated found, 0 iff none, 2 on fetch/parse/usage
error (HTTP 429 is a hard stop; no silent fallback).

## Reproduce offline
    python3 scripts/analyze.py        # snapshot -> results/summary.json
    python3 scripts/build_figures.py
    python3 scripts/build_docs.py     # summary.json -> RESULTS_SUMMARY.md, paper.tex
    python3 scripts/verify_all.py     # fail-closed checks + tests
    python3 scripts/run_tests.py
Census fetch (network, <=10 concurrent, 429 hard stop):
    python3 scripts/fetch_census.py
Definitions frozen in SPEC_FREEZE.md before the census (addenda 1-2
disclosed post-census/post-review: unique-edge headline with the frozen
pair-edge share as a labelled sensitivity, independent exclusion tags,
mixed subgroup attribution). Reproduce also runs
scripts/build_audit_summary.py for the slim 60-case audit summary.
