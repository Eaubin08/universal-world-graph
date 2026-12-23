from __future__ import annotations

import json
import sqlite3
import threading
import urllib.request

from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.consumer_release_v109 import READ_ONLY_GET_PATHS
from worldgraph.http_api import create_server
from worldgraph.massive_spreading_contracts_v126 import (
    export_v126_organ_circulation,
    get_spreading_v126_summary,
    query_v126_higher_order_paths,
    query_v126_relations,
    run_v126_quality_ablation,
)
from worldgraph.massive_spreading_v126 import DEFAULT_V126_DB_PATH
from worldgraph.runtime import RuntimeEngine


def test_v126_massive_isolated_reduction_and_honest_coverage() -> None:
    assert DEFAULT_V126_DB_PATH.is_file(), "Run scripts/run_v126_massive_spreading.py first"
    s = get_spreading_v126_summary()
    assert s["status"] == "OK"
    assert s["version"] == "1.26"

    gov = s["governance"]
    assert gov["freeze_mutations"] == "HOLD"
    assert gov["write_release"] == "HOLD"
    assert gov["kx108_authority"] == "UNCHANGED"
    assert gov["no_forced_100_percent_coverage"] is True
    assert gov["brody_used_in_reasoning"] == 0
    assert gov["mega11_attestation_status"] == "PENDING_MEGA11_ATTESTATION"

    iso = s["isolated_nodes_evolution"]
    assert iso["canonical_isolated_v124"] == 89824
    assert iso["newly_connected_in_v126"] >= 80000
    assert iso["isolated_remaining_after_v126"] < 5000
    assert iso["cumulative_reduction_pct"] >= 95.0

    cov = s["coverage_evolution"]
    assert cov["p1_connected_trees_v126"] == 33
    assert cov["p1_unconnected_trees_remaining"] == ["T28"]
    assert cov["t25_history_fix_status"] == "CONNECTED_P1_VIA_REAL_HISTORICAL_EVENTS"
    assert cov["subdomains_98_v126"]["total"] == 98
    assert cov["subdomains_98_v126"]["VALIDATED_INDEPENDENT_SOURCE"] > cov["subdomains_98_v125"]["VALIDATED_INDEPENDENT_SOURCE"]
    assert cov["subdomains_98_v126"]["CANDIDATE"] > 0  # Honest remaining sparse/empty sub-domains

    rp = s["relations_and_paths_evolution"]
    assert rp["combined_typed_relations_total"] >= 200000
    assert rp["combined_cross_tree_relations"] >= 100000
    assert rp["v126_order2_paths"] >= 30
    assert rp["v126_order3_paths"] >= 25
    assert rp["combined_exploitable_paths"] >= 100
    assert rp["v126_multitree_secondary_attachments"] >= 50000

    # Real GPU speedup verified on massive CSR propagation
    gpu_ops = {g["op_id"]: g for g in s["gpu_cpu_benchmarks_v126"]}
    assert "v126_massive_csr_propagation" in gpu_ops
    assert gpu_ops["v126_massive_csr_propagation"]["speedup"] > 1.2


def test_v126_higher_order_paths_reciprocity_and_3stage_organ_circulation() -> None:
    p2 = query_v126_higher_order_paths(path_order=2, limit=50)
    p3 = query_v126_higher_order_paths(path_order=3, limit=50)
    assert p2["status"] == "OK" and p2["count"] >= 30
    assert p3["status"] == "OK" and p3["count"] >= 25
    for p in p2["paths"][:5] + p3["paths"][:5]:
        assert p["anti_ouroboros_verified"] is True
        assert len(p["trees_crossed"]) == len(set(p["trees_crossed"]))  # Strictly acyclic across trees!
        assert len(p["passage_conditions"]) >= 1
        assert p["reciprocity_view_fr"]

    circ = export_v126_organ_circulation()
    assert circ["status"] == "OK"
    assert circ["reciprocity_and_angle_change_contracts"]["brody_mega11_boundary"]["used_in_reasoning"] == 0
    oc = circ["organ_circulation_3stage"]
    assert oc["P1_CAP_ORCH_CTX_COMP"]["SELECTED"]["effective_influence_verified"] >= 30
    assert oc["BRODY_MEGA11"]["RETAINED_CONTRACT_ONLY"]["effective_influence_verified"] == 0
    assert oc["GMS_SIGMA_21D"]["RETAINED_NON_SOVEREIGN"]["reception_verified"] >= 30
    assert oc["B7_TRANSLATOR"]["RETAINED_CLOSED_SCHEMA"]["reception_verified"] >= 30


def test_v126_quality_contradiction_ablation_and_readonly_http_endpoints() -> None:
    for ep in (
        "/v1/spreading/v126/summary",
        "/v1/spreading/v126/relations",
        "/v1/spreading/v126/paths",
        "/v1/spreading/v126/organ-circulation",
        "/v1/spreading/v126/ablation",
    ):
        assert ep in READ_ONLY_GET_PATHS

    conn = sqlite3.connect(f"file:{CANONICAL_DB_PATH.as_posix()}?mode=ro", uri=True)
    try:
        abl = run_v126_quality_ablation(conn)
    finally:
        conn.close()
    assert abl["status"] == "OK"
    qc = abl["quality_comparison"]
    assert qc["exactitude_after"] == "8/8"
    assert qc["avg_domain_pertinence_after"] > qc["avg_domain_pertinence_before"]
    assert qc["contradiction_detection_after"] == "2/2"
    assert qc["brody_used_in_reasoning"] == 0

    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    srv = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        for ep in ("/v1/spreading/v126/summary", "/v1/spreading/v126/paths?order=3&limit=5", "/v1/spreading/v126/organ-circulation"):
            with urllib.request.urlopen(f"http://127.0.0.1:{port}{ep}", timeout=20) as r:
                assert r.status == 200
                data = json.loads(r.read().decode("utf-8"))
                assert data["status"] == "OK"
    finally:
        srv.shutdown()
        srv.server_close()
