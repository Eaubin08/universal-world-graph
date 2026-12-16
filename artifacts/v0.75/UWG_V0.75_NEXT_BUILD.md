# UWG V0.75 — NEXT BUILD (V0.76 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume differential queues.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.75 Baseline for V0.76
- `BASELINE_CONTRACTS=2900`
- `BASELINE_NODES=181667`
- `BASELINE_RELATIONS=154825`
- `BASELINE_TESTS_PASS=442`

## Next Priorities
1. Continue universal convergence across World, Conceptual, Methodological, and Path knowledge over `181667` canonical nodes.
2. Expand native structural retrieval & unprepared-query exploitation without rebuilding Brody or Obsidia engines.
