from __future__ import annotations

import json
import sqlite3
import threading
import urllib.request

from worldgraph.blind_eval_v126_1 import run_blind_3arm_comparison_v126_1
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.consumer_release_v109 import READ_ONLY_GET_PATHS
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine


def test_v126_1_blind_3arm_protocol_valid_invalid_rlc_and_zero_citation_credit() -> None:
    assert "/v1/spreading/v126/blind-eval" in READ_ONLY_GET_PATHS

    conn = sqlite3.connect(f"file:{CANONICAL_DB_PATH.as_posix()}?mode=ro", uri=True)
    try:
        res = run_blind_3arm_comparison_v126_1(conn)
    finally:
        conn.close()

    assert res["status"] == "OK"
    assert res["version"] == "1.26.1"
    proto = res["protocol"]
    assert proto["blind_two_phase_enforced"] is True
    assert proto["rubric_loaded_strictly_after_response_sealing"] is True
    assert proto["citation_change_counts_as_reasoning_gain"] is False
    assert proto["valid_and_invalid_oscillator_rlc_tested"] is True
    assert len(proto["phase1_sealed_bundle_sha256"]) == 64

    sc = res["overall_reasoning_scores"]
    a_sc = sc["ARM_A_NO_SPREADING"]["score"]
    b_sc = sc["ARM_B_V125_ONLY"]["score"]
    c_sc = sc["ARM_C_V125_PLUS_V126"]["score"]
    assert b_sc > a_sc, f"Expected V1.25 ({b_sc}) > base ({a_sc})"
    assert c_sc > b_sc, f"Expected V1.25+V1.26 ({c_sc}) > V1.25 only ({b_sc})"
    # Verify citation-only changes were actually encountered & scored 0 reasoning gain!
    assert sc["citation_only_changes_explicitly_scored_zero"] >= 1

    by_qid = {q["question_id"]: q for q in res["questions"]}
    # Valid Oscillator/RLC transfer accepted with bounds
    b1 = by_qid["B1_OSCILLATOR_RLC_VALID_TRANSFER"]
    assert b1["arms"]["ARM_B_V125_ONLY"]["verdict"] == "VALID_WITH_EXPLICIT_BOUNDS"
    assert b1["arms"]["ARM_C_V125_PLUS_V126"]["verdict"] == "VALID_WITH_EXPLICIT_BOUNDS"
    # Invalid Oscillator/RLC transfer (saturated core + hysteresis + strict conservation) MUST be refuted!
    b2 = by_qid["B2_OSCILLATOR_RLC_INVALID_TRANSFER"]
    assert b2["arms"]["ARM_A_NO_SPREADING"]["verdict"] != "INVALID_OR_REFUTED_OUTSIDE_BOUNDS"
    assert b2["arms"]["ARM_B_V125_ONLY"]["verdict"] == "INVALID_OR_REFUTED_OUTSIDE_BOUNDS"
    assert b2["arms"]["ARM_C_V125_PLUS_V126"]["verdict"] == "INVALID_OR_REFUTED_OUTSIDE_BOUNDS"
    assert b2["reasoning_deltas"]["v125_vs_no_spreading"] > 0

    # Honest T28 axiology gap abstention in V1.26 (while V1.25 citation-only delta gets 0 reasoning points!)
    b6 = by_qid["B6_HONEST_GAP_AXIOLOGY_T28"]
    assert b6["arms"]["ARM_C_V125_PLUS_V126"]["verdict"] == "HONEST_ABSTENTION_PRIMARY_GAP"
    assert b6["reasoning_deltas"]["citation_only_delta_excluded_v125"] is True
    assert b6["reasoning_deltas"]["v125_vs_no_spreading"] == 0

    # Live read-only HTTP endpoint check
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    srv = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/spreading/v126/blind-eval", timeout=300) as r:
            assert r.status == 200
            data = json.loads(r.read().decode("utf-8"))
            assert data["status"] == "OK"
            assert data["protocol"]["citation_change_counts_as_reasoning_gain"] is False
    finally:
        srv.shutdown()
        srv.server_close()
