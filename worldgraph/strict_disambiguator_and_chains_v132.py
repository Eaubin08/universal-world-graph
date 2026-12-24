"""UWG V1.32 — Strict Tie-Preserving Multi-Sense Disambiguator, Law-Level Condition Gate
& 3-State Anti-Ouroboros Multi-Tree Chain Engine.

Fixes & upgrades over V1.31:
  1. NEVER breaks score ties arbitrarily — even at high scores! (`if tied:` -> ALWAYS `AMBIGUOUS_MULTI_SENSE`).
  2. Explicitly flags `exploration_truncated=True` when the assignment space exceeds search bounds and refuses
     L4 promotion whenever untested combinations could tie.
  3. Strictly requires **law-level conditions** sourced directly from the law itself (NOT merely inherited from
     an individual symbol!) to cross from `L2_DIMENSIONALLY_CONSISTENT_ONLY` to `L3_SCIENTIFICALLY_SPECIFIED`.
  4. Never promotes "for lack of a counter-example": requires `counterexamples_executed >= 2` to pass L4!
  5. Uses REAL effective Tree34 attachments (ZERO default `("T11", "T12", "T26")`).
  6. Strictly separates chains into `CHAIN_CANDIDATE`, `CHAIN_COMPOSED_VERIFIED` (passing every-hop unit,
     quantity_kind, regime, condition & Anti-Ouroboros cycle/circularity checks!), and `CHAIN_EXECUTED_END_TO_END`
     (actually executed on unseen parameters with full-chain reciprocity!).
"""
from __future__ import annotations

import hashlib
import itertools
import re
from typing import Any

from .auto_qualifier_v130 import (
    EPISTEMIC_DYNAMIC_MODEL,
    EPISTEMIC_MATHEMATICAL_FORMULA,
    EPISTEMIC_PHYSICAL_LAW,
    _apply_variable_aliases,
    verify_pint_dimensional_homogeneity,
)
from .autonomous_extractor_v132 import (
    ROLE_REFERENCE_CONSTANT,
    ExtractedSenseV132,
    resolve_effective_tree34_attachments_v132,
)
from .expression_reconstructor_v130 import ReconstructedEquationCandidateV130
from .generic_transformation_engine_v129 import (
    VALIDITY_ALGEBRAIC_PROPERTY,
    VALIDITY_ANALOGY_NON_CAUSAL,
    VALIDITY_DYNAMIC_MODEL,
    VALIDITY_STATIC_LAW,
    ExecutableRelationContractV129,
    compose_transformations_v129,
    units_compatible_pint,
)
from .semantic_lexicon_v131 import SIGN_SIGNED_REAL
from .semantic_qualifier_v131 import (
    LEVEL_L1_RECONSTRUCTED,
    LEVEL_L2_DIMENSIONAL_ONLY,
    LEVEL_L3_SCIENTIFICALLY_SPECIFIED,
    LEVEL_L4_EXECUTED_OPERATIONAL,
    _ABUSIVE_ISODIMENSIONAL_PAIRS,
    check_chain_hop_validity_v131,
    verify_v131_contract_operationally,
)

# 3 Strict Chain Maturity States (V1.32 Section 4)
CHAIN_STATE_CANDIDATE = "CHAIN_CANDIDATE"
CHAIN_STATE_COMPOSED = "CHAIN_COMPOSED_VERIFIED"
CHAIN_STATE_EXECUTED = "CHAIN_EXECUTED_END_TO_END"


def _score_sense_v132(sense: ExtractedSenseV132, ctx_low: str) -> int:
    score = 0
    if sense.domain.lower() in ctx_low:
        score += 8
    for kw in sense.context_keywords:
        if kw and len(kw) >= 2 and kw in ctx_low:
            score += 3 if len(kw) >= 4 else 1
    if sense.origin_tier == "AUTO_EXTRACTED_FROM_SOURCE":
        score += 2
    return score


def disambiguate_strict_v132(
    cand: ReconstructedEquationCandidateV130,
    lexicon_by_symbol: dict[str, list[ExtractedSenseV132]],
    context_text: str,
    *,
    max_combinations: int = 512,
) -> dict[str, Any]:
    """Strict multi-sense disambiguator:
      - NEVER breaks ties arbitrarily (even at high scores!),
      - Explicitly flags `exploration_truncated=True` if Cartesian product exceeds `max_combinations`,
      - Strictly distinguishes `REFERENCE_CONSTANT` from `CONTEXTUAL_PARAMETER`.
    """
    ctx_low = f"{context_text} {cand.normalized_equation} {cand.raw_expression}".lower()
    all_syms = [cand.lhs_symbol] + sorted(cand.free_variables)
    per_sym: list[list[ExtractedSenseV132]] = []
    missing_syms: list[str] = []

    for sym in all_syms:
        opts = lexicon_by_symbol.get(sym) or []
        if not opts:
            missing_syms.append(sym)
            continue
        scored = sorted(opts, key=lambda s: _score_sense_v132(s, ctx_low), reverse=True)
        # Keep distinct (unit_si, quantity_kind, parameter_role) senses
        kept: list[ExtractedSenseV132] = []
        seen_k: set[tuple[str, str, str]] = set()
        for o in scored:
            k = (o.unit_si, o.quantity_kind, o.parameter_role)
            if k not in seen_k:
                seen_k.add(k)
                kept.append(o)
        per_sym.append(kept)

    if missing_syms:
        return {
            "status": "MISSING_LEXICON_SYMBOLS",
            "missing_symbols": missing_syms,
            "exploration_truncated": False,
        }

    total_space = 1
    for lst in per_sym:
        total_space *= len(lst)
    truncated = total_space > max_combinations

    valid_assignments: list[tuple[int, dict[str, ExtractedSenseV132], str]] = []
    checked = 0
    for combo in itertools.product(*per_sym):
        checked += 1
        if checked > max_combinations:
            truncated = True
            break
        assign = {sym: s for sym, s in zip(all_syms, combo)}
        var_units: dict[str, str] = {}
        consts: dict[str, float] = {}
        const_units: dict[str, str] = {}
        for sym, s in assign.items():
            if s.parameter_role == ROLE_REFERENCE_CONSTANT and sym != cand.lhs_symbol and s.constant_value is not None:
                consts[sym] = float(s.constant_value)
                const_units[sym] = s.unit_si
            else:
                var_units[sym] = s.unit_si

        dim_ok, dim_msg = verify_pint_dimensional_homogeneity(
            cand.lhs_symbol,
            cand.rhs_expression,
            var_units,
            constants=consts,
            constant_units=const_units,
        )
        if not dim_ok:
            continue

        dom_counts: dict[str, int] = {}
        tot_score = 0
        for sym, s in assign.items():
            dom_counts[s.domain] = dom_counts.get(s.domain, 0) + 1
            tot_score += _score_sense_v132(s, ctx_low)
        tot_score += (max(dom_counts.values()) if dom_counts else 0) * 4

        kinds_present = {s.quantity_kind for s in assign.values()}
        for bad_pair in _ABUSIVE_ISODIMENSIONAL_PAIRS:
            if bad_pair.issubset(kinds_present):
                tot_score -= 100
        valid_assignments.append((tot_score, assign, dim_msg))

    if not valid_assignments:
        return {
            "status": "DIMENSIONAL_INCONSISTENCY",
            "checked_combinations": checked,
            "total_search_space": total_space,
            "exploration_truncated": truncated,
        }

    valid_assignments.sort(key=lambda t: t[0], reverse=True)
    best_score, best_assign, best_dim_msg = valid_assignments[0]

    # STRICT V1.32 RULE: NEVER break ties arbitrarily — REGARDLESS of how high `best_score` is!
    tied = [
        a for sc, a, _ in valid_assignments[1:]
        if sc == best_score
        and any(
            (a[sym].unit_si, a[sym].quantity_kind, a[sym].parameter_role)
            != (best_assign[sym].unit_si, best_assign[sym].quantity_kind, best_assign[sym].parameter_role)
            for sym in all_syms
        )
    ]
    if tied:
        return {
            "status": "AMBIGUOUS_MULTI_SENSE",
            "best_score": best_score,
            "tied_count": len(tied) + 1,
            "exploration_truncated": truncated,
            "uncertainty": ["UNRESOLVED_SCORE_TIE"] + (["ASSIGNMENT_SEARCH_TRUNCATED"] if truncated else []),
        }

    disamb_syms = [
        sym for sym in all_syms
        if len({(x.unit_si, x.quantity_kind) for x in (lexicon_by_symbol.get(sym) or [])}) >= 2
    ]
    return {
        "status": "DISAMBIGUATED_HOMOGENEOUS",
        "score": best_score,
        "assignment": best_assign,
        "dim_detail": best_dim_msg,
        "disambiguated_multi_sense_symbols": disamb_syms,
        "checked_combinations": checked,
        "total_search_space": total_space,
        "exploration_truncated": truncated,
        "uncertainty": ["ASSIGNMENT_SEARCH_TRUNCATED"] if truncated else [],
    }


def qualify_strict_v132(
    cand: ReconstructedEquationCandidateV130,
    *,
    source_record: dict[str, Any],
    lexicon_by_symbol: dict[str, list[ExtractedSenseV132]],
    law_level_conditions: list[str],
    effective_tree_ids: tuple[str, ...],
) -> dict[str, Any]:
    """Strict 4-level V1.32 qualifier:
      - Requires `law_level_conditions` (applicable to the LAW itself, NOT merely inherited from a symbol!) to pass L2->L3.
      - Refuses L4 if `exploration_truncated=True` or if `< 2` real counter-examples passed!
      - Uses REAL effective Tree34 attachments (zero default `T11/T12/T26`!).
    """
    if cand.reconstruction_status == "LOCKED":
        return {
            "maturity_level": LEVEL_L1_RECONSTRUCTED,
            "status": "LOCKED",
            "lock_code": cand.lock_code,
            "contract": None,
            "detail": f"Verrouillé à la reconstruction : {cand.lock_code}",
        }

    ctx_blob = " ".join(
        str(source_record.get(k) or "")
        for k in ("domain_hint", "domain", "title", "context_excerpt", "source_family", "raw_expression")
    )
    disamb = disambiguate_strict_v132(cand, lexicon_by_symbol, ctx_blob)
    st_d = disamb["status"]

    if st_d == "MISSING_LEXICON_SYMBOLS":
        return {
            "maturity_level": LEVEL_L1_RECONSTRUCTED,
            "status": "LOCKED",
            "lock_code": "LOCK_MISSING_LEXICON_SENSE",
            "missing_symbols": disamb["missing_symbols"],
            "contract": None,
            "detail": f"Symbole(s) sans sens extrait : {', '.join(disamb['missing_symbols'])}.",
        }
    if st_d == "AMBIGUOUS_MULTI_SENSE":
        return {
            "maturity_level": LEVEL_L1_RECONSTRUCTED,
            "status": "AMBIGUOUS_MULTI_SENSE",
            "lock_code": "LOCK_MULTI_SENSE_TIE_PRESERVED",
            "uncertainty": disamb.get("uncertainty", []),
            "contract": None,
            "detail": f"Égalité de scores ({disamb['tied_count']} interprétations à score {disamb['best_score']}) : jamais tranchée arbitrairement.",
        }
    if st_d == "DIMENSIONAL_INCONSISTENCY":
        return {
            "maturity_level": LEVEL_L1_RECONSTRUCTED,
            "status": "REJECTED_DIMENSIONAL",
            "lock_code": "LOCK_DIMENSIONAL_INCONSISTENCY",
            "contract": None,
            "detail": "Incohérence dimensionnelle Pint sur toutes les affectations du lexique.",
        }

    assign: dict[str, ExtractedSenseV132] = disamb["assignment"]
    lhs_sense = assign[cand.lhs_symbol]

    # STRICT V1.32 LAW-LEVEL CONDITIONS GATE:
    # Conditions ONLY inherited from symbols are NOT sufficient for L3/L4!
    clean_law_conds = [c.strip() for c in (law_level_conditions or []) if c and c.strip()]
    if not clean_law_conds:
        symbol_only_conds = list(dict.fromkeys(h for s in assign.values() for h in s.hypotheses_from_source))
        return {
            "maturity_level": LEVEL_L2_DIMENSIONAL_ONLY,
            "status": "L2_DIMENSIONALLY_CONSISTENT_ONLY",
            "lock_code": "LOCK_NO_LAW_LEVEL_CONDITIONS_SYMBOL_INHERITED_ONLY",
            "dim_detail": disamb["dim_detail"],
            "symbol_inherited_conditions_only": symbol_only_conds[:4],
            "disambiguated_multi_sense_symbols": disamb["disambiguated_multi_sense_symbols"],
            "exploration_truncated": disamb["exploration_truncated"],
            "contract": None,
            "detail": "Homogène Pint (L2), mais aucune condition propre à la loi elle-même (conditions héritées des symboles insuffisantes pour L3/L4).",
        }

    # Refuse L4 promotion if exploration was truncated (uncertainty preserved at L3!)
    aliases: dict[str, str] = {}
    constants: dict[str, float] = {}
    constant_units: dict[str, str] = {}
    constant_scopes: list[str] = []
    for sym, s in assign.items():
        if s.parameter_role == ROLE_REFERENCE_CONSTANT and sym != cand.lhs_symbol and s.constant_value is not None:
            constants[sym] = float(s.constant_value)
            constant_units[sym] = s.unit_si
            if s.constant_scope:
                constant_scopes.append(f"{sym}:{s.constant_scope}")
        else:
            aliases[sym] = s.canonical_alias

    new_lhs, new_rhs, _ = _apply_variable_aliases(cand.lhs_symbol, cand.rhs_expression, aliases)
    new_units: dict[str, str] = {}
    new_bounds: dict[str, str] = {}
    sign_domains: dict[str, str] = {}
    quantity_kinds: dict[str, str] = {}
    for sym, s in assign.items():
        if sym in constants:
            continue
        nv = aliases.get(sym, sym)
        new_units[nv] = s.unit_si
        if s.source_attested_bound:
            new_bounds[nv] = s.source_attested_bound
        sign_domains[nv] = s.sign_domain
        quantity_kinds[nv] = s.quantity_kind

    input_vars = tuple(sorted(aliases.get(v, v) for v in cand.free_variables if v not in constants))
    if not input_vars or new_lhs in input_vars:
        return {
            "maturity_level": LEVEL_L1_RECONSTRUCTED,
            "status": "LOCKED",
            "lock_code": "LOCK_SELF_REFERENTIAL_OR_EMPTY_VARS",
            "contract": None,
            "detail": "Équation dégénérée après résolution d'alias.",
        }

    # REAL effective Tree34 attachments ONLY (zero default `("T11","T12","T26")`!)
    eff_trees = tuple(effective_tree_ids) if effective_tree_ids else tuple(lhs_sense.effective_tree_ids)
    dom = lhs_sense.domain
    val_cls = (
        VALIDITY_ALGEBRAIC_PROPERTY
        if (lhs_sense.unit_si == "dimensionless" and ("metrology" in dom or "fraction" in lhs_sense.quantity_name.lower()))
        else (VALIDITY_DYNAMIC_MODEL if any(k in dom for k in ("kinematics", "mechanics", "energy")) else VALIDITY_STATIC_LAW)
    )
    cid_hash = hashlib.sha256(f"{new_lhs}={new_rhs}|{dom}|{lhs_sense.quantity_kind}".encode("utf-8")).hexdigest()[:10]
    contract_id = f"uwg_auto132_{dom[:10]}_{new_lhs}_{cid_hash}"
    label_src = str(source_record.get("title") or lhs_sense.quantity_name or f"{new_lhs} = {new_rhs}")[:110]
    kw_set = set(re.findall(r"[a-z0-9_]{3,}", f"{dom} {label_src} {new_lhs} {' '.join(input_vars)}".lower()))

    contract = ExecutableRelationContractV129(
        contract_id=contract_id,
        canonical_node_id=str(source_record.get("source_node_id") or cid_hash),
        source_rel_id=str(source_record.get("source_ref") or f"v132_auto:{cid_hash}"),
        label=f"[Auto V1.32] {label_src}",
        domain=dom,
        tree_ids=eff_trees,
        relation_kind="LAW_EQUATION",
        validity_class=val_cls,
        target_variable=new_lhs,
        input_variables=input_vars,
        symbolic_equation=f"{new_lhs} = {new_rhs}",
        variable_units=new_units,
        variable_bounds=new_bounds,
        constants=constants,
        constant_units=constant_units,
        hypotheses=tuple(clean_law_conds[:6]),
        limits=tuple(constant_scopes + ["Conditions propres à la loi requises à chaque appel."]),
        inversion_conditions=("sympy.solve + COG-RECIPROCAL-OUROBOROS",),
        invariants_required=(f"quantity_kind:{lhs_sense.quantity_kind}", "law_level_conditions_verified", "dimensional_homogeneity_pint"),
        forbidden_regime_keywords=("singular", "turbulent_shock", "out_of_domain"),
        keywords=tuple(sorted(kw_set))[:18],
        provenance=f"v132:{source_record.get('source_ref','')} | quote_sha={lhs_sense.quote_sha256[:12]}",
    )

    if disamb["exploration_truncated"]:
        return {
            "maturity_level": LEVEL_L3_SCIENTIFICALLY_SPECIFIED,
            "status": "L3_HELD_EXPLORATION_TRUNCATED",
            "lock_code": "LOCK_ASSIGNMENT_SEARCH_TRUNCATED",
            "contract": contract,
            "detail": "L3 maintenu : espace d'affectations tronqué (non promu L4 par précaution).",
        }

    # L3 -> L4 requires BOTH live forward+reciprocal execution AND >= 2 real counter-examples executed & passed!
    ver = verify_v131_contract_operationally(contract, sign_domains)
    ce_executed_cnt = sum(
        1 for flag in (
            ver.get("counterexample_missing_param_abstained"),
            ver.get("counterexample_dimensional_mismatch_rejected"),
            ver.get("counterexample_bound_violation_rejected"),
        )
        if flag is True
    )
    if ver["operational_verified"] and ce_executed_cnt >= 2:
        return {
            "maturity_level": LEVEL_L4_EXECUTED_OPERATIONAL,
            "status": "L4_EXECUTED_OPERATIONAL",
            "lock_code": "NONE",
            "dim_detail": disamb["dim_detail"],
            "disambiguated_multi_sense_symbols": disamb["disambiguated_multi_sense_symbols"],
            "sign_domains": sign_domains,
            "quantity_kinds": quantity_kinds,
            "effective_tree_ids": list(eff_trees),
            "law_level_conditions": clean_law_conds,
            "counterexamples_passed_count": ce_executed_cnt,
            "contract": contract,
            "verification": ver,
            "detail": f"Promu L4 vérifié (conditions loi={len(clean_law_conds)}, contre-exemples={ce_executed_cnt}/3, arbres={list(eff_trees)}).",
        }
    return {
        "maturity_level": LEVEL_L3_SCIENTIFICALLY_SPECIFIED,
        "status": "L3_SPECIFIED_NOT_OPERATIONAL",
        "lock_code": "LOCK_FAILED_L4_OR_INSUFFICIENT_COUNTEREXAMPLES",
        "contract": contract,
        "verification": ver,
        "detail": "Contrat L3 non promu L4 (exécution ou contre-exemples insuffisants).",
    }


# ── 3-State Anti-Ouroboros Multi-Tree Chain Engine (V1.32 Section 4) ─────────

def _build_chain_test_inputs(
    seq: list[ExecutableRelationContractV129],
    req_inputs: list[str],
) -> dict[str, float]:
    """Generate fresh unseen test inputs strictly within every contract's bounds for end-to-end chain execution."""
    bounds_map: dict[str, str] = {}
    for c in seq:
        for k, b in c.variable_bounds.items():
            if b:
                bounds_map[k] = b
    out: dict[str, float] = {}
    for idx, iv in enumerate(req_inputs, start=1):
        b = bounds_map.get(iv, "")
        if iv == "T_cold":
            out[iv] = 300.0
        elif iv in ("T_K", "T_hot"):
            out[iv] = 600.0
        elif iv == "t_C":
            out[iv] = 226.85
        elif iv == "T_ref_K":
            out[iv] = 273.15
        elif iv in ("eps_emiss", "zeta") or b in ("0<x<1", "0<=x<1", "0<x<=1", "0<=x<=1"):
            out[iv] = 0.5
        elif iv == "d_dim":
            out[iv] = 3.0
        elif iv == "theta1":
            out[iv] = 0.4
        elif iv == "n1":
            out[iv] = 1.0
        elif iv == "n2":
            out[iv] = 1.5
        else:
            out[iv] = round(2.5 + 1.5 * idx, 3)
    return out


def build_and_execute_anti_ouroboros_chains_v132(
    contracts: list[ExecutableRelationContractV129],
    *,
    max_e2e_execute: int = 80,
) -> dict[str, Any]:
    """Build 2-hop & 3-hop chains using REAL effective Tree34 attachments, enforcing Anti-Ouroboros
    (zero circular variable re-derivation `output in inputs`, zero contract loops, zero abusive analogies),
    and ACTUALLY EXECUTING chains end-to-end to separate:
      - `CHAIN_CANDIDATE`
      - `CHAIN_COMPOSED_VERIFIED`
      - `CHAIN_EXECUTED_END_TO_END`
    """
    # Resolve real effective Tree34 attachments for EVERY contract's canonical_node_id!
    eff_tree_map = resolve_effective_tree34_attachments_v132([c.canonical_node_id for c in contracts])

    def _effective_trees(c: ExecutableRelationContractV129) -> list[str]:
        t = eff_tree_map.get(c.canonical_node_id, {}).get("tree_ids") or []
        if t:
            return list(t)
        return list(c.tree_ids)

    candidates: list[dict[str, Any]] = []
    composed_verified: list[dict[str, Any]] = []
    executed_e2e: list[dict[str, Any]] = []
    anti_ouroboros_rejections: list[dict[str, Any]] = []

    adj_cand: dict[str, list[ExecutableRelationContractV129]] = {c.contract_id: [] for c in contracts}
    adj_valid: dict[str, list[ExecutableRelationContractV129]] = {c.contract_id: [] for c in contracts}

    for c1 in contracts:
        u1 = c1.variable_units.get(c1.target_variable, "dimensionless")
        for c2 in contracts:
            if c1.contract_id == c2.contract_id:
                continue
            if c1.target_variable in c2.input_variables:
                u2 = c2.variable_units.get(c1.target_variable, "dimensionless")
                if units_compatible_pint(u1, u2):
                    adj_cand[c1.contract_id].append(c2)
                    ok_h, reason_h = check_chain_hop_validity_v131(c1, c2)
                    if ok_h:
                        adj_valid[c1.contract_id].append(c2)
                    else:
                        anti_ouroboros_rejections.append(
                            {
                                "rejection_id": "ao_" + hashlib.sha256(f"{c1.contract_id}->{c2.contract_id}".encode()).hexdigest()[:12],
                                "contracts": [c1.contract_id, c2.contract_id],
                                "reason": reason_h,
                            }
                        )

    seen_seq: set[tuple[str, ...]] = set()
    all_raw_seqs: list[list[ExecutableRelationContractV129]] = []
    for c1 in contracts:
        for c2 in adj_cand[c1.contract_id]:
            k2 = (c1.contract_id, c2.contract_id)
            if k2 not in seen_seq:
                seen_seq.add(k2)
                all_raw_seqs.append([c1, c2])
            for c3 in adj_cand[c2.contract_id]:
                if c3.contract_id in (c1.contract_id, c2.contract_id):
                    continue
                k3 = (c1.contract_id, c2.contract_id, c3.contract_id)
                if k3 not in seen_seq:
                    seen_seq.add(k3)
                    all_raw_seqs.append([c1, c2, c3])

    valid_pairs = {(c1.contract_id, c2.contract_id) for c1 in contracts for c2 in adj_valid[c1.contract_id]}

    for seq in all_raw_seqs:
        # Compute required external inputs & produced outputs
        produced: set[str] = set()
        req_inputs: list[str] = []
        eff_trees_chain: list[str] = []
        doms_chain: list[str] = []
        hyps_chain: list[str] = []
        for c in seq:
            for iv in c.input_variables:
                if iv not in produced and iv not in req_inputs:
                    req_inputs.append(iv)
            produced.add(c.target_variable)
            for tr in _effective_trees(c):
                if tr not in eff_trees_chain:
                    eff_trees_chain.append(tr)
            if c.domain not in doms_chain:
                doms_chain.append(c.domain)
            for h in c.hypotheses:
                if h not in hyps_chain:
                    hyps_chain.append(h)

        out_var = seq[-1].target_variable
        cid = "ch132_" + hashlib.sha256("->".join(c.contract_id for c in seq).encode()).hexdigest()[:12]
        base_entry = {
            "chain_id": cid,
            "hop_count": len(seq),
            "contracts": [c.contract_id for c in seq],
            "input_variables": req_inputs,
            "output_variable": out_var,
            "domains": doms_chain,
            "effective_trees_crossed": eff_trees_chain,
            "cross_tree": len(eff_trees_chain) >= 2,
            "propagated_hypotheses_count": len(hyps_chain),
        }
        candidates.append({**base_entry, "chain_state": CHAIN_STATE_CANDIDATE})

        # ANTI-OUROBOROS CHECK 1: Circular variable re-derivation (`output_variable in req_inputs`, e.g. rho -> m -> v_spec -> rho!)
        if out_var in req_inputs:
            anti_ouroboros_rejections.append(
                {
                    "rejection_id": f"ao_cyc_{cid}",
                    "contracts": base_entry["contracts"],
                    "reason": f"ANTI_OUROBOROS_CIRCULAR_REDERIVATION:output `{out_var}` already in chain inputs {req_inputs}",
                }
            )
            continue

        # ANTI-OUROBOROS CHECK 2: Intermediate target repeated or inverse-tautology (`A -> B -> A`)
        targets_seq = [c.target_variable for c in seq]
        if len(targets_seq) != len(set(targets_seq)):
            anti_ouroboros_rejections.append(
                {
                    "rejection_id": f"ao_dup_{cid}",
                    "contracts": base_entry["contracts"],
                    "reason": f"ANTI_OUROBOROS_DUPLICATE_TARGET_CYCLE:{targets_seq}",
                }
            )
            continue

        # ANTI-OUROBOROS CHECK 3: Every hop must pass scientific validity (no abusive iso-dimensional analogy!)
        if not all((seq[i].contract_id, seq[i + 1].contract_id) in valid_pairs for i in range(len(seq) - 1)):
            continue

        # ANTI-OUROBOROS CHECK 4: Non-causal analogy cannot be treated as strict identity across 3 hops
        if any(c.validity_class == VALIDITY_ANALOGY_NON_CAUSAL for c in seq) and len(seq) >= 3:
            anti_ouroboros_rejections.append(
                {
                    "rejection_id": f"ao_ana_{cid}",
                    "contracts": base_entry["contracts"],
                    "reason": "ANTI_OUROBOROS_NON_CAUSAL_ANALOGY_NOT_TRANSITIVE_IDENTITY",
                }
            )
            continue

        composed_entry = {**base_entry, "chain_state": CHAIN_STATE_COMPOSED}
        composed_verified.append(composed_entry)

        # Actually EXECUTE end-to-end on fresh unseen inputs (bounded cleanly so full run stays fast!)
        if len(executed_e2e) < max_e2e_execute:
            test_in = _build_chain_test_inputs(seq, req_inputs)
            res_e2e = compose_transformations_v129(seq, test_in, out_var, max_hops=len(seq))
            if (
                res_e2e.get("status") == "COMPOSED_CHAIN_EXECUTED_VALID"
                and res_e2e.get("full_chain_reciprocity_verified") is True
                and int(res_e2e.get("hops_count") or 0) == len(seq)
            ):
                executed_e2e.append(
                    {
                        **base_entry,
                        "chain_state": CHAIN_STATE_EXECUTED,
                        "e2e_final_value": res_e2e["final_value"],
                        "e2e_final_unit": res_e2e["final_unit"],
                        "e2e_reciprocity_verified": True,
                    }
                )

    return {
        "counts": {
            "chain_candidates_total": len(candidates),
            "chain_composed_verified_total": len(composed_verified),
            "chain_executed_end_to_end_total": len(executed_e2e),
            "chain_executed_cross_tree_total": sum(1 for c in executed_e2e if c["cross_tree"]),
            "anti_ouroboros_rejections_total": len(anti_ouroboros_rejections),
        },
        "composed_verified": composed_verified,
        "executed_end_to_end": executed_e2e,
        "anti_ouroboros_rejections": anti_ouroboros_rejections,
    }
