# UWG V0.67 — NEXT BUILD (V0.68 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted cursors.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.67 Baseline for V0.68
- `BASELINE_CONTRACTS=2723`
- `BASELINE_NODES=174107`
- `BASELINE_RELATIONS=144111`
- `BASELINE_TESTS_PASS=411`
- `CURSOR_OFFSET=80000`

## Next Priorities
1. Resume massive effective transformation beyond cursor offset `80000`.
2. Exploit the `1527` new V0.67 relations in downstream cross-domain compositions.
3. Continue operator generalization on unseen canonical objects without reconstructing Brody or Obsidia engines.
