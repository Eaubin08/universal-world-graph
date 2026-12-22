"""E2E tests for UWG V1.08 Frieze Timeline Query & V1.09 Obsidia Consumer Contract (HTTP & CLI)."""
from __future__ import annotations

import json
import sqlite3
import threading
import urllib.request
from pathlib import Path

from worldgraph.cli import main as cli_main
from worldgraph.discoveries_enrichment_v107 import populate_discoveries_v107
from worldgraph.generic_exploitation_v097 import ensure_fts5_index_v101
from worldgraph.http_api import create_server
from worldgraph.runtime import RuntimeEngine
from worldgraph.tech_ai_geopolitics_v106 import populate_tech_ai_geopolitics_v106
from worldgraph.universal_frieze_v105 import populate_universal_frieze_v105


def _build_full_frieze_test_db(tmp_path: Path) -> Path:
    db_file = tmp_path / "v108_v109_test.sqlite3"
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
                (f"tree34-{i:02d}", "taxonomy_tree", json.dumps({"label": f"Tree {i}"}), "2026-01-01T00:00:00Z"),
            )
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("synth-event", "historical_event", json.dumps({"label": "Synthetic Event", "year": 1950, "synthetic": True}), "2026-12-11 12:55:28"),
        )
        conn.commit()
    finally:
        conn.close()

    populate_universal_frieze_v105(db_file, persist=True, persist_manifest=False)
    populate_tech_ai_geopolitics_v106(db_file, persist=True, persist_manifest=False)
    populate_discoveries_v107(db_file, persist=True, persist_manifest=False)
    ensure_fts5_index_v101(db_file)
    return db_file


def test_v108_and_v109_http_endpoints(tmp_path: Path):
    db_file = _build_full_frieze_test_db(tmp_path)
    eng = RuntimeEngine(str(db_file))
    srv = create_server(eng, host="127.0.0.1", port=0, enabled=True)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        # 1. GET /v1/frieze/timeline with year range & domain filter
        with urllib.request.urlopen(
            f"http://127.0.0.1:{port}/v1/frieze/timeline?domain=geopolitics&start_year=1945&end_year=2025",
            timeout=5,
        ) as resp:
            assert resp.status == 200
            body = json.loads(resp.read().decode("utf-8"))
            assert body["status"] == "OK"
            assert body["read_only"] is True
            assert body["succession_is_causality"] is False
            assert body["count"] >= 5
            assert all(e["id"] != "synth-event" for e in body["entries"])
            years = [e["start_year"] for e in body["entries"] if e["start_year"] is not None]
            assert years == sorted(years)

        # 2. POST /v1/frieze/timeline tracing quantum -> transistor -> VLSI -> semiconductor chokepoints
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/v1/frieze/timeline",
            data=json.dumps({"trace_from": "v107-phys-quantum-mechanics", "max_depth": 4}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            assert resp.status == 200
            chain = json.loads(resp.read().decode("utf-8"))
            assert chain["trace_root_resolved"] == "v107-phys-quantum-mechanics"
            assert "v107-tech-transistor-ic" in chain["chain_nodes"]
            assert "v106-sys-semiconductor-vlsi" in chain["chain_nodes"]
            assert "v106-geo-semiconductor-chokepoints" in chain["chain_nodes"]

        # 3. GET /v1/consumer/contract (V1.09)
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/consumer/contract", timeout=5) as resp:
            assert resp.status == 200
            contract = json.loads(resp.read().decode("utf-8"))
            assert contract["version"] == "1.09"
            assert contract["access_mode"] == "READ_ONLY_LOOPBACK_CONSUMER"
            assert contract["mutation_endpoints_exposed_to_consumers"] is False
            assert contract["patrimony_snapshot"]["fts5_ready"] is True
            assert contract["patrimony_snapshot"]["fts5_triggers"] == 3
            assert contract["governance"]["kx108_authority"] == "UNCHANGED"
            assert contract["governance"]["freeze_mutations"] == "HOLD"
            assert contract["governance"]["release"] == "HOLD"
    finally:
        srv.shutdown()
        srv.server_close()
        eng.close()


def test_v108_and_v109_cli_commands(tmp_path: Path, monkeypatch, capsys):
    db_file = _build_full_frieze_test_db(tmp_path)
    monkeypatch.setenv("WORLDGRAPH_DB", str(db_file))

    cli_main([
        "patrimony",
        "timeline",
        json.dumps({"temporality": "contemporary_digital", "trace_from": "v107-phys-maxwell-electromagnetism", "max_depth": 3}),
    ])
    tl_out = json.loads(capsys.readouterr().out)
    assert tl_out["status"] == "OK"
    assert "v107-tech-laser-optical-fiber" in tl_out["chain_nodes"]
    assert "v106-geo-cyber-sovereignty" in tl_out["chain_nodes"]

    cli_main(["patrimony", "consumer-contract"])
    cc_out = json.loads(capsys.readouterr().out)
    assert cc_out["version"] == "1.09"
    assert cc_out["governance"]["kx108_authority"] == "UNCHANGED"
    assert cc_out["governance"]["release"] == "HOLD"
