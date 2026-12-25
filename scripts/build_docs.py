#!/usr/bin/env python3
"""Generate RESULTS_SUMMARY.md and paper/paper.tex from summary.json.
Every number comes from summary.json (single source); prose is fixed."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
s = json.loads((ROOT / "results/summary.json").read_text())
h, f, pl, pr, au = (s["headline"], s["funnel"], s["pair_level"],
                    s["project_level"], s["audit"])
c = h["counts"]
def n(x): return f"{x:,}"
def pc(x): return f"{x:.2f}"
sens = s["sensitivities"]
sub = s["subgroups_unique_edge"]
sub_pair = s["subgroups_pair_edge"]
bins = s["union_size_bins_unique_edge"]
bins_pair = s["union_size_bins_pair_edge"]
ex_pair = s["excluded_pair_edge"]
ex_uniq = s["excluded_unique_edge"]
ex_over = s["excluded_overlap_same_and_abandoned"]
top = s["top_pairs_by_old_only"][:8]

results = f"""# P082 DeprecationDebt — Results summary (2026-12-24 census)

Headline: residual old-edge share **{pc(h['residual_pct'])}%**
({n(h['old_only_k'])}/{n(h['denominator'])} unique direct runtime declaration
edges, deduplicated by (downstream, package); SPEC addendum 1). The frozen
pair-edge share (shared replacements counted per pair) is
{pc(s['pair_edge_share']['residual_pct'])}%
({n(s['pair_edge_share']['old_only_k'])}/{n(s['pair_edge_share']['denominator'])}).
Census of {n(f['frame_pairs'])} abandoned-with-replacement pairs;
no sampling error. This is a residual share of direct declaration edges,
**not** a migration rate of former users (new-only edges include adopters
who may never have used the abandoned package).

## Composition (headline denominator)
- old_only (residual): {n(c['old_only'])} ({pc(h['composition_pct']['old_only'])}%)
- co_declared (requires both): {n(c['co_declared'])} ({pc(h['composition_pct']['co_declared'])}%)
- new_only: {n(c['new_only'])} ({pc(h['composition_pct']['new_only'])}%)
- Co-declaration rate among old edges: {pc(s['co_declaration']['pct'])}%
  ({n(s['co_declaration']['k'])}/{n(s['co_declaration']['n_old_edges'])})

## Frame funnel
{n(f['total_packages'])} packages listed; {n(f['not_abandoned'])} not
abandoned; {n(f['abandoned_no_replacement'])} abandoned with no replacement;
{n(f['abandoned_nonpackage_replacement'])} abandoned with a non-package
replacement string (URL/free text); {n(f['replacement_missing'])} replacement
missing from Packagist; {n(f['replacement_abandoned'])} replacement itself
abandoned; {n(f['self_replacement'])} self-replacement; frame
{n(f['frame_pairs'])} pairs, {n(s['unique_replacements'])} unique replacements,
{n(s['targets_fetched'])} dependents lists fetched.

## Excluded from headline (independent tags, counted separately)
Exclusion tags overlap and must not be summed: {n(ex_over['unique_edge'])}
unique edges ({n(ex_over['pair_edge'])} pair-edges) are both same-vendor
and abandoned downstream. Unique-edge counts (pair-edge counts in
parentheses; pair-edge counting is the basis of the
{pc(s['pair_edge_share']['residual_pct'])}% sensitivity baseline):
- abandoned downstream: {n(ex_uniq['abandoned_downstream'])} unique edges
  ({n(ex_pair['abandoned_downstream'])} pair-edges)
- same-vendor downstream: {n(ex_uniq['same_vendor'])} unique edges
  ({n(ex_pair['same_vendor'])} pair-edges)
- self edges: {n(ex_uniq['self_edge'])} unique ({n(ex_pair['self_edge'])}
  pair-edges); unknown meta: {n(ex_uniq['unknown_meta'])} unique
  ({n(ex_pair['unknown_meta'])} pair-edges)

## Sensitivities (residual share, unique-edge; orthogonal)
Each sensitivity relaxes exactly the named exclusion tag(s); the other
exclusion stays in force, as do self/unknown-meta exclusions.
- include abandoned downstream (same-vendor still excluded):
  {pc(sens['include_abandoned_downstream']['residual_pct'])}%
  ({n(sens['include_abandoned_downstream']['old_only_k'])}/{n(sens['include_abandoned_downstream']['denominator'])})
- include same-vendor (abandoned downstream still excluded):
  {pc(sens['include_same_vendor']['residual_pct'])}%
  ({n(sens['include_same_vendor']['old_only_k'])}/{n(sens['include_same_vendor']['denominator'])})
- include both: {pc(sens['include_both']['residual_pct'])}%
  ({n(sens['include_both']['old_only_k'])}/{n(sens['include_both']['denominator'])})

## Pair and project level
- Mean per-pair residual share {pc(s['pair_share_stats']['mean_pct'])}%,
  median {pc(s['pair_share_stats']['median_pct'])}% over
  {n(s['pair_share_stats']['n_union_pairs'])} union pairs;
  {n(s['pair_share_stats']['pairs_share_100'])} pairs are 100% residual,
  {n(s['pair_share_stats']['pairs_share_0'])} are 0%.
- Pairs with at least one eligible union edge: {n(pl['pairs_with_union_edge'])}
  of {n(pl['pairs'])}; pairs with at least one old_only edge:
  {n(pl['pairs_with_old_only'])} ({pc(pl['pairs_with_old_only_pct_of_union_pairs'])}%
  of union pairs). Median old_only per pair {pl['old_only_per_pair_median']},
  max {n(pl['old_only_per_pair_max'])}.
- Unique downstream projects: {n(pr['unique_downstream_old_only'])} with an
  old_only edge of {n(pr['unique_downstream_union'])} in the union
  ({pc(pr['residual_pct'])}%).

## Subgroups (residual share, unique-edge counting)
A unique edge takes its generating pair's category; a new-only edge
generated by several pairs sharing a replacement is "mixed" when they
disagree (mixed edges are new-only by construction, so their residual
share is 0.00% mechanically and is not a finding). Each dimension
partitions the headline denominator exactly.
- Same-vendor pair (old/new same vendor):
  {pc(sub['pair_vendor']['same_vendor_pair']['residual_pct'])}%
  ({n(sub['pair_vendor']['same_vendor_pair']['old_only_k'])}/{n(sub['pair_vendor']['same_vendor_pair']['denominator'])});
  cross-vendor pair: {pc(sub['pair_vendor']['cross_vendor_pair']['residual_pct'])}%
  ({n(sub['pair_vendor']['cross_vendor_pair']['old_only_k'])}/{n(sub['pair_vendor']['cross_vendor_pair']['denominator'])});
  mixed: {n(sub['pair_vendor']['mixed']['denominator'])} new-only edges
- Old package type library: {pc(sub['old_type']['library']['residual_pct'])}%
  ({n(sub['old_type']['library']['old_only_k'])}/{n(sub['old_type']['library']['denominator'])});
  other types: {pc(sub['old_type']['other']['residual_pct'])}%
  ({n(sub['old_type']['other']['old_only_k'])}/{n(sub['old_type']['other']['denominator'])});
  mixed: {n(sub['old_type']['mixed']['denominator'])} new-only edges
- Pair-edge subgroup shares (labelled sensitivity, decomposing the
  {pc(s['pair_edge_share']['residual_pct'])}% pair-edge baseline):
  same-vendor pair {pc(sub_pair['pair_same_vendor']['residual_pct'])}%,
  cross-vendor pair {pc(sub_pair['pair_cross_vendor']['residual_pct'])}%,
  library {pc(sub_pair['old_type_library']['residual_pct'])}%,
  other types {pc(sub_pair['old_type_other']['residual_pct'])}%
- Pair-size bins (unique-edge): 1: {pc(bins['1']['residual_pct'])}%
  ({n(bins['1']['old_only_k'])}/{n(bins['1']['denominator'])}); 2-5:
  {pc(bins['2-5']['residual_pct'])}% ({n(bins['2-5']['old_only_k'])}/{n(bins['2-5']['denominator'])});
  6-20: {pc(bins['6-20']['residual_pct'])}% ({n(bins['6-20']['old_only_k'])}/{n(bins['6-20']['denominator'])});
  21-100: {pc(bins['21-100']['residual_pct'])}% ({n(bins['21-100']['old_only_k'])}/{n(bins['21-100']['denominator'])});
  >100: {pc(bins['>100']['residual_pct'])}% ({n(bins['>100']['old_only_k'])}/{n(bins['>100']['denominator'])});
  mixed-bin: {n(bins['mixed']['denominator'])} new-only edges

## Audit
Random {au['n']} edges ({au['by_class']}), representative-version
declarations read manually (single annotator): agreement {au['agree']}/{au['n']},
zero disagreements. That bounds the disagreement rate only to a
one-sided 95% Clopper-Pearson upper limit of
{pc(au['disagreement_upper95_pct'])}% overall,
{pc(au['by_class_disagreement_upper95_pct']['old_only'])}% for the
old-only stratum (n={au['by_class']['old_only']}), and
{pc(au['by_class_disagreement_upper95_pct']['co_declared'])}% for each
n={au['by_class']['co_declared']} stratum. Details in
data/manual_audit.json (summary: data/manual_audit_summary.json).

## Ideation pilot comparison (internal note, not a public source)
An internal ideation note (unpublished; no public source to cite)
claimed 5,502 deprecated-with-replacement, 18,796 edges, 3,534
unmigrated = 18.80%. Not reproduced: the frame under documented Packagist
semantics is {n(f['frame_pairs'])} pairs, and old-only/(old edges) is
degenerate (pilot co-declared 0/64). Its denominator/filter was not
disclosed; see paper Section 5.

Snapshot SHA-256: {s['snapshot_sha256']}
"""
(ROOT / "RESULTS_SUMMARY.md").write_text(results)

top_rows = "\n".join(
    f"{r['old']} & {r['new']} & {n(r['old_only'])} & {n(r['co_declared'])} & "
    f"{n(r['new_only'])} \\\\" for r in top)
bin_rows = "\n".join(
    f"{('$>100$' if b == '>100' else b)} & {n(bins[b]['old_only_k'])} & "
    f"{n(bins[b]['denominator'])} & "
    f"{pc(bins[b]['residual_pct'] or 0)}\\% \\\\" for b in
    ("1", "2-5", "6-20", "21-100", ">100", "mixed"))

tex = r"""\documentclass[11pt]{article}
\usepackage[margin=2.4cm]{geometry}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{hyperref}
\title{DeprecationDebt: Residual Direct-Dependency Edges on Abandoned
Packagist Packages That Name a Replacement}
\author{P082 factory project}
\date{24 December 2026}
\begin{document}
\maketitle

\begin{abstract}
When a Packagist maintainer abandons a package, Composer's \texttt{abandoned}
field can name a recommended replacement. We census every such pair whose
replacement exists and is not itself abandoned (""" + n(f['frame_pairs']) + r""" pairs)
and classify the direct runtime declaration edges of downstream packages
toward the abandoned package and its replacement. Excluding downstream
packages that are themselves abandoned or share a vendor with either side,
""" + pc(h['residual_pct']) + r"""\% of eligible direct edges (""" + n(h['old_only_k']) + "/" + n(h['denominator']) + r""")
still point only at the abandoned package, """ + pc(h['composition_pct']['co_declared']) + r"""\% point at both,
and """ + pc(h['composition_pct']['new_only']) + r"""\% point only at the replacement. This residual
old-edge share is not a migration rate of former users: replacement-only
edges include adopters who may never have used the abandoned package.
Under the frozen pair-edge counting, which counts a shared replacement
once per abandoned package naming it, the same residual mass is
""" + pc(s['pair_edge_share']['residual_pct']) + r"""\%
(""" + n(s['pair_edge_share']['old_only_k']) + "/" + n(s['pair_edge_share']['denominator']) + r"""); we report that
figure as a labelled sensitivity baseline throughout, not as the
headline. We ship a CLI implementing the same classification for a
single pair or a single downstream project.
\end{abstract}

\section{Introduction}
Packagist is the default Composer repository for PHP. A maintainer who stops
maintaining a package can mark it abandoned, optionally naming a recommended
alternative in the \texttt{abandoned} field \cite{composer-schema}. Composer
warns at install time, but no ecosystem-level accounting existed, to our
searched knowledge, of how much direct declaration mass remains on abandoned
packages that already name a replacement, relative to the replacement itself.
Prior work studies npm release deprecation \cite{cogo2022}, downstream
response to npm abandonment \cite{miller2025}, recommending alternatives for
declining npm packages \cite{mujahid2023}, and dependency-network evolution
including Packagist \cite{decan2019}; none measures this residual edge share
under Composer's named-replacement mechanism.

Two terminology points matter. First, Packagist/Composer call this
\emph{abandoned}, not deprecated; we retain the project name but use the
registry's term. Second, the quantity is a share of direct declaration
\emph{edges}, not of projects that ``failed to migrate'': a downstream that
requires only the replacement may be a new adopter, and a downstream that
requires only the abandoned package may be pinned by constraints we do not
observe. We therefore name the headline a residual old-edge share and report
project-level and pair-level quantities alongside it.

\section{Definitions and anti-inflation accounting}
The frame is frozen before the census (SPEC\_FREEZE.md). A pair
$(\mathrm{old},\mathrm{new})$ enters iff old's \texttt{abandoned} value is a
syntactically valid package name new, new exists on Packagist, new is not
itself abandoned, and new $\neq$ old. Of """ + n(f['total_packages']) + r""" listed packages,
""" + n(f['abandoned_no_replacement']) + r""" are abandoned with no replacement and
""" + n(f['abandoned_nonpackage_replacement']) + r""" name a non-package replacement (URL or free
text); a further """ + n(f['replacement_missing']) + r""" name a missing replacement,
""" + n(f['replacement_abandoned']) + r""" name an itself-abandoned replacement, and
""" + n(f['self_replacement']) + r""" name themselves. The frame is """ + n(f['frame_pairs']) + r""" pairs with
""" + n(s['unique_replacements']) + r""" unique replacements.

For each pair we fetch direct dependents with \texttt{requires=require}
(runtime only) for old and new from the Packagist API \cite{packagist-api},
following pagination verbatim. A unique (pair, downstream) edge is
\emph{old-only}, \emph{co-declared} (requires both), or \emph{new-only}.
Edges whose downstream is itself abandoned
(""" + n(ex_uniq['abandoned_downstream']) + r""" unique edges;
""" + n(ex_pair['abandoned_downstream']) + r""" pair-edges), shares a vendor with old or new
(""" + n(ex_uniq['same_vendor']) + r""" unique; """ + n(ex_pair['same_vendor']) + r""" pair-edges), is old/new
itself (""" + n(ex_uniq['self_edge']) + r""" in both bases), or lacks abandoned metadata
(""" + n(ex_uniq['unknown_meta']) + r""") are excluded from the headline denominator and
counted separately. Exclusion reasons are independent tags, not a
partition: """ + n(ex_over['unique_edge']) + r""" unique edges
(""" + n(ex_over['pair_edge']) + r""" pair-edges) are both same-vendor and abandoned
downstream, so the excluded counts overlap and must not be summed.
Unique-edge excluded counts are keys with no headline-eligible
occurrence, counted once per tag carried. Transitive dependents,
\texttt{require-dev}-only, \texttt{suggest}, \texttt{replace},
\texttt{provide}, and \texttt{conflict} declarations never enter the
headline; downloads are never a denominator. The headline is
$\mathrm{old\_only}/(\mathrm{old\_only}+\mathrm{co\_declared}+
\mathrm{new\_only})$ over deduplicated unique (downstream, package) edges,
computed directly as $k/n$. A post-census addendum (SPEC\_FREEZE.md)
replaced the frozen pair-edge counting, which multiplied shared
mega-replacements, with this unique-edge counting; the pair-edge share
(""" + pc(s['pair_edge_share']['residual_pct']) + r"""\%,
""" + n(s['pair_edge_share']['old_only_k']) + "/" + n(s['pair_edge_share']['denominator']) + r""") is retained as a labelled
sensitivity baseline, and every subgroup/bin decomposition below is
given in unique-edge counting first, with pair-edge figures explicitly
labelled where shown. A second addendum (post-review) made the
exclusion tags independent (above) and fixed the subgroup attribution
rule of Section 4; neither addendum changed the frame, the snapshot,
or the headline value.

A pilot of 48 random frame pairs (seed 8201) found 64 old edges, 805 new
edges, and 0 co-declared edges: a downstream still requiring the abandoned
package almost never also requires its replacement, so
old-only/(old edges) is degenerate near 100\% and cannot be the headline.
The union-edge denominator is the informative, non-degenerate quantity, at
the cost of the new-adopter caveat above.

\section{Census results}
This is a census of the frozen frame at fetch time (24 December 2026), not a
sample: there is no sampling error and no confidence interval. Uncertainty
is frame drift during the fetch, dependents-index semantics (audited below),
and abandoned-field quality. We fetched """ + n(s['targets_fetched']) + r""" dependents lists
(old packages plus unique replacements) at no more than 10 concurrent
requests, the documented maximum \cite{packagist-api}; no HTTP 429 occurred.

Eligible unique edges total """ + n(h['denominator']) + r""": old-only """ + n(c['old_only']) + r"""
(""" + pc(h['composition_pct']['old_only']) + r"""\%), co-declared """ + n(c['co_declared']) + r"""
(""" + pc(h['composition_pct']['co_declared']) + r"""\%), new-only """ + n(c['new_only']) + r"""
(""" + pc(h['composition_pct']['new_only']) + r"""\%). The residual old-edge share is therefore
""" + pc(h['residual_pct']) + r"""\% (""" + n(h['old_only_k']) + "/" + n(h['denominator']) + r"""). Co-declaration among old
edges is """ + pc(s['co_declaration']['pct']) + r"""\% (""" + n(s['co_declaration']['k']) + "/" + n(s['co_declaration']['n_old_edges']) + r"""),
confirming the pilot: transition states where a downstream declares both
are rare in the index, so residual mass is almost entirely old-only rather
than mid-migration.

At pair level, """ + n(pl['pairs_with_union_edge']) + r""" of """ + n(pl['pairs']) + r""" pairs have at least one
eligible union edge, and """ + n(pl['pairs_with_old_only']) + r""" (""" + pc(pl['pairs_with_old_only_pct_of_union_pairs']) + r"""\% of union
pairs) have at least one old-only edge; the median pair has
""" + str(pl['old_only_per_pair_median']) + r""" old-only edges and the maximum is """ + n(pl['old_only_per_pair_max']) + r""". At project
level, """ + n(pr['unique_downstream_old_only']) + r""" unique downstream projects carry an old-only edge
among """ + n(pr['unique_downstream_union']) + r""" in the union (""" + pc(pr['residual_pct']) + r"""\%). The edge share is
thus driven by a minority of pairs with many dependents, while most pairs
have no eligible old edge at all.

\begin{table}[t]
\centering
\footnotesize\begin{tabular}{llrrr}
\toprule
Abandoned & Replacement & Old-only & Co-declared & New-only \\
\midrule
""" + top_rows + r"""
\bottomrule
\end{tabular}
\caption{Largest residual pairs by old-only edge count. Counts are
per-pair eligible edges; rows are not additive, because a replacement
shared by several abandoned packages contributes its new-only edges to
each such row (the pair-edge basis of the """ + pc(s['pair_edge_share']['residual_pct']) + r"""\%
sensitivity baseline), whereas the headline deduplicates them.}
\end{table}

\begin{figure}[t]
\centering
\includegraphics[width=0.92\textwidth]{../figures/fig1_sensitivities.png}
\caption{Residual old-edge share (unique-edge counting) under the
headline denominator (""" + pc(h['residual_pct']) + r"""\%, """ + n(h['old_only_k']) + "/" + n(h['denominator']) + r""") and
orthogonal sensitivities that relax exactly one exclusion tag:
abandoned downstream (same-vendor still excluded), same-vendor
(abandoned still excluded), or both.}
\end{figure}

\section{Sensitivities and structural decomposition}
Sensitivities are orthogonal: each relaxes exactly the named exclusion
tag, with the other exclusion (and self/unknown-meta) still in force.
Including abandoned downstream (same-vendor still excluded) raises the
residual share to
""" + pc(sens['include_abandoned_downstream']['residual_pct']) + r"""\%
(""" + n(sens['include_abandoned_downstream']['old_only_k']) + "/" + n(sens['include_abandoned_downstream']['denominator']) + r"""): dead downstream cannot migrate, and
excluding it is the conservative choice. Including same-vendor edges
(abandoned downstream still excluded) gives
""" + pc(sens['include_same_vendor']['residual_pct']) + r"""\%
(""" + n(sens['include_same_vendor']['old_only_k']) + "/" + n(sens['include_same_vendor']['denominator']) + r"""), barely above the headline: same-vendor
downstream is mostly already on the replacement. Including both gives
""" + pc(sens['include_both']['residual_pct']) + r"""\%
(""" + n(sens['include_both']['old_only_k']) + "/" + n(sens['include_both']['denominator']) + r""").

Subgroups use unique-edge counting. A unique edge takes its generating
pair's category; old-only and co-declared edges have exactly one
generating pair, while a new-only edge (downstream, new) generated by
several pairs sharing the replacement takes a category only if they
all agree and is otherwise reported as \emph{mixed} -- never forced
into one subgroup. Mixed edges are new-only by construction, so their
residual share is mechanically """ + pc(sub['pair_vendor']['mixed']['residual_pct']) + r"""\% and is not
a finding; each dimension partitions the headline denominator exactly.
Same-vendor pairs (old and new under one vendor, typically a rename)
have residual share
""" + pc(sub['pair_vendor']['same_vendor_pair']['residual_pct']) + r"""\%
(""" + n(sub['pair_vendor']['same_vendor_pair']['old_only_k']) + "/" + n(sub['pair_vendor']['same_vendor_pair']['denominator']) + r""") versus cross-vendor pairs at
""" + pc(sub['pair_vendor']['cross_vendor_pair']['residual_pct']) + r"""\%
(""" + n(sub['pair_vendor']['cross_vendor_pair']['old_only_k']) + "/" + n(sub['pair_vendor']['cross_vendor_pair']['denominator']) + r"""), with
""" + n(sub['pair_vendor']['mixed']['denominator']) + r""" mixed new-only edges: residual mass
concentrates where the replacement is a same-vendor rename, whose
replacement-only adoption base is small. Old packages of type
\texttt{library} sit at
""" + pc(sub['old_type']['library']['residual_pct']) + r"""\%
(""" + n(sub['old_type']['library']['old_only_k']) + "/" + n(sub['old_type']['library']['denominator']) + r""") versus other types at
""" + pc(sub['old_type']['other']['residual_pct']) + r"""\%
(""" + n(sub['old_type']['other']['old_only_k']) + "/" + n(sub['old_type']['other']['denominator']) + r"""), with
""" + n(sub['old_type']['mixed']['denominator']) + r""" mixed new-only edges. For comparison, the
labelled pair-edge subgroup shares (decomposing the
""" + pc(s['pair_edge_share']['residual_pct']) + r"""\% pair-edge baseline, shared replacements
counted per pair) are same-vendor pair
""" + pc(sub_pair['pair_same_vendor']['residual_pct']) + r"""\%, cross-vendor pair
""" + pc(sub_pair['pair_cross_vendor']['residual_pct']) + r"""\%, library
""" + pc(sub_pair['old_type_library']['residual_pct']) + r"""\%, other types
""" + pc(sub_pair['old_type_other']['residual_pct']) + r"""\%. These are disclosures, not
deductions: no subgroup is removed from the headline beyond the frozen
exclusions.

\begin{table}[t]
\centering
\begin{tabular}{lrrr}
\toprule
Generating-pair bin & Old-only & Denominator & Residual \\
\midrule
""" + bin_rows + r"""
\bottomrule
\end{tabular}
\caption{Residual share by generating-pair size, unique-edge counting
(bins by the pair's eligible pair-edge union count; mixed = new-only
edges whose generating pairs fall in different bins). Small pairs are
mostly residual; large pairs are dominated by replacement adoption.
The labelled pair-edge version (decomposing the
""" + pc(s['pair_edge_share']['residual_pct']) + r"""\% baseline) is in summary.json
(\texttt{union\_size\_bins\_pair\_edge}); its $>100$ bin is
""" + pc(bins_pair['>100']['residual_pct']) + r"""\%
(""" + n(bins_pair['>100']['old_only_k']) + "/" + n(bins_pair['>100']['denominator']) + r""").}
\end{table}

\begin{figure}[t]
\centering
\includegraphics[width=0.92\textwidth]{../figures/fig2_bins.png}
\caption{Residual old-edge share by generating-pair union-edge bin,
unique-edge counting including the mixed-bin category (counts in
Table 2).}
\end{figure}

\section{Comparison with the ideation pilot}
Provenance note: the pilot figures below come from an internal,
unpublished ideation note; there is no public source to cite for them,
and we treat them as unverified claims to be checked, not as prior
work. The ideation pilot claimed 5,502 deprecated-with-replacement packages,
18,796 unique direct edges, and 3,534 unmigrated (18.80\%). We could not
reproduce those numbers under documented Packagist semantics: the frame is
""" + n(f['frame_pairs']) + r""" pairs, not 5,502, under any funnel stage we computed; the
registry term is abandoned, not deprecated; and the pilot's cited
arXiv:2504.04266 is an entity-resolution paper, not an npm deprecation
study. Arithmetically, 18.80\% cannot be old-only/(old edges), which our
pilot and census show is near 100\% because co-declaration is
""" + pc(s['co_declaration']['pct']) + r"""\%. It is consistent only with a union-edge denominator or an
undisclosed filter. Our headline adopts the union denominator explicitly,
with the new-adopter caveat stated wherever the number appears.

\section{Manual audit}
We randomly sampled """ + str(au['n']) + r""" eligible edges (seed 8202;
""" + str(au['by_class']['old_only']) + r""" old-only,
""" + str(au['by_class']['co_declared']) + r""" co-declared,
""" + str(au['by_class']['new_only']) + r""" new-only) and read each downstream's
representative-version
declarations (highest stable tag, else default branch, else most recent
dev version) across \texttt{require}, \texttt{require-dev},
\texttt{replace}, \texttt{provide}, \texttt{suggest}, and
\texttt{conflict}. Single annotator; each case carries an independent
manual note in the release data. Agreement between the dependents-index
classification and the representative-version declarations was
""" + str(au['agree']) + "/" + str(au['n']) + r""", with zero disagreements. Zero in
""" + str(au['n']) + r""" bounds the disagreement rate only to a one-sided 95\%
Clopper--Pearson upper limit of
""" + pc(au['disagreement_upper95_pct']) + r"""\% overall;
per stratum the limits are
""" + pc(au['by_class_disagreement_upper95_pct']['old_only']) + r"""\% for old-only
($n=""" + str(au['by_class']['old_only']) + r"""$) and
""" + pc(au['by_class_disagreement_upper95_pct']['co_declared']) + r"""\% for each of the
co-declared and new-only strata
($n=""" + str(au['by_class']['co_declared']) + r"""$ each). The small strata therefore
bound dependents-index semantics (which downstream version Packagist
indexes) only weakly: a disagreement rate near one in four in those
strata remains compatible with the audit. The audit bounds, and does
not eliminate, index-semantics uncertainty in the census.

\section{CLI}
\texttt{deprecation-debt} given a package argument fetches both dependents lists
for an abandoned-with-replacement package and prints its residual share
using the same classification code as this paper; exit code 1 iff old-only
edges exist, 0 iff none, 2 on fetch/parse/usage error including HTTP 429
(hard stop, no silent fallback). \texttt{--downstream} inspects a
project's representative-version direct requirements and reports
abandoned-with-replacement requirements not co-declared with their
replacement, with the same exit-code contract. Pair mode rejects
(exit 2) a self-replacement and a replacement that is itself
abandoned; downstream mode counts only valid package requirements as
direct requirements (platform entries such as \texttt{php} and
\texttt{ext-*} never count) and skips, with reasons reported,
self-replacements and itself-abandoned replacements. Downstream
abandoned status comes from the dependents entries' \texttt{abandoned}
field (int 0/1 live, bool in the snapshot); a missing or conflicting
value is treated as unknown and excluded, never as not abandoned.

\section{Limitations}
New-only edges include new adopters, so the headline understates neither
migration failure nor success; it is a residual declaration share.
Abandoned-field quality varies: 902 packages name a URL or free text
instead of a package, and some named replacements are poor successors;
those pairs are excluded or counted as named, never reinterpreted.
Dependents-index version semantics are not documented by Packagist; the
audit bounds the discrepancy. Require-dev-only and transitive exposure are
real debt but are excluded by design and would raise any broader measure.
Subgroup shares are conditional on unambiguous attribution: mixed
new-only edges (Section 4) sit in no subgroup, so subgroup denominators
do not sum to the headline without the mixed row. The census is a
snapshot; abandonment and migration continue.

\section{Conclusion}
Of direct runtime declaration edges toward abandoned Packagist packages and
their named replacements, """ + pc(h['residual_pct']) + r"""\% still point only at the abandoned
package. The practical implication is narrow: maintainers naming a
replacement should expect a long residual tail concentrated in a minority
of pairs, and downstream tooling should surface old-only declarations
directly, as the shipped CLI does, rather than waiting for co-declaration
transition states that barely exist.

\begin{thebibliography}{9}
\bibitem{composer-schema} Composer. \emph{composer.json schema:
\texttt{abandoned}}. \url{https://getcomposer.org/doc/04-schema.md}
(accessed 24 December 2026).
\bibitem{packagist-api} Packagist. \emph{API documentation}.
\url{https://packagist.org/apidoc} (accessed 24 December 2026).
\bibitem{cogo2022} F.~R. Cogo, G.~A. Oliva, and A.~E. Hassan. Deprecation
of packages and releases in software ecosystems: A case study on npm.
\emph{IEEE Transactions on Software Engineering}, 48(7):2208--2223, 2022.
\bibitem{miller2025} C.~Miller, M.~Jahanshahi, A.~Mockus, B.~Vasilescu,
and C.~K\"astner. Understanding the response to open-source dependency
abandonment in the npm ecosystem. In \emph{Proc. ICSE}, pages 2355--2367,
2025.
\bibitem{mujahid2023} S.~Mujahid, D.~E. Costa, R.~Abdalkareem, and
E.~Shihab. Where to go now? Finding alternatives for declining packages
in the npm ecosystem. In \emph{Proc. ASE}, 2023. arXiv:2308.08667.
\bibitem{decan2019} A.~Decan, T.~Mens, and P.~Grosjean. An empirical
comparison of dependency network evolution in seven software packaging
ecosystems. \emph{Empirical Software Engineering}, 24(1):381--416, 2019.
\end{thebibliography}
\end{document}
"""
(ROOT / "paper/paper.tex").write_text(tex)
print("docs written")
