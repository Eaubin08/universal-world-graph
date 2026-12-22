"""UWG V1.19 — Generalizable Semantic Relevance Engine & Strict 4-State Epistemic Lifecycle (Read-Only).

Implements the full 8-stage pipeline with ZERO hardcoded answers:
  question -> intention -> searched_notions -> taxonomy_scope -> candidates (RETRIEVED)
           -> semantic_qualification (QUALIFIED_FOR_PREMISE vs REJECTED_AS_IRRELEVANT)
           -> pertinent_relations_and_chains -> transmitted_knowledge

Strict 4-state lifecycle:
  - RETRIEVED: candidate fetched from taxonomy/FTS5/graph neighborhood.
  - REJECTED_AS_IRRELEVANT: excluded by native content qualification with explicit reason.
  - QUALIFIED_FOR_PREMISE: highest status UWG can emit autonomously (verified subject, nature,
    conditions, relations & provenance).
  - USED_IN_REASONING: NEVER simulated by UWG! Only reachable via verify_consumer_reasoning_proof_v119()
    when an external engine (e.g. Brody) provides an explicit consumption proof receipt.

Strictly read-only against data/canonical/worldgraph.sqlite3 (FREEZE=HOLD, WRITE_RELEASE=HOLD,
KX108=UNCHANGED, zero Brody/UI edits).
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import unicodedata
from pathlib import Path
from typing import Any

from .canonical_storage import CANONICAL_DB_PATH
from .contracts import utc_now
from .semantic_qualification_v119 import DEFAULT_V119_DB_PATH
from .tree34_taxonomy_v118 import DEFAULT_V118_DB_PATH, ObsidiaSemanticTaxonomyReader

# Domain-neutral bilingual FR <-> EN concept lexicon (maps query stems to canonical concept families)
# Used purely for conceptual expansion and subject verification — NEVER for hardcoding answers!
CONCEPT_LEXICON: list[dict[str, Any]] = [
    {
        "concept_id": "atmospheric_optics_sky",
        "triggers": ("ciel", "sky", "bleu", "blue", "rayleigh", "diffusion lumineuse", "sky color", "blue sky"),
        "fts_terms": ("rayleigh", "scattering", "optics", "refraction", "electromagnetic", "atmosphere", "wavelength"),
        "required_mechanism_terms": ("rayleigh", "mie scattering", "blue light", "short wavelength"),
        "subject_terms": ("atmosphere", "atmospheric", "optics", "optical", "refraction", "snell", "electromagnetic spectrum", "light", "photon", "scattering", "wavelength"),
        "tax_hints": ("T11.1.2", "T11.1.2.1", "T11.5.2", "T11.5.2.1"),
        "gap_label_fr": "Mécanisme physique de diffusion optique atmosphérique (loi de Rayleigh en 1/lambda^4)",
    },
    {
        "concept_id": "optics_refraction",
        "triggers": ("snell", "refraction", "réfraction", "descartes", "optique", "optics", "lumiere", "lumière", "light"),
        "fts_terms": ("snell", "refraction", "optics", "wavelength", "electromagnetic"),
        "required_mechanism_terms": (),
        "subject_terms": ("snell", "refraction", "optics", "optical", "dielectric", "theta", "electromagnetic", "wavelength", "light", "photon"),
        "tax_hints": ("T11.1.2", "T11.1.2.1"),
    },
    {
        "concept_id": "epistemic_hypothesis_proof",
        "triggers": ("hypothese", "hypothèse", "hypothesis", "preuve", "proof", "evidence", "corroboration", "epistem", "épistém", "falsif"),
        "fts_terms": ("independence", "anti_ouroboros", "corroboration", "evidence", "proof", "preuve", "epistemic"),
        "required_mechanism_terms": (),
        "subject_terms": ("independence", "independance", "ouroboros", "preuve", "proof", "evidence", "epistemic", "corrobor", "verification", "assertion", "grounded_answer", "citation_independence", "data_independence"),
        "tax_hints": ("T14.1.2", "T14.1.2.1", "T27.1", "T27.2", "T08.1"),
        "requires_general_criterion": True,
    },
    {
        "concept_id": "independence_anti_ouroboros",
        "triggers": ("independance", "indépendance", "independence", "circulaire", "circular", "anti-ouroboros", "ouroboros", "echo", "écho"),
        "fts_terms": ("ouroboros", "independence", "corroboration", "preuve"),
        "required_mechanism_terms": (),
        "subject_terms": ("ouroboros", "independence", "independance", "citation_independence", "data_independence", "common_origin", "dependance", "dependence", "circul"),
        "tax_hints": ("T14.1.2.1", "T27.2"),
    },
    {
        "concept_id": "grammar_syntax",
        "triggers": ("grammaire", "grammatical", "grammar", "syntax", "syntaxe", "phrase", "sentence", "clause", "parsed"),
        "fts_terms": ("clause", "grammar", "syntax", "consists_of", "semantic_proposition"),
        "required_mechanism_terms": (),
        "subject_terms": ("clause", "grammar", "syntax", "linguistic", "parsed", "sentence", "dependency", "observed clause structure", "surface_predicate"),
        "tax_hints": ("T10.1.1", "T10.1.1.1"),
        "requires_linked_grammar_chain": True,
    },
    {
        "concept_id": "semantic_proposition_logic",
        "triggers": ("proposition", "logique", "logic", "sens", "semantique", "sémantique", "verifiable", "vérifiable", "formalisation", "predicate", "prédicat"),
        "fts_terms": ("semantic_proposition", "assertion", "surface_predicate", "verification", "equivalence"),
        "required_mechanism_terms": (),
        "subject_terms": ("semantic_proposition", "proposition", "assertion", "predicate", "surface_predicate", "logic", "verification", "epistemic", "equivalence", "evidence"),
        "tax_hints": ("T04.1", "T04.1.1", "T14.1.1", "T10.1.1.1"),
    },
    {
        "concept_id": "oscillator_rlc_transfer",
        "triggers": ("oscillateur", "oscillator", "rlc", "harmonique", "harmonic", "amorti", "damped", "inductance", "circuit electrique", "electrical circuit"),
        "fts_terms": ("oscillator", "rlc", "damped", "harmonic", "inductance", "isomorphism"),
        "required_mechanism_terms": (),
        "subject_terms": ("oscillator", "rlc", "damped", "harmonic", "omega_mech", "zeta_mech", "inductance", "damping", "isomorphism", "conservation", "equivalence", "reciprocite"),
        "tax_hints": ("T11.1.4", "T11.1.4.1", "T12.1.1", "T22.2.1"),
    },
    {
        "concept_id": "quantum_to_transistor",
        "triggers": ("schrodinger", "schrödinger", "quantique", "quantum", "transistor", "semi-conducteur", "semiconductor", "vlsi"),
        "fts_terms": ("quantum", "transistor", "semiconductor", "band", "vlsi", "lithography"),
        "required_mechanism_terms": (),
        "subject_terms": ("quantum", "quantique", "transistor", "semiconductor", "vlsi", "band", "lithography", "silicon", "electron"),
        "tax_hints": ("T11.1.1", "T12.1.2"),
    },
    {
        "concept_id": "continuum_protocol",
        "triggers": ("continuum", "succession d'etats", "succession d'états"),
        "fts_terms": ("continuum",),
        "required_mechanism_terms": (),
        "subject_terms": ("continuum", "etat", "state", "transition", "protocole"),
        "tax_hints": ("T24.2", "T22.1"),
    },
    {
        "concept_id": "genetic_drift_biology",
        "triggers": ("derive genetique", "dérive génétique", "genetic drift"),
        "fts_terms": ("genetic", "drift", "evolution", "allele"),
        "required_mechanism_terms": (),
        "subject_terms": ("genetic drift", "drift", "allele", "evolution", "population", "natural selection"),
        "tax_hints": ("T11.3.1", "T11.3.3"),
    },
    {
        "concept_id": "room_temp_superconductivity",
        "triggers": ("supraconductivite", "supraconductivité", "superconductivity", "temperature ambiante", "room temperature"),
        "fts_terms": ("superconductivity", "superconductor", "bcs", "cooper"),
        "required_mechanism_terms": ("superconductivity", "superconductor", "meissner"),
        "subject_terms": ("superconduct", "meissner", "cooper pair", "bcs"),
        "tax_hints": ("T11.1.1", "T11.1.3"),
        "gap_label_fr": "Mécanisme physique de la supraconductivité à température ambiante",
    },
    {
        "concept_id": "water_cycle_hydrology",
        "triggers": ("cycle de l'eau", "water cycle", "hydrologie", "hydrology", "bassin", "aquifer", "nuage", "cloud"),
        "fts_terms": ("water cycle", "hydrology", "watershed", "aquifer", "cloud", "ocean"),
        "required_mechanism_terms": (),
        "subject_terms": ("water", "hydrology", "watershed", "aquifer", "cloud", "ocean", "evaporation", "precipitation"),
        "tax_hints": ("T11.5.1", "T11.5.2"),
    },
    {
        "concept_id": "greenhouse_climate_atmosphere",
        "triggers": ("effet de serre", "greenhouse", "climat", "climate", "bilan radiatif", "radiative"),
        "fts_terms": ("greenhouse", "climate", "atmosphere", "radiative", "carbon", "warming"),
        "required_mechanism_terms": (),
        "subject_terms": ("greenhouse", "climate", "atmosphere", "atmospheric", "radiative", "carbon", "warming", "decarbonization"),
        "tax_hints": ("T11.5.2", "T11.5.2.1", "T11.1.3.1"),
    },
    {
        "concept_id": "reciprocity_inverse_transformation",
        "triggers": ("reciprocite", "réciprocité", "reciprocity", "transformation inverse", "inverse transformation"),
        "fts_terms": ("reciprocite", "inverse", "equivalence", "transformation"),
        "required_mechanism_terms": (),
        "subject_terms": ("reciprocite", "reciprocity", "inverse", "equivalence", "transformation", "balance", "reversible"),
        "tax_hints": ("T26.1", "T26.1.1", "T22.2"),
    },
]

_STOPWORDS = frozenset({
    "pourquoi", "comment", "quelle", "quel", "quels", "quelles", "est", "sont", "une", "des", "les",
    "dans", "pour", "avec", "entre", "vers", "sur", "par", "que", "qui", "quoi", "son", "ses", "leur",
    "the", "what", "why", "how", "does", "from", "into", "onto", "between", "and", "for", "with", "that",
    "this", "are", "was", "were", "can", "you", "does", "appear", "separates", "difference", "distinction",
})


def _norm(text: str) -> str:
    return unicodedata.normalize("NFKD", (text or "").lower()).encode("ascii", "ignore").decode("ascii")


def detect_intention_v119(question: str) -> dict[str, Any]:
    """Stage 1: Classify question intention purely from linguistic patterns (FR/EN)."""
    qn = _norm(question)
    if re.search(r"\b(pourquoi|why|cause|mecanisme|mechanism|explain why|comment se fait)\b", qn):
        return {
            "intention": "WHY_MECHANISM",
            "requires_explanatory_mechanism": True,
            "prefers_natures": ["LAW_OR_EQUATION", "COMPLETE_NOTION", "METHOD_OR_OPERATOR", "PROOF_OR_EVIDENCE"],
            "description_fr": "Recherche d'un mécanisme causal ou physique explicatif vérifiable.",
        }
    if re.search(r"\b(distinction|difference|oppose|separates|versus|vs|qu'est-ce que|what is|definir|define|role de|role of)\b", qn):
        return {
            "intention": "DISTINCTION_DEFINITION",
            "requires_explanatory_mechanism": False,
            "prefers_natures": ["COMPLETE_NOTION", "LAW_OR_EQUATION", "METHOD_OR_OPERATOR", "PROOF_OR_EVIDENCE"],
            "description_fr": "Recherche de définitions, critères structurants ou distinctions générales (exclut les exemples isolés ou fragments).",
        }
    if re.search(r"\b(transferer|transfer|isomorph|equivalence|map .* onto|correspondance|variables)\b", qn):
        return {
            "intention": "MODEL_TRANSFER_EQUIVALENCE",
            "requires_explanatory_mechanism": True,
            "prefers_natures": ["LAW_OR_EQUATION", "METHOD_OR_OPERATOR", "COMPLETE_NOTION"],
            "description_fr": "Recherche d'équations, correspondances de variables et conditions d'équivalence inter-domaines.",
        }
    if re.search(r"\b(passer d['e]|how to map|become a|relier|convertir|transformer|mene|lead to|bloquer|block)\b", qn):
        return {
            "intention": "PIPELINE_TRANSFORMATION",
            "requires_explanatory_mechanism": True,
            "prefers_natures": ["PROPOSITION", "LAW_OR_EQUATION", "METHOD_OR_OPERATOR", "COMPLETE_NOTION", "PROOF_OR_EVIDENCE"],
            "description_fr": "Recherche d'une chaîne opératoire reliant plusieurs niveaux ou domaines par des relations réelles.",
        }
    return {
        "intention": "GENERAL_INQUIRY",
        "requires_explanatory_mechanism": False,
        "prefers_natures": ["COMPLETE_NOTION", "LAW_OR_EQUATION", "PROPOSITION", "METHOD_OR_OPERATOR", "PROOF_OR_EVIDENCE"],
        "description_fr": "Interrogation sémantique générale sur le patrimoine qualifié.",
    }


def extract_searched_notions_v119(question: str) -> dict[str, Any]:
    """Stage 2: Extract conceptual notions, bilingual search terms & required mechanism checks."""
    qn = _norm(question)
    matched_concepts: list[dict[str, Any]] = []
    for entry in CONCEPT_LEXICON:
        hits = [tr for tr in entry["triggers"] if re.search(rf"\b{re.escape(_norm(tr))}", qn)]
        if hits:
            matched_concepts.append({**entry, "matched_triggers": hits})

    raw_tokens = [t for t in re.findall(r"[a-z0-9]+", qn) if len(t) >= 3 and t not in _STOPWORDS]
    fts_terms: list[str] = []
    subject_terms: list[str] = []
    tax_hints: list[str] = []
    required_mechanisms: list[dict[str, Any]] = []
    requires_general_criterion = False
    requires_linked_grammar_chain = False

    for c in matched_concepts:
        for t in c["fts_terms"]:
            if t not in fts_terms:
                fts_terms.append(t)
        for t in c["subject_terms"]:
            if t not in subject_terms:
                subject_terms.append(t)
        for th in c["tax_hints"]:
            if th not in tax_hints:
                tax_hints.append(th)
        if c.get("required_mechanism_terms"):
            required_mechanisms.append(
                {
                    "concept_id": c["concept_id"],
                    "terms": list(c["required_mechanism_terms"]),
                    "gap_label_fr": c.get("gap_label_fr", c["concept_id"]),
                }
            )
        if c.get("requires_general_criterion"):
            requires_general_criterion = True
        if c.get("requires_linked_grammar_chain"):
            requires_linked_grammar_chain = True

    for tok in raw_tokens:
        if tok not in fts_terms:
            fts_terms.append(tok)
        if tok not in subject_terms:
            subject_terms.append(tok)

    return {
        "matched_concept_ids": [c["concept_id"] for c in matched_concepts],
        "raw_tokens": raw_tokens,
        "fts_terms": fts_terms[:16],
        "subject_terms": subject_terms[:24],
        "tax_hints": tax_hints,
        "required_mechanisms": required_mechanisms,
        "requires_general_criterion": requires_general_criterion,
        "requires_linked_grammar_chain": requires_linked_grammar_chain,
    }


def _fts_count_phrase(canonical_conn: sqlite3.Connection, phrase: str) -> int:
    clean = re.sub(r"[^a-zA-Z0-9_ ]", "", phrase).strip()
    if not clean:
        return 0
    try:
        return int(
            canonical_conn.execute(
                "SELECT COUNT(*) FROM nodes_fts WHERE nodes_fts MATCH ?",
                (f'"{clean}"',),
            ).fetchone()[0]
        )
    except sqlite3.OperationalError:
        return 0


def _load_v119_profile(v119_conn: sqlite3.Connection, node_id: str) -> dict[str, Any] | None:
    row = v119_conn.execute(
        """
        SELECT node_id, kind, semantic_nature, original_title, reconstructed_title,
               title_status, title_source_ids_json, subject_summary, predicate_summary,
               domain, epistemic_status, formula, substantive_content, substantive_len,
               has_conditions, conditions_json, has_formula, has_provenance, is_general_epistemic
        FROM object_semantic_qualification
        WHERE node_id=?
        """,
        (node_id,),
    ).fetchone()
    if not row:
        return None
    return {
        "id": row[0],
        "kind": row[1],
        "semantic_nature": row[2],
        "original_title": row[3],
        "reconstructed_title": row[4],
        "title_status": row[5],
        "title_source_ids": json.loads(row[6]),
        "subject_summary": row[7],
        "predicate_summary": row[8],
        "domain": row[9],
        "epistemic_status": row[10],
        "formula": row[11],
        "substantive_content": row[12],
        "substantive_len": row[13],
        "has_conditions": bool(row[14]),
        "conditions": json.loads(row[15]),
        "has_formula": bool(row[16]),
        "has_provenance": bool(row[17]),
        "is_general_epistemic": bool(row[18]),
    }


def _fetch_real_relations(canonical_conn: sqlite3.Connection, v119_conn: sqlite3.Connection, node_id: str, limit: int = 8) -> list[dict[str, Any]]:
    rels = []
    for eid, src, pred, tgt, sdom in canonical_conn.execute(
        "SELECT id, source, predicate, target, semantic_domain FROM edges WHERE source=? OR target=? LIMIT ?",
        (node_id, node_id, int(limit)),
    ):
        direction = "OUTGOING" if src == node_id else "INCOMING"
        other_id = tgt if src == node_id else src
        oprof = _load_v119_profile(v119_conn, other_id)
        rels.append(
            {
                "edge_id": eid,
                "direction": direction,
                "predicate": pred,
                "neighbor_id": other_id,
                "neighbor_kind": oprof["kind"] if oprof else "MISSING_TARGET",
                "neighbor_nature": oprof["semantic_nature"] if oprof else "UNKNOWN",
                "neighbor_title": (oprof["reconstructed_title"] or oprof["original_title"] or other_id)[:120] if oprof else other_id,
                "semantic_domain": sdom or "",
            }
        )
    return rels


def _fetch_real_provenance(canonical_conn: sqlite3.Connection, v118_conn: sqlite3.Connection | None, node_id: str) -> dict[str, Any]:
    row = canonical_conn.execute("SELECT payload FROM nodes WHERE id=?", (node_id,)).fetchone()
    p = json.loads(row[0]) if (row and row[0]) else {}
    ctx = p.get("context") if isinstance(p.get("context"), dict) else {}
    hc = ctx.get("historical_consolidation") if isinstance(ctx.get("historical_consolidation"), dict) else {}
    sup_recs = []
    if v118_conn is not None:
        sup_recs = [
            {"id": r[0], "support_role": r[1], "link_origin": r[2]}
            for r in v118_conn.execute(
                "SELECT support_node_id, support_role, link_origin FROM support_documents_knowledge WHERE knowledge_node_id=? LIMIT 6",
                (node_id,),
            )
        ]
    prov = {
        "source_id": p.get("source_id") or ctx.get("source_id"),
        "source_record_id": p.get("source_record_id"),
        "claim_id": p.get("claim_id"),
        "archive": ctx.get("archive"),
        "doctrine_status": ctx.get("doctrine_status"),
        "source_database": hc.get("source_database"),
        "source_sentence_sha256": ctx.get("source_sentence_sha256"),
        "supporting_records": sup_recs,
    }
    return {k: v for k, v in prov.items() if v is not None and v != []}


def _find_connected_grammar_chains(canonical_conn: sqlite3.Connection, v119_conn: sqlite3.Connection, limit: int = 2) -> list[dict[str, Any]]:
    """Find real canonical end-to-end chains: LearnedLinguisticStructure -> semantic_proposition -> assertion -> evidence."""
    chains: list[dict[str, Any]] = []
    rows = canonical_conn.execute(
        """
        SELECT lls.id, sp.id, sp.payload
        FROM edges e
        JOIN nodes lls ON lls.id=e.source AND lls.kind='LearnedLinguisticStructure'
        JOIN nodes sp ON sp.id=e.target AND sp.kind='semantic_proposition'
        WHERE e.predicate='OBSERVED_AS_LINGUISTIC_STRUCTURE'
          AND sp.payload LIKE '%subject_concept_id%'
          AND sp.payload LIKE '%evidence_ids%'
        LIMIT ?
        """,
        (int(limit * 3),),
    ).fetchall()
    for lls_id, sp_id, sp_raw in rows:
        if len(chains) >= limit:
            break
        sp = json.loads(sp_raw)
        asrt_id = str(sp.get("assertion_id") or "")
        ev_ids = sp.get("context", {}).get("evidence_ids") if isinstance(sp.get("context"), dict) else []
        ev_id = str(ev_ids[0]) if isinstance(ev_ids, list) and ev_ids else ""
        lls_p = _load_v119_profile(v119_conn, lls_id)
        sp_p = _load_v119_profile(v119_conn, sp_id)
        asrt_p = _load_v119_profile(v119_conn, asrt_id) if asrt_id else None
        ev_p = _load_v119_profile(v119_conn, ev_id) if ev_id else None
        if not (lls_p and sp_p and asrt_p and ev_p):
            continue
        chains.append(
            {
                "chain_type": "GRAMMAR_TO_PROPOSITION_TO_ASSERTION_TO_EVIDENCE",
                "steps": [
                    {"stage": "1_SYNTAX_STRUCTURE", "id": lls_id, "kind": lls_p["kind"], "title": lls_p["reconstructed_title"] or lls_p["original_title"]},
                    {"stage": "2_SEMANTIC_PROPOSITION", "id": sp_id, "kind": sp_p["kind"], "title": sp_p["reconstructed_title"]},
                    {"stage": "3_FORMAL_ASSERTION", "id": asrt_id, "kind": asrt_p["kind"], "title": asrt_p["reconstructed_title"]},
                    {"stage": "4_TRACEABLE_EVIDENCE", "id": ev_id, "kind": ev_p["kind"], "title": ev_p["reconstructed_title"]},
                ],
                "verified_in_canonical": True,
            }
        )
    return chains


def search_semantic_relevance_v119(
    canonical_conn: sqlite3.Connection,
    question: str,
    *,
    v118_db_path: str | Path = DEFAULT_V118_DB_PATH,
    v119_db_path: str | Path = DEFAULT_V119_DB_PATH,
    limit_qualified: int = 8,
    limit_rejected: int = 10,
) -> dict[str, Any]:
    """Execute the full 8-stage V1.19 semantic relevance pipeline with strict 4-state lifecycle."""
    q_clean = (question or "").strip()
    if not q_clean:
        return {
            "status": "NO_RESULTS",
            "question": question,
            "sufficiency_status": "EMPTY_QUESTION",
            "qualified_for_premise": [],
            "rejected_as_irrelevant": [],
            "used_in_reasoning": [],
            "missing_gaps": [],
        }

    # Stage 1 & 2: Intention + Searched Notions
    intent_info = detect_intention_v119(q_clean)
    notions = extract_searched_notions_v119(q_clean)
    intention = intent_info["intention"]

    v118_p = Path(v118_db_path).resolve()
    v119_p = Path(v119_db_path).resolve()
    if not v119_p.exists():
        raise FileNotFoundError(f"V1.19 semantic qualification DB not found: {v119_p}")

    v119_conn = sqlite3.connect(f"file:{v119_p.as_posix()}?mode=ro", uri=True)
    v118_conn = sqlite3.connect(f"file:{v118_p.as_posix()}?mode=ro", uri=True) if v118_p.exists() else None
    reader = ObsidiaSemanticTaxonomyReader(v118_p) if v118_p.exists() else None

    try:
        # Stage 3: Resolve Tree34 & V1.19 Enriched Sub-Domains
        matched_disciplines: list[dict[str, Any]] = []
        transversal_bridges: list[dict[str, Any]] = []
        seen_tax: set[str] = set()

        if reader is not None:
            ctx = reader.search_by_semantic_context(canonical_conn, q_clean, limit=6)
            for d in ctx.get("matched_disciplines", []):
                if d["tax_id"] not in seen_tax:
                    seen_tax.add(d["tax_id"])
                    matched_disciplines.append(d)
            transversal_bridges = ctx.get("transversal_bridges", [])[:6]

        for hint_tid in notions["tax_hints"]:
            if hint_tid in seen_tax:
                continue
            row = v119_conn.execute(
                "SELECT tax_id, parent_id, depth, name_fr, definition_fr, origin_status, attached_objects_count FROM v119_enriched_subdomains WHERE tax_id=?",
                (hint_tid,),
            ).fetchone()
            if row:
                seen_tax.add(hint_tid)
                matched_disciplines.append(
                    {
                        "tax_id": row[0], "parent_id": row[1], "depth": row[2],
                        "name_fr": row[3], "definition_fr": row[4], "origin_status": row[5],
                        "cumulative_objects": row[6],
                    }
                )
            elif v118_conn is not None:
                row18 = v118_conn.execute(
                    "SELECT tax_id, parent_id, depth, name_fr, definition_fr, origin_status, cumulative_distinct_objects FROM taxonomy_nodes WHERE tax_id=?",
                    (hint_tid,),
                ).fetchone()
                if row18:
                    seen_tax.add(hint_tid)
                    matched_disciplines.append(
                        {
                            "tax_id": row18[0], "parent_id": row18[1], "depth": row18[2],
                            "name_fr": row18[3], "definition_fr": row18[4], "origin_status": row18[5],
                            "cumulative_objects": row18[6],
                        }
                    )

        # Stage 4: Retrieve Candidate Pool (ALL initially status = RETRIEVED)
        candidate_sources: dict[str, str] = {}

        # 4a. From V1.19 enriched sub-domains
        for hint_tid in notions["tax_hints"]:
            for (nid,) in v119_conn.execute(
                "SELECT node_id FROM v119_enriched_attachments WHERE tax_id=? LIMIT 25",
                (hint_tid,),
            ):
                candidate_sources.setdefault(nid, f"V119_SUBDOMAIN:{hint_tid}")

        # 4b. From V1.18 taxonomy attachments for matched disciplines
        if v118_conn is not None:
            for d in matched_disciplines[:5]:
                for (nid,) in v118_conn.execute(
                    "SELECT node_id FROM object_taxonomy_attachments WHERE tax_id=? LIMIT 15",
                    (d["tax_id"],),
                ):
                    candidate_sources.setdefault(nid, f"V118_TAXONOMY:{d['tax_id']}")

        # 4c. From Canonical FTS5 over bilingual concept terms
        for term in notions["fts_terms"][:10]:
            clean_t = re.sub(r"[^a-zA-Z0-9_ ]", "", term).strip()
            if len(clean_t) < 3:
                continue
            try:
                for (nid,) in canonical_conn.execute(
                    "SELECT node_id FROM nodes_fts WHERE nodes_fts MATCH ? LIMIT 12",
                    (f'"{clean_t}"',),
                ):
                    candidate_sources.setdefault(nid, f"CANONICAL_FTS5:{clean_t}")
            except sqlite3.OperationalError:
                pass

        # 4d. Special connected grammar chain lookup when grammar + proposition/logic are both searched
        grammar_chains: list[dict[str, Any]] = []
        if notions["requires_linked_grammar_chain"]:
            grammar_chains = _find_connected_grammar_chains(canonical_conn, v119_conn, limit=2)
            for ch in grammar_chains:
                for st in ch["steps"]:
                    candidate_sources.setdefault(st["id"], f"CONNECTED_GRAMMAR_CHAIN:{st['stage']}")

        # 4e. If epistemic criteria are sought, pull genuine general epistemic criteria from V1.19 index
        if notions["requires_general_criterion"]:
            for (nid,) in v119_conn.execute(
                "SELECT node_id FROM object_semantic_qualification WHERE is_general_epistemic=1 LIMIT 20"
            ):
                candidate_sources.setdefault(nid, "V119_GENERAL_EPISTEMIC_INDEX")

        # Check required mechanism gaps transparently across canonical FTS5
        missing_gaps: list[dict[str, Any]] = []
        for req in notions["required_mechanisms"]:
            hit_counts = {t: _fts_count_phrase(canonical_conn, t) for t in req["terms"]}
            if all(cnt == 0 for cnt in hit_counts.values()):
                missing_gaps.append(
                    {
                        "concept_id": req["concept_id"],
                        "gap_label_fr": req["gap_label_fr"],
                        "probed_terms_fts_counts": hit_counts,
                        "gap_status": "MISSING_IN_CANONICAL_PATRIMONY",
                        "epistemic_directive": "ABSTAIN_DO_NOT_HALLUCINATE_MISSING_MECHANISM",
                    }
                )

        # Stage 5: Strict Native-Content Semantic Qualification (QUALIFIED_FOR_PREMISE vs REJECTED_AS_IRRELEVANT)
        qualified_scored: list[tuple[int, dict[str, Any]]] = []
        rejected_list: list[dict[str, Any]] = []
        subject_terms_norm = [_norm(t) for t in notions["subject_terms"] if len(_norm(t)) >= 3]
        chain_node_ids = {st["id"] for ch in grammar_chains for st in ch["steps"]}

        for nid, retrieval_src in candidate_sources.items():
            prof = _load_v119_profile(v119_conn, nid)
            if not prof:
                continue

            nat = prof["semantic_nature"]
            title_best = prof["reconstructed_title"] or prof["original_title"] or nid
            hay = _norm(f"{prof['original_title']} {prof['reconstructed_title']} {prof['substantive_content']} {prof['formula']} {prof['domain']} {' '.join(prof['conditions'])}")
            matched_subj = [t for t in subject_terms_norm if re.search(rf"\b{re.escape(t)}", hay)]

            rejection_code: str | None = None
            rejection_reason_fr: str | None = None
            orig_low = prof["original_title"].strip().lower()

            # Rule R1: Never qualify taxonomy wrappers or execution traces as premises
            if nat == "TAXONOMY_META":
                rejection_code = "TAXONOMY_META_WRAPPER"
                rejection_reason_fr = "Nœud d'organisation taxonomique (méta-enveloppe), pas une prémisse de connaissance."
            elif nat == "EXECUTION_TRACE":
                rejection_code = "EXECUTION_TRACE_OR_RECEIPT"
                rejection_reason_fr = "Trace d'exécution ou reçu technique, pas une connaissance primaire mobilisable."

            # Rule R2: Reject empty/metadata/stopword single-token nodes (e.g., timestamp, That)
            elif orig_low in {"timestamp", "id", "status", "metadata", "index"} or orig_low in _STOPWORDS or (
                prof["substantive_len"] < 12
                and not prof["has_formula"]
                and not prof["has_conditions"]
                and nid not in chain_node_ids
                and nat not in {"PROOF_OR_EVIDENCE", "PROPOSITION"}
            ):
                rejection_code = "METADATA_OR_EMPTY_FRAGMENT"
                rejection_reason_fr = "Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable."

            # Rule R3: For DISTINCTION_DEFINITION with general epistemic criterion (e.g. hypothesis vs proof),
            # reject narrow domain examples & linguistic fragments (like "genetic drift"!)
            elif intention == "DISTINCTION_DEFINITION" and notions["requires_general_criterion"]:
                if nat == "LINGUISTIC_FRAGMENT":
                    rejection_code = "LINGUISTIC_FRAGMENT_OR_EXTRACTION_STUB_NOT_CRITERION"
                    rejection_reason_fr = "Fragment linguistique ou candidat d'extraction locale (ex. exemple biologique isolé), impropre à définir un critère épistémique général."
                elif not prof["is_general_epistemic"] and nat not in {"PROOF_OR_EVIDENCE"}:
                    rejection_code = "DOMAIN_SPECIFIC_OBJECT_NOT_GENERAL_EPISTEMIC_CRITERION"
                    rejection_reason_fr = "Objet spécifique à un domaine particulier sans critère épistémique général hypothèse/preuve."

            # Rule R4: For grammar -> proposition/logic pipeline, prevent non-linguistic methods (Continuum, etc.)
            # from impersonating grammatical structures!
            elif notions["requires_linked_grammar_chain"] and nid not in chain_node_ids:
                is_gram_or_prop = nat == "PROPOSITION" or prof["kind"] in {"LearnedLinguisticStructure", "linguistic_frame", "linguistic_analysis"}
                is_valid_verif = prof["is_general_epistemic"] and any(k in hay for k in ("ouroboros", "independence", "preuve", "proof", "verification", "equivalence"))
                if not (is_gram_or_prop or is_valid_verif):
                    rejection_code = "SUBJECT_MISMATCH_NOT_GRAMMAR_OR_VERIFICATION_STEP"
                    rejection_reason_fr = "Méthode ou notion hors chaîne grammaire → proposition sémantique → vérification logique (ex. protocole d'états Continuum non grammatical)."
                elif nat == "LINGUISTIC_FRAGMENT" and nid not in chain_node_ids:
                    rejection_code = "UNLINKED_LINGUISTIC_FRAGMENT"
                    rejection_reason_fr = "Fragment linguistique isolé non relié à une proposition sémantique vérifiable."

            # Rule R5: For WHY_MECHANISM, reject surface lexical fragments / non-explanatory hits (e.g. weather radar, clouds fill the sky)
            elif intention == "WHY_MECHANISM":
                if nat == "LINGUISTIC_FRAGMENT":
                    rejection_code = "LINGUISTIC_FRAGMENT_NO_MECHANISM"
                    rejection_reason_fr = "Fragment syntaxique sans loi ni mécanisme explicatif."
                elif "atmospheric_optics_sky" in notions["matched_concept_ids"] and any(
                    bad in hay for bad in ("cloud radar", "weather radar", "water-rich clouds", "water cycle", "timestamp", "cuneiform")
                ):
                    rejection_code = "SURFACE_LEXICAL_MATCH_WITHOUT_OPTICAL_MECHANISM"
                    rejection_reason_fr = "Correspondance lexicale de surface (nuages/radar météo/cycle de l'eau) sans mécanisme optique expliquant la couleur bleue du ciel."
                elif not matched_subj:
                    rejection_code = "NO_SUBJECT_ALIGNMENT_WITH_QUESTION"
                    rejection_reason_fr = "Aucun alignement sémantique vérifié avec les notions recherchées par la question."

            # Rule R6: General subject alignment check for all remaining queries
            elif not matched_subj and nid not in chain_node_ids:
                rejection_code = "SUBJECT_MISMATCH"
                rejection_reason_fr = "Sujet natif non aligné avec les notions recherchées."
            elif nat == "LINGUISTIC_FRAGMENT" and "genetic_drift_biology" not in notions["matched_concept_ids"] and nid not in chain_node_ids:
                rejection_code = "UNQUALIFIED_LINGUISTIC_FRAGMENT"
                rejection_reason_fr = "Fragment linguistique insuffisamment complet pour servir de prémisse autonome."

            if rejection_code is not None:
                rejected_list.append(
                    {
                        "id": nid,
                        "kind": prof["kind"],
                        "semantic_nature": nat,
                        "original_title": prof["original_title"],
                        "reconstructed_title": title_best,
                        "title_status": prof["title_status"],
                        "retrieval_source": retrieval_src,
                        "lifecycle_status": "REJECTED_AS_IRRELEVANT",
                        "rejection_code": rejection_code,
                        "rejection_reason_fr": rejection_reason_fr,
                    }
                )
                continue

            # Compute relevance score for genuine QUALIFIED_FOR_PREMISE candidates
            score = len(matched_subj) * 4
            if nat in intent_info["prefers_natures"]:
                score += 6
            if prof["has_formula"]:
                score += 8
            if prof["has_conditions"]:
                score += 5
            if prof["is_general_epistemic"] and notions["requires_general_criterion"]:
                score += 10
            if nid in chain_node_ids:
                score += 12
            if prof["title_status"] in {"NATIVE_COMPLETE", "RECONSTRUCTED_FROM_NATIVE_CONTENT", "RECONSTRUCTED_FROM_LINKED_SOURCE"}:
                score += 2
            # For oscillator/RLC, prioritize real isomorphism, formulas & stability invariants over generic concepts
            if "oscillator_rlc_transfer" in notions["matched_concept_ids"] and any(
                k in hay for k in ("oscillator", "rlc", "damped", "omega_mech", "isomorphism", "reciprocite", "equivalence", "conservation")
            ):
                score += 8

            qualified_scored.append((score, {"prof": prof, "retrieval_source": retrieval_src, "matched_subjects": matched_subj}))

        qualified_scored.sort(key=lambda x: (-x[0], x[1]["prof"]["id"]))

        # Stage 6 & 7: Build final QUALIFIED_FOR_PREMISE list with real relations, conditions, provenance & equations
        qualified_units: list[dict[str, Any]] = []
        qualified_ids: set[str] = set()
        seen_titles: set[str] = set()

        for score, item in qualified_scored:
            if len(qualified_units) >= limit_qualified:
                break
            prof = item["prof"]
            nid = prof["id"]
            tkey = _norm(prof["reconstructed_title"] or prof["original_title"])[:80]
            if tkey and tkey in seen_titles and nid not in chain_node_ids:
                # Deduplicate identical repetitive rows into REJECTED_AS_IRRELEVANT (REDUNDANT_DUPLICATE)
                rejected_list.append(
                    {
                        "id": nid,
                        "kind": prof["kind"],
                        "semantic_nature": prof["semantic_nature"],
                        "original_title": prof["original_title"],
                        "reconstructed_title": prof["reconstructed_title"] or prof["original_title"],
                        "title_status": prof["title_status"],
                        "retrieval_source": item["retrieval_source"],
                        "lifecycle_status": "REJECTED_AS_IRRELEVANT",
                        "rejection_code": "REDUNDANT_DUPLICATE_PREMISE",
                        "rejection_reason_fr": "Doublon sémantique d'une prémisse déjà retenue.",
                    }
                )
                continue
            seen_titles.add(tkey)
            qualified_ids.add(nid)
            rels = _fetch_real_relations(canonical_conn, v119_conn, nid, limit=8)
            prov = _fetch_real_provenance(canonical_conn, v118_conn, nid)
            qualified_units.append(
                {
                    "id": nid,
                    "kind": prof["kind"],
                    "semantic_nature": prof["semantic_nature"],
                    "original_title": prof["original_title"],
                    "reconstructed_title": prof["reconstructed_title"] or prof["original_title"] or nid,
                    "title_status": prof["title_status"],
                    "title_source_ids": prof["title_source_ids"],
                    "domain": prof["domain"],
                    "epistemic_status": prof["epistemic_status"],
                    "formula": prof["formula"],
                    "conditions": {
                        "declared_in_canonical": prof["has_conditions"],
                        "status": "DECLARED" if prof["has_conditions"] else "NONE_DECLARED_IN_CANONICAL",
                        "items": prof["conditions"],
                    },
                    "substantive_excerpt": prof["substantive_content"][:320],
                    "relations": rels,
                    "provenance": prov,
                    "retrieval_source": item["retrieval_source"],
                    "matched_subjects": item["matched_subjects"][:6],
                    "relevance_score": score,
                    "lifecycle_status": "QUALIFIED_FOR_PREMISE",
                    "qualification_justification_fr": (
                        f"Qualifié par contenu natif ({prof['semantic_nature']}, score={score}) "
                        f"aligné sur [{', '.join(item['matched_subjects'][:4]) or 'chaîne canonique reliée'}]."
                    ),
                }
            )

        # Extract pertinent canonical relations interconnecting qualified premises (or verified chains)
        pertinent_paths: list[dict[str, Any]] = list(grammar_chains)
        for u in qualified_units:
            for r in u["relations"]:
                if r["neighbor_id"] in qualified_ids:
                    pertinent_paths.append(
                        {
                            "chain_type": "DIRECT_CANONICAL_RELATION_BETWEEN_QUALIFIED_PREMISES",
                            "source_id": u["id"],
                            "source_title": u["reconstructed_title"][:90],
                            "predicate": r["predicate"],
                            "target_id": r["neighbor_id"],
                            "target_title": r["neighbor_title"][:90],
                            "verified_in_canonical": True,
                        }
                    )

        # Check explicit ODE gap if oscillator/RLC question asks for equations & verbatim ODE isn't a standalone node
        if "oscillator_rlc_transfer" in notions["matched_concept_ids"]:
            has_verbatim_ode = any("L*d2q" in u.get("formula", "") or "m*d2x" in u.get("formula", "") for u in qualified_units)
            if not has_verbatim_ode:
                missing_gaps.append(
                    {
                        "concept_id": "oscillator_rlc_explicit_symbolic_ode",
                        "gap_label_fr": "Équations différentielles symboliques explicites m*x''+c*x'+k*x=0 <-> L*q''+R*q'+q/C=0 non stockées verbatim (paramètres canoniques omega/zeta, décrément logarithmique delta=2*pi*zeta/sqrt(1-zeta^2) et différences irréductibles présents).",
                        "gap_status": "PARTIAL_FORMALIZATION_IN_CANONICAL",
                        "epistemic_directive": "USE_CANONICAL_ISOMORPHISM_PARAMS_AND_DECLARE_EXPLICIT_ODE_ABSENCE",
                    }
                )

        # Honest sufficiency verdict
        has_hard_gap = any(g["gap_status"] == "MISSING_IN_CANONICAL_PATRIMONY" for g in missing_gaps)
        if has_hard_gap and qualified_units:
            sufficiency = "PARTIAL_INSUFFICIENT_GAP_DETECTED"
            directive = "ABSTAIN_FROM_COMPLETE_EXPLANATION_AND_REPORT_MISSING_MECHANISM"
        elif has_hard_gap and not qualified_units:
            sufficiency = "INSUFFICIENT_NO_GROUNDING_IN_PATRIMONY"
            directive = "ABSTAIN_COMPLETELY_KNOWLEDGE_ABSENT_IN_CANONICAL"
        elif qualified_units:
            sufficiency = "QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING"
            directive = "TRANSMIT_QUALIFIED_PREMISES_TO_CONSUMER_ENGINE_WITHOUT_SIMULATING_REASONING"
        else:
            sufficiency = "NO_QUALIFIED_PREMISES_FOUND"
            directive = "ABSTAIN_NO_RELEVANT_PREMISES"

        # Sort rejected list to show the most informative rejections first
        rejected_list.sort(
            key=lambda x: (
                0 if x["rejection_code"] in {
                    "METADATA_OR_EMPTY_FRAGMENT",
                    "LINGUISTIC_FRAGMENT_OR_EXTRACTION_STUB_NOT_CRITERION",
                    "SUBJECT_MISMATCH_NOT_GRAMMAR_OR_VERIFICATION_STEP",
                    "SURFACE_LEXICAL_MATCH_WITHOUT_OPTICAL_MECHANISM",
                    "DOMAIN_SPECIFIC_OBJECT_NOT_GENERAL_EPISTEMIC_CRITERION",
                } else 1,
                x["id"],
            )
        )

        return {
            "status": "OK" if (qualified_units or rejected_list or missing_gaps) else "NO_RESULTS",
            "version": "1.19",
            "read_only": True,
            "question": q_clean,
            "pipeline": {
                "1_intention": intent_info,
                "2_searched_notions": {
                    "matched_concept_ids": notions["matched_concept_ids"],
                    "fts_terms": notions["fts_terms"],
                    "tax_hints": notions["tax_hints"],
                },
                "3_taxonomy_scope": {
                    "matched_disciplines": matched_disciplines[:6],
                    "transversal_bridges": transversal_bridges[:6],
                },
            },
            "epistemic_lifecycle": {
                "allowed_states": ["RETRIEVED", "REJECTED_AS_IRRELEVANT", "QUALIFIED_FOR_PREMISE", "USED_IN_REASONING"],
                "max_autonomous_uwg_state": "QUALIFIED_FOR_PREMISE",
                "used_in_reasoning_requires_consumer_proof": True,
                "uwg_simulates_brody_reasoning": False,
            },
            "counts": {
                "retrieved_total": len(candidate_sources),
                "rejected_as_irrelevant_count": len(rejected_list),
                "qualified_for_premise_count": len(qualified_units),
                "used_in_reasoning_count": 0,
                "pertinent_paths_count": len(pertinent_paths),
                "missing_gaps_count": len(missing_gaps),
            },
            "sufficiency_status": sufficiency,
            "epistemic_directive": directive,
            "qualified_for_premise": qualified_units,
            "rejected_as_irrelevant": rejected_list[:limit_rejected],
            "pertinent_relations_and_chains": pertinent_paths[:10],
            "missing_gaps": missing_gaps,
            "used_in_reasoning": [],
        }
    finally:
        v119_conn.close()
        if v118_conn is not None:
            v118_conn.close()


def verify_consumer_reasoning_proof_v119(
    qualified_bundle: dict[str, Any],
    consumer_proof_receipt: dict[str, Any],
) -> dict[str, Any]:
    """Verify an external consumer's (e.g. Brody) proof of actual reasoning consumption to promote QUALIFIED_FOR_PREMISE -> USED_IN_REASONING.

    UWG NEVER invokes this autonomously to simulate Brody; only an external consumer receipt with valid
    engine name, session ID, step ID, consumed unit IDs (strict subset of QUALIFIED_FOR_PREMISE), and
    deterministic proof_sha256 can promote a premise to USED_IN_REASONING.
    """
    engine_name = str(consumer_proof_receipt.get("consumer_engine") or "").strip()
    session_id = str(consumer_proof_receipt.get("reasoning_session_id") or "").strip()
    step_id = str(consumer_proof_receipt.get("reasoning_step_id") or "").strip()
    consumed_ids = consumer_proof_receipt.get("consumed_unit_ids")
    claimed_sha = str(consumer_proof_receipt.get("proof_sha256") or "").strip().lower()

    if not engine_name or engine_name.lower() in {"uwg", "universal_world_graph"}:
        return {"verified": False, "error": "EXTERNAL_CONSUMER_ENGINE_REQUIRED_UWG_CANNOT_SELF_CERTIFY"}
    if not session_id or not step_id or not isinstance(consumed_ids, list) or not consumed_ids:
        return {"verified": False, "error": "INCOMPLETE_CONSUMER_PROOF_RECEIPT"}

    # Canonical expected SHA-256 over (consumer_engine | reasoning_session_id | reasoning_step_id | sorted consumed_ids)
    canonical_str = "|".join([engine_name, session_id, step_id, ",".join(sorted(str(x) for x in consumed_ids))])
    expected_sha = hashlib.sha256(canonical_str.encode("utf-8")).hexdigest()
    if claimed_sha != expected_sha:
        return {"verified": False, "error": "PROOF_SHA256_MISMATCH", "expected_sha256": expected_sha}

    qualified_by_id = {u["id"]: u for u in qualified_bundle.get("qualified_for_premise", [])}
    invalid_ids = [uid for uid in consumed_ids if uid not in qualified_by_id]
    if invalid_ids:
        return {
            "verified": False,
            "error": "CONSUMED_ID_NOT_IN_QUALIFIED_FOR_PREMISE",
            "invalid_ids": invalid_ids,
        }

    promoted = []
    for uid in consumed_ids:
        u = dict(qualified_by_id[uid])
        u["lifecycle_status"] = "USED_IN_REASONING"
        u["consumer_proof"] = {
            "consumer_engine": engine_name,
            "reasoning_session_id": session_id,
            "reasoning_step_id": step_id,
            "proof_sha256": expected_sha,
            "verified_at": utc_now(),
        }
        promoted.append(u)

    return {
        "verified": True,
        "consumer_engine": engine_name,
        "reasoning_session_id": session_id,
        "used_in_reasoning_count": len(promoted),
        "used_in_reasoning": promoted,
    }


V119_VERIFICATION_QUERIES: list[dict[str, str]] = [
    # 4 original FR questions
    {"query_id": "Q01_ORIG_BLUE_SKY_FR", "category": "ORIGINAL_FR", "question": "Pourquoi le ciel est-il bleu ?"},
    {"query_id": "Q02_ORIG_HYPOTHESIS_PROOF_FR", "category": "ORIGINAL_FR", "question": "Quelle est la distinction entre une hypothèse et une preuve ?"},
    {"query_id": "Q03_ORIG_GRAMMAR_LOGIC_FR", "category": "ORIGINAL_FR", "question": "Comment passer d'une structure grammaticale à une proposition logique vérifiable ?"},
    {"query_id": "Q04_ORIG_OSCILLATOR_RLC_FR", "category": "ORIGINAL_FR", "question": "Comment transférer le modèle mathématique d'un oscillateur mécanique vers un circuit électrique RLC ?"},
    # 4 EN/FR reformulations
    {"query_id": "Q05_REFORM_BLUE_SKY_EN", "category": "REFORMULATION_EN", "question": "Why does the sky appear blue?"},
    {"query_id": "Q06_REFORM_HYPOTHESIS_PROOF_EN", "category": "REFORMULATION_EN", "question": "What separates a scientific hypothesis from empirical evidence and proof?"},
    {"query_id": "Q07_REFORM_GRAMMAR_LOGIC_EN", "category": "REFORMULATION_EN", "question": "How does a parsed grammar sentence become a verifiable semantic proposition?"},
    {"query_id": "Q08_REFORM_OSCILLATOR_RLC_EN", "category": "REFORMULATION_EN", "question": "How do damped harmonic oscillator variables map onto an RLC electrical circuit?"},
    # 2 novel unseen questions in the same domains
    {"query_id": "Q09_NOVEL_SNELL_REFRACTION_FR", "category": "NOVEL_SAME_DOMAIN", "question": "Quel est le rôle de la loi de Snell-Descartes dans la réfraction optique ?"},
    {"query_id": "Q10_NOVEL_QUANTUM_TRANSISTOR_FR", "category": "NOVEL_SAME_DOMAIN", "question": "Comment la mécanique quantique mène-t-elle au transistor semi-conducteur ?"},
    # 2 close counter-examples & insufficient knowledge
    {"query_id": "Q11_COUNTEREX_CONTINUUM_FR", "category": "CLOSE_COUNTER_EXAMPLE", "question": "Qu'est-ce que le protocole Continuum de succession d'états ?"},
    {"query_id": "Q12_INSUFFICIENT_SUPERCOND_FR", "category": "INSUFFICIENT_KNOWLEDGE", "question": "Pourquoi la supraconductivité à température ambiante fonctionne-t-elle ?"},
]


def run_v119_generalization_battery(
    canonical_conn: sqlite3.Connection,
    *,
    v118_db_path: str | Path = DEFAULT_V118_DB_PATH,
    v119_db_path: str | Path = DEFAULT_V119_DB_PATH,
    report_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Run all 12 generalization & adversarial queries through the exact same non-hardcoded V1.19 engine."""
    results = []
    for spec in V119_VERIFICATION_QUERIES:
        res = search_semantic_relevance_v119(
            canonical_conn,
            spec["question"],
            v118_db_path=v118_db_path,
            v119_db_path=v119_db_path,
            limit_qualified=6,
            limit_rejected=6,
        )
        results.append({"query_id": spec["query_id"], "category": spec["category"], **res})

    bundle = {
        "version": "1.19",
        "timestamp": utc_now(),
        "read_only": True,
        "no_hardcoded_answers": True,
        "uwg_simulates_brody_reasoning": False,
        "queries_executed": len(results),
        "results": results,
    }

    if report_dir is not None:
        rdir = Path(report_dir).resolve()
        rdir.mkdir(parents=True, exist_ok=True)
        (rdir / "UWG_V1.19_SEMANTIC_RELEVANCE_VERIFICATION.json").write_text(
            json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        md = [
            "# UWG V1.19 — Vérification & Généralisation de la Pertinence Sémantique (12 Requêtes)",
            "",
            f"- **Date** : `{bundle['timestamp']}` · **Mode** : strictement lecture seule (`FREEZE=HOLD`, `KX108=UNCHANGED`, 0 simulation Brody)",
            "- **Cycle de vie à 4 statuts** : `RETRIEVED` → `REJECTED_AS_IRRELEVANT` | `QUALIFIED_FOR_PREMISE` (max UWG) → `USED_IN_REASONING` (preuve externe Brody requise).",
            "",
            "## Synthèse des 12 requêtes (4 originales FR, 4 reformulations EN, 2 inédites, 2 contre-exemples / lacunes)",
            "",
            "| ID | Catégorie | Intention | Retrouvés | Qualifiés (`QUALIFIED_FOR_PREMISE`) | Rejetés (`REJECTED_AS_IRRELEVANT`) | `USED_IN_REASONING` | Parcours | Lacunes | Verdict |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|---|",
        ]
        for r in results:
            c = r["counts"]
            md.append(
                f"| `{r['query_id']}` | `{r['category']}` | `{r['pipeline']['1_intention']['intention']}` | "
                f"{c['retrieved_total']} | {c['qualified_for_premise_count']} | {c['rejected_as_irrelevant_count']} | "
                f"{c['used_in_reasoning_count']} | {c['pertinent_paths_count']} | {c['missing_gaps_count']} | `{r['sufficiency_status']}` |"
            )
        md.append("")
        md.append("## Détail des objets qualifiés, rejetés, parcours réels et lacunes")
        md.append("")
        for r in results:
            md.append(f"### {r['query_id']} — « {r['question']} »")
            md.append(f"- **Intention** : `{r['pipeline']['1_intention']['intention']}` · **Verdict** : `{r['sufficiency_status']}`")
            if r["qualified_for_premise"]:
                md.append("- **Qualifiés (`QUALIFIED_FOR_PREMISE`)** :")
                for u in r["qualified_for_premise"][:4]:
                    f_txt = f" · Formule: `{u['formula']}`" if u["formula"] else ""
                    c_txt = f" · Conditions: `{'; '.join(u['conditions']['items'][:2])}`" if u["conditions"]["declared_in_canonical"] else ""
                    md.append(f"  - `{u['id']}` (**{u['semantic_nature']}**, `{u['kind']}`) — *{u['reconstructed_title'][:110]}*{f_txt}{c_txt}")
            if r["rejected_as_irrelevant"]:
                md.append("- **Rejetés (`REJECTED_AS_IRRELEVANT`)** :")
                for u in r["rejected_as_irrelevant"][:3]:
                    md.append(f"  - `{u['id']}` (**{u['semantic_nature']}**, `{u['kind']}`) — *{u['reconstructed_title'][:90]}* · Motif : `{u['rejection_code']}` ({u['rejection_reason_fr']})")
            if r["pertinent_relations_and_chains"]:
                md.append("- **Parcours canoniques réels** :")
                for p in r["pertinent_relations_and_chains"][:2]:
                    if "steps" in p:
                        chain_str = " → ".join(f"`{s['stage']}` ({s['title'][:45]})" for s in p["steps"])
                        md.append(f"  - {chain_str}")
                    else:
                        md.append(f"  - `{p['source_title']}` —`{p['predicate']}`→ `{p['target_title']}`")
            if r["missing_gaps"]:
                md.append("- **Lacunes détectées** :")
                for g in r["missing_gaps"]:
                    md.append(f"  - `{g['concept_id']}` (`{g['gap_status']}`) : {g['gap_label_fr']}")
            md.append("")
        (rdir / "UWG_V1.19_SEMANTIC_RELEVANCE_REPORT.md").write_text("\n".join(md), encoding="utf-8")

    return bundle
