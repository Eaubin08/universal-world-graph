# UWG V0.72 — NEXT BUILD (V0.73 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted differential queues.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.72 Baseline for V0.73
- `BASELINE_CONTRACTS=2834`
- `BASELINE_NODES=181152`
- `BASELINE_RELATIONS=154070`
- `BASELINE_TESTS_PASS=431`

## Next Priorities
1. Continue differential intellectual activation (`UWG_V0.72_CONSOLIDATION_QUEUE.json`) without full rescan by default.
2. Expand problem-driven exploitability interfaces for Brody/Obsidia consumers without rebuilding Brody or Obsidia engines.
