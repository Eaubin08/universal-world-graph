# UWG V0.20 — construction and cognitive results

## Construction performed

Implemented a shared-identity proposition composition path, explicit candidate relations, candidate explanatory-model assembly, source-scoped summary composition with a loss register, and reference-gap records that leave original propositions unchanged. The V0.20 capabilities are installed in the canonical runtime. The candidate database is a copy of the V0.19 test corpus; historical source databases were not mutated.

The acquired source was [USGS Groundwater Quality](https://www.usgs.gov/water-science-school/science/groundwater-quality). Its page body was processed transiently. Reference claims were prepared in a sidecar before comprehension and were not inserted into the cognitive graph.

## Observed results

- 91 propositions from 33,343 extracted characters; 47 complete candidates and 44 partial candidates.
- 32 reference candidates; 0 automatically resolved.
- 20 claims included in the latest organized summary; 71 explicitly excluded or unresolved.
- Summary, model and loss register were found after a separate runtime restart without source bytes. This demonstrates persistence and retrieval, not independent correctness.
- A problem description selected `math.differentiate` and the checked operation result is recorded in `METHOD_EXPERIENCE_RESULTS_V0.20.json`.

## Quality observations

The observed summary still contains malformed or under-specified proposition realizations. Independent human proposition and summary scoring was not performed. Token overlap with the held-out reference set is not entailment. The main work still needed is reference resolution across distant context, better argument-role validation, explanatory model selection, and independent quality evaluation.

## Status

- Semantic composition: `IMPLEMENTED`, exercised as candidate composition.
- Contextual reference resolution: `PARTIAL`; candidates and gaps persist, no automatic resolution demonstrated.
- Organized synthesis: `PARTIAL`; source-grounded candidate claims plus a loss register, quality not independently evaluated.
- Knowledge models: `PARTIAL`; structural candidates, not scientifically validated mechanisms.
- Method selection/execution: `TESTED_PASS` for one allowlisted symbolic derivative problem.
- Source-free persistence: `TESTED_PASS` for stored summary/model/loss-register retrieval.
- Adaptive acquisition, six-domain corpus, point-cloud construction, ARS/ARD activation and break-even amortization: `NOT_DEMONSTRATED` in this pass.

`FREEZE=HOLD`, `RELEASE=HOLD`, `GIT_PUSH=FALSE`.
