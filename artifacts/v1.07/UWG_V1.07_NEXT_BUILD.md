# UWG V1.07 — NEXT BUILD (FOR V1.08)

- **Baseline Contracts**: 3074
- **Baseline Nodes**: 208346
- **Baseline Relations**: 208797
- **Baseline Pytest Pass**: 495 (1 skipped)
- **Permanent Doctrine**:
  - Single canonical DB: `data/canonical/worldgraph.sqlite3` (no per-version SQLite copies, no `data/worldgraph.sqlite3`)
  - Unified runtime/CLI/HTTP (`resolve_runtime_db_path`, `resolve_cli_db_path`, `guard_no_legacy_or_duplicate_production_db`)
  - `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_*_QUOTA=NONE`
