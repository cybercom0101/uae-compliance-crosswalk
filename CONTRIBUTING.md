# Contributing

Corrections and better mappings are welcome — this crosswalk is only as useful
as it is accurate.

## How the data is built

Never edit files in `data/` by hand. They are generated. The inputs are:

- `sources/` — the framework control catalogues and the official UAE IA Annex D
  mapping.
- `mappings/` — the ISO 27001:2022 catalogue, the community mappings for ADHICS,
  CBUAE and DFSA, and the UAE IA Annex D corrections.

Rebuild with:

```bash
python3 scripts/build.py
```

`build.py` fails loudly if any control is unmapped or references an ISO control
that does not exist, and it regenerates everything under `data/` plus
`index.html`. CI runs this and rejects any change where the committed data no
longer matches a clean rebuild.

## Proposing a change

1. Edit the relevant CSV in `mappings/` (or a catalogue in `sources/`).
2. Run `python3 scripts/build.py` and commit the regenerated `data/` with it.
3. For a mapping that is your own judgement rather than an official source,
   keep its `mapping_source` as `community` and explain the rationale in the PR.
4. Corrections to the official Annex D mapping go in
   `mappings/uae-ia-2.1-fixes.csv` with a reason.

## Scope and disclaimer

This is a cross-reference aid, not legal or audit advice. It maps control
intent; it does not certify compliance. Always confirm against the authoritative
text of each framework.
