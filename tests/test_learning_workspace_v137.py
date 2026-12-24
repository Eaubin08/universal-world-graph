"""UWG V1.37 — Test Suite for Independent `Apprentissage autonome` Workspace,
Founder-Controlled Bounded Campaigns (Max Items & Max Duration), Final Reports & Zero-Restart World Graph Refresh.
"""
from __future__ import annotations

import json
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

from worldgraph.autonomous_daemon_v135 import (
    control_founder_campaign_v137,
    get_founder_campaign_report_v137,
    get_learning_workspace_status_v137,
)
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
V137_PROOF_PATH = ROOT / "artifacts" / "v1.37" / "UWG_V1.37_LEARNING_WORKSPACE_PROOF.json"


def test_v137_sandbox_campaigns_item_stop_duration_stop_and_final_report(tmp_path: Path):
    sdir = tmp_path / "svc_v137"

    # 1. Stop by MAX_ITEMS (14 items)
    r_it = control_founder_campaign_v137(
        {"action": "start_campaign", "stop_mode": "MAX_ITEMS", "max_items": 14, "batch_size": 7, "min_free_disk_gb": 2.0},
        state_dir=sdir,
    )
    assert r_it["status"] == "CAMPAIGN_STARTED"
    cid1 = r_it["campaign_id"]

    deadline = time.perf_counter() + 60.0
    final_row = None
    while time.perf_counter() < deadline:
        st = get_learning_workspace_status_v137(state_dir=sdir)
        row = next((c for c in st["campaigns_history"] if c["campaign_id"] == cid1), None)
        if row and row["status"] not in ("RUNNING", "PAUSED"):
            final_row = row
            break
        time.sleep(0.25)
    assert final_row is not None
    assert final_row["status"] == "COMPLETED_MAX_ITEMS"
    assert final_row["items_examined"] == 14
    assert final_row["external_network_attempts"] == 0

    rep1 = get_founder_campaign_report_v137(cid1, state_dir=sdir)
    assert rep1["status"] == "OK"
    assert rep1["report"]["status"] == "COMPLETED_MAX_ITEMS"
    assert rep1["report"]["governance"]["canonical_db_mutated"] is False

    # 2. Stop by MAX_DURATION (3 seconds)
    r_dur = control_founder_campaign_v137(
        {"action": "start_campaign", "stop_mode": "MAX_DURATION", "max_duration_seconds": 3, "batch_size": 7, "min_free_disk_gb": 2.0},
        state_dir=sdir,
    )
    assert r_dur["status"] == "CAMPAIGN_STARTED"
    cid2 = r_dur["campaign_id"]

    deadline = time.perf_counter() + 60.0
    final_dur = None
    while time.perf_counter() < deadline:
        st = get_learning_workspace_status_v137(state_dir=sdir)
        row = next((c for c in st["campaigns_history"] if c["campaign_id"] == cid2), None)
        if row and row["status"] not in ("RUNNING", "PAUSED"):
            final_dur = row
            break
        time.sleep(0.25)
    assert final_dur is not None
    assert final_dur["status"] == "COMPLETED_MAX_DURATION"
    assert final_dur["has_final_report"] is True

    # Stop the isolated sandbox detached worker cleanly!
    control_founder_campaign_v137({"action": "stop"}, state_dir=sdir)
    time.sleep(0.5)


def test_v137_http_endpoints_world_graph_refresh_and_proof_artifact():
    assert V137_PROOF_PATH.is_file(), "Run scripts/run_v137_learning_workspace_proof.py first"
    raw = V137_PROOF_PATH.read_text(encoding="utf-8")
    assert "C:\\Users\\" not in raw
    assert "C:/Users/" not in raw
    proof = json.loads(raw)
    assert proof["summary"]["all_v137_proofs_passed"] is True
    assert proof["summary"]["independent_learning_tab_verified"] is True
    assert proof["summary"]["stop_by_item_count_verified"] is True
    assert proof["summary"]["stop_by_duration_verified"] is True
    assert proof["summary"]["cross_space_world_graph_refresh_zero_restart"] is True
    assert proof["summary"]["native_rust_window_captures_verified"] is True
    assert proof["summary"]["canonical_db_intact"] is True

    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v137/learning/status", timeout=30) as r:
            st = json.loads(r.read().decode("utf-8"))
        assert st["status"] == "OK"
        assert st["version"] in ("1.37", "1.38", "1.39")
        assert st["independent_workspace"] is True
        assert st["latest_final_report"] is not None

        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v137/learning/report", timeout=30) as r:
            rep = json.loads(r.read().decode("utf-8"))
        assert rep["status"] == "OK"
        assert rep["report"] is not None

        # Verify stabilized autonomous acquisition unit (`u135_*`) is directly inspectable in World Graph!
        real_items = (st["live_monitor"]["data_origin_separation"]).get("real_recent_items") or []
        assert len(real_items) >= 1
        uid = real_items[0]["unit_id"]
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v120/object?node_id={urllib.parse.quote(uid)}", timeout=30) as r:
            obj = json.loads(r.read().decode("utf-8"))
        assert obj["status"] == "OK"
        assert obj["derived_autonomous_layer"] is True

        # Reject invalid control action cleanly
        req_bad = urllib.request.Request(
            f"http://127.0.0.1:{port}/v1/obsidia/v137/learning/campaign",
            data=json.dumps({"action": "mutate_kx108"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req_bad, timeout=30) as r:
            bad = json.loads(r.read().decode("utf-8"))
        assert bad["status"] == "REJECTED_INVALID_ACTION"
    finally:
        server.shutdown()
        server.server_close()
