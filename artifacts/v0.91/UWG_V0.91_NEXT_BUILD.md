# UWG V0.91 — NEXT BUILD (FOR V0.92)

- **Baseline Contracts**: 3061
- **Baseline Nodes**: 208274
- **Baseline Relations**: 191310
- **Baseline Pytest Pass**: 475 (1 skipped)
- **Cumulative Distinct Recovered Nodes Activated**: 14141 / 26108
- **Permanent Doctrine**:
  - Single canonical DB: `data/canonical/worldgraph.sqlite3` (no per-version SQLite copies, no `data/worldgraph.sqlite3`)
  - Unified runtime/CLI/HTTP (`resolve_runtime_db_path`, `resolve_cli_db_path`, `guard_no_legacy_or_duplicate_production_db`)
  - `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`, `FIXED_ENRICHMENT_QUOTA=NONE`, `FIXED_RELATION_QUOTA=NONE`, `FIXED_DERIVED_NODE_QUOTA=NONE`
