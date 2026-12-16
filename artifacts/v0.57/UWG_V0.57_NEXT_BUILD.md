# UWG V0.57 NEXT BUILD HANDOVER

## MANDATORY PERMANENT PERSISTENCE DOCTRINE (V0.57+)
- **Canonical Database**: `data/canonical/worldgraph.sqlite3`
- **Canonical Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Independent Backups**: `data/canonical/backups/`
- **Rules**: Every future version (V0.58+) MUST open, resume cursors from, and transactionally enrich `data/canonical/worldgraph.sqlite3`. NEVER create full per-version SQLite copies (`uwg_v0xx_candidate.sqlite3` or `uwg_v0xx_final_checkpoint.sqlite3`) in `artifacts/v0.xx/`. See `docs/PERSISTENCE_DOCTRINE.md` and `AGENTS.md`.

## State Summary
- **Contracts**: 2391 (60 added in V0.57)
- **Canonical Distinct Objects**: 172170
- **Canonical Distinct Relations**: 142252
- **Pytest**: 380 passed, 1 skipped, 0 failed
