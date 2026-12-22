"""E2E tests for UWG V1.13 Complete Core Universe Overview, Group/Domain Drill-Down & Obsidia Stack Simulator."""
from __future__ import annotations

import json
import sqlite3
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from worldgraph.discoveries_enrichment_v107 import populate_discoveries_v107
from worldgraph.generic_exploitation_v097 import ensure_fts5_index_v101
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine
from worldgraph.tech_ai_geopolitics_v106 import populate_tech_ai_geopolitics_v106
from worldgraph.universal_frieze_v105 import populate_universal_frieze_v105


def _build_overview_test_db(tmp_path: Path) -> Path:
    db_file = tmp_path / "v113_overview_test.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        for i in range(1, 35):
            conn.execute(
                "INSERT INTO nodes VALUES (?, ?, ?, ?)",
                (f"tree34-{i:02d}", "taxonomy_tree", json.dumps({"label": f"Arbre #{i}"}), "2026-01-01T00:00:00Z"),
            )
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("law-1", "scientific_law", json.dumps({"label": "Conservation of Energy", "domain": "physics"}), "2026-01-01T00:00:00Z"),
        )
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("meth-1", "scientific_method", json.dumps({"label": "Spectral Graph Analysis", "domain": "mathematics"}), "2026-01-01T00:00:00Z"),
        )
        conn.commit()
    finally:
        conn.close()

    populate_universal_frieze_v105(db_file, persist=True, persist_manifest=False)
    populate_tech_ai_geopolitics_v106(db_file, persist=True, persist_manifest=False)
    populate_discoveries_v107(db_file, persist=True, persist_manifest=False)
    ensure_fts5_index_v101(db_file)
    return db_file


def test_v113_complete_overview_and_group_domain_drilldown(tmp_path: Path):
    db_file = _build_overview_test_db(tmp_path)
    before_bytes = db_file.stat().st_size
    eng = RuntimeEngine(str(db_file), read_only=True)
    srv = create_server(eng, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        # 1. Complete overview accounts for 100% of nodes & edges, 15 dimensions, 4 forms, capabilities, frieze
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/explore/overview", timeout=5) as resp:
            assert resp.status == 200
            ov = json.loads(resp.read().decode("utf-8"))
            assert ov["status"] == "OK"
            assert ov["read_only"] is True
            assert sum(g["node_count"] for g in ov["groups"]) == ov["totals"]["nodes"]
            assert sum(d["edge_count"] for d in ov["domain_groups"]) == ov["totals"]["relations"]
            assert len(ov["dimensions"]) == 15
            assert len(ov["four_forms"]) == 4
            assert ov["totals"]["contracts"] >= 3000
            assert len(ov["frieze"]) >= 50

        # 2. Group drill-down (frieze_geopolitics)
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/explore/cluster?group=frieze_geopolitics&limit=15", timeout=5) as resp:
            assert resp.status == 200
            cl = json.loads(resp.read().decode("utf-8"))
            assert cl["status"] == "OK"
            assert len(cl["nodes"]) >= 5
            assert cl["center_id"] is not None

        # 3. Domain group drill-down (physics_cosmo)
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/explore/cluster?domain_group=physics_cosmo&limit=15", timeout=5) as resp:
            assert resp.status == 200
            dc = json.loads(resp.read().decode("utf-8"))
            assert dc["status"] == "OK"
            assert len(dc["nodes"]) >= 2

        # 4. UI root contains Complete Overview + Stack Simulator
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5) as resp:
            assert resp.status == 200
            html = resp.read().decode("utf-8")
            assert "/v1/explore/tree34/root" in html
            assert "/v1/explore/tree34/branch" in html
            assert "/static/cytoscape.min.js" in html

        # 5. Mutations remain strictly blocked and DB unchanged byte-for-byte
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/v1/assertions",
            data=json.dumps({"text": "blocked"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with pytest.raises(urllib.error.HTTPError) as exc:
            urllib.request.urlopen(req, timeout=5)
        assert exc.value.code == 403
        assert db_file.stat().st_size == before_bytes
    finally:
        srv.shutdown()
        srv.server_close()
        eng.close()
