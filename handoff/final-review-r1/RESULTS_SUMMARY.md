# P082 DeprecationDebt — Results summary (2026-12-24 census)

Headline: residual old-edge share **4.29%**
(18,784/438,003 unique direct runtime declaration
edges, deduplicated by (downstream, package); SPEC addendum 1). The frozen
pair-edge share (shared replacements counted per pair) is
0.92%
(18,784/2,041,871).
Census of 9,261 abandoned-with-replacement pairs;
no sampling error. This is a residual share of direct declaration edges,
**not** a migration rate of former users (new-only edges include adopters
who may never have used the abandoned package).

## Composition (headline denominator)
- old_only (residual): 18,784 (4.29%)
- co_declared (requires both): 306 (0.07%)
- new_only: 418,913 (95.64%)
- Co-declaration rate among old edges: 1.60%
  (306/19,090)

## Frame funnel
484,492 packages listed; 433,961 not
abandoned; 37,694 abandoned with no replacement;
902 abandoned with a non-package
replacement string (URL/free text); 530 replacement
missing from Packagist; 1,589 replacement itself
abandoned; 555 self-replacement; frame
9,261 pairs, 7,899 unique replacements,
17,160 dependents lists fetched.

## Excluded from headline (counted separately)
- abandoned downstream: 230,186 edges
- same-vendor downstream: 24,057 edges
- self edges: 489; unknown meta:
  0

## Sensitivities (residual share)
- include abandoned downstream: 4.82%
  (23,798/493,507)
- include same-vendor: 4.72%
  (21,422/453,777)
- include both: 5.19%
  (26,436/508,959)

## Pair and project level
- Mean per-pair residual share 12.74%,
  median 0.00% over
  3,309 union pairs;
  223 pairs are 100% residual,
  2,365 are 0%.
- Pairs with at least one eligible union edge: 3,309
  of 9,261; pairs with at least one old_only edge:
  944 (28.53%
  of union pairs). Median old_only per pair 0,
  max 1,004.
- Unique downstream projects: 13,619 with an
  old_only edge of 215,399 in the union
  (6.32%).

## Subgroups (residual share, pair-edge counting)
- Same-vendor pair (old/new same vendor): 6.49%
  (3,205/49,361);
  cross-vendor pair: 0.78%
  (15,579/1,992,510)
- Old package type library: 0.83%
  (14,798/1,789,246);
  other types: 1.58%
  (3,986/252,625)

## Audit
Random 60 edges ({'co_declared': 10, 'new_only': 10, 'old_only': 40}), representative-version
declarations read manually (single annotator): agreement 60/60.
Details in data/manual_audit.json.

## Dot pilot comparison
Dot claimed 5,502 deprecated-with-replacement, 18,796 edges, 3,534
unmigrated = 18.80%. Not reproduced: the frame under documented Packagist
semantics is 9,261 pairs, and old-only/(old edges) is
degenerate (pilot co-declared 0/64). Dot's denominator/filter was not
disclosed; see paper Section 5.

Snapshot SHA-256: 1a11b08a6fc0bf20d6ee1715621b591c3e72a279c39b5fe41008bb840f53981d
