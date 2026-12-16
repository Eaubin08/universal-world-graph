# UWG V0.66 — NEXT BUILD (V0.67 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted cursors.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.66 Baseline for V0.67
- `BASELINE_CONTRACTS=2701`
- `BASELINE_NODES=172553`
- `BASELINE_RELATIONS=142584`
- `BASELINE_TESTS_PASS=407`
- `CURSOR_OFFSET=60000`

## Next Priorities
1. Continue effective batch transformation & enrichment beyond cursor offset `60000`.
2. Expand network-of-networks compositions, adaptive numerical confrontations, and biological/symbolic/historical convergences.
3. Maintain full cross-version reuse without reconstructing Brody or Obsidia engines.
