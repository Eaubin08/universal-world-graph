# UWG V0.24 implementation report

Candidate: `artifacts\v0.24\uwg_v024_candidate.sqlite3`

## Implemented and exercised

- Persistent scientific source registry and resumable campaign are installed in the canonical runtime/capability registry, public API, CLI, and HTTP interface.
- Nine source pages from seven providers were staged through OS proxy transport after host and redirect checks, then passed to canonical UWG `world.query` / `content.comprehend`; no second runtime was created. Raw source bodies are excluded from this report archive.
- Campaign states: `{'COMPLETED_IN_SCOPE': 7, 'PARTIAL': 2}`; comprehension reports 75,519 characters. Source-linked records include 302 semantic proposition candidates, 338 assertions, 120 concepts, 61 knowledge records, 25 method records, 26 mathematical-expression candidates, and 16 summaries. These are candidates, not truth-verified facts.
- Semantic composition was exercised on seven source groups: five composed and two remained partial. Three new source-derived explanatory models were constructed as candidates, not scientifically validated.
- The native method engine selected and executed symbolic integration of `x`, then verified the result by differentiation. An earlier `cos(x)` attempt failed the safe symbolic-input contract and is retained as a limitation.
- Patrimony categories separate world, conceptual, methodological, experiential, epistemic-support, documentary, operational, and unclassified graph records. Candidate graph counts: 39,299 nodes and 25,076 edges; SQLite integrity `ok`.
- Full suite: 175 passed, 1 skipped.

## Partial or not exercised

No multi-chapter book synthesis, gap-triggered acquisition, independent scientific reference evaluation, post-restart reuse campaign, new fractal/multidimensional/ARS/ARD construction, or broad summary-fidelity evaluation is claimed. Two source jobs remain partial. NumPy ingestion had a contract error; the report preserves the partial status. The native summary outputs still include keyword-like summaries, which are not explanatory syntheses.

## Status

`IMPLEMENTED` for campaign/source registry and heritage classification; `TESTED_PASS` for stated tests and deterministic integration check; `PARTIAL` for V0.24 intellectual-capitalization objectives; `QUALITY_NOT_EVALUATED` for corpus-wide scientific fidelity. `RELEASE=HOLD`.
