# UWG V0.70 — NEXT BUILD (V0.71 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted stable cursors.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.70 Baseline for V0.71
- `BASELINE_CONTRACTS=2790`
- `BASELINE_NODES=179139`
- `BASELINE_RELATIONS=151584`
- `BASELINE_TESTS_PASS=423`
- `CUMULATIVE_DISTINCT_IDS=140000`

## Next Priorities
1. Resume stable cursor (`UWG_V0.70_CONSOLIDATION_QUEUE.json`) across the remaining canonical patrimony.
2. Expand combinatorial knowledge path compositions & before/after density tracking without rebuilding Brody or Obsidia engines.
