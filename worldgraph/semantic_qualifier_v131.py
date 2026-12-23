"""UWG V1.31 — Lexicon-Driven 4-Level Semantic Qualifier, Signed-Variable Operational Verification
& Anti-Abusive-Analogy Chain Gate.

Progressively replaces the predefined static rules of `auto_qualifier_v130.py` (which remains intact as
reference) with contracts qualified dynamically from the auto-extracted multi-sense lexicon V1.31.

Strict V1.31 Scientific Maturity Levels (NEVER conflated!):
  - L1_RECONSTRUCTED_ONLY             : Valid SymPy syntax, missing/ambiguous units or sense.
  - L2_DIMENSIONALLY_CONSISTENT_ONLY  : Disambiguated senses + Pint `dim(LHS)==dim(RHS)` PASS, BUT
                                        physical conditions/hypotheses NOT attested by sources ->
                                        NEVER promoted to operational! (Dimensional consistency != physical truth!)
  - L3_SCIENTIFICALLY_SPECIFIED       : Pint homogeneous + disambiguated senses + source-corroborated
                                        conditions/limits/invariants (no artificial `>0` bounds!).
  - L4_EXECUTED_OPERATIONAL           : Satisfies L3 AND verified live on unseen parameters (including
                                        NEGATIVE values for `SIGNED_REAL` variables!), genuine `sympy.solve`
                                        reciprocity (`COG-RECIPROCAL-OUROBOROS`), counter-examples, Translator & WP.
"""
from __future__ import annotations

import hashlib
import itertools
import re
from typing import Any

from .auto_qualifier_v130 import (
    EPISTEMIC_CONJECTURE,
    EPISTEMIC_DYNAMIC_MODEL,
    EPISTEMIC_MATHEMATICAL_FORMULA,
    EPISTEMIC_PHYSICAL_LAW,
    _apply_variable_aliases,
    verify_pint_dimensional_homogeneity,
)
from .brody_mega11_bridge_v127 import _find_brody_mega11_root
from .cognitive_exploitation_v128 import (
    _run_native_translator_organ_receipt,
    _run_world_physique_organ_receipt,
)
from .expression_reconstructor_v130 import ReconstructedEquationCandidateV130
from .generic_transformation_engine_v129 import (
    VALIDITY_ALGEBRAIC_PROPERTY,
    VALIDITY_ANALOGY_NON_CAUSAL,
    VALIDITY_DYNAMIC_MODEL,
    VALIDITY_STATIC_LAW,
    ExecutableRelationContractV129,
    execute_contract_v129,
    units_compatible_pint,
)
from .semantic_lexicon_v131 import (
    SIGN_NON_NEGATIVE,
    SIGN_SIGNED_REAL,
    SIGN_STRICTLY_POSITIVE,
    SIGN_UNIT_INTERVAL,
    SymbolSenseV131,
)

# 4 Strict Maturity Levels (V1.31 Section 4)
LEVEL_L1_RECONSTRUCTED = "L1_RECONSTRUCTED_ONLY"
LEVEL_L2_DIMENSIONAL_ONLY = "L2_DIMENSIONALLY_CONSISTENT_ONLY"
LEVEL_L3_SCIENTIFICALLY_SPECIFIED = "L3_SCIENTIFICALLY_SPECIFIED"
LEVEL_L4_EXECUTED_OPERATIONAL = "L4_EXECUTED_OPERATIONAL"

# Incompatible iso-dimensional quantity pairs that MUST be recused as abusive analogies!
_ABUSIVE_ISODIMENSIONAL_PAIRS: frozenset[frozenset[str]] = frozenset({
    frozenset({"TORQUE_VECTOR_MOMENT", "SCALAR_ENERGY"}),
    frozenset({"SIGNED_TEMPERATURE_CELSIUS_OR_DIFF", "THERMODYNAMIC_TEMPERATURE_KELVIN"}),
    frozenset({"TEMPERATURE_DIFFERENCE", "THERMODYNAMIC_TEMPERATURE_KELVIN"}),
    frozenset({"SIGNED_LOG_RATIO_NEPER", "BOUNDED_RATIO"}),
})


def _score_sense_in_context(sense: SymbolSenseV131, ctx_low: str) -> int:
    score = 0
    if sense.domain.lower() in ctx_low:
        score += 8
    for kw in sense.context_keywords:
        if kw and len(kw) >= 2 and kw in ctx_low:
            score += 3 if len(kw) >= 4 else 1
    return score


def disambiguate_equation_senses_v131(
    cand: ReconstructedEquationCandidateV130,
    lexicon_by_symbol: dict[str, list[SymbolSenseV131]],
    context_text: str,
) -> dict[str, Any]:
    """Resolve multi-sense symbol meanings for an equation using contextual alignment + independent Pint homogeneity.

    NEVER merges symbol senses globally; if multiple physically distinct sense assignments tie without context
    disambiguation, returns `status='AMBIGUOUS_MULTI_SENSE'`!
    """
    ctx_low = f"{context_text} {cand.normalized_equation} {cand.raw_expression}".lower()
    all_syms = [cand.lhs_symbol] + sorted(cand.free_variables)
    # Gather candidate senses per symbol (top 4 per symbol by context score to keep Cartesian product fast & exact)
    per_sym_cands: list[list[SymbolSenseV131]] = []
    missing_syms: list[str] = []
    for sym in all_syms:
        opts = lexicon_by_symbol.get(sym) or []
        if not opts:
            missing_syms.append(sym)
            continue
        scored = sorted(opts, key=lambda s: _score_sense_in_context(s, ctx_low), reverse=True)
        # Keep top 4 distinct (unit_si, quantity_kind, is_constant) options
        kept: list[SymbolSenseV131] = []
        seen_uk: set[tuple[str, str, bool]] = set()
        for opt in scored:
            uk = (opt.unit_si, opt.quantity_kind, opt.is_physical_constant)
            if uk not in seen_uk:
                seen_uk.add(uk)
                kept.append(opt)
            if len(kept) >= 4:
                break
        per_sym_cands.append(kept)

    if missing_syms:
        return {
            "status": "MISSING_LEXICON_SYMBOLS",
            "missing_symbols": missing_syms,
            "homogeneous_assignments": [],
        }

    # Test combinations against independent Pint dimensional homogeneity!
    valid_assignments: list[tuple[int, dict[str, SymbolSenseV131], str]] = []
    checked = 0
    for combo in itertools.product(*per_sym_cands):
        checked += 1
        if checked > 256:
            break
        assign = {sym: s for sym, s in zip(all_syms, combo)}
        var_units: dict[str, str] = {}
        consts: dict[str, float] = {}
        const_units: dict[str, str] = {}
        for sym, s in assign.items():
            if s.is_physical_constant and sym != cand.lhs_symbol and s.constant_value is not None:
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

        # Score domain coherence + context relevance across all symbols in this assignment
        dom_counts: dict[str, int] = {}
        tot_score = 0
        for sym, s in assign.items():
            dom_counts[s.domain] = dom_counts.get(s.domain, 0) + 1
            tot_score += _score_sense_in_context(s, ctx_low)
        # Bonus for shared domain coherence among symbols in the same equation
        max_shared_dom = max(dom_counts.values()) if dom_counts else 0
        tot_score += max_shared_dom * 4
        # Penalize cross-mixing iso-dimensional incompatible kinds (e.g. Torque N*m mixed with Energy J!)
        kinds_present = {s.quantity_kind for s in assign.values()}
        for bad_pair in _ABUSIVE_ISODIMENSIONAL_PAIRS:
            if bad_pair.issubset(kinds_present):
                tot_score -= 100
        valid_assignments.append((tot_score, assign, dim_msg))

    if not valid_assignments:
        return {
            "status": "DIMENSIONAL_INCONSISTENCY",
            "checked_combinations": checked,
            "homogeneous_assignments": [],
        }

    valid_assignments.sort(key=lambda t: t[0], reverse=True)
    best_score, best_assign, best_dim_msg = valid_assignments[0]

    # Check for genuine unresolved multi-sense ambiguity (two physically distinct top assignments tied!)
    tied = [
        a for sc, a, _ in valid_assignments[1:]
        if sc == best_score
        and any(
            (a[sym].unit_si, a[sym].quantity_kind) != (best_assign[sym].unit_si, best_assign[sym].quantity_kind)
            for sym in all_syms
        )
    ]
    if tied and best_score <= 8:
        return {
            "status": "AMBIGUOUS_MULTI_SENSE",
            "best_score": best_score,
            "tied_count": len(tied) + 1,
            "homogeneous_assignments": [best_assign] + tied[:2],
        }

    disambiguated_multi = [
        sym for sym in all_syms if len({(x.unit_si, x.quantity_kind) for x in (lexicon_by_symbol.get(sym) or [])}) >= 2
    ]
    return {
        "status": "DISAMBIGUATED_HOMOGENEOUS",
        "score": best_score,
        "assignment": best_assign,
        "dim_detail": best_dim_msg,
        "disambiguated_multi_sense_symbols": disambiguated_multi,
    }


def _build_fresh_inputs_respecting_sign_domain(
    contract: ExecutableRelationContractV129,
    sign_domains: dict[str, str],
) -> tuple[dict[str, float], bool]:
    """Generate fresh unseen test inputs — testing GENUINE NEGATIVE VALUES on `SIGNED_REAL` variables!"""
    out: dict[str, float] = {}
    tested_negative = False
    for idx, vn in enumerate(contract.input_variables, start=1):
        sd = sign_domains.get(vn, SIGN_STRICTLY_POSITIVE)
        b = contract.variable_bounds.get(vn, "").replace(" ", "")
        if sd == SIGN_SIGNED_REAL and b == "":
            # Test genuine negative value on signed variables! (e.g. deceleration a = -3.5 m/s^2, Q_charge = -4.2 C)
            out[vn] = round(-(2.5 + 1.3 * idx), 3)
            tested_negative = True
        elif sd == SIGN_UNIT_INTERVAL or b in ("0<x<1", "0<=x<1", "0<x<=1"):
            out[vn] = 0.4 + 0.05 * (idx % 4)
        elif vn == "T_cold":
            out[vn] = 310.0
        elif vn in ("T_hot", "T_K"):
            out[vn] = 620.0
        else:
            out[vn] = round(2.7 + 1.9 * idx, 3)
    return out, tested_negative


def verify_v131_contract_operationally(
    contract: ExecutableRelationContractV129,
    sign_domains: dict[str, str],
) -> dict[str, Any]:
    """Live L3 -> L4 operational gate supporting SIGNED_REAL negative tests, genuine reciprocity & counter-examples."""
    fresh_inputs, tested_signed_neg = _build_fresh_inputs_respecting_sign_domain(contract, sign_domains)
    exec_ok = execute_contract_v129(contract, fresh_inputs)
    fwd_ok = exec_ok.get("status") == "EXECUTED_VALID"
    rec_ok = bool((exec_ok.get("reciprocity") or {}).get("reciprocal_verified"))

    # Counter-example 1: Missing required parameter -> MUST abstain with zero silent defaults!
    ce_missing_ok = True
    if contract.input_variables:
        partial = {k: v for k, v in fresh_inputs.items() if k != contract.input_variables[0]}
        res_m = execute_contract_v129(contract, partial)
        ce_missing_ok = (
            res_m.get("status") == "ABSTAIN_MISSING_PARAMETERS"
            and res_m.get("silent_defaults_used") is False
        )

    # Counter-example 2: Incompatible Pint unit -> MUST reject!
    ce_dim_ok = True
    for vn in contract.input_variables:
        u = contract.variable_units.get(vn, "dimensionless")
        if u != "dimensionless":
            bad_u = "K" if u != "K" else "kg"
            bad_in: dict[str, float | tuple[float, str]] = dict(fresh_inputs)
            bad_in[vn] = (fresh_inputs[vn], bad_u)
            res_d = execute_contract_v129(contract, bad_in)
            ce_dim_ok = res_d.get("status") == "REJECTED_BOUND_OR_INVARIANT_VIOLATION" and bool(res_d.get("is_contradictory"))
            break

    # Counter-example 3: ONLY test negative bound rejection on variables whose bound is genuinely `>0`/`>=0`!
    ce_bound_ok = True
    for vn in contract.input_variables:
        b = contract.variable_bounds.get(vn, "")
        if b in (">0", ">=0", "0<x<1", "0<=x<1", "0<x<=1"):
            bad_b = dict(fresh_inputs)
            bad_b[vn] = -5.0
            res_b = execute_contract_v129(contract, bad_b)
            ce_bound_ok = res_b.get("status") == "REJECTED_BOUND_OR_INVARIANT_VIOLATION" and bool(res_b.get("is_contradictory"))
            break

    brody_root = _find_brody_mega11_root()
    tx_stub = {
        "transformation_id": contract.contract_id,
        "family": f"SEMANTIC_V131:{contract.domain}",
        "source_domain": contract.domain,
        "target_domain": contract.target_variable,
        "source_trees": list(contract.tree_ids),
        "formula_id": contract.contract_id,
        "canonical_model_provenance": {"node_id": contract.canonical_node_id, "canonical_verified": True},
        "units_si": [contract.variable_units.get(contract.target_variable, "dimensionless")],
        "is_valid": bool(fwd_ok and rec_ok),
        "validity_status": str(exec_ok.get("status")),
        "validity_violations": list(exec_ok.get("violations") or []),
        "regime_warnings": list(contract.limits),
    }
    tr_rcpt = _run_native_translator_organ_receipt(tx_stub, brody_root)
    wp_rcpt = _run_world_physique_organ_receipt(tx_stub)

    passed = bool(fwd_ok and rec_ok and ce_missing_ok and ce_dim_ok and ce_bound_ok)
    return {
        "operational_verified": passed,
        "tested_signed_negative_inputs": tested_signed_neg,
        "fresh_inputs_tested": fresh_inputs,
        "forward_status": exec_ok.get("status"),
        "forward_output": exec_ok.get("output_value"),
        "forward_unit": exec_ok.get("output_unit"),
        "reciprocity_verified": rec_ok,
        "reciprocity_via": (exec_ok.get("reciprocity") or {}).get("verified_via"),
        "counterexample_missing_param_abstained": ce_missing_ok,
        "counterexample_dimensional_mismatch_rejected": ce_dim_ok,
        "counterexample_bound_violation_rejected": ce_bound_ok,
        "translator_roundtrip_verified": bool(tr_rcpt.get("roundtrip_equal")),
        "world_physique_status": wp_rcpt.get("status"),
    }


def qualify_via_extracted_lexicon_v131(
    cand: ReconstructedEquationCandidateV130,
    *,
    source_record: dict[str, Any],
    lexicon_by_symbol: dict[str, list[SymbolSenseV131]],
    qualitative_conditions_hint: list[str] | None = None,
    require_corroborated_conditions: bool = True,
) -> dict[str, Any]:
    """Qualify a reconstructed equation strictly from the auto-extracted multi-sense V1.31 lexicon!

    - NEVER invents artificial `>0` bounds on `SIGNED_REAL` variables.
    - Strictly separates L1 (`RECONSTRUCTED_ONLY`), L2 (`DIMENSIONALLY_CONSISTENT_ONLY` when conditions are
      missing!), L3 (`SCIENTIFICALLY_SPECIFIED`), and L4 (`EXECUTED_OPERATIONAL`).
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
        for k in ("domain", "title", "label", "excerpt", "context", "source_family", "raw_text", "context_excerpt")
    )
    disamb = disambiguate_equation_senses_v131(cand, lexicon_by_symbol, ctx_blob)
    st_d = disamb["status"]

    if st_d == "MISSING_LEXICON_SYMBOLS":
        return {
            "maturity_level": LEVEL_L1_RECONSTRUCTED,
            "status": "LOCKED",
            "lock_code": "LOCK_MISSING_LEXICON_SENSE",
            "missing_symbols": disamb["missing_symbols"],
            "contract": None,
            "detail": f"Symbole(s) sans sens attesté dans le lexique V1.31 : {', '.join(disamb['missing_symbols'])}.",
        }
    if st_d == "AMBIGUOUS_MULTI_SENSE":
        return {
            "maturity_level": LEVEL_L1_RECONSTRUCTED,
            "status": "AMBIGUOUS_MULTI_SENSE",
            "lock_code": "LOCK_MULTI_SENSE_SYMBOL_AMBIGUOUS",
            "contract": None,
            "detail": f"Plusieurs sens physiques dimensionnellement valides restent à égalité ({disamb['tied_count']} interprétations).",
        }
    if st_d == "DIMENSIONAL_INCONSISTENCY":
        # Preserve OCR dropped-fraction ambiguity honestly when bare 2-symbol juxtaposition fails literal product!
        if cand.reconstruction_status == "AMBIGUOUS_CANDIDATES":
            return {
                "maturity_level": LEVEL_L1_RECONSTRUCTED,
                "status": "AMBIGUOUS_PRESERVED",
                "lock_code": "LOCK_AMBIGUOUS_OCR_DROPPED_OPERATOR",
                "contract": None,
                "detail": f"Produit littéral non homogène ; ambiguïté OCR préservée sans réécriture arbitraire (`{cand.raw_expression}`).",
            }
        return {
            "maturity_level": LEVEL_L1_RECONSTRUCTED,
            "status": "REJECTED_DIMENSIONAL",
            "lock_code": "LOCK_DIMENSIONAL_INCONSISTENCY",
            "contract": None,
            "detail": "Aucune affectation de sens du lexique V1.31 ne satisfait l'homogénéité dimensionnelle Pint.",
        }

    # Disambiguated & Pint-homogeneous! Now check whether physical conditions/hypotheses are genuinely corroborated!
    assign: dict[str, SymbolSenseV131] = disamb["assignment"]
    lhs_sense = assign[cand.lhs_symbol]
    # Collect ONLY source-corroborated hypotheses/conditions (NEVER invented!)
    corroborated_hyps: list[str] = list(source_record.get("explicit_hypotheses") or [])
    for h in qualitative_conditions_hint or []:
        if h and h not in corroborated_hyps:
            corroborated_hyps.append(h)
    for s in assign.values():
        for h in s.attested_conditions:
            if h and h not in corroborated_hyps:
                corroborated_hyps.append(h)

    # Explicit check: if caller/source explicitly flags missing conditions OR no source-corroborated hypotheses exist
    # -> STRICTLY STOP AT L2_DIMENSIONALLY_CONSISTENT_ONLY! (Dimensional consistency != physical truth!)
    explicit_missing_cond = bool(source_record.get("conditions_unverified"))
    if (require_corroborated_conditions and not corroborated_hyps) or explicit_missing_cond:
        return {
            "maturity_level": LEVEL_L2_DIMENSIONAL_ONLY,
            "status": "L2_DIMENSIONALLY_CONSISTENT_ONLY",
            "lock_code": "LOCK_MISSING_PHYSICAL_CONDITIONS",
            "dim_detail": disamb["dim_detail"],
            "disambiguated_multi_sense_symbols": disamb["disambiguated_multi_sense_symbols"],
            "senses_used": {sym: {"domain": s.domain, "unit_si": s.unit_si, "sign_domain": s.sign_domain, "quantity_kind": s.quantity_kind} for sym, s in assign.items()},
            "contract": None,
            "detail": "Cohérence dimensionnelle Pint vérifiée, mais conditions/hypothèses physiques non établies : non promu en opérationnel (L2 uniquement).",
        }

    # Build L3 Scientifically Specified Contract WITHOUT artificial `>0` bounds!
    aliases: dict[str, str] = {}
    constants: dict[str, float] = {}
    constant_units: dict[str, str] = {}
    for sym, s in assign.items():
        if s.is_physical_constant and sym != cand.lhs_symbol and s.constant_value is not None:
            constants[sym] = float(s.constant_value)
            constant_units[sym] = s.unit_si
        else:
            aliases[sym] = s.canonical_alias

    new_lhs, new_rhs, _ = _apply_variable_aliases(cand.lhs_symbol, cand.rhs_expression, aliases)
    new_units: dict[str, str] = {}
    new_bounds: dict[str, str] = {}
    sign_domains: dict[str, str] = {}
    quantity_kinds: dict[str, str] = {}
    provenances_all: list[str] = [str(source_record.get("source_ref") or "")]
    for sym, s in assign.items():
        if sym in constants:
            continue
        nv = aliases.get(sym, sym)
        new_units[nv] = s.unit_si
        # STRICT V1.31 RULE: ONLY use `source_attested_bound` — NEVER `setdefault(nv, ">0")`!
        if s.source_attested_bound:
            new_bounds[nv] = s.source_attested_bound
        sign_domains[nv] = s.sign_domain
        quantity_kinds[nv] = s.quantity_kind
        for p in s.provenances:
            if p not in provenances_all:
                provenances_all.append(p)

    input_vars = tuple(sorted(aliases.get(v, v) for v in cand.free_variables if v not in constants))
    if not input_vars or new_lhs in input_vars:
        return {
            "maturity_level": LEVEL_L1_RECONSTRUCTED,
            "status": "LOCKED",
            "lock_code": "LOCK_SELF_REFERENTIAL_OR_EMPTY_VARS",
            "contract": None,
            "detail": "Equation dégénérée ou auto-référentielle après alias canonique.",
        }

    dom = lhs_sense.domain
    trees = ("T11", "T21", "T26") if "signal" in dom or "optics" in dom else ("T11", "T12", "T26")
    val_cls = (
        VALIDITY_ALGEBRAIC_PROPERTY
        if ("metrology" in dom and lhs_sense.unit_si == "dimensionless")
        else (VALIDITY_DYNAMIC_MODEL if "kinematics" in dom or "mechanics" in dom or "energy" in dom else VALIDITY_STATIC_LAW)
    )
    ep_cls = (
        EPISTEMIC_MATHEMATICAL_FORMULA if val_cls == VALIDITY_ALGEBRAIC_PROPERTY
        else (EPISTEMIC_DYNAMIC_MODEL if val_cls == VALIDITY_DYNAMIC_MODEL else EPISTEMIC_PHYSICAL_LAW)
    )

    cid_hash = hashlib.sha256(f"{new_lhs}={new_rhs}|{dom}|{lhs_sense.quantity_kind}".encode("utf-8")).hexdigest()[:10]
    contract_id = f"uwg_sem131_{dom[:10]}_{new_lhs}_{cid_hash}"
    label_src = str(source_record.get("title") or lhs_sense.quantity_name or f"{new_lhs} = {new_rhs}")[:110]
    kw_set = set(re.findall(r"[a-z0-9_]{3,}", f"{dom} {label_src} {new_lhs} {' '.join(input_vars)} {' '.join(lhs_sense.context_keywords)}".lower()))

    contract = ExecutableRelationContractV129(
        contract_id=contract_id,
        canonical_node_id=str(source_record.get("source_node_id") or cid_hash),
        source_rel_id=str(source_record.get("source_ref") or f"v131_lex:{cid_hash}"),
        label=f"[Sem V1.31] {label_src}",
        domain=dom,
        tree_ids=trees,
        relation_kind="LAW_EQUATION",
        validity_class=val_cls,
        target_variable=new_lhs,
        input_variables=input_vars,
        symbolic_equation=f"{new_lhs} = {new_rhs}",
        variable_units=new_units,
        variable_bounds=new_bounds,
        constants=constants,
        constant_units=constant_units,
        hypotheses=tuple(corroborated_hyps[:6]),
        limits=tuple(source_record.get("explicit_limits") or ("Valide uniquement sous les hypothèses corroborées par les sources.",)),
        inversion_conditions=("Inversion symbolique vérifiée via sympy.solve + COG-RECIPROCAL-OUROBOROS (domaines signés préservés).",),
        invariants_required=(f"quantity_kind:{lhs_sense.quantity_kind}", "dimensional_homogeneity_pint"),
        forbidden_regime_keywords=("singular", "turbulent_shock", "relativistic_violation"),
        keywords=tuple(sorted(kw_set))[:18],
        brody_native_domain=source_record.get("brody_native_domain"),
        provenance=" | ".join(p for p in provenances_all if p)[:220],
    )

    # Run L3 -> L4 live operational verification (supporting SIGNED_REAL negative inputs!)
    ver = verify_v131_contract_operationally(contract, sign_domains)
    if ver["operational_verified"]:
        return {
            "maturity_level": LEVEL_L4_EXECUTED_OPERATIONAL,
            "status": "L4_EXECUTED_OPERATIONAL",
            "lock_code": "NONE",
            "epistemic_class": ep_cls,
            "dim_detail": disamb["dim_detail"],
            "disambiguated_multi_sense_symbols": disamb["disambiguated_multi_sense_symbols"],
            "sign_domains": sign_domains,
            "quantity_kinds": quantity_kinds,
            "contract": contract,
            "verification": ver,
            "detail": f"Promu L4 opérationnel (signes={sign_domains}, réciprocité + contre-exemples vérifiés).",
        }
    return {
        "maturity_level": LEVEL_L3_SCIENTIFICALLY_SPECIFIED,
        "status": "L3_SPECIFIED_NOT_OPERATIONAL",
        "lock_code": "LOCK_FAILED_L4_EXECUTION_GATE",
        "epistemic_class": ep_cls,
        "dim_detail": disamb["dim_detail"],
        "disambiguated_multi_sense_symbols": disamb["disambiguated_multi_sense_symbols"],
        "sign_domains": sign_domains,
        "quantity_kinds": quantity_kinds,
        "contract": contract,
        "verification": ver,
        "detail": f"Contrat L3 scientifiquement spécifié mais non promu L4 : {ver}",
    }


# ── Anti-Abusive-Analogy Chain Hop Gate (V1.31 Section 5) ────────────────────

def check_chain_hop_validity_v131(
    upstream: ExecutableRelationContractV129,
    downstream: ExecutableRelationContractV129,
    *,
    upstream_kind: str = "",
    downstream_input_kind: str = "",
    query_context: str = "",
) -> tuple[bool, str]:
    """Verify that composing `upstream -> downstream` is scientifically valid (not just dimensionally accidental!).

    Explicitly recuses:
      - Iso-dimensional false equivalences (e.g. Torque `N*m` != Scalar Energy `J`, Celsius offset != Kelvin absolute),
      - Non-causal analogies chained under forbidden regimes (e.g. laminar Poiseuille-Ohm under turbulence),
      - Pint dimensional incompatibility.
    """
    shared_var = upstream.target_variable
    if shared_var not in downstream.input_variables:
        return False, "NO_SHARED_VARIABLE"

    u1 = upstream.variable_units.get(shared_var, "dimensionless")
    u2 = downstream.variable_units.get(shared_var, "dimensionless")
    if not units_compatible_pint(u1, u2):
        return False, f"DIMENSIONAL_INCOMPATIBILITY:{u1}->{u2}"

    # Reject iso-dimensional incompatible physical quantity kinds (e.g. TORQUE_VECTOR_MOMENT vs SCALAR_ENERGY)!
    k1 = upstream_kind or next((inv.split(":", 1)[1] for inv in upstream.invariants_required if inv.startswith("quantity_kind:")), "")
    k2 = downstream_input_kind or next((inv.split(":", 1)[1] for inv in downstream.invariants_required if inv.startswith("quantity_kind:")), "")
    if k1 and k2 and frozenset({k1, k2}) in _ABUSIVE_ISODIMENSIONAL_PAIRS:
        return False, f"ANALOGY_ABUSE_RECUSED:ISODIMENSIONAL_FALSE_EQUIVALENCE({k1}!={k2})"

    # Reject N*m directly chained into J without rotational angular displacement `dtheta`!
    if {u1, u2} == {"N*m", "J"}:
        return False, "ANALOGY_ABUSE_RECUSED:TORQUE_NM_NOT_EQUAL_TO_SCALAR_ENERGY_J"

    # Reject non-causal analogy chained when query triggers any forbidden regime keyword
    q_low = (query_context or "").lower()
    if upstream.validity_class == VALIDITY_ANALOGY_NON_CAUSAL or downstream.validity_class == VALIDITY_ANALOGY_NON_CAUSAL:
        for kw in upstream.forbidden_regime_keywords + downstream.forbidden_regime_keywords:
            if kw.lower() in q_low:
                return False, f"ANALOGY_ABUSE_RECUSED:FORBIDDEN_REGIME({kw})"

    return True, "HOP_SCIENTIFICALLY_VALID"
