"""UWG V1.39 — Test Suite for Overnight Consolidation, Wall-Clock/Sleep Timers,
Strict Positive/Negative Correlation Qualification, Persistent Unresolved-Leads Index,
UWG Disk Growth Budget & Read-Only Obsidia/Memoriam Time Contracts.
"""
from __future__ import annotations

import json
import sqlite3
import threading
import time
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
from worldgraph.consolidation_v139 import (
    format_intelligible_title_v139,
    qualify_correlation_v139,
    register_unresolved_lead_v139,
    reopen_matching_leads_v139,
)
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine
from worldgraph.safe_epistemic_learning_v135 import ingest_and_qualify_unit_v135

ROOT = Path(__file__).resolve().parents[1]
V139_PROOF_PATH = ROOT / "artifacts" / "v1.39" / "UWG_V1.39_CONSOLIDATION_PROOF.json"


def test_v139_wall_clock_sleep_autofinalize_and_pause(tmp_path: Path):
    sdir = tmp_path / "svc_clock"
    empty_canon = tmp_path / "empty.sqlite3"
    ec = sqlite3.connect(str(empty_canon))
    ec.execute("CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT, payload TEXT, updated_at TEXT)")
    ec.commit()
    ec.close()

    r = start_founder_campaign_v137(
        stop_mode="MAX_DURATION", max_duration_seconds=1800, max_items=0,
        batch_size=10, min_free_disk_gb=4.0, state_dir=sdir, ensure_worker=False,
    )
    cid = r["campaign_id"]
    conn = sqlite3.connect(str(_db_path_for(sdir)), timeout=30.0)
    assert _step_active_v137_campaign_in_worker(conn, sdir=sdir, canonical_db_path=empty_canon, v134_db_path=None, stop_event=threading.Event()) is False

    # Simulate 15m sleep -> 5m pause -> resume -> still running -> pass 30m effective -> auto-finalize!
    _set_control(conn, "test_clock_offset_s", "900")
    conn.commit()
    control_founder_campaign_v137({"action": "pause"}, state_dir=sdir)
    _set_control(conn, "test_clock_offset_s", "1200")
    conn.commit()
    p_ts, p_acc = conn.execute("SELECT pause_started_ts, paused_seconds FROM v137_campaigns WHERE campaign_id=?", (cid,)).fetchone()
    conn.execute("UPDATE v137_campaigns SET status='RUNNING', paused_seconds=?, pause_started_ts=0.0 WHERE campaign_id=?", (round(float(p_acc or 0.0) + max(0.0, (time.time() + 1200.0) - float(p_ts or 0.0)), 2), cid))
    _set_control(conn, "test_clock_offset_s", "2110")
    conn.commit()
    assert _step_active_v137_campaign_in_worker(conn, sdir=sdir, canonical_db_path=empty_canon, v134_db_path=None, stop_event=threading.Event()) is True
    conn.close()

    rep = get_founder_campaign_report_v137(cid, state_dir=sdir)["report"]
    assert rep["status"] == "COMPLETED_MAX_DURATION"
    assert rep["timers"]["idle_sleep_s"] >= 1790.0
    assert rep["timers"]["paused_s"] >= 290.0


def test_v139_correlation_positive_negative_and_intelligible_titles():
    neg = qualify_correlation_v139(
        title_a="evidence:00112233", text_a="Mathematical expression gives unit value in system.",
        domain_a="physics", trees_a=["T04"], sources_a=["s1"],
        title_b="evidence:44556677", text_b="Mathematical expression shows high value for model.",
        domain_b="metrology", trees_b=["T10"], sources_b=["s2"],
    )
    assert neg["qualified"] is False
    assert neg["allow_condition_transfer"] is False

    same_src = qualify_correlation_v139(
        title_a="Rayleigh scattering", text_a="Rayleigh scattering intensity scales inversely with fourth power of wavelength in atmosphere.",
        domain_a="optics", trees_a=["T05"], sources_a=["uwg:canonical:doc99:a#p1"],
        title_b="Atmospheric Rayleigh blue", text_b="Atmospheric wavelength fourth power governs Rayleigh scattering intensity.",
        domain_b="optics", trees_b=["T12"], sources_b=["uwg:canonical:doc99:a#p2"],
    )
    assert same_src["qualified"] is False
    assert same_src["same_origin_suspect"] is True

    pos = qualify_correlation_v139(
        title_a="Rayleigh atmospheric scattering", text_a="Rayleigh scattering cross-section scales inversely with fourth power of optical wavelength.",
        domain_a="optics", trees_a=["T05"], sources_a=["optics_text_a"],
        title_b="Wavelength dependence of skylight", text_b="Optical wavelength fourth power determines Rayleigh scattering intensity across atmospheric aerosols.",
        domain_b="atmospheric_science", trees_b=["T14"], sources_b=["atmos_journal_b"],
    )
    assert pos["qualified"] is True
    assert pos["v139_tier"] == "RELATION_VERIFIEE"
    assert pos["allow_condition_transfer"] is False

    t1, rec1, miss1 = format_intelligible_title_v139("evidence:ea0e29e7-5e8a-58", "Sand-pack injection pressure reached 0.42 MPa at 90 C.", "physics")
    t2, rec2, miss2 = format_intelligible_title_v139("evidence:deadbeef-0000-00", "", "physics")
    assert rec1 is True and miss1 is False and not t1.startswith("evidence:")
    assert rec2 is True and miss2 is True and "Contenu manquant" in t2


def test_v139_persistent_lead_reopening_and_disk_growth_budget(tmp_path: Path):
    sdir = tmp_path / "svc_bud"
    sdir.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(_db_path_for(sdir)), timeout=30.0)
    _init_service_schema(conn)
    _ensure_v137_columns(conn)
    _set_control(conn, "min_free_disk_gb", "4.0")

    old = ingest_and_qualify_unit_v135(
        conn, title="assertion:old-001", source_text_verbatim="Superfluid helium exhibits zero viscosity below the lambda transition temperature.",
        source_id="src_he_old", domain="cryogenics", conditions=[], hypotheses=[], use_native_sens_gms=False,
    )
    conn.execute("UPDATE v135_units SET effective_tree_ids_json='[]', attachment_status='UNATTACHED_TREE34', conditions_json='[]' WHERE unit_id=?", (old["unit_id"],))
    register_unresolved_lead_v139(conn, unit_id=old["unit_id"], lead_type="UNATTACHED_TREE34", domain="cryogenics", title="assertion:old-001", text="Superfluid helium exhibits zero viscosity below the lambda transition temperature.")
    trig = ingest_and_qualify_unit_v135(
        conn, title="Quantized circulation in cryogenic superfluid helium", source_text_verbatim="Superfluid helium below the lambda transition supports quantized vortex circulation with zero viscosity.",
        source_id="src_he_new", domain="cryogenics", conditions=["Temperature below 2.17 K"], hypotheses=[], use_native_sens_gms=False,
    )
    trig_uid = trig["unit_id"]
    conn.execute("UPDATE v135_units SET effective_tree_ids_json='[\"T05\",\"T13\"]' WHERE unit_id=?", (trig_uid,))
    conn.commit()

    rr = reopen_matching_leads_v139(
        conn, trigger_unit_id=trig_uid, trigger_title="Quantized circulation in cryogenic superfluid helium",
        trigger_text="Superfluid helium below the lambda transition supports quantized vortex circulation with zero viscosity.",
        trigger_domain="cryogenics", trigger_trees=["T05", "T13"], trigger_sources=["src_he_new"],
        trigger_conditions=["Temperature below 2.17 K"],
    )
    conn.commit()
    assert rr["locks_lifted"] == 1

    # Disk growth budget test (preserving 4.0 GB founder floor!)
    rc = start_founder_campaign_v137(stop_mode="MAX_ITEMS", max_items=30, min_free_disk_gb=None, campaign_disk_budget_mb=0.3, state_dir=sdir, ensure_worker=False)
    assert rc["min_free_disk_gb"] == 4.0
    assert _step_active_v137_campaign_in_worker(conn, sdir=sdir, canonical_db_path=CANONICAL_DB_PATH, v134_db_path=None, stop_event=threading.Event()) is True
    conn.close()
    rep = get_founder_campaign_report_v137(rc["campaign_id"], state_dir=sdir)["report"]
    assert rep["status"] == "PAUSED_DISK_BUDGET_REACHED"


def test_v139_http_endpoints_and_proof_artifact():
    assert V139_PROOF_PATH.is_file(), "Run scripts/run_v139_consolidation_proof.py first"
    raw = V139_PROOF_PATH.read_text(encoding="utf-8")
    assert "C:\\Users\\" not in raw
    assert "C:/Users/" not in raw
    proof = json.loads(raw)
    assert proof["summary"]["all_v139_proofs_passed"] is True
    assert proof["summary"]["overnight_acquisitions_preserved_no_reset"] is True
    assert proof["summary"]["no_new_massive_campaign_executed"] is True
    assert proof["summary"]["canonical_db_intact"] is True

    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        for path in ("/v1/obsidia/v139/consolidation-status", "/v1/obsidia/v139/tree34-deepening", "/v1/obsidia/v139/obsidia-links"):
            with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=30) as r:
                d = json.loads(r.read().decode("utf-8"))
            assert d["status"] == "OK" and d["version"] == "1.39"
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v137/learning/status", timeout=30) as r:
            st = json.loads(r.read().decode("utf-8"))
        assert st["version"] == "1.39"
        assert st["founder_min_free_disk_gb"] == 4.0
        assert (st.get("latest_final_report") or {}).get("campaign_id") == "camp138_20261224T050945355_0fbf72"
    finally:
        server.shutdown()
        server.server_close()
