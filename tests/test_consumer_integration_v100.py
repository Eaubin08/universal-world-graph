"""V1.00 Consumer Integration E2E Tests (HTTP Loopback & CLI Multi-Domain Battery)."""
from __future__ import annotations

import json
import sqlite3
import threading
import urllib.request
from pathlib import Path

from worldgraph.cli import main as cli_main
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine


def _seed_multidomain_db(db_path: Path) -> None:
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
                ("v096-struct-conservation-invariance", "derived_knowledge", json.dumps({"label": "Conservation-Symmetry Invariance Topology", "domain": "physics_mathematics"}), "2026-12-18T18:00:00Z"),
                ("v096-struct-feedback-regulation", "derived_knowledge", json.dumps({"label": "Feedback Regulation Thermal Logistic", "domain": "biology_control"}), "2026-12-18T18:00:00Z"),
                ("v095-derived-oscillator-rlc-isomorphism", "derived_knowledge", json.dumps({"label": "Oscillator RLC Diffusion Isomorphism", "domain": "physics_engineering"}), "2026-12-18T18:00:00Z"),
                ("v091-derived-bio-history-tree34", "derived_knowledge", json.dumps({"label": "Gibbs Equilibrium Tree34 History", "domain": "history_biology"}), "2026-12-18T18:00:00Z"),
                ("synth-1", "MemoryRepresentation", json.dumps({"label": "thermal conservation synthetic cli", "synthetic": True}), "2026-12-11 12:55:28"),
            ],
        )
        conn.executemany(
            "INSERT OR REPLACE INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                ("e-1", "v096-struct-conservation-invariance", "CONSERVATION_INVARIANCE_V096", "v095-derived-oscillator-rlc-isomorphism", "[]", json.dumps({}), "physics"),
                ("e-2", "v096-struct-feedback-regulation", "FEEDBACK_REGULATION_V096", "v091-derived-bio-history-tree34", "[]", json.dumps({}), "biology"),
            ],
        )
        conn.commit()
    finally:
        conn.close()


def test_v100_http_multidomain_consumer_battery(tmp_path: Path):
    db_file = tmp_path / "v100_consumer.sqlite3"
    _seed_multidomain_db(db_file)
    eng = RuntimeEngine(str(db_file))
    srv = create_server(eng, host="127.0.0.1", port=0, enabled=True)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        cases = [
            ("oscillator rlc diffusion isomorphism", "OK", "v095-derived-oscillator-rlc-isomorphism"),
            ("thermal logistic feedback regulation", "OK", "v096-struct-feedback-regulation"),
            ("gibbs equilibrium tree34 history", "OK", "v091-derived-bio-history-tree34"),
            ("conservation symmetry invariance", "OK", "v096-struct-conservation-invariance"),
            ("riemann proof", "justified_abstention", None),
            ("navier-stokes global regularity proof", "justified_abstention", None),
        ]
        for query, expected_status, expected_id in cases:
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/v1/patrimony/query",
                data=json.dumps({"query": query, "limit": 5}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                assert resp.status == 200
                body = json.loads(resp.read().decode("utf-8"))
                assert body["status"] == expected_status
                assert body["open_problem_proof_claimed"] is False
                assert all(m["id"] != "synth-1" for m in body["matched_nodes"])
                if expected_id is not None:
                    assert any(m["id"] == expected_id for m in body["matched_nodes"])
    finally:
        srv.shutdown()
        srv.server_close()
        eng.close()


def test_v100_cli_multidomain_consumer_battery(tmp_path: Path, monkeypatch, capsys):
    db_file = tmp_path / "v100_cli.sqlite3"
    _seed_multidomain_db(db_file)
    monkeypatch.setenv("WORLDGRAPH_DB", str(db_file))

    cli_main(["patrimony", "query", json.dumps({"query": "gibbs equilibrium tree34 history", "limit": 5})])
    out = json.loads(capsys.readouterr().out)
    assert out["status"] == "OK"
    assert any(m["id"] == "v091-derived-bio-history-tree34" for m in out["matched_nodes"])
    assert "science.bio_history_interdisciplinary_v091.exec_v091" in out["operators_dispatched"]
