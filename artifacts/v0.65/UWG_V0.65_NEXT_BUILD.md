# UWG V0.65 — NEXT BUILD (V0.66 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted cursors.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.65 Baseline for V0.66
- `BASELINE_CONTRACTS=2673`
- `BASELINE_NODES=172426`
- `BASELINE_RELATIONS=142461`
- `BASELINE_TESTS_PASS=403`
- `CURSOR_OFFSET=40000`

## Next Priorities
1. Resume large-scale intellectual exploitation beyond cursor offset `40000` toward full canonical coverage.
2. Expand multidisciplinary coupled-physics, biological, symbolic, and mathematical transformation networks.
3. Continue cross-version capability activation without reconstructing Brody or Obsidia engines.
