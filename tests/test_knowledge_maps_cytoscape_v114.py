"""E2E tests for UWG V1.14 Unified Cytoscape.js Knowledge Maps UI, Tree34 folders, Real Sources & Operator Distinction."""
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


def _build_maps_test_db(tmp_path: Path) -> Path:
    db_file = tmp_path / "v114_knowledge_maps_test.sqlite3"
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
                (
                    f"tree34-{i:02d}",
                    "taxonomy_tree",
                    json.dumps(
                        {
                            "name": f"Arbre Test #{i}",
                            "tree_id": str(i),
                            "category_id": "I" if i <= 17 else "II",
                            "category_name": "Arbres Fondamentaux" if i <= 17 else "Arbres Cognitifs",
                            "documentary_definition": f"Définition de l'arbre #{i}",
                        }
                    ),
                    "2026-01-01T00:00:00Z",
                ),
            )
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            (
                "src-phys-1",
                "source",
                json.dumps({"label": "Classical Mechanics & RLC Circuit Reference"}),
                "2026-01-01T00:00:00Z",
            ),
        )
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            (
                "v095-derived-oscillator-rlc-isomorphism",
                "derived_knowledge",
                json.dumps(
                    {
                        "label": "Damped Oscillator <-> RLC Structural Isomorphism",
                        "domain": "physics",
                        "summary": "Maps damped mechanical oscillator equations to electrical RLC circuits.",
                        "provenance_ids": ["src-phys-1"],
                    }
                ),
                "2026-01-01T00:00:00Z",
            ),
        )
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            (
                "v096-struct-feedback-regulation",
                "derived_knowledge",
                json.dumps(
                    {
                        "label": "Feedback-Regulation & Sensitivity Attenuation Structure",
                        "domain": "systems_technology",
                        "summary": "Negative feedback stabilizes coupled electrical and biological systems.",
                    }
                ),
                "2026-01-01T00:00:00Z",
            ),
        )
        conn.execute(
            "INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                "e-osc-fb",
                "v095-derived-oscillator-rlc-isomorphism",
                "STRUCTURE_PREMISE_BRIDGE_V096",
                "v096-struct-feedback-regulation",
                "[]",
                json.dumps({"relation": "structural_isomorphism_bridge"}),
                "physics",
            ),
        )
        conn.commit()
    finally:
        conn.close()

    populate_universal_frieze_v105(db_file, persist=True, persist_manifest=False)
    populate_tech_ai_geopolitics_v106(db_file, persist=True, persist_manifest=False)
    populate_discoveries_v107(db_file, persist=True, persist_manifest=False)
    ensure_fts5_index_v101(db_file)
    return db_file


def test_v114_cytoscape_maps_tree34_sources_and_oscillator_rlc(tmp_path: Path):
    db_file = _build_maps_test_db(tmp_path)
    before_bytes = db_file.stat().st_size
    eng = RuntimeEngine(str(db_file), read_only=True)
    srv = create_server(eng, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        # 1. Local Cytoscape.js bundle is served cleanly without external CDN
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/static/cytoscape.min.js", timeout=5) as resp:
            assert resp.status == 200
            assert "javascript" in resp.headers.get("Content-Type", "")
            js_bytes = resp.read()
            assert len(js_bytes) > 100_000

        # 2. Overview returns Tree34 grouped by categories
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/explore/overview", timeout=5) as resp:
            ov = json.loads(resp.read().decode("utf-8"))
            assert ov["totals"]["tree34_count"] == 34
            assert len(ov["tree34_categories"]) == 2
            assert sum(len(c["trees"]) for c in ov["tree34_categories"]) == 34

        # 3. French search "oscillateur" uses FTS5 (f.node_id) and lands on Oscillator <-> RLC isomorphism
        q_url = f"http://127.0.0.1:{port}/v1/explore/graph?q={urllib.parse.quote('oscillateur')}&depth=2"
        with urllib.request.urlopen(q_url, timeout=5) as resp:
            g = json.loads(resp.read().decode("utf-8"))
            assert g["fts5_used"] is True
            assert g["center_id"] == "v095-derived-oscillator-rlc-isomorphism"
            assert any(e["cross_domain"] for e in g["edges"])

        # 4. Node detail returns real SQLite documentary sources + direct links
        n_url = f"http://127.0.0.1:{port}/v1/explore/node?node_id=v095-derived-oscillator-rlc-isomorphism"
        with urllib.request.urlopen(n_url, timeout=5) as resp:
            det = json.loads(resp.read().decode("utf-8"))
            assert det["status"] == "OK"
            assert any(s["id"] == "src-phys-1" for s in det["sources"])
            assert any(l["target"]["id"] == "v096-struct-feedback-regulation" and l["cross_domain"] for l in det["direct_links"])

        # 5. Mutations remain strictly blocked and DB untouched byte-for-byte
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
