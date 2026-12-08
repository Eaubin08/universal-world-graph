# UWG cognitive quality pass — V0.19

## Scope and evidence

Acquired 5,204 extracted characters from the [USGS water-cycle page](https://www.usgs.gov/special-topics/water-science-school/water-cycle) (content SHA-256 837515325115e19dc36f99fb849140a1490735703e89bc407c0da773bd3da656). The source is credited to USGS. USGS says USGS-authored information is public domain with attribution, while some embedded media may be third-party; the extractor therefore skipped figures, captions, and embedded-media attribution blocks.

The five reference atoms were reviewed separately and were never written into the graph. Exact tuple matching is a small, post-hoc check, not an independent broad assessment or proof of entailment.

## Observed cognitive output

- Propositions: 41 (23 complete candidates; 18 partial candidates).
- Held-out reference atoms: 5; exact matches: 5; scoped recall: 1.000.
- Proposition-based summary: True; summary claims recorded: 23.
- Linguistic frame nodes: 149; semantic proposition nodes: 41.
- Source-free restart recall: summary=True; proposition realization=True.

The scoped recall must not be read as overall summary fidelity: it measures only five manually selected claims from this one page. Candidate precision and expert review of the full summary remain unmeasured.

## Corrections guided by observed errors

- Reflexive concept identity no longer aborts a source run: the proposition and evidence persist, while an invalid duplicate-participant graph edge is omitted with an event.
- Figure/caption controls were leaking into the content and were excluded structurally.
- Heading normalization now preserves character offsets; nested complements preserve their clauses; object-side quantifiers no longer scope over the subject.
- Pronouns, discourse references, and subordinate clauses remain partial and are omitted from fluent summaries until resolved. Purpose clauses are no longer rendered as conditions.
- Modal can is treated as possibility rather than permission; common predicates receive grammatical realization.

## Remaining quality defects

The summary is still a sequence of propositions, not a deep chapter synthesis. Some coordinated lists lose punctuation or detail; some paraphrases omit qualifiers such as destination/temperature; the parser does not independently verify entailment. This pass exercises one hydrology page and does not establish cross-domain generality.

## Separate performance dimensions

- **Computer:** acquisition 1.051s; comprehension 69.555s.
- **Cognitive:** scoped reference recall 1.000; 41 source-attributed propositions.
- **Structural:** 149 linguistic frames and 41 proposition records.
- **Memory:** SQLite 2,330,624 bytes; persisted summary and proposition were retrieved/re-realized after restart without source bytes.

## Validation

Full suite: 157 passed, 1 skipped (60.94s); compileall passed. The full suite is a technical regression signal, not a cognitive-quality score. Multi-domain independent fidelity evaluation remains unperformed.

Source rights: [USGS copyright FAQ](https://www.usgs.gov/faqs/are-usgs-reportspublications-copyrighted).
