"""Real browser & API E2E tests for UWG V1.21 Tree34-Grounded 2-Tab Interface."""
from __future__ import annotations

import json
import sqlite3
import threading
import urllib.error
import urllib.parse
import urllib.request

import pytest

from scripts.validate_ui_v121_browser import find_chrome_binary, run_v121_real_browser_validation
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine
from worldgraph.semantic_qualification_v119 import DEFAULT_V119_DB_PATH
from worldgraph.tree34_taxonomy_v118 import DEFAULT_V118_DB_PATH


@pytest.mark.skipif(
    not (DEFAULT_V118_DB_PATH.exists() and DEFAULT_V119_DB_PATH.exists()),
    reason="Real V1.18/V1.19 derived layers not built",
)
def test_v121_tree34_paginated_filters_object_inspector_and_no_raw_uuid_titles():
    """Verify V1.21 backend endpoints: pagination, hidden technical default, support separation & zero raw UUID titles."""
    before_bytes = CANONICAL_DB_PATH.stat().st_size
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        # 1. Root Tree34 returns 34 roots + 98 subdomains = 132 nodes
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v120/tree34", timeout=15) as r:
            root = json.loads(r.read().decode("utf-8"))
        assert root["total_taxonomy_nodes"] == 132
        assert len(root["roots"]) == 34
        assert len(root["transversal_bridges"]) >= 24

        # 2. Discipline drill-down hides technical traces by default & supports pagination
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v120/tree34?tax_id=T11&page=1&limit=10", timeout=15) as r:
            p1 = json.loads(r.read().decode("utf-8"))
        assert p1["pagination"]["page"] == 1
        assert p1["pagination"]["total_matching"] > 10
        assert p1["pagination"]["has_next"] is True
        assert all(o["semantic_nature"] not in {"EXECUTION_TRACE", "TAXONOMY_META"} for o in p1["sample_qualified_objects"])

        # 3. Object inspector never returns raw UUID as display_title & exposes math + conditions + separated support
        with urllib.request.urlopen(
            f"http://127.0.0.1:{port}/v1/obsidia/v120/object?node_id=v095-derived-oscillator-rlc-isomorphism",
            timeout=15,
        ) as r:
            obj = json.loads(r.read().decode("utf-8"))
        assert obj["status"] == "OK"
        assert "Oscillator" in obj["display_title"]
        assert obj["mathematical_representation"] is not None
        assert "omega_mech=3.0" in obj["mathematical_representation"]["formula"]
        assert "proofs" in obj["documenting_support"] and "memories" in obj["documenting_support"]

        # 4. Paginated exhaustive search returns honest NO_RESULTS on miss
        with urllib.request.urlopen(
            f"http://127.0.0.1:{port}/v1/obsidia/v120/search-objects?q=xyzzy_inexistant_v121",
            timeout=15,
        ) as r:
            miss = json.loads(r.read().decode("utf-8"))
        assert miss["status"] == "NO_RESULTS"
        assert miss["items"] == []

        # 5. Mutations still return HTTP 403
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/v1/assertions",
            data=json.dumps({"text": "forbidden"}).encode("utf-8"),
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
    reason="Headless Chrome or real V1.18/V1.19 derived layers unavailable",
)
def test_v121_real_headless_browser_interactive_journeys():
    """Run real headless Chrome CDP clicks, tab switches, browser history.back()/forward() & all 5 journeys."""
    res = run_v121_real_browser_validation(report_dir=None)
    assert res["browser_console_errors"] == 0
    assert res["journeys_passed"] == 8
    assert res["governance"]["brody_modified"] is False
    assert res["governance"]["p1_modified"] is False
    assert res["governance"]["kx108_authority"] == "UNCHANGED"
