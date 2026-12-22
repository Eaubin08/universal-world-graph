"""E2E tests for UWG V1.15 Full Quality Audit, Tree34 Structural Root, Zero-Hit Search & 2-Tab Browser-History UI."""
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
from worldgraph.obsidia_consumer_client_v110 import ObsidiaReadOnlyConsumerClient
from worldgraph.patrimony_audit_tree34_v115 import run_full_audit_and_build_overlay_v115
from worldgraph.runtime import RuntimeEngine
from worldgraph.tech_ai_geopolitics_v106 import populate_tech_ai_geopolitics_v106
from worldgraph.tree34_overlay_reader_v115 import (
    get_audit_summary_v115,
    get_tree34_branch_view_v115,
    get_tree34_root_view_v115,
)
from worldgraph.universal_frieze_v105 import populate_universal_frieze_v105


def _build_v115_test_db(tmp_path: Path) -> Path:
    db_file = tmp_path / "v115_audit_test.sqlite3"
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
                            "category_id": "I" if i <= 17 else "III",
                            "category_name": "Arbres Fondamentaux" if i <= 17 else "Arbres de Connaissance",
                            "documentary_definition": f"Définition canonique arbre #{i}",
                        }
                    ),
                    "2026-01-01T00:00:00Z",
                ),
            )
        # 1. Numeric ID displayed as title (year_candidate)
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("num-year-1", "entity", json.dumps({"label": "2026", "entity_type": "year_candidate", "domain": "physics"}), "2026-01-01T00:00:00Z"),
        )
        # 2. Missing top-level title recoverable from nested payload (zero invention)
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("nested-rec-1", "concept", json.dumps({"payload": {"title": "Thermodynamic Entropy"}, "domain": "physics"}), "2026-01-01T00:00:00Z"),
        )
        # 3. Truly unrecoverable unclassified node (must remain UNCLASSIFIED & UNRECOVERED — zero artificial padding!)
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("opaque-raw-1", "raw_blob", json.dumps({"flag": True}), "2026-01-01T00:00:00Z"),
        )
        # 4. Duplicate concept pair
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("dup-a", "concept", json.dumps({"label": "Harmonic Oscillator", "domain": "physics"}), "2026-01-01T00:00:00Z"),
        )
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("dup-b", "concept", json.dumps({"label": "Harmonic Oscillator", "domain": "physics"}), "2026-01-01T00:00:00Z"),
        )
        # 5. Established direct link to Tree 11
        conn.execute(
            "INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)",
            ("e-est-t11", "dup-a", "LINKED_TO_TREE34_V107", "tree34-11", "[]", "{}", "physics"),
        )
        # 6. Orphan edge (missing target)
        conn.execute(
            "INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)",
            ("e-orphan-1", "dup-a", "BROKEN_REF", "non-existent-target-999", "[]", "{}", "physics"),
        )
        conn.commit()
    finally:
        conn.close()

    populate_universal_frieze_v105(db_file, persist=True, persist_manifest=False)
    populate_tech_ai_geopolitics_v106(db_file, persist=True, persist_manifest=False)
    populate_discoveries_v107(db_file, persist=True, persist_manifest=False)
    ensure_fts5_index_v101(db_file)
    return db_file


def test_v115_audit_derived_overlay_and_no_artificial_100pct(tmp_path: Path):
    db_file = _build_v115_test_db(tmp_path)
    before_bytes = db_file.stat().st_size
    overlay_file = tmp_path / "derived_overlay.sqlite3"

    summary = run_full_audit_and_build_overlay_v115(db_file, overlay_file, report_dir=tmp_path)
    assert db_file.stat().st_size == before_bytes
    assert summary["strict_read_only_canonical_verified"] is True
    assert summary["governance"]["freeze_mutations"] == "HOLD"
    assert summary["governance"]["kx108_authority"] == "UNCHANGED"

    qa = summary["quality_audit"]
    assert qa["original_title_status"]["NUMERIC_ID_AS_TITLE"] >= 1
    assert qa["recovered_titles_from_nested_payload"] >= 1
    assert qa["orphan_edges_count"] >= 1
    assert qa["duplicate_groups_count"] >= 1

    t34 = summary["tree34_organization"]
    assert t34["distinct_nodes_established"] >= 35  # 34 roots + dup-a
    assert t34["distinct_nodes_unclassified"] >= 1  # opaque-raw-1 stays honestly unclassified!
    assert t34["no_artificial_100pct_padding"] is True
    assert len(summary["per_tree_metrics"]) == 34

    # Verify overlay reader
    conn = sqlite3.connect(f"file:{db_file.resolve().as_posix()}?mode=ro", uri=True)
    try:
        root_view = get_tree34_root_view_v115(conn, overlay_path=overlay_file, min_bridge_weight=1)
        assert root_view["overlay_active"] is True
        assert len(root_view["trees"]) == 34
        branch = get_tree34_branch_view_v115(conn, tree_id=11, status_filter="ESTABLISHED", overlay_path=overlay_file)
        assert branch["status"] == "OK"
        assert any(n["id"] == "dup-a" and n["tree34_status"] == "ESTABLISHED" for n in branch["nodes"])
        audit = get_audit_summary_v115(overlay_file)
        assert audit["status"] == "OK"
    finally:
        conn.close()


def test_v115_zero_hit_search_two_tabs_history_and_obsidia_operators(tmp_path: Path):
    db_file = _build_v115_test_db(tmp_path)
    before_bytes = db_file.stat().st_size
    eng = RuntimeEngine(str(db_file), read_only=True)
    srv = create_server(eng, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        # 1. Zero-hit search MUST return NO_RESULTS and NEVER open a default notion
        q_url = f"http://127.0.0.1:{port}/v1/explore/graph?q={urllib.parse.quote('xyzzy_introuvable_99999')}"
        with urllib.request.urlopen(q_url, timeout=5) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert data["status"] == "NO_RESULTS"
            assert data["center_id"] is None
            assert data["nodes"] == []
            assert data["edges"] == []

        # 2. Obsidia client: distinct executed vs proposed operators
        client = ObsidiaReadOnlyConsumerClient(f"http://127.0.0.1:{port}", timeout=10.0)
        q_res = client.query("quantum mechanics semiconductor", limit=6, execute=True)
        assert "operators_executed" in q_res
        assert "operators_proposed_not_executed" in q_res
        assert "exploration.transversal" in q_res["operators_proposed_not_executed"]
        assert "exploration.transversal" not in q_res["operators_executed"]

        # 3. UI HTML has exactly 2 tabs (Vision globale + Stack Obsidia) & true browser history API
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
            assert 'data-tab="global"' in html
            assert 'data-tab="stack"' in html
            assert "Vision globale" in html
            assert "Stack Obsidia" in html
            assert "window.history.pushState" in html
            assert "window.history.replaceState" in html
            assert 'addEventListener("popstate"' in html
            assert "/static/cytoscape.min.js" in html

        # 4. Mutations strictly blocked & zero bytes changed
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
