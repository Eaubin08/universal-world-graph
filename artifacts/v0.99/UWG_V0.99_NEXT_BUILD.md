# UWG V0.99 — NEXT BUILD (FOR V1.00)

- **Baseline Contracts**: 3074
- **Baseline Nodes**: 208292
- **Baseline Relations**: 208601
- **Remaining Blocked Intellectual Nodes**: 0
- **Baseline Pytest Pass**: 484 (1 skipped)
- **Permanent Doctrine**:
  - Single canonical DB: `data/canonical/worldgraph.sqlite3` (no per-version SQLite copies, no `data/worldgraph.sqlite3`)
  - Unified runtime/CLI/HTTP (`resolve_runtime_db_path`, `resolve_cli_db_path`, `guard_no_legacy_or_duplicate_production_db`)
  - `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_*_QUOTA=NONE`
