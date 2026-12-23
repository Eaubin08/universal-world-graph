"""UWG V1.29 — Verification of Generic Transformation Engine, Multi-Hop Composition,
193 Ready & 2,928 Conditioned Patrimony Audit, Scientific Validity Separation,
Genuine SymPy+Pint Roundtrip Reciprocity, Zero Silent Defaults & Read-Only V1.29 HTTP API.
"""
from __future__ import annotations

import json
import threading
import urllib.request
from pathlib import Path

from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.generic_transformation_engine_v129 import (
    VALIDITY_ALGEBRAIC_PROPERTY,
    VALIDITY_DYNAMIC_MODEL,
    VALIDITY_STATIC_LAW,
    compose_transformations_v129,
    convert_unit_pint,
    execute_contract_v129,
)
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine
from worldgraph.v129_brody_generic_coordinator import (
    DEFAULT_V129_PROOF_PATH,
    extract_params_with_units_from_text,
    get_v129_engine_status,
    merge_session_parameters,
    resolve_and_execute_generic_v129,
)
from worldgraph.v129_patrimony_compiler import (
    get_v129_compiler_summary,
    load_compiled_contracts_v129,
)


def test_v129_patrimony_compiler_and_193_2928_honest_audits():
    summary = get_v129_compiler_summary()
    assert summary["status"] == "OK"
    assert summary["governance"]["canonical_db_mutated"] is False
    assert summary["governance"]["freeze_mutations"] == "HOLD"
    assert summary["governance"]["write_release"] == "HOLD"
    assert summary["governance"]["kx108_authority"] == "UNCHANGED"

    # Compiled generic catalog across 18 distinct scientific domains
    assert summary["compiled_executable_contracts_count"] == 20
    assert summary["compiled_domains_count"] >= 15
    assert summary["composable_chains_count"] >= 6
    assert summary["composable_cross_tree_chains_count"] >= 6

    # Full honest audit of 193 ready & 2,928 conditioned relations + 2,279 extracts
    assert summary["audit_193_ready_relations"]["total_audited"] == 193
    a193 = summary["audit_193_ready_relations"]["breakdown"]
    assert a193["COMPILED_EXECUTABLE"] >= 15
    assert a193["LOCKED_UNPARSEABLE_EXPRESSION"] > 0
    assert a193["LOCKED_NEEDS_UNITS_AND_TARGET_BINDING"] > 0

    d2928 = summary["deepened_2928_conditioned_relations"]
    assert d2928["total_audited"] == 2928
    assert d2928["STATUS::ACTIVE_GUARDRAIL_CONDITION"] >= 100
    assert d2928["STATUS::LOCKED_QUALITATIVE_CONDITION"] >= 2000

    assert summary["substantive_2279_mining"]["inspected"] == 2279


def test_v129_scientific_validity_reciprocity_units_and_zero_silent_defaults():
    contracts = load_compiled_contracts_v129()
    by_id = {c.contract_id: c for c in contracts}

    # 1. Pint non-SI unit conversion (mmol/(L*s) -> mol/(L*s)) + genuine symbolic inversion on Biochemistry
    mm = execute_contract_v129(
        by_id["uwg_c129_michaelis_menten"],
        {"V_max": (20.0, "mmol/(L*s)"), "K_m": (4.0, "mmol/L"), "S": (12.0, "mmol/L")},
    )
    assert mm["status"] == "EXECUTED_VALID"
    assert abs(mm["output_value"] - 0.015) < 1e-6
    assert mm["output_unit"] == "mol/(L*s)"
    assert mm["validity_class"] == VALIDITY_STATIC_LAW
    assert mm["reciprocity"]["genuine_symbolic_inversion"] is True
    assert mm["reciprocity"]["copied_input_value"] is False
    assert mm["reciprocity"]["reciprocal_verified"] is True
    assert mm["silent_defaults_used"] is False

    # 2. ZERO silent default parameters -> explicit ABSTAIN_MISSING_PARAMETERS
    baro = execute_contract_v129(
        by_id["uwg_c129_barometric_pressure"],
        {"P_0": (101325.0, "Pa"), "altitude": (3000.0, "m")},
    )
    assert baro["status"] == "ABSTAIN_MISSING_PARAMETERS"
    assert baro["missing_parameters"] == ["H_scale"]
    assert baro["silent_defaults_used"] is False
    assert baro["is_valid"] is False

    # 3. ALGEBRAIC_PROPERTY != DYNAMIC_MODEL (1 + G*H > 0 MUST NOT establish dynamic stability!)
    fb = execute_contract_v129(by_id["uwg_c129_feedback_closed_loop"], {"G": 3.0, "H": 0.5})
    assert fb["status"] == "EXECUTED_VALID"
    assert abs(fb["output_value"] - 1.2) < 1e-6
    assert fb["validity_class"] == VALIDITY_ALGEBRAIC_PROPERTY
    assert fb["dynamic_stability_established"] is False
    assert fb["reciprocity"]["reciprocal_verified"] is True

    # 4. Dimensional mismatch rejection via Pint
    ok_bad, _, err_bad = convert_unit_pint(10.0, "kg", "m")
    assert ok_bad is False
    assert "DIMENSIONAL_INCOMPATIBILITY" in err_bad

    # 5. Multi-hop 3-hop automatic composition (Helmholtz -> Wavelength -> Wavenumber)
    ch_ac = compose_transformations_v129(
        contracts,
        {"c_sound": (343.0, "m/s"), "A_neck": (20.0, "cm^2"), "V_cav": (4.0, "L"), "L_eff": (5.0, "cm")},
        "k_wave",
    )
    assert ch_ac["status"] == "COMPOSED_CHAIN_EXECUTED_VALID"
    assert ch_ac["hops_count"] == 3
    assert abs(ch_ac["final_value"] - 3.16227766) < 1e-5
    assert ch_ac["final_unit"] == "rad/m"
    assert ch_ac["full_chain_reciprocity_verified"] is True

    # 6. Multi-hop halted immediately when invariant/forbidden regime is triggered
    ch_bad = compose_transformations_v129(
        contracts,
        {"c_sound": (343.0, "m/s"), "A_neck": (20.0, "cm^2"), "V_cav": (4.0, "L"), "L_eff": (5.0, "cm")},
        "k_wave",
        query_context="supersonic shockwave cavity",
    )
    assert ch_bad["status"].startswith("CHAIN_HALTED_AT_HOP_1:")
    assert ch_bad["is_contradictory"] is True


def test_v129_session_parameter_extraction_and_merging():
    p = extract_params_with_units_from_text("With V_max = 20 mmol/(L*s) and A_neck = 20 cm^2 and t_C = 25")
    assert p["V_max"] == (20.0, "mmol/(L*s)")
    assert p["A_neck"] == (20.0, "cm^2")
    assert p["t_C"] == 25.0

    merged, prov = merge_session_parameters(
        "At T_K = 300 K, what is P_gas?",
        session_history=["We observed n_mol = 2.5 mol and V_gas = 50 L."],
    )
    assert merged["n_mol"] == (2.5, "mol")
    assert prov["n_mol"] == "SESSION_MEMORY_TURN_1"
    assert prov["T_K"] == "CURRENT_QUESTION"

    res = resolve_and_execute_generic_v129(
        "For this ideal gas at temperature T_K = 300 K, what is the pressure P_gas?",
        session_history=["In an ideal gas cylinder we observe n_mol = 2.5 mol and V_gas = 50 L."],
    )
    assert res is not None
    assert res["status"] == "EXECUTED_VALID"
    assert abs(res["final_value"] - 124716.93927) < 1e-2
    assert set(res["session_memory_params_used"]) == {"n_mol", "V_gas"}


def test_v129_blind_generalization_proof_and_strict_attribution_separation():
    assert DEFAULT_V129_PROOF_PATH.is_file(), "Run scripts/run_v129_generic_qualification.py first"
    proof = json.loads(DEFAULT_V129_PROOF_PATH.read_text(encoding="utf-8"))
    assert proof["status"] == "OK"
    assert proof["summary"]["blind_cases_total"] == 7
    assert proof["summary"]["blind_cases_passed"] == 7
    assert proof["summary"]["strict_execution_attribution_separated"] is True
    assert proof["summary"]["zero_silent_defaults_enforced"] is True
    assert proof["governance"]["canonical_db_mutated"] is False

    by_id = {c["case_id"]: c for c in proof["cases"]}
    # Verify strict separation of NATIVE_BRODY_EXECUTION vs UWG_GENERIC_ENGINE_EXECUTION on every case
    for cid, c in by_id.items():
        attr = c["execution_attribution"]
        assert attr["strict_separation_enforced"] is True
        assert "native_brody_execution" in attr
        assert "uwg_generic_engine_execution" in attr

    # Verify key scientific properties across brand-new domains
    assert by_id["G1_BIOCHEMISTRY_MICHAELIS_MENTEN_UNITS"]["with_uwg"]["status"] == "SUCCESS"
    assert by_id["G2_ACOUSTICS_3HOP_COMPOSITION_UNITS"]["uwg_generic_execution"]["hops_count"] == 3
    assert by_id["G3_CHEMISTRY_THERMO_3HOP_COMPOSITION_UNITS"]["uwg_generic_execution"]["hops_count"] == 3
    assert by_id["G4_BAROMETRY_MISSING_PARAM_ABSTENTION"]["with_uwg"]["status"] == "INSUFFICIENT_EVIDENCE"
    assert by_id["G5A_FEEDBACK_ALGEBRAIC_NOT_DYNAMIC_STABILITY"]["uwg_generic_execution"]["dynamic_stability_established"] is False
    assert by_id["G5B_SPECTROSCOPY_COUNTEREXAMPLE_REJECTION"]["with_uwg"]["status"] == "CONTRADICTION_PRESERVED"
    assert by_id["G5B_SPECTROSCOPY_COUNTEREXAMPLE_REJECTION"]["organ_receipts"]["WORLD_PHYSIQUE"]["status"] == "WP_NEGATIVE_TRANSFER_REJECTED"
    assert by_id["G6_SESSION_MEMORY_PROPAGATION_AND_GMS_SHIFT"]["organ_receipts"]["GMS_21D"]["status"] == "GMS_SESSION_TRANSITION_VERIFIED"


def test_v129_readonly_http_endpoints():
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v129/engine-status", timeout=300) as r:
            st = json.loads(r.read().decode("utf-8"))
        assert st["status"] == "OK"
        assert st["compiler_summary"]["compiled_executable_contracts_count"] == 20
        assert st["generalization_proof_available"] is True

        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v129/contracts?domain=biochemistry", timeout=300) as r:
            ct = json.loads(r.read().decode("utf-8"))
        assert ct["status"] == "OK"
        assert ct["count"] == 1
        assert ct["contracts"][0]["contract_id"] == "uwg_c129_michaelis_menten"

        with urllib.request.urlopen(
            f"http://127.0.0.1:{port}/v1/obsidia/v129/compose?q=Helmholtz+c_sound%3D343+m%2Fs+A_neck%3D20+cm%5E2+V_cav%3D4+L+L_eff%3D5+cm+k_wave",
            timeout=300,
        ) as r:
            cp = json.loads(r.read().decode("utf-8"))
        assert cp["status"] == "OK"
        assert cp["execution"]["status"] == "COMPOSED_CHAIN_EXECUTED_VALID"
        assert cp["execution"]["hops_count"] == 3
        assert abs(cp["execution"]["final_value"] - 3.16227766) < 1e-5
    finally:
        server.shutdown()
        server.server_close()
