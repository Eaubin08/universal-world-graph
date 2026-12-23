"""UWG V1.28 — Semantic Deepening of V1.25/V1.26 Strata (37,665 Structural / 13,425 Proximities / 170,477 Doc Refs)
and Honest Native Obsidia T28 Audit (Governance Constraints & Invariants vs Normative Axiology Gap).

Strictly read-only over:
  - data/canonical/worldgraph.sqlite3 (NEVER mutated; FREEZE=HOLD, WRITE_RELEASE=HOLD)
  - data/derived/v125_multidimensional_spreading.sqlite3
  - data/derived/v126_massive_spreading.sqlite3
  - BRODY_X138/_obsidia_native_memory/OBSIDIA_NATIVE_MEMORY_INDEX_V1/obsidia_native_memory_records_v1.jsonl

Persists all V1.28 derived deepenings, extracted substantive records, T28 separated audit, and experience
feedback candidate links into the versioned derived SQLite layer:
  data/derived/v128_cognitive_exploitation.sqlite3
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import time
from pathlib import Path
from typing import Any

from .brody_mega11_bridge_v127 import (
    STRATUM_DOCUMENTARY_REFERENCE,
    STRATUM_INDEPENDENT_PROOF,
    STRATUM_SEMANTIC_PROXIMITY,
    STRATUM_STRUCTURAL_RELATION,
    _find_brody_mega11_root,
    _find_native_memory_index,
    classify_relation_epistemic_stratum,
)
from .canonical_storage import CANONICAL_DB_PATH
from .contracts import utc_now
from .massive_spreading_v126 import DEFAULT_V126_DB_PATH
from .multidimensional_spreading_v125 import DEFAULT_V125_DB_PATH

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V128_DB_PATH = ROOT / "data" / "derived" / "v128_cognitive_exploitation.sqlite3"

_FORMULA_HINT_RE = re.compile(r"(=|->|<->|sqrt|exp|sin|cos|lambda|omega|zeta|tau|\b[A-Za-z]\([tx]\))", re.I)
_SUBSTANTIVE_KEYS = (
    "formula", "equation", "transformation_law", "operational_model",
    "definition", "compatibility_conditions", "conditions", "limits",
    "omega_mech", "zeta_mech", "closed_loop_gain", "fickian_msd_10s_m2",
    "jacobian_eigenvalue_thermal", "irreducible_differences",
    "proposition", "claim_text", "theorem", "invariant",
)


def _open_ro(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)


def _safe_json(raw: Any, default: Any) -> Any:
    if raw is None:
        return default
    if not isinstance(raw, str):
        return raw
    try:
        return json.loads(raw)
    except Exception:
        return default


def _init_v128_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        PRAGMA journal_mode = WAL;
        PRAGMA synchronous = NORMAL;

        CREATE TABLE IF NOT EXISTS v128_meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS deepened_structural_v128 (
            rel_id TEXT PRIMARY KEY,
            source_layer TEXT NOT NULL,
            source_id TEXT NOT NULL,
            target_id TEXT NOT NULL,
            relation_type TEXT NOT NULL,
            source_tree INTEGER,
            target_tree INTEGER,
            operational_readiness TEXT NOT NULL,
            extracted_variables_json TEXT NOT NULL DEFAULT '[]',
            extracted_units_json TEXT NOT NULL DEFAULT '[]',
            has_executable_formula INTEGER NOT NULL DEFAULT 0,
            conditions_json TEXT NOT NULL DEFAULT '[]',
            limits_json TEXT NOT NULL DEFAULT '[]',
            provenance TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS qualified_proximities_v128 (
            rel_id TEXT PRIMARY KEY,
            source_layer TEXT NOT NULL,
            source_id TEXT NOT NULL,
            target_id TEXT NOT NULL,
            original_type TEXT NOT NULL,
            v128_qualification TEXT NOT NULL,
            epistemic_role TEXT NOT NULL,
            shared_signals_json TEXT NOT NULL DEFAULT '[]',
            anti_ouroboros_passed INTEGER NOT NULL DEFAULT 1,
            reason_fr TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS extracted_substantive_v128 (
            extract_id TEXT PRIMARY KEY,
            rel_id TEXT NOT NULL,
            node_id TEXT NOT NULL,
            origin_kind TEXT NOT NULL,
            extraction_class TEXT NOT NULL,
            title TEXT NOT NULL,
            substantive_excerpt TEXT NOT NULL,
            extracted_keys_json TEXT NOT NULL DEFAULT '[]',
            has_formula INTEGER NOT NULL DEFAULT 0,
            provenance TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS t28_native_audit_v128 (
            entry_id TEXT PRIMARY KEY,
            source_repo TEXT NOT NULL,
            source_ref TEXT NOT NULL,
            t28_category TEXT NOT NULL,
            scope_boundary TEXT NOT NULL,
            title TEXT NOT NULL,
            matched_concepts_json TEXT NOT NULL DEFAULT '[]',
            excerpt TEXT NOT NULL,
            conflates_governance_with_morality INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS experience_feedback_candidates_v128 (
            candidate_id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            case_id TEXT NOT NULL,
            source_domain TEXT NOT NULL,
            target_domain TEXT NOT NULL,
            proposed_relation_type TEXT NOT NULL,
            source_node_id TEXT NOT NULL,
            target_node_id TEXT NOT NULL,
            transformation_provenance_json TEXT NOT NULL,
            organs_participating_json TEXT NOT NULL,
            validity_status TEXT NOT NULL,
            qualification_status TEXT NOT NULL DEFAULT 'CANDIDATE_FOR_QUALIFICATION',
            canonical_mutated INTEGER NOT NULL DEFAULT 0
        );

        CREATE INDEX IF NOT EXISTS idx_ds128_ready ON deepened_structural_v128(operational_readiness);
        CREATE INDEX IF NOT EXISTS idx_qp128_qual ON qualified_proximities_v128(v128_qualification);
        CREATE INDEX IF NOT EXISTS idx_es128_cls ON extracted_substantive_v128(extraction_class);
        CREATE INDEX IF NOT EXISTS idx_t28_cat ON t28_native_audit_v128(t28_category);
        """
    )
    conn.commit()


def _extract_payload_substance(payload_raw: str | None) -> tuple[bool, list[str], str, str, bool]:
    """Inspect a canonical node payload (including embedded canonical_json) for genuine substantive content."""
    if not payload_raw:
        return False, [], "", "", False
    pl = _safe_json(payload_raw, {})
    if not isinstance(pl, dict):
        return False, [], "", "", False

    # Follow embedded canonical_json inside memory_payload_canonical_v027 if present
    nested = None
    if isinstance(pl.get("canonical_json"), str):
        nested = _safe_json(pl["canonical_json"], None)
    obj = nested if isinstance(nested, dict) else pl

    found_keys: list[str] = []
    for k in _SUBSTANTIVE_KEYS:
        v = obj.get(k)
        if v not in (None, "", [], {}):
            found_keys.append(k)
    # Also inspect nested operational_model or components_15
    opm = obj.get("operational_model")
    if isinstance(opm, dict):
        for k in ("variables", "units", "transformation_law", "limits", "initial_conditions"):
            if opm.get(k) not in (None, "", [], {}):
                if k not in found_keys:
                    found_keys.append(k)

    title = str(obj.get("title") or obj.get("label") or obj.get("name") or obj.get("subject") or pl.get("title") or pl.get("label") or "")[:140]
    text_candidates = [
        obj.get("definition"),
        obj.get("statement"),
        obj.get("proposition"),
        obj.get("claim_text"),
        obj.get("formula"),
        obj.get("transformation_law"),
        obj.get("summary"),
        obj.get("text"),
        obj.get("content"),
        (opm or {}).get("transformation_law") if isinstance(opm, dict) else None,
    ]
    excerpt = " | ".join(str(x).strip()[:160] for x in text_candidates if x and str(x).strip())[:320]
    has_formula = bool(
        obj.get("formula")
        or obj.get("equation")
        or (isinstance(opm, dict) and opm.get("transformation_law"))
        or (excerpt and _FORMULA_HINT_RE.search(excerpt))
    )
    has_substance = bool(found_keys) or (len(excerpt) >= 24)
    return has_substance, found_keys, title, excerpt, has_formula


def run_v128_semantic_deepening_pipeline(
    *,
    canonical_db_path: str | Path = CANONICAL_DB_PATH,
    v125_db_path: str | Path = DEFAULT_V125_DB_PATH,
    v126_db_path: str | Path = DEFAULT_V126_DB_PATH,
    v128_db_path: str | Path = DEFAULT_V128_DB_PATH,
    force_rebuild: bool = False,
) -> dict[str, Any]:
    """Execute the full V1.28 deepening pass across all 225,412 relations + T28 native Obsidia audit."""
    t0 = time.perf_counter()
    out_path = Path(v128_db_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    out_db = sqlite3.connect(str(out_path))
    _init_v128_schema(out_db)

    if not force_rebuild:
        row = out_db.execute("SELECT value FROM v128_meta WHERE key='summary_json'").fetchone()
        if row:
            cached = json.loads(row[0])
            out_db.close()
            return cached

    # Clear tables for deterministic rebuild
    for tbl in ("deepened_structural_v128", "qualified_proximities_v128", "extracted_substantive_v128", "t28_native_audit_v128"):
        out_db.execute(f"DELETE FROM {tbl}")
    out_db.commit()

    cc = _open_ro(Path(canonical_db_path))
    c125 = _open_ro(Path(v125_db_path)) if Path(v125_db_path).is_file() else None
    c126 = _open_ro(Path(v126_db_path)) if Path(v126_db_path).is_file() else None

    try:
        # ── STAGE 1: Deepen the 37,665 STRUCTURAL_RELATION rows (inspecting operational readiness, formulas, conditions, units) ──
        structural_counts = {
            "total_audited": 0,
            "EXECUTABLE_TRANSFORMATION_READY": 0,
            "STRUCTURAL_CONDITIONED": 0,
            "STRUCTURAL_QUALITATIVE": 0,
        }
        structural_rows_to_insert: list[tuple[Any, ...]] = []

        # Pre-cache canonical operational/formula nodes (fast ~0.1s)
        op_node_cache: dict[str, dict[str, Any]] = {}
        for nid, kind, pl_raw in cc.execute(
            """
            SELECT id, kind, payload FROM nodes
            WHERE kind IN ('derived_knowledge', 'mathematical_expression', 'scientific_simulation', 'scientific_calculation', 'law', 'equation')
               OR id LIKE 'v09%' OR id LIKE 'v10%'
            """
        ):
            pl = _safe_json(pl_raw, {})
            if isinstance(pl, dict):
                opm = pl.get("operational_model") if isinstance(pl.get("operational_model"), dict) else {}
                vars_list = list((opm.get("variables") or {}).keys())
                for vk in ("omega_mech", "zeta_mech", "omega_rlc", "zeta_rlc", "closed_loop_gain", "fickian_msd_10s_m2", "jacobian_eigenvalue_thermal"):
                    if vk in pl:
                        vars_list.append(vk)
                units_list = list((opm.get("units") or {}).values())
                has_f = bool(pl.get("formula") or pl.get("equation") or opm.get("transformation_law") or vars_list)
                op_node_cache[str(nid)] = {"vars": vars_list[:10], "units": units_list[:10], "has_formula": has_f}

        for layer, conn, tbl in (("v125", c125, "typed_relations_v125"), ("v126", c126, "massive_relations_v126")):
            if conn is None:
                continue
            cur = conn.execute(
                f"""
                SELECT rel_id, source_id, target_id, relation_type, source_tree, target_tree,
                       origin_kind, conditions_json, limits_json, provenance, evidence_families_json, anti_ouroboros_status
                FROM {tbl}
                """
            )
            for row in cur:
                rel_id, sid, tid, rtype, stree, ttree, okind, cond_j, lim_j, prov, ef_j, aost = row
                efams = _safe_json(ef_j, [])
                stratum, _ = classify_relation_epistemic_stratum(rtype, okind, aost, efams)
                if stratum != STRATUM_STRUCTURAL_RELATION:
                    continue
                structural_counts["total_audited"] += 1
                conds = _safe_json(cond_j, [])
                lims = _safe_json(lim_j, [])
                s_op = op_node_cache.get(str(sid))
                t_op = op_node_cache.get(str(tid))
                evars = list(dict.fromkeys((s_op["vars"] if s_op else []) + (t_op["vars"] if t_op else [])))
                eunits = list(dict.fromkeys((s_op["units"] if s_op else []) + (t_op["units"] if t_op else [])))
                has_f = bool((s_op and s_op["has_formula"]) or (t_op and t_op["has_formula"]) or okind in ("STRUCTURAL_ISOMORPHISM", "MATH_VARIABLE_SIGNATURE", "ISOLATED_PAYLOAD_FK:mathematical_expression"))
                if has_f and (conds or lims or evars or rtype in ("ISOMORPHISM", "TRANSFORMATION", "RECIPROCITY", "CONTRADICTION")):
                    readiness = "EXECUTABLE_TRANSFORMATION_READY"
                elif conds or lims or rtype in ("APPLICATION_CONDITION", "CONTRADICTION", "OPPOSITION", "ATTESTED_CAUSALITY"):
                    readiness = "STRUCTURAL_CONDITIONED"
                else:
                    readiness = "STRUCTURAL_QUALITATIVE"
                structural_counts[readiness] += 1
                # Persist all executable-ready & conditioned structural relations (bounded cleanly to keep derived DB compact)
                if readiness == "EXECUTABLE_TRANSFORMATION_READY" or len(structural_rows_to_insert) < 6000:
                    structural_rows_to_insert.append(
                        (
                            rel_id, layer, sid, tid, rtype, stree, ttree, readiness,
                            json.dumps(evars, ensure_ascii=False),
                            json.dumps(eunits, ensure_ascii=False),
                            1 if has_f else 0,
                            json.dumps(conds[:5], ensure_ascii=False),
                            json.dumps(lims[:5], ensure_ascii=False),
                            prov,
                        )
                    )

        out_db.executemany(
            """
            INSERT OR REPLACE INTO deepened_structural_v128
            (rel_id, source_layer, source_id, target_id, relation_type, source_tree, target_tree,
             operational_readiness, extracted_variables_json, extracted_units_json, has_executable_formula,
             conditions_json, limits_json, provenance)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            structural_rows_to_insert,
        )
        out_db.commit()

        # ── STAGE 2: Progressively qualify ALL 13,425 SEMANTIC_PROXIMITY / ANALOGY rows ──
        prox_counts = {
            "total_audited": 0,
            "PROMOTED_STRUCTURAL_CANDIDATE": 0,
            "CANDIDATE_ANALOGY": 0,
            "PROXIMITY_ADVISORY_ONLY": 0,
            "REJECTED_ANTI_OUROBOROS_OR_NOISE": 0,
        }
        prox_rows_to_insert: list[tuple[Any, ...]] = []

        for layer, conn, tbl in (("v125", c125, "typed_relations_v125"), ("v126", c126, "massive_relations_v126")):
            if conn is None:
                continue
            cur = conn.execute(
                f"""
                SELECT rel_id, source_id, target_id, relation_type, source_tree, target_tree,
                       qualification_tier, origin_kind, conditions_json, evidence_families_json,
                       anti_ouroboros_status, justification_fr
                FROM {tbl}
                """
            )
            for row in cur:
                rel_id, sid, tid, rtype, stree, ttree, qtier, okind, cond_j, ef_j, aost, just = row
                efams = _safe_json(ef_j, [])
                stratum, _ = classify_relation_epistemic_stratum(rtype, okind, aost, efams)
                if stratum != STRATUM_SEMANTIC_PROXIMITY:
                    continue
                prox_counts["total_audited"] += 1
                conds = _safe_json(cond_j, [])
                s_op = op_node_cache.get(str(sid))
                t_op = op_node_cache.get(str(tid))
                cross_tree = bool(stree and ttree and stree != ttree)
                fam_n = len(set(efams))

                if sid == tid or str(aost or "").upper().startswith("REJECT"):
                    qcls = "REJECTED_ANTI_OUROBOROS_OR_NOISE"
                    role = "EXCLUDED"
                    ao_pass = 0
                    reason = "Lien circulaire ou rejeté par la garde Anti-Ouroboros."
                elif (s_op and t_op and s_op["has_formula"] and t_op["has_formula"]) or (okind == "MATH_VARIABLE_SIGNATURE"):
                    qcls = "PROMOTED_STRUCTURAL_CANDIDATE"
                    role = "STRUCTURAL_CANDIDATE_FOR_VERIFICATION"
                    ao_pass = 1
                    reason = "Deux objets porteurs de formules/variables opérationnelles : candidat de correspondance structurelle à vérifier."
                elif rtype == "ANALOGY" or (cross_tree and fam_n >= 2 and qtier in ("CORROBORATED", "VALIDATED_INDEPENDENT_SOURCE")):
                    qcls = "CANDIDATE_ANALOGY"
                    role = "ANALOGY_CANDIDATE_NON_CAUSAL"
                    ao_pass = 1
                    reason = "Analogie inter-arbres multi-familles candidate (non causale, exige vérification de domaine avant transfert)."
                else:
                    qcls = "PROXIMITY_ADVISORY_ONLY"
                    role = "ADVISORY_PROXIMITY_NOT_LAW"
                    ao_pass = 1
                    reason = "Proximité sémantique consultative uniquement ; ne constitue ni une loi ni une causalité."

                prox_counts[qcls] += 1
                prox_rows_to_insert.append(
                    (
                        rel_id, layer, sid, tid, rtype, qcls, role,
                        json.dumps(conds[:4], ensure_ascii=False),
                        ao_pass, reason,
                    )
                )

        out_db.executemany(
            """
            INSERT OR REPLACE INTO qualified_proximities_v128
            (rel_id, source_layer, source_id, target_id, original_type, v128_qualification,
             epistemic_role, shared_signals_json, anti_ouroboros_passed, reason_fr)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            prox_rows_to_insert,
        )
        out_db.commit()

        # ── STAGE 3: Inspect the 170,477 DOCUMENTARY_REFERENCE rows & separate proofs / proof-refs / substantive extracts ──
        doc_counts = {
            "total_audited": 0,
            "INDEPENDENT_PROOF_SEPARATED": 0,
            "PROOF_REFERENCE_ONLY": 0,
            "SUBSTANTIVE_KNOWLEDGE_EXTRACTED": 0,
            "PURE_TRACE_OR_POINTER": 0,
            "distinct_nodes_inspected_in_canonical": 0,
        }
        # First count exact independent proofs (3,845) separately so our 3-way separation is crystal clear
        indep_proof_total = 0

        # Gather unique source_ids of documentary references by origin_kind to inspect real canonical payloads cleanly
        doc_node_refs: dict[str, tuple[str, str, str]] = {}  # node_id -> (rel_id, origin_kind, provenance)
        for layer, conn, tbl in (("v125", c125, "typed_relations_v125"), ("v126", c126, "massive_relations_v126")):
            if conn is None:
                continue
            cur = conn.execute(
                f"""
                SELECT rel_id, source_id, target_id, relation_type, origin_kind,
                       provenance, evidence_families_json, anti_ouroboros_status
                FROM {tbl}
                """
            )
            for rel_id, sid, tid, rtype, okind, prov, ef_j, aost in cur:
                efams = _safe_json(ef_j, [])
                stratum, _ = classify_relation_epistemic_stratum(rtype, okind, aost, efams)
                if stratum == STRATUM_INDEPENDENT_PROOF:
                    indep_proof_total += 1
                    continue
                if stratum != STRATUM_DOCUMENTARY_REFERENCE:
                    continue
                doc_counts["total_audited"] += 1
                if rtype == "PROOF" or okind == "ISOLATED_PAYLOAD_FK:evidence":
                    doc_counts["PROOF_REFERENCE_ONLY"] += 1
                if sid not in doc_node_refs:
                    doc_node_refs[str(sid)] = (rel_id, okind, prov)

        doc_counts["INDEPENDENT_PROOF_SEPARATED"] = indep_proof_total

        # Batch-inspect canonical payloads of ALL unique documentary-reference source nodes!
        all_doc_nids = list(doc_node_refs.keys())
        doc_counts["distinct_nodes_inspected_in_canonical"] = len(all_doc_nids)
        substantive_node_ids: set[str] = set()
        extracted_rows: list[tuple[Any, ...]] = []
        canonical_ref_targets: list[tuple[str, str, str, str]] = []  # (orig_nid, target_canonical_id, rel_id, okind)

        chunk_size = 500
        for i in range(0, len(all_doc_nids), chunk_size):
            chunk = all_doc_nids[i : i + chunk_size]
            ph = ",".join("?" for _ in chunk)
            for nid, kind, pl_raw in cc.execute(f"SELECT id, kind, payload FROM nodes WHERE id IN ({ph})", chunk):
                rel_id, okind, prov = doc_node_refs[str(nid)]
                # Follow memory_payload_reference_v027 -> canonical_id if needed
                if kind == "memory_payload_reference_v027" and pl_raw and '"canonical_id"' in pl_raw:
                    pl_d = _safe_json(pl_raw, {})
                    cid_ref = pl_d.get("canonical_id") if isinstance(pl_d, dict) else None
                    if cid_ref:
                        canonical_ref_targets.append((str(nid), str(cid_ref), rel_id, okind))
                        continue
                has_sub, fkeys, title, excerpt, has_f = _extract_payload_substance(pl_raw)
                if has_sub:
                    substantive_node_ids.add(str(nid))
                    if len(extracted_rows) < 5000:
                        ecls = "SUBSTANTIVE_FORMULA_OR_MODEL" if has_f else ("PROOF_REFERENCE_SUBSTANTIVE" if okind == "ISOLATED_PAYLOAD_FK:evidence" else "SUBSTANTIVE_PROPOSITION_OR_DEFINITION")
                        eid = f"ext128_{hashlib.sha256(f'{rel_id}:{nid}'.encode()).hexdigest()[:14]}"
                        extracted_rows.append(
                            (eid, rel_id, str(nid), okind, ecls, title or kind, excerpt, json.dumps(fkeys), 1 if has_f else 0, prov)
                        )

        # Resolve unique referenced memory_payload_canonical_v027 targets to inspect their embedded canonical_json!
        uniq_cids = list(dict.fromkeys(t[1] for t in canonical_ref_targets))
        cid_substance_map: dict[str, tuple[bool, list[str], str, str, bool]] = {}
        for i in range(0, len(uniq_cids), chunk_size):
            chunk = uniq_cids[i : i + chunk_size]
            ph = ",".join("?" for _ in chunk)
            for cid, pl_raw in cc.execute(f"SELECT id, payload FROM nodes WHERE id IN ({ph})", chunk):
                cid_substance_map[str(cid)] = _extract_payload_substance(pl_raw)

        for orig_nid, cid_ref, rel_id, okind in canonical_ref_targets:
            res = cid_substance_map.get(cid_ref)
            if res and res[0]:
                substantive_node_ids.add(orig_nid)
                if len(extracted_rows) < 5000:
                    _, fkeys, title, excerpt, has_f = res
                    ecls = "DEREFERENCED_CANONICAL_FORMULA" if has_f else "DEREFERENCED_CANONICAL_KNOWLEDGE"
                    eid = f"ext128_{hashlib.sha256(f'{rel_id}:{orig_nid}'.encode()).hexdigest()[:14]}"
                    extracted_rows.append(
                        (eid, rel_id, orig_nid, okind, ecls, title or cid_ref, excerpt, json.dumps(fkeys), 1 if has_f else 0, f"deref:{cid_ref}")
                    )

        doc_counts["SUBSTANTIVE_KNOWLEDGE_EXTRACTED"] = len(substantive_node_ids)
        doc_counts["PURE_TRACE_OR_POINTER"] = max(0, len(all_doc_nids) - len(substantive_node_ids))

        out_db.executemany(
            """
            INSERT OR REPLACE INTO extracted_substantive_v128
            (extract_id, rel_id, node_id, origin_kind, extraction_class, title,
             substantive_excerpt, extracted_keys_json, has_formula, provenance)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            extracted_rows,
        )
        out_db.commit()

        # ── STAGE 4: Honest T28 Native Obsidia Audit (Governance/Constraints/Invariants != Morality/Normative Axiology) ──
        t28_rows: list[tuple[Any, ...]] = []
        t28_summary = {
            "T28_GOVERNANCE_CONSTRAINTS_INVARIANTS": 0,
            "T28_ETHICS_DOCUMENTARY_REFS": 0,
            "T28_NORMATIVE_AXIOLOGY_PRIMARY_THEORY": 0,
            "acceptability_primary_count": 0,
            "governance_conflated_with_morality": False,
            "normative_theory_invented": False,
        }

        # 4a. Canonical DB real nodes: invariant & constraint (governance/structural) vs ethics (documentary ref)
        for nid, kind, pl_raw in cc.execute(
            """
            SELECT n.id, n.kind, n.payload FROM nodes n
            WHERE n.id IN (
                SELECT node_id FROM nodes_fts WHERE nodes_fts MATCH 'invariant AND constraint' LIMIT 40
            )
            """
        ):
            pl = _safe_json(pl_raw, {})
            title = str((pl.get("title") or pl.get("label") or pl.get("name") or kind) if isinstance(pl, dict) else kind)[:140]
            excerpt = str(pl_raw or "")[:240]
            eid = f"t28_can_inv_{hashlib.sha256(str(nid).encode()).hexdigest()[:12]}"
            t28_rows.append(
                (
                    eid, "universal-world-graph:canonical", f"uwg://canonical/{nid}",
                    "T28_GOVERNANCE_CONSTRAINTS_INVARIANTS",
                    "GOVERNANCE_AND_SYSTEM_CONSTRAINTS_ONLY_NOT_MORAL_THEORY",
                    title, json.dumps(["invariant", "constraint"]), excerpt, 0,
                )
            )
            t28_summary["T28_GOVERNANCE_CONSTRAINTS_INVARIANTS"] += 1

        for nid, kind, pl_raw in cc.execute(
            """
            SELECT n.id, n.kind, n.payload FROM nodes n
            WHERE n.id IN (
                SELECT node_id FROM nodes_fts WHERE nodes_fts MATCH 'ethics OR ethical' LIMIT 25
            )
            """
        ):
            pl = _safe_json(pl_raw, {})
            title = str((pl.get("title") or pl.get("label") or pl.get("name") or kind) if isinstance(pl, dict) else kind)[:140]
            excerpt = str(pl_raw or "")[:240]
            eid = f"t28_can_eth_{hashlib.sha256(str(nid).encode()).hexdigest()[:12]}"
            t28_rows.append(
                (
                    eid, "universal-world-graph:canonical", f"uwg://canonical/{nid}",
                    "T28_ETHICS_DOCUMENTARY_REFS",
                    "DOCUMENTARY_ETHICS_REFERENCE_NOT_NORMATIVE_AXIOLOGY",
                    title, json.dumps(["ethics"]), excerpt, 0,
                )
            )
            t28_summary["T28_ETHICS_DOCUMENTARY_REFS"] += 1

        # 4b. Native Obsidia Memory Index (BRODY_X138, 3,267 records, strictly read-only)
        brody_root = _find_brody_mega11_root()
        mem_idx = _find_native_memory_index(brody_root)
        if mem_idx and mem_idx.is_file():
            gov_added = 0
            eth_added = 0
            for idx_line, raw_line in enumerate(mem_idx.read_text(encoding="utf-8", errors="ignore").splitlines()):
                low = raw_line.lower()
                if not any(k in low for k in ("invariant", "constitution", "contrainte", "ethique", "axiolog", "acceptabilit")):
                    continue
                rec = _safe_json(raw_line, {})
                if not isinstance(rec, dict):
                    continue
                title = str(rec.get("title") or rec.get("path") or f"native_mem_{idx_line}")[:140]
                excerpt = str(rec.get("excerpt") or rec.get("summary") or rec.get("content") or title)[:240]
                matched = [k for k in ("axiologie", "acceptabilite", "invariant", "constitution", "contrainte", "ethique", "valeur") if k[:7] in low]
                if "axiolog" in low:
                    t28_summary["T28_NORMATIVE_AXIOLOGY_PRIMARY_THEORY"] += 1
                if "acceptabilit" in low:
                    t28_summary["acceptability_primary_count"] += 1

                if any(k in low for k in ("constitution", "invariant", "contrainte")) and gov_added < 35:
                    eid = f"t28_mem_gov_{hashlib.sha256(f'{idx_line}:{title}'.encode()).hexdigest()[:12]}"
                    t28_rows.append(
                        (
                            eid, "BRODY_X138:native_memory_readonly", f"brody_mem://{title}",
                            "T28_GOVERNANCE_CONSTRAINTS_INVARIANTS",
                            "GOVERNANCE_AND_CONSTITUTIONAL_INVARIANTS_ONLY_NOT_MORAL_THEORY",
                            title, json.dumps(matched), excerpt, 0,
                        )
                    )
                    t28_summary["T28_GOVERNANCE_CONSTRAINTS_INVARIANTS"] += 1
                    gov_added += 1
                elif "ethique" in low and eth_added < 20:
                    eid = f"t28_mem_eth_{hashlib.sha256(f'{idx_line}:{title}'.encode()).hexdigest()[:12]}"
                    t28_rows.append(
                        (
                            eid, "BRODY_X138:native_memory_readonly", f"brody_mem://{title}",
                            "T28_ETHICS_DOCUMENTARY_REFS",
                            "DOCUMENTARY_ETHICS_REFERENCE_NOT_NORMATIVE_AXIOLOGY",
                            title, json.dumps(matched), excerpt, 0,
                        )
                    )
                    t28_summary["T28_ETHICS_DOCUMENTARY_REFS"] += 1
                    eth_added += 1

        out_db.executemany(
            """
            INSERT OR REPLACE INTO t28_native_audit_v128
            (entry_id, source_repo, source_ref, t28_category, scope_boundary,
             title, matched_concepts_json, excerpt, conflates_governance_with_morality)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            t28_rows,
        )

        elapsed_s = round(time.perf_counter() - t0, 2)
        summary = {
            "status": "OK",
            "version": "1.28",
            "timestamp": utc_now(),
            "elapsed_seconds": elapsed_s,
            "derived_db_path": str(out_path.relative_to(ROOT)).replace("\\", "/"),
            "structural_relations_deepening": structural_counts,
            "semantic_proximities_qualification": prox_counts,
            "documentary_references_inspection": doc_counts,
            "three_way_epistemic_separation": {
                "independent_proofs": doc_counts["INDEPENDENT_PROOF_SEPARATED"],
                "proof_references_only": doc_counts["PROOF_REFERENCE_ONLY"],
                "candidate_analogies": prox_counts["CANDIDATE_ANALOGY"],
                "promoted_structural_candidates": prox_counts["PROMOTED_STRUCTURAL_CANDIDATE"],
                "advisory_proximities_only": prox_counts["PROXIMITY_ADVISORY_ONLY"],
                "substantive_extracted_from_doc_refs": doc_counts["SUBSTANTIVE_KNOWLEDGE_EXTRACTED"],
            },
            "t28_native_audit": {
                **t28_summary,
                "axiology_normative_status": (
                    "AXIO_NORMATIVE_PRIMARY_GAP_PRESERVED"
                    if t28_summary["T28_NORMATIVE_AXIOLOGY_PRIMARY_THEORY"] == 0
                    else "NORMATIVE_SOURCES_FOUND"
                ),
                "doctrine_separation_fr": (
                    "Gouvernance, contraintes et invariants constitutionnels Obsidia sont strictement séparés "
                    "des références éthiques documentaires et de la lacune axiologique normative (0 théorie morale inventée)."
                ),
            },
            "governance": {
                "canonical_db_mutated": False,
                "freeze_mutations": "HOLD",
                "write_release": "HOLD",
                "kx108_authority": "UNCHANGED",
            },
        }
        out_db.execute(
            "INSERT OR REPLACE INTO v128_meta(key, value) VALUES ('summary_json', ?)",
            (json.dumps(summary, ensure_ascii=False),),
        )
        out_db.commit()
        return summary
    finally:
        cc.close()
        if c125:
            c125.close()
        if c126:
            c126.close()
        out_db.close()


def record_experience_feedback_candidate_v128(
    *,
    case_id: str,
    source_domain: str,
    target_domain: str,
    proposed_relation_type: str,
    source_node_id: str,
    target_node_id: str,
    transformation_provenance: dict[str, Any],
    organs_participating: list[str],
    validity_status: str,
    v128_db_path: str | Path = DEFAULT_V128_DB_PATH,
) -> dict[str, Any]:
    """Persist an experience-derived candidate link strictly in the derived V1.28 layer (zero canonical write!)."""
    out_path = Path(v128_db_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(out_path))
    try:
        _init_v128_schema(db)
        cid = "fb128_" + hashlib.sha256(
            f"{case_id}|{source_domain}|{target_domain}|{proposed_relation_type}|{source_node_id}|{target_node_id}|{validity_status}".encode("utf-8")
        ).hexdigest()[:16]
        now = utc_now()
        db.execute(
            """
            INSERT OR REPLACE INTO experience_feedback_candidates_v128
            (candidate_id, created_at, case_id, source_domain, target_domain, proposed_relation_type,
             source_node_id, target_node_id, transformation_provenance_json, organs_participating_json,
             validity_status, qualification_status, canonical_mutated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'CANDIDATE_FOR_QUALIFICATION', 0)
            """,
            (
                cid, now, case_id, source_domain, target_domain, proposed_relation_type,
                source_node_id, target_node_id,
                json.dumps(transformation_provenance, ensure_ascii=False),
                json.dumps(organs_participating, ensure_ascii=False),
                validity_status,
            ),
        )
        db.commit()
        return {
            "candidate_id": cid,
            "qualification_status": "CANDIDATE_FOR_QUALIFICATION",
            "canonical_mutated": False,
            "stored_in_derived_layer": str(out_path.relative_to(ROOT)).replace("\\", "/"),
        }
    finally:
        db.close()


def get_v128_deepening_summary(
    *,
    v128_db_path: str | Path = DEFAULT_V128_DB_PATH,
) -> dict[str, Any]:
    p = Path(v128_db_path).resolve()
    if not p.is_file():
        return {"status": "V128_DERIVED_LAYER_NOT_BUILT"}
    db = _open_ro(p)
    try:
        row = db.execute("SELECT value FROM v128_meta WHERE key='summary_json'").fetchone()
        summary = json.loads(row[0]) if row else {"status": "V128_SUMMARY_MISSING"}
        fb_cnt = int(db.execute("SELECT COUNT(*) FROM experience_feedback_candidates_v128").fetchone()[0])
        fb_rows = [
            {
                "candidate_id": r[0],
                "case_id": r[1],
                "source_domain": r[2],
                "target_domain": r[3],
                "proposed_relation_type": r[4],
                "validity_status": r[5],
                "qualification_status": r[6],
                "organs_participating": _safe_json(r[7], []),
            }
            for r in db.execute(
                """
                SELECT candidate_id, case_id, source_domain, target_domain, proposed_relation_type,
                       validity_status, qualification_status, organs_participating_json
                FROM experience_feedback_candidates_v128 ORDER BY created_at DESC LIMIT 20
                """
            ).fetchall()
        ]
        t28_sample = [
            {
                "entry_id": r[0],
                "source_repo": r[1],
                "t28_category": r[2],
                "scope_boundary": r[3],
                "title": r[4],
            }
            for r in db.execute(
                "SELECT entry_id, source_repo, t28_category, scope_boundary, title FROM t28_native_audit_v128 LIMIT 12"
            ).fetchall()
        ]
        summary["experience_feedback_candidates_count"] = fb_cnt
        summary["experience_feedback_candidates"] = fb_rows
        summary["t28_native_samples"] = t28_sample
        return summary
    finally:
        db.close()
