# UAE Compliance Crosswalk

[![CI](https://github.com/cybercom0101/uae-compliance-crosswalk/actions/workflows/ci.yml/badge.svg)](https://github.com/cybercom0101/uae-compliance-crosswalk/actions/workflows/ci.yml)
[![Live site](https://img.shields.io/badge/demo-live-blue.svg)](https://cybercom0101.github.io/uae-compliance-crosswalk/)
[![Controls](https://img.shields.io/badge/controls-296-informational.svg)](#whats-in-the-data)
[![License](https://img.shields.io/badge/license-CC%20BY%204.0%20%2B%20MIT-green.svg)](LICENSE)

A control-level crosswalk of four UAE cyber security frameworks, all anchored to ISO/IEC 27001:2022:

| Framework | Version | Controls | ISO mapping |
|---|---|---:|---|
| UAE Information Assurance Regulation (UAE IA) | v2.1 | 134 | Official, from the standard's own Annex D, with 11 corrections |
| Abu Dhabi Healthcare Information and Cyber Security Standard (ADHICS) | v2 | 131 | Community |
| CBUAE Operational Risk Management Regulation, Article 8 ICT and Cybersecurity | C 1/2026, in force 14 Sep 2026 | 13 | Community |
| DFSA Rulebook GEN 5.5 Cyber Risk Management | VER62/01-24 | 18 | Community |

Look up a control, for example UAE IA `T3.3.2`, and see the matching ADHICS, CBUAE and DFSA requirements, plus the ISO 27001 controls they share. One evidence pack can then serve several audits.

**[Open the searchable crosswalk](https://cybercom0101.github.io/uae-compliance-crosswalk/)**

## What's in the data

```
data/crosswalk.csv    one row per control-to-ISO link (415 links)
data/matrix.csv       ISO clauses and Annex A controls down the side, UAE controls across
data/crosswalk.json   everything, including NIST SP 800-53 r5 and Dubai ISR v3 references for UAE IA
data/<framework>.json one file per framework
```

Every link has a `mapping_source`:

- **official**: taken from UAE IA v2.1 Annex D, as published by the UAE Cyber Security Council.
- **corrected**: an Annex D entry whose ISO number lost its trailing zero, for example A.8.10 printed as `8.1`. 10 controls are affected (11 links). Each correction is listed in `mappings/uae-ia-2.1-fixes.csv` with the reason.
- **community**: mapped by control intent for this project. This covers all of ADHICS, CBUAE and DFSA, plus UAE IA controls that Annex D left blank or under-mapped.

ISO 27001 is the hub. Two UAE frameworks are linked when their controls share an ISO anchor, so a match shows that both address the same requirement. It does not show that they demand the same depth.

## Where UAE rules go beyond ISO 27001

Some requirements need their own evidence even in an ISO-certified organisation. Examples include:

- **CBUAE Art 8.9:** keep the Master System of Record in the UAE (data localisation).
- **DFSA GEN 5.5.19:** notify the DFSA of a material cyber incident within 72 hours.
- **DFSA GEN 5.5.9:** MFA for internet-accessible systems and privileged access.
- **DFSA GEN 5.5.15:** test internet-facing systems at least annually.
- **CBUAE Art 8.8:** renew or retire obsolete and unsupported technology.

These are marked `gap` or `partial` in the `coverage` column.

## Build

```
python3 scripts/build.py
```

The script reads `sources/` (control lists extracted from the official PDFs) and `mappings/` (the editable CSVs), validates every reference against the 93 Annex A controls and ISO clauses 4 to 10, and writes `data/` and `index.html`. It fails if any control is unmapped or any reference is unknown.

To propose a change, edit the CSV in `mappings/` and open a pull request with the reason, quoting the clause you relied on.

## Sources

- UAE IA Regulation v2.1, UAE Cyber Security Council, Annex D "Mapping of Controls against Leading Standards"
- ADHICS v2, Department of Health Abu Dhabi, Appendix 2 "Summary of Controls"
- CBUAE Rulebook, Operational Risk Management Regulation C 1/2026, Article 8
- DFSA Rulebook, GEN 5.5 Cyber Risk Management (RMI361/2023)
- ISO/IEC 27001:2022. Only clause and control titles are listed. The standard's text is not reproduced.

## Limits

- This is not legal advice. Read the official texts before relying on a mapping.
- CBUAE and DFSA rows are short paraphrases of the cyber provisions only. They are not the rule text.
- CBUAE Article 8 provisions whose numbering could not be confirmed (risk appetite, Board reporting, policy items 8.6.1 to 8.6.5) are not yet included.
- ADHICS Appendix 2 cites UAE IA using v1 numbering. Those references are kept as `uae_iar_v1_refs` but are not used for matching, because v2.1 renumbered the controls.

## Author

Mohammed Fahad, offensive security consultant in Dubai. Companion tool: [Invoke-WinHealthCheck](https://github.com/cybercom0101/Invoke-WinHealthCheck), a Windows health check whose report maps findings to these same frameworks.

## License

Data (`data/`, `mappings/`) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code (`scripts/`, `site/`, `index.html`) under the MIT License. See `LICENSE`.
