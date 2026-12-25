# P082 DeprecationDebt — SPEC_FREEZE (frozen 2026-12-24, before main census)

## Supersession
An earlier P082 backlog entry (2026-11-29, synthetic weighted-graph
optimisation, untouched) is superseded by this real-data measurement
project, per a 2026-12-24 strategy correction. Topic source: an
internal ideation note dated 2026-12-24 (not a public source; its
quantitative claims are treated as unverified pilot claims and are
examined, not relied on, in the paper's comparison section).

## Terminology correction
Packagist/Composer do not call this "deprecated". The field is `abandoned`:
`false`, `true`, or a string naming a recommended alternative (package name
or URL/free text) — Composer schema docs, https://getcomposer.org/doc/04-schema.md#abandoned
(read 2026-12-24). We say "abandoned-with-replacement" throughout; the
project name DeprecationDebt is retained from the ideation note.

## Pilot (before freeze)
- API docs read first: https://packagist.org/apidoc (2026-12-24). Relevant
  semantics: `packages/list.json?fields[]=abandoned` returns per-package
  `abandoned: false|true|string`; `packages/<name>/dependents.json?order_by=none`
  must be paginated by following `next` verbatim; `requires` narrows to
  `require` or `require-dev`, default `all`; max 10 concurrent requests,
  send a User-Agent.
- Full list fetch: 484,492 packages; abandoned=true 37,694; abandoned=string
  12,837, of which 11,935 are syntactically valid package names and 902 are
  URLs/free text.
- Pilot sample: 48 frame pairs (seed 8201), runtime (`requires=require`)
  dependents of old and replacement: old edges 64, new edges 805, co-declared
  0, only 12/48 pairs had any old dependent. Hence old-only/(old edges) is
  degenerate (≈100%: a downstream that still requires the abandoned package
  almost never also requires its replacement), and the ideation pilot's 18.80% cannot be
  that ratio. It is arithmetically consistent only with a union-edge
  denominator or an undisclosed filter. We therefore freeze the union-edge
  definition below and name it honestly: a residual old-edge share, NOT a
  migration rate of former users (new-only edges include adopters who may
  never have used the abandoned package).

## Frame (census, no sampling)
All Packagist packages where, in the list snapshot:
1. `abandoned` is a string that is a syntactically valid package name
   (`vendor/package`, lower-cased), and
2. the replacement exists in the Packagist list, and
3. the replacement is not itself abandoned (false/absent), and
4. replacement != the package itself (self-replacement excluded).
Pilot frame size: 9,261 pairs, 7,899 unique replacements. Excluded funnel
stages (abandoned=true, non-package replacement strings, missing/abandoned/
self replacements) are counted and reported, never silently dropped.

## Edge definition (anti-inflation)
For each frame pair (old, new), fetch direct dependents with
`requires=require` (runtime only) for both old and new, following `next`.
An edge is a unique (pair, downstream) pair. Classes:
- `old_only`: downstream requires old, not new. (Residual / unmigrated.)
- `co_declared`: downstream requires both. (Resolved-in-progress; excluded
  from numerator, kept in denominator, reported separately.)
- `new_only`: downstream requires new, not old.
Excluded from headline denominator, counted separately:
- downstream is itself abandoned (any truthy `abandoned` in list snapshot);
- downstream vendor equals old vendor or new vendor (same-organisation
  internal edges);
- downstream equals old or new (self edges);
- require-dev-only, suggest, replace, provide, conflict declarations
  (not fetched in census; examined in audit/sensitivity only);
- transitive dependents (never counted; dependents endpoint is direct).
Downloads/favers are never used as a migration denominator.

## Headline
residual_old_edge_share = old_only / (old_only + co_declared + new_only),
computed directly as k/n from census counts. This is a census of the frozen
frame at fetch time: no sampling error, no CI. Uncertainty is frame drift
(packages abandoned/un-abandoned during fetch), dependents-index semantics
(which downstream version Packagist indexes — audited, see below), and
field semantics (abandoned string quality). Secondary quantities:
co-declaration rate co/(old_only+co); share of pairs with >=1 old_only edge
among pairs with >=1 union edge; unique-downstream (project-level) residual
share deduplicated across pairs; sensitivities including abandoned
downstream and including same-vendor edges (recomputed from stored edges).

## Audit
Random sample (seed fixed in analyze) of old_only and of co_declared/new_only
edges; for each, fetch downstream package metadata, select representative
version (highest stable tagged version; if none, dev-master/dev-main; else
most recent dev version by time), and manually read its require /
require-dev / replace / provide / suggest / conflict declarations against
old and new. Single annotator, independent manual_note per case, agreement
reported; script output is never relabelled as manual judgement.

## CLI contract
`deprecation-debt <vendor/package>`: if abandoned-with-replacement, fetch
both dependents lists and print the pair's residual share with the same
classify() as the paper; exit 1 iff old_only > 0, 0 iff old_only == 0,
2 on fetch/parse/usage error (including HTTP 429 — hard stop, no retry
bypass, no silent fallback). `--downstream <vendor/package>`: inspect the
downstream's representative-version direct requirements, report those that
are abandoned-with-replacement and not co-declared with their replacement;
exit 1 iff any, 0 iff none, 2 on error. Non-dict/None API payloads are
defended and become exit 2, never a crash or a silent empty result.

## Fetch discipline
<=10 concurrent requests (docs allow 10), descriptive User-Agent, follow
`next` verbatim, HTTP 429 = immediate hard stop and report. Snapshot edges
stored with SHA-256; analysis is offline from snapshot.

## Addendum 1 (2026-12-24, post-census, disclosed)
The frozen pair-edge headline counted a downstream->replacement edge once
per abandoned package naming that replacement. Census showed this
multiplies shared mega-replacements (2,022,781 pair-level new-only edges
vs 418,913 unique (downstream, replacement) edges) and deflates the
residual share to 0.92%. The headline is therefore redefined as the
deduplicated unique-edge residual share: unique (downstream, old)
old-only edges / (old-only + co-declared pair edges + unique
(downstream, new) new-only edges), same exclusions. The frozen pair-edge
share is retained as a labelled sensitivity. No other definition changed.

## Addendum 2 (2026-12-24, post-R1-review, disclosed)
R1 review found the reporting mixed the two counting bases and that the
sensitivity exclusions were not orthogonal. Headline definition, frame,
and data snapshot are unchanged; reporting and sensitivity computation
are corrected as follows.

1. Dual counting, always labelled. Headline, sensitivities, subgroups,
   and pair-size bins are unique-edge counts: old-only
   (downstream, old), co-declared (downstream, old, new), new-only
   (downstream, new). The frozen pair-edge share (0.92%,
   18,784/2,041,871; shared replacements counted once per pair) is
   reported alongside as a labelled sensitivity baseline wherever the
   headline is introduced, and pair-edge subgroup/bin tables are
   retained in summary.json under explicit ``*_pair_edge`` keys.
2. Independent exclusion tags. An edge can carry same-vendor and
   abandoned-downstream tags simultaneously (previously an elif chain
   filed same-vendor abandoned edges only under same-vendor, so
   +same-vendor silently re-admitted abandoned downstream and
   +abandoned silently kept same-vendor abandoned edges out).
   Sensitivities now relax exactly the named tag(s): +same-vendor
   keeps abandoned excluded, +abandoned keeps same-vendor excluded,
   +both relaxes both; self edges and unknown-metadata edges stay
   excluded in all sensitivities. Excluded counts are reported in
   both bases (pair-edge and unique-edge; unique = keys with no
   headline-eligible occurrence, counted once per tag carried, tags
   overlap and must not be summed).
3. Subgroup/bin attribution of unique edges. Old-only and co-declared
   edges have exactly one generating pair and take its category
   (pair same/cross-vendor; old package type; pair union-size bin).
   A new-only edge (downstream, new) can be generated by several
   pairs sharing the replacement; it takes a category only if all
   generating pairs agree, otherwise it is reported in a separate
   "mixed" category and never forced into one subgroup. Each
   dimension therefore partitions the headline denominator exactly
   (asserted in analyze.py). Pair-size bins are defined by the
   generating pair's eligible pair-edge union count.
4. Audit uncertainty. Zero disagreements in n audited edges bounds
   the disagreement rate only to a one-sided 95% Clopper-Pearson
   upper limit of 1 - 0.05^(1/n): 4.87% for n=60, 7.22% for the
   n=40 old-only stratum, 25.89% for each n=10 stratum. The audit
   bounds, and does not eliminate, dependents-index semantics risk,
   especially in the small strata.
