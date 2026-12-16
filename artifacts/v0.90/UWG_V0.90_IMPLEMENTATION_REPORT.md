# UWG V0.90 — IMPLEMENTATION REPORT

- **Version**: 0.90
- **Status**: `TESTED_PASS`
- **Timestamp**: 2026-12-11T14:04:10.055374+00:00
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Total Contracts**: 3055
- **Canonical Nodes**: 208271 (`+4`)
- **Canonical Relations**: 184798 (`+8078`)
- **Pytest**: 474 passed, 1 skipped, 0 failed (`artifacts/v0.90/pytest-final.xml`)
- **Post-Pytest Canonical Isolation Verified**: True
- **Determinism Fix**: Fixed `worldgraph/capabilities.py:transverse()` (`ORDER BY updated_at DESC, rowid DESC LIMIT 2000` + chronological reversal) for `test_v04_method_transfer_retains_conditions_and_incompatibility`
- **Recovered Patrimony Newly Activated (V0.90)**: 8000 (cumulative distinct: 8140)
- **Relation Compositions & Higher-Order**: 65 compositions, 5 higher-order invariants
- **Derived Nodes (V0.90)**: 4 (`+8` multigen edges)
- **Synthetic Nodes Qualified**: 298 (dependent edges: 116, quarantine second memory: `False`)
- **Governance**: `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `per_version_sqlite_copies=0`
