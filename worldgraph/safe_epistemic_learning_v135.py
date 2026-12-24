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
from .proposition_qualification_v136 import (
    analyze_proposition_frame_v136,
    compare_proposition_frames_v136,
    verify_source_independence_v136,
)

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
    r"\b(?:causes?|generates?|induces?|produces?|drives?|triggers?|converts?\s+\w+\s+into|leads?\s+to|results?\s+in|"
    r"provoque\w*|g[eé]n[eè]re\w*|induit\w*|produit\w*|entra[iî]ne\w*|convertit\w*)\b",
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
        -- V1.36 additive tables inside the SAME service database (zero second service!)
        CREATE TABLE IF NOT EXISTS v136_proposition_frames (
            unit_id TEXT PRIMARY KEY,
            frame_json TEXT NOT NULL,
            lineage_json TEXT NOT NULL DEFAULT '{}',
            native_sens_status TEXT NOT NULL DEFAULT 'NOT_RUN',
            native_locks_json TEXT NOT NULL DEFAULT '[]',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS v136_pending_references (
            ref_id TEXT PRIMARY KEY,
            canonical_node_id TEXT NOT NULL UNIQUE,
            kind TEXT NOT NULL,
            title TEXT NOT NULL,
            domain TEXT NOT NULL,
            source_id TEXT NOT NULL,
            subject_tokens_json TEXT NOT NULL,
            reason TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'PENDING_REFERENCE_UNRESOLVED',
            resolved_by_unit_id TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_v136_pref_status ON v136_pending_references(status);
        CREATE INDEX IF NOT EXISTS idx_v136_pref_dom ON v136_pending_references(domain);
        CREATE TABLE IF NOT EXISTS v136_quarantine (
            quarantine_id TEXT PRIMARY KEY,
            source_ref TEXT NOT NULL,
            reason TEXT NOT NULL,
            raw_excerpt TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS v136_backlog_cursor (
            cursor_name TEXT PRIMARY KEY,
            last_canonical_rowid INTEGER NOT NULL DEFAULT 0,
            total_canonical_backlog_target INTEGER NOT NULL DEFAULT 202341,
            examined_total INTEGER NOT NULL DEFAULT 0,
            extracted_propositions_total INTEGER NOT NULL DEFAULT 0,
            pending_references_total INTEGER NOT NULL DEFAULT 0,
            quarantined_total INTEGER NOT NULL DEFAULT 0,
            cycles_completed INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS v136_pilot_cycles (
            cycle_seq INTEGER PRIMARY KEY AUTOINCREMENT,
            cycle_label TEXT NOT NULL,
            budget_items INTEGER NOT NULL,
            examined_in_cycle INTEGER NOT NULL,
            propositions_extracted INTEGER NOT NULL,
            units_ingested_new INTEGER NOT NULL,
            corroborations_verified INTEGER NOT NULL,
            copies_or_mismatches_rejected INTEGER NOT NULL,
            pending_references_added INTEGER NOT NULL,
            pending_references_resolved INTEGER NOT NULL,
            dependents_reevaluated INTEGER NOT NULL,
            quarantined_in_cycle INTEGER NOT NULL,
            external_network_attempts INTEGER NOT NULL,
            native_sens_units_parsed INTEGER NOT NULL,
            native_gms_vectors_computed INTEGER NOT NULL,
            native_locks_summary_json TEXT NOT NULL DEFAULT '{}',
            created_at TEXT NOT NULL
        );
        -- V1.37 founder-controlled bounded learning campaigns & final reports inside the SAME service DB
        CREATE TABLE IF NOT EXISTS v137_campaigns (
            campaign_id TEXT PRIMARY KEY,
            status TEXT NOT NULL,
            stop_mode TEXT NOT NULL,
            target_max_items INTEGER NOT NULL DEFAULT 0,
            target_max_duration_s INTEGER NOT NULL DEFAULT 0,
            batch_size INTEGER NOT NULL DEFAULT 25,
            min_free_disk_gb REAL NOT NULL DEFAULT 10.0,
            scope_kinds_json TEXT NOT NULL DEFAULT '[]',
            started_at TEXT NOT NULL,
            ended_at TEXT,
            elapsed_seconds REAL NOT NULL DEFAULT 0.0,
            items_examined INTEGER NOT NULL DEFAULT 0,
            propositions_extracted INTEGER NOT NULL DEFAULT 0,
            real_units_acquired INTEGER NOT NULL DEFAULT 0,
            corroborations_verified INTEGER NOT NULL DEFAULT 0,
            copies_or_mismatches_rejected INTEGER NOT NULL DEFAULT 0,
            pending_references_added INTEGER NOT NULL DEFAULT 0,
            pending_references_resolved INTEGER NOT NULL DEFAULT 0,
            contradictions_held INTEGER NOT NULL DEFAULT 0,
            dependents_reevaluated INTEGER NOT NULL DEFAULT 0,
            quarantined_count INTEGER NOT NULL DEFAULT 0,
            external_network_attempts INTEGER NOT NULL DEFAULT 0,
            initial_snapshot_json TEXT NOT NULL DEFAULT '{}',
            final_snapshot_json TEXT NOT NULL DEFAULT '{}',
            final_report_json TEXT,
            final_report_md TEXT,
            current_source_or_tree TEXT NOT NULL DEFAULT '',
            updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS v137_update_events (
            event_seq INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            campaign_id TEXT,
            summary_json TEXT NOT NULL DEFAULT '{}',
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


def _load_or_build_unit_frame_v136(
    conn: sqlite3.Connection,
    unit_id: str,
    title: str,
    text: str,
    conditions: list[str],
    hypotheses: list[str],
) -> tuple[dict[str, Any], dict[str, Any]]:
    row = conn.execute("SELECT frame_json, lineage_json FROM v136_proposition_frames WHERE unit_id=?", (unit_id,)).fetchone()
    if row:
        return _safe_json(row[0], {}), _safe_json(row[1], {})
    fr = analyze_proposition_frame_v136(title, text, conditions=conditions, hypotheses=hypotheses, use_native_sens_gms=False)
    return fr, {}


def _table_exists(conn: sqlite3.Connection, table_name: str) -> bool:
    r = conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table_name,)).fetchone()
    return r is not None


def _enqueue_dependent_reeval_jobs(conn: sqlite3.Connection, dependent_ids: list[str], trigger_premise_id: str, reason: str, now_ts: str) -> int:
    """Enqueue real `REEVALUATE_DEPENDENT` jobs into `v135_queue` so the daemon processes them transitively!"""
    if not dependent_ids or not _table_exists(conn, "v135_queue"):
        return 0
    enqueued = 0
    for duid in dependent_ids:
        jid = "reeval136_" + _sha256(f"{duid}|{trigger_premise_id}|{reason}|{now_ts[:19]}")[:16]
        payload = {
            "job_type": "REEVALUATE_DEPENDENT",
            "dependent_unit_id": duid,
            "trigger_premise_id": trigger_premise_id,
            "reason": reason,
        }
        cur = conn.execute(
            """
            INSERT OR IGNORE INTO v135_queue
            (job_id, source_path, file_sha256, payload_json, status, attempts, max_retries, created_at, updated_at)
            VALUES (?, ?, ?, ?, 'PENDING', 0, 3, ?, ?)
            """,
            (jid, f"reeval:{duid}", _sha256(jid), json.dumps(payload, ensure_ascii=False), now_ts, now_ts),
        )
        if cur.rowcount > 0:
            enqueued += 1
    return enqueued


def record_pending_reference_v136(
    conn: sqlite3.Connection,
    *,
    canonical_node_id: str,
    kind: str,
    title: str,
    domain: str,
    source_id: str,
    reason: str,
) -> dict[str, Any]:
    """Persist an unresolved bibliographic/canonical reference WITHOUT promoting it to a fact (Section 1)."""
    now_ts = utc_now()
    ref_id = "pref136_" + _sha256(canonical_node_id)[:14]
    dom_norm = re.sub(r"[^a-z0-9_]+", "_", fold_accents(domain or "canonical_patrimony").lower()).strip("_") or "canonical_patrimony"
    subj_toks = [t for t in tokenize_content_words(f"{title} {domain}") if len(t) >= 3][:12]
    conn.execute(
        """
        INSERT OR IGNORE INTO v136_pending_references
        (ref_id, canonical_node_id, kind, title, domain, source_id, subject_tokens_json, reason, status, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'PENDING_REFERENCE_UNRESOLVED', ?, ?)
        """,
        (ref_id, canonical_node_id, kind, title[:150], dom_norm, source_id[:140], json.dumps(subj_toks), reason[:120], now_ts, now_ts),
    )
    return {"status": "PENDING_REFERENCE_UNRESOLVED", "ref_id": ref_id, "canonical_node_id": canonical_node_id, "reason": reason}


def recheck_pending_references_v136(
    conn: sqlite3.Connection,
    *,
    new_unit_id: str,
    domain_norm: str,
    subject_tokens: list[str],
    now_ts: str,
) -> list[dict[str, Any]]:
    """Section 4: Allow previously unresolved pending references to re-enter automatically when matching
    substantive local evidence becomes available!"""
    if not _table_exists(conn, "v136_pending_references"):
        return []
    new_toks = set(subject_tokens)
    if len(new_toks) < 2:
        return []
    rows = conn.execute(
        """
        SELECT ref_id, canonical_node_id, title, domain, subject_tokens_json
        FROM v136_pending_references
        WHERE status='PENDING_REFERENCE_UNRESOLVED' AND (domain=? OR domain='canonical_patrimony')
        LIMIT 200
        """,
        (domain_norm,),
    ).fetchall()
    resolved: list[dict[str, Any]] = []
    for ref_id, cnid, rtitle, rdom, rtoks_j in rows:
        rtoks = set(_safe_json(rtoks_j, []))
        shared = sorted(new_toks & rtoks)
        if len(shared) >= 2 and (len(shared) / max(1, min(len(new_toks), len(rtoks))) >= 0.45):
            conn.execute(
                """
                UPDATE v136_pending_references
                SET status='RESOLVED_BY_NEW_LOCAL_EVIDENCE', resolved_by_unit_id=?, updated_at=?
                WHERE ref_id=?
                """,
                (new_unit_id, now_ts, ref_id),
            )
            rel_id = "rel136_ref_" + _sha256(f"{ref_id}|{new_unit_id}")[:12]
            conn.execute(
                """
                INSERT OR IGNORE INTO v135_relations
                (rel_id, source_unit_id, target_unit_id, relation_type, sense_resolution_label, directionality, independent_evidence_json, status, created_at)
                VALUES (?, ?, ?, 'REFERENCE_RESOLVED_BY_LOCAL_EVIDENCE', ?, 'DIRECTED_EVIDENCE', ?, 'ACTIVE', ?)
                """,
                (rel_id, ref_id, new_unit_id, SENSE_CONTEXTUAL_IDENTITY, json.dumps({"canonical_node_id": cnid, "shared_tokens": shared}), now_ts),
            )
            resolved.append({"ref_id": ref_id, "canonical_node_id": cnid, "resolved_by_unit_id": new_unit_id, "shared_tokens": shared})
    return resolved


def process_reevaluate_dependent_v136(
    conn: sqlite3.Connection,
    dependent_unit_id: str,
    *,
    visited: set[str] | None = None,
) -> dict[str, Any]:
    """Section 4: Actually process `NEEDS_REEVALUATION_PREMISE_CHANGED` inside the persistent queue and
    propagate transitively across multi-hop derivations (A -> B -> C) with cycle protection!"""
    now_ts = utc_now()
    seen = visited if visited is not None else set()
    if dependent_unit_id in seen:
        return {"status": "CYCLE_GUARD_STOPPED", "unit_id": dependent_unit_id}
    seen.add(dependent_unit_id)

    dep_row = conn.execute("SELECT status, promotion_gate FROM v135_units WHERE unit_id=?", (dependent_unit_id,)).fetchone()
    if not dep_row:
        return {"status": "DEPENDENT_NOT_FOUND", "unit_id": dependent_unit_id}

    prem_rows = conn.execute(
        """
        SELECT e.premise_unit_id, u.status, u.promotion_gate
        FROM v135_dependency_edges e
        LEFT JOIN v135_units u ON u.unit_id = e.premise_unit_id
        WHERE e.dependent_unit_id=? AND e.status='ACTIVE'
        """,
        (dependent_unit_id,),
    ).fetchall()

    prem_statuses = {r[0]: (r[1] or "MISSING", r[2] or "") for r in prem_rows}
    if any(st in ("SUPERSEDED_REVERSIBLE", "SUPERSEDED_BY_SOURCE_REVISION") for st, _ in prem_statuses.values()):
        new_st = "REEVALUATED_PREMISE_SUPERSEDED_HOLD"
        new_gate = "HOLD_UPSTREAM_PREMISE_SUPERSEDED"
    elif any(st in ("ACTIVE_CONTESTED_HOLD", "REEVALUATED_PREMISE_CONTESTED_HOLD", "REEVALUATED_PREMISE_SUPERSEDED_HOLD") for st, _ in prem_statuses.values()):
        new_st = "REEVALUATED_PREMISE_CONTESTED_HOLD"
        new_gate = "HOLD_UPSTREAM_PREMISE_CONTESTED"
    elif any(st == "NEEDS_REEVALUATION_PREMISE_CHANGED" for st, _ in prem_statuses.values()):
        new_st = "NEEDS_REEVALUATION_PREMISE_CHANGED"
        new_gate = "PENDING_UPSTREAM_REEVALUATION"
    else:
        new_st = "ACTIVE"
        new_gate = "REEVALUATED_PREMISES_ACTIVE"

    conn.execute(
        "UPDATE v135_units SET status=?, promotion_gate=?, updated_at=? WHERE unit_id=?",
        (new_st, new_gate, now_ts, dependent_unit_id),
    )

    # Transitively mark & enqueue downstream dependents (B -> C)!
    downstream = [
        r[0]
        for r in conn.execute(
            "SELECT dependent_unit_id FROM v135_dependency_edges WHERE premise_unit_id=? AND status='ACTIVE'",
            (dependent_unit_id,),
        ).fetchall()
        if r[0] not in seen
    ]
    for ds_id in downstream:
        conn.execute(
            "UPDATE v135_units SET status='NEEDS_REEVALUATION_PREMISE_CHANGED', promotion_gate='TRANSITIVE_UPSTREAM_CHANGED', updated_at=? WHERE unit_id=?",
            (now_ts, ds_id),
        )
    enqueued_next = _enqueue_dependent_reeval_jobs(conn, downstream, dependent_unit_id, f"TRANSITIVE_FROM:{new_st}", now_ts)
    return {
        "status": "DEPENDENT_REEVALUATED",
        "unit_id": dependent_unit_id,
        "new_status": new_st,
        "new_promotion_gate": new_gate,
        "upstream_premises": prem_statuses,
        "downstream_dependents_enqueued": downstream,
        "downstream_jobs_added": enqueued_next,
    }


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
    lineage: dict[str, Any] | None = None,
    structured_spo: dict[str, Any] | None = None,
    explicit_refutation: dict[str, Any] | None = None,
    use_native_sens_gms: bool = True,
) -> dict[str, Any]:
    """V1.35 + V1.36 Safe, verifiable, idempotent ingestion & epistemic qualification.

    V1.36 Rigor Upgrades (Sections 2, 3 & 4):
      - Strict 7-slot proposition identity (subject, predicate, object, negation_scope,
        quantification, tense_modality, conditions) using real native Brody SENS/GMS when available.
      - True source independence check: rejects verbatim copies, near-verbatim reformulations,
        same origin family, and shared upstream provenance (`derived_from` / `cites_origin`).
      - NEVER decides truth by majority of sources: conflicting propositions remain preserved in
        `HOLD_CONTESTED_NO_MAJORITY_TRUTH` (`ACTIVE_CONTESTED_HOLD`) even when 2+ vs 1!
      - Reversible supersession ONLY on explicit epistemic refutation/retraction or source revision,
        enqueuing real transitive `REEVALUATE_DEPENDENT` jobs in `v135_queue`!
      - Automatically re-checks `v136_pending_references` whenever matching new local evidence arrives.
    """
    now_ts = utc_now()
    struct = analyze_proposition_structure_v135(
        title, source_text_verbatim, domain=domain, conditions=conditions, hypotheses=hypotheses
    )
    frame_v136 = analyze_proposition_frame_v136(
        title,
        source_text_verbatim,
        conditions=struct["conditions"],
        hypotheses=struct["hypotheses"],
        structured_spo=structured_spo,
        use_native_sens_gms=use_native_sens_gms,
    )
    lineage_meta = dict(lineage or {})
    qsha = _sha256(f"{title.strip().lower()}|{source_text_verbatim.strip().lower()}")
    src_family = _extract_source_origin_family(source_id)
    idemp_key = _sha256(f"{src_family}|{qsha}")
    dom_norm = struct["domain_norm"]
    subj_toks = list(dict.fromkeys(frame_v136["subject_tokens"] + struct["subject_tokens"]))[:14]
    polarity = frame_v136["polarity"]

    # 1. Idempotency check: exact same `(src_family, qsha)` never duplicates!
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
            "native_sens_gms": frame_v136["native_sens_gms"],
        }

    # 2. Compare against active/contested units in the same domain using V1.36 7-slot frame + true independence!
    same_domain_rows = conn.execute(
        """
        SELECT unit_id, title, source_text_verbatim, epistemic_stratum, polarity, subject_signature_json,
               conditions_json, hypotheses_json, independent_sources_json, independent_sources_count, status, revision
        FROM v135_units
        WHERE domain = ? AND status IN ('ACTIVE', 'ACTIVE_CONTESTED_HOLD')
        """,
        (dom_norm,),
    ).fetchall()

    corroborated_existing_uid: str | None = None
    independence_rejection: dict[str, Any] | None = None
    scope_mismatch_notes: list[dict[str, Any]] = []
    revised_existing_uid: str | None = None
    contradiction_candidates: list[dict[str, Any]] = []

    for r in same_domain_rows:
        ouid, otitle, otext, ostratum, opol, osubj_j, ocond_j, ohyp_j, osrcs_j, osrc_cnt, ost, orev = r
        osrcs = _safe_json(osrcs_j, [])
        osrc_fams = {_extract_source_origin_family(s) for s in osrcs}
        oframe, olineage = _load_or_build_unit_frame_v136(
            conn, ouid, otitle, otext, _safe_json(ocond_j, []), _safe_json(ohyp_j, [])
        )

        # Case A: Explicit source revision from the same source family
        osubj_set = set(_safe_json(osubj_j, []))
        shared_rev = sorted(set(subj_toks) & osubj_set)
        rev_ov = len(shared_rev) / max(1, min(len(subj_toks), len(osubj_set))) if subj_toks and osubj_set else 0.0
        if revision_of_source and _extract_source_origin_family(revision_of_source) in osrc_fams and rev_ov >= 0.35:
            revised_existing_uid = ouid
            continue

        # Case B: Strict 7-slot proposition frame comparison!
        cmp_res = compare_proposition_frames_v136(frame_v136, oframe)
        rel_kind = cmp_res["relation"]

        if rel_kind == "IDENTICAL_PROPOSITION_FRAME":
            # MUST verify TRUE source independence (reject copies, near-verbatim reformulations, shared origins!)
            ind_checks = [
                verify_source_independence_v136(
                    source_id_a=source_id,
                    text_a=source_text_verbatim,
                    lineage_a=lineage_meta,
                    source_id_b=str(os_id),
                    text_b=otext,
                    lineage_b=olineage,
                )
                for os_id in osrcs
            ]
            all_ind = all(ic["independent"] for ic in ind_checks)
            if all_ind:
                corroborated_existing_uid = ouid
            else:
                first_fail = next(ic for ic in ind_checks if not ic["independent"])
                independence_rejection = {
                    "candidate_existing_unit_id": ouid,
                    "verdict": first_fail["verdict"],
                    "reason": first_fail["reason"],
                }
        elif rel_kind == "INCOMPATIBLE_CONTRADICTION":
            contradiction_candidates.append(
                {
                    "other_unit_id": ouid,
                    "other_title": otitle,
                    "other_sources_count": int(osrc_cnt),
                    "other_sources": osrcs,
                    "other_stratum": ostratum,
                    "shared_object_tokens": cmp_res["shared_tokens"],
                    "comparison_reason": cmp_res["reason"],
                }
            )
        elif rel_kind in ("SCOPE_OR_MODALITY_MISMATCH_CANDIDATE", "MODAL_TENSION_CANDIDATE"):
            scope_mismatch_notes.append(
                {
                    "other_unit_id": ouid,
                    "relation": rel_kind,
                    "reason": cmp_res["reason"],
                }
            )

    # 2a. If genuinely corroborated by an INDEPENDENT non-copy origin with IDENTICAL 7-slot proposition frame:
    if corroborated_existing_uid:
        row_e = conn.execute(
            "SELECT independent_sources_json, epistemic_stratum, conditions_json, source_text_verbatim, status FROM v135_units WHERE unit_id=?",
            (corroborated_existing_uid,),
        ).fetchone()
        srcs = list(_safe_json(row_e[0], []))
        srcs.append(source_id)
        new_cnt = len({_extract_source_origin_family(s) for s in srcs})
        new_strat = row_e[1]
        if new_cnt >= 2 and struct["has_causal_claim"] and _CAUSAL_CLAIM_RE.search(row_e[3] or ""):
            new_strat = EPISTEMIC_ATTESTED_CAUSALITY
        # CRITICAL V1.36 RULE: If unit is currently contested (`ACTIVE_CONTESTED_HOLD`), NEVER declare it winner by majority!
        if row_e[4] == "ACTIVE_CONTESTED_HOLD":
            new_gate = "HOLD_CONTESTED_NO_MAJORITY_TRUTH"
            re_eval = _reevaluate_contradictions_for_unit(
                conn, corroborated_existing_uid, now_ts, explicit_refutation=explicit_refutation
            )
        else:
            new_gate = "CORROBORATED_INDEPENDENT" if new_cnt >= 2 else "CANDIDATE_SINGLE_SOURCE"
            re_eval = []
        conn.execute(
            "UPDATE v135_units SET independent_sources_json=?, independent_sources_count=?, epistemic_stratum=?, promotion_gate=?, updated_at=? WHERE unit_id=?",
            (json.dumps(srcs, ensure_ascii=False), new_cnt, new_strat, new_gate, now_ts, corroborated_existing_uid),
        )
        return {
            "status": "CORROBORATED_BY_INDEPENDENT_SOURCE",
            "unit_id": corroborated_existing_uid,
            "independent_sources_count": new_cnt,
            "epistemic_stratum": new_strat,
            "promotion_gate": new_gate,
            "majority_rule_refused": row_e[4] == "ACTIVE_CONTESTED_HOLD" and not explicit_refutation,
            "contradictions_reevaluated": re_eval,
            "native_sens_gms": frame_v136["native_sens_gms"],
        }

    # 2b. If a COPY / NEAR-VERBATIM REFORMULATION / SHARED-ORIGIN duplicate was rejected as non-independent:
    if independence_rejection and not contradiction_candidates and not revised_existing_uid:
        return {
            "status": "REJECTED_NON_INDEPENDENT_COPY_OR_REFORMULATION",
            "existing_unit_id": independence_rejection["candidate_existing_unit_id"],
            "independence_verdict": independence_rejection["verdict"],
            "reason": independence_rejection["reason"],
            "independent_sources_incremented": False,
            "native_sens_gms": frame_v136["native_sens_gms"],
        }

    # 3. Insert new unit (or source revision) cleanly + persist V1.36 7-slot frame!
    eff_trees, att_st = _infer_effective_trees_from_v134(title, source_text_verbatim, dom_norm, v134_db_path=v134_db_path)
    new_uid = "u135_" + _sha256(f"{idemp_key}|{now_ts}")[:14]
    init_gate = "CANDIDATE_SCOPE_OR_MODALITY_DISTINCT" if scope_mismatch_notes else "CANDIDATE_SINGLE_SOURCE"
    init_status = "ACTIVE"
    if contradiction_candidates:
        # V1.36: NEVER decide truth by source majority -> HOLD both unless explicit formal refutation/retraction!
        init_gate = "HOLD_CONTESTED_NO_MAJORITY_TRUTH"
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
            json.dumps(frame_v136["conditions"], ensure_ascii=False),
            json.dumps(frame_v136["hypotheses"], ensure_ascii=False),
            json.dumps([source_id], ensure_ascii=False),
            json.dumps(eff_trees), att_st, init_gate, init_status, now_ts, now_ts,
        ),
    )
    conn.execute(
        "INSERT INTO v135_units_fts(unit_id, title, domain, body) VALUES (?, ?, ?, ?)",
        (new_uid, title[:150], dom_norm, source_text_verbatim[:600]),
    )
    conn.execute(
        """
        INSERT OR REPLACE INTO v136_proposition_frames
        (unit_id, frame_json, lineage_json, native_sens_status, native_locks_json, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            new_uid,
            json.dumps({k: v for k, v in frame_v136.items() if k != "native_sens_gms"}, ensure_ascii=False),
            json.dumps(lineage_meta, ensure_ascii=False),
            str(frame_v136["native_sens_gms"].get("honest_status") or "UNKNOWN"),
            json.dumps(frame_v136["native_sens_gms"].get("native_locks") or [], ensure_ascii=False),
            now_ts,
            now_ts,
        ),
    )

    # Record explicit dependency edges if provided
    for dep_id in depends_on_unit_ids or []:
        conn.execute(
            "INSERT OR IGNORE INTO v135_dependency_edges(dependent_unit_id, premise_unit_id, dependency_type, status) VALUES (?, ?, 'DERIVED_PREMISE', 'ACTIVE')",
            (new_uid, dep_id),
        )

    # 4. Handle source revision cleanly (reversible supersession + enqueue transitive dependent re-evaluation!)
    propagated_dependents: list[str] = []
    if revised_existing_uid:
        conn.execute(
            "UPDATE v135_units SET status='SUPERSEDED_BY_SOURCE_REVISION', updated_at=? WHERE unit_id=?",
            (now_ts, revised_existing_uid),
        )
        conn.execute("UPDATE v135_units SET revision = revision + 1 WHERE unit_id=?", (new_uid,))
        propagated_dependents = _propagate_invalidation_to_dependents(conn, revised_existing_uid, now_ts, "PREMISE_SOURCE_REVISED")

    # 5. Record automatically detected contradictions (STRICT NO-MAJORITY-RULE TRUTH in V1.36!)
    recorded_contras: list[dict[str, Any]] = []
    valid_refutation_types = {"EXECUTED_LAW_COUNTEREXAMPLE", "FORMAL_PROOF_REFUTATION", "SOURCE_RETRACTION"}
    has_explicit_ref = bool(
        isinstance(explicit_refutation, dict)
        and str(explicit_refutation.get("proof_type") or "") in valid_refutation_types
        and str(explicit_refutation.get("evidence_ref") or "").strip()
    )
    for cc_info in contradiction_candidates:
        ouid = cc_info["other_unit_id"]
        cid = "ctr135_" + _sha256(f"{min(new_uid, ouid)}|{max(new_uid, ouid)}")[:14]
        if has_explicit_ref:
            res_st = "RESOLVED_EXPLICIT_REFUTATION_REVERSIBLE"
            winner, superseded = new_uid, ouid
            just = (
                f"Correction réversible sur réfutation épistémique explicite ({explicit_refutation.get('proof_type')}, "
                f"ref={explicit_refutation.get('evidence_ref')}) : {ouid} remplacé réversiblement par {new_uid}."
            )
            conn.execute("UPDATE v135_units SET status='ACTIVE', promotion_gate='VERIFIED_EXPLICIT_REFUTATION', updated_at=? WHERE unit_id=?", (now_ts, new_uid))
            conn.execute("UPDATE v135_units SET status='SUPERSEDED_REVERSIBLE', promotion_gate='SUPERSEDED_BY_EXPLICIT_REFUTATION', updated_at=? WHERE unit_id=?", (now_ts, ouid))
            propagated_dependents.extend(_propagate_invalidation_to_dependents(conn, ouid, now_ts, "PREMISE_SUPERSEDED_EXPLICIT_REFUTATION"))
        else:
            # NEVER decide truth by source majority (even if other_sources_count >= 2 > 1)!
            res_st = "HOLD_CONTESTED_NO_MAJORITY_TRUTH"
            winner, superseded = None, None
            just = (
                f"Contradiction conservée en HOLD sans vote à la majorité ({cc_info['other_sources_count']} origine(s) vs 1 origine sur "
                f"{cc_info['shared_object_tokens'][:4]}) : les DEUX versions restent préservées."
            )
            conn.execute("UPDATE v135_units SET status='ACTIVE_CONTESTED_HOLD', promotion_gate='HOLD_CONTESTED_NO_MAJORITY_TRUTH', updated_at=? WHERE unit_id=?", (now_ts, ouid))
            propagated_dependents.extend(_propagate_invalidation_to_dependents(conn, ouid, now_ts, "PREMISE_CONTESTED_HOLD"))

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

    # 8. V1.36 Section 4: Re-check pending unresolved references when new local evidence arrives!
    resolved_pending_refs = recheck_pending_references_v136(
        conn, new_unit_id=new_uid, domain_norm=dom_norm, subject_tokens=subj_toks, now_ts=now_ts
    )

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
        "propagated_dependents": list(dict.fromkeys(propagated_dependents)),
        "automatic_contradictions_detected": recorded_contras,
        "scope_or_modality_mismatches": scope_mismatch_notes,
        "resolved_pending_references": resolved_pending_refs,
        "native_sens_gms": frame_v136["native_sens_gms"],
    }


def _propagate_invalidation_to_dependents(
    conn: sqlite3.Connection,
    premise_unit_id: str,
    now_ts: str,
    reason_gate: str,
) -> list[str]:
    """Propagate premise change to direct dependents AND enqueue real `REEVALUATE_DEPENDENT` jobs for transitive processing!"""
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
    _enqueue_dependent_reeval_jobs(conn, deps, premise_unit_id, reason_gate, now_ts)
    return deps


def _reevaluate_contradictions_for_unit(
    conn: sqlite3.Connection,
    corroborated_uid: str,
    now_ts: str,
    *,
    explicit_refutation: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """V1.36 NO-MAJORITY-RULE: Contradictions are NEVER resolved simply because one side has more sources!

    Reversible resolution happens ONLY when an explicit epistemic refutation/retraction (`EXECUTED_LAW_COUNTEREXAMPLE`,
    `FORMAL_PROOF_REFUTATION`, or `SOURCE_RETRACTION`) is supplied; otherwise BOTH versions stay in HOLD!
    """
    valid_ref_types = {"EXECUTED_LAW_COUNTEREXAMPLE", "FORMAL_PROOF_REFUTATION", "SOURCE_RETRACTION"}
    has_explicit_ref = bool(
        isinstance(explicit_refutation, dict)
        and str(explicit_refutation.get("proof_type") or "") in valid_ref_types
        and str(explicit_refutation.get("evidence_ref") or "").strip()
    )
    rows = conn.execute(
        """
        SELECT contradiction_id, unit_a_id, unit_b_id
        FROM v135_contradictions
        WHERE resolution_status IN ('HOLD_UNDECIDABLE_BOTH_PRESERVED', 'HOLD_CONTESTED_NO_MAJORITY_TRUTH') AND rolled_back=0
          AND (unit_a_id=? OR unit_b_id=?)
        """,
        (corroborated_uid, corroborated_uid),
    ).fetchall()
    resolved: list[dict[str, Any]] = []
    for cid, ua, ub in rows:
        rival = ub if ua == corroborated_uid else ua
        if not has_explicit_ref:
            # Record updated origin counts transparently, but REFUSE majority-rule truth!
            just = (
                f"Règle anti-majorité V1.36 : {corroborated_uid} dispose de nouvelles sources indépendantes, "
                f"mais la vérité ne se décide pas à la majorité ; les deux versions ({corroborated_uid}, {rival}) restent en HOLD."
            )
            conn.execute(
                "UPDATE v135_contradictions SET resolution_status='HOLD_CONTESTED_NO_MAJORITY_TRUTH', justification=? WHERE contradiction_id=?",
                (just, cid),
            )
            resolved.append(
                {
                    "contradiction_id": cid,
                    "resolution_status": "HOLD_CONTESTED_NO_MAJORITY_TRUTH",
                    "majority_rule_refused": True,
                    "contested_pair": [corroborated_uid, rival],
                    "justification": just,
                }
            )
            continue
        just = (
            f"Résolution réversible par réfutation épistémique explicite ({explicit_refutation.get('proof_type')}, "
            f"ref={explicit_refutation.get('evidence_ref')}) : {corroborated_uid} prévaut sur {rival}."
        )
        conn.execute(
            "UPDATE v135_contradictions SET resolution_status='RESOLVED_EXPLICIT_REFUTATION_REVERSIBLE', winner_unit_id=?, superseded_unit_id=?, justification=? WHERE contradiction_id=?",
            (corroborated_uid, rival, just, cid),
        )
        conn.execute(
            "UPDATE v135_units SET status='ACTIVE', promotion_gate='VERIFIED_EXPLICIT_REFUTATION', updated_at=? WHERE unit_id=?",
            (now_ts, corroborated_uid),
        )
        conn.execute(
            "UPDATE v135_units SET status='SUPERSEDED_REVERSIBLE', promotion_gate='SUPERSEDED_BY_EXPLICIT_REFUTATION', updated_at=? WHERE unit_id=?",
            (now_ts, rival),
        )
        prop = _propagate_invalidation_to_dependents(conn, rival, now_ts, "PREMISE_SUPERSEDED_EXPLICIT_REFUTATION")
        resolved.append(
            {
                "contradiction_id": cid,
                "resolution_status": "RESOLVED_EXPLICIT_REFUTATION_REVERSIBLE",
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
        "UPDATE v135_contradictions SET resolution_status='HOLD_CONTESTED_NO_MAJORITY_TRUTH', rolled_back=1 WHERE contradiction_id=?",
        (contradiction_id,),
    )
    conn.execute(
        "UPDATE v135_units SET status='ACTIVE_CONTESTED_HOLD', promotion_gate='HOLD_CONTESTED_NO_MAJORITY_TRUTH', updated_at=? WHERE unit_id IN (?, ?)",
        (now_ts, winner, superseded),
    )
    # Restore direct dependents AND enqueue transitive re-evaluation!
    deps = [
        r[0]
        for r in conn.execute(
            "SELECT dependent_unit_id FROM v135_dependency_edges WHERE premise_unit_id=?",
            (superseded,),
        ).fetchall()
    ]
    conn.execute(
        """
        UPDATE v135_units SET status='ACTIVE', promotion_gate='RESTORED_BY_ROLLBACK', updated_at=?
        WHERE unit_id IN (SELECT dependent_unit_id FROM v135_dependency_edges WHERE premise_unit_id=?)
        """,
        (now_ts, superseded),
    )
    _enqueue_dependent_reeval_jobs(conn, deps, superseded, "ROLLBACK_RESTORED_PREMISE", now_ts)
    return {
        "status": "CORRECTION_ROLLED_BACK_REVERSIBLY",
        "contradiction_id": contradiction_id,
        "restored_unit_id": superseded,
        "contested_pair": [winner, superseded],
        "restored_dependents": deps,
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
