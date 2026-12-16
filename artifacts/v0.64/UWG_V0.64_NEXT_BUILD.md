# UWG V0.64 — NEXT BUILD (V0.65 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted cursors.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.64 Baseline for V0.65
- `BASELINE_CONTRACTS=2645`
- `BASELINE_NODES=172415`
- `BASELINE_RELATIONS=142459`
- `BASELINE_TESTS_PASS=399`
- `CURSOR_OFFSET=20000`

## Next Priorities
1. Resume intellectual indexing and transformation network activation beyond cursor offset `20000`.
2. Expand multidisciplinary scientific networks, inverse analyses, and validity-condition propagation across additional canonical domains.
3. Deepen cross-version capability networks without reconstructing Brody or Obsidia engines.
