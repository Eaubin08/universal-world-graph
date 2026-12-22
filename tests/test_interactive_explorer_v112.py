"""E2E tests for UWG V1.12 Dynamic Visual Mind-Map Explorer (French/English search, resolved labels, strict read-only)."""
from __future__ import annotations

import json
import sqlite3
import threading
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import pytest

from worldgraph.discoveries_enrichment_v107 import populate_discoveries_v107
from worldgraph.generic_exploitation_v097 import ensure_fts5_index_v101
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine
from worldgraph.tech_ai_geopolitics_v106 import populate_tech_ai_geopolitics_v106
from worldgraph.universal_frieze_v105 import populate_universal_frieze_v105


def _build_explorer_test_db(tmp_path: Path) -> Path:
    db_file = tmp_path / "v112_explorer_test.sqlite3"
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
                (f"tree34-{i:02d}", "taxonomy_tree", json.dumps({"label": f"Arbre du Savoir #{i}"}), "2026-01-01T00:00:00Z"),
            )
        conn.commit()
    finally:
        conn.close()

    populate_universal_frieze_v105(db_file, persist=True, persist_manifest=False)
    populate_tech_ai_geopolitics_v106(db_file, persist=True, persist_manifest=False)
    populate_discoveries_v107(db_file, persist=True, persist_manifest=False)
    ensure_fts5_index_v101(db_file)
    return db_file


def test_v112_interactive_explorer_french_search_and_cross_domain_links(tmp_path: Path):
    db_file = _build_explorer_test_db(tmp_path)
    before_bytes = db_file.stat().st_size
    eng = RuntimeEngine(str(db_file), read_only=True)
    srv = create_server(eng, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        # 1. French search ("quantique") expands to quantum mechanics and bridges multiple domains
        q_url = f"http://127.0.0.1:{port}/v1/explore/graph?q={urllib.parse.quote('quantique')}&depth=2"
        with urllib.request.urlopen(q_url, timeout=5) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert data["status"] == "OK"
            assert data["read_only"] is True
            assert len(data["nodes"]) >= 4
            assert len(data["edges"]) >= 3
            assert len(data["domains_connected"]) >= 2
            assert len(data["steps"]) == 3
            # Every node has a real human label (never a raw UUID)
            for n in data["nodes"]:
                assert n["label"] and not n["label"].startswith("4767021a-")
                assert n["domain_fr"]
                assert n["color"].startswith("#")
            # Edges carry readable French labels
            assert any("quantique" in e["label_fr"] or "rend possible" in e["label_fr"] or "arbre" in e["label_fr"] for e in data["edges"])

        # 2. Direct click/navigation to another node
        nav_url = f"http://127.0.0.1:{port}/v1/explore/graph?node_id=v107-phys-maxwell-electromagnetism&depth=2"
        with urllib.request.urlopen(nav_url, timeout=5) as resp:
            assert resp.status == 200
            nav = json.loads(resp.read().decode("utf-8"))
            assert nav["center_id"] == "v107-phys-maxwell-electromagnetism"
            assert any(n["id"] == "v107-tech-laser-optical-fiber" for n in nav["nodes"])

        # 3. UI root renders the visual explorer
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5) as resp:
            assert resp.status == 200
            html = resp.read().decode("utf-8")
            assert "/v1/explore/graph" in html
            assert "Carte de la Connaissance" in html

        # 4. Mutations remain strictly blocked with 403 and zero bytes modified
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
