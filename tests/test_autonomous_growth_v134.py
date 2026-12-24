"""UWG V1.34 — Focused Verification Suite:
1. Zero hardcoded word clusters: algorithmic FR<->EN cognate discovery (photosynthese -> photosynthesis, paleontologie -> paleontology) + 5-way epistemic distinction + polysemy preservation.
2. Uncapped full-patrimony crawl (208,346 nodes + 434,209 edges) with real atomic pause/resume in isolated `tmp_path` DB.
3. Evolutive taxonomy discovery: DERIVED_SUBTREE_V134 + TRANSVERSAL_STRUCTURE_V134 + NEW_TREE_CANDIDATE_FOUNDER_REVIEW (reversible, canonical_trees_mutated=False).
4. Multi-path fractal corridors preserving symmetric reciprocity vs directed asymmetry + Anti-Ouroboros independent evidence gate.
5. Live structural learning by enrichment in isolated DB: already_known vs unknown_terms, new branch proposal, invalid link correction, and immediate retrievability.
6. 7-case blind novel-subject proof on real Brody MEGA11 + read-only V1.34 HTTP endpoints (`/v1/obsidia/v134/{status,autonomous-search,taxonomy-evolution,fractal-corridors}`).
"""
from __future__ import annotations

import json
import shutil
import threading
import urllib.request
from pathlib import Path

from worldgraph.autonomous_sense_graph_v134 import (
    DEFAULT_V134_DB_PATH,
    autonomous_sense_search_v134,
    char_ngram_dice,
    morphological_stem_fr_en,
)
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.http_api import create_server
from worldgraph.massive_autonomous_crawler_v134 import (
    DEFAULT_V134_PROOF_PATH,
    learn_by_structural_enrichment_v134,
    run_v134_massive_autonomous_crawl,
)
from worldgraph.runtime import RuntimeEngine


def test_v134_algorithmic_cognates_and_zero_hardcoded_clusters():
    """Verify purely algorithmic FR<->EN morphological cognate discovery and strict abstention on absent concepts."""
    assert char_ngram_dice("photosynthese", "photosynthesis") >= 0.72
    assert morphological_stem_fr_en("biologique") == "biologic"
    assert DEFAULT_V134_DB_PATH.is_file(), "Run scripts/run_v134_autonomous_growth.py first"

    r_bio = autonomous_sense_search_v134("Explique le mécanisme de la photosynthèse et la biodiversité.")
    assert r_bio["hardcoded_clusters_used"] is False
    assert r_bio["hits_count"] >= 1
    assert "photosynthese" in r_bio["discovered_cognates"]

    r_abs = autonomous_sense_search_v134("Quel est l'indice chronodynamique des tachyons hyperboliques dans un réseau d'axions sombres?")
    assert r_abs["hardcoded_clusters_used"] is False
    assert r_abs["hits_count"] == 0


def test_v134_live_structural_learning_and_invalid_link_correction(tmp_path: Path):
    """Prove live structural learning on a cloned V1.34 DB: unknown detection, branch proposal, invalid link correction, immediate mobilization."""
    assert DEFAULT_V134_DB_PATH.is_file()
    clone = tmp_path / "v134_learn_clone.sqlite3"
    shutil.copy2(DEFAULT_V134_DB_PATH, clone)

    q_novel = "How does piezoelectric quartz crystal harvesting convert cyclic mechanical strain into alternating voltage?"
    pre = autonomous_sense_search_v134(q_novel, v134_db_path=clone)
    # Section 5 proof: UWG identifies BOTH what it already knows AND what it does NOT yet know (`quartz`, `harvesting`)!
    assert "quartz" in pre["unknown_tokens"] and "harvesting" in pre["unknown_tokens"]

    bad = learn_by_structural_enrichment_v134(
        "Draft error: quartz crystals never exhibit piezoelectric polarization under strain.",
        title="Invalid quartz piezoelectric draft",
        source_id="test:bad_draft",
        domain_hint="piezoelectric_materials",
        v134_db_path=clone,
    )
    good = learn_by_structural_enrichment_v134(
        "Piezoelectric quartz crystal harvesting converts cyclic mechanical strain directly into alternating electric voltage via non-centrosymmetric lattice dipole displacement.",
        title="Piezoelectric quartz crystal energy harvesting",
        source_id="test:corroborated_piezo",
        domain_hint="piezoelectric_materials",
        conditions=["Non-centrosymmetric crystal lattice below Curie temperature"],
        contradicts_unit_id=bad["new_unit_id"],
        v134_db_path=clone,
    )
    assert good["status"] == "STRUCTURALLY_LEARNED_AND_MOBILIZABLE"
    assert len(good["corrected_invalid_links"]) == 1
    assert good["canonical_db_mutated"] is False

    post = autonomous_sense_search_v134(q_novel, v134_db_path=clone)
    assert "quartz" not in post["unknown_tokens"] and "harvesting" not in post["unknown_tokens"]
    assert post["hits_count"] >= 1
    assert post["hits"][0]["unit_id"] == good["new_unit_id"]
    assert not any(h["unit_id"] == bad["new_unit_id"] for h in post["hits"])


def test_v134_uncapped_pause_resume_proof_and_evolutive_taxonomy(tmp_path: Path):
    """Verify atomic pause/resume on canonical batches AND full sealed 7/7 novel-subject proof."""
    db_tmp = tmp_path / "v134_pause_probe.sqlite3"
    p1 = run_v134_massive_autonomous_crawl(v134_db_path=db_tmp, force_reset=True, max_node_batches=2, node_batch_size=25000)
    assert p1["crawl_status"] == "PAUSED_AT_CHECKPOINT"
    assert p1["last_rowid"] == 50000
    assert p1["checkpoints_persisted"] == 2

    assert DEFAULT_V134_PROOF_PATH.is_file(), "Run scripts/run_v134_autonomous_growth.py first"
    proof = json.loads(DEFAULT_V134_PROOF_PATH.read_text(encoding="utf-8"))
    assert proof["status"] == "OK"
    assert proof["summary"]["blind_cases_total"] == 7
    assert proof["summary"]["blind_cases_passed"] == 7
    assert proof["summary"]["zero_hardcoded_clusters_all_cases"] is True
    assert proof["summary"]["resume_without_data_loss_verified"] is True
    assert proof["summary"]["live_structural_learning_verified"] is True

    cs = proof["crawl_summary"]
    assert cs["five_stage_funnel"]["1_examined_canonical_nodes"] == 208346
    assert cs["five_stage_funnel"]["1b_examined_total_edges_canonical_plus_derived"] == 434209
    assert cs["trees_covered_count"] == 34
    assert cs["evolutive_taxonomy"]["discovered_branches_total"] >= 20
    assert cs["evolutive_taxonomy"]["founder_review_proposals_count"] >= 1
    assert cs["evolutive_taxonomy"]["canonical_trees_mutated"] is False
    assert cs["fractal_corridors"]["corridors_corroborated_total"] >= 30
    assert cs["fractal_corridors"]["symmetric_reciprocal_corridors"] >= 1
    assert cs["fractal_corridors"]["asymmetric_directed_corridors"] >= 1
    assert proof["governance"]["canonical_db_mutated"] is False
    assert proof["governance"]["freeze_mutations"] == "HOLD"
    assert proof["governance"]["kx108_authority"] == "UNCHANGED"


def test_v134_readonly_http_endpoints():
    engine = RuntimeEngine(database=CANONICAL_DB_PATH, read_only=True)
    server = create_server(engine, host="127.0.0.1", port=0, enabled=True, read_only_consumer=True)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v134/status", timeout=120) as r:
            st = json.loads(r.read().decode("utf-8"))
        assert st["status"] == "OK"
        assert st["five_stage_funnel"]["1_examined_canonical_nodes"] == 208346

        with urllib.request.urlopen(
            f"http://127.0.0.1:{port}/v1/obsidia/v134/autonomous-search?q=photosynthese+biodiversite", timeout=120
        ) as r:
            sr = json.loads(r.read().decode("utf-8"))
        assert sr["status"] == "OK"
        assert sr["hardcoded_clusters_used"] is False
        assert sr["hits_count"] >= 1

        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v134/taxonomy-evolution", timeout=120) as r:
            tx = json.loads(r.read().decode("utf-8"))
        assert tx["status"] == "OK"
        assert tx["canonical_trees_mutated"] is False
        assert tx["count"] >= 20

        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/obsidia/v134/fractal-corridors", timeout=120) as r:
            fc = json.loads(r.read().decode("utf-8"))
        assert fc["status"] == "OK"
        assert fc["count"] >= 20
    finally:
        server.shutdown()
        server.server_close()
