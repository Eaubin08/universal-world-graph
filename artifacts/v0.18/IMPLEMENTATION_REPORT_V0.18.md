# UWG V0.18 — Implementation report

## Status

`IMPLEMENTED` for donor grammar adapters, shared-memory candidate integration, bounded method selection/composition, execution experience, and non-destructive historical consolidation. `PARTIAL` for broad scientific synthesis, dynamic grammar generalization, adaptive deep acquisition, independent fidelity assessment, and full capability convergence. `FREEZE=HOLD`, `RELEASE=HOLD`.

## Changes

- Recovered FR/EN grammar modules are adapted under `worldgraph/_donor_grammar`; source projects and runtimes remain untouched. spaCy, recovered grammar, and UWG finite patterns contribute candidates to one composition path.
- Added shared-graph method selection, bounded allowlisted method composition, and experience records. Selection is advisory; execution remains allowlisted.
- Added UWG-owned candidate adapters for multiscale links, symbolic/temporal relations, and distinct-actor route signals. Rejected links do not delete memory; signals do not affect truth.
- Built `historical_memory_candidate.sqlite3` from eight representative historical UWG databases. Exact duplicate IDs were skipped; identity conflicts and same-label candidates were preserved for review.

## Evidence

Focused tests and runtime traces are reported in `FINAL_TEST_RESULTS_V0.18.md`, `FUNCTIONAL_EXECUTION_TRACES_V0.18.json`, and the other V0.18 artifacts. The full suite's latest result must be read from the final test report.

## Risks and limits

The donor grammar repository showed no license file at the referenced commit. Local adaptation was explicitly authorized, but public release remains on hold pending provenance/licensing review. The grammars are bounded deterministic parsers, not general-language understanding. Historical summaries and labels were not independently human-rated.
