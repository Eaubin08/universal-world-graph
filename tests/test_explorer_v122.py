"""E2E tests for UWG V1.22 / V1.22.1 Knowledge Explorer x Rust (V1.12/V1.13 visual restoration, native Tauri window proof & rollback)."""
from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request

import pytest

from scripts.validate_ui_v121_browser import find_chrome_binary
from scripts.validate_v122_1_native_and_visual import RUST_RELEASE_EXE, run_v122_1_validation
from scripts.validate_v122_3_native_stack import run_v122_3_validation
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine
from worldgraph.semantic_qualification_v119 import DEFAULT_V119_DB_PATH
from worldgraph.tree34_taxonomy_v118 import DEFAULT_V118_DB_PATH


@pytest.mark.skipif(
    not (DEFAULT_V118_DB_PATH.exists() and DEFAULT_V119_DB_PATH.exists()),
    reason="Real V1.18/V1.19 derived layers not built",
)
def test_v122_preserves_v121_and_exposes_explorer_routes_and_connections():
    before_bytes = CANONICAL_DB_PATH.stat().st_size
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        # 1. V1.21 remains intact at / as functional reference & rollback
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=10) as r:
            v121_html = r.read().decode("utf-8")
        assert "UWG V1.21" in v121_html
        assert 'data-tab="global"' in v121_html

        # 2. V1.22.1 Knowledge Explorer served cleanly at /v122/ (with /v122 redirect, zero onerror hacks)
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v122", timeout=10) as r:
            v122_html = r.read().decode("utf-8")
        assert "Univers de la connaissance" in v122_html
        assert "Stack Obsidia" in v122_html
        assert "onerror=" not in v122_html.lower()
        assert 'href="./styles.css"' in v122_html
        assert 'src="./app.js"' in v122_html
        assert 'data-mode="visual"' in v122_html
        assert 'data-mode="cards"' in v122_html
        assert 'data-mode="list"' in v122_html

        # 3. V1.22 rollback preserved at /v122-rollback/
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v122-rollback/", timeout=10) as r:
            assert r.status == 200

        # 4. Tree34 endpoint exposes connections_count for Explorer columns
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v120/tree34?tax_id=T11.1.4.1&limit=10", timeout=15) as r:
            d = json.loads(r.read().decode("utf-8"))
        assert d["status"] == "OK"
        assert len(d["sample_qualified_objects"]) >= 1
        assert "connections_count" in d["sample_qualified_objects"][0]

        # 5. Mutations strictly forbidden (HTTP 403)
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/v1/assertions",
            data=json.dumps({"text": "blocked"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with pytest.raises(urllib.error.HTTPError) as exc:
            urllib.request.urlopen(req, timeout=5)
        assert exc.value.code == 403
    finally:
        server.shutdown()
        server.server_close()
        engine.store.db.close()

    assert CANONICAL_DB_PATH.stat().st_size == before_bytes


@pytest.mark.skipif(
    find_chrome_binary() is None or not (DEFAULT_V118_DB_PATH.exists() and DEFAULT_V119_DB_PATH.exists()),
    reason="Chrome or real V1.18/V1.19 derived layers unavailable",
)
def test_v122_interactive_validation_screenshots_and_benchmark():
    res = run_v122_1_validation()
    assert res["journeys_passed"] == 4
    assert len(res["screenshots"]) == 5
    assert res["v121_preserved_at_root"] is True
    assert res["v122_rollback_preserved"] is True
    assert res["zero_onerror_handlers"] is True
    if RUST_RELEASE_EXE.is_file():
        assert res["native_rust_tauri_window_proof"]["styled_dark_ui_confirmed"] is True


@pytest.mark.skipif(
    find_chrome_binary() is None or not (DEFAULT_V118_DB_PATH.exists() and DEFAULT_V119_DB_PATH.exists()),
    reason="Chrome or real V1.18/V1.19 derived layers unavailable",
)
def test_v122_2_autonomous_obsidia_stack_navigation_and_scope():
    res = run_v122_3_validation()
    assert res["journeys_passed"] == 4
    assert len(res["screenshots"]) == 5
    assert res["native_stale_server_recovery"]["managed_compatible_server_spawned"] is True
    assert res["native_cold_start"]["auto_started_server_200_ok"] is True
    assert res["native_cold_start"]["adapter_available_items"] >= 29
    assert res["native_cold_start"]["used_in_reasoning_count"] == 0
    if RUST_RELEASE_EXE.is_file():
        assert res["native_stale_server_recovery"]["univers_capture"]["styled_dark_ui_confirmed"] is True
        assert res["native_stale_server_recovery"]["stack_capture"]["styled_dark_ui_confirmed"] is True
