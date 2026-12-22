"""E2E tests for UWG V1.20 Native Read-Only UWG x Obsidia Bridge, Causal Consumer Influence & Brody Handoff."""
from __future__ import annotations

import json
import sqlite3
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.http_api import create_server
from worldgraph.obsidia_consumer_client_v110 import ObsidiaReadOnlyConsumerClient
from worldgraph.obsidia_native_bridge_v120 import (
    _default_obsidia_capabilities_dir,
    get_brody_handoff_contract_v120,
    navigate_tree34_v120,
    run_v120_obsidia_bridge_verification,
    verify_obsidia_consumer_influence_v120,
)
from worldgraph.runtime import RuntimeEngine
from worldgraph.semantic_qualification_v119 import DEFAULT_V119_DB_PATH
from worldgraph.tree34_taxonomy_v118 import DEFAULT_V118_DB_PATH


@pytest.mark.skipif(
    not (DEFAULT_V118_DB_PATH.exists() and DEFAULT_V119_DB_PATH.exists()),
    reason="Real V1.18/V1.19 derived layers not built",
)
def test_v120_tree34_navigation_math_representations_and_stack_enrichment():
    before_bytes = CANONICAL_DB_PATH.stat().st_size
    cc = sqlite3.connect(f"file:{CANONICAL_DB_PATH.resolve().as_posix()}?mode=ro", uri=True)
    try:
        root_nav = navigate_tree34_v120(cc)
        assert root_nav["status"] == "OK"
        assert root_nav["read_only"] is True
        assert root_nav["total_taxonomy_nodes"] == 132  # 124 V1.18 + 6 V1.19 + 2 V1.20
        assert len(root_nav["roots"]) == 34
        assert len(root_nav["v120_stack_driven"]) == 2

        # Navigate V1.19 optical discipline & verify mathematical representation (Snell formula)
        opt = navigate_tree34_v120(cc, tax_id="T11.1.2.1")
        assert opt["status"] == "OK"
        assert any("arcsin" in m["formula"] for m in opt["mathematical_representations"])

        # Navigate V1.20 reciprocity sub-domain & verify objects attached
        rec = navigate_tree34_v120(cc, tax_id="T26.1.1")
        assert rec["status"] == "OK"
        assert rec["node"]["cumulative_objects"] > 0
        assert len(rec["sample_qualified_objects"]) >= 1
    finally:
        cc.close()
    assert CANONICAL_DB_PATH.stat().st_size == before_bytes


@pytest.mark.skipif(
    not (DEFAULT_V118_DB_PATH.exists() and DEFAULT_V119_DB_PATH.exists()),
    reason="Real V1.18/V1.19 derived layers not built",
)
def test_v120_causal_consumer_influence_ablation_and_lock_diagnosis():
    """Verify 3-stage separation (consultation/selection/real utilization) & live A/B ablation on Obsidia P1."""
    before_bytes = CANONICAL_DB_PATH.stat().st_size
    has_obsidia = _default_obsidia_capabilities_dir() is not None
    cc = sqlite3.connect(f"file:{CANONICAL_DB_PATH.resolve().as_posix()}?mode=ro", uri=True)
    try:
        # 1. Blue sky: missing canonical knowledge lock + unknown gap propagated to B6!
        sky = verify_obsidia_consumer_influence_v120(cc, "Pourquoi le ciel est-il bleu ?")
        assert sky["lock_diagnosis"]["primary_lock_owner"] == "CONNAISSANCE_ABSENTE"
        assert sky["three_stage_separation"]["1_CONSULTATION_retrieved_count"] > 0
        assert sky["three_stage_separation"]["2_SELECTION_qualified_for_premise_count"] >= 1
        if has_obsidia:
            ab = sky["consumer_influence_verification"]
            assert ab["obsidia_p1_adapters_available"] is True
            assert ab["governance_invariants_preserved"] is True
            assert ab["real_consumer_utilization_proven"] is True
            assert ab["causal_ablation_diff"]["packet_state_delta"] >= 1
            assert ab["causal_ablation_diff"]["sources_lines_changed"] is True
            assert len(ab["causal_ablation_diff"]["unknown_gaps_propagated_to_b6"]) >= 1

        # 2. Oscillator -> RLC: math representations + persisted relations + live influence
        rlc = verify_obsidia_consumer_influence_v120(
            cc, "Comment transférer le modèle mathématique d'un oscillateur mécanique vers un circuit électrique RLC ?"
        )
        assert len(rlc["uwg_v119_summary"]["mathematical_representations"]) >= 2
        assert rlc["uwg_v119_summary"]["brody_persisted_relations_count"] >= 1
        if has_obsidia:
            assert rlc["three_stage_separation"]["3_REAL_UTILIZATION_proven_by_ablation"] is True

        # 3. Room-temp superconductivity: zero qualified premises, honest MISSING_CANONICAL_KNOWLEDGE lock + UNKNOWN in B6
        sup = verify_obsidia_consumer_influence_v120(
            cc, "Pourquoi la supraconductivité à température ambiante fonctionne-t-elle ?"
        )
        assert sup["three_stage_separation"]["2_SELECTION_qualified_for_premise_count"] == 0
        assert sup["lock_diagnosis"]["primary_lock_owner"] == "CONNAISSANCE_ABSENTE"
        if has_obsidia:
            assert len(sup["consumer_influence_verification"]["causal_ablation_diff"]["unknown_gaps_propagated_to_b6"]) >= 1

        # 4. Full 14-query verification bundle
        bundle = run_v120_obsidia_bridge_verification(cc)
        assert bundle["queries_executed"] == 14
        assert bundle["governance"]["brody_files_modified_by_uwg"] is False
        assert bundle["governance"]["duplicate_runtime_created"] is False
        if has_obsidia:
            assert bundle["queries_with_proven_causal_consumer_influence"] == 14
    finally:
        cc.close()
    assert CANONICAL_DB_PATH.stat().st_size == before_bytes


@pytest.mark.skipif(
    not (DEFAULT_V118_DB_PATH.exists() and DEFAULT_V119_DB_PATH.exists()),
    reason="Real V1.18/V1.19 derived layers not built",
)
def test_v120_http_readonly_endpoints_handoff_and_write_protection():
    before_bytes = CANONICAL_DB_PATH.stat().st_size
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        client = ObsidiaReadOnlyConsumerClient(f"http://127.0.0.1:{port}", timeout=30.0)
        assert client.verify_ready()["ready"] is True

        nav = client.v120_tree34()
        assert nav["total_taxonomy_nodes"] == 132

        cp = client.v120_context_packet("Quelle est la distinction entre une hypothèse et une preuve ?")
        assert cp["status"] == "OK"
        assert len(cp["obsidia_contracts"]["cap_ctx_01_states"]) >= 1

        infl = client.v120_verify_influence("Pourquoi le ciel est-il bleu ?")
        assert infl["status"] == "OK"
        assert infl["lock_diagnosis"]["primary_lock_owner"] == "CONNAISSANCE_ABSENTE"

        ho = client.v120_handoff_contract()
        assert ho["governance"]["brody_files_modified_by_uwg"] is False
        assert ho["governance"]["kx108_authority"] == "UNCHANGED"
        assert len(ho["brody_mega11_integration_points_documented_readonly"]) >= 4

        # Mutation must still return HTTP 403
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/v1/assertions",
            data=json.dumps({"text": "forbidden"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with pytest.raises(urllib.error.HTTPError) as exc:
            urllib.request.urlopen(req, timeout=5.0)
        assert exc.value.code == 403
    finally:
        server.shutdown()
        server.server_close()
        engine.store.db.close()

    assert CANONICAL_DB_PATH.stat().st_size == before_bytes
