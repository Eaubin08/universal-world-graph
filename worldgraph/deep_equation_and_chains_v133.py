"""UWG V1.33 — Noise Ventilation (980), Implicit Multi-Branch Isolation (49),
Authentic L2/L3 Deepening (180 + 26), Applicable-Only Counter-Example Counting &
Uncapped Persistent Cross-Tree Chains with Quantity + Context + Regime + Joint-Hypothesis Checks.

Strict V1.33 Guarantees (Sections 4 & 5):
  1. Ventilates ALL 980 `CODE_OR_OCR_NOISE` fragments into 4 transparent sub-buckets:
     - `GENUINE_CODE_OR_DOCTEST_NOISE`
     - `CORRUPTED_UNRECOVERABLE_OCR` (NEVER forced!)
     - `RECOVERABLE_TEXT_OR_CONCEPT_FRAGMENT` (salvaged into cognitive knowledge!)
     - `RECOVERABLE_EQUATION_OR_CONSTRAINT_CANDIDATE` (e.g. Brody kinematics quadratic `x_t = x0 + v0*t + 0.5*a*t**2`)
  2. Reversible symbolic isolation via SymPy (`solve_implicit_with_branches_v133`) that preserves
     ALL real branches (e.g. `±sqrt(...)` with explicit discriminant domain `>= 0`) and links
     differential/ODE relations to World Physique's read-only capabilities without duplicating solvers.
  3. Actively searches authentic law-level conditions in canonical parent/neighbor nodes for the
     180 L2 clauses (NEVER fabricates conditions!), and fixes L3 fraction testing (`0<=x<=1` in-bounds).
  4. Counts ONLY genuinely applicable & executed counter-examples (`applicable_executed` vs
     `not_applicable_skipped`) — never counts skipped bound checks on `SIGNED_REAL` variables!
  5. Removes the V1.32 fixed `80`-chain cap and validates EVERY junction for:
     Pint units + quantity_kind identity + context/regime compatibility + joint hypotheses +
     Anti-Ouroboros cycle/provenance check + honest Tree34 attachment (`UNATTACHED_TREE34` if absent).
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from pathlib import Path
from typing import Any

import sympy as sp

from .auto_qualifier_v130 import verify_pint_dimensional_homogeneity
from .autonomous_extractor_v132 import (
    ROLE_REFERENCE_CONSTANT,
    ExtractedSenseV132,
    resolve_effective_tree34_attachments_v132,
)
from .canonical_storage import CANONICAL_DB_PATH
from .cognitive_exploitation_v128 import _find_world_physique_root
from .cumulative_acquisition_loop_v132 import DEFAULT_V132_DB_PATH
from .expression_reconstructor_v130 import _safe_sympy_parse, reconstruct_expression_v130
from .generic_transformation_engine_v129 import (
    VALIDITY_DYNAMIC_MODEL,
    VALIDITY_STATIC_LAW,
    ExecutableRelationContractV129,
    compose_transformations_v129,
    execute_contract_v129,
    units_compatible_pint,
)
from .semantic_lexicon_v131 import (
    SIGN_NON_NEGATIVE,
    SIGN_SIGNED_REAL,
    SIGN_STRICTLY_POSITIVE,
    SIGN_UNIT_INTERVAL,
)
from .semantic_qualifier_v131 import (
    LEVEL_L2_DIMENSIONAL_ONLY,
    LEVEL_L3_SCIENTIFICALLY_SPECIFIED,
    LEVEL_L4_EXECUTED_OPERATIONAL,
)
from .strict_disambiguator_and_chains_v132 import (
    CHAIN_STATE_CANDIDATE,
    CHAIN_STATE_COMPOSED,
    CHAIN_STATE_EXECUTED,
    _ABUSIVE_ISODIMENSIONAL_PAIRS,
    disambiguate_strict_v132,
)


def _detect_contract_quantity_kind(c: ExecutableRelationContractV129) -> str:
    for inv in c.invariants_required:
        if isinstance(inv, str) and inv.startswith("quantity_kind:"):
            return inv.split(":", 1)[1].strip().lower()
    tv = c.target_variable.lower()
    if "torque" in tv or "tau" in tv:
        return "torque"
    if "energy" in tv or "work" in tv or "heat" in tv or "e_kin" in tv:
        return "energy"
    if "freq" in tv or "omega" in tv:
        return "angular_frequency"
    return tv

# 4 Honest Noise Ventilation Sub-Buckets (Section 4)
NOISE_GENUINE_CODE = "GENUINE_CODE_OR_DOCTEST_NOISE"
NOISE_CORRUPTED_OCR = "CORRUPTED_UNRECOVERABLE_OCR"
NOISE_RECOVERABLE_TEXT = "RECOVERABLE_TEXT_OR_CONCEPT_FRAGMENT"
NOISE_RECOVERABLE_EQUATION = "RECOVERABLE_EQUATION_OR_CONSTRAINT_CANDIDATE"

_CODE_PAT_RE = re.compile(
    r"(?:\bdef\s+|\bclass\s+|\bimport\s+|\breturn\s+|\bassert\s+|>>>|traceback|lambda\s+|\.py\b|==|!=|\[0\]|self\.|None\b)",
    re.IGNORECASE,
)
_CLEAN_ALGEBRAIC_EQ_RE = re.compile(
    r"^\s*([A-Za-z][A-Za-z0-9_]{0,14})\s*=\s*([A-Za-z0-9_\s\+\-\*/\^\(\)\.]+)\s*$"
)
_DIFF_OR_INTEGRAL_RE = re.compile(
    r"(?:d\s*[A-Za-z]\s*/?\s*d\s*[A-Za-z]|\\int|∫|\\lim\b|\blim\b|∂|\\partial|\\sum\b)",
    re.IGNORECASE,
)
_CONDITION_SENTENCE_RE = re.compile(
    r"([^.\n;]{12,180}(?:\bwhere\b|\bassuming\b|\bprovided\s+that\b|\bvalid\s+for\b|\bconstant\s+density\b|"
    r"\bconstant\s+temperature\b|\bideal\s+gas\b|\bincompressible\b|\buniform\b|\blaminar\b|\bsteady\b|"
    r"\bclosed\s+system\b|\bby\s+definition\b|\bdefined\s+as\b|\bSI\s+unit\b|\bT\s*_?0\s*=\s*273|à\s+condition\s+que|"
    r"densité\s+constante|régime\s+laminaire|gaz\s+parfait)[^.\n;]{0,140})",
    re.IGNORECASE,
)

# Context / regime compatibility families (V1.33 Section 5 — compatible units alone are NEVER sufficient!)
_REGIME_FAMILY_MAP: dict[str, str] = {
    "mechanics": "classical_continuum_mechanics",
    "kinematics": "classical_continuum_mechanics",
    "brody_kinematics": "classical_continuum_mechanics",
    "fluid_mechanics": "classical_continuum_mechanics",
    "acoustics": "classical_continuum_mechanics",
    "oscillators": "dynamical_systems_waves",
    "electromagnetism": "classical_electromagnetism",
    "circuits": "classical_electromagnetism",
    "thermodynamics": "thermodynamics_statistical",
    "chemistry_metrology": "chemistry_metrology_matter",
    "metrology": "chemistry_metrology_matter",
    "chemistry_and_thermochemistry": "chemistry_metrology_matter",
    "optics": "waves_optics",
    "physics": "general_classical_physics",
    "general_physics": "general_classical_physics",
}

_COMPATIBLE_REGIME_PAIRS: set[frozenset[str]] = {
    frozenset({"classical_continuum_mechanics", "general_classical_physics"}),
    frozenset({"classical_continuum_mechanics", "chemistry_metrology_matter"}),
    frozenset({"classical_continuum_mechanics", "thermodynamics_statistical"}),
    frozenset({"classical_continuum_mechanics", "dynamical_systems_waves"}),
    frozenset({"classical_electromagnetism", "general_classical_physics"}),
    frozenset({"classical_electromagnetism", "dynamical_systems_waves"}),
    frozenset({"thermodynamics_statistical", "chemistry_metrology_matter"}),
    frozenset({"thermodynamics_statistical", "general_classical_physics"}),
    frozenset({"chemistry_metrology_matter", "general_classical_physics"}),
    frozenset({"waves_optics", "classical_electromagnetism"}),
    frozenset({"waves_optics", "dynamical_systems_waves"}),
    frozenset({"waves_optics", "general_classical_physics"}),
}

_CONTRADICTORY_HYPOTHESIS_PAIRS: tuple[tuple[str, str, str], ...] = (
    ("incompressible", "compressible_gas", "REGIME_CONFLICT_INCOMPRESSIBLE_VS_COMPRESSIBLE"),
    ("laminar", "turbulent", "REGIME_CONFLICT_LAMINAR_VS_TURBULENT"),
    ("isothermal", "adiabatic", "REGIME_CONFLICT_ISOTHERMAL_VS_ADIABATIC"),
    ("ideal_gas", "solid_rigid", "REGIME_CONFLICT_IDEAL_GAS_VS_RIGID_SOLID"),
    ("electrostatic", "high_frequency_wave", "REGIME_CONFLICT_STATIC_VS_RADIATIVE"),
    ("conservative", "dissipative_friction", "REGIME_CONFLICT_CONSERVATIVE_VS_DISSIPATIVE"),
)


def _open_ro(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)


def _safe_json(raw: Any, default: Any) -> Any:
    if raw is None:
        return default
    if isinstance(raw, (dict, list)):
        return raw
    try:
        return json.loads(str(raw))
    except Exception:
        return default


def _sha256(txt: str) -> str:
    return hashlib.sha256(txt.encode("utf-8", errors="ignore")).hexdigest()


def ventilate_980_noise_fragments_v133(
    *,
    v132_db_path: str | Path = DEFAULT_V132_DB_PATH,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Ventilate ALL 980 V1.32 `CODE_OR_OCR_NOISE` fragments into 4 transparent, honest sub-buckets.

    Never forces corrupted OCR; cleanly separates genuine code/doctest noise, corrupted OCR,
    recoverable prose/formal concepts (e.g. `Quintuplet Formel O = (S, Φ, I, τ, L)`), and
    clean algebraic equations misfiled as noise (e.g. `x_t = x0 + v0 * t + 0.5 * a * t ** 2`).
    """
    p = Path(v132_db_path)
    if not p.is_file():
        return [], {}
    db = _open_ro(p)
    out: list[dict[str, Any]] = []
    counts: dict[str, int] = {
        NOISE_GENUINE_CODE: 0,
        NOISE_CORRUPTED_OCR: 0,
        NOISE_RECOVERABLE_TEXT: 0,
        NOISE_RECOVERABLE_EQUATION: 0,
    }
    try:
        rows = db.execute(
            """
            SELECT candidate_id, source_family, source_node_id, source_ref, raw_expression,
                   domain_hint, title, context_excerpt, effective_tree_ids_json, effective_tax_ids_json
            FROM work_queue_v132
            WHERE category_8 = 'CODE_OR_OCR_NOISE'
            ORDER BY candidate_id
            """
        ).fetchall()
        for cid, sfam, snid, sref, raw, dom, title, ctx, etrees_j, etaxs_j in rows:
            raw_s = (raw or "").strip()
            title_s = (title or "").strip()
            bucket = NOISE_CORRUPTED_OCR
            reason = "OCR fraction-bar drop, unbalanced delimiters, or ambiguous juxtaposed tokens (never forced)."
            recovered_eq = ""

            if _CODE_PAT_RE.search(raw_s):
                bucket = NOISE_GENUINE_CODE
                reason = "Genuine Python/doctest/code syntax token (not a scientific law)."
            else:
                m_eq = _CLEAN_ALGEBRAIC_EQ_RE.match(raw_s)
                if m_eq and any(op in m_eq.group(2) for op in ("+", "-", "*", "/", "^")):
                    # Verify clean SymPy parse with NO implicit-multiplication guesswork!
                    lhs_s, rhs_s = m_eq.group(1), m_eq.group(2).replace("^", "**")
                    try:
                        syms = set(re.findall(r"\b[A-Za-z][A-Za-z0-9_]*\b", f"{lhs_s} {rhs_s}"))
                        expr = _safe_sympy_parse(rhs_s, syms, allow_implicit_mul=False)
                        if expr is not None and lhs_s not in {str(s) for s in expr.free_symbols}:
                            bucket = NOISE_RECOVERABLE_EQUATION
                            recovered_eq = f"{lhs_s} = {rhs_s}"
                            reason = "Clean explicit algebraic expression (exact operators, zero OCR guessing)."
                    except Exception:
                        pass

                if bucket == NOISE_CORRUPTED_OCR:
                    # Check if it's a genuine formal concept / definition / prose fragment (e.g. Quintuplet Formel, Axiomes, SI text)
                    words = re.findall(r"[A-Za-zÀ-ÿ]{4,}", raw_s)
                    if len(words) >= 4 and not re.search(r"(?:[A-Za-z]\s+){4,}", raw_s) and raw_s.count("(") == raw_s.count(")"):
                        bucket = NOISE_RECOVERABLE_TEXT
                        reason = "Substantive conceptual/definitional text fragment recoverable for non-numeric cognition."

            counts[bucket] += 1
            out.append(
                {
                    "candidate_id": cid,
                    "source_family": sfam,
                    "source_node_id": snid,
                    "source_ref": sref,
                    "raw_expression": raw_s[:260],
                    "recovered_equation": recovered_eq,
                    "domain_hint": dom or "physics",
                    "title": title_s[:130],
                    "context_excerpt": (ctx or "")[:240],
                    "effective_tree_ids": _safe_json(etrees_j, []),
                    "effective_tax_ids": _safe_json(etaxs_j, []),
                    "noise_sub_bucket": bucket,
                    "reason": reason,
                }
            )
    finally:
        db.close()
    return out, counts


def solve_implicit_with_branches_v133(
    equation_str: str,
    target_var: str,
) -> dict[str, Any]:
    """Reversible symbolic isolation via SymPy preserving ALL real branches & domain conditions.

    Example: `x_t = x0 + v0 * t + 0.5 * a * t ** 2` solved for `t` returns BOTH quadratic branches
    `(-v0 ± sqrt(v0**2 + 2*a*(x_t - x0))) / a` with explicit domain condition `a != 0` and
    discriminant `>= 0` — NEVER silently dropping a negative/second branch!
    """
    if "=" not in equation_str:
        return {"status": "INVALID_NO_EQUALS", "branches": []}
    lhs_s, rhs_s = [p.strip() for p in equation_str.replace("^", "**").split("=", 1)]
    syms = set(re.findall(r"\b[A-Za-z][A-Za-z0-9_]*\b", f"{lhs_s} {rhs_s}"))
    if target_var not in syms:
        return {"status": "TARGET_NOT_IN_EQUATION", "branches": []}
    try:
        lhs_e = _safe_sympy_parse(lhs_s, syms, allow_implicit_mul=False)
        rhs_e = _safe_sympy_parse(rhs_s, syms, allow_implicit_mul=False)
        t_sym = next((s for s in (lhs_e - rhs_e).free_symbols if str(s) == target_var), sp.Symbol(target_var, real=True))
        sols = sp.solve(sp.Eq(lhs_e, rhs_e), t_sym)
    except Exception as exc:
        return {"status": "SOLVE_ERROR", "error": str(exc)[:140], "branches": []}

    if not sols:
        return {"status": "NO_CLOSED_FORM_ISOLATION", "branches": []}

    branches: list[dict[str, Any]] = []
    domain_conds: list[str] = []
    for idx, sol in enumerate(sols, start=1):
        s_str = str(sp.simplify(sol))
        # Inspect square roots & denominators for explicit domain of definition conditions!
        conds_b: list[str] = []
        num, den = sp.fraction(sp.together(sol))
        if den != 1 and den.free_symbols:
            conds_b.append(f"denominator != 0: ({den}) != 0")
        for sub in sp.preorder_traversal(sol):
            if isinstance(sub, sp.Pow) and sub.exp == sp.Rational(1, 2):
                conds_b.append(f"real_radicand >= 0: ({sub.base}) >= 0")
        for c in conds_b:
            if c not in domain_conds:
                domain_conds.append(c)
        # Verify symbolic reversibility by substituting back into `lhs - rhs`!
        try:
            residual = sp.simplify((lhs_e - rhs_e).subs(t_sym, sol))
            reversible = residual == 0
        except Exception:
            reversible = False
        branches.append(
            {
                "branch_index": idx,
                "isolated_equation": f"{target_var} = {s_str}",
                "sympy_rhs": s_str,
                "symbolic_reversible_verified": reversible,
                "branch_domain_conditions": conds_b,
            }
        )

    return {
        "status": "ISOLATED_MULTI_BRANCH" if len(branches) > 1 else "ISOLATED_UNIQUE_BRANCH",
        "source_equation": equation_str,
        "target_variable": target_var,
        "branch_count": len(branches),
        "all_branches_reversible": all(b["symbolic_reversible_verified"] for b in branches),
        "domain_conditions": domain_conds,
        "branches": branches,
    }


def inspect_world_physique_differential_support() -> dict[str, Any]:
    """Read-only inspection of World Physique's existing physics/dynamics capabilities (zero duplication)."""
    wp = _find_world_physique_root()
    if not wp or not wp.is_dir():
        return {"available": False, "capabilities": []}
    caps: list[dict[str, str]] = []
    targets = [
        ("negative_transfer_detector_v1.py", "brody_world_physique/negative_transfer_detector_v1.py", "Regime & negative transfer rejection gate"),
        ("reciprocal_world_loop_v1.py", "brody_world_physique/reciprocal_world_loop_v1.py", "Reciprocal physical state forward/inverse loop"),
        ("reverso_learning_v0.py", "brody_world_physique/reverso_learning_v0.py", "Temporal reversible dynamics preview"),
        ("world_transfer_probe_v1.py", "brody_world_physique/world_transfer_probe_v1.py", "Cross-context physical transfer probe"),
        ("world_relations_school_v4_1.py", "brody_world_physique/world_relations_school_v4_1.py", "Physical relational constraints & conservation"),
    ]
    for name, rel, role in targets:
        fp = wp / rel
        if fp.is_file():
            caps.append({"module": name, "role": role, "sha256_prefix": _sha256(fp.read_text(encoding="utf-8", errors="ignore"))[:12]})
    return {"available": len(caps) > 0, "capabilities": caps}


def verify_v133_contract_operationally(
    contract: ExecutableRelationContractV129,
    sign_domains: dict[str, str],
) -> dict[str, Any]:
    """V1.33 Operational Verification with APPLICABLE-ONLY counter-example counting (Section 7)!

    Fixes two V1.31/V1.32 gaps:
      1. Generates valid in-bounds forward test values for `0<=x<=1` fraction laws (e.g. `n_B < n` so `x_B = n_B/n <= 1`).
      2. Strictly separates `counterexamples_applicable_executed` vs `counterexamples_not_applicable_skipped`:
         if a bound violation counter-example is NOT applicable (all inputs are `SIGNED_REAL`), it is
         explicitly logged as `NOT_APPLICABLE_SKIPPED` and NEVER counted as a passed counter-example!
    """
    test_vals: dict[str, float] = {}
    # Order input variables so numerator/partial vars get smaller value than denominator/total vars for 0<=x<=1 targets!
    target_bound = contract.variable_bounds.get(contract.target_variable)
    for idx, v in enumerate(contract.input_variables):
        sd = sign_domains.get(v, SIGN_SIGNED_REAL)
        b = contract.variable_bounds.get(v)
        if target_bound == "0<=x<=1":
            # Make first input (partial solute/component) strictly smaller than second input (total mixture)
            val = 2.0 if idx == 0 else 5.0 + float(idx)
        elif b == "0<=x<=1" or sd == SIGN_UNIT_INTERVAL:
            val = 0.4 + 0.1 * (idx % 4)
        elif sd == SIGN_SIGNED_REAL and b is None:
            # Test genuine negative signed value!
            val = -(3.0 + float(idx))
        else:
            val = 2.5 + float(idx)
        test_vals[v] = val

    fwd = execute_contract_v129(contract, test_vals)
    rec_d = fwd.get("reciprocity") or {}
    fwd_ok = fwd.get("status") == "EXECUTED_VALID" and bool(rec_d.get("reciprocal_verified") or fwd.get("reciprocity_verified"))

    # Counter-example 1: Missing parameter -> ALWAYS applicable when >= 1 input variable
    ce_details: list[dict[str, Any]] = []
    if len(contract.input_variables) >= 1:
        missing_vals = {k: v for k, v in test_vals.items() if k != contract.input_variables[0]}
        res_m = execute_contract_v129(contract, missing_vals)
        passed_m = res_m.get("status") == "ABSTAIN_MISSING_PARAMETERS"
        ce_details.append({"kind": "MISSING_PARAM_ABSTAIN", "applicable": True, "executed": True, "passed": passed_m})
    else:
        ce_details.append({"kind": "MISSING_PARAM_ABSTAIN", "applicable": False, "executed": False, "passed": False})

    # Counter-example 2: Incompatible unit -> applicable ONLY if at least one input has non-dimensionless unit
    dim_var = next((v for v in contract.input_variables if contract.variable_units.get(v, "1") != "1"), None)
    if dim_var is not None:
        bad_unit = "K" if contract.variable_units[dim_var] != "K" else "A"
        bad_unit_inputs: dict[str, Any] = dict(test_vals)
        bad_unit_inputs[dim_var] = (test_vals[dim_var], bad_unit)
        res_u = execute_contract_v129(contract, bad_unit_inputs)
        passed_u = str(res_u.get("status") or "").startswith("REJECTED_")
        ce_details.append({"kind": "DIMENSIONAL_MISMATCH_REJECT", "applicable": True, "executed": True, "passed": passed_u, "observed_status": res_u.get("status")})
    else:
        ce_details.append({"kind": "DIMENSIONAL_MISMATCH_REJECT", "applicable": False, "executed": False, "passed": False})

    # Counter-example 3: Bound violation -> applicable ONLY if an input OR target has a source-attested bound!
    bounded_in = next((v for v in contract.input_variables if contract.variable_bounds.get(v) in (">0", ">=0", "0<=x<=1")), None)
    if bounded_in is not None:
        bad_vals = dict(test_vals)
        bad_vals[bounded_in] = -5.0
        res_b = execute_contract_v129(contract, bad_vals)
        passed_b = res_b.get("status") == "REJECTED_BOUND_OR_INVARIANT_VIOLATION"
        ce_details.append({"kind": "BOUND_VIOLATION_REJECT", "applicable": True, "executed": True, "passed": passed_b})
    elif target_bound == "0<=x<=1" and len(contract.input_variables) >= 2:
        # Violation of fraction <= 1: partial > total!
        bad_vals = dict(test_vals)
        bad_vals[contract.input_variables[0]] = 10.0
        bad_vals[contract.input_variables[1]] = 2.0
        res_b = execute_contract_v129(contract, bad_vals)
        passed_b = res_b.get("status") == "REJECTED_BOUND_OR_INVARIANT_VIOLATION"
        ce_details.append({"kind": "TARGET_FRACTION_GT1_REJECT", "applicable": True, "executed": True, "passed": passed_b})
    else:
        # Honest accounting: NOT applicable because all variables are genuinely SIGNED_REAL!
        ce_details.append({"kind": "BOUND_VIOLATION_REJECT", "applicable": False, "executed": False, "passed": False})

    applicable_executed = sum(1 for d in ce_details if d["applicable"] and d["executed"])
    applicable_passed = sum(1 for d in ce_details if d["applicable"] and d["executed"] and d["passed"])
    not_applicable_skipped = sum(1 for d in ce_details if not d["applicable"])

    return {
        "operational_verified": fwd_ok and applicable_executed >= 2 and applicable_passed == applicable_executed,
        "forward_and_reciprocity_ok": fwd_ok,
        "test_inputs_used": test_vals,
        "forward_status": fwd.get("status"),
        "forward_value": fwd.get("output_value") if fwd.get("output_value") is not None else fwd.get("computed_value"),
        "counterexamples_applicable_executed": applicable_executed,
        "counterexamples_applicable_passed": applicable_passed,
        "counterexamples_not_applicable_skipped": not_applicable_skipped,
        "counterexamples_detail": ce_details,
    }


def _find_authentic_law_conditions_in_canonical(
    canonical_conn: sqlite3.Connection,
    source_node_id: str,
    raw_expression: str,
    context_excerpt: str,
) -> list[dict[str, str]]:
    """Search authentic law-level conditions verbatim from the canonical node, its 1-hop neighbors, and context excerpt.

    NEVER fabricates a condition! Every returned condition carries `source_id`, `verbatim_quote`, and `quote_sha256`.
    """
    found: list[dict[str, str]] = []
    seen_q: set[str] = set()

    def _scan_text(src_id: str, txt: str) -> None:
        if not txt:
            return
        for m in _CONDITION_SENTENCE_RE.finditer(txt):
            q = re.sub(r"\s+", " ", m.group(1)).strip()[:200]
            if len(q) >= 16 and q.lower() not in seen_q:
                seen_q.add(q.lower())
                found.append({"source_id": src_id, "verbatim_quote": q, "quote_sha256": _sha256(f"{src_id}|{q}")})

    _scan_text(f"inline:{source_node_id or 'expr'}", f"{raw_expression}. {context_excerpt}")

    if source_node_id and len(found) < 3:
        # Check node itself and its direct neighbors in canonical DB
        nids = [source_node_id]
        try:
            for (nb,) in canonical_conn.execute(
                "SELECT target_id FROM edges WHERE source_id=? LIMIT 8 UNION SELECT source_id FROM edges WHERE target_id=? LIMIT 8",
                (source_node_id, source_node_id),
            ):
                if nb and str(nb) not in nids:
                    nids.append(str(nb))
        except Exception:
            pass
        ph = ",".join("?" for _ in nids)
        for nid, ps in canonical_conn.execute(f"SELECT id, payload FROM nodes WHERE id IN ({ph})", nids):
            p = _safe_json(ps, {})
            # Direct explicit conditions list on the canonical node!
            for ck in ("conditions", "hypotheses", "limits", "assumptions"):
                val = p.get(ck)
                if isinstance(val, list):
                    for item in val[:3]:
                        q = str(item).strip()[:200]
                        if len(q) >= 12 and q.lower() not in seen_q:
                            seen_q.add(q.lower())
                            found.append({"source_id": f"uwg:canonical:{nid}", "verbatim_quote": q, "quote_sha256": _sha256(f"uwg:canonical:{nid}|{q}")})
            blob = " ".join(str(p.get(k) or "") for k in ("raw_text_retained", "raw_body_retained", "definition", "description", "summary", "text", "context"))
            _scan_text(f"uwg:canonical:{nid}", blob)
            if len(found) >= 4:
                break
    return found[:4]


def deepen_implicit_l2_l3_and_recovered_v133(
    *,
    lexicon_by_symbol: dict[str, list[ExtractedSenseV132]],
    recovered_noise_equations: list[dict[str, Any]],
    v132_db_path: str | Path = DEFAULT_V132_DB_PATH,
    canonical_db_path: str | Path = CANONICAL_DB_PATH,
    existing_signatures: set[tuple[str, str]] | None = None,
) -> dict[str, Any]:
    """Deepen the 49 implicit equations, 180 L2 clauses, 26 L3 clauses, and salvaged clean equations.

    - Solves implicit equations with reversible multi-branch SymPy isolation (`solve_implicit_with_branches_v133`).
    - Links differential/ODE expressions to World Physique read-only capabilities with explicit boundary conditions.
    - Fetches authentic verbatim law-level conditions from canonical parent/neighbor nodes for L2 clauses.
    - Promotes to L4 ONLY when authentic law-level conditions + Pint homogeneity + `>= 2` applicable executed counter-examples pass!
    """
    wp_diff = inspect_world_physique_differential_support()
    sigs = set(existing_signatures or set())
    new_l4_contracts: list[ExecutableRelationContractV129] = []
    new_l4_meta: list[dict[str, Any]] = []
    implicit_records: list[dict[str, Any]] = []
    l2_deepening_log: list[dict[str, Any]] = []

    c132 = _open_ro(Path(v132_db_path))
    cc = _open_ro(Path(canonical_db_path))
    try:
        # 1. Deepen the 49 IMPLICIT_EQUATION items (differential/ODE + reversible multi-branch isolation)
        imp_rows = c132.execute(
            """
            SELECT candidate_id, source_family, source_node_id, source_ref, raw_expression,
                   domain_hint, title, context_excerpt, effective_tree_ids_json
            FROM work_queue_v132
            WHERE category_8 = 'IMPLICIT_EQUATION'
            ORDER BY candidate_id
            """
        ).fetchall()
        for cid, sfam, snid, sref, raw, dom, title, ctx, etrees_j in imp_rows:
            raw_s = (raw or "").strip()
            eff_trees = tuple(_safe_json(etrees_j, []))
            att_status = "VERIFIED_TREE34_ATTACHED" if eff_trees else "UNATTACHED_TREE34"
            if _DIFF_OR_INTEGRAL_RE.search(raw_s):
                # Differential / integral / limit law — classify honestly with World Physique capability link!
                ode_kind = "DIFFERENTIAL_OR_INTEGRAL_LAW"
                if "d p d y" in raw_s or "dp/dy" in raw_s.lower():
                    ode_kind = "FIRST_ORDER_EXPONENTIAL_ODE_BAROMETRIC"
                elif "d V d t" in raw_s or "dv/dt" in raw_s.lower():
                    ode_kind = "RATE_DIFFERENTIAL_DEFINITION_FLOW"
                elif "d F d A" in raw_s:
                    ode_kind = "LOCAL_DIFFERENTIAL_DEFINITION_PRESSURE"
                elif "lim" in raw_s.lower():
                    ode_kind = "LIMIT_CONTINUUM_DEFINITION_DENSITY"
                implicit_records.append(
                    {
                        "candidate_id": cid,
                        "source_ref": sref,
                        "raw_expression": raw_s[:220],
                        "classification": ode_kind,
                        "world_physique_linked": wp_diff["available"],
                        "world_physique_modules": [c["module"] for c in wp_diff["capabilities"][:2]],
                        "effective_trees": list(eff_trees),
                        "attachment_status": att_status,
                        "status": "PRESERVED_DIFFERENTIAL_MODEL_NOT_FORCED_SCALAR",
                    }
                )
            else:
                # Attempt clean algebraic multi-branch isolation if clean `=`
                iso = {"status": "NON_ALGEBRAIC_IMPLICIT_PRESERVED", "branches": []}
                if "=" in raw_s and "\\" not in raw_s:
                    vlist = re.findall(r"\b[A-Za-z][A-Za-z0-9_]{0,8}\b", raw_s)
                    if vlist:
                        iso = solve_implicit_with_branches_v133(raw_s, vlist[0])
                implicit_records.append(
                    {
                        "candidate_id": cid,
                        "source_ref": sref,
                        "raw_expression": raw_s[:220],
                        "classification": "ALGEBRAIC_IMPLICIT_OR_SUMMATION",
                        "isolation": iso,
                        "effective_trees": list(eff_trees),
                        "attachment_status": att_status,
                        "status": iso.get("status", "PRESERVED"),
                    }
                )

        # 2. Multi-branch isolation proof on salvaged Brody kinematics quadratic `x_t = x0 + v0*t + 0.5*a*t**2`
        for rec_n in recovered_noise_equations:
            eq_s = rec_n.get("recovered_equation", "")
            if not eq_s:
                continue
            vars_in = re.findall(r"\b[A-Za-z][A-Za-z0-9_]*\b", eq_s)
            # Test multi-branch isolation on secondary variable (e.g. `t` in quadratic kinematics -> 2 branches!)
            multi_iso = None
            for tv in vars_in[1:]:
                iso = solve_implicit_with_branches_v133(eq_s, tv)
                if iso.get("branch_count", 0) >= 2:
                    multi_iso = iso
                    break
            implicit_records.append(
                {
                    "candidate_id": rec_n["candidate_id"],
                    "source_ref": rec_n["source_ref"],
                    "raw_expression": eq_s,
                    "classification": "SALVAGED_FROM_NOISE_MULTIBRANCH_EQUATION" if multi_iso else "SALVAGED_FROM_NOISE_SCALAR",
                    "isolation": multi_iso or solve_implicit_with_branches_v133(eq_s, vars_in[0]),
                    "effective_trees": rec_n.get("effective_tree_ids", []),
                    "attachment_status": "VERIFIED_TREE34_ATTACHED" if rec_n.get("effective_tree_ids") else "UNATTACHED_TREE34",
                    "status": "ISOLATED_MULTI_BRANCH_PRESERVED" if multi_iso else "SALVAGED_EQUATION",
                }
            )

        # 3. Deepen the 180 L2 + 26 L3 clauses by fetching authentic verbatim law-level conditions from canonical DB!
        cand_rows = c132.execute(
            """
            SELECT candidate_id, source_family, source_node_id, source_ref, raw_expression,
                   recovered_equation, domain_hint, title, context_excerpt,
                   effective_tree_ids_json, maturity_level
            FROM work_queue_v132
            WHERE maturity_level IN ('L2_DIMENSIONALLY_CONSISTENT_ONLY', 'L3_SCIENTIFICALLY_SPECIFIED')
            ORDER BY maturity_level DESC, candidate_id
            """
        ).fetchall()

        for cid, sfam, snid, sref, raw, rec_eq, dom, title, ctx, etrees_j, prev_lvl in cand_rows:
            eff_trees = tuple(_safe_json(etrees_j, []))
            att_status = "VERIFIED_TREE34_ATTACHED" if eff_trees else "UNATTACHED_TREE34"
            eq_to_parse = (rec_eq or raw or "").strip()
            recs = reconstruct_expression_v130(eq_to_parse, source_tag=cid)
            if not recs or recs[0].reconstruction_status == "LOCKED":
                l2_deepening_log.append({"candidate_id": cid, "prev_level": prev_lvl, "outcome": "HELD_UNPARSEABLE"})
                continue
            cand = recs[0]
            ctx_blob = f"{dom or ''} {title or ''} {ctx or ''} {raw or ''}"
            disamb = disambiguate_strict_v132(cand, lexicon_by_symbol, ctx_blob)
            if disamb["status"] != "DISAMBIGUATED_HOMOGENEOUS" or disamb.get("exploration_truncated"):
                l2_deepening_log.append({"candidate_id": cid, "prev_level": prev_lvl, "outcome": f"HELD_{disamb['status']}"})
                continue

            # Fetch authentic verbatim law-level conditions from canonical node + neighbors + source text!
            auth_conds = _find_authentic_law_conditions_in_canonical(cc, str(snid or ""), raw or "", ctx or "")
            # For IUPAC L3 fraction equations (`x_B = n_B / n`, `w_B = m_B / m`), also include verbatim sense hypothesis!
            assign: dict[str, ExtractedSenseV132] = disamb["assignment"]
            lhs_sense = assign[cand.lhs_symbol]
            if not auth_conds and prev_lvl == LEVEL_L3_SCIENTIFICALLY_SPECIFIED and lhs_sense.exact_quote:
                auth_conds.append(
                    {
                        "source_id": lhs_sense.source_id,
                        "verbatim_quote": lhs_sense.exact_quote,
                        "quote_sha256": lhs_sense.quote_sha256,
                    }
                )

            if not auth_conds:
                l2_deepening_log.append(
                    {"candidate_id": cid, "prev_level": prev_lvl, "outcome": "HELD_L2_NO_AUTHENTIC_LAW_CONDITION_IN_SOURCE"}
                )
                continue

            # Build contract using real effective Tree34 attachments (honest () if unattached — NO default T11/T12/T26!)
            var_units: dict[str, str] = {}
            var_bounds: dict[str, str] = {}
            constants: dict[str, float] = {}
            constant_units: dict[str, str] = {}
            sign_domains: dict[str, str] = {}
            alias_map: dict[str, str] = {}
            used_aliases: set[str] = set()
            for sym, s in assign.items():
                al = s.canonical_alias
                if al in used_aliases:
                    al = f"{al}_{sym}"
                used_aliases.add(al)
                alias_map[sym] = al
                sign_domains[al] = s.sign_domain
                if s.parameter_role == ROLE_REFERENCE_CONSTANT and sym != cand.lhs_symbol and s.constant_value is not None:
                    constants[al] = float(s.constant_value)
                    constant_units[al] = s.unit_si
                else:
                    var_units[al] = s.unit_si
                    if s.source_attested_bound in (">0", ">=0", "0<=x<=1"):
                        var_bounds[al] = s.source_attested_bound

            target_al = alias_map[cand.lhs_symbol]
            rhs_al = cand.rhs_expression
            for sym, al in sorted(alias_map.items(), key=lambda kv: -len(kv[0])):
                rhs_al = re.sub(rf"\b{re.escape(sym)}\b", al, rhs_al)
            in_als = tuple(al for sym, al in alias_map.items() if sym != cand.lhs_symbol and al not in constants)
            if not in_als:
                continue

            # Deduplicate algebraically against V1.29..V1.32 + already promoted V1.33!
            try:
                expr_s = sp.simplify(_safe_sympy_parse(rhs_al, set(in_als) | set(constants.keys()) | {target_al}, allow_implicit_mul=False))
                sig = (target_al, sp.srepr(expr_s))
            except Exception:
                sig = (target_al, re.sub(r"\s+", "", rhs_al))
            if sig in sigs:
                l2_deepening_log.append({"candidate_id": cid, "prev_level": prev_lvl, "outcome": "DEDUP_ALREADY_OPERATIONAL"})
                continue

            contract_id = f"uwg_auto133_{re.sub(r'[^a-z0-9]+', '_', lhs_sense.domain)[:10]}_{target_al}_{_sha256(f'{cid}|{target_al}|{rhs_al}')[:8]}"
            kw_set = {lhs_sense.domain, target_al, lhs_sense.quantity_kind}
            for s in assign.values():
                kw_set.update(s.context_keywords[:3])

            contract = ExecutableRelationContractV129(
                contract_id=contract_id,
                canonical_node_id=str(snid or sref),
                source_rel_id=str(sref),
                label=f"{lhs_sense.quantity_name} ({target_al} = {rhs_al})",
                domain=lhs_sense.domain,
                tree_ids=eff_trees,  # Strictly real effective trees (may be empty -> UNATTACHED_TREE34, never fake default!)
                relation_kind="AUTO_V133_DEEPENED_LAW",
                validity_class=VALIDITY_STATIC_LAW,
                target_variable=target_al,
                input_variables=in_als,
                symbolic_equation=f"{target_al} = {rhs_al}",
                variable_units=var_units,
                variable_bounds=var_bounds,
                constants=constants,
                constant_units=constant_units,
                hypotheses=tuple(c["verbatim_quote"] for c in auth_conds[:4]),
                limits=(f"attachment_status={att_status}", f"authentic_source_condition_sha={auth_conds[0]['quote_sha256'][:12]}"),
                inversion_conditions=("sympy.solve + COG-RECIPROCAL-OUROBOROS",),
                invariants_required=(f"quantity_kind:{lhs_sense.quantity_kind}", "authentic_law_condition_verified", "dimensional_homogeneity_pint"),
                forbidden_regime_keywords=("singular", "turbulent_shock", "out_of_domain"),
                keywords=tuple(sorted(kw_set))[:18],
                provenance=f"v133:{sref} | cond_src={auth_conds[0]['source_id']} | sha={auth_conds[0]['quote_sha256'][:12]}",
            )

            ver = verify_v133_contract_operationally(contract, sign_domains)
            if ver["operational_verified"]:
                sigs.add(sig)
                new_l4_contracts.append(contract)
                new_l4_meta.append(
                    {
                        "contract_id": contract_id,
                        "prev_level": prev_lvl,
                        "source_ref": sref,
                        "domain": lhs_sense.domain,
                        "target_variable": target_al,
                        "symbolic_equation": contract.symbolic_equation,
                        "effective_trees": list(eff_trees),
                        "attachment_status": att_status,
                        "authentic_conditions": auth_conds,
                        "counterexamples_applicable_executed": ver["counterexamples_applicable_executed"],
                        "counterexamples_applicable_passed": ver["counterexamples_applicable_passed"],
                        "counterexamples_not_applicable_skipped": ver["counterexamples_not_applicable_skipped"],
                        "counterexamples_detail": ver["counterexamples_detail"],
                        "signed_real_variables": [v for v, sd in sign_domains.items() if sd == SIGN_SIGNED_REAL],
                    }
                )
                l2_deepening_log.append(
                    {
                        "candidate_id": cid,
                        "prev_level": prev_lvl,
                        "outcome": "PROMOTED_L4_AUTHENTIC_CONDITIONS_VERIFIED",
                        "contract_id": contract_id,
                    }
                )
            else:
                l2_deepening_log.append(
                    {
                        "candidate_id": cid,
                        "prev_level": prev_lvl,
                        "outcome": "HELD_L3_OPERATIONAL_OR_COUNTEREXAMPLE_GATE",
                        "detail": ver.get("forward_status"),
                    }
                )
    finally:
        c132.close()
        cc.close()

    outcome_counts: dict[str, int] = {}
    for row in l2_deepening_log:
        k = row["outcome"]
        outcome_counts[k] = outcome_counts.get(k, 0) + 1

    return {
        "world_physique_differential_support": wp_diff,
        "implicit_and_salvaged_count": len(implicit_records),
        "implicit_and_salvaged_records": implicit_records,
        "l2_l3_audited_count": len(l2_deepening_log),
        "l2_l3_outcomes": outcome_counts,
        "new_l4_contracts": new_l4_contracts,
        "new_l4_meta": new_l4_meta,
    }


def _regimes_compatible(dom1: str, dom2: str) -> tuple[bool, str]:
    f1 = _REGIME_FAMILY_MAP.get((dom1 or "").lower(), (dom1 or "unknown").lower())
    f2 = _REGIME_FAMILY_MAP.get((dom2 or "").lower(), (dom2 or "unknown").lower())
    if f1 == f2:
        return True, f"SAME_REGIME_FAMILY:{f1}"
    if frozenset({f1, f2}) in _COMPATIBLE_REGIME_PAIRS:
        return True, f"COMPATIBLE_BRIDGE:{f1}<->{f2}"
    return False, f"INCOMPATIBLE_REGIMES:{f1}_vs_{f2}"


def _joint_hypotheses_compatible(h1: tuple[str, ...], h2: tuple[str, ...]) -> tuple[bool, str, tuple[str, ...]]:
    joint = tuple(dict.fromkeys(list(h1) + list(h2)))
    low = " ".join(joint).lower()
    for a, b, code in _CONTRADICTORY_HYPOTHESIS_PAIRS:
        if a.replace("_", " ") in low and b.replace("_", " ") in low:
            return False, code, joint
    return True, "JOINT_HYPOTHESES_CONSISTENT", joint


def build_uncapped_cross_tree_chains_v133(
    contracts: list[ExecutableRelationContractV129],
    *,
    batch_size: int = 40,
) -> dict[str, Any]:
    """V1.33 Uncapped Persistent Cross-Tree Chain Engine (Section 5).

    - Removes the V1.32 fixed `80`-chain execution cap and processes ALL composed chains in batches!
    - At EVERY junction verifies:
      1. Pint unit compatibility,
      2. Quantity kind identity (compatible units alone like N*m vs J are REJECTED!),
      3. Context & regime compatibility,
      4. Joint hypotheses compatibility,
      5. Anti-Ouroboros cycle / circular re-derivation / single-source self-confirmation gate!
    - Traces real Tree34 attachments honestly (`UNATTACHED_TREE34` if absent — zero default!).
    """
    candidates: list[dict[str, Any]] = []
    composed_verified: list[dict[str, Any]] = []
    executed_e2e: list[dict[str, Any]] = []
    rejections: list[dict[str, Any]] = []

    by_id = {c.contract_id: c for c in contracts}

    for c1 in contracts:
        q1 = _detect_contract_quantity_kind(c1)
        u1 = c1.variable_units.get(c1.target_variable, "1")
        for c2 in contracts:
            if c1.contract_id == c2.contract_id:
                continue
            if c1.target_variable not in c2.input_variables:
                continue

            u2 = c2.variable_units.get(c1.target_variable, "1")
            q2 = _detect_contract_quantity_kind(c2)
            chain_id = f"ch133_{_sha256(f'{c1.contract_id}->{c2.contract_id}')[:14]}"
            eff_trees = sorted(set(c1.tree_ids) | set(c2.tree_ids))
            att_status = "VERIFIED_TREE34_ATTACHED" if eff_trees else "UNATTACHED_TREE34"
            in_vars = sorted((set(c1.input_variables) | set(c2.input_variables)) - {c1.target_variable})

            cand_rec = {
                "chain_id": chain_id,
                "chain_state": CHAIN_STATE_CANDIDATE,
                "hop_count": 2,
                "contracts": [c1.contract_id, c2.contract_id],
                "bridge_variable": c1.target_variable,
                "input_variables": in_vars,
                "output_variable": c2.target_variable,
                "effective_trees": eff_trees,
                "attachment_status": att_status,
                "cross_tree": len(eff_trees) >= 2,
            }
            candidates.append(cand_rec)

            # Gate 1: Anti-Ouroboros circular variable re-derivation (`output in inputs`)
            if c2.target_variable in set(c1.input_variables):
                rejections.append({**cand_rec, "reason_code": "ANTI_OUROBOROS_CIRCULAR_REDERIVATION", "detail": f"Circular loop: {c2.target_variable} is both input of {c1.contract_id} and output of {c2.contract_id}."})
                continue

            # Gate 2: Independent provenance check (cannot chain two copies of identical source node/expression)
            if c1.canonical_node_id == c2.canonical_node_id and c1.source_rel_id == c2.source_rel_id:
                rejections.append({**cand_rec, "reason_code": "ANTI_OUROBOROS_NON_INDEPENDENT_PROVENANCE", "detail": "Both hops originate from the exact same source record."})
                continue

            # Gate 3: Pint unit compatibility
            if not units_compatible_pint(u1, u2):
                rejections.append({**cand_rec, "reason_code": "JUNCTION_UNIT_MISMATCH", "detail": f"{u1} incompatible with {u2}"})
                continue

            # Gate 4: Quantity kind identity (compatible units alone are NOT sufficient — e.g. torque N*m != energy J!)
            pair_qk = frozenset({q1, q2})
            if any(bad.issubset(pair_qk) for bad in _ABUSIVE_ISODIMENSIONAL_PAIRS):
                rejections.append({**cand_rec, "reason_code": "JUNCTION_ISODIMENSIONAL_QUANTITY_KIND_CONFLICT", "detail": f"Abusive isodimensional junction: {q1} ({u1}) vs {q2} ({u2})."})
                continue

            # Gate 5: Context & regime compatibility
            reg_ok, reg_detail = _regimes_compatible(c1.domain, c2.domain)
            if not reg_ok:
                rejections.append({**cand_rec, "reason_code": "JUNCTION_REGIME_INCOMPATIBILITY", "detail": reg_detail})
                continue

            # Gate 6: Joint hypotheses consistency across both hops
            hyp_ok, hyp_detail, joint_hyps = _joint_hypotheses_compatible(c1.hypotheses, c2.hypotheses)
            if not hyp_ok:
                rejections.append({**cand_rec, "reason_code": hyp_detail, "detail": f"Conflicting joint hypotheses between {c1.contract_id} and {c2.contract_id}."})
                continue

            comp_rec = {
                **cand_rec,
                "chain_state": CHAIN_STATE_COMPOSED,
                "regime_check": reg_detail,
                "joint_hypotheses": list(joint_hyps[:6]),
                "independent_provenance_verified": True,
            }
            composed_verified.append(comp_rec)

    # Execute ALL composed chains in persistent batches (ZERO fixed 80 cap!)
    batches_run = 0
    for b_start in range(0, len(composed_verified), max(1, batch_size)):
        batches_run += 1
        batch = composed_verified[b_start : b_start + batch_size]
        for comp in batch:
            c1 = by_id[comp["contracts"][0]]
            c2 = by_id[comp["contracts"][1]]
            in_vals: dict[str, float] = {}
            for idx, v in enumerate(comp["input_variables"]):
                b1 = c1.variable_bounds.get(v)
                b2 = c2.variable_bounds.get(v)
                if b1 == "0<=x<=1" or b2 == "0<=x<=1":
                    in_vals[v] = 0.4 + 0.1 * (idx % 4)
                else:
                    in_vals[v] = 2.0 + float(idx)
            # Adjust for 0<=x<=1 target on hop 1 or hop 2
            if c1.variable_bounds.get(c1.target_variable) == "0<=x<=1" and len(c1.input_variables) >= 2:
                in_vals[c1.input_variables[0]] = 2.0
                in_vals[c1.input_variables[1]] = 5.0
            res = compose_transformations_v129([c1, c2], in_vals, c2.target_variable)
            if res.get("status") == "COMPOSED_CHAIN_EXECUTED_VALID" and res.get("full_chain_reciprocity_verified"):
                executed_e2e.append(
                    {
                        **comp,
                        "chain_state": CHAIN_STATE_EXECUTED,
                        "e2e_final_value": res.get("final_value"),
                        "e2e_final_unit": res.get("final_unit"),
                        "reciprocity_verified": True,
                    }
                )

    rejection_by_code: dict[str, int] = {}
    for r in rejections:
        rc = r["reason_code"]
        rejection_by_code[rc] = rejection_by_code.get(rc, 0) + 1

    unattached_e2e = sum(1 for c in executed_e2e if c["attachment_status"] == "UNATTACHED_TREE34")
    return {
        "counts": {
            "chain_candidates_total": len(candidates),
            "chain_composed_verified_total": len(composed_verified),
            "chain_executed_end_to_end_total": len(executed_e2e),
            "chain_executed_cross_tree_total": sum(1 for c in executed_e2e if c["cross_tree"]),
            "chain_executed_unattached_tree34_total": unattached_e2e,
            "rejections_total": len(rejections),
            "rejections_by_code": rejection_by_code,
            "execution_batches_completed": batches_run,
            "fixed_cap_removed": True,
        },
        "composed_verified": composed_verified,
        "executed_end_to_end": executed_e2e,
        "rejections": rejections,
    }
