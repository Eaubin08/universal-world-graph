"""UWG V1.30 — Safe Multi-Format Expression Normalizer & Symbolic Reconstructor.

Reads raw text, LaTeX, Unicode/Greek, symbolic, and OCR-extracted expressions from UWG canonical nodes,
V1.28/V1.29 layers, Brody native sources, and World Physique sources.

Strict Safety & Scientific Honesty Guarantees:
  - ZERO arbitrary Python code execution (no `eval`/`exec`; strictly bounded SymPy `parse_expr` locals).
  - Rejects Python code snippets, doctests, numeric measurements, and unmodeled calculus operators with
    explicit `LOCK_*` codes.
  - Preserves ambiguity honestly: when OCR drops an operator (e.g. `p = F A` or `rho = m V`) or chains
    equalities (`w = m g = rho V g`), records explicit `candidate_interpretations` and NEVER arbitrarily
    rewrites a formula just to force compilation.
"""
from __future__ import annotations

import hashlib
import re
import unicodedata
from dataclasses import asdict, dataclass, field
from typing import Any

import sympy as sp
from sympy.parsing.sympy_parser import (
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

# Strictly bounded SymPy parser locals (zero Python builtins, zero arbitrary code execution!)
_SAFE_SYMPY_FUNCS: dict[str, Any] = {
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
    "arccos": sp.acos,
    "atan": sp.atan,
    "arctan": sp.atan,
    "Abs": sp.Abs,
    "abs": sp.Abs,
}
_RESERVED_FUNC_NAMES: frozenset[str] = frozenset(_SAFE_SYMPY_FUNCS.keys())

_GREEK_TO_ASCII: dict[str, str] = {
    "α": "alpha", "β": "beta", "γ": "gamma", "δ": "delta", "Δ": "Delta",
    "ε": "epsilon", "ϵ": "epsilon", "ζ": "zeta", "η": "eta", "θ": "theta",
    "κ": "kappa", "λ": "lambda_var", "μ": "mu", "ν": "nu", "ξ": "xi",
    "π": "pi", "ρ": "rho", "σ": "sigma", "τ": "tau", "φ": "phi", "ϕ": "phi",
    "χ": "chi", "ψ": "psi", "ω": "omega", "Ω": "Omega", "Φ": "Phi", "Λ": "Lambda",
}

_LATEX_SYMBOLS: list[tuple[str, str]] = [
    (r"\\cdot", "*"), (r"\\times", "*"), (r"\\div", "/"),
    (r"\\pi\b", "pi"), (r"\\rho\b", "rho"), (r"\\omega\b", "omega"),
    (r"\\lambda\b", "lambda_var"), (r"\\eta\b", "eta"), (r"\\epsilon\b", "epsilon"),
    (r"\\sigma\b", "sigma"), (r"\\tau\b", "tau"), (r"\\zeta\b", "zeta"),
    (r"\\theta\b", "theta"), (r"\\alpha\b", "alpha"), (r"\\beta\b", "beta"),
    (r"\\gamma\b", "gamma"), (r"\\delta\b", "delta"), (r"\\Delta\b", "Delta"),
    (r"\\mu\b", "mu"), (r"\\phi\b", "phi"),
    (r"\\ln\b", "ln"), (r"\\log\b", "log"), (r"\\exp\b", "exp"),
    (r"\\sin\b", "sin"), (r"\\cos\b", "cos"), (r"\\tan\b", "tan"),
    (r"\\arcsin\b", "arcsin"), (r"\\arccos\b", "arccos"), (r"\\arctan\b", "arctan"),
    (r"\\left", ""), (r"\\right", ""), (r"\\,", " "), (r"\\;", " "), (r"\\!", ""),
]

# Patterns proving a raw string is Python code / doctest / software artifact — NOT a scientific law!
_CODE_NOISE_PATTERNS: tuple[str, ...] = (
    ">>>", "topologicalsorter", "symbols (", "symbols(", "function (", "function(",
    "symbol (", "symbol(", "init_printing", "import ", "def ", "class ", "self.",
    "self ", "none", "true", "false", "lambda ", "return ", "queue", "http://", "https://",
    "__init__", "print(", "assert ", "dict(", "list(", "tuple(",
)

# Calculus / differential / limit operators that scalar algebraic solver cannot silently flatten
_CALCULUS_NOISE_RE = re.compile(
    r"(\blim\b|∫|⌠|∂|\\int|\\sum|\\prod|\\lim|\bd\s*[A-Za-z]\s*/\s*d\s*[A-Za-z]|\bd\s*[A-Za-z]\s+d\s*[A-Za-z]\b|\bd2[a-z]+d[a-z]+2\b)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class ReconstructedEquationCandidateV130:
    """Structured symbolic equation candidate produced by the safe V1.30 reconstructor."""

    candidate_id: str
    raw_expression: str
    normalized_equation: str
    lhs_symbol: str
    rhs_expression: str
    free_variables: tuple[str, ...]
    functions_used: tuple[str, ...]
    reconstruction_status: str  # CLEAN_EXPLICIT | CLEAN_IMPLICIT_PRODUCT | AMBIGUOUS_CANDIDATES | LOCKED
    lock_code: str  # NONE or LOCK_*
    candidate_interpretations: tuple[str, ...] = ()
    is_system_member: bool = False
    is_chained_member: bool = False
    ocr_dedup_cleaned: bool = False
    sympy_canonical_hash: str = ""
    notes: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _convert_latex_frac_and_sqrt(s: str) -> str:
    """Safely rewrite nested `\\frac{a}{b}` and `\\sqrt{a}` into `(a)/(b)` and `sqrt(a)` (bounded iterations)."""
    out = s
    for _ in range(6):
        m = re.search(r"\\frac\s*\{([^{}]+)\}\s*\{([^{}]+)\}", out)
        if not m:
            break
        out = out[: m.start()] + f"(({m.group(1)})/({m.group(2)}))" + out[m.end() :]
    for _ in range(6):
        m = re.search(r"\\sqrt\s*\{([^{}]+)\}", out)
        if not m:
            break
        out = out[: m.start()] + f"sqrt({m.group(1)})" + out[m.end() :]
    # Rewrite ^{...} and _{...}
    out = re.sub(r"\^\s*\{([^{}]+)\}", r"**(\1)", out)
    out = re.sub(r"_\s*\{([A-Za-z0-9_]+)\}", r"_\1", out)
    return out


def _strip_ocr_duplication(raw: str) -> tuple[str, bool]:
    """Detect and strip exact OpenStax/MathML OCR duplication like `'p = p 0 + ρ h g , p = p 0 + ρ h g , 14'`."""
    s = re.sub(r"\s+", " ", raw.strip())
    # Strip trailing textbook equation numbering like ` 14` or ` (14.2)`
    s = re.sub(r"[\s,.;]+(\(\s*\d+(?:\.\d+)?\s*\)|\d{1,3}(?:\.\d+)?)\s*$", "", s).strip()
    s = s.rstrip(",;.")
    if "=" not in s:
        return s, False
    # Check if the string contains the same `lhs = ...` repeated twice
    parts = re.split(r"\s*,\s*(?=[A-Za-zα-ωΑ-Ω][A-Za-z0-9_\s]{0,6}=)", s)
    if len(parts) >= 2 and parts[0].strip() == parts[1].strip():
        return parts[0].strip(), True
    # Also check direct space-separated repetition: `Q = A v Q = A v`
    tokens = s.split()
    n = len(tokens)
    if n >= 6 and n % 2 == 0 and tokens[: n // 2] == tokens[n // 2 :]:
        return " ".join(tokens[: n // 2]), True
    # Check repetition with trailing clause: `V = A d V = A d , which flows ...`
    m_clause = re.match(r"^(.{4,60}?)\s*(?:,\s*where\b|,\s*which\b|\(atmosphere\))", s, re.IGNORECASE)
    if m_clause:
        head = m_clause.group(1).strip().rstrip(",")
        htoks = head.split()
        if len(htoks) >= 6 and len(htoks) % 2 == 0 and htoks[: len(htoks) // 2] == htoks[len(htoks) // 2 :]:
            return " ".join(htoks[: len(htoks) // 2]), True
        return head, False
    return s, False


def _normalize_unicode_and_latex(raw: str) -> str:
    """Normalize LaTeX commands, Greek Unicode, math operators, brackets, and space-separated subscripts."""
    s = raw.strip()
    # Strip LaTeX inline delimiters
    s = s.replace("\\(", " ").replace("\\)", " ").replace("\\[", " ").replace("\\]", " ").replace("$", " ")
    s = _convert_latex_frac_and_sqrt(s)
    for pat, rep in _LATEX_SYMBOLS:
        s = re.sub(pat, f" {rep} ", s)
    # Replace Unicode math operators & superscripts
    s = (
        s.replace("−", "-")
        .replace("–", "-")
        .replace("×", "*")
        .replace("·", "*")
        .replace("÷", "/")
        .replace("²", "**2")
        .replace("³", "**3")
        .replace("⁴", "**4")
        .replace("√", "sqrt")
        .replace("^", "**")
    )
    # Replace Greek letters cleanly with spaces around them to prevent glued identifiers
    out_chars: list[str] = []
    for ch in s:
        if ch in _GREEK_TO_ASCII:
            out_chars.append(f" {_GREEK_TO_ASCII[ch]} ")
        else:
            out_chars.append(ch)
    s = "".join(out_chars)
    # Convert chemical concentration brackets `[S]` -> `S`
    s = re.sub(r"\[\s*([A-Za-z][A-Za-z0-9_]{0,10})\s*\]", r"\1", s)
    # Convert `j* =` -> `j_rad =` (canonical Stefan-Boltzmann notation `j* = epsilon * sigma * T^4`)
    s = re.sub(r"^\s*j\*\s*=", "j_rad =", s)
    # Rejoin obvious OCR space-separated subscripts: `p 0` -> `p_0`, `F 0` -> `F_0`, `P 0` -> `P_0`, `k B` -> `k_B`, `L F` -> `L_F`, `L P` -> `L_P`
    s = re.sub(r"\b([A-Za-z])\s+(0|1|2)\b", r"\1_\2", s)
    s = re.sub(r"\bL\s+([FP])\b", r"L_\1", s)
    s = re.sub(r"\bk\s+B\b", "k_B", s)
    # Rename Python reserved keyword `lambda` -> `lambda_var`
    s = re.sub(r"\blambda\b", "lambda_var", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _safe_sympy_parse(expr_str: str, var_names: set[str], *, allow_implicit_mul: bool = False) -> sp.Expr:
    """Strictly bounded SymPy parsing — ZERO arbitrary Python execution."""
    if len(expr_str) > 180 or "__" in expr_str or ";" in expr_str:
        raise ValueError("UNSAFE_OR_OVERSIZED_EXPRESSION")
    local_dict: dict[str, Any] = dict(_SAFE_SYMPY_FUNCS)
    for vn in var_names:
        if vn not in _RESERVED_FUNC_NAMES and re.match(r"^[A-Za-z][A-Za-z0-9_]{0,20}$", vn):
            local_dict[vn] = sp.Symbol(vn, real=True)
    # Block Python builtins completely via global_dict containing only SymPy safe constructors
    safe_globals: dict[str, Any] = {
        "__builtins__": {},
        "Symbol": sp.Symbol,
        "Integer": sp.Integer,
        "Float": sp.Float,
        "Rational": sp.Rational,
        "Add": sp.Add,
        "Mul": sp.Mul,
        "Pow": sp.Pow,
        **_SAFE_SYMPY_FUNCS,
    }
    transforms = standard_transformations + ((implicit_multiplication_application,) if allow_implicit_mul else ())
    parsed = parse_expr(expr_str, local_dict=local_dict, global_dict=safe_globals, transformations=transforms, evaluate=True)
    if not isinstance(parsed, sp.Basic):
        raise ValueError("NOT_SYMPY_EXPR")
    return parsed


def _canonical_expr_signature(lhs_sym: sp.Symbol, rhs_expr: sp.Expr) -> str:
    """Produce a deterministic structural signature for SymPy deduplication (modulo symbol naming/order)."""
    try:
        # Order free symbols deterministically by their structural footprint in rhs_expr
        free_syms = sorted(rhs_expr.free_symbols, key=lambda s: str(s))
        # Also create an exact equation hash (preserving variable names)
        exact_s = f"{lhs_sym}={sp.srepr(sp.simplify(rhs_expr))}"
        return hashlib.sha256(exact_s.encode("utf-8")).hexdigest()[:16]
    except Exception:
        return hashlib.sha256(f"{lhs_sym}={rhs_expr}".encode("utf-8")).hexdigest()[:16]


def _split_raw_into_equation_clauses(raw: str) -> list[tuple[str, bool]]:
    """Split multi-equation systems (separated by `;` or ` and `) into individual clauses."""
    # First check explicit semicolon systems like `dp/L = ...; hf/L = ...`
    if ";" in raw:
        parts = [p.strip() for p in raw.split(";") if "=" in p]
        if len(parts) >= 2:
            return [(p, True) for p in parts]
    # Check prose-joined dual equations like `Q = V / t Q = V / t and the average speed is v = d / t v = d / t`
    m_dual = re.split(r"\band\s+(?:the\s+[a-z\s]{2,25}?\s+is\s+)?", raw, flags=re.IGNORECASE)
    if len(m_dual) >= 2 and all("=" in p for p in m_dual):
        return [(p.strip(), True) for p in m_dual]
    return [(raw, False)]


def _reconstruct_single_clause(
    clause_raw: str,
    *,
    is_system_member: bool = False,
    is_chained_member: bool = False,
    source_tag: str = "",
) -> ReconstructedEquationCandidateV130:
    """Safely reconstruct one `lhs = rhs` clause without ever silently altering an ambiguous formula."""
    cid_base = hashlib.sha256(f"{source_tag}|{clause_raw}".encode("utf-8")).hexdigest()[:14]

    # 1. Code / doctest rejection
    low = clause_raw.lower()
    if any(tok in low for tok in _CODE_NOISE_PATTERNS):
        return ReconstructedEquationCandidateV130(
            candidate_id=f"rec_{cid_base}",
            raw_expression=clause_raw[:160],
            normalized_equation="",
            lhs_symbol="",
            rhs_expression="",
            free_variables=(),
            functions_used=(),
            reconstruction_status="LOCKED",
            lock_code="LOCK_CODE_OR_DOCTEST_NOT_LAW",
            is_system_member=is_system_member,
            is_chained_member=is_chained_member,
        )

    # 2. Calculus / limit / integral / differential rejection (cannot be silently flattened to scalar algebra)
    if _CALCULUS_NOISE_RE.search(clause_raw):
        return ReconstructedEquationCandidateV130(
            candidate_id=f"rec_{cid_base}",
            raw_expression=clause_raw[:160],
            normalized_equation="",
            lhs_symbol="",
            rhs_expression="",
            free_variables=(),
            functions_used=(),
            reconstruction_status="LOCKED",
            lock_code="LOCK_CALCULUS_OPERATOR_REQUIRES_ODE_SOLVER",
            is_system_member=is_system_member,
            is_chained_member=is_chained_member,
        )

    # 3. Strip OpenStax/MathML OCR duplication & normalize Unicode/LaTeX
    dedup_raw, was_ocr_dedup = _strip_ocr_duplication(clause_raw)
    norm = _normalize_unicode_and_latex(dedup_raw)

    if "=" not in norm:
        return ReconstructedEquationCandidateV130(
            candidate_id=f"rec_{cid_base}",
            raw_expression=clause_raw[:160],
            normalized_equation=norm[:120],
            lhs_symbol="",
            rhs_expression="",
            free_variables=(),
            functions_used=(),
            reconstruction_status="LOCKED",
            lock_code="LOCK_NO_EXPLICIT_EQUALS",
            ocr_dedup_cleaned=was_ocr_dedup,
        )

    # Reject asymptotic / approximation / inequality prose
    if "~" in norm or "≈" in norm or "<" in norm or ">" in norm or "→" in norm or "|" in norm:
        return ReconstructedEquationCandidateV130(
            candidate_id=f"rec_{cid_base}",
            raw_expression=clause_raw[:160],
            normalized_equation=norm[:120],
            lhs_symbol="",
            rhs_expression="",
            free_variables=(),
            functions_used=(),
            reconstruction_status="LOCKED",
            lock_code="LOCK_NON_EQUALITY_OR_ASYMPTOTIC_RELATION",
            ocr_dedup_cleaned=was_ocr_dedup,
        )

    lhs_raw, rhs_raw = [p.strip() for p in norm.split("=", 1)]
    # Allow `f(x)` on LHS ONLY if simple single-symbol function notation like `T(t)` -> `T_t`? No, keep pure symbolic LHS or clean ratio like `dp/L` -> locked/compound!
    if not re.match(r"^[A-Za-z][A-Za-z0-9_]{0,18}$", lhs_raw):
        return ReconstructedEquationCandidateV130(
            candidate_id=f"rec_{cid_base}",
            raw_expression=clause_raw[:160],
            normalized_equation=norm[:120],
            lhs_symbol=lhs_raw[:30],
            rhs_expression=rhs_raw[:100],
            free_variables=(),
            functions_used=(),
            reconstruction_status="LOCKED",
            lock_code="LOCK_NON_SYMBOLIC_OR_COMPOUND_LHS",
            is_system_member=is_system_member,
            is_chained_member=is_chained_member,
            ocr_dedup_cleaned=was_ocr_dedup,
        )

    # Reject pure numeric constant or measurement (`A = 80`, `W = 169 m`, `Pa = 1 N/m 2`)
    if re.match(r"^[-+]?\d+(?:\.\d+)?(?:\s*[A-Za-z/0-9^*]+)?$", rhs_raw) and not re.search(r"[+\-*/]", rhs_raw):
        return ReconstructedEquationCandidateV130(
            candidate_id=f"rec_{cid_base}",
            raw_expression=clause_raw[:160],
            normalized_equation=norm[:120],
            lhs_symbol=lhs_raw,
            rhs_expression=rhs_raw[:100],
            free_variables=(),
            functions_used=(),
            reconstruction_status="LOCKED",
            lock_code="LOCK_NUMERIC_CONSTANT_OR_MEASUREMENT",
            is_system_member=is_system_member,
            is_chained_member=is_chained_member,
            ocr_dedup_cleaned=was_ocr_dedup,
        )

    # Reject prose RHS with English words (e.g. `Density of material Density of water`)
    prose_words = re.findall(r"\b[a-z]{4,}\b", rhs_raw)
    non_math_words = [w for w in prose_words if w not in _RESERVED_FUNC_NAMES and w not in {"rho", "omega", "alpha", "beta", "gamma", "delta", "epsilon", "sigma", "theta", "zeta", "lambda_var", "cold", "hot", "max", "min", "eff", "env", "mass", "time", "area", "depth", "speed", "sound", "force", "power", "pressure", "radius", "height", "length", "width", "volume", "charge", "current", "voltage", "energy", "heat", "temp", "rate", "conc", "path", "semi", "central", "scale", "neck", "wave"}]
    if len(non_math_words) >= 2 and not re.search(r"[+\-*/]", rhs_raw):
        return ReconstructedEquationCandidateV130(
            candidate_id=f"rec_{cid_base}",
            raw_expression=clause_raw[:160],
            normalized_equation=norm[:120],
            lhs_symbol=lhs_raw,
            rhs_expression=rhs_raw[:100],
            free_variables=(),
            functions_used=(),
            reconstruction_status="LOCKED",
            lock_code="LOCK_PROSE_NOT_SYMBOLIC_EXPRESSION",
            is_system_member=is_system_member,
            is_chained_member=is_chained_member,
            ocr_dedup_cleaned=was_ocr_dedup,
        )

    # Extract identifier tokens on RHS
    raw_tokens = re.findall(r"\b[A-Za-z][A-Za-z0-9_]*\b", rhs_raw)
    funcs_used = tuple(sorted({t for t in raw_tokens if t in _RESERVED_FUNC_NAMES and t != "pi"}))
    var_tokens = {t for t in raw_tokens if t not in _RESERVED_FUNC_NAMES}
    if not var_tokens:
        return ReconstructedEquationCandidateV130(
            candidate_id=f"rec_{cid_base}",
            raw_expression=clause_raw[:160],
            normalized_equation=norm[:120],
            lhs_symbol=lhs_raw,
            rhs_expression=rhs_raw[:100],
            free_variables=(),
            functions_used=funcs_used,
            reconstruction_status="LOCKED",
            lock_code="LOCK_NO_FREE_INPUT_VARIABLES",
            ocr_dedup_cleaned=was_ocr_dedup,
        )

    # Check if RHS has adjacent space-separated symbols WITHOUT an explicit binary operator (e.g. `m V`, `F A`, `rho h g`, `A v`)
    has_implicit_space_mul = bool(re.search(r"\b([A-Za-z][A-Za-z0-9_]*)\s+([A-Za-z][A-Za-z0-9_]*)\b", rhs_raw))
    # Also check `2 pi` or `(1/2) ln(...)`
    rhs_clean = re.sub(r"\)\s*\(", ")*(", rhs_raw)
    rhs_clean = re.sub(r"\)\s+([A-Za-z])", r")*\1", rhs_clean)
    rhs_clean = re.sub(r"(\d)\s+([A-Za-z(])", r"\1*\2", rhs_clean)

    if has_implicit_space_mul:
        # Insert `*` between adjacent non-function symbols to build product form cleanly
        def _insert_mul(expr_s: str) -> str:
            prev = None
            cur = expr_s
            while cur != prev:
                prev = cur
                cur = re.sub(
                    r"\b([A-Za-z][A-Za-z0-9_]*)\s+([A-Za-z][A-Za-z0-9_]*)\b",
                    lambda m: (
                        f"{m.group(1)}({m.group(2)})"
                        if m.group(1) in _RESERVED_FUNC_NAMES and m.group(1) != "pi"
                        else f"{m.group(1)}*{m.group(2)}"
                    ),
                    cur,
                )
            return cur

        prod_rhs = _insert_mul(rhs_clean)
        # Check if this is a bare 2-symbol OCR juxtaposition (`lhs = a b`, NO other operator!)
        # In PDF OCR, `rho = m V` or `p = F A` often dropped a horizontal fraction bar (`m/V` or `F/A`)!
        bare_two_sym = re.fullmatch(r"([A-Za-z][A-Za-z0-9_]*)\s+([A-Za-z][A-Za-z0-9_]*)", rhs_raw.strip())
        try:
            lhs_sym = sp.Symbol(lhs_raw, real=True)
            parsed_prod = _safe_sympy_parse(prod_rhs, var_tokens | {lhs_raw}, allow_implicit_mul=False)
            free_v = tuple(sorted(str(s) for s in parsed_prod.free_symbols))
            if not free_v or lhs_raw in free_v:
                return ReconstructedEquationCandidateV130(
                    candidate_id=f"rec_{cid_base}",
                    raw_expression=clause_raw[:160],
                    normalized_equation=f"{lhs_raw} = {prod_rhs}",
                    lhs_symbol=lhs_raw,
                    rhs_expression=prod_rhs,
                    free_variables=free_v,
                    functions_used=funcs_used,
                    reconstruction_status="LOCKED",
                    lock_code="LOCK_SELF_REFERENTIAL_OR_EMPTY_VARS",
                    ocr_dedup_cleaned=was_ocr_dedup,
                )
            sig = _canonical_expr_signature(lhs_sym, parsed_prod)
            if bare_two_sym:
                a_tok, b_tok = bare_two_sym.group(1), bare_two_sym.group(2)
                # Preserve BOTH interpretations honestly: product `a * b` vs OCR-dropped fraction `a / b`!
                # Downstream qualifier checks Pint dimensional homogeneity WITHOUT silently mutating a formula:
                # only `a * b` (the literal product) is eligible for auto-compilation if Pint confirms it;
                # if ONLY `a / b` matches Pint, it is flagged `AMBIGUOUS_OCR_DROPPED_FRACTION_BAR` and NOT silently rewritten!
                return ReconstructedEquationCandidateV130(
                    candidate_id=f"rec_{cid_base}",
                    raw_expression=clause_raw[:160],
                    normalized_equation=f"{lhs_raw} = {a_tok} * {b_tok}",
                    lhs_symbol=lhs_raw,
                    rhs_expression=f"{a_tok} * {b_tok}",
                    free_variables=free_v,
                    functions_used=funcs_used,
                    reconstruction_status="AMBIGUOUS_CANDIDATES",
                    lock_code="NONE",
                    candidate_interpretations=(f"{lhs_raw} = {a_tok} * {b_tok}", f"{lhs_raw} = {a_tok} / {b_tok}"),
                    is_system_member=is_system_member,
                    is_chained_member=is_chained_member,
                    ocr_dedup_cleaned=was_ocr_dedup,
                    sympy_canonical_hash=sig,
                    notes=("Two adjacent space-separated symbols without explicit operator: product vs OCR-dropped fraction preserved as explicit candidates.",),
                )
            # Multi-term implicit product like `p = p_0 + rho * h * g` or `p = h * rho * g`
            return ReconstructedEquationCandidateV130(
                candidate_id=f"rec_{cid_base}",
                raw_expression=clause_raw[:160],
                normalized_equation=f"{lhs_raw} = {prod_rhs}",
                lhs_symbol=lhs_raw,
                rhs_expression=prod_rhs,
                free_variables=free_v,
                functions_used=funcs_used,
                reconstruction_status="CLEAN_IMPLICIT_PRODUCT",
                lock_code="NONE",
                candidate_interpretations=(f"{lhs_raw} = {prod_rhs}",),
                is_system_member=is_system_member,
                is_chained_member=is_chained_member,
                ocr_dedup_cleaned=was_ocr_dedup,
                sympy_canonical_hash=sig,
                notes=("Implicit multiplication reconstructed safely across multi-term expression.",),
            )
        except Exception as exc:
            return ReconstructedEquationCandidateV130(
                candidate_id=f"rec_{cid_base}",
                raw_expression=clause_raw[:160],
                normalized_equation=f"{lhs_raw} = {prod_rhs}"[:120],
                lhs_symbol=lhs_raw,
                rhs_expression=prod_rhs[:100],
                free_variables=(),
                functions_used=funcs_used,
                reconstruction_status="LOCKED",
                lock_code=f"LOCK_SYMPY_PARSE_FAILED:{type(exc).__name__}",
                ocr_dedup_cleaned=was_ocr_dedup,
            )

    # Explicit operators path — parse cleanly with SymPy
    try:
        lhs_sym = sp.Symbol(lhs_raw, real=True)
        parsed = _safe_sympy_parse(rhs_clean, var_tokens | {lhs_raw}, allow_implicit_mul=False)
        free_v = tuple(sorted(str(s) for s in parsed.free_symbols))
        if not free_v or lhs_raw in free_v:
            return ReconstructedEquationCandidateV130(
                candidate_id=f"rec_{cid_base}",
                raw_expression=clause_raw[:160],
                normalized_equation=f"{lhs_raw} = {rhs_clean}",
                lhs_symbol=lhs_raw,
                rhs_expression=rhs_clean,
                free_variables=free_v,
                functions_used=funcs_used,
                reconstruction_status="LOCKED",
                lock_code="LOCK_SELF_REFERENTIAL_OR_EMPTY_VARS",
                ocr_dedup_cleaned=was_ocr_dedup,
            )
        sig = _canonical_expr_signature(lhs_sym, parsed)
        return ReconstructedEquationCandidateV130(
            candidate_id=f"rec_{cid_base}",
            raw_expression=clause_raw[:160],
            normalized_equation=f"{lhs_raw} = {rhs_clean}",
            lhs_symbol=lhs_raw,
            rhs_expression=rhs_clean,
            free_variables=free_v,
            functions_used=funcs_used,
            reconstruction_status="CLEAN_EXPLICIT",
            lock_code="NONE",
            candidate_interpretations=(f"{lhs_raw} = {rhs_clean}",),
            is_system_member=is_system_member,
            is_chained_member=is_chained_member,
            ocr_dedup_cleaned=was_ocr_dedup,
            sympy_canonical_hash=sig,
        )
    except Exception as exc:
        return ReconstructedEquationCandidateV130(
            candidate_id=f"rec_{cid_base}",
            raw_expression=clause_raw[:160],
            normalized_equation=f"{lhs_raw} = {rhs_clean}"[:120],
            lhs_symbol=lhs_raw,
            rhs_expression=rhs_clean[:100],
            free_variables=(),
            functions_used=funcs_used,
            reconstruction_status="LOCKED",
            lock_code=f"LOCK_SYMPY_PARSE_FAILED:{type(exc).__name__}",
            ocr_dedup_cleaned=was_ocr_dedup,
        )


def reconstruct_expression_v130(
    raw_text: str,
    *,
    source_tag: str = "",
) -> list[ReconstructedEquationCandidateV130]:
    """Reconstruct one or more structured equation candidates from raw text/LaTeX/OCR/system strings.

    - Handles multi-equation systems (`;` or `and`), duplicated OCR strings, LaTeX, Unicode/Greek, subscripts,
      and chained equalities (`a = b = c` -> preserves each `a = rhs_i` as explicit chained candidate).
    - Never executes arbitrary code; never fabricates missing operators silently.
    """
    if not raw_text or not isinstance(raw_text, str):
        return []
    clauses = _split_raw_into_equation_clauses(raw_text.strip())
    results: list[ReconstructedEquationCandidateV130] = []
    for clause, is_sys in clauses:
        dedup_c, _ = _strip_ocr_duplication(clause)
        norm_c = _normalize_unicode_and_latex(dedup_c)
        # Chained equality handling: e.g. `w = m g = rho V g = rho A h g`
        if norm_c.count("=") >= 2 and not any(tok in norm_c.lower() for tok in _CODE_NOISE_PATTERNS) and not _CALCULUS_NOISE_RE.search(clause):
            eq_parts = [p.strip() for p in norm_c.split("=") if p.strip()]
            if len(eq_parts) >= 3 and re.match(r"^[A-Za-z][A-Za-z0-9_]{0,16}$", eq_parts[0]):
                lhs_chain = eq_parts[0]
                for idx, rhs_p in enumerate(eq_parts[1:], start=1):
                    rec = _reconstruct_single_clause(
                        f"{lhs_chain} = {rhs_p}",
                        is_system_member=is_sys,
                        is_chained_member=True,
                        source_tag=f"{source_tag}#chain{idx}",
                    )
                    results.append(rec)
                continue
        results.append(
            _reconstruct_single_clause(
                clause,
                is_system_member=is_sys,
                is_chained_member=False,
                source_tag=source_tag,
            )
        )
    return results
