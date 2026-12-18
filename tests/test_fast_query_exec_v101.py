"""Tests for UWG V1.01 Fast FTS5 Query Indexing & Optional Operator Execution."""
from __future__ import annotations

import json
import sqlite3
import threading
import urllib.request
from pathlib import Path

from worldgraph.cli import main as cli_main
from worldgraph.generic_exploitation_v097 import ensure_fts5_index_v101
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine


def _seed_v101_db(db_path: Path) -> None:
    conn = sqlite3.connect(str(db_path))
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE IF NOT EXISTS edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        conn.executemany(
            "INSERT OR REPLACE INTO nodes VALUES (?, ?, ?, ?)",
            [
                ("v095-derived-oscillator-rlc-isomorphism", "derived_knowledge", json.dumps({"label": "Oscillator RLC Diffusion Isomorphism", "domain": "physics_engineering"}), "2026-12-18T18:00:00Z"),
                ("v096-struct-feedback-regulation", "derived_knowledge", json.dumps({"label": "Feedback Regulation Thermal Logistic", "domain": "biology_control"}), "2026-12-18T18:00:00Z"),
                ("synth-1", "MemoryRepresentation", json.dumps({"label": "oscillator synthetic cli", "synthetic": True}), "2026-12-11 12:55:28"),
            ],
        )
        conn.executemany(
            "INSERT OR REPLACE INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                ("e-1", "v095-derived-oscillator-rlc-isomorphism", "FEEDBACK_REGULATION_V096", "v096-struct-feedback-regulation", "[]", json.dumps({}), "physics"),
            ],
        )
        conn.commit()
    finally:
        conn.close()


def test_v101_fts5_and_http_execute_true(tmp_path: Path):
    db_file = tmp_path / "v101_fts.sqlite3"
    _seed_v101_db(db_file)
    idx_res = ensure_fts5_index_v101(db_file)
    assert idx_res["status"] == "OK"
    assert idx_res["fts5_indexed_nodes"] == 2  # synthetic excluded

    eng = RuntimeEngine(str(db_file))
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
        with urllib.request.urlopen(req, timeout=10) as resp:
            assert resp.status == 200
            body = json.loads(resp.read().decode("utf-8"))
            assert body["status"] == "OK"
            assert body["fts5_used"] is True
            assert all(m["id"] != "synth-1" for m in body["matched_nodes"])
            assert "generalization.cross_domain_and_network_v095.exec_v095" in body["operator_results"]
            assert body["operator_results"]["generalization.cross_domain_and_network_v095.exec_v095"]["status"] == "OK"
    finally:
        srv.shutdown()
        srv.server_close()
        eng.close()


def test_v101_cli_execute_true(tmp_path: Path, monkeypatch, capsys):
    db_file = tmp_path / "v101_cli.sqlite3"
    _seed_v101_db(db_file)
    ensure_fts5_index_v101(db_file)
    monkeypatch.setenv("WORLDGRAPH_DB", str(db_file))

    cli_main(["patrimony", "query", json.dumps({"query": "thermal logistic feedback", "limit": 5, "execute": True})])
    out = json.loads(capsys.readouterr().out)
    assert out["status"] == "OK"
    assert out["fts5_used"] is True
    assert "model.dynamical_coupling_v094.exec_v094" in out["operator_results"]
    assert out["operator_results"]["model.dynamical_coupling_v094.exec_v094"]["status"] == "OK"
