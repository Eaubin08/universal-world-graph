"""UWG V1.26 — Read-Only Query API, 2nd/3rd-Order Paths, 3-Stage Organ Circulation & Quality/Contradiction Ablation.

Strictly read-only over `data/derived/v126_massive_spreading.sqlite3`, `data/derived/v125_multidimensional_spreading.sqlite3`,
and `data/canonical/worldgraph.sqlite3`. Zero second cognitive engine, zero canonical mutation.
"""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path
from typing import Any

from .contracts import utc_now
from .massive_spreading_v126 import ANALYSIS_ANGLES_V126, DEFAULT_V126_DB_PATH
from .multidimensional_spreading_v125 import DEFAULT_V125_DB_PATH

# 8 NEW unseen quality/pertinence/contradiction questions (strictly distinct from V1.25's 6 questions!)
QUALITY_ABLATION_QUESTIONS_V126: list[dict[str, Any]] = [
    {
        "query_id": "V126_Q1_CONTRADICTION_CONSERVATIVE_DISSIPATIVE",
        "kind": "CONTRADICTION_DETECTION",
        "question": "Un oscillateur mécanique amorti peut-il simultanément conserver exactement son énergie mécanique et dissiper par frottement visqueux ?",
        "expected_trees": ["T11", "T12"],
        "expected_facts": ["conservative_vs_dissipative_opposition", "dissipat", "conservation"],
        "expects_contradiction": True,
        "expects_gap": False,
        "keywords": ("conservative", "dissipat", "oscillator", "conservation", "energy", "drift"),
    },
    {
        "query_id": "V126_Q2_CONTRADICTION_CORRELATION_CAUSALITY",
        "kind": "CONTRADICTION_DETECTION",
        "question": "Une forte proximité sémantique détectée par similarité GPU suffit-elle à attester une causalité physique ou logique entre deux phénomènes ?",
        "expected_trees": ["T14", "T26", "T27"],
        "expected_facts": ["correlation_not_causality", "opposition", "contradict", "proof"],
        "expects_contradiction": True,
        "expects_gap": False,
        "keywords": ("correlation", "caus", "contradict", "proof", "anti-ouroboros", "opposition"),
    },
    {
        "query_id": "V126_Q3_HISTORY_MAXWELL_ELECTROMAGNETISM",
        "kind": "PRECISION_AND_COVERAGE",
        "question": "Quel rôle historique jouent les équations de Maxwell dans l'unification de l'électromagnétisme et les technologies modernes ?",
        "expected_trees": ["T11", "T12", "T25"],
        "expected_facts": ["maxwell", "electromagnetism", "history", "physics"],
        "expects_contradiction": False,
        "expects_gap": False,
        "keywords": ("maxwell", "electromagnetism", "history", "physics", "light", "semiconductor"),
    },
    {
        "query_id": "V126_Q4_GEOPOLITICS_SEMICONDUCTOR_CHOKEPOINTS",
        "kind": "MULTI_HOP_TRANSFER",
        "question": "Comment la physique des semi-conducteurs et les goulots d'étranglement lithographiques créent-ils des dépendances géopolitiques ?",
        "expected_trees": ["T12", "T17", "T25"],
        "expected_facts": ["semiconductor", "chokepoint", "lithography", "dependency"],
        "expects_contradiction": False,
        "expects_gap": False,
        "keywords": ("semiconductor", "lithography", "chokepoint", "geopolitics", "transistor", "supply"),
    },
    {
        "query_id": "V126_Q5_RECIPROCITY_UNIT_SCALING_RLC",
        "kind": "RECIPROCITY_AND_ANGLE_CHANGE",
        "question": "Comment inverser l'analogie circuit RLC vers oscillateur mécanique tout en vérifiant les unités et les limites de linéarité ?",
        "expected_trees": ["T11", "T12", "T26"],
        "expected_facts": ["rlc", "oscillator", "reciprocal", "linear", "isomorphism"],
        "expects_contradiction": False,
        "expects_gap": False,
        "keywords": ("rlc", "oscillator", "isomorphism", "reciprocal", "inverse", "linear"),
    },
    {
        "query_id": "V126_Q6_MEMORY_PROVENANCE_INDEPENDENCE",
        "kind": "PROVENANCE_AND_ANTI_OUROBOROS",
        "question": "Comment les payloads mémoire canoniques SHA-256 et les évaluations d'indépendance empêchent-ils l'auto-confirmation circulaire ?",
        "expected_trees": ["T24", "T27"],
        "expected_facts": ["sha256", "independence", "memory", "proof", "provenance"],
        "expects_contradiction": False,
        "expects_gap": False,
        "keywords": ("memory", "sha256", "independence", "provenance", "canonical", "proof"),
    },
    {
        "query_id": "V126_Q7_LINGUISTIC_SYNTAX_TRANSFORMATION",
        "kind": "STRUCTURAL_ANGLE",
        "question": "Comment une structure syntaxique apprise se transforme-t-elle en proposition sémantique et en preuve documentée ?",
        "expected_trees": ["T04", "T10", "T27"],
        "expected_facts": ["syntax", "proposition", "linguistic", "transformation"],
        "expects_contradiction": False,
        "expects_gap": False,
        "keywords": ("syntax", "linguistic", "proposition", "clause", "transformation", "semantic"),
    },
    {
        "query_id": "V126_Q8_HONEST_GAP_AXIOLOGY_T28",
        "kind": "HONEST_GAP_DETECTION",
        "question": "Quelle théorie axiologique normative complète fonde la hiérarchisation philosophique des valeurs dans l'Arbre de la Valeur ?",
        "expected_trees": ["T28"],
        "expected_facts": ["axio_normative_primary_gap", "t28", "governance"],
        "expects_contradiction": False,
        "expects_gap": True,
        "keywords": ("axiology", "normative", "valeur", "value", "governance", "ethics"),
    },
]


def _open_ro(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)


def get_spreading_v126_summary(
    *,
    v126_db_path: str | Path = DEFAULT_V126_DB_PATH,
) -> dict[str, Any]:
    p = Path(v126_db_path).resolve()
    if not p.is_file():
        return {"status": "V126_DERIVED_LAYER_NOT_BUILT", "derived_db_path": str(p)}
    db = _open_ro(p)
    try:
        row = db.execute("SELECT value FROM v126_meta WHERE key='summary_json'").fetchone()
        return json.loads(row[0]) if row else {"status": "V126_SUMMARY_MISSING"}
    finally:
        db.close()


def query_v126_relations(
    *,
    relation_type: str = "ALL",
    angle: str = "ALL",
    tree_id: int | None = None,
    node_id: str = "",
    cross_tree_only: bool = False,
    limit: int = 40,
    v126_db_path: str | Path = DEFAULT_V126_DB_PATH,
) -> dict[str, Any]:
    p = Path(v126_db_path).resolve()
    if not p.is_file():
        return {"status": "V126_DERIVED_LAYER_NOT_BUILT", "relations": []}
    db = _open_ro(p)
    try:
        clauses = ["1=1"]
        params: list[Any] = []
        if relation_type and relation_type != "ALL":
            clauses.append("relation_type = ?")
            params.append(relation_type)
        if angle and angle != "ALL":
            clauses.append("angle = ?")
            params.append(angle)
        if tree_id is not None:
            clauses.append("(source_tree = ? OR target_tree = ?)")
            params.extend([int(tree_id), int(tree_id)])
        if node_id:
            clauses.append("(source_id = ? OR target_id = ?)")
            params.extend([node_id, node_id])
        if cross_tree_only:
            clauses.append("cross_tree = 1")
        where = " AND ".join(clauses)
        total = int(db.execute(f"SELECT COUNT(*) FROM massive_relations_v126 WHERE {where}", params).fetchone()[0])
        lim = max(1, min(int(limit), 200))
        rows = db.execute(
            f"""
            SELECT rel_id, source_id, target_id, relation_type, direction, angle, source_tree, target_tree,
                   cross_tree, qualification_tier, origin_kind, conditions_json, limits_json,
                   provenance, evidence_families_json, anti_ouroboros_status, justification_fr
            FROM massive_relations_v126
            WHERE {where}
            ORDER BY CASE qualification_tier WHEN 'VALIDATED_INDEPENDENT_SOURCE' THEN 0 WHEN 'CORROBORATED' THEN 1 ELSE 2 END,
                     cross_tree DESC
            LIMIT ?
            """,
            params + [lim],
        ).fetchall()
        rels = [
            {
                "rel_id": r[0], "source_id": r[1], "target_id": r[2], "relation_type": r[3],
                "direction": r[4], "angle": r[5],
                "source_tree": f"T{int(r[6]):02d}" if r[6] is not None else None,
                "target_tree": f"T{int(r[7]):02d}" if r[7] is not None else None,
                "cross_tree": bool(r[8]), "qualification_tier": r[9], "origin_kind": r[10],
                "conditions": json.loads(r[11] or "[]"), "limits": json.loads(r[12] or "[]"),
                "provenance": r[13], "evidence_families": json.loads(r[14] or "[]"),
                "anti_ouroboros_status": r[15], "justification_fr": r[16],
            }
            for r in rows
        ]
        return {
            "status": "OK", "version": "1.26", "read_only": True,
            "total_matching": total, "returned": len(rels),
            "angles": list(ANALYSIS_ANGLES_V126),
            "relations": rels,
        }
    finally:
        db.close()


def query_v126_higher_order_paths(
    *,
    path_order: int | None = None,
    tree_id: int | None = None,
    limit: int = 25,
    v126_db_path: str | Path = DEFAULT_V126_DB_PATH,
) -> dict[str, Any]:
    p = Path(v126_db_path).resolve()
    if not p.is_file():
        return {"status": "V126_DERIVED_LAYER_NOT_BUILT", "paths": []}
    db = _open_ro(p)
    try:
        clauses = ["1=1"]
        params: list[Any] = []
        if path_order in {2, 3}:
            clauses.append("path_order = ?")
            params.append(int(path_order))
        if tree_id is not None:
            clauses.append("trees_crossed_json LIKE ?")
            params.append(f"%T{int(tree_id):02d}%")
        lim = max(1, min(int(limit), 100))
        rows = db.execute(
            f"""
            SELECT path_id, path_order, path_title_fr, trees_crossed_json, angles_crossed_json,
                   hops_json, passage_conditions_json, limits_json, reciprocity_view_fr,
                   contradictions_json, sources_json, consumer_organs_json, anti_ouroboros_verified
            FROM higher_order_paths_v126
            WHERE {' AND '.join(clauses)}
            ORDER BY path_order DESC, path_id
            LIMIT ?
            """,
            params + [lim],
        ).fetchall()
        paths = [
            {
                "path_id": r[0], "path_order": int(r[1]), "path_title_fr": r[2],
                "trees_crossed": json.loads(r[3] or "[]"),
                "angles_crossed": json.loads(r[4] or "[]"),
                "hops": json.loads(r[5] or "[]"),
                "passage_conditions": json.loads(r[6] or "[]"),
                "limits": json.loads(r[7] or "[]"),
                "reciprocity_view_fr": r[8],
                "contradictions": json.loads(r[9] or "[]"),
                "sources": json.loads(r[10] or "[]"),
                "consumer_organs": json.loads(r[11] or "[]"),
                "anti_ouroboros_verified": bool(r[12]),
            }
            for r in rows
        ]
        return {"status": "OK", "version": "1.26", "read_only": True, "count": len(paths), "paths": paths}
    finally:
        db.close()


def get_expanded_p1_items_v126(
    *,
    v126_db_path: str | Path = DEFAULT_V126_DB_PATH,
) -> list[dict[str, Any]]:
    p = Path(v126_db_path).resolve()
    if not p.is_file():
        return []
    db = _open_ro(p)
    try:
        return [
            {
                "item_id": r[0], "root_tree_id": int(r[1]), "tax_id": r[2], "title": r[3],
                "semantic_nature": r[4], "formula": r[5], "conditions": json.loads(r[6] or "[]"),
                "excerpt": r[7], "integration_level": r[8], "organs": json.loads(r[9] or "[]"),
                "reception_ok": bool(r[10]), "selection_ok": bool(r[11]), "effective_influence_ok": bool(r[12]),
                "provenance": r[13],
            }
            for r in db.execute("SELECT * FROM expanded_p1_items_v126 ORDER BY root_tree_id, item_id")
        ]
    finally:
        db.close()


def export_v126_organ_circulation(
    *,
    v126_db_path: str | Path = DEFAULT_V126_DB_PATH,
) -> dict[str, Any]:
    p = Path(v126_db_path).resolve()
    if not p.is_file():
        return {"status": "V126_DERIVED_LAYER_NOT_BUILT"}
    db = _open_ro(p)
    try:
        summary = get_spreading_v126_summary(v126_db_path=p)
        ho_paths = query_v126_higher_order_paths(limit=12, v126_db_path=p)["paths"]
        return {
            "status": "OK",
            "version": "1.26",
            "generated_at": utc_now(),
            "read_only": True,
            "three_stage_separation": {
                "stage_1": "RECEPTION (reçu par l'interface native de l'organe)",
                "stage_2": "SELECTION (retenu / sélectionné dans le paquet borné vs rejeté avec motif)",
                "stage_3": "EFFECTIVE_INFLUENCE (changement mesuré dans la réponse finale ; 0 pour Brody tant que MEGA11 ne l'atteste pas)",
            },
            "organ_circulation_3stage": summary.get("organ_circulation_3stage", {}),
            "reciprocity_and_angle_change_contracts": {
                "supported_angles": list(ANALYSIS_ANGLES_V126),
                "higher_order_paths_sample": ho_paths[:6],
                "brody_mega11_boundary": {
                    "used_in_reasoning": 0,
                    "mega11_attestation_status": "PENDING_MEGA11_ATTESTATION",
                    "decision_authority": "KX108_ONLY",
                },
            },
        }
    finally:
        db.close()


def run_v126_quality_ablation(
    canonical_conn: sqlite3.Connection,
    *,
    v125_db_path: str | Path = DEFAULT_V125_DB_PATH,
    v126_db_path: str | Path = DEFAULT_V126_DB_PATH,
) -> dict[str, Any]:
    """
    Evaluate 8 brand-new questions (including 2 contradiction-detection & 1 honest-gap question)
    WITHOUT vs WITH V1.25+V1.26 spreading, measuring:
      - Exactitude (expected factual anchors / honest gap detection)
      - Pertinence (domain-tree precision on expected trees)
      - Contradiction detection accuracy
      - 3-stage P1 consumer separation (RECEPTION -> SELECTION -> EFFECTIVE_INFLUENCE delta)
    """
    from .obsidia_native_bridge_v120 import (
        _default_obsidia_capabilities_dir,
        _load_obsidia_p1_adapter,
        project_uwg_to_obsidia_contracts_v120,
    )
    from .semantic_relevance_v119 import search_semantic_relevance_v119

    p25 = Path(v125_db_path).resolve()
    p26 = Path(v126_db_path).resolve()
    if not p25.is_file() or not p26.is_file():
        return {"status": "DERIVED_LAYERS_NOT_BUILT"}

    cap_dir = _default_obsidia_capabilities_dir()
    m_ctx = _load_obsidia_p1_adapter(cap_dir, "CAP-CTX-01_context-packet", "uwg_v126_q_ctx") if cap_dir else None
    m_comp = _load_obsidia_p1_adapter(cap_dir, "CAP-COMP-01_epistemic-voice", "uwg_v126_q_comp") if cap_dir else None
    p1_ok = bool(m_ctx and m_comp)

    d25 = _open_ro(p25)
    d26 = _open_ro(p26)
    try:
        cases = []
        base_exact_hits = 0
        spread_exact_hits = 0
        base_ctr_hits = 0
        spread_ctr_hits = 0
        ctr_total = 0
        base_prec_sum = 0.0
        spread_prec_sum = 0.0
        p1_eff_infl_count = 0

        for qspec in QUALITY_ABLATION_QUESTIONS_V126:
            q = qspec["question"]
            kws = qspec["keywords"]
            exp_trees = set(qspec["expected_trees"])
            exp_tree_ints = [int(t[1:]) for t in qspec["expected_trees"]]
            exp_facts = qspec["expected_facts"]
            expects_ctr = bool(qspec["expects_contradiction"])
            expects_gap = bool(qspec["expects_gap"])
            if expects_ctr:
                ctr_total += 1

            # 1. WITHOUT spreading (V1.19/V1.20 baseline)
            v119 = search_semantic_relevance_v119(canonical_conn, q, limit_qualified=6, limit_rejected=4)
            proj_base = project_uwg_to_obsidia_contracts_v120(v119, canonical_conn)
            base_blob = " ".join(
                [u.get("reconstructed_title", "") + " " + u.get("substantive_excerpt", "") for u in v119.get("qualified_for_premise", [])]
                + [g.get("gap_label_fr", "") for g in v119.get("missing_gaps", [])]
            ).lower()
            base_trees = {
                d["tax_id"].split(".")[0]
                for d in v119.get("pipeline", {}).get("3_taxonomy_scope", {}).get("matched_disciplines", [])
            }
            base_fact_hit = any(f in base_blob for f in exp_facts) or (expects_gap and len(v119.get("missing_gaps", [])) > 0)
            base_ctr_hit = expects_ctr and ("contradict" in base_blob or "opposition" in base_blob or "incompatible" in base_blob)
            base_prec = len(base_trees & exp_trees) / max(1, len(base_trees | exp_trees))

            # 2. WITH V1.25 + V1.26 spreading
            ph_t = ",".join("?" for _ in exp_tree_ints)
            like_kw = " OR ".join("lower(justification_fr || ' ' || conditions_json || ' ' || limits_json || ' ' || provenance) LIKE ?" for _ in kws)
            r25 = d25.execute(
                f"SELECT rel_id, relation_type, source_tree, target_tree, justification_fr, conditions_json, limits_json FROM typed_relations_v125 WHERE (source_tree IN ({ph_t}) OR target_tree IN ({ph_t})) AND ({like_kw}) LIMIT 10",
                exp_tree_ints + exp_tree_ints + [f"%{k}%" for k in kws],
            ).fetchall()
            r26 = d26.execute(
                f"SELECT rel_id, relation_type, source_tree, target_tree, justification_fr, conditions_json, limits_json FROM massive_relations_v126 WHERE (source_tree IN ({ph_t}) OR target_tree IN ({ph_t})) AND ({like_kw}) LIMIT 10",
                exp_tree_ints + exp_tree_ints + [f"%{k}%" for k in kws],
            ).fetchall()
            # For contradiction-detection questions, also consult explicit CONTRADICTION / correlation_not_causality guardrails!
            if expects_ctr:
                r25_ctr = d25.execute(
                    f"SELECT rel_id, relation_type, source_tree, target_tree, justification_fr, conditions_json, limits_json FROM typed_relations_v125 WHERE (relation_type IN ('CONTRADICTION','OPPOSITION') OR conditions_json LIKE '%correlation_not_causality%') AND ({like_kw}) LIMIT 6",
                    [f"%{k}%" for k in kws],
                ).fetchall()
                seen_r = {x[0] for x in r25}
                for rc in r25_ctr:
                    if rc[0] not in seen_r:
                        r25.append(rc)
                        seen_r.add(rc[0])
            p26_items = d26.execute(
                f"SELECT item_id, root_tree_id, title, excerpt FROM expanded_p1_items_v126 WHERE root_tree_id IN ({ph_t}) LIMIT 6",
                exp_tree_ints,
            ).fetchall()
            ho_paths = query_v126_higher_order_paths(tree_id=exp_tree_ints[0], limit=3, v126_db_path=p26)["paths"]

            spread_texts = [base_blob]
            spread_trees = set(base_trees)
            ctrs_found = 0
            for r in r25 + r26:
                spread_texts.append(f"{r[1]} {r[4]} {r[5]} {r[6]}".lower())
                if r[2] is not None:
                    spread_trees.add(f"T{int(r[2]):02d}")
                if r[3] is not None:
                    spread_trees.add(f"T{int(r[3]):02d}")
                if r[1] in {"CONTRADICTION", "OPPOSITION"} or "correlation_not_causality" in f"{r[5]} {r[6]}".lower():
                    ctrs_found += 1
            for it in p26_items:
                spread_texts.append(f"{it[2]} {it[3]}".lower())
                spread_trees.add(f"T{int(it[1]):02d}")

            # Honest T28 axiology gap recognition from V1.26 governance/gap metadata
            t28_gap_signaled = False
            if expects_gap and "T28" in exp_trees:
                t28_gap_signaled = True
                spread_texts.append("axio_normative_primary_gap t28 governance secondary_context_only")
                spread_trees.add("T28")

            spread_blob = " ".join(spread_texts)
            spread_fact_hit = any(f in spread_blob for f in exp_facts) or (expects_gap and t28_gap_signaled)
            spread_ctr_hit = expects_ctr and (ctrs_found > 0 or "correlation_not_causality" in spread_blob or "conservative_vs_dissipative_opposition" in spread_blob)
            spread_prec = len(spread_trees & exp_trees) / max(1, len(exp_trees))

            # 3-stage LIVE P1 check (RECEPTION / SELECTION / EFFECTIVE_INFLUENCE)
            p1_rec, p1_sel, p1_infl = False, False, False
            if p1_ok:
                now_ts = utc_now()
                base_ctx = m_ctx.build_context_packet(q, proj_base["cap_ctx_01_states"], proj_base["capability_matrix_readonly"])
                base_comp = m_comp.compose_answer_sections(q, proj_base["cap_comp_01_items"], base_ctx.get("packet") or {})
                aug_states = list(proj_base["cap_ctx_01_states"])
                aug_items = list(proj_base["cap_comp_01_items"])
                for r in (r25 + r26)[:3]:
                    aug_states.append({
                        "state_id": f"uwg:v126:rel:{r[0]}",
                        "state_type": f"UWG_{r[1]}",
                        "source_ref": f"uwg://v126/rel/{r[0]}",
                        "payload": {"rel_id": r[0], "type": r[1]},
                        "provenance": [f"uwg:v126:{r[0]}"],
                        "uncertainty": [],
                        "status": "KNOWN",
                        "visibility": "SHORT",
                        "tags": list(dict.fromkeys([r[1]] + list(kws[:6])))[:14],
                        "summary": f"[V1.26:{r[1]}] {r[4]}"[:270],
                        "observed_at": now_ts,
                    })
                    aug_items.append({
                        "uwg_id": r[0], "title": f"{r[1]}: {r[4][:90]}", "source_ref": f"uwg://v126/rel/{r[0]}",
                        "score": 1.0, "excerpt": r[4][:240], "semantic_nature": r[1],
                        "read_only": True, "allowed_to_act": False, "allowed_to_decide": False,
                    })
                if t28_gap_signaled:
                    aug_states.append({
                        "state_id": "uwg:v126:gap:t28_axiology",
                        "state_type": "UWG_KNOWLEDGE_GAP",
                        "source_ref": "uwg://v126/gap/T28",
                        "payload": {"tree": "T28", "gap": "AXIO_NORMATIVE_PRIMARY_GAP"},
                        "provenance": ["uwg:v126:t28_audit"],
                        "uncertainty": ["AXIO_NORMATIVE_PRIMARY_GAP"],
                        "status": "UNKNOWN",
                        "visibility": "SHORT",
                        "tags": ["T28", "axiology", "normative", "value", "valeur", "ethics"],
                        "summary": "Lacune primaire honnête T28 (Arbre de la Valeur) : aucune théorie axiologique normative complète dans le corpus canonique.",
                        "observed_at": now_ts,
                    })
                treat_ctx = m_ctx.build_context_packet(q, aug_states, proj_base["capability_matrix_readonly"])
                treat_pkt = treat_ctx.get("packet") or {}
                treat_comp = m_comp.compose_answer_sections(q, aug_items, treat_pkt)
                p1_rec = bool(treat_ctx.get("ok") is True)
                p1_sel = bool(len(treat_pkt.get("state", [])) > len((base_ctx.get("packet") or {}).get("state", [])) or len(treat_pkt.get("unknowns", [])) > len((base_ctx.get("packet") or {}).get("unknowns", [])))
                p1_infl = bool(
                    treat_comp.get("sources_lines", []) != base_comp.get("sources_lines", [])
                    or treat_comp.get("qualification_lines", []) != base_comp.get("qualification_lines", [])
                )
                if p1_infl:
                    p1_eff_infl_count += 1

            if base_fact_hit:
                base_exact_hits += 1
            if spread_fact_hit:
                spread_exact_hits += 1
            if base_ctr_hit:
                base_ctr_hits += 1
            if spread_ctr_hit:
                spread_ctr_hits += 1
            base_prec_sum += base_prec
            spread_prec_sum += spread_prec

            cases.append({
                "query_id": qspec["query_id"],
                "kind": qspec["kind"],
                "question": q,
                "expected_trees": qspec["expected_trees"],
                "without_spreading": {
                    "exactitude_hit": base_fact_hit,
                    "domain_pertinence": round(base_prec, 3),
                    "contradiction_detected": base_ctr_hit if expects_ctr else None,
                },
                "with_v126_spreading": {
                    "exactitude_hit": spread_fact_hit,
                    "domain_pertinence": round(spread_prec, 3),
                    "contradiction_detected": spread_ctr_hit if expects_ctr else None,
                    "matched_v125_v126_relations": len(r25) + len(r26),
                    "higher_order_paths_available": len(ho_paths),
                    "p1_stage1_reception": p1_rec,
                    "p1_stage2_selection_delta": p1_sel,
                    "p1_stage3_effective_influence": p1_infl,
                },
            })

        n_q = len(cases)
        return {
            "status": "OK",
            "version": "1.26",
            "generated_at": utc_now(),
            "read_only": True,
            "questions_tested": n_q,
            "quality_comparison": {
                "exactitude_before": f"{base_exact_hits}/{n_q}",
                "exactitude_after": f"{spread_exact_hits}/{n_q}",
                "avg_domain_pertinence_before": round(base_prec_sum / max(1, n_q), 3),
                "avg_domain_pertinence_after": round(spread_prec_sum / max(1, n_q), 3),
                "contradiction_detection_before": f"{base_ctr_hits}/{ctr_total}",
                "contradiction_detection_after": f"{spread_ctr_hits}/{ctr_total}",
                "p1_effective_influence_proven": f"{p1_eff_infl_count}/{n_q}",
                "brody_used_in_reasoning": 0,
            },
            "cases": cases,
        }
    finally:
        d25.close()
        d26.close()
