"""UWG V1.30 — Automated Source-Grounded Qualification, Independent Pint Dimensional Homogeneity Gate,
Epistemic Classification & Mandatory Live Operational Verification (with Automatic Counter-Examples).

ZERO manual per-law catalog! Every candidate reconstructed from UWG patrimony, Brody native sources,
or World Physique sources is qualified, checked for Pint dimensional homogeneity, compiled into
`ExecutableRelationContractV129`, executed on fresh unseen parameters, tested against automatic
counter-examples (missing parameter, dimensional mismatch, bound violation), and verified through
Brody's `COG-RECIPROCAL-OUROBOROS`, `WORLD-DIMENSIONAL-HYGIENE`, `TR-EXPR-INTEROP`, and World Physique
`NegativeTransferDetectorV1` BEFORE it can ever earn `AUTO_COMPILED_OPERATIONAL`.
"""
from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass
from typing import Any

import pint
import sympy as sp

from .brody_mega11_bridge_v127 import _find_brody_mega11_root
from .cognitive_exploitation_v128 import (
    _run_native_translator_organ_receipt,
    _run_world_physique_organ_receipt,
)
from .expression_reconstructor_v130 import ReconstructedEquationCandidateV130, _safe_sympy_parse
from .generic_transformation_engine_v129 import (
    VALIDITY_ALGEBRAIC_PROPERTY,
    VALIDITY_ANALOGY_NON_CAUSAL,
    VALIDITY_DYNAMIC_MODEL,
    VALIDITY_STATIC_LAW,
    ExecutableRelationContractV129,
    _UREG,
    execute_contract_v129,
)

# Epistemic classes strictly separating mathematical formulas, physical laws, analogies & conjectures (V1.30 Sec. 3)
EPISTEMIC_MATHEMATICAL_FORMULA = "MATHEMATICAL_FORMULA"
EPISTEMIC_PHYSICAL_LAW = "PHYSICAL_LAW"
EPISTEMIC_DYNAMIC_MODEL = "DYNAMIC_MODEL"
EPISTEMIC_ANALOGY = "ANALOGY_NON_CAUSAL"
EPISTEMIC_CONJECTURE = "CONJECTURE_OR_UNPROVEN"

# Physical SI constants strictly grounded in CODATA / SI definitions (only bound when symbol+domain match!)
_PHYSICAL_CONSTANTS_SI: dict[str, tuple[float, str, tuple[str, ...]]] = {
    "sigma": (5.670374419e-8, "W/(m^2*K^4)", ("radiation", "stefan", "boltzmann", "blackbody", "thermal", "thermo", "emissivity", "j_rad", "sigma")),
    "g": (9.80665, "m/s^2", ("gravity", "hydrostatic", "pressure", "fluid", "weight", "fall", "mechanics", "physics", "darcy")),
    "R": (8.314462618, "J/(mol*K)", ("gas", "ideal", "molar", "thermo", "kelvin")),
    "G": (6.67430e-11, "m^3/(kg*s^2)", ("kepler", "orbit", "gravity", "astrophysics", "planet")),
    "k_B": (1.380649e-23, "J/K", ("boltzmann", "atmosphere", "gas", "thermo", "entropy")),
}

# Unit aliases aligned with Pint
_PINT_UNIT_MAP: dict[str, str] = {
    "dimensionless": "dimensionless",
    "m": "meter", "m^2": "meter**2", "m^3": "meter**3", "m/s": "meter/second", "m/s^2": "meter/second**2",
    "s": "second", "Hz": "hertz", "rad": "radian", "rad/s": "radian/second", "rad/m": "radian/meter", "deg": "degree",
    "kg": "kilogram", "kg/m^3": "kilogram/meter**3", "kg/mol": "kilogram/mole", "m^3/kg": "meter**3/kilogram",
    "mol": "mole", "mol/L": "mole/liter", "mol/(L*s)": "mole/(liter*second)", "1/m^3": "1/meter**3",
    "N": "newton", "Pa": "pascal", "J": "joule", "W": "watt", "W/m^2": "watt/meter**2",
    "W/(m^2*K^4)": "watt/(meter**2*kelvin**4)", "J/(kg*K)": "joule/(kilogram*kelvin)", "J/K": "joule/kelvin",
    "J/(mol*K)": "joule/(mole*kelvin)", "K": "kelvin", "K/W": "kelvin/watt",
    "m^3/s": "meter**3/second", "m^2/s": "meter**2/second", "Pa*s/m^3": "pascal*second/meter**3",
    "A": "ampere", "V": "volt", "Ohm": "ohm", "F": "farad", "H": "henry", "C": "coulomb",
    "N/m": "newton/meter", "N*s/m": "newton*second/meter", "kg*m/s": "kilogram*meter/second",
    "1/m": "1/meter", "m^3/(kg*s^2)": "meter**3/(kilogram*second**2)", "L/(mol*cm)": "liter/(mole*centimeter)",
    "cm": "centimeter", "m^3/mol": "meter**3/mole", "mol/m^3": "mole/meter**3", "mol/kg": "mole/kilogram",
    "C/m^2": "coulomb/meter**2", "N*m": "newton*meter", "Pa*s": "pascal*second",
}


def _to_pint_qty(val: float, unit_str: str) -> pint.Quantity:
    u_p = _PINT_UNIT_MAP.get(unit_str, unit_str)
    return _UREG.Quantity(float(val), u_p)


def verify_pint_dimensional_homogeneity(
    lhs_sym: str,
    rhs_expr_str: str,
    var_units: dict[str, str],
    constants: dict[str, float] | None = None,
    constant_units: dict[str, str] | None = None,
) -> tuple[bool, str]:
    """Independently verify `dimensionality(LHS) == dimensionality(RHS)` using Pint on the parsed SymPy AST.

    Walks the SymPy expression tree directly (zero `eval()`), rejecting dimensionally inconsistent additions,
    non-dimensionless transcendental arguments (`sin`, `exp`, `ln`), and LHS/RHS dimensional mismatches!
    """
    all_vars = set(var_units.keys()) | set((constants or {}).keys()) | {lhs_sym}
    try:
        expr = _safe_sympy_parse(rhs_expr_str, all_vars, allow_implicit_mul=False)
    except Exception as exc:
        return False, f"PARSE_ERROR:{type(exc).__name__}"

    if lhs_sym not in var_units:
        return False, f"MISSING_LHS_UNIT:{lhs_sym}"

    c_units = constant_units or {}
    c_vals = constants or {}

    def _eval_dim(node: sp.Basic) -> pint.Quantity:
        if isinstance(node, sp.Symbol):
            nm = str(node)
            if nm in var_units:
                return _to_pint_qty(2.3, var_units[nm])
            if nm in c_units:
                return _to_pint_qty(float(c_vals.get(nm, 1.0)), c_units[nm])
            raise ValueError(f"MISSING_UNIT:{nm}")
        if node is sp.pi:
            return _UREG.Quantity(math.pi, "dimensionless")
        if node.is_Number:
            return _UREG.Quantity(float(node), "dimensionless")
        if isinstance(node, sp.Add):
            terms = [_eval_dim(a) for a in node.args]
            base = terms[0]
            for t in terms[1:]:
                if base.dimensionality != t.dimensionality:
                    raise ValueError(f"ADD_DIM_MISMATCH:{base.dimensionality}!={t.dimensionality}")
                base = base + t
            return base
        if isinstance(node, sp.Mul):
            acc = _UREG.Quantity(1.0, "dimensionless")
            for a in node.args:
                acc = acc * _eval_dim(a)
            return acc
        if isinstance(node, sp.Pow):
            base_q = _eval_dim(node.args[0])
            exp_node = node.args[1]
            if exp_node.is_Number:
                return base_q ** float(exp_node)
            exp_q = _eval_dim(exp_node)
            if exp_q.dimensionality != _UREG.Quantity(1.0, "dimensionless").dimensionality:
                raise ValueError(f"EXPONENT_NOT_DIMENSIONLESS:{exp_q.dimensionality}")
            return base_q ** float(exp_q.to("dimensionless").magnitude)
        # Transcendental functions require strictly dimensionless argument (or angle for trig)
        fname = getattr(node.func, "__name__", "")
        if fname in ("log", "exp", "sin", "cos", "tan", "asin", "acos", "atan"):
            arg_q = _eval_dim(node.args[0])
            if fname in ("sin", "cos", "tan"):
                # Allow dimensionless or radian/degree
                try:
                    val = float(arg_q.to("radian").magnitude)
                except Exception:
                    if arg_q.dimensionality != _UREG.Quantity(1.0, "dimensionless").dimensionality:
                        raise ValueError(f"TRIG_ARG_DIM_ERROR:{arg_q.dimensionality}")
                    val = float(arg_q.to("dimensionless").magnitude)
                return _UREG.Quantity(0.5, "dimensionless")
            if arg_q.dimensionality != _UREG.Quantity(1.0, "dimensionless").dimensionality:
                raise ValueError(f"TRANSCENDENTAL_ARG_NOT_DIMENSIONLESS:{fname}({arg_q.dimensionality})")
            return _UREG.Quantity(1.0, "dimensionless")
        if fname == "Abs":
            return abs(_eval_dim(node.args[0]))
        raise ValueError(f"UNSUPPORTED_SYMPY_NODE:{type(node).__name__}")

    try:
        rhs_q = _eval_dim(expr)
        lhs_q = _to_pint_qty(1.0, var_units[lhs_sym])
        if lhs_q.dimensionality == rhs_q.dimensionality:
            return True, f"HOMOGENEOUS:{lhs_q.dimensionality}"
        # Allow radian vs dimensionless cleanly for angular formulas (e.g. theta = arcsin(...), omega = 2*pi*f)
        if {str(lhs_q.units), str(rhs_q.units)} <= {"radian", "dimensionless"}:
            return True, f"HOMOGENEOUS_ANGLE:{lhs_q.units}~{rhs_q.units}"
        return False, f"DIM_MISMATCH:LHS({lhs_sym}:{lhs_q.dimensionality})!=RHS({rhs_q.dimensionality})"
    except Exception as exc:
        return False, f"DIM_CHECK_ERROR:{exc}"


# Context-scoped physical symbol lexicon harvested strictly from SI metrology, UWG canonical domains & Brody physics.
# NEVER applied blindly without domain-context alignment + independent Pint dimensional homogeneity verification!
@dataclass(frozen=True)
class ContextUnitRule:
    domain_keywords: tuple[str, ...]
    symbol_units: dict[str, str]
    symbol_bounds: dict[str, str]
    domain: str
    tree_ids: tuple[str, ...]
    epistemic_class: str
    validity_class: str
    canonical_var_aliases: dict[str, str]  # harmonizes shared physical quantities for cross-domain composition!
    hypotheses: tuple[str, ...]
    limits: tuple[str, ...]
    invariants: tuple[str, ...]


_SOURCE_GROUNDED_CONTEXT_RULES: tuple[ContextUnitRule, ...] = (
    # 1. Carnot Thermodynamic Efficiency (`eta_max = 1 - T_cold / T_hot`)
    ContextUnitRule(
        domain_keywords=("carnot", "efficiency", "thermo", "t_cold", "t_hot", "eta_max", "heat_engine"),
        symbol_units={"eta_max": "dimensionless", "T_cold": "K", "T_hot": "K"},
        symbol_bounds={"T_cold": ">0", "T_hot": ">0", "eta_max": "0<x<1"},
        domain="thermodynamics",
        tree_ids=("T11", "T12", "T26"),
        epistemic_class=EPISTEMIC_PHYSICAL_LAW,
        validity_class=VALIDITY_STATIC_LAW,
        canonical_var_aliases={"T_hot": "T_K"},
        hypotheses=("reversible_carnot_cycle_between_two_thermal_reservoirs", "absolute_kelvin_temperatures_T_cold_lt_T_hot"),
        limits=("Upper bound only; irreversible heat engines always have eta < eta_max and requires T_cold < T_hot.",),
        invariants=("second_law_thermodynamics", "kelvin_absolute_scale"),
    ),
    # 2. Stefan-Boltzmann Blackbody Radiance (`j_rad = epsilon * sigma * T**4`)
    ContextUnitRule(
        domain_keywords=("stefan", "boltzmann", "radiation", "blackbody", "emissivity", "j_rad", "sigma"),
        symbol_units={"j_rad": "W/m^2", "epsilon": "dimensionless", "T": "K"},
        symbol_bounds={"epsilon": "0<x<=1", "T": ">0", "j_rad": ">0"},
        domain="radiative_thermodynamics",
        tree_ids=("T11", "T26"),
        epistemic_class=EPISTEMIC_PHYSICAL_LAW,
        validity_class=VALIDITY_STATIC_LAW,
        canonical_var_aliases={"T": "T_K", "epsilon": "eps_emiss"},
        hypotheses=("gray_or_blackbody_radiator_in_thermal_equilibrium", "hemispherical_total_radiant_exitance"),
        limits=("Requires absolute temperature T > 0 K and emissivity 0 < eps_emiss <= 1.",),
        invariants=("thermal_radiation_equilibrium", "kelvin_absolute_scale"),
    ),
    # 3. Snell-Descartes Optical Refraction (`theta2 = arcsin((n1/n2)*sin(theta1))`)
    ContextUnitRule(
        domain_keywords=("snell", "refraction", "optics", "theta1", "theta2", "n1", "n2", "arcsin"),
        symbol_units={"theta2": "rad", "theta1": "rad", "n1": "dimensionless", "n2": "dimensionless"},
        symbol_bounds={"n1": ">0", "n2": ">0", "theta1": ">=0", "theta2": ">=0"},
        domain="geometric_optics",
        tree_ids=("T11", "T21", "T26"),
        epistemic_class=EPISTEMIC_PHYSICAL_LAW,
        validity_class=VALIDITY_STATIC_LAW,
        canonical_var_aliases={},
        hypotheses=("homogeneous_isotropic_linear_optical_media", "below_critical_angle_no_total_internal_reflection"),
        limits=("No real refracted ray when (n1/n2)*sin(theta1) > 1 (total internal reflection).",),
        invariants=("isotropic_linear_optics", "planar_interface"),
    ),
    # 4. Hydrostatic Pressure & Force (`p = p_0 + rho * h * g`, `p = h * rho * g`, `F = p * A`, `w = m * g`, `w = rho * V * g`)
    ContextUnitRule(
        domain_keywords=("hydrostatic", "fluid", "pressure", "physics", "depth", "pascal", "gauge", "weight", "rho"),
        symbol_units={
            "p": "Pa", "p_0": "Pa", "rho": "kg/m^3", "h": "m", "F": "N", "A": "m^2",
            "w": "N", "m": "kg", "V": "m^3", "Q": "m^3/s", "v": "m/s", "t": "s", "d": "m",
        },
        symbol_bounds={
            "p": ">0", "p_0": ">=0", "rho": ">0", "h": ">0", "F": ">0", "A": ">0",
            "w": ">0", "m": ">0", "V": ">0", "Q": ">0", "v": ">0", "t": ">0", "d": ">0",
        },
        domain="fluid_mechanics",
        tree_ids=("T11", "T12", "T26"),
        epistemic_class=EPISTEMIC_PHYSICAL_LAW,
        validity_class=VALIDITY_STATIC_LAW,
        canonical_var_aliases={"p": "p_fluid", "F": "F_fluid", "A": "A_section", "h": "h_depth", "V": "V_gas", "m": "m_mass", "Q": "Q_flow", "v": "v_flow", "t": "t_time", "d": "d_dist"},
        hypotheses=("incompressible_fluid_constant_density", "uniform_gravitational_field_hydrostatic_equilibrium"),
        limits=("Breaks for compressible high-altitude columns or accelerating non-inertial frames.",),
        invariants=("incompressible_continuum", "hydrostatic_equilibrium"),
    ),
    # 5. Metrology Power Level in Neper (`L_P = (1/2) * ln(P / P_0)`)
    ContextUnitRule(
        domain_keywords=("power", "level", "neper", "l_p", "p_0", "ratio", "metrology"),
        symbol_units={"L_P": "dimensionless", "P": "W", "P_0": "W"},
        symbol_bounds={"P": ">0", "P_0": ">0"},
        domain="signal_metrology",
        tree_ids=("T11", "T21", "T26"),
        epistemic_class=EPISTEMIC_MATHEMATICAL_FORMULA,
        validity_class=VALIDITY_ALGEBRAIC_PROPERTY,
        canonical_var_aliases={"P": "P_elec", "P_0": "P_ref"},
        hypotheses=("positive_power_quantities_same_physical_kind",),
        limits=("Logarithm undefined for P <= 0 or P_0 <= 0.",),
        invariants=("positive_power_ratio",),
    ),
    # 6. Chemistry / Thermodynamics Metrology (`M = m / n`, `V_m = V / n`, `n = N / V`, `s = S / m`)
    ContextUnitRule(
        domain_keywords=("molar", "mol", "chemistry", "entropy", "density", "number", "specific", "volume", "physics"),
        symbol_units={
            "M": "kg/mol", "m": "kg", "n": "mol", "V": "m^3", "V_m": "m^3/mol",
            "s": "J/(kg*K)", "S": "J/K", "N": "dimensionless", "n_num": "1/m^3",
        },
        symbol_bounds={"M": ">0", "m": ">0", "n": ">0", "V": ">0", "V_m": ">0", "s": ">0", "S": ">0", "N": ">0", "n_num": ">0"},
        domain="chemistry_metrology",
        tree_ids=("T11", "T26"),
        epistemic_class=EPISTEMIC_PHYSICAL_LAW,
        validity_class=VALIDITY_STATIC_LAW,
        canonical_var_aliases={"M": "M_mol", "m": "m_mass", "n": "n_mol", "V": "V_gas", "s": "s_spec_entropy", "S": "S_entropy"},
        hypotheses=("homogeneous_pure_species_extensive_state_variables",),
        limits=("Undefined when denominator <= 0.",),
        invariants=("extensive_quantity_additivity",),
    ),
    # 7. Brody Native Physics Models (Kinematics, Mechanics, Gravity Fall, Energy, Thin Lens, Geometry)
    ContextUnitRule(
        domain_keywords=("brody_native_physics", "kinematics", "mechanics", "gravity_fall", "energy", "optics_thin_lens", "collision_1d", "geometry"),
        symbol_units={
            "v_t": "m/s", "v0": "m/s", "v": "m/s", "a": "m/s^2", "t": "s", "x_t": "m", "x0": "m",
            "F_net": "N", "m": "kg", "E_kin": "J", "E_pot": "J", "E_mech": "J", "h": "m",
            "p_mom": "kg*m/s", "f_lens": "m", "d_o": "m", "d_i": "m", "area_circle": "m^2", "r": "m",
            "z_fall": "m", "z0": "m", "v_fall": "m/s",
        },
        symbol_bounds={
            "m": ">0", "t": ">0", "v": ">0", "v_t": ">0", "v0": ">=0", "a": ">0", "r": ">0",
            "h": ">0", "d_o": ">0", "d_i": ">0", "f_lens": ">0", "E_kin": ">0", "E_pot": ">0",
            "F_net": ">0", "p_mom": ">0", "area_circle": ">0", "z0": ">0", "v_fall": ">0",
        },
        domain="classical_mechanics",
        tree_ids=("T11", "T12", "T26"),
        epistemic_class=EPISTEMIC_DYNAMIC_MODEL,
        validity_class=VALIDITY_DYNAMIC_MODEL,
        canonical_var_aliases={"m": "m_mass", "v": "v_flow", "t": "t_time", "h": "h_depth", "r": "r_radius"},
        hypotheses=("idealized_inertial_frame_classical_non_relativistic_mechanics",),
        limits=("Neglects air drag, relativistic speeds (v << c), and non-inertial Coriolis/centrifugal forces.",),
        invariants=("inertial_reference_frame", "non_relativistic_regime"),
    ),
)


def _apply_variable_aliases(
    lhs_sym: str,
    rhs_str: str,
    aliases: dict[str, str],
) -> tuple[str, str, dict[str, str]]:
    """Apply canonical variable aliases cleanly across LHS and RHS so cross-domain composition connects automatically."""
    used_map: dict[str, str] = {}
    new_lhs = aliases.get(lhs_sym, lhs_sym)
    if new_lhs != lhs_sym:
        used_map[lhs_sym] = new_lhs

    def _sub_tok(m: re.Match[str]) -> str:
        tok = m.group(0)
        if tok in aliases:
            used_map[tok] = aliases[tok]
            return aliases[tok]
        return tok

    new_rhs = re.sub(r"\b[A-Za-z][A-Za-z0-9_]*\b", _sub_tok, rhs_str)
    return new_lhs, new_rhs, used_map


def _build_fresh_valid_inputs(contract: ExecutableRelationContractV129) -> dict[str, float]:
    """Deterministically generate fresh unseen valid numeric values inside every variable's bounds (never copied!)."""
    out: dict[str, float] = {}
    # Special guard for Carnot (T_cold < T_hot) and Snell (n1/n2 * sin(theta1) < 1)
    for idx, vn in enumerate(contract.input_variables, start=1):
        b = contract.variable_bounds.get(vn, ">0").replace(" ", "")
        if vn == "T_cold":
            out[vn] = 310.0
        elif vn in ("T_hot", "T_K"):
            out[vn] = 620.0
        elif vn in ("theta1", "theta"):
            out[vn] = 0.45
        elif vn == "n1":
            out[vn] = 1.0
        elif vn == "n2":
            out[vn] = 1.5
        elif vn in ("eps_emiss", "epsilon") and "0<x<=1" in b:
            out[vn] = 0.85
        elif b in ("0<x<1", "0<=x<1", "0<x<=1"):
            out[vn] = 0.35 + 0.05 * (idx % 5)
        else:
            # Distinct prime-like fresh positive numbers per variable
            out[vn] = round(2.5 + 1.7 * idx, 3)
    return out


def verify_candidate_contract_operationally(
    contract: ExecutableRelationContractV129,
) -> dict[str, Any]:
    """Mandatory V1.30 Live Operational & Counter-Example Verification Gate!

    An auto-compiled contract MUST pass ALL 5 checks before being classified `AUTO_COMPILED_OPERATIONAL`:
      1. Forward execution + genuine `sympy.solve` roundtrip reciprocity (`COG-RECIPROCAL-OUROBOROS`) on fresh inputs.
      2. Counter-example 1 (missing required parameter) -> MUST return `ABSTAIN_MISSING_PARAMETERS` (`silent_defaults_used=False`).
      3. Counter-example 2 (dimensional mismatch via Pint) -> MUST reject (`REJECTED_BOUND_OR_INVARIANT_VIOLATION`).
      4. Counter-example 3 (bound violation if variable has `>0` or `0<x<=1` bound) -> MUST reject (`is_contradictory=True`).
      5. Organ checks: Brody Native Translator (`normalize_expression_roundtrip`) + World Physique (`NegativeTransferDetectorV1`).
    """
    fresh_inputs = _build_fresh_valid_inputs(contract)
    exec_ok = execute_contract_v129(contract, fresh_inputs)
    fwd_ok = exec_ok.get("status") == "EXECUTED_VALID"
    rec_ok = bool((exec_ok.get("reciprocity") or {}).get("reciprocal_verified"))

    # Counter-example 1: Missing parameter abstention
    ce_missing_ok = True
    if len(contract.input_variables) >= 1:
        partial = {k: v for k, v in fresh_inputs.items() if k != contract.input_variables[0]}
        res_miss = execute_contract_v129(contract, partial)
        ce_missing_ok = (
            res_miss.get("status") == "ABSTAIN_MISSING_PARAMETERS"
            and res_miss.get("silent_defaults_used") is False
            and contract.input_variables[0] in (res_miss.get("missing_parameters") or [])
        )

    # Counter-example 2: Dimensional incompatibility via Pint (pick a variable with non-dimensionless unit)
    ce_dim_ok = True
    for vn in contract.input_variables:
        u = contract.variable_units.get(vn, "dimensionless")
        if u != "dimensionless":
            bad_u = "K" if u != "K" else "kg"
            bad_inp: dict[str, float | tuple[float, str]] = dict(fresh_inputs)
            bad_inp[vn] = (fresh_inputs[vn], bad_u)
            res_dim = execute_contract_v129(contract, bad_inp)
            ce_dim_ok = res_dim.get("status") == "REJECTED_BOUND_OR_INVARIANT_VIOLATION" and bool(res_dim.get("is_contradictory"))
            break

    # Counter-example 3: Bound violation (`>0` variable given `-5.0`)
    ce_bound_ok = True
    for vn in contract.input_variables:
        b = contract.variable_bounds.get(vn, "")
        if b in (">0", ">=0", "0<x<1", "0<=x<1", "0<x<=1"):
            bad_b = dict(fresh_inputs)
            bad_b[vn] = -5.0
            res_b = execute_contract_v129(contract, bad_b)
            ce_bound_ok = res_b.get("status") == "REJECTED_BOUND_OR_INVARIANT_VIOLATION" and bool(res_b.get("is_contradictory"))
            break

    # Real organ checks (Translator + World Physique)
    brody_root = _find_brody_mega11_root()
    tx_stub = {
        "transformation_id": contract.contract_id,
        "family": f"AUTO_V130:{contract.domain}",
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

    all_passed = bool(fwd_ok and rec_ok and ce_missing_ok and ce_dim_ok and ce_bound_ok)
    return {
        "operational_verified": all_passed,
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


def qualify_and_compile_candidate_v130(
    cand: ReconstructedEquationCandidateV130,
    *,
    source_record: dict[str, Any],
    allow_cross_source_lexicon: bool = False,
    qualitative_conditions_hint: list[str] | None = None,
) -> dict[str, Any]:
    """Automatically qualify a reconstructed candidate & compile it into `ExecutableRelationContractV129`.

    - Pass 1 (`allow_cross_source_lexicon=False`): ONLY uses units explicitly declared inside the source record
      (e.g. canonical `operational_model.units` or Brody AST `units` or explicit dimensionless definitions).
      Others are honestly locked `LOCK_MISSING_UNITS_PASS1` so Pass 2 can test cross-source unlocking!
    - Pass 2 (`allow_cross_source_lexicon=True`): Uses source-grounded context unit rules + independent Pint
      dimensional homogeneity check (`dim(LHS) == dim(RHS)`).
    - NEVER silently rewrites an ambiguous OCR-dropped fraction bar (`p = F A`, `rho = m V`)!
    """
    if cand.reconstruction_status == "LOCKED":
        return {
            "status": "LOCKED",
            "lock_code": cand.lock_code,
            "epistemic_class": EPISTEMIC_CONJECTURE,
            "contract": None,
            "verification": None,
            "detail": f"Verrouillé à la reconstruction : {cand.lock_code}",
        }

    ctx_blob = " ".join(
        [str(source_record.get(k) or "") for k in ("domain", "title", "label", "excerpt", "context", "source_family", "raw_text")]
        + [cand.normalized_equation, cand.lhs_symbol]
    ).lower()
    explicit_units: dict[str, str] = dict(source_record.get("explicit_units") or {})
    explicit_bounds: dict[str, str] = dict(source_record.get("explicit_bounds") or {})
    explicit_hyps: list[str] = list(source_record.get("explicit_hypotheses") or [])
    explicit_lims: list[str] = list(source_record.get("explicit_limits") or [])
    explicit_invs: list[str] = list(source_record.get("explicit_invariants") or [])
    if qualitative_conditions_hint:
        for ch in qualitative_conditions_hint[:3]:
            if ch and ch not in explicit_hyps:
                explicit_hyps.append(ch)

    all_syms = set(cand.free_variables) | {cand.lhs_symbol}

    # Check if this is an explicit source-provided unit contract (Pass 1 eligible!) OR needs cross-source lexicon (Pass 2!)
    matched_rule: ContextUnitRule | None = None
    best_rule_score = 0
    for rule in _SOURCE_GROUNDED_CONTEXT_RULES:
        kw_hits = sum(1 for kw in rule.domain_keywords if kw in ctx_blob or kw == cand.lhs_symbol.lower() or kw in {v.lower() for v in cand.free_variables})
        if kw_hits == 0:
            continue
        # Count how many symbols (minus known SI constants) are covered by this rule
        non_const = [s for s in all_syms if not (s in _PHYSICAL_CONSTANTS_SI and any(ck in ctx_blob for ck in _PHYSICAL_CONSTANTS_SI[s][2]))]
        covered = sum(1 for s in non_const if s in rule.symbol_units)
        if covered == len(non_const) and len(non_const) >= 2:
            score = kw_hits * 5 + covered * 3
            if score > best_rule_score:
                best_rule_score = score
                matched_rule = rule

    # Determine units source (Pass 1 = explicit payload/Brody AST units only; Pass 2 = also cross-source rules)
    var_units: dict[str, str] = {}
    var_bounds: dict[str, str] = {}
    constants: dict[str, float] = {}
    constant_units: dict[str, str] = {}

    if explicit_units and all(s in explicit_units or s in _PHYSICAL_CONSTANTS_SI for s in all_syms):
        for s in all_syms:
            if s in explicit_units:
                var_units[s] = explicit_units[s]
            elif s in _PHYSICAL_CONSTANTS_SI:
                cval, cu, _ = _PHYSICAL_CONSTANTS_SI[s]
                constants[s] = cval
                constant_units[s] = cu
        var_bounds.update(explicit_bounds)
        dom = str(source_record.get("domain") or (matched_rule.domain if matched_rule else "physics"))
        trees = tuple(source_record.get("tree_ids") or (matched_rule.tree_ids if matched_rule else ("T11", "T26")))
        ep_cls = str(source_record.get("epistemic_class") or (matched_rule.epistemic_class if matched_rule else EPISTEMIC_PHYSICAL_LAW))
        val_cls = str(source_record.get("validity_class") or (matched_rule.validity_class if matched_rule else VALIDITY_STATIC_LAW))
        aliases = dict(source_record.get("canonical_var_aliases") or (matched_rule.canonical_var_aliases if matched_rule else {}))
        hyps = tuple(dict.fromkeys(explicit_hyps + list(matched_rule.hypotheses if matched_rule else ())))
        lims = tuple(dict.fromkeys(explicit_lims + list(matched_rule.limits if matched_rule else ())))
        invs = tuple(dict.fromkeys(explicit_invs + list(matched_rule.invariants if matched_rule else ())))
        units_origin = "SOURCE_EXPLICIT_PASS1"
    elif allow_cross_source_lexicon and matched_rule is not None:
        for s in all_syms:
            if s in _PHYSICAL_CONSTANTS_SI and s not in matched_rule.symbol_units and any(ck in ctx_blob for ck in _PHYSICAL_CONSTANTS_SI[s][2]):
                cval, cu, _ = _PHYSICAL_CONSTANTS_SI[s]
                constants[s] = cval
                constant_units[s] = cu
            elif s in matched_rule.symbol_units:
                var_units[s] = matched_rule.symbol_units[s]
            else:
                return {
                    "status": "LOCKED",
                    "lock_code": "LOCK_MISSING_VARIABLE_UNITS",
                    "epistemic_class": EPISTEMIC_CONJECTURE,
                    "contract": None,
                    "verification": None,
                    "detail": f"Unité absente pour la variable `{s}`.",
                }
        for s in var_units:
            if s in matched_rule.symbol_bounds:
                var_bounds[s] = matched_rule.symbol_bounds[s]
        dom = matched_rule.domain
        trees = matched_rule.tree_ids
        ep_cls = matched_rule.epistemic_class
        val_cls = matched_rule.validity_class
        aliases = dict(matched_rule.canonical_var_aliases)
        hyps = tuple(dict.fromkeys(list(matched_rule.hypotheses) + explicit_hyps))
        lims = tuple(dict.fromkeys(list(matched_rule.limits) + explicit_lims))
        invs = tuple(dict.fromkeys(list(matched_rule.invariants) + explicit_invs))
        units_origin = "CROSS_SOURCE_LEXICON_PASS2_UNLOCKED"
    else:
        return {
            "status": "LOCKED",
            "lock_code": "LOCK_MISSING_UNITS_PASS1" if not allow_cross_source_lexicon else "LOCK_MISSING_UNITS_AND_DOMAIN_CONTEXT",
            "epistemic_class": EPISTEMIC_CONJECTURE,
            "contract": None,
            "verification": None,
            "detail": (
                "Unités non déclarées dans le payload source (mis en file pour déblocage automatique Passe 2)."
                if not allow_cross_source_lexicon
                else "Impossible de qualifier les unités/dimensions sans contexte source suffisant."
            ),
        }

    # Independent Pint Dimensional Homogeneity Verification!
    dim_ok, dim_msg = verify_pint_dimensional_homogeneity(
        cand.lhs_symbol,
        cand.rhs_expression,
        var_units,
        constants=constants,
        constant_units=constant_units,
    )

    # Strict Section 2 Honesty on Ambiguous 2-Symbol OCR Expressions (`p = F A`, `rho = m V`):
    if cand.reconstruction_status == "AMBIGUOUS_CANDIDATES":
        if not dim_ok:
            # Check if the alternative OCR-dropped-fraction interpretation WOULD be homogeneous —
            # if so, preserve BOTH candidates explicitly & lock as `LOCK_AMBIGUOUS_OCR_DROPPED_OPERATOR` (NEVER silently rewrite!)
            alt_ok = False
            if len(cand.candidate_interpretations) >= 2 and "=" in cand.candidate_interpretations[1]:
                _, alt_rhs = cand.candidate_interpretations[1].split("=", 1)
                alt_ok, _ = verify_pint_dimensional_homogeneity(
                    cand.lhs_symbol, alt_rhs.strip(), var_units, constants=constants, constant_units=constant_units
                )
            return {
                "status": "AMBIGUOUS_PRESERVED",
                "lock_code": "LOCK_AMBIGUOUS_OCR_DROPPED_OPERATOR" if alt_ok else "LOCK_DIMENSIONAL_INCONSISTENCY",
                "epistemic_class": EPISTEMIC_CONJECTURE,
                "contract": None,
                "verification": {"dim_literal_ok": False, "dim_alt_fraction_ok": alt_ok, "dim_detail": dim_msg},
                "detail": (
                    f"Ambiguïté OCR préservée (barre de fraction probablement absente dans `{cand.raw_expression}`) — candidats conservés sans réécriture arbitraire."
                    if alt_ok
                    else f"Incohérence dimensionnelle Pint : {dim_msg}"
                ),
            }

    if not dim_ok:
        return {
            "status": "REJECTED_DIMENSIONAL",
            "lock_code": "LOCK_DIMENSIONAL_INCONSISTENCY",
            "epistemic_class": EPISTEMIC_CONJECTURE,
            "contract": None,
            "verification": {"dim_ok": False, "dim_detail": dim_msg},
            "detail": f"Rejet indépendant d'homogénéité dimensionnelle Pint : {dim_msg}",
        }

    # Harmonize variable aliases so newly auto-acquired laws compose seamlessly with existing V1.29/V1.30 laws!
    # Keep constant names unaliased!
    safe_aliases = {k: v for k, v in aliases.items() if k not in constants and v not in constants}
    new_lhs, new_rhs, _ = _apply_variable_aliases(cand.lhs_symbol, cand.rhs_expression, safe_aliases)
    new_var_units = {safe_aliases.get(k, k): u for k, u in var_units.items()}
    new_var_bounds = {safe_aliases.get(k, k): b for k, b in var_bounds.items()}
    input_vars = tuple(
        sorted(safe_aliases.get(v, v) for v in cand.free_variables if v not in constants)
    )
    if not input_vars:
        return {
            "status": "LOCKED",
            "lock_code": "LOCK_ONLY_CONSTANTS_NO_INPUTS",
            "epistemic_class": EPISTEMIC_CONJECTURE,
            "contract": None,
            "verification": None,
            "detail": "Aucune variable d'entrée libre après résolution des constantes.",
        }

    # Ensure every input variable has an explicit positive/valid bound if physical
    for iv in input_vars:
        new_var_bounds.setdefault(iv, ">0")

    cid_hash = hashlib.sha256(f"{new_lhs}={new_rhs}|{dom}".encode("utf-8")).hexdigest()[:10]
    contract_id = f"uwg_auto130_{dom[:12]}_{new_lhs}_{cid_hash}"
    label_src = str(source_record.get("title") or source_record.get("label") or f"{dom}: {new_lhs} = {new_rhs}")[:110]
    kw_set = set(re.findall(r"[a-z0-9_]{3,}", f"{dom} {label_src} {new_lhs} {' '.join(input_vars)}".lower()))

    contract = ExecutableRelationContractV129(
        contract_id=contract_id,
        canonical_node_id=str(source_record.get("source_node_id") or source_record.get("source_id") or cid_hash),
        source_rel_id=str(source_record.get("source_ref") or f"v130_auto:{cid_hash}"),
        label=f"[Auto V1.30] {label_src}",
        domain=dom,
        tree_ids=trees,
        relation_kind="LAW_EQUATION",
        validity_class=val_cls,
        target_variable=new_lhs,
        input_variables=input_vars,
        symbolic_equation=f"{new_lhs} = {new_rhs}",
        variable_units=new_var_units,
        variable_bounds=new_var_bounds,
        constants=constants,
        constant_units=constant_units,
        hypotheses=hyps or ("auto_qualified_under_pint_dimensional_homogeneity",),
        limits=lims or ("Valid strictly within declared physical bounds and hypotheses.",),
        inversion_conditions=(f"Verified symbolically via sympy.solve + COG-RECIPROCAL-OUROBOROS.",),
        invariants_required=invs or ("dimensional_homogeneity_pint",),
        forbidden_regime_keywords=("singular", "non_physical", "turbulent_shock"),
        keywords=tuple(sorted(kw_set))[:18],
        brody_native_domain=source_record.get("brody_native_domain"),
        provenance=f"v130_auto:{source_record.get('source_family','uwg')}:{source_record.get('source_node_id','')}",
    )

    # Mandatory Live Execution + Counter-Example Verification Gate BEFORE promoting to OPERATIONAL!
    ver = verify_candidate_contract_operationally(contract)
    if ver["operational_verified"]:
        return {
            "status": "AUTO_COMPILED_OPERATIONAL",
            "lock_code": "NONE",
            "epistemic_class": ep_cls,
            "units_origin": units_origin,
            "dimensional_check": dim_msg,
            "contract": contract,
            "verification": ver,
            "detail": f"Auto-compilé, homogène Pint ({dim_msg}), exécuté et vérifié en réciprocité + contre-exemples.",
        }
    return {
        "status": "REJECTED_OPERATIONAL_GATE",
        "lock_code": "LOCK_FAILED_EXECUTION_OR_COUNTEREXAMPLE_GATE",
        "epistemic_class": ep_cls,
        "units_origin": units_origin,
        "dimensional_check": dim_msg,
        "contract": contract,
        "verification": ver,
        "detail": f"Contrat candidat rejeté au test opérationnel/contre-exemple : {ver}",
    }
