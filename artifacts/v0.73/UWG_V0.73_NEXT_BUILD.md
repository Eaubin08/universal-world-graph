# UWG V0.73 — NEXT BUILD (V0.74 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume differential queues.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.73 Baseline for V0.74
- `BASELINE_CONTRACTS=2856`
- `BASELINE_NODES=181159`
- `BASELINE_RELATIONS=154072`
- `BASELINE_TESTS_PASS=435`

## Next Priorities
1. Expand problem-driven multi-path discovery & Obsidia consumer interfaces over the `181159` canonical nodes.
2. Deepen revision-impact differential propagation without full rescan or rebuilding Brody/Obsidia engines.
