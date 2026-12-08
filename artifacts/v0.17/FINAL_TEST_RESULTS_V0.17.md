# Final tests V0.17

- `compileall worldgraph scripts`: **TESTED_PASS**.
- `.venv/Scripts/python.exe -m pip check`: **TESTED_PASS**, no broken requirements.
- `tests/test_v017_functional_chains.py`: **6 passed**.
- Full suite `.venv/Scripts/python.exe -m pytest -q`: **150 passed, 1 skipped, 0 failed**.
- Real OpenStax acquisition/composition: **TESTED_PASS**, three accessible sections; semantic quality remains PARTIAL.
- Wiktionary source acquisition: **TESTED_PASS** for one entry; extraction remains a source candidate.
- Open-Meteo acquisition/point construction: **TESTED_PASS**, 48 points from real provider reanalysis values; not direct station readings.
- Adaptive Crossref path: **TESTED_PASS** for one bounded acquisition and context reactivation; gap reduction does not prove resolution.
- Restart reuse: **TESTED_PASS**; a separate process reopened the same SQLite graph and retrieved summaries, points, etymology and method results.
- Python public API, CLI dispatch: **TESTED_PASS** through runtime tests/CLI help. HTTP route `/v1/semantic-learning` is the existing dispatch path; no separate HTTP request replay was run.
- Independent scientific accuracy/fidelity benchmark: **NOT_IMPLEMENTED**.
- Complete six-family corpus / complete ARS-ARD convergence: **PARTIAL**.
