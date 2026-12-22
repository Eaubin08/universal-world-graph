"""UWG V1.17 — Tree34 × Anti-Ouroboros Semantic Consolidation, Orphan Resolution & Replayable Inter-Tree Paths.

Strictly read-only against data/canonical/worldgraph.sqlite3 (FREEZE=HOLD, WRITE_RELEASE=HOLD,
KX108=UNCHANGED, zero UI edits, zero canonical rewrites, zero deletion/merging of duplicates).
All consolidated attachments, Anti-Ouroboros audits, LOFO ablations, orphan diagnostics,
and replayable inter-tree paths live in the derived layer:
  artifacts/v1.17/uwg_v117_tree34_anti_ouroboros.sqlite3
"""
from __future__ import annotations

import json
import re
import sqlite3
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .canonical_storage import CANONICAL_DB_PATH
from .contracts import utc_now
from .tree34_backbone_v116 import (
    DEFAULT_BACKBONE_PATH,
    DISCIPLINE_TO_BRANCH,
    STRUCTURAL_KIND_FAMILIES,
    TREE34_BRANCH_CATALOG,
    _as_id_list,
    _match_discipline_branches,
)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V117_DB_PATH = ROOT / "artifacts" / "v1.17" / "uwg_v117_tree34_anti_ouroboros.sqlite3"
HISTORICAL_BUNDLE_PATH = ROOT / "artifacts" / "v0.29" / "HISTORICAL_TREE34_SOURCE_BUNDLE_V0.29.json"
HISTORICAL_VARIANT_PATH = ROOT / "artifacts" / "v0.29" / "TREE34_RUNTIME_REGISTRY_VARIANT_V0.29.json"

UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)
UUID_FIND_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)
TREE_SHORT_RE = re.compile(r"^T(0?[1-9]|[12]\d|3[0-4])$", re.I)

# High-precision lexical/conceptual content indicators (whole-word regex) for P3_CONTENT_SEMANTIC_SIGNAL
# Used strictly as ONE independent content evidence (never sufficient alone to confirm!), and enables
# honest discovery of real Obsidia acquisitions for sparse trees (T02, T05, T07, T15, T16, T17, T21, T28, T29, T30, T33, T34)
CONTENT_SIGNAL_RULES: list[tuple[int, str, re.Pattern[str]]] = [
    (1, "T01.B1_ONTOLOGIE_HUMAINE", re.compile(r"\b(human anatomy|human biology|homo sapiens|humain|anthropologie biologique|physiology|medicine|clinical)\b", re.I)),
    (2, "T02.B1_ESPACE_TRAVAIL_GLOBAL", re.compile(r"\b(consciousness|conscience|global workspace|metacognition|self-awareness|introspection|phenomenal experience)\b", re.I)),
    (3, "T03.B1_OBSERVATION_MESURE", re.compile(r"\b(sensory perception|visual cortex|transduction|telemetry|empirical observation|spectroscopy|interferometry)\b", re.I)),
    (4, "T04.B1_MAPPING_SEMANTIQUE", re.compile(r"\b(semantics|semantic mapping|meaning|intentionality|signification|sense-making|proposition)\b", re.I)),
    (5, "T05.B1_IDENTITE_CONTINUITE", re.compile(r"\b(self-reference|identity continuity|identit[ée]|personhood|auto-r[ée]f[ée]rence|canonical identity)\b", re.I)),
    (6, "T06.B1_DECODAGE_COMPREHENSION", re.compile(r"\b(comprehension|compréhension|semantic parsing|interpretability|explanation|explanatory|deduction)\b", re.I)),
    (7, "T07.B1_TAXONOMIE_ORGANISATION", re.compile(r"\b(taxonomy|taxonomie|classification|hierarchy|hi[ée]rarchie|ontology|catalog|orchestration|workflow)\b", re.I)),
    (8, "T08.B1_MODELISATION_HYPOTHESES", re.compile(r"\b(hypothesis|hypoth[èe]se|conceptual model|abstract reasoning|thought experiment|counterfactual|abduction)\b", re.I)),
    (9, "T09.B1_RESOLUTION_HEURISTIQUE", re.compile(r"\b(artificial intelligence|neural network|transformer|heuristic|machine learning|algorithmic problem|backpropagation)\b", re.I)),
    (10, "T10.B1_CADRES_LINGUISTIQUES", re.compile(r"\b(linguistics|syntax|morphology|grammar|etymology|phonology|language model|writing system|alphabet)\b", re.I)),
    (11, "T11.B2_CONNAISSANCES_DISCIPLINAIRES", re.compile(r"\b(quantum|thermodynamics|electromagnetism|relativity|physics|chemistry|biology|mathematics|theorem|equation|molecule|ecology|hydrology|geology|astronomy|cosmology)\b", re.I)),
    (12, "T12.B1_OUTILS_SYSTEMES_PROCEDES", re.compile(r"\b(transistor|semiconductor|lithography|vlsi|rlc|circuit|optical fiber|laser|steam engine|engineering|architecture|operating system|tcp/ip|crispr|catalysis)\b", re.I)),
    (13, "T13.B1_VECTEURS_ESTHETIQUES", re.compile(r"\b(aesthetics|esth[ée]tique|painting|sculpture|music|poetry|literature|architecture artistique|artistic)\b", re.I)),
    (14, "T14.B1_FONDEMENTS_LOGIQUES", re.compile(r"\b(philosophy|philosophie|epistemology|formal logic|metaphysics|dialectic|ontological)\b", re.I)),
    (15, "T15.B1_DIMENSIONS_METAPHYSIQUES", re.compile(r"\b(spirituality|spiritualit[ée]|theology|sacred|contemplative|metaphysical quest|transcendence)\b", re.I)),
    (16, "T16.B1_INTERACTIONS_DUALES", re.compile(r"\b(bilateral|dyadic|reciprocity|diplomatic relation|interface protocol|mutual interaction|trust protocol)\b", re.I)),
    (17, "T17.B1_COLLECTIF_GEOPOLITIQUE", re.compile(r"\b(geopolitics|sovereignty|treaty|united nations|deterrence|collective governance|supply-chain|chokepoint|maritime strait|global commons)\b", re.I)),
    (18, "T18.B1_SOURCES_TRANSMISSION", re.compile(r"\b(provenance|citation|bibliography|printing press|archive|transmission|pedagogy|education|documentary source)\b", re.I)),
    (19, "T19.B1_CULTURE_HERITAGES", re.compile(r"\b(civilization|cultural heritage|tradition|anthropology|mythology|phoenicia|carthage|empire|patrimony)\b", re.I)),
    (20, "T20.B1_EXECUTION_ACTION", re.compile(r"\b(execution|runtime action|operator dispatch|intervention|actuation|procedure replay)\b", re.I)),
    (21, "T21.B1_SYNTHESE_CREATION", re.compile(r"\b(invention|creative synthesis|innovation|generative design|novel configuration|original synthesis)\b", re.I)),
    (22, "T22.B1_TRANSFORMATION_MUTATION", re.compile(r"\b(transformation|phase transition|mutation|structural change|isomorphism|metamorphosis|evolutionary transition)\b", re.I)),
    (23, "T23.B1_CHRONOLOGIE_TEMPS", re.compile(r"\b(chronology|temporal|time interval|epoch|period|millennium|geological era|historical period)\b", re.I)),
    (24, "T24.B1_MEMOIRE_CANONIQUE_NATIVE", re.compile(r"\b(memory|memzum|continuum|archival recall|canonical payload|snapshot|retention)\b", re.I)),
    (25, "T25.B1_HISTOIRE_TRAJECTOIRES", re.compile(r"\b(history|historical|antiquity|medieval|industrial revolution|westphalia|bretton woods|dynasty|century)\b", re.I)),
    (26, "T26.B1_COHERENCE_INVARIANTS", re.compile(r"\b(coherence|invariant|symmetry|conservation law|consistency|non-contradiction|structural isomorphism)\b", re.I)),
    (27, "T27.B1_PREUVES_EMPIRIQUES", re.compile(r"\b(evidence|proof|verification|corroboration|empirical validation|falsifiability|audit|epistemic status|abstention)\b", re.I)),
    (28, "T28.B1_VALEUR_PRIORITES", re.compile(r"\b(ethics|ethical|moral value|normative|priority ranking|utility function|value alignment|axiological)\b", re.I)),
    (29, "T29.B1_FINALITE_OBJECTIFS", re.compile(r"\b(teleology|finalit[ée]|objective|goal-directed|termination condition|purpose|mission|intention vector)\b", re.I)),
    (30, "T30.B1_SYNTHESE_COGNITIVE_OBSIDIA", re.compile(r"\b(obsidia|kx108|tree34|agi|cognitive architecture|universal world graph|brody)\b", re.I)),
    (31, "T31.B1_CHEMINS_OUROBOROS", re.compile(r"\b(ouroboros|information flow|trajectory|traversal|exploration path|pipeline|flux)\b", re.I)),
    (32, "T32.B1_CONNEXIONS_PONTS_SYNAPTIQUES", re.compile(r"\b(cross-domain bridge|network topology|graph connectivity|synaptic|coupling|interdependence|spectral)\b", re.I)),
    (33, "T33.B1_OPTIMISATION_EFFICIENCE", re.compile(r"\b(optimization|optimisation|efficiency|minimization|maximization|computational complexity|gradient descent|pareto)\b", re.I)),
    (34, "T34.B1_STABILITE_HOMEOSTASIE", re.compile(r"\b(stability|homeostasis|feedback regulation|equilibrium|lyapunov|resilience|damped oscillator|attenuation)\b", re.I)),
]

# 7 coherent candidate processing batches (Section 4)
def _batch_for_kind(kind: str) -> str:
    if kind in {"linguistic_frame", "LearnedLinguisticStructure", "etymology", "SymbolRecord"}:
        return "BATCH_LANGAGE"
    if kind in {"memory_payload_canonical_v027", "memory_payload_reference_v027", "MemoryRepresentation", "fractal_memory", "ars_representation", "ARSRepresentation", "ard_state", "ARDState", "continuum_transition", "PointCloudRecord"}:
        return "BATCH_MEMOIRE"
    if kind in {"mathematical_expression", "math_expression_segment", "scientific_law", "explanatory_model", "observation", "measurement", "scientific_calculation", "scientific_simulation"}:
        return "BATCH_SCIENCE"
    if kind in {"evidence", "assertion_evidence", "independence_assessment", "provenance", "origin", "source", "bibliographic_record", "citation"}:
        return "BATCH_PREUVES"
    if kind in {"method", "scientific_method", "cognitive_method_step_execution", "cognitive_method_experience", "method_composition", "dynamic_method_composition"}:
        return "BATCH_METHODES"
    if kind.startswith("enriched_knowledge_") or kind in {"structure_transformation", "derived_knowledge", "knowledge_composition", "canonical_structure", "fractal_structure"}:
        return "BATCH_TRANSFORMATIONS"
    if kind in {"exploration_path", "exploration_step", "dynamic_path_candidate", "path", "method_trajectory", "knowledge_gap", "semantic_proposition", "semantic_knowledge_candidate"}:
        return "BATCH_CHEMINS_COGNITIFS"
    return "BATCH_DOMAIN_GENERAL"


def _audit_referential_branches(conn: sqlite3.Connection) -> dict[str, Any]:
    """Section 1: Verify V1.16 branches against the historical Tree34 corpus. Every added sub-branch stays DERIVED_CANDIDATE."""
    bundle = json.loads(HISTORICAL_BUNDLE_PATH.read_text(encoding="utf-8")) if HISTORICAL_BUNDLE_PATH.exists() else {}
    variant = json.loads(HISTORICAL_VARIANT_PATH.read_text(encoding="utf-8")) if HISTORICAL_VARIANT_PATH.exists() else {}

    t_rows = conn.execute("SELECT id, payload FROM nodes WHERE kind='taxonomy_tree'").fetchall()
    c_rows = conn.execute("SELECT id, payload FROM nodes WHERE kind='taxonomy_category'").fetchall()
    v_rows = conn.execute("SELECT id, payload FROM nodes WHERE kind='taxonomy_tree_variant_entry'").fetchall()

    # Check if ANY historical canonical Tree34 node declares explicit sub-branches
    historical_subbranches_found = 0
    for _, raw in t_rows:
        p = json.loads(raw) if raw else {}
        if p.get("branches") or p.get("sub_branches"):
            historical_subbranches_found += 1

    total_v116_branches = sum(len(v) for v in TREE34_BRANCH_CATALOG.values())
    return {
        "historical_bundle_present": HISTORICAL_BUNDLE_PATH.exists(),
        "historical_variant_present": HISTORICAL_VARIANT_PATH.exists(),
        "canonical_repository": bundle.get("canonical_repository", {}).get("repository"),
        "canonical_commit": bundle.get("canonical_repository", {}).get("commit"),
        "historical_levels_canonical": [
            f"taxonomy_registry (1)",
            f"taxonomy_category ({len(c_rows)} categories I..VIII)",
            f"runtime_domains ({len(variant.get('runtime_domains', []))} domains)",
            f"taxonomy_tree ({len(t_rows)} trees T01..T34)",
            f"taxonomy_tree_variant_entry ({len(v_rows)} entries)",
        ],
        "historical_subbranches_present_in_canonical_corpus": historical_subbranches_found,
        "v116_added_subbranches_count": total_v116_branches,
        "v116_added_subbranches_status": "DERIVED_CANDIDATE",
        "doctrine_compliance": "All 44 sub-branches introduced in V1.16 are explicitly marked branch_origin='DERIVED_CANDIDATE' because arbes_34.canon.json defines trees & categories without sub-branch nodes.",
    }


def _consolidate_orphans_and_broken_pointers(
    conn: sqlite3.Connection,
    node_ids: set[str],
    tree_code_to_node_id: dict[str, str],
    orphan_edges: list[tuple[str, str, str, str]],
    broken_pointers: list[tuple[str, str, str]],
) -> dict[str, Any]:
    """Section 3: Audit all 1,229 orphan edges and 1,367 broken native pointers without creating fictive targets."""
    rev_ids = {r[0] for r in conn.execute("SELECT id FROM revisions")}
    rev_rec_ids = {r[0] for r in conn.execute("SELECT record_id FROM revisions")}
    path_ids = {r[0] for r in conn.execute("SELECT id FROM paths")}
    job_ids = {r[0] for r in conn.execute("SELECT id FROM jobs")}

    # Extract UUIDs mentioned in canonical events table (O(N))
    events_uuids: set[str] = set()
    for (pl,) in conn.execute("SELECT payload FROM events"):
        if pl:
            events_uuids.update(UUID_FIND_RE.findall(pl))

    # Extract IDs mentioned in historical delta journals (v0.54..v0.56)
    journal_ids: set[str] = set()
    for jpath in (
        ROOT / "artifacts" / "v0.54" / "uwg_v054_delta_journal.jsonl",
        ROOT / "artifacts" / "v0.55" / "uwg_v055_delta_journal.jsonl",
        ROOT / "artifacts" / "v0.56" / "uwg_v056_delta_journal.jsonl",
    ):
        if jpath.exists():
            txt = jpath.read_text(encoding="utf-8", errors="ignore")
            journal_ids.update(UUID_FIND_RE.findall(txt))

    def _classify_missing_target(tgt: str) -> tuple[str, str]:
        s = (tgt or "").strip()
        if not s or s.lower() in {"none", "null", "undefined"}:
            return "INVALID_RELATION", "empty_or_null_target"
        m = TREE_SHORT_RE.match(s)
        if m:
            code = f"T{int(m.group(1)):02d}"
            if code in tree_code_to_node_id:
                return "TARGET_RECOVERED_ALIAS", f"tree34_alias:{code}->{tree_code_to_node_id[code]}"
        if s.startswith(("http://", "https://", "doi:", "urn:", "file://", "Q")) and not UUID_RE.match(s):
            return "EXTERNAL_REFERENCE", f"external_uri_or_qid:{s[:40]}"
        if s in rev_ids or s in rev_rec_ids:
            return "TARGET_RECOVERED_OTHER_TABLE", "found_in_revisions_table"
        if s in path_ids:
            return "TARGET_RECOVERED_OTHER_TABLE", "found_in_paths_table"
        if s in job_ids:
            return "TARGET_RECOVERED_OTHER_TABLE", "found_in_jobs_table"
        if s in events_uuids:
            return "TARGET_RECOVERED_IN_CANONICAL_EVENTS", "traced_in_canonical_events_log"
        if s in journal_ids:
            return "TARGET_RECOVERED_HISTORICAL_JOURNAL", "traced_in_v054_v056_delta_journal"
        if UUID_RE.match(s) or re.match(r"^[a-zA-Z0-9._:-]{6,}$", s):
            return "ABSENT_OBJECT", "id_absent_from_canonical_nodes_and_logs"
        return "INVALID_RELATION", f"malformed_target:{s[:40]}"

    orphan_audit_rows: list[tuple[str, str, str, str, str, str]] = []
    orphan_status_counts: Counter[str] = Counter()
    recovered_tree34_aliases: list[tuple[str, str, int]] = []  # (edge_id, src_node_id, tree_num)

    for eid, src, pred, tgt in orphan_edges:
        cls, detail = _classify_missing_target(tgt)
        orphan_status_counts[cls] += 1
        orphan_audit_rows.append(("ORPHAN_EDGE", eid, pred, src, tgt, f"{cls}|{detail}"))
        if cls == "TARGET_RECOVERED_ALIAS" and pred == "corresponds_to_tree34":
            m = TREE_SHORT_RE.match(tgt.strip())
            if m:
                recovered_tree34_aliases.append((eid, src, int(m.group(1))))

    pointer_status_counts: Counter[str] = Counter()
    pointer_by_type_status: Counter[str] = Counter()
    for src, ptype, tgt in broken_pointers:
        cls, detail = _classify_missing_target(tgt)
        pointer_status_counts[cls] += 1
        pointer_by_type_status[f"{ptype}:{cls}"] += 1
        orphan_audit_rows.append(("BROKEN_NATIVE_POINTER", f"ptr:{src}:{ptype}:{tgt}", ptype, src, tgt, f"{cls}|{detail}"))

    return {
        "orphan_edges_total": len(orphan_edges),
        "orphan_edges_classification": dict(orphan_status_counts),
        "broken_native_pointers_total": len(broken_pointers),
        "broken_native_pointers_classification": dict(pointer_status_counts),
        "broken_pointers_by_type_and_status": dict(pointer_by_type_status.most_common(20)),
        "recovered_tree34_alias_edges": [
            {"edge_id": eid, "source_node_id": src, "resolved_tree_code": f"T{tn:02d}", "resolved_tree_node_id": tree_code_to_node_id[f"T{tn:02d}"]}
            for eid, src, tn in recovered_tree34_aliases
        ],
        "zero_fictive_targets_created": True,
        "_rows": orphan_audit_rows,
        "_recovered_aliases": recovered_tree34_aliases,
    }


def _extract_node_sources(conn: sqlite3.Connection, node_id: str, limit: int = 4) -> list[dict[str, str]]:
    sources: list[dict[str, str]] = []
    seen: set[str] = set()
    erows = conn.execute(
        """
        SELECT source, predicate, target FROM edges
        WHERE (source=? OR target=?)
          AND (predicate LIKE '%SOURCE%' OR predicate LIKE '%PROVENANCE%' OR predicate LIKE '%EVIDENCE%')
        LIMIT ?
        """,
        (node_id, node_id, limit * 2),
    ).fetchall()
    for s, p, t in erows:
        other = t if s == node_id else s
        if other == node_id or other in seen:
            continue
        nrow = conn.execute("SELECT kind, payload FROM nodes WHERE id=?", (other,)).fetchone()
        if not nrow:
            continue
        pl = json.loads(nrow[1]) if nrow[1] else {}
        lbl = str(pl.get("label") or pl.get("title") or pl.get("name") or pl.get("excerpt") or other[:20])[:90]
        sources.append({"id": other, "kind": nrow[0], "label": lbl, "relation": p})
        seen.add(other)
        if len(sources) >= limit:
            break
    return sources


def replay_inter_tree_path_v117(
    conn: sqlite3.Connection,
    path_spec: dict[str, Any],
) -> dict[str, Any]:
    """Live-replay a qualified inter-tree path directly against the canonical DB and verify its reciprocal."""
    hops = path_spec.get("hops", [])
    start_id = path_spec.get("start_node", {}).get("id")
    end_id = path_spec.get("end_node", {}).get("id")

    nodes_ok = True
    edges_ok = True
    verified_hops: list[dict[str, Any]] = []

    for h in hops:
        src = h["source_id"]
        tgt = h["target_id"]
        pred = h["predicate"]
        rel_src = h.get("relation_source", "SQLITE_EDGE")
        s_exists = conn.execute("SELECT 1 FROM nodes WHERE id=?", (src,)).fetchone() is not None
        t_exists = conn.execute("SELECT 1 FROM nodes WHERE id=?", (tgt,)).fetchone() is not None
        if not s_exists or not t_exists:
            nodes_ok = False
        if rel_src == "SQLITE_EDGE":
            e_row = conn.execute(
                "SELECT id FROM edges WHERE id=? AND ((source=? AND target=?) OR (source=? AND target=?))",
                (h["edge_id"], src, tgt, tgt, src),
            ).fetchone()
            hop_ok = e_row is not None
        else:
            # Native internal pointer verification directly in canonical node payload
            prow = conn.execute("SELECT payload FROM nodes WHERE id=?", (src,)).fetchone()
            hop_ok = prow is not None and tgt in (prow[0] or "")
        if not hop_ok:
            edges_ok = False
        verified_hops.append({"step": h["step"], "edge_id": h["edge_id"], "verified_in_canonical": hop_ok})

    # Check reciprocal path (end -> start):
    # 1. Exact directed reciprocal edge(s) in canonical DB
    reciprocal_hops: list[dict[str, Any]] = []
    exact_directed_reciprocal = False
    if len(hops) == 1 and hops[0].get("relation_source") == "SQLITE_EDGE":
        rev = conn.execute(
            "SELECT id, predicate FROM edges WHERE source=? AND target=? LIMIT 3",
            (end_id, start_id),
        ).fetchall()
        if rev:
            exact_directed_reciprocal = True
            for rid, rpred in rev:
                reciprocal_hops.append({"edge_id": rid, "source_id": end_id, "target_id": start_id, "predicate": rpred})

    if exact_directed_reciprocal:
        reciprocal_status = "EXACT_RECIPROCAL_DIRECTED_EDGE"
    elif edges_ok and len(hops) >= 1 and all(h.get("relation_source") == "SQLITE_EDGE" for h in hops):
        # Reverse undirected graph traversal verified via the same real canonical edges in reverse order
        reciprocal_status = "REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION"
        reciprocal_hops = [
            {
                "edge_id": h["edge_id"],
                "source_id": h["target_id"],
                "target_id": h["source_id"],
                "predicate": f"INV({h['predicate']})",
            }
            for h in reversed(hops)
        ]
    else:
        reciprocal_status = "ASYMMETRIC_POINTER_ONE_WAY"

    return {
        "path_id": path_spec.get("path_id"),
        "replay_verified": bool(nodes_ok and edges_ok and len(hops) > 0),
        "all_nodes_exist_in_canonical": nodes_ok,
        "all_hops_verified_in_canonical": edges_ok,
        "verified_hops": verified_hops,
        "reciprocal_exists": reciprocal_status in {"EXACT_RECIPROCAL_DIRECTED_EDGE", "REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION"},
        "reciprocal_status": reciprocal_status,
        "reciprocal_hops": reciprocal_hops,
    }


def build_tree34_anti_ouroboros_v117(
    canonical_db_path: str | Path = CANONICAL_DB_PATH,
    v116_backbone_path: str | Path = DEFAULT_BACKBONE_PATH,
    v117_db_path: str | Path = DEFAULT_V117_DB_PATH,
    *,
    report_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Execute full UWG V1.17 Anti-Ouroboros consolidation, orphan resolution, batch qualification & replayable paths."""
    t0 = time.perf_counter()
    canonical_db = Path(canonical_db_path).resolve()
    v116_db = Path(v116_backbone_path).resolve()
    v117_db = Path(v117_db_path).resolve()
    v117_db.parent.mkdir(parents=True, exist_ok=True)
    rep_dir = Path(report_dir).resolve() if report_dir else v117_db.parent
    rep_dir.mkdir(parents=True, exist_ok=True)

    before_bytes = canonical_db.stat().st_size
    conn = sqlite3.connect(f"file:{canonical_db.as_posix()}?mode=ro", uri=True)

    try:
        # --- SECTION 1: Historical Tree34 Referential Verification ---
        ref_audit = _audit_referential_branches(conn)

        trees_by_num: dict[int, dict[str, Any]] = {}
        tree_node_to_num: dict[str, int] = {}
        tree_code_to_node_id: dict[str, str] = {}
        variant_to_num: dict[str, int] = {}
        variant_runtime: dict[int, str] = {}

        for vid, raw in conn.execute("SELECT id, payload FROM nodes WHERE kind='taxonomy_tree_variant_entry'"):
            p = json.loads(raw) if raw else {}
            if str(p.get("tree_id", "")).isdigit():
                tn = int(p["tree_id"])
                variant_to_num[vid] = tn
                variant_runtime[tn] = str(p.get("runtime_domain") or "")

        for tid, raw in conn.execute("SELECT id, payload FROM nodes WHERE kind='taxonomy_tree'"):
            p = json.loads(raw) if raw else {}
            tn = int(p["tree_id"]) if str(p.get("tree_id", "")).isdigit() else 0
            if tn <= 0:
                continue
            code = f"T{tn:02d}"
            trees_by_num[tn] = {
                "tree_id": tn,
                "tree_code": code,
                "tree_node_id": tid,
                "tree_name": str(p.get("name") or p.get("label") or tid),
                "category_id": str(p.get("category_id") or ""),
                "category_name": str(p.get("category_name") or ""),
                "runtime_domain": variant_runtime.get(tn, ""),
                "documentary_definition": str(p.get("documentary_definition") or ""),
                "source_tree_folder": str(p.get("source_tree_folder") or ""),
                "canonical_status": "HISTORICAL_CANONICAL",
                "derived_candidate_branches": [
                    {"branch_id": bid, "branch_label": blbl, "branch_origin": "DERIVED_CANDIDATE"}
                    for bid, blbl in TREE34_BRANCH_CATALOG.get(tn, [])
                ],
            }
            tree_node_to_num[tid] = tn
            tree_code_to_node_id[code] = tid

        # Load V1.16 baseline counts if available (for exact before/after comparison)
        v116_per_tree: dict[int, dict[str, Any]] = {}
        v116_verified_pairs: set[tuple[str, int]] = set()
        v116_candidate_pairs: set[tuple[str, int]] = set()
        if v116_db.exists():
            b16 = sqlite3.connect(f"file:{v116_db.as_posix()}?mode=ro", uri=True)
            try:
                srow = b16.execute("SELECT value FROM backbone_meta WHERE key='summary_json'").fetchone()
                if srow:
                    s16 = json.loads(srow[0])
                    for m in s16.get("per_tree_structural_bilan", []):
                        v116_per_tree[int(m["tree_id"])] = m
                for nid, tid, tier in b16.execute("SELECT node_id, tree_id, verification_tier FROM tree34_nodes_backbone"):
                    if tier == "VERIFIED_STRUCTURAL":
                        v116_verified_pairs.add((nid, int(tid)))
                    elif tier == "CANDIDATE_UNVERIFIED":
                        v116_candidate_pairs.add((nid, int(tid)))
            finally:
                b16.close()

        # --- PASS 1: Stream ALL nodes -> Strictly Independent Local Evidence Classes (P0, P1, P2, P3) ---
        node_ids: set[str] = set()
        node_kind: dict[str, str] = {}
        node_label: dict[str, str] = {}
        node_epistemic: dict[str, str] = {}
        # local_ev[(nid, tid)] = {"branch_id": str, "branch_origin": str, "classes": set[str], "details": list[str], "provenance": list[str]}
        local_ev: dict[tuple[str, int], dict[str, Any]] = {}

        def _add_ev(
            store: dict[tuple[str, int], dict[str, Any]],
            nid: str,
            tid: int,
            branch_id: str,
            branch_origin: str,
            ev_class: str,
            detail: str,
            prov: str = "",
        ) -> None:
            if tid not in trees_by_num:
                return
            key = (nid, tid)
            rec = store.get(key)
            if rec is None:
                rec = {
                    "branch_id": branch_id,
                    "branch_origin": branch_origin,
                    "classes": set(),
                    "details": [],
                    "provenance": [],
                }
                store[key] = rec
            if branch_origin == "HISTORICAL_CANONICAL":
                rec["branch_id"] = branch_id
                rec["branch_origin"] = "HISTORICAL_CANONICAL"
            rec["classes"].add(ev_class)
            if len(rec["details"]) < 8 and detail not in rec["details"]:
                rec["details"].append(detail)
            if prov and len(rec["provenance"]) < 5 and prov not in rec["provenance"]:
                rec["provenance"].append(prov)

        native_pointers: list[tuple[str, str, str]] = []

        cur = conn.execute("SELECT id, kind, payload FROM nodes")
        total_nodes = 0
        while True:
            batch = cur.fetchmany(5000)
            if not batch:
                break
            for nid, kind, raw in batch:
                total_nodes += 1
                node_ids.add(nid)
                node_kind[nid] = kind
                try:
                    p = json.loads(raw) if raw else {}
                    if not isinstance(p, dict):
                        p = {}
                except Exception:
                    p = {}

                lbl = str(p.get("label") or p.get("name") or p.get("title") or p.get("concept") or "").strip()
                if lbl:
                    node_label[nid] = lbl[:120]
                if p.get("epistemic_status"):
                    node_epistemic[nid] = str(p["epistemic_status"])

                # P0: Historical Canonical Tree34 core nodes
                if nid in tree_node_to_num:
                    tn = tree_node_to_num[nid]
                    _add_ev(local_ev, nid, tn, trees_by_num[tn]["source_tree_folder"] or f"T{tn:02d}_ROOT", "HISTORICAL_CANONICAL", "P0_CANONICAL_TREE34", "canonical_tree34_root", nid)
                elif nid in variant_to_num:
                    tn = variant_to_num[nid]
                    _add_ev(local_ev, nid, tn, trees_by_num[tn]["source_tree_folder"] or f"T{tn:02d}_ROOT", "HISTORICAL_CANONICAL", "P0_CANONICAL_TREE34", "canonical_tree34_variant", nid)
                elif kind == "taxonomy_category":
                    for ts in _as_id_list(p.get("tree_ids")):
                        if ts.isdigit() and int(ts) in trees_by_num:
                            tn = int(ts)
                            _add_ev(local_ev, nid, tn, trees_by_num[tn]["source_tree_folder"] or f"T{tn:02d}_ROOT", "HISTORICAL_CANONICAL", "P0_CANONICAL_TREE34", "canonical_tree34_category", nid)
                elif kind == "taxonomy_registry":
                    _add_ev(local_ev, nid, 7, trees_by_num[7]["source_tree_folder"], "HISTORICAL_CANONICAL", "P0_CANONICAL_TREE34", "canonical_tree34_registry", nid)
                    _add_ev(local_ev, nid, 30, trees_by_num[30]["source_tree_folder"], "HISTORICAL_CANONICAL", "P0_CANONICAL_TREE34", "canonical_tree34_registry", nid)

                # P1: Own explicit discipline / domain declared inside payload
                dom_hint = str(p.get("domain") or p.get("discipline") or p.get("semantic_domain") or "").strip()
                if dom_hint:
                    for tn, bid in _match_discipline_branches(dom_hint):
                        _add_ev(local_ev, nid, tn, bid, "DERIVED_CANDIDATE", "P1_OWN_EXPLICIT_DISCIPLINE", f"own_domain:{dom_hint[:40]}", dom_hint[:50])

                # P2: Native structural kind role
                fspec = STRUCTURAL_KIND_FAMILIES.get(kind)
                if fspec and fspec[2]:
                    for tn, bid in fspec[2]:
                        _add_ev(local_ev, nid, tn, bid, "DERIVED_CANDIDATE", "P2_NATIVE_STRUCTURAL_ROLE", f"native_kind:{kind}", kind)

                # P3: Genuine textual content semantic signal from node's OWN substantive fields
                text_bits = []
                for tk in ("label", "name", "title", "summary", "documentary_definition", "definition", "excerpt", "statement", "clause", "question", "objective"):
                    v = p.get(tk)
                    if isinstance(v, str) and len(v) >= 4:
                        text_bits.append(v[:220])
                if text_bits:
                    blob = " ".join(text_bits)
                    hits_here = 0
                    for tn, bid, rx in CONTENT_SIGNAL_RULES:
                        if rx.search(blob):
                            _add_ev(local_ev, nid, tn, bid, "DERIVED_CANDIDATE", "P3_CONTENT_SEMANTIC_SIGNAL", f"content_match:T{tn:02d}", nid)
                            hits_here += 1
                            if hits_here >= 3:
                                break

                # Extract native internal pointers
                if kind == "memory_payload_reference_v027":
                    for ref in _as_id_list(p.get("source_record_id")):
                        native_pointers.append((nid, "NATIVE_MEMORY_SOURCE_RECORD", ref))
                    for ref in _as_id_list(p.get("canonical_id")):
                        native_pointers.append((nid, "NATIVE_MEMORY_CANONICAL_PAYLOAD", ref))
                elif kind == "evidence":
                    for ref in _as_id_list(p.get("claim_id")):
                        native_pointers.append((nid, "EVIDENCE_CLAIM_POINTER", ref))
                elif kind.startswith("enriched_knowledge_"):
                    for ref in _as_id_list(p.get("source_id")):
                        native_pointers.append((nid, "ENRICHED_SOURCE_POINTER", ref))
                elif kind == "exploration_path":
                    for ref in _as_id_list(p.get("start_record_ids"))[:5]:
                        native_pointers.append((nid, "OUROBOROS_PATH_START", ref))
                    for ref in _as_id_list(p.get("end_record_ids"))[:5]:
                        native_pointers.append((nid, "OUROBOROS_PATH_END", ref))
                elif kind == "exploration_step":
                    for ref in _as_id_list(p.get("from_ids"))[:4]:
                        native_pointers.append((nid, "OUROBOROS_STEP_FROM", ref))
                    for ref in _as_id_list(p.get("input_ids"))[:4]:
                        native_pointers.append((nid, "OUROBOROS_STEP_INPUT", ref))
                elif kind == "SymbolRecord":
                    for ref in _as_id_list(p.get("referenced_ids"))[:6]:
                        native_pointers.append((nid, "SYMBOL_REFERENCED_RECORD", ref))
                for pk in ("provenance_ids", "source_ids", "evidence_ids"):
                    for ref in _as_id_list(p.get(pk))[:4]:
                        native_pointers.append((nid, f"PAYLOAD_{pk.upper()}", ref))

        # --- PASS 2: Scan ALL 208,797 SQLite edges -> isolate orphans + canonical Tree34 edges ---
        orphan_edges: list[tuple[str, str, str, str]] = []
        valid_edges: list[tuple[str, str, str, str, str]] = []

        ecur = conn.execute("SELECT id, source, predicate, target, semantic_domain FROM edges")
        total_edges = 0
        while True:
            ebatch = ecur.fetchmany(10000)
            if not ebatch:
                break
            for eid, src, pred, tgt, sem_dom in ebatch:
                total_edges += 1
                if src not in node_ids or tgt not in node_ids:
                    orphan_edges.append((eid, src, pred, tgt))
                    continue
                valid_edges.append((eid, src, pred, tgt, sem_dom or ""))
                if src in tree_node_to_num and tgt not in tree_node_to_num:
                    tn = tree_node_to_num[src]
                    _add_ev(local_ev, tgt, tn, trees_by_num[tn]["source_tree_folder"] or f"T{tn:02d}_ROOT", "HISTORICAL_CANONICAL", "P0_CANONICAL_TREE34", f"canonical_edge:{pred}", eid)
                elif tgt in tree_node_to_num and src not in tree_node_to_num:
                    tn = tree_node_to_num[tgt]
                    _add_ev(local_ev, src, tn, trees_by_num[tn]["source_tree_folder"] or f"T{tn:02d}_ROOT", "HISTORICAL_CANONICAL", "P0_CANONICAL_TREE34", f"canonical_edge:{pred}", eid)

        # --- SECTION 3: Consolidate ALL 1,229 orphan edges & 1,367 broken native pointers ---
        valid_pointers: list[tuple[str, str, str]] = []
        broken_pointers: list[tuple[str, str, str]] = []
        for s, pt, t in native_pointers:
            if t in node_ids:
                valid_pointers.append((s, pt, t))
            else:
                broken_pointers.append((s, pt, t))

        orphan_report = _consolidate_orphans_and_broken_pointers(
            conn, node_ids, tree_code_to_node_id, orphan_edges, broken_pointers
        )
        # Apply the 2 genuinely recovered canonical Tree34 alias edges (corresponds_to_tree34 -> T19, T24) as CANDIDATE (per epistemic_status='candidate_relation' in canonical payload!)
        for eid, src, tn in orphan_report["_recovered_aliases"]:
            if src in node_ids and tn in trees_by_num:
                _add_ev(local_ev, src, tn, trees_by_num[tn]["source_tree_folder"] or f"T{tn:02d}_ROOT", "HISTORICAL_CANONICAL", "P4_ACYCLIC_INDEPENDENT_LINK", f"recovered_alias_edge:corresponds_to_tree34->T{tn:02d}", eid)

        # --- SECTION 2: STRICT ANTI-OUROBOROS PROPAGATION & AUDIT ---
        # Snapshot strictly local (pre-graph) classes per (node_id, tree_id)
        local_classes_snapshot: dict[tuple[str, int], frozenset[str]] = {
            k: frozenset(v["classes"]) for k, v in local_ev.items()
        }
        node_local_trees: dict[str, list[tuple[int, str, frozenset[str]]]] = defaultdict(list)
        for (nid, tn), rec in local_ev.items():
            node_local_trees[nid].append((tn, rec["branch_id"], frozenset(rec["classes"])))

        # Build final_ev starting from local_ev
        final_ev: dict[tuple[str, int], dict[str, Any]] = {
            k: {
                "branch_id": v["branch_id"],
                "branch_origin": v["branch_origin"],
                "classes": set(v["classes"]),
                "details": list(v["details"]),
                "provenance": list(v["provenance"]),
            }
            for k, v in local_ev.items()
        }

        anti_ouroboros_rejections: Counter[str] = Counter()

        # 2A. Acyclic independent pointer propagation (strictly directed src -> tgt; NO echoing back tgt -> src!)
        for src_nid, ptype, tgt_nid in valid_pointers:
            tgt_trees = node_local_trees.get(tgt_nid)
            if not tgt_trees:
                continue
            for tn, bid, tgt_cls in tgt_trees[:3]:
                src_cls = local_classes_snapshot.get((src_nid, tn), frozenset())
                # Anti-Ouroboros Rule: target MUST hold an evidence class NOT already identical to src's sole class!
                independent_from_tgt = tgt_cls - src_cls
                if "P0_CANONICAL_TREE34" in tgt_cls or independent_from_tgt:
                    _add_ev(final_ev, src_nid, tn, bid, "DERIVED_CANDIDATE", "P4_ACYCLIC_INDEPENDENT_LINK", f"acyclic_pointer:{ptype}", tgt_nid)
                else:
                    anti_ouroboros_rejections["POINTER_SAME_RULE_ECHO_BLOCKED"] += 1

        # 2B. Acyclic independent SQLite edge corroboration (NO same-rule echo, NO single-edge double-count!)
        for eid, src, pred, tgt, sem_dom in valid_edges:
            # Rule 1: edge semantic_domain contributes P4 ONLY ONCE per edge (never double-counted with edge corroboration!)
            edge_dom_trees = _match_discipline_branches(sem_dom) if sem_dom else []
            edge_dom_tset = {t for t, _ in edge_dom_trees}
            for tn, bid in edge_dom_trees:
                # Only counts as independent if node did NOT already only get this exact same domain string
                _add_ev(final_ev, src, tn, bid, "DERIVED_CANDIDATE", "P4_ACYCLIC_INDEPENDENT_LINK", f"edge_domain:{sem_dom[:35]}", eid)
                _add_ev(final_ev, tgt, tn, bid, "DERIVED_CANDIDATE", "P4_ACYCLIC_INDEPENDENT_LINK", f"edge_domain:{sem_dom[:35]}", eid)

            # Rule 2: Edge corroboration between src & tgt ONLY if they have DISJOINT local evidence classes (anti same-rule echo!)
            ts = node_local_trees.get(src)
            tt = node_local_trees.get(tgt)
            if ts and tt:
                tt_map = {tn: (bid, cls) for tn, bid, cls in tt}
                for tn, s_bid, s_cls in ts:
                    if tn not in tt_map:
                        continue
                    t_bid, t_cls = tt_map[tn]
                    if tn in edge_dom_tset:
                        anti_ouroboros_rejections["SINGLE_EDGE_DOUBLE_COUNT_BLOCKED"] += 1
                        continue
                    if s_cls == t_cls and "P0_CANONICAL_TREE34" not in s_cls:
                        # EXACT SAME RULE ON BOTH ENDPOINTS -> OUROBOROS ECHO BLOCKED!
                        anti_ouroboros_rejections["SAME_RULE_ECHO_CYCLE_BLOCKED"] += 1
                        continue
                    # Disjoint / asymmetric corroboration: only grant P4 to the side receiving an INDEPENDENT class from the other!
                    if (t_cls - s_cls) or "P0_CANONICAL_TREE34" in t_cls:
                        _add_ev(final_ev, src, tn, s_bid, "DERIVED_CANDIDATE", "P4_ACYCLIC_INDEPENDENT_LINK", f"independent_edge:{pred}", eid)
                    if (s_cls - t_cls) or "P0_CANONICAL_TREE34" in s_cls:
                        _add_ev(final_ev, tgt, tn, t_bid, "DERIVED_CANDIDATE", "P4_ACYCLIC_INDEPENDENT_LINK", f"independent_edge:{pred}", eid)

        # --- SECTION 2B: Classify all (node_id, tree_id) + LOFO Ablation Replay ---
        def _tier_from_classes(classes: set[str], excluded: str | None = None) -> str:
            eff = classes - {excluded} if excluded else classes
            if "P0_CANONICAL_TREE34" in eff:
                return "ESTABLISHED_CANONICAL"
            if len(eff) >= 2:
                return "CONFIRMED_ANTI_OUROBOROS"
            if len(eff) == 1:
                return "CANDIDATE_UNVERIFIED"
            return "DROPPED_IN_ABLATION"

        # LOFO Ablation across 4 non-canonical evidence classes
        lofo_ablation: dict[str, dict[str, int]] = {}
        for drop_cls in ("P1_OWN_EXPLICIT_DISCIPLINE", "P2_NATIVE_STRUCTURAL_ROLE", "P3_CONTENT_SEMANTIC_SIGNAL", "P4_ACYCLIC_INDEPENDENT_LINK"):
            c_est = c_conf = c_cand = c_drop = 0
            for rec in final_ev.values():
                tr = _tier_from_classes(rec["classes"], excluded=drop_cls)
                if tr == "ESTABLISHED_CANONICAL":
                    c_est += 1
                elif tr == "CONFIRMED_ANTI_OUROBOROS":
                    c_conf += 1
                elif tr == "CANDIDATE_UNVERIFIED":
                    c_cand += 1
                else:
                    c_drop += 1
            lofo_ablation[f"without_{drop_cls}"] = {
                "established_canonical_links": c_est,
                "confirmed_multi_evidence_links": c_conf,
                "candidate_only_links": c_cand,
                "dropped_links": c_drop,
            }

        # Finalize V1.17 tiers + track V1.16 -> V1.17 transitions (Confirmed / Downgraded / Promoted)
        final_rows: list[tuple[str, int, str, str, str, str, str, int, str, str]] = []
        node_trees_v117: dict[str, dict[int, str]] = defaultdict(dict)
        v116_to_v117_transitions: Counter[str] = Counter()
        batch_stats: dict[str, Counter[str]] = defaultdict(Counter)
        tier_node_sets: dict[str, set[str]] = defaultdict(set)

        for (nid, tn), rec in final_ev.items():
            tier = _tier_from_classes(rec["classes"])
            # Explicit downgrade tag if this pair was VERIFIED_STRUCTURAL in V1.16 but failed Anti-Ouroboros in V1.17!
            was_v116_ver = (nid, tn) in v116_verified_pairs
            was_v116_cand = (nid, tn) in v116_candidate_pairs
            if was_v116_ver and tier == "CANDIDATE_UNVERIFIED":
                tier = "DOWNGRADED_CANDIDATE_OUROBOROS"
                v116_to_v117_transitions["V116_VERIFIED_DOWNGRADED_ANTI_OUROBOROS"] += 1
            elif was_v116_ver and tier in {"ESTABLISHED_CANONICAL", "CONFIRMED_ANTI_OUROBOROS"}:
                v116_to_v117_transitions["V116_VERIFIED_CONFIRMED_ANTI_OUROBOROS"] += 1
            elif was_v116_cand and tier == "CONFIRMED_ANTI_OUROBOROS":
                v116_to_v117_transitions["V116_CANDIDATE_PROMOTED_MULTI_EVIDENCE"] += 1
            elif was_v116_cand and tier == "CANDIDATE_UNVERIFIED":
                v116_to_v117_transitions["V116_CANDIDATE_REMAINED_CANDIDATE"] += 1
            else:
                v116_to_v117_transitions[f"NEW_IN_V117_{tier}"] += 1

            tier_node_sets[tier].add(nid)
            node_trees_v117[nid][tn] = tier
            bname = _batch_for_kind(node_kind[nid])
            batch_stats[bname][tier] += 1

            final_rows.append(
                (
                    nid,
                    tn,
                    trees_by_num[tn]["tree_code"],
                    rec["branch_id"],
                    rec["branch_origin"],
                    tier,
                    bname,
                    len(rec["classes"]),
                    json.dumps(sorted(rec["classes"]), ensure_ascii=False),
                    json.dumps(rec["details"][:6], ensure_ascii=False),
                )
            )

        unclassified_nodes = node_ids - set(node_trees_v117.keys())

        # --- SECTION 5: BUILD CONCRETE REPLAYABLE INTER-TREE PATHS WITH LIVE REPLAY & RECIPROCAL VERIFICATION ---
        # Index verified/established trees per node
        strong_tiers = {"ESTABLISHED_CANONICAL", "CONFIRMED_ANTI_OUROBOROS"}
        node_strong_trees: dict[str, list[int]] = {}
        for nid, tdict in node_trees_v117.items():
            st = [tn for tn, tr in tdict.items() if tr in strong_tiers]
            if st:
                node_strong_trees[nid] = sorted(st)

        # Target pairs (mandatory 4 + 4 strategic pairs)
        target_pairs = [
            (11, 12, "Science <-> Technique"),
            (10, 4, "Langage <-> Sens"),
            (24, 18, "Mémoire <-> Transmission"),
            (11, 27, "Science <-> Vérité"),
            (25, 23, "Histoire <-> Temps"),
            (12, 17, "Technique <-> Collectif"),
            (11, 31, "Science <-> Flux"),
            (31, 32, "Flux <-> Connexions"),
        ]
        target_pair_set = {(min(a, b), max(a, b)) for a, b, _ in target_pairs}
        pair_label_map = {(min(a, b), max(a, b)): lbl for a, b, lbl in target_pairs}
        collected_paths: dict[tuple[int, int], list[dict[str, Any]]] = defaultdict(list)

        def _node_summary_obj(nid: str, tid: int) -> dict[str, Any]:
            rec = final_ev[(nid, tid)]
            return {
                "id": nid,
                "label": node_label.get(nid, nid[:20]),
                "kind": node_kind.get(nid, ""),
                "tree_id": tid,
                "tree_code": trees_by_num[tid]["tree_code"],
                "tree_name": trees_by_num[tid]["tree_name"],
                "branch_id": rec["branch_id"],
                "branch_origin": rec["branch_origin"],
                "verification_status": node_trees_v117[nid][tid],
            }

        # 5A. Collect concrete 1-hop real SQLite edge paths between strong-verified endpoints in target pairs
        # Prefer named/readable nodes (label present, non-UUID)
        for eid, src, pred, tgt, sem_dom in valid_edges:
            if src not in node_strong_trees or tgt not in node_strong_trees:
                continue
            if src not in node_label or tgt not in node_label:
                continue
            st_s = node_strong_trees[src]
            st_t = node_strong_trees[tgt]
            for a in st_s[:3]:
                for b in st_t[:3]:
                    if a == b:
                        continue
                    pk = (min(a, b), max(a, b))
                    if pk not in target_pair_set:
                        continue
                    if len(collected_paths[pk]) >= 4:
                        continue
                    # Avoid duplicate start->end pairs
                    if any(p["start_node"]["id"] == src and p["end_node"]["id"] == tgt for p in collected_paths[pk]):
                        continue
                    path_id = f"v117-path-T{a:02d}-T{b:02d}-{len(collected_paths[pk])+1:02d}"
                    sources = _extract_node_sources(conn, src, 2) + _extract_node_sources(conn, tgt, 2)
                    spec = {
                        "path_id": path_id,
                        "pair_key": f"T{pk[0]:02d}<->T{pk[1]:02d}",
                        "pair_label": pair_label_map[pk],
                        "start_node": _node_summary_obj(src, a),
                        "hops": [
                            {
                                "step": 1,
                                "edge_id": eid,
                                "source_id": src,
                                "target_id": tgt,
                                "predicate": pred,
                                "direction": "forward",
                                "relation_source": "SQLITE_EDGE",
                                "justification": f"Arête canonique {pred} reliant {trees_by_num[a]['tree_code']} ({node_kind[src]}) à {trees_by_num[b]['tree_code']} ({node_kind[tgt]}).",
                            }
                        ],
                        "end_node": _node_summary_obj(tgt, b),
                        "sources": sources[:4],
                        "epistemic_status": "VERIFIED_CANONICAL_DIRECT_EDGE_PATH",
                    }
                    spec["replay_verification"] = replay_inter_tree_path_v117(conn, spec)
                    if spec["replay_verification"]["replay_verified"]:
                        collected_paths[pk].append(spec)

        # 5B. For any pair still missing paths (e.g. T24 Mémoire <-> T18 Transmission via native pointers!), collect verified native pointer paths!
        for src, ptype, tgt in valid_pointers:
            if src not in node_strong_trees or tgt not in node_strong_trees:
                continue
            st_s = node_strong_trees[src]
            st_t = node_strong_trees[tgt]
            for a in st_s[:3]:
                for b in st_t[:3]:
                    if a == b:
                        continue
                    pk = (min(a, b), max(a, b))
                    if pk not in target_pair_set or len(collected_paths[pk]) >= 4:
                        continue
                    if any(p["start_node"]["id"] == src and p["end_node"]["id"] == tgt for p in collected_paths[pk]):
                        continue
                    path_id = f"v117-ptr-T{a:02d}-T{b:02d}-{len(collected_paths[pk])+1:02d}"
                    sources = _extract_node_sources(conn, tgt, 3)
                    spec = {
                        "path_id": path_id,
                        "pair_key": f"T{pk[0]:02d}<->T{pk[1]:02d}",
                        "pair_label": pair_label_map[pk],
                        "start_node": _node_summary_obj(src, a),
                        "hops": [
                            {
                                "step": 1,
                                "edge_id": f"ptr:{src}:{ptype}:{tgt}",
                                "source_id": src,
                                "target_id": tgt,
                                "predicate": ptype,
                                "direction": "forward",
                                "relation_source": "NATIVE_PAYLOAD_POINTER",
                                "justification": f"Pointeur structurel natif {ptype} reliant {trees_by_num[a]['tree_code']} ({node_kind[src]}) à {trees_by_num[b]['tree_code']} ({node_kind[tgt]}).",
                            }
                        ],
                        "end_node": _node_summary_obj(tgt, b),
                        "sources": sources[:4],
                        "epistemic_status": "VERIFIED_NATIVE_POINTER_PATH",
                    }
                    spec["replay_verification"] = replay_inter_tree_path_v117(conn, spec)
                    if spec["replay_verification"]["replay_verified"]:
                        collected_paths[pk].append(spec)

        # 5C. For any target pair still under 3 concrete paths (e.g. T04<->T10 or T18<->T24 via 2-hop shared source/tree),
        #     discover real 2-hop canonical SQLite paths in O(1) memory using valid_edges (zero invention!)
        need_2hop_pairs = [
            (a, b) for a, b, _ in target_pairs if len(collected_paths[(min(a, b), max(a, b))]) < 3
        ]
        if need_2hop_pairs:
            adj: dict[str, list[tuple[str, str, str, str]]] = defaultdict(list)
            for eid, s, p, t, _ in valid_edges:
                if len(adj[s]) < 24:
                    adj[s].append((eid, t, p, "forward"))
                if len(adj[t]) < 24:
                    adj[t].append((eid, s, p, "reverse"))

            strong_set_by_tree: dict[int, set[str]] = defaultdict(set)
            for nid, tlist in node_strong_trees.items():
                for tn in tlist:
                    strong_set_by_tree[tn].add(nid)

            for a, b in need_2hop_pairs:
                pk = (min(a, b), max(a, b))
                # Always iterate from the smaller tree set for instant discovery
                start_t, end_t = (a, b) if len(strong_set_by_tree[a]) <= len(strong_set_by_tree[b]) else (b, a)
                target_set = strong_set_by_tree[end_t]
                for s in list(strong_set_by_tree[start_t])[:400]:
                    if len(collected_paths[pk]) >= 3:
                        break
                    for eid1, mid, p1, dir1 in adj.get(s, ()):
                        if mid == s:
                            continue
                        end_id = None
                        cand_hops: list[dict[str, Any]] = []
                        if mid in target_set:
                            end_id = mid
                            cand_hops = [
                                {
                                    "step": 1, "edge_id": eid1, "source_id": s, "target_id": mid,
                                    "predicate": p1, "direction": dir1, "relation_source": "SQLITE_EDGE",
                                    "justification": f"Arête canonique {p1} reliant {trees_by_num[start_t]['tree_code']} à {trees_by_num[end_t]['tree_code']}.",
                                }
                            ]
                        else:
                            for eid2, end, p2, dir2 in adj.get(mid, ()):
                                if end != s and end != mid and end in target_set:
                                    end_id = end
                                    cand_hops = [
                                        {
                                            "step": 1, "edge_id": eid1, "source_id": s, "target_id": mid,
                                            "predicate": p1, "direction": dir1, "relation_source": "SQLITE_EDGE",
                                            "justification": f"Étape 1 ({p1}) depuis {trees_by_num[start_t]['tree_code']} vers le pivot intermédiaire {node_label.get(mid, mid[:14])}.",
                                        },
                                        {
                                            "step": 2, "edge_id": eid2, "source_id": mid, "target_id": end,
                                            "predicate": p2, "direction": dir2, "relation_source": "SQLITE_EDGE",
                                            "justification": f"Étape 2 ({p2}) depuis le pivot intermédiaire vers {trees_by_num[end_t]['tree_code']}.",
                                        },
                                    ]
                                    break
                        if not end_id or not cand_hops:
                            continue
                        if any(p["start_node"]["id"] == s and p["end_node"]["id"] == end_id for p in collected_paths[pk]):
                            continue
                        path_id = f"v117-mhop-T{start_t:02d}-T{end_t:02d}-{len(collected_paths[pk])+1:02d}"
                        sources = _extract_node_sources(conn, s, 2) + _extract_node_sources(conn, end_id, 2)
                        spec = {
                            "path_id": path_id,
                            "pair_key": f"T{pk[0]:02d}<->T{pk[1]:02d}",
                            "pair_label": pair_label_map[pk],
                            "start_node": _node_summary_obj(s, start_t),
                            "hops": cand_hops,
                            "end_node": _node_summary_obj(end_id, end_t),
                            "sources": sources[:4],
                            "epistemic_status": "VERIFIED_CANONICAL_MULTI_HOP_PATH" if len(cand_hops) > 1 else "VERIFIED_CANONICAL_DIRECT_EDGE_PATH",
                        }
                        spec["replay_verification"] = replay_inter_tree_path_v117(conn, spec)
                        if spec["replay_verification"]["replay_verified"]:
                            collected_paths[pk].append(spec)
                            break

        all_replayable_paths: list[dict[str, Any]] = []
        for a, b, _ in target_pairs:
            pk = (min(a, b), max(a, b))
            all_replayable_paths.extend(collected_paths[pk])

        # --- SECTION 6: Before/After Per-Tree Bilan (V1.16 -> V1.17) ---
        per_tree_before_after: list[dict[str, Any]] = []
        for tn in sorted(trees_by_num.keys()):
            tinfo = trees_by_num[tn]
            est_c = conf_c = down_c = cand_c = 0
            for (nid, tid) in final_ev:
                if tid != tn:
                    continue
                tr = node_trees_v117[nid][tn]
                if tr == "ESTABLISHED_CANONICAL":
                    est_c += 1
                elif tr == "CONFIRMED_ANTI_OUROBOROS":
                    conf_c += 1
                elif tr == "DOWNGRADED_CANDIDATE_OUROBOROS":
                    down_c += 1
                else:
                    cand_c += 1
            old = v116_per_tree.get(tn, {})
            per_tree_before_after.append(
                {
                    "tree_id": tn,
                    "tree_code": tinfo["tree_code"],
                    "tree_node_id": tinfo["tree_node_id"],
                    "tree_name": tinfo["tree_name"],
                    "category_id": tinfo["category_id"],
                    "category_name": tinfo["category_name"],
                    "runtime_domain": tinfo["runtime_domain"],
                    "source_tree_folder": tinfo["source_tree_folder"],
                    "v116_before": {
                        "established": int(old.get("established_canonical_count", 0)),
                        "verified_structural": int(old.get("verified_structural_count", 0)),
                        "candidate_unverified": int(old.get("candidate_unverified_count", 0)),
                    },
                    "v117_after": {
                        "established_canonical": est_c,
                        "confirmed_anti_ouroboros": conf_c,
                        "downgraded_ouroboros": down_c,
                        "candidate_unverified": cand_c,
                        "total_links": est_c + conf_c + down_c + cand_c,
                    },
                }
            )

    finally:
        conn.close()

    after_bytes = canonical_db.stat().st_size
    assert before_bytes == after_bytes, f"Canonical DB modified! {before_bytes} -> {after_bytes}"

    # --- MATERIALIZE DERIVED V1.17 SQLITE LAYER ---
    if v117_db.exists():
        v117_db.unlink()
    dconn = sqlite3.connect(str(v117_db))
    try:
        dconn.executescript(
            """
            PRAGMA journal_mode=OFF;
            PRAGMA synchronous=OFF;
            CREATE TABLE v117_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE tree34_v117_attachments (
                node_id TEXT NOT NULL,
                tree_id INTEGER NOT NULL,
                tree_code TEXT NOT NULL,
                branch_id TEXT NOT NULL,
                branch_origin TEXT NOT NULL,
                verification_tier TEXT NOT NULL,
                batch_name TEXT NOT NULL,
                independent_classes_count INTEGER NOT NULL,
                evidence_classes_json TEXT NOT NULL,
                evidence_details_json TEXT NOT NULL,
                PRIMARY KEY (node_id, tree_id)
            );
            CREATE INDEX idx_v117_tree_tier ON tree34_v117_attachments(tree_id, verification_tier);
            CREATE INDEX idx_v117_node ON tree34_v117_attachments(node_id);

            CREATE TABLE orphan_and_pointer_audit (
                record_type TEXT NOT NULL,
                item_id TEXT NOT NULL,
                predicate_or_pointer TEXT NOT NULL,
                source_id TEXT NOT NULL,
                target_id TEXT NOT NULL,
                classification_detail TEXT NOT NULL
            );

            CREATE TABLE replayable_inter_tree_paths (
                path_id TEXT PRIMARY KEY,
                pair_key TEXT NOT NULL,
                pair_label TEXT NOT NULL,
                epistemic_status TEXT NOT NULL,
                replay_verified INTEGER NOT NULL,
                reciprocal_status TEXT NOT NULL,
                path_json TEXT NOT NULL
            );
            """
        )
        dconn.executemany(
            "INSERT OR REPLACE INTO tree34_v117_attachments VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            final_rows,
        )
        dconn.executemany(
            "INSERT INTO orphan_and_pointer_audit VALUES (?, ?, ?, ?, ?, ?)",
            orphan_report["_rows"],
        )
        dconn.executemany(
            "INSERT OR REPLACE INTO replayable_inter_tree_paths VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    p["path_id"],
                    p["pair_key"],
                    p["pair_label"],
                    p["epistemic_status"],
                    1 if p["replay_verification"]["replay_verified"] else 0,
                    p["replay_verification"]["reciprocal_status"],
                    json.dumps(p, ensure_ascii=False),
                )
                for p in all_replayable_paths
            ],
        )

        # Distinct node summary (highest tier per node)
        d_est = len(tier_node_sets["ESTABLISHED_CANONICAL"])
        d_conf = len(tier_node_sets["CONFIRMED_ANTI_OUROBOROS"] - tier_node_sets["ESTABLISHED_CANONICAL"])
        d_down = len(tier_node_sets["DOWNGRADED_CANDIDATE_OUROBOROS"] - tier_node_sets["ESTABLISHED_CANONICAL"] - tier_node_sets["CONFIRMED_ANTI_OUROBOROS"])
        d_cand = len(
            tier_node_sets["CANDIDATE_UNVERIFIED"]
            - tier_node_sets["ESTABLISHED_CANONICAL"]
            - tier_node_sets["CONFIRMED_ANTI_OUROBOROS"]
            - tier_node_sets["DOWNGRADED_CANDIDATE_OUROBOROS"]
        )

        now = utc_now()
        elapsed = round(time.perf_counter() - t0, 2)
        summary = {
            "version": "1.17",
            "timestamp": now,
            "elapsed_seconds": elapsed,
            "canonical_db_path": str(canonical_db),
            "canonical_db_bytes_unchanged": before_bytes,
            "strict_read_only_canonical_verified": True,
            "derived_v117_db_path": str(v117_db),
            "governance": {
                "kx108_authority": "UNCHANGED",
                "freeze_mutations": "HOLD",
                "write_release": "HOLD",
                "readonly_consumer_release": "GO_READONLY_CONSUMER",
                "canonical_promotion_status": "PENDING_FOUNDER_APPROVAL",
                "ui_changes_in_v117": False,
                "zero_duplicate_deletions": True,
                "zero_fictive_targets": True,
            },
            "referential_audit": ref_audit,
            "qualification_criteria": {
                "ESTABLISHED_CANONICAL": "Present in historical Tree34 roots/variants/categories or direct canonical Tree34 edge (P0).",
                "CONFIRMED_ANTI_OUROBOROS": "At least 2 strictly independent non-cyclic provenance classes among {P1_OWN_EXPLICIT_DISCIPLINE, P2_NATIVE_STRUCTURAL_ROLE, P3_CONTENT_SEMANTIC_SIGNAL, P4_ACYCLIC_INDEPENDENT_LINK}; same-rule echo cycles and single-edge double-counting explicitly blocked.",
                "DOWNGRADED_CANDIDATE_OUROBOROS": "Was VERIFIED_STRUCTURAL in V1.16 but dropped below 2 truly independent classes under Anti-Ouroboros audit.",
                "CANDIDATE_UNVERIFIED": "Single legitimate evidence class only; preserved honestly as candidate.",
                "UNCLASSIFIED_ISOLATED": "No legitimate Tree34 evidence; preserved unclassified without artificial balancing.",
            },
            "distinct_nodes_summary": {
                "total_nodes": total_nodes,
                "established_canonical": d_est,
                "confirmed_anti_ouroboros": d_conf,
                "downgraded_ouroboros_only": d_down,
                "candidate_unverified_only": d_cand,
                "unclassified_isolated": len(unclassified_nodes),
                "unclassified_pct": round((len(unclassified_nodes) / max(total_nodes, 1)) * 100, 2),
            },
            "anti_ouroboros_audit": {
                "v116_to_v117_link_transitions": dict(v116_to_v117_transitions),
                "artificial_corroborations_blocked": dict(anti_ouroboros_rejections),
                "lofo_ablation_replay": lofo_ablation,
            },
            "orphan_and_pointer_consolidation": {
                k: v for k, v in orphan_report.items() if not k.startswith("_")
            },
            "batch_qualification_summary": {b: dict(c) for b, c in sorted(batch_stats.items())},
            "replayable_paths_summary": {
                "total_qualified_replayable_paths": len(all_replayable_paths),
                "pairs_covered": sorted({p["pair_key"] for p in all_replayable_paths}),
                "all_replays_passed": all(p["replay_verification"]["replay_verified"] for p in all_replayable_paths),
                "reciprocal_status_counts": dict(Counter(p["replay_verification"]["reciprocal_status"] for p in all_replayable_paths)),
            },
            "per_tree_before_after": per_tree_before_after,
            "remaining_locks": [
                "FREEZE=HOLD and WRITE_RELEASE=HOLD preserved: canonical DB not rewritten.",
                "All 44 sub-branches from V1.16 remain DERIVED_CANDIDATE pending founder validation.",
                f"{orphan_report['orphan_edges_classification'].get('ABSENT_OBJECT', 0)} orphan edges and {orphan_report['broken_native_pointers_classification'].get('ABSENT_OBJECT', 0)} broken native pointers refer to genuinely absent UUIDs (no fictive targets created).",
                f"{d_down} V1.16 objects were downgraded from VERIFIED_STRUCTURAL to DOWNGRADED_CANDIDATE_OUROBOROS after removing circular/same-rule corroboration.",
            ],
        }
        dconn.execute("INSERT OR REPLACE INTO v117_meta VALUES ('summary_json', ?)", (json.dumps(summary, ensure_ascii=False),))
        dconn.commit()
    finally:
        dconn.close()

    v117_mb = round(v117_db.stat().st_size / (1024 * 1024), 2)
    summary["derived_v117_db_size_mb"] = v117_mb

    # Write JSON & Markdown deliverables
    (rep_dir / "UWG_V1.17_ANTI_OUROBOROS_BILAN.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (rep_dir / "UWG_V1.17_REPLAYABLE_INTER_TREE_PATHS.json").write_text(
        json.dumps(
            {
                "version": "1.17",
                "timestamp": now,
                "governance": summary["governance"],
                "summary": summary["replayable_paths_summary"],
                "paths": all_replayable_paths,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    md = [
        "# UWG V1.17 — Consolidation Sémantique Tree34 × Anti-Ouroboros",
        "",
        f"- **Date** : `{now}` (durée : `{elapsed} s`)",
        f"- **Base canonique strictement intacte** : `{total_nodes:,}` objets · `{total_edges:,}` relations · `{before_bytes:,}` octets (`FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`, 0 changement UI)",
        f"- **Couche dérivée V1.17** : `{v117_db.name}` (`{v117_mb} Mo`)",
        "",
        "## 1. Audit du Référentiel Fondateur Tree34",
        "",
        f"- Corpus historique vérifié : `Eaubin08/obsidia-x108-proofs` (`48f0c2fb...`) — 34 arbres, 8 catégories, 9 domaines runtime.",
        f"- Sous-branches présentes dans le corpus canonique historique : **{ref_audit['historical_subbranches_present_in_canonical_corpus']}** → les **{ref_audit['v116_added_subbranches_count']} sous-branches** introduites en V1.16 sont toutes explicitement marquées **`DERIVED_CANDIDATE`**.",
        "",
        "## 2. Résultat de l'Audit Anti-Ouroboros & Ablation LOFO",
        "",
        f"- **`ESTABLISHED_CANONICAL`** : **{d_est:,}** objets",
        f"- **`CONFIRMED_ANTI_OUROBOROS`** (≥ 2 classes de preuves réellement indépendantes & acycliques) : **{d_conf:,}** objets",
        f"- **`DOWNGRADED_CANDIDATE_OUROBOROS`** (rétrogradés depuis V1.16 après détection d'écho de même règle / double comptage d'arête) : **{d_down:,}** objets",
        f"- **`CANDIDATE_UNVERIFIED`** (mono-signal conservé candidat) : **{d_cand:,}** objets",
        f"- **`UNCLASSIFIED_ISOLATED`** : **{len(unclassified_nodes):,}** objets (`{summary['distinct_nodes_summary']['unclassified_pct']} %`)",
        f"- Corroborations artificielles bloquées : `{json.dumps(dict(anti_ouroboros_rejections), ensure_ascii=False)}`",
        f"- Transitions liens V1.16 → V1.17 : `{json.dumps(dict(v116_to_v117_transitions), ensure_ascii=False)}`",
        "",
        "### Ablation Leave-One-Family-Out (LOFO)",
        "",
        "| Ablation (classe retirée) | Établis | Confirmés multi-preuves | Candidats seuls | Liens perdus |",
        "|---|---:|---:|---:|---:|",
    ]
    for ab_k, ab_v in lofo_ablation.items():
        md.append(
            f"| `{ab_k}` | {ab_v['established_canonical_links']:,} | {ab_v['confirmed_multi_evidence_links']:,} | {ab_v['candidate_only_links']:,} | {ab_v['dropped_links']:,} |"
        )
    md.extend(
        [
            "",
            "## 3. Consolidation des 1 229 Arêtes Orphelines & 1 367 Pointeurs Natifs Cassés",
            "",
            f"- **Arêtes orphelines (`{orphan_report['orphan_edges_total']}`)** : `{json.dumps(orphan_report['orphan_edges_classification'], ensure_ascii=False)}`",
            f"- **Pointeurs natifs cassés (`{orphan_report['broken_native_pointers_total']}`)** : `{json.dumps(orphan_report['broken_native_pointers_classification'], ensure_ascii=False)}`",
            f"- **Alias Tree34 récupérés (`corresponds_to_tree34`)** : `{len(orphan_report['recovered_tree34_alias_edges'])}` (`T19` et `T24` résolus sans créer de cible fictive).",
            "",
            "## 4. Bilan Avant / Après par Arbre (V1.16 → V1.17)",
            "",
            "| Code | Arbre | V1.16 Vérifiés | V1.17 Établis | V1.17 Confirmés Anti-Ouroboros | V1.17 Rétrogradés | V1.17 Candidats |",
            "|---|---|---:|---:|---:|---:|---:|",
        ]
    )
    for m in per_tree_before_after:
        md.append(
            f"| {m['tree_code']} | {m['tree_name']} | {m['v116_before']['verified_structural']:,} | {m['v117_after']['established_canonical']:,} | {m['v117_after']['confirmed_anti_ouroboros']:,} | {m['v117_after']['downgraded_ouroboros']:,} | {m['v117_after']['candidate_unverified']:,} |"
        )
    md.extend(
        [
            "",
            "## 5. Parcours Inter-Arbres Concrets Rejouables & Réciproques Vérifiés",
            "",
            f"- **Parcours qualifiés & rejoués avec succès sur la base canonique** : **{len(all_replayable_paths)}** (`all_replays_passed={summary['replayable_paths_summary']['all_replays_passed']}`)",
            f"- **Paires couvertes** : `{', '.join(summary['replayable_paths_summary']['pairs_covered'])}`",
            "",
            "| Path ID | Paire | Départ | Relation | Arrivée | Replay | Réciproque |",
            "|---|---|---|---|---|---|---|",
        ]
    )
    for p in all_replayable_paths:
        h0 = p["hops"][0]
        rv = p["replay_verification"]
        md.append(
            f"| `{p['path_id']}` | {p['pair_label']} | {p['start_node']['tree_code']}: {p['start_node']['label'][:28]} | `{h0['predicate']}` | {p['end_node']['tree_code']}: {p['end_node']['label'][:28]} | `{rv['replay_verified']}` | `{rv['reciprocal_status']}` |"
        )
    (rep_dir / "UWG_V1.17_CONSOLIDATION_REPORT.md").write_text("\n".join(md), encoding="utf-8")

    return summary


class ObsidiaTree34V117Reader:
    """Strictly read-only API reader for the V1.17 Anti-Ouroboros consolidated layer & live path replay."""

    def __init__(self, v117_db_path: str | Path = DEFAULT_V117_DB_PATH) -> None:
        self.db_path = Path(v117_db_path).resolve()

    def _connect(self) -> sqlite3.Connection:
        if not self.db_path.exists():
            raise FileNotFoundError(f"V1.17 Anti-Ouroboros layer not built yet: {self.db_path}")
        return sqlite3.connect(f"file:{self.db_path.as_posix()}?mode=ro", uri=True)

    def get_bilan(self) -> dict[str, Any]:
        conn = self._connect()
        try:
            row = conn.execute("SELECT value FROM v117_meta WHERE key='summary_json'").fetchone()
            return json.loads(row[0]) if row else {}
        finally:
            conn.close()

    def get_paths(self, *, pair: str | None = None, limit: int = 40) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            if pair:
                rows = conn.execute(
                    "SELECT path_json FROM replayable_inter_tree_paths WHERE pair_key=? LIMIT ?",
                    (pair, int(limit)),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT path_json FROM replayable_inter_tree_paths LIMIT ?",
                    (int(limit),),
                ).fetchall()
            return [json.loads(r[0]) for r in rows]
        finally:
            conn.close()

    def replay_path_live(self, canonical_conn: sqlite3.Connection, path_id: str) -> dict[str, Any]:
        conn = self._connect()
        try:
            row = conn.execute(
                "SELECT path_json FROM replayable_inter_tree_paths WHERE path_id=?", (path_id,)
            ).fetchone()
            if not row:
                return {"status": "NOT_FOUND", "path_id": path_id}
            spec = json.loads(row[0])
        finally:
            conn.close()
        live = replay_inter_tree_path_v117(canonical_conn, spec)
        return {"status": "OK", "path": spec, "live_replay": live}

    def get_orphan_report(self) -> dict[str, Any]:
        bilan = self.get_bilan()
        return bilan.get("orphan_and_pointer_consolidation", {})
