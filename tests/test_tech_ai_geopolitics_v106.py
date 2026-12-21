"""Tests for UWG V1.06 Systems Technology, AI & Geopolitical Problems Enrichment."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.generic_exploitation_v097 import ensure_fts5_index_v101, query_patrimony_by_content_v097
from worldgraph.tech_ai_geopolitics_v106 import populate_tech_ai_geopolitics_v106


def test_v106_populate_and_fts5_query(tmp_path: Path):
    db_file = tmp_path / "v106_tech_ai_geo.sqlite3"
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
            ("v105-period-modern-information", "historical_period", json.dumps({"label": "Information Age"}), "2026-12-21T19:00:00Z"),
        )
        for i in range(1, 35):
            conn.execute(
                "INSERT INTO nodes VALUES (?, ?, ?, ?)",
                (f"tree34-{i:02d}", "taxonomy_tree", json.dumps({"label": f"Tree {i}"}), "2026-01-01T00:00:00Z"),
            )
        conn.commit()
    finally:
        conn.close()

    ensure_fts5_index_v101(db_file)

    res = populate_tech_ai_geopolitics_v106(db_file, persist=True, persist_manifest=False)
    assert res["status"] == "OK"
    assert res["delta_nodes"] == 14
    assert res["systems_tech_nodes"] == 5
    assert res["ai_nodes"] == 4
    assert res["geopolitical_problem_nodes"] == 5
    assert res["interdependency_edges"] == 8

    q_geo = query_patrimony_by_content_v097(db_file, "semiconductor lithography chokepoints", limit=5)
    assert q_geo["fts5_used"] is True
    assert any(m["id"] == "v106-geo-semiconductor-chokepoints" for m in q_geo["matched_nodes"])

    q_ai = query_patrimony_by_content_v097(db_file, "transformer alignment interpretability", limit=5)
    assert any(m["id"] == "v106-ai-alignment-verification" for m in q_ai["matched_nodes"])
