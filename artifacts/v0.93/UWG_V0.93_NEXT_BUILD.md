# UWG V0.93 — NEXT BUILD (FOR V0.94)

- **Baseline Contracts**: 3069
- **Baseline Nodes**: 208283
- **Baseline Relations**: 204495
- **Baseline Pytest Pass**: 477 (1 skipped)
- **Cumulative Distinct Recovered Nodes Activated**: 26604
- **Permanent Doctrine**:
  - Single canonical DB: `data/canonical/worldgraph.sqlite3` (no per-version SQLite copies, no `data/worldgraph.sqlite3`)
  - Unified runtime/CLI/HTTP (`resolve_runtime_db_path`, `resolve_cli_db_path`, `guard_no_legacy_or_duplicate_production_db`)
  - `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`, `FIXED_ENRICHMENT_QUOTA=NONE`, `FIXED_RELATION_QUOTA=NONE`, `FIXED_DERIVED_NODE_QUOTA=NONE`
