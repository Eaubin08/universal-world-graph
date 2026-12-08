# Final V0.26 regression campaign

Status: TESTED_PASS

- Full repository test suite: 186 passed, 1 skipped, 0 failed (pytest, 48.73 s).
- Focused V0.26 vertical-cognition tests: 2 passed.
- `compileall` for `worldgraph`: passed.
- CLI `vertical-cognition segment_mixed`: PASS in an isolated temporary database.
- HTTP `POST /v1/cognition/segment_mixed`: PASS on loopback with HTTP explicitly enabled and an in-memory graph.
- V0.26 candidate `PRAGMA integrity_check`: `ok` in final report generation.
- V0.25 candidate hash matches the V0.26 base manifest; historical databases were not written.

Passing tests and interface smoke checks establish only the covered software assertions. They do not independently validate scientific interpretation, answer fidelity, or cross-domain transfer.
