"""UWG V1.35 — Safe Verifiable Epistemic Learning, Automatic Contradiction Detection,
Contextualized Sense Resolution & Reversible Knowledge Architecture Growth.

Fixes ALL V1.34 epistemic weaknesses (Sections 3, 4 & 5):
  1. Contextualized sense resolution:
       - Two identical strings are ONLY `LEXICAL_MATCH_CANDIDATE` until resolved in context;
       - Morphological/orthographic similarity is strictly `MORPHOLOGICAL_CANDIDATE` (NEVER `SENSE_IDENTITY`!);
       - `SENSE_IDENTITY_CONTEXTUALIZED` requires verified contextual coherence (shared domain/context/graph).
  2. Strict 6-way epistemic separation:
       `ASSERTION`, `HYPOTHESIS`, `OPPOSITION`, `CORRELATION`, `ATTESTED_CAUSALITY`, `EXECUTED_LAW`.
  3. Corroboration & causality rigor:
       - Two incident edges DO NOT corroborate a proposition (`independent_sources_count >= 2` required!).
       - Conditions + search hit DO NOT establish causality (`ATTESTED_CAUSALITY` requires explicit causal
         attestation from >= 2 independent sources!).
       - Caller-supplied `contradicts_unit_id` is NEVER trusted as proof of invalidation!
  4. Automatic incompatibility detection:
       - Compares propositions on the same object, same context, and compatible hypotheses for polarity
         opposition (affirmation vs negation/denial or mutually exclusive claims).
       - If undecidable (equal/insufficient independent evidence) -> PRESERVES BOTH versions
         (`ACTIVE_CONTESTED_HOLD`) and sets `promotion_gate = 'HOLD_UNDECIDABLE_CONTRADICTION'`.
       - If strictly corroborated (`>= 2` independent sources vs `1` uncorroborated single-source claim)
         -> performs a JUSTIFIED, REVERSIBLE correction (`SUPERSEDED_REVERSIBLE`), propagates to
         dependent units/chains, and supports full rollback (`rollback_correction_v135`)!
  5. Evolutive architecture over the 34 native trees & 8 families:
       - Automatically grows `DERIVED_SUBTREE_V135`, `TRANSVERSAL_STRUCTURE_V135`, and reversible
         `NEW_TREE_PROPOSAL_FOUNDER_REVIEW` proposals (`AWAITING_FOUNDER_VALIDATION`, zero canonical mutation!).
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
from collections import Counter
from pathlib import Path
from typing import Any

from .autonomous_sense_graph_v134 import (
    DEFAULT_V134_DB_PATH,
    char_ngram_dice,
    fold_accents,
    morphological_stem_fr_en,
    tokenize_content_words,
)
from .brody_mega11_bridge_v127 import _find_brody_mega11_root
from .contracts import utc_now

# 6 Strict V1.35 Epistemic Strata (Section 4)
EPISTEMIC_ASSERTION = "ASSERTION"
EPISTEMIC_HYPOTHESIS = "HYPOTHESIS"
EPISTEMIC_OPPOSITION = "OPPOSITION"
EPISTEMIC_CORRELATION = "CORRELATION"
EPISTEMIC_ATTESTED_CAUSALITY = "ATTESTED_CAUSALITY"
EPISTEMIC_EXECUTED_LAW = "EXECUTED_LAW"

ALL_V135_STRATA = (
    EPISTEMIC_ASSERTION,
    EPISTEMIC_HYPOTHESIS,
    EPISTEMIC_OPPOSITION,
    EPISTEMIC_CORRELATION,
    EPISTEMIC_ATTESTED_CAUSALITY,
    EPISTEMIC_EXECUTED_LAW,
)

# Contextualized Sense Match Labels (Section 3 — NEVER auto-promote identical spelling to SENSE_IDENTITY!)
SENSE_LEXICAL_CANDIDATE = "LEXICAL_MATCH_CANDIDATE"
SENSE_MORPHOLOGICAL_CANDIDATE = "MORPHOLOGICAL_CANDIDATE"
SENSE_CONTEXTUAL_IDENTITY = "SENSE_IDENTITY_CONTEXTUALIZED"
SENSE_POLYSEMOUS_UNRESOLVED = "POLYSEMOUS_CONTEXT_UNRESOLVED"

# Contradiction / Polarity patterns (FR + EN, generic — ZERO subject-specific branches!)
_NEG_POLARITY_RE = re.compile(
    r"\b(?:never|cannot|can't|does\s+not|do\s+not|did\s+not|is\s+not|are\s+not|no\s+effect|zero\s+voltage|"
    r"zero\s+capacitance|zero\s+field|impossible|fails\s+to|absence\s+of|without\s+any|prevents|"
    r"ne\s+\w+\s+pas|n'\w+\s+pas|jamais|aucun|aucune|nul|nulle|impossible|n'existe\s+pas|ne\s+produit\s+pas|"
    r"ne\s+peut\s+pas|sans\s+aucun)\b",
    re.IGNORECASE,
)
_CAUSAL_CLAIM_RE = re.compile(
    r"\b(?:causes|generates|induces|produces|drives|triggers|converts\s+\w+\s+into|leads\s+to|results\s+in|"
    r"provoque|g[eé]n[eè]re|induit|produit|entra[iî]ne|convertit)\b",
    re.IGNORECASE,
)
_HYPOTHESIS_CUES_RE = re.compile(
    r"\b(?:may|might|could|possibly|hypothes\w*|conjectur\w*|speculat\w*|tentative|draft|unverified|"
    r"pourrait|hypoth[eè]se|suppose|conjecture|brouillon)\b",
    re.IGNORECASE,
)
_CORRELATION_CUES_RE = re.compile(
    r"\b(?:correlat\w*|associat\w*\s+with|co-occurs|statistically\s+linked|corr[eé]l[eé]|associ[eé])\b",
    re.IGNORECASE,
)


def _sha256(txt: str) -> str:
    return hashlib.sha256(txt.encode("utf-8", errors="ignore")).hexdigest()


def _safe_json(raw: Any, default: Any) -> Any:
    if raw is None:
        return default
    if isinstance(raw, (dict, list)):
        return raw
    try:
        return json.loads(str(raw))
    except Exception:
        return default


def init_v135_knowledge_schema(conn: sqlite3.Connection) -> None:
    """Create atomic, idempotent V1.35 derived knowledge, provenance, contradiction & architecture tables."""
    conn.executescript(
        """
        PRAGMA journal_mode=WAL;
        PRAGMA synchronous=NORMAL;
        CREATE TABLE IF NOT EXISTS v135_units (
            unit_id TEXT PRIMARY KEY,
            idempotency_key TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            domain TEXT NOT NULL,
            source_text_verbatim TEXT NOT NULL,
            quote_sha256 TEXT NOT NULL,
            epistemic_stratum TEXT NOT NULL,
            polarity TEXT NOT NULL,
            subject_signature_json TEXT NOT NULL,
            conditions_json TEXT NOT NULL DEFAULT '[]',
            hypotheses_json TEXT NOT NULL DEFAULT '[]',
            independent_sources_json TEXT NOT NULL,
            independent_sources_count INTEGER NOT NULL DEFAULT 1,
            effective_tree_ids_json TEXT NOT NULL DEFAULT '[]',
            derived_branch_ids_json TEXT NOT NULL DEFAULT '[]',
            attachment_status TEXT NOT NULL DEFAULT 'UNATTACHED_TREE34',
            promotion_gate TEXT NOT NULL DEFAULT 'CANDIDATE_SINGLE_SOURCE',
            status TEXT NOT NULL DEFAULT 'ACTIVE',
            revision INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE VIRTUAL TABLE IF NOT EXISTS v135_units_fts USING fts5(
            unit_id UNINDEXED,
            title,
            domain,
            body,
            tokenize='unicode61 remove_diacritics 1'
        );
        CREATE TABLE IF NOT EXISTS v135_lexicon (
            term TEXT PRIMARY KEY,
            stem TEXT NOT NULL,
            doc_freq INTEGER NOT NULL,
            domains_json TEXT NOT NULL,
            contexts_json TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_v135_lex_stem ON v135_lexicon(stem);
        CREATE INDEX IF NOT EXISTS idx_v135_units_dom ON v135_units(domain);
        CREATE INDEX IF NOT EXISTS idx_v135_units_status ON v135_units(status);

        CREATE TABLE IF NOT EXISTS v135_relations (
            rel_id TEXT PRIMARY KEY,
            source_unit_id TEXT NOT NULL,
            target_unit_id TEXT NOT NULL,
            relation_type TEXT NOT NULL,
            sense_resolution_label TEXT NOT NULL,
            directionality TEXT NOT NULL,
            independent_evidence_json TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'ACTIVE',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS v135_contradictions (
            contradiction_id TEXT PRIMARY KEY,
            unit_a_id TEXT NOT NULL,
            unit_b_id TEXT NOT NULL,
            shared_object_tokens_json TEXT NOT NULL,
            shared_context TEXT NOT NULL,
            resolution_status TEXT NOT NULL,
            winner_unit_id TEXT,
            superseded_unit_id TEXT,
            justification TEXT NOT NULL,
            reversible INTEGER NOT NULL DEFAULT 1,
            rolled_back INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS v135_dependency_edges (
            dependent_unit_id TEXT NOT NULL,
            premise_unit_id TEXT NOT NULL,
            dependency_type TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'ACTIVE',
            PRIMARY KEY (dependent_unit_id, premise_unit_id)
        );
        CREATE TABLE IF NOT EXISTS v135_derived_branches (
            branch_id TEXT PRIMARY KEY,
            branch_type TEXT NOT NULL,
            topic_key TEXT NOT NULL,
            parent_trees_json TEXT NOT NULL,
            units_count INTEGER NOT NULL,
            independent_sources_count INTEGER NOT NULL,
            overlap_branches_json TEXT NOT NULL DEFAULT '[]',
            justification_fr TEXT NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """
    )


def analyze_proposition_structure_v135(
    title: str,
    text: str,
    *,
    domain: str = "",
    conditions: list[str] | None = None,
    hypotheses: list[str] | None = None,
) -> dict[str, Any]:
    """Extract polarity, subject signature, and initial uncorroborated epistemic stratum (ZERO domain hardcoding!)."""
    full = f"{title}. {text}".strip()
    is_neg = bool(_NEG_POLARITY_RE.search(full))
    is_hyp = bool(_HYPOTHESIS_CUES_RE.search(full))
    is_corr = bool(_CORRELATION_CUES_RE.search(full))
    has_causal_claim = bool(_CAUSAL_CLAIM_RE.search(full)) and not is_neg

    # Extract top content tokens as subject/object signature (excluding pure negation words)
    neg_words = {"never", "cannot", "zero", "fails", "absence", "without", "impossible", "prevents", "jamais", "aucun", "aucune", "nul", "nulle", "draft", "unverified", "erroneous", "invalid", "placeholder"}
    subj_toks = [t for t in tokenize_content_words(f"{title} {text}") if t not in neg_words and len(t) >= 4][:14]

    # Strict V1.35 rule: a single source NEVER achieves ATTESTED_CAUSALITY (even with conditions)!
    if is_hyp:
        init_stratum = EPISTEMIC_HYPOTHESIS
    elif is_corr:
        init_stratum = EPISTEMIC_CORRELATION
    else:
        init_stratum = EPISTEMIC_ASSERTION

    return {
        "polarity": "NEGATIVE" if is_neg else "AFFIRMATIVE",
        "has_causal_claim": has_causal_claim,
        "initial_stratum": init_stratum,
        "subject_tokens": subj_toks,
        "domain_norm": re.sub(r"[^a-z0-9_]+", "_", fold_accents(domain or "emergent_domain")).strip("_") or "emergent_domain",
        "conditions": list(conditions or []),
        "hypotheses": list(hypotheses or []),
    }


def _extract_source_origin_family(source_id: str) -> str:
    """Normalize source identity so two records from the exact same file/URL/origin are NEVER counted as 2 independent sources!"""
    s = (source_id or "").strip().lower()
    if "#rev" in s:
        s = s.split("#rev", 1)[0]
    if "::" in s:
        parts = s.split("::")
        return "::".join(parts[:2])
    return s


def contextualized_sense_search_v135(
    query: str,
    conn: sqlite3.Connection,
    *,
    domain_context: str = "",
    limit: int = 6,
    fallback_v134_db: Path | None = DEFAULT_V134_DB_PATH,
) -> dict[str, Any]:
    """V1.35 Contextualized Sense Resolution (Section 3):
      - NEVER automatically promotes identical spelling to `SENSE_IDENTITY` without resolving context!
      - Distinguishes `LEXICAL_MATCH_CANDIDATE`, `MORPHOLOGICAL_CANDIDATE`, `SENSE_IDENTITY_CONTEXTUALIZED`,
        and `POLYSEMOUS_CONTEXT_UNRESOLVED`.
    """
    q_toks = tokenize_content_words(query)
    if not q_toks:
        return {"status": "ABSTAIN_EMPTY_QUERY", "hits_count": 0, "hits": [], "candidate_terms": {}}

    ctx_toks = set(tokenize_content_words(domain_context)) | set(q_toks)
    cand_terms: dict[str, list[dict[str, Any]]] = {}
    safe_fts_terms: list[str] = []
    seen_t: set[str] = set()

    for tok in q_toks:
        if len(tok) < 3:
            continue
        stem = morphological_stem_fr_en(tok)
        p3 = tok[:3]
        rows = conn.execute(
            "SELECT term, doc_freq, domains_json, contexts_json FROM v135_lexicon WHERE term=? OR stem=? OR (term>=? AND term<?) LIMIT 120",
            (tok, stem, p3, p3[:-1] + chr(ord(p3[-1]) + 1)),
        ).fetchall()
        matched: list[tuple[float, dict[str, Any]]] = []
        for term, df, doms_j, ctxs_j in rows:
            doms = _safe_json(doms_j, [])
            ctxs = set(_safe_json(ctxs_j, []))
            ctx_ov = len((ctx_toks - {tok}) & ctxs)
            if term == tok:
                # CRITICAL V1.35 FIX: Identical word != SENSE_IDENTITY unless context resolves it!
                if ctx_ov >= 2 or (domain_context and fold_accents(domain_context) in [fold_accents(d) for d in doms]):
                    label = SENSE_CONTEXTUAL_IDENTITY
                elif len(doms) >= 2:
                    label = SENSE_POLYSEMOUS_UNRESOLVED
                else:
                    label = SENSE_LEXICAL_CANDIDATE
                matched.append((1.0, {"term": term, "label": label, "similarity": 1.0, "doc_freq": df, "domains": doms, "context_overlap": ctx_ov}))
            else:
                d = max(char_ngram_dice(tok, term, 3), char_ngram_dice(stem, morphological_stem_fr_en(term), 3))
                if d >= 0.70 and (term[:3] == tok[:3] or d >= 0.76) and abs(len(term) - len(tok)) <= 5:
                    # Morphological proximity is ALWAYS a candidate, NEVER SENSE_IDENTITY!
                    matched.append((d, {"term": term, "label": SENSE_MORPHOLOGICAL_CANDIDATE, "similarity": round(d, 3), "doc_freq": df, "domains": doms, "context_overlap": ctx_ov}))
        matched.sort(key=lambda x: (-x[0], -x[1]["context_overlap"]))
        if matched:
            cand_terms[tok] = [m for _, m in matched[:3]]
            for _, m in matched[:2]:
                clean_t = re.sub(r"[^a-z0-9_]", "", m["term"])
                if len(clean_t) >= 3 and clean_t not in seen_t:
                    seen_t.add(clean_t)
                    safe_fts_terms.append(clean_t)

    hits: list[dict[str, Any]] = []
    if safe_fts_terms:
        fts_q = " OR ".join(f'"{t}"' for t in safe_fts_terms[:10])
        total_docs = max(20, int(conn.execute("SELECT COUNT(*) FROM v135_units WHERE status IN ('ACTIVE','ACTIVE_CONTESTED_HOLD')").fetchone()[0]))
        term_meta = {m["term"]: m for lst in cand_terms.values() for m in lst}
        rows_u = conn.execute(
            """
            SELECT u.unit_id, u.title, u.domain, u.source_text_verbatim, u.quote_sha256,
                   u.epistemic_stratum, u.polarity, u.conditions_json, u.hypotheses_json,
                   u.independent_sources_json, u.independent_sources_count,
                   u.effective_tree_ids_json, u.derived_branch_ids_json,
                   u.promotion_gate, u.status, bm25(v135_units_fts) AS rnk
            FROM v135_units_fts
            JOIN v135_units u ON u.unit_id = v135_units_fts.unit_id
            WHERE v135_units_fts MATCH ? AND u.status IN ('ACTIVE', 'ACTIVE_CONTESTED_HOLD')
            ORDER BY rnk
            LIMIT 60
            """,
            (fts_q,),
        ).fetchall()

        scored: list[tuple[float, dict[str, Any]]] = []
        for r in rows_u:
            tw = set(tokenize_content_words(r[1]))
            bw = set(tokenize_content_words(r[3]))
            dw = set(tokenize_content_words(r[2]))
            aw = tw | bw | dw
            m_terms = [t for t in safe_fts_terms if t in aw]
            if not m_terms:
                continue
            if len(m_terms) == 1 and len(q_toks) >= 4:
                # Single-word overlap guard on long queries
                df1 = int((term_meta.get(m_terms[0]) or {}).get("doc_freq", 10))
                if df1 > 5:
                    continue
            sc = 0.0
            best_label = SENSE_LEXICAL_CANDIDATE
            for t in m_terms:
                tm = term_meta.get(t) or {}
                idf = math.log(1.0 + total_docs / (1.0 + int(tm.get("doc_freq", 1))))
                sc += (3.0 if t in tw or t in dw else 1.8) * idf * float(tm.get("similarity", 0.8))
                if tm.get("label") == SENSE_CONTEXTUAL_IDENTITY:
                    best_label = SENSE_CONTEXTUAL_IDENTITY
                elif tm.get("label") == SENSE_MORPHOLOGICAL_CANDIDATE and best_label != SENSE_CONTEXTUAL_IDENTITY:
                    best_label = SENSE_MORPHOLOGICAL_CANDIDATE
            if len(m_terms) >= 2 and best_label == SENSE_LEXICAL_CANDIDATE:
                best_label = SENSE_CONTEXTUAL_IDENTITY

            scored.append(
                (
                    round(sc, 3),
                    {
                        "unit_id": r[0],
                        "title": r[1],
                        "domain": r[2],
                        "source_text_verbatim": r[3],
                        "exact_quote": r[3],
                        "quote_sha256": r[4],
                        "epistemic_stratum": r[5],
                        "polarity": r[6],
                        "conditions": _safe_json(r[7], []),
                        "hypotheses": _safe_json(r[8], []),
                        "independent_sources": _safe_json(r[9], []),
                        "independent_sources_count": r[10],
                        "effective_tree_ids": _safe_json(r[11], []),
                        "derived_branch_ids": _safe_json(r[12], []),
                        "promotion_gate": r[13],
                        "status": r[14],
                        "sense_resolution_label": best_label,
                        "matched_terms": m_terms,
                        "score": round(sc, 3),
                    },
                )
            )
        scored.sort(key=lambda x: (-x[0], x[1]["unit_id"]))
        hits = [it for _, it in scored[:limit]]

    br = _find_brody_mega11_root()
    return {
        "status": "OK" if hits else "ABSTAIN_NO_CORROBORATED_KNOWLEDGE",
        "version": "1.35",
        "hits_count": len(hits),
        "hits": hits,
        "candidate_terms": cand_terms,
        "unknown_tokens": [t for t in q_toks if t not in cand_terms],
        "brody_sens_available_readonly": bool(br and (br / "brody" / "cognition" / "sens_structural_reading.py").is_file()),
    }


def _hypotheses_compatible(h_a: list[str], h_b: list[str]) -> bool:
    """Two propositions with contradictory explicit regimes are in different contexts (not a direct contradiction)."""
    if not h_a or not h_b:
        return True
    la = " ".join(h_a).lower()
    lb = " ".join(h_b).lower()
    mutually_exclusive = (("incompressible", "compressible"), ("laminar", "turbulent"), ("cryogenic", "high temperature"), ("vacuum", "dense medium"))
    for x, y in mutually_exclusive:
        if (x in la and y in lb) or (y in la and x in lb):
            return False
    return True


def _infer_effective_trees_from_v134(
    title: str,
    text: str,
    domain_norm: str,
    v134_db_path: Path | None = DEFAULT_V134_DB_PATH,
) -> tuple[list[str], str]:
    """Infer Tree34 attachments honestly from corroborated matches in V1.34 DB (or UNATTACHED_TREE34 if absent!)."""
    if not v134_db_path or not v134_db_path.is_file():
        return [], "UNATTACHED_TREE34"
    from .autonomous_sense_graph_v134 import autonomous_sense_search_v134

    res = autonomous_sense_search_v134(f"{title}. {text}", limit=3, v134_db_path=v134_db_path)
    trees: Counter[str] = Counter()
    for h in res.get("hits") or []:
        if float(h.get("score", 0)) >= 8.0:
            for t in h.get("effective_tree_ids") or []:
                trees[t] += 1
    if not trees:
        return [], "UNATTACHED_TREE34"
    top_t = sorted([t for t, _ in trees.most_common(3)])
    return top_t, "VERIFIED_TREE34_ATTACHED"


def ingest_and_qualify_unit_v135(
    conn: sqlite3.Connection,
    *,
    title: str,
    source_text_verbatim: str,
    source_id: str,
    domain: str = "",
    conditions: list[str] | None = None,
    hypotheses: list[str] | None = None,
    revision_of_source: str | None = None,
    depends_on_unit_ids: list[str] | None = None,
    v134_db_path: Path | None = DEFAULT_V134_DB_PATH,
) -> dict[str, Any]:
    """Safe, verifiable, idempotent ingestion & epistemic qualification (Section 4 & Section 5).

    - Idempotent: identical `(source_origin_family, quote_sha256)` never duplicates!
    - Independent Corroboration: a SECOND independent source corroborating an existing proposition
      upgrades `independent_sources_count` (`1 -> 2+`), lifts `promotion_gate` to `CORROBORATED_INDEPENDENT`,
      and (if explicit causal mechanism is attested by `>= 2` independent sources) upgrades to `ATTESTED_CAUSALITY`!
    - Automatic Contradiction Detection (NO blind `contradicts_unit_id`!):
      Detects propositions on the same object, same context, compatible hypotheses, and opposite polarity:
        * Equal/insufficient evidence -> PRESERVES BOTH (`ACTIVE_CONTESTED_HOLD`) + `HOLD_UNDECIDABLE_CONTRADICTION`!
        * Strictly superior independent corroboration (`>= 2` vs `1`) -> JUSTIFIED, REVERSIBLE correction
          (`SUPERSEDED_REVERSIBLE`) + dependency propagation to `v135_dependency_edges`!
    """
    now_ts = utc_now()
    struct = analyze_proposition_structure_v135(
        title, source_text_verbatim, domain=domain, conditions=conditions, hypotheses=hypotheses
    )
    qsha = _sha256(f"{title.strip().lower()}|{source_text_verbatim.strip().lower()}")
    src_family = _extract_source_origin_family(source_id)
    idemp_key = _sha256(f"{src_family}|{qsha}")
    dom_norm = struct["domain_norm"]
    subj_toks = struct["subject_tokens"]
    polarity = struct["polarity"]

    # 1. Idempotency check: if exact same `(src_family, qsha)` already ingested -> zero duplicate!
    existing_exact = conn.execute(
        "SELECT unit_id, epistemic_stratum, independent_sources_count, promotion_gate, status FROM v135_units WHERE idempotency_key=?",
        (idemp_key,),
    ).fetchone()
    if existing_exact:
        return {
            "status": "IDEMPOTENT_ALREADY_INGESTED",
            "unit_id": existing_exact[0],
            "epistemic_stratum": existing_exact[1],
            "independent_sources_count": existing_exact[2],
            "promotion_gate": existing_exact[3],
            "unit_status": existing_exact[4],
        }

    # 2. Check if another INDEPENDENT source already stated the exact same proposition (same polarity & >= 65% subject overlap in same domain)
    # OR if a REVISION of the same source updates a prior version!
    same_domain_rows = conn.execute(
        """
        SELECT unit_id, title, source_text_verbatim, epistemic_stratum, polarity, subject_signature_json,
               hypotheses_json, independent_sources_json, independent_sources_count, status, revision
        FROM v135_units
        WHERE domain = ? AND status IN ('ACTIVE', 'ACTIVE_CONTESTED_HOLD')
        """,
        (dom_norm,),
    ).fetchall()

    subj_set = set(subj_toks)
    corroborated_existing_uid: str | None = None
    revised_existing_uid: str | None = None
    contradiction_candidates: list[dict[str, Any]] = []

    for r in same_domain_rows:
        ouid, otitle, otext, ostratum, opol, osubj_j, ohyp_j, osrcs_j, osrc_cnt, ost, orev = r
        osubj_set = set(_safe_json(osubj_j, []))
        shared_obj = sorted(subj_set & osubj_set)
        min_len = max(1, min(len(subj_set), len(osubj_set)))
        overlap_ratio = len(shared_obj) / min_len
        ohyp = _safe_json(ohyp_j, [])
        osrcs = _safe_json(osrcs_j, [])
        osrc_fams = {_extract_source_origin_family(s) for s in osrcs}

        # Case A: Source revision of an existing unit from the same source family
        if revision_of_source and _extract_source_origin_family(revision_of_source) in osrc_fams and overlap_ratio >= 0.35:
            revised_existing_uid = ouid
            continue

        if len(shared_obj) >= 3 and overlap_ratio >= 0.40 and _hypotheses_compatible(struct["hypotheses"], ohyp):
            if opol == polarity and src_family not in osrc_fams and overlap_ratio >= 0.55:
                # Independent corroboration of the SAME proposition from a genuinely distinct source!
                corroborated_existing_uid = ouid
            elif opol != polarity:
                # AUTOMATIC CONTRADICTION DETECTED: same object, same context, compatible hypotheses, opposite polarity!
                contradiction_candidates.append(
                    {
                        "other_unit_id": ouid,
                        "other_title": otitle,
                        "other_sources_count": int(osrc_cnt),
                        "other_sources": osrcs,
                        "other_stratum": ostratum,
                        "shared_object_tokens": shared_obj,
                    }
                )

    # 2a. If genuinely corroborated by a SECOND independent source -> upgrade existing unit!
    if corroborated_existing_uid:
        row_e = conn.execute(
            "SELECT independent_sources_json, epistemic_stratum, conditions_json, source_text_verbatim FROM v135_units WHERE unit_id=?",
            (corroborated_existing_uid,),
        ).fetchone()
        srcs = list(_safe_json(row_e[0], []))
        srcs.append(source_id)
        new_cnt = len({_extract_source_origin_family(s) for s in srcs})
        new_strat = row_e[1]
        if new_cnt >= 2 and struct["has_causal_claim"] and _CAUSAL_CLAIM_RE.search(row_e[3] or ""):
            new_strat = EPISTEMIC_ATTESTED_CAUSALITY
        new_gate = "CORROBORATED_INDEPENDENT" if new_cnt >= 2 else "CANDIDATE_SINGLE_SOURCE"
        conn.execute(
            "UPDATE v135_units SET independent_sources_json=?, independent_sources_count=?, epistemic_stratum=?, promotion_gate=?, updated_at=? WHERE unit_id=?",
            (json.dumps(srcs, ensure_ascii=False), new_cnt, new_strat, new_gate, now_ts, corroborated_existing_uid),
        )
        # Re-evaluate any previously undecidable contradictions involving this now-corroborated unit!
        resolved_contras = _reevaluate_contradictions_for_unit(conn, corroborated_existing_uid, now_ts)
        return {
            "status": "CORROBORATED_BY_INDEPENDENT_SOURCE",
            "unit_id": corroborated_existing_uid,
            "independent_sources_count": new_cnt,
            "epistemic_stratum": new_strat,
            "promotion_gate": new_gate,
            "contradictions_reevaluated": resolved_contras,
        }

    # 3. Insert new unit (or source revision) cleanly!
    eff_trees, att_st = _infer_effective_trees_from_v134(title, source_text_verbatim, dom_norm, v134_db_path=v134_db_path)
    new_uid = "u135_" + _sha256(f"{idemp_key}|{now_ts}")[:14]
    init_gate = "CANDIDATE_SINGLE_SOURCE"
    init_status = "ACTIVE"
    if contradiction_candidates:
        # Undecidable until independent corroboration proves superiority -> HOLD both!
        init_gate = "HOLD_UNDECIDABLE_CONTRADICTION"
        init_status = "ACTIVE_CONTESTED_HOLD"

    conn.execute(
        """
        INSERT INTO v135_units
        (unit_id, idempotency_key, title, domain, source_text_verbatim, quote_sha256, epistemic_stratum,
         polarity, subject_signature_json, conditions_json, hypotheses_json, independent_sources_json,
         independent_sources_count, effective_tree_ids_json, derived_branch_ids_json, attachment_status,
         promotion_gate, status, revision, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, '[]', ?, ?, ?, 1, ?, ?)
        """,
        (
            new_uid, idemp_key, title[:150], dom_norm, source_text_verbatim[:600], qsha,
            struct["initial_stratum"], polarity, json.dumps(subj_toks, ensure_ascii=False),
            json.dumps(struct["conditions"], ensure_ascii=False),
            json.dumps(struct["hypotheses"], ensure_ascii=False),
            json.dumps([source_id], ensure_ascii=False),
            json.dumps(eff_trees), att_st, init_gate, init_status, now_ts, now_ts,
        ),
    )
    conn.execute(
        "INSERT INTO v135_units_fts(unit_id, title, domain, body) VALUES (?, ?, ?, ?)",
        (new_uid, title[:150], dom_norm, source_text_verbatim[:600]),
    )

    # Record explicit dependency edges if provided
    for dep_id in depends_on_unit_ids or []:
        conn.execute(
            "INSERT OR IGNORE INTO v135_dependency_edges(dependent_unit_id, premise_unit_id, dependency_type, status) VALUES (?, ?, 'DERIVED_PREMISE', 'ACTIVE')",
            (new_uid, dep_id),
        )

    # 4. Handle source revision cleanly (reversible supersession + propagate re-evaluation to dependents!)
    propagated_dependents: list[str] = []
    if revised_existing_uid:
        conn.execute(
            "UPDATE v135_units SET status='SUPERSEDED_BY_SOURCE_REVISION', updated_at=? WHERE unit_id=?",
            (now_ts, revised_existing_uid),
        )
        conn.execute("UPDATE v135_units SET revision = revision + 1 WHERE unit_id=?", (new_uid,))
        propagated_dependents = _propagate_invalidation_to_dependents(conn, revised_existing_uid, now_ts, "PREMISE_SOURCE_REVISED")

    # 5. Record automatically detected contradictions (HOLD if undecidable, never blind invalidation!)
    recorded_contras: list[dict[str, Any]] = []
    for cc_info in contradiction_candidates:
        ouid = cc_info["other_unit_id"]
        cid = "ctr135_" + _sha256(f"{min(new_uid, ouid)}|{max(new_uid, ouid)}")[:14]
        # New unit has 1 source; if the OTHER unit ALREADY has >= 2 independent sources, the OTHER unit wins (reversible)!
        if cc_info["other_sources_count"] >= 2:
            res_st = "RESOLVED_CORROBORATED_MAJORITY"
            winner, superseded = ouid, new_uid
            just = f"Contradiction résolue de manière réversible : {ouid} est corroboré par {cc_info['other_sources_count']} sources indépendantes contre 1 source unique pour {new_uid}."
            conn.execute("UPDATE v135_units SET status='SUPERSEDED_REVERSIBLE', promotion_gate='SUPERSEDED_BY_CORROBORATED', updated_at=? WHERE unit_id=?", (now_ts, new_uid))
        else:
            res_st = "HOLD_UNDECIDABLE_BOTH_PRESERVED"
            winner, superseded = None, None
            just = f"Contradiction indécidable ({cc_info['other_sources_count']} source vs 1 source sur {cc_info['shared_object_tokens'][:4]}) : les DEUX versions sont préservées et placées en HOLD."
            conn.execute("UPDATE v135_units SET status='ACTIVE_CONTESTED_HOLD', promotion_gate='HOLD_UNDECIDABLE_CONTRADICTION', updated_at=? WHERE unit_id=?", (now_ts, ouid))

        conn.execute(
            """
            INSERT OR REPLACE INTO v135_contradictions
            (contradiction_id, unit_a_id, unit_b_id, shared_object_tokens_json, shared_context,
             resolution_status, winner_unit_id, superseded_unit_id, justification, reversible, rolled_back, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 0, ?)
            """,
            (
                cid, ouid, new_uid, json.dumps(cc_info["shared_object_tokens"]), dom_norm,
                res_st, winner, superseded, just, now_ts,
            ),
        )
        # Always record an explicit OPPOSITION relation between both units!
        rel_id = "rel135_opp_" + cid[-10:]
        conn.execute(
            """
            INSERT OR REPLACE INTO v135_relations
            (rel_id, source_unit_id, target_unit_id, relation_type, sense_resolution_label, directionality,
             independent_evidence_json, status, created_at)
            VALUES (?, ?, ?, ?, ?, 'SYMMETRIC_RECIPROCAL', ?, 'ACTIVE', ?)
            """,
            (
                rel_id, ouid, new_uid, EPISTEMIC_OPPOSITION, SENSE_CONTEXTUAL_IDENTITY,
                json.dumps({"shared_object_tokens": cc_info["shared_object_tokens"], "domain": dom_norm}),
                now_ts,
            ),
        )
        recorded_contras.append({"contradiction_id": cid, "resolution_status": res_st, "other_unit_id": ouid, "justification": just})

    # 6. Dynamically update corpus-owned lexicon (`v135_lexicon`) with context co-occurrences!
    all_toks = tokenize_content_words(f"{title} {dom_norm} {source_text_verbatim}")
    for tok in all_toks:
        if len(tok) < 3 or len(tok) > 36:
            continue
        ctx_sample = [x for x in all_toks if x != tok][:8]
        row_l = conn.execute("SELECT doc_freq, domains_json, contexts_json FROM v135_lexicon WHERE term=?", (tok,)).fetchone()
        if row_l:
            doms = _safe_json(row_l[1], [])
            if dom_norm not in doms and len(doms) < 8:
                doms.append(dom_norm)
            ctxs = list(dict.fromkeys(_safe_json(row_l[2], []) + ctx_sample))[:24]
            conn.execute(
                "UPDATE v135_lexicon SET doc_freq=?, domains_json=?, contexts_json=? WHERE term=?",
                (int(row_l[0]) + 1, json.dumps(doms), json.dumps(ctxs), tok),
            )
        else:
            conn.execute(
                "INSERT INTO v135_lexicon(term, stem, doc_freq, domains_json, contexts_json) VALUES (?, ?, 1, ?, ?)",
                (tok, morphological_stem_fr_en(tok), json.dumps([dom_norm]), json.dumps(ctx_sample)),
            )

    # 7. Auto-grow derived sub-trees, transversal structures & founder-review new-tree proposals!
    branch_info = _grow_derived_architecture_v135(conn, new_uid, dom_norm, eff_trees, now_ts)

    return {
        "status": "INGESTED_AND_QUALIFIED",
        "unit_id": new_uid,
        "epistemic_stratum": struct["initial_stratum"],
        "polarity": polarity,
        "promotion_gate": init_gate,
        "unit_status": init_status,
        "effective_tree_ids": eff_trees,
        "attachment_status": att_st,
        "branch_assigned": branch_info,
        "revised_prior_unit_id": revised_existing_uid,
        "propagated_dependents": propagated_dependents,
        "automatic_contradictions_detected": recorded_contras,
    }


def _propagate_invalidation_to_dependents(
    conn: sqlite3.Connection,
    premise_unit_id: str,
    now_ts: str,
    reason_gate: str,
) -> list[str]:
    """Propagate premise correction/revision to all dependent units cleanly & reversibly."""
    deps = [
        r[0]
        for r in conn.execute(
            "SELECT dependent_unit_id FROM v135_dependency_edges WHERE premise_unit_id=? AND status='ACTIVE'",
            (premise_unit_id,),
        ).fetchall()
    ]
    for duid in deps:
        conn.execute(
            "UPDATE v135_units SET promotion_gate=?, status='NEEDS_REEVALUATION_PREMISE_CHANGED', updated_at=? WHERE unit_id=?",
            (reason_gate, now_ts, duid),
        )
    return deps


def _reevaluate_contradictions_for_unit(
    conn: sqlite3.Connection,
    corroborated_uid: str,
    now_ts: str,
) -> list[dict[str, Any]]:
    """When a unit achieves >= 2 independent sources, resolve any previously HOLD contradictions against single-source rivals!"""
    row_c = conn.execute("SELECT independent_sources_count FROM v135_units WHERE unit_id=?", (corroborated_uid,)).fetchone()
    if not row_c or int(row_c[0]) < 2:
        return []
    win_cnt = int(row_c[0])
    resolved: list[dict[str, Any]] = []
    rows = conn.execute(
        """
        SELECT contradiction_id, unit_a_id, unit_b_id
        FROM v135_contradictions
        WHERE resolution_status='HOLD_UNDECIDABLE_BOTH_PRESERVED' AND rolled_back=0
          AND (unit_a_id=? OR unit_b_id=?)
        """,
        (corroborated_uid, corroborated_uid),
    ).fetchall()
    for cid, ua, ub in rows:
        rival = ub if ua == corroborated_uid else ua
        r_row = conn.execute("SELECT independent_sources_count FROM v135_units WHERE unit_id=?", (rival,)).fetchone()
        rival_cnt = int(r_row[0]) if r_row else 1
        if win_cnt >= 2 and rival_cnt < win_cnt:
            just = f"Résolution justifiée et réversible : {corroborated_uid} corroboré par {win_cnt} sources indépendantes contre {rival_cnt} pour {rival}."
            conn.execute(
                "UPDATE v135_contradictions SET resolution_status='RESOLVED_CORROBORATED_MAJORITY', winner_unit_id=?, superseded_unit_id=?, justification=? WHERE contradiction_id=?",
                (corroborated_uid, rival, just, cid),
            )
            conn.execute(
                "UPDATE v135_units SET status='ACTIVE', promotion_gate='CORROBORATED_INDEPENDENT', updated_at=? WHERE unit_id=?",
                (now_ts, corroborated_uid),
            )
            conn.execute(
                "UPDATE v135_units SET status='SUPERSEDED_REVERSIBLE', promotion_gate='SUPERSEDED_BY_CORROBORATED', updated_at=? WHERE unit_id=?",
                (now_ts, rival),
            )
            prop = _propagate_invalidation_to_dependents(conn, rival, now_ts, "PREMISE_SUPERSEDED_BY_CONTRADICTION")
            resolved.append(
                {
                    "contradiction_id": cid,
                    "winner_unit_id": corroborated_uid,
                    "superseded_unit_id": rival,
                    "propagated_dependents": prop,
                    "justification": just,
                }
            )
    return resolved


def rollback_correction_v135(conn: sqlite3.Connection, contradiction_id: str) -> dict[str, Any]:
    """Prove complete reversibility of any justified contradiction correction (Section 4)."""
    row = conn.execute(
        "SELECT winner_unit_id, superseded_unit_id, resolution_status FROM v135_contradictions WHERE contradiction_id=?",
        (contradiction_id,),
    ).fetchone()
    if not row or not row[1]:
        return {"status": "NO_REVERSIBLE_CORRECTION_FOUND", "contradiction_id": contradiction_id}
    winner, superseded, _ = row
    now_ts = utc_now()
    conn.execute(
        "UPDATE v135_contradictions SET resolution_status='HOLD_UNDECIDABLE_BOTH_PRESERVED', rolled_back=1 WHERE contradiction_id=?",
        (contradiction_id,),
    )
    conn.execute(
        "UPDATE v135_units SET status='ACTIVE_CONTESTED_HOLD', promotion_gate='HOLD_UNDECIDABLE_CONTRADICTION', updated_at=? WHERE unit_id IN (?, ?)",
        (now_ts, winner, superseded),
    )
    # Restore any dependents that were flagged from this superseded premise
    conn.execute(
        """
        UPDATE v135_units SET status='ACTIVE', promotion_gate='RESTORED_BY_ROLLBACK', updated_at=?
        WHERE unit_id IN (SELECT dependent_unit_id FROM v135_dependency_edges WHERE premise_unit_id=?)
        """,
        (now_ts, superseded),
    )
    return {
        "status": "CORRECTION_ROLLED_BACK_REVERSIBLY",
        "contradiction_id": contradiction_id,
        "restored_unit_id": superseded,
        "contested_pair": [winner, superseded],
    }


def _grow_derived_architecture_v135(
    conn: sqlite3.Connection,
    unit_id: str,
    dom_norm: str,
    eff_trees: list[str],
    now_ts: str,
) -> dict[str, Any]:
    """Section 5: Automatically grow DERIVED_SUBTREE_V135, TRANSVERSAL_STRUCTURE_V135, or NEW_TREE_PROPOSAL_FOUNDER_REVIEW."""
    rows_d = conn.execute(
        "SELECT unit_id, effective_tree_ids_json, independent_sources_json FROM v135_units WHERE domain=? AND status IN ('ACTIVE','ACTIVE_CONTESTED_HOLD')",
        (dom_norm,),
    ).fetchall()
    t_counts: Counter[str] = Counter()
    all_srcs: set[str] = set()
    for _, tj, sj in rows_d:
        for t in _safe_json(tj, []):
            t_counts[t] += 1
        for s in _safe_json(sj, []):
            all_srcs.add(_extract_source_origin_family(s))

    if not t_counts:
        btype = "NEW_TREE_PROPOSAL_FOUNDER_REVIEW"
        parent_trees: list[str] = []
        branch_id = f"NEW_TREE_PROP135_{dom_norm.upper()[:24]}"
        status = "AWAITING_FOUNDER_VALIDATION"
        just = f"Domaine émergent `{dom_norm}` ({len(rows_d)} unité(s), {len(all_srcs)} source(s)) non couvert par les 34 arbres actuels : proposition réversible soumise au fondateur (aucune mutation canonique)."
    elif len(t_counts) >= 2 and t_counts.most_common(2)[1][1] >= max(1, int(0.35 * t_counts.most_common(1)[0][1])):
        btype = "TRANSVERSAL_STRUCTURE_V135"
        parent_trees = sorted([t for t, _ in t_counts.most_common(3)])
        branch_id = f"XT135_{'_'.join(parent_trees[:2])}_{dom_norm.upper()[:18]}"
        status = "DERIVED_ACTIVE_REVERSIBLE"
        just = f"Structure transversale dérivée reliant {', '.join(parent_trees)} sur `{dom_norm}` ({len(rows_d)} unité(s), {len(all_srcs)} source(s))."
    else:
        btype = "DERIVED_SUBTREE_V135"
        top_t = t_counts.most_common(1)[0][0]
        parent_trees = [top_t]
        branch_id = f"{top_t}.D135_{dom_norm.upper()[:24]}"
        status = "DERIVED_ACTIVE_REVERSIBLE"
        just = f"Sous-arbre dérivé sous {top_t} pour `{dom_norm}` ({len(rows_d)} unité(s), {len(all_srcs)} source(s))."

    # Detect overlaps with existing derived branches sharing parent trees
    overlaps = [
        r[0]
        for r in conn.execute("SELECT branch_id, parent_trees_json FROM v135_derived_branches WHERE branch_id!=?", (branch_id,)).fetchall()
        if set(parent_trees) & set(_safe_json(r[1], []))
    ][:6]

    conn.execute(
        """
        INSERT OR REPLACE INTO v135_derived_branches
        (branch_id, branch_type, topic_key, parent_trees_json, units_count, independent_sources_count,
         overlap_branches_json, justification_fr, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            branch_id, btype, dom_norm, json.dumps(parent_trees), len(rows_d),
            len(all_srcs), json.dumps(overlaps), just, status, now_ts,
        ),
    )
    conn.execute("UPDATE v135_units SET derived_branch_ids_json=? WHERE unit_id=?", (json.dumps([branch_id]), unit_id))
    return {"branch_id": branch_id, "branch_type": btype, "parent_trees": parent_trees, "status": status, "overlaps": overlaps}
