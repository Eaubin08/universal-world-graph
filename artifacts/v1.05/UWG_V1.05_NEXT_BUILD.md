# UWG V1.05 — NEXT BUILD (FOR V1.06)

- **Baseline Contracts**: 3074
- **Baseline Nodes**: 208317 (`historical_periods_total=17`, `historical_events_total=17`)
- **Baseline Relations**: 208722
- **Baseline Pytest Pass**: 493 (1 skipped)
- **Permanent Doctrine**:
  - Single canonical DB: `data/canonical/worldgraph.sqlite3` (no per-version SQLite copies, no `data/worldgraph.sqlite3`)
  - Unified runtime/CLI/HTTP (`resolve_runtime_db_path`, `resolve_cli_db_path`, `guard_no_legacy_or_duplicate_production_db`)
  - `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_*_QUOTA=NONE`
