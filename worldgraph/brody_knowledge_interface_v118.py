"""UWG V1.18 — Typed Knowledge Mobilization Interface & Research Cases for Brody (Strict Read-Only).

Provides Brody and Obsidia engines with:
1. A typed, inspectable knowledge unit contract: id, label, kind, epistemic_category,
   taxonomy_attachments, brody_pillars, conditions, relations, provenance, content_excerpt,
   usage_status (USED_IN_REASONING vs RETRIEVED_ONLY), and usage_justification.
2. Explicit mobilization over the 8 Brody capability pillars:
   sens, grammaire, logique, physique, mathematiques, memoire, preuves, transformations.
3. Executable real-data research cases covering questions Brody cannot yet answer reliably,
   including:
   - CASE_BRODY_01_BLUE_SKY ("Pourquoi le ciel est-il bleu ?") -> exposes real partial physics
     premises vs lexical surface hits (RETRIEVED_ONLY) and honestly detects the missing
     Rayleigh scattering (lambda^-4) law gap in canonical UWG (zero hallucination).
   - CASE_BRODY_02_HYPOTHESIS_VS_PROOF ("Quelle est la distinction entre une hypothèse et une preuve ?")
     -> constructs a grounded contrastive reasoning chain across hypothesis candidates, empirical
     evidence, and Anti-Ouroboros independence proofs.
   - CASE_BRODY_03_GRAMMAR_TO_LOGIC_MEANING ("Comment passer d'une structure grammaticale à une proposition logique vérifiable ?")
   - CASE_BRODY_04_PHYSICS_MATH_TRANSFORMATION ("Comment transférer le modèle mathématique d'un oscillateur mécanique vers un circuit électrique RLC ?")

NEVER modifies Brody, NEVER modifies data/canonical/worldgraph.sqlite3 (FREEZE=HOLD, KX108=UNCHANGED).
"""
from __future__ import annotations

import json
import re
import sqlite3
import unicodedata
from pathlib import Path
from typing import Any

from .canonical_storage import CANONICAL_DB_PATH
from .contracts import utc_now
from .tree34_taxonomy_v118 import (
    BRODY_CAPABILITY_PILLARS,
    DEFAULT_V118_DB_PATH,
    ObsidiaSemanticTaxonomyReader,
)

# Reverse map tax_id -> Brody pillars
_TAX_TO_PILLARS: dict[str, list[str]] = {}
for _pkey, _pmeta in BRODY_CAPABILITY_PILLARS.items():
    for _tid in _pmeta["tax_ids"]:
        _TAX_TO_PILLARS.setdefault(_tid, []).append(_pkey)

_NOISY_OR_TRACE_KINDS = frozenset({
    "exploration_step",
    "cognitive_method_step_execution",
    "event_log",
    "diagnostic",
    "performance_metric",
    "dynamic_path_candidate",
    "exploration",
    "exploration_path",
    "path",
    "taxonomy_tree",
    "taxonomy_category",
    "taxonomy_tree_variant_entry",
    "taxonomy_registry",
    "taxonomy_registry_variant",
})


def _norm_ascii(text: str) -> str:
    return unicodedata.normalize("NFKD", (text or "").lower()).encode("ascii", "ignore").decode("ascii")


def _classify_epistemic_category(kind: str, payload: dict[str, Any]) -> str:
    k = (kind or "").strip()
    ctx = payload.get("context") if isinstance(payload.get("context"), dict) else {}
    hc = ctx.get("historical_consolidation") if isinstance(ctx.get("historical_consolidation"), dict) else {}

    if k in {"evidence", "assertion_evidence", "proof_record"}:
        return "EMPIRICAL_EVIDENCE_OR_PROOF"
    if k in {"independence_assessment", "provenance"}:
        return "INDEPENDENCE_OR_PROVENANCE_CHECK"
    if k in {"semantic_knowledge_candidate", "hypothesis", "dynamic_path_candidate"} or hc.get("candidate_only") is True:
        return "HYPOTHESIS_OR_CANDIDATE"
    if k in {"scientific_law", "explanatory_model", "scientific_calculation", "scientific_simulation"}:
        return "SCIENTIFIC_LAW_OR_MODEL"
    if k in {"method", "scientific_method", "method_composition", "dynamic_method_composition", "structure_transformation"}:
        return "METHOD_OR_TRANSFORMATION"
    if k in {"linguistic_frame", "LearnedLinguisticStructure", "SymbolRecord", "mathematical_expression"}:
        return "LINGUISTIC_OR_SYMBOLIC_STRUCTURE"
    if k in {"semantic_proposition", "concept", "knowledge", "knowledge_summary", "derived_knowledge", "knowledge_composition", "derived_scientific_v064"}:
        return "CONCEPT_OR_PROPOSITION"
    if k in {"memory_payload_canonical_v027", "memory_payload_reference_v027", "MemoryRepresentation", "memory_record", "fractal_memory", "source", "bibliographic_record", "citation", "doctrine_source_reference"}:
        return "MEMORY_OR_SOURCE_RECORD"
    if k in _NOISY_OR_TRACE_KINDS:
        return "EXECUTION_TRACE"
    return "KNOWLEDGE_OBJECT"


def _extract_conditions(payload: dict[str, Any]) -> dict[str, Any]:
    """Extract real validity conditions, assumptions & constraints declared in canonical payload (never invent)."""
    items: list[str] = []
    for key in ("conditions", "assumptions", "preconditions", "constraints", "validity_conditions", "limits"):
        val = payload.get(key)
        if isinstance(val, list):
            for x in val:
                s = str(x).strip()
                if s and s not in items:
                    items.append(s[:220])
        elif isinstance(val, str) and val.strip():
            s = val.strip()[:220]
            if s not in items:
                items.append(s)
    for key in ("validity_domain", "scope", "domain_of_validity", "regime"):
        val = payload.get(key)
        if isinstance(val, str) and val.strip():
            entry = f"{key}={val.strip()[:160]}"
            if entry not in items:
                items.append(entry)
    ctx = payload.get("context")
    if isinstance(ctx, dict):
        for key in ("conditions", "assumptions", "validity_domain"):
            val = ctx.get(key)
            if isinstance(val, list):
                for x in val:
                    s = str(x).strip()[:220]
                    if s and s not in items:
                        items.append(s)
            elif isinstance(val, str) and val.strip():
                s = f"{key}={val.strip()[:160]}"
                if s not in items:
                    items.append(s)
    return {
        "declared_in_canonical": len(items) > 0,
        "status": "DECLARED" if items else "NONE_DECLARED_IN_CANONICAL",
        "items": items[:12],
    }


def _extract_provenance(
    payload: dict[str, Any],
    supporting_records: list[dict[str, Any]],
) -> dict[str, Any]:
    ctx = payload.get("context") if isinstance(payload.get("context"), dict) else {}
    hc = ctx.get("historical_consolidation") if isinstance(ctx.get("historical_consolidation"), dict) else {}
    prov: dict[str, Any] = {
        "source_id": payload.get("source_id") or ctx.get("source_id"),
        "source_record_id": payload.get("source_record_id"),
        "claim_id": payload.get("claim_id"),
        "archive": ctx.get("archive"),
        "doctrine_status": ctx.get("doctrine_status"),
        "source_database": hc.get("source_database"),
        "candidate_only_flag": hc.get("candidate_only"),
        "supporting_proofs_sources_memories": supporting_records,
    }
    return {k: v for k, v in prov.items() if v is not None and v != []}


def _extract_label_and_excerpt(node_id: str, payload: dict[str, Any]) -> tuple[str, str]:
    label = str(
        payload.get("label")
        or payload.get("name")
        or payload.get("title")
        or payload.get("clause")
        or payload.get("statement")
        or ""
    ).strip()
    content = str(
        payload.get("content")
        or payload.get("summary")
        or payload.get("definition")
        or payload.get("documentary_definition")
        or payload.get("description")
        or payload.get("text")
        or ""
    ).strip()
    if not label:
        label = content[:110] if content else node_id
    excerpt = (content or label)[:280]
    return label[:140], excerpt


def get_typed_knowledge_unit_v118(
    canonical_conn: sqlite3.Connection,
    reader: ObsidiaSemanticTaxonomyReader,
    node_id: str,
    *,
    usage_status: str = "RETRIEVED_ONLY",
    usage_justification: str = "Direct typed lookup without an active reasoning step.",
    reasoning_step_id: str | None = None,
    max_relations: int = 12,
) -> dict[str, Any]:
    """Return a fully typed, provenance-backed knowledge unit for Brody (read-only)."""
    row = canonical_conn.execute("SELECT id, kind, payload, updated_at FROM nodes WHERE id=?", (node_id,)).fetchone()
    if not row:
        return {"status": "NOT_FOUND", "id": node_id}

    nid, kind, raw_payload, updated_at = row
    payload = json.loads(raw_payload) if raw_payload else {}
    label, excerpt = _extract_label_and_excerpt(nid, payload)
    epistemic_category = _classify_epistemic_category(kind, payload)
    conditions = _extract_conditions(payload)

    # Taxonomy attachments & support records from V1.18 derived layer
    tax_attachments: list[dict[str, Any]] = []
    supporting_records: list[dict[str, Any]] = []
    pillars_set: set[str] = set()
    dconn = reader._connect()
    try:
        trows = dconn.execute(
            """
            SELECT a.tax_id, n.name_fr, n.depth, a.object_role, a.verification_tier, a.evidence_classes_json
            FROM object_taxonomy_attachments a
            JOIN taxonomy_nodes n ON n.tax_id = a.tax_id
            WHERE a.node_id = ?
            ORDER BY CASE a.verification_tier WHEN 'ESTABLISHED_CANONICAL' THEN 0 WHEN 'CONFIRMED_MULTI_EVIDENCE' THEN 1 ELSE 2 END, n.depth DESC
            """,
            (nid,),
        ).fetchall()
        for tid, name_fr, depth, role, tier, ev_json in trows:
            tax_attachments.append(
                {
                    "tax_id": tid,
                    "name_fr": name_fr,
                    "depth": depth,
                    "object_role": role,
                    "verification_tier": tier,
                    "evidence_classes": json.loads(ev_json),
                }
            )
            for p in _TAX_TO_PILLARS.get(tid, []):
                pillars_set.add(p)

        srows = dconn.execute(
            "SELECT support_node_id, support_role, link_origin FROM support_documents_knowledge WHERE knowledge_node_id=? LIMIT 8",
            (nid,),
        ).fetchall()
        supporting_records = [{"id": r[0], "support_role": r[1], "link_origin": r[2]} for r in srows]
    finally:
        dconn.close()

    # Real canonical relations (outgoing + incoming)
    relations: list[dict[str, Any]] = []
    erows = canonical_conn.execute(
        """
        SELECT id, source, predicate, target, semantic_domain
        FROM edges
        WHERE source = ? OR target = ?
        LIMIT ?
        """,
        (nid, nid, int(max_relations)),
    ).fetchall()
    for eid, src, pred, tgt, sdom in erows:
        direction = "OUTGOING" if src == nid else "INCOMING"
        other_id = tgt if src == nid else src
        orow = canonical_conn.execute("SELECT kind, payload FROM nodes WHERE id=?", (other_id,)).fetchone()
        other_kind = orow[0] if orow else "MISSING_TARGET"
        other_label = other_id
        if orow and orow[1]:
            other_label, _ = _extract_label_and_excerpt(other_id, json.loads(orow[1]))
        relations.append(
            {
                "edge_id": eid,
                "direction": direction,
                "predicate": pred,
                "neighbor_id": other_id,
                "neighbor_kind": other_kind,
                "neighbor_label": other_label[:110],
                "semantic_domain": sdom or "",
            }
        )

    provenance = _extract_provenance(payload, supporting_records)

    return {
        "status": "OK",
        "read_only": True,
        "id": nid,
        "label": label,
        "kind": kind,
        "updated_at": updated_at,
        "epistemic_category": epistemic_category,
        "brody_pillars": sorted(pillars_set),
        "taxonomy_attachments": tax_attachments,
        "conditions": conditions,
        "relations": relations,
        "provenance": provenance,
        "content_excerpt": excerpt,
        "usage_status": usage_status,
        "usage_justification": usage_justification,
        "reasoning_step_id": reasoning_step_id,
    }


def _safe_fts_search(canonical_conn: sqlite3.Connection, terms: list[str], limit: int = 20) -> list[tuple[str, str, str]]:
    clean = [re.sub(r"[^a-zA-Z0-9_]", "", t) for t in terms if len(re.sub(r"[^a-zA-Z0-9_]", "", t)) >= 2]
    if not clean:
        return []
    fts_expr = " OR ".join(f'"{t}"' for t in clean[:10])
    try:
        return canonical_conn.execute(
            "SELECT f.node_id, n.kind, n.payload FROM nodes_fts f JOIN nodes n ON n.id=f.node_id WHERE nodes_fts MATCH ? LIMIT ?",
            (fts_expr, int(limit)),
        ).fetchall()
    except sqlite3.OperationalError:
        return []


def _fts_count_exact(canonical_conn: sqlite3.Connection, term: str) -> int:
    clean = re.sub(r"[^a-zA-Z0-9_]", "", term)
    if not clean:
        return 0
    try:
        return int(
            canonical_conn.execute(
                "SELECT COUNT(*) FROM nodes_fts WHERE nodes_fts MATCH ?",
                (f'"{clean}"',),
            ).fetchone()[0]
        )
    except sqlite3.OperationalError:
        return 0


def mobilize_knowledge_for_brody_v118(
    canonical_conn: sqlite3.Connection,
    reader: ObsidiaSemanticTaxonomyReader,
    question: str,
    *,
    required_premises: list[dict[str, Any]] | None = None,
    target_pillars: list[str] | None = None,
    fts_terms: list[str] | None = None,
    limit_used: int = 8,
    limit_retrieved_only: int = 8,
) -> dict[str, Any]:
    """Mobilize typed UWG knowledge for a Brody question, strictly separating USED_IN_REASONING vs RETRIEVED_ONLY and detecting gaps."""
    q_clean = (question or "").strip()
    if not q_clean:
        return {
            "status": "NO_RESULTS",
            "question": question,
            "sufficiency_status": "EMPTY_QUESTION",
            "used_in_reasoning": [],
            "retrieved_only": [],
            "missing_premises_gaps": [],
        }

    # 1. Semantic context search over V1.18 taxonomy
    ctx_search = reader.search_by_semantic_context(canonical_conn, q_clean, limit=12)

    # 2. Gather candidate nodes (semantic taxonomy matches + FTS5 matches)
    candidate_pool: dict[str, tuple[str, dict[str, Any], str]] = {}
    for obj in ctx_search.get("objects", []):
        row = canonical_conn.execute("SELECT kind, payload FROM nodes WHERE id=?", (obj["id"],)).fetchone()
        if row:
            candidate_pool[obj["id"]] = (row[0], json.loads(row[1]) if row[1] else {}, "V118_TAXONOMY_CONTEXT")

    tokens = fts_terms if fts_terms is not None else [
        t for t in re.findall(r"[a-zA-Z0-9]+", _norm_ascii(q_clean)) if len(t) >= 3 and t not in {"pourquoi", "comment", "quelle", "quel", "est", "une", "les", "des", "dans", "pour", "avec", "entre", "vers", "sont", "sur"}
    ]
    for nid, kind, raw in _safe_fts_search(canonical_conn, tokens, limit=40):
        if nid not in candidate_pool:
            candidate_pool[nid] = (kind, json.loads(raw) if raw else {}, "CANONICAL_FTS5")

    # 3. Evaluate required premises (if structured case) or generic relevance
    used_units: list[dict[str, Any]] = []
    retrieved_only_units: list[dict[str, Any]] = []
    missing_gaps: list[dict[str, Any]] = []
    used_ids: set[str] = set()
    reasoning_steps: list[dict[str, Any]] = []

    if required_premises:
        for idx, prem in enumerate(required_premises, start=1):
            step_id = f"STEP_{idx:02d}"
            prem_id = prem["premise_id"]
            prem_desc = prem["description_fr"]
            must_terms = prem.get("must_match_any", [])
            preferred_kinds = set(prem.get("preferred_kinds", []))
            excluded_kinds = set(prem.get("excluded_kinds", [])) | _NOISY_OR_TRACE_KINDS
            exact_fts_check = prem.get("canonical_fts_probe_term")

            # Also pull targeted candidates for this specific premise from FTS5 and preferred_kinds
            if must_terms:
                for nid, kind, raw in _safe_fts_search(canonical_conn, must_terms, limit=25):
                    if nid not in candidate_pool:
                        candidate_pool[nid] = (kind, json.loads(raw) if raw else {}, f"PREMISE_FTS5:{prem_id}")
            for pk in prem.get("direct_kind_lookup", []):
                for nid, kind, raw in canonical_conn.execute(
                    "SELECT id, kind, payload FROM nodes WHERE kind=? LIMIT 8", (pk,)
                ):
                    if nid not in candidate_pool:
                        candidate_pool[nid] = (kind, json.loads(raw) if raw else {}, f"PREMISE_KIND:{pk}")

            # Check strict FTS presence if specified (e.g. "rayleigh" -> 0 hits!)
            exact_count = _fts_count_exact(canonical_conn, exact_fts_check) if exact_fts_check else None
            if exact_fts_check and exact_count == 0:
                missing_gaps.append(
                    {
                        "premise_id": prem_id,
                        "step_id": step_id,
                        "description_fr": prem_desc,
                        "probe_term": exact_fts_check,
                        "canonical_fts_hits": 0,
                        "gap_status": "MISSING_IN_CANONICAL_PATRIMONY",
                        "epistemic_directive": "ABSTAIN_DO_NOT_HALLUCINATE_MISSING_MECHANISM",
                    }
                )
                reasoning_steps.append(
                    {
                        "step_id": step_id,
                        "premise_id": prem_id,
                        "description_fr": prem_desc,
                        "status": "GAP_MISSING_IN_CANONICAL",
                        "used_unit_ids": [],
                    }
                )
                continue

            # Score candidate pool for this premise
            best_matches: list[tuple[int, str]] = []
            for nid, (kind, pl, _src) in candidate_pool.items():
                if nid in used_ids:
                    continue
                if kind in excluded_kinds:
                    continue
                lbl, exc = _extract_label_and_excerpt(nid, pl)
                hay = _norm_ascii(
                    f"{kind.replace('_', ' ')} {lbl} {exc} {json.dumps(pl.get('assumptions', ''))} {json.dumps(pl.get('conditions', ''))} {json.dumps(pl.get('context', {}).get('archive', '') if isinstance(pl.get('context'), dict) else '')}"
                )
                matched_terms = [t for t in must_terms if re.search(rf"\b{re.escape(_norm_ascii(t).replace('_', ' '))}", hay)]
                if not matched_terms and kind not in preferred_kinds:
                    continue
                score = len(matched_terms) * 4
                if kind in preferred_kinds:
                    score += 8
                if _extract_conditions(pl)["declared_in_canonical"]:
                    score += 4
                if len(exc) >= 40:
                    score += 2
                best_matches.append((score, nid))

            best_matches.sort(key=lambda x: (-x[0], x[1]))
            selected_for_step = best_matches[: max(1, min(2, limit_used - len(used_units)))]
            if not selected_for_step:
                missing_gaps.append(
                    {
                        "premise_id": prem_id,
                        "step_id": step_id,
                        "description_fr": prem_desc,
                        "canonical_fts_hits": exact_count,
                        "gap_status": "NO_QUALIFIED_PRIMARY_PREMISE_FOUND",
                        "epistemic_directive": "RETRIEVAL_INSUFFICIENT_FOR_STEP",
                    }
                )
                reasoning_steps.append(
                    {
                        "step_id": step_id,
                        "premise_id": prem_id,
                        "description_fr": prem_desc,
                        "status": "UNSATISFIED_PREMISE",
                        "used_unit_ids": [],
                    }
                )
            else:
                step_unit_ids = []
                for _sc, nid in selected_for_step:
                    used_ids.add(nid)
                    step_unit_ids.append(nid)
                    unit = get_typed_knowledge_unit_v118(
                        canonical_conn,
                        reader,
                        nid,
                        usage_status="USED_IN_REASONING",
                        usage_justification=f"Mobilisé pour l'étape {step_id} ({prem_id}) : {prem_desc}",
                        reasoning_step_id=step_id,
                    )
                    used_units.append(unit)
                reasoning_steps.append(
                    {
                        "step_id": step_id,
                        "premise_id": prem_id,
                        "description_fr": prem_desc,
                        "status": "GROUNDED_IN_CANONICAL",
                        "used_unit_ids": step_unit_ids,
                    }
                )
    else:
        # Generic mobilization: promote primary non-trace knowledge objects with real content & taxonomy backing
        scored_generic: list[tuple[int, str]] = []
        for nid, (kind, pl, src) in candidate_pool.items():
            if kind in _NOISY_OR_TRACE_KINDS:
                continue
            lbl, exc = _extract_label_and_excerpt(nid, pl)
            if len(exc) < 25:
                continue
            sc = 5 if src == "V118_TAXONOMY_CONTEXT" else 3
            if _extract_conditions(pl)["declared_in_canonical"]:
                sc += 3
            if kind in {"scientific_law", "explanatory_model", "method", "scientific_method", "evidence", "independence_assessment", "semantic_proposition"}:
                sc += 4
            scored_generic.append((sc, nid))
        scored_generic.sort(key=lambda x: (-x[0], x[1]))
        for idx, (_sc, nid) in enumerate(scored_generic[:limit_used], start=1):
            used_ids.add(nid)
            used_units.append(
                get_typed_knowledge_unit_v118(
                    canonical_conn,
                    reader,
                    nid,
                    usage_status="USED_IN_REASONING",
                    usage_justification="Connaissance typée primaire sélectionnée comme prémisse active.",
                    reasoning_step_id=f"STEP_{idx:02d}",
                )
            )

    # 4. Explicitly catalog RETRIEVED_ONLY items (prioritizing illustrative lexical/surface/trace hits over taxonomy meta-wrappers)
    non_used_items = [
        (nid, kind, pl, src)
        for nid, (kind, pl, src) in candidate_pool.items()
        if nid not in used_ids
    ]
    non_used_items.sort(
        key=lambda x: (
            1 if x[1].startswith("taxonomy_") else 0,
            0 if x[3] == "CANONICAL_FTS5" else 1,
            x[0],
        )
    )
    for nid, kind, pl, src in non_used_items:
        if len(retrieved_only_units) >= limit_retrieved_only:
            break
        if kind in _NOISY_OR_TRACE_KINDS:
            reason = f"EXECUTION_TRACE_OR_META_WRAPPER_EXCLUDED_FROM_PREMISES (kind={kind}, source={src})"
        elif kind == "linguistic_frame":
            reason = f"LEXICAL_OR_GRAMMAR_SURFACE_MATCH_WITHOUT_EXPLANATORY_MECHANISM (source={src})"
        else:
            reason = f"RETRIEVED_SURFACE_OR_PERIPHERAL_NOT_SELECTED_FOR_REASONING_CHAIN (source={src})"
        retrieved_only_units.append(
            get_typed_knowledge_unit_v118(
                canonical_conn,
                reader,
                nid,
                usage_status="RETRIEVED_ONLY",
                usage_justification=reason,
                reasoning_step_id=None,
            )
        )

    # 5. Honest sufficiency verdict
    if required_premises:
        if not missing_gaps and used_units:
            sufficiency = "SUFFICIENT_FOR_GROUNDED_REASONING"
            action = "EXECUTE_GROUNDED_REASONING_WITH_PROVENANCE"
        elif used_units and missing_gaps:
            sufficiency = "PARTIAL_INSUFFICIENT_GAP_DETECTED"
            action = "ABSTAIN_FROM_COMPLETE_CLAIM_AND_REPORT_EXACT_MISSING_PREMISES"
        else:
            sufficiency = "NO_GROUNDING_IN_PATRIMONY"
            action = "ABSTAIN_AND_REQUEST_CANONICAL_ENRICHMENT"
    else:
        sufficiency = "GROUNDED_CONTEXT_AVAILABLE" if used_units else "NO_GROUNDING_IN_PATRIMONY"
        action = "USE_TYPED_PREMISES_WITH_CONDITIONS" if used_units else "ABSTAIN_NO_MATCHING_PREMISES"

    return {
        "status": "OK" if (used_units or retrieved_only_units or missing_gaps) else "NO_RESULTS",
        "read_only": True,
        "question": q_clean,
        "target_pillars": target_pillars or sorted({p for u in used_units for p in u.get("brody_pillars", [])}),
        "sufficiency_status": sufficiency,
        "recommended_brody_action": action,
        "matched_disciplines": ctx_search.get("matched_disciplines", []),
        "transversal_bridges": ctx_search.get("transversal_bridges", []),
        "reasoning_steps": reasoning_steps,
        "counts": {
            "total_candidates_retrieved": len(candidate_pool),
            "used_in_reasoning_count": len(used_units),
            "retrieved_only_count": len(retrieved_only_units),
            "missing_premises_gaps_count": len(missing_gaps),
        },
        "used_in_reasoning": used_units,
        "retrieved_only": retrieved_only_units,
        "missing_premises_gaps": missing_gaps,
    }


BRODY_RESEARCH_CASES_SPEC: list[dict[str, Any]] = [
    {
        "case_id": "CASE_BRODY_01_BLUE_SKY",
        "title_fr": "Pourquoi le ciel est-il bleu ?",
        "question": "Pourquoi le ciel est-il bleu ?",
        "brody_blindspot_reason": "Question de physique optique atmosphérique : piège classique où une recherche lexicale naïve ramène 'sky'/'blue'/'clouds'/'water cycle' sans le mécanisme physique de diffusion de Rayleigh (I proportionnel à lambda^-4).",
        "target_pillars": ["physique", "sens", "preuves"],
        "fts_terms": ["sky", "blue", "atmosphere", "wavelength", "optics", "scattering", "spectrum", "refraction"],
        "required_premises": [
            {
                "premise_id": "P_ATMOSPHERE_MEDIUM",
                "description_fr": "Existence d'une atmosphère gazeuse terrestre (pression, densité moléculaire, couches atmosphériques).",
                "must_match_any": ["atmosphere", "atmospheric"],
                "preferred_kinds": ["knowledge", "scientific_law", "concept", "knowledge_summary"],
                "excluded_kinds": ["linguistic_frame"],
            },
            {
                "premise_id": "P_OPTICAL_SPECTRUM_WAVELENGTH",
                "description_fr": "Propriétés ondulatoires de la lumière visible (longueur d'onde, spectre électromagnétique, optique, réfraction).",
                "must_match_any": ["wavelength", "refraction", "optics", "spectrum", "electromagnetic"],
                "preferred_kinds": ["derived_scientific_v064", "scientific_law", "knowledge", "concept", "entity"],
                "excluded_kinds": ["linguistic_frame"],
            },
            {
                "premise_id": "P_RAYLEIGH_SCATTERING_LAW",
                "description_fr": "Loi physique de diffusion élastique de Rayleigh (intensité diffusée proportionnelle à 1/lambda^4 favorisant les courtes longueurs d'onde bleues).",
                "must_match_any": ["rayleigh"],
                "canonical_fts_probe_term": "rayleigh",
                "preferred_kinds": ["scientific_law", "knowledge", "explanatory_model"],
                "excluded_kinds": ["linguistic_frame"],
            },
        ],
    },
    {
        "case_id": "CASE_BRODY_02_HYPOTHESIS_VS_PROOF",
        "title_fr": "Distinction opératoire entre hypothèse et preuve",
        "question": "Quelle est la distinction entre une hypothèse et une preuve ?",
        "brody_blindspot_reason": "Question épistémologique et logique centrale pour Brody : ne jamais confondre une proposition candidate (hypothèse) ni une répétition circulaire avec une preuve empirique indépendamment corroborée.",
        "target_pillars": ["logique", "preuves", "sens", "memoire"],
        "fts_terms": ["hypothesis", "evidence", "proof", "corroboration", "independence", "anti_ouroboros"],
        "required_premises": [
            {
                "premise_id": "P_HYPOTHESIS_STATUS",
                "description_fr": "Définition opératoire d'une hypothèse / connaissance candidate (non encore définitivement établie, révisable).",
                "must_match_any": ["hypothesis", "candidate", "assumptions"],
                "preferred_kinds": ["semantic_knowledge_candidate", "knowledge_gap", "knowledge"],
                "direct_kind_lookup": ["semantic_knowledge_candidate"],
                "excluded_kinds": ["linguistic_frame"],
            },
            {
                "premise_id": "P_EMPIRICAL_PROOF_EVIDENCE",
                "description_fr": "Preuve empirique ou formelle traçable, rattachée à une assertion et soumise à des conditions de validité.",
                "must_match_any": ["evidence", "proof", "preuve", "claim"],
                "preferred_kinds": ["evidence", "assertion_evidence", "proof_record"],
                "direct_kind_lookup": ["evidence"],
                "excluded_kinds": ["linguistic_frame"],
            },
            {
                "premise_id": "P_INDEPENDENCE_ANTI_OUROBOROS",
                "description_fr": "Critère d'indépendance des sources et garde-fou Anti-Ouroboros empêchant une auto-corroboration circulaire.",
                "must_match_any": ["independence", "anti-ouroboros", "anti_ouroboros", "corroboration"],
                "preferred_kinds": ["independence_assessment", "method", "doctrine_source_reference"],
                "direct_kind_lookup": ["independence_assessment"],
                "excluded_kinds": ["linguistic_frame"],
            },
        ],
    },
    {
        "case_id": "CASE_BRODY_03_GRAMMAR_TO_LOGIC_MEANING",
        "title_fr": "Passage grammaire -> sens -> logique -> preuve",
        "question": "Comment passer d'une structure grammaticale à une proposition logique vérifiable ?",
        "brody_blindspot_reason": "Chaîne cognitive fondamentale de Brody : relier l'analyse grammaticale (T10) aux propositions de sens (T04), aux règles logiques (T14/T06) et aux preuves (T27).",
        "target_pillars": ["grammaire", "sens", "logique", "preuves"],
        "fts_terms": ["grammar", "semantic", "proposition", "logic", "verification"],
        "required_premises": [
            {
                "premise_id": "P_GRAMMAR_STRUCTURE",
                "description_fr": "Cadre linguistique ou structure syntaxique extraite du langage naturel.",
                "must_match_any": ["grammar", "clause", "syntax", "linguistic"],
                "preferred_kinds": ["linguistic_frame", "LearnedLinguisticStructure", "method"],
                "excluded_kinds": [],
            },
            {
                "premise_id": "P_SEMANTIC_PROPOSITION",
                "description_fr": "Proposition de sens explicite reliant concepts et prédicats.",
                "must_match_any": ["semantic", "proposition", "meaning"],
                "preferred_kinds": ["semantic_proposition", "method", "concept"],
                "excluded_kinds": ["linguistic_frame"],
            },
            {
                "premise_id": "P_LOGICAL_EQUIVALENCE_VERIFICATION",
                "description_fr": "Règle logique ou méthode de vérification préservant la validité sous conditions.",
                "must_match_any": ["equivalence", "logic", "verification", "proof", "preuve"],
                "preferred_kinds": ["method", "scientific_method", "evidence", "independence_assessment"],
                "excluded_kinds": ["linguistic_frame"],
            },
        ],
    },
    {
        "case_id": "CASE_BRODY_04_PHYSICS_MATH_TRANSFORMATION",
        "title_fr": "Transfert structurel oscillateur mécanique -> circuit électrique RLC",
        "question": "Comment transférer le modèle mathématique d'un oscillateur mécanique vers un circuit électrique RLC ?",
        "brody_blindspot_reason": "Capacité de transformation inter-domaines de Brody : exploiter un isomorphisme différentiel entre physique mécanique (T11.1.4), mathématiques (T11.2.3), électronique (T12.1.1) et opérateurs de transformation (T22.2) sous conditions explicites.",
        "target_pillars": ["physique", "mathematiques", "transformations", "memoire"],
        "fts_terms": ["oscillator", "rlc", "damped", "differential", "transformation", "isomorphism"],
        "required_premises": [
            {
                "premise_id": "P_OSCILLATOR_MODEL",
                "description_fr": "Modèle d'oscillateur harmonique ou amorti en physique / dynamique.",
                "must_match_any": ["oscillator", "harmonic", "damped", "resonance"],
                "preferred_kinds": ["scientific_law", "explanatory_model", "knowledge", "concept", "derived_knowledge"],
                "excluded_kinds": ["linguistic_frame"],
            },
            {
                "premise_id": "P_TRANSFORMATION_EQUIVALENCE",
                "description_fr": "Opérateur ou méthode de transformation préservant l'équivalence algébrique ou structurelle sous conditions.",
                "must_match_any": ["transformation", "equivalence", "isomorphism", "inverse"],
                "preferred_kinds": ["method", "structure_transformation", "scientific_method", "canonical_structure"],
                "excluded_kinds": ["linguistic_frame"],
            },
            {
                "premise_id": "P_RLC_TARGET_ANALOGY",
                "description_fr": "Domaine cible électrique RLC partageant la même forme différentielle.",
                "must_match_any": ["rlc", "circuit", "inductor", "capacitor", "impedance"],
                "preferred_kinds": ["knowledge", "concept", "explanatory_model", "method", "derived_knowledge"],
                "excluded_kinds": ["linguistic_frame"],
            },
        ],
    },
]


def get_brody_read_contract_v118(
    reader: ObsidiaSemanticTaxonomyReader,
) -> dict[str, Any]:
    """Return the typed read-only contract exposed by UWG V1.18 for Brody's future integration."""
    tree = reader.get_taxonomy_tree()
    return {
        "status": "OK",
        "contract_version": "1.18-brody-read-contract",
        "timestamp": utc_now(),
        "read_only": True,
        "brody_modified_from_uwg": False,
        "governance": tree.get("governance", {}),
        "canonical_db_bytes_unchanged": tree.get("canonical_db_bytes_unchanged"),
        "eight_brody_pillars": tree.get("brody_capability_pillars", {}),
        "typed_knowledge_unit_schema": {
            "required_fields": [
                "id",
                "label",
                "kind",
                "epistemic_category",
                "brody_pillars",
                "taxonomy_attachments",
                "conditions",
                "relations",
                "provenance",
                "content_excerpt",
                "usage_status",
                "usage_justification",
                "reasoning_step_id",
            ],
            "usage_status_enum": ["USED_IN_REASONING", "RETRIEVED_ONLY"],
            "sufficiency_status_enum": [
                "SUFFICIENT_FOR_GROUNDED_REASONING",
                "PARTIAL_INSUFFICIENT_GAP_DETECTED",
                "NO_GROUNDING_IN_PATRIMONY",
            ],
        },
        "http_read_endpoints": [
            {"method": "GET", "path": "/v1/brody/v118/contract", "purpose": "Inspect the V1.18 typed Brody read contract and 8 capability pillars"},
            {"method": "GET", "path": "/v1/brody/v118/unit?node_id=...", "purpose": "Fetch one typed knowledge unit with conditions, relations, provenance & taxonomy"},
            {"method": "GET", "path": "/v1/brody/v118/mobilize?q=...", "purpose": "Mobilize typed knowledge for any question (USED_IN_REASONING vs RETRIEVED_ONLY)"},
            {"method": "GET", "path": "/v1/brody/v118/cases", "purpose": "Run/inspect the 4 Brody benchmark research cases (ciel bleu, hypothèse/preuve, grammaire->logique, oscillateur->RLC)"},
        ],
    }


def run_brody_research_cases_v118(
    canonical_conn: sqlite3.Connection,
    reader: ObsidiaSemanticTaxonomyReader,
    *,
    report_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Execute all 4 Brody research cases live against canonical UWG + V1.18 taxonomy and optionally write JSON/MD deliverables."""
    contract = get_brody_read_contract_v118(reader)
    cases_out: list[dict[str, Any]] = []
    for spec in BRODY_RESEARCH_CASES_SPEC:
        res = mobilize_knowledge_for_brody_v118(
            canonical_conn,
            reader,
            spec["question"],
            required_premises=spec["required_premises"],
            target_pillars=spec["target_pillars"],
            fts_terms=spec["fts_terms"],
            limit_used=6,
            limit_retrieved_only=5,
        )
        cases_out.append(
            {
                "case_id": spec["case_id"],
                "title_fr": spec["title_fr"],
                "brody_blindspot_reason": spec["brody_blindspot_reason"],
                **res,
            }
        )

    bundle = {
        "version": "1.18",
        "timestamp": utc_now(),
        "read_only": True,
        "brody_modified_from_uwg": False,
        "contract": contract,
        "research_cases_count": len(cases_out),
        "research_cases": cases_out,
    }

    if report_dir is not None:
        rdir = Path(report_dir).resolve()
        rdir.mkdir(parents=True, exist_ok=True)
        (rdir / "UWG_V1.18_BRODY_READ_CONTRACT_AND_CASES.json").write_text(
            json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        md = [
            "# UWG V1.18 — Contrat de Lecture Typé & Cas de Recherche pour Brody",
            "",
            f"- **Date** : `{bundle['timestamp']}` · **Mode** : strictement lecture seule (`brody_modified_from_uwg=false`, `FREEZE=HOLD`, `KX108=UNCHANGED`)",
            "- **Distinction explicite** : chaque connaissance retournée porte `usage_status` ∈ `{USED_IN_REASONING, RETRIEVED_ONLY}` + `conditions` + `relations` + `provenance`.",
            "",
            "## 1. Les 8 Piliers Tree34 pour Brody",
            "",
            "| Pilier Brody | Disciplines Tree34 | Objets distincts accessibles | Finalité |",
            "|---|---|---:|---|",
        ]
        for pkey, pval in contract["eight_brody_pillars"].items():
            md.append(
                f"| **{pkey}** ({pval['label_fr']}) | `{', '.join(pval['tax_ids'])}` | {pval['distinct_objects_accessible']:,} | {pval['purpose']} |"
            )
        md.extend(["", "## 2. Cas de Recherche Brody Exécutés sur Données Canoniques Réelles", ""])
        for c in cases_out:
            cnt = c["counts"]
            md.extend(
                [
                    f"### {c['case_id']} — {c['title_fr']}",
                    f"- **Question** : « {c['question']} »",
                    f"- **Piliers mobilisés** : `{', '.join(c['target_pillars'])}`",
                    f"- **Verdict de suffisance** : `{c['sufficiency_status']}` → Action Brody : `{c['recommended_brody_action']}`",
                    f"- **Séparation Retrouvé / Utilisé** : `{cnt['total_candidates_retrieved']}` candidats retrouvés → **{cnt['used_in_reasoning_count']} `USED_IN_REASONING`** · **{cnt['retrieved_only_count']} `RETRIEVED_ONLY`** · **{cnt['missing_premises_gaps_count']} lacune(s) détectée(s)**",
                    "",
                ]
            )
            if c["used_in_reasoning"]:
                md.append("**Connaissances effectivement utilisées dans le raisonnement (`USED_IN_REASONING`)** :")
                for u in c["used_in_reasoning"]:
                    cond_txt = "; ".join(u["conditions"]["items"][:2]) if u["conditions"]["declared_in_canonical"] else "NONE_DECLARED_IN_CANONICAL"
                    md.append(
                        f"- `[{u['reasoning_step_id']}]` `{u['id']}` (**{u['kind']}**, `{u['epistemic_category']}`) — *{u['label']}* · Conditions : `{cond_txt}` · Relations : `{len(u['relations'])}` · Justification : {u['usage_justification']}"
                    )
            if c["retrieved_only"]:
                md.append("")
                md.append("**Connaissances retrouvées mais NON utilisées dans le raisonnement (`RETRIEVED_ONLY`)** :")
                for u in c["retrieved_only"][:3]:
                    md.append(
                        f"- `{u['id']}` (**{u['kind']}**) — *{u['label']}* · Motif d'exclusion : `{u['usage_justification']}`"
                    )
            if c["missing_premises_gaps"]:
                md.append("")
                md.append("**Lacunes détectées dans le patrimoine canonique (zéro hallucination)** :")
                for g in c["missing_premises_gaps"]:
                    md.append(
                        f"- `[{g['step_id']}]` `{g['premise_id']}` — {g['description_fr']} (`gap_status={g['gap_status']}`, `canonical_fts_hits={g.get('canonical_fts_hits')}`)"
                    )
            md.append("")
        (rdir / "UWG_V1.18_BRODY_CASES_REPORT.md").write_text("\n".join(md), encoding="utf-8")

    return bundle
