"""UWG V1.13 Complete Core Universe Overview & Cluster Drill-Down (Strict Read-Only).

Exposes 100% of the canonical patrimony (all 208k+ nodes by UWG Core Groups,
all 208k+ relations by Scientific/Thematic Domain Groups, all 3,074 capabilities,
the 15 historical dimensions, 4 forms of knowledge, and full chronological frieze)
with fast covering-index queries and in-memory read-only caching.
"""
from __future__ import annotations

import json
import sqlite3
import time
from collections import Counter
from typing import Any

from .doctrine import DIMENSIONS
from .interactive_explorer_v112 import (
    EXCLUDED_KINDS,
    _extract_node_view,
    _humanize_edge_label,
)

# 10 macro groups partitioning 100% of UWG nodes (aligned with the 4 forms of knowledge + representations + frieze)
CORE_GROUPS: list[dict[str, Any]] = [
    {
        "id": "conceptual_scientific",
        "label_fr": "Concepts, Lois & Savoirs",
        "description_fr": "Concepts, connaissances, lois scientifiques, équations, propositions, modèles explicatifs et synthèses.",
        "color": "#60a5fa",
        "kinds": {
            "concept", "knowledge", "assertion", "semantic_proposition", "proposition",
            "mathematical_expression", "math_expression_segment", "semantic_knowledge_candidate",
            "concept_characterization_candidate", "knowledge_composition", "knowledge_summary",
            "scientific_law", "definition", "scientific_variable", "scientific_parameter",
            "scientific_condition", "explanatory_model", "derived_knowledge", "synthesis",
            "law", "equation", "formula", "theorem", "invariant", "hypothesis", "summary",
        },
    },
    {
        "id": "world_entities",
        "label_fr": "Monde, Entités & Phénomènes",
        "description_fr": "Entités réelles, phénomènes observés, processus physiques/biologiques, systèmes et mesures.",
        "color": "#34d399",
        "kinds": {
            "entity", "observation", "phenomenon", "event", "process", "system",
            "structure", "measurement", "world_entity", "organism", "location", "artifact",
        },
    },
    {
        "id": "frieze_geopolitics",
        "label_fr": "Frise Universelle & Géopolitique",
        "description_fr": "Grandes périodes historiques (-13,8 Ga à 2025), découvertes scientifiques/techno/IA et enjeux géopolitiques.",
        "color": "#f97316",
        "kinds": {"historical_period", "historical_event", "geopolitical_problem"},
    },
    {
        "id": "tree34_taxonomy",
        "label_fr": "Arbres du Savoir (Tree34)",
        "description_fr": "Les 34 arbres fondateurs structurant l'architecture intellectuelle d'Obsidia / UWG.",
        "color": "#c084fc",
        "kinds": {"taxonomy_tree"},
    },
    {
        "id": "methods_knowhow",
        "label_fr": "Méthodes & Savoir-faire",
        "description_fr": "Méthodes scientifiques, compositions de méthodes, exécutions d'étapes cognitives et procédures.",
        "color": "#22d3ee",
        "kinds": {
            "method", "scientific_method", "method_composition", "dynamic_method_composition",
            "cognitive_method_step_execution", "method_composition_execution", "cognitive_method_experience",
            "method_experience", "procedure", "algorithm", "doctrinal_method", "doctrinal_dimension",
        },
    },
    {
        "id": "paths_ouroboros",
        "label_fr": "Chemins & Explorations (Ouroboros)",
        "description_fr": "Trajectoires d'exploration, étapes de raisonnement, chemins candidats et révisions.",
        "color": "#fbbf24",
        "kinds": {
            "exploration_path", "exploration_step", "dynamic_path_candidate", "method_trajectory",
            "exploration", "exploration_outcome", "exploration_revision", "cognitive_reconstruction_problem",
            "obstacle", "reasoning_path",
        },
    },
    {
        "id": "native_memory_reps",
        "label_fr": "Mémoire Native & Représentations",
        "description_fr": "Structures fractales, ARS, ARD, MemZum, Continuum, nuages multidimensionnels et représentations symboliques.",
        "color": "#a78bfa",
        "kinds": {
            "memory_payload_reference_v027", "memory_payload_canonical_v027",
            "canonical_structure", "phenomenon_structure_candidate", "structure_transformation",
            "fractal_structure", "fractal_memory", "multiscale_representation",
            "symbolic_representation", "ars_representation", "ard_state", "continuum_transition",
            "MemoryRepresentation", "PointCloudRecord", "ARSRepresentation", "ARDState",
            "point_cloud", "multidimensional_point", "scientific_calculation", "scientific_simulation",
        },
    },
    {
        "id": "language_frames",
        "label_fr": "Langage & Structures Linguistiques",
        "description_fr": "Cadres linguistiques, structures apprises, clauses analysées et réalisations sémantiques.",
        "color": "#f472b6",
        "kinds": {"linguistic_frame", "LearnedLinguisticStructure", "clause", "lexical_unit", "etymology"},
    },
    {
        "id": "evidence_sources",
        "label_fr": "Preuves, Sources & Provenances",
        "description_fr": "Preuves documentaires, sources vérifiées, citations et chaînes de provenance épistémique.",
        "color": "#38bdf8",
        "kinds": {
            "evidence", "provenance", "assertion_evidence", "source_interpretation",
            "source", "bibliographic_record", "citation", "document", "reference",
        },
    },
    {
        "id": "operational_other",
        "label_fr": "Autres & Traces Techniques",
        "description_fr": "Journaux d'événements, campagnes, diagnostics, revues et types spécialisés complémentaires.",
        "color": "#64748b",
        "kinds": set(),
    },
]

# 12 thematic domain groups partitioning ALL 135+ edge semantic_domains cleanly
DOMAIN_GROUPS: list[dict[str, Any]] = [
    {"id": "physics_cosmo", "label_fr": "Physique & Cosmologie", "color": "#38bdf8", "keywords": ("physic", "cosmo", "quantum", "optic", "electromag", "thermo", "astro", "relativ", "mechanic")},
    {"id": "math_metrology", "label_fr": "Mathématiques & Métrologie", "color": "#818cf8", "keywords": ("math", "metrolog", "algebra", "geometr", "topolog", "spectral", "statist", "logic", "number", "calcul")},
    {"id": "biology_ecology", "label_fr": "Biologie, Écologie & Vivant", "color": "#4ade80", "keywords": ("biolog", "ecolog", "evolut", "biodivers", "palaeont", "genet", "biotech", "medicin", "cell", "neuro")},
    {"id": "earth_water_climate", "label_fr": "Terre, Eau & Climat", "color": "#2dd4bf", "keywords": ("hydrolog", "water", "earth", "climat", "geolog", "weather", "ocean", "atmospher", "environ", "geograph")},
    {"id": "chemistry_materials", "label_fr": "Chimie & Matériaux", "color": "#facc15", "keywords": ("chem", "molecul", "material", "cataly", "kinet", "matter")},
    {"id": "ai_computing_tech", "label_fr": "IA, Informatique & Technologie", "color": "#a78bfa", "keywords": ("artificial_intelligence", "computer", "comput", "system", "technolog", "software", "cyber", "algorithm", "engineer", "information", "ai")},
    {"id": "geopolitics_society", "label_fr": "Géopolitique & Gouvernance", "color": "#f97316", "keywords": ("geopolit", "sovereign", "econom", "politic", "law", "treaty", "strateg", "social", "diplom")},
    {"id": "history_culture", "label_fr": "Histoire & Culture du Savoir", "color": "#f59e0b", "keywords": ("histor", "writing", "linguist", "philosoph", "etymolog", "civiliz", "archaeo", "art", "culture", "knowledge_history")},
    {"id": "multidisciplinary_bridges", "label_fr": "Ponts Multidisciplinaires", "color": "#e879f9", "keywords": ("multidisciplin", "cross_domain", "interdisciplin", "science_tech", "universal", "transvers", "fractal", "network")},
    {"id": "evidence_epistemic", "label_fr": "Preuves & Épistémologie", "color": "#60a5fa", "keywords": ("evidence", "epistem", "provenance", "verif", "audit", "method")},
    {"id": "general_core", "label_fr": "Patrimoine Général & Transversal", "color": "#94a3b8", "keywords": ()},
]

FOUR_FORMS_OF_KNOWLEDGE = [
    {"id": "world", "label_fr": "1. Connaissance du monde", "detail": "Faits, entités, phénomènes, observations, chronologie et géopolitique."},
    {"id": "conceptual", "label_fr": "2. Connaissance conceptuelle", "detail": "Concepts, définitions, lois, équations, structures et modèles explicatifs."},
    {"id": "methodological", "label_fr": "3. Connaissance des méthodes", "detail": "Méthodes scientifiques, opérateurs, transformations et 3 074 contrats."},
    {"id": "paths", "label_fr": "4. Connaissance des chemins", "detail": "Trajectoires Ouroboros, chaînes d'interdépendance et ponts entre domaines."},
]

_OVERVIEW_CACHE: dict[tuple[int, int, int], dict[str, Any]] = {}


def _classify_node_group(kind: str) -> str:
    low = (kind or "").lower()
    for grp in CORE_GROUPS[:-1]:
        if kind in grp["kinds"] or low in grp["kinds"]:
            return grp["id"]
    if any(k in low for k in ("memory", "fractal", "ars", "ard", "continuum", "pointcloud", "representation", "memzum")):
        return "native_memory_reps"
    if any(k in low for k in ("method", "procedure", "operator", "capability")):
        return "methods_knowhow"
    if any(k in low for k in ("path", "exploration", "ouroboros", "trajectory")):
        return "paths_ouroboros"
    if any(k in low for k in ("linguist", "semantic_frame", "lexical", "grammar", "morpholog")):
        return "language_frames"
    if any(k in low for k in ("evidence", "source", "provenance", "citation", "biblio")):
        return "evidence_sources"
    if any(k in low for k in ("concept", "knowledge", "law", "equation", "proposition", "assertion", "model", "summary", "synthesis", "invariant")):
        return "conceptual_scientific"
    if any(k in low for k in ("entity", "phenomenon", "observation", "system", "process")):
        return "world_entities"
    return "operational_other"


def _classify_domain_group(raw_domain: str | None) -> str:
    d = (raw_domain or "general").strip().lower()
    if d in {"", "general", "unknown", "none", "default"}:
        return "general_core"
    for dg in DOMAIN_GROUPS[:-1]:
        if any(kw in d for kw in dg["keywords"]):
            return dg["id"]
    return "general_core"


def build_universe_overview_v113(
    conn: sqlite3.Connection,
    *,
    registry: Any = None,
) -> dict[str, Any]:
    """Return a cached macro overview of 100% of UWG (groups, domains, capabilities, dimensions, frieze)."""
    t0 = time.perf_counter()
    total_nodes = int(conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0])
    total_edges = int(conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0])
    descriptors = registry.descriptors() if registry is not None else []
    total_contracts = len(descriptors)

    cache_key = (total_nodes, total_edges, total_contracts)
    if cache_key in _OVERVIEW_CACHE:
        cached = dict(_OVERVIEW_CACHE[cache_key])
        cached["cached"] = True
        cached["compute_ms"] = round((time.perf_counter() - t0) * 1000, 2)
        return cached

    # 1. All 208k+ nodes partitioned into 10 Core Groups (covering index scan on nodes_kind_updated_idx)
    kind_rows = conn.execute("SELECT kind, COUNT(*) FROM nodes GROUP BY kind ORDER BY COUNT(*) DESC").fetchall()
    grp_acc: dict[str, dict[str, Any]] = {
        g["id"]: {
            "id": g["id"],
            "label_fr": g["label_fr"],
            "description_fr": g["description_fr"],
            "color": g["color"],
            "node_count": 0,
            "top_kinds": [],
            "_all_kinds": [],
        }
        for g in CORE_GROUPS
    }
    for kind, cnt in kind_rows:
        gid = _classify_node_group(kind)
        grp_acc[gid]["node_count"] += int(cnt)
        grp_acc[gid]["_all_kinds"].append((kind, int(cnt)))

    groups_out: list[dict[str, Any]] = []
    for g in CORE_GROUPS:
        item = grp_acc[g["id"]]
        item["pct"] = round((item["node_count"] / max(total_nodes, 1)) * 100, 1)
        item["top_kinds"] = [{"kind": k, "count": c} for k, c in item["_all_kinds"][:6]]
        item["kind_types_count"] = len(item["_all_kinds"])
        del item["_all_kinds"]
        groups_out.append(item)

    # 2. All 208k+ edges partitioned into Thematic Domain Groups (covering index scan on edges_domain_idx)
    dom_rows = conn.execute(
        "SELECT COALESCE(semantic_domain, 'general'), COUNT(*) FROM edges GROUP BY semantic_domain ORDER BY COUNT(*) DESC"
    ).fetchall()
    dom_acc: dict[str, dict[str, Any]] = {
        d["id"]: {
            "id": d["id"],
            "label_fr": d["label_fr"],
            "color": d["color"],
            "edge_count": 0,
            "raw_domains": [],
        }
        for d in DOMAIN_GROUPS
    }
    for raw_dom, cnt in dom_rows:
        dgid = _classify_domain_group(raw_dom)
        dom_acc[dgid]["edge_count"] += int(cnt)
        dom_acc[dgid]["raw_domains"].append({"name": raw_dom, "count": int(cnt)})

    domains_out: list[dict[str, Any]] = []
    for d in DOMAIN_GROUPS:
        item = dom_acc[d["id"]]
        item["pct"] = round((item["edge_count"] / max(total_edges, 1)) * 100, 1)
        item["subdomains_count"] = len(item["raw_domains"])
        item["top_subdomains"] = item["raw_domains"][:6]
        del item["raw_domains"]
        domains_out.append(item)
    domains_out.sort(key=lambda x: (-x["edge_count"], x["label_fr"]))

    # 3. Capabilities summary (all 3,074 contracts grouped by namespace prefix)
    prefix_counts: Counter[str] = Counter()
    for desc in descriptors:
        name = desc["name"] if isinstance(desc, dict) else getattr(desc, "name", str(desc))
        prefix = str(name).split(".", 1)[0]
        prefix_counts[prefix] += 1
    cap_families = [{"family": k, "count": v} for k, v in prefix_counts.most_common(18)]

    # 4. 15 historical dimensions
    dims_out = [{"index": i + 1, "name": name, "question": q} for i, (name, q) in enumerate(DIMENSIONS)]

    # 5. Full chronological frieze snapshot (fast: ~63 curated nodes)
    frieze_rows = conn.execute(
        """
        SELECT id, kind, payload FROM nodes
        WHERE kind IN ('historical_period', 'historical_event', 'geopolitical_problem')
        """
    ).fetchall()
    frieze_items = []
    for nid, kind, payload_raw in frieze_rows:
        v = _extract_node_view(nid, kind, payload_raw)
        if not v["synthetic"]:
            frieze_items.append(v)
    frieze_items.sort(key=lambda x: (x["year"] if isinstance(x["year"], (int, float)) else 999999, x["id"]))

    # 6. All 34 Tree34 trees grouped cleanly into their 8 historical categories
    tree_rows = conn.execute("SELECT id, payload FROM nodes WHERE kind='taxonomy_tree'").fetchall()
    tree_cats_map: dict[str, dict[str, Any]] = {}
    for tid, raw in tree_rows:
        try:
            p = json.loads(raw) if raw else {}
        except Exception:
            p = {}
        cat_id = str(p.get("category_id") or "0")
        cat_name = str(p.get("category_name") or "Arbres du Savoir")
        tree_num = int(p["tree_id"]) if str(p.get("tree_id", "")).isdigit() else 999
        tree_name = str(p.get("name") or p.get("label") or tid)
        if cat_name not in tree_cats_map:
            tree_cats_map[cat_name] = {"category_id": cat_id, "category_name": cat_name, "trees": []}
        tree_cats_map[cat_name]["trees"].append(
            {
                "id": tid,
                "tree_id": tree_num,
                "name": tree_name,
                "summary": str(p.get("documentary_definition") or "")[:180],
            }
        )
    tree34_categories = []
    for cat in sorted(tree_cats_map.values(), key=lambda c: (c["category_id"], c["category_name"])):
        cat["trees"].sort(key=lambda t: (t["tree_id"], t["name"]))
        tree34_categories.append(cat)

    compute_ms = round((time.perf_counter() - t0) * 1000, 2)
    result = {
        "status": "OK",
        "version": "1.14",
        "read_only": True,
        "cached": False,
        "compute_ms": compute_ms,
        "totals": {
            "nodes": total_nodes,
            "relations": total_edges,
            "contracts": total_contracts,
            "node_kinds_count": len(kind_rows),
            "edge_domains_count": len(dom_rows),
            "dimensions_count": len(dims_out),
            "frieze_count": len(frieze_items),
            "tree34_count": len(tree_rows),
        },
        "groups": groups_out,
        "domain_groups": domains_out,
        "tree34_categories": tree34_categories,
        "four_forms": FOUR_FORMS_OF_KNOWLEDGE,
        "dimensions": dims_out,
        "capabilities_families": cap_families,
        "frieze": frieze_items,
    }
    _OVERVIEW_CACHE[cache_key] = result
    return dict(result)


def explore_cluster_v113(
    conn: sqlite3.Connection,
    *,
    group_id: str | None = None,
    domain_group: str | None = None,
    subdomain: str | None = None,
    limit: int = 24,
) -> dict[str, Any]:
    """Drill down into any UWG Core Group, Scientific Domain Group, or specific Subdomain as a visual constellation."""
    t0 = time.perf_counter()
    limit = max(8, min(int(limit), 36))

    nodes_map: dict[str, dict[str, Any]] = {}
    edges_list: list[dict[str, Any]] = []
    seen_edges: set[tuple[str, str, str]] = set()
    cluster_title = ""
    cluster_color = "#38bdf8"

    if subdomain:
        cluster_title = subdomain.replace("_", " ").capitalize()
        dg_id = _classify_domain_group(subdomain)
        dg_meta = next((d for d in DOMAIN_GROUPS if d["id"] == dg_id), None)
        if dg_meta:
            cluster_color = dg_meta["color"]
        edge_rows = conn.execute(
            "SELECT id, source, predicate, target, payload FROM edges WHERE semantic_domain=? LIMIT ?",
            (subdomain, limit * 4),
        ).fetchall()
        for eid, src, pred, tgt, epayload in edge_rows:
            if len(nodes_map) >= limit:
                break
            for nid in (src, tgt):
                if nid not in nodes_map and len(nodes_map) < limit:
                    nrow = conn.execute("SELECT id, kind, payload FROM nodes WHERE id=?", (nid,)).fetchone()
                    if not nrow or nrow[1] in EXCLUDED_KINDS:
                        continue
                    v = _extract_node_view(nrow[0], nrow[1], nrow[2])
                    if not v["synthetic"]:
                        v["hop"] = 1
                        v["is_center"] = False
                        nodes_map[nid] = v
            if src in nodes_map and tgt in nodes_map:
                ekey = (src, tgt, pred)
                if ekey not in seen_edges:
                    seen_edges.add(ekey)
                    edges_list.append(
                        {
                            "id": eid,
                            "source": src,
                            "target": tgt,
                            "label_fr": _humanize_edge_label(pred, epayload),
                            "raw_predicate": pred,
                            "cross_domain": nodes_map[src]["domain"] != nodes_map[tgt]["domain"],
                            "hop": 1,
                        }
                    )

    elif domain_group:
        dg_meta = next((d for d in DOMAIN_GROUPS if d["id"] == domain_group), None)
        if not dg_meta:
            return {"status": "NOT_FOUND", "read_only": True, "nodes": [], "edges": [], "domains_connected": [], "steps": []}
        cluster_title = dg_meta["label_fr"]
        cluster_color = dg_meta["color"]

        # Find matching raw semantic_domains from covering index
        dom_rows = conn.execute("SELECT DISTINCT semantic_domain FROM edges WHERE semantic_domain IS NOT NULL").fetchall()
        matched_raw = [r[0] for r in dom_rows if _classify_domain_group(r[0]) == domain_group]

        edge_rows: list[tuple[str, str, str, str, str]] = []
        if domain_group == "general_core":
            edge_rows = conn.execute(
                """
                SELECT id, source, predicate, target, payload FROM edges
                WHERE semantic_domain IS NULL OR semantic_domain IN ('general', 'unknown')
                LIMIT ?
                """,
                (limit * 3,),
            ).fetchall()
        elif matched_raw:
            placeholders = ",".join("?" for _ in matched_raw[:25])
            edge_rows = conn.execute(
                f"""
                SELECT id, source, predicate, target, payload FROM edges
                WHERE semantic_domain IN ({placeholders})
                LIMIT ?
                """,
                (*matched_raw[:25], limit * 4),
            ).fetchall()

        # Prioritize curated/rich nodes and edges
        for eid, src, pred, tgt, epayload in edge_rows:
            if len(nodes_map) >= limit:
                break
            for nid in (src, tgt):
                if nid not in nodes_map and len(nodes_map) < limit:
                    nrow = conn.execute("SELECT id, kind, payload FROM nodes WHERE id=?", (nid,)).fetchone()
                    if not nrow or nrow[1] in EXCLUDED_KINDS:
                        continue
                    v = _extract_node_view(nrow[0], nrow[1], nrow[2])
                    if not v["synthetic"]:
                        v["hop"] = 1
                        v["is_center"] = False
                        nodes_map[nid] = v
            if src in nodes_map and tgt in nodes_map:
                ekey = (src, tgt, pred)
                if ekey not in seen_edges:
                    seen_edges.add(ekey)
                    edges_list.append(
                        {
                            "id": eid,
                            "source": src,
                            "target": tgt,
                            "label_fr": _humanize_edge_label(pred, epayload),
                            "raw_predicate": pred,
                            "cross_domain": nodes_map[src]["domain"] != nodes_map[tgt]["domain"],
                            "hop": 1,
                        }
                    )

    elif group_id:
        g_meta = next((g for g in CORE_GROUPS if g["id"] == group_id), None)
        if not g_meta:
            return {"status": "NOT_FOUND", "read_only": True, "nodes": [], "edges": [], "domains_connected": [], "steps": []}
        cluster_title = g_meta["label_fr"]
        cluster_color = g_meta["color"]

        all_kinds = [r[0] for r in conn.execute("SELECT kind, COUNT(*) FROM nodes GROUP BY kind ORDER BY COUNT(*) DESC").fetchall()]
        matched_kinds = [k for k in all_kinds if _classify_node_group(k) == group_id][:12]

        seed_nodes: list[dict[str, Any]] = []
        if matched_kinds:
            per_kind = max(3, limit // max(len(matched_kinds), 1) + 2)
            for k in matched_kinds:
                if len(seed_nodes) >= limit:
                    break
                rows = conn.execute(
                    "SELECT id, kind, payload FROM nodes WHERE kind=? ORDER BY updated_at DESC LIMIT ?",
                    (k, per_kind),
                ).fetchall()
                for nid, kind, payload_raw in rows:
                    if len(seed_nodes) >= limit:
                        break
                    v = _extract_node_view(nid, kind, payload_raw)
                    if not v["synthetic"] and nid not in nodes_map:
                        v["hop"] = 1
                        v["is_center"] = False
                        nodes_map[nid] = v
                        seed_nodes.append(v)

        # Pull connecting edges among these nodes and a few immediate cross-domain neighbors
        for nid in list(nodes_map.keys())[:14]:
            erows = conn.execute(
                "SELECT id, source, predicate, target, payload FROM edges WHERE source=? LIMIT 4",
                (nid,),
            ).fetchall()
            for eid, src, pred, tgt, epayload in erows:
                if tgt not in nodes_map and len(nodes_map) < limit + 6:
                    nrow = conn.execute("SELECT id, kind, payload FROM nodes WHERE id=?", (tgt,)).fetchone()
                    if nrow and nrow[1] not in EXCLUDED_KINDS:
                        nv = _extract_node_view(nrow[0], nrow[1], nrow[2])
                        if not nv["synthetic"]:
                            nv["hop"] = 2
                            nv["is_center"] = False
                            nodes_map[tgt] = nv
                if src in nodes_map and tgt in nodes_map:
                    ekey = (src, tgt, pred)
                    if ekey not in seen_edges:
                        seen_edges.add(ekey)
                        edges_list.append(
                            {
                                "id": eid,
                                "source": src,
                                "target": tgt,
                                "label_fr": _humanize_edge_label(pred, epayload),
                                "raw_predicate": pred,
                                "cross_domain": nodes_map[src]["domain"] != nodes_map[tgt]["domain"],
                                "hop": 1,
                            }
                        )

    # Pick highest-degree node as visual center
    deg: dict[str, int] = {nid: 0 for nid in nodes_map}
    for e in edges_list:
        deg[e["source"]] = deg.get(e["source"], 0) + 1
        deg[e["target"]] = deg.get(e["target"], 0) + 1
    center_id = None
    if nodes_map:
        center_id = max(nodes_map.keys(), key=lambda nid: (deg.get(nid, 0), nid.startswith(("v105-", "v106-", "v107-")), nid))
        nodes_map[center_id]["is_center"] = True
        nodes_map[center_id]["hop"] = 0

    dom_counts: dict[str, dict[str, Any]] = {}
    for v in nodes_map.values():
        dk = v["domain"]
        if dk not in dom_counts:
            dom_counts[dk] = {"domain": dk, "label_fr": v["domain_fr"], "color": v["color"], "count": 0}
        dom_counts[dk]["count"] += 1
    domains_connected = sorted(dom_counts.values(), key=lambda d: (-d["count"], d["label_fr"]))
    total_ms = round((time.perf_counter() - t0) * 1000, 2)
    cross_edges = sum(1 for e in edges_list if e["cross_domain"])

    return {
        "status": "OK",
        "version": "1.13",
        "read_only": True,
        "cluster_title": cluster_title,
        "cluster_color": cluster_color,
        "total_ms": total_ms,
        "center_id": center_id,
        "nodes": list(nodes_map.values()),
        "edges": edges_list,
        "domains_connected": domains_connected,
        "cross_domain_edges_count": cross_edges,
        "search_hits": [],
        "steps": [
            {
                "step": 1,
                "title": f"1. Ouverture du groupe « {cluster_title} »",
                "detail": f"{len(nodes_map)} fiches représentatives extraites directement de la base canonique en {total_ms} ms",
                "ms": total_ms,
            },
            {
                "step": 2,
                "title": "2. Connexions internes & inter-domaines",
                "detail": f"{len(edges_list)} liens affichés ({cross_edges} ponts vers d'autres domaines : {len(domains_connected)} domaines visibles)",
                "ms": total_ms,
            },
            {
                "step": 3,
                "title": "3. Navigation libre (lecture seule)",
                "detail": "Double-clique sur n'importe quelle bulle pour plonger dans ses liens profonds · KX108 intact",
                "ms": 0.0,
            },
        ],
    }
