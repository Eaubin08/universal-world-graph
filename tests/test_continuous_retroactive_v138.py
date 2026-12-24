"""UWG V1.38 — Test Suite for Uncapped Founder Duration (8h+ Test-Clock),
Retroactive Lock-Unlocking, Cross-Tree Bridge Discovery, Honest Convergence & Clickable Comprehension Journal.
"""
from __future__ import annotations

import json
import sqlite3
import threading
import urllib.parse
import urllib.request
from pathlib import Path

from worldgraph.autonomous_daemon_v135 import (
    _db_path_for,
    _ensure_v137_columns,
    _init_service_schema,
    _set_control,
    _step_active_v137_campaign_in_worker,
    control_founder_campaign_v137,
    get_founder_campaign_report_v137,
    get_learning_workspace_status_v137,
    start_founder_campaign_v137,
)
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.http_api import create_server
from worldgraph.retroactive_learning_v138 import (
    discover_cross_tree_bridges_v138,
    read_comprehension_log_v138,
    run_retroactive_unlock_pass_v138,
)
from worldgraph.runtime import RuntimeEngine
from worldgraph.safe_epistemic_learning_v135 import ingest_and_qualify_unit_v135

ROOT = Path(__file__).resolve().parents[1]
V138_PROOF_PATH = ROOT / "artifacts" / "v1.38" / "UWG_V1.38_CONTINUOUS_RETROACTIVE_PROOF.json"


def test_v138_no_artificial_caps_and_8h_test_clock(tmp_path: Path):
    sdir = tmp_path / "svc_8h"
    # 1. >50,000 items accepted without clamping
    r_big = start_founder_campaign_v137(
        stop_mode="MAX_ITEMS", max_items=120000, batch_size=25, min_free_disk_gb=2.0, state_dir=sdir, ensure_worker=False
    )
    assert r_big["status"] == "CAMPAIGN_STARTED"
    assert r_big["target_max_items"] == 120000
    assert r_big["target_max_duration_s"] == 0

    conn = sqlite3.connect(str(_db_path_for(sdir)), timeout=30.0)
    conn.execute("UPDATE v137_campaigns SET status='STOPPED_BY_FOUNDER' WHERE campaign_id=?", (r_big["campaign_id"],))
    conn.commit()

    # 2. 8-hour (28,800s) campaign accepted with ZERO item cap + pause/resume at 4h + clean stop at 8h
    r_8h = start_founder_campaign_v137(
        stop_mode="MAX_DURATION", max_duration_seconds=28800, max_items=0, batch_size=8, min_free_disk_gb=2.0, state_dir=sdir, ensure_worker=False
    )
    assert r_8h["status"] == "CAMPAIGN_STARTED"
    assert r_8h["target_max_duration_s"] == 28800
    assert r_8h["target_max_items"] == 0
    cid = r_8h["campaign_id"]

    stop_ev = threading.Event()
    assert _step_active_v137_campaign_in_worker(conn, sdir=sdir, canonical_db_path=CANONICAL_DB_PATH, v134_db_path=None, stop_event=stop_ev) is True

    _set_control(conn, "test_clock_offset_s", "14400")
    conn.commit()
    assert control_founder_campaign_v137({"action": "pause"}, state_dir=sdir)["status"] == "CAMPAIGN_PAUSED"
    assert get_learning_workspace_status_v137(state_dir=sdir)["display_state_fr"] == "EN PAUSE"

    conn.execute("UPDATE v137_campaigns SET status='RUNNING' WHERE campaign_id=?", (cid,))
    _set_control(conn, "desired_state", "RUNNING")
    _set_control(conn, "test_clock_offset_s", "28805")
    conn.commit()
    assert _step_active_v137_campaign_in_worker(conn, sdir=sdir, canonical_db_path=CANONICAL_DB_PATH, v134_db_path=None, stop_event=stop_ev) is True
    conn.close()

    rep = get_founder_campaign_report_v137(cid, state_dir=sdir)
    assert rep["status"] == "OK"
    assert rep["report"]["status"] == "COMPLETED_MAX_DURATION"
    assert rep["report"]["elapsed_seconds"] >= 28800.0
    sep6 = rep["report"]["six_way_epistemic_separation"]
    assert set(sep6.keys()) >= {"parcouru", "extrait", "corrobore", "calcule", "integre", "utilise_brody"}
    assert sep6["utilise_brody"] == 0


def test_v138_retroactive_unlock_idempotence_and_cross_tree_bridge(tmp_path: Path):
    dbp = tmp_path / "retro.sqlite3"
    conn = sqlite3.connect(str(dbp))
    _init_service_schema(conn)
    _ensure_v137_columns(conn)

    old = ingest_and_qualify_unit_v135(
        conn,
        title="Magnetic flux pinning inside superconducting niobium films",
        source_text_verbatim="Flux pinning stabilizes quantized vortices inside thin niobium superconducting films.",
        source_id="src_old_nb_2025",
        domain="superconductivity",
        conditions=[],
        hypotheses=[],
        use_native_sens_gms=False,
    )
    conn.execute(
        "UPDATE v135_units SET effective_tree_ids_json='[]', attachment_status='UNATTACHED_TREE34', conditions_json='[]', created_at='2025-06-01T00:00:00+00:00' WHERE unit_id=?",
        (old["unit_id"],),
    )

    new = ingest_and_qualify_unit_v135(
        conn,
        title="Critical current density for flux pinning in niobium films",
        source_text_verbatim="Quantized vortices in superconducting niobium films remain pinned below the critical current density and critical temperature.",
        source_id="src_new_nb_2026",
        domain="superconductivity",
        conditions=["Temperature below critical Tc (9.2 K)", "Applied field below upper critical field Hc2"],
        hypotheses=[],
        use_native_sens_gms=False,
    )
    conn.execute(
        "UPDATE v135_units SET effective_tree_ids_json='[\"T05\",\"T13\"]', attachment_status='ATTACHED_TO_EXISTING_TREE34' WHERE unit_id=?",
        (new["unit_id"],),
    )

    bridge_peer = ingest_and_qualify_unit_v135(
        conn,
        title="Topological defect quantization in niobium vortices",
        source_text_verbatim="Quantized superconducting vortices in niobium films exhibit topological winding invariants.",
        source_id="src_topo_nb_2026",
        domain="topology_physics",
        conditions=["Simply connected superconducting condensate outside vortex core"],
        hypotheses=[],
        use_native_sens_gms=False,
    )
    conn.execute(
        "UPDATE v135_units SET effective_tree_ids_json='[\"T02\",\"T06\"]', attachment_status='ATTACHED_TO_EXISTING_TREE34' WHERE unit_id=?",
        (bridge_peer["unit_id"],),
    )
    conn.commit()

    # Pass 1: lifts UNATTACHED_TREE34 lock & adds condition!
    r1 = run_retroactive_unlock_pass_v138(conn, campaign_id="camp_test", trigger_unit_ids=[new["unit_id"]])
    assert r1["locks_lifted"] == 1
    assert r1["retro_reevaluated"] == 1
    row = conn.execute("SELECT attachment_status, effective_tree_ids_json, conditions_json FROM v135_units WHERE unit_id=?", (old["unit_id"],)).fetchone()
    assert row[0] == "RETROACTIVELY_ATTACHED_V138"
    assert set(json.loads(row[1])) == {"T05", "T13"}
    assert len(json.loads(row[2])) == 2

    # Pass 2: idempotent — NEVER re-triggers infinite loop on the same pair!
    r2 = run_retroactive_unlock_pass_v138(conn, campaign_id="camp_test", trigger_unit_ids=[new["unit_id"]])
    assert r2["locks_lifted"] == 0

    # Cross-tree bridge discovery across independent sources & distinct Tree34 roots!
    br = discover_cross_tree_bridges_v138(conn, campaign_id="camp_test")
    assert br["bridges_created"] >= 1
    clog = read_comprehension_log_v138(conn, campaign_id="camp_test", limit=10)
    cats = {e["category"] for e in clog}
    assert "VERROU_LEVE" in cats
    assert "RELATION_CREEE" in cats
    conn.close()


def test_v138_honest_convergence_no_fabrication(tmp_path: Path):
    sdir = tmp_path / "svc_conv"
    empty_canon = tmp_path / "empty.sqlite3"
    ec = sqlite3.connect(str(empty_canon))
    ec.execute("CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT, payload TEXT, updated_at TEXT)")
    ec.commit()
    ec.close()

    r = start_founder_campaign_v137(
        stop_mode="MAX_DURATION", max_duration_seconds=3600, max_items=0, batch_size=10, min_free_disk_gb=2.0, state_dir=sdir, ensure_worker=False
    )
    conn = sqlite3.connect(str(_db_path_for(sdir)), timeout=30.0)
    did = _step_active_v137_campaign_in_worker(conn, sdir=sdir, canonical_db_path=empty_canon, v134_db_path=None, stop_event=threading.Event())
    assert did is False
    assert int(conn.execute("SELECT COUNT(*) FROM v135_units").fetchone()[0]) == 0
    clog = read_comprehension_log_v138(conn, campaign_id=r["campaign_id"], limit=10)
    assert any(e["category"] == "CONVERGENCE" for e in clog)
    conn.close()


def test_v138_http_endpoints_and_proof_artifact():
    assert V138_PROOF_PATH.is_file(), "Run scripts/run_v138_continuous_retroactive_proof.py first"
    raw = V138_PROOF_PATH.read_text(encoding="utf-8")
    assert "C:\\Users\\" not in raw
    assert "C:/Users/" not in raw
    proof = json.loads(raw)
    assert proof["summary"]["all_v138_proofs_passed"] is True
    assert proof["summary"]["artificial_4h_50k_caps_removed"] is True
    assert proof["summary"]["eight_hour_campaign_test_clock_verified"] is True
    assert proof["summary"]["honest_convergence_zero_fabrication_verified"] is True
    assert proof["summary"]["live_retroactive_lock_lift_verified"] is True
    assert proof["summary"]["canonical_db_intact"] is True

    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v137/learning/status", timeout=30) as r:
            st = json.loads(r.read().decode("utf-8"))
        assert st["status"] == "OK"
        assert st["version"] in ("1.38", "1.39")
        assert st["artificial_caps_removed"] is True
        assert len(st.get("comprehension_log") or []) >= 1
        assert (st.get("retroactive_summary") or {}).get("locks_lifted_total", 0) >= 1
        assert set((st.get("six_way_totals") or {}).keys()) >= {"parcouru", "extrait", "corrobore", "calcule", "integre", "utilise_brody"}

        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v138/comprehension-log?limit=20", timeout=30) as r:
            cl = json.loads(r.read().decode("utf-8"))
        assert cl["status"] == "OK"
        assert cl["version"] in ("1.38", "1.39")
        assert cl["count"] >= 1

        # Verify retroactively unlocked unit exposes its relation & proof live!
        old_uid = proof["proof_3_live_retroactive_campaign"]["old_locked_unit_id"]
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v120/object?node_id={urllib.parse.quote(old_uid)}", timeout=30) as r:
            obj = json.loads(r.read().decode("utf-8"))
        assert obj["status"] == "OK"
        assert obj["attachment_status"] == "RETROACTIVELY_ATTACHED_V138"
        assert any(rel["predicate"] == "RETROACTIVE_UNLOCK_CORRESPONDENCE" for rel in obj["relations"])
    finally:
        server.shutdown()
        server.server_close()
