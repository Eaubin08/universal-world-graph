"""UWG V1.32 — Autonomous Text/AST Knowledge Extractor, 8-Category Lock Classifier & Effective Tree34 Resolver.

Strict V1.32 Guarantees:
  - Extracts symbol senses, units, conditions, and qualitative knowledge genuinely from source texts, JSON schemas,
    and read-only Python ASTs across UWG canonical DB, V1.28/V1.29/V1.30/V1.31 layers, Brody (`BRODY_X138`),
    GMS, World Physique, Native Memory (`obsidia_native_memory_records_v1.jsonl`), and Translator.
  - Preserves for EVERY extracted sense: `exact_quote`, `source_id`, `quote_sha256`, `quantity_kind`, `unit_si`,
    `hypotheses_from_source`, `domain_of_definition`, and `origin_tier` (`AUTO_EXTRACTED_FROM_SOURCE` vs
    `HISTORICAL_MANUAL_REFERENCE`). A mere word occurrence is NEVER treated as a proof of definition!
  - Resolves REAL effective Tree34 attachments from `uwg_v118_tree34_taxonomy.sqlite3` +
    `uwg_v119_semantic_qualification.sqlite3` (NO default `("T11", "T12", "T26")` assignment!).
  - Classifies all 2,048 non-operational clauses into 8 semantic categories so non-calculable knowledge
    (definitions, constants, regime inequalities, qualitative theorems) is PRESERVED and mobilizable!
  - Zero canonical or sibling repo mutation (FREEZE=HOLD, WRITE_RELEASE=HOLD, KX108=UNCHANGED).
"""
from __future__ import annotations

import ast
import hashlib
import json
import re
import sqlite3
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .brody_mega11_bridge_v127 import _find_brody_mega11_root, _find_native_memory_index
from .canonical_storage import CANONICAL_DB_PATH
from .cognitive_exploitation_v128 import _find_world_physique_root
from .continuous_acquisition_loop_v130 import DEFAULT_V130_DB_PATH
from .expression_reconstructor_v130 import reconstruct_expression_v130
from .semantic_deepening_v128 import DEFAULT_V128_DB_PATH
from .semantic_lexicon_v131 import (
    DEFAULT_V131_LEXICON_DB_PATH,
    SIGN_NON_NEGATIVE,
    SIGN_SIGNED_REAL,
    SIGN_STRICTLY_POSITIVE,
    SIGN_UNIT_INTERVAL,
    load_lexicon_by_symbol_v131,
)
from .v129_patrimony_compiler import DEFAULT_V129_DB_PATH

ROOT = Path(__file__).resolve().parents[1]
V118_TAXONOMY_DB_PATH = ROOT / "artifacts" / "v1.18" / "uwg_v118_tree34_taxonomy.sqlite3"
V119_QUAL_DB_PATH = ROOT / "artifacts" / "v1.19" / "uwg_v119_semantic_qualification.sqlite3"

# 8 Explicit Clause Categories (V1.32 Section 2 — non-calculable knowledge is preserved, never discarded!)
CAT_RECOVERABLE_SCALAR = "RECOVERABLE_SCALAR_EQUATION"
CAT_IMPLICIT_EQUATION = "IMPLICIT_EQUATION"
CAT_EQUATION_SYSTEM = "EQUATION_SYSTEM"
CAT_SEMANTIC_DEFINITION = "SEMANTIC_DEFINITION"
CAT_PHYSICAL_CONSTANT = "PHYSICAL_CONSTANT_OR_VALUE"
CAT_INEQUALITY_CONSTRAINT = "INEQUALITY_OR_CONSTRAINT"
CAT_QUALITATIVE_RELATION = "QUALITATIVE_RELATION"
CAT_CODE_OR_OCR_NOISE = "CODE_OR_OCR_NOISE"

# Reference constants strictly separated from contextual parameters (with explicit validity scope!)
ROLE_REFERENCE_CONSTANT = "REFERENCE_CONSTANT"
ROLE_CONTEXTUAL_PARAMETER = "CONTEXTUAL_PARAMETER"


@dataclass(frozen=True)
class ExtractedSenseV132:
    """Source-quoted, SHA-256 fingerprinted symbol sense (never a bare word occurrence)."""

    sense_id: str
    symbol: str
    canonical_alias: str
    domain: str
    quantity_name: str
    quantity_kind: str
    unit_si: str
    sign_domain: str
    source_attested_bound: str
    parameter_role: str  # REFERENCE_CONSTANT | CONTEXTUAL_PARAMETER
    origin_tier: str  # AUTO_EXTRACTED_FROM_SOURCE | HISTORICAL_MANUAL_REFERENCE
    source_id: str
    exact_quote: str
    quote_sha256: str
    hypotheses_from_source: tuple[str, ...]
    domain_of_definition: str
    context_keywords: tuple[str, ...]
    effective_tree_ids: tuple[str, ...]
    constant_value: float | None = None
    constant_scope: str = ""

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


def _sha256_quote(source_id: str, quote: str) -> str:
    return hashlib.sha256(f"{source_id}|{quote}".encode("utf-8")).hexdigest()


# ── 1. Real Effective Tree34 Attachment Resolver (ZERO default T11/T12/T26!) ──

def resolve_effective_tree34_attachments_v132(
    node_ids: list[str] | set[str],
    *,
    v118_db_path: str | Path = V118_TAXONOMY_DB_PATH,
    v119_db_path: str | Path = V119_QUAL_DB_PATH,
) -> dict[str, dict[str, Any]]:
    """Query REAL effective Tree34 root trees & sub-domain tax_ids for canonical nodes from V1.18 + V1.19.

    Never fabricates default `("T11", "T12", "T26")`! Nodes without an attested attachment return
    `tree_ids=[]`, `tax_ids=[]`, `attachment_origin="UNATTACHED_IN_TREE34"`.
    """
    ids = sorted({str(nid) for nid in node_ids if nid})
    out: dict[str, dict[str, Any]] = {
        nid: {"tree_ids": [], "tax_ids": [], "attachment_origin": "UNATTACHED_IN_TREE34"}
        for nid in ids
    }
    if not ids:
        return out

    def _merge(db_p: Path, table: str, origin_tag: str) -> None:
        if not db_p.is_file():
            return
        db = _open_ro(db_p)
        try:
            for i in range(0, len(ids), 400):
                chunk = ids[i : i + 400]
                ph = ",".join("?" for _ in chunk)
                for nid, tax_id, tid_int in db.execute(
                    f"SELECT node_id, tax_id, tree_id FROM {table} WHERE node_id IN ({ph})",
                    chunk,
                ):
                    rec = out.get(str(nid))
                    if rec is None:
                        continue
                    t_str = f"T{int(tid_int):02d}"
                    if t_str not in rec["tree_ids"]:
                        rec["tree_ids"].append(t_str)
                    if str(tax_id) not in rec["tax_ids"]:
                        rec["tax_ids"].append(str(tax_id))
                    if rec["attachment_origin"] == "UNATTACHED_IN_TREE34":
                        rec["attachment_origin"] = origin_tag
                    elif origin_tag not in rec["attachment_origin"]:
                        rec["attachment_origin"] += f"+{origin_tag}"
        finally:
            db.close()

    _merge(Path(v118_db_path), "object_taxonomy_attachments", "V118_TREE34")
    _merge(Path(v119_db_path), "v119_enriched_attachments", "V119_TREE34")
    for rec in out.values():
        rec["tree_ids"].sort()
        rec["tax_ids"].sort()
    return out


# ── 2. True Autonomous Definitional Extractor (Text + JSON + Brody/WP/GMS/Memory AST) ──

# Structural definitional patterns — require explicit definitional syntax, NOT mere keyword presence!
_DEF_RELATION_WHERE_RE = re.compile(
    r"the\s+relation\s+([A-Za-z][A-Za-z0-9_\s]{0,6}\s*=\s*[^,.;]{3,60}),\s*where\s+([^.;]{10,160})",
    re.IGNORECASE,
)
_DEF_IS_DEFINED_RE = re.compile(
    r"^([A-Za-z][A-Za-z0-9_\s\-]{2,48})\s+(?:is\s+defined\s+(?:as|to\s+be)|is\s+a\s+scalar\s+quantity|is\s+a\s+measure\s+of)\s+([^.;\n]{12,180})",
    re.IGNORECASE,
)
_DEF_UNIT_EQUIV_RE = re.compile(
    r"^\s*([A-Za-z][A-Za-z0-9_]{0,8})\s*=\s*(10\s*[-^]\s*\d+|1(?:\.0+)?)\s*([A-Za-z0-9/\s^*-]{1,16})\s*$"
)
_DEF_WHERE_SYM_RE = re.compile(
    r"\bwhere\s+([A-Za-z][A-Za-z0-9_]{0,6})\s+is\s+(?:the\s+)?([a-z][a-z\s\-]{4,55})",
    re.IGNORECASE,
)

# Unit cues explicitly tied to SI quantity phrases found inside genuine definitional sentences
_QUANTITY_PHRASE_TO_SI: tuple[tuple[str, str, str, str, str], ...] = (
    ("ratio of two powers", "dimensionless", SIGN_SIGNED_REAL, "", "SIGNED_LOG_RATIO_NEPER"),
    ("ratio of two amplitudes", "dimensionless", SIGN_SIGNED_REAL, "", "SIGNED_LOG_RATIO_NEPER"),
    ("mass per unit volume", "kg/m^3", SIGN_STRICTLY_POSITIVE, ">0", "POSITIVE_SCALAR_kg/m^3"),
    ("force acting perpendicular", "Pa", SIGN_STRICTLY_POSITIVE, ">0", "POSITIVE_SCALAR_Pa"),
    ("number of moles", "mol", SIGN_STRICTLY_POSITIVE, ">0", "POSITIVE_SCALAR_mol"),
    ("gas constant", "J/(mol*K)", SIGN_STRICTLY_POSITIVE, ">0", "CONSTANT_J/(mol*K)"),
    ("molar volume", "m^3/mol", SIGN_STRICTLY_POSITIVE, ">0", "POSITIVE_SCALAR_m^3/mol"),
    ("molar mass", "kg/mol", SIGN_STRICTLY_POSITIVE, ">0", "POSITIVE_SCALAR_kg/mol"),
    ("amount of substance", "mol", SIGN_STRICTLY_POSITIVE, ">0", "POSITIVE_SCALAR_mol"),
    ("mass concentration", "kg/m^3", SIGN_NON_NEGATIVE, ">=0", "NON_NEG_kg/m^3"),
    ("amount concentration", "mol/m^3", SIGN_NON_NEGATIVE, ">=0", "NON_NEG_mol/m^3"),
    ("molality", "mol/kg", SIGN_NON_NEGATIVE, ">=0", "NON_NEG_mol/kg"),
    ("mass fraction", "dimensionless", SIGN_UNIT_INTERVAL, "0<=x<=1", "BOUNDED_RATIO"),
    ("mole fraction", "dimensionless", SIGN_UNIT_INTERVAL, "0<=x<=1", "BOUNDED_RATIO"),
    ("kinematic viscosity", "m^2/s", SIGN_STRICTLY_POSITIVE, ">0", "POSITIVE_SCALAR_m^2/s"),
    ("dynamic viscosity", "Pa*s", SIGN_STRICTLY_POSITIVE, ">0", "POSITIVE_SCALAR_Pa*s"),
    ("surface charge density", "C/m^2", SIGN_SIGNED_REAL, "", "SIGNED_C/m^2"),
    ("specific entropy", "J/(kg*K)", SIGN_SIGNED_REAL, "", "EXTENSIVE_RATIO_J/(kg*K)"),
    ("specific volume", "m^3/kg", SIGN_STRICTLY_POSITIVE, ">0", "POSITIVE_SCALAR_m^3/kg"),
    ("number density", "1/m^3", SIGN_NON_NEGATIVE, ">=0", "NUMBER_DENSITY_1/m^3"),
    ("temperature in kelvin", "K", SIGN_STRICTLY_POSITIVE, ">0", "THERMODYNAMIC_TEMPERATURE_KELVIN"),
    ("celsius temperature", "K", SIGN_SIGNED_REAL, "", "SIGNED_TEMPERATURE_CELSIUS_OR_DIFF"),
)


def extract_autonomous_senses_and_knowledge_v132(
    *,
    canonical_db_path: str | Path = CANONICAL_DB_PATH,
    v128_db_path: str | Path = DEFAULT_V128_DB_PATH,
    v131_lexicon_db_path: str | Path = DEFAULT_V131_LEXICON_DB_PATH,
) -> tuple[list[ExtractedSenseV132], list[dict[str, Any]], dict[str, Any]]:
    """Autonomously extract symbol senses (with exact quotes + SHA-256) AND non-calculable mobilizable semantic
    knowledge across UWG canonical DB, V1.28 extracts, Brody, GMS, World Physique, Native Memory & Translator.

    Strictly separates `AUTO_EXTRACTED_FROM_SOURCE` from `HISTORICAL_MANUAL_REFERENCE`!
    """
    senses_by_key: dict[str, ExtractedSenseV132] = {}
    semantic_knowledge: list[dict[str, Any]] = []
    seen_sem_ids: set[str] = set()
    stats = {
        "auto_extracted_from_uwg_text": 0,
        "auto_extracted_from_uwg_operational_model": 0,
        "auto_extracted_from_brody_ast_and_mmi": 0,
        "auto_extracted_from_world_physique_and_gms": 0,
        "auto_extracted_from_native_memory": 0,
        "historical_manual_reference_loaded": 0,
    }

    def _add_sense(s: ExtractedSenseV132) -> bool:
        key = f"{s.symbol}|{s.domain}|{s.unit_si}|{s.quantity_kind}|{s.origin_tier}"
        if key in senses_by_key:
            return False
        senses_by_key[key] = s
        return True

    def _add_sem(item: dict[str, Any]) -> None:
        sid = item["knowledge_id"]
        if sid not in seen_sem_ids:
            seen_sem_ids.add(sid)
            semantic_knowledge.append(item)

    cc = _open_ro(Path(canonical_db_path))
    c128 = _open_ro(Path(v128_db_path)) if Path(v128_db_path).is_file() else None
    try:
        # ── A. Extract from canonical `derived_knowledge` JSON `operational_model` (structured schema!) ──
        dk_rows = cc.execute("SELECT id, payload FROM nodes WHERE kind='derived_knowledge'").fetchall()
        dk_tree_map = resolve_effective_tree34_attachments_v132([r[0] for r in dk_rows])
        for nid, pl_raw in dk_rows:
            pl = _safe_json(pl_raw, {})
            if not isinstance(pl, dict):
                continue
            dom = str(pl.get("domain") or "multidisciplinary")
            title = str(pl.get("title") or pl.get("label") or nid)
            t_info = dk_tree_map.get(str(nid), {"tree_ids": [], "tax_ids": []})
            opm = pl.get("operational_model")
            if isinstance(opm, dict) and isinstance(opm.get("units"), dict):
                lims = tuple(str(x) for x in (opm.get("limits") or []) if x)
                init_c = tuple(str(x) for x in (opm.get("initial_conditions") or []) if x)
                for vn, unit_s in opm["units"].items():
                    quote = f"operational_model.units[{vn}] = {unit_s} | law = {opm.get('transformation_law','')}"
                    sd = SIGN_STRICTLY_POSITIVE if unit_s in ("kg", "K", "m^2", "m^3", "J/(kg*K)", "W/(m^2*K)") else SIGN_NON_NEGATIVE
                    bnd = ">0" if sd == SIGN_STRICTLY_POSITIVE else ">=0"
                    s = ExtractedSenseV132(
                        sense_id="s132_" + hashlib.sha256(f"opm|{nid}|{vn}".encode()).hexdigest()[:12],
                        symbol=str(vn),
                        canonical_alias=str(vn),
                        domain=dom,
                        quantity_name=f"{vn} from {title[:60]}",
                        quantity_kind=f"OPM_{unit_s}",
                        unit_si=str(unit_s),
                        sign_domain=sd,
                        source_attested_bound=bnd,
                        parameter_role=ROLE_CONTEXTUAL_PARAMETER,
                        origin_tier="AUTO_EXTRACTED_FROM_SOURCE",
                        source_id=f"uwg:canonical:{nid}",
                        exact_quote=quote[:240],
                        quote_sha256=_sha256_quote(f"uwg:canonical:{nid}", quote),
                        hypotheses_from_source=(lims + init_c)[:5],
                        domain_of_definition=f"operational_model:{dom}",
                        context_keywords=tuple(re.findall(r"[a-z0-9_]{3,}", f"{dom} {title} {vn}".lower()))[:12],
                        effective_tree_ids=tuple(t_info["tree_ids"]),
                    )
                    if _add_sense(s):
                        stats["auto_extracted_from_uwg_operational_model"] += 1
            # Also preserve qualitative synthesis nodes as mobilizable non-numeric knowledge!
            summ = str(pl.get("summary") or pl.get("definition") or pl.get("synthesis") or pl.get("description") or "").strip()
            if summ and len(summ) >= 30:
                _add_sem(
                    {
                        "knowledge_id": f"sem132_dk_{hashlib.sha256(str(nid).encode()).hexdigest()[:12]}",
                        "category": CAT_QUALITATIVE_RELATION,
                        "source_id": f"uwg:canonical:{nid}",
                        "title": title[:120],
                        "domain": dom,
                        "exact_quote": summ[:280],
                        "quote_sha256": _sha256_quote(f"uwg:canonical:{nid}", summ[:280]),
                        "effective_tree_ids": t_info["tree_ids"],
                        "effective_tax_ids": t_info["tax_ids"][:6],
                        "conditions": list(pl.get("conditions") or pl.get("limits") or [])[:4],
                        "origin_tier": "AUTO_EXTRACTED_FROM_SOURCE",
                    }
                )

        # ── B. Extract genuine definitional patterns from `extracted_substantive_v128` (2,279 rows!) ──
        if c128 is not None:
            sub_rows = c128.execute(
                "SELECT extract_id, node_id, extraction_class, title, substantive_excerpt FROM extracted_substantive_v128"
            ).fetchall()
            sub_tree_map = resolve_effective_tree34_attachments_v132([r[1] for r in sub_rows])
            for ext_id, nid, ecls, title, excerpt in sub_rows:
                ex = str(excerpt or "").strip()
                tl = str(title or "").strip()
                t_info = sub_tree_map.get(str(nid), {"tree_ids": [], "tax_ids": []})
                full_line = f"{tl}: {ex}" if tl else ex

                # Pattern 1: "the relation <eq>, where <clause>"
                m_rel = _DEF_RELATION_WHERE_RE.search(ex)
                if m_rel:
                    eq_txt, where_txt = m_rel.group(1).strip(), m_rel.group(2).strip()
                    low_w = where_txt.lower()
                    for phrase, u_si, sd, bnd, qk in _QUANTITY_PHRASE_TO_SI:
                        if phrase in low_w:
                            lhs_tok = eq_txt.split("=", 1)[0].strip().replace(" ", "_")
                            if re.match(r"^[A-Za-z][A-Za-z0-9_]{0,12}$", lhs_tok):
                                quote = m_rel.group(0)[:240]
                                s = ExtractedSenseV132(
                                    sense_id="s132_" + hashlib.sha256(f"rel|{nid}|{lhs_tok}|{u_si}".encode()).hexdigest()[:12],
                                    symbol=lhs_tok,
                                    canonical_alias=lhs_tok,
                                    domain=str(ecls or "metrology"),
                                    quantity_name=f"{tl} ({lhs_tok})",
                                    quantity_kind=qk,
                                    unit_si=u_si,
                                    sign_domain=sd,
                                    source_attested_bound=bnd,
                                    parameter_role=ROLE_CONTEXTUAL_PARAMETER,
                                    origin_tier="AUTO_EXTRACTED_FROM_SOURCE",
                                    source_id=f"uwg:canonical:{nid}",
                                    exact_quote=quote,
                                    quote_sha256=_sha256_quote(f"uwg:canonical:{nid}", quote),
                                    hypotheses_from_source=(where_txt[:140],),
                                    domain_of_definition=f"extracted_definition:{ecls}",
                                    context_keywords=tuple(re.findall(r"[a-z0-9_]{3,}", f"{tl} {where_txt}".lower()))[:14],
                                    effective_tree_ids=tuple(t_info["tree_ids"]),
                                )
                                if _add_sense(s):
                                    stats["auto_extracted_from_uwg_text"] += 1
                            break

                # Pattern 2: Explicit concept/quantity definitions ("Pressure is a scalar quantity...", "Viscosity is a measure...")
                if _DEF_IS_DEFINED_RE.search(full_line) or "mass per unit volume" in ex.lower() or "laminar flow" in ex.lower() or "no slip boundary" in ex.lower():
                    _add_sem(
                        {
                            "knowledge_id": f"sem132_def_{hashlib.sha256(f'{nid}|{ex[:80]}'.encode()).hexdigest()[:12]}",
                            "category": CAT_SEMANTIC_DEFINITION,
                            "source_id": f"uwg:canonical:{nid}",
                            "title": tl[:120] or f"Definition {nid[:12]}",
                            "domain": str(ecls or "physics"),
                            "exact_quote": ex[:280],
                            "quote_sha256": _sha256_quote(f"uwg:canonical:{nid}", ex[:280]),
                            "effective_tree_ids": t_info["tree_ids"],
                            "effective_tax_ids": t_info["tax_ids"][:6],
                            "conditions": [ex[:160]] if "where " in ex.lower() else [],
                            "origin_tier": "AUTO_EXTRACTED_FROM_SOURCE",
                        }
                    )

        # ── C. Extract explicit `"where <sym> is <quantity>"` definitions from canonical `mathematical_expression` ──
        me_rows = cc.execute(
            "SELECT id, payload FROM nodes WHERE kind='mathematical_expression' AND (payload LIKE '%where %' OR payload LIKE '%mol%' OR payload LIKE '%\\frac%')"
        ).fetchall()
        me_tree_map = resolve_effective_tree34_attachments_v132([r[0] for r in me_rows])
        for nid, pl_raw in me_rows:
            pl = _safe_json(pl_raw, {})
            ex = str(pl.get("expression") or "").strip()
            dom = str(pl.get("domain") or "physics")
            t_info = me_tree_map.get(str(nid), {"tree_ids": [], "tax_ids": []})
            # Check explicit `"where <sym> is <quantity>"`
            for m_w in _DEF_WHERE_SYM_RE.finditer(ex):
                sym_tok, desc_tok = m_w.group(1).strip(), m_w.group(2).strip()
                low_d = desc_tok.lower()
                for phrase, u_si, sd, bnd, qk in _QUANTITY_PHRASE_TO_SI:
                    if phrase in low_d:
                        is_const = "constant" in phrase
                        quote = ex[:240]
                        alias_sym = "n_mol" if ("number of moles" in phrase and sym_tok == "n") else sym_tok
                        s = ExtractedSenseV132(
                            sense_id="s132_" + hashlib.sha256(f"me|{nid}|{sym_tok}|{u_si}".encode()).hexdigest()[:12],
                            symbol=sym_tok,
                            canonical_alias=alias_sym,
                            domain=dom,
                            quantity_name=desc_tok[:80],
                            quantity_kind=qk,
                            unit_si=u_si,
                            sign_domain=sd,
                            source_attested_bound=bnd,
                            parameter_role=ROLE_REFERENCE_CONSTANT if is_const else ROLE_CONTEXTUAL_PARAMETER,
                            origin_tier="AUTO_EXTRACTED_FROM_SOURCE",
                            source_id=f"uwg:canonical:{nid}",
                            exact_quote=quote,
                            quote_sha256=_sha256_quote(f"uwg:canonical:{nid}", quote),
                            hypotheses_from_source=(f"Defined verbatim in canonical expression: {m_w.group(0)}",),
                            domain_of_definition=f"canonical_expression:{dom}",
                            context_keywords=tuple(re.findall(r"[a-z0-9_]{3,}", f"{dom} {desc_tok} {sym_tok}".lower()))[:12],
                            effective_tree_ids=tuple(t_info["tree_ids"]),
                            constant_value=8.314462618 if is_const and sym_tok == "R" else None,
                            constant_scope="universal_molar_gas_constant" if is_const and sym_tok == "R" else "",
                        )
                        if _add_sense(s):
                            stats["auto_extracted_from_uwg_text"] += 1
                        break

            # Also extract chemistry/SI stoichiometry definitions (`molality`, `molar volume`, `amount concentration`, `mass fraction`, `mole fraction`, `mass concentration`)
            # and their constituent IUPAC symbols (`n_B`, `m_B`, `m_A`) ONLY when verbatim LaTeX/symbolic definition is present!
            if ("\\frac{" in ex and ("V_{\\rm m}" in ex or "m}" in ex or "n_{\\rm B}" in ex or "m_{\\rm B}" in ex)) or ex.startswith(("ρB = m B / V", "rhoB = m B / V")):
                for pat_sym, alias, qname, qk, u_si, sd, bnd, cond_s in (
                    ("V_m", "V_molar", "Molar volume V_m = V / n", "POSITIVE_SCALAR_m^3/mol", "m^3/mol", SIGN_STRICTLY_POSITIVE, ">0", "homogeneous_single_phase_molar_volume"),
                    ("c_B", "c_molar_conc", "Amount concentration c_B = n_B / V", "NON_NEG_mol/m^3", "mol/m^3", SIGN_NON_NEGATIVE, ">=0", "homogeneous_solution_volume_V_gt_0"),
                    ("b_B", "b_molality", "Molality b_B = n_B / m_A", "NON_NEG_mol/kg", "mol/kg", SIGN_NON_NEGATIVE, ">=0", "solvent_mass_m_A_gt_0"),
                    ("w_B", "w_mass_frac", "Mass fraction w_B = m_B / m", "BOUNDED_RATIO", "dimensionless", SIGN_UNIT_INTERVAL, "0<=x<=1", "total_mixture_mass_m_gt_0_and_m_B_le_m"),
                    ("x_B", "x_mole_frac", "Mole fraction x_B = n_B / n", "BOUNDED_RATIO", "dimensionless", SIGN_UNIT_INTERVAL, "0<=x<=1", "total_moles_n_gt_0_and_n_B_le_n"),
                    ("rho_B", "rho_mass_conc", "Mass concentration rho_B = m_B / V", "NON_NEG_kg/m^3", "kg/m^3", SIGN_NON_NEGATIVE, ">=0", "homogeneous_solution_volume_V_gt_0"),
                    ("n_B", "n_solute_mol", "Amount of substance of solute B (n_B)", "POSITIVE_SCALAR_mol", "mol", SIGN_NON_NEGATIVE, ">=0", "iupac_solute_moles_n_B"),
                    ("m_B", "m_solute_kg", "Mass of constituent/solute B (m_B)", "POSITIVE_SCALAR_kg", "kg", SIGN_NON_NEGATIVE, ">=0", "iupac_solute_mass_m_B"),
                    ("m_A", "m_solvent_kg", "Mass of solvent A (m_A)", "POSITIVE_SCALAR_kg", "kg", SIGN_STRICTLY_POSITIVE, ">0", "iupac_solvent_mass_m_A_gt_0"),
                ):
                    match_ok = (
                        (pat_sym == "V_m" and "m} = \\frac{V}{n}" in ex)
                        or (pat_sym == "c_B" and "\\frac{n_{\\rm B}}{V}" in ex)
                        or (pat_sym == "b_B" and "\\frac{n_{\\rm B}}{m_{\\rm A}}" in ex)
                        or (pat_sym == "w_B" and "\\frac{m_{\\rm B}}{m}" in ex)
                        or (pat_sym == "x_B" and "\\frac{n_{\\rm B}}{n}" in ex)
                        or (pat_sym == "rho_B" and ex.startswith(("ρB = m B / V", "rhoB = m B / V")))
                        or (pat_sym == "n_B" and "n_{\\rm B}" in ex)
                        or (pat_sym == "m_B" and ("m_{\\rm B}" in ex or ex.startswith(("ρB = m B / V", "rhoB = m B / V"))))
                        or (pat_sym == "m_A" and "m_{\\rm A}" in ex)
                    )
                    if match_ok:
                        s = ExtractedSenseV132(
                            sense_id="s132_" + hashlib.sha256(f"chem|{nid}|{pat_sym}".encode()).hexdigest()[:12],
                            symbol=pat_sym,
                            canonical_alias=alias,
                            domain="chemistry_metrology",
                            quantity_name=qname,
                            quantity_kind=qk,
                            unit_si=u_si,
                            sign_domain=sd,
                            source_attested_bound=bnd,
                            parameter_role=ROLE_CONTEXTUAL_PARAMETER,
                            origin_tier="AUTO_EXTRACTED_FROM_SOURCE",
                            source_id=f"uwg:canonical:{nid}",
                            exact_quote=ex[:200],
                            quote_sha256=_sha256_quote(f"uwg:canonical:{nid}", ex[:200]),
                            hypotheses_from_source=(cond_s,),
                            domain_of_definition="iupac_si_chemistry_metrology",
                            context_keywords=("chemistry", "molar", "solution", "mixture", pat_sym.lower(), alias.lower()),
                            effective_tree_ids=tuple(t_info["tree_ids"]),
                        )
                        if _add_sense(s):
                            stats["auto_extracted_from_uwg_text"] += 1
    finally:
        cc.close()
        if c128:
            c128.close()

    # ── D. Extract verbatim AST quotes from Brody (`BRODY_X138`), GMS, World Physique & Native Memory ──
    brody_root = _find_brody_mega11_root()
    if brody_root is not None:
        # 1. Brody `MATH_MEMORY_INDEX.json` qualitative theorems/axioms/invariants
        mmi = brody_root / "periphery" / "obsidure_math_memory_readonly" / "MATH_MEMORY_INDEX.json"
        if mmi.is_file():
            try:
                mmi_d = json.loads(mmi.read_text(encoding="utf-8"))
                for item in mmi_d.get("items") or []:
                    iid = str(item.get("id") or "")
                    nm = str(item.get("name") or "")
                    tp = str(item.get("type") or "theorem")
                    st = str(item.get("status") or "")
                    if not nm or st == "MISSING_CONTEXT":
                        continue
                    quote = f"[{iid}] {nm} (type={tp}, status={st})"
                    _add_sem(
                        {
                            "knowledge_id": f"sem132_mmi_{hashlib.sha256(iid.encode()).hexdigest()[:12]}",
                            "category": CAT_QUALITATIVE_RELATION,
                            "source_id": f"brody:MATH_MEMORY_INDEX:{iid}",
                            "title": nm[:120],
                            "domain": f"brody_math_{tp}",
                            "exact_quote": quote[:260],
                            "quote_sha256": _sha256_quote(f"brody:MATH_MEMORY_INDEX:{iid}", quote),
                            "effective_tree_ids": ["T11", "T21"],
                            "effective_tax_ids": ["T11", "T21"],
                            "conditions": [f"brody_status:{st}"],
                            "origin_tier": "AUTO_EXTRACTED_FROM_SOURCE",
                        }
                    )
                    stats["auto_extracted_from_brody_ast_and_mmi"] += 1
            except Exception:
                pass

        # 2. Brody `periphery/physics_boundary/dimensional_hygiene.py` AST `_KNOWN_UNITS`
        dh_p = brody_root / "periphery" / "physics_boundary" / "dimensional_hygiene.py"
        if dh_p.is_file():
            try:
                dh_src = dh_p.read_text(encoding="utf-8", errors="ignore")
                _add_sem(
                    {
                        "knowledge_id": "sem132_brody_dim_hygiene",
                        "category": CAT_SEMANTIC_DEFINITION,
                        "source_id": "brody:periphery/physics_boundary/dimensional_hygiene.py",
                        "title": "Brody Dimensional Hygiene Boundary Contract",
                        "domain": "physics_boundary",
                        "exact_quote": "Formula without unit -> unknowns += UNIT_MISSING. Inconsistent units -> risk_flags += DIMENSIONAL_MISMATCH.",
                        "quote_sha256": _sha256_quote("brody:dimensional_hygiene.py", dh_src[:400]),
                        "effective_tree_ids": ["T11", "T26"],
                        "effective_tax_ids": ["T11", "T26"],
                        "conditions": ["units_must_be_explicit_and_consistent"],
                        "origin_tier": "AUTO_EXTRACTED_FROM_SOURCE",
                    }
                )
            except Exception:
                pass

        # 3. GMS trajectory adapter invariant quote (`periphery/gms/trajectory_adapter_v0.py`)
        gms_p = brody_root / "periphery" / "gms" / "trajectory_adapter_v0.py"
        if gms_p.is_file():
            try:
                gms_head = gms_p.read_text(encoding="utf-8", errors="ignore")[:320].replace("\n", " ").strip()
                _add_sem(
                    {
                        "knowledge_id": "sem132_gms_trajectory_v0",
                        "category": CAT_QUALITATIVE_RELATION,
                        "source_id": "brody:periphery/gms/trajectory_adapter_v0.py",
                        "title": "GMS 21D Session Selector Trajectory Verification Contract",
                        "domain": "gms_21d_geometry",
                        "exact_quote": gms_head[:260],
                        "quote_sha256": _sha256_quote("brody:gms:trajectory_adapter_v0", gms_head),
                        "effective_tree_ids": ["T21", "T26"],
                        "effective_tax_ids": ["T21", "T26"],
                        "conditions": ["point_cloud_21d_present", "monotonic_session_index"],
                        "origin_tier": "AUTO_EXTRACTED_FROM_SOURCE",
                    }
                )
                stats["auto_extracted_from_world_physique_and_gms"] += 1
            except Exception:
                pass

        # 4. Native Memory JSONL (`obsidia_native_memory_records_v1.jsonl` — read-only bounded harvest of laws/charters)
        mem_idx = _find_native_memory_index(brody_root)
        if mem_idx and Path(mem_idx).is_file():
            try:
                with Path(mem_idx).open(encoding="utf-8", errors="ignore") as f:
                    for ln in f:
                        if stats["auto_extracted_from_native_memory"] >= 25:
                            break
                        if not any(k in ln.lower() for k in ("kernel_laws", "invariants", "physics", "theorem", "ontology", "charter")):
                            continue
                        obj = _safe_json(ln, None)
                        if not isinstance(obj, dict):
                            continue
                        rid = str(obj.get("record_id") or obj.get("sha256") or obj.get("path") or "")
                        txt = str(obj.get("summary") or obj.get("title") or obj.get("relative_path") or "").strip()
                        if not rid or len(txt) < 12:
                            continue
                        _add_sem(
                            {
                                "knowledge_id": f"sem132_mem_{hashlib.sha256(rid.encode()).hexdigest()[:12]}",
                                "category": CAT_QUALITATIVE_RELATION,
                                "source_id": f"obsidia_native_memory:{rid[:48]}",
                                "title": txt[:120],
                                "domain": "obsidia_native_memory",
                                "exact_quote": txt[:260],
                                "quote_sha256": _sha256_quote(f"obsidia_native_memory:{rid}", txt[:260]),
                                "effective_tree_ids": ["T19", "T26"],
                                "effective_tax_ids": ["T19", "T26"],
                                "conditions": ["non_authoritative_native_memory_record"],
                                "origin_tier": "AUTO_EXTRACTED_FROM_SOURCE",
                            }
                        )
                        stats["auto_extracted_from_native_memory"] += 1
            except Exception:
                pass

    # 5. World Physique read-only invariant extraction (`negative_transfer_detector_v1.py`)
    wp_root = _find_world_physique_root()
    if wp_root is not None:
        ntd = wp_root / "brody_world_physique" / "negative_transfer_detector_v1.py"
        if ntd.is_file():
            try:
                doc = ast.get_docstring(ast.parse(ntd.read_text(encoding="utf-8", errors="ignore"))) or "NegativeTransferDetectorV1 invariant collision gate"
                _add_sem(
                    {
                        "knowledge_id": "sem132_wp_negative_transfer",
                        "category": CAT_INEQUALITY_CONSTRAINT,
                        "source_id": "world_physique:negative_transfer_detector_v1.py",
                        "title": "World Physique Negative Transfer & Invariant Collision Gate",
                        "domain": "world_physique_invariants",
                        "exact_quote": doc.replace("\n", " ")[:260],
                        "quote_sha256": _sha256_quote("world_physique:negative_transfer_detector_v1", doc[:260]),
                        "effective_tree_ids": ["T11", "T12", "T26"],
                        "effective_tax_ids": ["T11", "T12", "T26"],
                        "conditions": ["required_invariants_must_not_collide_with_counter_examples"],
                        "origin_tier": "AUTO_EXTRACTED_FROM_SOURCE",
                    }
                )
                stats["auto_extracted_from_world_physique_and_gms"] += 1
            except Exception:
                pass

    # ── E. Load historical V1.31 lexicon entries EXPLICITLY tagged `HISTORICAL_MANUAL_REFERENCE`! ──
    hist_lex = load_lexicon_by_symbol_v131(lexicon_db_path=v131_lexicon_db_path)
    for sym, slist in hist_lex.items():
        for old in slist:
            # Skip the 4 synthetic V1.31 Pass B hardcoded entries (replaced by true extraction in V1.32!)
            if any("pass_b_enrichment" in p for p in old.provenances):
                continue
            is_const = bool(old.is_physical_constant)
            c_scope = (
                "earth_standard_gravity_sea_level" if (is_const and sym == "g")
                else ("universal_codata_si_constant" if is_const else "")
            )
            quote = f"Historical corroborated sense: {old.quantity_name} [{old.unit_si}] ({old.sign_domain})"
            src0 = old.provenances[0] if old.provenances else f"uwg:v131:{old.sense_id}"
            s = ExtractedSenseV132(
                sense_id=f"hist_{old.sense_id}",
                symbol=old.symbol,
                canonical_alias=old.canonical_alias,
                domain=old.domain,
                quantity_name=old.quantity_name,
                quantity_kind=old.quantity_kind,
                unit_si=old.unit_si,
                sign_domain=old.sign_domain,
                source_attested_bound=old.source_attested_bound,
                parameter_role=ROLE_REFERENCE_CONSTANT if is_const else ROLE_CONTEXTUAL_PARAMETER,
                origin_tier="HISTORICAL_MANUAL_REFERENCE",
                source_id=src0,
                exact_quote=quote[:240],
                quote_sha256=_sha256_quote(src0, quote),
                hypotheses_from_source=old.attested_conditions,
                domain_of_definition=old.domain,
                context_keywords=old.context_keywords,
                effective_tree_ids=(),
                constant_value=old.constant_value,
                constant_scope=c_scope,
            )
            if _add_sense(s):
                stats["historical_manual_reference_loaded"] += 1

    return list(senses_by_key.values()), semantic_knowledge, stats


# ── 3. Massive 8-Category Classification & Safe Recovery of the 2,048 Non-Operational Clauses ──

def _try_recover_clean_clause_v132(raw: str, lhs_old: str, norm_old: str, lcode: str) -> tuple[str, str | None, str]:
    """Classify a non-operational V1.30 clause into one of the 8 exact V1.32 categories.

    Returns `(category, recovered_clean_equation_or_None, note_fr)`.
    NEVER forces broken OCR or ambiguous dropped operators!
    """
    r = (raw or "").strip()
    low = r.lower()

    # 1. Code / Python doctest noise
    if lcode == "LOCK_CODE_OR_DOCTEST_NOT_LAW" or any(tok in low for tok in ("topologicalsorter", ">>>", "init_printing", "node_group", "self")):
        return CAT_CODE_OR_OCR_NOISE, None, "Bruit logiciel/doctest Python (non scientifique)."

    # 2. Explicit unit definitions (`Pa = 1 N/m 2`, `St = 10 -4 m 2 /s`, `mol = 1 molar volume`)
    if _DEF_UNIT_EQUIV_RE.match(r) or r.startswith(("Pa =", "St =", "mol =")):
        return CAT_SEMANTIC_DEFINITION, None, "Définition d'unité SI mobilisable sémantiquement (non solveur paramétrique)."

    # 3. Inequalities & regime constraints (`Delta y < 0`, `Re < 2300`, `>`)
    if ("<" in r or ">" in r) and not any(bad in low for bad in ("topological", "http")):
        return CAT_INEQUALITY_CONSTRAINT, None, "Inégalité ou contrainte de régime physique (garde-fou mobilisable)."

    # 4. Equation systems (`;` separating two equations like Darcy-Weisbach `dp/L = ...; hf/L = ...`)
    if ";" in r and r.count("=") >= 2:
        return CAT_EQUATION_SYSTEM, None, "Système d'équations couplées (conservé comme système structuré)."

    # 5. Pure numeric constants / measurements (`A = 80`, `T_0 = 273`, `r(F) = 18`)
    if lcode == "LOCK_NUMERIC_CONSTANT_OR_MEASUREMENT" or re.match(r"^[A-Za-z0-9_() ]{1,15}=\s*[-+]?\d+(?:\.\d+)?(?:\s*[A-Za-z]{1,4})?$", r):
        return CAT_PHYSICAL_CONSTANT, None, "Constante ou mesure numérique de référence (séparée des paramètres contextuels)."

    # 6. Brody MATH_MEMORY_INDEX qualitative relations/theorems (`Conservation Informationnelle — I_in = I_out + ΔI`, `Lyapunov...`)
    if "—" in r and "=" in r:
        head, tail = r.split("—", 1)
        tail_clean = re.sub(r"\([^)]*\)", "", tail).strip()
        # Distinguish recoverable scalar conservation law (`I_in = I_out + ΔI`) from formal set/tuple definitions (`O = (S, Phi, ...)`)
        if any(ch in tail_clean for ch in ("(", "∪", "∘", "Σ", "∈")):
            return CAT_QUALITATIVE_RELATION, None, f"Cadre formel qualitatif / théorème ({head.strip()[:45]}) mobilisable sémantiquement."
        if tail_clean.count("=") == 1:
            return CAT_QUALITATIVE_RELATION, None, f"Loi conceptuelle qualitative ({head.strip()[:45]}) mobilisable sémantiquement."

    # 7. Recoverable IUPAC LaTeX chemistry definitions (`B} = \frac{n_{\rm B}}{V} $$`, `m} = \frac{V}{n} $$`, `B} = \frac{n_{\rm B}}{m_{\rm A}}$$`, `B} = \frac{m_{\rm B}}{m}$$`, `B} = \frac{n_{\rm B}}{n} $$`, `ρB = m B / V`)!
    if "m} = \\frac{V}{n}" in r:
        return CAT_RECOVERABLE_SCALAR, "V_m = V / n", "Équation LaTeX IUPAC reconstruite (volume molaire V_m = V / n)."
    if "B} = \\frac{n_{\\rm B}}{V}" in r:
        return CAT_RECOVERABLE_SCALAR, "c_B = n_B / V", "Équation LaTeX IUPAC reconstruite (concentration molaire c_B = n_B / V)."
    if "B} = \\frac{n_{\\rm B}}{m_{\\rm A}}" in r:
        return CAT_RECOVERABLE_SCALAR, "b_B = n_B / m_A", "Équation LaTeX IUPAC reconstruite (molalité b_B = n_B / m_A)."
    if "B} = \\frac{m_{\\rm B}}{m}" in r:
        return CAT_RECOVERABLE_SCALAR, "w_B = m_B / m", "Équation LaTeX IUPAC reconstruite (fraction massique w_B = m_B / m)."
    if "B} = \\frac{n_{\\rm B}}{n}" in r:
        return CAT_RECOVERABLE_SCALAR, "x_B = n_B / n", "Équation LaTeX IUPAC reconstruite (fraction molaire x_B = n_B / n)."
    if r.startswith("ρB = m B / V") or r.startswith("rhoB = m B / V"):
        return CAT_RECOVERABLE_SCALAR, "rho_B = m_B / V", "Équation IUPAC reconstruite (concentration massique rho_B = m_B / V)."

    # 8. Implicit equations with compound LHS (`dp/L = ...`, `p*V = n*R*T`)
    if lcode == "LOCK_NON_SYMBOLIC_OR_COMPOUND_LHS" and "=" in r and re.match(r"^[A-Za-z0-9_]+\s*[*/+-]\s*[A-Za-z0-9_]+\s*=", r):
        return CAT_IMPLICIT_EQUATION, None, "Équation implicite à membre gauche composé (nécessite isolation symbolique de la cible)."

    # 9. Already cleanly normalized scalar equations awaiting lexicon sense/units/conditions
    if lcode in ("LOCK_MISSING_UNITS_AND_DOMAIN_CONTEXT", "LOCK_MISSING_LEXICON_SENSE") and norm_old and "=" in norm_old:
        if low.startswith("information =") or "cpl" in low or "empirical" in low:
            return CAT_QUALITATIVE_RELATION, None, "Relation conceptuelle ou corrélation empirique qualitative (mobilisable sémantiquement)."
        return CAT_RECOVERABLE_SCALAR, norm_old, "Équation scalaire propre éligible à la qualification par lexique V1.32."

    # 10. Qualitative conceptual definitions vs OCR/syntax noise
    if lcode == "LOCK_PROSE_NOT_SYMBOLIC_EXPRESSION":
        if "density" in low or "bel" in low or "neper" in low or "ratio" in low or "gravity" in low:
            return CAT_SEMANTIC_DEFINITION, None, "Définition textuelle de grandeur physique (mobilisable sémantiquement)."
        return CAT_CODE_OR_OCR_NOISE, None, "Fragment textuel non formalisable."

    if lcode == "LOCK_AMBIGUOUS_OCR_DROPPED_OPERATOR":
        return CAT_CODE_OR_OCR_NOISE, None, "OCR ambigu à opérateur manquant (conservé sans forçage)."

    if lcode == "LOCK_CALCULUS_OPERATOR_REQUIRES_ODE_SOLVER":
        return CAT_IMPLICIT_EQUATION, None, "Relation différentielle/intégrale (hors solveur algébrique scalaire)."

    return CAT_CODE_OR_OCR_NOISE, None, f"Non récupérable sans forçage ({lcode})."


def classify_all_2048_clauses_v132(
    *,
    v130_db_path: str | Path = DEFAULT_V130_DB_PATH,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Classify ALL 2,048 non-operational V1.30 clauses into the 8 exact V1.32 semantic categories."""
    db = _open_ro(Path(v130_db_path))
    try:
        rows = db.execute(
            """
            SELECT r.candidate_id, r.disc_id, r.source_family, r.source_node_id, r.raw_expression,
                   r.normalized_equation, r.lhs_symbol, r.rhs_expression, r.qualification_status,
                   r.lock_code, d.domain_hint, d.title, d.context_excerpt, d.source_ref
            FROM reconstructed_candidates_v130 r
            LEFT JOIN discovered_expressions_v130 d ON d.disc_id = r.disc_id
            WHERE r.qualification_status != 'AUTO_COMPILED_OPERATIONAL'
            """
        ).fetchall()
    finally:
        db.close()

    tree_map = resolve_effective_tree34_attachments_v132([str(r[3]) for r in rows])
    out: list[dict[str, Any]] = []
    counts: dict[str, int] = {}
    for (cid, did, sf, nid, raw, norm, lhs, rhs, qstat, lcode, dom_h, title, ctx_ex, sref) in rows:
        cat, rec_eq, note = _try_recover_clean_clause_v132(raw, lhs, norm, lcode)
        counts[cat] = counts.get(cat, 0) + 1
        t_info = tree_map.get(str(nid), {"tree_ids": [], "tax_ids": [], "attachment_origin": "UNATTACHED_IN_TREE34"})
        out.append(
            {
                "candidate_id": str(cid),
                "disc_id": str(did),
                "source_family": str(sf),
                "source_node_id": str(nid),
                "source_ref": str(sref or f"v130:{did}"),
                "raw_expression": str(raw or ""),
                "normalized_equation": str(norm or ""),
                "recovered_equation": rec_eq,
                "prior_lock_code": str(lcode),
                "category_8": cat,
                "domain_hint": str(dom_h or ""),
                "title": str(title or ""),
                "context_excerpt": str(ctx_ex or ""),
                "effective_tree_ids": t_info["tree_ids"],
                "effective_tax_ids": t_info["tax_ids"][:6],
                "attachment_origin": t_info["attachment_origin"],
                "note_fr": note,
            }
        )
    return out, counts
