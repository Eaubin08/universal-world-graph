"""UWG V1.31 — Verification of 7-Cause Locked Clause Inventory, Automatically Extracted Multi-Sense
Semantic & Dimensional Lexicon (NO global merging, NO artificial >0 bounds), 4-Level Maturity Separation
(L1/L2/L3/L4), Signed Negative Variables, Anti-Abusive-Analogy Recusal & Read-Only V1.31 HTTP API.
"""
from __future__ import annotations

import json
import threading
import urllib.request

from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.expression_reconstructor_v130 import reconstruct_expression_v130
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine
from worldgraph.semantic_acquisition_loop_v131 import (
    DEFAULT_V131_PROOF_PATH,
    get_v131_semantic_acquisition_summary,
    load_all_operational_contracts_v131,
    load_l4_operational_contracts_v131,
)
from worldgraph.semantic_lexicon_v131 import (
    SIGN_SIGNED_REAL,
    inventory_v130_locked_clauses_v131,
    load_lexicon_by_symbol_v131,
)
from worldgraph.semantic_qualifier_v131 import (
    LEVEL_L2_DIMENSIONAL_ONLY,
    check_chain_hop_validity_v131,
    qualify_via_extracted_lexicon_v131,
)


def test_v131_locked_inventory_7_causes_and_multi_sense_lexicon():
    inv = inventory_v130_locked_clauses_v131()
    assert inv["status"] == "OK"
    assert inv["v130_locked_clauses_total"] == 2029
    causes = inv["by_root_cause"]
    for c in ("EXPRESSION", "UNITE", "SYMBOLE_AMBIGU", "VARIABLE_CIBLE", "CONDITIONS", "PROVENANCE", "INCOMPATIBILITE"):
        assert c in causes
        assert causes[c]["count"] >= 1
    assert sum(v["count"] for v in causes.values()) == inv["v130_all_non_operational_clauses_total"]

    # Verify multi-sense symbols are NEVER merged globally!
    lex = load_lexicon_by_symbol_v131()
    # `v` has BOTH velocity (m/s, SIGNED_REAL) AND specific volume (m^3/kg, STRICTLY_POSITIVE)
    v_units = {s.unit_si for s in lex.get("v", [])}
    assert "m/s" in v_units and "m^3/kg" in v_units
    # `n` has BOTH moles (mol) AND number density (1/m^3)
    n_units = {s.unit_si for s in lex.get("n", [])}
    assert "mol" in n_units and "1/m^3" in n_units
    # `sigma` has BOTH Stefan-Boltzmann (W/(m^2*K^4)) AND surface charge density (C/m^2, SIGNED_REAL)
    sig_units = {s.unit_si for s in lex.get("sigma", [])}
    assert "W/(m^2*K^4)" in sig_units and "C/m^2" in sig_units
    assert any(s.sign_domain == SIGN_SIGNED_REAL and s.source_attested_bound == "" for s in lex.get("sigma", []))


def test_v131_dimensional_consistency_never_promoted_without_conditions_and_anti_analogy():
    lex = load_lexicon_by_symbol_v131()
    # Unconditioned power ratio (`P1 = ln(P_1 / P_2)`) is Pint-homogeneous yet MUST stay strictly at L2!
    cands = reconstruct_expression_v130("P1 = ln(P_1 / P_2)", source_tag="test_l2_only")
    res = qualify_via_extracted_lexicon_v131(
        cands[0],
        source_record={"domain": "signal_metrology", "title": "Unconditioned ratio", "conditions_unverified": True},
        lexicon_by_symbol=lex,
        require_corroborated_conditions=True,
    )
    assert res["maturity_level"] == LEVEL_L2_DIMENSIONAL_ONLY
    assert res["contract"] is None
    assert res["lock_code"] == "LOCK_MISSING_PHYSICAL_CONDITIONS"

    # Torque (N*m) -> Energy (J) MUST be recused as an abusive iso-dimensional analogy!
    all_ops = load_all_operational_contracts_v131()
    torque_c = next(c for c in all_ops if c.target_variable == "tau_torque")
    energy_c = next(c for c in all_ops if c.target_variable == "E_kin")
    # Even if someone tried to link N*m into a J variable, check_chain_hop_validity_v131 recuses it!
    from dataclasses import replace
    fake_downstream = replace(energy_c, input_variables=("tau_torque",), variable_units={"E_kin": "J", "tau_torque": "J"})
    ok_h, reason_h = check_chain_hop_validity_v131(torque_c, fake_downstream)
    assert ok_h is False
    assert "ANALOGY_ABUSE_RECUSED" in reason_h


def test_v131_semantic_acquisition_progression_and_signed_l4_contracts():
    summary = get_v131_semantic_acquisition_summary()
    assert summary["status"] == "OK"
    assert summary["governance"]["canonical_db_mutated"] is False
    assert summary["governance"]["artificial_positive_bounds_forbidden"] is True
    assert summary["governance"]["dimensional_consistency_never_promoted_without_conditions"] is True

    pt = summary["progression_totals"]
    assert pt["l4_new_or_upgraded_operational_contracts_v131"] >= 10
    assert pt["l4_contracts_with_signed_real_variables"] >= 5
    assert pt["l2_dimensional_only_not_promoted"] >= 10
    assert pt["disambiguated_multi_sense_symbols_count"] >= 5
    assert pt["valid_composable_chains_total"] >= 100
    assert pt["recused_abusive_analogies_count"] >= 2

    l4_list = load_l4_operational_contracts_v131()
    assert len(l4_list) == pt["l4_new_or_upgraded_operational_contracts_v131"]


def test_v131_blind_semantic_qualification_proof():
    assert DEFAULT_V131_PROOF_PATH.is_file(), "Run scripts/run_v131_semantic_acquisition.py first"
    proof = json.loads(DEFAULT_V131_PROOF_PATH.read_text(encoding="utf-8"))
    assert proof["status"] == "OK"
    assert proof["summary"]["blind_cases_total"] == 6
    assert proof["summary"]["blind_cases_passed"] == 6
    assert proof["summary"]["signed_negative_variables_verified"] is True
    assert proof["summary"]["dimensional_consistency_never_promoted_without_conditions"] is True
    assert proof["summary"]["abusive_analogies_recused"] is True

    by_id = {c["case_id"]: c for c in proof["cases"]}
    assert by_id["S1_SIGNED_NEGATIVE_DECELERATION_KINEMATICS"]["uwg_generic_execution"]["final_value"] == -12.0
    assert by_id["S2_MULTI_SENSE_DISAMBIGUATION_SIGNED_CHARGE_DENSITY"]["uwg_generic_execution"]["final_value"] == -0.2
    assert by_id["S3_V131_2HOP_FLUID_MASS_TO_SIGNED_MOMENTUM"]["uwg_generic_execution"]["final_value"] == -720.0
    assert by_id["S4_INCOMPATIBLE_UNITS_CHARGE_REJECTION"]["with_uwg"]["status"] == "CONTRADICTION_PRESERVED"
    assert by_id["S5_MISSING_CONDITIONS_L2_NOT_PROMOTED"]["with_uwg"]["status"] == "INSUFFICIENT_EVIDENCE"
    assert by_id["S6_ABUSIVE_ISODIMENSIONAL_ANALOGY_TORQUE_VS_ENERGY"]["with_uwg"]["status"] == "CONTRADICTION_PRESERVED"


def test_v131_readonly_http_endpoints():
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v131/semantic-status", timeout=300) as r:
            st = json.loads(r.read().decode("utf-8"))
        assert st["status"] == "OK"
        assert st["blind_qualification_available"] is True

        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v131/lexicon?symbol=v", timeout=300) as r:
            lx = json.loads(r.read().decode("utf-8"))
        assert lx["status"] == "OK"
        assert lx["global_symbol_merging_forbidden"] is True
        assert lx["count"] >= 2

        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v131/locked-inventory", timeout=300) as r:
            iv = json.loads(r.read().decode("utf-8"))
        assert iv["status"] == "OK"
        assert iv["v130_locked_clauses_total"] == 2029
    finally:
        server.shutdown()
        server.server_close()
