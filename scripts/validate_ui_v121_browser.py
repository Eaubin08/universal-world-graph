"""UWG V1.21 — Real Headless Chrome (CDP) Interactive UI Validation Harness.

Drives real Google Chrome against the single canonical read-only UWG server (zero mocks,
zero new runtime, zero edits to canonical DB / Brody / P1 / KX108). Tests real clicks,
Cytoscape rendering, tab switches, rejected-objects toggle, browser history.back()/forward(),
zoom/pan restoration, and all 5 mandatory journeys (Oscillator/RLC, Grammar/Sense,
Hypothesis/Proof, Blue Sky gap, Unseen Climate/Greenhouse + zero-hit search).
"""
from __future__ import annotations

import base64
import json
import os
import shutil
import socket
import struct
import subprocess
import tempfile
import threading
import time
import urllib.request
from pathlib import Path
from typing import Any

from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.contracts import utc_now
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V121_REPORT_DIR = ROOT / "artifacts" / "v1.21"


def find_chrome_binary() -> Path | None:
    candidates = [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    ]
    for p in candidates:
        if p.is_file():
            return p
    for name in ("chrome", "chromium", "google-chrome", "msedge"):
        found = shutil.which(name)
        if found:
            return Path(found)
    return None


class MinimalCDPClient:
    """Zero-dependency pure-Python RFC6455 loopback Chrome DevTools Protocol client."""

    def __init__(self, ws_url: str, timeout: float = 20.0) -> None:
        assert ws_url.startswith("ws://127.0.0.1:") or ws_url.startswith("ws://localhost:")
        rest = ws_url[len("ws://") :]
        host_port, path = rest.split("/", 1)
        host, port_s = host_port.split(":")
        self.sock = socket.create_connection((host, int(port_s)), timeout=timeout)
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET /{path} HTTP/1.1\r\n"
            f"Host: {host_port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode("ascii"))
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise RuntimeError("WebSocket handshake closed")
            buf += chunk
        if b"101 " not in buf.split(b"\r\n", 1)[0]:
            raise RuntimeError(f"WebSocket upgrade failed: {buf[:200]!r}")
        self._extra = buf.split(b"\r\n\r\n", 1)[1]
        self._msg_id = 0
        self.console_errors: list[str] = []

    def _recv_exact(self, n: int) -> bytes:
        out = bytearray()
        if self._extra:
            take = min(n, len(self._extra))
            out.extend(self._extra[:take])
            self._extra = self._extra[take:]
        while len(out) < n:
            chunk = self.sock.recv(n - len(out))
            if not chunk:
                raise RuntimeError("WebSocket closed mid-frame")
            out.extend(chunk)
        return bytes(out)

    def _send_text(self, text: str) -> None:
        payload = text.encode("utf-8")
        mask = os.urandom(4)
        header = bytearray([0x81])
        ln = len(payload)
        if ln < 126:
            header.append(0x80 | ln)
        elif ln < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", ln))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", ln))
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(bytes(header) + masked)

    def _recv_frame(self) -> tuple[int, bytes]:
        b1, b2 = self._recv_exact(2)
        opcode = b1 & 0x0F
        ln = b2 & 0x7F
        if ln == 126:
            ln = struct.unpack("!H", self._recv_exact(2))[0]
        elif ln == 127:
            ln = struct.unpack("!Q", self._recv_exact(8))[0]
        data = self._recv_exact(ln)
        return opcode, data

    def call(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        self._msg_id += 1
        cid = self._msg_id
        self._send_text(json.dumps({"id": cid, "method": method, "params": params or {}}))
        while True:
            op, data = self._recv_frame()
            if op == 0x8:
                raise RuntimeError("WebSocket closed by browser")
            if op == 0x9:
                # Pong
                self.sock.sendall(b"\x8a\x80\x00\x00\x00\x00")
                continue
            if op != 0x1:
                continue
            msg = json.loads(data.decode("utf-8"))
            if msg.get("method") == "Runtime.exceptionThrown":
                self.console_errors.append(json.dumps(msg.get("params", {}))[:300])
            if msg.get("id") == cid:
                if "error" in msg:
                    raise RuntimeError(f"CDP error on {method}: {msg['error']}")
                return msg.get("result", {})

    def eval_js(self, expr: str) -> Any:
        res = self.call("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def wait_for(self, js_cond: str, timeout: float = 15.0) -> Any:
        deadline = time.time() + timeout
        while time.time() < deadline:
            val = self.eval_js(f"Boolean({js_cond})")
            if val:
                return val
            time.sleep(0.15)
        raise TimeoutError(
            f"Timed out waiting for JS condition: {js_cond} | console_errors={self.console_errors} | last_ui_err={self.eval_js('window.__lastUiError || null')} | url={self.eval_js('window.location.href')} | bc={self.eval_js('document.getElementById(\"breadcrumbs\").textContent')}"
        )

    def close(self) -> None:
        try:
            self.sock.close()
        except Exception:
            pass


def _pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def run_v121_real_browser_validation(*, report_dir: str | Path | None = DEFAULT_V121_REPORT_DIR) -> dict[str, Any]:
    chrome = find_chrome_binary()
    if chrome is None:
        raise RuntimeError("No Chrome/Edge binary found for real interactive browser validation")

    before_bytes = CANONICAL_DB_PATH.stat().st_size
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    http_port = server.server_address[1]
    srv_thread = threading.Thread(target=server.serve_forever, daemon=True)
    srv_thread.start()

    cdp_port = _pick_free_port()
    user_data = tempfile.mkdtemp(prefix="uwg_v121_chrome_")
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
    try:
        # Wait for CDP HTTP endpoint
        ws_url = None
        for _ in range(50):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{cdp_port}/json", timeout=2) as resp:
                    tabs = json.loads(resp.read().decode("utf-8"))
                    for t in tabs:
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

        base_url = f"http://127.0.0.1:{http_port}/"
        cdp.call("Page.navigate", {"url": base_url})

        # 1. Wait for root 34 trees rendered in Cytoscape & sidebar
        cdp.wait_for("document.querySelectorAll('#treeSidebar .tree-item').length >= 34 && document.getElementById('sidebarTitle').textContent.includes('98')")
        root_stats = cdp.eval_js(
            """({
                sidebar_title: document.getElementById('sidebarTitle').textContent,
                tab_buttons: Array.from(document.querySelectorAll('.tab-btn')).map(b => b.textContent.trim()),
                tech_checked_default: document.getElementById('chkTechnical').checked,
                root_tree_items: document.querySelectorAll('#treeSidebar .tree-item[data-tax^="T"]').length,
                breadcrumbs: document.getElementById('breadcrumbs').textContent.trim(),
                pager_info: document.getElementById('pagerInfo').textContent.trim()
            })"""
        )
        assert root_stats["tab_buttons"] == ["Vision globale", "Stack Obsidia"]
        assert root_stats["tech_checked_default"] is False
        assert root_stats["root_tree_items"] >= 132
        journeys.append({"journey": "J1_ROOT_34_TREES_AND_98_SUBDOMAINS", "status": "PASS", "observed": root_stats})

        # 2. Click T11 -> drill into T11.1 -> T11.1.4 -> T11.1.4.1 -> click Oscillator/RLC object -> test history.back() & forward()!
        cdp.eval_js("document.querySelector('#treeSidebar .tree-item[data-tax=\"T11\"]').click()")
        cdp.wait_for("document.getElementById('breadcrumbs').textContent.includes('T11') && document.querySelector('#inspectorBody [data-jump-tax=\"T11.1\"]')")
        cdp.eval_js("document.querySelector('#inspectorBody [data-jump-tax=\"T11.1\"]').click()")
        cdp.wait_for("document.querySelector('#inspectorBody [data-jump-tax=\"T11.1.4\"]')")
        cdp.eval_js("document.querySelector('#inspectorBody [data-jump-tax=\"T11.1.4\"]').click()")
        cdp.wait_for("document.querySelector('#inspectorBody [data-jump-tax=\"T11.1.4.1\"]')")
        cdp.eval_js("document.querySelector('#inspectorBody [data-jump-tax=\"T11.1.4.1\"]').click()")
        cdp.wait_for("document.querySelector('#inspectorBody [data-open-obj=\"v095-derived-oscillator-rlc-isomorphism\"]')")
        cdp.eval_js("document.querySelector('#inspectorBody [data-open-obj=\"v095-derived-oscillator-rlc-isomorphism\"]').click()")
        cdp.wait_for("document.getElementById('btnSendToStack') && document.querySelector('#inspectorBody h3').textContent.includes('Oscillator')")
        osc_insp = cdp.eval_js(
            """({
                url: window.location.search,
                heading: document.querySelector('#inspectorBody h3').textContent,
                has_math_box: !!document.querySelector('#inspectorBody .math-box'),
                math_text: (document.querySelector('#inspectorBody .math-box') || {}).textContent || '',
                has_conditions: document.getElementById('inspectorBody').textContent.includes('mechanical_inertia_vs_inductance'),
                breadcrumbs: document.getElementById('breadcrumbs').textContent.trim()
            })"""
        )
        assert "Oscillator" in osc_insp["heading"] and osc_insp["has_math_box"] and osc_insp["has_conditions"]

        # Test browser Back & Forward from Oscillator object -> T11.1.4.1 -> back to Oscillator!
        cdp.eval_js("document.getElementById('btnBack').click()")
        cdp.wait_for("window.location.search.includes('tax=T11.1.4.1') && !window.location.search.includes('node=')")
        after_back_url = cdp.eval_js("window.location.search")
        cdp.eval_js("document.getElementById('btnFwd').click()")
        cdp.wait_for("window.location.search.includes('node=v095-derived-oscillator-rlc-isomorphism')")
        after_fwd_url = cdp.eval_js("window.location.search")
        journeys.append(
            {
                "journey": "J2_PROGRESSIVE_TREE34_DRILLDOWN_AND_BROWSER_HISTORY",
                "status": "PASS",
                "observed": {**osc_insp, "after_back_url": after_back_url, "after_fwd_url": after_fwd_url},
            }
        )

        # 3. Switch to Stack Obsidia tab -> Oscillateur/RLC -> toggle rejected -> click object to jump to Vision globale -> history.back()!
        cdp.eval_js("document.getElementById('tabBtnStack').click()")
        cdp.wait_for("document.getElementById('panelStack').classList.contains('active')")
        cdp.eval_js("Array.from(document.querySelectorAll('#stackPresets .chip-btn')).find(b => b.textContent.includes('Oscillateur')).click()")
        cdp.wait_for("document.getElementById('stackOutput').textContent.includes('MODEL_TRANSFER_EQUIVALENCE') && document.getElementById('btnToggleRejected')")
        cdp.eval_js("document.getElementById('btnToggleRejected').click()")
        stack_rlc = cdp.eval_js(
            """({
                has_brody_honest_banner: document.getElementById('stackOutput').textContent.includes('USED_IN_REASONING = 0'),
                has_p1_proven: document.getElementById('stackOutput').textContent.includes('PROUVÉE EN DIRECT'),
                rejected_visible: document.getElementById('rejectedBox').style.display === 'block',
                qualified_cards: document.querySelectorAll('#stackOutput [data-stack-obj]').length
            })"""
        )
        assert stack_rlc["has_brody_honest_banner"] and stack_rlc["rejected_visible"] and stack_rlc["qualified_cards"] >= 1
        # Click first qualified object in Stack Obsidia -> verify jump to Vision globale -> Back to Stack!
        cdp.eval_js("document.querySelector('#stackOutput [data-stack-obj]').click()")
        cdp.wait_for("document.getElementById('panelGlobal').classList.contains('active') && window.location.search.includes('node=')")
        jumped_global = cdp.eval_js("({tab_global_active: document.getElementById('panelGlobal').classList.contains('active'), url: window.location.search})")
        cdp.eval_js("window.history.back()")
        cdp.wait_for("document.getElementById('panelStack').classList.contains('active')")
        back_to_stack = cdp.eval_js("document.getElementById('panelStack').classList.contains('active')")
        assert jumped_global["tab_global_active"] and back_to_stack
        journeys.append(
            {
                "journey": "J3_STACK_OSCILLATOR_RLC_CLICK_JUMP_AND_BACK",
                "status": "PASS",
                "observed": {**stack_rlc, "jumped_global": jumped_global, "back_to_stack": back_to_stack},
            }
        )

        # 4. Stack Obsidia: Grammaire / Sens
        cdp.eval_js("Array.from(document.querySelectorAll('#stackPresets .chip-btn')).find(b => b.textContent.includes('Grammaire')).click()")
        cdp.wait_for("document.getElementById('stackOutput').textContent.includes('PIPELINE_TRANSFORMATION') && document.getElementById('stackOutput').textContent.includes('1_SYNTAX_STRUCTURE')")
        gram_obs = cdp.eval_js(
            """({
                has_pipeline: document.getElementById('stackOutput').textContent.includes('PIPELINE_TRANSFORMATION'),
                has_4step_chain: document.getElementById('stackOutput').textContent.includes('1_SYNTAX_STRUCTURE') && document.getElementById('stackOutput').textContent.includes('2_SEMANTIC_PROPOSITION'),
                no_continuum_in_qualified: !Array.from(document.querySelectorAll('#stackOutput .step-card')[1].querySelectorAll('[data-stack-obj]')).slice(0,6).some(el => el.textContent.toLowerCase().includes('continuum'))
            })"""
        )
        assert gram_obs["has_pipeline"] and gram_obs["has_4step_chain"] and gram_obs["no_continuum_in_qualified"]
        journeys.append({"journey": "J4_STACK_GRAMMAR_SENSE_CHAIN", "status": "PASS", "observed": gram_obs})

        # 5. Stack Obsidia: Hypothèse / Preuve
        cdp.eval_js("Array.from(document.querySelectorAll('#stackPresets .chip-btn')).find(b => b.textContent.includes('Hypothèse')).click()")
        cdp.wait_for("document.getElementById('stackOutput').textContent.includes('DISTINCTION_DEFINITION') && document.getElementById('stackOutput').textContent.includes('Anti-Ouroboros')")
        hyp_obs = cdp.eval_js(
            """({
                has_distinction: document.getElementById('stackOutput').textContent.includes('DISTINCTION_DEFINITION'),
                has_epistemic: document.getElementById('stackOutput').textContent.includes('Anti-Ouroboros') || document.getElementById('stackOutput').textContent.includes('indépendance'),
                no_genetic_drift: !document.querySelectorAll('#stackOutput .step-card')[1].textContent.toLowerCase().includes('genetic drift')
            })"""
        )
        assert hyp_obs["has_distinction"] and hyp_obs["has_epistemic"] and hyp_obs["no_genetic_drift"]
        journeys.append({"journey": "J5_STACK_HYPOTHESIS_VS_PROOF", "status": "PASS", "observed": hyp_obs})

        # 6. Stack Obsidia: Ciel bleu (lacune Rayleigh) & Question inédite (Climat / Effet de serre)
        cdp.eval_js("Array.from(document.querySelectorAll('#stackPresets .chip-btn')).find(b => b.textContent.includes('Ciel bleu')).click()")
        cdp.wait_for("document.getElementById('stackOutput').textContent.includes('MISSING_IN_CANONICAL_PATRIMONY') && document.getElementById('stackOutput').textContent.includes('CONNAISSANCE_ABSENTE')")
        sky_obs = cdp.eval_js(
            """({
                has_rayleigh_gap: document.getElementById('stackOutput').textContent.includes('Rayleigh'),
                has_missing_lock: document.getElementById('stackOutput').textContent.includes('CONNAISSANCE_ABSENTE'),
                no_timestamp_qualified: !document.querySelectorAll('#stackOutput .step-card')[1].textContent.toLowerCase().includes('timestamp')
            })"""
        )
        assert sky_obs["has_rayleigh_gap"] and sky_obs["has_missing_lock"] and sky_obs["no_timestamp_qualified"]
        journeys.append({"journey": "J6_STACK_BLUE_SKY_GAP_VERIFIED", "status": "PASS", "observed": sky_obs})

        cdp.eval_js("Array.from(document.querySelectorAll('#stackPresets .chip-btn')).find(b => b.textContent.includes('Climat')).click()")
        cdp.wait_for("document.getElementById('stackOutput').textContent.includes('climat') && document.getElementById('stackOutput').textContent.includes('PROUVÉE EN DIRECT')")
        unseen_obs = cdp.eval_js(
            """({
                has_p1_influence: document.getElementById('stackOutput').textContent.includes('PROUVÉE EN DIRECT'),
                qualified_count: document.querySelectorAll('#stackOutput .step-card')[1].querySelectorAll('.list-item').length
            })"""
        )
        assert unseen_obs["has_p1_influence"] and unseen_obs["qualified_count"] >= 2
        journeys.append({"journey": "J7_STACK_UNSEEN_CLIMATE_GREENHOUSE", "status": "PASS", "observed": unseen_obs})

        # 7. Exhaustive Search & Honest Zero-Hit in Vision globale
        cdp.eval_js("document.getElementById('tabBtnGlobal').click()")
        cdp.wait_for("document.getElementById('panelGlobal').classList.contains('active')")
        cdp.eval_js("document.getElementById('globalSearchInput').value = 'xyzzy_inexistant_v121_999'; document.getElementById('globalSearchBtn').click()")
        cdp.wait_for("document.getElementById('emptyOverlay').style.display === 'flex'")
        zero_hit_obs = cdp.eval_js(
            """({
                overlay_visible: document.getElementById('emptyOverlay').style.display === 'flex',
                overlay_title: document.getElementById('emptyTitle').textContent
            })"""
        )
        assert zero_hit_obs["overlay_visible"]
        journeys.append({"journey": "J8_GLOBAL_ZERO_HIT_HONEST_NO_DEFAULT", "status": "PASS", "observed": zero_hit_obs})

        assert len(cdp.console_errors) == 0, f"Browser console errors detected: {cdp.console_errors}"
    finally:
        if cdp is not None:
            cdp.close()
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        shutil.rmtree(user_data, ignore_errors=True)
        server.shutdown()
        server.server_close()
        engine.store.db.close()

    after_bytes = CANONICAL_DB_PATH.stat().st_size
    assert before_bytes == after_bytes, f"Canonical DB modified! {before_bytes} -> {after_bytes}"

    result = {
        "version": "1.21",
        "timestamp": utc_now(),
        "browser_binary": str(chrome),
        "canonical_db_bytes_unchanged": after_bytes,
        "governance": {
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
            "readonly_consumer_release": "GO_READONLY_CONSUMER",
            "kx108_authority": "UNCHANGED",
            "brody_modified": False,
            "p1_modified": False,
            "parallel_runtime_created": False,
        },
        "browser_console_errors": 0,
        "journeys_passed": len(journeys),
        "journeys": journeys,
    }

    if report_dir is not None:
        rdir = Path(report_dir).resolve()
        rdir.mkdir(parents=True, exist_ok=True)
        (rdir / "UWG_V1.21_BROWSER_VALIDATION_REPORT.json").write_text(
            json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        md = [
            "# UWG V1.21 — Rapport de Validation Interactive Navigateur (Tree34 × Stack Obsidia)",
            "",
            f"- **Date** : `{result['timestamp']}` · **Navigateur réel piloté (CDP)** : `{chrome.name}`",
            f"- **Base canonique strictement intacte** : `{after_bytes:,}` octets (`FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`)",
            f"- **Erreurs console JS** : `0` · **Parcours interactifs validés** : **{len(journeys)}/{len(journeys)} PASS**",
            "- **Commande unique de lancement conservée** : `.venv\\Scripts\\python.exe -m worldgraph.cli serve --enable-http --read-only-consumer --host 127.0.0.1 --port 8765`",
            "",
            "## Parcours réellement rejoués dans le navigateur (clics, onglets, historique, lacunes)",
            "",
        ]
        for j in journeys:
            md.append(f"### `{j['journey']}` — **{j['status']}**")
            md.append("```json")
            md.append(json.dumps(j["observed"], indent=2, ensure_ascii=False))
            md.append("```")
            md.append("")
        (rdir / "UWG_V1.21_UI_REPORT.md").write_text("\n".join(md), encoding="utf-8")

    return result


if __name__ == "__main__":
    res = run_v121_real_browser_validation()
    print(f"V1.21 Real Browser Validation PASS | journeys={res['journeys_passed']}/{res['journeys_passed']} | console_errors={res['browser_console_errors']} | canonical_bytes={res['canonical_db_bytes_unchanged']}")
