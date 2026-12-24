"""UWG V1.35 — Test Suite for Standalone AGY-Independent Autonomous Service,
Safe Verifiable Epistemic Learning, Contextualized Sense Resolution & Disk-Space Guard.
"""
from __future__ import annotations

import json
import os
import sqlite3
import subprocess
import sys
import threading
import urllib.request
from pathlib import Path

from worldgraph.autonomous_daemon_v135 import (
    DEFAULT_V135_PROOF_PATH,
    SingleInstanceLockV135,
    get_service_status_v135,
    run_worker_loop_v135,
)
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.http_api import create_server
from worldgraph.obsidia_native_bridge_v120 import build_obsidia_stack_scope_v122_2
from worldgraph.runtime import RuntimeEngine
from worldgraph.safe_epistemic_learning_v135 import (
    EPISTEMIC_ASSERTION,
    EPISTEMIC_ATTESTED_CAUSALITY,
    SENSE_CONTEXTUAL_IDENTITY,
    SENSE_LEXICAL_CANDIDATE,
    SENSE_MORPHOLOGICAL_CANDIDATE,
    SENSE_POLYSEMOUS_UNRESOLVED,
    contextualized_sense_search_v135,
    ingest_and_qualify_unit_v135,
    init_v135_knowledge_schema,
    rollback_correction_v135,
)

ROOT = Path(__file__).resolve().parents[1]


def test_v135_contextualized_sense_never_auto_promotes_identical_spelling(tmp_path: Path):
    conn = sqlite3.connect(str(tmp_path / "sense.sqlite3"))
    init_v135_knowledge_schema(conn)
    try:
        ingest_and_qualify_unit_v135(
            conn,
            title="Acoustic Cavity Resonance",
            domain="acoustics_engineering",
            source_text_verbatim="Standing acoustic waves in a cylindrical cavity generate sharp harmonic resonance peaks.",
            source_id="acoustics_book_1",
            v134_db_path=None,
        )
        ingest_and_qualify_unit_v135(
            conn,
            title="Nuclear Magnetic Resonance Spin Precession",
            domain="magnetic_spectroscopy",
            source_text_verbatim="Radiofrequency pulses excite nuclear spin resonance transitions in strong magnetic fields.",
            source_id="nmr_book_1",
            v134_db_path=None,
        )
        conn.commit()

        # 1. Isolated identical word across 2 domains -> POLYSEMOUS_CONTEXT_UNRESOLVED (NEVER SENSE_IDENTITY!)
        r_poly = contextualized_sense_search_v135("resonance", conn, limit=5)
        poly_labels = [m["label"] for m in r_poly["candidate_terms"]["resonance"]]
        assert SENSE_POLYSEMOUS_UNRESOLVED in poly_labels
        assert SENSE_CONTEXTUAL_IDENTITY not in poly_labels

        # 2. Isolated single-domain word without context -> LEXICAL_MATCH_CANDIDATE (NEVER SENSE_IDENTITY!)
        r_iso = contextualized_sense_search_v135("cylindrical", conn, limit=5)
        iso_labels = [m["label"] for m in r_iso["candidate_terms"]["cylindrical"]]
        assert SENSE_LEXICAL_CANDIDATE in iso_labels
        assert SENSE_CONTEXTUAL_IDENTITY not in iso_labels

        # 3. Contextualized query -> SENSE_IDENTITY_CONTEXTUALIZED
        r_ctx = contextualized_sense_search_v135(
            "acoustic cylindrical cavity harmonic resonance",
            conn,
            domain_context="acoustics_engineering",
            limit=5,
        )
        ctx_labels = [m["label"] for m in r_ctx["candidate_terms"]["resonance"]]
        assert SENSE_CONTEXTUAL_IDENTITY in ctx_labels

        # 4. Morphological variant -> MORPHOLOGICAL_CANDIDATE (NEVER SENSE_IDENTITY!)
        r_morph = contextualized_sense_search_v135("acoustical", conn, limit=5)
        morph_labels = [m["label"] for lst in r_morph["candidate_terms"].values() for m in lst]
        assert SENSE_MORPHOLOGICAL_CANDIDATE in morph_labels
        assert SENSE_CONTEXTUAL_IDENTITY not in morph_labels
    finally:
        conn.close()


def test_v135_safe_epistemic_contradiction_hold_corroboration_and_rollback(tmp_path: Path):
    conn = sqlite3.connect(str(tmp_path / "epistemic.sqlite3"))
    init_v135_knowledge_schema(conn)
    try:
        # Single-source causal claim MUST stay ASSERTION / CANDIDATE_SINGLE_SOURCE
        r1 = ingest_and_qualify_unit_v135(
            conn,
            title="Catalytic Ammonia Haber Synthesis",
            domain="industrial_catalysis",
            source_text_verbatim="Promoted iron catalyst accelerates dissociative nitrogen adsorption and generates ammonia under high pressure.",
            source_id="chem_journal_alpha_2026",
            hypotheses=["elevated pressure 150-300 bar"],
            v134_db_path=None,
        )
        assert r1["epistemic_stratum"] == EPISTEMIC_ASSERTION
        assert r1["promotion_gate"] == "CANDIDATE_SINGLE_SOURCE"
        assert r1["branch_assigned"]["branch_type"] == "NEW_TREE_PROPOSAL_FOUNDER_REVIEW"
        assert r1["branch_assigned"]["status"] == "AWAITING_FOUNDER_VALIDATION"

        # Single-source opposite claim (NO contradicts_unit_id!) -> automatic HOLD preserving BOTH versions!
        r2 = ingest_and_qualify_unit_v135(
            conn,
            title="Catalytic Ammonia Synthesis Denial",
            domain="industrial_catalysis",
            source_text_verbatim="Promoted iron catalyst never accelerates dissociative nitrogen adsorption and fails to generate ammonia under high pressure.",
            source_id="blog_skeptic_beta_2026",
            hypotheses=["elevated pressure 150-300 bar"],
            v134_db_path=None,
        )
        assert r2["unit_status"] == "ACTIVE_CONTESTED_HOLD"
        assert r2["promotion_gate"] in ("HOLD_UNDECIDABLE_CONTRADICTION", "HOLD_CONTESTED_NO_MAJORITY_TRUTH")
        assert len(r2["automatic_contradictions_detected"]) == 1
        cid = r2["automatic_contradictions_detected"][0]["contradiction_id"]
        assert r2["automatic_contradictions_detected"][0]["resolution_status"] in ("HOLD_UNDECIDABLE_BOTH_PRESERVED", "HOLD_CONTESTED_NO_MAJORITY_TRUTH")

        # Attach dependent unit to skeptical claim
        r_dep = ingest_and_qualify_unit_v135(
            conn,
            title="No-Iron Reactor Draft",
            domain="reactor_notes",
            source_text_verbatim="A tentative design draft might remove promoted iron beds from ammonia converters.",
            source_id="memo_gamma_2026",
            depends_on_unit_ids=[r2["unit_id"]],
            v134_db_path=None,
        )

        # V1.36 anti-majority rule: 2nd independent source corroborates the claim, while REFUSING majority vote without explicit refutation!
        r3_nomaj = ingest_and_qualify_unit_v135(
            conn,
            title="Independent Confirmation of Iron-Catalyzed Ammonia",
            domain="industrial_catalysis",
            source_text_verbatim="In commercial reactors, promoted iron catalysts accelerate dissociative nitrogen adsorption and generate ammonia synthesis under high pressure.",
            source_id="industrial_handbook_delta_2026",
            hypotheses=["elevated pressure 150-300 bar"],
            lineage={"institution": "Industrial_Chem_Inst", "independent_origin_attested": True},
            v134_db_path=None,
        )
        assert r3_nomaj["status"] == "CORROBORATED_BY_INDEPENDENT_SOURCE"
        assert r3_nomaj["independent_sources_count"] == 2
        assert r3_nomaj["epistemic_stratum"] == EPISTEMIC_ATTESTED_CAUSALITY
        assert r3_nomaj["majority_rule_refused"] is True

        # Explicit epistemic refutation (formal proof / retraction) performs justified reversible supersession + propagates to dependents!
        r3 = ingest_and_qualify_unit_v135(
            conn,
            title="Formal Empirical Proof of Iron-Catalyzed Ammonia",
            domain="industrial_catalysis",
            source_text_verbatim="Calorimetric bench measurements confirm promoted iron catalysts accelerate dissociative nitrogen adsorption and generate ammonia under high pressure.",
            source_id="nist_catalysis_proof_epsilon_2026",
            hypotheses=["elevated pressure 150-300 bar"],
            lineage={"institution": "Metrology_Catalysis_Lab", "independent_origin_attested": True},
            explicit_refutation={"proof_type": "FORMAL_PROOF_REFUTATION", "evidence_ref": "HABER_BENCH_CALORIMETRY_2026"},
            v134_db_path=None,
        )
        conn.commit()
        assert len(r3["contradictions_reevaluated"]) == 1
        assert r_dep["unit_id"] in r3["contradictions_reevaluated"][0]["propagated_dependents"]

        dep_st = conn.execute("SELECT status FROM v135_units WHERE unit_id=?", (r_dep["unit_id"],)).fetchone()[0]
        assert dep_st == "NEEDS_REEVALUATION_PREMISE_CHANGED"

        # Verify full reversibility via rollback!
        rb = rollback_correction_v135(conn, cid)
        conn.commit()
        assert rb["status"] == "CORRECTION_ROLLED_BACK_REVERSIBLY"
        dep_restored = conn.execute("SELECT status, promotion_gate FROM v135_units WHERE unit_id=?", (r_dep["unit_id"],)).fetchone()
        assert dep_restored[0] == "ACTIVE"
        assert dep_restored[1] == "RESTORED_BY_ROLLBACK"
    finally:
        conn.close()


def test_v135_single_instance_lock_and_low_disk_guard(tmp_path: Path, monkeypatch):
    # 1. Single-instance lock rejects concurrent acquisition by same live PID, recovers dead PID
    sdir = tmp_path / "lock_svc"
    l1 = SingleInstanceLockV135(sdir)
    ok1, _ = l1.acquire()
    assert ok1 is True
    l2 = SingleInstanceLockV135(sdir)
    ok2, msg2 = l2.acquire()
    assert ok2 is False
    assert "LOCK_ALREADY_HELD_BY_PID" in msg2
    l1.release()

    # Simulate stale dead PID lock file
    (sdir / "uwg_v135.lock").write_text(json.dumps({"pid": 9999999}), encoding="utf-8")
    l3 = SingleInstanceLockV135(sdir)
    ok3, _ = l3.acquire()
    assert ok3 is True
    assert l3.recovered_stale_pid == 9999999
    l3.release()

    # 2. Low disk-space guard pauses cleanly with ZERO writes without filling real disk
    dsvc = tmp_path / "disk_svc"
    (dsvc / "inbox").mkdir(parents=True)
    (dsvc / "inbox" / "item.json").write_text(
        json.dumps({"title": "Test Low Disk", "domain": "test_dom", "source_id": "s1", "text": "Low disk guard must pause before writing this unit."}),
        encoding="utf-8",
    )
    monkeypatch.setenv("UWG_V135_SIMULATED_FREE_DISK_GB", "3.5")
    rc = run_worker_loop_v135(state_dir=dsvc, min_free_disk_gb=10.0, poll_interval_s=0.1, once=True, v134_db_path=None)
    assert rc == 0
    st = get_service_status_v135(state_dir=dsvc)
    assert st["runtime_state"] == "PAUSED_LOW_DISK_SPACE"
    assert sum((st.get("units_by_status") or {}).values()) == 0


def test_v135_proof_artifact_and_readonly_http_endpoints():
    assert DEFAULT_V135_PROOF_PATH.is_file(), "Run scripts/run_v135_independence_proof.py first"
    raw = DEFAULT_V135_PROOF_PATH.read_text(encoding="utf-8")
    assert "C:\\Users\\" not in raw
    assert "C:/Users/" not in raw
    proof = json.loads(raw)
    assert proof["summary"]["all_proofs_passed"] is True
    assert proof["summary"]["external_ai_disabled_proven"] is True
    assert proof["summary"]["single_instance_lock_proven"] is True
    assert proof["summary"]["crash_recovery_zero_loss_zero_dup"] is True
    assert proof["summary"]["low_disk_pause_proven"] is True
    assert proof["summary"]["reversible_rollback_proven"] is True
    assert proof["summary"]["canonical_db_intact"] is True
    assert proof["four_axis_measurement"]["3_brody_consumption"]["brody_turns_passed"] == 3
    assert proof["four_axis_measurement"]["4_genuine_inference"]["genuine_inferences_verified"] == 3

    # Verify PowerShell local CLI wrapper works cleanly
    ps = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ROOT / "scripts" / "uwg_autonomous_service.ps1"), "-Action", "status"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert ps.returncode == 0
    ps_data = json.loads(ps.stdout)
    assert ps_data["version"] == "1.35"
    assert ps_data["agy_required"] is False

    # Verify read-only HTTP endpoints & Stack Obsidia scope
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    th = threading.Thread(target=server.serve_forever, daemon=True)
    th.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v135/status", timeout=60) as r:
            s35 = json.loads(r.read().decode("utf-8"))
        assert s35["status"] == "OK"
        assert s35["version"] == "1.35"
        assert s35["independence_proof_available"] is True

        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v135/journal?limit=10", timeout=60) as r:
            j35 = json.loads(r.read().decode("utf-8"))
        assert j35["status"] == "OK"
        assert j35["count"] >= 1

        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v135/search?q=graphene+supercapacitor", timeout=60) as r:
            q35 = json.loads(r.read().decode("utf-8"))
        assert q35["status"] == "OK"
        assert q35["hits_count"] >= 1

        cc = sqlite3.connect(f"file:{CANONICAL_DB_PATH.resolve().as_posix()}?mode=ro", uri=True)
        try:
            scope = build_obsidia_stack_scope_v122_2(cc)
            assert scope["version"] in ("1.35", "1.36", "1.37", "1.38", "1.39")
            assert scope["autonomous_service_v135"]["version"] == "1.35"
        finally:
            cc.close()
    finally:
        server.shutdown()
        server.server_close()
