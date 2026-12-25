# P082 DeprecationDebt — Novelty review (2026-12-24)

Searches run 2026-12-24 (per-mechanism, not field-name only): Packagist
deprecated/abandoned replacement dependers migration measurement; Composer
abandoned package replacement downstream empirical; npm package deprecation
empirical; dependency abandonment response; declining-package alternatives;
dependency network evolution Packagist. Prior art below was read in full
text or publisher abstract as noted. No same-calibre 2026 Packagist
measurement was found; that is a search result, not proof of absence.

## Correction to ideation citation
The ideation note cited "arXiv:2504.04266 (npm deprecated)". That identifier
is in fact Strojny & Beręsewicz, "BlockingPy: approximate nearest neighbours
for blocking of records for entity resolution" (arXiv:2504.04266, submitted
2025-04-05) — unrelated to npm or deprecation (verified on arxiv.org
2026-12-24). It is not cited as prior art. The actual npm deprecation study
is Cogo et al. below.

## Closest prior art and distinctions

1. Cogo, Oliva & Hassan, "Deprecation of Packages and Releases in Software
   Ecosystems: A Case Study on npm", IEEE Trans. Software Eng. 48(7),
   2208–2223, 2022 (full text read). npm release-level deprecation: 3.7% of
   packages have a deprecated release, 66% of those deprecated all releases;
   27% of client packages directly adopt a deprecated release. Distinction:
   npm has no maintainer-named replacement package field; they measure
   adoption of deprecated releases, not residual edges to an abandoned
   package versus its named replacement, and not Packagist.

2. Miller, Jahanshahi, Mockus, Vasilescu & Kästner, "Understanding the
   Response to Open-Source Dependency Abandonment in the npm Ecosystem",
   ICSE 2025, 2355–2367 (full text read). Widely-used npm packages: 15%
   abandoned in six years; 18% of exposed dependent projects removed the
   abandoned dependency. Distinction: longitudinal removal response in npm
   with detected (not registry-declared) abandonment; no named-replacement
   edge share; no Packagist/Composer `abandoned` semantics.

3. Mujahid, Costa, Abdalkareem & Shihab, "Where to Go Now? Finding
   Alternatives for Declining Packages in the npm Ecosystem", ASE 2023
   (arXiv:2308.08667; full text read). Recommends alternatives from observed
   migration patterns (152 suggestions, 96% judged valid). Distinction: a
   recommender for declining npm packages; it does not measure how much
   direct declaration mass remains on abandoned packages that already name
   a replacement.

4. Decan, Mens & Grosjean, "An Empirical Comparison of Dependency Network
   Evolution in Seven Software Packaging Ecosystems", Empirical Software
   Engineering 24(1), 381–416, 2019 (full text read; arXiv:1710.04936).
   Includes Packagist dependency-network growth/fragility to 2017.
   Distinction: network evolution metrics; no abandoned/replacement
   mechanism, no residual-edge share.

5. Practitioner/tooling coverage of Composer abandoned packages (Composer
   schema docs for `abandoned`; Packagist API docs for dependents;
   `composer audit` abandoned reporting) — official docs read 2026-12-24.
   These define the field and per-project warnings; none publishes an
   ecosystem-level residual share over abandoned-with-replacement pairs.

## Claim, narrowed
To our searched knowledge, this is the first census of Packagist
abandoned-with-replacement pairs measuring the residual share of direct
runtime declaration edges still pointing at the abandoned package rather
than its named replacement, with abandoned/same-vendor downstream excluded
and co-declaration reported separately. The contribution is the measurement
definition (anti-inflation edge accounting) plus census + CLI, not a new
statistical method and not a migration-rate estimate: new-only edges
include adopters who may never have used the abandoned package, so the
headline is a residual edge share, explicitly not "X% failed to migrate".
