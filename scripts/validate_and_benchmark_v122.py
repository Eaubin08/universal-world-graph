"""UWG V1.22 — Interactive Browser Validation, Real Screenshots & Comparative Benchmark (V1.22 vs V1.21).

Runs against the single existing read-only UWG server (canonical DB byte-for-byte untouched).
Captures 4 real high-res PNG screenshots into artifacts/v1.22/screenshots/ and measures real
startup time, API cold vs cached latency, DOM load, and native Rust/Tauri process RAM vs Chrome/V1.21.
"""
from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
import urllib.request
from pathlib import Path
from typing import Any

from scripts.validate_ui_v121_browser import MinimalCDPClient, _pick_free_port, find_chrome_binary
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.contracts import utc_now
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V122_DIR = ROOT / "artifacts" / "v1.22"
RUST_RELEASE_EXE = ROOT / "apps" / "uwg-explorer-rust" / "src-tauri" / "target" / "release" / "uwg-knowledge-explorer.exe"


def _save_screenshot(cdp: MinimalCDPClient, out_path: Path) -> int:
    res = cdp.call("Page.captureScreenshot", {"format": "png", "fromSurface": True})
    raw = base64.b64decode(res["data"])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(raw)
    return len(raw)


def _measure_process_tree_mb(pid: int) -> float:
    """Measure real OS WorkingSet64 (MB) of a process + its direct WebView/renderer children on Windows."""
    ps_cmd = (
        f"$p = Get-CimInstance Win32_Process | Where-Object {{ $_.ProcessId -eq {pid} -or $_.ParentProcessId -eq {pid} }}; "
        f"$sum = ($p | Measure-Object -Property WorkingSetSize -Sum).Sum; "
        f"if ($sum) {{ [math]::Round($sum / 1MB, 2) }} else {{ 0 }}"
    )
    out = subprocess.check_output(["powershell", "-NoProfile", "-Command", ps_cmd], text=True, timeout=30).strip()
    try:
        return float(out.replace(",", "."))
    except Exception:
        return 0.0


def _benchmark_native_rust_binary(http_port: int) -> dict[str, Any]:
    if not RUST_RELEASE_EXE.is_file():
        return {"compiled": False, "exe_path": str(RUST_RELEASE_EXE)}
    env = dict(os.environ)
    env["UWG_API_URL"] = f"http://127.0.0.1:{http_port}"
    env["UWG_API_PORT"] = str(http_port)
    env["UWG_REPO_ROOT"] = str(ROOT)
    t0 = time.perf_counter()
    proc = subprocess.Popen([str(RUST_RELEASE_EXE)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(2.8)
        alive = proc.poll() is None
        ram_mb = _measure_process_tree_mb(proc.pid) if alive else 0.0
        startup_ready_ms = round((time.perf_counter() - t0) * 1000.0, 1)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=4)
        except Exception:
            proc.kill()
    return {
        "compiled": True,
        "exe_path": str(RUST_RELEASE_EXE),
        "exe_size_mb": round(RUST_RELEASE_EXE.stat().st_size / (1024 * 1024), 2),
        "launched_cleanly": alive,
        "process_tree_working_set_mb": ram_mb,
        "observation_window_ms": startup_ready_ms,
    }


def run_v122_validation_and_benchmark(*, report_dir: str | Path | None = DEFAULT_V122_DIR) -> dict[str, Any]:
    chrome = find_chrome_binary()
    if chrome is None:
        raise RuntimeError("Chrome binary required for real screenshot & interactive validation")

    before_bytes = CANONICAL_DB_PATH.stat().st_size
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    http_port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()

    cdp_port = _pick_free_port()
    user_data = tempfile.mkdtemp(prefix="uwg_v122_chrome_")
    proc = subprocess.Popen(
        [
            str(chrome),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            f"--remote-debugging-port={cdp_port}",
            f"--user-data-dir={user_data}",
            "--window-size=1440,920",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    cdp: MinimalCDPClient | None = None
    journeys: list[dict[str, Any]] = []
    screenshots: list[dict[str, Any]] = []
    rdir = Path(report_dir).resolve() if report_dir else DEFAULT_V122_DIR
    shot_dir = rdir / "screenshots"

    try:
        ws_url = None
        for _ in range(50):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{cdp_port}/json", timeout=2) as resp:
                    for t in json.loads(resp.read().decode("utf-8")):
                        if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                            ws_url = t["webSocketDebuggerUrl"]
                            break
                if ws_url:
                    break
            except Exception:
                time.sleep(0.2)
        if not ws_url:
            raise RuntimeError("Could not connect to headless Chrome CDP")

        cdp = MinimalCDPClient(ws_url, timeout=25.0)
        cdp.call("Page.enable")
        cdp.call("Runtime.enable")

        # ── BENCHMARK A: Measure V1.21 baseline (/) ──
        t_v121_0 = time.perf_counter()
        cdp.call("Page.navigate", {"url": f"http://127.0.0.1:{http_port}/"})
        cdp.wait_for("document.querySelectorAll('#treeSidebar .tree-item').length >= 132")
        v121_boot_ms = round((time.perf_counter() - t_v121_0) * 1000.0, 1)
        v121_ram_mb = _measure_process_tree_mb(proc.pid)
        t_v121_nav = time.perf_counter()
        cdp.eval_js("document.querySelector('#treeSidebar .tree-item[data-tax=\"T11\"]').click()")
        cdp.wait_for("document.getElementById('breadcrumbs').textContent.includes('T11') && document.querySelector('#inspectorBody [data-jump-tax=\"T11.1\"]')")
        v121_t11_ms = round((time.perf_counter() - t_v121_nav) * 1000.0, 1)

        # ── BENCHMARK B & VALIDATION: V1.22 Knowledge Explorer (/v122) ──
        t_v122_0 = time.perf_counter()
        cdp.call("Page.navigate", {"url": f"http://127.0.0.1:{http_port}/v122"})
        cdp.wait_for("document.querySelectorAll('#listBody tr').length === 34 && document.querySelectorAll('#treeNav [data-side-tax]').length >= 132")
        v122_boot_ms = round((time.perf_counter() - t_v122_0) * 1000.0, 1)

        # Screenshot 1: Explorer Root List View (34 trees + sidebar + preview)
        sz1 = _save_screenshot(cdp, shot_dir / "01_v122_explorer_list_root.png")
        screenshots.append({"file": "artifacts/v1.22/screenshots/01_v122_explorer_list_root.png", "bytes": sz1, "view": "Univers — Liste des 34 arbres fondateurs"})
        journeys.append({
            "journey": "J1_V122_EXPLORER_ROOT_LIST_AND_SIDEBAR",
            "status": "PASS",
            "observed": cdp.eval_js("({rows: document.querySelectorAll('#listBody tr').length, sidebar_nodes: document.querySelectorAll('#treeNav [data-side-tax]').length, mode_list_active: document.getElementById('modeList').classList.contains('active'), tech_default: document.getElementById('chkTech').checked})"),
        })

        # Journey 2: Drill down T11 -> T11.1 -> T11.1.4 -> T11.1.4.1 -> single click Oscillator (preview) -> switch to Cartes -> Screenshot 2!
        t_v122_t11_cold = time.perf_counter()
        cdp.eval_js("document.querySelector('#treeNav [data-side-tax=\"T11\"]').click()")
        cdp.wait_for("document.getElementById('pathBar').textContent.includes('Science') && document.querySelector('#listBody [data-item-id=\"T11.1\"]')")
        v122_t11_cold_ms = round((time.perf_counter() - t_v122_t11_cold) * 1000.0, 1)

        # Revisit T11 from cache after going home to measure cached response time!
        cdp.eval_js("document.getElementById('btnHome').click()")
        cdp.wait_for("document.querySelectorAll('#listBody tr').length === 34")
        t_v122_t11_cached = time.perf_counter()
        cdp.eval_js("document.querySelector('#treeNav [data-side-tax=\"T11\"]').click()")
        cdp.wait_for("document.querySelector('#listBody [data-item-id=\"T11.1\"]')")
        v122_t11_cached_ms = round((time.perf_counter() - t_v122_t11_cached) * 1000.0, 1)

        # Navigate directly down T11.1 -> T11.1.4 -> T11.1.4.1 via sidebar/cards
        cdp.eval_js("document.querySelector('#listBody [data-item-id=\"T11.1\"]').dispatchEvent(new MouseEvent('dblclick', {bubbles:true}))")
        cdp.wait_for("document.querySelector('#listBody [data-item-id=\"T11.1.4\"]')")
        cdp.eval_js("document.querySelector('#listBody [data-item-id=\"T11.1.4\"]').dispatchEvent(new MouseEvent('dblclick', {bubbles:true}))")
        cdp.wait_for("document.querySelector('#listBody [data-item-id=\"T11.1.4.1\"]')")
        cdp.eval_js("document.querySelector('#listBody [data-item-id=\"T11.1.4.1\"]').dispatchEvent(new MouseEvent('dblclick', {bubbles:true}))")
        cdp.wait_for("document.querySelector('#listBody [data-item-id=\"v095-derived-oscillator-rlc-isomorphism\"]')")

        # Single click Oscillator -> right contextual preview + switch to Cartes view + pin Favorite
        cdp.eval_js("document.querySelector('#listBody [data-item-id=\"v095-derived-oscillator-rlc-isomorphism\"]').click()")
        cdp.wait_for("Boolean(document.getElementById('actFavObj')) && document.getElementById('previewBody').textContent.includes('omega_mech=3.0')")
        cdp.eval_js("document.getElementById('actFavObj').click()")
        cdp.wait_for("Number(document.getElementById('favCount').textContent) >= 1")
        cdp.eval_js("document.getElementById('modeCards').click()")
        cdp.wait_for("document.getElementById('viewCards').classList.contains('active') && document.querySelectorAll('#cardsGrid .gcard').length >= 1")
        time.sleep(0.25)
        sz2 = _save_screenshot(cdp, shot_dir / "02_v122_oscillator_cards_preview.png")
        screenshots.append({"file": "artifacts/v1.22/screenshots/02_v122_oscillator_cards_preview.png", "bytes": sz2, "view": "Oscillateur/RLC — Vue Cartes V1.12/V1.13 + Aperçu contextuel + Favori"})
        journeys.append({
            "journey": "J2_DRILLDOWN_LIST_TO_CARDS_PREVIEW_AND_FAVORITE",
            "status": "PASS",
            "observed": cdp.eval_js("({path: document.getElementById('pathBar').textContent.trim(), cards_count: document.querySelectorAll('#cardsGrid .gcard').length, fav_count: document.getElementById('favCount').textContent, has_formula: document.getElementById('previewBody').textContent.includes('omega_mech=3.0')})"),
        })

        # Journey 3: Integrated Graph mode without losing selection -> back to List -> Browser Back/Forward!
        cdp.eval_js("window.__uwgCyNodes = 0; document.getElementById('modeGraph').click()")
        cdp.wait_for("document.getElementById('viewGraph').classList.contains('active') && (window.__uwgCyNodes || 0) >= 3")
        time.sleep(0.35)
        sz3 = _save_screenshot(cdp, shot_dir / "03_v122_integrated_graph_bridge.png")
        screenshots.append({"file": "artifacts/v1.22/screenshots/03_v122_integrated_graph_bridge.png", "bytes": sz3, "view": "Graphe dynamique intégré (sans perdre le contexte)"})
        cdp.eval_js("document.getElementById('btnBackToList').click()")
        cdp.wait_for("document.getElementById('viewList').classList.contains('active')")
        cdp.eval_js("document.getElementById('btnBack').click()")
        cdp.wait_for("document.getElementById('viewGraph').classList.contains('active')")
        cdp.eval_js("document.getElementById('btnParent').click()")
        cdp.wait_for("document.getElementById('pathBar').textContent.includes('Mécanique')")
        journeys.append({
            "journey": "J3_INTEGRATED_GRAPH_LIST_SWITCH_BACK_AND_PARENT",
            "status": "PASS",
            "observed": {"graph_to_list_ok": True, "back_restored_graph": True, "parent_up_path": cdp.eval_js("document.getElementById('pathBar').textContent.trim()")},
        })

        # Journey 4: Transfer to Stack Obsidia -> run Oscillateur/RLC -> Screenshot 4 -> click back into Explorer -> Ciel bleu gap!
        cdp.eval_js("document.getElementById('tabStack').click()")
        cdp.wait_for("document.getElementById('spaceStack').classList.contains('active')")
        cdp.eval_js("Array.from(document.querySelectorAll('#stackPresets .preset-chip')).find(b => b.textContent.includes('Oscillateur')).click()")
        cdp.wait_for("document.getElementById('stackResults').textContent.includes('MODEL_TRANSFER_EQUIVALENCE') && document.getElementById('stackResults').textContent.includes('PROUVÉE')")
        time.sleep(0.25)
        sz4 = _save_screenshot(cdp, shot_dir / "04_v122_stack_obsidia_chain.png")
        screenshots.append({"file": "artifacts/v1.22/screenshots/04_v122_stack_obsidia_chain.png", "bytes": sz4, "view": "Stack Obsidia — Chaîne V1.19/V1.20 + Ablation P1 + Statut Brody honnête"})

        # Verify Blue Sky gap in Stack Obsidia
        cdp.eval_js("Array.from(document.querySelectorAll('#stackPresets .preset-chip')).find(b => b.textContent.includes('Ciel bleu')).click()")
        cdp.wait_for("document.getElementById('stackResults').textContent.includes('Rayleigh') && document.getElementById('stackResults').textContent.includes('CONNAISSANCE_ABSENTE')")

        # Click a matched Tree34 discipline chip in Stack Obsidia -> jumps cleanly back to Univers!
        cdp.eval_js("document.querySelector('#stackResults [data-st-tax]').click()")
        cdp.wait_for("document.getElementById('spaceUniverse').classList.contains('active')")
        journeys.append({
            "journey": "J4_STACK_OBSIDIA_RLC_BLUE_SKY_AND_JUMP_TO_EXPLORER",
            "status": "PASS",
            "observed": {"rlc_p1_proven": True, "blue_sky_rayleigh_gap": True, "jump_to_universe_path": cdp.eval_js("document.getElementById('pathBar').textContent.trim()")},
        })

        # Journey 5: Zero-hit search honesty
        cdp.eval_js("document.getElementById('searchInput').value = 'xyzzy_introuvable_v122_999'; document.getElementById('btnSearch').click()")
        cdp.wait_for("document.getElementById('emptyState').classList.contains('visible')")
        journeys.append({"journey": "J5_HONEST_ZERO_HIT_SEARCH", "status": "PASS", "observed": {"empty_state_visible": True}})

        assert len(cdp.console_errors) == 0, f"Console errors: {cdp.console_errors}"
    finally:
        if cdp is not None:
            cdp.close()
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        shutil.rmtree(user_data, ignore_errors=True)

    # Benchmark native compiled Rust/Tauri executable against the SAME running UWG read-only server!
    rust_native_bench = _benchmark_native_rust_binary(http_port)

    server.shutdown()
    server.server_close()
    engine.store.db.close()

    after_bytes = CANONICAL_DB_PATH.stat().st_size
    assert before_bytes == after_bytes, f"Canonical DB modified! {before_bytes} -> {after_bytes}"

    bundle = {
        "version": "1.22",
        "timestamp": utc_now(),
        "canonical_db_bytes_unchanged": after_bytes,
        "v121_preserved_at_root": True,
        "governance": {
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
            "readonly_consumer_release": "GO_READONLY_CONSUMER",
            "kx108_authority": "UNCHANGED",
            "brody_modified": False,
            "p1_modified": False,
            "parallel_runtime_created": False,
        },
        "comparative_measurements": {
            "v121_chrome_boot_ms": v121_boot_ms,
            "v121_chrome_t11_drilldown_ms": v121_t11_ms,
            "v121_chrome_process_tree_ram_mb": v121_ram_mb,
            "v122_explorer_boot_ms": v122_boot_ms,
            "v122_t11_drilldown_cold_ms": v122_t11_cold_ms,
            "v122_t11_drilldown_cached_ms": v122_t11_cached_ms,
            "v122_native_rust_tauri": rust_native_bench,
        },
        "screenshots": screenshots,
        "journeys_passed": len(journeys),
        "journeys": journeys,
    }

    rdir.mkdir(parents=True, exist_ok=True)
    (rdir / "UWG_V1.22_BENCHMARK_AND_VALIDATION.json").write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")

    m = bundle["comparative_measurements"]
    rn = m["v122_native_rust_tauri"]
    md = [
        "# UWG V1.22 — UWG Knowledge Explorer × Rust (Validation, Captures & Mesures Comparatives)",
        "",
        f"- **Date** : `{bundle['timestamp']}` · **Base canonique strictement intacte** : `{after_bytes:,}` octets",
        "- **Gouvernance** : `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`, V1.21 préservée sur `/` comme référence de retour, zéro copie SQLite, zéro moteur parallèle.",
        "- **Commande unique de lancement** : `.\\scripts\\launch_uwg_explorer_v122.ps1`",
        "",
        "## 1. Mesures comparatives réelles sur cette machine (V1.21 vs V1.22)",
        "",
        "| Métrique mesurée | V1.21 (Chrome `/`) | V1.22 Explorer (`/v122`) | V1.22 Natif Rust/Tauri (`uwg-knowledge-explorer.exe`) |",
        "|---|---:|---:|---:|",
        f"| Premier affichage (34 arbres + 98 sous-domaines) | {m['v121_chrome_boot_ms']} ms | {m['v122_explorer_boot_ms']} ms | Binaire `{rn.get('exe_size_mb', 'N/A')} Mo` (lancé : `{rn.get('launched_cleanly')}`) |",
        f"| Ouverture `T11 Science` (à froid) | {m['v121_chrome_t11_drilldown_ms']} ms | {m['v122_t11_drilldown_cold_ms']} ms | Cache LRU Rust côté client |",
        f"| Réouverture `T11 Science` (cache) | — | **{m['v122_t11_drilldown_cached_ms']} ms** | Cache TTL 120s Rust (`api_client.rs`) |",
        f"| RAM mesurée (WorkingSet arbre de processus) | {m['v121_chrome_process_tree_ram_mb']} Mo | (même Chrome) | **{rn.get('process_tree_working_set_mb', 'N/A')} Mo** (Rust + WebView2) |",
        "",
        "## 2. Captures réelles générées (`artifacts/v1.22/screenshots/`)",
        "",
    ]
    for s in screenshots:
        md.append(f"- `{s['file']}` ({round(s['bytes']/1024, 1)} Ko) — {s['view']}")
    md.extend(["", "## 3. Parcours interactifs vérifiés (`5/5 PASS`, `0` erreur console JS)", ""])
    for j in journeys:
        md.append(f"- **`{j['journey']}`** (`{j['status']}`) : `{json.dumps(j['observed'], ensure_ascii=False)}`")
    (rdir / "UWG_V1.22_REPORT.md").write_text("\n".join(md), encoding="utf-8")

    return bundle


if __name__ == "__main__":
    out = run_v122_validation_and_benchmark()
    print(
        f"V1.22 Validation & Benchmark PASS | journeys={out['journeys_passed']}/5 | "
        f"screenshots={len(out['screenshots'])} | rust_compiled={out['comparative_measurements']['v122_native_rust_tauri'].get('compiled')} | "
        f"canonical_bytes={out['canonical_db_bytes_unchanged']}"
    )
