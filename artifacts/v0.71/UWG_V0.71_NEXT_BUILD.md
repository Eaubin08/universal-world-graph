# UWG V0.71 — NEXT BUILD (V0.72 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted stable cursors.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.71 Baseline for V0.72
- `BASELINE_CONTRACTS=2812`
- `BASELINE_NODES=180701`
- `BASELINE_RELATIONS=153408`
- `BASELINE_TESTS_PASS=427`
- `FIRST_PASS_COMPLETE=True`

## Next Priorities
1. Begin second-wave deep intellectual convergence across newly enriched & preexisting nodes.
2. Execute multi-domain compositions over the `153408` canonical relations without rebuilding Brody or Obsidia engines.
