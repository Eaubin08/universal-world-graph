# UWG V0.94 — NEXT BUILD (FOR V0.95)

- **Baseline Contracts**: 3072
- **Baseline Nodes**: 208285
- **Baseline Relations**: 204999
- **Baseline Pytest Pass**: 478 (1 skipped)
- **Permanent Doctrine**:
  - Single canonical DB: `data/canonical/worldgraph.sqlite3` (no per-version SQLite copies, no `data/worldgraph.sqlite3`)
  - Unified runtime/CLI/HTTP (`resolve_runtime_db_path`, `resolve_cli_db_path`, `guard_no_legacy_or_duplicate_production_db`)
  - `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_*_QUOTA=NONE`
