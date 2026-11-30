# Changelog

Notable changes to the UAE Compliance Crosswalk. Format follows
[Keep a Changelog](https://keepachangelog.com/); versioning is
[Semantic](https://semver.org/).

## [1.0.0] - 2026-11-30

First stable release.

### Added
- Control-level crosswalk of four UAE frameworks anchored to ISO/IEC
  27001:2022: UAE IA v2.1 (134 controls), ADHICS v2 (131), CBUAE C 1/2026
  Article 8 (13), DFSA GEN 5.5 (18) — 415 control-to-ISO links in total.
- UAE IA mapping taken from the standard's official Annex D, with 11
  documented corrections (recorded in `mappings/uae-ia-2.1-fixes.csv`).
- Searchable static site (GitHub Pages) and machine-readable `data/` outputs
  (CSV + JSON), reproducibly built from `sources/` and `mappings/` by
  `scripts/build.py`.
- CI that rebuilds the crosswalk and fails if the committed data drifts from
  source, or if any control is unmapped.

### Notes
- Every link carries a `mapping_source` of `official`, `corrected` or
  `community`, so the provenance of each mapping is explicit.
