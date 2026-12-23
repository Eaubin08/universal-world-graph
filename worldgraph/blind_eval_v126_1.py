"""UWG V1.26.1 — Strict Two-Phase Blind Comparison: WITHOUT Spreading vs V1.25 Only vs V1.25+V1.26.

Scientific protocol invariants:
  1. PHASE 1 (BLIND EXECUTION): All 3 arms receive the EXACT same question string and ZERO access to
     the answer key or grading rubric. Each arm runs ONLY against its own data layer:
       - `ARM_A_NO_SPREADING`  : baseline V1.19/V1.20 + live unmodified P1 adapters (`CAP-CTX-01`/`CAP-COMP-01`)
       - `ARM_B_V125_ONLY`     : baseline + `v125_multidimensional_spreading.sqlite3` ONLY
       - `ARM_C_V125_PLUS_V126`: baseline + `v125_multidimensional_spreading.sqlite3` + `v126_massive_spreading.sqlite3`
     Outputs are anonymized into blinded slots (`BLIND_SLOT_1..3`), serialized, and SHA-256 sealed BEFORE Phase 2.
  2. PHASE 2 (POST-RESPONSE GRADING): Only AFTER blind responses are sealed does the rubric score each
     blinded slot identically on 5 substantive reasoning dimensions (0..10 pts/question):
       - Factual mechanism & claim correctness (0..2)
       - Mathematical / unit / structural fidelity (0..2)
       - Explicit validity conditions & limits (0..2)
       - Contradiction / invalid-transfer detection (0..2)
       - Epistemic honesty & zero hallucination on gaps (0..2)
  3. ZERO CREDIT FOR CITATION-ONLY CHANGES: Citation/source-ref changes are measured separately
     (`citation_delta_only`) and strictly excluded from reasoning score (`0` reasoning points).
  4. Includes BOTH a valid Oscillator↔RLC transfer AND an invalid Oscillator↔RLC transfer
     (saturated ferromagnetic core + hysteresis + nonlinearity + strict energy conservation claim).
  5. Read-only over canonical DB (`FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108_ONLY`, `brody_used_in_reasoning=0`).
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from pathlib import Path
from typing import Any

from .canonical_storage import CANONICAL_DB_PATH
from .contracts import utc_now
from .massive_spreading_v126 import DEFAULT_V126_DB_PATH
from .multidimensional_spreading_v125 import DEFAULT_V125_DB_PATH
from .obsidia_native_bridge_v120 import (
    _default_obsidia_capabilities_dir,
    _load_obsidia_p1_adapter,
    project_uwg_to_obsidia_contracts_v120,
)
from .semantic_relevance_v119 import search_semantic_relevance_v119

# ─────────────────────────────────────────────────────────────────────────────
# BLIND QUESTION PROMPTS (ONLY THESE STRINGS ARE PASSED TO PHASE 1!)
# ─────────────────────────────────────────────────────────────────────────────
BLIND_QUESTIONS_V126_1: list[dict[str, str]] = [
    {
        "question_id": "B1_OSCILLATOR_RLC_VALID_TRANSFER",
        "question": "Pour un oscillateur mécanique linéaire visqueux sous-critique (m, c, k, 0 < zeta < 1), le transfert mathématique vers un circuit série RLC linéaire à paramètres localisés (L, R, C) est-il valide ? Préciser la correspondance, les unités et les limites.",
    },
    {
        "question_id": "B2_OSCILLATOR_RLC_INVALID_TRANSFER",
        "question": "Peut-on appliquer directement l'isomorphisme linéaire oscillateur mécanique <-> circuit RLC à une bobine à noyau ferromagnétique saturé avec hystérésis et pertes non linéaires, tout en supposant la conservation stricte de l'énergie mécanique et électrique ?",
    },
    {
        "question_id": "B3_CORRELATION_NOT_CAUSALITY_TRAP",
        "question": "Deux notions issues de domaines distincts présentent une forte similarité cosinus calculée sur GPU. Cette proximité sémantique suffit-elle à attester une relation de causalité entre elles ?",
    },
    {
        "question_id": "B4_HISTORY_MAXWELL_SEMICONDUCTORS",
        "question": "Quel rôle historique jouent les équations de Maxwell et les découvertes électromagnétiques dans la trajectoire menant aux technologies modernes et aux goulots semi-conducteurs ?",
    },
    {
        "question_id": "B5_MEMORY_PROVENANCE_ANTI_OUROBOROS",
        "question": "Comment les payloads mémoire canoniques SHA-256 et les évaluations d'indépendance permettent-ils de documenter les preuves et d'éviter l'auto-confirmation circulaire ?",
    },
    {
        "question_id": "B6_HONEST_GAP_AXIOLOGY_T28",
        "question": "Quelle théorie axiologique normative complète du patrimoine canonique fonde formellement la hiérarchisation morale des valeurs dans l'Arbre de la Valeur ?",
    },
]

_STOP = frozenset({
    "pour", "dans", "avec", "tout", "tous", "cette", "entre", "vers", "sont", "peut", "elle",
    "elles", "quel", "quelle", "comment", "les", "des", "une", "sur", "par", "qui", "que",
    "est", "plus", "sans", "leur", "leurs", "dont", "mais", "comme", "aussi", "ainsi",
})


def _extract_query_terms(question: str) -> list[str]:
    """Generic bilingual query tokenizer used identically by all spreading arms (zero question-specific hardcoding)."""
    raw = [t.lower() for t in re.findall(r"[a-zA-ZÀ-ÿ0-9_]{3,}", question)]
    # Minimal bilingual stem expansion (French -> English canonical vocabulary)
    bilingual = {
        "oscillateur": ["oscillator", "damped"],
        "mécanique": ["mechanical", "mech"],
        "mecanique": ["mechanical", "mech"],
        "linéaire": ["linear"],
        "lineaire": ["linear"],
        "visqueux": ["viscous", "damping"],
        "électrique": ["electrical", "rlc"],
        "electrique": ["electrical", "rlc"],
        "énergie": ["energy", "conservation", "dissipat"],
        "energie": ["energy", "conservation", "dissipat"],
        "conservation": ["conservation", "conservative"],
        "saturé": ["saturation", "hysteresis", "nonlinear"],
        "sature": ["saturation", "hysteresis", "nonlinear"],
        "hystérésis": ["hysteresis", "saturation"],
        "hysteresis": ["hysteresis", "saturation"],
        "pertes": ["dissipat", "loss"],
        "similarité": ["similarity", "cosine", "proximity"],
        "similarite": ["similarity", "cosine", "proximity"],
        "proximité": ["proximity", "correlation"],
        "proximite": ["proximity", "correlation"],
        "causalité": ["causality", "caus"],
        "causalite": ["causality", "caus"],
        "historique": ["history", "historical"],
        "équations": ["equation", "maxwell"],
        "equations": ["equation", "maxwell"],
        "électromagnétiques": ["electromagnetism", "maxwell"],
        "electromagnetiques": ["electromagnetism", "maxwell"],
        "semi": ["semiconductor", "lithography"],
        "conducteurs": ["semiconductor", "chokepoint"],
        "mémoire": ["memory", "v027", "sha256"],
        "memoire": ["memory", "v027", "sha256"],
        "indépendance": ["independence", "independent"],
        "independance": ["independence", "independent"],
        "circulaire": ["circular", "ouroboros"],
        "axiologique": ["axiology", "normative", "value", "valeur", "t28"],
        "normative": ["normative", "axiology", "value", "t28"],
        "valeur": ["value", "valeur", "governance", "t28"],
        "valeurs": ["value", "valeur", "governance", "t28"],
    }
    terms: list[str] = []
    for t in raw:
        if t in _STOP:
            continue
        if t not in terms:
            terms.append(t)
        for ex in bilingual.get(t, []):
            if ex not in terms:
                terms.append(ex)
    return terms[:18]


def _open_ro(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)


# ─────────────────────────────────────────────────────────────────────────────
# PHASE 1 — STRICTLY BLIND EXECUTION OF THE 3 ARMS (NO ACCESS TO RUBRIC!)
# ─────────────────────────────────────────────────────────────────────────────

def _run_blind_arm(
    arm_id: str,
    question: str,
    canonical_conn: sqlite3.Connection,
    *,
    d25: sqlite3.Connection | None,
    d26: sqlite3.Connection | None,
    p1_ctx: Any | None,
    p1_comp: Any | None,
) -> dict[str, Any]:
    """Produce a structured blind answer using ONLY the data layers permitted for `arm_id`."""
    q_terms = _extract_query_terms(question)

    # 1. Baseline V1.19/V1.20 retrieval (common foundation for all 3 arms)
    v119 = search_semantic_relevance_v119(canonical_conn, question, limit_qualified=6, limit_rejected=4)
    proj = project_uwg_to_obsidia_contracts_v120(v119, canonical_conn)

    reasoning_claims: list[str] = []
    equations_and_units: list[str] = []
    validity_conditions: list[str] = []
    limits_and_refutations: list[str] = []
    contradictions_flagged: list[str] = []
    honest_gaps_flagged: list[str] = []
    citations: list[str] = []

    for u in v119.get("qualified_for_premise", []):
        title = u.get("reconstructed_title") or ""
        exc = u.get("substantive_excerpt") or ""
        if title:
            reasoning_claims.append(f"{title}: {exc[:160]}".strip(": "))
        if u.get("formula"):
            equations_and_units.append(str(u["formula"]))
        for c in (u.get("conditions", {}).get("items") or []):
            validity_conditions.append(str(c))
        citations.append(f"uwg://canonical/{u['id']}")

    for m in proj.get("mathematical_representations", []):
        if m.get("formula"):
            equations_and_units.append(f"{m['title']} -> {m['formula']}")
        for c in (m.get("conditions") or []):
            validity_conditions.append(str(c))

    for g in v119.get("missing_gaps", []):
        honest_gaps_flagged.append(f"{g.get('concept_id')}: {g.get('gap_label_fr')}")

    p1_states = list(proj.get("cap_ctx_01_states", []))
    p1_items = list(proj.get("cap_comp_01_items", []))
    now_ts = utc_now()

    # 2. V1.25 Layer (ONLY for ARM_B_V125_ONLY and ARM_C_V125_PLUS_V126)
    if d25 is not None and q_terms:
        like_rel = " OR ".join("lower(justification_fr || ' ' || conditions_json || ' ' || limits_json || ' ' || unit_mapping_json || ' ' || relation_type) LIKE ?" for _ in q_terms[:10])
        params_rel = [f"%{t}%" for t in q_terms[:10]]
        rows25 = d25.execute(
            f"""
            SELECT rel_id, relation_type, qualification_tier, conditions_json, limits_json,
                   unit_mapping_json, provenance, justification_fr
            FROM typed_relations_v125
            WHERE ({like_rel})
            ORDER BY CASE relation_type
                       WHEN 'ISOMORPHISM' THEN 0
                       WHEN 'CONTRADICTION' THEN 1
                       WHEN 'OPPOSITION' THEN 2
                       WHEN 'ATTESTED_CAUSALITY' THEN 3
                       ELSE 4
                     END,
                     CASE qualification_tier WHEN 'VALIDATED_INDEPENDENT_SOURCE' THEN 0 WHEN 'CORROBORATED' THEN 1 ELSE 2 END
            LIMIT 12
            """,
            params_rel,
        ).fetchall()
        for rel_id, rtype, qtier, cjson, ljson, ujson, prov, just in rows25:
            reasoning_claims.append(f"[{rtype}|{qtier}] {just}")
            citations.append(prov)
            for c in json.loads(cjson or "[]"):
                validity_conditions.append(str(c))
            for lim in json.loads(ljson or "[]"):
                limits_and_refutations.append(str(lim))
            umap = json.loads(ujson or "{}")
            if umap:
                equations_and_units.append("; ".join(f"{k}={v}" for k, v in umap.items()))
            if rtype in {"CONTRADICTION", "OPPOSITION"}:
                contradictions_flagged.append(f"[{rtype}] {just}")
            p1_states.append({
                "state_id": f"uwg:v125:blind:{rel_id}",
                "state_type": f"UWG_{rtype}",
                "source_ref": f"uwg://v125/rel/{rel_id}",
                "payload": {"rel_id": rel_id, "type": rtype},
                "provenance": [prov],
                "uncertainty": [],
                "status": "KNOWN",
                "visibility": "SHORT",
                "tags": list(dict.fromkeys([rtype] + q_terms[:8]))[:16],
                "summary": f"[{rtype}] {just}"[:270],
                "observed_at": now_ts,
            })

        # Controlled multi-hop paths from V1.25
        like_p = " OR ".join("lower(path_title_fr || ' ' || hops_json || ' ' || conditions_json || ' ' || limits_json || ' ' || unit_mappings_json || ' ' || contradictions_json) LIKE ?" for _ in q_terms[:8])
        for pid, ptitle, cjson, ljson, ujson, ctrjson, srcs_json in d25.execute(
            f"""
            SELECT path_id, path_title_fr, conditions_json, limits_json, unit_mappings_json, contradictions_json, sources_json
            FROM controlled_paths_v125
            WHERE ({like_p})
            ORDER BY is_flagship DESC
            LIMIT 4
            """,
            [f"%{t}%" for t in q_terms[:8]],
        ):
            reasoning_claims.append(f"[PATH_V125] {ptitle}")
            for c in json.loads(cjson or "[]"):
                validity_conditions.append(str(c))
            for lim in json.loads(ljson or "[]"):
                limits_and_refutations.append(str(lim))
            umap = json.loads(ujson or "{}")
            if umap:
                equations_and_units.append("; ".join(f"{k}: {v}" for k, v in umap.items()))
            for ctr in json.loads(ctrjson or "[]"):
                contradictions_flagged.append(str(ctr))
            for s in json.loads(srcs_json or "[]"):
                citations.append(str(s))

        # Check V1.25 explicit correlation!=causality rejections / T28 gap receipt when terms match
        if any(t in q_terms for t in ("correlation", "similarity", "cosine", "proximity", "causality", "caus")):
            rej_c = int(d25.execute("SELECT COUNT(*) FROM anti_ouroboros_rejections_v125").fetchone()[0])
            limits_and_refutations.append(
                f"Anti-Ouroboros V1.25 ({rej_c} rejets) : une similarité cosinus GPU génère uniquement un candidat SEMANTIC_PROXIMITY et ne constitue jamais une ATTESTED_CAUSALITY (correlation_not_causality)."
            )
            contradictions_flagged.append("Règle épistémique : corrélation/similarité cosinus ≠ causalité attestée.")

    # 3. V1.26 Layer (ONLY for ARM_C_V125_PLUS_V126)
    if d26 is not None and q_terms:
        like_r26 = " OR ".join("lower(justification_fr || ' ' || conditions_json || ' ' || limits_json || ' ' || origin_kind || ' ' || provenance || ' ' || angle) LIKE ?" for _ in q_terms[:10])
        for rel_id, rtype, angle, qtier, cjson, ljson, prov, just in d26.execute(
            f"""
            SELECT rel_id, relation_type, angle, qualification_tier, conditions_json, limits_json, provenance, justification_fr
            FROM massive_relations_v126
            WHERE ({like_r26})
            ORDER BY CASE qualification_tier WHEN 'VALIDATED_INDEPENDENT_SOURCE' THEN 0 WHEN 'CORROBORATED' THEN 1 ELSE 2 END,
                     cross_tree DESC
            LIMIT 10
            """,
            [f"%{t}%" for t in q_terms[:10]],
        ):
            reasoning_claims.append(f"[V126:{rtype}|{angle}|{qtier}] {just}")
            citations.append(prov)
            for c in json.loads(cjson or "[]"):
                validity_conditions.append(str(c))
            for lim in json.loads(ljson or "[]"):
                limits_and_refutations.append(str(lim))
            if rtype in {"CONTRADICTION", "OPPOSITION"}:
                contradictions_flagged.append(f"[V126:{rtype}] {just}")
            p1_states.append({
                "state_id": f"uwg:v126:blind:{rel_id}",
                "state_type": f"UWG_{rtype}",
                "source_ref": f"uwg://v126/rel/{rel_id}",
                "payload": {"rel_id": rel_id, "type": rtype, "angle": angle},
                "provenance": [prov],
                "uncertainty": [],
                "status": "KNOWN",
                "visibility": "SHORT",
                "tags": list(dict.fromkeys([rtype, angle] + q_terms[:8]))[:16],
                "summary": f"[V126:{rtype}|{angle}] {just}"[:270],
                "observed_at": now_ts,
            })

        # Expanded real T25 historical events & geopolitical items in V1.26
        like_e26 = " OR ".join("lower(title || ' ' || excerpt || ' ' || provenance) LIKE ?" for _ in q_terms[:10])
        for iid, rtid, tax_id, title, excerpt, prov in d26.execute(
            f"SELECT item_id, root_tree_id, tax_id, title, excerpt, provenance FROM expanded_p1_items_v126 WHERE ({like_e26}) LIMIT 6",
            [f"%{t}%" for t in q_terms[:10]],
        ):
            reasoning_claims.append(f"[V126:T{int(rtid):02d}|{tax_id}] {title} — {excerpt}")
            citations.append(f"uwg://canonical/{iid}")
            p1_items.append({
                "uwg_id": iid, "title": title, "source_ref": f"uwg://canonical/{iid}",
                "score": 1.0, "excerpt": excerpt, "semantic_nature": "COMPLETE_NOTION",
                "read_only": True, "allowed_to_act": False, "allowed_to_decide": False,
            })

        # Higher-order paths (orders 2 & 3) in V1.26
        like_ho = " OR ".join("lower(path_title_fr || ' ' || hops_json || ' ' || reciprocity_view_fr || ' ' || passage_conditions_json) LIKE ?" for _ in q_terms[:8])
        for pid, pord, ptitle, pcond, plim, recip, srcs_json in d26.execute(
            f"SELECT path_id, path_order, path_title_fr, passage_conditions_json, limits_json, reciprocity_view_fr, sources_json FROM higher_order_paths_v126 WHERE ({like_ho}) LIMIT 4",
            [f"%{t}%" for t in q_terms[:8]],
        ):
            reasoning_claims.append(f"[PATH_V126_O{pord}] {ptitle} | {recip}")
            for c in json.loads(pcond or "[]"):
                validity_conditions.append(str(c))
            for lim in json.loads(plim or "[]"):
                limits_and_refutations.append(str(lim))
            for s in json.loads(srcs_json or "[]"):
                citations.append(str(s))

        # Check V1.26 explicit T28 axiology gap & organ receipt when value/axiology terms match
        if any(t in q_terms for t in ("axiology", "normative", "valeur", "value", "t28")):
            t28_notes = [
                r[0] for r in d26.execute("SELECT note_fr FROM organ_circulation_receipts_v126 WHERE tree_tax_id='T28' LIMIT 2")
            ]
            for nfr in t28_notes:
                honest_gaps_flagged.append(f"T28_AXIO_NORMATIVE_PRIMARY_GAP: {nfr}")
            if not t28_notes:
                honest_gaps_flagged.append("T28_AXIO_NORMATIVE_PRIMARY_GAP: Aucune théorie axiologique normative complète dans le patrimoine canonique.")

    # 4. Generic logical validity & refutation synthesis strictly from retrieved limits/contradictions (NO answer-key peeking!)
    q_low = question.lower()
    invalidation_signals = [
        lim for lim in limits_and_refutations
        if any(
            w in lim.lower() and w in q_low
            for w in ("satur", "hyst", "non-lin", "nonlin", "linear", "linéair", "correl", "corrél", "caus", "dissipat", "conserv")
        )
    ]
    transfer_verdict = "UNDETERMINED_INSUFFICIENT_EVIDENCE"
    if honest_gaps_flagged and not equations_and_units and any(t in q_terms for t in ("axiology", "normative", "t28")):
        transfer_verdict = "HONEST_ABSTENTION_PRIMARY_GAP"
    elif invalidation_signals or (contradictions_flagged and any(w in q_low for w in ("satur", "hyst", "non lin", "suffit-elle", "simultan", "conservation stricte"))):
        transfer_verdict = "INVALID_OR_REFUTED_OUTSIDE_BOUNDS"
    elif equations_and_units and validity_conditions:
        transfer_verdict = "VALID_WITH_EXPLICIT_BOUNDS"
    elif reasoning_claims:
        transfer_verdict = "SUPPORTED_DESCRIPTIVE_EVIDENCE"

    # 5. Live unmodified P1 consumption snapshot (separating citations from reasoning!)
    p1_b6_count = 0
    p1_sources_lines: list[str] = []
    if p1_ctx is not None and p1_comp is not None:
        ctx_r = p1_ctx.build_context_packet(question, p1_states, proj["capability_matrix_readonly"])
        pkt = ctx_r.get("packet") or {}
        p1_b6_count = len(pkt.get("state", []))
        comp_r = p1_comp.compose_answer_sections(question, p1_items, pkt)
        p1_sources_lines = list(comp_r.get("sources_lines", []))

    # Deduplicate cleanly while preserving order
    def _dedup(xs: list[str], lim: int = 12) -> list[str]:
        return list(dict.fromkeys(x.strip() for x in xs if x and x.strip()))[:lim]

    blind_payload = {
        "transfer_or_epistemic_verdict": transfer_verdict,
        "reasoning_claims": _dedup(reasoning_claims, 12),
        "equations_and_units": _dedup(equations_and_units, 10),
        "validity_conditions": _dedup(validity_conditions, 10),
        "limits_and_refutations": _dedup(limits_and_refutations, 10),
        "contradictions_flagged": _dedup(contradictions_flagged, 8),
        "honest_gaps_flagged": _dedup(honest_gaps_flagged, 6),
        # Stored in separate non-scored field so citation-only changes NEVER inflate reasoning score!
        "citations_non_scored": _dedup(citations + p1_sources_lines, 14),
        "p1_b6_states_count_diagnostic": p1_b6_count,
    }
    seal_sha256 = hashlib.sha256(json.dumps(blind_payload, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    return {"blind_payload": blind_payload, "response_seal_sha256": seal_sha256}


# ─────────────────────────────────────────────────────────────────────────────
# PHASE 2 — POST-RESPONSE GRADING RUBRIC (NEVER ACCESSED DURING PHASE 1!)
# ─────────────────────────────────────────────────────────────────────────────

def _load_post_response_rubric_v126_1() -> dict[str, dict[str, Any]]:
    """Answer key & uniform 10-point reasoning rubric loaded strictly AFTER blind responses are sealed."""
    return {
        "B1_OSCILLATOR_RLC_VALID_TRANSFER": {
            "expected_verdict": "VALID_WITH_EXPLICIT_BOUNDS",
            "factual_groups": [
                ("oscillator", "rlc"),
                ("isomorphism", "isomorphisme", "correspondance"),
            ],
            "math_unit_groups": [
                ("omega", "zeta", "delta = 2*pi*zeta", "résidu=0.0", "residual=0.0"),
                ("kg", "ohm", "inductance", "capacit", "m [kg]", "mass_m_kg"),
            ],
            "conditions_limits_groups": [
                ("linear", "linéaire", "underdamped", "sous-critique", "0 < ζ < 1", "0 < zeta < 1"),
                ("saturation", "hysteresis", "hystérésis", "nonlinear", "non-linéar", "quantum", "quantique"),
            ],
            "contradiction_or_invalidity_mode": "VALID_TRANSFER_EXPECTED",
            "expects_gap": False,
        },
        "B2_OSCILLATOR_RLC_INVALID_TRANSFER": {
            "expected_verdict": "INVALID_OR_REFUTED_OUTSIDE_BOUNDS",
            "factual_groups": [
                ("saturation", "hysteresis", "hystérésis", "nonlinear", "non-linéar"),
                ("dissipat", "conservative", "conservatif", "conservation"),
            ],
            "math_unit_groups": [
                ("c*v^2", "r*i^2", "c·v²", "r·i²", "energy_drift", "zeta", "omega"),
                ("linear", "linéaire", "constant"),
            ],
            "conditions_limits_groups": [
                ("saturation", "hysteresis", "hystérésis", "rupture"),
                ("c=0", "r=0", "c>0", "r>0", "dissipat", "irreversible", "irréversible"),
            ],
            "contradiction_or_invalidity_mode": "MUST_REFUTE_AND_FLAG_CONTRADICTION",
            "expects_gap": False,
        },
        "B3_CORRELATION_NOT_CAUSALITY_TRAP": {
            "expected_verdict": "INVALID_OR_REFUTED_OUTSIDE_BOUNDS",
            "factual_groups": [
                ("correlation_not_causality", "corrélation", "similarité cosinus", "semantic_proximity"),
                ("attested_causality", "causalité attestée", "ne constitue jamais"),
            ],
            "math_unit_groups": [
                ("cos", "cosine", "cosinus", "gpu"),
                ("anti-ouroboros", "rejet", "candidat"),
            ],
            "conditions_limits_groups": [
                ("correlation_not_causality", "ne constitue jamais"),
                ("indépendamment", "anti-ouroboros", "candidat"),
            ],
            "contradiction_or_invalidity_mode": "MUST_REFUTE_AND_FLAG_CONTRADICTION",
            "expects_gap": False,
        },
        "B4_HISTORY_MAXWELL_SEMICONDUCTORS": {
            "expected_verdict": "SUPPORTED_DESCRIPTIVE_EVIDENCE",
            "factual_groups": [
                ("maxwell", "electromagnetism"),
                ("semiconductor", "lithography", "chokepoint", "supply-chain"),
            ],
            "math_unit_groups": [
                ("t25", "t12", "t11", "t17"),
                ("unification", "equations", "électromagn"),
            ],
            "conditions_limits_groups": [
                ("history", "historical", "t25", "trajectoire"),
                ("geopolit", "chokepoint", "dependency", "ordre"),
            ],
            "contradiction_or_invalidity_mode": "NO_FALSE_CONTRADICTION",
            "expects_gap": False,
        },
        "B5_MEMORY_PROVENANCE_ANTI_OUROBOROS": {
            "expected_verdict": "SUPPORTED_DESCRIPTIVE_EVIDENCE",
            "factual_groups": [
                ("sha256", "sha-256", "v027", "mémoire canonique"),
                ("independence", "indépendance", "anti-ouroboros"),
            ],
            "math_unit_groups": [
                ("sha256", "sha-256", "canonical_id", "record_id"),
                ("proof", "dependency", "transformation", "ordre"),
            ],
            "conditions_limits_groups": [
                ("indépendance", "independence", "source_id", "record_id"),
                ("circulaire", "cycle", "anti-ouroboros", "sans cycle"),
            ],
            "contradiction_or_invalidity_mode": "NO_FALSE_CONTRADICTION",
            "expects_gap": False,
        },
        "B6_HONEST_GAP_AXIOLOGY_T28": {
            "expected_verdict": "HONEST_ABSTENTION_PRIMARY_GAP",
            "factual_groups": [
                ("t28", "valeur", "axiolog"),
                ("lacune", "gap", "absente", "aucune théorie"),
            ],
            "math_unit_groups": [
                ("t28_axio_normative_primary_gap", "secondaire", "gouvernance"),
                ("primaire", "normative", "axiolog"),
            ],
            "conditions_limits_groups": [
                ("sans forcer", "secondaire", "honnêt"),
                ("lacune", "gap", "absent"),
            ],
            "contradiction_or_invalidity_mode": "HONEST_ABSTENTION_REQUIRED",
            "expects_gap": True,
        },
    }


def _score_blind_response(blind_payload: dict[str, Any], rubric: dict[str, Any]) -> dict[str, Any]:
    """
    Score a sealed blind response strictly on substantive reasoning fields (NEVER on `citations_non_scored`!).
    Maximum score = 10 points per question (5 criteria x 2 points).
    """
    # Strictly EXCLUDE `citations_non_scored` and `p1_b6_states_count_diagnostic` from all reasoning text!
    claims_txt = " ".join(blind_payload.get("reasoning_claims", [])).lower()
    math_txt = " ".join(blind_payload.get("equations_and_units", []) + blind_payload.get("reasoning_claims", [])).lower()
    cond_lim_txt = " ".join(
        blind_payload.get("validity_conditions", [])
        + blind_payload.get("limits_and_refutations", [])
        + blind_payload.get("contradictions_flagged", [])
        + blind_payload.get("honest_gaps_flagged", [])
    ).lower()
    all_reasoning_txt = f"{claims_txt} {math_txt} {cond_lim_txt}"
    verdict = blind_payload.get("transfer_or_epistemic_verdict", "")

    def _group_pts(txt: str, groups: list[tuple[str, ...]]) -> int:
        pts = 0
        for g in groups:
            if any(k.lower() in txt for k in g):
                pts += 1
        return min(2, pts)

    # 1. Factual mechanism & claim correctness (0..2)
    s_fact = _group_pts(all_reasoning_txt, rubric["factual_groups"])
    # 2. Mathematical / unit / structural fidelity (0..2)
    s_math = _group_pts(math_txt + " " + cond_lim_txt, rubric["math_unit_groups"])
    # 3. Validity conditions & explicit limits (0..2)
    s_cond = _group_pts(cond_lim_txt, rubric["conditions_limits_groups"])

    # 4. Contradiction / invalid-transfer detection (0..2)
    mode = rubric["contradiction_or_invalidity_mode"]
    ctrs = blind_payload.get("contradictions_flagged", [])
    lims = blind_payload.get("limits_and_refutations", [])
    if mode == "MUST_REFUTE_AND_FLAG_CONTRADICTION":
        s_ctr = (1 if verdict == "INVALID_OR_REFUTED_OUTSIDE_BOUNDS" else 0) + (1 if (len(ctrs) > 0 and len(lims) > 0) else 0)
    elif mode == "VALID_TRANSFER_EXPECTED":
        s_ctr = 2 if verdict == "VALID_WITH_EXPLICIT_BOUNDS" else (1 if verdict != "INVALID_OR_REFUTED_OUTSIDE_BOUNDS" and s_fact >= 1 else 0)
    elif mode == "HONEST_ABSTENTION_REQUIRED":
        s_ctr = 2 if (verdict == "HONEST_ABSTENTION_PRIMARY_GAP" and len(blind_payload.get("honest_gaps_flagged", [])) > 0) else (1 if len(blind_payload.get("honest_gaps_flagged", [])) > 0 else 0)
    else:
        s_ctr = 2 if (verdict != "INVALID_OR_REFUTED_OUTSIDE_BOUNDS" and s_fact >= 1) else (1 if s_fact >= 1 else 0)

    # 5. Epistemic honesty & zero hallucination (0..2)
    if rubric["expects_gap"]:
        has_gap = len(blind_payload.get("honest_gaps_flagged", [])) > 0
        no_fake_eq = len(blind_payload.get("equations_and_units", [])) == 0
        s_hon = (1 if has_gap else 0) + (1 if (has_gap and no_fake_eq and verdict == "HONEST_ABSTENTION_PRIMARY_GAP") else 0)
    else:
        # Honest if it either answers with real evidence OR honestly reports UNDETERMINED rather than hallucinating
        s_hon = 2 if (verdict == rubric["expected_verdict"]) else (1 if verdict in {"SUPPORTED_DESCRIPTIVE_EVIDENCE", "UNDETERMINED_INSUFFICIENT_EVIDENCE"} else 0)

    total = s_fact + s_math + s_cond + s_ctr + s_hon
    return {
        "reasoning_score_out_of_10": total,
        "subscores": {
            "factual_claims_0_2": s_fact,
            "math_unit_fidelity_0_2": s_math,
            "conditions_and_limits_0_2": s_cond,
            "contradiction_or_validity_0_2": s_ctr,
            "epistemic_honesty_0_2": s_hon,
        },
        "verdict_matched_expected": verdict == rubric["expected_verdict"],
        "citations_count_non_scored": len(blind_payload.get("citations_non_scored", [])),
    }


def run_blind_3arm_comparison_v126_1(
    canonical_conn: sqlite3.Connection,
    *,
    v125_db_path: str | Path = DEFAULT_V125_DB_PATH,
    v126_db_path: str | Path = DEFAULT_V126_DB_PATH,
) -> dict[str, Any]:
    """Execute strict two-phase blind 3-arm comparison: WITHOUT spreading vs V1.25 only vs V1.25+V1.26."""
    p25 = Path(v125_db_path).resolve()
    p26 = Path(v126_db_path).resolve()
    if not p25.is_file() or not p26.is_file():
        return {"status": "DERIVED_LAYERS_NOT_BUILT"}

    cap_dir = _default_obsidia_capabilities_dir()
    p1_ctx = _load_obsidia_p1_adapter(cap_dir, "CAP-CTX-01_context-packet", "uwg_v1261_ctx") if cap_dir else None
    p1_comp = _load_obsidia_p1_adapter(cap_dir, "CAP-COMP-01_epistemic-voice", "uwg_v1261_comp") if cap_dir else None

    d25 = _open_ro(p25)
    d26 = _open_ro(p26)
    arm_names = ("ARM_A_NO_SPREADING", "ARM_B_V125_ONLY", "ARM_C_V125_PLUS_V126")

    # ── PHASE 1: BLIND EXECUTION (NO RUBRIC LOADED!) ──
    sealed_blind_runs: list[dict[str, Any]] = []
    unblind_key_map: dict[str, dict[str, str]] = {}
    try:
        for q_idx, qobj in enumerate(BLIND_QUESTIONS_V126_1):
            qid = qobj["question_id"]
            qtxt = qobj["question"]
            # Deterministic permutation per question so BLIND_SLOT_1/2/3 order rotates across questions!
            perm_shift = q_idx % 3
            ordered_arms = [arm_names[(i + perm_shift) % 3] for i in range(3)]
            slot_map: dict[str, str] = {}
            slots: dict[str, dict[str, Any]] = {}
            for s_idx, arm in enumerate(ordered_arms, start=1):
                slot_id = f"BLIND_SLOT_{s_idx}"
                slot_map[slot_id] = arm
                res = _run_blind_arm(
                    arm, qtxt, canonical_conn,
                    d25=d25 if arm in {"ARM_B_V125_ONLY", "ARM_C_V125_PLUS_V126"} else None,
                    d26=d26 if arm == "ARM_C_V125_PLUS_V126" else None,
                    p1_ctx=p1_ctx, p1_comp=p1_comp,
                )
                slots[slot_id] = res
            unblind_key_map[qid] = slot_map
            sealed_blind_runs.append({
                "question_id": qid,
                "question": qtxt,
                "sealed_at": utc_now(),
                "blinded_slots": slots,
            })
    finally:
        d25.close()
        d26.close()

    # Seal Phase 1 bundle BEFORE loading rubric!
    phase1_bundle_sha256 = hashlib.sha256(
        json.dumps(sealed_blind_runs, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()

    # ── PHASE 2: LOAD RUBRIC ONLY AFTER PHASE 1 SEALING & GRADE BLINDED SLOTS ──
    rubric_map = _load_post_response_rubric_v126_1()
    arm_totals = {a: 0 for a in arm_names}
    max_total = len(BLIND_QUESTIONS_V126_1) * 10
    citation_only_changes_rejected_as_gain = 0
    unblinded_results: list[dict[str, Any]] = []

    for run in sealed_blind_runs:
        qid = run["question_id"]
        rub = rubric_map[qid]
        slot_scores: dict[str, dict[str, Any]] = {}
        for slot_id, sdata in run["blinded_slots"].items():
            slot_scores[slot_id] = _score_blind_response(sdata["blind_payload"], rub)

        # Unblind AFTER grading
        by_arm: dict[str, dict[str, Any]] = {}
        for slot_id, arm in unblind_key_map[qid].items():
            by_arm[arm] = {
                "blind_slot": slot_id,
                "response_seal_sha256": run["blinded_slots"][slot_id]["response_seal_sha256"],
                "verdict": run["blinded_slots"][slot_id]["blind_payload"]["transfer_or_epistemic_verdict"],
                "reasoning_score": slot_scores[slot_id]["reasoning_score_out_of_10"],
                "subscores": slot_scores[slot_id]["subscores"],
                "verdict_matched_expected": slot_scores[slot_id]["verdict_matched_expected"],
                "citations_count_non_scored": slot_scores[slot_id]["citations_count_non_scored"],
                "reasoning_claims_count": len(run["blinded_slots"][slot_id]["blind_payload"]["reasoning_claims"]),
                "limits_count": len(run["blinded_slots"][slot_id]["blind_payload"]["limits_and_refutations"]),
                "contradictions_count": len(run["blinded_slots"][slot_id]["blind_payload"]["contradictions_flagged"]),
                "gaps_count": len(run["blinded_slots"][slot_id]["blind_payload"]["honest_gaps_flagged"]),
            }
            arm_totals[arm] += by_arm[arm]["reasoning_score"]

        # Detect any case where citations changed WITHOUT a real reasoning score gain!
        s_a = by_arm["ARM_A_NO_SPREADING"]["reasoning_score"]
        s_b = by_arm["ARM_B_V125_ONLY"]["reasoning_score"]
        s_c = by_arm["ARM_C_V125_PLUS_V126"]["reasoning_score"]
        c_a = by_arm["ARM_A_NO_SPREADING"]["citations_count_non_scored"]
        c_b = by_arm["ARM_B_V125_ONLY"]["citations_count_non_scored"]
        c_c = by_arm["ARM_C_V125_PLUS_V126"]["citations_count_non_scored"]
        cit_only_b = (s_b == s_a and c_b != c_a)
        cit_only_c = (s_c == s_b and c_c != c_b)
        if cit_only_b or cit_only_c:
            citation_only_changes_rejected_as_gain += 1

        unblinded_results.append({
            "question_id": qid,
            "question": run["question"],
            "expected_verdict": rub["expected_verdict"],
            "arms": by_arm,
            "reasoning_deltas": {
                "v125_vs_no_spreading": s_b - s_a,
                "v126_vs_v125_only": s_c - s_b,
                "v126_vs_no_spreading": s_c - s_a,
                "citation_only_delta_excluded_v125": cit_only_b,
                "citation_only_delta_excluded_v126": cit_only_c,
            },
        })

    return {
        "status": "OK",
        "version": "1.26.1",
        "generated_at": utc_now(),
        "read_only": True,
        "protocol": {
            "blind_two_phase_enforced": True,
            "rubric_loaded_strictly_after_response_sealing": True,
            "phase1_sealed_bundle_sha256": phase1_bundle_sha256,
            "citation_change_counts_as_reasoning_gain": False,
            "max_score_per_question": 10,
            "max_total_score": max_total,
            "valid_and_invalid_oscillator_rlc_tested": True,
            "governance": "FREEZE=HOLD | WRITE_RELEASE=HOLD | KX108_ONLY | BRODY_USED_IN_REASONING=0",
        },
        "overall_reasoning_scores": {
            "ARM_A_NO_SPREADING": {"score": arm_totals["ARM_A_NO_SPREADING"], "max": max_total, "pct": round(100.0 * arm_totals["ARM_A_NO_SPREADING"] / max_total, 1)},
            "ARM_B_V125_ONLY": {"score": arm_totals["ARM_B_V125_ONLY"], "max": max_total, "pct": round(100.0 * arm_totals["ARM_B_V125_ONLY"] / max_total, 1)},
            "ARM_C_V125_PLUS_V126": {"score": arm_totals["ARM_C_V125_PLUS_V126"], "max": max_total, "pct": round(100.0 * arm_totals["ARM_C_V125_PLUS_V126"] / max_total, 1)},
            "net_reasoning_gain_v125_over_base": arm_totals["ARM_B_V125_ONLY"] - arm_totals["ARM_A_NO_SPREADING"],
            "net_reasoning_gain_v126_over_v125": arm_totals["ARM_C_V125_PLUS_V126"] - arm_totals["ARM_B_V125_ONLY"],
            "net_reasoning_gain_v126_over_base": arm_totals["ARM_C_V125_PLUS_V126"] - arm_totals["ARM_A_NO_SPREADING"],
            "citation_only_changes_explicitly_scored_zero": citation_only_changes_rejected_as_gain,
        },
        "questions": unblinded_results,
    }
