# UWG V0.92 — NEXT BUILD (FOR V0.93)

- **Baseline Contracts**: 3065
- **Baseline Nodes**: 208281
- **Baseline Relations**: 196624
- **Baseline Pytest Pass**: 476 (1 skipped)
- **Cumulative Distinct Recovered Nodes Activated**: 19142 / 26108
- **Permanent Doctrine**:
  - Single canonical DB: `data/canonical/worldgraph.sqlite3` (no per-version SQLite copies, no `data/worldgraph.sqlite3`)
  - Unified runtime/CLI/HTTP (`resolve_runtime_db_path`, `resolve_cli_db_path`, `guard_no_legacy_or_duplicate_production_db`)
  - `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`, `FIXED_ENRICHMENT_QUOTA=NONE`, `FIXED_RELATION_QUOTA=NONE`, `FIXED_DERIVED_NODE_QUOTA=NONE`
