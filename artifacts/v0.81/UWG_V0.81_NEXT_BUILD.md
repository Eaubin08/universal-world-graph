# UWG V0.81 — NEXT BUILD HANDOFF

## Baseline for V0.82
- `BASELINE_CONTRACTS=2975`
- `BASELINE_NODES=181679`
- `BASELINE_RELATIONS=159450`
- `BASELINE_TESTS_PASS=457`
- `CANONICAL_DB=data/canonical/worldgraph.sqlite3`
- `CONSOLIDATION_QUEUE=artifacts/v0.81/UWG_V0.81_CONSOLIDATION_QUEUE.json`

## Permanent Persistence Doctrine (V0.57+)
- Open and enrich `data/canonical/worldgraph.sqlite3` directly and transactionally.
- NEVER create per-version full SQLite copies in `artifacts/v0.xx/`.
- Update `data/canonical/manifest.json` and `data/canonical/revisions/`.
- Keep `KX108` authority unchanged, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`, `FIXED_ENRICHMENT_QUOTA=NONE`.
