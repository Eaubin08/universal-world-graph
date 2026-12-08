# Final Test Results V0.16

- Full repository pytest: **TESTED_PASS** — 144 passed, 1 skipped, 0 failed.
- Compileall: **TESTED_PASS**.
- V0.16 focused and V0.15 regression tests: **TESTED_PASS** — 11 passed in the full run.
- Public HTTP/CLI route and restart/persistence: covered by suite; new semantic operation exercised through Python, CLI, HTTP and shared SQLite.
- `pip check`: **FAIL** due to five pre-existing environment dependency conflicts listed in `TECHNICAL_METRICS_V0.16.json`; project dependencies were not changed.
- Real network acquisition scenario: four public pages; see `REAL_CORPUS_STATISTICS_V0.16.json`. Acquisition success does not establish semantic accuracy.
