"""UWG V1.27 — Focused verification of Native Cognitive Bridge UWG x Brody MEGA11,
4-Stratum On-Demand Link Qualification, Dynamic 4-Stage Organ Receipts & Honest USED_IN_REASONING Gating.
"""
from __future__ import annotations

import json
import sqlite3
import threading
import urllib.request
from pathlib import Path

import pytest

from worldgraph.brody_mega11_bridge_v127 import (
    DEFAULT_V127_LIVE_PROOF_PATH,
    STRATUM_DOCUMENTARY_REFERENCE,
    STRATUM_INDEPENDENT_PROOF,
    STRATUM_SEMANTIC_PROXIMITY,
    STRATUM_STRUCTURAL_RELATION,
    classify_relation_epistemic_stratum,
    discover_brody_mega11_runtime_v127,
    get_bridge_status_v127,
    get_corpus_epistemic_strata_audit_v127,
    qualify_relations_on_consumption_v127,
)
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.http_api import create_server
from worldgraph.obsidia_native_bridge_v120 import build_obsidia_stack_scope_v122_2
from worldgraph.runtime import RuntimeEngine


def _open_canonical_ro() -> sqlite3.Connection:
    return sqlite3.connect(f"file:{CANONICAL_DB_PATH.resolve().as_posix()}?mode=ro", uri=True)


def test_v127_runtime_discovery_readonly_no_sibling_modification():
    disc = discover_brody_mega11_runtime_v127()
    assert disc["status"] == "OK"
    assert disc["read_only"] is True
    assert disc["governance"]["kx108_authority"] == "UNCHANGED"
    assert disc["governance"]["freeze_mutations"] == "HOLD"
    assert disc["governance"]["parallel_brody_created"] is False
    assert disc["governance"]["brody_organs_copied_into_uwg"] is False
    bm = disc["brody_mega11"]
    assert bm["detected"] is True
    assert bm["sibling_repo_modified"] is False
    assert bm["key_modules"]["session_orchestrator"]["exists"] is True
    assert bm["key_modules"]["uwg_readonly_client"]["exists"] is True
    assert bm["key_modules"]["uwg_contract_consumers"]["exists"] is True


def test_v127_four_stratum_epistemic_classification_separates_laws_from_references():
    # Documentary references MUST NOT be classified as structural laws or independent proofs
    s_doc, _ = classify_relation_epistemic_stratum("DEPENDENCY", "ISOLATED_PAYLOAD_FK:memory_payload_reference_v027")
    assert s_doc == STRATUM_DOCUMENTARY_REFERENCE

    # GPU cosine / semantic proximity MUST NEVER be promoted to causality or structural law
    s_prox, _ = classify_relation_epistemic_stratum("SEMANTIC_PROXIMITY", "GPU_CANDIDATE_QUALIFIED")
    assert s_prox == STRATUM_SEMANTIC_PROXIMITY

    # True structural relation (isomorphism / contradiction)
    s_struct, _ = classify_relation_epistemic_stratum("ISOMORPHISM", "STRUCTURAL_ISOMORPHISM")
    assert s_struct == STRATUM_STRUCTURAL_RELATION

    # Independent proof (independence_assessment / anti_ouroboros_finding)
    s_proof, _ = classify_relation_epistemic_stratum("PROOF", "ISOLATED_PAYLOAD_FK:independence_assessment", "VERIFIED_INDEPENDENT")
    assert s_proof == STRATUM_INDEPENDENT_PROOF

    # Audit across full 225,412 V1.25+V1.26 pool
    cc = _open_canonical_ro()
    try:
        audit = get_corpus_epistemic_strata_audit_v127(canonical_conn=cc)
    finally:
        cc.close()
    assert audit["total_exploitable_relations_audited"] == 225412
    sc = audit["strata_counts"]
    assert sum(sc.values()) == 225412
    # Majority are documentary references (explicitly separated from acquired laws!)
    assert sc[STRATUM_DOCUMENTARY_REFERENCE] > sc[STRATUM_STRUCTURAL_RELATION]
    assert sc[STRATUM_INDEPENDENT_PROOF] > 0
    assert sc[STRATUM_SEMANTIC_PROXIMITY] > 0
    assert audit["remaining_isolated_audit"]["forced_attachment_applied"] is False
    assert audit["t28_axiology_audit"]["status"] == "AXIO_NORMATIVE_PRIMARY_GAP"


def test_v127_on_demand_qualification_triggers_regime_contradiction_on_invalid_transfer():
    cc = _open_canonical_ro()
    try:
        q_valid = qualify_relations_on_consumption_v127(
            cc,
            "What is the linear damped mechanical oscillator and electrical RLC circuit isomorphism?",
        )
        assert q_valid["status"] == "OK"
        assert q_valid["regime_contradiction_check"]["contradiction_detected"] is False
        assert len(q_valid["controlled_paths"]) >= 1
        assert len(q_valid["retained_relations"]) >= 1
        assert all(
            r["epistemic_stratum"] in (STRATUM_INDEPENDENT_PROOF, STRATUM_STRUCTURAL_RELATION)
            for r in q_valid["retained_relations"]
        )

        q_invalid = qualify_relations_on_consumption_v127(
            cc,
            "Can a damped mechanical oscillator with saturated ferromagnetic nonlinear hysteresis preserve strict mechanical energy conservation?",
        )
        assert q_invalid["regime_contradiction_check"]["contradiction_detected"] is True
        assert q_invalid["regime_contradiction_check"]["trigger_count"] >= 1
    finally:
        cc.close()


def test_v127_live_brody_mega11_proof_and_honest_used_in_reasoning_gating(tmp_path: Path):
    assert DEFAULT_V127_LIVE_PROOF_PATH.is_file(), "Run scripts/run_v127_brody_mega11_bridge.py first"
    proof = json.loads(DEFAULT_V127_LIVE_PROOF_PATH.read_text(encoding="utf-8"))
    assert proof["summary"]["all_passed"] is True
    assert proof["summary"]["passed_cases"] == 5
    assert proof["summary"]["brody_used_in_reasoning_attested_count"] == 3

    by_id = {t["case_id"]: t for t in proof["turns"]}
    # 1. Valid transfer: INSUFFICIENT_EVIDENCE -> SUCCESS on real Brody MEGA11
    t1 = by_id["T1_VALID_TRANSFER_OSCILLATOR_RLC"]
    assert t1["without_uwg"]["status"] == "INSUFFICIENT_EVIDENCE"
    assert t1["with_uwg"]["status"] == "SUCCESS"
    assert t1["used_in_reasoning_attested"] is True
    assert t1["with_uwg"]["reciprocal_signal_status"] == "RECIPROCAL_CANDIDATES_FROM_UWG_PERSISTED_RELATIONS"

    # 2. Invalid transfer + Context Shift #1: INSUFFICIENT_EVIDENCE -> CONTRADICTION_PRESERVED + GMS verified
    t2 = by_id["T2_INVALID_TRANSFER_SATURATED_CONSERVATIVE"]
    assert t2["without_uwg"]["status"] == "INSUFFICIENT_EVIDENCE"
    assert t2["with_uwg"]["status"] == "CONTRADICTION_PRESERVED"
    assert t2["used_in_reasoning_attested"] is True
    assert t2["organ_4stage_receipts"]["GMS_21D"]["status"] == "GMS_SESSION_TRANSITION_VERIFIED"
    assert "CONTRADICTION" in t2["organ_4stage_receipts"]["B7_TRANSLATOR"]["unresolved_kinds"]

    # 3. Context Shift #2 (semiconductor): INSUFFICIENT_EVIDENCE -> SUCCESS + GMS verified
    t3 = by_id["T3_CONTEXT_SHIFT_SEMICONDUCTOR_GEOPOLITICS"]
    assert t3["without_uwg"]["status"] == "INSUFFICIENT_EVIDENCE"
    assert t3["with_uwg"]["status"] == "SUCCESS"
    assert t3["used_in_reasoning_attested"] is True
    assert t3["organ_4stage_receipts"]["GMS_21D"]["status"] == "GMS_SESSION_TRANSITION_VERIFIED"

    # 4. Native preemption & 5. Honest gap: USED_IN_REASONING strictly False (no fake promotion!)
    assert by_id["T4_EPISTEMIC_CONTRADICTION_CORRELATION_CAUSALITY"]["used_in_reasoning_attested"] is False
    t5 = by_id["T5_HONEST_GAP_T28_AXIOLOGY"]
    assert t5["with_uwg"]["status"] == "INSUFFICIENT_EVIDENCE"
    assert t5["used_in_reasoning_attested"] is False

    # Verify honest zero gating when no attested proof file exists
    cc = _open_canonical_ro()
    try:
        st_empty = get_bridge_status_v127(cc, proof_path=tmp_path / "missing.json")
        assert st_empty["brody_used_in_reasoning_attested_turns"] == 0
        scope = build_obsidia_stack_scope_v122_2(cc)
        assert scope["version"] in ("1.27", "1.28", "1.29", "1.30", "1.31", "1.32", "1.33", "1.34", "1.35", "1.36", "1.37", "1.38", "1.39")
        assert scope["governance"]["brody_used_in_reasoning"] >= 3
        assert scope["counts"]["used_in_reasoning"] >= 3
    finally:
        cc.close()


def test_v127_readonly_http_endpoints():
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v127/bridge-status", timeout=120) as r:
            bs = json.loads(r.read().decode("utf-8"))
        assert bs["status"] == "OK"
        assert bs["brody_used_in_reasoning_attested_turns"] == 3
        assert bs["epistemic_strata_audit"]["total_exploitable_relations_audited"] == 225412

        with urllib.request.urlopen(
            f"http://127.0.0.1:{port}/v1/obsidia/v127/qualify-links?q=damped+oscillator+RLC+isomorphism", timeout=120
        ) as r:
            ql = json.loads(r.read().decode("utf-8"))
        assert ql["status"] == "OK"
        assert len(ql["controlled_paths"]) >= 1
    finally:
        server.shutdown()
        server.server_close()
