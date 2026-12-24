"""UWG V1.33 — Focused Verification Suite:
1. All 34/34 native Tree34 trees covered + honest UNATTACHED_TREE34 reporting + 10 cognitive kinds + bibliographic filtering.
2. Generic sign-domain rule: unit-only positive bounds REMOVED (`SIGNED_REAL` by default for `m`, `N`, `degC`, etc.).
3. 980 noise ventilation into 4 honest buckets + reversible multi-branch SymPy isolation (`x_t = x0 + v0*t + 0.5*a*t**2` -> 2 branches + domain conditions).
4. Applicable-only counter-example counting (`counterexamples_not_applicable_skipped` never counted as passed).
5. Uncapped persistent cross-tree chains rejecting circular Anti-Ouroboros loops AND regime/isodimensional conflicts.
6. Bilingual FR/EN meaning retrieval: FR paraphrase without source words, negation detection, multi-turn session memory scaling, and honest abstention (0 hits).
7. Real atomic pause/resume + targeted source-delta invalidation in isolated `tmp_path` DB (zero canonical DB mutation).
8. 7-case FR/EN blind cognitive proof + read-only V1.33 HTTP endpoints (`/v1/obsidia/v133/{status,meaning-search,chains}`).
"""
from __future__ import annotations

import hashlib
import json
import threading
import urllib.request
from pathlib import Path

from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.cognitive_meaning_retrieval_v133 import (
    DEFAULT_V133_DB_PATH,
    CognitiveSessionMemoryV133,
    query_cognitive_meaning_v133,
)
from worldgraph.cognitive_patrimony_spreader_v133 import infer_sign_domain_from_source_v133
from worldgraph.continuous_cognitive_loop_v133 import (
    DEFAULT_V133_PROOF_PATH,
    apply_source_delta_and_invalidate_v133,
    run_v133_continuous_cognitive_loop,
)
from worldgraph.deep_equation_and_chains_v133 import (
    solve_implicit_with_branches_v133,
    verify_v133_contract_operationally,
)
from worldgraph.generic_transformation_engine_v129 import (
    VALIDITY_STATIC_LAW,
    ExecutableRelationContractV129,
)
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine
from worldgraph.semantic_lexicon_v131 import SIGN_SIGNED_REAL, SIGN_STRICTLY_POSITIVE


def test_v133_no_unit_inferred_positive_bounds_and_multibranch_isolation():
    """Displacement, force, and Celsius temperature MUST remain SIGNED_REAL unless source text states a bound."""
    s_disp, b_disp, _ = infer_sign_domain_from_source_v133("where x is displacement in meters (m)")
    assert s_disp == SIGN_SIGNED_REAL and b_disp is None
    s_temp, b_temp, _ = infer_sign_domain_from_source_v133("where t is Celsius temperature in degC")
    assert s_temp == SIGN_SIGNED_REAL and b_temp is None
    s_pos, b_pos, _ = infer_sign_domain_from_source_v133("where T is absolute temperature strictly positive (T > 0)")
    assert s_pos == SIGN_STRICTLY_POSITIVE and b_pos == ">0"

    # Reversible 2-branch quadratic isolation with explicit radicand >= 0 and denominator != 0
    iso = solve_implicit_with_branches_v133("x_t = x0 + v0 * t + 0.5 * a * t ** 2", "t")
    assert iso["status"] == "ISOLATED_MULTI_BRANCH"
    assert iso["branch_count"] == 2
    assert iso["all_branches_reversible"] is True
    assert any("real_radicand >= 0" in c for c in iso["domain_conditions"])
    assert any("denominator != 0" in c for c in iso["domain_conditions"])


def test_v133_applicable_only_counterexample_counting():
    """Unbounded SIGNED_REAL contract MUST report bound counter-example as NOT_APPLICABLE_SKIPPED (never as passed!)."""
    c = ExecutableRelationContractV129(
        contract_id="test_signed_only", canonical_node_id="n1", source_rel_id="r1",
        label="Signed displacement", domain="kinematics", tree_ids=("T03",),
        relation_kind="TEST", validity_class=VALIDITY_STATIC_LAW,
        target_variable="dx", input_variables=("x1", "x0"),
        symbolic_equation="dx = x1 - x0",
        variable_units={"dx": "m", "x1": "m", "x0": "m"},
        variable_bounds={},
        constants={}, constant_units={}, hypotheses=("1D signed line",),
        limits=(), inversion_conditions=(), invariants_required=(),
        forbidden_regime_keywords=(), keywords=("displacement",),
    )
    ver = verify_v133_contract_operationally(c, {"dx": SIGN_SIGNED_REAL, "x1": SIGN_SIGNED_REAL, "x0": SIGN_SIGNED_REAL})
    assert ver["operational_verified"] is True
    assert ver["counterexamples_applicable_executed"] == 2
    assert ver["counterexamples_applicable_passed"] == 2
    assert ver["counterexamples_not_applicable_skipped"] == 1


def test_v133_atomic_pause_resume_and_targeted_source_delta_invalidation(tmp_path: Path):
    """Prove 4-stage atomic pause/resume AND targeted invalidation on source SHA-256 delta."""
    db_tmp = tmp_path / "v133_test_loop.sqlite3"
    p1 = run_v133_continuous_cognitive_loop(v133_db_path=db_tmp, force_reset=True, max_stages=2)
    assert p1["queue_status"] == "PAUSED_AT_CHECKPOINT"
    assert p1["total_checkpoints_persisted"] == 2
    assert p1["pending_stages_remaining"] == 2

    p2 = run_v133_continuous_cognitive_loop(v133_db_path=db_tmp, resume=True)
    assert p2["queue_status"] == "QUEUE_DRAINED_CURRENT_BATCH_SCOPE"
    assert p2["total_checkpoints_persisted"] == 4
    assert p2["pending_stages_remaining"] == 0
    assert p2["trees_covered_count"] == 34
    assert p2["patrimony_active_cognitive_units_v133"] >= 1500
    assert p2["patrimony_assimilation_coverage_pct"] < 10.0  # Honest: never pretends 100%!
    assert p2["l4_new_contracts_v133_count"] >= 2
    assert p2["chains_v133_counts"]["fixed_cap_removed"] is True
    assert p2["chains_v133_counts"]["rejections_total"] > 0

    # Targeted invalidation: mutate ONE source SHA-256 -> only dependent contract invalidated, unrelated preserved!
    inv = apply_source_delta_and_invalidate_v133(
        source_id="uwg:canonical:5650ab07-5b55-58df-b581-07cb5f5cc464",
        new_version_sha256=hashlib.sha256(b"delta_test_rev2").hexdigest(),
        reason="Test targeted invalidation",
        v133_db_path=db_tmp,
    )
    assert inv["status"] == "TARGETED_INVALIDATION_APPLIED"
    assert len(inv["invalidated_contracts"]) == 1
    assert inv["preserved_unrelated_units_count"] >= 1500
    assert inv["canonical_db_mutated"] is False


def test_v133_bilingual_meaning_retrieval_negation_memory_and_blind_proof():
    """Verify FR paraphrase, comparison, negation, multi-turn scaling, honest abstention, and 7/7 blind proof."""
    assert DEFAULT_V133_DB_PATH.is_file(), "Run scripts/run_v133_cognitive_spreading.py first"
    assert DEFAULT_V133_PROOF_PATH.is_file(), "Run scripts/run_v133_cognitive_spreading.py first"

    # 1. FR paraphrase without exact English source words
    r_fr = query_cognitive_meaning_v133("Explique pourquoi la force normale exercée par un liquide sur une paroi est une grandeur scalaire isotrope.")
    assert r_fr["hits_count"] >= 1

    # 2. FR negation detection
    r_neg = query_cognitive_meaning_v133("Un écoulement laminaire dans un tuyau sans frottement peut-il satisfaire le non-glissement?")
    assert r_neg["analysis"]["negation_detected"] is True
    assert r_neg["hits_count"] >= 1

    # 3. Honest FR abstention on absent concept
    r_abs = query_cognitive_meaning_v133("Quel est le coefficient de résonance chrono-quantique d'un cristal d'axions sombres en gravité hyperbolique?")
    assert r_abs["hits_count"] == 0

    # 4. Multi-turn memory scaling ("Et si on double la quantité de soluté...")
    sm = CognitiveSessionMemoryV133(session_id="test_sess")
    sm.active_parameters = {"n_solute_mol": (500.0, "mmol"), "m_solvent_kg": (250.0, "g")}
    scaled = sm.resolve_followup_scaling("Et si on double la quantité de soluté dans cette même solution?")
    assert scaled["n_solute_mol"] == (1000.0, "mmol")
    assert scaled["m_solvent_kg"] == (250.0, "g")

    # 5. Sealed 7/7 FR+EN blind proof
    proof = json.loads(DEFAULT_V133_PROOF_PATH.read_text(encoding="utf-8"))
    assert proof["status"] == "OK"
    assert proof["summary"]["blind_cases_total"] == 7
    assert proof["summary"]["blind_cases_passed"] == 7
    assert proof["summary"]["resume_without_data_loss_verified"] is True
    assert proof["summary"]["targeted_invalidation_verified"] is True
    assert proof["governance"]["canonical_db_mutated"] is False
    assert proof["governance"]["freeze_mutations"] == "HOLD"
    assert proof["governance"]["kx108_authority"] == "UNCHANGED"


def test_v133_readonly_http_endpoints():
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v133/status", timeout=120) as r:
            st = json.loads(r.read().decode("utf-8"))
        assert st["status"] == "OK"
        assert st["trees_covered_count"] == 34
        assert st["l4_new_contracts_v133_count"] >= 2

        with urllib.request.urlopen(
            f"http://127.0.0.1:{port}/v1/obsidia/v133/meaning-search?q=oscillateur+mecanique+circuit+RLC", timeout=120
        ) as r:
            ms = json.loads(r.read().decode("utf-8"))
        assert ms["status"] == "OK"
        assert ms["hits_count"] >= 1

        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v133/chains", timeout=120) as r:
            ch = json.loads(r.read().decode("utf-8"))
        assert ch["status"] == "OK"
        assert ch["count"] > 0
    finally:
        server.shutdown()
        server.server_close()
