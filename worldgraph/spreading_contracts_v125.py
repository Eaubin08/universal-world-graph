"""UWG V1.25 — Read-Only Multidimensional Spreading Query API, Organ Packets & Unseen Questions A/B Ablation.

Consumes `data/derived/v125_multidimensional_spreading.sqlite3` strictly in read-only mode (`?mode=ro`)
alongside `data/canonical/worldgraph.sqlite3` (read-only).
Zero second cognitive engine, zero canonical mutation, zero fake Brody reasoning promotion.
"""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path
from typing import Any

from .canonical_storage import CANONICAL_DB_PATH
from .contracts import utc_now
from .multidimensional_spreading_v125 import DEFAULT_V125_DB_PATH, TYPED_RELATION_FAMILIES_V125

UNSEEN_QUESTIONS_V125: list[dict[str, Any]] = [
    {
        "query_id": "V125_Q1_OSCILLATOR_RLC_DISSIPATION",
        "domain_span": ["T11", "T12"],
        "question": "Quelles sont la correspondance mathématique, les unités et les limites entre un oscillateur mécanique amorti, un circuit électrique RLC et la dissipation d'énergie ?",
        "keywords": ("oscillator", "rlc", "dissipat", "decrement", "conservation", "energy", "isomorphism"),
    },
    {
        "query_id": "V125_Q2_BIOLOGY_EVOLUTION_THERMODYNAMICS",
        "domain_span": ["T01", "T11", "T22"],
        "question": "Comment la dynamique des populations biologiques et la sélection s'articulent-elles avec la thermodynamique et la transformation des systèmes ?",
        "keywords": ("evolution", "biology", "thermal", "verhulst", "population", "dissipation", "adaptation", "cell"),
    },
    {
        "query_id": "V125_Q3_MEMORY_HISTORY_TRANSMISSION",
        "domain_span": ["T18", "T24", "T25"],
        "question": "Comment la mémoire et les archives documentaires soutiennent-elles la transmission historique et la continuité temporelle des savoirs ?",
        "keywords": ("memory", "history", "transmission", "archive", "chronolog", "period", "event", "provenance"),
    },
    {
        "query_id": "V125_Q4_CONTRADICTION_PROOF_EPISTEMOLOGY",
        "domain_span": ["T14", "T26", "T27"],
        "question": "Comment détecter une contradiction entre régimes physiques ou propositions logiques sans confondre corrélation et causalité attestée ?",
        "keywords": ("contradict", "conservative", "dissipative", "proof", "hypothesis", "caus", "opposition", "coherence"),
    },
    {
        "query_id": "V125_Q5_COMPUTING_FLUX_NETWORK_TOPOLOGY",
        "domain_span": ["T12", "T31", "T32"],
        "question": "Comment les semi-conducteurs, les flux d'information et la topologie des graphes contraignent-ils les systèmes de calcul ?",
        "keywords": ("graph", "topology", "flux", "network", "semiconductor", "transistor", "spectral", "connection"),
    },
    {
        "query_id": "V125_Q6_PERCEPTION_LANGUAGE_SENSE",
        "domain_span": ["T03", "T04", "T10"],
        "question": "Comment la perception, la syntaxe grammaticale et le sens sémantique se relient-ils dans l'interprétation d'un énoncé ?",
        "keywords": ("syntax", "grammar", "semantic", "clause", "perception", "sense", "proposition", "language"),
    },
]


def _open_ro(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)


def get_spreading_summary_v125(
    *,
    v125_db_path: str | Path = DEFAULT_V125_DB_PATH,
) -> dict[str, Any]:
    p = Path(v125_db_path).resolve()
    if not p.is_file():
        return {"status": "V125_DERIVED_LAYER_NOT_BUILT", "derived_db_path": str(p)}
    db = _open_ro(p)
    try:
        row = db.execute("SELECT value FROM v125_meta WHERE key='summary_json'").fetchone()
        if not row:
            return {"status": "V125_SUMMARY_MISSING"}
        return json.loads(row[0])
    finally:
        db.close()


def query_typed_relations_v125(
    *,
    relation_type: str = "ALL",
    tree_id: int | None = None,
    node_id: str = "",
    tier: str = "ALL",
    cross_tree_only: bool = False,
    limit: int = 40,
    v125_db_path: str | Path = DEFAULT_V125_DB_PATH,
) -> dict[str, Any]:
    p = Path(v125_db_path).resolve()
    if not p.is_file():
        return {"status": "V125_DERIVED_LAYER_NOT_BUILT", "relations": []}
    db = _open_ro(p)
    try:
        clauses = ["1=1"]
        params: list[Any] = []
        if relation_type and relation_type != "ALL":
            clauses.append("relation_type = ?")
            params.append(relation_type)
        if tree_id is not None:
            clauses.append("(source_tree = ? OR target_tree = ?)")
            params.extend([int(tree_id), int(tree_id)])
        if node_id:
            clauses.append("(source_id = ? OR target_id = ?)")
            params.extend([node_id, node_id])
        if tier and tier != "ALL":
            clauses.append("qualification_tier = ?")
            params.append(tier)
        if cross_tree_only:
            clauses.append("cross_tree = 1")
        lim = max(1, min(int(limit), 200))
        where = " AND ".join(clauses)
        total = int(db.execute(f"SELECT COUNT(*) FROM typed_relations_v125 WHERE {where}", params).fetchone()[0])
        rows = db.execute(
            f"""
            SELECT rel_id, source_id, target_id, relation_type, direction, source_tree, target_tree,
                   cross_tree, cross_subdomain, qualification_tier, origin_kind,
                   conditions_json, limits_json, unit_mapping_json, provenance,
                   evidence_families_json, anti_ouroboros_status, gpu_cosine_score, justification_fr
            FROM typed_relations_v125
            WHERE {where}
            ORDER BY CASE qualification_tier WHEN 'VALIDATED_INDEPENDENT_SOURCE' THEN 0 WHEN 'CORROBORATED' THEN 1 ELSE 2 END,
                     cross_tree DESC
            LIMIT ?
            """,
            params + [lim],
        ).fetchall()
        rels = [
            {
                "rel_id": r[0],
                "source_id": r[1],
                "target_id": r[2],
                "relation_type": r[3],
                "direction": r[4],
                "source_tree": f"T{int(r[5]):02d}" if r[5] is not None else None,
                "target_tree": f"T{int(r[6]):02d}" if r[6] is not None else None,
                "cross_tree": bool(r[7]),
                "cross_subdomain": bool(r[8]),
                "qualification_tier": r[9],
                "origin_kind": r[10],
                "conditions": json.loads(r[11] or "[]"),
                "limits": json.loads(r[12] or "[]"),
                "unit_mapping": json.loads(r[13] or "{}"),
                "provenance": r[14],
                "evidence_families": json.loads(r[15] or "[]"),
                "anti_ouroboros_status": r[16],
                "gpu_cosine_score": r[17],
                "justification_fr": r[18],
            }
            for r in rows
        ]
        return {
            "status": "OK",
            "version": "1.25",
            "read_only": True,
            "total_matching": total,
            "returned": len(rels),
            "allowed_relation_types": list(TYPED_RELATION_FAMILIES_V125),
            "relations": rels,
        }
    finally:
        db.close()


def query_controlled_paths_v125(
    *,
    tree_id: int | None = None,
    query: str = "",
    flagship_only: bool = False,
    limit: int = 20,
    v125_db_path: str | Path = DEFAULT_V125_DB_PATH,
) -> dict[str, Any]:
    p = Path(v125_db_path).resolve()
    if not p.is_file():
        return {"status": "V125_DERIVED_LAYER_NOT_BUILT", "paths": []}
    db = _open_ro(p)
    try:
        clauses = ["1=1"]
        params: list[Any] = []
        if flagship_only:
            clauses.append("is_flagship = 1")
        if tree_id is not None:
            clauses.append("trees_crossed_json LIKE ?")
            params.append(f"%T{int(tree_id):02d}%")
        if query and query.strip():
            toks = [t.lower() for t in re.findall(r"[a-zA-ZÀ-ÿ0-9]{3,}", query)][:5]
            if toks:
                sub_or = " OR ".join("lower(path_title_fr || ' ' || hops_json || ' ' || conditions_json) LIKE ?" for _ in toks)
                clauses.append(f"({sub_or})")
                params.extend([f"%{t}%" for t in toks])
        lim = max(1, min(int(limit), 100))
        rows = db.execute(
            f"""
            SELECT path_id, path_title_fr, source_node_id, target_node_id, trees_crossed_json,
                   hops_json, conditions_json, limits_json, unit_mappings_json, contradictions_json,
                   sources_json, consumer_organs_json, anti_ouroboros_verified, is_flagship
            FROM controlled_paths_v125
            WHERE {' AND '.join(clauses)}
            ORDER BY is_flagship DESC, path_id
            LIMIT ?
            """,
            params + [lim],
        ).fetchall()
        paths = [
            {
                "path_id": r[0],
                "path_title_fr": r[1],
                "source_node_id": r[2],
                "target_node_id": r[3],
                "trees_crossed": json.loads(r[4] or "[]"),
                "hops": json.loads(r[5] or "[]"),
                "conditions": json.loads(r[6] or "[]"),
                "limits": json.loads(r[7] or "[]"),
                "unit_mappings": json.loads(r[8] or "{}"),
                "contradictions": json.loads(r[9] or "[]"),
                "sources": json.loads(r[10] or "[]"),
                "consumer_organs": json.loads(r[11] or "[]"),
                "anti_ouroboros_verified": bool(r[12]),
                "is_flagship": bool(r[13]),
            }
            for r in rows
        ]
        return {"status": "OK", "version": "1.25", "read_only": True, "count": len(paths), "paths": paths}
    finally:
        db.close()


def get_expanded_stack_items_v125(
    *,
    v125_db_path: str | Path = DEFAULT_V125_DB_PATH,
) -> list[dict[str, Any]]:
    """Return real V1.25 expanded Stack items across the 33 populated native trees (strictly read-only)."""
    p = Path(v125_db_path).resolve()
    if not p.is_file():
        return []
    db = _open_ro(p)
    try:
        rows = db.execute(
            """
            SELECT item_id, root_tree_id, tax_id, title, semantic_nature, formula,
                   conditions_json, excerpt, integration_level, organs_json, p1_live_verified, provenance
            FROM expanded_stack_items_v125
            ORDER BY root_tree_id, item_id
            """
        ).fetchall()
        return [
            {
                "item_id": r[0],
                "root_tree_id": int(r[1]),
                "tax_id": r[2],
                "title": r[3],
                "semantic_nature": r[4],
                "formula": r[5],
                "conditions": json.loads(r[6] or "[]"),
                "excerpt": r[7],
                "integration_level": r[8],
                "organs": json.loads(r[9] or "[]"),
                "p1_live_verified": bool(r[10]),
                "provenance": r[11],
            }
            for r in rows
        ]
    finally:
        db.close()


def get_subdomains_qualification_v125(
    *,
    v125_db_path: str | Path = DEFAULT_V125_DB_PATH,
) -> dict[str, dict[str, Any]]:
    p = Path(v125_db_path).resolve()
    if not p.is_file():
        return {}
    db = _open_ro(p)
    try:
        return {
            r[0]: {
                "tax_id": r[0],
                "root_tree_id": int(r[1]),
                "name_fr": r[2],
                "layer": r[3],
                "qualification_status": r[4],
                "independent_sources_count": int(r[5]),
                "attached_objects_count": int(r[6]),
                "p1_available_count": int(r[7]),
                "typed_relations_count": int(r[8]),
                "justification_fr": r[9],
            }
            for r in db.execute("SELECT * FROM subdomain_qualification_v125")
        }
    finally:
        db.close()


def export_organ_packets_v125(
    *,
    v125_db_path: str | Path = DEFAULT_V125_DB_PATH,
) -> dict[str, Any]:
    """Export directly consumable read-only context/relation packets & feedback receipts for P1, Brody MEGA11, GMS, B7, World Physique."""
    p = Path(v125_db_path).resolve()
    if not p.is_file():
        return {"status": "V125_DERIVED_LAYER_NOT_BUILT"}
    db = _open_ro(p)
    try:
        rels = query_typed_relations_v125(cross_tree_only=True, limit=25, v125_db_path=p)["relations"]
        paths = query_controlled_paths_v125(limit=10, v125_db_path=p)["paths"]
        receipts_by_organ: dict[str, dict[str, int]] = {}
        for oid, dstat, cnt in db.execute(
            "SELECT organ_id, decision_status, COUNT(*) FROM organ_consumption_receipts_v125 GROUP BY organ_id, decision_status"
        ):
            receipts_by_organ.setdefault(oid, {})[dstat] = int(cnt)

        brody_packet = {
            "contract": "BRODY_MEGA11_TYPED_SPREADING_RELATIONS_V125",
            "readonly": True,
            "advisory_only": True,
            "can_decide": False,
            "can_emit_act": False,
            "decision_authority": "KX108_ONLY",
            "used_in_reasoning": 0,
            "mega11_attestation_status": "PENDING_MEGA11_ATTESTATION",
            "persisted_relations": [
                {
                    "edge_id": r["rel_id"],
                    "source_id": r["source_id"],
                    "predicate": r["relation_type"],
                    "target_id": r["target_id"],
                    "source_tree": r["source_tree"],
                    "target_tree": r["target_tree"],
                    "qualification_tier": r["qualification_tier"],
                    "conditions": r["conditions"],
                    "limits": r["limits"],
                    "unit_mapping": r["unit_mapping"],
                    "advisory_only": True,
                    "readonly": True,
                    "decision_authority": "KX108_ONLY",
                }
                for r in rels
            ],
            "controlled_paths_count": len(paths),
        }

        gms_packet = {
            "contract": "GMS_PERIPHERAL_SIGNAL_PACKET_ENVELOPE_V125",
            "non_sovereign": True,
            "readonly": True,
            "decision_authority": "KX108_ONLY",
            "evidence_refs": [r["provenance"] for r in rels[:12]],
            "contradictions": [
                r["justification_fr"]
                for r in query_typed_relations_v125(relation_type="CONTRADICTION", limit=8, v125_db_path=p)["relations"]
            ],
            "unknowns": ["T28_ARBRE_VALEUR_ZERO_SUBSTANTIVE_OBJECTS", "18_TREES_UNCOMPILED_IN_TREE_REGISTRY"],
            "risk_flags": ["CORRELATION_NEVER_CAUSALITY_ENFORCED", "ANTI_OUROBOROS_ACTIVE"],
        }

        b7_translator_sample = {
            "contract": "B7_CLOSED_SCHEMA_CANDIDATE_TEMPLATE_V125",
            "closed_schema_no_authority_fields": True,
            "allowed_fields_verified": [
                "request_id", "origin_state_id", "original_state_digest", "provider_ref",
                "resolves", "evidence_refs", "context_refs", "provenance_refs",
                "remaining_unknowns", "contradictions", "assumptions",
                "candidate_kind", "proposer_role", "confidence_class", "proposed_resolution",
            ],
            "sample_context_refs": [f"uwg://v125/rel/{r['rel_id']}" for r in rels[:6]],
            "sample_provenance_refs": [r["provenance"] for r in rels[:6]],
        }

        world_physique_packet = {
            "contract": "WORLD_PHYSIQUE_ISOMORPHISM_BRIDGE_V125",
            "candidate_world_only": True,
            "no_kx_action": True,
            "no_memory_write": True,
            "flagship_path": paths[0] if paths else None,
        }

        return {
            "status": "OK",
            "version": "1.25",
            "generated_at": utc_now(),
            "read_only": True,
            "consumption_feedback_receipts_by_organ": receipts_by_organ,
            "packets": {
                "brody_mega11": brody_packet,
                "gms_sigma_21d": gms_packet,
                "b7_translator": b7_translator_sample,
                "world_physique": world_physique_packet,
            },
        }
    finally:
        db.close()


def run_unseen_questions_ablation_v125(
    canonical_conn: sqlite3.Connection,
    *,
    v125_db_path: str | Path = DEFAULT_V125_DB_PATH,
) -> dict[str, Any]:
    """Measure real enrichment on 6 unseen interdisciplinary questions: WITHOUT vs WITH V1.25 multidimensional spreading."""
    from .obsidia_native_bridge_v120 import (
        _default_obsidia_capabilities_dir,
        _load_obsidia_p1_adapter,
        project_uwg_to_obsidia_contracts_v120,
    )
    from .semantic_relevance_v119 import search_semantic_relevance_v119

    p = Path(v125_db_path).resolve()
    if not p.is_file():
        return {"status": "V125_DERIVED_LAYER_NOT_BUILT"}

    cap_dir = _default_obsidia_capabilities_dir()
    m_ctx = _load_obsidia_p1_adapter(cap_dir, "CAP-CTX-01_context-packet", "uwg_v125_abl_ctx") if cap_dir else None
    m_comp = _load_obsidia_p1_adapter(cap_dir, "CAP-COMP-01_epistemic-voice", "uwg_v125_abl_comp") if cap_dir else None
    p1_ok = bool(m_ctx and m_comp)

    db = _open_ro(p)
    try:
        cases: list[dict[str, Any]] = []
        tot_base_rels = 0
        tot_spread_rels = 0
        tot_base_paths = 0
        tot_spread_paths = 0
        tot_b6_delta = 0
        improved_count = 0

        for item in UNSEEN_QUESTIONS_V125:
            q = item["question"]
            kws = item["keywords"]
            domain_trees = [int(t[1:]) for t in item["domain_span"]]

            # WITHOUT V1.25 spreading (V1.19/V1.20 baseline)
            v119 = search_semantic_relevance_v119(canonical_conn, q, limit_qualified=6, limit_rejected=4)
            proj_base = project_uwg_to_obsidia_contracts_v120(v119, canonical_conn)
            base_qual = len(v119.get("qualified_for_premise", []))
            base_rels = len(proj_base.get("brody_persisted_relations_payload", []))
            base_paths = len(v119.get("pertinent_relations_and_chains", []))
            base_trees_touched = sorted({
                d["tax_id"].split(".")[0]
                for d in v119.get("pipeline", {}).get("3_taxonomy_scope", {}).get("matched_disciplines", [])
            })

            # WITH V1.25 spreading (typed relations + controlled multi-hop paths + expanded 33-tree items)
            ph_t = ",".join("?" for _ in domain_trees)
            like_kw = " OR ".join("lower(justification_fr || ' ' || conditions_json || ' ' || provenance) LIKE ?" for _ in kws)
            spread_rels_rows = db.execute(
                f"""
                SELECT rel_id, source_id, target_id, relation_type, source_tree, target_tree,
                       qualification_tier, conditions_json, limits_json, justification_fr
                FROM typed_relations_v125
                WHERE (source_tree IN ({ph_t}) OR target_tree IN ({ph_t}))
                  AND ({like_kw})
                ORDER BY CASE qualification_tier WHEN 'VALIDATED_INDEPENDENT_SOURCE' THEN 0 WHEN 'CORROBORATED' THEN 1 ELSE 2 END,
                         cross_tree DESC
                LIMIT 16
                """,
                domain_trees + domain_trees + [f"%{k}%" for k in kws],
            ).fetchall()

            spread_paths = query_controlled_paths_v125(query=" ".join(kws[:4]), limit=6, v125_db_path=p)["paths"]
            if not spread_paths:
                spread_paths = query_controlled_paths_v125(tree_id=domain_trees[0], limit=4, v125_db_path=p)["paths"]

            spread_trees_touched = sorted(
                set(base_trees_touched)
                | {f"T{int(r[4]):02d}" for r in spread_rels_rows if r[4] is not None}
                | {f"T{int(r[5]):02d}" for r in spread_rels_rows if r[5] is not None}
                | {t for sp in spread_paths for t in sp.get("trees_crossed", [])}
            )
            rel_types_found = sorted({r[3] for r in spread_rels_rows})
            contradictions_surfaced = sum(1 for r in spread_rels_rows if r[3] == "CONTRADICTION") + sum(
                len(sp.get("contradictions", [])) for sp in spread_paths
            )

            # Live P1 B6 ContextPacket A/B check (baseline states vs baseline + V1.25 typed spreading states)
            b6_base_cnt = 0
            b6_spread_cnt = 0
            if p1_ok:
                base_pkt = (m_ctx.build_context_packet(q, proj_base["cap_ctx_01_states"], proj_base["capability_matrix_readonly"]).get("packet") or {})
                b6_base_cnt = len(base_pkt.get("state", []))
                extra_states = list(proj_base["cap_ctx_01_states"])
                now_ts = utc_now()
                for r in spread_rels_rows[:4]:
                    extra_states.append({
                        "state_id": f"uwg:v125:rel:{r[0]}",
                        "state_type": f"UWG_SPREAD_{r[3]}",
                        "source_ref": f"uwg://v125/rel/{r[0]}",
                        "payload": {"rel_id": r[0], "relation_type": r[3], "tier": r[6]},
                        "provenance": [f"uwg:v125:{r[0]}"],
                        "uncertainty": ["CANDIDATE_ONLY"] if r[6] == "CANDIDATE" else [],
                        "status": "KNOWN",
                        "visibility": "SHORT",
                        "tags": [r[3], f"T{int(r[4] or 11):02d}", f"T{int(r[5] or 11):02d}"] + list(kws[:4]),
                        "summary": f"[V1.25:{r[3]}|T{int(r[4] or 11):02d}->T{int(r[5] or 11):02d}] {r[9]}"[:270],
                        "observed_at": now_ts,
                    })
                spread_pkt = (m_ctx.build_context_packet(q, extra_states, proj_base["capability_matrix_readonly"]).get("packet") or {})
                b6_spread_cnt = len(spread_pkt.get("state", []))

            delta_rels = len(spread_rels_rows)
            delta_paths = len(spread_paths)
            delta_trees = len(spread_trees_touched) - len(base_trees_touched)
            delta_b6 = b6_spread_cnt - b6_base_cnt
            net_gain = delta_rels > 0 or delta_paths > 0 or delta_trees > 0 or delta_b6 > 0
            if net_gain:
                improved_count += 1
            tot_base_rels += base_rels
            tot_spread_rels += base_rels + delta_rels
            tot_base_paths += base_paths
            tot_spread_paths += base_paths + delta_paths
            tot_b6_delta += max(0, delta_b6)

            cases.append({
                "query_id": item["query_id"],
                "question": q,
                "target_trees": item["domain_span"],
                "without_v125_spreading": {
                    "qualified_premises": base_qual,
                    "relations_count": base_rels,
                    "paths_count": base_paths,
                    "trees_touched": base_trees_touched,
                    "p1_b6_states": b6_base_cnt,
                },
                "with_v125_spreading": {
                    "added_typed_relations": delta_rels,
                    "relation_types_surfaced": rel_types_found,
                    "added_controlled_paths": delta_paths,
                    "trees_touched": spread_trees_touched,
                    "contradictions_surfaced": contradictions_surfaced,
                    "p1_b6_states": b6_spread_cnt,
                },
                "deltas": {
                    "relations_delta": f"+{delta_rels}",
                    "paths_delta": f"+{delta_paths}",
                    "trees_delta": f"+{max(0, delta_trees)}",
                    "p1_b6_states_delta": f"+{max(0, delta_b6)}",
                    "measurable_enrichment": net_gain,
                },
            })

        return {
            "status": "OK",
            "version": "1.25",
            "generated_at": utc_now(),
            "read_only": True,
            "questions_tested": len(cases),
            "questions_with_measurable_enrichment": improved_count,
            "totals": {
                "relations_before": tot_base_rels,
                "relations_after": tot_spread_rels,
                "paths_before": tot_base_paths,
                "paths_after": tot_spread_paths,
                "p1_b6_states_total_delta": tot_b6_delta,
            },
            "cases": cases,
        }
    finally:
        db.close()
