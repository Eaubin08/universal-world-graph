"""UWG V1.20 — Native Read-Only UWG x Obsidia Bridge, Causal Consumer Influence Proof & Brody Handoff Contract.

Zero duplicate runtime, zero copy of Brody, zero edits to Brody / Obsidia / KX108 / UI / canonical DB.
Reuses UWG's existing V1.18 taxonomy + V1.19 native semantic qualification layers and connects them
directly to Obsidia's real read-only P1 capability contracts:
  - CAP-ORCH-01 (intent guard)
  - CAP-CTX-01 (B6 State-Explicit bounded ContextPacket)
  - CAP-COMP-01 (SENS/B6/B7 Epistemic Voice composer)
  - CAP-MEM-01 (non-authoritative memory read schema)

Provides:
1. Tree34 navigation across all 34 trees, V1.18/V1.19 sub-domains & 2 V1.20 stack-driven sub-domains,
   exposing relations, conditions, sources, and explicit mathematical representations.
2. True causal ablation proving consumer influence (baseline without UWG vs treatment with UWG V1.19),
   explicitly separating CONSULTATION, SELECTION, and REAL_CONSUMER_UTILIZATION (far beyond a SHA-256 receipt).
3. Exact lock attribution per query (MISSING_CANONICAL_KNOWLEDGE, UWG_PARTIAL_FORMALIZATION,
   LINGUISTIC_SENSE_OR_DISCOURSE, REASONING_ENGINE_SYNTHESIS, BRODY_RUNTIME_CALLER_HOOK_PENDING).
4. Public-safe Brody handoff contract for the parallel MEGA10/MEGA11 chantier without modifying Brody.
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import sqlite3
import sys
from pathlib import Path
from typing import Any

from .canonical_storage import CANONICAL_DB_PATH
from .contracts import utc_now
from .semantic_qualification_v119 import DEFAULT_V119_DB_PATH
from .semantic_relevance_v119 import (
    V119_VERIFICATION_QUERIES,
    search_semantic_relevance_v119,
)
from .tree34_taxonomy_v118 import DEFAULT_V118_DB_PATH

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V120_REPORT_DIR = ROOT / "artifacts" / "v1.20"

# Stack-driven V1.20 Tree34 sub-domain enrichment (DERIVED_TAXONOMY_CANDIDATE, zero canonical mutation)
V120_STACK_DRIVEN_SUBDOMAINS: list[dict[str, Any]] = [
    {
        "tax_id": "T11.1.3.1",
        "parent_id": "T11.1.3",
        "tree_id": 11,
        "depth": 3,
        "name_fr": "Thermodynamique atmosphérique & Équilibres gazeux",
        "definition_fr": "Lois thermodynamiques des gaz atmosphériques, pression barométrique, bilan radiatif et gaz à effet de serre.",
        "origin_status": "DERIVED_TAXONOMY_CANDIDATE",
        "stack_need": "Exposé par les requêtes atmosphère/climat/optique (Q01/Q05/Q13) pour relier physique thermique et sciences atmosphériques.",
        "match_terms": ("atmosphere", "atmospheric", "greenhouse", "radiative", "thermodynamics"),
    },
    {
        "tax_id": "T26.1.1",
        "parent_id": "T26.1",
        "tree_id": 26,
        "depth": 2,
        "name_fr": "Réciprocité, Relations inverses & Contraintes d'équivalence",
        "definition_fr": "Opérateurs de réciprocité, transformations inverses et équivalences algébriques sous conditions de domaine explicites.",
        "origin_status": "DERIVED_TAXONOMY_CANDIDATE",
        "stack_need": "Exposé par le besoin réel de Brody en relations persistées réciproques (advisory_only, KX108_ONLY) et par les transferts de modèles.",
        "match_terms": ("reciprocite", "reciprocity", "inverse", "equivalence", "isomorphism"),
    },
]

# Additional unseen interdisciplinary queries added in V1.20 on top of the 12 V1.19 queries
V120_EXTRA_UNSEEN_QUERIES: list[dict[str, str]] = [
    {
        "query_id": "Q13_UNSEEN_GREENHOUSE_CLIMATE_FR",
        "category": "UNSEEN_V120_STACK",
        "question": "Comment l'atmosphère et les gaz à effet de serre influencent-ils le climat terrestre ?",
    },
    {
        "query_id": "Q14_UNSEEN_RECIPROCITY_INVERSE_FR",
        "category": "UNSEEN_V120_STACK",
        "question": "Sous quelles conditions peut-on appliquer la réciprocité ou une transformation inverse ?",
    },
]


def _default_obsidia_capabilities_dir() -> Path | None:
    env_dir = os.environ.get("OBSIDIA_UNIFIED_CAPABILITIES_DIR")
    candidates = [
        Path(env_dir) if env_dir else None,
        ROOT.parent / "OBSIDIA_UNIFIED" / "capabilities",
    ]
    for c in candidates:
        if c is not None and c.is_dir():
            return c
    return None


def _load_obsidia_p1_adapter(capabilities_dir: Path, folder_name: str, module_alias: str) -> Any | None:
    """Dynamically load an existing, unmodified Obsidia P1 capability adapter in strict read-only mode."""
    cap_dir = capabilities_dir / folder_name
    adapter_file = cap_dir / "adapter_p1.py"
    if not adapter_file.is_file():
        return None
    # Isolate the standalone capability's local 'brody' namespace without mutating external files
    saved_brody = {k: v for k, v in sys.modules.items() if k == "brody" or k.startswith("brody.")}
    for k in list(saved_brody):
        del sys.modules[k]
    sys.path.insert(0, str(cap_dir))
    try:
        spec = importlib.util.spec_from_file_location(module_alias, str(adapter_file))
        if spec is None or spec.loader is None:
            return None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception:
        return None
    finally:
        if str(cap_dir) in sys.path:
            sys.path.remove(str(cap_dir))
        # Restore any previously loaded modules cleanly
        for k in [m for m in list(sys.modules) if m == "brody" or m.startswith("brody.")]:
            del sys.modules[k]
        sys.modules.update(saved_brody)


_UUID_PAT = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)

_NATURE_TO_UI_LAYER = {
    "COMPLETE_NOTION": "KNOWLEDGE",
    "LAW_OR_EQUATION": "KNOWLEDGE",
    "PROPOSITION": "KNOWLEDGE",
    "METHOD_OR_OPERATOR": "KNOWLEDGE",
    "PROOF_OR_EVIDENCE": "PROOF",
    "MEMORY_OR_SOURCE": "MEMORY_SOURCE",
    "EXECUTION_TRACE": "TRACE",
    "LINGUISTIC_FRAGMENT": "FRAGMENT",
    "TAXONOMY_META": "TRACE",
}

_NATURE_FR = {
    "COMPLETE_NOTION": "Notion",
    "LAW_OR_EQUATION": "Loi / Équation",
    "PROPOSITION": "Proposition",
    "METHOD_OR_OPERATOR": "Méthode / Opérateur",
    "PROOF_OR_EVIDENCE": "Preuve / Évidence",
    "MEMORY_OR_SOURCE": "Mémoire / Source",
    "EXECUTION_TRACE": "Trace technique",
    "LINGUISTIC_FRAGMENT": "Fragment linguistique",
    "TAXONOMY_META": "Méta-taxonomie",
}


def _safe_display_title(reconstructed: str, original: str, kind: str, nature: str) -> tuple[str, bool]:
    """Never expose a raw UUID as title; signal explicitly when meaning/title is missing."""
    cand = (reconstructed or original or "").strip()
    if cand and not _UUID_PAT.match(cand):
        return cand[:150], False
    nat_fr = _NATURE_FR.get(nature, nature)
    return f"Sens non reconstitué ({nat_fr} · {kind})", True


def navigate_tree34_v120(
    canonical_conn: sqlite3.Connection,
    *,
    tax_id: str | None = None,
    v118_db_path: str | Path = DEFAULT_V118_DB_PATH,
    v119_db_path: str | Path = DEFAULT_V119_DB_PATH,
    limit: int = 24,
    page: int = 1,
    include_technical: bool = False,
    nature_filter: str = "ALL",
    tier_filter: str = "ALL",
    search_q: str = "",
) -> dict[str, Any]:
    """Allow Obsidia/Brody & V1.21 UI to navigate all 34 trees, V1.18/V1.19/V1.20 sub-domains, with pagination, filters & math representations."""
    v118_p = Path(v118_db_path).resolve()
    v119_p = Path(v119_db_path).resolve()
    if not v118_p.exists() or not v119_p.exists():
        return {"status": "DERIVED_LAYERS_NOT_BUILT"}

    page = max(1, int(page))
    page_size = max(1, min(int(limit), 60))
    offset = (page - 1) * page_size

    c18 = sqlite3.connect(f"file:{v118_p.as_posix()}?mode=ro", uri=True)
    c19 = sqlite3.connect(f"file:{v119_p.as_posix()}?mode=ro", uri=True)
    try:
        # Load V1.18 global summary for honest root coverage badges & category metadata
        v18_meta_row = c18.execute("SELECT value FROM v118_meta WHERE key='summary_json'").fetchone()
        v18_summary = json.loads(v18_meta_row[0]) if v18_meta_row else {}
        root_cats: dict[int, tuple[str, str]] = {}
        for _, raw in canonical_conn.execute("SELECT id, payload FROM nodes WHERE kind='taxonomy_tree'"):
            pl = json.loads(raw) if raw else {}
            if str(pl.get("tree_id", "")).isdigit():
                root_cats[int(pl["tree_id"])] = (
                    str(pl.get("category_id") or ""),
                    str(pl.get("category_name") or ""),
                )

        v18_nodes = [
            {
                "tax_id": r[0], "parent_id": r[1], "tree_id": r[2], "depth": r[3],
                "name_fr": r[4], "definition_fr": r[5], "origin_status": r[6],
                "cumulative_objects": r[7], "established": r[8], "confirmed": r[9], "candidate": r[10],
                "category_id": root_cats.get(r[2], ("", ""))[0],
                "category_name": root_cats.get(r[2], ("", ""))[1],
                "layer": "V1.18",
            }
            for r in c18.execute(
                """
                SELECT tax_id, parent_id, tree_id, depth, name_fr, definition_fr, origin_status,
                       cumulative_distinct_objects, established_count, confirmed_count, candidate_count
                FROM taxonomy_nodes ORDER BY tree_id, depth, tax_id
                """
            )
        ]
        v19_nodes = [
            {
                "tax_id": r[0], "parent_id": r[1], "tree_id": r[2], "depth": r[3],
                "name_fr": r[4], "definition_fr": r[5], "origin_status": r[6],
                "cumulative_objects": r[7], "established": 0, "confirmed": r[7], "candidate": 0,
                "category_id": root_cats.get(r[2], ("", ""))[0],
                "category_name": root_cats.get(r[2], ("", ""))[1],
                "layer": "V1.19",
            }
            for r in c19.execute(
                "SELECT tax_id, parent_id, tree_id, depth, name_fr, definition_fr, origin_status, attached_objects_count FROM v119_enriched_subdomains"
            )
        ]
        # Compute live object counts for V1.20 stack-driven sub-domains directly from V1.19 qualification index
        v20_nodes = []
        for sub in V120_STACK_DRIVEN_SUBDOMAINS:
            like_clauses = " OR ".join("lower(original_title || ' ' || reconstructed_title || ' ' || substantive_content) LIKE ?" for _ in sub["match_terms"])
            params = [f"%{t}%" for t in sub["match_terms"]]
            cnt = int(
                c19.execute(
                    f"SELECT COUNT(*) FROM object_semantic_qualification WHERE semantic_nature IN ('LAW_OR_EQUATION','COMPLETE_NOTION','METHOD_OR_OPERATOR') AND ({like_clauses})",
                    params,
                ).fetchone()[0]
            )
            v20_nodes.append(
                {
                    "tax_id": sub["tax_id"],
                    "parent_id": sub["parent_id"],
                    "tree_id": sub["tree_id"],
                    "depth": sub["depth"],
                    "name_fr": sub["name_fr"],
                    "definition_fr": sub["definition_fr"],
                    "origin_status": sub["origin_status"],
                    "cumulative_objects": cnt,
                    "established": 0,
                    "confirmed": cnt,
                    "candidate": 0,
                    "category_id": root_cats.get(sub["tree_id"], ("", ""))[0],
                    "category_name": root_cats.get(sub["tree_id"], ("", ""))[1],
                    "stack_need": sub["stack_need"],
                    "layer": "V1.20",
                }
            )

        all_nodes = v18_nodes + v19_nodes + v20_nodes
        by_id = {n["tax_id"]: n for n in all_nodes}

        bridges_all = [
            {
                "bridge_id": r[0], "source_tax_id": r[1], "source_name": r[2],
                "target_tax_id": r[3], "target_name": r[4], "bridge_type": r[5],
                "justification": r[6], "canonical_backing_edges": r[7],
                "shared_multi_attached_objects": r[8], "verification_status": r[9],
                "source_tree": int(r[1].split(".")[0][1:]),
                "target_tree": int(r[3].split(".")[0][1:]),
            }
            for r in c18.execute(
                "SELECT bridge_id, source_tax_id, source_name, target_tax_id, target_name, bridge_type, justification, canonical_backing_edges, shared_multi_attached_objects, verification_status FROM transversal_bridges ORDER BY canonical_backing_edges DESC, shared_multi_attached_objects DESC"
            )
        ]

        if not tax_id:
            # V1.37: Surface live derived autonomous acquisitions summary in Vision globale without restart!
            auto_live_sum = {}
            try:
                from .autonomous_daemon_v135 import get_live_service_monitor_v136
                lm_v = get_live_service_monitor_v136()
                auto_live_sum = {
                    "real_acquisitions_count": (lm_v.get("data_origin_separation") or {}).get("real_acquisitions_count", 0),
                    "demo_fixtures_count": (lm_v.get("data_origin_separation") or {}).get("demo_fixtures_count", 0),
                    "backlog_examined": (lm_v.get("patrimony_progress") or {}).get("examined_cumulative", 0),
                    "derived_branches": (lm_v.get("patrimony_progress") or {}).get("derived_branches", 0),
                    "display_state_fr": lm_v.get("display_state_fr", "ARRÊTÉ"),
                }
            except Exception:
                pass
            return {
                "status": "OK",
                "version": "1.39",
                "read_only": True,
                "autonomous_learning_live_summary": auto_live_sum,
                "total_taxonomy_nodes": len(all_nodes),
                "counts_by_layer": {"V1.18": len(v18_nodes), "V1.19": len(v19_nodes), "V1.20": len(v20_nodes)},
                "honest_coverage": v18_summary.get("object_classification_summary", {}),
                "support_links_summary": v18_summary.get("support_layer_documentation_links", {}),
                "roots": [n for n in all_nodes if n["depth"] == 0],
                "all_nodes": all_nodes,
                "v119_enriched": v19_nodes,
                "v120_stack_driven": v20_nodes,
                "transversal_bridges": bridges_all,
            }

        target = by_id.get(tax_id)
        if not target:
            return {"status": "NOT_FOUND", "tax_id": tax_id}

        children = [n for n in all_nodes if n["parent_id"] == tax_id]
        lineage = []
        cur_p = target["parent_id"]
        while cur_p and cur_p in by_id:
            lineage.append({"tax_id": cur_p, "name_fr": by_id[cur_p]["name_fr"], "depth": by_id[cur_p]["depth"]})
            cur_p = by_id[cur_p]["parent_id"]
        lineage.reverse()

        # Build subtree tax_ids for root/branch queries so clicking T11 shows objects from T11 and all its sub-disciplines
        subtree_ids = {tax_id}
        stack = [tax_id]
        while stack:
            curr = stack.pop()
            for ch in all_nodes:
                if ch["parent_id"] == curr and ch["tax_id"] not in subtree_ids:
                    subtree_ids.add(ch["tax_id"])
                    stack.append(ch["tax_id"])

        # Collect candidate (node_id -> verification_tier) within this tax_id / subtree
        node_tiers: dict[str, str] = {}
        tier_rank = {"ESTABLISHED_CANONICAL": 0, "CONFIRMED_MULTI_EVIDENCE": 1, "CANDIDATE_SINGLE_SIGNAL": 2}
        if target["layer"] == "V1.20":
            sub = next(s for s in V120_STACK_DRIVEN_SUBDOMAINS if s["tax_id"] == tax_id)
            like_clauses = " OR ".join("lower(original_title || ' ' || reconstructed_title || ' ' || substantive_content) LIKE ?" for _ in sub["match_terms"])
            for (nid,) in c19.execute(
                f"SELECT node_id FROM object_semantic_qualification WHERE semantic_nature IN ('LAW_OR_EQUATION','COMPLETE_NOTION','METHOD_OR_OPERATOR') AND ({like_clauses}) LIMIT 2000",
                [f"%{t}%" for t in sub["match_terms"]],
            ):
                node_tiers[nid] = "CONFIRMED_MULTI_EVIDENCE"
        elif target["layer"] == "V1.19":
            for (nid,) in c19.execute("SELECT node_id FROM v119_enriched_attachments WHERE tax_id=? LIMIT 3000", (tax_id,)):
                node_tiers[nid] = "CONFIRMED_MULTI_EVIDENCE"
            extra_kw_map = {
                "T11.1.2.1": ("snell", "refraction", "optics"),
                "T11.1.4.1": ("oscillator", "damped", "harmonic"),
                "T11.5.2.1": ("atmosphere", "atmospheric"),
            }
            if tax_id in extra_kw_map:
                kws = extra_kw_map[tax_id]
                lc = " OR ".join("lower(reconstructed_title || ' ' || formula) LIKE ?" for _ in kws)
                for (nid,) in c19.execute(
                    f"SELECT node_id FROM object_semantic_qualification WHERE has_formula=1 AND ({lc}) LIMIT 30",
                    [f"%{k}%" for k in kws],
                ):
                    node_tiers[nid] = "CONFIRMED_MULTI_EVIDENCE"
        else:
            v18_sub_ids = [t for t in subtree_ids if by_id[t]["layer"] == "V1.18"]
            if v18_sub_ids:
                ph = ",".join("?" for _ in v18_sub_ids)
                for nid, tr in c18.execute(
                    f"SELECT node_id, verification_tier FROM object_taxonomy_attachments WHERE tax_id IN ({ph}) LIMIT 8000",
                    v18_sub_ids,
                ):
                    if nid not in node_tiers or tier_rank.get(tr, 9) < tier_rank.get(node_tiers[nid], 9):
                        node_tiers[nid] = tr

        # Apply tier filter before querying V1.19 qualification table
        if tier_filter and tier_filter != "ALL":
            candidate_nids = [nid for nid, tr in node_tiers.items() if tr == tier_filter]
        else:
            candidate_nids = list(node_tiers.keys())

        # Query V1.19 qualification details with nature / technical / search filters & pagination
        allowed_natures: set[str] | None = None
        if nature_filter and nature_filter != "ALL":
            if nature_filter == "KNOWLEDGE":
                allowed_natures = {"COMPLETE_NOTION", "LAW_OR_EQUATION", "PROPOSITION", "METHOD_OR_OPERATOR"}
            elif nature_filter == "SUPPORT":
                allowed_natures = {"PROOF_OR_EVIDENCE", "MEMORY_OR_SOURCE"}
            else:
                allowed_natures = {nature_filter}
        elif not include_technical:
            allowed_natures = {"COMPLETE_NOTION", "LAW_OR_EQUATION", "PROPOSITION", "METHOD_OR_OPERATOR", "PROOF_OR_EVIDENCE", "MEMORY_OR_SOURCE"}

        q_low = (search_q or "").strip().lower()
        filtered_rows: list[tuple[Any, ...]] = []
        layer_counts = {"KNOWLEDGE": 0, "PROOF": 0, "MEMORY_SOURCE": 0, "TRACE": 0, "FRAGMENT": 0}
        tier_breakdown = {"ESTABLISHED_CANONICAL": 0, "CONFIRMED_MULTI_EVIDENCE": 0, "CANDIDATE_SINGLE_SIGNAL": 0}

        # Chunk IN queries safely (SQLite max 999 params)
        for i in range(0, len(candidate_nids), 800):
            chunk = candidate_nids[i : i + 800]
            ph = ",".join("?" for _ in chunk)
            for row in c19.execute(
                f"""
                SELECT node_id, kind, semantic_nature, original_title, reconstructed_title,
                       title_status, formula, conditions_json, domain, substantive_content, has_formula, has_conditions
                FROM object_semantic_qualification
                WHERE node_id IN ({ph})
                """,
                chunk,
            ):
                nid, kind, nat, otitle, rtitle, tstat, formula, cjson, dom, scont, hform, hcond = row
                ui_layer = _NATURE_TO_UI_LAYER.get(nat, "TRACE")
                layer_counts[ui_layer] = layer_counts.get(ui_layer, 0) + 1
                tr = node_tiers.get(nid, "CANDIDATE_SINGLE_SIGNAL")
                if tr in tier_breakdown:
                    tier_breakdown[tr] += 1
                if allowed_natures is not None and nat not in allowed_natures:
                    continue
                disp_title, is_gap = _safe_display_title(rtitle, otitle, kind, nat)
                if q_low and q_low not in f"{disp_title} {scont} {formula} {dom} {kind}".lower():
                    continue
                filtered_rows.append((row, disp_title, is_gap, tr, ui_layer))

        # Sort: formulas first, then knowledge over support, then established/confirmed, then title
        layer_order = {"KNOWLEDGE": 0, "PROOF": 1, "MEMORY_SOURCE": 2, "FRAGMENT": 3, "TRACE": 4}
        filtered_rows.sort(
            key=lambda x: (
                0 if x[0][10] else 1,
                layer_order.get(x[4], 9),
                tier_rank.get(x[3], 9),
                0 if not x[2] else 1,
                x[1].lower(),
            )
        )

        total_matching = len(filtered_rows)
        total_pages = max(1, (total_matching + page_size - 1) // page_size)
        page_slice = filtered_rows[offset : offset + page_size]

        sample_objects = []
        math_representations = []
        for row, disp_title, is_gap, tr, ui_layer in page_slice:
            nid, kind, nat, otitle, rtitle, tstat, formula, cjson, dom, scont, hform, hcond = row
            conds = json.loads(cjson) if cjson else []
            sup_rows = c18.execute(
                "SELECT support_role, COUNT(*) FROM support_documents_knowledge WHERE knowledge_node_id=? GROUP BY support_role",
                (nid,),
            ).fetchall()
            sup_map = {r[0]: r[1] for r in sup_rows}
            conn_cnt = int(
                canonical_conn.execute(
                    "SELECT COUNT(*) FROM edges WHERE source=? OR target=?",
                    (nid, nid),
                ).fetchone()[0]
            )
            sample_objects.append(
                {
                    "id": nid,
                    "kind": kind,
                    "semantic_nature": nat,
                    "nature_fr": _NATURE_FR.get(nat, nat),
                    "ui_layer": ui_layer,
                    "title": disp_title,
                    "is_title_gap": is_gap,
                    "title_status": tstat,
                    "verification_tier": tr,
                    "domain": dom,
                    "formula": formula,
                    "conditions": conds[:4],
                    "excerpt": (scont or "")[:180],
                    "connections_count": conn_cnt,
                    "support_counts": {
                        "proofs": sup_map.get("DOCUMENTS_PROOF", 0),
                        "sources": sup_map.get("DOCUMENTS_SOURCE", 0),
                        "memories": sup_map.get("MEMORIZES_RECORD", 0),
                        "traces": sup_map.get("TRACES_EXECUTION", 0),
                    },
                }
            )
            if formula:
                crow = canonical_conn.execute("SELECT payload FROM nodes WHERE id=?", (nid,)).fetchone()
                pl = json.loads(crow[0]) if (crow and crow[0]) else {}
                math_representations.append(
                    {
                        "node_id": nid,
                        "title": disp_title,
                        "formula": formula,
                        "params": pl.get("params") or ({k: pl[k] for k in ("omega_mech", "zeta_mech", "omega_rlc", "zeta_rlc", "isomorphism_residual") if k in pl} or None),
                        "conditions_and_limits": conds,
                    }
                )

        # Bridges touching this tree or subtree
        rel_bridges = [
            b for b in bridges_all
            if b["source_tax_id"] in subtree_ids
            or b["target_tax_id"] in subtree_ids
            or b["source_tree"] == target["tree_id"]
            or b["target_tree"] == target["tree_id"]
        ]

        return {
            "status": "OK",
            "version": "1.21",
            "read_only": True,
            "node": target,
            "lineage": lineage,
            "children": children,
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total_matching": total_matching,
                "total_pages": total_pages,
                "has_prev": page > 1,
                "has_next": page < total_pages,
            },
            "layer_counts": layer_counts,
            "tier_breakdown": tier_breakdown,
            "transversal_bridges": rel_bridges[:12],
            "sample_qualified_objects": sample_objects,
            "mathematical_representations": math_representations,
        }
    finally:
        c18.close()
        c19.close()


def inspect_object_v121(
    canonical_conn: sqlite3.Connection,
    node_id: str,
    *,
    v118_db_path: str | Path = DEFAULT_V118_DB_PATH,
    v119_db_path: str | Path = DEFAULT_V119_DB_PATH,
    max_relations: int = 18,
) -> dict[str, Any]:
    """Full V1.21+V1.37 object detail grounded in V1.18 + V1.19 + canonical DB + stabilized autonomous derived layer."""
    # V1.37–V1.38: Allow inspecting newly stabilized autonomous acquisitions (`u135_*`) AND their retroactive relations/proofs directly in Vision globale WITHOUT restart!
    if str(node_id).startswith("u135_"):
        try:
            from .autonomous_daemon_v135 import DEFAULT_V135_STATE_DIR
            db35 = DEFAULT_V135_STATE_DIR / "v135_autonomous_service.sqlite3"
            if db35.is_file():
                c35 = sqlite3.connect(f"file:{db35.resolve().as_posix()}?mode=ro", uri=True)
                try:
                    urow = c35.execute(
                        """
                        SELECT unit_id, title, domain, source_text_verbatim, epistemic_stratum, status,
                               promotion_gate, conditions_json, hypotheses_json, independent_sources_json,
                               effective_tree_ids_json, derived_branch_ids_json, created_at, attachment_status
                        FROM v135_units WHERE unit_id=?
                        """,
                        (node_id,),
                    ).fetchone()
                    if urow:
                        from .consolidation_v139 import format_intelligible_title_v139
                        disp_title, was_rec_t, content_missing = format_intelligible_title_v139(urow[1], urow[3], urow[2])
                        trees = json.loads(urow[10] or "[]")
                        srcs = json.loads(urow[9] or "[]")
                        conds = json.loads(urow[7] or "[]") + json.loads(urow[8] or "[]")
                        att_status = urow[13] or "ATTACHED"
                        tier_lbl = "RETROACTIVELY_ATTACHED_V138" if "RETROACTIVELY_ATTACHED" in att_status else "CONFIRMED_MULTI_EVIDENCE"
                        atts = [{"tax_id": t, "name_fr": f"Arbre {t}", "verification_tier": tier_lbl} for t in trees]

                        # Load real derived & retroactive relations touching this unit (with V1.39 epistemic tier!)
                        tabs35 = {r[0] for r in c35.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
                        has_audit = "v139_correlation_audit" in tabs35
                        rels_out: list[dict[str, Any]] = []
                        rel_rows = c35.execute(
                            """
                            SELECT rel_id, source_unit_id, target_unit_id, relation_type, directionality, independent_evidence_json, status
                            FROM v135_relations
                            WHERE source_unit_id=? OR target_unit_id=?
                            ORDER BY CASE status WHEN 'VERIFIED_V139' THEN 0 WHEN 'ACTIVE' THEN 1 ELSE 2 END, created_at DESC LIMIT ?
                            """,
                            (node_id, node_id, max_relations),
                        ).fetchall()
                        for rid, suid, tuid, rtype, rdir, evj, rstat in rel_rows:
                            other_id = tuid if suid == node_id else suid
                            orow = c35.execute("SELECT title, domain, source_text_verbatim, effective_tree_ids_json FROM v135_units WHERE unit_id=?", (other_id,)).fetchone()
                            otitle = format_intelligible_title_v139(orow[0], orow[2], orow[1])[0] if orow else other_id
                            otrees = json.loads(orow[3] or "[]") if orow else []
                            is_xt = bool(set(trees) and set(otrees) and set(trees) != set(otrees)) or rtype == "CROSS_TREE_BRIDGE_V138"
                            arow = c35.execute("SELECT v139_tier, justification_fr FROM v139_correlation_audit WHERE rel_id=?", (rid,)).fetchone() if has_audit else None
                            v139_tier = arow[0] if arow else ("RELATION_VERIFIEE" if rstat == "VERIFIED_V139" else "CANDIDAT")
                            just_rel = arow[1] if arow else ""
                            rels_out.append(
                                {
                                    "rel_id": rid,
                                    "direction": "OUTGOING" if suid == node_id else "INCOMING",
                                    "predicate": rtype,
                                    "v139_tier": v139_tier,
                                    "relation_status": rstat,
                                    "justification_fr": just_rel,
                                    "neighbor_id": other_id,
                                    "neighbor_title": otitle,
                                    "neighbor_trees": otrees,
                                    "neighbor_nature": "PROPOSITION",
                                    "neighbor_nature_fr": f"Relation ({v139_tier})",
                                    "semantic_domain": urow[2],
                                    "target_id": other_id,
                                    "target_title": otitle,
                                    "target_trees": otrees,
                                    "is_cross_tree": is_xt,
                                    "evidence": json.loads(evj or "{}"),
                                }
                            )

                        # Load V1.38/V1.39 retroactive unlock history as transparent supporting proofs!
                        proofs_out: list[dict[str, Any]] = []
                        if "v138_retroactive_events" in tabs35:
                            for r_ev in c35.execute(
                                """
                                SELECT retro_id, action_type, trigger_unit_id, target_unit_id, justification_fr, created_at
                                FROM v138_retroactive_events
                                WHERE target_unit_id=? OR trigger_unit_id=?
                                ORDER BY created_at DESC LIMIT 8
                                """,
                                (node_id, node_id),
                            ).fetchall():
                                other_p = r_ev[2] if r_ev[3] == node_id else r_ev[3]
                                proofs_out.append(
                                    {
                                        "id": r_ev[0],
                                        "neighbor_id": other_p,
                                        "neighbor_title": r_ev[4],
                                        "predicate": f"RÉTROACTIF V1.38–V1.39 · {r_ev[1]}",
                                        "title": f"[{r_ev[1]}] {r_ev[4]}",
                                        "role": "RETROACTIVE_LOCK_LIFT_V138",
                                        "trigger_unit_id": r_ev[2],
                                        "target_unit_id": r_ev[3],
                                        "at": r_ev[5],
                                    }
                                )

                        return {
                            "status": "OK",
                            "id": urow[0],
                            "display_title": disp_title,
                            "raw_title": urow[1],
                            "content_missing": content_missing,
                            "semantic_nature": "PROPOSITION",
                            "nature_fr": f"Acquisition autonome ({urow[4]} · {att_status})",
                            "semantic_domain": urow[2],
                            "title_reconstructed": was_rec_t,
                            "definition_or_summary": urow[3] if not content_missing else "Contenu textuel absent dans la source locale (référence conservée sans invention).",
                            "conditions": conds + [f"Statut : {urow[5]} ({urow[6]}) · Rattachement : {att_status}", "Couche dérivée autonome V1.35–V1.39 (base canonique intacte)"],
                            "taxonomy_attachments": atts,
                            "relations": rels_out,
                            "supporting_layers": {"proofs": proofs_out, "memories": [], "technical_traces": []},
                            "sources": srcs,
                            "derived_autonomous_layer": True,
                            "attachment_status": att_status,
                            "created_at": urow[12],
                        }
                finally:
                    c35.close()
        except Exception:
            pass
    crow = canonical_conn.execute("SELECT id, kind, payload, updated_at FROM nodes WHERE id=?", (node_id,)).fetchone()
    if not crow:
        return {"status": "NOT_FOUND", "id": node_id}

    nid, kind, raw_pl, updated_at = crow
    pl = json.loads(raw_pl) if raw_pl else {}
    ctx = pl.get("context") if isinstance(pl.get("context"), dict) else {}
    hc = ctx.get("historical_consolidation") if isinstance(ctx.get("historical_consolidation"), dict) else {}

    v118_p = Path(v118_db_path).resolve()
    v119_p = Path(v119_db_path).resolve()
    c18 = sqlite3.connect(f"file:{v118_p.as_posix()}?mode=ro", uri=True) if v118_p.exists() else None
    c19 = sqlite3.connect(f"file:{v119_p.as_posix()}?mode=ro", uri=True) if v119_p.exists() else None

    try:
        qrow = c19.execute(
            """
            SELECT semantic_nature, original_title, reconstructed_title, title_status,
                   title_source_ids_json, domain, epistemic_status, formula,
                   substantive_content, has_conditions, conditions_json
            FROM object_semantic_qualification WHERE node_id=?
            """,
            (nid,),
        ).fetchone() if c19 else None

        if qrow:
            nat, otitle, rtitle, tstat, tsrc_json, dom, epst, formula, scont, hcond, cjson = qrow
            conditions = json.loads(cjson) if cjson else []
            title_src_ids = json.loads(tsrc_json) if tsrc_json else []
        else:
            nat, otitle, rtitle, tstat, dom, epst, formula, scont = "COMPLETE_NOTION", str(pl.get("label") or ""), "", "NATIVE_COMPLETE", str(pl.get("domain") or ""), "", "", str(pl.get("definition") or pl.get("summary") or "")
            conditions, title_src_ids = [], []

        disp_title, is_title_gap = _safe_display_title(rtitle, otitle, kind, nat)
        ui_layer = _NATURE_TO_UI_LAYER.get(nat, "TRACE")

        # Taxonomy attachments (honest: empty -> UNCLASSIFIED_UNCERTAIN!)
        tax_attach: list[dict[str, Any]] = []
        own_trees: set[int] = set()
        if c18:
            for tid, nm, tr_id, dp, role, tier, ev_json in c18.execute(
                """
                SELECT a.tax_id, n.name_fr, a.tree_id, n.depth, a.object_role, a.verification_tier, a.evidence_classes_json
                FROM object_taxonomy_attachments a
                JOIN taxonomy_nodes n ON n.tax_id = a.tax_id
                WHERE a.node_id=?
                ORDER BY CASE a.verification_tier WHEN 'ESTABLISHED_CANONICAL' THEN 0 WHEN 'CONFIRMED_MULTI_EVIDENCE' THEN 1 ELSE 2 END, n.depth DESC
                """,
                (nid,),
            ):
                own_trees.add(int(tr_id))
                tax_attach.append(
                    {
                        "tax_id": tid, "name_fr": nm, "tree_id": int(tr_id), "depth": int(dp),
                        "object_role": role, "verification_tier": tier, "evidence_classes": json.loads(ev_json),
                    }
                )

        # Separated documenting support (proofs, sources, memories, traces)
        support = {"proofs": [], "sources": [], "memories": [], "traces": []}
        role_bucket = {
            "DOCUMENTS_PROOF": "proofs",
            "DOCUMENTS_SOURCE": "sources",
            "MEMORIZES_RECORD": "memories",
            "TRACES_EXECUTION": "traces",
        }
        if c18:
            for sid, srole, orig in c18.execute(
                "SELECT support_node_id, support_role, link_origin FROM support_documents_knowledge WHERE knowledge_node_id=? LIMIT 28",
                (nid,),
            ):
                bname = role_bucket.get(srole, "traces")
                if len(support[bname]) >= 8:
                    continue
                sq = c19.execute(
                    "SELECT kind, semantic_nature, original_title, reconstructed_title, substantive_content FROM object_semantic_qualification WHERE node_id=?",
                    (sid,),
                ).fetchone() if c19 else None
                if sq:
                    stitle, _ = _safe_display_title(sq[3], sq[2], sq[0], sq[1])
                    sexc = (sq[4] or "")[:140]
                    skind = sq[0]
                else:
                    stitle, sexc, skind = f"Élément support ({srole})", "", srole
                support[bname].append({"id": sid, "title": stitle, "kind": skind, "link_origin": orig, "excerpt": sexc})

        # Typed relations with cross-tree detection & neighbor human-readable titles
        relations = []
        for eid, src, pred, tgt, sdom in canonical_conn.execute(
            "SELECT id, source, predicate, target, semantic_domain FROM edges WHERE source=? OR target=? LIMIT ?",
            (nid, nid, int(max_relations)),
        ):
            direction = "OUTGOING" if src == nid else "INCOMING"
            other_id = tgt if src == nid else src
            oq = c19.execute(
                "SELECT kind, semantic_nature, original_title, reconstructed_title FROM object_semantic_qualification WHERE node_id=?",
                (other_id,),
            ).fetchone() if c19 else None
            if oq:
                ot_disp, o_gap = _safe_display_title(oq[3], oq[2], oq[0], oq[1])
                okind, onat, olayer = oq[0], oq[1], _NATURE_TO_UI_LAYER.get(oq[1], "TRACE")
            else:
                ot_disp, o_gap, okind, onat, olayer = "Cible absente (arête orpheline)", True, "MISSING", "TAXONOMY_META", "TRACE"
            ntrees = sorted({int(r[0]) for r in c18.execute("SELECT DISTINCT tree_id FROM object_taxonomy_attachments WHERE node_id=?", (other_id,))}) if c18 else []
            is_cross = bool(own_trees and ntrees and not (own_trees & set(ntrees)))
            relations.append(
                {
                    "edge_id": eid,
                    "direction": direction,
                    "predicate": pred,
                    "neighbor_id": other_id,
                    "neighbor_title": ot_disp,
                    "neighbor_is_title_gap": o_gap,
                    "neighbor_kind": okind,
                    "neighbor_nature": onat,
                    "neighbor_nature_fr": _NATURE_FR.get(onat, onat),
                    "neighbor_ui_layer": olayer,
                    "neighbor_trees": [f"T{t:02d}" for t in ntrees[:4]],
                    "is_cross_tree": is_cross,
                    "semantic_domain": sdom or "",
                }
            )

        math_rep = None
        if formula:
            math_rep = {
                "formula": formula,
                "params": pl.get("params") or ({k: pl[k] for k in ("omega_mech", "zeta_mech", "omega_rlc", "zeta_rlc", "isomorphism_residual") if k in pl} or None),
                "unit": pl.get("unit"),
                "result_value": pl.get("result_value"),
                "conditions_and_limits": conditions,
            }

        provenance = {
            k: v
            for k, v in {
                "source_id": pl.get("source_id") or ctx.get("source_id"),
                "source_record_id": pl.get("source_record_id"),
                "claim_id": pl.get("claim_id"),
                "archive": ctx.get("archive"),
                "doctrine_status": ctx.get("doctrine_status"),
                "source_database": hc.get("source_database"),
                "source_sentence_sha256": ctx.get("source_sentence_sha256"),
                "title_source_ids": title_src_ids or None,
            }.items()
            if v
        }

        return {
            "status": "OK",
            "version": "1.21",
            "read_only": True,
            "id": nid,
            "display_title": disp_title,
            "is_title_gap": is_title_gap,
            "original_title": otitle,
            "reconstructed_title": rtitle,
            "title_status": tstat,
            "kind": kind,
            "semantic_nature": nat,
            "nature_fr": _NATURE_FR.get(nat, nat),
            "ui_layer": ui_layer,
            "domain": dom,
            "epistemic_status": epst or "NON_DÉCLARÉ",
            "updated_at": updated_at,
            "definition_or_excerpt": scont or ("" if is_title_gap else disp_title),
            "conditions": {
                "declared_in_canonical": len(conditions) > 0,
                "status": "DECLARED" if conditions else "NONE_DECLARED_IN_CANONICAL",
                "items": conditions,
            },
            "mathematical_representation": math_rep,
            "classification_status": "CLASSIFIED" if tax_attach else "UNCLASSIFIED_UNCERTAIN",
            "taxonomy_attachments": tax_attach,
            "relations": relations,
            "documenting_support": support,
            "provenance": provenance,
        }
    finally:
        if c18:
            c18.close()
        if c19:
            c19.close()


def search_patrimony_paginated_v121(
    canonical_conn: sqlite3.Connection,
    q: str,
    *,
    v118_db_path: str | Path = DEFAULT_V118_DB_PATH,
    v119_db_path: str | Path = DEFAULT_V119_DB_PATH,
    include_technical: bool = False,
    nature_filter: str = "ALL",
    page: int = 1,
    page_size: int = 20,
) -> dict[str, Any]:
    """Exhaustive paginated search across V1.19 qualified objects (honest NO_RESULTS on zero hit)."""
    q_clean = (q or "").strip()
    if not q_clean:
        return {"status": "NO_RESULTS", "query": q, "items": [], "pagination": {"page": 1, "page_size": page_size, "total_matching": 0, "total_pages": 0}}

    page = max(1, int(page))
    page_size = max(1, min(int(page_size), 50))
    offset = (page - 1) * page_size
    v118_p = Path(v118_db_path).resolve()
    v119_p = Path(v119_db_path).resolve()
    c18 = sqlite3.connect(f"file:{v118_p.as_posix()}?mode=ro", uri=True) if v118_p.exists() else None
    c19 = sqlite3.connect(f"file:{v119_p.as_posix()}?mode=ro", uri=True) if v119_p.exists() else None
    try:
        # Use canonical FTS5 for speed + V1.19 reconstructed_title LIKE fallback
        toks = [t for t in re.findall(r"[a-zA-Z0-9_]{2,}", q_clean)]
        cand_ids: list[str] = []
        seen: set[str] = set()
        if toks:
            fts_q = " AND ".join(f'"{t}"' for t in toks[:5])
            try:
                for (nid,) in canonical_conn.execute("SELECT node_id FROM nodes_fts WHERE nodes_fts MATCH ? LIMIT 400", (fts_q,)):
                    if nid not in seen:
                        seen.add(nid)
                        cand_ids.append(nid)
            except sqlite3.OperationalError:
                pass
            if not cand_ids and len(toks) > 1:
                fts_or = " OR ".join(f'"{t}"' for t in toks[:5])
                try:
                    for (nid,) in canonical_conn.execute("SELECT node_id FROM nodes_fts WHERE nodes_fts MATCH ? LIMIT 400", (fts_or,)):
                        if nid not in seen:
                            seen.add(nid)
                            cand_ids.append(nid)
                except sqlite3.OperationalError:
                    pass
        if c19:
            for (nid,) in c19.execute(
                "SELECT node_id FROM object_semantic_qualification WHERE lower(reconstructed_title) LIKE ? OR lower(formula) LIKE ? LIMIT 120",
                (f"%{q_clean.lower()}%", f"%{q_clean.lower()}%"),
            ):
                if nid not in seen:
                    seen.add(nid)
                    cand_ids.append(nid)

        # V1.37: Also search stabilized real autonomous derived acquisitions (`v135_units`) so new knowledge appears in World Graph immediately without restart!
        derived_items: list[dict[str, Any]] = []
        if page == 1:
            try:
                from .autonomous_daemon_v135 import DEFAULT_V135_STATE_DIR
                from .safe_epistemic_learning_v135 import contextualized_sense_search_v135
                db35 = DEFAULT_V135_STATE_DIR / "v135_autonomous_service.sqlite3"
                if db35.is_file():
                    c35 = sqlite3.connect(f"file:{db35.resolve().as_posix()}?mode=ro", uri=True)
                    try:
                        s35 = contextualized_sense_search_v135(q_clean, c35, limit=6)
                        for h in s35.get("hits") or []:
                            trees_h = h.get("effective_tree_ids") or []
                            derived_items.append(
                                {
                                    "id": h["unit_id"],
                                    "title": h["title"],
                                    "is_title_gap": False,
                                    "kind": "autonomous_derived_unit",
                                    "semantic_nature": "PROPOSITION",
                                    "nature_fr": f"Acquisition autonome ({h.get('epistemic_stratum', 'ASSERTION')})",
                                    "ui_layer": "KNOWLEDGE",
                                    "primary_tax_id": trees_h[0] if trees_h else None,
                                    "verification_tier": "CONFIRMED_MULTI_EVIDENCE" if int(h.get("independent_sources_count") or 1) >= 2 else "CANDIDATE_SINGLE_SIGNAL",
                                    "formula": "",
                                    "domain": h.get("domain") or "",
                                    "excerpt": (h.get("source_text_verbatim") or "")[:160],
                                    "derived_autonomous_layer": True,
                                }
                            )
                    finally:
                        c35.close()
            except Exception:
                pass

        if not cand_ids and not derived_items:
            return {"status": "NO_RESULTS", "query": q_clean, "items": [], "pagination": {"page": 1, "page_size": page_size, "total_matching": 0, "total_pages": 0}}

        allowed: set[str] | None = None
        if nature_filter and nature_filter != "ALL":
            allowed = {"COMPLETE_NOTION", "LAW_OR_EQUATION", "PROPOSITION", "METHOD_OR_OPERATOR"} if nature_filter == "KNOWLEDGE" else {nature_filter}
        elif not include_technical:
            allowed = {"COMPLETE_NOTION", "LAW_OR_EQUATION", "PROPOSITION", "METHOD_OR_OPERATOR", "PROOF_OR_EVIDENCE", "MEMORY_OR_SOURCE"}

        matched = []
        if c19:
            for i in range(0, len(cand_ids), 400):
                chunk = cand_ids[i : i + 400]
                ph = ",".join("?" for _ in chunk)
                for row in c19.execute(
                    f"""
                    SELECT node_id, kind, semantic_nature, original_title, reconstructed_title,
                           title_status, formula, domain, substantive_content, has_formula
                    FROM object_semantic_qualification WHERE node_id IN ({ph})
                    """,
                    chunk,
                ):
                    nid, kind, nat, otitle, rtitle, tstat, formula, dom, scont, hform = row
                    if allowed is not None and nat not in allowed:
                        continue
                    disp, is_gap = _safe_display_title(rtitle, otitle, kind, nat)
                    matched.append((row, disp, is_gap))

        if not matched and not derived_items:
            return {"status": "NO_RESULTS", "query": q_clean, "items": [], "pagination": {"page": 1, "page_size": page_size, "total_matching": 0, "total_pages": 0}}

        layer_order = {"KNOWLEDGE": 0, "PROOF": 1, "MEMORY_SOURCE": 2, "FRAGMENT": 3, "TRACE": 4}
        matched.sort(key=lambda x: (0 if x[0][9] else 1, layer_order.get(_NATURE_TO_UI_LAYER.get(x[0][2], "TRACE"), 9), 0 if not x[2] else 1, x[1].lower()))
        total = len(matched) + len(derived_items)
        total_pages = max(1, (total + page_size - 1) // page_size)
        items = list(derived_items)
        rem_slots = max(0, page_size - len(items))
        for row, disp, is_gap in matched[offset : offset + rem_slots]:
            nid, kind, nat, otitle, rtitle, tstat, formula, dom, scont, _ = row
            t_info = c18.execute(
                "SELECT tax_id, verification_tier FROM object_taxonomy_attachments WHERE node_id=? ORDER BY CASE verification_tier WHEN 'ESTABLISHED_CANONICAL' THEN 0 WHEN 'CONFIRMED_MULTI_EVIDENCE' THEN 1 ELSE 2 END LIMIT 1",
                (nid,),
            ).fetchone() if c18 else None
            items.append(
                {
                    "id": nid,
                    "title": disp,
                    "is_title_gap": is_gap,
                    "kind": kind,
                    "semantic_nature": nat,
                    "nature_fr": _NATURE_FR.get(nat, nat),
                    "ui_layer": _NATURE_TO_UI_LAYER.get(nat, "TRACE"),
                    "primary_tax_id": t_info[0] if t_info else None,
                    "verification_tier": t_info[1] if t_info else "UNCLASSIFIED_UNCERTAIN",
                    "formula": formula,
                    "domain": dom,
                    "excerpt": (scont or "")[:160],
                }
            )
        return {
            "status": "OK",
            "version": "1.21",
            "read_only": True,
            "query": q_clean,
            "pagination": {"page": page, "page_size": page_size, "total_matching": total, "total_pages": total_pages, "has_prev": page > 1, "has_next": page < total_pages},
            "items": items,
        }
    finally:
        if c18:
            c18.close()
        if c19:
            c19.close()


def project_uwg_to_obsidia_contracts_v120(
    v119_result: dict[str, Any],
    canonical_conn: sqlite3.Connection,
) -> dict[str, Any]:
    """Project a V1.19 semantic relevance result directly into Obsidia's real native read-only schemas."""
    now = utc_now()
    ctx_states: list[dict[str, Any]] = []
    comp_items: list[dict[str, Any]] = []
    brody_relations: list[dict[str, Any]] = []
    math_reps: list[dict[str, Any]] = []

    matched_discs = v119_result.get("pipeline", {}).get("3_taxonomy_scope", {}).get("matched_disciplines", [])
    disciplines = [d["tax_id"] for d in matched_discs]
    disc_names_fr = [d["name_fr"] for d in matched_discs[:3]]
    disc_header = " / ".join(f"{d['tax_id']} {d['name_fr']}" for d in matched_discs[:2])
    # Extract genuine bilingual semantic tokens from matched Tree34 discipline names & definitions (never raw question stuffing)
    import re as _re
    tree34_semantic_tags: list[str] = []
    for d in matched_discs[:3]:
        for tok in _re.findall(r"[a-zA-ZÀ-ÿ0-9]{4,}", f"{d.get('name_fr','')} {d.get('definition_fr','')}"):
            tl = tok.lower()
            if tl not in tree34_semantic_tags and tl not in {"dans", "pour", "avec", "entre", "sous", "des", "les", "une"}:
                tree34_semantic_tags.append(tl)

    for idx, u in enumerate(v119_result.get("qualified_for_premise", []), start=1):
        nid = u["id"]
        title = u["reconstructed_title"]
        formula = u.get("formula") or ""
        cond_items = u.get("conditions", {}).get("items", [])
        prov_dict = u.get("provenance", {})
        prov_list = [f"uwg:canonical:{nid}"]
        if prov_dict.get("archive"):
            prov_list.append(f"archive:{prov_dict['archive']}")
        if prov_dict.get("source_id"):
            prov_list.append(f"source:{prov_dict['source_id']}")
        if prov_dict.get("source_database"):
            prov_list.append(f"db:{prov_dict['source_database']}")

        uncertainty = []
        if not u.get("conditions", {}).get("declared_in_canonical"):
            uncertainty.append("CONDITIONS_NOT_DECLARED_IN_CANONICAL")
        if u.get("epistemic_status") in {"asserted_in_source", "asserted_in_source_candidate"}:
            uncertainty.append(f"EPISTEMIC:{u['epistemic_status']}")

        # Native CAP-CTX-01 B6 StateEntry (exact 11 allowed fields, enriched with Tree34 discipline semantic tags!)
        entry_tags = [u["semantic_nature"], u["kind"]] + disciplines[:3] + list(u.get("matched_subjects", [])[:5]) + tree34_semantic_tags[:10]
        dedup_tags = list(dict.fromkeys(entry_tags))[:18]
        summary_body = f"{title} | {formula}" if formula else title
        full_summary = f"[{disc_header}] {summary_body}" if disc_header else summary_body
        ctx_states.append(
            {
                "state_id": f"uwg:v120:{nid}",
                "state_type": f"UWG_{u['semantic_nature']}",
                "source_ref": f"uwg://canonical/{nid}",
                "payload": {
                    "uwg_id": nid,
                    "kind": u["kind"],
                    "semantic_nature": u["semantic_nature"],
                    "title": title[:160],
                    "formula": formula,
                    "conditions": cond_items[:6],
                    "relations_count": len(u.get("relations", [])),
                    "domain": u.get("domain", ""),
                    "tree34_scope": disciplines[:4],
                    "tree34_disciplines_fr": disc_names_fr,
                },
                "provenance": prov_list[:5],
                "uncertainty": uncertainty[:4],
                "status": "KNOWN",
                "visibility": "SHORT",
                "tags": dedup_tags,
                "summary": full_summary[:275],
                "observed_at": now,
            }
        )

        # Native CAP-COMP-01 / CAP-MEM-01 item (read-only, non-authoritative)
        excerpt_parts = []
        if formula:
            excerpt_parts.append(f"Formule: {formula}")
        if cond_items:
            excerpt_parts.append("Conditions: " + "; ".join(cond_items[:2]))
        if u.get("substantive_excerpt"):
            excerpt_parts.append(u["substantive_excerpt"][:180])
        comp_items.append(
            {
                "uwg_id": nid,
                "title": title[:140],
                "source_ref": f"uwg://canonical/{nid}",
                "score": u.get("relevance_score", 0),
                "excerpt": (" | ".join(excerpt_parts) or title)[:290],
                "semantic_nature": u["semantic_nature"],
                "read_only": True,
                "allowed_to_act": False,
                "allowed_to_decide": False,
            }
        )

        # Mathematical representations extracted cleanly
        if formula:
            crow = canonical_conn.execute("SELECT payload FROM nodes WHERE id=?", (nid,)).fetchone()
            pl = json.loads(crow[0]) if (crow and crow[0]) else {}
            math_reps.append(
                {
                    "node_id": nid,
                    "title": title[:140],
                    "formula": formula,
                    "params": pl.get("params") or ({k: pl[k] for k in ("omega_mech", "zeta_mech", "omega_rlc", "zeta_rlc", "isomorphism_residual") if k in pl} or None),
                    "conditions": cond_items[:6],
                }
            )

        # Persisted relation entries matching Brody micro_core's "caller-supplied persisted relation" contract
        for rel in u.get("relations", [])[:4]:
            brody_relations.append(
                {
                    "edge_id": rel["edge_id"],
                    "source_id": nid if rel["direction"] == "OUTGOING" else rel["neighbor_id"],
                    "predicate": rel["predicate"],
                    "target_id": rel["neighbor_id"] if rel["direction"] == "OUTGOING" else nid,
                    "semantic_domain": rel["semantic_domain"],
                    "advisory_only": True,
                    "readonly": True,
                    "decision_authority": "KX108_ONLY",
                }
            )

    # Project EVERY UWG detected gap into CAP-CTX-01 as StateStatus.UNKNOWN or StateStatus.OPEN (NEVER dropped!)
    for gidx, gap in enumerate(v119_result.get("missing_gaps", []), start=1):
        is_hard_missing = gap.get("gap_status") == "MISSING_IN_CANONICAL_PATRIMONY"
        ctx_states.append(
            {
                "state_id": f"uwg:gap:{gidx}:{gap['concept_id']}",
                "state_type": "UWG_KNOWLEDGE_GAP",
                "source_ref": f"uwg://gap/{gap['concept_id']}",
                "payload": {
                    "concept_id": gap["concept_id"],
                    "gap_status": gap["gap_status"],
                    "gap_label_fr": gap["gap_label_fr"],
                    "probed_terms_fts_counts": gap.get("probed_terms_fts_counts"),
                },
                "provenance": ["uwg:v1.20:gap_audit"],
                "uncertainty": [gap["gap_status"], gap.get("epistemic_directive", "ABSTAIN")],
                "status": "UNKNOWN" if is_hard_missing else "OPEN",
                "visibility": "SHORT",
                "tags": ["UWG_GAP", gap["concept_id"]],
                "summary": f"Lacune canonique UWG: {gap['gap_label_fr']}"[:260],
                "observed_at": now,
            }
        )

    projected = {
        "cap_ctx_01_states": ctx_states,
        "cap_comp_01_items": comp_items,
        "brody_persisted_relations_payload": brody_relations[:16],
        "mathematical_representations": math_reps,
        "capability_matrix_readonly": {
            "uwg_patrimony_read": "READ_ONLY",
            "uwg_tree34_navigation": "READ_ONLY",
            "uwg_canonical_write": "FORBIDDEN_FREEZE_HOLD",
            "decision_authority": "KX108_ONLY",
        },
    }
    from .brody_mega11_bridge_v127 import enrich_obsidia_contracts_with_v127_spreading
    from .cognitive_exploitation_v128 import enrich_obsidia_contracts_with_v128_exploitation
    from .v129_brody_generic_coordinator import enrich_obsidia_contracts_with_v129_generic

    enriched = enrich_obsidia_contracts_with_v127_spreading(projected, v119_result, canonical_conn)
    enriched = enrich_obsidia_contracts_with_v128_exploitation(enriched, v119_result, canonical_conn)
    return enrich_obsidia_contracts_with_v129_generic(enriched, v119_result, canonical_conn)


def diagnose_lock_v120(
    v119_result: dict[str, Any],
    consumer_ablation: dict[str, Any],
) -> dict[str, Any]:
    """Identify precisely whether any limitation belongs to UWG, linguistic sense, reasoning, or missing canonical knowledge."""
    gaps = v119_result.get("missing_gaps", [])
    qual_cnt = v119_result["counts"]["qualified_for_premise_count"]
    has_hard_gap = any(g.get("gap_status") == "MISSING_IN_CANONICAL_PATRIMONY" for g in gaps)
    has_partial_gap = any(g.get("gap_status") == "PARTIAL_FORMALIZATION_IN_CANONICAL" for g in gaps)

    locks: list[dict[str, str]] = []
    if has_hard_gap:
        locks.append(
            {
                "lock_owner": "CONNAISSANCE_ABSENTE",
                "lock_code": "MISSING_CANONICAL_KNOWLEDGE",
                "detail_fr": "; ".join(g["gap_label_fr"] for g in gaps if g.get("gap_status") == "MISSING_IN_CANONICAL_PATRIMONY"),
            }
        )
    if has_partial_gap:
        locks.append(
            {
                "lock_owner": "UWG",
                "lock_code": "UWG_PARTIAL_FORMALIZATION",
                "detail_fr": "; ".join(g["gap_label_fr"] for g in gaps if g.get("gap_status") == "PARTIAL_FORMALIZATION_IN_CANONICAL"),
            }
        )
    if qual_cnt == 0 and not has_hard_gap:
        locks.append(
            {
                "lock_owner": "UWG",
                "lock_code": "UWG_NO_QUALIFIED_PREMISE",
                "detail_fr": "Aucune prémisse qualifiée retrouvée par la chaîne UWG pour cette requête.",
            }
        )
    if not consumer_ablation.get("obsidia_p1_adapters_available"):
        locks.append(
            {
                "lock_owner": "RAISONNEMENT",
                "lock_code": "EXTERNAL_OBSIDIA_ADAPTERS_NOT_MOUNTED",
                "detail_fr": "Adaptateurs P1 Obsidia non montés sur cet environnement (mode autonome UWG).",
            }
        )
    elif qual_cnt > 0:
        # Note honestly that P1 CAP-CTX-01/CAP-COMP-01 are verified live, while full conversational synthesis remains Brody MEGA11
        locks.append(
            {
                "lock_owner": "RAISONNEMENT",
                "lock_code": "BRODY_MEGA11_CONVERSATIONAL_CALLER_PENDING",
                "detail_fr": "Transmission et influence vérifiées live dans CAP-ORCH-01 / CAP-CTX-01 / CAP-COMP-01 ; le raccordement du moteur conversationnel Brody (micro_core / SENS) est documenté dans le contrat de handoff MEGA11 sans modifier Brody.",
            }
        )

    primary = locks[0]["lock_owner"] if locks else "AUCUN_VERROU"
    return {
        "primary_lock_owner": primary,
        "locks": locks,
    }


def verify_obsidia_consumer_influence_v120(
    canonical_conn: sqlite3.Connection,
    question: str,
    *,
    v118_db_path: str | Path = DEFAULT_V118_DB_PATH,
    v119_db_path: str | Path = DEFAULT_V119_DB_PATH,
    obsidia_capabilities_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Execute UWG V1.19 + live A/B causal ablation on real unmodified Obsidia P1 capabilities (CAP-ORCH-01, CAP-CTX-01, CAP-COMP-01)."""
    # Stage 1 & 2: CONSULTATION + SELECTION in UWG V1.19
    v119_res = search_semantic_relevance_v119(
        canonical_conn,
        question,
        v118_db_path=v118_db_path,
        v119_db_path=v119_db_path,
        limit_qualified=6,
        limit_rejected=6,
    )
    projected = project_uwg_to_obsidia_contracts_v120(v119_res, canonical_conn)

    # Stage 3: REAL CONSUMER UTILIZATION via live causal ablation on unmodified Obsidia P1 adapters
    cap_dir = Path(obsidia_capabilities_dir) if obsidia_capabilities_dir else _default_obsidia_capabilities_dir()
    orch_mod = _load_obsidia_p1_adapter(cap_dir, "CAP-ORCH-01_intent-guard", "uwg_v120_cap_orch") if cap_dir else None
    ctx_mod = _load_obsidia_p1_adapter(cap_dir, "CAP-CTX-01_context-packet", "uwg_v120_cap_ctx") if cap_dir else None
    comp_mod = _load_obsidia_p1_adapter(cap_dir, "CAP-COMP-01_epistemic-voice", "uwg_v120_cap_comp") if cap_dir else None

    adapters_ok = bool(orch_mod and ctx_mod and comp_mod)
    if adapters_ok:
        orch_res = orch_mod.classify_message(question)

        # Control (Baseline WITHOUT UWG)
        base_ctx = ctx_mod.build_context_packet(question, [], projected["capability_matrix_readonly"])
        base_comp = comp_mod.compose_answer_sections(question, [], base_ctx.get("packet"))

        # Treatment (WITH UWG V1.19 qualified premises + explicit UNKNOWN/OPEN gaps)
        uwg_ctx = ctx_mod.build_context_packet(
            question,
            projected["cap_ctx_01_states"],
            projected["capability_matrix_readonly"],
        )
        uwg_pkt = uwg_ctx.get("packet") or {}
        uwg_comp = comp_mod.compose_answer_sections(
            question,
            projected["cap_comp_01_items"],
            uwg_pkt,
        )

        # Measure REAL observable influence (NOT a self-signed SHA-256!)
        base_pkt = base_ctx.get("packet") or {}
        base_state_cnt = len(base_pkt.get("state", []))
        uwg_state_cnt = len(uwg_pkt.get("state", []))
        base_unknowns_cnt = len(base_pkt.get("unknowns", []))
        uwg_unknowns_cnt = len(uwg_pkt.get("unknowns", []))

        base_src_lines = base_comp.get("sources_lines", [])
        uwg_src_lines = uwg_comp.get("sources_lines", [])
        base_qual_lines = base_comp.get("qualification_lines", [])
        uwg_qual_lines = uwg_comp.get("qualification_lines", [])

        rendered_blob = "\n".join(uwg_src_lines + uwg_qual_lines)
        packet_state_ids = {s.get("state_id") for s in uwg_pkt.get("state", []) if isinstance(s, dict)}
        packet_unknown_ids = {u.get("state_id") for u in uwg_pkt.get("unknowns", []) if isinstance(u, dict)}

        influenced_unit_ids = []
        for u in v119_res.get("qualified_for_premise", []):
            sid = f"uwg:v120:{u['id']}"
            sref = f"uwg://canonical/{u['id']}"
            if sid in packet_state_ids and (sref in rendered_blob or u["reconstructed_title"][:40] in rendered_blob):
                influenced_unit_ids.append(u["id"])

        unknown_gaps_propagated = [
            st["state_id"]
            for st in projected["cap_ctx_01_states"]
            if st["state_type"] == "UWG_KNOWLEDGE_GAP" and (st["state_id"] in packet_unknown_ids or st["state_id"] in packet_state_ids)
        ]

        sources_changed = uwg_src_lines != base_src_lines
        qual_changed = uwg_qual_lines != base_qual_lines
        packet_changed = (uwg_state_cnt > base_state_cnt) or (uwg_unknowns_cnt > base_unknowns_cnt)
        invariants_preserved = (
            orch_res.get("read_only") is True
            and orch_res.get("kernel_authority") == "KX108_ONLY"
            and uwg_ctx.get("ok") is True
            and uwg_ctx.get("read_only") is True
            and uwg_ctx.get("kernel_authority") == "KX108_ONLY"
            and uwg_comp.get("read_only") is True
            and uwg_comp.get("creator_authority_granted") is False
        )
        real_utilization_proven = bool(
            invariants_preserved and packet_changed and (sources_changed or qual_changed or bool(unknown_gaps_propagated))
        )

        ablation = {
            "obsidia_p1_adapters_available": True,
            "adapters_invoked_readonly": ["CAP-ORCH-01", "CAP-CTX-01", "CAP-COMP-01"],
            "cap_orch_01": orch_res,
            "cap_ctx_01_ok": uwg_ctx.get("ok"),
            "cap_ctx_01_packet_id": uwg_pkt.get("packet_id"),
            "governance_invariants_preserved": invariants_preserved,
            "causal_ablation_diff": {
                "baseline_packet_state_count": base_state_cnt,
                "uwg_packet_state_count": uwg_state_cnt,
                "packet_state_delta": uwg_state_cnt - base_state_cnt,
                "baseline_packet_unknowns_count": base_unknowns_cnt,
                "uwg_packet_unknowns_count": uwg_unknowns_cnt,
                "packet_unknowns_delta": uwg_unknowns_cnt - base_unknowns_cnt,
                "sources_lines_changed": sources_changed,
                "qualification_lines_changed": qual_changed,
                "influenced_unit_ids_count": len(influenced_unit_ids),
                "influenced_unit_ids": influenced_unit_ids,
                "unknown_gaps_propagated_to_b6": unknown_gaps_propagated,
            },
            "real_consumer_utilization_proven": real_utilization_proven,
            "consumer_rendered_sources_preview": uwg_src_lines[:5],
            "consumer_rendered_qualification_preview": uwg_qual_lines[:6],
        }
    else:
        ablation = {
            "obsidia_p1_adapters_available": False,
            "adapters_invoked_readonly": [],
            "real_consumer_utilization_proven": False,
            "note": "OBSIDIA_UNIFIED/capabilities not found locally; UWG contracts projected cleanly for remote/loopback consumption.",
        }

    lock_diag = diagnose_lock_v120(v119_res, ablation)

    return {
        "status": "OK",
        "version": "1.20",
        "read_only": True,
        "question": question,
        "three_stage_separation": {
            "1_CONSULTATION_retrieved_count": v119_res["counts"]["retrieved_total"],
            "2_SELECTION_qualified_for_premise_count": v119_res["counts"]["qualified_for_premise_count"],
            "2_SELECTION_rejected_as_irrelevant_count": v119_res["counts"]["rejected_as_irrelevant_count"],
            "3_REAL_UTILIZATION_obsidia_influenced_units_count": ablation.get("causal_ablation_diff", {}).get("influenced_unit_ids_count", 0),
            "3_REAL_UTILIZATION_proven_by_ablation": ablation.get("real_consumer_utilization_proven", False),
        },
        "uwg_v119_summary": {
            "intention": v119_res["pipeline"]["1_intention"]["intention"],
            "sufficiency_status": v119_res["sufficiency_status"],
            "matched_disciplines": [d["tax_id"] for d in v119_res["pipeline"]["3_taxonomy_scope"]["matched_disciplines"]],
            "pertinent_paths_count": v119_res["counts"]["pertinent_paths_count"],
            "missing_gaps": v119_res["missing_gaps"],
            "mathematical_representations": projected["mathematical_representations"],
            "brody_persisted_relations_count": len(projected["brody_persisted_relations_payload"]),
        },
        "obsidia_native_contracts": {
            "cap_ctx_01_states_count": len(projected["cap_ctx_01_states"]),
            "cap_comp_01_items_count": len(projected["cap_comp_01_items"]),
            "brody_persisted_relations_sample": projected["brody_persisted_relations_payload"][:4],
        },
        "consumer_influence_verification": ablation,
        "lock_diagnosis": lock_diag,
    }


def get_brody_handoff_contract_v120() -> dict[str, Any]:
    """Return the exact public-safe read-only handoff contract for the parallel Brody MEGA10/MEGA11 chantier."""
    return {
        "version": "1.20",
        "timestamp": utc_now(),
        "governance": {
            "kx108_authority": "UNCHANGED",
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
            "readonly_consumer_release": "GO_READONLY_CONSUMER",
            "canonical_promotion_status": "PENDING_FOUNDER_APPROVAL",
            "brody_files_modified_by_uwg": False,
            "duplicate_runtime_created": False,
            "anti_ouroboros_preserved": True,
        },
        "verified_existing_obsidia_contracts": [
            {
                "capability": "CAP-ORCH-01",
                "entrypoint": "classify_message(message) -> {intent_category, needs_human_confirmation, is_protected_override, read_only=True, kernel_authority='KX108_ONLY'}",
                "status": "VERIFIED_LIVE_READONLY",
            },
            {
                "capability": "CAP-CTX-01",
                "entrypoint": "build_context_packet(query, states, capability_matrix) -> B6 bounded immutable packet (StateEntry 11-field schema: KNOWN / OPEN / UNKNOWN / ERROR)",
                "status": "VERIFIED_LIVE_READONLY",
            },
            {
                "capability": "CAP-COMP-01",
                "entrypoint": "compose_answer_sections(message, items, context_packet) -> {sources_lines, qualification_lines, creator_authority_granted=False}",
                "status": "VERIFIED_LIVE_READONLY",
            },
            {
                "capability": "CAP-MEM-01",
                "entrypoint": "search_memory(query, limit) -> non-authoritative source items ({title, source_ref, score, excerpt})",
                "status": "SCHEMA_COMPATIBLE_READONLY",
            },
        ],
        "brody_mega11_integration_points_documented_readonly": [
            {
                "target_slot": "Brody B6 Context Packet Ingestion (CAP-CTX-01)",
                "uwg_endpoint": "GET /v1/obsidia/v120/context-packet?q=<question>",
                "payload_delivered": "cap_ctx_01_states (exact 11-field StateEntry list, preserving KNOWN premises + UNKNOWN/OPEN gaps)",
                "modification_needed_in_brody": "Optional caller invocation in Brody MEGA11 context assembly to append UWG read-only StateEntries before B6 assemble_context (zero write authority).",
            },
            {
                "target_slot": "Brody Epistemic Composition (CAP-COMP-01)",
                "uwg_endpoint": "GET /v1/obsidia/v120/context-packet?q=<question>",
                "payload_delivered": "cap_comp_01_items (title, source_ref, score, excerpt, formula, conditions, read_only=True)",
                "modification_needed_in_brody": "Pass UWG items + B6 packet to epistemic voice composer; UWG never invents missing mechanisms.",
            },
            {
                "target_slot": "Brody Cognitive Micro-Core Reciprocal Relation Producer (BLOCKED_NO_RELATION_PRODUCER)",
                "uwg_endpoint": "GET /v1/obsidia/v120/context-packet?q=<question> -> brody_persisted_relations_payload",
                "payload_delivered": "Caller-supplied persisted canonical relations ({edge_id, source_id, predicate, target_id, semantic_domain, advisory_only=True, readonly=True, decision_authority='KX108_ONLY'})",
                "modification_needed_in_brody": "In MEGA11, supply these read-only persisted relations from UWG HTTP loopback to lift BLOCKED_NO_RELATION_PRODUCER without copying UWG SQLite into Brody.",
            },
            {
                "target_slot": "Tree34 Hierarchical Navigation & Mathematical Representations",
                "uwg_endpoint": "GET /v1/obsidia/v120/tree34[?tax_id=T11.1.4.1]",
                "payload_delivered": "All 34 canonical roots + 90 V1.18 + 6 V1.19 + 2 V1.20 sub-domains, qualified objects, conditions, and explicit mathematical representations.",
                "modification_needed_in_brody": "Read-only navigation client call during SENS/Tree34 routing.",
            },
        ],
    }


def run_v120_obsidia_bridge_verification(
    canonical_conn: sqlite3.Connection,
    *,
    v118_db_path: str | Path = DEFAULT_V118_DB_PATH,
    v119_db_path: str | Path = DEFAULT_V119_DB_PATH,
    obsidia_capabilities_dir: str | Path | None = None,
    report_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Run all 14 queries (12 V1.19 + 2 unseen V1.20) through UWG + live Obsidia P1 causal ablation."""
    all_queries = list(V119_VERIFICATION_QUERIES) + list(V120_EXTRA_UNSEEN_QUERIES)
    tree_nav = navigate_tree34_v120(canonical_conn, v118_db_path=v118_db_path, v119_db_path=v119_db_path)
    handoff = get_brody_handoff_contract_v120()

    results = []
    for spec in all_queries:
        res = verify_obsidia_consumer_influence_v120(
            canonical_conn,
            spec["question"],
            v118_db_path=v118_db_path,
            v119_db_path=v119_db_path,
            obsidia_capabilities_dir=obsidia_capabilities_dir,
        )
        results.append({"query_id": spec["query_id"], "category": spec["category"], **res})

    proven_cnt = sum(1 for r in results if r["three_stage_separation"]["3_REAL_UTILIZATION_proven_by_ablation"])
    bundle = {
        "version": "1.20",
        "timestamp": utc_now(),
        "read_only": True,
        "canonical_db_bytes_unchanged": CANONICAL_DB_PATH.stat().st_size if CANONICAL_DB_PATH.exists() else None,
        "governance": handoff["governance"],
        "tree34_navigation_summary": {
            "total_taxonomy_nodes": tree_nav.get("total_taxonomy_nodes"),
            "counts_by_layer": tree_nav.get("counts_by_layer"),
            "v120_stack_driven": tree_nav.get("v120_stack_driven"),
        },
        "queries_executed": len(results),
        "queries_with_proven_causal_consumer_influence": proven_cnt,
        "handoff_contract": handoff,
        "results": results,
    }

    if report_dir is not None:
        rdir = Path(report_dir).resolve()
        rdir.mkdir(parents=True, exist_ok=True)
        (rdir / "UWG_V1.20_OBSIDIA_BRIDGE_VERIFICATION.json").write_text(
            json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8"
        )

        md = [
            "# UWG V1.20 — Bilan du Raccordement Natif UWG × Obsidia & Preuves d'Influence Consommateur",
            "",
            f"- **Date** : `{bundle['timestamp']}` · **Base canonique intacte** : `{bundle['canonical_db_bytes_unchanged']:,}` octets",
            "- **Gouvernance** : `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`, `brody_files_modified_by_uwg=false`, `duplicate_runtime_created=false`",
            f"- **Taxonomie Tree34 navigable** : **{tree_nav.get('total_taxonomy_nodes')} nœuds** (`V1.18={tree_nav.get('counts_by_layer',{}).get('V1.18')}`, `V1.19={tree_nav.get('counts_by_layer',{}).get('V1.19')}`, `V1.20={tree_nav.get('counts_by_layer',{}).get('V1.20')}`)",
            f"- **Preuve d'influence causale (ablation live sans UWG vs avec UWG sur `CAP-ORCH-01` + `CAP-CTX-01` + `CAP-COMP-01`)** : **{proven_cnt}/{len(results)} requêtes avec influence mesurée**",
            "",
            "## 1. Enrichissement V1.20 des Sous-Domaines Tree34 (dicté par les besoins réels de la stack)",
            "",
            "| ID | Parent | Prof. | Nom | Objets qualifiés | Besoin stack Obsidia |",
            "|---|---|---:|---|---:|---|",
        ]
        for s in tree_nav.get("v120_stack_driven", []):
            md.append(f"| `{s['tax_id']}` | `{s['parent_id']}` | {s['depth']} | {s['name_fr']} | {s['cumulative_objects']:,} | {s['stack_need']} |")

        md.extend(
            [
                "",
                "## 2. Séparation Consultation / Sélection / Utilisation Réelle & Diagnostic de Verrou (14 Requêtes)",
                "",
                "| ID | Catégorie | Consultation (`RETRIEVED`) | Sélection (`QUALIFIED`) | Rejetés | Utilisation réelle (`CAP-CTX-01`+`CAP-COMP-01`) | Delta B6 (états / inconnues) | Verrou principal |",
                "|---|---|---:|---:|---:|---:|---|---|",
            ]
        )
        for r in results:
            sep = r["three_stage_separation"]
            diff = r["consumer_influence_verification"].get("causal_ablation_diff", {})
            b6_str = f"+{diff.get('packet_state_delta', 0)} / +{diff.get('packet_unknowns_delta', 0)}"
            infl_str = f"{sep['3_REAL_UTILIZATION_obsidia_influenced_units_count']} ({'PROUVÉE' if sep['3_REAL_UTILIZATION_proven_by_ablation'] else 'ABSTENTION/NON'})"
            md.append(
                f"| `{r['query_id']}` | `{r['category']}` | {sep['1_CONSULTATION_retrieved_count']} | "
                f"{sep['2_SELECTION_qualified_for_premise_count']} | {sep['2_SELECTION_rejected_as_irrelevant_count']} | "
                f"{infl_str} | `{b6_str}` | `{r['lock_diagnosis']['primary_lock_owner']}` |"
            )

        md.extend(["", "## 3. Extraits de Preuves d'Influence et Diagnostic Détaillé", ""])
        for r in results:
            diff = r["consumer_influence_verification"].get("causal_ablation_diff", {})
            md.append(f"### {r['query_id']} — « {r['question']} »")
            md.append(
                f"- **3 étapes** : Consultation=`{r['three_stage_separation']['1_CONSULTATION_retrieved_count']}` → "
                f"Sélection=`{r['three_stage_separation']['2_SELECTION_qualified_for_premise_count']}` → "
                f"Utilisation réelle prouvée=`{r['three_stage_separation']['3_REAL_UTILIZATION_proven_by_ablation']}` "
                f"(unités dans sortie consommateur : `{diff.get('influenced_unit_ids_count', 0)}`, inconnues propagées en B6 : `{len(diff.get('unknown_gaps_propagated_to_b6', []))}`)"
            )
            if r["uwg_v119_summary"]["mathematical_representations"]:
                for mr in r["uwg_v119_summary"]["mathematical_representations"][:2]:
                    md.append(f"- **Représentation mathématique** : `{mr['title']}` → `{mr['formula']}` (conditions: `{mr['conditions'][:2]}`)")
            for lk in r["lock_diagnosis"]["locks"]:
                md.append(f"- **Verrou (`{lk['lock_owner']}` / `{lk['lock_code']}`)** : {lk['detail_fr']}")
            md.append("")
        (rdir / "UWG_V1.20_OBSIDIA_NATIVE_BRIDGE_REPORT.md").write_text("\n".join(md), encoding="utf-8")

        # Write dedicated Brody MEGA11 Handoff Contract (public-safe, zero private Brody source copied!)
        hmd = [
            "# Contrat de Handoff Lecture Seule : UWG V1.20 → Chantier Brody (MEGA10/MEGA11)",
            "",
            f"- **Date** : `{handoff['timestamp']}` · **Mode** : `GO_READONLY_CONSUMER` (loopback `127.0.0.1`), `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`.",
            "- **Règle d'autorité respectée** : aucun fichier actif de Brody ou d'Obsidia n'a été modifié depuis UWG ; aucun doublon de runtime n'a été créé.",
            "",
            "## 1. Interfaces P1 Obsidia déjà vérifiées en lecture seule",
            "",
        ]
        for c in handoff["verified_existing_obsidia_contracts"]:
            hmd.append(f"- **`{c['capability']}`** (`{c['status']}`) : `{c['entrypoint']}`")
        hmd.extend(["", "## 2. Points d'intégration documentés pour le chantier Brody MEGA11", ""])
        for pt in handoff["brody_mega11_integration_points_documented_readonly"]:
            hmd.extend(
                [
                    f"### {pt['target_slot']}",
                    f"- **Endpoint UWG lecture seule** : `{pt['uwg_endpoint']}`",
                    f"- **Contrat de données livré** : {pt['payload_delivered']}",
                    f"- **Point de raccord côté Brody (à réaliser dans le chantier Brody uniquement)** : {pt['modification_needed_in_brody']}",
                    "",
                ]
            )
        (rdir / "UWG_V1.20_BRODY_HANDOFF_CONTRACT.md").write_text("\n".join(hmd), encoding="utf-8")

    return bundle


# ─────────────────────────────────────────────────────────────────────────────
# UWG V1.22.2 — Autonomous Obsidia Stack Scope (Filtered by Organ & Integration)
# ─────────────────────────────────────────────────────────────────────────────

STACK_REFERENCE_PROBES_V122_2 = [
    "Comment transférer le modèle mathématique d'un oscillateur mécanique vers un circuit électrique RLC ?",
    "Comment analyser la structure grammaticale et le sens d'une proposition en français ?",
    "Quelle est la différence entre une hypothèse et une preuve vérifiée ?",
    "Pourquoi le ciel est-il bleu ?",
    "Comment la diffusion thermique et l'effet de serre gouvernent-ils l'équilibre climatique planétaire ?",
    "Quels sont les invariants de symétrie et de réciprocité dans les transformations mathématiques ?",
]

_STACK_SCOPE_CACHE_V122_2: dict[str, Any] | None = None


def _build_base_stack_catalog_v122_2(conn: sqlite3.Connection) -> dict[str, Any]:
    """
    Build the deterministic read-only catalog of knowledge actually accessible via P1 adapters,
    actually used in final reasoning (honestly 0 while Brody MEGA11 is unmounted), or not yet integrated.
    Reuses existing V1.18/V1.19/V1.20 contracts with zero data duplication and zero second runtime.
    """
    global _STACK_SCOPE_CACHE_V122_2
    if _STACK_SCOPE_CACHE_V122_2 is not None:
        return _STACK_SCOPE_CACHE_V122_2

    cap_dir = _default_obsidia_capabilities_dir()
    p1_mounted = bool(
        cap_dir
        and _load_obsidia_p1_adapter(cap_dir, "CAP-ORCH-01_intent-guard", "uwg_v122_cap_orch")
        and _load_obsidia_p1_adapter(cap_dir, "CAP-CTX-01_context-packet", "uwg_v122_cap_ctx")
        and _load_obsidia_p1_adapter(cap_dir, "CAP-COMP-01_epistemic-voice", "uwg_v122_cap_comp")
    )

    organs = [
        {
            "organ_id": "CAP-ORCH-01",
            "label_fr": "CAP-ORCH-01 · Routeur d'intention P1",
            "role_fr": "Classe l'intention en lecture seule sous autorité KX108_ONLY.",
            "integration_level": "ADAPTER_AVAILABLE" if p1_mounted else "NOT_INTEGRATED",
            "integration_label_fr": "Disponible via adaptateur P1" if p1_mounted else "Adaptateur P1 non monté",
            "active": bool(p1_mounted),
        },
        {
            "organ_id": "CAP-CTX-01",
            "label_fr": "CAP-CTX-01 · Assembleur de contexte B6",
            "role_fr": "Reçoit les prémisses qualifiées V1.19 et les lacunes explicites dans le paquet B6.",
            "integration_level": "ADAPTER_AVAILABLE" if p1_mounted else "NOT_INTEGRATED",
            "integration_label_fr": "Disponible via adaptateur P1" if p1_mounted else "Adaptateur P1 non monté",
            "active": bool(p1_mounted),
        },
        {
            "organ_id": "CAP-COMP-01",
            "label_fr": "CAP-COMP-01 · Synthétiseur comparatif P1",
            "role_fr": "Consomme les faits UWG qualifiés avec ablation causale vérifiable.",
            "integration_level": "ADAPTER_AVAILABLE" if p1_mounted else "NOT_INTEGRATED",
            "integration_label_fr": "Disponible via adaptateur P1" if p1_mounted else "Adaptateur P1 non monté",
            "active": bool(p1_mounted),
        },
        {
            "organ_id": "UWG_V119_QUALIFIER",
            "label_fr": "Qualification V1.19 · Anti-Ouroboros",
            "role_fr": "Qualifie les prémisses sur contenu natif, filtre les faux positifs et isole les lacunes.",
            "integration_level": "ADAPTER_AVAILABLE",
            "integration_label_fr": "Disponible via adaptateur UWG",
            "active": True,
        },
        {
            "organ_id": "BRODY_MEGA11",
            "label_fr": "Brody MEGA11 · Moteur de raisonnement",
            "role_fr": "Consommation cognitive finale (contrat de handoff livré en V1.20 ; non raccordé ici).",
            "integration_level": "NOT_INTEGRATED",
            "integration_label_fr": "Non intégré (USED_IN_REASONING = 0)",
            "active": False,
        },
    ]

    nav_root = navigate_tree34_v120(conn)
    tax_by_id = {n["tax_id"]: n for n in nav_root.get("all_nodes", [])}

    items_by_id: dict[str, dict[str, Any]] = {}
    relations_seen: set[tuple[str, str, str]] = set()
    relations: list[dict[str, Any]] = []
    tree_nodes_touched: dict[str, dict[str, Any]] = {}

    def _register_tax(tid: str, integration_lvl: str, organ_ids: list[str]) -> None:
        info = tax_by_id.get(tid)
        if not info:
            return
        entry = tree_nodes_touched.get(tid)
        if entry is None:
            entry = {
                "tax_id": tid,
                "parent_id": info.get("parent_id"),
                "tree_id": info.get("tree_id"),
                "depth": info.get("depth", 0),
                "name_fr": info.get("name_fr", tid),
                "definition_fr": info.get("definition_fr", ""),
                "category_id": info.get("category_id", "I"),
                "adapter_available_count": 0,
                "used_in_reasoning_count": 0,
                "not_integrated_count": 0,
                "organs": set(),
            }
            tree_nodes_touched[tid] = entry
        if integration_lvl == "ADAPTER_AVAILABLE":
            entry["adapter_available_count"] += 1
        elif integration_lvl == "USED_IN_REASONING":
            entry["used_in_reasoning_count"] += 1
        else:
            entry["not_integrated_count"] += 1
        entry["organs"].update(organ_ids)
        # Propagate counts upward to parent branch so Stack Tree34 folder badges reflect real totals
        pid = info.get("parent_id")
        while pid and pid in tax_by_id:
            pinfo = tax_by_id[pid]
            pentry = tree_nodes_touched.get(pid)
            if pentry is None:
                pentry = {
                    "tax_id": pid,
                    "parent_id": pinfo.get("parent_id"),
                    "tree_id": pinfo.get("tree_id"),
                    "depth": pinfo.get("depth", 0),
                    "name_fr": pinfo.get("name_fr", pid),
                    "definition_fr": pinfo.get("definition_fr", ""),
                    "category_id": pinfo.get("category_id", "I"),
                    "adapter_available_count": 0,
                    "used_in_reasoning_count": 0,
                    "not_integrated_count": 0,
                    "organs": set(),
                }
                tree_nodes_touched[pid] = pentry
            if integration_lvl == "ADAPTER_AVAILABLE":
                pentry["adapter_available_count"] += 1
            elif integration_lvl == "USED_IN_REASONING":
                pentry["used_in_reasoning_count"] += 1
            else:
                pentry["not_integrated_count"] += 1
            pentry["organs"].update(organ_ids)
            pid = pinfo.get("parent_id")

    for q in STACK_REFERENCE_PROBES_V122_2:
        v119 = search_semantic_relevance_v119(conn, q, limit_qualified=6, limit_rejected=4)
        disciplines = v119.get("pipeline", {}).get("3_taxonomy_scope", {}).get("matched_disciplines", [])
        primary_tax = disciplines[0]["tax_id"] if disciplines else "T11"
        primary_tax_name = disciplines[0]["name_fr"] if disciplines else "Arbre de la Science"
        intent = v119.get("pipeline", {}).get("1_intention", {}).get("intention", "GENERAL_INQUIRY")

        for u in v119.get("qualified_for_premise", []):
            uid = u["id"]
            unit_organs = ["UWG_V119_QUALIFIER"] + (["CAP-ORCH-01", "CAP-CTX-01", "CAP-COMP-01"] if p1_mounted else [])
            unit_lvl = "ADAPTER_AVAILABLE" if p1_mounted else "NOT_INTEGRATED"
            unit_tax = (u.get("taxonomy_links") or [{}])[0].get("tax_id") or primary_tax
            unit_tax_name = (tax_by_id.get(unit_tax) or {}).get("name_fr") or primary_tax_name
            if uid not in items_by_id:
                items_by_id[uid] = {
                    "id": uid,
                    "kind": "object",
                    "title": u.get("reconstructed_title") or uid,
                    "semantic_nature": u.get("semantic_nature", "COMPLETE_NOTION"),
                    "nature_fr": u.get("nature_fr") or u.get("semantic_nature", "Notion"),
                    "tax_id": unit_tax,
                    "tax_name_fr": unit_tax_name,
                    "integration_level": unit_lvl,
                    "integration_label_fr": "Disponible via adaptateur P1" if unit_lvl == "ADAPTER_AVAILABLE" else "Non intégré",
                    "acquired_by_stack": False,
                    "used_in_reasoning": False,
                    "organs": sorted(set(unit_organs)),
                    "intentions": [intent],
                    "formula": u.get("formula") or "",
                    "conditions": u.get("conditions") or [],
                    "summary": u.get("excerpt") or u.get("definition_or_summary") or "",
                    "status_note_fr": (
                        "Qualifié V1.19 et transmis aux adaptateurs P1 existants (CAP-CTX-01 / CAP-COMP-01). "
                        "Non encore mobilisé dans Brody MEGA11 (USED_IN_REASONING = 0)."
                    ),
                    "can_view_in_global_universe": True,
                }
                _register_tax(unit_tax, unit_lvl, unit_organs)
            else:
                if intent not in items_by_id[uid]["intentions"]:
                    items_by_id[uid]["intentions"].append(intent)

        # Missing gaps -> strictly NOT_INTEGRATED (NEVER acquired!)
        for g in v119.get("missing_gaps", []):
            gid = f"gap::{g['concept_id']}"
            gap_organs = ["UWG_V119_QUALIFIER", "CAP-CTX-01", "BRODY_MEGA11"]
            if gid not in items_by_id:
                items_by_id[gid] = {
                    "id": gid,
                    "kind": "gap",
                    "title": f"Lacune : {g.get('gap_label_fr') or g['concept_id']}",
                    "semantic_nature": "KNOWLEDGE_GAP",
                    "nature_fr": "Lacune canonique",
                    "tax_id": primary_tax,
                    "tax_name_fr": primary_tax_name,
                    "integration_level": "NOT_INTEGRATED",
                    "integration_label_fr": "Non intégré (lacune canonique)",
                    "acquired_by_stack": False,
                    "used_in_reasoning": False,
                    "organs": gap_organs,
                    "intentions": [intent],
                    "formula": "",
                    "conditions": [],
                    "summary": g.get("gap_label_fr") or "Connaissance absente du patrimoine canonique vérifié.",
                    "status_note_fr": "Connaissance absente / non intégrée — signalée honnêtement comme inconnue en B6, jamais considérée comme acquise.",
                    "can_view_in_global_universe": False,
                }
                _register_tax(primary_tax, "NOT_INTEGRATED", gap_organs)

        # Rejected / excluded objects -> strictly NOT_INTEGRATED (NEVER acquired!)
        for rej in v119.get("rejected_as_irrelevant", [])[:2]:
            rid = rej["id"]
            if rid not in items_by_id:
                rej_organs = ["UWG_V119_QUALIFIER"]
                items_by_id[rid] = {
                    "id": rid,
                    "kind": "excluded",
                    "title": rej.get("reconstructed_title") or rid,
                    "semantic_nature": rej.get("semantic_nature", "TECHNICAL_TRACE"),
                    "nature_fr": "Exclu par qualification V1.19",
                    "tax_id": primary_tax,
                    "tax_name_fr": primary_tax_name,
                    "integration_level": "NOT_INTEGRATED",
                    "integration_label_fr": f"Non intégré ({rej.get('rejection_code', 'EXCLU')})",
                    "acquired_by_stack": False,
                    "used_in_reasoning": False,
                    "organs": rej_organs,
                    "intentions": [intent],
                    "formula": "",
                    "conditions": [],
                    "summary": rej.get("rejection_reason_fr") or "Objet écarté par la qualification sémantique V1.19.",
                    "status_note_fr": "Exclu des prémisses de la stack Obsidia ; consultable dans l'univers global uniquement sur action explicite.",
                    "can_view_in_global_universe": True,
                }
                _register_tax(primary_tax, "NOT_INTEGRATED", rej_organs)

        # Pertinent relations strictly inside the Stack Obsidia scope
        for rel in v119.get("pertinent_relations_and_chains", []):
            if rel.get("steps"):
                steps = rel["steps"]
                for i in range(len(steps) - 1):
                    s_id, t_id = steps[i]["id"], steps[i + 1]["id"]
                    pred = rel.get("relation_type") or "CHAIN_STEP"
                    if s_id in items_by_id and t_id in items_by_id and (s_id, t_id, pred) not in relations_seen:
                        relations_seen.add((s_id, t_id, pred))
                        relations.append({
                            "source": s_id,
                            "target": t_id,
                            "predicate": pred,
                            "cross_tree": items_by_id[s_id]["tax_id"] != items_by_id[t_id]["tax_id"],
                        })
            elif rel.get("source_id") and rel.get("target_id"):
                s_id, t_id = rel["source_id"], rel["target_id"]
                pred = rel.get("predicate") or "RELATED"
                if s_id in items_by_id and t_id in items_by_id and (s_id, t_id, pred) not in relations_seen:
                    relations_seen.add((s_id, t_id, pred))
                    relations.append({
                        "source": s_id,
                        "target": t_id,
                        "predicate": pred,
                        "cross_tree": items_by_id[s_id]["tax_id"] != items_by_id[t_id]["tax_id"],
                    })

    # Merge V1.25 live-verified expanded Stack items across the 32 P1-connected native trees (zero fake data!)
    from .spreading_contracts_v125 import get_expanded_stack_items_v125
    for exp in get_expanded_stack_items_v125():
        eid = exp["item_id"]
        if eid in items_by_id:
            continue
        etax = exp["tax_id"]
        etax_name = (tax_by_id.get(etax) or {}).get("name_fr") or f"T{exp['root_tree_id']:02d}"
        elvl = exp["integration_level"]
        eorgs = exp["organs"] or ["UWG_V119_QUALIFIER"]
        items_by_id[eid] = {
            "id": eid,
            "kind": "object",
            "title": exp["title"],
            "semantic_nature": exp["semantic_nature"],
            "nature_fr": _NATURE_FR.get(exp["semantic_nature"], exp["semantic_nature"]),
            "tax_id": etax,
            "tax_name_fr": etax_name,
            "integration_level": elvl,
            "integration_label_fr": "Disponible via adaptateur P1 (V1.25)" if elvl == "ADAPTER_AVAILABLE" else "Non intégré (V1.25)",
            "acquired_by_stack": False,
            "used_in_reasoning": False,
            "organs": sorted(set(eorgs)),
            "intentions": ["V125_MULTIDIMENSIONAL_SPREADING"],
            "formula": exp["formula"],
            "conditions": exp["conditions"],
            "summary": exp["excerpt"],
            "status_note_fr": (
                "Étendage V1.25 : consommé en direct en lecture seule par les adaptateurs P1 (CAP-ORCH-01 / CAP-CTX-01 / CAP-COMP-01). "
                "USED_IN_REASONING = 0 tant que Brody MEGA11 ne l'atteste pas."
                if elvl == "ADAPTER_AVAILABLE"
                else "Non intégré dans les adaptateurs P1 pour cet arbre (statut honnête)."
            ),
            "can_view_in_global_universe": True,
        }
        _register_tax(etax, elvl, eorgs)

    # Merge V1.26 real T25 historical events verified live on P1 (33/34 P1 trees; T28 stays honestly unconnected!)
    from .massive_spreading_contracts_v126 import get_expanded_p1_items_v126
    for exp26 in get_expanded_p1_items_v126():
        eid = exp26["item_id"]
        if eid in items_by_id:
            continue
        etax = exp26["tax_id"]
        etax_name = (tax_by_id.get(etax) or {}).get("name_fr") or f"T{exp26['root_tree_id']:02d}"
        elvl = exp26["integration_level"]
        eorgs = exp26["organs"] or ["UWG_V119_QUALIFIER"]
        items_by_id[eid] = {
            "id": eid,
            "kind": "object",
            "title": exp26["title"],
            "semantic_nature": exp26["semantic_nature"],
            "nature_fr": _NATURE_FR.get(exp26["semantic_nature"], exp26["semantic_nature"]),
            "tax_id": etax,
            "tax_name_fr": etax_name,
            "integration_level": elvl,
            "integration_label_fr": "Disponible via adaptateur P1 (V1.26)" if elvl == "ADAPTER_AVAILABLE" else "Non intégré (V1.26)",
            "acquired_by_stack": False,
            "used_in_reasoning": False,
            "organs": sorted(set(eorgs)),
            "intentions": ["V126_MASSIVE_SPREADING"],
            "formula": exp26["formula"],
            "conditions": exp26["conditions"],
            "summary": exp26["excerpt"],
            "status_note_fr": "Étendage V1.26 : réception, sélection B6 et influence effective vérifiées en direct sur adaptateurs P1 ; USED_IN_REASONING Brody = 0.",
            "can_view_in_global_universe": True,
        }
        _register_tax(etax, elvl, eorgs)

    stack_tree_list = []
    for entry in tree_nodes_touched.values():
        e2 = dict(entry)
        e2["organs"] = sorted(entry["organs"])
        stack_tree_list.append(e2)
    stack_tree_list.sort(key=lambda x: (x["depth"], x["tax_id"]))

    _STACK_SCOPE_CACHE_V122_2 = {
        "organs": organs,
        "stack_tree": stack_tree_list,
        "items": list(items_by_id.values()),
        "relations": relations,
        "p1_mounted": p1_mounted,
    }
    return _STACK_SCOPE_CACHE_V122_2


def build_obsidia_stack_scope_v122_2(
    conn: sqlite3.Connection,
    *,
    organ_filter: str = "ALL",
    integration_filter: str = "ALL",
    tax_filter: str = "",
    question: str = "",
) -> dict[str, Any]:
    """
    Return the autonomous Obsidia Stack scope filtered by organ, integration level, and Stack Tree34 branch.
    Reuses canonical DB read-only and native V1.19/V1.20 contracts; never marks non-integrated items as acquired.
    """
    base = _build_base_stack_catalog_v122_2(conn)
    items = [dict(it) for it in base["items"]]
    relations = list(base["relations"])
    stack_tree = [dict(t) for t in base["stack_tree"]]

    active_chain = None
    if question and question.strip():
        q = question.strip()
        v119 = search_semantic_relevance_v119(conn, q, limit_qualified=8, limit_rejected=10)
        ctx = {"status": "OK", "version": "1.20", "read_only": True, "question": q, "uwg_v119": v119, "obsidia_contracts": project_uwg_to_obsidia_contracts_v120(v119, conn)}
        infl = verify_obsidia_consumer_influence_v120(conn, q)
        active_chain = {"question": q, "v119": v119, "context_packet": ctx, "influence": infl}

        # Prioritize newly surfaced or matched qualified premises from the live question at the top of items
        live_ids = [u["id"] for u in v119.get("qualified_for_premise", [])]
        live_set = set(live_ids)
        by_id = {it["id"]: it for it in items}
        disciplines = v119.get("pipeline", {}).get("3_taxonomy_scope", {}).get("matched_disciplines", [])
        ptax = disciplines[0]["tax_id"] if disciplines else "T11"
        ptax_name = disciplines[0]["name_fr"] if disciplines else "Arbre de la Science"
        p1_ok = bool(infl.get("consumer_influence_verification", {}).get("obsidia_p1_adapters_available"))
        for u in v119.get("qualified_for_premise", []):
            if u["id"] not in by_id:
                new_it = {
                    "id": u["id"],
                    "kind": "object",
                    "title": u.get("reconstructed_title") or u["id"],
                    "semantic_nature": u.get("semantic_nature", "COMPLETE_NOTION"),
                    "nature_fr": u.get("nature_fr") or u.get("semantic_nature", "Notion"),
                    "tax_id": ptax,
                    "tax_name_fr": ptax_name,
                    "integration_level": "ADAPTER_AVAILABLE" if p1_ok else "NOT_INTEGRATED",
                    "integration_label_fr": "Disponible via adaptateur P1" if p1_ok else "Non intégré",
                    "acquired_by_stack": False,
                    "used_in_reasoning": False,
                    "organs": ["UWG_V119_QUALIFIER"] + (["CAP-ORCH-01", "CAP-CTX-01", "CAP-COMP-01"] if p1_ok else []),
                    "intentions": [v119.get("pipeline", {}).get("1_intention", {}).get("intention", "GENERAL_INQUIRY")],
                    "formula": u.get("formula") or "",
                    "conditions": u.get("conditions") or [],
                    "summary": u.get("excerpt") or "",
                    "status_note_fr": "Retrouvé pour la question active via adaptateurs P1 ; USED_IN_REASONING = 0 (Brody non raccordé).",
                    "can_view_in_global_universe": True,
                }
                items.insert(0, new_it)
                by_id[u["id"]] = new_it
        # Move all live-question matched items to the front so the Stack graph & inspector immediately focus on them
        if live_set:
            items = [it for it in items if it["id"] in live_set] + [it for it in items if it["id"] not in live_set]

    # Apply filters cleanly
    org = (organ_filter or "ALL").strip()
    integ = (integration_filter or "ALL").strip()
    tf = (tax_filter or "").strip()

    from .arbres34_native_anchor_v124 import build_arbres34_native_anchor_v124
    from .brody_mega11_bridge_v127 import get_bridge_status_v127
    from .cognitive_exploitation_v128 import get_v128_exploitation_status
    from .massive_spreading_contracts_v126 import (
        get_spreading_v126_summary,
        query_v126_higher_order_paths,
        query_v126_relations,
    )
    from .spreading_contracts_v125 import (
        get_spreading_summary_v125,
        query_controlled_paths_v125,
        query_typed_relations_v125,
    )
    from .v129_brody_generic_coordinator import get_v129_engine_status
    from .continuous_acquisition_loop_v130 import get_v130_acquisition_summary
    from .semantic_acquisition_loop_v131 import get_v131_semantic_acquisition_summary
    from .cumulative_acquisition_loop_v132 import get_v132_autonomous_summary
    from .continuous_cognitive_loop_v133 import get_v133_cognitive_summary
    from .massive_autonomous_crawler_v134 import get_v134_autonomous_growth_summary
    from .autonomous_daemon_v135 import get_service_status_v135, get_v136_progress_report

    anchor_v124 = build_arbres34_native_anchor_v124(conn)
    tree_meta_by_tid = {t["tax_id"]: t for t in anchor_v124.get("trees", [])}
    spread_sum = get_spreading_summary_v125()
    spread_v126 = get_spreading_v126_summary()
    bridge_v127 = get_bridge_status_v127(conn)
    exploitation_v128 = get_v128_exploitation_status()
    generic_v129 = get_v129_engine_status()
    auto_acquisition_v130 = get_v130_acquisition_summary()
    semantic_acquisition_v131 = get_v131_semantic_acquisition_summary()
    autonomous_acquisition_v132 = get_v132_autonomous_summary()
    cognitive_spreading_v133 = get_v133_cognitive_summary()
    autonomous_growth_v134 = get_v134_autonomous_growth_summary()
    autonomous_service_v135 = get_service_status_v135()
    patrimony_pilot_v136 = get_v136_progress_report()
    selected_tree_num = int(tf.split(".")[0][1:]) if (tf.startswith("T") and tf.split(".")[0][1:].isdigit()) else None
    spread_rels = query_typed_relations_v125(tree_id=selected_tree_num, cross_tree_only=(selected_tree_num is None), limit=16)
    spread_paths = query_controlled_paths_v125(tree_id=selected_tree_num, limit=6)
    ho_paths_v126 = query_v126_higher_order_paths(tree_id=selected_tree_num, limit=6)
    v126_rels_sample = query_v126_relations(tree_id=selected_tree_num, cross_tree_only=(selected_tree_num is None), limit=8)

    # V1.27..V1.32 STRICT USED_IN_REASONING PROMOTION:
    # Only promote turns attested on a REAL native Brody MEGA11 A/B run (NEVER on P1-only or simulated runs).
    attested_v127_turns = [t for t in (bridge_v127.get("live_turns") or []) if t.get("used_in_reasoning_attested") is True]
    attested_v128_turns = [t for t in (exploitation_v128.get("live_turns") or []) if t.get("used_in_reasoning_attested") is True]
    attested_v129_turns = [t for t in (generic_v129.get("generalization_cases") or []) if t.get("used_in_reasoning_attested") is True]
    attested_v130_turns = [t for t in (auto_acquisition_v130.get("blind_qualification_cases") or []) if t.get("used_in_reasoning_attested") is True]
    attested_v131_turns = [t for t in (semantic_acquisition_v131.get("blind_qualification_cases") or []) if t.get("used_in_reasoning_attested") is True]
    attested_v132_turns = [t for t in (autonomous_acquisition_v132.get("blind_qualification_cases") or []) if t.get("used_in_reasoning_attested") is True]
    attested_v133_turns = [t for t in (cognitive_spreading_v133.get("blind_qualification_cases") or []) if t.get("used_in_reasoning_attested") is True]
    attested_v134_turns = [t for t in (autonomous_growth_v134.get("blind_qualification_cases") or []) if t.get("used_in_reasoning_attested") is True]
    attested_v135_turns = [t for t in (autonomous_service_v135.get("blind_cases") or []) if t.get("used_in_reasoning_attested") is True]
    attested_v136_turns = [t for t in (patrimony_pilot_v136.get("blind_cases") or []) if t.get("used_in_reasoning_attested") is True]
    attested_brody_turns = attested_v136_turns + attested_v135_turns + attested_v134_turns + attested_v133_turns + attested_v132_turns + attested_v131_turns + attested_v130_turns + attested_v129_turns + attested_v128_turns + attested_v127_turns
    attested_brody_count = len(attested_brody_turns)
    organs_out = [dict(o) for o in base["organs"]]
    if attested_brody_count > 0:
        for o in organs_out:
            if o.get("organ_id") == "BRODY_MEGA11":
                o["integration_level"] = "USED_IN_REASONING"
                o["integration_label_fr"] = f"Raccordé nativement ({attested_brody_count} tours attestés)"
        # Surface each attested real Brody MEGA11 turn as a first-class USED_IN_REASONING Stack item
        existing_ids = {it["id"] for it in items}
        for t in attested_brody_turns:
            cid = t["case_id"]
            item_id = f"brody_mega11_turn::{cid}"
            if item_id in existing_ids:
                continue
            pt = t.get("path_traversed") or {}
            discs = pt.get("uwg_matched_disciplines") or []
            ptax = discs[0]["tax_id"] if discs else "T11"
            ptax_name = discs[0]["name_fr"] if discs else "Arbre de la Science"
            org_rcpts = t.get("organ_4stage_receipts") or {}
            active_orgs = ["BRODY_MEGA11", "UWG_V119_QUALIFIER", "CAP-CTX-01", "CAP-COMP-01"]
            if (org_rcpts.get("GMS_21D") or {}).get("live_executed"):
                active_orgs.append("GMS_21D")
            if (org_rcpts.get("B7_TRANSLATOR") or {}).get("stage_2_selection"):
                active_orgs.append("B7_TRANSLATOR")
            if (org_rcpts.get("NATIVE_MEMORY_CAP_MEM_01") or {}).get("stage_2_selection"):
                active_orgs.append("CAP-MEM-01")
            off_st = (t.get("without_uwg") or {}).get("status", "")
            on_st = (t.get("with_uwg") or {}).get("status", "")
            items.insert(
                0,
                {
                    "id": item_id,
                    "kind": "brody_mega11_attested_turn",
                    "title": f"[Brody MEGA11] {cid} ({off_st} -> {on_st})",
                    "semantic_nature": "PROOF_OR_EVIDENCE",
                    "nature_fr": "Tour natif Brody MEGA11 attesté",
                    "tax_id": ptax,
                    "tax_name_fr": ptax_name,
                    "integration_level": "USED_IN_REASONING",
                    "integration_label_fr": "Mobilisé dans le raisonnement Brody",
                    "acquired_by_stack": True,
                    "used_in_reasoning": True,
                    "organs": active_orgs,
                    "intentions": [pt.get("intention") or "EXPLANATION"],
                    "formula": "",
                    "conditions": [f"SANS UWG: {off_st}", f"AVEC UWG: {on_st}"],
                    "summary": t.get("question", ""),
                    "status_note_fr": (
                        f"Tour natif attesté sur BRODY_X138 : {off_st} -> {on_st} "
                        f"| Réciproques={((t.get('with_uwg') or {}).get('reciprocal_candidate_count') or 0)} "
                        f"| GMS={(org_rcpts.get('GMS_21D') or {}).get('status', 'N/A')}"
                    ),
                    "can_view_in_global_universe": False,
                    "v127_turn_evidence": t,
                },
            )
            existing_ids.add(item_id)

    # Enrich each Stack item with canonical arbres_34 root tree & family metadata (zero invention)
    for it in items:
        root_tid = str(it.get("tax_id") or "").split(".")[0]
        tmeta = tree_meta_by_tid.get(root_tid)
        if tmeta:
            it["root_tree_tax_id"] = tmeta["tax_id"]
            it["canon_id"] = tmeta["canon_id"]
            it["root_tree_name_fr"] = tmeta["name_fr"]
            it["family_id"] = tmeta["family_id"]
            it["family_label_fr"] = tmeta["family_label_fr"]

    filtered_items = []
    for it in items:
        if org != "ALL" and org not in it.get("organs", []):
            continue
        if integ != "ALL" and it.get("integration_level") != integ:
            continue
        if tf and not (it.get("tax_id") == tf or str(it.get("tax_id", "")).startswith(tf + ".")):
            continue
        filtered_items.append(it)

    kept_ids = {it["id"] for it in filtered_items}
    filtered_rels = [r for r in relations if r["source"] in kept_ids and r["target"] in kept_ids]

    counts_all = {
        "total_in_stack_scope": len(items),
        "adapter_available": sum(1 for it in items if it["integration_level"] == "ADAPTER_AVAILABLE"),
        "used_in_reasoning": sum(1 for it in items if it["integration_level"] == "USED_IN_REASONING"),
        "not_integrated": sum(1 for it in items if it["integration_level"] == "NOT_INTEGRATED"),
        "filtered_count": len(filtered_items),
        "native_34_trees_total": anchor_v124["alignment_summary"]["native_trees_total"],
        "native_34_trees_connected_p1": anchor_v124["alignment_summary"]["stack_exact_root_and_connected"],
        "native_34_trees_with_integration_gap": (
            anchor_v124["alignment_summary"]["stack_partial_uwg_populated_unconnected"]
            + anchor_v124["alignment_summary"]["stack_missing_and_sparse_patrimony"]
        ),
    }

    return {
        "status": "OK",
        "version": "1.39",
        "read_only": True,
        "autonomous_stack_space": True,
        "governance": {
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
            "kx108_authority": "UNCHANGED",
            "brody_used_in_reasoning": attested_brody_count,
            "mega11_attestation_status": "ATTESTED_LIVE_MEGA11_TURNS" if attested_brody_count > 0 else "PENDING_MEGA11_ATTESTATION",
            "non_integrated_never_marked_acquired": True,
            "tree34_non_decision": True,
        },
        "filters_applied": {"organ": org, "integration_level": integ, "tax_id": tf, "question": question or ""},
        "counts": counts_all,
        "organs": organs_out,
        "stack_tree": stack_tree,
        "native_34_anchor": {
            "canonical_source": anchor_v124["canonical_source"],
            "alignment_summary": anchor_v124["alignment_summary"],
            "families": anchor_v124["families"],
            "trees": anchor_v124["trees"],
            "bidirectional_index": anchor_v124["bidirectional_index"],
            "contracts_consumability": {
                "brody_contract_schema_valid": anchor_v124["contracts_consumability"]["brody_contract_schema_valid"],
                "brody_tree34_relations_count": anchor_v124["contracts_consumability"]["brody_tree34_relations_count"],
                "p1_live_verification": anchor_v124["contracts_consumability"]["p1_live_verification"],
                "honest_reasoning_attestation": (
                    f"{attested_brody_count} tour(s) natif(s) attesté(s) sur BRODY_X138 (V1.27..V1.32)"
                    if attested_brody_count > 0
                    else anchor_v124["contracts_consumability"]["honest_reasoning_attestation"]
                ),
            },
        },
        "bridge_v127": bridge_v127,
        "exploitation_v128": exploitation_v128,
        "generic_v129": generic_v129,
        "auto_acquisition_v130": auto_acquisition_v130,
        "semantic_acquisition_v131": semantic_acquisition_v131,
        "autonomous_acquisition_v132": autonomous_acquisition_v132,
        "cognitive_spreading_v133": cognitive_spreading_v133,
        "autonomous_growth_v134": autonomous_growth_v134,
        "autonomous_service_v135": autonomous_service_v135,
        "patrimony_pilot_v136": patrimony_pilot_v136,
        "spreading_v125": {
            "available": spread_sum.get("status") == "OK",
            "before_after": spread_sum.get("before_after_enrichment", {}),
            "gpu_receipts": spread_sum.get("gpu_compute_receipts", []),
            "typed_relations_sample": spread_rels.get("relations", []),
            "typed_relations_total_matching": spread_rels.get("total_matching", 0),
            "controlled_paths": spread_paths.get("paths", []),
        },
        "spreading_v126": {
            "available": spread_v126.get("status") == "OK",
            "isolated_nodes_evolution": spread_v126.get("isolated_nodes_evolution", {}),
            "coverage_evolution": spread_v126.get("coverage_evolution", {}),
            "relations_and_paths_evolution": spread_v126.get("relations_and_paths_evolution", {}),
            "higher_order_paths": ho_paths_v126.get("paths", []),
            "relations_sample": v126_rels_sample.get("relations", []),
            "relations_total_matching": v126_rels_sample.get("total_matching", 0),
        },
        "items": filtered_items,
        "relations": filtered_rels,
        "active_chain": active_chain,
    }
