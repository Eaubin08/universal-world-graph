"""Real-data & synthetic E2E tests for UWG V1.17 Tree34 x Anti-Ouroboros Consolidation, LOFO Ablation, Orphan Audit & Replayable Paths."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest

from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.tree34_anti_ouroboros_v117 import (
    DEFAULT_V117_DB_PATH,
    ObsidiaTree34V117Reader,
    build_tree34_anti_ouroboros_v117,
)
from worldgraph.tree34_backbone_v116 import build_tree34_semantic_backbone_v116


def test_v117_anti_ouroboros_downgrades_same_rule_echo_and_recovers_alias(tmp_path: Path):
    db_file = tmp_path / "v117_unit.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute("CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)")
        conn.execute("CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)")
        conn.execute("CREATE TABLE revisions (id TEXT PRIMARY KEY, record_id TEXT NOT NULL, payload TEXT NOT NULL, created_at TEXT)")
        conn.execute("CREATE TABLE events (seq INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, payload TEXT NOT NULL, created_at TEXT)")
        conn.execute("CREATE TABLE paths (id TEXT PRIMARY KEY, host TEXT NOT NULL, outcome TEXT NOT NULL, utility REAL NOT NULL, payload TEXT NOT NULL, created_at TEXT)")
        conn.execute("CREATE TABLE jobs (id TEXT PRIMARY KEY, status TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)")
        for i in range(1, 35):
            conn.execute(
                "INSERT INTO nodes VALUES (?, ?, ?, ?)",
                (f"tree34-{i:02d}", "taxonomy_tree", json.dumps({"name": f"Arbre {i}", "tree_id": str(i), "category_id": "I", "category_name": "Cat I", "source_tree_folder": f"ARBRE_{i:02d}"}), "2026-01-01"),
            )
        # Two linguistic_frame nodes with NO content match & NO domain -> same-rule echo in V1.16, MUST be downgraded in V1.17!
        conn.execute("INSERT INTO nodes VALUES (?, ?, ?, ?)", ("lf-1", "linguistic_frame", json.dumps({"clause": "alpha beta"}), "2026-01-01"))
        conn.execute("INSERT INTO nodes VALUES (?, ?, ?, ?)", ("lf-2", "linguistic_frame", json.dumps({"clause": "gamma delta"}), "2026-01-01"))
        conn.execute("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", ("e-echo", "lf-1", "SHARES_CONCEPT", "lf-2", "[]", "{}", "general"))

        # Genuine multi-evidence node (scientific_law + own domain=physics + content="quantum")
        conn.execute("INSERT INTO nodes VALUES (?, ?, ?, ?)", ("law-q", "scientific_law", json.dumps({"label": "Quantum Wave Equation", "domain": "physics"}), "2026-01-01"))
        # Tech node connected to law-q -> real replayable Science <-> Technique path!
        conn.execute("INSERT INTO nodes VALUES (?, ?, ?, ?)", ("tech-tr", "method", json.dumps({"label": "Transistor Lithography", "domain": "semiconductor_technology"}), "2026-01-01"))
        conn.execute("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", ("e-sci-tech", "law-q", "DISCOVERY_INTERDEPENDENCE_V107", "tech-tr", "[]", "{}", "physics"))

        # Orphan alias edge corresponds_to_tree34 -> T19 + genuinely absent orphan edge
        conn.execute("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", ("e-alias", "law-q", "corresponds_to_tree34", "T19", "[]", "{}", "general"))
        conn.execute("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", ("e-absent", "law-q", "SOURCE_FOR", "11111111-2222-3333-4444-555555555555", "[]", "{}", "general"))
        conn.commit()
    finally:
        conn.close()

    before_bytes = db_file.stat().st_size
    bb16 = tmp_path / "bb16.sqlite3"
    bb17 = tmp_path / "bb17.sqlite3"
    build_tree34_semantic_backbone_v116(db_file, bb16, report_dir=tmp_path)
    summary = build_tree34_anti_ouroboros_v117(db_file, bb16, bb17, report_dir=tmp_path)

    assert db_file.stat().st_size == before_bytes
    assert summary["strict_read_only_canonical_verified"] is True
    assert summary["governance"]["ui_changes_in_v117"] is False
    assert summary["referential_audit"]["v116_added_subbranches_status"] == "DERIVED_CANDIDATE"

    # Anti-Ouroboros blocked the same-rule echo between lf-1 and lf-2 and downgraded them!
    assert summary["anti_ouroboros_audit"]["artificial_corroborations_blocked"].get("SAME_RULE_ECHO_CYCLE_BLOCKED", 0) >= 1
    assert summary["anti_ouroboros_audit"]["v116_to_v117_link_transitions"].get("V116_VERIFIED_DOWNGRADED_ANTI_OUROBOROS", 0) >= 2

    # LOFO ablation executed for all 4 evidence families
    assert len(summary["anti_ouroboros_audit"]["lofo_ablation_replay"]) == 4

    # Orphan audit recovered T19 alias & classified absent UUID without creating any fictive target
    orp = summary["orphan_and_pointer_consolidation"]
    assert orp["orphan_edges_classification"].get("TARGET_RECOVERED_ALIAS") == 1
    assert orp["orphan_edges_classification"].get("ABSENT_OBJECT") == 1
    assert orp["zero_fictive_targets_created"] is True

    # Replayable path T11 <-> T12 verified live against DB
    reader = ObsidiaTree34V117Reader(bb17)
    paths = reader.get_paths(pair="T11<->T12")
    assert len(paths) >= 1
    cc = sqlite3.connect(f"file:{db_file.resolve().as_posix()}?mode=ro", uri=True)
    try:
        rep = reader.replay_path_live(cc, paths[0]["path_id"])
        assert rep["status"] == "OK"
        assert rep["live_replay"]["replay_verified"] is True
    finally:
        cc.close()


@pytest.mark.skipif(not DEFAULT_V117_DB_PATH.exists(), reason="Real V1.17 derived layer not built")
def test_v117_real_canonical_data_mandatory_four_inter_tree_paths():
    """Verify live replay on REAL canonical data across the 4 mandatory pairs: Science<->Technique, Langage<->Sens, Memoire<->Transmission, Science<->Verite."""
    reader = ObsidiaTree34V117Reader(DEFAULT_V117_DB_PATH)
    bilan = reader.get_bilan()
    assert bilan["strict_read_only_canonical_verified"] is True
    assert bilan["governance"]["freeze_mutations"] == "HOLD"
    assert bilan["governance"]["kx108_authority"] == "UNCHANGED"

    mandatory_pairs = ["T11<->T12", "T04<->T10", "T18<->T24", "T11<->T27"]
    cc = sqlite3.connect(f"file:{CANONICAL_DB_PATH.resolve().as_posix()}?mode=ro", uri=True)
    try:
        for pair in mandatory_pairs:
            paths = reader.get_paths(pair=pair, limit=5)
            assert len(paths) >= 1, f"Missing replayable real path for mandatory pair {pair}"
            rep = reader.replay_path_live(cc, paths[0]["path_id"])
            assert rep["status"] == "OK"
            assert rep["live_replay"]["replay_verified"] is True
            assert rep["live_replay"]["all_nodes_exist_in_canonical"] is True
            assert rep["live_replay"]["all_hops_verified_in_canonical"] is True
            assert "reciprocal_status" in rep["live_replay"]
    finally:
        cc.close()
