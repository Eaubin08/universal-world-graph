# UWG V0.79 — NEXT BUILD HANDOFF

## Baseline for V0.80
- `BASELINE_CONTRACTS=2952`
- `BASELINE_NODES=181675`
- `BASELINE_RELATIONS=158801`
- `BASELINE_TESTS_PASS=453`
- `CANONICAL_DB=data/canonical/worldgraph.sqlite3`
- `CONSOLIDATION_QUEUE=artifacts/v0.79/UWG_V0.79_CONSOLIDATION_QUEUE.json`

## Permanent Persistence Doctrine (V0.57+)
- Open and enrich `data/canonical/worldgraph.sqlite3` directly and transactionally.
- NEVER create per-version full SQLite copies in `artifacts/v0.xx/`.
- Update `data/canonical/manifest.json` and `data/canonical/revisions/`.
- Keep `KX108` authority unchanged, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`.
