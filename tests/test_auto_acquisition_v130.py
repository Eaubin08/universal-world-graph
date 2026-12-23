"""UWG V1.30 — Verification of Automatic Law Acquisition, Safe Multi-Format Expression Reconstruction,
Independent Pint Dimensional Homogeneity Gate, Resumable Pass 1->Pass 2 Unlocking, SymPy Deduplication,
6 Novel Blind Compositions on Auto-Acquired Laws & Read-Only V1.30 HTTP API.
"""
from __future__ import annotations

import json
import threading
import urllib.request

from worldgraph.auto_qualifier_v130 import verify_pint_dimensional_homogeneity
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.continuous_acquisition_loop_v130 import (
    DEFAULT_V130_PROOF_PATH,
    get_v130_acquisition_summary,
    load_all_operational_contracts_v130,
    load_auto_compiled_contracts_v130,
)
from worldgraph.expression_reconstructor_v130 import reconstruct_expression_v130
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine


def test_v130_safe_expression_reconstructor_ambiguity_and_code_rejection():
    # 1. Code/doctest snippet MUST be rejected safely (zero eval!)
    r_code = reconstruct_expression_v130("z = symbols ( 'x y z' ) >>> init_printing ( use_unicode = True )")
    assert len(r_code) == 1
    assert r_code[0].reconstruction_status == "LOCKED"
    assert r_code[0].lock_code == "LOCK_CODE_OR_DOCTEST_NOT_LAW"

    # 2. Calculus operator MUST be locked honestly (not silently flattened)
    r_calc = reconstruct_expression_v130("ρ = lim Δ V → 0 Δ m Δ V")
    assert r_calc[0].reconstruction_status == "LOCKED"
    assert r_calc[0].lock_code == "LOCK_CALCULUS_OPERATOR_REQUIRES_ODE_SOLVER"

    # 3. Duplicated OpenStax OCR + Greek + space-subscript reconstructed cleanly
    r_ocr = reconstruct_expression_v130("p = p 0 + ρ h g , p = p 0 + ρ h g , 14")
    assert len(r_ocr) == 1
    assert r_ocr[0].ocr_dedup_cleaned is True
    assert r_ocr[0].reconstruction_status == "CLEAN_IMPLICIT_PRODUCT"
    assert r_ocr[0].lhs_symbol == "p"
    assert set(r_ocr[0].free_variables) == {"p_0", "rho", "h", "g"}

    # 4. Ambiguous bare 2-symbol OCR juxtaposition (`p = F A`) MUST preserve BOTH candidate interpretations!
    r_amb = reconstruct_expression_v130("p = F A")
    assert len(r_amb) == 1
    assert r_amb[0].reconstruction_status == "AMBIGUOUS_CANDIDATES"
    assert "p = F * A" in r_amb[0].candidate_interpretations
    assert "p = F / A" in r_amb[0].candidate_interpretations

    # 5. Chained equality splits cleanly into individual members
    r_chain = reconstruct_expression_v130("w = m g = ρ V g = ρ A h g")
    assert len(r_chain) == 3
    assert all(c.is_chained_member for c in r_chain)

    # 6. LaTeX frac & Stefan-Boltzmann `j*` normalization
    r_sb = reconstruct_expression_v130("j* = epsilon * sigma * T^4")
    assert r_sb[0].reconstruction_status == "CLEAN_EXPLICIT"
    assert r_sb[0].lhs_symbol == "j_rad"


def test_v130_independent_pint_dimensional_homogeneity_gate():
    ok_h, msg_h = verify_pint_dimensional_homogeneity(
        "p", "p_0 + rho * h * g",
        {"p": "Pa", "p_0": "Pa", "rho": "kg/m^3", "h": "m"},
        constants={"g": 9.80665},
        constant_units={"g": "m/s^2"},
    )
    assert ok_h is True and "HOMOGENEOUS" in msg_h

    # Adding pressure + length MUST fail dimensional homogeneity!
    ok_bad, msg_bad = verify_pint_dimensional_homogeneity(
        "p", "p_0 + h",
        {"p": "Pa", "p_0": "Pa", "h": "m"},
    )
    assert ok_bad is False
    assert "ADD_DIM_MISMATCH" in msg_bad

    # Dropped OCR fraction (`p = F * A` where p is Pa, F is N, A is m^2) MUST fail literal homogeneity!
    ok_ocr, msg_ocr = verify_pint_dimensional_homogeneity(
        "p", "F * A",
        {"p": "Pa", "F": "N", "A": "m^2"},
    )
    assert ok_ocr is False
    assert "DIM_MISMATCH" in msg_ocr


def test_v130_resumable_multipass_acquisition_and_dedup_progression():
    summary = get_v130_acquisition_summary()
    assert summary["status"] == "OK"
    assert summary["zero_manual_catalog_additions"] is True
    assert summary["governance"]["canonical_db_mutated"] is False
    assert summary["governance"]["freeze_mutations"] == "HOLD"
    assert summary["governance"]["kx108_authority"] == "UNCHANGED"

    pt = summary["progression_totals"]
    assert pt["expressions_discovered"] >= 1500
    assert pt["clauses_reconstructed_total"] >= 1800
    assert pt["auto_compiled_operational_new_contracts"] >= 15
    assert pt["total_operational_contracts_v129_plus_v130"] >= 35
    assert pt["composable_chains_after_v130"] > pt["composable_chains_before_v130"] + 50
    assert pt["dedup_multi_provenance_clusters"] >= 30
    assert pt["clauses_ambiguous_candidates_preserved"] >= 1
    assert pt["rejected_dimensional_or_gate"] >= 1
    assert pt["still_locked_total"] > 0  # No artificial 100% forcing!

    # Pass 2 genuinely unlocked previously blocked candidates from Pass 1!
    assert summary["pass_1_metrics"]["auto_compiled_operational_pass1"] >= 3
    assert summary["pass_2_unlock_metrics"]["requeued_locked_candidates"] >= 500
    assert summary["pass_2_unlock_metrics"]["unlocked_to_operational"] >= 50
    assert summary["pass_2_unlock_metrics"]["new_distinct_contracts_unlocked"] >= 10

    # GPU V1.23 benchmark recorded honestly
    assert summary["gpu_v123_benchmark"]["status"] == "BENCHMARKED"

    # Combined loader returns both V1.29 + V1.30 operational contracts seamlessly
    auto_only = load_auto_compiled_contracts_v130()
    combined = load_all_operational_contracts_v130()
    assert len(auto_only) == pt["auto_compiled_operational_new_contracts"]
    assert len(combined) == pt["total_operational_contracts_v129_plus_v130"]


def test_v130_blind_novel_compositions_proof_on_real_brody():
    assert DEFAULT_V130_PROOF_PATH.is_file(), "Run scripts/run_v130_auto_acquisition.py first"
    proof = json.loads(DEFAULT_V130_PROOF_PATH.read_text(encoding="utf-8"))
    assert proof["status"] == "OK"
    assert proof["summary"]["blind_cases_total"] == 6
    assert proof["summary"]["blind_cases_passed"] == 6
    assert proof["summary"]["zero_manual_catalog_additions"] is True
    assert proof["summary"]["zero_silent_defaults_enforced"] is True
    assert proof["governance"]["canonical_db_mutated"] is False

    by_id = {c["case_id"]: c for c in proof["cases"]}
    assert by_id["A1_AUTO_CELSIUS_TO_STEFAN_BOLTZMANN_RADIANCE"]["with_uwg"]["status"] == "SUCCESS"
    assert by_id["A2_AUTO_DENSITY_HYDROSTATIC_FORCE_3HOP_UNITS"]["uwg_generic_execution"]["hops_count"] == 3
    assert by_id["A3_AUTO_UWG_SPEED_TO_BRODY_KINETIC_ENERGY_2HOP"]["with_uwg"]["status"] == "SUCCESS"
    assert by_id["A4_AUTO_OHM_POWER_TO_NEPER_LEVEL_2HOP"]["with_uwg"]["status"] == "SUCCESS"
    assert by_id["A5_AUTO_CARNOT_MISSING_PARAM_ABSTENTION"]["with_uwg"]["status"] == "INSUFFICIENT_EVIDENCE"
    assert by_id["A6_AUTO_STEFAN_BOLTZMANN_DIMENSIONAL_COUNTEREXAMPLE"]["with_uwg"]["status"] == "CONTRADICTION_PRESERVED"
    assert by_id["A6_AUTO_STEFAN_BOLTZMANN_DIMENSIONAL_COUNTEREXAMPLE"]["organ_receipts"]["WORLD_PHYSIQUE"]["status"] == "WP_NEGATIVE_TRANSFER_REJECTED"


def test_v130_readonly_http_endpoints():
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v130/acquisition-status", timeout=300) as r:
            st = json.loads(r.read().decode("utf-8"))
        assert st["status"] == "OK"
        assert st["zero_manual_catalog_additions"] is True
        assert st["blind_qualification_available"] is True

        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v130/auto-laws", timeout=300) as r:
            al = json.loads(r.read().decode("utf-8"))
        assert al["status"] == "OK"
        assert al["count"] >= 15

        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v130/locked-candidates?limit=10", timeout=300) as r:
            lc = json.loads(r.read().decode("utf-8"))
        assert lc["status"] == "OK"
        assert lc["count"] == 10
    finally:
        server.shutdown()
        server.server_close()
