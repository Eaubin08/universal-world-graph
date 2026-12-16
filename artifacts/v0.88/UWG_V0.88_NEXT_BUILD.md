# UWG V0.88 — NEXT BUILD HANDOFF

## Baseline for V0.89
- `BASELINE_CONTRACTS=3040`
- `BASELINE_NODES=208262`
- `BASELINE_RELATIONS=176560`
- `BASELINE_TESTS_PASS=471`
- `CANONICAL_DB=data/canonical/worldgraph.sqlite3`
- `CONSOLIDATION_QUEUE=artifacts/v0.88/UWG_V0.88_CONSOLIDATION_QUEUE.json`

## Permanent Persistence & Unified Runtime Doctrine (V0.57+ / V0.86+)
- Open and enrich `data/canonical/worldgraph.sqlite3` directly and transactionally.
- `RuntimeEngine`, `CLI`, and `HTTP` resolve exclusively to `CANONICAL_DB_PATH` (`data/canonical/worldgraph.sqlite3`).
- Legacy `data/worldgraph.sqlite3` is forbidden; pytest calls without explicit DB path are isolated to `:memory:`.
- NEVER create per-version full SQLite copies in `artifacts/v0.xx/`.
- Update `data/canonical/manifest.json` and `data/canonical/revisions/`.
- Keep `KX108` authority unchanged, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`, `FIXED_ENRICHMENT_QUOTA=NONE`, `FIXED_DERIVED_NODE_QUOTA=NONE`.
