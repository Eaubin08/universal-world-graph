"""Tests for UWG V1.03 Sub-100ms Dynamical Coupling & Continuous Improvement Queue."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.generic_exploitation_v097 import ensure_fts5_index_v101, query_patrimony_by_content_v097
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def test_v103_v094_read_only_fast_and_improvement_queue(tmp_path: Path):
    db_file = tmp_path / "v103.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("v093-derived-thermal", "derived_knowledge", json.dumps({"label": "Thermal Cooling Model", "domain": "physics"}), "2026-12-21T18:00:00Z"),
        )
        conn.commit()
    finally:
        conn.close()

    ensure_fts5_index_v101(db_file)
    queue_file = tmp_path / "improvement_queue.json"

    # 1. Valid query with match -> no gap recorded
    eng = RuntimeEngine(str(db_file))
    try:
        ctx = RuntimeContext(eng.store, "test-v103")
        fast_res = eng.registry.invoke(
            "model.dynamical_coupling_v094.exec_v094",
            ctx,
            {"db_path": str(db_file), "persist": False, "read_only_fast": True},
        )
        assert fast_res["status"] == "OK"
        assert fast_res["distinct_operators_executed"] == 0

        q_hit = query_patrimony_by_content_v097(
            db_file, "thermal cooling", limit=5, execute=True, engine=eng, improvement_queue_path=queue_file
        )
        assert len(q_hit["matched_nodes"]) == 1
        assert q_hit["improvement_gap_recorded"] is None

        # 2. Valid query with zero matches -> recorded in improvement_queue
        q_miss = query_patrimony_by_content_v097(
            db_file, "magnetohydrodynamic dynamo instability", limit=5, improvement_queue_path=queue_file
        )
        assert q_miss["matched_nodes"] == []
        assert q_miss["improvement_gap_recorded"] is not None
        assert q_miss["improvement_gap_recorded"]["reason"] == "zero_matches_for_valid_query"

        # 3. Justified abstention -> NOT recorded as a gap
        q_abs = query_patrimony_by_content_v097(
            db_file, "riemann proof", limit=5, improvement_queue_path=queue_file
        )
        assert q_abs["status"] == "justified_abstention"
    finally:
        eng.close()

    saved = json.loads(queue_file.read_text(encoding="utf-8"))
    assert len(saved["gaps"]) == 1
    assert saved["gaps"][0]["query"] == "magnetohydrodynamic dynamo instability"
