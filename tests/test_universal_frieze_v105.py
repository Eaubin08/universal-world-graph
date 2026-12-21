"""Tests for UWG V1.05 Universal Chronological Frieze Population & FTS5 Retrieval."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.generic_exploitation_v097 import ensure_fts5_index_v101, query_patrimony_by_content_v097
from worldgraph.universal_frieze_v105 import populate_universal_frieze_v105


def test_v105_populate_universal_frieze_and_fts5_query(tmp_path: Path):
    db_file = tmp_path / "v105_frieze.sqlite3"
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

    ensure_fts5_index_v101(db_file)

    res = populate_universal_frieze_v105(db_file, persist=True, persist_manifest=False)
    assert res["status"] == "OK"
    assert res["periods_seeded"] == 8
    assert res["events_seeded"] == 17
    assert res["delta_nodes"] == 25
    assert res["seven_temporalities_count"] == 7
    assert res["tree34_trees_linked"] == 17
    assert res["succession_is_causality"] is False

    # Verify FTS5 trigger automatically indexed the newly inserted frieze nodes!
    q_cuneiform = query_patrimony_by_content_v097(db_file, "sumerian cuneiform", limit=5)
    assert q_cuneiform["fts5_used"] is True
    assert any(m["id"] == "v105-event-sumer-cuneiform" for m in q_cuneiform["matched_nodes"])

    q_algebra = query_patrimony_by_content_v097(db_file, "alkhwarizmi algebra baghdad", limit=5)
    assert any(m["id"] == "v105-event-alkhwarizmi-algebra" for m in q_algebra["matched_nodes"])
