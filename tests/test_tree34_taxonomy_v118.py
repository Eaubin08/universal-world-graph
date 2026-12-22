"""Synthetic & real-data E2E tests for UWG V1.18 Variable-Depth Tree34 Semantic Taxonomy & Brody Typed Knowledge Interface."""
from __future__ import annotations

import json
import sqlite3
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from worldgraph.brody_knowledge_interface_v118 import (
    get_brody_read_contract_v118,
    get_typed_knowledge_unit_v118,
    mobilize_knowledge_for_brody_v118,
    run_brody_research_cases_v118,
)
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.http_api import create_server
from worldgraph.obsidia_consumer_client_v110 import ObsidiaReadOnlyConsumerClient
from worldgraph.runtime import RuntimeEngine
from worldgraph.tree34_taxonomy_v118 import (
    DEFAULT_V118_DB_PATH,
    ObsidiaSemanticTaxonomyReader,
    build_v118_semantic_taxonomy,
)


def _seed_synthetic_v118_db(db_file: Path) -> None:
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute("CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)")
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        conn.execute("CREATE TABLE revisions (id TEXT PRIMARY KEY, record_id TEXT NOT NULL, payload TEXT NOT NULL, created_at TEXT)")
        conn.execute("CREATE TABLE events (seq INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, payload TEXT NOT NULL, created_at TEXT)")
        conn.execute("CREATE TABLE paths (id TEXT PRIMARY KEY, host TEXT NOT NULL, outcome TEXT NOT NULL, utility REAL NOT NULL, payload TEXT NOT NULL, created_at TEXT)")
        conn.execute("CREATE TABLE jobs (id TEXT PRIMARY KEY, status TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)")
        conn.execute("CREATE VIRTUAL TABLE nodes_fts USING fts5(node_id UNINDEXED, kind, content)")

        def _ins(nid: str, kind: str, payload: dict) -> None:
            raw = json.dumps(payload, ensure_ascii=False)
            conn.execute("INSERT INTO nodes VALUES (?, ?, ?, ?)", (nid, kind, raw, "2026-01-01"))
            conn.execute("INSERT INTO nodes_fts VALUES (?, ?, ?)", (nid, kind, raw))

        for i in range(1, 35):
            _ins(
                f"tree34-{i:02d}",
                "taxonomy_tree",
                {
                    "name": f"Arbre {i}",
                    "tree_id": str(i),
                    "category_id": "I",
                    "category_name": "Cat I",
                    "source_tree_folder": f"ARBRE_{i:02d}",
                },
            )

        # Primary knowledge: Quantum physics (T11.1.1) connected to Semiconductor VLSI (T12.1.2)
        _ins(
            "law-quantum",
            "scientific_law",
            {
                "label": "Équation de Schrödinger quantique",
                "domain": "physics",
                "summary": "Mécanique quantique et superposition d'états quantiques",
                "conditions": ["Non-relativistic regime (v << c)"],
            },
        )
        _ins(
            "tech-transistor",
            "method",
            {
                "label": "Transistor semi-conducteur VLSI",
                "domain": "computer_science",
                "summary": "Transistor semi-conducteur et lithographie VLSI",
                "assumptions": ["Doped silicon junction at room temperature"],
            },
        )
        conn.execute(
            "INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)",
            ("e-q-tr", "law-quantum", "DISCOVERY_INTERDEPENDENCE_V107", "tech-transistor", "[]", "{}", "physics"),
        )

        # Support layer nodes documenting law-quantum (proof + memory)
        _ins(
            "proof-quantum-1",
            "evidence",
            {"label": "Preuve expérimentale interférence quantique", "claim_id": "law-quantum", "content": "Double-slit empirical evidence"},
        )
        _ins(
            "mem-quantum-1",
            "MemoryRepresentation",
            {"label": "Mémoire de consolidation quantique", "source_record_id": "law-quantum"},
        )
        conn.execute(
            "INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)",
            ("e-sup-1", "proof-quantum-1", "PROVES", "law-quantum", "[]", "{}", "physics"),
        )

        # Anti-Ouroboros trap: two linguistic_frame nodes with NO content signal linked to each other
        _ins("lf-echo-a", "linguistic_frame", {"clause": "foo bar baz"})
        _ins("lf-echo-b", "linguistic_frame", {"clause": "qux quux corge"})
        conn.execute(
            "INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)",
            ("e-echo", "lf-echo-a", "SHARES_CONCEPT", "lf-echo-b", "[]", "{}", "general"),
        )

        # Uncertain / ambiguous node: MUST stay unclassified (zero forced classification!)
        _ins("uncertain-zzz", "knowledge", {"label": "ZZZ999888"})
        conn.commit()
    finally:
        conn.close()


def test_v118_variable_depth_taxonomy_anti_ouroboros_support_and_brody_typed_unit(tmp_path: Path):
    db_file = tmp_path / "v118_synth.sqlite3"
    _seed_synthetic_v118_db(db_file)
    before_bytes = db_file.stat().st_size

    derived_db = tmp_path / "uwg_v118_synth_taxonomy.sqlite3"
    summary = build_v118_semantic_taxonomy(db_file, derived_db, report_dir=tmp_path)

    # Strict canonical immutability
    assert db_file.stat().st_size == before_bytes
    assert summary["strict_read_only_canonical_verified"] is True
    assert summary["governance"]["freeze_mutations"] == "HOLD"
    assert summary["governance"]["kx108_authority"] == "UNCHANGED"
    assert summary["governance"]["canonical_promotion_status"] == "PENDING_FOUNDER_APPROVAL"
    assert summary["governance"]["brody_modified_from_uwg"] is False
    assert summary["governance"]["ui_changes_in_v118"] is False

    # Variable-depth structure (Depth 0..2), explicit historical vs derived candidate distinction
    ts = summary["taxonomy_structure"]
    assert ts["historical_canonical_roots"] == 34
    assert ts["derived_candidate_subnodes"] >= 90
    assert ts["depth_distribution"]["depth_0"] == 34
    assert ts["depth_distribution"]["depth_1"] > 0
    assert ts["depth_distribution"]["depth_2"] > 0
    assert ts["parent_child_relations_count"] == ts["derived_candidate_subnodes"] * 2

    # All 8 Brody pillars present
    assert set(summary["brody_capability_pillars"].keys()) == {
        "sens", "grammaire", "logique", "physique", "mathematiques", "memoire", "preuves", "transformations"
    }

    # Honest uncertainty: uncertain-zzz is NOT forced into any tree
    oc = summary["object_classification_summary"]
    assert oc["unclassified_uncertain_honest"] >= 1
    assert oc["anti_ouroboros_blocked"].get("SAME_RULE_ECHO_BLOCKED", 0) >= 1

    # Support layer explicitly documents primary knowledge
    sup = summary["support_layer_documentation_links"]
    assert sup["total_support_to_knowledge_links"] >= 2

    reader = ObsidiaSemanticTaxonomyReader(derived_db)
    cc = sqlite3.connect(f"file:{db_file.resolve().as_posix()}?mode=ro", uri=True)
    try:
        # Verify uncertain-zzz has zero attachments
        dconn = sqlite3.connect(f"file:{derived_db.resolve().as_posix()}?mode=ro", uri=True)
        try:
            u_cnt = dconn.execute(
                "SELECT COUNT(*) FROM object_taxonomy_attachments WHERE node_id='uncertain-zzz'"
            ).fetchone()[0]
            assert u_cnt == 0
        finally:
            dconn.close()

        # Verify discipline detail on T11.1.1 (Mécanique quantique)
        det = reader.get_discipline_detail(cc, "T11.1.1")
        assert det["status"] == "OK"
        assert [x["tax_id"] for x in det["lineage"]] == ["T11", "T11.1"]
        q_objs = [o for o in det["sample_objects"] if o["id"] == "law-quantum"]
        assert len(q_objs) == 1
        assert q_objs[0]["supporting_proofs_memories_count"] >= 2

        # Verify transversal bridge BR-T11.1.1-T12.1.2 backed by real edge e-q-tr
        bridges = reader.get_bridges(tax_id="T11.1.1")
        br = [b for b in bridges if b["bridge_id"] == "BR-T11.1.1-T12.1.2"]
        assert len(br) == 1
        assert br[0]["canonical_backing_edges"] >= 1
        assert br[0]["verification_status"] == "VERIFIED_BY_CANONICAL_DATA"

        # Verify Brody typed knowledge unit (conditions + relations + provenance + usage_status)
        unit = get_typed_knowledge_unit_v118(cc, reader, "law-quantum")
        assert unit["status"] == "OK"
        assert unit["conditions"]["declared_in_canonical"] is True
        assert "Non-relativistic regime (v << c)" in unit["conditions"]["items"]
        assert len(unit["relations"]) >= 2
        assert len(unit["provenance"]["supporting_proofs_sources_memories"]) >= 2
        assert unit["usage_status"] == "RETRIEVED_ONLY"

        # Verify Brody mobilization distinguishes USED_IN_REASONING vs RETRIEVED_ONLY
        mob = mobilize_knowledge_for_brody_v118(cc, reader, "mécanique quantique transistor")
        assert mob["status"] == "OK"
        assert all(u["usage_status"] == "USED_IN_REASONING" for u in mob["used_in_reasoning"])
        assert all(u["usage_status"] == "RETRIEVED_ONLY" for u in mob["retrieved_only"])
        assert len(mob["used_in_reasoning"]) >= 1

        # Verify Brody contract
        contract = get_brody_read_contract_v118(reader)
        assert contract["brody_modified_from_uwg"] is False
        assert "USED_IN_REASONING" in contract["typed_knowledge_unit_schema"]["usage_status_enum"]
        assert "RETRIEVED_ONLY" in contract["typed_knowledge_unit_schema"]["usage_status_enum"]

        # Honest zero-hit search
        miss = reader.search_by_semantic_context(cc, "zxqvbnm12345")
        assert miss["status"] == "NO_RESULTS"
    finally:
        cc.close()


@pytest.mark.skipif(not DEFAULT_V118_DB_PATH.exists(), reason="Real V1.18 derived layer not built")
def test_v118_real_canonical_data_taxonomy_and_brody_cases():
    """Verify V1.18 taxonomy & 4 Brody cases on REAL canonical patrimony (208,346 nodes, 3,490,471,936 bytes untouched)."""
    before_bytes = CANONICAL_DB_PATH.stat().st_size
    reader = ObsidiaSemanticTaxonomyReader(DEFAULT_V118_DB_PATH)
    tree = reader.get_taxonomy_tree()

    assert tree["strict_read_only_canonical_verified"] is True
    assert tree["canonical_db_bytes_unchanged"] == before_bytes
    assert tree["governance"]["freeze_mutations"] == "HOLD"
    assert tree["governance"]["kx108_authority"] == "UNCHANGED"
    assert tree["governance"]["canonical_promotion_status"] == "PENDING_FOUNDER_APPROVAL"
    assert tree["governance"]["brody_modified_from_uwg"] is False
    assert tree["governance"]["ui_changes_in_v118"] is False

    # All 8 Brody pillars populated from real canonical patrimony
    pillars = tree["brody_capability_pillars"]
    assert set(pillars.keys()) == {
        "sens", "grammaire", "logique", "physique", "mathematiques", "memoire", "preuves", "transformations"
    }
    for pname, pinfo in pillars.items():
        assert pinfo["distinct_objects_accessible"] > 0, f"Brody pillar {pname} has 0 objects"

    cc = sqlite3.connect(f"file:{CANONICAL_DB_PATH.resolve().as_posix()}?mode=ro", uri=True)
    try:
        for query in ["mécanique quantique", "hydrologie eau", "géopolitique", "logique formelle"]:
            res = reader.search_by_semantic_context(cc, query, limit=5)
            assert res["status"] == "OK", f"Expected semantic context hits for {query!r}"
            assert len(res["matched_disciplines"]) >= 1

        # Run the 4 Brody benchmark research cases live
        bundle = run_brody_research_cases_v118(cc, reader)
        assert bundle["brody_modified_from_uwg"] is False
        by_id = {c["case_id"]: c for c in bundle["research_cases"]}

        # Case 1: Blue sky -> MUST honestly detect missing Rayleigh scattering law & separate RETRIEVED_ONLY!
        sky = by_id["CASE_BRODY_01_BLUE_SKY"]
        assert sky["sufficiency_status"] == "PARTIAL_INSUFFICIENT_GAP_DETECTED"
        assert any(g["premise_id"] == "P_RAYLEIGH_SCATTERING_LAW" and g["canonical_fts_hits"] == 0 for g in sky["missing_premises_gaps"])
        assert len(sky["used_in_reasoning"]) >= 1
        assert len(sky["retrieved_only"]) >= 1
        assert all(u["usage_status"] == "USED_IN_REASONING" for u in sky["used_in_reasoning"])
        assert all(u["usage_status"] == "RETRIEVED_ONLY" for u in sky["retrieved_only"])

        # Case 2: Hypothesis vs Proof -> MUST be grounded with USED_IN_REASONING & RETRIEVED_ONLY separated!
        hyp = by_id["CASE_BRODY_02_HYPOTHESIS_VS_PROOF"]
        assert hyp["sufficiency_status"] == "SUFFICIENT_FOR_GROUNDED_REASONING"
        assert len(hyp["used_in_reasoning"]) >= 3
        assert len(hyp["retrieved_only"]) >= 1
        assert all("conditions" in u and "relations" in u and "provenance" in u for u in hyp["used_in_reasoning"])

        # Case 3 & Case 4 grounded
        gram = by_id["CASE_BRODY_03_GRAMMAR_TO_LOGIC_MEANING"]
        assert gram["sufficiency_status"] == "SUFFICIENT_FOR_GROUNDED_REASONING"
        trans = by_id["CASE_BRODY_04_PHYSICS_MATH_TRANSFORMATION"]
        assert trans["sufficiency_status"] == "SUFFICIENT_FOR_GROUNDED_REASONING"
    finally:
        cc.close()

    assert CANONICAL_DB_PATH.stat().st_size == before_bytes


@pytest.mark.skipif(not DEFAULT_V118_DB_PATH.exists(), reason="Real V1.18 derived layer not built")
def test_v118_http_readonly_consumer_endpoints_and_brody_client():
    """Verify V1.18 taxonomy & Brody HTTP read-only routes via ObsidiaReadOnlyConsumerClient and HTTP 403 write protection."""
    before_bytes = CANONICAL_DB_PATH.stat().st_size
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        client = ObsidiaReadOnlyConsumerClient(f"http://127.0.0.1:{port}", timeout=30.0)
        assert client.verify_ready()["ready"] is True

        tree = client.v118_taxonomy_tree()
        assert tree["version"] == "1.18"
        assert tree["taxonomy_structure"]["historical_canonical_roots"] == 34

        node = client.v118_discipline("T11.1.1", limit=5)
        assert node["status"] == "OK"
        assert [x["tax_id"] for x in node["lineage"]] == ["T11", "T11.1"]

        bridges = client.v118_bridges(tax_id="T11.1.1")
        assert bridges["status"] == "OK" and len(bridges["bridges"]) >= 1

        ctx = client.v118_search_context("mécanique quantique", limit=5)
        assert ctx["status"] == "OK" and len(ctx["matched_disciplines"]) >= 1

        # Brody typed read endpoints
        b_contract = client.v118_brody_contract()
        assert b_contract["status"] == "OK"
        assert b_contract["brody_modified_from_uwg"] is False
        assert len(b_contract["eight_brody_pillars"]) == 8

        b_cases = client.v118_brody_cases()
        assert b_cases["research_cases_count"] == 4
        sample_id = b_cases["research_cases"][1]["used_in_reasoning"][0]["id"]

        b_unit = client.v118_brody_unit(sample_id)
        assert b_unit["status"] == "OK"
        assert b_unit["id"] == sample_id
        assert "conditions" in b_unit and "relations" in b_unit and "provenance" in b_unit

        b_mob = client.v118_brody_mobilize("hypothèse preuve corroboration", limit_used=4, limit_retrieved_only=4)
        assert b_mob["status"] == "OK"
        assert all(u["usage_status"] == "USED_IN_REASONING" for u in b_mob["used_in_reasoning"])

        # Mutation must still return HTTP 403
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/v1/assertions",
            data=json.dumps({"text": "forbidden"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with pytest.raises(urllib.error.HTTPError) as exc:
            urllib.request.urlopen(req, timeout=5.0)
        assert exc.value.code == 403
    finally:
        server.shutdown()
        server.server_close()
        engine.store.db.close()

    assert CANONICAL_DB_PATH.stat().st_size == before_bytes
