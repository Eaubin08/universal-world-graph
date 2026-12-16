# UWG V0.86 — NEXT BUILD HANDOFF

## Baseline for V0.87
- `BASELINE_CONTRACTS=3024`
- `BASELINE_NODES=207795`
- `BASELINE_RELATIONS=176212`
- `BASELINE_TESTS_PASS=467`
- `CANONICAL_DB=data/canonical/worldgraph.sqlite3`
- `CONSOLIDATION_QUEUE=artifacts/v0.86/UWG_V0.86_CONSOLIDATION_QUEUE.json`

## Permanent Persistence & Unified Runtime Doctrine (V0.57+ / V0.86+)
- Open and enrich `data/canonical/worldgraph.sqlite3` directly and transactionally.
- `RuntimeEngine`, `CLI`, and `HTTP` resolve exclusively to `CANONICAL_DB_PATH` (`data/canonical/worldgraph.sqlite3`).
- Legacy `data/worldgraph.sqlite3` is forbidden; `WORLDGRAPH_DB` is restricted to isolated test DBs.
- NEVER create per-version full SQLite copies in `artifacts/v0.xx/`.
- Update `data/canonical/manifest.json` and `data/canonical/revisions/`.
- Keep `KX108` authority unchanged, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`, `FIXED_ENRICHMENT_QUOTA=NONE`.
