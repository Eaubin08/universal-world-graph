# UWG V0.69 — NEXT BUILD (V0.70 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted stable cursors.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.69 Baseline for V0.70
- `BASELINE_CONTRACTS=2768`
- `BASELINE_NODES=177636`
- `BASELINE_RELATIONS=149762`
- `BASELINE_TESTS_PASS=419`
- `CUMULATIVE_DISTINCT_IDS=120000`

## Next Priorities
1. Resume stable keyset cursor (`UWG_V0.69_CONSOLIDATION_QUEUE.json`) across the remaining canonical patrimony.
2. Continue preexisting intellectual network densification & composition-of-compositions without rebuilding Brody or Obsidia engines.
