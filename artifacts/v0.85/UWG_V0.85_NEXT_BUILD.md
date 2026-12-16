# UWG V0.85 — NEXT BUILD HANDOFF

## Baseline for V0.86
- `BASELINE_CONTRACTS=3019`
- `BASELINE_NODES=181687`
- `BASELINE_RELATIONS=159668`
- `BASELINE_TESTS_PASS=465`
- `CANONICAL_DB=data/canonical/worldgraph.sqlite3`
- `CONSOLIDATION_QUEUE=artifacts/v0.85/UWG_V0.85_CONSOLIDATION_QUEUE.json`

## Permanent Persistence Doctrine (V0.57+)
- Open and enrich `data/canonical/worldgraph.sqlite3` directly and transactionally.
- NEVER create per-version full SQLite copies in `artifacts/v0.xx/`.
- Update `data/canonical/manifest.json` and `data/canonical/revisions/`.
- Keep `KX108` authority unchanged, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`, `FIXED_ENRICHMENT_QUOTA=NONE`.
