from __future__ import annotations

import json
import sqlite3
import threading
import urllib.request

from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.consumer_release_v109 import READ_ONLY_GET_PATHS
from worldgraph.http_api import create_server
from worldgraph.multidimensional_spreading_v125 import (
    DEFAULT_V125_DB_PATH,
    TYPED_RELATION_FAMILIES_V125,
)
from worldgraph.runtime import RuntimeEngine
from worldgraph.spreading_contracts_v125 import (
    export_organ_packets_v125,
    get_spreading_summary_v125,
    query_controlled_paths_v125,
    query_typed_relations_v125,
    run_unseen_questions_ablation_v125,
)


def test_v125_derived_layer_12_relation_types_and_anti_ouroboros() -> None:
    assert DEFAULT_V125_DB_PATH.is_file(), "Run scripts/run_v125_multidimensional_spreading.py first"
    summary = get_spreading_summary_v125()
    assert summary["status"] == "OK"
    assert summary["version"] == "1.25"

    gov = summary["governance"]
    assert gov["freeze_mutations"] == "HOLD"
    assert gov["write_release"] == "HOLD"
    assert gov["kx108_authority"] == "UNCHANGED"
    assert gov["canonical_db_read_only"] is True
    assert gov["correlation_never_promoted_to_causality"] is True
    assert gov["brody_used_in_reasoning"] == 0
    assert gov["mega11_attestation_status"] == "PENDING_MEGA11_ATTESTATION"

    ba = summary["before_after_enrichment"]
    assert ba["canonical_nodes_audited"] == 208346
    assert ba["canonical_edges_audited"] == 208797
    assert ba["p1_connected_trees_before_v124"] == 6
    assert ba["p1_connected_trees_after_v125"] >= 30
    assert ba["p1_trees_added_count"] >= 24
    # T28 remains honestly unconnected (0 substantive objects, zero fabrication)
    assert "T28" in ba["p1_unconnected_trees_remaining"]

    # All 12 typed relation families must be present and non-zero
    by_type = ba["typed_relations_by_type"]
    for fam in TYPED_RELATION_FAMILIES_V125:
        assert fam in by_type and by_type[fam] > 0, f"Missing or zero typed relation family: {fam}"

    assert ba["typed_relations_total"] >= 30000
    assert ba["typed_relations_cross_tree"] >= 1000
    assert ba["contradictions_detected"] >= 5
    assert ba["anti_ouroboros_rejections"] >= 100
    assert ba["controlled_multihop_paths"] >= 20
    assert ba["isolated_nodes_newly_connected_in_v125_derived"] >= 100

    # All 98 sub-domains classified honestly into 3 distinct tiers
    sub98 = ba["subdomains_98_qualification"]
    assert sub98["total"] == 98
    assert sub98["VALIDATED_INDEPENDENT_SOURCE"] > 0
    assert sub98["CORROBORATED"] > 0
    assert sub98["CANDIDATE"] > 0

    # 18 uncompiled trees handoff explicitly preserved
    assert len(summary["uncompiled_18_trees_handoff"]) == 18

    # GPU ComputeBackend V1.23 receipts present with independent exact qualification
    gpu_ops = {g["op_name"]: g for g in summary["gpu_compute_receipts"]}
    assert "batch_cosine_similarity_multitree_spreading" in gpu_ops
    assert "spmv_csr_spreading_centrality" in gpu_ops
    assert gpu_ops["batch_cosine_similarity_multitree_spreading"]["candidates_generated"] > 0
    assert gpu_ops["batch_cosine_similarity_multitree_spreading"]["independently_rejected"] > 0


def test_v125_flagship_oscillator_ode_rlc_dissipation_path_and_correlation_guard() -> None:
    # Verify flagship multi-hop controlled path carries equations, unit mappings, physical limits & contradictions
    paths = query_controlled_paths_v125(flagship_only=True)
    assert paths["status"] == "OK" and paths["count"] == 1
    fp = paths["paths"][0]
    assert fp["path_id"] == "path_flagship_oscillator_ode_rlc_dissipation"
    assert fp["anti_ouroboros_verified"] is True
    assert len(fp["hops"]) == 4
    assert "T11" in fp["trees_crossed"] and "T12" in fp["trees_crossed"]
    assert len(fp["conditions"]) >= 2
    assert len(fp["limits"]) >= 2
    assert "inertie_vs_inductance" in fp["unit_mappings"]
    assert len(fp["contradictions"]) >= 1

    # Verify GPU similarity candidates are NEVER promoted to ATTESTED_CAUSALITY
    caus = query_typed_relations_v125(relation_type="ATTESTED_CAUSALITY", limit=100)
    assert caus["status"] == "OK" and caus["returned"] > 0
    for r in caus["relations"]:
        assert r["origin_kind"] != "GPU_CANDIDATE_QUALIFIED"
        assert "gpu_cosine_f32_candidate" not in r["evidence_families"]


def test_v125_organ_packets_unseen_ablation_and_readonly_http_endpoints() -> None:
    for path in (
        "/v1/spreading/v125/summary",
        "/v1/spreading/v125/relations",
        "/v1/spreading/v125/paths",
        "/v1/spreading/v125/organ-packets",
        "/v1/spreading/v125/ablation",
    ):
        assert path in READ_ONLY_GET_PATHS

    pkts = export_organ_packets_v125()
    assert pkts["status"] == "OK"
    assert pkts["packets"]["brody_mega11"]["used_in_reasoning"] == 0
    assert pkts["packets"]["brody_mega11"]["mega11_attestation_status"] == "PENDING_MEGA11_ATTESTATION"
    assert pkts["packets"]["gms_sigma_21d"]["non_sovereign"] is True
    assert pkts["packets"]["b7_translator"]["closed_schema_no_authority_fields"] is True
    receipts = pkts["consumption_feedback_receipts_by_organ"]
    assert receipts["CAP-CTX-01"]["USED_IN_CONSUMER"] >= 80
    assert receipts["BRODY_MEGA11"]["RETAINED"] >= 80

    conn = sqlite3.connect(f"file:{CANONICAL_DB_PATH.as_posix()}?mode=ro", uri=True)
    try:
        abl = run_unseen_questions_ablation_v125(conn)
    finally:
        conn.close()
    assert abl["status"] == "OK"
    assert abl["questions_tested"] == 6
    assert abl["questions_with_measurable_enrichment"] == 6
    assert abl["totals"]["relations_after"] > abl["totals"]["relations_before"]
    assert abl["totals"]["paths_after"] > abl["totals"]["paths_before"]

    # Live read-only HTTP endpoints check
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    srv = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        for ep in ("/v1/spreading/v125/summary", "/v1/spreading/v125/paths?flagship=1", "/v1/spreading/v125/organ-packets"):
            with urllib.request.urlopen(f"http://127.0.0.1:{port}{ep}", timeout=20) as r:
                assert r.status == 200
                data = json.loads(r.read().decode("utf-8"))
                assert data["status"] == "OK"
    finally:
        srv.shutdown()
        srv.server_close()
