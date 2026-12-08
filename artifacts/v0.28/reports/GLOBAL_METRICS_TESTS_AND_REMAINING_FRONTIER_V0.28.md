# Global metrics, tests and remaining frontier

{
  "candidate_db": "artifacts\\v0.28\\uwg_v028_candidate.sqlite3",
  "campaign_status_counts": {
    "PARTIAL": 3,
    "BLOCKED": 2,
    "COMPLETED_IN_SCOPE": 5
  },
  "node_count_by_kind": {
    "ARDState": 13,
    "ARSRepresentation": 13,
    "CollectiveSignal": 32,
    "ContinuumContext": 56,
    "ContinuumTransition": 28,
    "FractalStructure": 39,
    "LearnedLinguisticStructure": 4810,
    "MemoryRepresentation": 71,
    "PathMemoryRecord": 51,
    "PointCloudRecord": 97,
    "SymbolInterpretation": 152,
    "SymbolRecord": 154,
    "adaptive_acquisition": 1,
    "anti_ouroboros_finding": 2,
    "assertion": 1695,
    "canonical_structure": 8,
    "cognitive_method_experience": 385,
    "cognitive_method_step_execution": 2124,
    "cognitive_reconstruction_problem": 102,
    "concept": 2938,
    "concept_characterization_candidate": 55,
    "contextual_reference_resolution": 32,
    "doctrine_source_reference": 42,
    "dynamic_method_composition": 374,
    "dynamic_path_candidate": 977,
    "entity": 6758,
    "etymological_knowledge": 2,
    "evidence": 11269,
    "explanatory_model": 4,
    "explanatory_path_candidate": 29,
    "explanatory_path_experience": 28,
    "explanatory_problem": 2,
    "exploration": 66,
    "exploration_dimension": 30,
    "exploration_outcome": 103,
    "exploration_path": 2468,
    "exploration_step": 2138,
    "grounded_answer": 1,
    "independence_assessment": 725,
    "knowledge": 683,
    "knowledge_composition": 7,
    "knowledge_gap": 179,
    "knowledge_summary": 59,
    "knowledge_transformation": 1,
    "linguistic_analysis": 26,
    "linguistic_frame": 10776,
    "math_expression_segment": 6,
    "math_segment_result": 4,
    "mathematical_expression": 276,
    "memory_payload_canonical_v027": 6015,
    "memory_payload_reference_v027": 25817,
    "method": 314,
    "method_composition_execution": 385,
    "method_execution": 21,
    "method_experience": 16,
    "method_procedure_generalization": 1,
    "method_trajectory": 386,
    "native_answer_candidate": 28,
    "native_explanation_candidate": 2,
    "observation": 128,
    "origin": 66,
    "path": 128,
    "phenomenon": 59,
    "phenomenon_structure_candidate": 33,
    "provenance": 105,
    "scientific_acquisition_campaign": 5,
    "scientific_acquisition_job": 33,
    "semantic_knowledge_candidate": 1060,
    "semantic_proposition": 1349,
    "semantic_relation_structure_candidate": 20,
    "semantic_repetition_audit": 29,
    "source": 76,
    "source_capability": 19,
    "source_interpretation": 6,
    "structural_summary_candidate": 8,
    "structure_transformation": 1,
    "v023_campaign_evidence": 1
  },
  "edge_count": 37220,
  "sqlite_integrity_before_final_close": "ok",
  "targeted_tests_last_run": {
    "result": "61 passed, 1 skipped",
    "suite": [
      "test_v028_native_closure.py",
      "test_v027_semantic_deepening.py",
      "test_v024_scientific_campaign.py",
      "test_runtime.py"
    ]
  },
  "full_repository_tests": {
    "result": "199 passed, 1 skipped"
  },
  "final_campaign": "targeted subsystem campaign and full repository suite",
  "implemented": [
    "source-derived nested enumeration candidates",
    "passive naming candidates without identity merge",
    "context-aware condition cue scoring",
    "directed composed path in F01",
    "allowlisted symbolic math execution",
    "bounded acquisition resume and SQL-side kind filtering"
  ],
  "partial_or_blocked": [
    "F01 remains candidate, not independently scientifically verified",
    "real active-memory effect on F01 not demonstrated",
    "adaptive acquisition from F01 gap not demonstrated",
    "historical referential reconstruction remains partial",
    "scientific response evaluation corpus is small and internal",
    "memory payload compaction not performed",
    "2 acquisition jobs blocked; 3 partial"
  ],
  "interfaces": {
    "python": "exercised",
    "cli": "exercised on candidate F01",
    "http": "exercised on loopback candidate F01"
  },
  "release": "HOLD"
}

# V0.28 remaining frontier

Status labels: `IMPLEMENTED`, `EXERCISED`, `RESOLVED_IN_SCOPE`, `VERIFIED_IN_SCOPE`, `REUSED`, `PARTIAL`, `BLOCKED`, `NOT_IMPLEMENTED`, `QUALITY_NOT_EVALUATED`.

- `RESOLVED_IN_SCOPE`: the F01 graph path reaches a target anchor through two directed, source-linked candidates and a registered candidate composition.
- `VERIFIED_IN_SCOPE`: four symbolic operations passed deterministic result checks. This verifies symbolic operations, not source interpretation or scientific applicability.
- `PARTIAL`: F02 definition candidate; scientific validation; historical reference reconstruction; adaptive acquisition; experience reuse on real scientific tasks; broad novel-question evaluation.
- `BLOCKED`: two source jobs remain blocked under existing source access outcomes. Three others remain partial.
- `NOT_IMPLEMENTED`: storage replacement/compaction of duplicated historical payloads was not attempted; full native prose reconstruction and broad scientific benchmark are not complete.
- `QUALITY_NOT_EVALUATED`: independent scientific review and a broad reference-separated evaluation corpus.

The remaining path blocker is semantic candidate normalization/anchor composition for relation types beyond the exact extracted enumeration and naming patterns. Candidate extraction is bounded to explicit syntax; it does not establish a general-purpose semantic parser. Memory retrieval on F01 did not change the path or its quality. Acquisition was not shown to be triggered from the gap and then resume the same problem. Historical source bodies are not available in the candidate; propositions keep hashes and locators, and source access may be required for deeper reconstruction.

No storage reduction is claimed. V0.27 source database is preserved. `RELEASE=HOLD`.
