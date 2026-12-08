# UWG V0.17 implementation report

## Result

The pass implemented an isolated Python environment; model-backed EN/FR dependency parsing and graph-backed structural templates; bounded method executors; a gap-driven wrapper that calls the existing dynamic explorer and resumes memory interpretation; one-entry Wiktionary etymology ingestion; OpenStax section acquisition through the existing HTTPS allowlist path; and Open-Meteo reanalysis ingestion into provenance-linked observations and native points.

The campaign acquired 3 OpenStax physics sections (57,151 characters), one Wiktionary etymology page, one Crossref record through adaptive acquisition, and 48 hourly Open-Meteo reanalysis observations. It persisted 49 semantic propositions, 3 source summaries, 1006 clause-frame candidates, and 1555 graph relations in `data/v0.17_build_final2.sqlite3`. Source bodies were not persisted. A separate Python process reopened the graph and retrieved summaries, points, etymology and method results.

## Validation

`compileall`: PASS. `.venv` `pip check`: clean. Full suite: **150 passed, 1 skipped, 0 failed**. `tests/test_v017_functional_chains.py`: 6 passed. The real campaign exercised the source adapters and their graph consumers. Release remains HOLD.

## Boundaries

The V0.16 graph was not modified. The new DB is isolated. The parser is statistical; summaries still rely on finite semantic patterns; etymology is a source-attributed candidate; no independent summary-fidelity or general grammar benchmark was run. One site and one date interval do not establish broad comprehension. See `V0.17_LIMITATIONS.md`.
