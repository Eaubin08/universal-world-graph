# Linguistic and semantic engine V0.17

Status: **PARTIAL**. spaCy 3.8.18 with `en_core_web_sm 3.8.0` and `fr_core_news_sm 3.8.0` produces tokens, lemmas, POS, dependency arcs, clause frames and candidate conditions. Three OpenStax sections yielded 1006 frame records and 49 V0.15 finite-pattern propositions. The parser identifies a `when` subordinate clause and a `many` quantifier in a controlled English sentence; runtime tests verify the candidate frame preserves both.

Dependency signatures exclude lexical lemmas and are grouped in the shared graph. 757 signatures are persisted; 0 reached `GENERALIZED_CANDIDATE` after repeated examples. This records reusable structural candidates, not an induced parser production or held-out accuracy. Small pipelines document news text; technical prose has observed POS/attachment errors. Statistical frames are not automatically promoted to facts. Coreference, broad French clause fidelity and semantic equivalence remain incomplete.

The legacy finite parser remains active for source propositions and prose summaries. The current summary examples are intelligible but have not been independently evaluated for fidelity; frame counts exceed reliable semantic claims. The acquisition extractor now selects `<main>` when available and suppresses navigation/search controls; source-text bodies are transient and not persisted.
