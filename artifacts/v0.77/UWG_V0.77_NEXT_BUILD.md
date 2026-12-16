# UWG V0.77 — NEXT BUILD HANDOFF

## Baseline for V0.78
- `BASELINE_CONTRACTS=2929`
- `BASELINE_NODES=181667`
- `BASELINE_RELATIONS=157988`
- `BASELINE_TESTS_PASS=448`
- `CANONICAL_DB=data/canonical/worldgraph.sqlite3`
- `CONSOLIDATION_QUEUE=artifacts/v0.77/UWG_V0.77_CONSOLIDATION_QUEUE.json`

## Permanent Persistence Doctrine (V0.57+)
- Open and enrich `data/canonical/worldgraph.sqlite3` directly and transactionally.
- NEVER create per-version full SQLite copies in `artifacts/v0.xx/`.
- Update `data/canonical/manifest.json` and `data/canonical/revisions/`.
- Keep `KX108` authority unchanged, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`.
