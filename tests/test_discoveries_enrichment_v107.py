"""Tests for UWG V1.07 Physical, Scientific, Technological & Geopolitical Discoveries."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.discoveries_enrichment_v107 import populate_discoveries_v107
from worldgraph.generic_exploitation_v097 import ensure_fts5_index_v101, query_patrimony_by_content_v097


def test_v107_populate_and_fts5_query(tmp_path: Path):
    db_file = tmp_path / "v107_discoveries.sqlite3"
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
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("v105-period-scientific-industrial", "historical_period", json.dumps({"label": "Scientific Industrial"}), "2026-12-21T19:00:00Z"),
        )
        conn.commit()
    finally:
        conn.close()

    ensure_fts5_index_v101(db_file)

    res = populate_discoveries_v107(db_file, persist=True, persist_manifest=False)
    assert res["status"] == "OK"
    assert res["delta_nodes"] == 15
    assert res["physics_science_nodes"] == 5
    assert res["technology_nodes"] == 5
    assert res["geopolitics_nodes"] == 5

    q_ligo = query_patrimony_by_content_v097(db_file, "ligo gravitational waves", limit=5)
    assert q_ligo["fts5_used"] is True
    assert any(m["id"] == "v107-phys-ligo-grav-waves" for m in q_ligo["matched_nodes"])

    q_crispr = query_patrimony_by_content_v097(db_file, "crispr genome editing", limit=5)
    assert any(m["id"] == "v107-tech-crispr-cas9" for m in q_crispr["matched_nodes"])

    q_unclos = query_patrimony_by_content_v097(db_file, "unclos maritime strait", limit=5)
    assert any(m["id"] == "v107-geo-unclos-maritime" for m in q_unclos["matched_nodes"])
