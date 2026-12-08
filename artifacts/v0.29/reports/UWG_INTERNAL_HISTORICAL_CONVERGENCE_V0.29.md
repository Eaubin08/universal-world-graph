# UWG V0.19 to V0.29 internal historical convergence

Status: `PARTIAL`. This is a bounded second traversal of the preserved USGS water-cycle material.

- V0.19 retains 41 propositions, 5/5 exact held-out reference matches, and a source-free restart summary.
- V0.29 retained all 41 proposition identities across the available version databases; its G1-to-G2 pass returned 41 linked candidates, including 5/5 held-out IDs. Typed relation families: {'causal': 3, 'classification': 2, 'flow': 3, 'interaction': 12, 'location': 2, 'property': 6, 'transformation': 2, 'unclassified': 11}; unclassified: 11.
- G3 operation: candidate_structure_constructed; 0 historical endpoints are explicitly typed as states; world-state transformation records: 0.
- G3 structure retained 23 G2 candidates, 23 typed relations ({'causal': 2, 'classification': 1, 'flow': 2, 'interaction': 9, 'location': 1, 'property': 6, 'transformation': 2}), including 1 definition/classification and 6 property candidates. It retained 0 explicit conditions and withheld 4 state transitions. V0.19 had 0 explicit proposition conditions.
- Same objective answer: `explanation_composed_from_candidates` with 2 premises; a new explanatory experience was persisted. Experience guidance changed ranking=True but changed the path=False; native summary retrieval returned 2 V0.19 summaries without contributing to the answer.
- Historical method records: 15; science-specific water-cycle methods: 0; broad cross-domain candidates without a scientific transfer claim: 1; compatible experience candidates returned: 10.
- Capability comparison: identities and scoped matches are retained; G2/G3 and answer paths are deepened; 2 source-free summaries are retrievable but unused by the answer; no science-specific historical method or transformation association was found.
- Held-out references remained evaluation-only. This identity comparison does not establish semantic precision, scientific truth, or generality.
- G2 relations and the G3 candidate structure remain source-attributed. No untyped endpoints were promoted to world states or simulated transitions.
- Required status: `IMPLEMENTED` for the adapters; `TESTED_PASS` for the targeted path; `MISSING_NATIVE_IMPLEMENTATION` for a science-specific method/state-transition association; `NOT_IMPLEMENTED` for independent scientific validation.

`FREEZE=HOLD`; `RELEASE=HOLD`; no push.


## Post-report consumer update (2026-12-03)

The V0.19 campaign and historical traversal were not replayed. A later UWG consumer change now supplies relevant persisted source-linked summaries to the answer composer as separate candidate contributions. Restart recall returned five such summaries for a pressure-at-depth question; the answer remained `PARTIAL`, with independent scientific quality unevaluated.
