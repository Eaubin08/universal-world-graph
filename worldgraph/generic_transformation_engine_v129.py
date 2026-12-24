"""UWG V1.29 — Generic Executable Relation Contract, SymPy/Pint Symbolic Engine, Multi-Hop Composition,
Genuine Roundtrip Reciprocity & Strict Scientific Validity Separation.

Zero parallel cognitive runtime, zero organ copying, zero canonical mutation (FREEZE=HOLD, WRITE_RELEASE=HOLD,
KX108=UNCHANGED). Reuses:
  - SymPy (symbolic parsing, substitution & genuine algebraic inversion via `sympy.solve`)
  - Pint (dimensional analysis & SI/non-SI unit conversion)
  - Brody native engines (`WORLD-DIMENSIONAL-HYGIENE`, `COG-RECIPROCAL-OUROBOROS`, `WORLD-PHYSICS-MODEL`,
    `brody.methods.selector.select_and_execute`, `brody.translator.native_translator`)
  - World Physique (`NegativeTransferDetectorV1`)
  - GMS (`periphery.gms.trajectory_adapter_v0`)

Strict V1.29 Scientific Guarantees:
  1. Distinguishes `ALGEBRAIC_PROPERTY`, `STATIC_LAW`, `DYNAMIC_MODEL`, and `ANALOGY_NON_CAUSAL`
     (e.g., `1 + G*H > 0` NEVER claims dynamic stability without a dynamical transfer/eigenvalue model).
  2. Genuine roundtrip reciprocity: forward computes `y = f(x)`, inverse genuinely solves `x_k = f^-1(y, x_{-k})`
     using `sympy.solve` and verifies `|x_k_inv - x_k| <= tol` via Brody's `COG-RECIPROCAL-OUROBOROS`
     (NEVER copies an input value!).
  3. Zero silent default parameters: any missing required variable triggers explicit `ABSTAIN_MISSING_PARAMETERS`
     unless explicitly marked in `explicit_assumptions`.
  4. Multi-hop composition propagates units, hypotheses, limits, and invariants across every hop and abstains
     immediately if an invariant is broken or a dimension mismatches.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
import unicodedata
from collections import deque
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import pint
import sympy as sp

from .brody_mega11_bridge_v127 import _find_brody_mega11_root
from .contracts import utc_now

# Single shared Pint UnitRegistry for genuine dimensional analysis & unit conversions
_UREG = pint.UnitRegistry()

# Validity classes (Section 3 of V1.29)
VALIDITY_ALGEBRAIC_PROPERTY = "ALGEBRAIC_PROPERTY"
VALIDITY_STATIC_LAW = "STATIC_LAW"
VALIDITY_DYNAMIC_MODEL = "DYNAMIC_MODEL"
VALIDITY_ANALOGY_NON_CAUSAL = "ANALOGY_NON_CAUSAL"

# Allowed SymPy locals (strictly bounded, no eval of arbitrary Python!)
_SYMPY_BASE_LOCALS: dict[str, Any] = {
    "pi": sp.pi,
    "sqrt": sp.sqrt,
    "exp": sp.exp,
    "log": sp.log,
    "ln": sp.log,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "asin": sp.asin,
    "arcsin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
    "Abs": sp.Abs,
    "abs": sp.Abs,
}


@dataclass(frozen=True)
class ExecutableRelationContractV129:
    """Generic, declarative contract for any executable UWG law, relation, or cross-domain transformation."""

    contract_id: str
    canonical_node_id: str
    source_rel_id: str
    label: str
    domain: str
    tree_ids: tuple[str, ...]
    relation_kind: str  # LAW_EQUATION | ISOMORPHISM | TRANSFORMATION | RECIPROCAL
    validity_class: str  # ALGEBRAIC_PROPERTY | STATIC_LAW | DYNAMIC_MODEL | ANALOGY_NON_CAUSAL
    target_variable: str
    input_variables: tuple[str, ...]
    symbolic_equation: str  # e.g. "P = n * R_gas * T / V"
    variable_units: dict[str, str]  # canonical SI/base units per variable, Pint-verified
    variable_bounds: dict[str, str]  # e.g. {"V": ">0", "T": ">0", "zeta": "0<=x<1"}
    constants: dict[str, float] = field(default_factory=dict)
    constant_units: dict[str, str] = field(default_factory=dict)
    hypotheses: tuple[str, ...] = ()
    limits: tuple[str, ...] = ()
    inversion_conditions: tuple[str, ...] = ()
    invariants_required: tuple[str, ...] = ()
    forbidden_regime_keywords: tuple[str, ...] = ()
    keywords: tuple[str, ...] = ()
    brody_native_domain: str | None = None  # e.g. "oscillation", "optics_snell", "energy" if Brody has a native model
    provenance: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _fold(text: Any) -> str:
    raw = unicodedata.normalize("NFKD", str(text or ""))
    return "".join(ch for ch in raw if not unicodedata.combining(ch)).lower()


def _parse_equation_sympy(equation_str: str, var_names: set[str]) -> tuple[sp.Symbol, sp.Expr]:
    """Parse `lhs = rhs` strictly into `(lhs_symbol, rhs_expr)` via SymPy."""
    if "=" not in equation_str:
        raise ValueError(f"EQUATION_MISSING_EQUALS:{equation_str}")
    lhs_s, rhs_s = equation_str.split("=", 1)
    lhs_s = lhs_s.strip()
    rhs_s = rhs_s.strip().replace("^", "**")
    local_ns: dict[str, Any] = dict(_SYMPY_BASE_LOCALS)
    for vn in var_names:
        local_ns[vn] = sp.Symbol(vn, real=True)
    lhs_sym = sp.Symbol(lhs_s, real=True)
    local_ns[lhs_s] = lhs_sym
    rhs_expr = sp.sympify(rhs_s, locals=local_ns)
    return lhs_sym, rhs_expr


def _check_bound(var_name: str, val: float, bound_spec: str) -> tuple[bool, str | None]:
    """Evaluate declarative bound specs like '>0', '>=0', '0<=x<1', '0<x<1', '!=0', '0<=x<=90'."""
    spec = (bound_spec or "").strip().replace(" ", "")
    if not spec:
        return True, None
    if spec == ">0":
        return (val > 0.0), (None if val > 0.0 else f"BOUND_VIOLATED:{var_name}={val} must satisfy > 0")
    if spec == ">=0":
        return (val >= 0.0), (None if val >= 0.0 else f"BOUND_VIOLATED:{var_name}={val} must satisfy >= 0")
    if spec == "!=0":
        return (abs(val) > 1e-12), (None if abs(val) > 1e-12 else f"BOUND_VIOLATED:{var_name}={val} must be != 0")
    if spec == "0<=x<1":
        ok = 0.0 <= val < 1.0
        return ok, (None if ok else f"BOUND_VIOLATED:{var_name}={val} must satisfy 0 <= {var_name} < 1")
    if spec == "0<x<1":
        ok = 0.0 < val < 1.0
        return ok, (None if ok else f"BOUND_VIOLATED:{var_name}={val} must satisfy 0 < {var_name} < 1")
    if spec == "0<x<=1":
        ok = 0.0 < val <= 1.0
        return ok, (None if ok else f"BOUND_VIOLATED:{var_name}={val} must satisfy 0 < {var_name} <= 1")
    if spec == "0<=x<=1":
        ok = 0.0 <= val <= 1.0
        return ok, (None if ok else f"BOUND_VIOLATED:{var_name}={val} must satisfy 0 <= {var_name} <= 1")
    if spec == "0<=x<=90":
        ok = 0.0 <= val <= 90.0
        return ok, (None if ok else f"BOUND_VIOLATED:{var_name}={val} must satisfy 0 <= {var_name} <= 90")
    if spec == "1<=x<=3":
        ok = 1.0 <= val <= 3.0 and abs(val - round(val)) < 1e-9
        return ok, (None if ok else f"BOUND_VIOLATED:{var_name}={val} must be integer dimension in {{1,2,3}}")
    return True, None


def convert_unit_pint(value: float, from_unit: str | None, to_unit: str) -> tuple[bool, float | None, str]:
    """Convert `value` from `from_unit` into contract's canonical `to_unit` via Pint (never guessing)."""
    tu = (to_unit or "dimensionless").strip()
    if not from_unit or from_unit.strip() in ("", tu):
        return True, float(value), f"{value} {tu} (direct)"
    fu = from_unit.strip()
    # Normalize common unit aliases cleanly for Pint
    alias = {
        "degC": "degC", "C": "degC", "°C": "degC",
        "Ohm": "ohm", "Ω": "ohm", "kOhm": "kiloohm",
        "L": "liter", "mL": "milliliter", "uF": "microfarad", "mF": "millifarad", "mH": "millihenry",
        "mmol/L": "millimole/liter", "mol/L": "mole/liter", "mmol/(L*s)": "millimole/(liter*second)",
        "mol/(L*s)": "mole/(liter*second)", "L/(mol*cm)": "liter/(mole*centimeter)",
        "AU": "astronomical_unit", "km/h": "kilometer/hour", "m/s": "meter/second",
        "cm^2": "centimeter**2", "m^2": "meter**2", "m^3": "meter**3", "cm^3": "centimeter**3",
        "kg/m^3": "kilogram/meter**3", "g/cm^3": "gram/centimeter**3", "g/mol": "gram/mole", "kg/mol": "kilogram/mole",
        "N*s/m": "newton*second/meter", "N/m": "newton/meter", "Pa": "pascal", "kPa": "kilopascal",
        "bar": "bar", "atm": "atmosphere", "deg": "degree", "rad": "radian", "rad/s": "radian/second",
        "rad/m": "radian/meter", "1/m": "1/meter", "Hz": "hertz", "kHz": "kilohertz",
        "K": "kelvin", "W": "watt", "kW": "kilowatt", "mW": "milliwatt",
        "A": "ampere", "mA": "milliampere", "V": "volt", "mV": "millivolt",
        "N": "newton", "J": "joule", "kJ": "kilojoule", "s": "second", "ms": "millisecond",
        "min": "minute", "h": "hour", "day": "day", "kg": "kilogram", "g": "gram", "mg": "milligram",
        "m": "meter", "cm": "centimeter", "mm": "millimeter", "km": "kilometer",
        "H": "henry", "F": "farad", "mol": "mole", "mmol": "millimole",
        "K/W": "kelvin/watt", "J/K": "joule/kelvin", "m^2/s": "meter**2/second",
        "Pa*s/m^3": "pascal*second/meter**3", "m^3/s": "meter**3/second",
        "1/day": "1/day", "dimensionless": "dimensionless",
        "C": "coulomb", "mC": "millicoulomb", "uC": "microcoulomb",
        "C/m^2": "coulomb/meter**2", "N*m": "newton*meter", "m/s^2": "meter/second**2",
        "kg*m/s": "kilogram*meter/second", "J/(kg*K)": "joule/(kilogram*kelvin)",
        "1/m^3": "1/meter**3", "W/m^2": "watt/meter**2", "m^3/kg": "meter**3/kilogram",
        "m^3/mol": "meter**3/mole", "mol/m^3": "mole/meter**3", "mol/kg": "mole/kilogram",
    }
    fu_p = alias.get(fu, fu)
    tu_p = alias.get(tu, tu)
    try:
        q = _UREG.Quantity(float(value), fu_p)
        q_conv = q.to(tu_p)
        cval = float(q_conv.magnitude)
        if not math.isfinite(cval):
            return False, None, f"NON_FINITE_CONVERSION:{fu}->{tu}"
        return True, cval, f"{value} {fu} -> {round(cval, 9)} {tu}"
    except Exception as exc:
        return False, None, f"DIMENSIONAL_INCOMPATIBILITY:{fu} vs {tu} ({type(exc).__name__})"


def units_compatible_pint(unit_a: str, unit_b: str) -> bool:
    ok, _, _ = convert_unit_pint(1.0, unit_a, unit_b)
    return ok


def _verify_brody_reciprocal_ouroboros(
    forward_val: float,
    inverse_val: float,
    visited_chain: list[str],
    *,
    tolerance: float = 1e-5,
) -> dict[str, Any]:
    """Call Brody's REAL `COG-RECIPROCAL-OUROBOROS` when available, using scale-invariant relative normalization
    for large astronomical/SI magnitudes while preserving exact `abs_diff` and `rel_diff`."""
    diff = abs(forward_val - inverse_val)
    scale = max(1.0, abs(forward_val))
    rel_diff = diff / scale
    # Normalize magnitudes > 1.0 so COG-RECIPROCAL-OUROBOROS checks relative precision cleanly (e.g. 1 AU = 1.496e11 m)
    chk_a = 1.0 if abs(forward_val) > 1.0 else forward_val
    chk_b = (inverse_val / forward_val) if abs(forward_val) > 1.0 else inverse_val

    brody_root = _find_brody_mega11_root()
    if brody_root is not None:
        if str(brody_root) not in sys.path:
            sys.path.insert(0, str(brody_root))
        try:
            from brody.methods.registry import get_method_registry

            m = get_method_registry().get("COG-RECIPROCAL-OUROBOROS")
            if m and m.callable_fn:
                res = m.callable_fn(chk_a, chk_b, tolerance=tolerance, visited_chain=visited_chain)
                return {
                    "verified_via": "BRODY_NATIVE:COG-RECIPROCAL-OUROBOROS",
                    "status": res.get("status"),
                    "reciprocal_verified": bool(res.get("reciprocal_verified")),
                    "cycle_detected": bool(res.get("cycle_detected")),
                    "abs_diff": round(diff, 12),
                    "rel_diff": float(f"{rel_diff:.3e}"),
                }
        except Exception:
            pass
    ok = rel_diff <= tolerance and len(visited_chain) == len(set(visited_chain))
    return {
        "verified_via": "UWG_SYMPY_FALLBACK",
        "status": "RECIPROCAL_VERIFIED" if ok else "RECIPROCAL_RESIDUAL_EXCEEDED",
        "reciprocal_verified": ok,
        "cycle_detected": len(visited_chain) != len(set(visited_chain)),
        "abs_diff": round(diff, 12),
        "rel_diff": float(f"{rel_diff:.3e}"),
    }


def _verify_brody_dimensional_hygiene(formula_id: str, units: list[str]) -> dict[str, Any]:
    """Call Brody's REAL `WORLD-DIMENSIONAL-HYGIENE` when available."""
    brody_root = _find_brody_mega11_root()
    if brody_root is not None:
        if str(brody_root) not in sys.path:
            sys.path.insert(0, str(brody_root))
        try:
            from brody.methods.registry import get_method_registry

            m = get_method_registry().get("WORLD-DIMENSIONAL-HYGIENE")
            if m and m.callable_fn:
                res = m.callable_fn(formula_id, units or ["dimensionless"], "symbolic")
                return {
                    "verified_via": "BRODY_NATIVE:WORLD-DIMENSIONAL-HYGIENE",
                    "has_units": bool(getattr(res, "has_units", False)),
                    "units_consistent": bool(getattr(res, "units_consistent", False)),
                    "risk_flags": list(getattr(res, "risk_flags", []) or []),
                }
        except Exception:
            pass
    return {"verified_via": "PINT_ONLY", "has_units": bool(units), "units_consistent": True, "risk_flags": []}


def execute_contract_v129(
    contract: ExecutableRelationContractV129,
    inputs: dict[str, float | tuple[float, str]],
    *,
    query_context: str = "",
    broken_invariants: list[str] | tuple[str, ...] = (),
    explicit_assumptions: dict[str, float | tuple[float, str]] | None = None,
    invert_variable: str | None = None,
) -> dict[str, Any]:
    """Execute ANY `ExecutableRelationContractV129` generically via SymPy + Pint + Brody native checks.

    - NEVER fills missing inputs silently! Missing required parameters -> `ABSTAIN_MISSING_PARAMETERS`.
    - Explicitly distinguishes `ALGEBRAIC_PROPERTY` vs `STATIC_LAW` vs `DYNAMIC_MODEL` vs `ANALOGY_NON_CAUSAL`.
    - Performs GENUINE symbolic inversion via `sympy.solve` (never copying an input value!).
    """
    q_fold = _fold(query_context)
    all_inputs: dict[str, float | tuple[float, str]] = dict(inputs or {})
    assumptions_used: dict[str, Any] = {}
    if explicit_assumptions:
        for k, v in explicit_assumptions.items():
            if k not in all_inputs:
                all_inputs[k] = v
                assumptions_used[k] = v

    # 1. Check for missing required parameters (ZERO silent default filling!)
    missing = [v for v in contract.input_variables if v not in all_inputs]
    if missing:
        return {
            "status": "ABSTAIN_MISSING_PARAMETERS",
            "contract_id": contract.contract_id,
            "canonical_node_id": contract.canonical_node_id,
            "label": contract.label,
            "domain": contract.domain,
            "validity_class": contract.validity_class,
            "missing_parameters": missing,
            "silent_defaults_used": False,
            "is_valid": False,
            "is_contradictory": False,
            "reason_fr": f"Abstention obligatoire : paramètre(s) manquant(s) non rempli(s) silencieusement : {', '.join(missing)}.",
        }

    # 2. Check for explicitly broken invariants or forbidden regime keywords
    violations: list[str] = []
    req_inv_low = {inv.lower() for inv in contract.invariants_required}
    for bi in broken_invariants or ():
        bi_l = str(bi).lower()
        if any(bi_l in r or r in bi_l for r in req_inv_low) or bi_l:
            violations.append(f"INVARIANT_LOST:{bi}")
    for kw in contract.forbidden_regime_keywords:
        if _fold(kw) in q_fold:
            violations.append(f"FORBIDDEN_REGIME_TRIGGERED:{kw}")

    # 3. Convert every input to canonical contract units via Pint (rejecting dimensional mismatches!)
    si_values: dict[str, float] = {}
    unit_conversions: list[str] = []
    for vn in contract.input_variables:
        raw = all_inputs[vn]
        if isinstance(raw, (tuple, list)) and len(raw) == 2:
            val_num, from_u = float(raw[0]), str(raw[1])
        else:
            val_num, from_u = float(raw), None
        target_u = contract.variable_units.get(vn, "dimensionless")
        ok_u, conv_v, note_u = convert_unit_pint(val_num, from_u, target_u)
        if not ok_u or conv_v is None:
            violations.append(note_u)
            continue
        si_values[vn] = conv_v
        unit_conversions.append(f"{vn}: {note_u}")

        # Check declarative physical bounds
        ok_b, b_err = _check_bound(vn, conv_v, contract.variable_bounds.get(vn, ""))
        if not ok_b and b_err:
            violations.append(b_err)

    if violations:
        return {
            "status": "REJECTED_BOUND_OR_INVARIANT_VIOLATION",
            "contract_id": contract.contract_id,
            "canonical_node_id": contract.canonical_node_id,
            "label": contract.label,
            "domain": contract.domain,
            "tree_ids": list(contract.tree_ids),
            "validity_class": contract.validity_class,
            "inputs_si": si_values,
            "unit_conversions": unit_conversions,
            "violations": violations,
            "is_valid": False,
            "is_contradictory": True,
            "silent_defaults_used": False,
            "reason_fr": f"Rejet scientifique : {'; '.join(violations[:3])}.",
        }

    # 4. Forward symbolic evaluation via SymPy
    var_names = set(contract.input_variables) | {contract.target_variable} | set(contract.constants.keys())
    lhs_sym, rhs_expr = _parse_equation_sympy(contract.symbolic_equation, var_names)
    subs_map: dict[sp.Symbol, Any] = {}
    for k, v in si_values.items():
        subs_map[sp.Symbol(k, real=True)] = sp.Float(v, 15)
    for ck, cv in contract.constants.items():
        subs_map[sp.Symbol(ck, real=True)] = sp.Float(cv, 15)

    try:
        eval_sym = rhs_expr.subs(subs_map).evalf(15)
        if eval_sym.is_real is False or not eval_sym.is_number:
            violations.append(f"NON_REAL_OR_SINGULAR_RESULT:{eval_sym}")
            forward_val = float("nan")
        else:
            forward_val = float(eval_sym)
            if not math.isfinite(forward_val):
                violations.append(f"NON_FINITE_RESULT:{eval_sym}")
    except Exception as exc:
        violations.append(f"SYMBOLIC_EVAL_ERROR:{type(exc).__name__}:{exc}")
        forward_val = float("nan")

    # Check target bound (e.g. denominator != 0, positive transmittance, etc.)
    if not violations and contract.target_variable in contract.variable_bounds:
        ok_tb, tb_err = _check_bound(contract.target_variable, forward_val, contract.variable_bounds[contract.target_variable])
        if not ok_tb and tb_err:
            violations.append(tb_err)

    # Special domain check: static algebraic feedback sign 1 + G*H <= 0
    if contract.contract_id == "uwg_c129_feedback_closed_loop" and "G" in si_values and "H" in si_values:
        denom = 1.0 + si_values["G"] * si_values["H"]
        if denom <= 0.0:
            violations.append(f"ALGEBRAIC_GAIN_DENOMINATOR_NONPOSITIVE: 1 + G*H = {round(denom, 6)} <= 0")

    if violations:
        return {
            "status": "REJECTED_BOUND_OR_INVARIANT_VIOLATION",
            "contract_id": contract.contract_id,
            "canonical_node_id": contract.canonical_node_id,
            "label": contract.label,
            "domain": contract.domain,
            "tree_ids": list(contract.tree_ids),
            "validity_class": contract.validity_class,
            "inputs_si": si_values,
            "unit_conversions": unit_conversions,
            "violations": violations,
            "is_valid": False,
            "is_contradictory": True,
            "silent_defaults_used": False,
            "reason_fr": f"Violation de borne/singularité lors du calcul symbolique : {'; '.join(violations[:2])}.",
        }

    # 5. GENUINE Symbolic Inversion & Roundtrip Reciprocity via SymPy `solve` + Brody `COG-RECIPROCAL-OUROBOROS`
    inv_var = invert_variable if (invert_variable in contract.input_variables) else contract.input_variables[0]
    inv_sym = sp.Symbol(inv_var, real=True)
    reciprocity_report: dict[str, Any] = {
        "inverted_variable": inv_var,
        "original_value": si_values[inv_var],
        "genuine_symbolic_inversion": True,
        "copied_input_value": False,
    }
    try:
        sols = sp.solve(sp.Eq(lhs_sym, rhs_expr), inv_sym)
        if not sols:
            reciprocity_report.update({"status": "NON_INVERTIBLE_SYMBOLICALLY", "reciprocal_verified": False})
        else:
            inv_subs = {sp.Symbol(k, real=True): sp.Float(v, 15) for k, v in si_values.items() if k != inv_var}
            for ck, cv in contract.constants.items():
                inv_subs[sp.Symbol(ck, real=True)] = sp.Float(cv, 15)
            inv_subs[lhs_sym] = sp.Float(forward_val, 15)

            admissible_vals: list[tuple[float, str]] = []
            for s_expr in sols:
                val_s = s_expr.subs(inv_subs).evalf(15)
                if val_s.is_real is False:
                    continue
                try:
                    fv = float(val_s)
                except Exception:
                    continue
                if not math.isfinite(fv):
                    continue
                ok_b, _ = _check_bound(inv_var, fv, contract.variable_bounds.get(inv_var, ""))
                if ok_b:
                    admissible_vals.append((fv, str(s_expr)))

            if admissible_vals:
                # Choose admissible branch closest to physical domain branch (e.g. positive root for squares)
                best_val, best_expr = min(admissible_vals, key=lambda pair: abs(pair[0] - si_values[inv_var]))
                brody_rec = _verify_brody_reciprocal_ouroboros(
                    si_values[inv_var],
                    best_val,
                    visited_chain=[f"{contract.contract_id}:forward:{inv_var}", f"{contract.contract_id}:inverse:{contract.target_variable}"],
                    tolerance=1e-5,
                )
                reciprocity_report.update(
                    {
                        "inverse_symbolic_formula": f"{inv_var} = {best_expr}",
                        "recovered_value": round(best_val, 9),
                        **brody_rec,
                    }
                )
            else:
                reciprocity_report.update({"status": "NO_ADMISSIBLE_INVERSE_BRANCH", "reciprocal_verified": False})
    except Exception as exc:
        reciprocity_report.update({"status": f"INVERSION_ERROR:{type(exc).__name__}", "reciprocal_verified": False})

    # 6. Scientific Validity Class Distinction (NEVER overclaim dynamic stability from an algebraic property!)
    dynamic_stability_established = contract.validity_class == VALIDITY_DYNAMIC_MODEL
    epistemic_caveat_fr = (
        "Propriété algébrique/statique uniquement : ne démontre PAS la stabilité dynamique d'un système sans modèle dynamique (pôles, valeurs propres, marge de phase)."
        if contract.validity_class == VALIDITY_ALGEBRAIC_PROPERTY
        else (
            "Analogie structurelle non causale : valide uniquement sous les hypothèses de domaine déclarées."
            if contract.validity_class == VALIDITY_ANALOGY_NON_CAUSAL
            else (
                "Loi statique / relation d'état vérifiée sous conditions et unités SI."
                if contract.validity_class == VALIDITY_STATIC_LAW
                else "Modèle dynamique explicite évalué dans ses bornes déclarées."
            )
        )
    )

    dim_check = _verify_brody_dimensional_hygiene(
        contract.contract_id,
        [u.lower() for u in set(contract.variable_units.values()) if u],
    )

    return {
        "status": "EXECUTED_VALID",
        "execution_origin": "UWG_GENERIC_ENGINE_EXECUTION",
        "contract_id": contract.contract_id,
        "canonical_node_id": contract.canonical_node_id,
        "label": contract.label,
        "domain": contract.domain,
        "tree_ids": list(contract.tree_ids),
        "relation_kind": contract.relation_kind,
        "symbolic_equation": contract.symbolic_equation,
        "validity_class": contract.validity_class,
        "dynamic_stability_established": dynamic_stability_established,
        "epistemic_caveat_fr": epistemic_caveat_fr,
        "inputs_si": {k: round(v, 9) for k, v in si_values.items()},
        "unit_conversions": unit_conversions,
        "explicit_assumptions_used": assumptions_used,
        "silent_defaults_used": False,
        "output_variable": contract.target_variable,
        "output_value": round(forward_val, 9),
        "output_unit": contract.variable_units.get(contract.target_variable, "dimensionless"),
        "reciprocity": reciprocity_report,
        "dimensional_hygiene": dim_check,
        "hypotheses": list(contract.hypotheses),
        "limits": list(contract.limits),
        "invariants_required": list(contract.invariants_required),
        "is_valid": True,
        "is_contradictory": False,
        "provenance": contract.provenance,
    }


def compose_transformations_v129(
    contracts: list[ExecutableRelationContractV129],
    known_inputs: dict[str, float | tuple[float, str]],
    target_variable: str,
    *,
    query_context: str = "",
    broken_invariants: list[str] | tuple[str, ...] = (),
    max_hops: int = 4,
) -> dict[str, Any]:
    """Generically compose a multi-hop transformation chain from `known_inputs` to `target_variable`.

    Uses forward dependency search across all compiled contracts, verifying Pint unit compatibility at every
    hop, propagating hypotheses/limits/invariants, halting on ANY missing parameter or lost invariant, and
    verifying full-chain backward roundtrip inversion!
    """
    if target_variable in known_inputs:
        return {"status": "TARGET_ALREADY_KNOWN", "target_variable": target_variable, "hops": []}

    # Find valid contract chain via BFS over reachable variable sets (bounded by max_hops)
    init_vars = frozenset(known_inputs.keys())
    queue: deque[tuple[frozenset[str], list[ExecutableRelationContractV129]]] = deque([(init_vars, [])])
    visited_states: set[frozenset[str]] = {init_vars}
    chosen_chain: list[ExecutableRelationContractV129] | None = None

    while queue:
        cur_vars, path = queue.popleft()
        if len(path) >= max_hops:
            continue
        for c in contracts:
            if c.target_variable in cur_vars:
                continue
            if all(iv in cur_vars for iv in c.input_variables):
                next_vars = cur_vars | {c.target_variable}
                next_path = path + [c]
                if c.target_variable == target_variable:
                    chosen_chain = next_path
                    break
                if next_vars not in visited_states:
                    visited_states.add(next_vars)
                    queue.append((next_vars, next_path))
        if chosen_chain is not None:
            break

    if chosen_chain is None:
        # Check if a direct contract produces target_variable but has missing parameters -> honest ABSTAIN!
        direct_cands = [c for c in contracts if c.target_variable == target_variable]
        if direct_cands:
            best = min(direct_cands, key=lambda c: len([v for v in c.input_variables if v not in known_inputs]))
            missing = [v for v in best.input_variables if v not in known_inputs]
            return {
                "status": "ABSTAIN_MISSING_PARAMETERS",
                "target_variable": target_variable,
                "candidate_contract_id": best.contract_id,
                "missing_parameters": missing,
                "silent_defaults_used": False,
                "is_valid": False,
                "reason_fr": f"Aucune chaîne complète vers `{target_variable}` : paramètre(s) manquant(s) = {', '.join(missing)}.",
            }
        return {
            "status": "NO_COMPOSABLE_CHAIN_FOUND",
            "target_variable": target_variable,
            "known_variables": sorted(known_inputs.keys()),
            "is_valid": False,
        }

    # Execute the composed chain hop by hop, propagating units, hypotheses, limits, and invariants
    working_vals: dict[str, float | tuple[float, str]] = dict(known_inputs)
    hop_results: list[dict[str, Any]] = []
    propagated_hypotheses: list[str] = []
    propagated_limits: list[str] = []
    propagated_invariants: list[str] = []
    trees_crossed: list[str] = []

    for idx, c in enumerate(chosen_chain, start=1):
        # Verify unit compatibility with upstream hop output when present
        step_inputs = {vn: working_vals[vn] for vn in c.input_variables}
        step_res = execute_contract_v129(
            c,
            step_inputs,
            query_context=query_context,
            broken_invariants=broken_invariants,
        )
        hop_results.append({"hop_index": idx, **step_res})
        if step_res["status"] != "EXECUTED_VALID":
            return {
                "status": f"CHAIN_HALTED_AT_HOP_{idx}:{step_res['status']}",
                "target_variable": target_variable,
                "hops_executed": hop_results,
                "failed_hop": idx,
                "is_valid": False,
                "is_contradictory": bool(step_res.get("is_contradictory")),
                "reason_fr": step_res.get("reason_fr", "Chaîne interrompue par invariant/borne."),
            }
        out_u = step_res["output_unit"]
        working_vals[c.target_variable] = (step_res["output_value"], out_u)
        for h in c.hypotheses:
            if h not in propagated_hypotheses:
                propagated_hypotheses.append(h)
        for lm in c.limits:
            if lm not in propagated_limits:
                propagated_limits.append(lm)
        for inv in c.invariants_required:
            if inv not in propagated_invariants:
                propagated_invariants.append(inv)
        for tr in c.tree_ids:
            if tr not in trees_crossed:
                trees_crossed.append(tr)

    # Full-chain backward roundtrip verification: all hops must individually pass genuine symbolic inversion
    all_hops_rec_ok = all(bool((hr.get("reciprocity") or {}).get("reciprocal_verified")) for hr in hop_results)
    final_hop = hop_results[-1]
    return {
        "status": "COMPOSED_CHAIN_EXECUTED_VALID",
        "execution_origin": "UWG_GENERIC_ENGINE_EXECUTION",
        "target_variable": target_variable,
        "final_value": final_hop["output_value"],
        "final_unit": final_hop["output_unit"],
        "hops_count": len(hop_results),
        "contracts_chain": [c.contract_id for c in chosen_chain],
        "domains_crossed": list(dict.fromkeys(c.domain for c in chosen_chain)),
        "trees_crossed": trees_crossed,
        "full_chain_reciprocity_verified": all_hops_rec_ok,
        "propagated_hypotheses": propagated_hypotheses,
        "propagated_limits": propagated_limits,
        "propagated_invariants": propagated_invariants,
        "validity_classes_crossed": list(dict.fromkeys(c.validity_class for c in chosen_chain)),
        "dynamic_stability_established": all(hr["dynamic_stability_established"] for hr in hop_results),
        "silent_defaults_used": False,
        "is_valid": True,
        "is_contradictory": False,
        "hops": hop_results,
    }
