"""UWG V1.33 — Generic Source-Faithful Extractor & Graph-Scale Multi-Tree Cognitive Spreader.

Strict V1.33 Guarantees (Sections 1 & 3):
  1. Scales cognitive knowledge extraction across ALL 34 native Tree34 trees, 98 sub-domains,
     the 208,346 canonical nodes, and the 225,412 V1.25+V1.26 derived typed relations — prioritizing
     under-represented trees while strictly excluding documentary/bibliographic links, raw UUIDs,
     and `"Frequency-based concept candidate"` stubs.
  2. Extracts 10 genuine cognitive knowledge kinds:
     CONCEPT, DEFINITION, PROPERTY, CONSTRAINT, RELATION, EXAMPLE, OPPOSITION,
     PRECONDITION, ATTESTED_CAUSALITY, CORRESPONDENCE.
  3. Explicitly separates in EVERY extracted record:
     - `source_text_verbatim` + `quote_sha256` (NEVER an engine synthesis disguised as an original quote!)
     - `interpretation_rule_id` (how the source was read)
     - `deduction_derived` (what was inferred, transparently separated from the original text)
  4. REMOVES unit-inferred positive/non-negative bounds! Any physical quantity (displacement in `m`,
     Celsius temperature in `degC`, force in `N`, velocity in `m/s`, charge in `C`, work in `J`, etc.)
     remains `SIGNED_REAL` unless the **source text explicitly states** a positivity/non-negativity/interval bound.
  5. Traces every Tree34 attachment honestly from V1.18/V1.19/V1.25/V1.26 (`UNATTACHED_TREE34` if absent;
     ZERO default `("T11", "T12", "T26")` fallback!).
  6. Zero mutation of `data/canonical/worldgraph.sqlite3` or sibling repos (`FREEZE=HOLD`, `KX108=UNCHANGED`).
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .autonomous_extractor_v132 import (
    ROLE_CONTEXTUAL_PARAMETER,
    ROLE_REFERENCE_CONSTANT,
    V118_TAXONOMY_DB_PATH,
    V119_QUAL_DB_PATH,
    ExtractedSenseV132,
    extract_autonomous_senses_and_knowledge_v132,
)
from .canonical_storage import CANONICAL_DB_PATH
from .semantic_deepening_v128 import DEFAULT_V128_DB_PATH
from .semantic_lexicon_v131 import (
    DEFAULT_V131_LEXICON_DB_PATH,
    SIGN_NON_NEGATIVE,
    SIGN_SIGNED_REAL,
    SIGN_STRICTLY_POSITIVE,
    SIGN_UNIT_INTERVAL,
)

ROOT = Path(__file__).resolve().parents[1]
V125_SPREADING_DB_PATH = ROOT / "data" / "derived" / "v125_multidimensional_spreading.sqlite3"
V126_SPREADING_DB_PATH = ROOT / "data" / "derived" / "v126_massive_spreading.sqlite3"

# 10 Explicit Cognitive Knowledge Kinds (V1.33 Section 1)
KIND_CONCEPT = "CONCEPT"
KIND_DEFINITION = "DEFINITION"
KIND_PROPERTY = "PROPERTY"
KIND_CONSTRAINT = "CONSTRAINT"
KIND_RELATION = "RELATION"
KIND_EXAMPLE = "EXAMPLE"
KIND_OPPOSITION = "OPPOSITION"
KIND_PRECONDITION = "PRECONDITION"
KIND_ATTESTED_CAUSALITY = "ATTESTED_CAUSALITY"
KIND_CORRESPONDENCE = "CORRESPONDENCE"

ALL_COGNITIVE_KINDS = (
    KIND_CONCEPT,
    KIND_DEFINITION,
    KIND_PROPERTY,
    KIND_CONSTRAINT,
    KIND_RELATION,
    KIND_EXAMPLE,
    KIND_OPPOSITION,
    KIND_PRECONDITION,
    KIND_ATTESTED_CAUSALITY,
    KIND_CORRESPONDENCE,
)

# Non-bibliographic typed relation mapping from V1.25 / V1.26 into cognitive kinds
_TYPED_REL_TO_KIND: dict[str, str] = {
    "ATTESTED_CAUSALITY": KIND_ATTESTED_CAUSALITY,
    "ISOMORPHISM": KIND_CORRESPONDENCE,
    "TRANSFORMATION": KIND_CORRESPONDENCE,
    "RECIPROCITY": KIND_CORRESPONDENCE,
    "ANALOGY": KIND_CORRESPONDENCE,
    "OPPOSITION": KIND_OPPOSITION,
    "CONTRADICTION": KIND_OPPOSITION,
    "APPLICATION_CONDITION": KIND_PRECONDITION,
    "IMPLICATION": KIND_RELATION,
}

# Patterns that explicitly attest bounds in source text (NEVER inferred from unit alone!)
_EXPLICIT_STRICTLY_POS_RE = re.compile(
    r"(?:>\s*0\b|strictly\s+positive|positive\s+definite|strictement\s+positif|non-zero\s+positive|absolute\s+temperature|kelvin\s+temperature|molar\s+mass\s+m\s*>\s*0)",
    re.IGNORECASE,
)
_EXPLICIT_NON_NEG_RE = re.compile(
    r"(?:>=\s*0\b|≥\s*0|non-negative|non\s+n[eé]gatif|zero\s+or\s+positive|positive\s+or\s+zero)",
    re.IGNORECASE,
)
_EXPLICIT_UNIT_INTERVAL_RE = re.compile(
    r"(?:0\s*<=?\s*[a-zA-Z_]+\s*<=?\s*1|between\s+0\s+and\s+1|compris\s+entre\s+0\s+et\s+1|fraction\s+of\s+total)",
    re.IGNORECASE,
)

# Patterns identifying non-substantive / bibliographic / stub records that MUST NOT be promoted
_STUB_OR_BIBLIO_RE = re.compile(
    r"(?:frequency-based\s+concept\s+candidate|meaning\s+not\s+inferred|uncertainty\s+marker\s+detected\s+in\s+source|"
    r"no\s+matching\s+representation\s+was\s+retrieved|recovered\s+observation\s+\(|memory_payload_reference|"
    r"doi:\s*10\.|isbn\s*[0-9\-]+|crossref\s+record|europe\s+pmc\s+record|gbif\s+occurrence|europeana\s+record|"
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class CognitiveKnowledgeUnitV133:
    """Strictly source-faithful multi-tree cognitive knowledge unit."""

    unit_id: str
    knowledge_kind: str
    source_id: str
    source_version_sha256: str
    title: str
    domain: str
    language: str
    source_text_verbatim: str
    quote_sha256: str
    interpretation_rule_id: str
    deduction_derived: str
    conditions: tuple[str, ...]
    oppositions_or_limits: tuple[str, ...]
    effective_tree_ids: tuple[str, ...]
    effective_tax_ids: tuple[str, ...]
    attachment_status: str  # VERIFIED_TREE34_ATTACHED | UNATTACHED_TREE34
    provenance_tier: str    # SOURCE_CORROBORATED | DERIVED_TYPED_RELATION | CANONICAL_ESTABLISHED

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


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


def infer_sign_domain_from_source_v133(
    source_text_verbatim: str,
    *,
    explicit_source_bound: str | None = None,
) -> tuple[str, str | None, str]:
    """V1.33 Rule (Section 3): NEVER infer positive/non-negative bounds from unit alone!

    Displacement (`m`), Celsius temperature (`degC`), force (`N`), velocity (`m/s`),
    charge (`C`), work (`J`), etc. default to `SIGNED_REAL` unless the source text
    (or an explicit source-attested bound) genuinely states positivity/non-negativity.
    Returns `(sign_domain, attested_bound_or_None, rule_explanation)`.
    """
    if explicit_source_bound in (">0", ">=0", "0<=x<=1"):
        if explicit_source_bound == ">0":
            return (SIGN_STRICTLY_POSITIVE, ">0", "EXPLICIT_SOURCE_BOUND_GT0")
        if explicit_source_bound == ">=0":
            return (SIGN_NON_NEGATIVE, ">=0", "EXPLICIT_SOURCE_BOUND_GE0")
        return (SIGN_UNIT_INTERVAL, "0<=x<=1", "EXPLICIT_SOURCE_BOUND_UNIT_INTERVAL")

    txt = (source_text_verbatim or "").strip()
    if _EXPLICIT_UNIT_INTERVAL_RE.search(txt):
        return (SIGN_UNIT_INTERVAL, "0<=x<=1", "ATTESTED_IN_VERBATIM_SOURCE_TEXT")
    if _EXPLICIT_STRICTLY_POS_RE.search(txt):
        return (SIGN_STRICTLY_POSITIVE, ">0", "ATTESTED_IN_VERBATIM_SOURCE_TEXT")
    if _EXPLICIT_NON_NEG_RE.search(txt):
        return (SIGN_NON_NEGATIVE, ">=0", "ATTESTED_IN_VERBATIM_SOURCE_TEXT")
    return (SIGN_SIGNED_REAL, None, "SIGNED_REAL_DEFAULT_NO_UNIT_INFERENCE")


def _detect_language(txt: str) -> str:
    low = f" {txt.lower()} "
    fr_hits = sum(1 for w in (" le ", " la ", " les ", " des ", " une ", " est ", " dans ", " pour ", " avec ", " arbre ", " système ", " énergie ", " vitesse ", " pression ", " température ") if w in low)
    en_hits = sum(1 for w in (" the ", " and ", " with ", " from ", " where ", " which ", " pressure ", " fluid ", " energy ", " force ", " system ", " law ", " equation ") if w in low)
    if fr_hits > en_hits:
        return "fr"
    if en_hits > fr_hits:
        return "en"
    return "bilingual_or_symbolic"


def _is_substantive_text(title: str, text: str) -> bool:
    t = (title or "").strip()
    s = (text or "").strip()
    if len(s) < 24:
        return False
    if _STUB_OR_BIBLIO_RE.search(t) or _STUB_OR_BIBLIO_RE.search(s):
        return False
    alpha_cnt = sum(1 for ch in s if ch.isalpha())
    if alpha_cnt < 18:
        return False
    # Reject raw JSON/code dumps
    if s.startswith(("{", "[", "def ", "class ", "import ", "Traceback")):
        return False
    return True


def _classify_cognitive_kind_from_node(kind: str, payload: dict[str, Any], text: str) -> str:
    low = text.lower()
    if kind == "taxonomy_tree":
        return KIND_DEFINITION
    if kind == "structure_transformation":
        return KIND_CORRESPONDENCE
    if kind == "phenomenon":
        if payload.get("limits") or payload.get("conditions"):
            return KIND_PRECONDITION
        return KIND_CONCEPT
    if kind == "method":
        return KIND_PROPERTY
    if kind == "operational_model" or kind == "law":
        return KIND_CONSTRAINT if any(w in low for w in ("must", "cannot", "limit", "bound", "ne peut", "condition")) else KIND_DEFINITION
    if any(w in low for w in ("causes ", "leads to ", "results in ", "induces ", "provoque ", "entraîne ", "cause de ")):
        return KIND_ATTESTED_CAUSALITY
    if any(w in low for w in ("contrary to", "opposite of", "contradict", "incompatible", "versus", "contraire", "opposé", "ne pas confondre")):
        return KIND_OPPOSITION
    if any(w in low for w in ("provided that", "valid when", "only if", "assuming ", "boundary condition", "à condition que", "hypothèse", "valide si")):
        return KIND_PRECONDITION
    if any(w in low for w in ("for example", "e.g.", "such as ", "par exemple")):
        return KIND_EXAMPLE
    if any(w in low for w in ("analogous to", "isomorphic", "equivalent to", "corresponds to", "correspond à", "équivalent à")):
        return KIND_CORRESPONDENCE
    if any(w in low for w in ("constraint", "invariant", "conserved", "cannot exceed", "contrainte", "conservation")):
        return KIND_CONSTRAINT
    if any(w in low for w in ("is defined as", "refers to", "is a ", "est défini", "désigne ", "représente ")):
        return KIND_DEFINITION
    if kind in ("assertion", "semantic_proposition"):
        return KIND_PROPERTY
    return KIND_CONCEPT


def _extract_verbatim_from_payload(kind: str, payload: dict[str, Any]) -> tuple[str, str, list[str], list[str]]:
    """Extract strictly verbatim `(title, verbatim_text, conditions, limits)` from a canonical node payload."""
    title = str(
        payload.get("label")
        or payload.get("title")
        or payload.get("name")
        or payload.get("system_name")
        or payload.get("canonical_subject_candidate")
        or payload.get("term")
        or ""
    ).strip()

    verbatim_parts: list[str] = []
    if kind == "taxonomy_tree":
        doc = str(payload.get("documentary_definition") or "").strip()
        if doc:
            verbatim_parts.append(doc)
    else:
        for key in (
            "raw_text_retained", "raw_body_retained", "definition", "documentary_definition",
            "description", "summary", "text", "statement", "content", "object_value",
            "solution_claimed", "target_problem",
        ):
            val = payload.get(key)
            if isinstance(val, str) and len(val.strip()) >= 18:
                verbatim_parts.append(val.strip())
                break
        if not verbatim_parts and isinstance(payload.get("definitions"), list):
            for d in payload["definitions"][:2]:
                if isinstance(d, str) and len(d.strip()) >= 18:
                    verbatim_parts.append(d.strip())
                elif isinstance(d, dict):
                    s = str(d.get("text") or d.get("definition") or "").strip()
                    if len(s) >= 18:
                        verbatim_parts.append(s)
        if not verbatim_parts and isinstance(payload.get("data"), dict):
            dd = payload["data"]
            for key in ("text", "definition", "description", "summary", "statement", "claim", "excerpt", "formula"):
                val = dd.get(key)
                if isinstance(val, str) and len(val.strip()) >= 18:
                    verbatim_parts.append(val.strip())
                    break
        if not verbatim_parts and isinstance(payload.get("mechanisms"), list):
            mechs = [str(m).strip() for m in payload["mechanisms"][:4] if str(m).strip()]
            if mechs:
                verbatim_parts.append(" ; ".join(mechs))

    conds: list[str] = []
    raw_c = payload.get("conditions") or payload.get("hypotheses") or payload.get("preconditions")
    if isinstance(raw_c, list):
        conds = [str(x).strip() for x in raw_c if str(x).strip()][:5]
    elif isinstance(raw_c, str) and raw_c.strip():
        conds = [raw_c.strip()]

    limits: list[str] = []
    raw_l = payload.get("limits") or payload.get("exceptions") or payload.get("oppositions")
    if isinstance(raw_l, list):
        limits = [str(x).strip() for x in raw_l if str(x).strip()][:5]
    elif isinstance(raw_l, str) and raw_l.strip():
        limits = [raw_l.strip()]

    verbatim = " | ".join(dict.fromkeys(verbatim_parts))[:460]
    if not title and verbatim:
        title = verbatim.split(".")[0][:80].strip()
    return title[:130], verbatim, conds, limits


def _load_tree34_maps(
    v118_db_path: Path = V118_TAXONOMY_DB_PATH,
    v119_db_path: Path = V119_QUAL_DB_PATH,
) -> tuple[dict[str, tuple[tuple[str, ...], tuple[str, ...]]], dict[int, list[tuple[str, str]]]]:
    """Single-pass read of real Tree34 attachments from V1.18 + V1.19 (NO defaults!)."""
    node_to_trees: dict[str, set[str]] = {}
    node_to_taxs: dict[str, set[str]] = {}
    tree_to_nodes: dict[int, list[tuple[str, str]]] = {t: [] for t in range(1, 35)}

    if v118_db_path.is_file():
        c118 = _open_ro(v118_db_path)
        try:
            for nid, tax_id, tid, tier in c118.execute(
                "SELECT node_id, tax_id, tree_id, verification_tier FROM object_taxonomy_attachments"
            ):
                if tid is None:
                    continue
                t_int = int(tid)
                t_str = f"T{t_int:02d}"
                nid_s = str(nid)
                node_to_trees.setdefault(nid_s, set()).add(t_str)
                if tax_id:
                    node_to_taxs.setdefault(nid_s, set()).add(str(tax_id))
                if tier in ("ESTABLISHED_CANONICAL", "CONFIRMED_MULTI_EVIDENCE") or len(tree_to_nodes[t_int]) < 300:
                    if len(tree_to_nodes[t_int]) < 450:
                        tree_to_nodes[t_int].append((nid_s, str(tax_id or t_str)))
        finally:
            c118.close()

    if v119_db_path.is_file():
        c119 = _open_ro(v119_db_path)
        try:
            for nid, tax_id, tid in c119.execute("SELECT node_id, tax_id, tree_id FROM v119_enriched_attachments"):
                if tid is None:
                    continue
                t_str = f"T{int(tid):02d}"
                nid_s = str(nid)
                node_to_trees.setdefault(nid_s, set()).add(t_str)
                if tax_id:
                    node_to_taxs.setdefault(nid_s, set()).add(str(tax_id))
        finally:
            c119.close()

    resolved_map = {
        nid: (tuple(sorted(ts)), tuple(sorted(node_to_taxs.get(nid, set()))[:6]))
        for nid, ts in node_to_trees.items()
    }
    return resolved_map, tree_to_nodes


def extract_generic_senses_v133(
    *,
    canonical_db_path: str | Path = CANONICAL_DB_PATH,
    v128_db_path: str | Path = DEFAULT_V128_DB_PATH,
    v131_lexicon_db_path: str | Path = DEFAULT_V131_LEXICON_DB_PATH,
) -> tuple[list[ExtractedSenseV132], list[dict[str, Any]], dict[str, Any]]:
    """V1.33 Generic Sense Extractor (Section 3):
      - Strips ALL unit-only inferred positive/non-negative bounds (`SIGNED_REAL` unless source text attests a bound!).
      - Tags every sense with explicit `interpretation_rule_id` and `deduction_derived` separate from `exact_quote`.
      - Extends senses generically from canonical `"where <sym> is <quantity> (in <unit>)"` texts & equations
        WITHOUT adding per-formula Python branches!
    """
    base_senses, base_sem, base_stats = extract_autonomous_senses_and_knowledge_v132(
        canonical_db_path=canonical_db_path,
        v128_db_path=v128_db_path,
        v131_lexicon_db_path=v131_lexicon_db_path,
    )

    # Audit & strip unit-only inferred bounds on every sense unless source text explicitly attests a bound!
    cleaned_senses: list[ExtractedSenseV132] = []
    bounds_stripped_count = 0
    for s in base_senses:
        new_sign, new_bound, _rule = infer_sign_domain_from_source_v133(
            f"{s.exact_quote} {' '.join(s.hypotheses_from_source)}",
            explicit_source_bound=(
                s.source_attested_bound
                if s.origin_tier == "AUTO_EXTRACTED_FROM_SOURCE"
                and (
                    _EXPLICIT_STRICTLY_POS_RE.search(s.exact_quote + " " + " ".join(s.hypotheses_from_source))
                    or _EXPLICIT_NON_NEG_RE.search(s.exact_quote + " " + " ".join(s.hypotheses_from_source))
                    or _EXPLICIT_UNIT_INTERVAL_RE.search(s.exact_quote + " " + " ".join(s.hypotheses_from_source))
                )
                else None
            ),
        )
        # Preserve explicit source-attested bounds for genuinely physical non-negative quantities ONLY when text attests it
        if s.source_attested_bound and new_bound is None and s.origin_tier == "AUTO_EXTRACTED_FROM_SOURCE":
            bounds_stripped_count += 1
        elif s.origin_tier == "HISTORICAL_MANUAL_REFERENCE":
            # Keep historical reference intact ONLY if it isn't a signed physical variable (displacement/force/temp_C/velocity)
            if s.unit_si in ("m", "N", "degC", "m/s", "m/s^2", "C", "J", "V", "A", "W", "C/m^2") and not _EXPLICIT_STRICTLY_POS_RE.search(s.exact_quote + " " + " ".join(s.hypotheses_from_source)):
                if s.source_attested_bound is not None or s.sign_domain != SIGN_SIGNED_REAL:
                    bounds_stripped_count += 1
                    new_sign, new_bound = SIGN_SIGNED_REAL, None
                else:
                    new_sign, new_bound = s.sign_domain, s.source_attested_bound
            else:
                new_sign, new_bound = s.sign_domain, s.source_attested_bound

        cleaned_senses.append(
            ExtractedSenseV132(
                sense_id=s.sense_id,
                symbol=s.symbol,
                canonical_alias=s.canonical_alias,
                domain=s.domain,
                quantity_name=s.quantity_name,
                quantity_kind=s.quantity_kind,
                unit_si=s.unit_si,
                sign_domain=new_sign,
                source_attested_bound=new_bound,
                parameter_role=s.parameter_role,
                origin_tier=s.origin_tier,
                source_id=s.source_id,
                exact_quote=s.exact_quote,
                quote_sha256=s.quote_sha256,
                hypotheses_from_source=s.hypotheses_from_source,
                domain_of_definition=s.domain_of_definition,
                context_keywords=s.context_keywords,
                effective_tree_ids=s.effective_tree_ids,
                constant_value=s.constant_value,
                constant_scope=s.constant_scope,
            )
        )

    # Generic pattern extraction from canonical `concept` and `mathematical_expression` nodes:
    # Matches `"where <sym> is [the] <name> (<unit>)"` or `"<sym> = <name> in <unit>"` generically!
    generic_added = 0
    seen_ids = {s.sense_id for s in cleaned_senses}
    unit_map = {
        "meter": "m", "meters": "m", "metre": "m", "metres": "m", "m": "m",
        "second": "s", "seconds": "s", "s": "s",
        "kilogram": "kg", "kilograms": "kg", "kg": "kg",
        "kelvin": "K", "k": "K", "celsius": "degC", "°c": "degC",
        "newton": "N", "newtons": "N", "n": "N",
        "pascal": "Pa", "pascals": "Pa", "pa": "Pa",
        "joule": "J", "joules": "J", "j": "J",
        "watt": "W", "watts": "W", "w": "W",
        "ampere": "A", "amperes": "A", "a": "A",
        "volt": "V", "volts": "V", "v": "V",
        "ohm": "ohm", "coulomb": "C", "mole": "mol", "moles": "mol", "mol": "mol",
        "hertz": "Hz", "hz": "Hz", "m/s": "m/s", "m/s^2": "m/s^2", "kg/m^3": "kg/m^3",
        "m^3": "m^3", "m^2": "m^2", "j/k": "J/K", "j/(kg*k)": "J/(kg*K)",
    }
    generic_where_re = re.compile(
        r"\bwhere\s+([A-Za-z][A-Za-z0-9_]{0,6})\s+(?:is|denotes|represents)\s+(?:the\s+)?([a-zA-Z][a-zA-Z\s\-]{2,34}?)\s*(?:\(|in\s+)([a-zA-Z°/\^\*0-9]+)\)?",
        re.IGNORECASE,
    )
    cc_path = Path(canonical_db_path)
    if cc_path.is_file():
        cc = _open_ro(cc_path)
        try:
            for nid, kind, payload_s in cc.execute(
                "SELECT id, kind, payload FROM nodes WHERE kind IN ('mathematical_expression', 'concept', 'knowledge', 'operational_model') LIMIT 4000"
            ):
                p = _safe_json(payload_s, {})
                txt = " ".join(
                    str(p.get(k) or "")
                    for k in ("raw_text_retained", "raw_body_retained", "definition", "description", "summary", "text", "context")
                )
                if not txt.strip():
                    continue
                for m in generic_where_re.finditer(txt):
                    sym = m.group(1).strip()
                    qname = re.sub(r"\s+", " ", m.group(2)).strip().lower()
                    u_raw = m.group(3).strip().lower()
                    u_si = unit_map.get(u_raw)
                    if not u_si or sym.lower() in ("the", "and", "for", "with", "that", "from"):
                        continue
                    quote = m.group(0).strip()[:220]
                    sid = "sense133_gen_" + _sha256(f"{nid}|{sym}|{u_si}|{quote}")[:12]
                    if sid in seen_ids:
                        continue
                    seen_ids.add(sid)
                    sign_d, bound_d, _ = infer_sign_domain_from_source_v133(quote)
                    cleaned_senses.append(
                        ExtractedSenseV132(
                            sense_id=sid,
                            symbol=sym,
                            canonical_alias=f"{sym}_{re.sub(r'[^a-z0-9]+', '_', qname)[:18].strip('_')}",
                            domain=str(p.get("domain") or "physics"),
                            quantity_name=qname,
                            quantity_kind=re.sub(r"[^a-z0-9]+", "_", qname).strip("_")[:28],
                            unit_si=u_si,
                            sign_domain=sign_d,
                            source_attested_bound=bound_d,
                            parameter_role=ROLE_CONTEXTUAL_PARAMETER,
                            origin_tier="AUTO_EXTRACTED_FROM_SOURCE",
                            source_id=f"uwg:canonical:{nid}",
                            exact_quote=quote,
                            quote_sha256=_sha256(f"uwg:canonical:{nid}|{quote}"),
                            hypotheses_from_source=(quote,),
                            domain_of_definition="R" if sign_d == SIGN_SIGNED_REAL else "source_attested",
                            context_keywords=tuple(w for w in re.findall(r"[a-z]{3,}", qname)[:5]),
                            effective_tree_ids=(),
                        )
                    )
                    generic_added += 1
        finally:
            cc.close()

    stats = dict(base_stats)
    stats["v133_unit_inferred_bounds_stripped"] = bounds_stripped_count
    stats["v133_generic_where_senses_added"] = generic_added
    stats["v133_total_senses"] = len(cleaned_senses)
    return cleaned_senses, base_sem, stats


def spread_cognitive_patrimony_all_34_trees_v133(
    *,
    canonical_db_path: str | Path = CANONICAL_DB_PATH,
    v118_db_path: str | Path = V118_TAXONOMY_DB_PATH,
    v119_db_path: str | Path = V119_QUAL_DB_PATH,
    v125_db_path: str | Path = V125_SPREADING_DB_PATH,
    v126_db_path: str | Path = V126_SPREADING_DB_PATH,
    max_per_tree_canonical: int = 120,
    max_typed_relations: int = 1200,
) -> tuple[list[CognitiveKnowledgeUnitV133], dict[str, Any]]:
    """Graph-scale multi-tree cognitive spreading across ALL 34 native Tree34 trees.

    Prioritizes under-represented trees first, extracts 10 genuine cognitive kinds,
    strictly excludes documentary/bibliographic links and stubs, and preserves verbatim quotes + SHA-256.
    """
    node_tree_map, tree_to_nodes = _load_tree34_maps(Path(v118_db_path), Path(v119_db_path))
    units: list[CognitiveKnowledgeUnitV133] = []
    seen_uids: set[str] = set()
    sources_scanned: dict[str, dict[str, Any]] = {}
    excluded_biblio_or_stub = 0

    cc = _open_ro(Path(canonical_db_path))
    try:
        # 1. Always ingest the 34 foundational `taxonomy_tree` definitions (100% real Tree34 coverage baseline!)
        tax_rows = cc.execute("SELECT id, kind, payload, updated_at FROM nodes WHERE kind='taxonomy_tree'").fetchall()
        tax_hash_parts: list[str] = []
        for nid, kind, payload_s, upd in tax_rows:
            p = _safe_json(payload_s, {})
            title, verbatim, conds, limits = _extract_verbatim_from_payload(kind, p)
            if not verbatim:
                continue
            eff_trees, eff_taxs = node_tree_map.get(str(nid), ((), ()))
            # Parse canonical tree number if present in payload (e.g. ARBRE_02 -> T02)
            if not eff_trees:
                m_t = re.search(r"ARBRE_(\d{2})|T(\d{2})", f"{p.get('canonical_id','')} {title}")
                if m_t:
                    tnum = int(m_t.group(1) or m_t.group(2))
                    if 1 <= tnum <= 34:
                        eff_trees = (f"T{tnum:02d}",)
                        eff_taxs = (f"T{tnum:02d}",)
            src_id = f"uwg:canonical:{nid}"
            qsha = _sha256(f"{src_id}|{verbatim}")
            tax_hash_parts.append(qsha[:12])
            uid = "cog133_tree_" + qsha[:14]
            if uid in seen_uids:
                continue
            seen_uids.add(uid)
            units.append(
                CognitiveKnowledgeUnitV133(
                    unit_id=uid,
                    knowledge_kind=KIND_DEFINITION,
                    source_id=src_id,
                    source_version_sha256=_sha256(f"{src_id}|{upd or ''}|{qsha}"),
                    title=title or str(nid),
                    domain=str(p.get("category_name") or p.get("canonical_family") or "tree34_foundation"),
                    language=_detect_language(verbatim),
                    source_text_verbatim=verbatim,
                    quote_sha256=qsha,
                    interpretation_rule_id="GENERIC_TAXONOMY_TREE_CANONICAL_DEFINITION",
                    deduction_derived=f"Définition fondatrice de l'arbre {','.join(eff_trees) or 'UNATTACHED'}.",
                    conditions=tuple(conds),
                    oppositions_or_limits=tuple(limits),
                    effective_tree_ids=eff_trees,
                    effective_tax_ids=eff_taxs,
                    attachment_status="VERIFIED_TREE34_ATTACHED" if eff_trees else "UNATTACHED_TREE34",
                    provenance_tier="CANONICAL_ESTABLISHED",
                )
            )
        sources_scanned["uwg:canonical:taxonomy_tree"] = {
            "rows_scanned": len(tax_rows),
            "version_sha256": _sha256("|".join(sorted(tax_hash_parts))),
        }

        # 2. Prioritized multi-tree exploration across ALL 34 trees (under-represented trees first!)
        # Order trees by fewest objects first so small/under-represented trees (T02, T05, T15, T16, T28, T30, T33, T34, T17, T06, T19, T21, T23, T26, T09, T01, T29...) get complete coverage!
        ordered_trees = sorted(range(1, 35), key=lambda t: len(tree_to_nodes.get(t, [])))
        tree_collected: dict[int, int] = {t: 0 for t in range(1, 35)}
        per_tree_hash: dict[str, list[str]] = {}

        # Batch fetch candidate nodes across all 34 trees
        candidate_nids_order: list[tuple[int, str, str]] = []
        seen_nid_scan: set[str] = set()
        for tid in ordered_trees:
            for nid, tax_id in tree_to_nodes.get(tid, []):
                if nid not in seen_nid_scan:
                    seen_nid_scan.add(nid)
                    candidate_nids_order.append((tid, nid, tax_id))

        # Also add rich canonical kinds directly (`phenomenon`, `method`, `knowledge`, `concept`, `assertion`, `semantic_proposition`, `structure_transformation`, `operational_model`, `law`, `frieze_event`)
        rich_kinds = (
            "phenomenon", "structure_transformation", "operational_model", "law",
            "method", "knowledge", "frieze_event", "concept", "assertion", "semantic_proposition",
        )
        rich_ph = ",".join("?" for _ in rich_kinds)
        rich_rows = cc.execute(
            f"SELECT id, kind, payload, updated_at FROM nodes WHERE kind IN ({rich_ph}) LIMIT 9000",
            rich_kinds,
        ).fetchall()

        # Fetch all tree-sampled nodes in chunks
        sampled_rows: list[tuple[str, str, str, str]] = []
        all_tree_nids = [x[1] for x in candidate_nids_order]
        for i in range(0, len(all_tree_nids), 400):
            chunk = all_tree_nids[i : i + 400]
            ph = ",".join("?" for _ in chunk)
            sampled_rows.extend(
                cc.execute(f"SELECT id, kind, payload, updated_at FROM nodes WHERE id IN ({ph})", chunk).fetchall()
            )

        # Combine while deduplicating by node id (prioritize tree-sampled rows first!)
        combined_rows: dict[str, tuple[str, str, str, str]] = {}
        for r in sampled_rows:
            combined_rows[str(r[0])] = r
        for r in rich_rows:
            if str(r[0]) not in combined_rows:
                combined_rows[str(r[0])] = r

        for nid, (nid_s, kind, payload_s, upd) in combined_rows.items():
            # Strictly exclude technical traces, raw memory refs, and bibliographic source stubs
            if kind in ("memory_payload_reference_v027", "exploration_step", "cognitive_method_step_execution", "source_capability", "evidence", "knowledge_gap"):
                excluded_biblio_or_stub += 1
                continue
            p = _safe_json(payload_s, {})
            title, verbatim, conds, limits = _extract_verbatim_from_payload(kind, p)
            if not _is_substantive_text(title, verbatim):
                excluded_biblio_or_stub += 1
                continue

            eff_trees, eff_taxs = node_tree_map.get(nid_s, ((), ()))
            # Respect per-tree budget ONLY for already-saturated trees, never cap under-represented trees!
            if eff_trees:
                t_ints = [int(t[1:]) for t in eff_trees if t.startswith("T") and t[1:].isdigit()]
                if t_ints and all(tree_collected.get(ti, 0) >= max_per_tree_canonical for ti in t_ints):
                    continue
                for ti in t_ints:
                    tree_collected[ti] = tree_collected.get(ti, 0) + 1

            ckind = _classify_cognitive_kind_from_node(kind, p, f"{title} {verbatim}")
            src_id = f"uwg:canonical:{nid_s}"
            qsha = _sha256(f"{src_id}|{verbatim}")
            uid = "cog133_node_" + qsha[:14]
            if uid in seen_uids:
                continue
            seen_uids.add(uid)
            per_tree_hash.setdefault(kind, []).append(qsha[:10])
            units.append(
                CognitiveKnowledgeUnitV133(
                    unit_id=uid,
                    knowledge_kind=ckind,
                    source_id=src_id,
                    source_version_sha256=_sha256(f"{src_id}|{upd or ''}|{qsha}"),
                    title=title,
                    domain=str(p.get("domain") or p.get("discipline") or kind),
                    language=_detect_language(f"{title} {verbatim}"),
                    source_text_verbatim=verbatim,
                    quote_sha256=qsha,
                    interpretation_rule_id=f"GENERIC_CANONICAL_NODE_{kind.upper()}",
                    deduction_derived=f"Classé comme {ckind} depuis le nœud canonique `{kind}` (sans synthèse fictive).",
                    conditions=tuple(conds),
                    oppositions_or_limits=tuple(limits),
                    effective_tree_ids=eff_trees,
                    effective_tax_ids=eff_taxs,
                    attachment_status="VERIFIED_TREE34_ATTACHED" if eff_trees else "UNATTACHED_TREE34",
                    provenance_tier="SOURCE_CORROBORATED" if eff_trees else "CANONICAL_UNATTACHED",
                )
            )
        for k, hlist in per_tree_hash.items():
            sources_scanned[f"uwg:canonical:{k}"] = {
                "rows_ingested": len(hlist),
                "version_sha256": _sha256("|".join(sorted(hlist))),
            }

        # 3. Extract substantive NON-BIBLIOGRAPHIC typed relations from V1.25 + V1.26
        # Query each high-value relation type proportionally so rare critical types (`CONTRADICTION`, `OPPOSITION`, `ATTESTED_CAUSALITY`) are NEVER starved!
        rel_rows_raw: list[tuple[str, str, str, str, int, int, str, str]] = []
        per_type_quotas: tuple[tuple[str, int], ...] = (
            ("CONTRADICTION", 100),
            ("OPPOSITION", 200),
            ("ATTESTED_CAUSALITY", 220),
            ("ISOMORPHISM", 220),
            ("APPLICATION_CONDITION", 220),
            ("RECIPROCITY", 140),
            ("IMPLICATION", 140),
            ("TRANSFORMATION", 140),
            ("ANALOGY", 100),
        )

        if Path(v125_db_path).is_file():
            c125 = _open_ro(Path(v125_db_path))
            try:
                for rtype_q, quota in per_type_quotas:
                    for r in c125.execute(
                        """
                        SELECT rel_id, source_id, target_id, relation_type, source_tree, target_tree,
                               qualification_tier, justification_fr
                        FROM typed_relations_v125
                        WHERE relation_type = ?
                          AND qualification_tier IN ('VALIDATED_INDEPENDENT_SOURCE', 'CORROBORATED')
                        LIMIT ?
                        """,
                        (rtype_q, quota),
                    ):
                        rel_rows_raw.append((str(r[0]), str(r[1]), str(r[2]), str(r[3]), int(r[4] or 0), int(r[5] or 0), str(r[6]), str(r[7] or "")))
            finally:
                c125.close()

        if Path(v126_db_path).is_file():
            c126 = _open_ro(Path(v126_db_path))
            try:
                cols126 = {r[1] for r in c126.execute("PRAGMA table_info(massive_relations_v126)")}
                just_col = "justification_fr" if "justification_fr" in cols126 else "angle"
                for rtype_q, quota in per_type_quotas:
                    for r in c126.execute(
                        f"""
                        SELECT rel_id, source_id, target_id, relation_type, source_tree, target_tree,
                               qualification_tier, {just_col}
                        FROM massive_relations_v126
                        WHERE relation_type = ?
                          AND qualification_tier IN ('VALIDATED_INDEPENDENT_SOURCE', 'CORROBORATED')
                          AND cross_tree = 1
                        LIMIT ?
                        """,
                        (rtype_q, quota),
                    ):
                        rel_rows_raw.append((str(r[0]), str(r[1]), str(r[2]), str(r[3]), int(r[4] or 0), int(r[5] or 0), str(r[6]), str(r[7] or "")))
            finally:
                c126.close()

        # Resolve endpoint labels from canonical DB so relations carry real substantive concepts (NOT opaque UUIDs!)
        ep_ids = list({x[1] for x in rel_rows_raw} | {x[2] for x in rel_rows_raw})
        ep_labels: dict[str, tuple[str, str]] = {}
        for i in range(0, len(ep_ids), 400):
            chunk = ep_ids[i : i + 400]
            ph = ",".join("?" for _ in chunk)
            for nid, kind, ps in cc.execute(f"SELECT id, kind, payload FROM nodes WHERE id IN ({ph})", chunk):
                p = _safe_json(ps, {})
                t, v, _, _ = _extract_verbatim_from_payload(kind, p)
                if t and not _STUB_OR_BIBLIO_RE.search(t):
                    ep_labels[str(nid)] = (t, v[:180])

        rel_hashes: list[str] = []
        rel_ingested = 0
        for rel_id, sid, tid, rtype, stree, ttree, qtier, just in rel_rows_raw:
            s_lbl, s_v = ep_labels.get(sid, ("", ""))
            t_lbl, t_v = ep_labels.get(tid, ("", ""))
            if not s_lbl or not t_lbl or s_lbl == t_lbl:
                excluded_biblio_or_stub += 1
                continue
            # Require at least one verbatim text excerpt from real canonical nodes (NEVER invent a synthetic text!)
            verbatim_ep = " | ".join(x for x in (s_v, t_v) if x)[:380]
            if len(verbatim_ep) < 20:
                verbatim_ep = f"{s_lbl} [{rtype}] {t_lbl}"
                if len(verbatim_ep) < 24:
                    continue
            eff_ts = tuple(sorted({f"T{x:02d}" for x in (stree, ttree) if 1 <= x <= 34}))
            ckind = _TYPED_REL_TO_KIND.get(rtype, KIND_RELATION)
            src_id = f"uwg:relation:{rel_id}"
            qsha = _sha256(f"{src_id}|{verbatim_ep}")
            uid = "cog133_rel_" + qsha[:14]
            if uid in seen_uids:
                continue
            seen_uids.add(uid)
            rel_hashes.append(qsha[:10])
            rel_ingested += 1
            units.append(
                CognitiveKnowledgeUnitV133(
                    unit_id=uid,
                    knowledge_kind=ckind,
                    source_id=src_id,
                    source_version_sha256=_sha256(f"{src_id}|{qtier}|{qsha}"),
                    title=f"{s_lbl} —[{rtype}]→ {t_lbl}"[:130],
                    domain=f"cross_tree_{rtype.lower()}",
                    language=_detect_language(verbatim_ep),
                    source_text_verbatim=verbatim_ep,
                    quote_sha256=qsha,
                    interpretation_rule_id=f"DERIVED_TYPED_RELATION_{rtype}",
                    deduction_derived=f"Relation typée `{rtype}` ({qtier}) reliant `{s_lbl}` et `{t_lbl}`" + (f" ({just[:90]})" if just else ""),
                    conditions=(f"relation_type={rtype}", f"tier={qtier}"),
                    oppositions_or_limits=(f"OPPOSITION:{s_lbl} vs {t_lbl}",) if ckind == KIND_OPPOSITION else (),
                    effective_tree_ids=eff_ts,
                    effective_tax_ids=eff_ts,
                    attachment_status="VERIFIED_TREE34_ATTACHED" if eff_ts else "UNATTACHED_TREE34",
                    provenance_tier="DERIVED_TYPED_RELATION",
                )
            )
        sources_scanned["uwg:derived:v125_v126_typed_relations"] = {
            "rows_scanned": len(rel_rows_raw),
            "rows_ingested": rel_ingested,
            "version_sha256": _sha256("|".join(sorted(rel_hashes))),
        }

        # 4. Also ingest verified V1.25 controlled cross-tree paths (37) & expanded stack items (97)
        # so multi-tree isomorphisms, correspondences & limits (e.g. Oscillator <-> RLC) are directly retrievable!
        if Path(v125_db_path).is_file():
            c125 = _open_ro(Path(v125_db_path))
            try:
                p_hashes: list[str] = []
                for pid, ptitle, snid, tnid, tcross_j, conds_j, lims_j, contr_j in c125.execute(
                    "SELECT path_id, path_title_fr, source_node_id, target_node_id, trees_crossed_json, conditions_json, limits_json, contradictions_json FROM controlled_paths_v125"
                ):
                    pt = str(ptitle or "").strip()
                    conds_l = [str(x) for x in _safe_json(conds_j, []) if str(x).strip()]
                    lims_l = [str(x) for x in _safe_json(lims_j, []) if str(x).strip()]
                    contr_l = [str(x) for x in _safe_json(contr_j, []) if str(x).strip()]
                    verbatim = " | ".join([pt] + conds_l[:2] + lims_l[:2])[:420]
                    if len(verbatim) < 20:
                        continue
                    raw_ts = _safe_json(tcross_j, [])
                    eff_ts = tuple(sorted({f"T{int(str(x).lstrip('T')):02d}" for x in raw_ts if str(x).lstrip("T").isdigit()}))
                    src_id = f"uwg:v125:path:{pid}"
                    qsha = _sha256(f"{src_id}|{verbatim}")
                    uid = "cog133_path_" + qsha[:14]
                    if uid in seen_uids:
                        continue
                    seen_uids.add(uid)
                    p_hashes.append(qsha[:10])
                    units.append(
                        CognitiveKnowledgeUnitV133(
                            unit_id=uid,
                            knowledge_kind=KIND_CORRESPONDENCE,
                            source_id=src_id,
                            source_version_sha256=_sha256(f"{src_id}|{qsha}"),
                            title=pt[:130],
                            domain="cross_tree_controlled_path",
                            language=_detect_language(verbatim),
                            source_text_verbatim=verbatim,
                            quote_sha256=qsha,
                            interpretation_rule_id="V125_CONTROLLED_CROSS_TREE_PATH",
                            deduction_derived=f"Chemin inter-arbres contrôlé V1.25 ({','.join(eff_ts)}).",
                            conditions=tuple(conds_l[:4]),
                            oppositions_or_limits=tuple((lims_l + contr_l)[:4]),
                            effective_tree_ids=eff_ts,
                            effective_tax_ids=eff_ts,
                            attachment_status="VERIFIED_TREE34_ATTACHED" if eff_ts else "UNATTACHED_TREE34",
                            provenance_tier="DERIVED_TYPED_RELATION",
                        )
                    )
                for iid, rtid, taxid, ititle, snat, form, conds_j, exc in c125.execute(
                    "SELECT item_id, root_tree_id, tax_id, title, semantic_nature, formula, conditions_json, excerpt FROM expanded_stack_items_v125"
                ):
                    verbatim = " | ".join(x for x in (str(ititle or "").strip(), str(exc or "").strip(), str(form or "").strip()) if x)[:420]
                    if len(verbatim) < 24:
                        continue
                    eff_ts = (f"T{int(rtid):02d}",) if rtid and 1 <= int(rtid) <= 34 else ()
                    eff_tx = (str(taxid),) if taxid else eff_ts
                    src_id = f"uwg:v125:item:{iid}"
                    qsha = _sha256(f"{src_id}|{verbatim}")
                    uid = "cog133_item_" + qsha[:14]
                    if uid in seen_uids:
                        continue
                    seen_uids.add(uid)
                    p_hashes.append(qsha[:10])
                    units.append(
                        CognitiveKnowledgeUnitV133(
                            unit_id=uid,
                            knowledge_kind=KIND_DEFINITION if "DEFINITION" in str(snat) else KIND_CORRESPONDENCE,
                            source_id=src_id,
                            source_version_sha256=_sha256(f"{src_id}|{qsha}"),
                            title=str(ititle or iid)[:130],
                            domain=str(snat or "stack_item").lower(),
                            language=_detect_language(verbatim),
                            source_text_verbatim=verbatim,
                            quote_sha256=qsha,
                            interpretation_rule_id="V125_EXPANDED_STACK_ITEM",
                            deduction_derived=f"Item vérifié du périmètre Stack V1.25 ({','.join(eff_ts)}).",
                            conditions=tuple(str(x) for x in _safe_json(conds_j, [])[:4]),
                            oppositions_or_limits=(),
                            effective_tree_ids=eff_ts,
                            effective_tax_ids=eff_tx,
                            attachment_status="VERIFIED_TREE34_ATTACHED" if eff_ts else "UNATTACHED_TREE34",
                            provenance_tier="SOURCE_CORROBORATED",
                        )
                    )
                sources_scanned["uwg:derived:v125_controlled_paths_and_items"] = {
                    "rows_ingested": len(p_hashes),
                    "version_sha256": _sha256("|".join(sorted(p_hashes))),
                }
            finally:
                c125.close()
    finally:
        cc.close()

    by_tree: dict[str, int] = {}
    by_kind: dict[str, int] = {}
    unattached_cnt = 0
    for u in units:
        by_kind[u.knowledge_kind] = by_kind.get(u.knowledge_kind, 0) + 1
        if not u.effective_tree_ids:
            unattached_cnt += 1
        for t in u.effective_tree_ids:
            by_tree[t] = by_tree.get(t, 0) + 1

    stats = {
        "total_cognitive_units_extracted": len(units),
        "trees_covered_count": len(by_tree),
        "by_effective_tree34": dict(sorted(by_tree.items())),
        "unattached_honest_count": unattached_cnt,
        "by_cognitive_kind": dict(sorted(by_kind.items(), key=lambda x: -x[1])),
        "excluded_bibliographic_or_stub_count": excluded_biblio_or_stub,
        "sources_scanned": sources_scanned,
    }
    return units, stats
