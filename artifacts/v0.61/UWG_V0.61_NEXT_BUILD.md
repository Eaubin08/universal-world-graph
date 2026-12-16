# UWG V0.61 NEXT BUILD HANDOVER

## MANDATORY PERMANENT PERSISTENCE DOCTRINE (V0.57+)
- **Canonical Database**: `data/canonical/worldgraph.sqlite3`
- **Canonical Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Independent Backups**: `data/canonical/backups/`
- **Rules**: Every future version (V0.62+) MUST open, resume cursors from, and transactionally enrich `data/canonical/worldgraph.sqlite3`. NEVER create full per-version SQLite copies (`uwg_v0xx_candidate.sqlite3` or `uwg_v0xx_final_checkpoint.sqlite3`) in `artifacts/v0.xx/`. See `docs/PERSISTENCE_DOCTRINE.md` and `AGENTS.md`.

## State Summary
- **Contracts**: 2563 (24 added in V0.61)
- **Canonical Nodes / Relations**: 172326 / 142404
- **Pytest**: 388 passed, 1 skipped, 0 failed
