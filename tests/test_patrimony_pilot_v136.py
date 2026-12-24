"""UWG V1.36 — Test Suite for Bounded Patrimony Backlog Feeding, 7-Slot Proposition Identity,
True Source Independence, Anti-Majority Truth Rule, Transitive Queue Re-Evaluation,
Active External Network Blocker & Native Brody SENS/GMS Honest Lock Qualification.
"""
from __future__ import annotations

import json
import socket
import sqlite3
import subprocess
import threading
import urllib.request
from pathlib import Path

from worldgraph.autonomous_daemon_v135 import (
    DEFAULT_V136_PROOF_PATH,
    get_v136_progress_report,
    run_bounded_patrimony_cycle_v136,
)
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.http_api import create_server
from worldgraph.obsidia_native_bridge_v120 import build_obsidia_stack_scope_v122_2
from worldgraph.proposition_qualification_v136 import (
    ExternalNetworkBlockedError,
    ExternalNetworkGuardV136,
    analyze_proposition_frame_v136,
    compare_proposition_frames_v136,
    extract_native_sens_gms_v136,
    resolve_canonical_backlog_node_v136,
    segment_into_contextualized_propositions_v136,
    verify_source_independence_v136,
)
from worldgraph.runtime import RuntimeEngine
from worldgraph.safe_epistemic_learning_v135 import (
    ingest_and_qualify_unit_v135,
    init_v135_knowledge_schema,
)

ROOT = Path(__file__).resolve().parents[1]


def test_v136_seven_slot_identity_and_true_source_independence():
    # 1. Quantifier & modality mismatch MUST NOT be treated as identical proposition despite >55% lexical overlap!
    f_univ = analyze_proposition_frame_v136(
        "Catalyst Rule",
        "All platinum catalysts accelerate hydrogen oxidation under ambient pressure.",
        use_native_sens_gms=False,
    )
    f_mod = analyze_proposition_frame_v136(
        "Catalyst Hypothesis",
        "Some platinum catalysts might accelerate hydrogen oxidation under ambient pressure.",
        use_native_sens_gms=False,
    )
    cmp_mod = compare_proposition_frames_v136(f_univ, f_mod)
    assert cmp_mod["relation"] == "SCOPE_OR_MODALITY_MISMATCH_CANDIDATE"

    # 2. Negation scope distinction: "without faradaic transitions" is OBJECT_MODIFIER_ABSENCE (affirmative), NOT predicate negation!
    f_obj_mod = analyze_proposition_frame_v136(
        "Graphene EDLC",
        "Porous graphene stores electrical charge electrostatically without faradaic phase transitions.",
        use_native_sens_gms=False,
    )
    assert f_obj_mod["negation_scope"] == "OBJECT_MODIFIER_ABSENCE"
    assert f_obj_mod["polarity"] == "AFFIRMATIVE"

    # 3. Verbatim copy & shared upstream lineage MUST be rejected as non-independent even with distinct source_ids!
    ind_copy = verify_source_independence_v136(
        source_id_a="journal_alpha_2026",
        text_a="Magnetic flux in a superconducting ring is quantized in integer multiples of h/2e.",
        lineage_a={},
        source_id_b="mirror_site_beta_2026",
        text_b="Magnetic flux in a superconducting ring is quantized in integer multiples of h/2e!",
        lineage_b={},
    )
    assert ind_copy["independent"] is False
    assert ind_copy["verdict"] in ("VERBATIM_COPY_REJECTED", "NEAR_VERBATIM_COPY_OR_REFORMULATION")

    ind_derived = verify_source_independence_v136(
        source_id_a="journal_alpha_2026",
        text_a="Superconducting loops quantize trapped magnetic flux strictly in integer multiples.",
        lineage_a={},
        source_id_b="textbook_summary_gamma",
        text_b="Closed superconducting rings restrict enclosed flux to discrete integer quanta.",
        lineage_b={"derived_from": "journal_alpha_2026"},
    )
    assert ind_derived["independent"] is False
    assert ind_derived["verdict"] == "DERIVED_CITATION_CHAIN_NOT_INDEPENDENT"


def test_v136_segmentation_and_bibliographic_reference_never_fact():
    # Multi-section Markdown document segments into multiple contextualized propositions
    segs = segment_into_contextualized_propositions_v136(
        title="Plasma Physics Notes",
        raw_text=(
            "# Debye Shielding\n"
            "Mobile electrons rearrange around an embedded test charge to screen electrostatic potentials beyond the Debye length. "
            "Higher electron temperature increases the Debye shielding distance in quasi-neutral plasmas.\n\n"
            "# Langmuir Oscillations\n"
            "Displaced plasma electrons oscillate collectively at the electron plasma frequency determined by electron number density.\n"
        ),
        domain="plasma_physics",
        source_id="local:plasma_notes.md",
    )
    assert len(segs) >= 3
    assert segs[0]["section_context"] == "Debye Shielding"
    assert segs[-1]["section_context"] == "Langmuir Oscillations"

    # Bibliographic reference (`allowed: false` / `doctrine_source_reference`) MUST stay PENDING_REFERENCE_UNRESOLVED!
    ref_res = resolve_canonical_backlog_node_v136(
        node_id="stub_ref_001",
        kind="doctrine_source_reference",
        payload_raw=json.dumps({"label": "Doctrinal Ref Only", "allowed": False, "domain": "physics"}),
    )
    assert ref_res["resolution"] == "PENDING_REFERENCE_UNRESOLVED"
    assert ref_res["propositions"] == []


def test_v136_native_sens_gms_honest_lock_and_active_network_blocker():
    # 1. Native FR SENS parses real PredicateUnits; EN honestly reports P4_P1_STRUCTURE_REQUIRED lock!
    fr = extract_native_sens_gms_v136("La chaleur latente de vaporisation de l'eau vaut 2257 kJ/kg à 100 °C.", language="fr")
    assert fr["native_sens_executed"] is True
    assert fr["native_gms_executed"] is True
    assert len(fr["sens_predicate_units"]) >= 1

    en = extract_native_sens_gms_v136("Cas9 endonuclease triggers double-stranded DNA cleavage.", language="en")
    assert en["native_gms_executed"] is True
    assert any("P4_P1_STRUCTURE_REQUIRED" in lk or "NO_PREDICATE_UNITS_EN" in lk for lk in en["native_locks"])

    # 2. Active socket guard genuinely blocks non-loopback sockets!
    ExternalNetworkGuardV136.install()
    try:
        blocked = False
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=1.0)
        except ExternalNetworkBlockedError:
            blocked = True
        assert blocked is True
    finally:
        ExternalNetworkGuardV136.uninstall()


def test_v136_pilot_proof_powershell_and_readonly_http():
    assert DEFAULT_V136_PROOF_PATH.is_file(), "Run scripts/run_v136_patrimony_pilot.py first"
    raw = DEFAULT_V136_PROOF_PATH.read_text(encoding="utf-8")
    assert "C:\\Users\\" not in raw
    assert "C:/Users/" not in raw
    proof = json.loads(raw)
    assert proof["summary"]["all_v136_proofs_passed"] is True
    assert proof["summary"]["active_network_guard_proven"] is True
    assert proof["summary"]["external_network_attempts_during_pilot"] == 0
    assert proof["summary"]["anti_majority_truth_proven"] is True
    assert proof["summary"]["transitive_reevaluation_proven"] is True
    assert proof["summary"]["unlimited_production_enabled"] is False
    assert proof["summary"]["canonical_db_intact"] is True
    assert proof["three_way_brody_evaluation"]["passed"] is True

    # PowerShell existing CLI + new `progress` action
    ps = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ROOT / "scripts" / "uwg_autonomous_service.ps1"), "-Action", "progress"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert ps.returncode == 0
    ps_data = json.loads(ps.stdout)
    assert ps_data["version"] == "1.36"
    assert ps_data["pilot_cycles_count"] >= 3

    # Read-only HTTP endpoint `/v1/obsidia/v136/progress` & Stack Obsidia scope
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    th = threading.Thread(target=server.serve_forever, daemon=True)
    th.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v136/progress", timeout=60) as r:
            p36 = json.loads(r.read().decode("utf-8"))
        assert p36["status"] == "OK"
        assert p36["version"] == "1.36"
        assert p36["pilot_proof_available"] is True
        assert p36["external_network_attempts_total"] == 0

        # Live real-time Stack Obsidia monitor + governed service-control check!
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v136/live-monitor", timeout=60) as r:
            lm = json.loads(r.read().decode("utf-8"))
        assert lm["status"] == "OK"
        assert lm["display_state_fr"] in ("ACTIF", "EN ATTENTE", "EN PAUSE", "ARRÊTÉ")
        assert lm["resources"]["disk_free_gb"] > 0
        assert lm["data_origin_separation"]["real_acquisitions_count"] >= 1
        assert lm["data_origin_separation"]["demo_fixtures_count"] >= 1
        assert lm["governance"]["single_service_only"] is True
        assert lm["governance"]["canonical_db_mutated"] is False
        assert lm["governance"]["kx108_authority"] == "UNCHANGED"

        # Disallowed action rejected cleanly by governed POST control endpoint
        req_bad = urllib.request.Request(
            f"http://127.0.0.1:{port}/v1/obsidia/v136/service-control",
            data=json.dumps({"action": "delete_canonical"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req_bad, timeout=30) as r:
            bad_res = json.loads(r.read().decode("utf-8"))
        assert bad_res["status"] == "REJECTED_INVALID_ACTION"

        cc = sqlite3.connect(f"file:{CANONICAL_DB_PATH.resolve().as_posix()}?mode=ro", uri=True)
        try:
            scope = build_obsidia_stack_scope_v122_2(cc)
            assert scope["version"] in ("1.36", "1.37", "1.38", "1.39")
            assert scope["patrimony_pilot_v136"]["version"] == "1.36"
        finally:
            cc.close()
    finally:
        server.shutdown()
        server.server_close()
