"""E2E tests for UWG V1.16 Tree34 Structural Backbone, Multi-Evidence Verification, Native Pointers & Obsidia Inter-Tree Paths."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.tree34_backbone_v116 import (
    ObsidiaTree34BackboneReader,
    build_tree34_semantic_backbone_v116,
)


def _build_backbone_test_db(tmp_path: Path) -> Path:
    db_file = tmp_path / "v116_backbone_test.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        # 34 canonical Tree34 roots
        for i in range(1, 35):
            conn.execute(
                "INSERT INTO nodes VALUES (?, ?, ?, ?)",
                (
                    f"tree34-{i:02d}",
                    "taxonomy_tree",
                    json.dumps(
                        {
                            "name": f"Arbre #{i}",
                            "tree_id": str(i),
                            "category_id": "III" if 11 <= i <= 15 else "I",
                            "category_name": "Arbres de Connaissance" if 11 <= i <= 15 else "Arbres Fondamentaux",
                            "documentary_definition": f"Définition canonique T{i:02d}",
                        }
                    ),
                    "2026-01-01T00:00:00Z",
                ),
            )
        # 1. Established canonical member via direct Tree34 edge
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("n-quantum", "historical_event", json.dumps({"label": "Quantum Mechanics", "domain": "physics"}), "2026-01-01T00:00:00Z"),
        )
        conn.execute(
            "INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)",
            ("e-can-1", "n-quantum", "LINKED_TO_TREE34_V107", "tree34-11", "[]", "{}", "physics"),
        )
        # 2. Multi-evidence VERIFIED_STRUCTURAL node (scientific_law + explicit physics domain -> 2 distinct evidence families!)
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("n-law-1", "scientific_law", json.dumps({"label": "Schrodinger Equation", "domain": "physics"}), "2026-01-01T00:00:00Z"),
        )
        # 3. Native memory reference pointing to n-law-1 via source_record_id (crosses T24 Memory <-> T11 Science!)
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("n-memref-1", "memory_payload_reference_v027", json.dumps({"source_record_id": "n-law-1", "canonical_id": "missing-canon-99"}), "2026-01-01T00:00:00Z"),
        )
        # 4. Evidence pointing to n-law-1 via claim_id (crosses T27 Truth <-> T11 Science!)
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("n-ev-1", "evidence", json.dumps({"claim_id": "n-law-1", "excerpt": "Experimental wave diffraction"}), "2026-01-01T00:00:00Z"),
        )
        # 5. Ouroboros exploration_path linking n-quantum (T11) -> n-tech (T12)
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("n-tech", "method", json.dumps({"label": "VLSI Lithography", "domain": "semiconductor_technology"}), "2026-01-01T00:00:00Z"),
        )
        conn.execute(
            "INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)",
            ("e-q-tech", "n-quantum", "DISCOVERY_INTERDEPENDENCE_V107", "n-tech", "[]", "{}", "physics"),
        )
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("n-ouro-1", "exploration_path", json.dumps({"label": "Physics to VLSI Path", "start_record_ids": ["n-quantum"], "end_record_ids": ["n-tech"]}), "2026-01-01T00:00:00Z"),
        )
        # 6. Single-signal CANDIDATE_UNVERIFIED node (only 1 evidence: generic entity with domain=philosophy, no edges!)
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("n-cand-only", "entity", json.dumps({"label": "Epistemic Note", "domain": "philosophy"}), "2026-01-01T00:00:00Z"),
        )
        # 7. Truly isolated unclassified node (must remain UNCLASSIFIED_ISOLATED!)
        conn.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            ("n-isolated", "entity", json.dumps({"label": "Unanchored Record", "domain": "general"}), "2026-01-01T00:00:00Z"),
        )
        # 8. Orphan edge (must be isolated, never invented!)
        conn.execute(
            "INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)",
            ("e-orphan", "n-law-1", "BROKEN_LINK", "does-not-exist-404", "[]", "{}", "physics"),
        )
        conn.commit()
    finally:
        conn.close()
    return db_file


def test_v116_backbone_multi_evidence_verification_and_obsidia_paths(tmp_path: Path):
    db_file = _build_backbone_test_db(tmp_path)
    before_bytes = db_file.stat().st_size
    bb_file = tmp_path / "backbone_v116.sqlite3"

    summary = build_tree34_semantic_backbone_v116(db_file, bb_file, report_dir=tmp_path)
    assert db_file.stat().st_size == before_bytes
    assert summary["strict_read_only_canonical_verified"] is True
    assert summary["governance"]["freeze_mutations"] == "HOLD"
    assert summary["governance"]["kx108_authority"] == "UNCHANGED"
    assert summary["governance"]["ui_changes_in_v116"] is False

    # Orphan edge & broken canonical_id pointer are isolated honestly
    assert summary["totals"]["orphan_edges_isolated"] == 1
    assert summary["totals"]["native_pointers_broken_isolated"].get("NATIVE_MEMORY_CANONICAL_PAYLOAD", 0) == 1

    reader = ObsidiaTree34BackboneReader(bb_file)

    # 1. Established canonical node
    tr_q = reader.trace_node_backbone("n-quantum")
    assert tr_q["status"] == "ESTABLISHED_CANONICAL"
    assert any(a["tree_code"] == "T11" and a["verification_tier"] == "ESTABLISHED_CANONICAL" for a in tr_q["attachments"])

    # 2. Corroborated multi-evidence VERIFIED_STRUCTURAL node
    tr_law = reader.trace_node_backbone("n-law-1")
    assert tr_law["status"] == "VERIFIED_STRUCTURAL"
    t11_att = next(a for a in tr_law["attachments"] if a["tree_code"] == "T11")
    assert t11_att["evidence_families_count"] >= 2

    # 3. Native memory reference inherits T11 via source_record_id AND keeps T24 -> multi-tree!
    tr_mem = reader.trace_node_backbone("n-memref-1")
    codes_mem = {a["tree_code"] for a in tr_mem["attachments"]}
    assert "T24" in codes_mem and "T11" in codes_mem

    # 4. Single-signal candidate stays CANDIDATE_UNVERIFIED (NOT promoted!)
    tr_cand = reader.trace_node_backbone("n-cand-only")
    assert tr_cand["status"] == "CANDIDATE_UNVERIFIED"
    assert tr_cand["attachments"][0]["evidence_families_count"] == 1

    # 5. Unanchored generic node stays UNCLASSIFIED_ISOLATED
    tr_iso = reader.trace_node_backbone("n-isolated")
    assert tr_iso["status"] == "ISOLATED_NO_TREE34_LINK"
    assert tr_iso["attachments"] == []

    # 6. Inter-tree paths exploitable by Obsidia (T11 <-> T12 via edge + Ouroboros path!)
    paths_11_12 = reader.get_inter_tree_paths(11, 12)
    assert len(paths_11_12) == 1
    assert paths_11_12[0]["verified_sqlite_edges"] >= 1
    assert paths_11_12[0]["ouroboros_paths"] >= 1
