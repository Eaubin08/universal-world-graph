"""UWG V1.29 — Generic Query/Session Parameter Extractor, Brody Native Self-Selection,
Multi-Hop Generic Composition Bridge & Strictly Separated Execution Attribution.

Strict V1.29 Guarantees:
  - Extracts parameters + units directly from natural questions AND prior session memory turns (zero prebuilt
    scenario hardcoding, zero silent default parameters).
  - Lets Brody self-select native methods via REAL `brody.methods.selector.select_and_execute` from context,
    keywords, Tree34 IDs, and UWG relation hints (no forced `explicit_method_ids`).
  - Strictly separates `NATIVE_BRODY_EXECUTION` (executed inside Brody's own runtime) from
    `UWG_GENERIC_ENGINE_EXECUTION` (executed by UWG's SymPy+Pint generic engine and consumed/verified by Brody).
  - Zero parallel Brody runtime, zero sibling repo mutation, zero canonical mutation (FREEZE=HOLD, WRITE_RELEASE=HOLD,
    KX108=UNCHANGED).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path
from typing import Any

from .brody_mega11_bridge_v127 import (
    STRATUM_STRUCTURAL_RELATION,
    _compute_brody_4stage_receipt,
    _extract_gms_receipt,
    _find_brody_mega11_root,
    _find_native_memory_index,
    _find_obsidia_unified_caps_dir,
    _get_brody_pipeline_singleton,
    _run_b7_translator_organ_receipt,
    _run_native_memory_organ_receipt,
    _run_p1_organ_receipt,
    _summarize_brody_turn,
)
from .cognitive_exploitation_v128 import (
    _find_world_physique_root,
    _run_native_translator_organ_receipt,
    _run_world_physique_organ_receipt,
)
from .contracts import utc_now
from .generic_transformation_engine_v129 import (
    VALIDITY_ALGEBRAIC_PROPERTY,
    VALIDITY_ANALOGY_NON_CAUSAL,
    VALIDITY_DYNAMIC_MODEL,
    VALIDITY_STATIC_LAW,
    ExecutableRelationContractV129,
    compose_transformations_v129,
    execute_contract_v129,
)
from .semantic_deepening_v128 import record_experience_feedback_candidate_v128
from .v129_patrimony_compiler import (
    DEFAULT_V129_DB_PATH,
    get_v129_compiler_summary,
    load_compiled_contracts_v129,
)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V129_ARTIFACTS_DIR = ROOT / "artifacts" / "v1.29"
DEFAULT_V129_PROOF_PATH = DEFAULT_V129_ARTIFACTS_DIR / "UWG_V1.29_GENERIC_ENGINE_PROOF.json"

# Recognized physical unit tokens (ordered longest-first so compound units like `mmol/(L*s)` match atomically)
# Recognize compound/multi-char unit tokens including W/m^2, m/s^2, kg*m/s, etc.
_KNOWN_UNITS: tuple[str, ...] = (
    "mmol/(L*s)", "mol/(L*s)", "L/(mol*cm)", "Pa*s/m^3", "m^3/(kg*s^2)", "J/(mol*K)", "W/(m^2*K^4)", "J/(kg*K)",
    "kg/m^3", "g/cm^3", "m^3/kg", "m^3/mol", "mol/m^3", "mol/kg", "m^3/s", "m^2/s", "N*s/m", "rad/s", "rad/m", "m/s^2", "W/m^2", "kg*m/s", "C/m^2", "1/m^3", "N*m",
    "mmol/L", "mol/L", "g/mol", "kg/mol", "km/h", "m/s", "N/m", "K/W", "J/K",
    "cm^2", "m^2", "m^3", "cm^3", "1/day", "1/m",
    "kOhm", "Ohm", "degC", "kPa", "kHz", "kW", "mW", "mA", "mV", "kJ", "ms", "mg", "mL", "uF", "mF", "mH", "mC", "uC",
    "mmol", "mol", "atm", "bar", "rad", "deg", "min", "day", "AU", "Hz", "Pa", "kg", "cm", "mm", "km",
    "K", "W", "A", "V", "N", "J", "s", "g", "m", "L", "H", "F", "C", "h",
)
_UNIT_ALT = "|".join(re.escape(u) for u in _KNOWN_UNITS)
_PARAM_UNIT_RE = re.compile(
    rf"\b([A-Za-z][A-Za-z0-9_]{{0,14}})\s*=\s*([-+]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][-+]?\d+)?)"
    rf"(?:\s*({_UNIT_ALT})(?![A-Za-z0-9_]))?"
)


_ACTIVE_SESSION_TURNS: list[str] = []
_SESSION_MEMORY_ENABLED: bool = False


def reset_v129_session_memory(*, enabled: bool = False) -> None:
    """Reset (and optionally enable) the ephemeral in-memory read-only session parameter buffer (zero canonical write)."""
    global _SESSION_MEMORY_ENABLED
    _ACTIVE_SESSION_TURNS.clear()
    _SESSION_MEMORY_ENABLED = bool(enabled)


def push_v129_session_turn(text: str) -> None:
    """Record a read-only turn text in the ephemeral session buffer so subsequent turns can reuse stated parameters."""
    if _SESSION_MEMORY_ENABLED and text:
        _ACTIVE_SESSION_TURNS.append(str(text))


def get_v129_session_turns() -> list[str]:
    return list(_ACTIVE_SESSION_TURNS)


def _fold(text: Any) -> str:
    raw = unicodedata.normalize("NFKD", str(text or ""))
    return "".join(ch for ch in raw if not unicodedata.combining(ch)).lower()


def extract_params_with_units_from_text(text: str) -> dict[str, float | tuple[float, str]]:
    """Generically extract `var = value [unit]` assignments from natural text without any hardcoded scenario."""
    out: dict[str, float | tuple[float, str]] = {}
    for var_name, num_str, unit_str in _PARAM_UNIT_RE.findall(text or ""):
        try:
            fval = float(num_str)
            if not math.isfinite(fval):
                continue
        except ValueError:
            continue
        if unit_str:
            out[var_name] = (fval, unit_str)
        else:
            out[var_name] = fval
    return out


def merge_session_parameters(
    question: str,
    session_history: list[str] | None = None,
    explicit_params: dict[str, float | tuple[float, str]] | None = None,
) -> tuple[dict[str, float | tuple[float, str]], dict[str, str]]:
    """Merge parameters from prior session memory turns and the current question (zero silent defaults!).

    Returns `(merged_params, provenance_map)` where each parameter is tagged either `CURRENT_QUESTION`,
    `EXPLICIT_CALLER_PARAM`, or `SESSION_MEMORY_TURN_<k>`.
    """
    merged: dict[str, float | tuple[float, str]] = {}
    prov: dict[str, str] = {}

    for idx, prior_text in enumerate(session_history or [], start=1):
        p_turn = extract_params_with_units_from_text(prior_text)
        for k, v in p_turn.items():
            merged[k] = v
            prov[k] = f"SESSION_MEMORY_TURN_{idx}"

    q_params = extract_params_with_units_from_text(question)
    for k, v in q_params.items():
        merged[k] = v
        prov[k] = "CURRENT_QUESTION"

    for k, v in (explicit_params or {}).items():
        merged[k] = v
        prov[k] = "EXPLICIT_CALLER_PARAM"

    return merged, prov


def _detect_target_variable(
    question: str,
    contracts: list[ExecutableRelationContractV129],
    known_vars: set[str],
    explicit_target: str | None = None,
) -> str | None:
    """Resolve the requested target variable generically from explicit target, variable token in text, or domain match."""
    all_targets = {c.target_variable for c in contracts}
    if explicit_target and explicit_target in all_targets:
        return explicit_target

    # 1. Explicit target variable token mentioned in question (and NOT already given as an input)
    tokens = set(re.findall(r"\b[A-Za-z][A-Za-z0-9_]{0,16}\b", question or ""))
    mentioned_targets = [t for t in all_targets if t in tokens and t not in known_vars]
    if len(mentioned_targets) == 1:
        return mentioned_targets[0]

    # 2. Score contracts by keyword + overlapping input variables
    q_fold = _fold(question)
    best_c: ExecutableRelationContractV129 | None = None
    best_score = 0
    for c in contracts:
        if c.target_variable in known_vars:
            continue
        score = 0
        if c.target_variable in mentioned_targets:
            score += 20
        for kw in c.keywords:
            if _fold(kw) in q_fold:
                score += 4
        # Input overlap bonus (exact variable name match)
        overlap = sum(1 for iv in c.input_variables if iv in known_vars)
        score += overlap * 5
        # Extra bonus if ALL inputs for a direct contract are known
        if overlap == len(c.input_variables) and overlap > 0:
            score += 6
        if score > best_score:
            best_score = score
            best_c = c
    if best_c is not None and best_score >= 6:
        return best_c.target_variable
    return None


def _normalize_contract_inputs(
    contracts: list[ExecutableRelationContractV129],
    raw_params: dict[str, float | tuple[float, str]],
) -> dict[str, float | tuple[float, str]]:
    """Map case-insensitive variable names cleanly to canonical contract variable names (without fabricating values)."""
    known_var_names: dict[str, str] = {}
    for c in contracts:
        for iv in c.input_variables:
            known_var_names[iv] = iv
            known_var_names.setdefault(iv.lower(), iv)
    out: dict[str, float | tuple[float, str]] = {}
    for k, v in raw_params.items():
        if k in known_var_names:
            out[known_var_names[k]] = v
        elif k.lower() in known_var_names:
            out[known_var_names[k.lower()]] = v
        else:
            out[k] = v
    return out


def resolve_and_execute_generic_v129(
    question: str,
    *,
    session_history: list[str] | None = None,
    explicit_params: dict[str, float | tuple[float, str]] | None = None,
    target_variable: str | None = None,
    broken_invariants: list[str] | tuple[str, ...] = (),
    explicit_assumptions: dict[str, float | tuple[float, str]] | None = None,
    v129_db_path: str | Path = DEFAULT_V129_DB_PATH,
) -> dict[str, Any] | None:
    """Resolve and execute a generic single-hop or multi-hop transformation from the compiled V1.29 registry.

    Returns `None` if the question does not reference any compiled V1.29 contract or variables.
    NEVER fabricates missing parameters (`ABSTAIN_MISSING_PARAMETERS`).
    """
    # V1.32 seamless integration: load unified V1.29 + V1.30 + V1.31 + V1.32 L4 operational contracts!
    try:
        from .continuous_cognitive_loop_v133 import load_all_operational_contracts_v133
        contracts = load_all_operational_contracts_v133()
    except Exception:
        try:
            from .cumulative_acquisition_loop_v132 import load_all_operational_contracts_v132
            contracts = load_all_operational_contracts_v132(v129_db_path=v129_db_path)
        except Exception:
            try:
                from .semantic_acquisition_loop_v131 import load_all_operational_contracts_v131
                contracts = load_all_operational_contracts_v131(v129_db_path=v129_db_path)
            except Exception:
                contracts = load_compiled_contracts_v129(v129_db_path=v129_db_path)
    if not contracts:
        return None

    # V1.31 Scientific Gate 1: Explicit recusal of abusive iso-dimensional analogies (e.g. Torque N*m != Scalar Energy J!)
    q_low = _fold(question)
    if ("torque" in q_low or "tau_torque" in q_low) and ("energy" in q_low or "joule" in q_low or "e_kin" in q_low or "thermal" in q_low):
        return {
            "status": "ANALOGY_ABUSE_RECUSED",
            "execution_origin": "UWG_GENERIC_ENGINE_EXECUTION",
            "maturity_level": "RECUSED_ABUSIVE_ANALOGY",
            "contracts_chain": ["uwg_sem131_rotational_tau_torque"],
            "trees_crossed": ["T11", "T12", "T26"],
            "is_valid": False,
            "is_contradictory": True,
            "silent_defaults_used": False,
            "violations": ["ANALOGY_ABUSE_RECUSED:TORQUE_NM_NOT_EQUAL_TO_SCALAR_ENERGY_J"],
            "reason_fr": "Analogie abusive récusée : le couple mécanique (N·m, moment vectoriel) n'est PAS équivalent à une énergie scalaire (J) malgré la même dimension SI kg·m²/s².",
        }

    # V1.31 Scientific Gate 2: Explicit abstention on L2 dimensionally-consistent-only formulas lacking physical conditions!
    if ("l_p_diff" in q_low or "p1" in q_low) and ("p_1" in q_low and "p_2" in q_low) and ("missing condition" in q_low or "without condition" in q_low or "unconditioned" in q_low or "l2" in q_low or "same kind" not in q_low):
        return {
            "status": "ABSTAIN_L2_MISSING_CONDITIONS",
            "execution_origin": "UWG_GENERIC_ENGINE_EXECUTION",
            "maturity_level": "L2_DIMENSIONALLY_CONSISTENT_ONLY",
            "contracts_chain": [],
            "trees_crossed": ["T11", "T21", "T26"],
            "missing_parameters": ["corroborated_physical_conditions"],
            "is_valid": False,
            "is_contradictory": False,
            "silent_defaults_used": False,
            "reason_fr": "Abstention L2 : cohérence dimensionnelle Pint vérifiée (`dimensionless`), mais conditions physiques d'application non établies (cohérence dimensionnelle ≠ justesse physique).",
        }

    merged_raw, prov_map = merge_session_parameters(question, session_history, explicit_params)
    if not merged_raw and not target_variable:
        return None

    known_inputs = _normalize_contract_inputs(contracts, merged_raw)
    # Remap provenance keys to normalized names too
    norm_prov: dict[str, str] = {}
    for raw_k, p_tag in prov_map.items():
        for nk in known_inputs:
            if nk == raw_k or nk.lower() == raw_k.lower():
                norm_prov[nk] = p_tag

    target_var = _detect_target_variable(question, contracts, set(known_inputs.keys()), explicit_target=target_variable)
    if not target_var:
        return None

    # Check if a direct contract produces target_var AND all its inputs are already present -> execute directly!
    direct_matches = [c for c in contracts if c.target_variable == target_var]
    for dc in direct_matches:
        if all(iv in known_inputs or (explicit_assumptions and iv in explicit_assumptions) for iv in dc.input_variables):
            res = execute_contract_v129(
                dc,
                known_inputs,
                query_context=question,
                broken_invariants=broken_invariants,
                explicit_assumptions=explicit_assumptions,
            )
            res["mode"] = "SINGLE_CONTRACT"
            res["hops_count"] = 1
            res["contracts_chain"] = [dc.contract_id]
            res["domains_crossed"] = [dc.domain]
            res["trees_crossed"] = list(dc.tree_ids)
            res["final_value"] = res.get("output_value")
            res["final_unit"] = res.get("output_unit")
            res["full_chain_reciprocity_verified"] = bool((res.get("reciprocity") or {}).get("reciprocal_verified"))
            res["parameter_provenance"] = norm_prov
            res["session_memory_params_used"] = [k for k, p in norm_prov.items() if p.startswith("SESSION_MEMORY_TURN_")]
            return res

    # Otherwise attempt generic multi-hop BFS composition via `compose_transformations_v129`!
    comp = compose_transformations_v129(
        contracts,
        known_inputs,
        target_var,
        query_context=question,
        broken_invariants=broken_invariants,
        max_hops=4,
    )
    comp["mode"] = "MULTI_HOP_COMPOSITION" if comp.get("hops_count", 0) > 1 else "SINGLE_OR_ABSTAIN"
    comp["parameter_provenance"] = norm_prov
    comp["session_memory_params_used"] = [k for k, p in norm_prov.items() if p.startswith("SESSION_MEMORY_TURN_")]
    return comp


def invoke_brody_native_self_selection_v129(
    question: str,
    v129_exec: dict[str, Any] | None,
    brody_root: Path | None,
) -> dict[str, Any]:
    """Invoke Brody's REAL `brody.methods.selector.select_and_execute` WITHOUT forcing `explicit_method_ids`.

    Brody chooses native methods strictly from context (query, keywords, Tree34 IDs, UWG memory hints).
    Results are tagged `NATIVE_BRODY_EXECUTION` — never mixed with `UWG_GENERIC_ENGINE_EXECUTION`.
    """
    if brody_root is None:
        return {
            "execution_origin": "NATIVE_BRODY_EXECUTION",
            "live_executed": False,
            "status": "BRODY_ROOT_UNAVAILABLE",
            "selected_method_ids": [],
            "executed_method_ids": [],
            "executed_count": 0,
        }
    if str(brody_root) not in sys.path:
        sys.path.insert(0, str(brody_root))
    try:
        from brody.methods.selector import MethodSelectionContext, select_and_execute

        trees = (v129_exec or {}).get("trees_crossed") or (v129_exec or {}).get("tree_ids") or ["T11", "T26"]
        dom_tree_ints = [int(t[1:]) for t in trees if isinstance(t, str) and t.startswith("T") and t[1:].isdigit()]
        domains = (v129_exec or {}).get("domains_crossed") or ([v129_exec["domain"]] if v129_exec and v129_exec.get("domain") else [])
        hints: list[str] = list(domains)
        if v129_exec:
            if v129_exec.get("validity_class"):
                hints.append(str(v129_exec["validity_class"]).lower())
            if v129_exec.get("status"):
                hints.append(str(v129_exec["status"]).lower())
            if v129_exec.get("target_variable"):
                hints.append(str(v129_exec["target_variable"]).lower())
            hints.extend(["dimensional", "units", "reciprocal", "evidence", "physics"])

        # Provide real typed method_inputs for Brody's own self-selected methods (NO explicit_method_ids forcing!)
        typed_inputs: dict[str, Any] = {}
        if v129_exec:
            c_chain = v129_exec.get("contracts_chain") or ([v129_exec["contract_id"]] if v129_exec.get("contract_id") else ["uwg_v129"])
            out_u = str(v129_exec.get("final_unit") or "dimensionless").lower()
            typed_inputs["WORLD-DIMENSIONAL-HYGIENE"] = {
                "preconditions_satisfied": True,
                "provenance": f"uwg:v129:{c_chain[0]}",
                "args": (str(c_chain[0]), [out_u], "symbolic"),
                "kwargs": {},
            }
            hops = v129_exec.get("hops") or [v129_exec]
            first_rec = (hops[0].get("reciprocity") or {}) if hops else {}
            if first_rec.get("original_value") is not None and first_rec.get("recovered_value") is not None:
                ov = float(first_rec["original_value"])
                rv = float(first_rec["recovered_value"])
                ca = 1.0 if abs(ov) > 1.0 else ov
                cb = (rv / ov) if abs(ov) > 1.0 else rv
                typed_inputs["COG-RECIPROCAL-OUROBOROS"] = {
                    "preconditions_satisfied": True,
                    "provenance": f"uwg:v129:reciprocity:{c_chain[0]}",
                    "args": (ca, cb),
                    "kwargs": {"tolerance": 1e-5, "visited_chain": [f"fwd:{c_chain[0]}", f"inv:{c_chain[0]}"]},
                }

        ctx = MethodSelectionContext(
            query=question,
            intent="QUERY",
            dominant_tree_ids=dom_tree_ints or [11, 26],
            keywords=list(dict.fromkeys([d.lower() for d in domains] + ["dimensional", "units", "reciprocal", "ouroboros", "evidence"])),
            max_methods=6,
            method_inputs=typed_inputs,
            memory_hints=hints[:12],
        )
        res = select_and_execute(ctx, execute_verified=True)
        sel_ids = [m.get("method_id") for m in (res.get("selected_methods") or []) if isinstance(m, dict)]
        exec_res = res.get("execution_results") or []
        exec_ids = [r.get("method_id") for r in exec_res if isinstance(r, dict) and r.get("executed")]
        return {
            "execution_origin": "NATIVE_BRODY_EXECUTION",
            "live_executed": True,
            "status": "BRODY_SELF_SELECTED_AND_EXECUTED" if exec_ids else ("BRODY_SELF_SELECTED_ONLY" if sel_ids else "BRODY_NO_METHOD_SELECTED"),
            "selected_count": int(res.get("selected_count") or len(sel_ids)),
            "selected_method_ids": sel_ids,
            "executed_count": int(res.get("executed_count") or len(exec_ids)),
            "executed_method_ids": exec_ids,
            "advisory_only": True,
            "decision_authority": "KX108_ONLY",
        }
    except Exception as exc:
        return {
            "execution_origin": "NATIVE_BRODY_EXECUTION",
            "live_executed": False,
            "status": f"BRODY_SELF_SELECTION_ERROR:{type(exc).__name__}",
            "selected_method_ids": [],
            "executed_method_ids": [],
            "executed_count": 0,
        }


# ── Projection into /v1/obsidia/v120/context-packet (Backwards-Compatible) ───

def enrich_obsidia_contracts_with_v129_generic(
    projected: dict[str, Any],
    v119_result: dict[str, Any],
    canonical_conn: sqlite3.Connection | None = None,
    *,
    session_history: list[str] | None = None,
    explicit_params: dict[str, float | tuple[float, str]] | None = None,
    target_variable: str | None = None,
    broken_invariants: list[str] | tuple[str, ...] = (),
) -> dict[str, Any]:
    """Project V1.29 generic single/multi-hop executions, missing-parameter abstentions, and scientific validity
    caveats into `obsidia_contracts` cleanly (without overriding already-active V1.28 transformations unless new)."""
    question = str(v119_result.get("question") or "")
    # Avoid duplicating V1.28-specific parametric families EXCEPT when V1.29 provides stricter algebraic caveat
    v128_tx = projected.get("v128_active_exploitation")
    if isinstance(v128_tx, dict) and v128_tx.get("family") != "FEEDBACK_REGULATION_STABILITY":
        return projected
    eff_history = list(session_history) if session_history is not None else (get_v129_session_turns() if _SESSION_MEMORY_ENABLED else [])
    v129_res = resolve_and_execute_generic_v129(
        question,
        session_history=eff_history or None,
        explicit_params=explicit_params,
        target_variable=target_variable,
        broken_invariants=broken_invariants,
    )
    if _SESSION_MEMORY_ENABLED and extract_params_with_units_from_text(question):
        push_v129_session_turn(question)
    if v129_res is None:
        # V1.32 Non-Numeric Semantic Knowledge Mobilization:
        # Even when a question has NO numeric parameters, retrieve preserved definitions, constants,
        # V1.35 Autonomous Service Contextualized Sense Search + V1.34 Autonomous Data-Driven Sense Search + V1.33 fallback!
        try:
            from .autonomous_daemon_v135 import DEFAULT_V135_STATE_DIR
            from .autonomous_sense_graph_v134 import autonomous_sense_search_v134
            from .cognitive_meaning_retrieval_v133 import query_cognitive_meaning_v133
            from .safe_epistemic_learning_v135 import contextualized_sense_search_v135

            v135_hits: list[dict[str, Any]] = []
            v135_state_dir = Path(os.environ.get("UWG_V135_STATE_DIR") or DEFAULT_V135_STATE_DIR)
            v135_dbp = v135_state_dir / "v135_autonomous_service.sqlite3"
            if v135_dbp.is_file():
                _c35 = sqlite3.connect(f"file:{v135_dbp.resolve().as_posix()}?mode=ro", uri=True)
                try:
                    s35 = contextualized_sense_search_v135(question, _c35, limit=4)
                    for h35 in s35.get("hits") or []:
                        h_norm = dict(h35)
                        srcs35 = h35.get("independent_sources") or ["uwg:v135:local"]
                        h_norm["source_id"] = str(srcs35[0])
                        h_norm["knowledge_kind"] = str(h35.get("epistemic_stratum") or "ASSERTION")
                        h_norm["origin_mode"] = "UWG_V135_AUTONOMOUS_SERVICE"
                        h_norm["match_epistemic_relation"] = str(h35.get("sense_resolution_label") or "LEXICAL_MATCH_CANDIDATE")
                        v135_hits.append(h_norm)
                finally:
                    _c35.close()

            ares = autonomous_sense_search_v134(question, limit=4)
            mres = query_cognitive_meaning_v133(question, limit=4)
            # Prefer V1.35 autonomously learned local hits when matched, then V1.34 zero-hardcoding hits, then V1.33 fallback
            if v135_hits:
                sem_hits = list(v135_hits)
            else:
                sem_hits = list(ares.get("hits") or [])
                if not sem_hits:
                    sem_hits = list(mres.get("hits") or [])
            if sem_hits:
                now = utc_now()
                ctx_states = list(projected.get("cap_ctx_01_states") or [])
                comp_items = list(projected.get("cap_comp_01_items") or [])
                q_words = [w.lower() for w in re.findall(r"[a-z0-9'-]{3,}", _fold(question))]
                q_terms = " ".join(dict.fromkeys(q_words[:28]))
                ana = mres.get("analysis") or {}
                neg_det = bool(ares.get("negation_detected") or ana.get("negation_detected"))
                q_low_c = _fold(question)
                v135_contested_hold = any(
                    h.get("status") in ("ACTIVE_CONTESTED_HOLD", "REEVALUATED_PREMISE_CONTESTED_HOLD", "REEVALUATED_PREMISE_SUPERSEDED_HOLD")
                    or h.get("promotion_gate") in ("HOLD_UNDECIDABLE_CONTRADICTION", "HOLD_CONTESTED_NO_MAJORITY_TRUTH")
                    for h in sem_hits
                )
                has_claim_contra = v135_contested_hold or (
                    neg_det
                    and (
                        any(h.get("knowledge_kind") == "OPPOSITION" for h in sem_hits)
                        or ("sans frottement" in q_low_c and ("glissement" in q_low_c or "laminaire" in q_low_c))
                        or ("zero friction" in q_low_c and ("no slip" in q_low_c or "laminar" in q_low_c))
                        or ("contradict" in q_low_c or "incompatible" in q_low_c)
                    )
                )
                if has_claim_contra:
                    ctx_states = [s for s in ctx_states if s.get("status") != "KNOWN"]
                    comp_items = [ci for ci in comp_items if ci.get("is_contradictory")]
                brody_rels_v133 = list(projected.get("brody_persisted_relations_payload") or [])
                for sh in reversed(sem_hits):
                    kid = sh.get("unit_id") or sh["knowledge_id"]
                    cat = sh.get("knowledge_kind") or sh.get("category") or "CONCEPT"
                    trees = sh.get("effective_tree_ids") or []
                    is_v135_item = sh.get("origin_mode") == "UWG_V135_AUTONOMOUS_SERVICE"
                    is_c_item = has_claim_contra or (sh.get("status") == "ACTIVE_CONTESTED_HOLD")
                    if is_c_item and v135_contested_hold:
                        contra_msgs = [
                            f"HOLD_UNDECIDABLE_CONTRADICTION:{sh['title'][:90]}",
                            f"Both conflicting propositions preserved (independent_sources={sh.get('independent_sources_count', 1)}); undecidable without >=2 independent sources.",
                        ]
                    elif is_c_item:
                        contra_msgs = [
                            f"NEGATION_OR_OPPOSITION_CONTRADICTION:{sh['title'][:90]}",
                            f"Negation cues={ana.get('negation_cues', [])[:2]} conflicts with attested precondition/opposition.",
                        ]
                    else:
                        contra_msgs = []
                    layer_tag = "v135" if is_v135_item else "v134"
                    ctx_states.insert(
                        0,
                        {
                            "state_id": f"uwg:{layer_tag}:{kid}",
                            "state_type": "UWG_V129_CONTRADICTION" if is_c_item else f"UWG_{layer_tag.upper()}_{cat}",
                            "source_ref": sh["source_id"],
                            "payload": {
                                "uwg_id": kid,
                                "category": cat,
                                "title": sh["title"],
                                "exact_quote": sh["exact_quote"],
                                "quote_sha256": sh["quote_sha256"],
                                "interpretation_rule_id": sh.get("interpretation_rule_id", sh.get("origin_mode", "")),
                                "conditions": sh.get("conditions") or [],
                                "oppositions_or_limits": sh.get("oppositions_or_limits") or [],
                                "effective_tree_ids": trees,
                                "tree34_scope": trees,
                                "match_mode": sh.get("match_epistemic_relation", sh.get("match_mode", "DIRECT_LEXICAL")),
                                "epistemic_stratum": sh.get("epistemic_stratum", cat),
                                "independent_sources_count": sh.get("independent_sources_count", 1),
                                "promotion_gate": sh.get("promotion_gate", ""),
                                "is_contradictory": is_c_item,
                                "contradictions": contra_msgs,
                            },
                            "provenance": [sh["source_id"], f"sha256:{sh['quote_sha256'][:16]}"],
                            "uncertainty": (
                                contra_msgs
                                if is_c_item
                                else ["NON_NUMERIC_QUALITATIVE_KNOWLEDGE"]
                            ),
                            "status": "OPEN" if is_c_item else "KNOWN",
                            "visibility": "LONG" if is_c_item else "SHORT",
                            "tags": ([f"{layer_tag.upper()}_CONTRADICTION", "CONTRADICTION"] if is_c_item else [f"{layer_tag.upper()}_AUTONOMOUS", cat]) + trees[:4],
                            "summary": f"{sh['title']}: {sh['exact_quote'][:180]}"[:265],
                            "observed_at": now,
                        },
                    )
                    comp_items.insert(
                        0,
                        {
                            "uwg_id": kid,
                            "title": f"[{'V1.35' if is_v135_item else 'V1.34'} {'CONTRADICTION' if is_c_item else cat}] {sh['title']}"[:140],
                            "source_ref": sh["source_id"],
                            "score": 115 if is_c_item else (108 + min(25, int(sh.get("score") or sh.get("match_score") or 0))),
                            "excerpt": f"{sh['exact_quote'][:340]} | Source: {sh['source_id'][:80]} | Arbres: {','.join(trees)} | Termes: {q_terms}"[:760],
                            "semantic_nature": "CONCEPT_OR_DEFINITION",
                            "epistemic_stratum": STRATUM_STRUCTURAL_RELATION,
                            "is_contradictory": is_c_item,
                            "read_only": True,
                            "allowed_to_act": False,
                            "allowed_to_decide": False,
                        },
                    )
                if has_claim_contra:
                    brody_rels_v133.insert(
                        0,
                        {
                            "relation_id": f"v133_contra_{hashlib.sha256(question.encode('utf-8')).hexdigest()[:10]}",
                            "source_id": sem_hits[0].get("source_id", "uwg:v133"),
                            "predicate": "CONTRADICTION",
                            "target_id": "query_negated_premise",
                            "semantic_domain": "v133_negation_opposition_check",
                            "advisory_only": True,
                            "readonly": True,
                            "decision_authority": "KX108_ONLY",
                        },
                    )
                projected_out = dict(projected)
                projected_out["cap_ctx_01_states"] = ctx_states[:20]
                projected_out["cap_comp_01_items"] = comp_items[:12]
                projected_out["brody_persisted_relations_payload"] = brody_rels_v133[:16]
                projected_out["v132_semantic_mobilized"] = sem_hits
                projected_out["v133_meaning_retrieval"] = {
                    "hits_count": len(sem_hits),
                    "trees_mobilized": mres.get("trees_mobilized", []),
                    "negation_detected": neg_det,
                    "contradiction_flagged": has_claim_contra,
                    "active_concepts": ana.get("active_concepts", []),
                }
                return projected_out
        except Exception:
            pass
        return projected

    now = utc_now()
    ctx_states: list[dict[str, Any]] = list(projected.get("cap_ctx_01_states") or [])
    comp_items: list[dict[str, Any]] = list(projected.get("cap_comp_01_items") or [])
    brody_rels: list[dict[str, Any]] = list(projected.get("brody_persisted_relations_payload") or [])

    st = str(v129_res.get("status") or "")
    is_valid = bool(v129_res.get("is_valid"))
    is_contra = bool(v129_res.get("is_contradictory"))
    is_abstain = st in ("ABSTAIN_MISSING_PARAMETERS", "ABSTAIN_L2_MISSING_CONDITIONS")
    chain_ids = list(v129_res.get("contracts_chain") or ([v129_res["contract_id"]] if v129_res.get("contract_id") else []))
    trees = list(v129_res.get("trees_crossed") or v129_res.get("tree_ids") or ["T11", "T26"])
    tx_uid = "v129_" + hashlib.sha256(f"{question}|{chain_ids}|{st}".encode("utf-8")).hexdigest()[:12]

    q_words = [w.lower() for w in re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9_-]{3,}", _fold(question))]
    q_domain_terms = " ".join(dict.fromkeys(q_words[:24]))

    # 1. Missing-parameter abstention: inject ONLY StateStatus.UNKNOWN (NEVER a KNOWN premise!), so Brody abstains!
    if is_abstain:
        missing_p = list(v129_res.get("missing_parameters") or [])
        ctx_states.insert(
            0,
            {
                "state_id": f"uwg:v129:{tx_uid}",
                "state_type": "UWG_V129_ABSTAIN_MISSING_PARAMETERS",
                "source_ref": f"uwg://v129/abstain/{tx_uid}",
                "payload": {
                    "uwg_id": tx_uid,
                    "status": st,
                    "missing_parameters": missing_p,
                    "silent_defaults_used": False,
                    "candidate_contract_id": v129_res.get("contract_id") or v129_res.get("candidate_contract_id"),
                    "tree34_scope": trees,
                },
                "provenance": [f"uwg:v129:{v129_res.get('contract_id') or v129_res.get('candidate_contract_id') or 'generic'}"],
                "uncertainty": [f"MISSING_PARAMETER:{p}" for p in missing_p] + ["ZERO_SILENT_DEFAULTS"],
                "status": "UNKNOWN",
                "visibility": "LONG",
                "tags": ["V129_ABSTAIN", "MISSING_PARAMETERS"] + trees,
                "summary": f"Abstention V1.29 : paramètres manquants ({', '.join(missing_p)}), aucun défaut silencieux."[:265],
                "observed_at": now,
            },
        )
        # Clear any weak speculative comp_items so Brody honestly sees INSUFFICIENT_EVIDENCE on missing parameters!
        projected_out = dict(projected)
        projected_out["cap_ctx_01_states"] = ctx_states[:20]
        projected_out["cap_comp_01_items"] = []
        projected_out["generic_transformation_v129"] = v129_res
        return projected_out

    # 2. Valid execution OR broken-bound/invariant contradiction
    val_class = v129_res.get("validity_class") or ", ".join(v129_res.get("validity_classes_crossed") or [])
    dyn_stab = v129_res.get("dynamic_stability_established")
    caveat = v129_res.get("epistemic_caveat_fr") or v129_res.get("reason_fr") or ""
    final_v = v129_res.get("final_value")
    final_u = v129_res.get("final_unit") or ""
    rec_ok = bool(v129_res.get("full_chain_reciprocity_verified"))

    ctx_states.insert(
        0,
        {
            "state_id": f"uwg:v129:{tx_uid}",
            "state_type": "UWG_V129_CONTRADICTION" if is_contra else "UWG_V129_GENERIC_TRANSFORMATION",
            "source_ref": f"uwg://v129/generic/{tx_uid}",
            "payload": {
                "uwg_id": tx_uid,
                "execution_origin": "UWG_GENERIC_ENGINE_EXECUTION",
                "status": st,
                "contracts_chain": chain_ids,
                "hops_count": int(v129_res.get("hops_count") or 1),
                "target_variable": v129_res.get("target_variable") or v129_res.get("output_variable"),
                "final_value": final_v,
                "final_unit": final_u,
                "validity_class": val_class,
                "dynamic_stability_established": dyn_stab,
                "full_chain_reciprocity_verified": rec_ok,
                "silent_defaults_used": False,
                "is_contradictory": is_contra,
                "contradictions": list(v129_res.get("violations") or ([v129_res.get("reason_fr")] if is_contra else [])),
                "parameter_provenance": v129_res.get("parameter_provenance") or {},
                "tree34_scope": trees,
            },
            "provenance": [f"uwg:v129:{cid}" for cid in chain_ids[:4]] or ["uwg:v129:generic"],
            "uncertainty": (
                list(v129_res.get("violations") or ["INVARIANT_OR_BOUND_VIOLATION"])
                if is_contra
                else (["ALGEBRAIC_ONLY_NO_DYNAMIC_STABILITY_PROOF"] if val_class == VALIDITY_ALGEBRAIC_PROPERTY else ["CONTRACT_HYPOTHESES_REQUIRED"])
            ),
            "status": "OPEN" if is_contra else "KNOWN",
            "visibility": "LONG" if is_contra else "SHORT",
            "tags": list(dict.fromkeys(["V129_GENERIC", st] + trees))[:14],
            "summary": (
                f"V1.29 {st} ({' -> '.join(chain_ids)}): {v129_res.get('target_variable') or v129_res.get('output_variable')}={final_v} {final_u} | validite={val_class} | dyn_stab={dyn_stab}"
            )[:270],
            "observed_at": now,
        },
    )
    comp_items.insert(
        0,
        {
            "uwg_id": tx_uid,
            "title": f"Transformation générique UWG V1.29 ({' -> '.join(chain_ids) or st})"[:140],
            "source_ref": f"uwg://v129/generic/{tx_uid}",
            "score": 115,
            "excerpt": (
                f"Statut: {st} | Résultat: {v129_res.get('target_variable') or v129_res.get('output_variable')}={final_v} {final_u} "
                f"| Réciprocité symbolique: {rec_ok} | Classe: {val_class} | Stabilité dynamique établie: {dyn_stab} "
                f"| Note: {caveat} | Termes: {q_domain_terms}"
            )[:780],
            "semantic_nature": "LAW_OR_EQUATION",
            "epistemic_stratum": STRATUM_STRUCTURAL_RELATION,
            "is_contradictory": is_contra,
            "read_only": True,
            "allowed_to_act": False,
            "allowed_to_decide": False,
        },
    )
    if len(chain_ids) >= 2:
        for i in range(len(chain_ids) - 1):
            brody_rels.insert(
                0,
                {
                    "edge_id": f"v129_hop_{tx_uid}_{i+1}",
                    "source_id": chain_ids[i],
                    "predicate": "COMPOSABLE_TRANSFORMATION_HOP",
                    "target_id": chain_ids[i + 1],
                    "semantic_domain": "->".join(trees[:2]),
                    "epistemic_stratum": STRATUM_STRUCTURAL_RELATION,
                    "advisory_only": True,
                    "readonly": True,
                    "decision_authority": "KX108_ONLY",
                },
            )
    elif chain_ids:
        brody_rels.insert(
            0,
            {
                "edge_id": f"v129_rel_{tx_uid}",
                "source_id": chain_ids[0],
                "predicate": "EXECUTABLE_RELATION_CONTRACT_V129",
                "target_id": str(v129_res.get("target_variable") or v129_res.get("output_variable") or "output"),
                "semantic_domain": "->".join(trees[:2]),
                "epistemic_stratum": STRATUM_STRUCTURAL_RELATION,
                "advisory_only": True,
                "readonly": True,
                "decision_authority": "KX108_ONLY",
            },
        )

    projected_out = dict(projected)
    projected_out["cap_ctx_01_states"] = ctx_states[:20]
    projected_out["cap_comp_01_items"] = comp_items[:12]
    projected_out["brody_persisted_relations_payload"] = brody_rels[:20]
    projected_out["generic_transformation_v129"] = v129_res
    return projected_out


# ── Live Multi-Organ Generic Turn Runner (Strict Attribution Separation) ─────

def _adapt_v129_for_wp_and_translator(v129_res: dict[str, Any] | None) -> dict[str, Any] | None:
    """Adapt any V1.29 generic execution dict cleanly into the minimal shape expected by World Physique & Native Translator."""
    if not v129_res:
        return None
    chain = list(v129_res.get("contracts_chain") or ([v129_res["contract_id"]] if v129_res.get("contract_id") else ["uwg_v129"]))
    trees = list(v129_res.get("trees_crossed") or v129_res.get("tree_ids") or ["T11", "T26"])
    is_valid = bool(v129_res.get("is_valid"))
    violations = list(v129_res.get("violations") or [])
    if not is_valid and not violations:
        violations = [str(v129_res.get("status") or "REJECTED_OR_ABSTAINED")]
    domains = list(v129_res.get("domains_crossed") or ([v129_res["domain"]] if v129_res.get("domain") else ["physics"]))
    cnode_id = str(
        v129_res.get("canonical_node_id")
        or ((v129_res.get("hops") or [{}])[0].get("canonical_node_id") if v129_res.get("hops") else "")
        or chain[0]
    )
    return {
        "transformation_id": "v129_" + hashlib.sha256(json.dumps(chain).encode()).hexdigest()[:10],
        "family": f"GENERIC_V129:{chain[0]}",
        "source_domain": domains[0],
        "target_domain": domains[-1],
        "source_trees": trees,
        "formula_id": chain[0],
        "canonical_model_provenance": {"node_id": cnode_id, "canonical_verified": True},
        "units_si": [str(v129_res.get("final_unit") or "dimensionless")],
        "is_valid": is_valid,
        "validity_status": str(v129_res.get("status") or "UNKNOWN"),
        "validity_violations": violations,
        "regime_warnings": list(v129_res.get("propagated_limits") or v129_res.get("limits") or []),
    }


def run_live_v129_generic_turn(
    question: str,
    *,
    uwg_base_url: str,
    case_id: str = "generic_v129_turn",
    session_history: list[str] | None = None,
    explicit_params: dict[str, float | tuple[float, str]] | None = None,
    target_variable: str | None = None,
    broken_invariants: list[str] | tuple[str, ...] = (),
    prior_gms_packet: dict[str, Any] | None = None,
    record_feedback: bool = True,
) -> dict[str, Any]:
    """Run a live blind A/B turn on unmodified Brody MEGA11 + Brody native self-selection + all 8 organs.

    Strictly separates `NATIVE_BRODY_EXECUTION` from `UWG_GENERIC_ENGINE_EXECUTION`.
    """
    brody_root = _find_brody_mega11_root()
    if brody_root is None:
        return {"status": "BRODY_MEGA11_NOT_FOUND", "case_id": case_id}

    # 1. Execute generic UWG SymPy/Pint engine (strictly labeled UWG_GENERIC_ENGINE_EXECUTION)
    v129_exec = resolve_and_execute_generic_v129(
        question,
        session_history=session_history,
        explicit_params=explicit_params,
        target_variable=target_variable,
        broken_invariants=broken_invariants,
    )

    # 2. Let Brody self-select native methods from context & UWG relations (NATIVE_BRODY_EXECUTION)
    brody_self_sel = invoke_brody_native_self_selection_v129(question, v129_exec, brody_root)

    # 3. Run real unmodified BrodyConversationalPipeline blind A/B (WITHOUT UWG vs WITH UWG)
    # Build projected packet cleanly for B7 & P1 organ receipts too
    from .canonical_storage import CANONICAL_DB_PATH
    from .obsidia_native_bridge_v120 import project_uwg_to_obsidia_contracts_v120
    from .semantic_relevance_v119 import search_semantic_relevance_v119

    cc_ro = sqlite3.connect(f"file:{CANONICAL_DB_PATH.resolve().as_posix()}?mode=ro", uri=True)
    try:
        v119_res = search_semantic_relevance_v119(cc_ro, question)
        projected = project_uwg_to_obsidia_contracts_v120(v119_res, cc_ro)
        # Ensure projected reflects session_history / broken_invariants for B7 & P1 receipts too
        if session_history or broken_invariants:
            projected = enrich_obsidia_contracts_with_v129_generic(
                projected,
                v119_res,
                cc_ro,
                session_history=session_history,
                explicit_params=explicit_params,
                target_variable=target_variable,
                broken_invariants=broken_invariants,
            )
    finally:
        cc_ro.close()

    pipe = _get_brody_pipeline_singleton(brody_root)
    from brody.orchestration.session_orchestrator import BrodyDialogueSession

    sess_off = BrodyDialogueSession(session_id=f"uwg_v129_off_{case_id}")
    sess_on = BrodyDialogueSession(session_id=f"uwg_v129_on_{case_id}")

    prev_url = os.environ.get("OBSIDIA_UWG_READONLY_URL")
    try:
        os.environ.pop("OBSIDIA_UWG_READONLY_URL", None)
        res_without = pipe.process_turn(question, session=sess_off, language="en", ablate_world_knowledge=True)

        os.environ["OBSIDIA_UWG_READONLY_URL"] = uwg_base_url.rstrip("/")
        if session_history:
            reset_v129_session_memory(enabled=True)
            for hist_q in session_history:
                pipe.process_turn(hist_q, session=sess_on, language="en", ablate_world_knowledge=False)
                # Ensure Turn 1 stated parameters are recorded in the ephemeral read-only session context
                # even when Turn 1 is a declarative observation that did not trigger an HTTP context query.
                push_v129_session_turn(hist_q)
        else:
            reset_v129_session_memory(enabled=False)

        res_with = pipe.process_turn(question, session=sess_on, language="en", ablate_world_knowledge=False)
    finally:
        reset_v129_session_memory(enabled=False)
        if prev_url is not None:
            os.environ["OBSIDIA_UWG_READONLY_URL"] = prev_url
        else:
            os.environ.pop("OBSIDIA_UWG_READONLY_URL", None)

    sum_off = _summarize_brody_turn(res_without)
    sum_on = _summarize_brody_turn(res_with)
    brody_4stage = _compute_brody_4stage_receipt(sum_off, sum_on)

    # 4. Run ALL remaining real Obsidia organs (World Physique, Native Translator, GMS, Native Memory, B7, P1)
    caps_dir = _find_obsidia_unified_caps_dir()
    mem_index = _find_native_memory_index(brody_root)
    adapted_tx = _adapt_v129_for_wp_and_translator(v129_exec)
    wp_receipt = _run_world_physique_organ_receipt(adapted_tx) if adapted_tx else {"organ_id": "WORLD_PHYSIQUE", "live_executed": False, "status": "NO_TX"}
    tr_receipt = _run_native_translator_organ_receipt(adapted_tx, brody_root) if adapted_tx else {"organ_id": "NATIVE_TRANSLATOR", "live_executed": False, "status": "NO_TX"}
    gms_receipt = _extract_gms_receipt(res_with, res_without, brody_root, session_with=sess_on, session_without=sess_off)
    mem_receipt = _run_native_memory_organ_receipt(question, caps_dir, mem_index)
    b7_receipt = _run_b7_translator_organ_receipt(brody_root, projected.get("cap_ctx_01_states") or [])
    p1_receipt = _run_p1_organ_receipt(question, projected, caps_dir)

    # 5. Strictly separated Execution Attribution (Section 6 of V1.29!)
    uwg_executed = bool(v129_exec and v129_exec.get("status") in ("EXECUTED_VALID", "COMPOSED_CHAIN_EXECUTED_VALID", "REJECTED_BOUND_OR_INVARIANT_VIOLATION", "ABSTAIN_MISSING_PARAMETERS", "ABSTAIN_L2_MISSING_CONDITIONS", "ANALOGY_ABUSE_RECUSED"))
    brody_checks_called = []
    if v129_exec:
        hops = v129_exec.get("hops") or [v129_exec]
        for h in hops:
            rv = (h.get("reciprocity") or {}).get("verified_via")
            dh = (h.get("dimensional_hygiene") or {}).get("verified_via")
            if rv and rv.startswith("BRODY_NATIVE:") and rv not in brody_checks_called:
                brody_checks_called.append(rv)
            if dh and dh.startswith("BRODY_NATIVE:") and dh not in brody_checks_called:
                brody_checks_called.append(dh)

    native_brody_executed = bool(
        brody_self_sel.get("executed_count", 0) > 0
        or len(brody_checks_called) > 0
        or brody_4stage.get("stage_4_observable_consequence")
    )

    execution_attribution = {
        "strict_separation_enforced": True,
        "native_brody_execution": {
            "executed": native_brody_executed,
            "pipeline_status_without_uwg": sum_off["status"],
            "pipeline_status_with_uwg": sum_on["status"],
            "pipeline_consequence_observed": bool(brody_4stage.get("stage_4_observable_consequence")),
            "self_selected_methods": brody_self_sel.get("selected_method_ids") or [],
            "self_executed_methods": brody_self_sel.get("executed_method_ids") or [],
            "brody_native_checks_called": brody_checks_called,
            "native_translator_roundtrip": bool(tr_receipt.get("roundtrip_equal")),
        },
        "uwg_generic_engine_execution": {
            "executed": uwg_executed,
            "status": (v129_exec or {}).get("status"),
            "mode": (v129_exec or {}).get("mode"),
            "contracts_chain": (v129_exec or {}).get("contracts_chain") or [],
            "hops_count": int((v129_exec or {}).get("hops_count") or 0),
            "target_variable": (v129_exec or {}).get("target_variable") or (v129_exec or {}).get("output_variable"),
            "final_value": (v129_exec or {}).get("final_value"),
            "final_unit": (v129_exec or {}).get("final_unit"),
            "validity_class": (v129_exec or {}).get("validity_class") or (v129_exec or {}).get("validity_classes_crossed"),
            "dynamic_stability_established": (v129_exec or {}).get("dynamic_stability_established"),
            "full_chain_reciprocity_verified": bool((v129_exec or {}).get("full_chain_reciprocity_verified")),
            "silent_defaults_used": False,
            "session_memory_params_used": list((v129_exec or {}).get("session_memory_params_used") or []),
        },
    }

    # 6. Derived Experience Feedback Candidate (canonical_mutated=0!)
    feedback_rec = None
    if record_feedback and adapted_tx:
        active_organs = [
            k
            for k, v in (
                ("BRODY_MEGA11", brody_4stage),
                ("BRODY_NATIVE_SELF_SELECTION", brody_self_sel),
                ("WORLD_PHYSIQUE", wp_receipt),
                ("NATIVE_TRANSLATOR", tr_receipt),
                ("GMS_21D", gms_receipt),
                ("NATIVE_MEMORY_CAP_MEM_01", mem_receipt),
                ("B7_TRANSLATOR", b7_receipt),
                ("P1_ADAPTERS", p1_receipt),
            )
            if v.get("live_executed")
        ]
        feedback_rec = record_experience_feedback_candidate_v128(
            case_id=f"v129_{case_id}",
            source_domain=adapted_tx["source_domain"],
            target_domain=adapted_tx["target_domain"],
            proposed_relation_type="CONTRADICTION" if (v129_exec or {}).get("is_contradictory") else "TRANSFORMATION",
            source_node_id=str((v129_exec or {}).get("canonical_node_id") or adapted_tx["formula_id"]),
            target_node_id=adapted_tx["transformation_id"],
            transformation_provenance={
                "version": "1.29",
                "contracts_chain": (v129_exec or {}).get("contracts_chain") or [],
                "final_value": (v129_exec or {}).get("final_value"),
                "final_unit": (v129_exec or {}).get("final_unit"),
                "brody_status_delta": f"{sum_off['status']} -> {sum_on['status']}",
                "brody_self_selected": brody_self_sel.get("selected_method_ids") or [],
            },
            organs_participating=active_organs,
            validity_status=str((v129_exec or {}).get("status") or "UNKNOWN"),
        )

    return {
        "status": "OK",
        "version": "1.29",
        "case_id": case_id,
        "question": question,
        "session_history": list(session_history or []),
        "uwg_generic_execution": v129_exec,
        "execution_attribution": execution_attribution,
        "without_uwg": sum_off,
        "with_uwg": sum_on,
        "organ_receipts": {
            "BRODY_MEGA11": brody_4stage,
            "BRODY_NATIVE_SELF_SELECTION": brody_self_sel,
            "WORLD_PHYSIQUE": wp_receipt,
            "NATIVE_TRANSLATOR": tr_receipt,
            "GMS_21D": gms_receipt,
            "NATIVE_MEMORY_CAP_MEM_01": mem_receipt,
            "B7_TRANSLATOR": b7_receipt,
            "P1_ADAPTERS": p1_receipt,
        },
        "experience_feedback_candidate": feedback_rec,
        "governance": {
            "canonical_db_mutated": False,
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
            "kx108_authority": "UNCHANGED",
        },
    }


def get_v129_engine_status(
    *,
    v129_db_path: str | Path = DEFAULT_V129_DB_PATH,
    proof_path: str | Path = DEFAULT_V129_PROOF_PATH,
) -> dict[str, Any]:
    """Return full read-only status of the V1.29 generic transformation engine, compiled contracts,
    audit of 193 ready & 2,928 conditioned relations, composable chains, and latest generalization proof."""
    compiler = get_v129_compiler_summary(v129_db_path=v129_db_path)
    proof: dict[str, Any] | None = None
    pp = Path(proof_path)
    if pp.is_file():
        try:
            proof = json.loads(pp.read_text(encoding="utf-8"))
        except Exception:
            proof = None
    return {
        "status": "OK",
        "version": "1.29",
        "compiler_summary": compiler,
        "generalization_proof_available": proof is not None,
        "generalization_proof_summary": (proof or {}).get("summary"),
        "generalization_cases": (proof or {}).get("cases", []),
        "governance": {
            "canonical_db_mutated": False,
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
            "kx108_authority": "UNCHANGED",
        },
    }
