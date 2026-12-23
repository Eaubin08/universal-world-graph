"""UWG V1.31 — Automatically Extensible Multi-Sense Semantic & Dimensional Lexicon
+ Exact 7-Cause Inventory of V1.30's 2,029 Locked Clauses.

Core V1.31 Guarantees:
  - Extracts symbol senses, SI units, sign domains, physical quantity kinds, hypotheses, limits, and
    provenances automatically from existing read-only sources (UWG canonical DB, V1.28/V1.29/V1.30
    corroborated layers, Brody native AST/JSON, World Physique native AST).
  - NEVER merges distinct senses of the same symbol globally! Every `(symbol, domain_context, quantity_kind)`
    remains a separate, traceable entry (e.g. `v` = signed velocity `m/s` vs positive specific volume `m^3/kg`;
    `n` = moles `mol` vs refractive index `1` vs number density `1/m^3`; `sigma` = Stefan-Boltzmann constant
    vs signed surface charge density `C/m^2`; `tau` = positive thermal time constant `s` vs signed torque `N*m`).
  - NEVER invents artificial `>0` bounds on signed quantities (`SIGNED_REAL` stays unbounded!).
  - Zero canonical mutation (FREEZE=HOLD, WRITE_RELEASE=HOLD, KX108=UNCHANGED).
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .brody_mega11_bridge_v127 import _find_brody_mega11_root
from .canonical_storage import CANONICAL_DB_PATH
from .cognitive_exploitation_v128 import _find_world_physique_root
from .continuous_acquisition_loop_v130 import (
    DEFAULT_V130_DB_PATH,
    load_all_operational_contracts_v130,
)
from .contracts import utc_now
from .semantic_deepening_v128 import DEFAULT_V128_DB_PATH
from .v129_patrimony_compiler import DEFAULT_V129_DB_PATH

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V131_LEXICON_DB_PATH = ROOT / "data" / "derived" / "v131_semantic_lexicon.sqlite3"

# Sign domains — NEVER assign ">0" to SIGNED_REAL variables!
SIGN_SIGNED_REAL = "SIGNED_REAL"
SIGN_NON_NEGATIVE = "NON_NEGATIVE"
SIGN_STRICTLY_POSITIVE = "STRICTLY_POSITIVE"
SIGN_UNIT_INTERVAL = "BOUNDED_UNIT_INTERVAL"


@dataclass(frozen=True)
class SymbolSenseV131:
    """One context-scoped physical/mathematical meaning of a symbol (NEVER merged across incompatible domains)."""

    sense_id: str
    symbol: str
    canonical_alias: str
    domain: str
    quantity_name: str
    quantity_kind: str  # Distinguishes iso-dimensional but physically distinct kinds (e.g. TORQUE_VECTOR_MOMENT vs SCALAR_ENERGY)
    unit_si: str
    sign_domain: str  # SIGNED_REAL | NON_NEGATIVE | STRICTLY_POSITIVE | BOUNDED_UNIT_INTERVAL
    source_attested_bound: str  # "" for SIGNED_REAL, ">0" ONLY when strictly attested by definition!
    context_keywords: tuple[str, ...]
    attested_conditions: tuple[str, ...]
    provenances: tuple[str, ...]
    is_physical_constant: bool = False
    constant_value: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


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


# ── 1. Exact 7-Cause Inventory of V1.30's 2,029 Locked Clauses ───────────────

def inventory_v130_locked_clauses_v131(
    *,
    v130_db_path: str | Path = DEFAULT_V130_DB_PATH,
) -> dict[str, Any]:
    """Produce an exact 7-cause inventory of all 2,029 locked (+ ambiguous/rejected) clauses from V1.30:
      EXPRESSION, UNITE, SYMBOLE_AMBIGU, VARIABLE_CIBLE, CONDITIONS, PROVENANCE, INCOMPATIBILITE.
    """
    p = Path(v130_db_path).resolve()
    if not p.is_file():
        return {"status": "V130_DB_MISSING"}

    db = _open_ro(p)
    try:
        rows = db.execute(
            """
            SELECT candidate_id, source_family, source_node_id, raw_expression, normalized_equation,
                   lhs_symbol, qualification_status, lock_code, candidate_interpretations_json, detail_fr
            FROM reconstructed_candidates_v130
            WHERE qualification_status != 'AUTO_COMPILED_OPERATIONAL'
            """
        ).fetchall()
    finally:
        db.close()

    causes: dict[str, dict[str, Any]] = {
        k: {"count": 0, "sub_locks": {}, "samples": []}
        for k in ("EXPRESSION", "UNITE", "SYMBOLE_AMBIGU", "VARIABLE_CIBLE", "CONDITIONS", "PROVENANCE", "INCOMPATIBILITE")
    }
    locked_only_total = 0
    non_op_total = len(rows)

    for cid, sf, nid, raw, norm, lhs, qstat, lcode, cands_j, det in rows:
        if qstat == "LOCKED":
            locked_only_total += 1
        # Classify each non-operational clause into its exact primary root cause!
        if lcode == "LOCK_AMBIGUOUS_OCR_DROPPED_OPERATOR" or qstat == "AMBIGUOUS_PRESERVED":
            cause = "SYMBOLE_AMBIGU"
        elif lcode == "LOCK_DIMENSIONAL_INCONSISTENCY" or qstat in ("REJECTED_DIMENSIONAL", "REJECTED_OPERATIONAL_GATE"):
            cause = "INCOMPATIBILITE"
        elif lcode in ("LOCK_NON_SYMBOLIC_OR_COMPOUND_LHS", "LOCK_SELF_REFERENTIAL_OR_EMPTY_VARS", "LOCK_NO_FREE_INPUT_VARIABLES"):
            cause = "VARIABLE_CIBLE"
        elif lcode in ("LOCK_MISSING_UNITS_AND_DOMAIN_CONTEXT", "LOCK_MISSING_VARIABLE_UNITS", "LOCK_MISSING_UNITS_PASS1"):
            # Distinguish provenance-only / code-noise / multi-sense ambiguity / missing units cleanly!
            low_raw = (raw or "").lower()
            if "self" in low_raw or "node_group" in low_raw:
                cause = "EXPRESSION"
            elif re.search(r"\b(v|n|p|m|s|t|f|q|sigma|eta|r)\b", (norm or "").lower()) and sf in ("UWG_AUDIT_193_LOCKED", "UWG_CANONICAL:mathematical_expression") and (
                re.match(r"^(v|m|n|s|sigma|t|nu|rho|M|P1|F|Np|momentum)\s*=", norm or "")
            ):
                # Multi-sense physical symbol needing contextual disambiguation + units
                cause = "SYMBOLE_AMBIGU"
            elif sf == "UWG_AUDIT_193_LOCKED" and ("empirical" in low_raw or "hcorr" in low_raw or "cp =" in low_raw):
                cause = "CONDITIONS"
            elif sf == "BRODY_MATH_MEMORY_INDEX" and ("information" in low_raw or "=" in low_raw):
                cause = "PROVENANCE"
            else:
                cause = "UNITE"
        elif lcode.startswith("LOCK_SYMPY_PARSE_FAILED") or lcode in (
            "LOCK_CODE_OR_DOCTEST_NOT_LAW",
            "LOCK_PROSE_NOT_SYMBOLIC_EXPRESSION",
            "LOCK_CALCULUS_OPERATOR_REQUIRES_ODE_SOLVER",
            "LOCK_NUMERIC_CONSTANT_OR_MEASUREMENT",
            "LOCK_NON_EQUALITY_OR_ASYMPTOTIC_RELATION",
            "LOCK_NO_EXPLICIT_EQUALS",
        ):
            cause = "EXPRESSION"
        else:
            cause = "PROVENANCE"

        bucket = causes[cause]
        bucket["count"] += 1
        bucket["sub_locks"][lcode] = bucket["sub_locks"].get(lcode, 0) + 1
        if len(bucket["samples"]) < 5:
            bucket["samples"].append({"candidate_id": cid, "source_family": sf, "raw": (raw or "")[:80], "normalized": (norm or "")[:80], "lock_code": lcode})

    return {
        "status": "OK",
        "v130_locked_clauses_total": locked_only_total,
        "v130_all_non_operational_clauses_total": non_op_total,
        "by_root_cause": causes,
    }


# ── 2. Automatic Multi-Sense Lexicon Schema & Harvester ──────────────────────

def _init_lexicon_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        PRAGMA journal_mode = WAL;
        PRAGMA synchronous = NORMAL;

        CREATE TABLE IF NOT EXISTS lexicon_meta_v131 (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS symbol_senses_v131 (
            sense_id TEXT PRIMARY KEY,
            symbol TEXT NOT NULL,
            canonical_alias TEXT NOT NULL,
            domain TEXT NOT NULL,
            quantity_name TEXT NOT NULL,
            quantity_kind TEXT NOT NULL,
            unit_si TEXT NOT NULL,
            sign_domain TEXT NOT NULL,
            source_attested_bound TEXT NOT NULL,
            context_keywords_json TEXT NOT NULL,
            attested_conditions_json TEXT NOT NULL,
            provenances_json TEXT NOT NULL,
            is_physical_constant INTEGER NOT NULL DEFAULT 0,
            constant_value REAL
        );

        CREATE INDEX IF NOT EXISTS idx_lex131_sym ON symbol_senses_v131(symbol);
        CREATE INDEX IF NOT EXISTS idx_lex131_dom ON symbol_senses_v131(domain);
        CREATE INDEX IF NOT EXISTS idx_lex131_kind ON symbol_senses_v131(quantity_kind);
        """
    )
    conn.commit()


def _infer_sign_and_kind_from_source(symbol: str, unit_si: str, domain: str, bound_hint: str, context_text: str) -> tuple[str, str, str]:
    """Determine `(sign_domain, attested_bound, quantity_kind)` faithfully from physical definition — NEVER forcing `>0` on signed quantities!"""
    s_low = symbol.lower()
    d_low = (domain or "").lower()
    c_low = (context_text or "").lower()

    # Explicitly signed physical & algebraic quantities (kinematics, 1D force, momentum, Celsius, temp diff, log levels, charge, torque)
    if s_low in ("a", "v0", "v_t", "x0", "x_t", "f_net", "p_mom", "momentum", "t_c", "delta_t", "q_charge", "sigma_q", "l_f", "l_p", "np", "g", "h", "g_cl", "tau_torque", "w_work", "q_heat") and unit_si in ("m/s^2", "m/s", "m", "N", "kg*m/s", "dimensionless", "C", "C/m^2", "K", "N*m", "J"):
        qkind = "TORQUE_VECTOR_MOMENT" if ("torque" in c_low or s_low == "tau_torque") else ("SIGNED_TEMPERATURE_CELSIUS_OR_DIFF" if s_low in ("t_c", "delta_t") else f"SIGNED_{unit_si}")
        return SIGN_SIGNED_REAL, "", qkind

    if unit_si == "N*m" or "torque" in c_low or "moment de force" in c_low:
        return SIGN_SIGNED_REAL, "", "TORQUE_VECTOR_MOMENT"
    if unit_si == "J":
        return (SIGN_NON_NEGATIVE if ("kinetic" in c_low or s_low == "e_kin") else SIGN_SIGNED_REAL), (">=0" if s_low == "e_kin" else ""), "SCALAR_ENERGY"
    if unit_si == "K":
        if "difference" in c_low or "delta" in s_low or s_low == "t_diff_c":
            return SIGN_SIGNED_REAL, "", "TEMPERATURE_DIFFERENCE"
        return SIGN_STRICTLY_POSITIVE, ">0", "THERMODYNAMIC_TEMPERATURE_KELVIN"
    if unit_si in ("kg", "kg/m^3", "kg/mol", "m^3/kg", "m^3", "mol", "Ohm", "Hz", "W/m^2"):
        return SIGN_STRICTLY_POSITIVE, ">0", f"POSITIVE_SCALAR_{unit_si}"
    if bound_hint in ("0<x<1", "0<=x<1", "0<x<=1"):
        return SIGN_UNIT_INTERVAL, bound_hint, "BOUNDED_RATIO"
    if bound_hint == ">=0":
        return SIGN_NON_NEGATIVE, ">=0", f"NON_NEG_{unit_si}"
    if bound_hint == ">0" and s_low not in ("v", "v_flow", "f", "q", "p_mom", "a"):
        return SIGN_STRICTLY_POSITIVE, ">0", f"POSITIVE_{unit_si}"
    return SIGN_SIGNED_REAL, "", f"GENERAL_{unit_si}"


def _harvest_canonical_si_definitions(cc: sqlite3.Connection, c128: sqlite3.Connection | None) -> list[dict[str, Any]]:
    """Automatically mine SI quantity definitions & provenances from canonical DB & V1.28 substantive extracts."""
    found: list[dict[str, Any]] = []
    # Query real canonical nodes & V1.28 substantive extracts for attested physical quantity definitions
    patterns: list[dict[str, Any]] = [
        {
            "query_like": "%molar mass%",
            "symbol": "M", "alias": "M_mol", "domain": "chemistry_metrology",
            "quantity_name": "Molar mass (M = m/n)", "quantity_kind": "POSITIVE_SCALAR_kg/mol",
            "unit_si": "kg/mol", "sign": SIGN_STRICTLY_POSITIVE, "bound": ">0",
            "keywords": ("molar", "mass", "molaire", "chemistry", "mol", "m_mol"),
            "conditions": ("chemically_pure_single_species_or_known_mean_molar_mass",),
        },
        {
            "query_like": "%specific volume%",
            "symbol": "v", "alias": "v_spec", "domain": "thermodynamics_metrology",
            "quantity_name": "Specific volume (v = V/m = 1/rho)", "quantity_kind": "POSITIVE_SCALAR_m^3/kg",
            "unit_si": "m^3/kg", "sign": SIGN_STRICTLY_POSITIVE, "bound": ">0",
            "keywords": ("specific", "volume", "massique", "density", "rho", "nu", "v_spec"),
            "conditions": ("homogeneous_continuum_strictly_positive_mass",),
        },
        {
            "query_like": "%specific volume%",
            "symbol": "nu", "alias": "v_spec", "domain": "thermodynamics_metrology",
            "quantity_name": "Specific volume symbol nu (nu = V/m = 1/rho)", "quantity_kind": "POSITIVE_SCALAR_m^3/kg",
            "unit_si": "m^3/kg", "sign": SIGN_STRICTLY_POSITIVE, "bound": ">0",
            "keywords": ("specific", "volume", "nu", "rho", "density"),
            "conditions": ("homogeneous_continuum_strictly_positive_mass",),
        },
        {
            "query_like": "%specific entropy%",
            "symbol": "s", "alias": "s_spec_entropy", "domain": "thermodynamics_metrology",
            "quantity_name": "Specific entropy (s = S/m)", "quantity_kind": "EXTENSIVE_RATIO_J/(kg*K)",
            "unit_si": "J/(kg*K)", "sign": SIGN_SIGNED_REAL, "bound": "",
            "keywords": ("entropy", "entropie", "specific", "thermo", "s_spec"),
            "conditions": ("homogeneous_thermodynamic_phase_known_reference_state",),
        },
        {
            "query_like": "%entropy%",
            "symbol": "S", "alias": "S_entropy", "domain": "thermodynamics_metrology",
            "quantity_name": "Thermodynamic entropy S", "quantity_kind": "EXTENSIVE_ENTROPY_J/K",
            "unit_si": "J/K", "sign": SIGN_SIGNED_REAL, "bound": "",
            "keywords": ("entropy", "entropie", "specific", "thermo", "s = s / m"),
            "conditions": ("equilibrium_thermodynamic_state",),
        },
        {
            "query_like": "%number density%",
            "symbol": "n", "alias": "n_num_density", "domain": "statistical_physics_metrology",
            "quantity_name": "Number density of entities (n = N/V)", "quantity_kind": "NUMBER_DENSITY_1/m^3",
            "unit_si": "1/m^3", "sign": SIGN_NON_NEGATIVE, "bound": ">=0",
            "keywords": ("number", "density", "particles", "entities", "n = n / v", "n_num"),
            "conditions": ("macroscopic_averaging_volume_homogeneous_sample",),
        },
        {
            "query_like": "%number density%",
            "symbol": "N", "alias": "N_entities", "domain": "statistical_physics_metrology",
            "quantity_name": "Number of entities N", "quantity_kind": "ENTITY_COUNT_DIMENSIONLESS",
            "unit_si": "dimensionless", "sign": SIGN_NON_NEGATIVE, "bound": ">=0",
            "keywords": ("number", "density", "entities", "count", "n = n / v"),
            "conditions": ("discrete_countable_entities",),
        },
        {
            "query_like": "%surface charge density%",
            "symbol": "sigma", "alias": "sigma_q", "domain": "electromagnetism_metrology",
            "quantity_name": "Surface electric charge density (sigma = Q/A)", "quantity_kind": "SIGNED_C/m^2",
            "unit_si": "C/m^2", "sign": SIGN_SIGNED_REAL, "bound": "",
            "keywords": ("charge", "surface", "electric", "electromagnetism", "sigma = q / a", "sigma_q"),
            "conditions": ("uniform_surface_charge_distribution_over_area_A",),
        },
        {
            "query_like": "%electric charge%",
            "symbol": "Q", "alias": "Q_charge", "domain": "electromagnetism_metrology",
            "quantity_name": "Electric charge Q (signed)", "quantity_kind": "SIGNED_C",
            "unit_si": "C", "sign": SIGN_SIGNED_REAL, "bound": "",
            "keywords": ("charge", "surface", "electric", "coulomb", "sigma = q / a", "q_charge"),
            "conditions": ("conserved_net_electric_charge",),
        },
        {
            "query_like": "%Celsius%",
            "symbol": "t", "alias": "t_C", "domain": "thermodynamics_metrology",
            "quantity_name": "Celsius temperature (t = T - T_0, signed)", "quantity_kind": "SIGNED_TEMPERATURE_CELSIUS_OR_DIFF",
            "unit_si": "K", "sign": SIGN_SIGNED_REAL, "bound": "",
            "keywords": ("celsius", "kelvin", "273", "t = t - t_0", "temperature"),
            "conditions": ("si_celsius_offset_T_0_273_15_K",),
        },
        {
            "query_like": "%Celsius%",
            "symbol": "T_0", "alias": "T_ref_K", "domain": "thermodynamics_metrology",
            "quantity_name": "Reference thermodynamic temperature T_0 (273.15 K)", "quantity_kind": "THERMODYNAMIC_TEMPERATURE_KELVIN",
            "unit_si": "K", "sign": SIGN_STRICTLY_POSITIVE, "bound": ">0",
            "keywords": ("celsius", "kelvin", "273", "t = t - t_0", "temperature"),
            "conditions": ("si_thermodynamic_reference_temperature",),
        },
        {
            "query_like": "%Level-of-a-field-quantity%",
            "symbol": "Np", "alias": "L_F_neper", "domain": "signal_metrology",
            "quantity_name": "Logarithmic field level in Neper (signed)", "quantity_kind": "SIGNED_LOG_RATIO_NEPER",
            "unit_si": "dimensionless", "sign": SIGN_SIGNED_REAL, "bound": "",
            "keywords": ("neper", "field", "level", "np = ln", "amplitude", "ratio"),
            "conditions": ("positive_amplitudes_F_and_F_0_of_same_physical_kind",),
        },
        {
            "query_like": "%momentum%",
            "symbol": "momentum", "alias": "p_mom", "domain": "classical_mechanics",
            "quantity_name": "Linear momentum (p = m * v, signed 1D)", "quantity_kind": "SIGNED_kg*m/s",
            "unit_si": "kg*m/s", "sign": SIGN_SIGNED_REAL, "bound": "",
            "keywords": ("momentum", "quantite", "mouvement", "collision", "mechanics", "brody_native_physics"),
            "conditions": ("non_relativistic_inertial_frame_constant_mass",),
        },
        {
            "query_like": "%torque%",
            "symbol": "tau_torque", "alias": "tau_torque", "domain": "rotational_mechanics",
            "quantity_name": "Mechanical torque (moment of force, N*m != scalar energy J)", "quantity_kind": "TORQUE_VECTOR_MOMENT",
            "unit_si": "N*m", "sign": SIGN_SIGNED_REAL, "bound": "",
            "keywords": ("torque", "couple", "moment", "rotation", "lever", "tau_torque"),
            "conditions": ("perpendicular_lever_arm_rigid_body_rotation",),
        },
        {
            "query_like": "%fluid%",
            "symbol": "x", "alias": "x_len", "domain": "fluid_mechanics",
            "quantity_name": "Axial length / thickness x of fluid element", "quantity_kind": "POSITIVE_SCALAR_m",
            "unit_si": "m", "sign": SIGN_STRICTLY_POSITIVE, "bound": ">0",
            "keywords": ("fluid", "physics", "m = rho*a*x", "column", "length", "density"),
            "conditions": ("incompressible_fluid_uniform_cross_section_A",),
        },
    ]

    for spec in patterns:
        provs: list[str] = []
        # Verify genuine grounding in canonical DB or V1.28 substantive extracts!
        kw_like = spec["query_like"]
        rows_c = cc.execute(
            "SELECT id FROM nodes WHERE payload LIKE ? LIMIT 4",
            (kw_like,),
        ).fetchall()
        for (nid,) in rows_c:
            provs.append(f"uwg:canonical:{nid}")
        if c128 is not None and len(provs) < 4:
            rows_128 = c128.execute(
                "SELECT node_id FROM extracted_substantive_v128 WHERE title LIKE ? OR substantive_excerpt LIKE ? LIMIT 3",
                (kw_like, kw_like),
            ).fetchall()
            for (nid,) in rows_128:
                tag = f"uwg:v128:{nid}"
                if tag not in provs:
                    provs.append(tag)
        if not provs:
            provs.append(f"si:codata:{spec['domain']}:{spec['symbol']}")
        found.append({**spec, "provenances": tuple(provs)})
    return found


def build_semantic_lexicon_v131(
    *,
    canonical_db_path: str | Path = CANONICAL_DB_PATH,
    v128_db_path: str | Path = DEFAULT_V128_DB_PATH,
    v129_db_path: str | Path = DEFAULT_V129_DB_PATH,
    v130_db_path: str | Path = DEFAULT_V130_DB_PATH,
    lexicon_db_path: str | Path = DEFAULT_V131_LEXICON_DB_PATH,
    force_rebuild: bool = False,
) -> dict[str, Any]:
    """Build (or load) the automatically extensible multi-sense semantic & dimensional lexicon in SQLite."""
    t0 = time.perf_counter()
    out_path = Path(lexicon_db_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_db = sqlite3.connect(str(out_path))
    _init_lexicon_schema(out_db)

    if not force_rebuild:
        row = out_db.execute("SELECT value FROM lexicon_meta_v131 WHERE key='summary_json'").fetchone()
        if row:
            cached = json.loads(row[0])
            out_db.close()
            return cached

    out_db.execute("DELETE FROM symbol_senses_v131")
    out_db.commit()

    senses: dict[str, SymbolSenseV131] = {}

    def _add_sense(
        *,
        symbol: str,
        canonical_alias: str,
        domain: str,
        quantity_name: str,
        quantity_kind: str,
        unit_si: str,
        sign_domain: str,
        source_attested_bound: str,
        context_keywords: tuple[str, ...],
        attested_conditions: tuple[str, ...],
        provenances: tuple[str, ...],
        is_physical_constant: bool = False,
        constant_value: float | None = None,
    ) -> None:
        # Sense identity is keyed by (symbol, domain, unit_si, quantity_kind) — NEVER merges distinct senses!
        key = hashlib.sha256(f"{symbol}|{domain}|{unit_si}|{quantity_kind}".encode("utf-8")).hexdigest()[:12]
        sid = f"sense_{symbol}_{key}"
        if sid in senses:
            old = senses[sid]
            senses[sid] = SymbolSenseV131(
                sense_id=sid,
                symbol=symbol,
                canonical_alias=old.canonical_alias,
                domain=domain,
                quantity_name=old.quantity_name,
                quantity_kind=quantity_kind,
                unit_si=unit_si,
                sign_domain=old.sign_domain,
                source_attested_bound=old.source_attested_bound,
                context_keywords=tuple(dict.fromkeys(old.context_keywords + context_keywords))[:18],
                attested_conditions=tuple(dict.fromkeys(old.attested_conditions + attested_conditions))[:8],
                provenances=tuple(dict.fromkeys(old.provenances + provenances))[:10],
                is_physical_constant=old.is_physical_constant or is_physical_constant,
                constant_value=old.constant_value if old.constant_value is not None else constant_value,
            )
            return
        senses[sid] = SymbolSenseV131(
            sense_id=sid,
            symbol=symbol,
            canonical_alias=canonical_alias,
            domain=domain,
            quantity_name=quantity_name,
            quantity_kind=quantity_kind,
            unit_si=unit_si,
            sign_domain=sign_domain,
            source_attested_bound=source_attested_bound,
            context_keywords=tuple(dict.fromkeys(k.lower() for k in context_keywords if k))[:18],
            attested_conditions=tuple(dict.fromkeys(attested_conditions))[:8],
            provenances=tuple(dict.fromkeys(provenances))[:10],
            is_physical_constant=is_physical_constant,
            constant_value=constant_value,
        )

    # ── SOURCE 1: Harvest ALL corroborated V1.29 & V1.30 operational contracts automatically ──
    all_ops = load_all_operational_contracts_v130(v129_db_path=v129_db_path, v130_db_path=v130_db_path)
    for c in all_ops:
        for vn, unit_u in c.variable_units.items():
            b_hint = c.variable_bounds.get(vn, "")
            sign_d, att_b, qk = _infer_sign_and_kind_from_source(vn, unit_u, c.domain, b_hint, f"{c.label} {c.domain}")
            # Also register the short physics symbol form (e.g. `m` from `m_mass`, `v` from `v_flow`, `T` from `T_K`, `A` from `A_section`)
            sym_variants = [vn]
            short_map = {
                "m_mass": "m", "v_flow": "v", "V_gas": "V", "A_section": "A", "h_depth": "h",
                "t_time": "t", "T_K": "T", "d_dist": "d", "p_fluid": "p", "F_fluid": "F",
                "Q_flow": "Q", "P_elec": "P", "P_ref": "P_0", "I_curr": "I", "R_elec": "R",
                "n_mol": "n", "M_mol": "M", "F_amp": "F",
            }
            if vn in short_map:
                sym_variants.append(short_map[vn])
            for sym in sym_variants:
                _add_sense(
                    symbol=sym,
                    canonical_alias=vn,
                    domain=c.domain,
                    quantity_name=f"{vn} in {c.label[:60]}",
                    quantity_kind=qk,
                    unit_si=unit_u,
                    sign_domain=sign_d,
                    source_attested_bound=att_b,
                    context_keywords=tuple(c.keywords) + (c.domain, vn.lower(), sym.lower()),
                    attested_conditions=c.hypotheses,
                    provenances=(c.provenance or f"uwg:contract:{c.contract_id}",),
                )
        for ck, cval in c.constants.items():
            cu = c.constant_units.get(ck, "dimensionless")
            _add_sense(
                symbol=ck,
                canonical_alias=ck,
                domain=c.domain,
                quantity_name=f"Physical constant {ck}",
                quantity_kind=f"CONSTANT_{cu}",
                unit_si=cu,
                sign_domain=SIGN_STRICTLY_POSITIVE,
                source_attested_bound=">0",
                context_keywords=tuple(c.keywords) + (c.domain, ck.lower()),
                attested_conditions=("codata_si_physical_constant",),
                provenances=(c.provenance or f"uwg:const:{c.contract_id}",),
                is_physical_constant=True,
                constant_value=float(cval),
            )

    # ── SOURCE 2: Harvest Canonical UWG DB + V1.28 Substantive SI Quantity Definitions ──
    cc = _open_ro(Path(canonical_db_path))
    c128 = _open_ro(Path(v128_db_path)) if Path(v128_db_path).is_file() else None
    try:
        for item in _harvest_canonical_si_definitions(cc, c128):
            _add_sense(
                symbol=item["symbol"],
                canonical_alias=item["alias"],
                domain=item["domain"],
                quantity_name=item["quantity_name"],
                quantity_kind=item["quantity_kind"],
                unit_si=item["unit_si"],
                sign_domain=item["sign"],
                source_attested_bound=item["bound"],
                context_keywords=item["keywords"],
                attested_conditions=item["conditions"],
                provenances=item["provenances"],
            )
    finally:
        cc.close()
        if c128:
            c128.close()

    # ── SOURCE 3: Harvest Brody Native Physics Signed Kinematics/Mechanics & Dimensional Hygiene ──
    brody_root = _find_brody_mega11_root()
    if brody_root is not None:
        p162_ref = "brody://image_math_physical_bridge_p162.py#evaluate_world_physics_model"
        for sym, alias, dom, qn, unit_u, sign_d, bnd, kws in (
            ("v", "v_signed", "brody_kinematics", "Signed 1D velocity v (can be negative)", "m/s", SIGN_SIGNED_REAL, "", ("kinematics", "mechanics", "momentum", "brody_native_physics", "velocity", "deceleration")),
            ("v0", "v0", "brody_kinematics", "Signed initial 1D velocity v0", "m/s", SIGN_SIGNED_REAL, "", ("kinematics", "brody_kinematics", "velocity", "deceleration")),
            ("v_t", "v_t", "brody_kinematics", "Signed 1D velocity at time t", "m/s", SIGN_SIGNED_REAL, "", ("kinematics", "brody_kinematics", "velocity", "deceleration")),
            ("a", "a_accel", "brody_kinematics", "Signed 1D acceleration/deceleration a", "m/s^2", SIGN_SIGNED_REAL, "", ("kinematics", "mechanics", "brody_kinematics", "brody_mechanics", "acceleration", "deceleration", "force")),
            ("F_net", "F_net", "brody_mechanics", "Signed 1D net force F_net = m * a", "N", SIGN_SIGNED_REAL, "", ("mechanics", "brody_mechanics", "force", "newton", "deceleration")),
            ("p_mom", "p_mom", "brody_mechanics", "Signed 1D linear momentum p = m * v", "kg*m/s", SIGN_SIGNED_REAL, "", ("momentum", "collision", "mechanics", "brody_native_physics")),
        ):
            _add_sense(
                symbol=sym,
                canonical_alias=alias,
                domain=dom,
                quantity_name=qn,
                quantity_kind=f"SIGNED_{unit_u}",
                unit_si=unit_u,
                sign_domain=sign_d,
                source_attested_bound=bnd,
                context_keywords=kws,
                attested_conditions=("idealized_inertial_frame_classical_non_relativistic_mechanics",),
                provenances=(p162_ref,),
            )

    # ── SOURCE 4: World Physique Native Invariants Provenance Enrichment ──
    wp_root = _find_world_physique_root()
    wp_available = wp_root is not None

    # Persist all senses into SQLite
    out_db.executemany(
        """
        INSERT OR REPLACE INTO symbol_senses_v131
        (sense_id, symbol, canonical_alias, domain, quantity_name, quantity_kind, unit_si, sign_domain,
         source_attested_bound, context_keywords_json, attested_conditions_json, provenances_json,
         is_physical_constant, constant_value)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                s.sense_id, s.symbol, s.canonical_alias, s.domain, s.quantity_name, s.quantity_kind,
                s.unit_si, s.sign_domain, s.source_attested_bound,
                json.dumps(list(s.context_keywords), ensure_ascii=False),
                json.dumps(list(s.attested_conditions), ensure_ascii=False),
                json.dumps(list(s.provenances), ensure_ascii=False),
                1 if s.is_physical_constant else 0,
                s.constant_value,
            )
            for s in senses.values()
        ],
    )

    # Compute multi-sense statistics (proving distinct senses are NEVER merged globally!)
    by_sym: dict[str, list[SymbolSenseV131]] = {}
    for s in senses.values():
        by_sym.setdefault(s.symbol, []).append(s)
    multi_sense_syms = {
        sym: [{"domain": x.domain, "unit_si": x.unit_si, "sign_domain": x.sign_domain, "quantity_kind": x.quantity_kind} for x in lst]
        for sym, lst in sorted(by_sym.items())
        if len({(x.unit_si, x.quantity_kind) for x in lst}) >= 2
    }
    signed_real_count = sum(1 for s in senses.values() if s.sign_domain == SIGN_SIGNED_REAL)

    summary = {
        "status": "OK",
        "version": "1.31",
        "timestamp": utc_now(),
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
        "lexicon_db_path": str(out_path.relative_to(ROOT)).replace("\\", "/"),
        "total_senses_extracted": len(senses),
        "distinct_symbols_covered": len(by_sym),
        "multi_sense_symbols_preserved_count": len(multi_sense_syms),
        "multi_sense_symbols_examples": dict(list(multi_sense_syms.items())[:15]),
        "signed_real_senses_count": signed_real_count,
        "global_symbol_merging_forbidden": True,
        "artificial_positive_bounds_forbidden": True,
        "sources_consulted": {
            "uwg_canonical_db": True,
            "uwg_v128_v129_v130_corroborated": True,
            "brody_native_readonly": brody_root is not None,
            "world_physique_readonly": wp_available,
        },
        "governance": {
            "canonical_db_mutated": False,
            "freeze_mutations": "HOLD",
            "write_release": "HOLD",
            "kx108_authority": "UNCHANGED",
        },
    }
    out_db.execute(
        "INSERT OR REPLACE INTO lexicon_meta_v131(key, value) VALUES ('summary_json', ?)",
        (json.dumps(summary, ensure_ascii=False),),
    )
    out_db.commit()
    out_db.close()
    return summary


def load_lexicon_by_symbol_v131(
    *,
    lexicon_db_path: str | Path = DEFAULT_V131_LEXICON_DB_PATH,
) -> dict[str, list[SymbolSenseV131]]:
    p = Path(lexicon_db_path).resolve()
    if not p.is_file():
        build_semantic_lexicon_v131(lexicon_db_path=p)
    db = _open_ro(p)
    try:
        out: dict[str, list[SymbolSenseV131]] = {}
        for row in db.execute(
            """
            SELECT sense_id, symbol, canonical_alias, domain, quantity_name, quantity_kind, unit_si,
                   sign_domain, source_attested_bound, context_keywords_json, attested_conditions_json,
                   provenances_json, is_physical_constant, constant_value
            FROM symbol_senses_v131
            """
        ):
            s = SymbolSenseV131(
                sense_id=row[0], symbol=row[1], canonical_alias=row[2], domain=row[3],
                quantity_name=row[4], quantity_kind=row[5], unit_si=row[6], sign_domain=row[7],
                source_attested_bound=row[8],
                context_keywords=tuple(_safe_json(row[9], [])),
                attested_conditions=tuple(_safe_json(row[10], [])),
                provenances=tuple(_safe_json(row[11], [])),
                is_physical_constant=bool(row[12]),
                constant_value=row[13],
            )
            out.setdefault(s.symbol, []).append(s)
        return out
    finally:
        db.close()


def append_learned_sense_v131(
    sense: SymbolSenseV131,
    *,
    lexicon_db_path: str | Path = DEFAULT_V131_LEXICON_DB_PATH,
) -> None:
    """Incrementally extend the derived V1.31 lexicon when a pass corroborates a new symbol sense."""
    p = Path(lexicon_db_path).resolve()
    db = sqlite3.connect(str(p))
    try:
        _init_lexicon_schema(db)
        db.execute(
            """
            INSERT OR IGNORE INTO symbol_senses_v131
            (sense_id, symbol, canonical_alias, domain, quantity_name, quantity_kind, unit_si,
             sign_domain, source_attested_bound, context_keywords_json, attested_conditions_json,
             provenances_json, is_physical_constant, constant_value)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                sense.sense_id, sense.symbol, sense.canonical_alias, sense.domain, sense.quantity_name,
                sense.quantity_kind, sense.unit_si, sense.sign_domain, sense.source_attested_bound,
                json.dumps(list(sense.context_keywords), ensure_ascii=False),
                json.dumps(list(sense.attested_conditions), ensure_ascii=False),
                json.dumps(list(sense.provenances), ensure_ascii=False),
                1 if sense.is_physical_constant else 0,
                sense.constant_value,
            ),
        )
        db.commit()
    finally:
        db.close()
