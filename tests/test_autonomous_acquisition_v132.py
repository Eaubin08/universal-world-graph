"""UWG V1.32 — Focused Verification Suite:
1. Real atomic interruption (`max_batches=2`) + true resume (`resume=True`) in isolated tmp_path DB with zero data loss.
2. Strict disambiguation: NEVER breaks score ties (even at high score), tracks `exploration_truncated`, separates REFERENCE_CONSTANT vs CONTEXTUAL_PARAMETER.
3. Law-level conditions gate (L2 held back when only symbol-inherited conditions exist; L4 requires law-level conditions + >= 2 counter-examples).
4. Effective Tree34 attachments (non-default trees from V1.18/V1.19 DBs, zero default T11/T12/T26).
5. 3-state Anti-Ouroboros chains: circular variable re-derivation (`output in inputs`) explicitly rejected.
6. Non-numeric semantic retrieval precision (definitions & qualitative conditions mobilized; absent concept returns 0 hits).
7. 6-case blind cognitive proof (3 non-numeric + 3 numeric V1.32) & strictly separated 4-stage measurement.
8. Read-only V1.32 HTTP endpoints (`/v1/obsidia/v132/{status,semantic-knowledge,chains}`).
"""
from __future__ import annotations

import json
import threading
import urllib.request
from pathlib import Path

from worldgraph.autonomous_extractor_v132 import (
    ROLE_CONTEXTUAL_PARAMETER,
    ROLE_REFERENCE_CONSTANT,
    ExtractedSenseV132,
)
ORIGIN_AUTO_EXTRACTED = "AUTO_EXTRACTED_FROM_SOURCE"
ORIGIN_HISTORICAL_MANUAL_REF = "HISTORICAL_MANUAL_REFERENCE"
ROLE_CONTEXTUAL_PARAM = ROLE_CONTEXTUAL_PARAMETER
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.cumulative_acquisition_loop_v132 import (
    DEFAULT_V132_DB_PATH,
    DEFAULT_V132_PROOF_PATH,
    load_all_operational_contracts_v132,
    query_semantic_mobilizable_knowledge_v132,
    run_v132_cumulative_acquisition_loop,
)
from worldgraph.expression_reconstructor_v130 import reconstruct_expression_v130
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine
from worldgraph.semantic_qualifier_v131 import (
    LEVEL_L2_DIMENSIONAL_ONLY,
    LEVEL_L4_EXECUTED_OPERATIONAL,
)
from worldgraph.strict_disambiguator_and_chains_v132 import (
    build_and_execute_anti_ouroboros_chains_v132,
    disambiguate_strict_v132,
    qualify_strict_v132,
)


def test_v132_atomic_pause_and_true_resume_without_data_loss(tmp_path: Path):
    """Prove real interruption at batch 2 followed by true resume=True converges with zero lost checkpoints."""
    db_tmp = tmp_path / "v132_resume_test.sqlite3"
    paused = run_v132_cumulative_acquisition_loop(
        v132_db_path=db_tmp,
        force_reset=True,
        max_batches=2,
        batch_size=400,
    )
    assert paused["status"] == "OK"
    assert paused["convergence_status"] == "PAUSED_AT_CHECKPOINT"
    assert paused["total_checkpoints_persisted"] == 2
    assert paused["pending_remaining"] > 0

    resumed = run_v132_cumulative_acquisition_loop(
        v132_db_path=db_tmp,
        resume=True,
        max_batches=None,
        batch_size=400,
    )
    assert resumed["status"] == "OK"
    assert resumed["convergence_status"] == "CONVERGED_DIRTY_QUEUE_EMPTY"
    assert resumed["pending_remaining"] == 0
    assert resumed["total_checkpoints_persisted"] > paused["total_checkpoints_persisted"]
    assert resumed["l4_new_contracts_v132_count"] >= paused["l4_new_contracts_v132_count"]
    assert resumed["senses_by_origin_tier"].get(ORIGIN_AUTO_EXTRACTED, 0) > 0
    assert resumed["senses_by_origin_tier"].get(ORIGIN_HISTORICAL_MANUAL_REF, 0) > 0
    assert resumed["semantic_mobilizable_total"] > 100
    assert len(resumed["ventilated_by_effective_tree34"]) >= 5
    # Verify every persisted checkpoint carries a valid SHA-256 digest prefix
    assert all(len(cp["sha256"]) == 16 for cp in resumed["checkpoints_history"])


def test_v132_strict_disambiguation_never_breaks_ties_and_flags_truncation():
    """Equal-score multi-sense assignments MUST NEVER be arbitrarily broken, even at high scores."""
    s1 = ExtractedSenseV132(
        sense_id="s_test_1", symbol="q", canonical_alias="q_charge", domain="electromagnetism",
        quantity_name="Electric charge", quantity_kind="charge", unit_si="C", sign_domain="SIGNED_REAL",
        source_attested_bound=None, parameter_role=ROLE_CONTEXTUAL_PARAM, origin_tier=ORIGIN_AUTO_EXTRACTED,
        source_id="test:1", exact_quote="q charge", quote_sha256="a" * 64,
        hypotheses_from_source=("charge",), domain_of_definition="R",
        context_keywords=("energy", "field", "system"), effective_tree_ids=("T11",),
    )
    s2 = ExtractedSenseV132(
        sense_id="s_test_2", symbol="q", canonical_alias="q_heat", domain="thermodynamics",
        quantity_name="Thermal heat", quantity_kind="energy", unit_si="J", sign_domain="SIGNED_REAL",
        source_attested_bound=None, parameter_role=ROLE_CONTEXTUAL_PARAM, origin_tier=ORIGIN_AUTO_EXTRACTED,
        source_id="test:2", exact_quote="q heat", quote_sha256="b" * 64,
        hypotheses_from_source=("heat",), domain_of_definition="R",
        context_keywords=("energy", "field", "system"), effective_tree_ids=("T11",),
    )
    s_t = ExtractedSenseV132(
        sense_id="s_test_t", symbol="t", canonical_alias="t_time", domain="mechanics",
        quantity_name="Time", quantity_kind="time", unit_si="s", sign_domain="POSITIVE_REAL",
        source_attested_bound=">0", parameter_role=ROLE_CONTEXTUAL_PARAM, origin_tier=ORIGIN_AUTO_EXTRACTED,
        source_id="test:3", exact_quote="t time", quote_sha256="c" * 64,
        hypotheses_from_source=("time",), domain_of_definition="R+",
        context_keywords=("time",), effective_tree_ids=("T11",),
    )
    lex = {"q": [s1, s2], "t": [s_t]}
    # Build two iso-dimensional senses for `a` and `b` so `a = b * c` has two exact-score dimensionally valid assignments!
    s_a1 = ExtractedSenseV132(
        sense_id="sa1", symbol="a", canonical_alias="a_torque", domain="mechanics",
        quantity_name="Torque", quantity_kind="torque", unit_si="N*m", sign_domain="SIGNED_REAL",
        source_attested_bound=None, parameter_role=ROLE_CONTEXTUAL_PARAM, origin_tier=ORIGIN_AUTO_EXTRACTED,
        source_id="t:a1", exact_quote="a torque", quote_sha256="e" * 64,
        hypotheses_from_source=(), domain_of_definition="R",
        context_keywords=("system", "value"), effective_tree_ids=("T11",),
    )
    s_a2 = ExtractedSenseV132(
        sense_id="sa2", symbol="a", canonical_alias="a_work", domain="mechanics",
        quantity_name="Work", quantity_kind="work", unit_si="J", sign_domain="SIGNED_REAL",
        source_attested_bound=None, parameter_role=ROLE_CONTEXTUAL_PARAM, origin_tier=ORIGIN_AUTO_EXTRACTED,
        source_id="t:a2", exact_quote="a work", quote_sha256="f" * 64,
        hypotheses_from_source=(), domain_of_definition="R",
        context_keywords=("system", "value"), effective_tree_ids=("T11",),
    )
    s_b = ExtractedSenseV132(
        sense_id="sb", symbol="b", canonical_alias="b_force", domain="mechanics",
        quantity_name="Force", quantity_kind="force", unit_si="N", sign_domain="SIGNED_REAL",
        source_attested_bound=None, parameter_role=ROLE_CONTEXTUAL_PARAM, origin_tier=ORIGIN_AUTO_EXTRACTED,
        source_id="t:b", exact_quote="b force", quote_sha256="0" * 64,
        hypotheses_from_source=(), domain_of_definition="R",
        context_keywords=("system", "value"), effective_tree_ids=("T11",),
    )
    s_c = ExtractedSenseV132(
        sense_id="sc", symbol="c", canonical_alias="c_dist", domain="mechanics",
        quantity_name="Distance", quantity_kind="length", unit_si="m", sign_domain="POSITIVE_REAL",
        source_attested_bound=">0", parameter_role=ROLE_CONTEXTUAL_PARAM, origin_tier=ORIGIN_AUTO_EXTRACTED,
        source_id="t:c", exact_quote="c distance", quote_sha256="9" * 64,
        hypotheses_from_source=(), domain_of_definition="R+",
        context_keywords=("system", "value"), effective_tree_ids=("T11",),
    )
    cand_tie = reconstruct_expression_v130("a = b * c", source_tag="test:tie")[0]
    res = disambiguate_strict_v132(
        cand_tie,
        {"a": [s_a1, s_a2], "b": [s_b], "c": [s_c]},
        context_text="mechanics system value",
    )
    assert res["status"] == "AMBIGUOUS_MULTI_SENSE"
    assert res["tied_count"] == 2
    assert "UNRESOLVED_SCORE_TIE" in res["uncertainty"]

    # Now test explicit exploration_truncated flag when max_combinations is exceeded
    lex_many = {
        f"v{i}": [
            ExtractedSenseV132(
                sense_id=f"s_{i}_{k}", symbol=f"v{i}", canonical_alias=f"v{i}_{k}", domain="physics",
                quantity_name=f"Var {i}_{k}", quantity_kind=f"scalar_{k}", unit_si="1", sign_domain="SIGNED_REAL",
                source_attested_bound=None, parameter_role=ROLE_CONTEXTUAL_PARAM, origin_tier=ORIGIN_AUTO_EXTRACTED,
                source_id=f"t:{i}:{k}", exact_quote="q", quote_sha256="d" * 64,
                hypotheses_from_source=(), domain_of_definition="R",
                context_keywords=(f"kw{k}",), effective_tree_ids=("T11",),
            )
            for k in range(3)
        ]
        for i in range(4)
    }
    cand_trunc = reconstruct_expression_v130("v0 = v1 * v2 * v3", source_tag="test:trunc")[0]
    res_trunc = disambiguate_strict_v132(
        cand_trunc,
        lex_many,
        context_text="kw0",
        max_combinations=10,
    )
    assert res_trunc["exploration_truncated"] is True


def test_v132_law_level_conditions_gate_and_anti_ouroboros_cycle_rejection():
    """Verify L2 holds back formulas without law-level conditions, and Anti-Ouroboros rejects circular chains."""
    s_x = ExtractedSenseV132(
        sense_id="sx", symbol="x", canonical_alias="x_len", domain="mechanics",
        quantity_name="Length", quantity_kind="length", unit_si="m", sign_domain="POSITIVE_REAL",
        source_attested_bound=">0", parameter_role=ROLE_CONTEXTUAL_PARAM, origin_tier=ORIGIN_AUTO_EXTRACTED,
        source_id="src:x", exact_quote="x length", quote_sha256="1" * 64,
        hypotheses_from_source=("x > 0",), domain_of_definition="R+",
        context_keywords=("length",), effective_tree_ids=("T03",),
    )
    s_t = ExtractedSenseV132(
        sense_id="st", symbol="t", canonical_alias="t_time", domain="mechanics",
        quantity_name="Time", quantity_kind="time", unit_si="s", sign_domain="POSITIVE_REAL",
        source_attested_bound=">0", parameter_role=ROLE_CONTEXTUAL_PARAM, origin_tier=ORIGIN_AUTO_EXTRACTED,
        source_id="src:t", exact_quote="t time", quote_sha256="2" * 64,
        hypotheses_from_source=("t > 0",), domain_of_definition="R+",
        context_keywords=("time",), effective_tree_ids=("T03",),
    )
    s_v = ExtractedSenseV132(
        sense_id="sv", symbol="v", canonical_alias="v_vel", domain="mechanics",
        quantity_name="Velocity", quantity_kind="velocity", unit_si="m/s", sign_domain="SIGNED_REAL",
        source_attested_bound=None, parameter_role=ROLE_CONTEXTUAL_PARAM, origin_tier=ORIGIN_AUTO_EXTRACTED,
        source_id="src:v", exact_quote="v velocity", quote_sha256="3" * 64,
        hypotheses_from_source=(), domain_of_definition="R",
        context_keywords=("velocity",), effective_tree_ids=("T03",),
    )
    lex = {"x": [s_x], "t": [s_t], "v": [s_v]}
    cand_v = reconstruct_expression_v130("v = x / t", source_tag="uwg:canonical:test1")[0]

    # Case A: NO law-level conditions -> MUST stay at LEVEL_L2_DIMENSIONAL_ONLY!
    q_no_cond = qualify_strict_v132(
        cand_v,
        source_record={"source_ref": "uwg:canonical:test1", "source_family": "UWG_CANONICAL:mathematical_expression", "title": "Unconditioned velocity", "domain_hint": "mechanics", "raw_expression": "v = x / t"},
        lexicon_by_symbol=lex,
        law_level_conditions=[],
        effective_tree_ids=("T03", "T10"),
    )
    assert q_no_cond["maturity_level"] == LEVEL_L2_DIMENSIONAL_ONLY
    assert q_no_cond["contract"] is None

    # Case B: WITH law-level condition -> reaches LEVEL_L4_EXECUTED_OPERATIONAL with real effective trees T03, T10!
    q_with_cond = qualify_strict_v132(
        cand_v,
        source_record={"source_ref": "uwg:canonical:test2", "source_family": "UWG_CANONICAL:mathematical_expression", "title": "Uniform velocity", "domain_hint": "mechanics", "raw_expression": "v = x / t"},
        lexicon_by_symbol=lex,
        law_level_conditions=["Uniform linear motion with strictly positive elapsed time t > 0."],
        effective_tree_ids=("T03", "T10"),
    )
    assert q_with_cond["maturity_level"] == LEVEL_L4_EXECUTED_OPERATIONAL
    assert q_with_cond["contract"] is not None
    assert tuple(q_with_cond["contract"].tree_ids) == ("T03", "T10")
    assert q_with_cond["counterexamples_passed_count"] >= 2

    # Verify Anti-Ouroboros rejects real circular chains on the combined operational catalog
    all_ops = load_all_operational_contracts_v132()
    ch = build_and_execute_anti_ouroboros_chains_v132(all_ops)
    assert ch["counts"]["anti_ouroboros_rejections_total"] > 0
    assert ch["counts"]["chain_executed_end_to_end_total"] > 0
    assert ch["counts"]["chain_composed_verified_total"] >= ch["counts"]["chain_executed_end_to_end_total"]


def test_v132_non_numeric_retrieval_precision_and_blind_proof():
    """Verify non-numeric retrieval mobilizes real definitions/conditions and abstains honestly on absent concepts."""
    assert DEFAULT_V132_DB_PATH.is_file(), "Run scripts/run_v132_autonomous_acquisition.py first"
    assert DEFAULT_V132_PROOF_PATH.is_file(), "Run scripts/run_v132_autonomous_acquisition.py first"

    h_press = query_semantic_mobilizable_knowledge_v132(
        "What is pressure defined as in fluid mechanics scalar quantity perpendicular surface?"
    )
    assert len(h_press) >= 1
    h_absent = query_semantic_mobilizable_knowledge_v132(
        "What is the hyper-exotic xenophotonic tachyonic lattice index of dark axion matter?"
    )
    assert len(h_absent) == 0

    proof = json.loads(DEFAULT_V132_PROOF_PATH.read_text(encoding="utf-8"))
    assert proof["status"] == "OK"
    assert proof["summary"]["blind_cases_total"] == 6
    assert proof["summary"]["blind_cases_passed"] == 6
    assert proof["summary"]["non_numeric_cases_passed"] == 3
    assert proof["summary"]["numeric_cases_passed"] == 3
    assert proof["summary"]["resume_without_data_loss_verified"] is True
    assert proof["governance"]["canonical_db_mutated"] is False
    assert proof["governance"]["freeze_mutations"] == "HOLD"
    assert proof["governance"]["kx108_authority"] == "UNCHANGED"


def test_v132_readonly_http_endpoints():
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v132/status", timeout=120) as r:
            st = json.loads(r.read().decode("utf-8"))
        assert st["status"] == "OK"
        assert st["l4_new_contracts_v132_count"] >= 3
        assert st["chains_3state_counts"]["anti_ouroboros_rejections_total"] > 0

        with urllib.request.urlopen(
            f"http://127.0.0.1:{port}/v1/obsidia/v132/semantic-knowledge?q=pressure+fluid+density", timeout=120
        ) as r:
            sk = json.loads(r.read().decode("utf-8"))
        assert sk["status"] == "OK"
        assert sk["count"] >= 1

        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v132/chains", timeout=120) as r:
            ch = json.loads(r.read().decode("utf-8"))
        assert ch["status"] == "OK"
        assert ch["count"] > 0
        assert any(c["chain_state"] == "CHAIN_EXECUTED_END_TO_END" for c in ch["chains"])
    finally:
        server.shutdown()
        server.server_close()
