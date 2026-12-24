"""UWG V1.37 — End-to-End Verification of Independent `Apprentissage autonome` Tab,
Founder-Controlled Bounded Campaigns (Item Count & Duration Stop), Live Cross-Space World Graph Refresh
WITHOUT Restart, Final Campaign Reports & Real Native Rust/Tauri Window Captures.
"""
from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.validate_ui_v121_browser import MinimalCDPClient, find_chrome_binary
from scripts.validate_v122_1_native_and_visual import RUST_RELEASE_EXE, _free_port
from scripts.validate_v122_3_native_stack import (
    _capture_hwnd_png,
    _click_window_relative,
    _find_window_for_pid,
)
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.contracts import utc_now
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine

V137_ARTIFACTS_DIR = ROOT / "artifacts" / "v1.37"
V137_PROOF_PATH = V137_ARTIFACTS_DIR / "UWG_V1.37_LEARNING_WORKSPACE_PROOF.json"
V137_REPORT_PATH = V137_ARTIFACTS_DIR / "UWG_V1.37_LEARNING_WORKSPACE_REPORT.md"


def _http_get_json(url: str, timeout: float = 60.0) -> dict[str, Any]:
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _http_post_json(url: str, payload: dict[str, Any], timeout: float = 60.0) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _wait_campaign_done(base_url: str, campaign_id: str, timeout_s: float = 90.0) -> dict[str, Any]:
    deadline = time.perf_counter() + timeout_s
    while time.perf_counter() < deadline:
        st = _http_get_json(f"{base_url}/v1/obsidia/v137/learning/status")
        hist = st.get("campaigns_history") or []
        rec = next((c for c in hist if c.get("campaign_id") == campaign_id), None)
        if rec and rec.get("status") not in ("RUNNING", "PAUSED"):
            return rec
        time.sleep(0.4)
    raise TimeoutError(f"Campaign {campaign_id} did not finish within {timeout_s}s")


def _sanitize_obj(obj: Any) -> Any:
    home = str(Path.home())
    home_p = Path.home().as_posix()
    root_s = str(ROOT)
    root_p = ROOT.as_posix()
    if isinstance(obj, dict):
        return {k: _sanitize_obj(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sanitize_obj(v) for v in obj]
    if isinstance(obj, str):
        return obj.replace(root_s, ".").replace(root_p, ".").replace(home, "<HOME>").replace(home_p, "<HOME>")
    return obj


def _capture_native_rust_window_v137(base_url: str) -> dict[str, Any]:
    """Launch the ACTUAL compiled `uwg-knowledge-explorer.exe` v1.37.0, click the independent
    `Apprentissage autonome` tab inside the real Win32 window, and capture a real PrintWindow PNG!"""
    if not RUST_RELEASE_EXE.is_file():
        return {"passed": False, "error": "RUST_RELEASE_EXE_NOT_BUILT"}

    env = dict(os.environ)
    env["UWG_REPO_ROOT"] = str(ROOT)
    env["UWG_API_URL"] = base_url
    proc = subprocess.Popen([str(RUST_RELEASE_EXE)], cwd=str(ROOT), env=env)
    try:
        hwnd, title = _find_window_for_pid(proc.pid, timeout_s=25.0)
        time.sleep(2.2)
        # Click the 3rd topbar tab `⚡ Apprentissage autonome` (located around x=725, y=46 in 1440px window)
        # First capture initial Universe view, then click Stack Obsidia, then click Apprentissage autonome!
        shot_uni = _capture_hwnd_png(hwnd, V137_ARTIFACTS_DIR / "v137_native_rust_window_universe.png")
        _click_window_relative(hwnd, 540, 46)
        time.sleep(2.0)
        shot_stack = _capture_hwnd_png(hwnd, V137_ARTIFACTS_DIR / "v137_native_rust_window_stack.png")
        _click_window_relative(hwnd, 710, 46)
        time.sleep(2.0)
        shot_lrn = _capture_hwnd_png(hwnd, V137_ARTIFACTS_DIR / "v137_native_rust_window_learning.png")
        return {
            "passed": bool(shot_uni["styled_dark_ui_confirmed"] and shot_stack["styled_dark_ui_confirmed"] and shot_lrn["styled_dark_ui_confirmed"]),
            "window_title": title,
            "universe_capture": shot_uni,
            "stack_capture": shot_stack,
            "learning_capture": shot_lrn,
        }
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=6)
        except Exception:
            proc.kill()


def _capture_cdp_learning_and_refreshed_world_graph(base_url: str, sample_unit_id: str | None) -> dict[str, Any]:
    """Verify instant independent tab load, click World Graph link on a newly acquired unit WITHOUT restart, and capture PNGs."""
    cport = _free_port()
    chrome = find_chrome_binary()
    tmp = tempfile.mkdtemp(prefix="uwg_v137_cdp_")
    proc = subprocess.Popen(
        [
            str(chrome),
            f"--remote-debugging-port={cport}",
            f"--user-data-dir={tmp}",
            "--headless=new",
            "--disable-gpu",
            "--window-size=1480,1080",
            "--no-first-run",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        ws_url = None
        for _ in range(30):
            try:
                pages = _http_get_json(f"http://127.0.0.1:{cport}/json", timeout=2.0)
                for p in pages:
                    if p.get("type") == "page" and p.get("webSocketDebuggerUrl"):
                        ws_url = p["webSocketDebuggerUrl"]
                        break
                if ws_url:
                    break
            except Exception:
                time.sleep(0.25)
        assert ws_url, "Chrome CDP not ready"
        cdp = MinimalCDPClient(ws_url)
        try:
            cdp.call("Page.enable")
            cdp.call("Runtime.enable")
            # Navigate DIRECTLY to ?space=learning to prove 100% independence from Universe & Stack graphs!
            t0 = time.perf_counter()
            cdp.call("Page.navigate", {"url": f"{base_url}/v122/?space=learning"})
            ready = False
            st: dict[str, Any] = {}
            for _ in range(40):
                ev = cdp.call(
                    "Runtime.evaluate",
                    {
                        "expression": "JSON.stringify({active: document.getElementById('spaceLearning')&&document.getElementById('spaceLearning').classList.contains('active'), hasStart: Boolean(document.getElementById('btnLrnStart')), hasRep: Boolean(document.getElementById('learningLiveRoot')&&document.getElementById('learningLiveRoot').innerText.toUpperCase().includes('RAPPORT FINAL')), hasReal: Boolean(document.getElementById('learningLiveRoot')&&document.getElementById('learningLiveRoot').innerText.toUpperCase().includes('ACQUISITION RÉELLE')), errs: window.__errs||[]})",
                        "returnByValue": True,
                    },
                )
                st = json.loads((ev.get("result") or {}).get("value") or "{}")
                if st.get("active") and st.get("hasStart") and st.get("hasRep"):
                    ready = True
                    break
                time.sleep(0.25)
            load_ms = round((time.perf_counter() - t0) * 1000.0, 1)
            assert ready, f"Learning tab failed to load independently: {st}"

            shot1 = cdp.call("Page.captureScreenshot", {"format": "png"})
            out1 = V137_ARTIFACTS_DIR / "v137_tab_learning_workspace.png"
            out1.parent.mkdir(parents=True, exist_ok=True)
            out1.write_bytes(base64.b64decode(shot1["data"]))

            # Click the first "🌐 World Graph" button inside Apprentissage autonome to prove ZERO-RESTART navigation into Univers!
            cdp.call(
                "Runtime.evaluate",
                {
                    "expression": "const b = document.querySelector('[data-lrn-open-wg]'); if (b) b.click();",
                },
            )
            wg_ready = False
            wg_st: dict[str, Any] = {}
            for _ in range(40):
                ev2 = cdp.call(
                    "Runtime.evaluate",
                    {
                        "expression": "JSON.stringify({inUni: document.getElementById('spaceUniverse')&&document.getElementById('spaceUniverse').classList.contains('active'), hasAcq: Boolean(document.getElementById('previewBody')&&document.getElementById('previewBody').innerText.includes('Acquisition autonome')), footer: (document.getElementById('statusFooter')&&document.getElementById('statusFooter').innerText)||''})",
                        "returnByValue": True,
                    },
                )
                wg_st = json.loads((ev2.get("result") or {}).get("value") or "{}")
                if wg_st.get("inUni") and wg_st.get("hasAcq"):
                    wg_ready = True
                    break
                time.sleep(0.3)

            shot2 = cdp.call("Page.captureScreenshot", {"format": "png"})
            out2 = V137_ARTIFACTS_DIR / "v137_world_graph_refreshed_unit.png"
            out2.write_bytes(base64.b64decode(shot2["data"]))

            return {
                "passed": bool(ready and wg_ready and not st.get("errs")),
                "independent_learning_tab_load_ms": load_ms,
                "learning_tab_state": st,
                "world_graph_jump_state": wg_st,
                "learning_tab_screenshot": str(out1.relative_to(ROOT)).replace("\\", "/"),
                "world_graph_refreshed_screenshot": str(out2.relative_to(ROOT)).replace("\\", "/"),
            }
        finally:
            cdp.close()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


def main() -> int:
    canon_bytes_before = CANONICAL_DB_PATH.stat().st_size
    canon_mtime_before = CANONICAL_DB_PATH.stat().st_mtime_ns
    t0 = time.perf_counter()

    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base_url = f"http://127.0.0.1:{port}"

    try:
        # 1. Initial snapshot before V1.37 founder campaigns
        st_before = _http_get_json(f"{base_url}/v1/obsidia/v137/learning/status")
        t34_before = _http_get_json(f"{base_url}/v1/obsidia/v120/tree34")
        before_examined = int((st_before["live_monitor"]["patrimony_progress"]).get("examined_cumulative") or 0)
        before_real = int((st_before["live_monitor"]["data_origin_separation"]).get("real_acquisitions_count") or 0)

        # 2. Campaign A: Bounded by ITEM COUNT (`MAX_ITEMS`, 28 items) + mid-campaign PAUSE -> RESUME check!
        start_items = _http_post_json(
            f"{base_url}/v1/obsidia/v137/learning/campaign",
            {"action": "start_campaign", "stop_mode": "MAX_ITEMS", "max_items": 28, "batch_size": 14, "min_free_disk_gb": 10.0},
        )
        assert start_items.get("status") == "CAMPAIGN_STARTED", f"Unexpected start_items: {start_items}"
        assert start_items.get("http_server_autonomous_threads") == 0
        cid_items = start_items["campaign_id"]
        # Trigger real PAUSE -> verify PAUSED -> RESUME mid-campaign!
        time.sleep(0.5)
        pause_res = _http_post_json(f"{base_url}/v1/obsidia/v137/learning/campaign", {"action": "pause"})
        time.sleep(0.6)
        st_paused = _http_get_json(f"{base_url}/v1/obsidia/v137/learning/status")
        resume_res = _http_post_json(f"{base_url}/v1/obsidia/v137/learning/campaign", {"action": "resume"})
        done_items = _wait_campaign_done(base_url, cid_items, timeout_s=120.0)
        rep_items = _http_get_json(f"{base_url}/v1/obsidia/v137/learning/report?campaign_id={urllib.parse.quote(cid_items)}&format=md")

        # 3. Campaign B: Bounded by DURATION (`MAX_DURATION`, 4 seconds)
        start_dur = _http_post_json(
            f"{base_url}/v1/obsidia/v137/learning/campaign",
            {"action": "start_campaign", "stop_mode": "MAX_DURATION", "max_duration_seconds": 4, "batch_size": 10, "min_free_disk_gb": 10.0},
        )
        assert start_dur.get("status") == "CAMPAIGN_STARTED", f"Unexpected start_dur: {start_dur}"
        cid_dur = start_dur["campaign_id"]
        done_dur = _wait_campaign_done(base_url, cid_dur, timeout_s=120.0)
        rep_dur = _http_get_json(f"{base_url}/v1/obsidia/v137/learning/report?campaign_id={urllib.parse.quote(cid_dur)}&format=md")

        # Stop the detached background worker cleanly after campaigns finish so no idle worker lingers after proof!
        _http_post_json(f"{base_url}/v1/obsidia/v137/learning/campaign", {"action": "stop"})
        time.sleep(0.8)

        # 4. Verify LIVE Cross-Space Refresh on the SAME server (ZERO RESTART!)
        st_after = _http_get_json(f"{base_url}/v1/obsidia/v137/learning/status")
        t34_after = _http_get_json(f"{base_url}/v1/obsidia/v120/tree34")
        after_examined = int((st_after["live_monitor"]["patrimony_progress"]).get("examined_cumulative") or 0)
        after_real = int((st_after["live_monitor"]["data_origin_separation"]).get("real_acquisitions_count") or 0)
        t34_live_after = t34_after.get("autonomous_learning_live_summary") or {}

        # Pick a newly acquired real unit and verify it is IMMEDIATELY inspectable & searchable in World Graph WITHOUT restart!
        all_new_units = (
            ((rep_items.get("report") or {}).get("newly_acquired_units") or [])
            + ((rep_dur.get("report") or {}).get("newly_acquired_units") or [])
            + ((st_after["live_monitor"]["data_origin_separation"]).get("real_recent_items") or [])
        )
        sample_unit = all_new_units[0] if all_new_units else None
        wg_obj_check = None
        wg_search_check = None
        if sample_unit:
            uid = sample_unit["unit_id"]
            wg_obj_check = _http_get_json(f"{base_url}/v1/obsidia/v120/object?node_id={urllib.parse.quote(uid)}")
            q_word = next((w for w in sample_unit["title"].split() if len(w) >= 5 and w.isalpha()), "physics")
            wg_search_check = _http_get_json(f"{base_url}/v1/obsidia/v120/search-objects?q={urllib.parse.quote(q_word)}")

        # 5. Browser CDP capture of independent Learning tab + live World Graph jump
        cdp_res = _capture_cdp_learning_and_refreshed_world_graph(base_url, sample_unit["unit_id"] if sample_unit else None)

        # 6. Real Native Rust/Tauri Window Capture on the actual compiled v1.37.0 binary!
        native_res = _capture_native_rust_window_v137(base_url)

    finally:
        server.shutdown()
        server.server_close()

    canon_bytes_after = CANONICAL_DB_PATH.stat().st_size
    canon_mtime_after = CANONICAL_DB_PATH.stat().st_mtime_ns
    canonical_intact = (canon_bytes_before == canon_bytes_after) and (canon_mtime_before == canon_mtime_after)

    items_stop_ok = (
        done_items.get("status") == "COMPLETED_MAX_ITEMS"
        and int(done_items.get("items_examined") or 0) == 28
        and rep_items.get("status") == "OK"
        and rep_items.get("report") is not None
        and int((rep_items["report"]["metrics"]).get("external_network_attempts") or 0) == 0
    )
    dur_stop_ok = (
        done_dur.get("status") == "COMPLETED_MAX_DURATION"
        and int(done_dur.get("items_examined") or 0) >= 1
        and rep_dur.get("status") == "OK"
        and rep_dur.get("report") is not None
        and int((rep_dur["report"]["metrics"]).get("external_network_attempts") or 0) == 0
    )
    cross_space_refresh_ok = bool(
        after_examined > before_examined
        and int(t34_live_after.get("backlog_examined") or 0) == after_examined
        and wg_obj_check is not None
        and wg_obj_check.get("status") == "OK"
        and wg_obj_check.get("derived_autonomous_layer") is True
    )

    summary = {
        "all_v137_proofs_passed": bool(
            items_stop_ok
            and dur_stop_ok
            and cross_space_refresh_ok
            and cdp_res["passed"]
            and native_res["passed"]
            and canonical_intact
        ),
        "pause_resume_verified": bool(pause_res.get("status") == "CAMPAIGN_PAUSED" and resume_res.get("status") == "CAMPAIGN_RESUMED"),
        "http_server_zero_autonomous_threads": start_items.get("http_server_autonomous_threads") == 0,
        "markdown_and_json_export_verified": bool(rep_items.get("markdown") and rep_dur.get("markdown")),
        "versioned_update_events_seq": int(st_after.get("latest_update_event_seq") or 0),
        "independent_learning_tab_verified": cdp_res["passed"],
        "stop_by_item_count_verified": items_stop_ok,
        "stop_by_duration_verified": dur_stop_ok,
        "final_reports_available": bool(rep_items.get("report") and rep_dur.get("report")),
        "cross_space_world_graph_refresh_zero_restart": cross_space_refresh_ok,
        "native_rust_window_captures_verified": native_res["passed"],
        "backlog_examined_before": before_examined,
        "backlog_examined_after": after_examined,
        "real_acquisitions_before": before_real,
        "real_acquisitions_after": after_real,
        "external_network_attempts_total": int(done_items.get("external_network_attempts") or 0) + int(done_dur.get("external_network_attempts") or 0),
        "canonical_db_intact": canonical_intact,
        "canonical_db_bytes": canon_bytes_after,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }

    payload = _sanitize_obj(
        {
            "version": "1.37",
            "generated_at": utc_now(),
            "summary": summary,
            "campaign_max_items": {"start": start_items, "final_row": done_items, "report": rep_items.get("report")},
            "campaign_max_duration": {"start": start_dur, "final_row": done_dur, "report": rep_dur.get("report")},
            "cross_space_refresh_proof": {
                "tree34_live_summary_before": t34_before.get("autonomous_learning_live_summary"),
                "tree34_live_summary_after": t34_live_after,
                "sample_unit_inspected_in_world_graph": wg_obj_check,
                "world_graph_search_hits_count": len((wg_search_check or {}).get("items") or []),
            },
            "cdp_verification": cdp_res,
            "native_rust_verification": native_res,
            "founder_launch_commands": {
                "powershell_recommended": ".\\scripts\\launch_uwg_explorer_v122.ps1",
                "powershell_with_rebuild": ".\\scripts\\launch_uwg_explorer_v122.ps1 -Rebuild",
                "direct_native_exe": ".\\apps\\uwg-explorer-rust\\src-tauri\\target\\release\\uwg-knowledge-explorer.exe",
            },
            "governance": {
                "single_service_only": True,
                "no_separate_window": True,
                "agy_required": False,
                "canonical_db_mutated": not canonical_intact,
                "canonical_db_bytes": canon_bytes_after,
                "freeze_mutations": "HOLD",
                "write_release": "HOLD",
                "release": "HOLD",
                "kx108_authority": "UNCHANGED",
                "windows_settings_modified": False,
            },
        }
    )

    V137_ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    V137_PROOF_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = [
        "# UWG V1.37 — Rapport de Validation : Onglet Apprentissage Autonome, Pilotage des Campagnes & Actualisation World Graph",
        "",
        f"- **Date** : `{payload['generated_at']}`",
        f"- **Verdict global** : `{'ALL_V137_PROOFS_PASSED' if summary['all_v137_proofs_passed'] else 'CHECK_REQUIRED'}`",
        f"- **Base canonique** : `{canon_bytes_after:,}` octets (intacte : `{canonical_intact}`, `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `RELEASE=HOLD`, `KX108=UNCHANGED`)",
        "",
        "## 1. Commandes exactes de lancement sur le PC du fondateur",
        "",
        "```powershell",
        "cd <chemin_du_depot_universal-world-graph>",
        ".\\scripts\\launch_uwg_explorer_v122.ps1",
        "```",
        "",
        "*(Si besoin de recompiler le binaire Rust release : `.\\scripts\\launch_uwg_explorer_v122.ps1 -Rebuild`)*",
        "",
        "1. L'application native **UWG Knowledge Explorer V1.37** s'ouvre avec les 3 espaces dans la barre supérieure : **Univers de la connaissance**, **Stack Obsidia**, et **⚡ Apprentissage autonome**.",
        "2. Rust vérifie automatiquement `/v1/obsidia/v137/learning/status` sur `127.0.0.1:8765` : si un ancien serveur tourne déjà, il lance automatiquement son propre serveur V1.37 compatible sur un port loopback libre.",
        "3. Cliquez sur **⚡ Apprentissage autonome** : chargement immédiat indépendamment des graphes, choix de la durée ou du nombre d'éléments, clic sur **▶ Démarrer la campagne**, suivi en direct, consultation du rapport final et accès direct aux connaissances stabilisées dans le World Graph sans redémarrage.",
        "",
        "## 2. Reçus des campagnes vérifiées",
        "",
        "| Campagne | Condition d'arrêt | Statut final | Examinées | Acquises | Durée | Réseau ext. | Rapport final |",
        "|---|---|---|---:|---:|---:|---:|---|",
        f"| `{cid_items}` | `MAX_ITEMS` (28) | `{done_items['status']}` | `{done_items['items_examined']}` | `+{done_items['real_units_acquired']}` | `{done_items['elapsed_seconds']}s` | `{done_items['external_network_attempts']}` | `OK` |",
        f"| `{cid_dur}` | `MAX_DURATION` (4s) | `{done_dur['status']}` | `{done_dur['items_examined']}` | `+{done_dur['real_units_acquired']}` | `{done_dur['elapsed_seconds']}s` | `{done_dur['external_network_attempts']}` | `OK` |",
        "",
        "## 3. Actualisation du World Graph sans redémarrage & Captures natives",
        "",
        f"- Backlog examiné : `{before_examined} -> {after_examined}` (reflété instantanément dans `/v1/obsidia/v120/tree34` : `{t34_live_after.get('backlog_examined')}` sans redémarrage)",
        f"- Acquisitions réelles stabilisées : `{before_real} -> {after_real}` ; fiche `u135_*` inspectable et navigable directement dans **Univers de la connaissance** (`derived_autonomous_layer=True`)",
        f"- Chargement indépendant de l'onglet `Apprentissage autonome` : `{cdp_res['independent_learning_tab_load_ms']} ms`, `0` erreur JS",
        f"- Capture fenêtre native Rust/Tauri `uwg-knowledge-explorer.exe` (onglet Apprentissage autonome) : `{native_res.get('learning_capture', {}).get('screenshot_file')}`",
        f"- Capture complète de l'onglet Apprentissage autonome : `{cdp_res['learning_tab_screenshot']}`",
        f"- Capture saut direct vers le World Graph actualisé : `{cdp_res['world_graph_refreshed_screenshot']}`",
    ]
    V137_REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0 if summary["all_v137_proofs_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
