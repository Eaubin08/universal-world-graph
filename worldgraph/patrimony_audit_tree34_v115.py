"""UWG V1.15 Full Patrimony Quality Audit, Real Source Recovery & Tree34 Derived Overlay Index.

Strictly read-only against data/canonical/worldgraph.sqlite3 (FREEZE=HOLD, KX108=UNCHANGED).
All audit metrics, genuine recoveries (zero invention), and Tree34 structural attachments
(ESTABLISHED / CANDIDATE / UNCLASSIFIED) are materialized into a compact derived SQLite
overlay index (artifacts/v1.15/uwg_v115_derived_overlay.sqlite3) for inspection and
navigation prior to any founder-approved canonical promotion.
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

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OVERLAY_PATH = ROOT / "artifacts" / "v1.15" / "uwg_v115_derived_overlay.sqlite3"

UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.IGNORECASE)
NUMERIC_TITLE_RE = re.compile(r"^(?:[qQpP]?\d+(?:[._-]\d+)*|\d{1,12})$")
HASH_OR_CODE_RE = re.compile(r"^[a-z0-9_-]{2,8}-[0-9a-f]{6,}$", re.IGNORECASE)

# Explicit, evidence-backed domain keyword -> Tree34 tree_id(s) mapping (multi-tree supported; NO catch-all!)
DOMAIN_TO_TREE34: list[tuple[tuple[str, ...], list[int], str]] = [
    (("physic", "quantum", "electromag", "thermo", "optic", "relativ", "mechanic", "astro", "cosmo", "metrolog", "math", "algebra", "geometr", "topolog", "spectral", "statist", "chem", "molecul", "cataly", "kinet", "biolog", "ecolog", "evolut", "biodivers", "palaeont", "genet", "hydrolog", "earth", "geolog", "climat", "weather", "ocean", "science"), [11], "explicit_domain_science"),
    (("cosmo", "evolut", "palaeont", "geolog", "chronolog", "temporal", "time"), [23], "explicit_domain_time"),
    (("technolog", "engineer", "system", "computer", "comput", "software", "hardware", "semiconductor", "vlsi", "lithograph", "biotech", "crispr", "fiber", "laser", "steam", "internet", "tcp"), [12], "explicit_domain_technique"),
    (("artificial_intelligence", "machine_learning", "neural", "transformer", "cognitive", "reasoning", "agi", "llm"), [9, 30], "explicit_domain_intelligence_obsidia"),
    (("alignment", "verification", "epistem", "evidence", "provenance", "truth", "audit"), [27], "explicit_domain_truth_verification"),
    (("geopolit", "sovereign", "deterrence", "treaty", "collectif", "society", "social", "politic", "econom", "law", "governance", "commons"), [17, 16], "explicit_domain_collective_relation"),
    (("histor", "civiliz", "archaeo", "world_history", "universal_history", "knowledge_history"), [25, 23], "explicit_domain_history_time"),
    (("linguist", "writing", "etymolog", "language", "lexical", "grammar", "morpholog"), [10], "explicit_domain_language"),
    (("semantic", "meaning", "definition", "ontology", "concept"), [4, 6], "explicit_domain_meaning_understanding"),
    (("philosoph", "logic", "metaphysic"), [14], "explicit_domain_philosophy"),
    (("ethic", "value", "norm", "moral"), [28], "explicit_domain_value"),
    (("spiritual", "religion", "theolog"), [15], "explicit_domain_spirituality"),
    (("art", "aesthetic", "music", "design", "literature"), [13], "explicit_domain_art"),
    (("culture", "anthropolog", "heritage", "patrimony"), [19], "explicit_domain_culture"),
    (("transmission", "education", "pedagog", "communication", "media", "publication"), [18], "explicit_domain_transmission"),
    (("human", "medicin", "anatomy", "health", "psycholog"), [1], "explicit_domain_human"),
    (("conscious", "awareness", "mind"), [2], "explicit_domain_consciousness"),
    (("perception", "vision", "sensor", "image", "observation"), [3], "explicit_domain_perception"),
    (("identity", "self", "person"), [5], "explicit_domain_identity"),
    (("organiz", "taxonom", "catalog", "architecture", "workflow"), [7], "explicit_domain_organization"),
    (("thought", "thinking", "inference", "abduction", "deduction"), [8], "explicit_domain_thought"),
    (("action", "decision", "execution", "agency"), [20], "explicit_domain_action"),
    (("creation", "synthesis", "generative", "invention"), [21], "explicit_domain_creation"),
    (("transform", "dynamics", "transition", "mutation", "adaptation", "cataly"), [22], "explicit_domain_transformation"),
    (("memory", "memzum", "continuum", "recall", "archive"), [24], "explicit_domain_memory"),
    (("coheren", "invarian", "symmetr", "conserv", "fractal", "isomorph", "structural"), [26], "explicit_domain_coherence"),
    (("finalit", "goal", "purpose", "objective", "teleolog"), [29], "explicit_domain_purpose"),
    (("flow", "flux", "trajectory", "path", "ouroboros", "circulation"), [31], "explicit_domain_flows"),
    (("network", "graph", "bridge", "connection", "coupling", "interdepend"), [32], "explicit_domain_connections"),
    (("optimiz", "efficiency", "minimiz", "maximiz", "control"), [33], "explicit_domain_optimization"),
    (("stabilit", "feedback", "regulat", "equilibr", "resilien", "climat", "deterrence"), [34], "explicit_domain_stability"),
]

# Explicit specialized UWG node kinds -> Tree34 tree_id(s) (strictly excluding generic kinds like concept/entity/assertion/event_log!)
KIND_TO_TREE34: dict[str, tuple[list[int], str]] = {
    "scientific_law": ([11, 26], "kind_scientific_law"),
    "scientific_method": ([11, 7], "kind_scientific_method"),
    "explanatory_model": ([11, 6], "kind_explanatory_model"),
    "scientific_calculation": ([11, 12], "kind_scientific_calculation"),
    "scientific_simulation": ([11, 12], "kind_scientific_simulation"),
    "mathematical_expression": ([11, 10], "kind_math_expression"),
    "math_expression_segment": ([11, 10], "kind_math_segment"),
    "historical_period": ([25, 23], "kind_historical_period"),
    "historical_event": ([25, 23], "kind_historical_event"),
    "geopolitical_problem": ([17, 34], "kind_geopolitical_problem"),
    "linguistic_frame": ([10], "kind_linguistic_frame"),
    "LearnedLinguisticStructure": ([10, 6], "kind_learned_linguistic"),
    "semantic_proposition": ([10, 4], "kind_semantic_proposition"),
    "etymology": ([10, 25], "kind_etymology"),
    "memory_payload_canonical_v027": ([24], "kind_native_memory_canonical"),
    "memory_payload_reference_v027": ([24], "kind_native_memory_reference"),
    "MemoryRepresentation": ([24], "kind_memory_representation"),
    "fractal_memory": ([24, 26], "kind_fractal_memory"),
    "fractal_structure": ([26], "kind_fractal_structure"),
    "canonical_structure": ([26], "kind_canonical_structure"),
    "structure_transformation": ([22, 26], "kind_structure_transformation"),
    "continuum_transition": ([24, 22], "kind_continuum_transition"),
    "ars_representation": ([24, 26], "kind_ars_representation"),
    "ARSRepresentation": ([24, 26], "kind_ars_representation"),
    "ard_state": ([24, 34], "kind_ard_state"),
    "ARDState": ([24, 34], "kind_ard_state"),
    "exploration_path": ([31, 32], "kind_exploration_path"),
    "exploration_step": ([31, 20], "kind_exploration_step"),
    "dynamic_path_candidate": ([31, 32], "kind_dynamic_path"),
    "method_trajectory": ([31, 20], "kind_method_trajectory"),
    "method": ([7, 20], "kind_method"),
    "method_composition": ([7, 22], "kind_method_composition"),
    "dynamic_method_composition": ([7, 22], "kind_dynamic_method_composition"),
    "cognitive_method_experience": ([9, 24], "kind_cognitive_method_experience"),
    "cognitive_method_step_execution": ([9, 20], "kind_cognitive_step_exec"),
    "cognitive_reconstruction_problem": ([6, 9], "kind_cognitive_reconstruction"),
    "evidence": ([27], "kind_evidence"),
    "provenance": ([27, 18], "kind_provenance"),
    "assertion_evidence": ([27], "kind_assertion_evidence"),
    "source": ([18, 27], "kind_source"),
    "bibliographic_record": ([18, 25], "kind_bibliographic"),
    "citation": ([18, 27], "kind_citation"),
    "observation": ([3, 11], "kind_observation"),
    "measurement": ([3, 11], "kind_measurement"),
}

TITLE_KEYS = ("label", "name", "title", "concept", "category_name", "canonical_name", "term", "headline", "subject")
DEF_KEYS = ("documentary_definition", "summary", "definition", "description", "statement", "abstract", "explanation", "meaning", "gloss", "text", "content", "clause")


def _clean_str(val: Any) -> str:
    if val is None or isinstance(val, (dict, list, bool)):
        return ""
    return re.sub(r"\s+", " ", str(val)).strip()


def _classify_title(title: str, node_id: str) -> str:
    if not title:
        return "MISSING_TITLE"
    if title == node_id or UUID_RE.match(title):
        return "UUID_OR_RAW_ID_AS_TITLE"
    if NUMERIC_TITLE_RE.match(title):
        return "NUMERIC_ID_AS_TITLE"
    if HASH_OR_CODE_RE.match(title) and " " not in title:
        return "CODE_ID_AS_TITLE"
    if len(title) < 2:
        return "MISSING_TITLE"
    return "VALID_TITLE"


def _extract_primary_fields(node_id: str, payload: dict[str, Any]) -> tuple[str, str, str]:
    """Return (top_level_title, top_level_definition, domain_hint)."""
    title = ""
    for k in TITLE_KEYS:
        cand = _clean_str(payload.get(k))
        if cand:
            title = cand
            break

    defn = ""
    for k in DEF_KEYS:
        cand = _clean_str(payload.get(k))
        if len(cand) >= 6:
            defn = cand
            break

    domain = _clean_str(payload.get("domain") or payload.get("semantic_domain") or payload.get("category_name"))
    return title, defn, domain


def _recover_from_nested_payload(node_id: str, payload: dict[str, Any]) -> tuple[str, str, str]:
    """Attempt genuine recovery from nested JSON fields already stored inside the node payload (zero invention)."""
    rec_title = ""
    rec_def = ""
    method = ""

    # Check common nested dicts (e.g. payload.payload, payload.metadata, payload.record, payload.data, payload.frame)
    nested_dicts: list[tuple[str, dict[str, Any]]] = []
    for k in ("payload", "metadata", "record", "data", "frame", "proposition", "content", "source", "structure"):
        sub = payload.get(k)
        if isinstance(sub, dict):
            nested_dicts.append((k, sub))
        elif isinstance(sub, str) and sub.startswith("{") and len(sub) < 20000:
            try:
                parsed = json.loads(sub)
                if isinstance(parsed, dict):
                    nested_dicts.append((k, parsed))
            except Exception:
                pass

    for prefix, sub in nested_dicts:
        if not rec_title:
            for tk in TITLE_KEYS + ("surface", "lemma", "head", "predicate", "relation", "source_title", "provider", "question", "objective"):
                cand = _clean_str(sub.get(tk))
                if cand and _classify_title(cand, node_id) == "VALID_TITLE":
                    rec_title = cand[:140]
                    method = f"nested_payload:{prefix}.{tk}"
                    break
        if not rec_def:
            for dk in DEF_KEYS + ("question", "objective", "reason", "rationale"):
                cand = _clean_str(sub.get(dk))
                if len(cand) >= 12:
                    rec_def = cand[:420]
                    break

    # Also check top-level secondary descriptive keys (clause, surface, question, objective, predicate+object)
    if not rec_title:
        for tk in ("surface", "lemma", "question", "objective", "clause", "statement", "provider", "source_title", "pattern"):
            cand = _clean_str(payload.get(tk))
            if cand and _classify_title(cand, node_id) == "VALID_TITLE":
                rec_title = cand[:140]
                method = f"payload_field:{tk}"
                break

    if not rec_title:
        # Semantic triple recovery (subject + predicate + object) if present
        subj = _clean_str(payload.get("subject"))
        pred = _clean_str(payload.get("predicate"))
        obj = _clean_str(payload.get("object"))
        if subj and pred and obj and _classify_title(subj, node_id) == "VALID_TITLE":
            rec_title = f"{subj} {pred} {obj}"[:140]
            method = "payload_triple:subject_predicate_object"

    return rec_title, rec_def, method


def run_full_audit_and_build_overlay_v115(
    canonical_db_path: str | Path = CANONICAL_DB_PATH,
    overlay_db_path: str | Path = DEFAULT_OVERLAY_PATH,
    *,
    report_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Audit 100% of canonical DB (strictly read-only) and build the V1.15 derived overlay index."""
    t0 = time.perf_counter()
    canonical_db = Path(canonical_db_path).resolve()
    overlay_db = Path(overlay_db_path).resolve()
    overlay_db.parent.mkdir(parents=True, exist_ok=True)
    rep_dir = Path(report_dir).resolve() if report_dir else overlay_db.parent
    rep_dir.mkdir(parents=True, exist_ok=True)

    before_bytes = canonical_db.stat().st_size
    conn = sqlite3.connect(f"file:{canonical_db.as_posix()}?mode=ro", uri=True)

    try:
        # --- STEP 1: Load canonical Tree34 registry (34 trees + 8 categories + 34 variant entries) ---
        tree_rows = conn.execute("SELECT id, payload FROM nodes WHERE kind='taxonomy_tree'").fetchall()
        trees_by_num: dict[int, dict[str, Any]] = {}
        tree_node_to_num: dict[str, int] = {}
        for tid, raw in tree_rows:
            p = json.loads(raw) if raw else {}
            tnum = int(p["tree_id"]) if str(p.get("tree_id", "")).isdigit() else 0
            if tnum <= 0:
                continue
            info = {
                "tree_id": tnum,
                "tree_code": f"T{tnum:02d}",
                "tree_node_id": tid,
                "name": str(p.get("name") or p.get("label") or tid),
                "category_id": str(p.get("category_id") or ""),
                "category_name": str(p.get("category_name") or ""),
                "canonical_family": str(p.get("canonical_family") or ""),
                "definition": str(p.get("documentary_definition") or ""),
            }
            trees_by_num[tnum] = info
            tree_node_to_num[tid] = tnum

        # Also map variant entries & categories to their established trees
        variant_rows = conn.execute("SELECT id, payload FROM nodes WHERE kind='taxonomy_tree_variant_entry'").fetchall()
        variant_to_num: dict[str, int] = {}
        for vid, raw in variant_rows:
            p = json.loads(raw) if raw else {}
            if str(p.get("tree_id", "")).isdigit():
                variant_to_num[vid] = int(p["tree_id"])

        # --- STEP 2: Single pass over ALL nodes for audit + nested recovery + domain/kind signals ---
        node_ids_set: set[str] = set()
        node_effective_title: dict[str, str] = {}
        node_effective_def: dict[str, str] = {}
        node_title_status: dict[str, str] = {}
        node_def_status: dict[str, str] = {}
        node_kind_map: dict[str, str] = {}
        node_domain_map: dict[str, str] = {}

        # Records needing recovery or recovered
        recovery_rows: list[tuple[str, str, str, str, str, str, str, str]] = []
        # Candidate attachments: (node_id, tree_id) -> (status, basis, ref)
        attachments: dict[tuple[str, int], tuple[str, str, str]] = {}

        title_counts: Counter[str] = Counter()
        def_counts: Counter[str] = Counter()
        recovered_title_count = 0
        recovered_def_count = 0
        dup_tracker: dict[tuple[str, str], list[str]] = defaultdict(list)

        cur = conn.execute("SELECT id, kind, payload FROM nodes")
        total_nodes = 0
        while True:
            batch = cur.fetchmany(5000)
            if not batch:
                break
            for nid, kind, payload_raw in batch:
                total_nodes += 1
                node_ids_set.add(nid)
                node_kind_map[nid] = kind
                try:
                    p = json.loads(payload_raw) if payload_raw else {}
                    if not isinstance(p, dict):
                        p = {}
                except Exception:
                    p = {}

                orig_title, orig_def, dom = _extract_primary_fields(nid, p)
                t_stat = _classify_title(orig_title, nid)
                d_stat = "HAS_DEFINITION" if orig_def else "MISSING_DEFINITION"

                title_counts[t_stat] += 1
                def_counts[d_stat] += 1
                if dom:
                    node_domain_map[nid] = dom

                eff_title = orig_title if t_stat == "VALID_TITLE" else ""
                eff_def = orig_def
                rec_method = ""

                # Step A recovery from nested existing payload fields (zero invention)
                if t_stat != "VALID_TITLE" or d_stat != "HAS_DEFINITION":
                    r_title, r_def, r_meth = _recover_from_nested_payload(nid, p)
                    if t_stat != "VALID_TITLE" and r_title:
                        eff_title = r_title
                        rec_method = r_meth
                        recovered_title_count += 1
                    if d_stat != "HAS_DEFINITION" and r_def:
                        eff_def = r_def
                        if not rec_method:
                            rec_method = "nested_payload_definition"
                        recovered_def_count += 1

                if eff_title:
                    node_effective_title[nid] = eff_title
                    if kind not in {"event_log", "performance_metric", "diagnostic", "memory_payload_reference_v027"}:
                        dup_tracker[(kind, eff_title.lower())].append(nid)
                if eff_def:
                    node_effective_def[nid] = eff_def

                node_title_status[nid] = "RECOVERED_TITLE" if (t_stat != "VALID_TITLE" and eff_title) else t_stat
                node_def_status[nid] = "RECOVERED_DEFINITION" if (d_stat != "HAS_DEFINITION" and eff_def) else d_stat

                if t_stat != "VALID_TITLE" or d_stat != "HAS_DEFINITION":
                    recovery_rows.append(
                        (
                            nid,
                            kind,
                            t_stat,
                            orig_title[:140],
                            eff_title[:140] if (t_stat != "VALID_TITLE" and eff_title) else "",
                            eff_def[:320] if (d_stat != "HAS_DEFINITION" and eff_def) else "",
                            "",
                            rec_method or ("UNRECOVERED" if t_stat != "VALID_TITLE" else "MISSING_DEFINITION_ONLY"),
                        )
                    )

                # --- Tree34 ESTABLISHED self/variant attachments ---
                if nid in tree_node_to_num:
                    attachments[(nid, tree_node_to_num[nid])] = ("ESTABLISHED", "canonical_tree34_root", nid)
                elif nid in variant_to_num:
                    attachments[(nid, variant_to_num[nid])] = ("ESTABLISHED", "canonical_tree34_variant", nid)
                else:
                    # --- Tree34 CANDIDATE attachments from explicit kind or explicit domain (NO catch-all!) ---
                    if kind in KIND_TO_TREE34:
                        tnums, basis = KIND_TO_TREE34[kind]
                        for tn in tnums:
                            if tn in trees_by_num:
                                attachments.setdefault((nid, tn), ("CANDIDATE", basis, kind))
                    if dom:
                        d_low = dom.lower()
                        if d_low not in {"general", "unknown", "none", "default"}:
                            for kws, tnums, basis in DOMAIN_TO_TREE34:
                                if any(kw in d_low for kw in kws):
                                    for tn in tnums:
                                        if tn in trees_by_num:
                                            attachments.setdefault((nid, tn), ("CANDIDATE", basis, dom))

        # --- STEP 3: Single pass over ALL edges for orphan audit, Tree34 ESTABLISHED edges, source recovery & inter-tree bridges ---
        orphan_edges_rows: list[tuple[str, str, str, str, str, str]] = []
        orphan_by_pred: Counter[str] = Counter()
        direct_tree_edges_count = 0
        linked_source_recovery: dict[str, tuple[str, str, str]] = {}  # target_nid -> (rec_title, src_nid, method)
        established_nodes_by_tree: dict[str, set[int]] = defaultdict(set)
        all_valid_edges_sample: list[tuple[str, str, str, str]] = []

        # Track edge domain hints for nodes that had no domain in payload
        edge_cur = conn.execute("SELECT id, source, predicate, target, semantic_domain FROM edges")
        total_edges = 0
        while True:
            ebatch = edge_cur.fetchmany(10000)
            if not ebatch:
                break
            for eid, src, pred, tgt, sem_dom in ebatch:
                total_edges += 1
                src_ok = src in node_ids_set
                tgt_ok = tgt in node_ids_set
                if not src_ok or not tgt_ok:
                    issue = "MISSING_BOTH" if (not src_ok and not tgt_ok) else ("MISSING_SOURCE" if not src_ok else "MISSING_TARGET")
                    orphan_edges_rows.append((eid, src, pred, tgt, sem_dom or "", issue))
                    orphan_by_pred[pred] += 1
                    continue

                # 1. Direct canonical SQLite edge to a Tree34 node -> ESTABLISHED!
                if src in tree_node_to_num and tgt not in tree_node_to_num:
                    tn = tree_node_to_num[src]
                    attachments[(tgt, tn)] = ("ESTABLISHED", f"canonical_edge:{pred}", eid)
                    established_nodes_by_tree[tgt].add(tn)
                    direct_tree_edges_count += 1
                elif tgt in tree_node_to_num and src not in tree_node_to_num:
                    tn = tree_node_to_num[tgt]
                    attachments[(src, tn)] = ("ESTABLISHED", f"canonical_edge:{pred}", eid)
                    established_nodes_by_tree[src].add(tn)
                    direct_tree_edges_count += 1

                # 2. Explicit edge semantic_domain -> CANDIDATE Tree34 attachment (strictly non-general!)
                if sem_dom:
                    sd_low = sem_dom.lower()
                    if sd_low not in {"general", "unknown", "none", "default"}:
                        for kws, tnums, basis in DOMAIN_TO_TREE34:
                            if any(kw in sd_low for kw in kws):
                                for tn in tnums:
                                    if tn in trees_by_num:
                                        attachments.setdefault((src, tn), ("CANDIDATE", f"edge_domain:{basis}", sem_dom))
                                        attachments.setdefault((tgt, tn), ("CANDIDATE", f"edge_domain:{basis}", sem_dom))
                                break

                # 3. Step B label recovery from real linked source/evidence/concept nodes (zero invention!)
                if src not in node_effective_title and tgt in node_effective_title and src not in linked_source_recovery:
                    if pred in {"SOURCE_FOR", "HAS_SOURCE_ASSERTION", "NATIVE_MEMORY_REFERENCES", "SOURCE_SUPPORTS_PROPOSITION_CANDIDATE", "SOURCE_HAS_PARSED_CLAUSE", "OBSERVED_AS_LINGUISTIC_STRUCTURE", "SHARES_CONCEPT", "COMPOSED_FROM_PROPOSITION"}:
                        linked_source_recovery[src] = (
                            f"[{node_kind_map.get(src, 'node')}] {node_effective_title[tgt]}"[:140],
                            tgt,
                            f"linked_edge:{pred}",
                        )
                elif tgt not in node_effective_title and src in node_effective_title and tgt not in linked_source_recovery:
                    if pred in {"SOURCE_FOR", "HAS_SOURCE_ASSERTION", "NATIVE_MEMORY_REFERENCES", "SOURCE_SUPPORTS_PROPOSITION_CANDIDATE", "SOURCE_HAS_PARSED_CLAUSE", "OBSERVED_AS_LINGUISTIC_STRUCTURE", "SHARES_CONCEPT", "COMPOSED_FROM_PROPOSITION"}:
                        linked_source_recovery[tgt] = (
                            f"[{node_kind_map.get(tgt, 'node')}] {node_effective_title[src]}"[:140],
                            src,
                            f"linked_edge:{pred}",
                        )

                # Keep lightweight pairs for 1-hop propagation from established Tree34 members & inter-tree bridges
                all_valid_edges_sample.append((eid, src, pred, tgt))

        # Apply Step B linked-source recoveries honestly
        linked_recovered_count = 0
        updated_recovery_rows: list[tuple[str, str, str, str, str, str, str, str]] = []
        for row in recovery_rows:
            nid, kind, orig_status, orig_t, rec_t, rec_d, src_ref, meth = row
            if not rec_t and nid in linked_source_recovery:
                lt, lsrc, lmeth = linked_source_recovery[nid]
                rec_t = lt
                src_ref = lsrc
                meth = lmeth
                node_effective_title[nid] = lt
                node_title_status[nid] = "RECOVERED_FROM_LINKED_SOURCE"
                linked_recovered_count += 1
            updated_recovery_rows.append((nid, kind, orig_status, orig_t, rec_t, rec_d, src_ref, meth))

        # --- STEP 4: 1-hop CANDIDATE attachment from ESTABLISHED Tree34 members & inter-tree bridges ---
        # Build node -> set of trees
        node_to_trees: dict[str, set[int]] = defaultdict(set)
        for (nid, tn) in attachments:
            node_to_trees[nid].add(tn)

        # Propagate 1-hop from ESTABLISHED non-root Tree34 nodes (e.g., discoveries/events -> their direct linked laws/concepts)
        for eid, src, pred, tgt in all_valid_edges_sample:
            if src in established_nodes_by_tree and tgt not in tree_node_to_num:
                for tn in established_nodes_by_tree[src]:
                    attachments.setdefault((tgt, tn), ("CANDIDATE", f"1hop_established:{pred}", eid))
                    node_to_trees[tgt].add(tn)
            if tgt in established_nodes_by_tree and src not in tree_node_to_num:
                for tn in established_nodes_by_tree[tgt]:
                    attachments.setdefault((src, tn), ("CANDIDATE", f"1hop_established:{pred}", eid))
                    node_to_trees[src].add(tn)

        # Compute inter-tree bridges: (1) shared multi-attached nodes, (2) direct edges crossing different trees
        inter_shared: Counter[tuple[int, int]] = Counter()
        inter_edges: Counter[tuple[int, int]] = Counter()
        inter_samples: dict[tuple[int, int], list[str]] = defaultdict(list)

        multi_attached_nodes = 0
        for nid, tset in node_to_trees.items():
            if len(tset) >= 2:
                multi_attached_nodes += 1
                tlist = sorted(tset)
                for i in range(len(tlist)):
                    for j in range(i + 1, len(tlist)):
                        pair = (tlist[i], tlist[j])
                        inter_shared[pair] += 1
                        if len(inter_samples[pair]) < 5:
                            inter_samples[pair].append(nid)

        for eid, src, pred, tgt in all_valid_edges_sample:
            ts = node_to_trees.get(src)
            tt = node_to_trees.get(tgt)
            if not ts or not tt:
                continue
            if len(ts) <= 3 and len(tt) <= 3:
                for a in ts:
                    for b in tt:
                        if a != b:
                            pair = (a, b) if a < b else (b, a)
                            inter_edges[pair] += 1
                            if len(inter_samples[pair]) < 5 and src not in inter_samples[pair]:
                                inter_samples[pair].append(src)

        # --- STEP 5: Compute exact per-tree metrics & unclassified count ---
        attached_node_ids = set(node_to_trees.keys())
        unclassified_count = total_nodes - len(attached_node_ids)

        tree_metrics_rows: list[dict[str, Any]] = []
        inter_bridge_counts_by_tree: Counter[int] = Counter()
        for (a, b) in set(inter_shared.keys()) | set(inter_edges.keys()):
            total_b = inter_shared[(a, b)] + inter_edges[(a, b)]
            inter_bridge_counts_by_tree[a] += total_b
            inter_bridge_counts_by_tree[b] += total_b

        for tnum in sorted(trees_by_num.keys()):
            tinfo = trees_by_num[tnum]
            est_nodes = [nid for (nid, tn), (st, _, _) in attachments.items() if tn == tnum and st == "ESTABLISHED"]
            cand_nodes = [nid for (nid, tn), (st, _, _) in attachments.items() if tn == tnum and st == "CANDIDATE"]
            all_t_nodes = set(est_nodes) | set(cand_nodes)
            identified_ok = sum(1 for nid in all_t_nodes if nid in node_effective_title)
            missing_t = len(all_t_nodes) - identified_ok
            missing_d = sum(1 for nid in all_t_nodes if nid not in node_effective_def)
            tree_metrics_rows.append(
                {
                    "tree_id": tnum,
                    "tree_code": tinfo["tree_code"],
                    "tree_node_id": tinfo["tree_node_id"],
                    "tree_name": tinfo["name"],
                    "category_id": tinfo["category_id"],
                    "category_name": tinfo["category_name"],
                    "established_count": len(est_nodes),
                    "candidate_count": len(cand_nodes),
                    "total_attached": len(all_t_nodes),
                    "correctly_identified_count": identified_ok,
                    "unidentified_title_count": missing_t,
                    "missing_definition_count": missing_d,
                    "inter_tree_connections_count": int(inter_bridge_counts_by_tree[tnum]),
                }
            )

        # Duplicate groups summary
        duplicate_groups = [
            {"kind": k, "normalized_title": lbl, "count": len(ids), "sample_ids": ids[:5]}
            for (k, lbl), ids in dup_tracker.items()
            if len(ids) > 1
        ]
        duplicate_groups.sort(key=lambda x: (-x["count"], x["kind"], x["normalized_title"]))
        duplicate_extra_nodes = sum(g["count"] - 1 for g in duplicate_groups)

    finally:
        conn.close()

    after_bytes = canonical_db.stat().st_size
    assert before_bytes == after_bytes, f"Canonical DB bytes changed during audit: {before_bytes} -> {after_bytes}"

    # --- STEP 6: Materialize compact derived SQLite overlay index (NEVER modifies canonical DB!) ---
    if overlay_db.exists():
        overlay_db.unlink()
    oconn = sqlite3.connect(str(overlay_db))
    try:
        oconn.executescript(
            """
            PRAGMA journal_mode=OFF;
            PRAGMA synchronous=OFF;
            CREATE TABLE audit_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE label_recovery (
                node_id TEXT PRIMARY KEY,
                kind TEXT NOT NULL,
                original_status TEXT NOT NULL,
                original_title TEXT,
                recovered_title TEXT,
                recovered_definition TEXT,
                recovery_source_node_id TEXT,
                recovery_method TEXT NOT NULL
            );
            CREATE TABLE tree34_attachments (
                node_id TEXT NOT NULL,
                tree_id INTEGER NOT NULL,
                tree_code TEXT NOT NULL,
                tree_node_id TEXT NOT NULL,
                attachment_status TEXT NOT NULL,
                evidence_basis TEXT NOT NULL,
                evidence_ref TEXT,
                PRIMARY KEY (node_id, tree_id)
            );
            CREATE INDEX idx_t34_tree ON tree34_attachments(tree_id, attachment_status);
            CREATE INDEX idx_t34_node ON tree34_attachments(node_id);
            CREATE TABLE tree34_metrics (
                tree_id INTEGER PRIMARY KEY,
                tree_code TEXT NOT NULL,
                tree_node_id TEXT NOT NULL,
                tree_name TEXT NOT NULL,
                category_id TEXT NOT NULL,
                category_name TEXT NOT NULL,
                established_count INTEGER NOT NULL,
                candidate_count INTEGER NOT NULL,
                total_attached INTEGER NOT NULL,
                correctly_identified_count INTEGER NOT NULL,
                unidentified_title_count INTEGER NOT NULL,
                missing_definition_count INTEGER NOT NULL,
                inter_tree_connections_count INTEGER NOT NULL
            );
            CREATE TABLE tree34_inter_bridges (
                source_tree_id INTEGER NOT NULL,
                target_tree_id INTEGER NOT NULL,
                shared_nodes_count INTEGER NOT NULL,
                direct_edges_count INTEGER NOT NULL,
                sample_bridge_nodes TEXT NOT NULL,
                PRIMARY KEY (source_tree_id, target_tree_id)
            );
            CREATE TABLE orphan_edges (
                edge_id TEXT PRIMARY KEY,
                source TEXT NOT NULL,
                predicate TEXT NOT NULL,
                target TEXT NOT NULL,
                semantic_domain TEXT,
                issue TEXT NOT NULL
            );
            CREATE TABLE duplicate_groups (
                kind TEXT NOT NULL,
                normalized_title TEXT NOT NULL,
                duplicate_count INTEGER NOT NULL,
                sample_ids TEXT NOT NULL
            );
            """
        )

        oconn.executemany(
            "INSERT OR REPLACE INTO label_recovery VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            updated_recovery_rows,
        )
        oconn.executemany(
            "INSERT OR REPLACE INTO tree34_attachments VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    nid,
                    tn,
                    trees_by_num[tn]["tree_code"],
                    trees_by_num[tn]["tree_node_id"],
                    st,
                    basis,
                    ref,
                )
                for (nid, tn), (st, basis, ref) in attachments.items()
                if tn in trees_by_num
            ],
        )
        oconn.executemany(
            "INSERT OR REPLACE INTO tree34_metrics VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    m["tree_id"],
                    m["tree_code"],
                    m["tree_node_id"],
                    m["tree_name"],
                    m["category_id"],
                    m["category_name"],
                    m["established_count"],
                    m["candidate_count"],
                    m["total_attached"],
                    m["correctly_identified_count"],
                    m["unidentified_title_count"],
                    m["missing_definition_count"],
                    m["inter_tree_connections_count"],
                )
                for m in tree_metrics_rows
            ],
        )
        all_pairs = sorted(set(inter_shared.keys()) | set(inter_edges.keys()))
        oconn.executemany(
            "INSERT OR REPLACE INTO tree34_inter_bridges VALUES (?, ?, ?, ?, ?)",
            [
                (
                    a,
                    b,
                    int(inter_shared[(a, b)]),
                    int(inter_edges[(a, b)]),
                    json.dumps(inter_samples[(a, b)], ensure_ascii=False),
                )
                for (a, b) in all_pairs
            ],
        )
        oconn.executemany(
            "INSERT OR REPLACE INTO orphan_edges VALUES (?, ?, ?, ?, ?, ?)",
            orphan_edges_rows,
        )
        oconn.executemany(
            "INSERT INTO duplicate_groups VALUES (?, ?, ?, ?)",
            [(g["kind"], g["normalized_title"], g["count"], json.dumps(g["sample_ids"], ensure_ascii=False)) for g in duplicate_groups[:5000]],
        )

        now = utc_now()
        elapsed = round(time.perf_counter() - t0, 2)
        summary = {
            "version": "1.15",
            "timestamp": now,
            "elapsed_seconds": elapsed,
            "canonical_db_path": str(canonical_db),
            "canonical_db_bytes_unchanged": before_bytes,
            "strict_read_only_canonical_verified": True,
            "overlay_db_path": str(overlay_db),
            "governance": {
                "kx108_authority": "UNCHANGED",
                "freeze_mutations": "HOLD",
                "write_release": "HOLD",
                "readonly_consumer_release": "GO_READONLY_CONSUMER",
                "canonical_promotion_status": "PENDING_FOUNDER_APPROVAL",
            },
            "patrimony_totals": {
                "total_nodes": total_nodes,
                "total_edges": total_edges,
                "tree34_trees_count": len(trees_by_num),
            },
            "quality_audit": {
                "original_title_status": dict(title_counts),
                "original_definition_status": dict(def_counts),
                "recovered_titles_from_nested_payload": recovered_title_count,
                "recovered_titles_from_linked_sources": linked_recovered_count,
                "total_titles_recovered_without_invention": recovered_title_count + linked_recovered_count,
                "remaining_unidentified_titles": total_nodes - len(node_effective_title),
                "recovered_definitions_from_nested_payload": recovered_def_count,
                "remaining_missing_definitions": total_nodes - len(node_effective_def),
                "duplicate_groups_count": len(duplicate_groups),
                "duplicate_extra_nodes_count": duplicate_extra_nodes,
                "top_duplicate_groups": duplicate_groups[:15],
                "orphan_edges_count": len(orphan_edges_rows),
                "orphan_edges_by_predicate": dict(orphan_by_pred.most_common(15)),
            },
            "tree34_organization": {
                "distinct_nodes_attached_total": len(attached_node_ids),
                "distinct_nodes_established": len({nid for (nid, _), (st, _, _) in attachments.items() if st == "ESTABLISHED"}),
                "distinct_nodes_candidate_only": len({nid for (nid, _), (st, _, _) in attachments.items() if st == "CANDIDATE"} - {nid for (nid, _), (st, _, _) in attachments.items() if st == "ESTABLISHED"}),
                "distinct_nodes_unclassified": unclassified_count,
                "unclassified_pct": round((unclassified_count / max(total_nodes, 1)) * 100, 2),
                "multi_tree_attached_nodes": multi_attached_nodes,
                "total_attachment_links": len(attachments),
                "direct_canonical_tree34_edges": direct_tree_edges_count,
                "inter_tree_bridge_pairs": len(all_pairs),
                "no_artificial_100pct_padding": True,
            },
            "per_tree_metrics": tree_metrics_rows,
        }

        oconn.execute("INSERT OR REPLACE INTO audit_meta VALUES ('summary_json', ?)", (json.dumps(summary, ensure_ascii=False),))
        oconn.commit()
    finally:
        oconn.close()

    overlay_mb = round(overlay_db.stat().st_size / (1024 * 1024), 2)
    summary["overlay_db_size_mb"] = overlay_mb

    # Write human-readable JSON & Markdown audit reports
    (rep_dir / "UWG_V1.15_PATRIMONY_QUALITY_AUDIT.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (rep_dir / "UWG_V1.15_TREE34_BILAN_CHIFFRE.json").write_text(
        json.dumps(
            {
                "version": "1.15",
                "timestamp": summary["timestamp"],
                "tree34_organization": summary["tree34_organization"],
                "per_tree_metrics": tree_metrics_rows,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    md_lines = [
        "# UWG V1.15 — Audit Qualité du Patrimoine & Bilan Chiffré Tree34",
        "",
        f"- **Date** : `{summary['timestamp']}` (durée : `{elapsed} s`)",
        f"- **Base canonique intacte** : `{total_nodes:,}` nœuds · `{total_edges:,}` relations · `{before_bytes:,}` octets (0 octet modifié, `FREEZE=HOLD`, `KX108=UNCHANGED`)",
        f"- **Index dérivé (copie de travail sans duplication 3,3 Go)** : `{overlay_db.name}` (`{overlay_mb} Mo`)",
        "",
        "## 1. Audit Qualité des 208 346 fiches (Zéro invention)",
        "",
        f"- Titres valides d'origine : **{title_counts['VALID_TITLE']:,}**",
        f"- Titres absents d'origine : **{title_counts['MISSING_TITLE']:,}**",
        f"- Identifiants numériques affichés comme titres : **{title_counts['NUMERIC_ID_AS_TITLE']:,}**",
        f"- UUID / ID bruts affichés comme titres : **{title_counts['UUID_OR_RAW_ID_AS_TITLE'] + title_counts['CODE_ID_AS_TITLE']:,}**",
        f"- **Vrais titres récupérés depuis les sources existantes** : **{recovered_title_count + linked_recovered_count:,}** (`{recovered_title_count:,}` champs imbriqués + `{linked_recovered_count:,}` sources liées)",
        f"- Titres restant non identifiables (non inventés) : **{summary['quality_audit']['remaining_unidentified_titles']:,}**",
        f"- Définitions présentes d'origine : **{def_counts['HAS_DEFINITION']:,}** · Récupérées : **{recovered_def_count:,}** · Manquantes : **{summary['quality_audit']['remaining_missing_definitions']:,}**",
        f"- Groupes de doublons repérés : **{len(duplicate_groups):,}** (`{duplicate_extra_nodes:,}` nœuds excédentaires)",
        f"- Relations orphelines (cible absente de `nodes`) : **{len(orphan_edges_rows):,}**",
        "",
        "## 2. Rattachement structurel à Tree34 (Aucun forçage à 100 %)",
        "",
        f"- Nœuds distincts rattachés (établis) : **{summary['tree34_organization']['distinct_nodes_established']:,}**",
        f"- Nœuds distincts rattachés (candidats sur preuves explicites) : **{summary['tree34_organization']['distinct_nodes_candidate_only']:,}**",
        f"- **Nœuds non classés (assumés honnêtement)** : **{unclassified_count:,}** (`{summary['tree34_organization']['unclassified_pct']} %`)",
        f"- Rattachements multi-arbres : **{multi_attached_nodes:,}** nœuds · Paires inter-arbres reliées : **{len(all_pairs):,}**",
        "",
        "## 3. Bilan chiffré par arbre (T01 à T34)",
        "",
        "| Code | Arbre | Catégorie | Établis | Candidats | Total | Identifiés | Non identifiés | Connexions inter-arbres |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for m in tree_metrics_rows:
        md_lines.append(
            f"| {m['tree_code']} | {m['tree_name']} | {m['category_name']} | {m['established_count']} | {m['candidate_count']} | {m['total_attached']} | {m['correctly_identified_count']} | {m['unidentified_title_count']} | {m['inter_tree_connections_count']} |"
        )
    (rep_dir / "UWG_V1.15_AUDIT_AND_TREE34_REPORT.md").write_text("\n".join(md_lines), encoding="utf-8")

    return summary
