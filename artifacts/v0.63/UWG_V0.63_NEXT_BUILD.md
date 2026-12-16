# UWG V0.63 — NEXT BUILD (V0.64 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted cursors.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.63 Baseline for V0.64
- `BASELINE_CONTRACTS=2617`
- `BASELINE_NODES=172403`
- `BASELINE_RELATIONS=142457`
- `BASELINE_TESTS_PASS=395`
- `DARCY_WEISBACH_DERIVED_ID=0e5e9bdf-e98d-5512-9203-6b569bc9d82a`

## Next Priorities
1. Continue adaptive universal canonical activation beyond offset `10000` across the remaining canonical nodes.
2. Extend executable scientific chains downstream of Darcy-Weisbach (e.g., pump power / system head curves) and multidisciplinary chains with strict prerequisite gating.
3. Expand cross-version capability compositions and reusable path compositions over the indexed canonical patrimony.
