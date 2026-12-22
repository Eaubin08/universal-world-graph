"""Synthetic & real-data E2E tests for UWG V1.19 Native Semantic Qualification, Relevance Pipeline & 4-State Lifecycle."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.http_api import create_server
from worldgraph.obsidia_consumer_client_v110 import ObsidiaReadOnlyConsumerClient
from worldgraph.runtime import RuntimeEngine
from worldgraph.semantic_qualification_v119 import (
    DEFAULT_V119_DB_PATH,
    build_v119_semantic_qualification,
)
from worldgraph.semantic_relevance_v119 import (
    run_v119_generalization_battery,
    search_semantic_relevance_v119,
    verify_consumer_reasoning_proof_v119,
)
from worldgraph.tree34_taxonomy_v118 import DEFAULT_V118_DB_PATH, build_v118_semantic_taxonomy


def _seed_v119_synthetic_db(db_file: Path) -> None:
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
            _ins(f"tree34-{i:02d}", "taxonomy_tree", {"name": f"Arbre {i}", "tree_id": str(i), "category_id": "I"})

        # False positive traps from V1.18
        _ins("fp-timestamp", "concept", {"label": "timestamp", "definition": "", "domain": "physics"})
        _ins(
            "fp-genetic-drift",
            "semantic_knowledge_candidate",
            {"label": "We is also named this phenomenon genetic drift", "domain": "biology", "content": "genetic drift fragment"},
        )
        _ins(
            "fp-continuum",
            "method",
            {"label": "Continuum — protocole de succession d'états", "description": "Protocole de transition d'états dans le temps", "assumptions": ["États ordonnés"]},
        )

        # Genuine epistemic criterion & proof
        _ins(
            "ep-anti-ouroboros",
            "method",
            {
                "label": "Anti-Ouroboros V1 — contrôle mathématique des dépendances",
                "description": "Empêche l'auto-corroboration circulaire et exige l'indépendance des preuves",
                "assumptions": ["La portée originale reste celle de la preuve mathématique."],
            },
        )
        _ins(
            "ep-indep",
            "independence_assessment",
            {"citation_independence": "independent", "data_independence": "independent", "document_independence": "independent"},
        )

        # Genuine law with formula (fragmentary empty title -> must reconstruct from model_kind + formula!)
        _ins(
            "law-snell",
            "derived_scientific_v064",
            {
                "model_kind": "snell_refraction",
                "formula": "theta2 = arcsin((n1/n2)*sin(theta1))",
                "hypotheses": ["homogeneous_isotropic_linear_dielectrics"],
                "limits": ["ignores_birefringence_and_dispersion"],
            },
        )

        # Genuine connected grammar -> semantic_proposition -> assertion -> evidence chain
        _ins("c-subj", "concept", {"label": "A list comprehension", "definition": "Python construct creating lists"})
        _ins("c-obj", "concept", {"label": "brackets containing an expression", "definition": "Syntactic form"})
        _ins("lls-1", "LearnedLinguisticStructure", {"label": "Observed clause structure: en/consists_of"})
        _ins(
            "sp-1",
            "semantic_proposition",
            {
                "subject_concept_id": "c-subj",
                "object_concept_id": "c-obj",
                "predicate": "consists_of",
                "assertion_id": "asrt-1",
                "context": {"surface_predicate": "consists of", "evidence_ids": ["ev-1"]},
            },
        )
        _ins("asrt-1", "assertion", {"canonical_subject_candidate": "c-subj", "context": {"semantic_proposition_id": "sp-1"}})
        _ins("ev-1", "evidence", {"claim_id": "asrt-1", "excerpt": "A list comprehension consists of brackets containing an expression."})
        conn.execute("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", ("e-lls-sp", "lls-1", "OBSERVED_AS_LINGUISTIC_STRUCTURE", "sp-1", "[]", "{}", "linguistics"))
        conn.commit()
    finally:
        conn.close()


def test_v119_native_qualification_title_reconstruction_and_four_state_lifecycle(tmp_path: Path):
    db_file = tmp_path / "v119_synth.sqlite3"
    _seed_v119_synthetic_db(db_file)
    before_bytes = db_file.stat().st_size

    v118_db = tmp_path / "v118.sqlite3"
    v119_db = tmp_path / "v119.sqlite3"
    build_v118_semantic_taxonomy(db_file, v118_db, report_dir=tmp_path)
    summary = build_v119_semantic_qualification(db_file, v118_db, v119_db, report_dir=tmp_path)

    assert db_file.stat().st_size == before_bytes
    assert summary["strict_read_only_canonical_verified"] is True
    assert summary["governance"]["brody_modified_from_uwg"] is False
    assert summary["governance"]["ui_changes_in_v119"] is False

    # Verify native qualification & source-backed title reconstruction
    qconn = sqlite3.connect(f"file:{v119_db.resolve().as_posix()}?mode=ro", uri=True)
    try:
        sp_row = qconn.execute("SELECT semantic_nature, original_title, reconstructed_title, title_status FROM object_semantic_qualification WHERE node_id='sp-1'").fetchone()
        assert sp_row[0] == "PROPOSITION"
        assert sp_row[1] == ""
        assert "A list comprehension" in sp_row[2] and "consists of" in sp_row[2]
        assert sp_row[3] == "RECONSTRUCTED_FROM_LINKED_SOURCE"

        snell_row = qconn.execute("SELECT semantic_nature, reconstructed_title, title_status, has_formula, has_conditions FROM object_semantic_qualification WHERE node_id='law-snell'").fetchone()
        assert snell_row[0] == "LAW_OR_EQUATION"
        assert "snell_refraction" in snell_row[1] and "arcsin" in snell_row[1]
        assert snell_row[2] == "RECONSTRUCTED_FROM_NATIVE_CONTENT"
        assert snell_row[3] == 1 and snell_row[4] == 1

        ts_row = qconn.execute("SELECT semantic_nature FROM object_semantic_qualification WHERE node_id='fp-timestamp'").fetchone()
        assert ts_row[0] == "LINGUISTIC_FRAGMENT"
    finally:
        qconn.close()

    cc = sqlite3.connect(f"file:{db_file.resolve().as_posix()}?mode=ro", uri=True)
    try:
        # 1. Hypothesis vs Proof rejects genetic drift fragment and qualifies Anti-Ouroboros + independence
        res_hyp = search_semantic_relevance_v119(cc, "Quelle est la distinction entre une hypothèse et une preuve ?", v118_db_path=v118_db, v119_db_path=v119_db)
        q_ids = {u["id"] for u in res_hyp["qualified_for_premise"]}
        assert "fp-genetic-drift" not in q_ids
        assert "ep-anti-ouroboros" in q_ids or "ep-indep" in q_ids
        # UWG NEVER simulates Brody reasoning!
        assert res_hyp["used_in_reasoning"] == []
        assert res_hyp["counts"]["used_in_reasoning_count"] == 0
        assert res_hyp["epistemic_lifecycle"]["uwg_simulates_brody_reasoning"] is False

        # 2. External consumer proof receipt promotes ONLY qualified premise -> USED_IN_REASONING
        chosen_id = res_hyp["qualified_for_premise"][0]["id"]
        # Self-certification by UWG must be rejected!
        bad_self = verify_consumer_reasoning_proof_v119(
            res_hyp,
            {"consumer_engine": "uwg", "reasoning_session_id": "s1", "reasoning_step_id": "st1", "consumed_unit_ids": [chosen_id], "proof_sha256": "00"},
        )
        assert bad_self["verified"] is False
        # Valid external Brody proof receipt succeeds!
        canon_str = f"brody|sess-001|step-01|{chosen_id}"
        valid_sha = hashlib.sha256(canon_str.encode("utf-8")).hexdigest()
        good_brody = verify_consumer_reasoning_proof_v119(
            res_hyp,
            {"consumer_engine": "brody", "reasoning_session_id": "sess-001", "reasoning_step_id": "step-01", "consumed_unit_ids": [chosen_id], "proof_sha256": valid_sha},
        )
        assert good_brody["verified"] is True
        assert good_brody["used_in_reasoning"][0]["lifecycle_status"] == "USED_IN_REASONING"

        # 3. Grammar -> Logic rejects Continuum and returns the real connected chain!
        res_gram = search_semantic_relevance_v119(cc, "Comment passer d'une structure grammaticale à une proposition logique vérifiable ?", v118_db_path=v118_db, v119_db_path=v119_db)
        assert "fp-continuum" not in {u["id"] for u in res_gram["qualified_for_premise"]}
        assert any(p.get("chain_type") == "GRAMMAR_TO_PROPOSITION_TO_ASSERTION_TO_EVIDENCE" for p in res_gram["pertinent_relations_and_chains"])

        # 4. Counter-example: asking about Continuum DOES qualify Continuum!
        res_cont = search_semantic_relevance_v119(cc, "Qu'est-ce que le protocole Continuum de succession d'états ?", v118_db_path=v118_db, v119_db_path=v119_db)
        assert "fp-continuum" in {u["id"] for u in res_cont["qualified_for_premise"]}
    finally:
        cc.close()


@pytest.mark.skipif(not DEFAULT_V119_DB_PATH.exists(), reason="Real V1.19 derived layer not built")
def test_v119_real_canonical_data_false_positives_eliminated_and_generalization():
    """Verify V1.19 on REAL canonical data (208,346 nodes, 3,490,471,936 bytes untouched) across 12 queries."""
    before_bytes = CANONICAL_DB_PATH.stat().st_size
    cc = sqlite3.connect(f"file:{CANONICAL_DB_PATH.resolve().as_posix()}?mode=ro", uri=True)
    try:
        bat = run_v119_generalization_battery(cc)
        assert bat["uwg_simulates_brody_reasoning"] is False
        assert bat["queries_executed"] == 12
        by_id = {r["query_id"]: r for r in bat["results"]}

        # Never simulates USED_IN_REASONING anywhere
        for r in bat["results"]:
            assert r["counts"]["used_in_reasoning_count"] == 0
            assert r["used_in_reasoning"] == []

        # 1. Blue sky FR & EN: NO timestamp, Rayleigh gap honestly detected!
        for qid in ("Q01_ORIG_BLUE_SKY_FR", "Q05_REFORM_BLUE_SKY_EN"):
            r = by_id[qid]
            q_titles = [u["original_title"].lower() for u in r["qualified_for_premise"]]
            assert "timestamp" not in q_titles
            assert any(g["concept_id"] == "atmospheric_optics_sky" and g["gap_status"] == "MISSING_IN_CANONICAL_PATRIMONY" for g in r["missing_gaps"])

        # 2. Hypothesis vs Proof FR & EN: NO genetic drift fragment, real epistemic criteria qualified!
        for qid in ("Q02_ORIG_HYPOTHESIS_PROOF_FR", "Q06_REFORM_HYPOTHESIS_PROOF_EN"):
            r = by_id[qid]
            assert all("genetic drift" not in u["reconstructed_title"].lower() for u in r["qualified_for_premise"])
            assert r["counts"]["qualified_for_premise_count"] >= 2

        # 3. Grammar -> Logic FR & EN: NO Continuum, real connected grammar->proposition->assertion->evidence chain!
        for qid in ("Q03_ORIG_GRAMMAR_LOGIC_FR", "Q07_REFORM_GRAMMAR_LOGIC_EN"):
            r = by_id[qid]
            assert all("continuum" not in u["reconstructed_title"].lower() for u in r["qualified_for_premise"])
            assert any(p.get("chain_type") == "GRAMMAR_TO_PROPOSITION_TO_ASSERTION_TO_EVIDENCE" for p in r["pertinent_relations_and_chains"])

        # 4. Oscillator -> RLC FR & EN: real isomorphism parameters & damped oscillator formula qualified!
        for qid in ("Q04_ORIG_OSCILLATOR_RLC_FR", "Q08_REFORM_OSCILLATOR_RLC_EN"):
            r = by_id[qid]
            q_ids = {u["id"] for u in r["qualified_for_premise"]}
            assert "v095-derived-oscillator-rlc-isomorphism" in q_ids
            assert any(u["formula"] for u in r["qualified_for_premise"])

        # 5. Novel & counter-examples
        assert any("snell" in u["reconstructed_title"].lower() for u in by_id["Q09_NOVEL_SNELL_REFRACTION_FR"]["qualified_for_premise"])
        assert any("continuum" in u["reconstructed_title"].lower() for u in by_id["Q11_COUNTEREX_CONTINUUM_FR"]["qualified_for_premise"])
        assert len(by_id["Q12_INSUFFICIENT_SUPERCOND_FR"]["missing_gaps"]) >= 1
    finally:
        cc.close()

    assert CANONICAL_DB_PATH.stat().st_size == before_bytes


@pytest.mark.skipif(not DEFAULT_V119_DB_PATH.exists(), reason="Real V1.19 derived layer not built")
def test_v119_http_readonly_endpoints_and_client():
    """Verify V1.19 HTTP read-only routes and HTTP 403 write protection."""
    before_bytes = CANONICAL_DB_PATH.stat().st_size
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        client = ObsidiaReadOnlyConsumerClient(f"http://127.0.0.1:{port}", timeout=30.0)
        assert client.verify_ready()["ready"] is True

        bilan = client.v119_qualification_bilan()
        assert bilan["version"] == "1.19"
        assert bilan["total_canonical_objects_qualified"] == 208346

        res = client.v119_semantic_search("Pourquoi le ciel est-il bleu ?")
        assert res["status"] == "OK"
        assert res["epistemic_lifecycle"]["uwg_simulates_brody_reasoning"] is False
        assert res["counts"]["used_in_reasoning_count"] == 0

        bat = client.v119_verification_battery()
        assert bat["queries_executed"] == 12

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
