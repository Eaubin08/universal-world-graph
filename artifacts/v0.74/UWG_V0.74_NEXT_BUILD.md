# UWG V0.74 — NEXT BUILD (V0.75 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume differential queues.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.74 Baseline for V0.75
- `BASELINE_CONTRACTS=2878`
- `BASELINE_NODES=181163`
- `BASELINE_RELATIONS=154073`
- `BASELINE_TESTS_PASS=439`

## Next Priorities
1. Expand autonomous unprepared-problem exploitability & cross-domain structural transfers over `181163` canonical nodes.
2. Maintain zero full-rescan default and preserve Brody/Obsidia consumer separation.
