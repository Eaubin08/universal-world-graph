# UWG V0.80 — NEXT BUILD HANDOFF

## Baseline for V0.81
- `BASELINE_CONTRACTS=2965`
- `BASELINE_NODES=181677`
- `BASELINE_RELATIONS=159057`
- `BASELINE_TESTS_PASS=455`
- `CANONICAL_DB=data/canonical/worldgraph.sqlite3`
- `CONSOLIDATION_QUEUE=artifacts/v0.80/UWG_V0.80_CONSOLIDATION_QUEUE.json`

## Permanent Persistence Doctrine (V0.57+)
- Open and enrich `data/canonical/worldgraph.sqlite3` directly and transactionally.
- NEVER create per-version full SQLite copies in `artifacts/v0.xx/`.
- Update `data/canonical/manifest.json` and `data/canonical/revisions/`.
- Keep `KX108` authority unchanged, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`, `FIXED_ENRICHMENT_QUOTA=NONE`.
