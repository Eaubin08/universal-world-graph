# UWG V1.01 — IMPLEMENTATION REPORT

- **Version**: 1.01
- **Status**: `TESTED_PASS`
- **Timestamp**: 2026-12-18T19:29:58.002891+00:00
- **Canonical DB**: `data/canonical/worldgraph.sqlite3` (`3328.37 MB -> 3328.37 MB`)
- **Total Contracts**: 3074
- **Canonical Nodes**: 208292 (`fts5_indexed_nodes=207994`)
- **Canonical Relations**: 208677
- **Max Query Latency (FTS5)**: `28.39 ms` (down from `10035.95 ms` in V1.00)
- **Operator Execution (`execute=True`)**: Supported on `POST /v1/patrimony/query` and `worldgraph patrimony query` (`read_only_verified=True`)
- **Pytest**: 488 passed, 1 skipped, 0 failed (`artifacts/v1.01/pytest-final.xml`)
- **Post-Pytest Canonical Isolation Verified**: True
- **Governance**: `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `per_version_sqlite_copies=0`
