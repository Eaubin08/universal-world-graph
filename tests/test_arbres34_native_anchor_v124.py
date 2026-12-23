from __future__ import annotations

import json
import sqlite3
import threading
import urllib.request

from worldgraph.arbres34_native_anchor_v124 import build_arbres34_native_anchor_v124
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.consumer_release_v109 import READ_ONLY_GET_PATHS
from worldgraph.http_api import create_server
from worldgraph.obsidia_native_bridge_v120 import build_obsidia_stack_scope_v122_2
from worldgraph.runtime import RuntimeEngine


def test_v124_native_34_trees_alignment_and_honesty() -> None:
    conn = sqlite3.connect(f"file:{CANONICAL_DB_PATH.as_posix()}?mode=ro", uri=True)
    try:
        anchor = build_arbres34_native_anchor_v124(conn)
    finally:
        conn.close()

    assert anchor["status"] == "OK"
    assert anchor["version"] == "1.24"
    assert anchor["read_only"] is True
    assert anchor["governance"]["freeze_mutations"] == "HOLD"
    assert anchor["governance"]["write_release"] == "HOLD"
    assert anchor["governance"]["kx108_authority"] == "UNCHANGED"
    assert anchor["governance"]["tree34_non_decision"] is True
    assert anchor["governance"]["tree34_emits_act"] is False
    assert anchor["governance"]["brody_used_in_reasoning"] == 0
    assert anchor["governance"]["mega11_attestation_status"] == "PENDING_MEGA11_ATTESTATION"

    asum = anchor["alignment_summary"]
    assert asum["native_trees_total"] == 34
    assert asum["native_families_total"] == 8
    assert asum["root_identity_exact"] == 34
    assert asum["root_identity_missing"] == 0
    assert asum["uwg_subdomains_total"] == 98
    assert asum["uwg_subdomains_native_in_canon"] == 0
    assert asum["uwg_subdomains_derived_candidate"] == 98
    assert asum["uwg_subdomains_orphaned"] == 0
    assert (
        asum["stack_exact_root_and_connected"]
        + asum["stack_partial_uwg_populated_unconnected"]
        + asum["stack_missing_and_sparse_patrimony"]
    ) == 34

    assert len(anchor["families"]) == 8
    assert len(anchor["trees"]) == 34
    assert sum(f["trees_count"] for f in anchor["families"]) == 34

    # Verify zero invented attachments on unconnected trees (e.g. T28 stays genuinely unconnected!)
    unconnected = [t for t in anchor["trees"] if t["available_p1_items_count"] == 0]
    assert len(unconnected) >= 1
    assert any(ut["tax_id"] == "T28" for ut in unconnected)
    for ut in unconnected:
        assert any(g["gap_code"] == "STACK_P1_NOT_YET_CONNECTED" for g in ut["integration_gaps"])
        assert ut["used_in_reasoning_count"] == 0
        assert ut["non_decision"] is True

    # Bidirectional maps (organ <-> tree)
    bidir = anchor["bidirectional_index"]
    assert "CAP-CTX-01" in bidir["organ_to_trees"]
    assert len(bidir["organ_to_trees"]["CAP-CTX-01"]) == asum["stack_exact_root_and_connected"]
    assert "T12" in bidir["tree_to_organs"]
    assert "CAP-CTX-01" in bidir["tree_to_organs"]["T12"]["active_p1_organs"]


def test_v124_contracts_consumability_and_honest_brody_boundary() -> None:
    conn = sqlite3.connect(f"file:{CANONICAL_DB_PATH.as_posix()}?mode=ro", uri=True)
    try:
        anchor = build_arbres34_native_anchor_v124(conn)
    finally:
        conn.close()

    cc = anchor["contracts_consumability"]
    assert cc["brody_contract_schema_valid"] is True
    assert cc["brody_tree34_relations_count"] > 0
    assert cc["honest_reasoning_attestation"]["brody_used_in_reasoning"] == 0
    assert cc["honest_reasoning_attestation"]["brody_reasoning_influence_claimed"] is False
    assert cc["honest_reasoning_attestation"]["mega11_attestation_status"] == "PENDING_MEGA11_ATTESTATION"

    p1 = cc["p1_live_verification"]
    if p1["p1_adapters_mounted"]:
        assert p1["cap_orch_01_ok"] is True
        assert p1["cap_ctx_01_ok"] is True
        assert p1["cap_ctx_01_arbres34_preserved"] is True
        assert p1["cap_comp_01_ok"] is True
        assert p1["cap_comp_01_consumed_with_arbres34"] is True
        assert p1["governance_invariants_preserved"] is True


def test_v124_stack_scope_and_readonly_http_endpoint() -> None:
    assert "/v1/obsidia/v124/arbres34-anchor" in READ_ONLY_GET_PATHS

    conn = sqlite3.connect(f"file:{CANONICAL_DB_PATH.as_posix()}?mode=ro", uri=True)
    try:
        scope = build_obsidia_stack_scope_v122_2(conn, organ_filter="ALL", integration_filter="ADAPTER_AVAILABLE")
    finally:
        conn.close()

    assert scope["version"] in {"1.24", "1.25", "1.26"}
    assert len(scope["native_34_anchor"]["trees"]) == 34
    assert len(scope["native_34_anchor"]["families"]) == 8
    assert scope["counts"]["adapter_available"] > 0
    assert scope["counts"]["used_in_reasoning"] == 0
    for it in scope["items"]:
        assert it.get("root_tree_tax_id", "").startswith("T")
        assert it.get("canon_id", "").isdigit()
        assert it.get("family_id")

    # Verify HTTP read-only endpoint live
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    srv = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v124/arbres34-anchor", timeout=20) as r:
            assert r.status == 200
            data = json.loads(r.read().decode("utf-8"))
        assert data["status"] == "OK"
        assert len(data["trees"]) == 34
        assert len(data["families"]) == 8
    finally:
        srv.shutdown()
        srv.server_close()
