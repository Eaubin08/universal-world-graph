# UWG V0.90 — NEXT BUILD (FOR V0.91)

- **Baseline Contracts**: 3055
- **Baseline Nodes**: 208271
- **Baseline Relations**: 184798
- **Baseline Pytest Pass**: 474 (1 skipped)
- **Cumulative Distinct Recovered Nodes Activated**: 8140 / 26108
- **Permanent Doctrine**:
  - Single canonical DB: `data/canonical/worldgraph.sqlite3` (no per-version SQLite copies, no `data/worldgraph.sqlite3`)
  - Unified runtime/CLI/HTTP (`resolve_runtime_db_path`, `resolve_cli_db_path`, `guard_no_legacy_or_duplicate_production_db`)
  - `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`, `FIXED_ENRICHMENT_QUOTA=NONE`, `FIXED_DERIVED_NODE_QUOTA=NONE`
