"""Tests for UWG V1.02 Incremental FTS5 Sync Triggers & Strict Read-Only Fast execute=True."""
from __future__ import annotations

import json
import sqlite3
import threading
import urllib.request
from pathlib import Path

from worldgraph.generic_exploitation_v097 import ensure_fts5_index_v101, query_patrimony_by_content_v097
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine


def _init_db(db_path: Path) -> None:
    conn = sqlite3.connect(str(db_path))
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE IF NOT EXISTS edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        conn.commit()
    finally:
        conn.close()


def test_v102_fts5_triggers_insert_update_delete_and_synthetic_filter(tmp_path: Path):
    db_file = tmp_path / "v102_triggers.sqlite3"
    _init_db(db_file)
    res = ensure_fts5_index_v101(db_file)
    assert res["fts5_triggers_active"] is True

    conn = sqlite3.connect(str(db_file))
    try:
        with conn:
            conn.execute(
                "INSERT INTO nodes VALUES (?, ?, ?, ?)",
                ("n-quantum", "concept", json.dumps({"label": "Quantum Entanglement Coherence", "domain": "physics"}), "2026-12-18T20:00:00Z"),
            )
            conn.execute(
                "INSERT INTO nodes VALUES (?, ?, ?, ?)",
                ("synth-quantum", "MemoryRepresentation", json.dumps({"label": "Quantum Synthetic", "synthetic": True}), "2026-12-11 12:55:28"),
            )
        q1 = query_patrimony_by_content_v097(db_file, "quantum entanglement", limit=5)
        assert q1["fts5_used"] is True
        assert [m["id"] for m in q1["matched_nodes"]] == ["n-quantum"]

        # Update node -> FTS5 updates automatically
        with conn:
            conn.execute(
                "UPDATE nodes SET payload = ? WHERE id = ?",
                (json.dumps({"label": "Superconducting Flux Quantization", "domain": "physics"}), "n-quantum"),
            )
        q2 = query_patrimony_by_content_v097(db_file, "superconducting flux", limit=5)
        assert [m["id"] for m in q2["matched_nodes"]] == ["n-quantum"]

        # Delete node -> FTS5 removes automatically
        with conn:
            conn.execute("DELETE FROM nodes WHERE id = ?", ("n-quantum",))
        q3 = query_patrimony_by_content_v097(db_file, "superconducting flux", limit=5)
        assert q3["matched_nodes"] == []
    finally:
        conn.close()


def test_v102_http_execute_true_strictly_readonly(tmp_path: Path):
    db_file = tmp_path / "v102_readonly.sqlite3"
    _init_db(db_file)
    ensure_fts5_index_v101(db_file)

    eng = RuntimeEngine(str(db_file))
    conn = sqlite3.connect(str(db_file))
    try:
        with conn:
            conn.execute(
                "INSERT INTO nodes VALUES (?, ?, ?, ?)",
                ("v095-osc", "derived_knowledge", json.dumps({"label": "Oscillator RLC Diffusion", "domain": "physics"}), "2026-12-18T20:00:00Z"),
            )
        before_nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        before_edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        conn.close()

    srv = create_server(eng, host="127.0.0.1", port=0, enabled=True)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/v1/patrimony/query",
            data=json.dumps({"query": "oscillator rlc diffusion", "limit": 5, "execute": True}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            assert resp.status == 200
            body = json.loads(resp.read().decode("utf-8"))
            assert body["status"] == "OK"
            assert "generalization.cross_domain_and_network_v095.exec_v095" in body["operator_results"]
    finally:
        srv.shutdown()
        srv.server_close()
        eng.close()

    conn = sqlite3.connect(str(db_file))
    try:
        after_nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        after_edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        conn.close()
    assert before_nodes == after_nodes
    assert before_edges == after_edges
