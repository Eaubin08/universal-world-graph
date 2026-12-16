# UWG V0.68 — NEXT BUILD (V0.69 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted cursors.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.68 Baseline for V0.69
- `BASELINE_CONTRACTS=2746`
- `BASELINE_NODES=176114`
- `BASELINE_RELATIONS=146254`
- `BASELINE_TESTS_PASS=415`
- `CURSOR_OFFSET=100000`

## Next Priorities
1. Resume massive transformation & multidirectional relational expansion beyond cursor offset `100000`.
2. Exploit the `2143` new V0.68 relations in downstream cross-domain compositions.
3. Continue mobilizing rare historical contracts without reconstructing Brody or Obsidia engines.
