"""E2E tests for UWG V1.10 GO_READONLY_CONSUMER Activation, HTTP 403 Allowlist, and SQLite query_only."""
from __future__ import annotations

import json
import sqlite3
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from worldgraph.cli import main as cli_main
from worldgraph.discoveries_enrichment_v107 import populate_discoveries_v107
from worldgraph.generic_exploitation_v097 import ensure_fts5_index_v101
from worldgraph.http_api import create_server
from worldgraph.obsidia_consumer_client_v110 import ObsidiaReadOnlyConsumerClient
from worldgraph.runtime import RuntimeEngine
from worldgraph.tech_ai_geopolitics_v106 import populate_tech_ai_geopolitics_v106
from worldgraph.universal_frieze_v105 import populate_universal_frieze_v105


def _build_consumer_test_db(tmp_path: Path) -> Path:
    db_file = tmp_path / "v110_readonly_consumer_test.sqlite3"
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
        conn.commit()
    finally:
        conn.close()

    populate_universal_frieze_v105(db_file, persist=True, persist_manifest=False)
    populate_tech_ai_geopolitics_v106(db_file, persist=True, persist_manifest=False)
    populate_discoveries_v107(db_file, persist=True, persist_manifest=False)
    ensure_fts5_index_v101(db_file)
    return db_file


def test_v110_readonly_consumer_server_enforcement_and_client(tmp_path: Path):
    db_file = _build_consumer_test_db(tmp_path)
    before_bytes = db_file.stat().st_size
    eng = RuntimeEngine(str(db_file), read_only=True)
    before_nodes = eng.store.db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
    before_edges = eng.store.db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]

    srv = create_server(eng, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        client = ObsidiaReadOnlyConsumerClient(f"http://127.0.0.1:{port}", timeout=10.0)

        # 1. Verify active GO_READONLY_CONSUMER readiness & governance invariants
        readiness = client.verify_ready()
        assert readiness["ready"] is True, readiness
        gov = readiness["contract"]["governance"]
        assert gov["readonly_consumer_release"] == "GO_READONLY_CONSUMER"
        assert gov["read_only_consumer_binding_status"] == "ACTIVE_READONLY_CONSUMER"
        assert gov["freeze_mutations"] == "HOLD"
        assert gov["write_release"] == "HOLD"
        assert gov["release"] == "HOLD"
        assert gov["kx108_authority"] == "UNCHANGED"
        assert gov["http_readonly_allowlist_enforced"] is True
        assert gov["sqlite_query_only_active"] is True
        assert gov["founder_signoff_readonly_consumer"]["approved"] is True

        # 2. All allowed read-only consumer calls succeed under PRAGMA query_only=ON
        metrics = client.metrics()
        assert sum(c["node_count"] for c in metrics["categories"].values()) == before_nodes
        assert metrics["edge_count"] == before_edges

        q_res = client.query("quantum mechanics semiconductor", limit=6, execute=True)
        assert q_res["status"] == "OK"
        assert len(q_res["matched_nodes"]) >= 1

        tl_res = client.timeline(trace_from="v107-phys-quantum-mechanics", max_depth=4)
        assert tl_res["status"] == "OK"
        assert tl_res["read_only"] is True
        assert "v106-geo-semiconductor-chokepoints" in tl_res["chain_nodes"]

        # 3. Mutation and non-allowlisted endpoints MUST return 403 Forbidden
        blocked_cases = [
            ("POST", "/v1/assertions", {"text": "blocked mutation"}),
            ("POST", "/v1/semantics/compose", {"source_id": "s1", "text": "blocked"}),
            ("POST", "/v1/review", {"id": "r1"}),
            ("GET", "/v1/records?kind=knowledge", None),
        ]
        for method, path, body in blocked_cases:
            data = json.dumps(body).encode("utf-8") if body is not None else None
            headers = {"Content-Type": "application/json"} if body is not None else {}
            req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=data, headers=headers, method=method)
            with pytest.raises(urllib.error.HTTPError) as exc_info:
                urllib.request.urlopen(req, timeout=5)
            assert exc_info.value.code == 403
            err_payload = json.loads(exc_info.value.read().decode("utf-8"))
            assert err_payload["status"] == "FORBIDDEN"
            assert err_payload["error"] == "READ_ONLY_CONSUMER_MODE"
            assert err_payload["freeze_mutations"] == "HOLD"
            assert err_payload["readonly_consumer_release"] == "GO_READONLY_CONSUMER"

        # 4. SQLite C-layer PRAGMA query_only=ON blocks any direct write
        with pytest.raises(sqlite3.OperationalError):
            eng.store.db.execute(
                "INSERT INTO nodes VALUES ('blocked-write', 'note', '{}', '2026-12-22T00:00:00Z')"
            )

        # 5. Confirm zero mutations occurred (row counts AND exact byte size)
        after_nodes = eng.store.db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        after_edges = eng.store.db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        assert after_nodes == before_nodes
        assert after_edges == before_edges
        assert db_file.stat().st_size == before_bytes
    finally:
        srv.shutdown()
        srv.server_close()
        eng.close()


def test_v110_consumer_client_loopback_guard_and_cli(tmp_path: Path, monkeypatch, capsys):
    with pytest.raises(ValueError):
        ObsidiaReadOnlyConsumerClient("http://example.com:8765")
    with pytest.raises(ValueError):
        ObsidiaReadOnlyConsumerClient("https://127.0.0.1:8765")

    db_file = _build_consumer_test_db(tmp_path)
    monkeypatch.setenv("WORLDGRAPH_DB", str(db_file))
    cli_main(["patrimony", "consumer-contract"])
    out = json.loads(capsys.readouterr().out)
    assert out["activation_version"] == "1.10"
    assert out["governance"]["readonly_consumer_release"] == "GO_READONLY_CONSUMER"
    assert out["governance"]["freeze_mutations"] == "HOLD"
    assert out["governance"]["write_release"] == "HOLD"
    assert out["governance"]["kx108_authority"] == "UNCHANGED"
