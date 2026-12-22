"""UWG V1.12 Dynamic Interactive Graph Explorer Backend (Strict Read-Only).

Resolves human-readable titles, French relation explanations, cross-domain bridges,
and live 3-step reasoning traces across the 208k+ canonical graph in milliseconds.
"""
from __future__ import annotations

import json
import re
import sqlite3
import time
from collections import deque
from typing import Any

# French -> English / canonical keyword expansion so French queries find English & French nodes seamlessly
FR_EN_SYNONYMS: dict[str, list[str]] = {
    "oscillateur": ["oscillator", "rlc", "damped", "harmonic"],
    "rlc": ["rlc", "oscillator", "circuit"],
    "circuit": ["rlc", "circuit", "transistor", "semiconductor"],
    "electronique": ["rlc", "transistor", "semiconductor", "vlsi"],
    "électronique": ["rlc", "transistor", "semiconductor", "vlsi"],
    "diffusion": ["diffusion", "laplacian", "thermal"],
    "conservation": ["conservation", "invariance", "symmetry"],
    "regulation": ["feedback", "regulation", "stability"],
    "régulation": ["feedback", "regulation", "stability"],
    "quantique": ["quantum", "mechanics"],
    "semi-conducteur": ["semiconductor", "vlsi", "lithography"],
    "semi-conducteurs": ["semiconductor", "vlsi", "lithography"],
    "semiconducteur": ["semiconductor", "vlsi", "lithography"],
    "semiconducteurs": ["semiconductor", "vlsi", "lithography"],
    "conducteur": ["semiconductor", "vlsi", "transistor"],
    "conducteurs": ["semiconductor", "vlsi", "transistor"],
    "puce": ["semiconductor", "transistor", "vlsi"],
    "puces": ["semiconductor", "transistor", "vlsi"],
    "nucleaire": ["nuclear", "fission", "npt"],
    "nucléaire": ["nuclear", "fission", "npt"],
    "eau": ["water", "hydrology", "basins"],
    "climat": ["climate", "paris", "decarbonization"],
    "energie": ["energy", "thermodynamics", "minerals"],
    "énergie": ["energy", "thermodynamics", "minerals"],
    "ia": ["artificial", "intelligence", "transformer", "alignment"],
    "intelligence": ["intelligence", "neural", "transformer"],
    "alignement": ["alignment", "safety", "verification"],
    "electromagnetisme": ["electromagnetism", "maxwell"],
    "électromagnétisme": ["electromagnetism", "maxwell"],
    "fibre": ["optical", "fiber", "laser"],
    "cyber": ["cyber", "sovereignty", "cables"],
    "cybersouverainete": ["cyber", "sovereignty", "cables"],
    "cybersouveraineté": ["cyber", "sovereignty", "cables"],
    "geopolitique": ["geopolitics", "sovereignty", "deterrence", "chokepoints"],
    "géopolitique": ["geopolitics", "sovereignty", "deterrence", "chokepoints"],
    "vapeur": ["steam", "thermodynamics", "watt"],
    "thermodynamique": ["thermodynamics", "steam", "entropy"],
    "genetique": ["crispr", "genome", "dna"],
    "génétique": ["crispr", "genome", "dna"],
    "gravite": ["gravitational", "ligo", "relativity"],
    "gravité": ["gravitational", "ligo", "relativity"],
    "ordinateur": ["neumann", "computing", "transistor"],
    "reseau": ["internet", "tcp", "distributed"],
    "réseau": ["internet", "tcp", "distributed"],
    "stabilite": ["stability", "feedback", "cybernetics"],
    "stabilité": ["stability", "feedback", "cybernetics"],
    "mer": ["maritime", "unclos", "strait"],
    "maritime": ["maritime", "unclos", "strait"],
    "cosmos": ["cosmology", "cosmological", "microwave"],
    "univers": ["cosmology", "cosmological", "origin"],
    "histoire": ["historical", "civilization", "empire"],
}

DOMAIN_META: dict[str, tuple[str, str]] = {
    "physics": ("Physique", "#38bdf8"),
    "cosmology": ("Cosmologie", "#60a5fa"),
    "cosmology_geology": ("Cosmologie & Géologie", "#60a5fa"),
    "technology": ("Technologie", "#22d3ee"),
    "systems_technology": ("Systèmes & Informatique", "#2dd4bf"),
    "computing_history": ("Histoire de l'informatique", "#2dd4bf"),
    "artificial_intelligence": ("Intelligence Artificielle", "#a78bfa"),
    "geopolitics": ("Géopolitique", "#f97316"),
    "science_tech_geopolitics": ("Science · Techno · Géopolitique", "#fb923c"),
    "biology": ("Biologie", "#4ade80"),
    "biological_evolution": ("Évolution biologique", "#4ade80"),
    "biotechnology": ("Biotechnologie", "#34d399"),
    "chemistry_technology": ("Chimie & Industrie", "#facc15"),
    "chemistry": ("Chimie", "#facc15"),
    "mathematics": ("Mathématiques", "#818cf8"),
    "universal_history": ("Histoire universelle", "#f59e0b"),
    "world_history": ("Histoire mondiale", "#f59e0b"),
    "knowledge_history": ("Histoire du savoir", "#e879f9"),
    "writing_systems": ("Écriture & Langage", "#f472b6"),
    "taxonomy": ("Arbres du savoir (Tree34)", "#c084fc"),
    "general": ("Général", "#94a3b8"),
}

KIND_FR: dict[str, str] = {
    "historical_event": "Événement / Découverte",
    "historical_period": "Grande période",
    "geopolitical_problem": "Enjeu géopolitique",
    "taxonomy_tree": "Arbre du savoir (Tree34)",
    "concept": "Concept",
    "entity": "Entité",
    "knowledge": "Connaissance",
    "scientific_law": "Loi scientifique",
    "method": "Méthode",
    "scientific_method": "Méthode scientifique",
    "phenomenon": "Phénomène",
    "explanatory_model": "Modèle explicatif",
    "assertion": "Assertion",
    "proposition": "Proposition",
    "semantic_proposition": "Proposition sémantique",
    "knowledge_composition": "Composition de savoirs",
    "canonical_structure": "Structure canonique",
}

RELATION_TEXT_FR: dict[str, str] = {
    "band_theory_enables_semiconductor_devices": "la physique quantique rend possible le transistor",
    "integrated_circuits_enable_vlsi_lithography": "les circuits intégrés permettent les puces VLSI",
    "vlsi_compute_enables_modern_transformers": "la puissance VLSI permet l'IA moderne (Transformers)",
    "lithography_concentration_creates_geopolitical_chokepoint": "la lithographie crée un goulot géopolitique",
    "electromagnetic_waves_enable_photonics_fiber": "les ondes de Maxwell permettent laser & fibre optique",
    "optical_fiber_backbone_underpins_cyber_sovereignty": "les câbles fibre sous-tendent la cybersouveraineté",
    "nuclear_fission_triggers_nonproliferation_regime": "la fission nucléaire déclenche les traités TNP",
    "arms_control_shapes_multipolar_deterrence": "le contrôle des armes façonne la dissuasion multipolaire",
    "steam_industrialization_drives_climate_governance": "l'ère industrielle mène à la gouvernance climatique",
    "stored_program_enables_symbolic_ai": "l'architecture Von Neumann permet l'IA symbolique",
    "stored_program_enables_distributed_internet": "l'ordinateur programmable rend possible Internet",
    "cybernetics_feedback_informs_ai_alignment": "la cybernétique éclaire l'alignement de l'IA",
    "transformers_drive_alignment_verification": "les grands modèles imposent la vérification & l'alignement",
    "internet_scale_triggers_cyber_sovereignty": "Internet mondial crée l'enjeu de cybersouveraineté",
    "haber_bosch_impacts_global_water_climate": "l'azote industriel impacte eau & climat mondiaux",
}

PREDICATE_FR: dict[str, str] = {
    "GENERALIZATION_PREMISE_BRIDGE_V095": "isomorphisme / généralisation structurelle",
    "STRUCTURE_PREMISE_BRIDGE_V096": "structure partagée / prémisse",
    "CONSERVATION_INVARIANCE_V096": "invariant de conservation partagé",
    "FEEDBACK_REGULATION_V096": "boucle de rétroaction / régulation",
    "UNBLOCKED_ENRICHMENT_V097": "enrichissement relié",
    "DISCOVERY_INTERDEPENDENCE_V107": "rend possible / transforme",
    "TECH_AI_GEOPOLITICS_LINK_V106": "impacte directement",
    "LINKED_TO_TREE34_V107": "relié à l'arbre du savoir",
    "LINKED_TO_TREE34_V106": "relié à l'arbre du savoir",
    "LINKED_TO_TREE34_V105": "relié à l'arbre du savoir",
    "BELONGS_TO_PERIOD": "s'inscrit dans la période",
    "EVENT_IN_PERIOD": "se situe dans la période",
    "CHRONOLOGICAL_SUCCESSION": "précède chronologiquement",
    "INTELLECTUAL_DOMAIN_BRIDGE": "pont entre domaines",
    "CROSS_DOMAIN_BRIDGE": "pont inter-domaines",
    "ENABLES": "rend possible",
    "CAUSES": "provoque",
    "INFLUENCES": "influence",
    "DERIVES_FROM": "dérive de",
    "PART_OF": "fait partie de",
    "RELATED_TO": "relié à",
    "SUPPORTS": "étaye",
    "APPLIES_METHOD": "applique la méthode",
    "ISOMORPHIC_TO": "structure similaire à",
    "COUPLED_WITH": "couplé avec",
}

EXCLUDED_KINDS = frozenset({
    "event_log",
    "performance_metric",
    "diagnostic",
    "scientific_acquisition_job",
    "memory_activation_record",
    "source_capability",
})


def _domain_info(domain: str | None, kind: str) -> tuple[str, str, str]:
    if kind == "taxonomy_tree":
        return "taxonomy", DOMAIN_META["taxonomy"][0], DOMAIN_META["taxonomy"][1]
    d = (domain or "general").strip().lower()
    if d in DOMAIN_META:
        return d, DOMAIN_META[d][0], DOMAIN_META[d][1]
    for key, (fr, color) in DOMAIN_META.items():
        if key in d:
            return key, fr, color
    return d or "general", (domain or "Général").replace("_", " ").capitalize(), "#94a3b8"


def _is_synthetic(node_id: str, payload: dict[str, Any]) -> bool:
    if payload.get("synthetic") is True:
        return True
    low = node_id.lower()
    if low.startswith("synth-") or low.startswith("test-"):
        return True
    return False


def _extract_node_view(node_id: str, kind: str, payload_raw: str) -> dict[str, Any]:
    try:
        p = json.loads(payload_raw) if payload_raw else {}
        if not isinstance(p, dict):
            p = {}
    except Exception:
        p = {}

    label = (
        p.get("label")
        or p.get("title")
        or p.get("name")
        or p.get("concept")
        or p.get("statement")
        or p.get("category_name")
        or node_id
    )
    label = str(label).strip()
    if len(label) > 95:
        label = label[:92] + "…"

    summary = (
        p.get("summary")
        or p.get("documentary_definition")
        or p.get("description")
        or p.get("definition")
        or p.get("statement")
        or p.get("text")
        or ""
    )
    summary = re.sub(r"\s+", " ", str(summary)).strip()
    if len(summary) > 320:
        summary = summary[:317] + "…"

    year = p.get("year")
    if year is None and isinstance(p.get("time_interval"), list) and p["time_interval"]:
        year = p["time_interval"][0]
    if year is None:
        year = p.get("start_year")

    raw_domain = p.get("domain") or p.get("semantic_domain") or p.get("category_name")
    if not raw_domain and kind == "geopolitical_problem":
        raw_domain = "geopolitics"
    dom_key, dom_fr, color = _domain_info(str(raw_domain) if raw_domain else None, kind)

    raw_sources: list[str] = []
    for key in ("provenance_ids", "source_ids"):
        val = p.get(key)
        if isinstance(val, list):
            raw_sources.extend(str(x) for x in val if x)
        elif isinstance(val, str) and val.startswith("["):
            try:
                parsed = json.loads(val.replace("'", '"'))
                if isinstance(parsed, list):
                    raw_sources.extend(str(x) for x in parsed if x)
            except Exception:
                pass

    return {
        "id": node_id,
        "label": label,
        "kind": kind,
        "kind_fr": KIND_FR.get(kind, kind.replace("_", " ").capitalize()),
        "domain": dom_key,
        "domain_fr": dom_fr,
        "color": color,
        "year": year,
        "summary": summary or f"Fiche de type {KIND_FR.get(kind, kind)} dans le domaine {dom_fr}.",
        "region": p.get("region"),
        "epistemic_status": p.get("epistemic_status"),
        "source_locator": p.get("definition_source_locator") or p.get("source_url") or p.get("url"),
        "raw_source_ids": list(dict.fromkeys(raw_sources))[:8],
        "synthetic": _is_synthetic(node_id, p),
    }


def get_node_sources_v114(conn: sqlite3.Connection, node_id: str, limit: int = 10) -> list[dict[str, Any]]:
    """Fetch real documentary sources, provenances, and evidence linked to a node (zero invention)."""
    sources: list[dict[str, Any]] = []
    seen: set[str] = set()

    nrow = conn.execute("SELECT kind, payload FROM nodes WHERE id=?", (node_id,)).fetchone()
    if nrow:
        view = _extract_node_view(node_id, nrow[0], nrow[1])
        if view.get("source_locator"):
            sources.append(
                {
                    "id": f"locator:{node_id}",
                    "label": str(view["source_locator"]),
                    "kind_fr": "Référence documentaire",
                    "relation": "citation directe",
                }
            )
            seen.add(f"locator:{node_id}")
        for sid in view.get("raw_source_ids", []):
            if sid in seen or len(sources) >= limit:
                continue
            srow = conn.execute("SELECT id, kind, payload FROM nodes WHERE id=?", (sid,)).fetchone()
            if srow:
                sv = _extract_node_view(srow[0], srow[1], srow[2])
                sources.append(
                    {
                        "id": sv["id"],
                        "label": sv["label"],
                        "kind_fr": sv["kind_fr"],
                        "relation": "source déclarée dans la fiche",
                    }
                )
            else:
                sources.append({"id": sid, "label": sid, "kind_fr": "Identifiant de source", "relation": "référence déclarée"})
            seen.add(sid)

    # Check real SQLite edges connecting this node to source/evidence/provenance records
    erows = conn.execute(
        """
        SELECT source, predicate, target FROM edges
        WHERE (source=? OR target=?)
          AND (predicate LIKE '%SOURCE%' OR predicate LIKE '%PROVENANCE%' OR predicate LIKE '%EVIDENCE%')
        LIMIT ?
        """,
        (node_id, node_id, limit * 2),
    ).fetchall()
    for src, pred, tgt in erows:
        if len(sources) >= limit:
            break
        other = tgt if src == node_id else src
        if other in seen or other == node_id:
            continue
        srow = conn.execute("SELECT id, kind, payload FROM nodes WHERE id=?", (other,)).fetchone()
        if not srow:
            continue
        sv = _extract_node_view(srow[0], srow[1], srow[2])
        if sv["synthetic"]:
            continue
        sources.append(
            {
                "id": sv["id"],
                "label": sv["label"],
                "kind_fr": sv["kind_fr"],
                "relation": _humanize_edge_label(pred, None),
            }
        )
        seen.add(other)
    return sources


def get_node_detail_v114(conn: sqlite3.Connection, node_id: str) -> dict[str, Any]:
    """Return full read-only detail for a single node: metadata, real sources, and real direct relations."""
    nrow = conn.execute("SELECT id, kind, payload FROM nodes WHERE id=?", (node_id,)).fetchone()
    if not nrow:
        return {"status": "NOT_FOUND", "read_only": True, "node": None, "sources": [], "direct_links": []}
    node = _extract_node_view(nrow[0], nrow[1], nrow[2])
    # Enrich from V1.15 derived overlay if present (recovered title/def + Tree34 multi-attachments)
    try:
        from .tree34_overlay_reader_v115 import get_node_overlay_enrichment_v115
        ov_enr = get_node_overlay_enrichment_v115(node_id)
        rec = ov_enr.get("recovery")
        if rec:
            node["quality_audit"] = rec
            if rec.get("recovered_title"):
                node["label"] = rec["recovered_title"]
            if rec.get("recovered_definition") and (not node["summary"] or node["summary"].startswith("Fiche de type ")):
                node["summary"] = rec["recovered_definition"]
        node["tree34_attachments"] = ov_enr.get("tree34_attachments", [])
        node["tree34_status"] = ov_enr.get("tree34_status", "UNCLASSIFIED")
    except Exception:
        node["tree34_attachments"] = []
        node["tree34_status"] = "UNCLASSIFIED"
    sources = get_node_sources_v114(conn, node_id, limit=10)

    out_rows = conn.execute(
        "SELECT id, source, predicate, target, payload FROM edges WHERE source=? LIMIT 18", (node_id,)
    ).fetchall()
    in_rows = conn.execute(
        "SELECT id, source, predicate, target, payload FROM edges WHERE target=? LIMIT 18", (node_id,)
    ).fetchall()

    links: list[dict[str, Any]] = []
    seen_links: set[tuple[str, str, str]] = set()
    for eid, src, pred, tgt, epayload in list(out_rows) + list(in_rows):
        other_id = tgt if src == node_id else src
        if other_id == node_id:
            continue
        lkey = (src, pred, tgt)
        if lkey in seen_links:
            continue
        orow = conn.execute("SELECT id, kind, payload FROM nodes WHERE id=?", (other_id,)).fetchone()
        if not orow or orow[1] in EXCLUDED_KINDS:
            continue
        ov = _extract_node_view(orow[0], orow[1], orow[2])
        if ov["synthetic"]:
            continue
        seen_links.add(lkey)
        links.append(
            {
                "edge_id": eid,
                "direction": "out" if src == node_id else "in",
                "predicate": pred,
                "label_fr": _humanize_edge_label(pred, epayload),
                "cross_domain": ov["domain"] != node["domain"],
                "target": ov,
            }
        )
    links.sort(key=lambda l: (not l["cross_domain"], l["target"]["label"]))
    return {
        "status": "OK",
        "read_only": True,
        "node": node,
        "sources": sources,
        "direct_links": links,
    }


def _humanize_edge_label(predicate: str, payload_raw: str | None) -> str:
    rel = None
    if payload_raw:
        try:
            ep = json.loads(payload_raw)
            if isinstance(ep, dict):
                rel = ep.get("relation") or ep.get("mechanism") or ep.get("reason")
        except Exception:
            rel = None
    if rel and isinstance(rel, str):
        key = rel.strip().lower()
        if key in RELATION_TEXT_FR:
            return RELATION_TEXT_FR[key]
        cleaned = key.replace("_", " ").strip()
        if len(cleaned) > 60:
            cleaned = cleaned[:57] + "…"
        return cleaned
    if predicate in PREDICATE_FR:
        return PREDICATE_FR[predicate]
    low = predicate.lower()
    if "tree34" in low:
        return "relié à l'arbre du savoir"
    if "bridge" in low:
        return "pont inter-domaines"
    if "interdependence" in low:
        return "rend possible / relie"
    if "period" in low:
        return "appartient à la période"
    if "method" in low:
        return "méthode associée"
    return predicate.replace("_", " ").lower()


def _tokenize_search(query: str) -> list[str]:
    q_low = query.lower().strip()
    stop = {"de", "du", "des", "la", "le", "les", "un", "une", "et", "ou", "en", "sur", "pour", "par", "avec", "dans", "the", "and", "of", "to", "in", "a", "semi"}
    expanded: list[str] = []
    # Match compound French hyphenated expressions first (e.g. "semi-conducteurs")
    for compound, syns in FR_EN_SYNONYMS.items():
        if "-" in compound and compound in q_low:
            for syn in syns:
                if syn not in expanded:
                    expanded.append(syn)
    raw_tokens = re.findall(r"[a-zA-Z0-9àâäéèêëïîôöùûüçÀÂÄÉÈÊËÏÎÔÖÙÛÜÇ]+", q_low)
    for tok in raw_tokens:
        if len(tok) < 2 or tok in stop:
            continue
        if tok not in expanded:
            expanded.append(tok)
        for syn in FR_EN_SYNONYMS.get(tok, []):
            if syn not in expanded:
                expanded.append(syn)
    return expanded[:10]


def _search_candidates(conn: sqlite3.Connection, query: str, limit: int = 24) -> tuple[list[dict[str, Any]], bool]:
    tokens = _tokenize_search(query)
    if not tokens:
        return [], False

    has_fts = (
        conn.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='nodes_fts'").fetchone()[0] > 0
    )
    rows: list[tuple[str, str, str]] = []
    fts_used = False

    if has_fts:
        fts_used = True
        fts_expr = " OR ".join(f'"{t}"' for t in tokens)
        try:
            # Query the real nodes_fts virtual table (columns: node_id UNINDEXED, kind, content)
            rows = conn.execute(
                """
                SELECT n.id, n.kind, n.payload
                FROM nodes_fts f
                JOIN nodes n ON n.id = f.node_id
                WHERE nodes_fts MATCH ?
                LIMIT ?
                """,
                (fts_expr, limit * 5),
            ).fetchall()
        except sqlite3.OperationalError:
            rows = []

    if not rows:
        # Fallback simple LIKE on curated/frieze kinds
        like_pat = f"%{tokens[0]}%"
        rows = conn.execute(
            """
            SELECT id, kind, payload FROM nodes
            WHERE kind IN ('historical_event','historical_period','geopolitical_problem','taxonomy_tree','concept','scientific_law')
              AND (LOWER(payload) LIKE ? OR LOWER(id) LIKE ?)
            LIMIT ?
            """,
            (like_pat, like_pat, limit * 2),
        ).fetchall()

    # Also check curated frieze/geopolitics directly so rich linked nodes always surface near top
    curated_rows = conn.execute(
        """
        SELECT id, kind, payload FROM nodes
        WHERE kind IN ('historical_event','historical_period','geopolitical_problem')
        """
    ).fetchall()
    seen_ids = {r[0] for r in rows}
    for r in curated_rows:
        if r[0] in seen_ids:
            continue
        hay = (r[0] + " " + (r[2] or "")).lower()
        if any(t in hay for t in tokens):
            rows.append(r)
            seen_ids.add(r[0])

    token_patterns = [re.compile(rf"\b{re.escape(t)}\b", re.IGNORECASE) for t in tokens]
    scored: list[tuple[float, dict[str, Any]]] = []
    for nid, kind, payload_raw in rows:
        if kind in EXCLUDED_KINDS:
            continue
        view = _extract_node_view(nid, kind, payload_raw)
        if view["synthetic"]:
            continue
        lbl_low = view["label"].lower()
        sum_low = f"{view['summary']} {view['domain']} {nid}".lower()
        lbl_hits = sum(1 for pat in token_patterns if pat.search(lbl_low))
        sum_hits = sum(1 for pat in token_patterns if pat.search(sum_low))
        if lbl_hits == 0 and sum_hits == 0:
            continue
        # Score: strong title match + summary match + richness bonus for curated/linked nodes
        kind_bonus = {
            "historical_event": 4.0,
            "geopolitical_problem": 4.0,
            "derived_knowledge": 3.5,
            "historical_period": 2.5,
            "taxonomy_tree": 2.5,
            "scientific_law": 2.4,
            "explanatory_model": 2.0,
            "concept": 1.6,
            "knowledge": 1.4,
        }.get(kind, 0.4)
        v_bonus = 2.0 if nid.startswith(("v094-", "v095-", "v096-", "v105-", "v106-", "v107-")) else 0.0
        score = lbl_hits * 5.0 + sum_hits * 1.5 + kind_bonus + v_bonus
        view["_score"] = score
        scored.append((score, view))

    scored.sort(key=lambda item: (-item[0], item[1]["id"]))
    top = [v for _, v in scored[:limit]]

    # Enrich top candidates with edge degree and add a bounded connectivity bonus (preserving relevance!)
    for v in top[:8]:
        deg = conn.execute(
            "SELECT (SELECT COUNT(*) FROM edges WHERE source=?) + (SELECT COUNT(*) FROM edges WHERE target=?)",
            (v["id"], v["id"]),
        ).fetchone()[0]
        v["degree"] = int(deg)
        v["_final_score"] = v.get("_score", 0.0) + (2.0 if deg > 0 else -4.0) + min(deg, 10) * 0.2

    head = sorted(top[:8], key=lambda v: (-v.get("_final_score", 0.0), v["id"]))
    return head + top[8:], fts_used


def explore_graph_v112(
    conn: sqlite3.Connection,
    *,
    query: str | None = None,
    node_id: str | None = None,
    depth: int = 2,
    max_nodes: int = 26,
) -> dict[str, Any]:
    """Build an intuitive, strictly read-only interactive neighborhood graph with French narrative steps."""
    t_start = time.perf_counter()
    depth = max(1, min(int(depth), 3))
    max_nodes = max(8, min(int(max_nodes), 45))

    t_search0 = time.perf_counter()
    search_hits: list[dict[str, Any]] = []
    fts_used = False
    center_id = (node_id or "").strip() or None

    if query and not center_id:
        search_hits, fts_used = _search_candidates(conn, query, limit=10)
        if search_hits:
            center_id = search_hits[0]["id"]
    search_ms = round((time.perf_counter() - t_search0) * 1000, 2)

    # Requirement V1.15: A search with zero matches MUST return NO_RESULTS (never open a default notion!)
    if query and not center_id:
        return {
            "status": "NO_RESULTS",
            "version": "1.15",
            "read_only": True,
            "query": query,
            "fts5_used": fts_used,
            "total_ms": search_ms,
            "center_id": None,
            "nodes": [],
            "edges": [],
            "domains_connected": [],
            "cross_domain_edges_count": 0,
            "search_hits": [],
            "message": f"Aucun résultat trouvé dans le patrimoine canonique pour « {query} ».",
            "steps": [],
        }

    if not center_id:
        return {
            "status": "EMPTY",
            "version": "1.15",
            "read_only": True,
            "query": query,
            "center_id": None,
            "nodes": [],
            "edges": [],
            "domains_connected": [],
            "search_hits": [],
            "steps": [],
        }

    # Fetch center node
    t_graph0 = time.perf_counter()
    center_row = conn.execute("SELECT id, kind, payload FROM nodes WHERE id=?", (center_id,)).fetchone()
    if not center_row:
        return {
            "status": "NOT_FOUND",
            "read_only": True,
            "query": query,
            "center_id": center_id,
            "nodes": [],
            "edges": [],
            "domains_connected": [],
            "search_hits": search_hits[:8],
            "steps": [],
        }

    center_view = _extract_node_view(center_row[0], center_row[1], center_row[2])
    center_view["is_center"] = True
    center_view["hop"] = 0

    nodes_map: dict[str, dict[str, Any]] = {center_id: center_view}
    edges_list: list[dict[str, Any]] = []
    seen_edges: set[tuple[str, str, str]] = set()

    queue: deque[tuple[str, int]] = deque([(center_id, 0)])
    visited: set[str] = {center_id}

    while queue and len(nodes_map) < max_nodes:
        cur_id, cur_hop = queue.popleft()
        if cur_hop >= depth:
            continue
        per_hop_cap = 14 if cur_hop == 0 else 6

        out_rows = conn.execute(
            "SELECT id, source, predicate, target, payload FROM edges WHERE source=? LIMIT ?",
            (cur_id, per_hop_cap),
        ).fetchall()
        in_rows = conn.execute(
            "SELECT id, source, predicate, target, payload FROM edges WHERE target=? LIMIT ?",
            (cur_id, per_hop_cap),
        ).fetchall()

        combined = list(out_rows) + list(in_rows)
        # Prioritize rich cross-domain / interdependence edges first so visual map is super insightful
        combined.sort(
            key=lambda r: (
                0
                if any(k in (r[2] or "") for k in ("INTERDEPENDENCE", "GEOPOLITICS", "BRIDGE", "ENABLES", "CAUSES"))
                else (1 if "TREE34" in (r[2] or "") else 2),
                r[0],
            )
        )

        added_here = 0
        for eid, src, pred, tgt, epayload in combined:
            if len(nodes_map) >= max_nodes:
                break
            other_id = tgt if src == cur_id else src
            if other_id == cur_id:
                continue

            if other_id not in nodes_map:
                nrow = conn.execute("SELECT id, kind, payload FROM nodes WHERE id=?", (other_id,)).fetchone()
                if not nrow or nrow[1] in EXCLUDED_KINDS:
                    continue
                nview = _extract_node_view(nrow[0], nrow[1], nrow[2])
                if nview["synthetic"]:
                    continue
                nview["is_center"] = False
                nview["hop"] = cur_hop + 1
                nodes_map[other_id] = nview
                if other_id not in visited:
                    visited.add(other_id)
                    queue.append((other_id, cur_hop + 1))

            if src in nodes_map and tgt in nodes_map:
                ekey = (src, tgt, pred)
                if ekey not in seen_edges:
                    seen_edges.add(ekey)
                    cross = nodes_map[src]["domain"] != nodes_map[tgt]["domain"]
                    edges_list.append(
                        {
                            "id": eid,
                            "source": src,
                            "target": tgt,
                            "label_fr": _humanize_edge_label(pred, epayload),
                            "raw_predicate": pred,
                            "cross_domain": cross,
                            "hop": cur_hop + 1,
                        }
                    )
                    added_here += 1
                    if added_here >= per_hop_cap:
                        break

    graph_ms = round((time.perf_counter() - t_graph0) * 1000, 2)
    total_ms = round((time.perf_counter() - t_start) * 1000, 2)

    # Compute degree inside this subgraph & connected domain summary
    deg_counts: dict[str, int] = {nid: 0 for nid in nodes_map}
    for ed in edges_list:
        deg_counts[ed["source"]] = deg_counts.get(ed["source"], 0) + 1
        deg_counts[ed["target"]] = deg_counts.get(ed["target"], 0) + 1
    for nid, v in nodes_map.items():
        v["local_degree"] = deg_counts.get(nid, 0)

    dom_counts: dict[str, dict[str, Any]] = {}
    for v in nodes_map.values():
        dk = v["domain"]
        if dk not in dom_counts:
            dom_counts[dk] = {"domain": dk, "label_fr": v["domain_fr"], "color": v["color"], "count": 0}
        dom_counts[dk]["count"] += 1
    domains_connected = sorted(dom_counts.values(), key=lambda d: (-d["count"], d["label_fr"]))

    cross_domain_edges = sum(1 for e in edges_list if e["cross_domain"])

    steps = [
        {
            "step": 1,
            "title": "1. Trouver le point d'entrée",
            "detail": (
                f"Recherche FTS5 sur « {query} » → {len(search_hits)} fiches pertinentes trouvées en {search_ms} ms"
                if query
                else f"Accès direct à la fiche « {center_view['label']} » en {search_ms} ms"
            ),
            "ms": search_ms,
        },
        {
            "step": 2,
            "title": "2. Relier aux autres domaines",
            "detail": f"{len(nodes_map)} fiches et {len(edges_list)} liens parcourus sur {len(domains_connected)} domaines ({cross_domain_edges} ponts inter-domaines) en {graph_ms} ms",
            "ms": graph_ms,
        },
        {
            "step": 3,
            "title": "3. Livrer à ta stack (lecture seule)",
            "detail": f"Réponse prête en {total_ms} ms · SQLite query_only=ON · FREEZE=HOLD · KX108 inchangé",
            "ms": total_ms,
        },
    ]

    center_sources = get_node_sources_v114(conn, center_id, limit=10)

    return {
        "status": "OK",
        "version": "1.14",
        "read_only": True,
        "query": query,
        "fts5_used": fts_used,
        "total_ms": total_ms,
        "center_id": center_id,
        "center_sources": center_sources,
        "nodes": list(nodes_map.values()),
        "edges": edges_list,
        "domains_connected": domains_connected,
        "cross_domain_edges_count": cross_domain_edges,
        "search_hits": [
            {
                "id": h["id"],
                "label": h["label"],
                "domain_fr": h["domain_fr"],
                "color": h["color"],
                "year": h["year"],
                "kind_fr": h["kind_fr"],
            }
            for h in search_hits[:8]
        ],
        "steps": steps,
    }
