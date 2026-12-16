# UWG V0.78 — NEXT BUILD HANDOFF

## Baseline for V0.79
- `BASELINE_CONTRACTS=2942`
- `BASELINE_NODES=181670`
- `BASELINE_RELATIONS=158383`
- `BASELINE_TESTS_PASS=451`
- `CANONICAL_DB=data/canonical/worldgraph.sqlite3`
- `CONSOLIDATION_QUEUE=artifacts/v0.78/UWG_V0.78_CONSOLIDATION_QUEUE.json`

## Permanent Persistence Doctrine (V0.57+)
- Open and enrich `data/canonical/worldgraph.sqlite3` directly and transactionally.
- NEVER create per-version full SQLite copies in `artifacts/v0.xx/`.
- Update `data/canonical/manifest.json` and `data/canonical/revisions/`.
- Keep `KX108` authority unchanged, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`.
