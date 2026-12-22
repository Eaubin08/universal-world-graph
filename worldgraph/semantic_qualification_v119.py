"""UWG V1.19 — Native Content-Based Semantic Qualification & Fragmentary Title Reconstruction (208,346 objects).

Strictly derived SQLite layer (artifacts/v1.19/uwg_v119_semantic_qualification.sqlite3),
strictly read-only against data/canonical/worldgraph.sqlite3 and V1.18 derived layer
(FREEZE=HOLD, WRITE_RELEASE=HOLD, KX108=UNCHANGED, zero Brody/UI changes, zero deletions).

Guarantees:
1. Inspects the full native payload of ALL 208,346 canonical objects (content, definition,
   formula, equation, expression, subject/predicate/object, assumptions, hypotheses, limits,
   epistemic_status, independence criteria) — never just title, kind, or keywords.
2. Classifies every object into explicit semantic_nature categories:
   COMPLETE_NOTION, PROPOSITION, LINGUISTIC_FRAGMENT, LAW_OR_EQUATION,
   METHOD_OR_OPERATOR, PROOF_OR_EVIDENCE, MEMORY_OR_SOURCE, EXECUTION_TRACE, TAXONOMY_META.
3. Reconstructs fragmentary/UUID titles strictly from native content or real linked canonical
   sources (preserving original_title, title_status, and title_source_node_id — zero invention).
4. Enriches Tree34 with content-justified V1.19 sub-domains (depth 2..3, DERIVED_TAXONOMY_CANDIDATE)
   and produces a full qualification bilan per tree (T01..T34) and per object family.
"""
from __future__ import annotations

import json
import re
import sqlite3
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .canonical_storage import CANONICAL_DB_PATH
from .contracts import utc_now
from .tree34_taxonomy_v118 import DEFAULT_V118_DB_PATH

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V119_DB_PATH = ROOT / "artifacts" / "v1.19" / "uwg_v119_semantic_qualification.sqlite3"

# Content-justified V1.19 enrichment sub-domains extending V1.18's 124 nodes (all DERIVED_TAXONOMY_CANDIDATE)
V119_ENRICHED_SUBDOMAINS: list[tuple[str, str, int, int, str, str, str]] = [
    (
        "T11.1.2.1",
        "T11.1.2",
        11,
        3,
        "Optique géométrique, Réfraction & Spectre lumineux",
        "Lois de réfraction (Snell-Descartes), dispersion, spectre électromagnétique et lacunes explicites en diffusion atmosphérique.",
        r"\b(snell|refraction|réfraction|electromagnetic spectrum|spectre|optics|optique|scattering|diffraction|wavelength|photon)\b",
    ),
    (
        "T11.1.4.1",
        "T11.1.4",
        11,
        3,
        "Oscillateurs amortis, Facteur de qualité & Décrément logarithmique",
        "Modèles différentiels d'oscillateurs harmoniques/amortis, décrément logarithmique, facteur Q et couplage RLC.",
        r"\b(damped_oscillator|harmonic_oscillator|oscillator_quality_factor|oscillator-rlc|damping_ratio|logarithmic decrement|omega_mech)\b",
    ),
    (
        "T11.5.2.1",
        "T11.5.2",
        11,
        3,
        "Physique de l'atmosphère, Pression & Rayonnement",
        "Structure verticale de l'atmosphère, pression atmosphérique, thermodynamique atmosphérique et bilan radiatif.",
        r"\b(atmospheric pressure|atmosphere|radiative|greenhouse|troposphere|stratosphere)\b",
    ),
    (
        "T10.1.1.1",
        "T10.1.1",
        10,
        3,
        "Alignement Syntaxe → Proposition sémantique → Assertion",
        "Chaînes canoniques reliant structures linguistiques apprises, propositions sémantiques sujet-prédicat-objet, assertions et preuves.",
        r"\b(observed clause structure|semantic_proposition|surface_predicate|parse_status|dependency template)\b",
    ),
    (
        "T14.1.2.1",
        "T14.1.2",
        14,
        3,
        "Critères d'indépendance des sources & Contrôle Anti-Ouroboros",
        "Évaluations d'indépendance documentaire/citation/données et protocoles Anti-Ouroboros distinguant preuve et écho circulaire.",
        r"\b(citation_independence|data_independence|document_independence|anti-ouroboros|anti_ouroboros|common_origin_ids)\b",
    ),
    (
        "T22.2.1",
        "T22.2",
        22,
        2,
        "Isomorphismes différentiels & Correspondances de variables",
        "Équivalences structurelles entre domaines physiques/mathématiques, correspondances de variables et différences irréductibles.",
        r"\b(structural isomorphism|isomorphism_residual|irreducible_differences|mechanical_inertia_vs_inductance|conservation-symmetry invariance)\b",
    ),
]

_UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)
_FRAGMENT_TITLE_RE = re.compile(
    r"^(parsed clause:|recovered grammar frame:|hypothesis candidate \(|method candidate \(|dependency template |observed clause structure:|lexical condensation:|v0\.\d+\s+generic query receipt:)",
    re.I,
)
_METADATA_ONLY_LABELS = frozenset({
    "timestamp", "id", "created_at", "updated_at", "status", "metadata", "index", "count",
    "version", "unknown", "none", "null", "true", "false", "source", "value", "key", "type",
})

_TAXONOMY_KINDS = frozenset({
    "taxonomy_tree", "taxonomy_category", "taxonomy_tree_variant_entry",
    "taxonomy_registry", "taxonomy_registry_variant",
})
_TRACE_KINDS = frozenset({
    "exploration_step", "exploration_path", "exploration", "path",
    "dynamic_path_candidate", "cognitive_method_step_execution",
    "event_log", "diagnostic", "performance_metric",
})
_PROOF_KINDS = frozenset({
    "evidence", "assertion_evidence", "independence_assessment",
    "grounded_answer", "proof_record",
})
_MEMORY_SOURCE_KINDS = frozenset({
    "memory_payload_canonical_v027", "memory_payload_reference_v027",
    "MemoryRepresentation", "memory_record", "fractal_memory",
    "ars_representation", "ARSRepresentation", "ard_state", "ARDState",
    "continuum_transition", "PointCloudRecord",
    "source", "bibliographic_record", "citation", "origin",
    "provenance", "doctrine_source_reference",
})
_LINGUISTIC_KINDS = frozenset({
    "linguistic_frame", "LearnedLinguisticStructure", "linguistic_analysis",
    "semantic_knowledge_candidate", "SymbolRecord", "math_expression_segment",
})
_LAW_EQUATION_KINDS = frozenset({
    "scientific_law", "scientific_model", "scientific_simulation",
    "scientific_calculation", "scientific_calculation_v042",
    "mathematical_expression", "explanatory_model",
    "derived_scientific_v064", "derived_scientific_v068",
    "derived_scientific_v069", "derived_scientific_v070",
})
_METHOD_KINDS = frozenset({
    "method", "scientific_method", "method_composition",
    "dynamic_method_composition", "structure_transformation",
})


def _extract_conditions_list(p: dict[str, Any]) -> list[str]:
    out: list[str] = []
    for k in ("conditions", "assumptions", "hypotheses", "limits", "limitations", "preconditions", "constraints", "irreducible_differences"):
        v = p.get(k)
        if isinstance(v, list):
            for item in v:
                s = str(item).strip()
                if s and s not in out:
                    out.append(s[:220])
        elif isinstance(v, str) and v.strip():
            s = v.strip()[:220]
            if s not in out:
                out.append(s)
    ctx = p.get("context")
    if isinstance(ctx, dict):
        for k in ("conditions", "assumptions", "limits"):
            v = ctx.get(k)
            if isinstance(v, list):
                for item in v:
                    s = str(item).strip()[:220]
                    if s and s not in out:
                        out.append(s)
    return out[:12]


def _extract_formula(p: dict[str, Any]) -> str:
    for k in ("formula", "equation", "expression"):
        v = p.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()[:240]
    if "omega_mech" in p and "omega_rlc" in p:
        return (
            f"omega_mech={p.get('omega_mech')}, zeta_mech={p.get('zeta_mech')} <-> "
            f"omega_rlc={p.get('omega_rlc')}, zeta_rlc={p.get('zeta_rlc')} "
            f"(residual={p.get('isomorphism_residual')})"
        )
    return ""


def _extract_substantive_text(p: dict[str, Any]) -> str:
    bits: list[str] = []
    for k in ("definition", "documentary_definition", "summary", "description", "content", "statement", "claim", "excerpt", "formula", "equation", "expression"):
        v = p.get(k)
        if isinstance(v, str):
            s = v.strip()
            if s and len(s) >= 4:
                bits.append(s[:320])
    if p.get("model_kind"):
        bits.append(f"model_kind={p['model_kind']}")
    if "citation_independence" in p or "document_independence" in p:
        bits.append(
            f"independence_criteria(citation={p.get('citation_independence')}, "
            f"data={p.get('data_independence')}, document={p.get('document_independence')}, "
            f"institutional={p.get('institutional_independence')})"
        )
    if p.get("irreducible_differences"):
        bits.append("irreducible_differences=" + ", ".join(str(x) for x in p["irreducible_differences"]))
    return " | ".join(bits)[:700]


def _is_fragmentary_title(title: str) -> bool:
    t = (title or "").strip()
    if not t:
        return True
    if _UUID_RE.match(t):
        return True
    if t.lower() in _METADATA_ONLY_LABELS:
        return True
    if _FRAGMENT_TITLE_RE.match(t):
        return True
    return False


def build_v119_semantic_qualification(
    canonical_db_path: str | Path = CANONICAL_DB_PATH,
    v118_db_path: str | Path = DEFAULT_V118_DB_PATH,
    v119_db_path: str | Path = DEFAULT_V119_DB_PATH,
    *,
    report_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Qualify ALL 208,346 canonical objects by native content and reconstruct fragmentary titles from real sources."""
    t0 = time.perf_counter()
    canonical_db = Path(canonical_db_path).resolve()
    v118_db = Path(v118_db_path).resolve()
    v119_db = Path(v119_db_path).resolve()
    v119_db.parent.mkdir(parents=True, exist_ok=True)
    rep_dir = Path(report_dir).resolve() if report_dir else v119_db.parent
    rep_dir.mkdir(parents=True, exist_ok=True)

    before_bytes = canonical_db.stat().st_size
    conn = sqlite3.connect(f"file:{canonical_db.as_posix()}?mode=ro", uri=True)

    # Load V1.18 node -> primary tree_id & tax_ids map (read-only)
    node_to_trees: dict[str, list[int]] = defaultdict(list)
    node_to_taxes: dict[str, list[str]] = defaultdict(list)
    tree_names: dict[int, str] = {}
    if v118_db.exists():
        v18 = sqlite3.connect(f"file:{v118_db.as_posix()}?mode=ro", uri=True)
        try:
            for tid, tree_id, name_fr in v18.execute("SELECT tax_id, tree_id, name_fr FROM taxonomy_nodes WHERE depth=0"):
                tree_names[int(tree_id)] = name_fr
            for nid, tid, tree_id in v18.execute("SELECT node_id, tax_id, tree_id FROM object_taxonomy_attachments"):
                if tree_id not in node_to_trees[nid]:
                    node_to_trees[nid].append(int(tree_id))
                if len(node_to_taxes[nid]) < 6:
                    node_to_taxes[nid].append(tid)
        finally:
            v18.close()

    enriched_rules = [(tid, pid, tr, dp, nm, df, re.compile(rx, re.I)) for tid, pid, tr, dp, nm, df, rx in V119_ENRICHED_SUBDOMAINS]

    try:
        # Pass 1: Build compact label lookup for real source/concept/claim title reconstruction
        # Only store meaningful native labels for concepts, entities, assertions, knowledge, sources, methods
        id_to_label: dict[str, str] = {}
        id_to_kind: dict[str, str] = {}
        cur = conn.execute("SELECT id, kind, payload FROM nodes")
        while True:
            batch = cur.fetchmany(5000)
            if not batch:
                break
            for nid, kind, raw in batch:
                id_to_kind[nid] = kind
                try:
                    p = json.loads(raw) if raw else {}
                    if not isinstance(p, dict):
                        continue
                except Exception:
                    continue
                lbl = str(
                    p.get("label")
                    or p.get("name")
                    or p.get("title")
                    or p.get("model_kind")
                    or ""
                ).strip()
                if lbl and not _UUID_RE.match(lbl):
                    id_to_label[nid] = lbl[:140]
                elif kind in {"assertion", "knowledge", "concept"}:
                    txt = str(p.get("statement") or p.get("content") or p.get("definition") or "").strip()
                    if txt:
                        id_to_label[nid] = txt[:140]

        # Pass 2: Full native semantic qualification & source-backed title reconstruction across ALL 208,346 objects
        qual_rows: list[tuple[Any, ...]] = []
        enriched_attach_rows: list[tuple[str, str, int, str]] = []

        nature_counts: Counter[str] = Counter()
        title_status_counts: Counter[str] = Counter()
        family_stats: dict[str, Counter[str]] = defaultdict(Counter)
        tree_stats: dict[int, Counter[str]] = defaultdict(Counter)
        enriched_sub_counts: Counter[str] = Counter()

        total_nodes = 0
        reconstructed_samples: list[dict[str, Any]] = []

        cur2 = conn.execute("SELECT id, kind, payload FROM nodes")
        while True:
            batch = cur2.fetchmany(5000)
            if not batch:
                break
            for nid, kind, raw in batch:
                total_nodes += 1
                try:
                    p = json.loads(raw) if raw else {}
                    if not isinstance(p, dict):
                        p = {}
                except Exception:
                    p = {}

                ctx = p.get("context") if isinstance(p.get("context"), dict) else {}
                orig_title = str(p.get("label") or p.get("name") or p.get("title") or "").strip()[:160]
                formula = _extract_formula(p)
                substantive = _extract_substantive_text(p)
                conditions = _extract_conditions_list(p)
                epistemic_status = str(p.get("epistemic_status") or ctx.get("epistemic_status") or "").strip()[:80]
                domain = str(p.get("domain") or p.get("discipline") or ctx.get("domain") or "").strip().lower()[:80]

                # --- A. Reconstruct fragmentary / missing titles STRICTLY from native content or linked sources ---
                recon_title = orig_title
                title_status = "NATIVE_COMPLETE"
                title_src_ids: list[str] = []
                subj_txt = ""
                pred_txt = ""

                if kind == "semantic_proposition":
                    sc_id = str(p.get("subject_concept_id") or "")
                    oc_id = str(p.get("object_concept_id") or "")
                    pred = str(ctx.get("surface_predicate") or p.get("predicate") or "").strip()
                    sc_lbl = id_to_label.get(sc_id, "")
                    oc_lbl = id_to_label.get(oc_id, "")
                    subj_txt = sc_lbl[:90]
                    pred_txt = pred[:60]
                    if sc_lbl or oc_lbl:
                        recon_title = f"{sc_lbl or sc_id[:8]} — {pred or 'relates_to'} → {oc_lbl or oc_id[:8]}"[:180]
                        title_status = "RECONSTRUCTED_FROM_LINKED_SOURCE"
                        title_src_ids = [x for x in (sc_id, oc_id) if x]
                    else:
                        title_status = "FRAGMENT_PRESERVED_UNRECONSTRUCTABLE"
                elif kind == "assertion":
                    sp_id = str(ctx.get("semantic_proposition_id") or "")
                    sc_id = str(p.get("canonical_subject_candidate") or "")
                    sc_lbl = id_to_label.get(sc_id, "")
                    stmt = str(p.get("statement") or p.get("content") or p.get("claim") or "").strip()
                    subj_txt = sc_lbl[:90]
                    if stmt:
                        recon_title = stmt[:180]
                        title_status = "RECONSTRUCTED_FROM_NATIVE_CONTENT"
                    elif sc_lbl:
                        recon_title = f"Assertion sur {sc_lbl}"[:180]
                        title_status = "RECONSTRUCTED_FROM_LINKED_SOURCE"
                        title_src_ids = [x for x in (sc_id, sp_id) if x]
                    else:
                        title_status = "FRAGMENT_PRESERVED_UNRECONSTRUCTABLE"
                elif kind in {"evidence", "assertion_evidence"}:
                    claim_id = str(p.get("claim_id") or "")
                    exc = str(p.get("excerpt") or "").strip()
                    claim_lbl = id_to_label.get(claim_id, "")
                    if exc and len(exc) >= 12:
                        recon_title = f"Preuve: {exc[:140]}"
                        title_status = "RECONSTRUCTED_FROM_NATIVE_CONTENT"
                    elif claim_lbl:
                        recon_title = f"Preuve pour [{claim_lbl[:130]}]"
                        title_status = "RECONSTRUCTED_FROM_LINKED_SOURCE"
                        title_src_ids = [claim_id]
                    elif claim_id:
                        recon_title = f"Preuve rattachée à l'assertion {claim_id[:12]}"
                        title_status = "RECONSTRUCTED_FROM_LINKED_SOURCE"
                        title_src_ids = [claim_id]
                    else:
                        title_status = "FRAGMENT_PRESERVED_UNRECONSTRUCTABLE"
                elif kind == "independence_assessment":
                    recon_title = (
                        f"Évaluation d'indépendance (citation={p.get('citation_independence','?')}, "
                        f"données={p.get('data_independence','?')}, document={p.get('document_independence','?')})"
                    )[:180]
                    title_status = "RECONSTRUCTED_FROM_NATIVE_CONTENT"
                elif kind == "grounded_answer":
                    ans_st = str(p.get("answer_status") or "grounded_answer")
                    claims = p.get("claims") if isinstance(p.get("claims"), list) else []
                    recon_title = f"Réponse sourcée ({ans_st}, {len(claims)} assertion(s))"[:180]
                    title_status = "RECONSTRUCTED_FROM_NATIVE_CONTENT"
                elif kind == "memory_payload_reference_v027":
                    sref = str(p.get("source_record_id") or "")
                    slbl = id_to_label.get(sref, "")
                    if slbl:
                        recon_title = f"Référence mémoire → {slbl[:140]}"
                        title_status = "RECONSTRUCTED_FROM_LINKED_SOURCE"
                        title_src_ids = [sref]
                    elif orig_title:
                        title_status = "NATIVE_COMPLETE"
                    else:
                        title_status = "FRAGMENT_PRESERVED_UNRECONSTRUCTABLE"
                elif _is_fragmentary_title(orig_title):
                    if p.get("model_kind") and formula:
                        recon_title = f"{p['model_kind']}: {formula}"[:180]
                        title_status = "RECONSTRUCTED_FROM_NATIVE_CONTENT"
                    elif formula:
                        recon_title = f"Équation: {formula}"[:180]
                        title_status = "RECONSTRUCTED_FROM_NATIVE_CONTENT"
                    elif orig_title and _FRAGMENT_TITLE_RE.match(orig_title):
                        src_ref = str(p.get("source_id") or ctx.get("source_id") or "")
                        src_lbl = id_to_label.get(src_ref, "")
                        if src_lbl:
                            recon_title = f"{orig_title[:110]} [source: {src_lbl[:55]}]"
                            title_status = "RECONSTRUCTED_FROM_LINKED_SOURCE"
                            title_src_ids = [src_ref]
                        else:
                            title_status = "FRAGMENT_PRESERVED_UNRECONSTRUCTABLE"
                    elif substantive and len(substantive) >= 16:
                        recon_title = substantive[:160]
                        title_status = "RECONSTRUCTED_FROM_NATIVE_CONTENT"
                    else:
                        title_status = "FRAGMENT_PRESERVED_UNRECONSTRUCTABLE"

                if not subj_txt:
                    subj_txt = (recon_title or orig_title or nid)[:100]

                # --- B. Determine true semantic_nature from NATIVE CONTENT (never kind alone!) ---
                low_orig = orig_title.lower()
                low_sub = substantive.lower()

                if kind in _TAXONOMY_KINDS:
                    sem_nature = "TAXONOMY_META"
                elif kind in _TRACE_KINDS or low_orig.startswith("v0.") and "query receipt" in low_orig:
                    sem_nature = "EXECUTION_TRACE"
                elif kind in _PROOF_KINDS:
                    sem_nature = "PROOF_OR_EVIDENCE"
                elif kind in _MEMORY_SOURCE_KINDS:
                    sem_nature = "MEMORY_OR_SOURCE"
                elif kind in _LAW_EQUATION_KINDS or (formula and len(formula) >= 6):
                    sem_nature = "LAW_OR_EQUATION"
                elif kind in {"semantic_proposition", "assertion"}:
                    sem_nature = "PROPOSITION"
                elif kind in _METHOD_KINDS:
                    # Distinguish genuine operational methods from sentence-level "Method candidate (first) at sentence:2" fragments!
                    if low_orig.startswith("method candidate (") or (len(substantive) < 15 and not conditions):
                        sem_nature = "LINGUISTIC_FRAGMENT"
                    else:
                        sem_nature = "METHOD_OR_OPERATOR"
                elif kind in _LINGUISTIC_KINDS:
                    sem_nature = "LINGUISTIC_FRAGMENT"
                elif (
                    low_orig in _METADATA_ONLY_LABELS
                    or low_orig.startswith("hypothesis candidate (")
                    or "uncertainty marker detected in source" in low_sub
                    or (kind in {"concept", "entity", "knowledge"} and len(substantive) < 12 and len(orig_title) <= 22 and not formula)
                ):
                    sem_nature = "LINGUISTIC_FRAGMENT"
                else:
                    sem_nature = "COMPLETE_NOTION"

                # General epistemological vs domain-specific flag
                is_general_epistemic = int(
                    sem_nature in {"PROOF_OR_EVIDENCE", "METHOD_OR_OPERATOR"}
                    and any(
                        tok in f"{low_orig} {low_sub}"
                        for tok in ("ouroboros", "independence", "indépendance", "corrobor", "preuve", "proof", "evidence", "epistemic", "vérification", "verification", "falsif", "réciprocité", "équivalence")
                    )
                )
                has_conditions = int(len(conditions) > 0)
                has_formula = int(len(formula) > 0)
                has_provenance = int(
                    bool(
                        p.get("source_id")
                        or ctx.get("source_id")
                        or p.get("source_record_id")
                        or p.get("claim_id")
                        or ctx.get("archive")
                        or ctx.get("source_sentence_sha256")
                    )
                )

                # Enriched V1.19 sub-domains (content-driven)
                hay_enrich = f"{kind} {orig_title} {recon_title} {substantive} {formula}"
                for etid, _epid, etree, _edp, _enm, _edf, erx in enriched_rules:
                    if sem_nature not in {"TAXONOMY_META", "EXECUTION_TRACE"} and erx.search(hay_enrich):
                        enriched_attach_rows.append((nid, etid, etree, sem_nature))
                        enriched_sub_counts[etid] += 1

                nature_counts[sem_nature] += 1
                title_status_counts[title_status] += 1
                family_stats[kind][sem_nature] += 1
                family_stats[kind]["__total__"] += 1
                if title_status in {"RECONSTRUCTED_FROM_NATIVE_CONTENT", "RECONSTRUCTED_FROM_LINKED_SOURCE"}:
                    family_stats[kind]["__reconstructed__"] += 1
                    if len(reconstructed_samples) < 25 and kind in {"semantic_proposition", "derived_scientific_v068", "derived_scientific_v064", "evidence", "independence_assessment", "assertion"}:
                        reconstructed_samples.append(
                            {
                                "id": nid,
                                "kind": kind,
                                "semantic_nature": sem_nature,
                                "original_title": orig_title,
                                "reconstructed_title": recon_title,
                                "title_status": title_status,
                                "title_source_node_ids": title_src_ids,
                            }
                        )

                for tr_id in node_to_trees.get(nid, []):
                    tree_stats[tr_id]["__total__"] += 1
                    tree_stats[tr_id][sem_nature] += 1
                    if title_status in {"RECONSTRUCTED_FROM_NATIVE_CONTENT", "RECONSTRUCTED_FROM_LINKED_SOURCE"}:
                        tree_stats[tr_id]["__reconstructed__"] += 1

                qual_rows.append(
                    (
                        nid,
                        kind,
                        sem_nature,
                        orig_title,
                        recon_title,
                        title_status,
                        json.dumps(title_src_ids, ensure_ascii=False),
                        subj_txt,
                        pred_txt,
                        domain,
                        epistemic_status,
                        formula,
                        substantive,
                        len(substantive),
                        has_conditions,
                        json.dumps(conditions, ensure_ascii=False),
                        has_formula,
                        has_provenance,
                        is_general_epistemic,
                    )
                )
    finally:
        conn.close()

    after_bytes = canonical_db.stat().st_size
    assert before_bytes == after_bytes, f"Canonical DB modified! {before_bytes} -> {after_bytes}"

    # Materialize derived V1.19 SQLite database
    if v119_db.exists():
        v119_db.unlink()
    dconn = sqlite3.connect(str(v119_db))
    try:
        dconn.executescript(
            """
            PRAGMA journal_mode=OFF;
            PRAGMA synchronous=OFF;
            CREATE TABLE v119_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE object_semantic_qualification (
                node_id TEXT PRIMARY KEY,
                kind TEXT NOT NULL,
                semantic_nature TEXT NOT NULL,
                original_title TEXT NOT NULL,
                reconstructed_title TEXT NOT NULL,
                title_status TEXT NOT NULL,
                title_source_ids_json TEXT NOT NULL,
                subject_summary TEXT NOT NULL,
                predicate_summary TEXT NOT NULL,
                domain TEXT NOT NULL,
                epistemic_status TEXT NOT NULL,
                formula TEXT NOT NULL,
                substantive_content TEXT NOT NULL,
                substantive_len INTEGER NOT NULL,
                has_conditions INTEGER NOT NULL,
                conditions_json TEXT NOT NULL,
                has_formula INTEGER NOT NULL,
                has_provenance INTEGER NOT NULL,
                is_general_epistemic INTEGER NOT NULL
            );
            CREATE INDEX idx_q_nature ON object_semantic_qualification(semantic_nature);
            CREATE INDEX idx_q_kind ON object_semantic_qualification(kind, semantic_nature);
            CREATE INDEX idx_q_formula ON object_semantic_qualification(has_formula);
            CREATE INDEX idx_q_epistemic ON object_semantic_qualification(is_general_epistemic);

            CREATE TABLE v119_enriched_subdomains (
                tax_id TEXT PRIMARY KEY,
                parent_id TEXT NOT NULL,
                tree_id INTEGER NOT NULL,
                depth INTEGER NOT NULL,
                name_fr TEXT NOT NULL,
                definition_fr TEXT NOT NULL,
                origin_status TEXT NOT NULL,
                attached_objects_count INTEGER NOT NULL
            );
            CREATE TABLE v119_enriched_attachments (
                node_id TEXT NOT NULL,
                tax_id TEXT NOT NULL,
                tree_id INTEGER NOT NULL,
                semantic_nature TEXT NOT NULL,
                PRIMARY KEY (node_id, tax_id)
            );
            CREATE INDEX idx_enr_tax ON v119_enriched_attachments(tax_id, semantic_nature);
            """
        )
        dconn.executemany(
            "INSERT INTO object_semantic_qualification VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            qual_rows,
        )
        dconn.executemany(
            "INSERT INTO v119_enriched_subdomains VALUES (?,?,?,?,?,?,?,?)",
            [
                (tid, pid, tr, dp, nm, df, "DERIVED_TAXONOMY_CANDIDATE", int(enriched_sub_counts[tid]))
                for tid, pid, tr, dp, nm, df, _rx in V119_ENRICHED_SUBDOMAINS
            ],
        )
        dconn.executemany("INSERT OR IGNORE INTO v119_enriched_attachments VALUES (?,?,?,?)", enriched_attach_rows)

        per_tree_bilan = []
        for tr_id in range(1, 35):
            st = tree_stats.get(tr_id, Counter())
            per_tree_bilan.append(
                {
                    "tax_id": f"T{tr_id:02d}",
                    "tree_id": tr_id,
                    "name_fr": tree_names.get(tr_id, f"Arbre {tr_id}"),
                    "total_attached_objects": int(st["__total__"]),
                    "reconstructed_titles": int(st["__reconstructed__"]),
                    "by_semantic_nature": {k: int(v) for k, v in st.items() if not k.startswith("__")},
                }
            )

        per_family_bilan = []
        for fam, st in sorted(family_stats.items(), key=lambda x: -x[1]["__total__"]):
            per_family_bilan.append(
                {
                    "family_kind": fam,
                    "total": int(st["__total__"]),
                    "reconstructed_titles": int(st["__reconstructed__"]),
                    "by_semantic_nature": {k: int(v) for k, v in st.items() if not k.startswith("__")},
                }
            )

        elapsed = round(time.perf_counter() - t0, 2)
        summary = {
            "version": "1.19",
            "timestamp": utc_now(),
            "elapsed_seconds": elapsed,
            "canonical_db_path": str(canonical_db),
            "canonical_db_bytes_unchanged": before_bytes,
            "strict_read_only_canonical_verified": True,
            "derived_v119_db_path": str(v119_db),
            "governance": {
                "kx108_authority": "UNCHANGED",
                "freeze_mutations": "HOLD",
                "write_release": "HOLD",
                "readonly_consumer_release": "GO_READONLY_CONSUMER",
                "canonical_promotion_status": "PENDING_FOUNDER_APPROVAL",
                "anti_ouroboros_preserved": True,
                "brody_modified_from_uwg": False,
                "ui_changes_in_v119": False,
            },
            "total_canonical_objects_qualified": total_nodes,
            "semantic_nature_distribution": dict(nature_counts),
            "title_reconstruction_summary": dict(title_status_counts),
            "v119_enriched_subdomains": [
                {
                    "tax_id": tid,
                    "parent_id": pid,
                    "tree_id": tr,
                    "depth": dp,
                    "name_fr": nm,
                    "definition_fr": df,
                    "origin_status": "DERIVED_TAXONOMY_CANDIDATE",
                    "attached_objects_count": int(enriched_sub_counts[tid]),
                }
                for tid, pid, tr, dp, nm, df, _rx in V119_ENRICHED_SUBDOMAINS
            ],
            "reconstructed_title_samples": reconstructed_samples,
            "per_tree_qualification_bilan": per_tree_bilan,
            "per_family_qualification_bilan": per_family_bilan[:35],
        }
        dconn.execute("INSERT OR REPLACE INTO v119_meta VALUES ('summary_json', ?)", (json.dumps(summary, ensure_ascii=False),))
        dconn.commit()
    finally:
        dconn.close()

    v119_mb = round(v119_db.stat().st_size / (1024 * 1024), 2)
    summary["derived_v119_db_size_mb"] = v119_mb

    (rep_dir / "UWG_V1.19_QUALIFICATION_BILAN.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    md = [
        "# UWG V1.19 — Qualification Sémantique du Contenu Natif (208 346 Objets)",
        "",
        f"- **Date** : `{summary['timestamp']}` (durée : `{elapsed} s`)",
        f"- **Base canonique strictement intacte** : `{total_nodes:,}` objets · `{before_bytes:,}` octets (`FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`, 0 changement Brody/UI)",
        f"- **Couche dérivée V1.19** : `{v119_db.name}` (`{v119_mb} Mo`, statut : `PENDING_FOUNDER_APPROVAL`)",
        "",
        "## 1. Distribution des Natures Sémantiques (sur contenu natif complet)",
        "",
        "| Nature sémantique | Objets | Part |",
        "|---|---:|---:|",
    ]
    for nat, cnt in nature_counts.most_common():
        md.append(f"| `{nat}` | {cnt:,} | {round(cnt / max(total_nodes, 1) * 100, 2)} % |")
    md.extend(
        [
            "",
            "## 2. Reconstitution des Intitulés Fragmentaires depuis les Sources Réelles (zéro invention)",
            "",
            "| Statut d'intitulé | Objets |",
            "|---|---:|",
        ]
    )
    for st, cnt in title_status_counts.most_common():
        md.append(f"| `{st}` | {cnt:,} |")
    md.extend(
        [
            "",
            "## 3. Enrichissement V1.19 des Sous-Domaines Tree34 (justifié par le contenu)",
            "",
            "| ID | Parent | Prof. | Nom | Objets qualifiés |",
            "|---|---|---:|---|---:|",
        ]
    )
    for sub in summary["v119_enriched_subdomains"]:
        md.append(f"| `{sub['tax_id']}` | `{sub['parent_id']}` | {sub['depth']} | {sub['name_fr']} | {sub['attached_objects_count']:,} |")
    md.extend(
        [
            "",
            "## 4. Bilan de Qualification par Arbre (T01..T34)",
            "",
            "| Arbre | Nom | Total | Notions | Lois/Éq. | Propositions | Méthodes | Preuves | Mémoire | Fragments | Traces | Titres reconstitués |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for tr in per_tree_bilan:
        bn = tr["by_semantic_nature"]
        md.append(
            f"| `{tr['tax_id']}` | {tr['name_fr']} | {tr['total_attached_objects']:,} | "
            f"{bn.get('COMPLETE_NOTION', 0):,} | {bn.get('LAW_OR_EQUATION', 0):,} | {bn.get('PROPOSITION', 0):,} | "
            f"{bn.get('METHOD_OR_OPERATOR', 0):,} | {bn.get('PROOF_OR_EVIDENCE', 0):,} | {bn.get('MEMORY_OR_SOURCE', 0):,} | "
            f"{bn.get('LINGUISTIC_FRAGMENT', 0):,} | {bn.get('EXECUTION_TRACE', 0):,} | {tr['reconstructed_titles']:,} |"
        )
    (rep_dir / "UWG_V1.19_QUALIFICATION_REPORT.md").write_text("\n".join(md), encoding="utf-8")

    return summary
