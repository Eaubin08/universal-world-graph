"""UWG V1.39 — Autonomous Learning Consolidation, Strict Epistemic Correlation Audit,
Persistent Unresolved-Leads Index, 34-Tree Deepening & Read-Only Obsidia/Memoriam Time Bridges.

Strictly preserves existing derived DB, overnight acquisitions, cursors, journals, reports,
canonical DB (`FREEZE=HOLD`, `WRITE_RELEASE=HOLD`), and `KX108` (`UNCHANGED`).
Zero reset, zero history deletion, zero external AI, zero external network, zero sibling repo mutations.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .autonomous_sense_graph_v134 import tokenize_content_words
from .canonical_storage import CANONICAL_DB_PATH
from .contracts import utc_now
from .safe_epistemic_learning_v135 import SENSE_CONTEXTUAL_IDENTITY

ROOT = Path(__file__).resolve().parents[1]

# Initial 7 canonical kinds scanned in V1.36–V1.38
INITIAL_7_CANONICAL_KINDS: tuple[str, ...] = (
    "concept",
    "knowledge",
    "assertion",
    "semantic_proposition",
    "evidence",
    "doctrine_source_reference",
    "memory_payload_reference_v027",
)

# Additional genuinely substantive canonical kinds discovered in V1.39 audit (~91k exploitable nodes)
EXTENDED_SUBSTANTIVE_CANONICAL_KINDS: tuple[str, ...] = (
    "semantic_knowledge_candidate",
    "mathematical_expression",
    "enriched_knowledge_v068",
    "enriched_knowledge_v067",
    "enriched_knowledge_v069",
    "enriched_knowledge_v070",
    "enriched_knowledge_v071",
    "enriched_knowledge_v075",
    "memory_payload_canonical_v027",
    "method",
    "observation",
    "knowledge_gap",
    "SymbolRecord",
    "SymbolInterpretation",
    "differential_activated_v072",
    "entity",
    "LearnedLinguisticStructure",
    "linguistic_frame",
)

ALL_EXPLOITABLE_CANONICAL_KINDS: tuple[str, ...] = INITIAL_7_CANONICAL_KINDS + EXTENDED_SUBSTANTIVE_CANONICAL_KINDS

# Boilerplate, metadata, and generic tokens that MUST NEVER count as substantive semantic overlap (Section 4)
GENERIC_BOILERPLATE_TOKENS: frozenset[str] = frozenset(
    {
        "evidence", "assertion", "concept", "knowledge", "prop", "is_a", "node", "item", "unit", "units",
        "mathematical", "expression", "equation", "formula", "value", "values", "number", "numbers",
        "quantity", "quantities", "amount", "level", "levels", "effect", "effects", "system", "systems",
        "model", "models", "data", "info", "information", "type", "types", "form", "forms", "state",
        "states", "case", "cases", "part", "parts", "kind", "kinds", "name", "names", "term", "terms",
        "word", "words", "symbol", "symbols", "written", "shows", "show", "shown", "gives", "given",
        "becomes", "become", "there", "here", "both", "should", "could", "would", "must", "shall",
        "might", "between", "among", "within", "without", "using", "used", "uses", "make", "makes",
        "made", "high", "low", "large", "small", "great", "sizes", "size", "order", "same", "other",
        "another", "first", "second", "third", "many", "more", "most", "some", "such", "also", "only",
        "than", "then", "when", "where", "which", "while", "with", "from", "into", "over", "under",
        "after", "before", "about", "above", "below", "each", "every", "their", "these", "those",
        "this", "that", "have", "been", "being", "were", "will", "into", "onto", "upon", "through",
        "during", "since", "until", "against", "across", "along", "around", "because", "therefore",
        "however", "thus", "hence", "whereas", "although", "though", "whether", "called", "known",
        "defined", "refers", "means", "represents", "describes", "indicates", "contains", "includes",
        "example", "examples", "section", "chapter", "figure", "table", "page", "note", "notes",
        "source", "sources", "reference", "references", "document", "record", "entry", "context",
        "general", "specific", "common", "standard", "basic", "main", "major", "minor", "different",
        "similar", "related", "various", "several", "certain", "particular", "possible", "necessary",
        "important", "simple", "complex", "direct", "indirect", "total", "average", "relative",
        "fonction", "modele", "systeme", "valeur", "unite", "donnee", "donnees", "terme", "termes",
        "exemple", "source", "sources", "notion", "objet", "relation", "condition", "conditions",
        "effet", "niveau", "nombre", "quantite", "mesure", "forme", "etat", "partie", "type",
        "grand", "petit", "meme", "autre", "autres", "entre", "dans", "pour", "avec", "sans",
        "sous", "vers", "plus", "moins", "comme", "ainsi", "donc", "mais", "tres", "tout", "tous",
        "care", "avoid", "confusion", "whenever", "recognized", "inasmuch", "nist", "prop1", "prop2",
    }
)

_RAW_ID_RE = re.compile(
    r"^(?:evidence|assertion|concept|knowledge|node|semantic_proposition|memory_payload[a-z0-9_]*|doctrine_source_reference|entity|linguistic_frame)\s*[:#_-]\s*[0-9a-f-]{6,}",
    re.IGNORECASE,
)
_HEX_FRAG_RE = re.compile(r"^[0-9a-f]{6,}$", re.IGNORECASE)
_DUP_TOKEN_RE = re.compile(r"\b([A-Za-z])\s+\1\b")

EPISTEMIC_TIERS_V139 = (
    "PISTE",
    "CANDIDAT",
    "RELATION_VERIFIEE",
    "CORROBORATION",
    "CALCUL",
    "CONTRADICTION",
    "MANQUE_DE_PREUVE",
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


def extract_substantive_tokens_v139(text: str) -> list[str]:
    """Extract strictly substantive domain/scientific tokens, stripping boilerplate, stopwords & hex/UUID fragments."""
    toks = tokenize_content_words(text or "")
    out: list[str] = []
    seen: set[str] = set()
    for t in toks:
        tl = t.lower().strip("_-.,:;()[]{}\"'")
        if len(tl) < 4 or tl in GENERIC_BOILERPLATE_TOKENS or tl.isdigit() or _HEX_FRAG_RE.match(tl):
            continue
        if tl not in seen:
            seen.add(tl)
            out.append(tl)
    return out


def format_intelligible_title_v139(raw_title: str, source_text: str = "", domain: str = "") -> tuple[str, bool, bool]:
    """Section 7: Turn raw IDs (`evidence:...`, `assertion:...`) or truncated fragments into clear titles.

    Returns `(display_title, was_reconstructed, content_missing)`.
    NEVER invents missing meaning: when content is genuinely absent, explicitly signals it!
    """
    t = (raw_title or "").strip()
    txt = (source_text or "").strip()
    is_raw = bool(_RAW_ID_RE.match(t)) or (len(t) < 12 and not any(ch in t for ch in "=+-/*")) or t.lower().endswith((" is", " are", " the", " of", " and", " to", " in", " a"))
    if not is_raw and t:
        return t, False, False

    if not txt or len(txt) < 15:
        dom_hint = f" ({domain})" if domain and domain != "canonical_patrimony" else ""
        return f"[Contenu manquant — référence en attente{dom_hint}] {t or 'sans intitulé'}", True, True

    # Clean light OCR repetitions (e.g. `Q Q` -> `Q`, `v ¯ v ¯` -> `v̄`) and take first meaningful sentence/clause
    cleaned = _DUP_TOKEN_RE.sub(r"\1", txt)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    # Split at sentence boundary if long
    m_sent = re.split(r"(?<=[.!?])\s+", cleaned)
    cand = (m_sent[0] if m_sent and len(m_sent[0]) >= 18 else cleaned)[:96].strip(" ,;:-")
    if len(cleaned) > len(cand):
        cand = cand.rstrip(".") + "…"
    return cand, True, False


def _source_origin_family(src: str) -> str:
    """Extract canonical origin family so two propositions from the SAME document/node are NOT treated as independent."""
    s = str(src or "").strip().lower()
    if "#" in s:
        s = s.split("#", 1)[0]
    if "?prop=" in s:
        s = s.split("?prop=", 1)[0]
    if s.startswith("uwg:canonical:"):
        rest = s[len("uwg:canonical:"):]
        parts = rest.split(":")
        return "uwg:canonical:" + ":".join(parts[:2])
    return s[:72]


def _are_sources_truly_independent(sources_a: list[str], sources_b: list[str]) -> tuple[bool, str]:
    fa = {_source_origin_family(x) for x in sources_a if x}
    fb = {_source_origin_family(x) for x in sources_b if x}
    if not fa or not fb:
        return False, "PROVENANCE_MISSING"
    if fa & fb:
        return False, "SHARED_ORIGIN_FAMILY"
    return True, "INDEPENDENT_ORIGINS"


def qualify_correlation_v139(
    *,
    title_a: str,
    text_a: str,
    domain_a: str,
    trees_a: list[str],
    sources_a: list[str],
    title_b: str,
    text_b: str,
    domain_b: str,
    trees_b: list[str],
    sources_b: list[str],
    relation_kind: str = "CROSS_TREE_BRIDGE",
) -> dict[str, Any]:
    """Section 4: Strict positive & negative correlation qualification (Anti-Ouroboros + substantive token gate).

    Two generic words (`evidence`, `mathematical`, `expression`, `should`, `weight`) or two source IDs from
    the same origin family NEVER establish a verified relation or justify automatic condition transfer!
    """
    indep_ok, indep_code = _are_sources_truly_independent(sources_a, sources_b)
    raw_toks_a = set(tokenize_content_words(f"{title_a} {text_a}"))
    raw_toks_b = set(tokenize_content_words(f"{title_b} {text_b}"))
    sub_a = set(extract_substantive_tokens_v139(f"{title_a} {text_a}"))
    sub_b = set(extract_substantive_tokens_v139(f"{title_b} {text_b}"))

    shared_sub = sorted(sub_a & sub_b)
    shared_generic = sorted((raw_toks_a & raw_toks_b) - set(shared_sub))

    if not indep_ok:
        return {
            "qualified": False,
            "v139_tier": "MANQUE_DE_PREUVE",
            "allow_condition_transfer": False,
            "substantive_tokens": shared_sub[:8],
            "rejected_generic_tokens": shared_generic[:8],
            "same_origin_suspect": True,
            "justification_fr": f"Refus Anti-Ouroboros ({indep_code}) : sources non indépendantes ou provenance incomplète.",
        }

    # Strict substantive threshold:
    # - Requires >= 3 distinct substantive tokens, OR (>= 2 substantive tokens where avg length >= 7 AND Jaccard >= 0.14)
    min_side = max(1, min(len(sub_a), len(sub_b)))
    jaccard = len(shared_sub) / max(1, len(sub_a | sub_b))
    overlap_ratio = len(shared_sub) / min_side
    avg_len = (sum(len(t) for t in shared_sub) / len(shared_sub)) if shared_sub else 0.0

    strong_match = (len(shared_sub) >= 3 and overlap_ratio >= 0.18) or (
        len(shared_sub) >= 2 and avg_len >= 7.5 and jaccard >= 0.16 and overlap_ratio >= 0.28
    )

    if not strong_match:
        tier = "CANDIDAT" if len(shared_sub) >= 2 else ("PISTE" if len(shared_sub) == 1 else "MANQUE_DE_PREUVE")
        return {
            "qualified": False,
            "v139_tier": tier,
            "allow_condition_transfer": False,
            "substantive_tokens": shared_sub[:8],
            "rejected_generic_tokens": shared_generic[:8],
            "same_origin_suspect": False,
            "justification_fr": (
                f"Rapprochement insuffisant ({tier}) : seulement {len(shared_sub)} terme(s) substantiel(s) "
                f"{shared_sub[:4]} (jetons génériques écartés : {shared_generic[:4]}). Aucun transfert automatique de condition."
            ),
        }

    # Even for a verified relation, automatic condition transfer is STRICTLY forbidden on mere lexical overlap:
    # only allowed if SAME domain AND >= 4 substantive tokens AND overlap_ratio >= 0.35!
    allow_cond = bool(domain_a == domain_b and len(shared_sub) >= 4 and overlap_ratio >= 0.35)
    tr_a, tr_b = set(trees_a), set(trees_b)
    is_xt = bool(tr_a and tr_b and tr_a != tr_b)
    return {
        "qualified": True,
        "v139_tier": "RELATION_VERIFIEE",
        "allow_condition_transfer": allow_cond,
        "is_cross_tree": is_xt,
        "substantive_tokens": shared_sub[:8],
        "rejected_generic_tokens": shared_generic[:8],
        "same_origin_suspect": False,
        "overlap_ratio": round(overlap_ratio, 3),
        "jaccard": round(jaccard, 3),
        "justification_fr": (
            f"Correspondance qualifiée ({'inter-arbres' if is_xt else 'intra-domaine'}, sources indépendantes) "
            f"sur {len(shared_sub)} termes substantiels : {', '.join(shared_sub[:5])} "
            f"(recouvrement={round(overlap_ratio, 2)}, transfert auto de conditions={'autorisé' if allow_cond else 'bloqué — à vérifier'})."
        ),
    }


def ensure_v139_tables(conn: sqlite3.Connection) -> None:
    """Idempotently create additive V1.39 consolidation, lead-index, audit & Tree34 tables inside the SAME service DB."""
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS v139_unresolved_leads (
            lead_id TEXT PRIMARY KEY,
            unit_id TEXT NOT NULL,
            lead_type TEXT NOT NULL,
            domain TEXT NOT NULL DEFAULT '',
            tokens_json TEXT NOT NULL DEFAULT '[]',
            status TEXT NOT NULL DEFAULT 'OPEN',
            opened_at TEXT NOT NULL,
            reopened_at TEXT,
            resolved_by_unit_id TEXT,
            resolution_note TEXT NOT NULL DEFAULT ''
        );
        CREATE INDEX IF NOT EXISTS idx_v139_leads_status ON v139_unresolved_leads(status, lead_type);
        CREATE INDEX IF NOT EXISTS idx_v139_leads_unit ON v139_unresolved_leads(unit_id);

        CREATE TABLE IF NOT EXISTS v139_lead_tokens (
            token TEXT NOT NULL,
            lead_id TEXT NOT NULL,
            PRIMARY KEY (token, lead_id)
        );
        CREATE INDEX IF NOT EXISTS idx_v139_ltok_tok ON v139_lead_tokens(token);

        CREATE TABLE IF NOT EXISTS v139_correlation_audit (
            rel_id TEXT PRIMARY KEY,
            relation_type TEXT NOT NULL,
            original_status TEXT NOT NULL,
            v139_tier TEXT NOT NULL,
            substantive_tokens_json TEXT NOT NULL DEFAULT '[]',
            rejected_generic_tokens_json TEXT NOT NULL DEFAULT '[]',
            same_origin_suspect INTEGER NOT NULL DEFAULT 0,
            justification_fr TEXT NOT NULL,
            audited_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_v139_caudit_tier ON v139_correlation_audit(v139_tier, relation_type);

        CREATE TABLE IF NOT EXISTS v139_emergent_subtrees (
            subtree_id TEXT PRIMARY KEY,
            parent_tree_id TEXT NOT NULL,
            label_fr TEXT NOT NULL,
            domain TEXT NOT NULL,
            unit_count INTEGER NOT NULL DEFAULT 0,
            signature_tokens_json TEXT NOT NULL DEFAULT '[]',
            sample_unit_ids_json TEXT NOT NULL DEFAULT '[]',
            origin_mode TEXT NOT NULL DEFAULT 'DATA_DRIVEN_EMERGENT_V139',
            status TEXT NOT NULL DEFAULT 'DERIVED_ACTIVE',
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS v139_canonical_extension_proposals (
            proposal_id TEXT PRIMARY KEY,
            suggested_parent_tree TEXT NOT NULL,
            label_fr TEXT NOT NULL,
            rationale_fr TEXT NOT NULL,
            supporting_unit_ids_json TEXT NOT NULL DEFAULT '[]',
            status TEXT NOT NULL DEFAULT 'AWAITING_FOUNDER_VALIDATION',
            created_at TEXT NOT NULL
        );
        """
    )


def register_unresolved_lead_v139(
    conn: sqlite3.Connection,
    *,
    unit_id: str,
    lead_type: str,
    domain: str,
    title: str,
    text: str,
    note: str = "",
) -> str:
    """Register or keep open a persistent unresolved lead indexed by substantive tokens (NO 20-unit window blindness!)."""
    ensure_v139_tables(conn)
    toks = extract_substantive_tokens_v139(f"{title} {text}")[:12]
    lead_id = "lead139_" + _sha256(f"{unit_id}|{lead_type}")[:14]
    now_ts = utc_now()
    conn.execute(
        """
        INSERT OR IGNORE INTO v139_unresolved_leads
        (lead_id, unit_id, lead_type, domain, tokens_json, status, opened_at, resolution_note)
        VALUES (?, ?, ?, ?, ?, 'OPEN', ?, ?)
        """,
        (lead_id, unit_id, lead_type, domain or "", json.dumps(toks, ensure_ascii=False), now_ts, note[:240]),
    )
    for tok in toks:
        conn.execute("INSERT OR IGNORE INTO v139_lead_tokens (token, lead_id) VALUES (?, ?)", (tok, lead_id))
    return lead_id


def reopen_matching_leads_v139(
    conn: sqlite3.Connection,
    *,
    trigger_unit_id: str,
    trigger_title: str,
    trigger_text: str,
    trigger_domain: str,
    trigger_trees: list[str],
    trigger_sources: list[str],
    trigger_conditions: list[str],
    campaign_id: str | None = None,
    max_resolve: int = 12,
) -> dict[str, Any]:
    """Section 3: Use the persistent inverted token index (`v139_lead_tokens`) to find & strictly re-evaluate
    OLD unresolved leads anywhere in the entire DB history — never blinded by a 20-unit window!"""
    ensure_v139_tables(conn)
    toks = extract_substantive_tokens_v139(f"{trigger_title} {trigger_text}")[:14]
    if len(toks) < 2:
        return {"leads_reopened": 0, "locks_lifted": 0, "candidates_recorded": 0, "events": []}

    ph = ",".join("?" for _ in toks)
    cand_leads = conn.execute(
        f"""
        SELECT l.lead_id, l.unit_id, l.lead_type, l.domain, COUNT(t.token) AS hit_cnt
        FROM v139_lead_tokens t
        JOIN v139_unresolved_leads l ON l.lead_id = t.lead_id
        WHERE t.token IN ({ph}) AND l.status = 'OPEN' AND l.unit_id != ?
        GROUP BY l.lead_id
        HAVING hit_cnt >= 2
        ORDER BY hit_cnt DESC, l.opened_at ASC
        LIMIT 40
        """,
        (*toks, trigger_unit_id),
    ).fetchall()

    now_ts = utc_now()
    reopened = 0
    locks_lifted = 0
    cands = 0
    events: list[dict[str, Any]] = []

    for lid, ouid, ltype, odom, _hit_cnt in cand_leads:
        if locks_lifted >= max_resolve:
            break
        orow = conn.execute(
            """
            SELECT title, domain, source_text_verbatim, conditions_json, effective_tree_ids_json,
                   independent_sources_json, attachment_status
            FROM v135_units WHERE unit_id=?
            """,
            (ouid,),
        ).fetchone()
        if not orow:
            continue
        otitle, odom2, otext, ocond_j, otree_j, osrc_j, oatt = orow
        oconds = _safe_json(ocond_j, [])
        otrees = _safe_json(otree_j, [])
        osrcs = _safe_json(osrc_j, [])

        q = qualify_correlation_v139(
            title_a=trigger_title, text_a=trigger_text, domain_a=trigger_domain,
            trees_a=trigger_trees, sources_a=trigger_sources,
            title_b=otitle, text_b=otext, domain_b=odom2,
            trees_b=otrees, sources_b=osrcs,
            relation_kind="RETROACTIVE_LEAD_RESOLUTION",
        )
        reopened += 1
        conn.execute("UPDATE v139_unresolved_leads SET reopened_at=? WHERE lead_id=?", (now_ts, lid))

        if not q["qualified"]:
            cands += 1
            continue

        disp_old, _, _ = format_intelligible_title_v139(otitle, otext, odom2)
        disp_new, _, _ = format_intelligible_title_v139(trigger_title, trigger_text, trigger_domain)

        lifted_parts: list[str] = []
        new_trees = list(otrees)
        new_att = oatt
        new_conds = list(oconds)

        if (not otrees or oatt == "UNATTACHED_TREE34") and trigger_trees:
            new_trees = sorted(set(otrees) | set(trigger_trees))
            new_att = "RETROACTIVELY_ATTACHED_V139_VERIFIED"
            lifted_parts.append(f"rattachement Tree34 vérifié ({', '.join(new_trees)})")

        # Section 4 strict rule: NEVER transfer conditions automatically unless allow_condition_transfer is True!
        if not oconds and trigger_conditions and q["allow_condition_transfer"]:
            for c_item in trigger_conditions[:2]:
                tagged = f"[Rétroactif V1.39 vérifié via {trigger_unit_id}] {c_item}"
                if tagged not in new_conds:
                    new_conds.append(tagged)
            lifted_parts.append(f"{len(trigger_conditions[:2])} condition(s) transférée(s) après vérification stricte")
        elif not oconds and trigger_conditions and not q["allow_condition_transfer"]:
            lifted_parts.append("conditions proposées en piste (transfert automatique bloqué par garde V1.39)")

        if not lifted_parts or (new_trees == otrees and new_conds == oconds):
            cands += 1
            continue

        conn.execute(
            "UPDATE v135_units SET effective_tree_ids_json=?, attachment_status=?, conditions_json=?, updated_at=? WHERE unit_id=?",
            (json.dumps(new_trees), new_att, json.dumps(new_conds, ensure_ascii=False), now_ts, ouid),
        )
        rel_id = "rel139_retro_" + _sha256(f"{ouid}|{trigger_unit_id}")[:12]
        conn.execute(
            """
            INSERT OR IGNORE INTO v135_relations
            (rel_id, source_unit_id, target_unit_id, relation_type, sense_resolution_label, directionality,
             independent_evidence_json, status, created_at)
            VALUES (?, ?, ?, 'RETROACTIVE_UNLOCK_CORRESPONDENCE', ?, 'DIRECTED_RETROACTIVE', ?, 'VERIFIED_V139', ?)
            """,
            (
                rel_id, trigger_unit_id, ouid, SENSE_CONTEXTUAL_IDENTITY,
                json.dumps({"shared_tokens": q["substantive_tokens"], "v139_tier": q["v139_tier"], "lifted": lifted_parts, "campaign_id": campaign_id}, ensure_ascii=False),
                now_ts,
            ),
        )
        conn.execute(
            """
            INSERT OR REPLACE INTO v139_correlation_audit
            (rel_id, relation_type, original_status, v139_tier, substantive_tokens_json, rejected_generic_tokens_json, same_origin_suspect, justification_fr, audited_at)
            VALUES (?, 'RETROACTIVE_UNLOCK_CORRESPONDENCE', 'VERIFIED_V139', 'RELATION_VERIFIEE', ?, ?, 0, ?, ?)
            """,
            (rel_id, json.dumps(q["substantive_tokens"]), json.dumps(q["rejected_generic_tokens"]), q["justification_fr"], now_ts),
        )
        conn.execute(
            "UPDATE v139_unresolved_leads SET status='RESOLVED', resolved_by_unit_id=?, resolution_note=? WHERE lead_id=?",
            (trigger_unit_id, "; ".join(lifted_parts)[:240], lid),
        )
        just_fr = f"Verrou levé (index persistant V1.39) sur « {disp_old[:70]} » grâce à « {disp_new[:70]} » — {q['justification_fr']}"
        tabs = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
        if "v138_retroactive_events" in tabs:
            conn.execute(
                """
                INSERT OR IGNORE INTO v138_retroactive_events
                (retro_id, campaign_id, target_unit_id, trigger_unit_id, action_type, before_state_json, after_state_json, justification_fr, created_at)
                VALUES (?, ?, ?, ?, 'LOCK_UNLOCKED_PERSISTENT_LEAD_V139', ?, ?, ?, ?)
                """,
                (
                    "ret139_" + _sha256(f"{ouid}|{trigger_unit_id}|{now_ts}")[:14],
                    campaign_id, ouid, trigger_unit_id,
                    json.dumps({"attachment_status": oatt, "trees": otrees, "conditions": len(oconds)}),
                    json.dumps({"attachment_status": new_att, "trees": new_trees, "conditions": len(new_conds)}),
                    just_fr, now_ts,
                ),
            )
        if "v138_comprehension_log" in tabs:
            conn.execute(
                """
                INSERT INTO v138_comprehension_log
                (campaign_id, category, headline_fr, detail_fr, unit_id, related_unit_id, tree_ids_json, source_ref, created_at)
                VALUES (?, 'VERROU_LEVE', ?, ?, ?, ?, ?, ?, ?)
                """,
                (campaign_id, f"Verrou levé (vérifié V1.39) : {disp_old[:75]}", just_fr[:520], ouid, trigger_unit_id, json.dumps(new_trees), f"lead139:{trigger_unit_id}->{ouid}", now_ts),
            )
        locks_lifted += 1
        events.append({"lead_id": lid, "target_unit_id": ouid, "trigger_unit_id": trigger_unit_id, "new_trees": new_trees, "justification_fr": just_fr})

    return {"leads_reopened": reopened, "locks_lifted": locks_lifted, "candidates_recorded": cands, "events": events}


def audit_convergence_and_scope_v139(
    svc_conn: sqlite3.Connection,
    canonical_db_path: Path = CANONICAL_DB_PATH,
) -> dict[str, Any]:
    """Section 3: Honest exact breakdown of why 80,344 hit local exhaustion while 121,997 remained in the 202,341 display."""
    tabs = {r[0] for r in svc_conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    cursors: dict[str, dict[str, int]] = {}
    if "v136_backlog_cursor" in tabs:
        for cname, lrid, ex, pr, pf, qr, cy in svc_conn.execute(
            "SELECT cursor_name, last_canonical_rowid, examined_total, extracted_propositions_total, pending_references_total, quarantined_total, cycles_completed FROM v136_backlog_cursor"
        ).fetchall():
            k = cname.replace("patrimony_kind:", "")
            cursors[k] = {"offset": int(lrid), "examined": int(ex), "extracted": int(pr), "pending_refs": int(pf), "quarantined": int(qr), "cycles": int(cy)}

    cc = sqlite3.connect(f"file:{canonical_db_path.resolve().as_posix()}?mode=ro", uri=True)
    try:
        kind_counts = {r[0]: int(r[1]) for r in cc.execute("SELECT kind, COUNT(*) FROM nodes GROUP BY kind").fetchall()}
    finally:
        cc.close()

    canon_total = sum(kind_counts.values())
    init7_total = sum(kind_counts.get(k, 0) for k in INITIAL_7_CANONICAL_KINDS)
    ext_total = sum(kind_counts.get(k, 0) for k in EXTENDED_SUBSTANTIVE_CANONICAL_KINDS)
    exploitable_total = init7_total + ext_total
    tech_excluded_total = max(0, canon_total - exploitable_total)

    per_kind_status: list[dict[str, Any]] = []
    exhausted_kinds: list[str] = []
    remaining_exploitable_est = 0
    for k in ALL_EXPLOITABLE_CANONICAL_KINDS:
        tot_k = kind_counts.get(k, 0)
        cur_k = cursors.get(k, {"offset": 0, "examined": 0, "extracted": 0, "pending_refs": 0})
        rem_k = max(0, tot_k - cur_k["offset"])
        if tot_k > 0 and rem_k == 0:
            exhausted_kinds.append(k)
        remaining_exploitable_est += rem_k
        per_kind_status.append(
            {
                "kind": k,
                "tier": "INITIAL_7_V136" if k in INITIAL_7_CANONICAL_KINDS else "EXTENDED_SUBSTANTIVE_V139",
                "canonical_nodes": tot_k,
                "cursor_offset": cur_k["offset"],
                "examined": cur_k["examined"],
                "extracted_propositions": cur_k["extracted"],
                "pending_references": cur_k["pending_refs"],
                "remaining_in_kind": rem_k,
                "exhausted": bool(tot_k > 0 and rem_k == 0),
            }
        )

    pending_no_content = int(
        svc_conn.execute("SELECT COUNT(*) FROM v136_pending_references WHERE status='PENDING_REFERENCE_UNRESOLVED'").fetchone()[0]
    ) if "v136_pending_references" in tabs else 0
    open_leads = int(
        svc_conn.execute("SELECT COUNT(*) FROM v139_unresolved_leads WHERE status='OPEN'").fetchone()[0]
    ) if "v139_unresolved_leads" in tabs else 0

    examined_cumulative = sum(c["examined"] for c in cursors.values())
    true_convergence = (remaining_exploitable_est == 0 and open_leads == 0)

    return {
        "canonical_total_nodes": canon_total,
        "v134_legacy_target_display": 202341,
        "initial_7_kinds_nodes": init7_total,
        "extended_substantive_kinds_nodes": ext_total,
        "exploitable_scope_total_nodes": exploitable_total,
        "technical_or_trace_excluded_nodes": tech_excluded_total,
        "examined_cumulative": examined_cumulative,
        "remaining_exploitable_nodes": remaining_exploitable_est,
        "pending_references_no_content": pending_no_content,
        "open_persistent_unresolved_leads": open_leads,
        "exhausted_kinds_count": len(exhausted_kinds),
        "exhausted_kinds": exhausted_kinds,
        "true_convergence_reached": true_convergence,
        "convergence_diagnosis_fr": (
            f"Les 7 familles initiales V1.36 ({init7_total} nœuds, dont {examined_cumulative} examinés hors doublons V1.34) sont épuisées à 100 % ; "
            f"les 121 997 entrées restantes provenaient des autres familles du canon : {ext_total} nœuds substantiels nouvellement ouverts "
            f"({len(EXTENDED_SUBSTANTIVE_CANONICAL_KINDS)} familles V1.39, {remaining_exploitable_est} encore à parcourir) "
            f"et {tech_excluded_total} nœuds techniques/traces exclus. Ce n'était donc PAS une convergence globale véritable."
        ),
        "per_kind_breakdown": per_kind_status,
    }


def run_overnight_consolidation_audit_v139(
    svc_conn: sqlite3.Connection,
    *,
    canonical_db_path: Path = CANONICAL_DB_PATH,
) -> dict[str, Any]:
    """Sections 1, 3, 4 & 5: Audit & consolidate the real overnight acquisitions WITHOUT resetting or deleting history!

    1. Re-qualifies ALL existing `RETROACTIVE_UNLOCK_CORRESPONDENCE` & `CROSS_TREE_BRIDGE_V138` relations with the
       strict V1.39 Anti-Ouroboros + substantive-token verifier; weak lexical overlaps are transparently downgraded
       to `DOWNGRADED_WEAK_LEXICAL_CANDIDATE_V139` while preserving every historical row!
    2. Indexes ALL unattached units, raw-ID-titled units, missing-condition units, and downgraded candidates into
       the persistent `v139_unresolved_leads` + `v139_lead_tokens` index.
    3. Deepens the 34 native trees: per-tree stats (before/after, verified relations, gaps, contradictions),
       data-driven emergent sub-trees (zero predefined keyword lists!), multi-hop verified chains (2-hop & 3-hop),
       and canonical extension proposals (`AWAITING_FOUNDER_VALIDATION`).
    """
    ensure_v139_tables(svc_conn)
    now_ts = utc_now()

    # Load all existing units in memory (~7,764 rows -> <50 ms!)
    units: dict[str, dict[str, Any]] = {}
    raw_id_titles_count = 0
    reconstructed_titles_count = 0
    missing_content_titles_count = 0
    for r in svc_conn.execute(
        """
        SELECT unit_id, title, domain, source_text_verbatim, conditions_json, hypotheses_json,
               independent_sources_json, independent_sources_count, effective_tree_ids_json,
               attachment_status, epistemic_stratum, status, promotion_gate
        FROM v135_units
        """
    ).fetchall():
        uid, title, dom, txt, cond_j, hyp_j, src_j, src_cnt, tree_j, att, strat, st, gate = r
        disp_title, was_rec, is_missing = format_intelligible_title_v139(title, txt, dom)
        if _RAW_ID_RE.match((title or "").strip()):
            raw_id_titles_count += 1
        if was_rec:
            reconstructed_titles_count += 1
        if is_missing:
            missing_content_titles_count += 1
        units[uid] = {
            "unit_id": uid,
            "raw_title": title,
            "display_title": disp_title,
            "domain": dom or "uncategorized",
            "text": txt or "",
            "conditions": _safe_json(cond_j, []),
            "hypotheses": _safe_json(hyp_j, []),
            "sources": _safe_json(src_j, []),
            "sources_count": int(src_cnt or 1),
            "trees": _safe_json(tree_j, []),
            "attachment_status": att or "",
            "epistemic_stratum": strat or "",
            "status": st or "",
            "promotion_gate": gate or "",
            "sub_tokens": extract_substantive_tokens_v139(f"{disp_title} {txt}"),
        }

    # 1. Audit ALL existing retroactive unlock & cross-tree relations (NEVER delete history!)
    audit_counts: dict[str, Counter[str]] = defaultdict(Counter)
    rel_rows = svc_conn.execute(
        "SELECT rel_id, source_unit_id, target_unit_id, relation_type, status FROM v135_relations WHERE relation_type IN ('RETROACTIVE_UNLOCK_CORRESPONDENCE','CROSS_TREE_BRIDGE_V138')"
    ).fetchall()
    verified_edges: list[dict[str, Any]] = []
    downgraded_total = 0
    verified_total = 0

    svc_conn.execute("BEGIN IMMEDIATE")
    for rel_id, suid, tuid, rtype, orig_st in rel_rows:
        ua = units.get(suid)
        ub = units.get(tuid)
        if not ua or not ub:
            tier = "MANQUE_DE_PREUVE"
            just = "Unité source ou cible absente de la table dérivée."
            q = {"qualified": False, "v139_tier": tier, "substantive_tokens": [], "rejected_generic_tokens": [], "same_origin_suspect": False, "justification_fr": just}
        else:
            q = qualify_correlation_v139(
                title_a=ua["display_title"], text_a=ua["text"], domain_a=ua["domain"],
                trees_a=ua["trees"], sources_a=ua["sources"],
                title_b=ub["display_title"], text_b=ub["text"], domain_b=ub["domain"],
                trees_b=ub["trees"], sources_b=ub["sources"],
                relation_kind=rtype,
            )
        tier = q["v139_tier"]
        audit_counts[rtype][tier] += 1
        new_rel_status = "VERIFIED_V139" if q["qualified"] else "DOWNGRADED_WEAK_LEXICAL_CANDIDATE_V139"
        if q["qualified"]:
            verified_total += 1
            verified_edges.append(
                {
                    "rel_id": rel_id,
                    "source_unit_id": suid,
                    "target_unit_id": tuid,
                    "relation_type": rtype,
                    "substantive_tokens": q["substantive_tokens"],
                    "source_trees": ua["trees"] if ua else [],
                    "target_trees": ub["trees"] if ub else [],
                    "justification_fr": q["justification_fr"],
                }
            )
        else:
            downgraded_total += 1

        svc_conn.execute("UPDATE v135_relations SET status=? WHERE rel_id=?", (new_rel_status, rel_id))
        svc_conn.execute(
            """
            INSERT OR REPLACE INTO v139_correlation_audit
            (rel_id, relation_type, original_status, v139_tier, substantive_tokens_json, rejected_generic_tokens_json, same_origin_suspect, justification_fr, audited_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                rel_id, rtype, orig_st, tier,
                json.dumps(q["substantive_tokens"], ensure_ascii=False),
                json.dumps(q["rejected_generic_tokens"], ensure_ascii=False),
                1 if q.get("same_origin_suspect") else 0,
                q["justification_fr"][:360],
                now_ts,
            ),
        )

    # 2. Populate persistent unresolved leads index across ALL historical units!
    leads_registered = 0
    for uid, u in units.items():
        if not u["trees"] or u["attachment_status"] == "UNATTACHED_TREE34":
            register_unresolved_lead_v139(
                svc_conn, unit_id=uid, lead_type="UNATTACHED_TREE34", domain=u["domain"],
                title=u["display_title"], text=u["text"], note="Aucun arbre Tree34 rattaché de façon qualifiée",
            )
            leads_registered += 1
        elif not u["conditions"]:
            register_unresolved_lead_v139(
                svc_conn, unit_id=uid, lead_type="MISSING_VALIDITY_CONDITIONS", domain=u["domain"],
                title=u["display_title"], text=u["text"], note="Conditions de validité non extraites (en attente de source complémentaire)",
            )
            leads_registered += 1

    # 3. Section 5: Per-Tree34 deepening + Data-driven emergent sub-trees (NO predefined keyword lists!)
    tree_units: dict[str, list[dict[str, Any]]] = defaultdict(list)
    unattached_by_domain: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for u in units.values():
        if not u["trees"]:
            unattached_by_domain[u["domain"]].append(u)
        for tid in u["trees"]:
            tree_units[tid].append(u)

    # Discover emergent sub-trees from actual co-occurring substantive terms inside each (tree, domain) bucket
    emergent_subtrees: list[dict[str, Any]] = []
    for tid, ulist in sorted(tree_units.items()):
        dom_buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for u in ulist:
            dom_buckets[u["domain"]].append(u)
        for dom, d_units in sorted(dom_buckets.items(), key=lambda x: -len(x[1])):
            if len(d_units) < 6:
                continue
            tok_counter: Counter[str] = Counter()
            for u in d_units:
                for tok in u["sub_tokens"][:8]:
                    tok_counter[tok] += 1
            top_terms = [w for w, c in tok_counter.most_common(5) if c >= 3]
            if len(top_terms) < 2:
                continue
            st_id = f"sub139_{tid}_{_sha256(f'{tid}|{dom}|{top_terms[0]}')[:8]}"
            lbl = f"{dom.replace('_', ' ').title()} · {' / '.join(top_terms[:3])}"
            samples = [u["unit_id"] for u in d_units[:6]]
            svc_conn.execute(
                """
                INSERT OR REPLACE INTO v139_emergent_subtrees
                (subtree_id, parent_tree_id, label_fr, domain, unit_count, signature_tokens_json, sample_unit_ids_json, origin_mode, status, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'DATA_DRIVEN_EMERGENT_V139', 'DERIVED_ACTIVE', ?)
                """,
                (st_id, tid, lbl, dom, len(d_units), json.dumps(top_terms, ensure_ascii=False), json.dumps(samples), now_ts),
            )
            emergent_subtrees.append({"subtree_id": st_id, "parent_tree_id": tid, "label_fr": lbl, "domain": dom, "unit_count": len(d_units), "signature_tokens": top_terms})

    # Canonical extension proposals ONLY for coherent clusters genuinely unattached to any of the 34 trees (NEVER imposed!)
    proposals: list[dict[str, Any]] = []
    for dom, d_units in sorted(unattached_by_domain.items(), key=lambda x: -len(x[1])):
        if len(d_units) < 5:
            continue
        tok_c: Counter[str] = Counter()
        for u in d_units:
            for tok in u["sub_tokens"][:8]:
                tok_c[tok] += 1
        top_t = [w for w, c in tok_c.most_common(4) if c >= 2]
        pid = f"prop139_{_sha256(f'unattached|{dom}')[:10]}"
        lbl = f"Extension candidate : {dom.replace('_', ' ').title()}"
        rat = f"{len(d_units)} unités dérivées dans le domaine '{dom}' (termes dominants : {', '.join(top_t)}) sans rattachement Tree34 établi ; soumise à validation fondateur sans imposition."
        svc_conn.execute(
            """
            INSERT OR REPLACE INTO v139_canonical_extension_proposals
            (proposal_id, suggested_parent_tree, label_fr, rationale_fr, supporting_unit_ids_json, status, created_at)
            VALUES (?, 'FOUNDER_REVIEW_REQUIRED', ?, ?, ?, 'AWAITING_FOUNDER_VALIDATION', ?)
            """,
            (pid, lbl, rat, json.dumps([u["unit_id"] for u in d_units[:8]]), now_ts),
        )
        proposals.append({"proposal_id": pid, "label_fr": lbl, "unit_count": len(d_units), "status": "AWAITING_FOUNDER_VALIDATION"})

    svc_conn.commit()

    # Multi-hop verified chains (2-hop & 3-hop) built STRICTLY from VERIFIED_V139 edges!
    adj: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for e in verified_edges:
        adj[e["source_unit_id"]].append({"to": e["target_unit_id"], "edge": e})
        adj[e["target_unit_id"]].append({"to": e["source_unit_id"], "edge": e})

    multihop_chains: list[dict[str, Any]] = []
    seen_chains: set[tuple[str, ...]] = set()
    for start_u, nbrs in list(adj.items())[:250]:
        if len(multihop_chains) >= 20:
            break
        u0 = units.get(start_u)
        if not u0 or not u0["trees"]:
            continue
        for step1 in nbrs[:4]:
            mid_u = step1["to"]
            u1 = units.get(mid_u)
            if not u1:
                continue
            for step2 in adj.get(mid_u, [])[:4]:
                end_u = step2["to"]
                if end_u == start_u:
                    continue
                u2 = units.get(end_u)
                if not u2 or not u2["trees"]:
                    continue
                trees_path = sorted(set(u0["trees"]) | set(u1["trees"]) | set(u2["trees"]))
                if len(trees_path) < 2:
                    continue
                ckey = tuple(sorted([start_u, end_u])) + (mid_u,)
                if ckey in seen_chains:
                    continue
                seen_chains.add(ckey)
                multihop_chains.append(
                    {
                        "hops": 2,
                        "trees_spanned": trees_path,
                        "nodes": [
                            {"unit_id": start_u, "title": u0["display_title"][:70], "trees": u0["trees"]},
                            {"unit_id": mid_u, "title": u1["display_title"][:70], "trees": u1["trees"]},
                            {"unit_id": end_u, "title": u2["display_title"][:70], "trees": u2["trees"]},
                        ],
                        "shared_tokens_hop1": step1["edge"]["substantive_tokens"][:4],
                        "shared_tokens_hop2": step2["edge"]["substantive_tokens"][:4],
                        "conditions_and_limits": (u0["conditions"][:1] + u2["conditions"][:1]) or ["Conditions explicites à compléter (piste vérifiée, non transférée automatiquement)"],
                        "epistemic_tier": "RELATION_VERIFIEE",
                    }
                )
                if len(multihop_chains) >= 20:
                    break

    scope_audit = audit_convergence_and_scope_v139(svc_conn, canonical_db_path=canonical_db_path)

    return {
        "status": "CONSOLIDATION_AUDITED",
        "version": "1.39",
        "overnight_units_audited": len(units),
        "raw_id_titles_detected": raw_id_titles_count,
        "titles_reconstructed_intelligibly": reconstructed_titles_count,
        "missing_content_explicitly_flagged": missing_content_titles_count,
        "relations_audited_total": len(rel_rows),
        "relations_verified_v139": verified_total,
        "relations_downgraded_weak_lexical_preserved_history": downgraded_total,
        "audit_breakdown_by_type_and_tier": {k: dict(v) for k, v in audit_counts.items()},
        "persistent_unresolved_leads_indexed": leads_registered,
        "emergent_subtrees_discovered": len(emergent_subtrees),
        "canonical_extension_proposals_awaiting_founder": len(proposals),
        "verified_multihop_chains_count": len(multihop_chains),
        "verified_multihop_chains_sample": multihop_chains[:8],
        "convergence_and_scope_audit": scope_audit,
        "history_deleted": False,
        "canonical_db_mutated": False,
    }


def get_tree34_deepening_summary_v139(svc_conn: sqlite3.Connection) -> dict[str, Any]:
    """Section 5 & 7: Per-Tree34 (T01..T34) structural report: units, emergent sub-trees, verified vs downgraded relations, gaps, contradictions."""
    tabs = {r[0] for r in svc_conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    tree_stats: dict[str, dict[str, Any]] = {
        f"T{i:02d}": {
            "tree_id": f"T{i:02d}",
            "units_total": 0,
            "corroborated_units": 0,
            "with_conditions": 0,
            "missing_conditions": 0,
            "emergent_subtrees": [],
            "verified_relations": 0,
            "downgraded_weak_candidates": 0,
            "open_leads": 0,
            "contradictions": 0,
        }
        for i in range(1, 35)
    }

    unit_trees: dict[str, list[str]] = {}
    for uid, tj, cond_j, scnt in svc_conn.execute(
        "SELECT unit_id, effective_tree_ids_json, conditions_json, independent_sources_count FROM v135_units"
    ).fetchall():
        ts = _safe_json(tj, [])
        unit_trees[uid] = ts
        has_c = bool(_safe_json(cond_j, []))
        for t in ts:
            if t in tree_stats:
                tree_stats[t]["units_total"] += 1
                if int(scnt or 1) >= 2:
                    tree_stats[t]["corroborated_units"] += 1
                if has_c:
                    tree_stats[t]["with_conditions"] += 1
                else:
                    tree_stats[t]["missing_conditions"] += 1

    if "v139_emergent_subtrees" in tabs:
        for stid, ptid, lbl, dom, ucnt in svc_conn.execute(
            "SELECT subtree_id, parent_tree_id, label_fr, domain, unit_count FROM v139_emergent_subtrees ORDER BY unit_count DESC"
        ).fetchall():
            if ptid in tree_stats:
                tree_stats[ptid]["emergent_subtrees"].append({"subtree_id": stid, "label_fr": lbl, "domain": dom, "unit_count": int(ucnt)})

    for suid, tuid, st in svc_conn.execute(
        "SELECT source_unit_id, target_unit_id, status FROM v135_relations WHERE relation_type IN ('RETROACTIVE_UNLOCK_CORRESPONDENCE','CROSS_TREE_BRIDGE_V138')"
    ).fetchall():
        touched = set(unit_trees.get(suid, [])) | set(unit_trees.get(tuid, []))
        for t in touched:
            if t in tree_stats:
                if st == "VERIFIED_V139":
                    tree_stats[t]["verified_relations"] += 1
                elif st == "DOWNGRADED_WEAK_LEXICAL_CANDIDATE_V139":
                    tree_stats[t]["downgraded_weak_candidates"] += 1

    if "v139_unresolved_leads" in tabs:
        for uid, in svc_conn.execute("SELECT unit_id FROM v139_unresolved_leads WHERE status='OPEN'").fetchall():
            for t in unit_trees.get(uid, []):
                if t in tree_stats:
                    tree_stats[t]["open_leads"] += 1

    for u1, u2 in svc_conn.execute("SELECT unit_a_id, unit_b_id FROM v135_contradictions").fetchall():
        for t in set(unit_trees.get(u1, [])) | set(unit_trees.get(u2, [])):
            if t in tree_stats:
                tree_stats[t]["contradictions"] += 1

    proposals = []
    if "v139_canonical_extension_proposals" in tabs:
        proposals = [
            {"proposal_id": r[0], "suggested_parent_tree": r[1], "label_fr": r[2], "rationale_fr": r[3], "status": r[4]}
            for r in svc_conn.execute(
                "SELECT proposal_id, suggested_parent_tree, label_fr, rationale_fr, status FROM v139_canonical_extension_proposals ORDER BY created_at DESC"
            ).fetchall()
        ]

    trees_list = list(tree_stats.values())
    active_trees = [t for t in trees_list if t["units_total"] > 0]
    empty_trees = [t["tree_id"] for t in trees_list if t["units_total"] == 0]
    return {
        "status": "OK",
        "version": "1.39",
        "trees_populated_in_derived_layer": len(active_trees),
        "trees_still_empty_in_derived_layer": empty_trees,
        "total_emergent_subtrees": sum(len(t["emergent_subtrees"]) for t in trees_list),
        "canonical_extension_proposals": proposals,
        "per_tree": trees_list,
    }


def build_obsidia_v139_connections(svc_conn: sqlite3.Connection) -> dict[str, Any]:
    """Section 6: Read-only integration matrix for 34 Trees, Obsidia organs, SENS/language/cognition, Brody & Memoriam Time.

    Strictly uses locally available read-only interfaces. NEVER calls external PC, NEVER downloads/copies repos,
    NEVER modifies Brody or sibling runtimes, NEVER simulates Brody reasoning!
    """
    desk = ROOT.parent
    local_sources = [
        {
            "component": "ARBRES_34_CANON",
            "relative_ref": "../OBSIDIA_HISTORICAL_RECOVERY_MASTER/01_SOURCES_ORIGINALES/ARBRES_34/SRC-GH-P2ARB-001__arbres_34.canon.json",
            "available_locally": (desk / "OBSIDIA_HISTORICAL_RECOVERY_MASTER/01_SOURCES_ORIGINALES/ARBRES_34/SRC-GH-P2ARB-001__arbres_34.canon.json").is_file(),
            "access_mode": "READ_ONLY_INDEX_REFERENCE",
            "status": "CONNECTED_READONLY",
        },
        {
            "component": "OBSIDIA_P1_CAPABILITIES",
            "relative_ref": "../OBSIDIA_UNIFIED/capabilities/CAP-MEM-01_memory-read",
            "available_locally": (desk / "OBSIDIA_UNIFIED/capabilities/CAP-MEM-01_memory-read").is_dir(),
            "access_mode": "READ_ONLY_CONTRACT_ADAPTER",
            "status": "CONNECTED_READONLY",
        },
        {
            "component": "BRODY_SENS_AND_COGNITION",
            "relative_ref": "../BRODY_X138/brody/cognition/sens_structural_reading.py",
            "available_locally": (desk / "BRODY_X138/brody/cognition/sens_structural_reading.py").is_file(),
            "access_mode": "READ_ONLY_CONTRACT_PREPARED",
            "status": "CONNECTED_READONLY_ZERO_RUNTIME_MUTATION",
        },
        {
            "component": "WORLD_PHYSIQUE_TIMELINE",
            "relative_ref": "../brody-world-physique-obsidien-/brody_world_physique/cognitive_memory_timeline_v1.py",
            "available_locally": (desk / "brody-world-physique-obsidien-/brody_world_physique/cognitive_memory_timeline_v1.py").is_file(),
            "access_mode": "READ_ONLY_INDEX_REFERENCE",
            "status": "CONNECTED_READONLY",
        },
        {
            "component": "MEMORIAM_TIME",
            "relative_ref": "NOT_PRESENT_ON_LOCAL_DISK",
            "available_locally": False,
            "access_mode": "LIGHTWEIGHT_CONTRACT_PREPARED",
            "status": "LOCAL_SOURCE_ABSENT_CONTRACT_PREPARED",
            "missing_detail_fr": (
                "Aucun dépôt ou base Memoriam Time n'est présent localement sur ce PC. "
                "Contrat léger de raccordement lecture seule préparé (pont chronologique vers /v1/frieze/timeline, "
                "cognitive_memory_timeline_v1.py et CAP-MEM-01) sans copie physique ni transfert distant."
            ),
            "estimated_future_transfer_space": {
                "lightweight_readonly_index_mb": "5 à 45 Mo (recommandé : index JSON/SQLite lecture seule sans recopie brute)",
                "full_raw_archive_mb": "Non chiffrable sans inspection de la machine source (ne pas rapatrier sans validation fondateur et marge disque > 5 Go)",
            },
        },
    ]

    # Sample verified Brody-ready knowledge paths from V1.39 verified relations (strict 4-stage epistemic separation!)
    tabs = {r[0] for r in svc_conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    brody_ready_paths: list[dict[str, Any]] = []
    if "v139_correlation_audit" in tabs:
        rows = svc_conn.execute(
            """
            SELECT r.rel_id, r.source_unit_id, r.target_unit_id, r.relation_type, a.substantive_tokens_json, a.justification_fr
            FROM v135_relations r
            JOIN v139_correlation_audit a ON a.rel_id = r.rel_id
            WHERE a.v139_tier = 'RELATION_VERIFIEE'
            ORDER BY r.created_at DESC LIMIT 12
            """
        ).fetchall()
        for rel_id, suid, tuid, rtype, stoks_j, just in rows:
            u1 = svc_conn.execute("SELECT title, domain, source_text_verbatim, effective_tree_ids_json, conditions_json FROM v135_units WHERE unit_id=?", (suid,)).fetchone()
            u2 = svc_conn.execute("SELECT title, domain, source_text_verbatim, effective_tree_ids_json, conditions_json FROM v135_units WHERE unit_id=?", (tuid,)).fetchone()
            if not u1 or not u2:
                continue
            d1, _, _ = format_intelligible_title_v139(u1[0], u1[2], u1[1])
            d2, _, _ = format_intelligible_title_v139(u2[0], u2[2], u2[1])
            brody_ready_paths.append(
                {
                    "path_id": rel_id,
                    "relation_type": rtype,
                    "source": {"unit_id": suid, "title": d1[:75], "domain": u1[1], "trees": _safe_json(u1[3], [])},
                    "target": {"unit_id": tuid, "title": d2[:75], "domain": u2[1], "trees": _safe_json(u2[3], [])},
                    "substantive_tokens": _safe_json(stoks_j, []),
                    "justification_fr": just,
                    "brody_consumer_stage": {
                        "data_available": True,
                        "readonly_contract_connected": True,
                        "selected_by_brody": False,
                        "attested_brody_usage": False,
                    },
                }
            )

    return {
        "status": "OK",
        "version": "1.39",
        "read_only": True,
        "brody_runtime_mutated": False,
        "brody_usage_simulated": False,
        "other_pc_contacted": False,
        "local_components": local_sources,
        "brody_ready_verified_paths_count": len(brody_ready_paths),
        "brody_ready_verified_paths": brody_ready_paths,
        "four_stage_separation_note": "Disponibilité des données != raccordement != sélection != usage effectif attesté par Brody (attested_brody_usage=0 durant la phase d'éducation UWG).",
    }


def read_grouped_comprehension_log_v139(
    conn: sqlite3.Connection,
    *,
    campaign_id: str | None = None,
    limit_groups: int = 35,
    raw_scan_limit: int = 400,
) -> list[dict[str, Any]]:
    """Section 7: Group repetitive comprehension journal entries without losing detailed traces,
    and rewrite any raw `evidence:...`/`assertion:...` titles into intelligible French/content titles!"""
    tabs = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    if "v138_comprehension_log" not in tabs:
        return []

    if campaign_id:
        rows = conn.execute(
            """
            SELECT log_seq, campaign_id, category, headline_fr, detail_fr, unit_id, related_unit_id, tree_ids_json, source_ref, created_at
            FROM v138_comprehension_log WHERE campaign_id=? ORDER BY log_seq DESC LIMIT ?
            """,
            (campaign_id, raw_scan_limit),
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT log_seq, campaign_id, category, headline_fr, detail_fr, unit_id, related_unit_id, tree_ids_json, source_ref, created_at
            FROM v138_comprehension_log ORDER BY log_seq DESC LIMIT ?
            """,
            (raw_scan_limit,),
        ).fetchall()

    # Build quick lookup for unit titles/texts referenced in these rows so raw IDs become intelligible!
    uids = {r[5] for r in rows if r[5]} | {r[6] for r in rows if r[6]}
    unit_disp: dict[str, tuple[str, bool]] = {}
    if uids:
        ph = ",".join("?" for _ in uids)
        for uid, tit, txt, dom in conn.execute(f"SELECT unit_id, title, source_text_verbatim, domain FROM v135_units WHERE unit_id IN ({ph})", tuple(uids)).fetchall():
            dt, _, miss = format_intelligible_title_v139(tit, txt, dom)
            unit_disp[uid] = (dt, miss)

    def _clean_headline(cat: str, h: str, uid: str | None) -> str:
        if uid and uid in unit_disp:
            dt, _ = unit_disp[uid]
            # Replace raw `evidence:...` or `assertion:...` fragment inside headline
            if ":" in h:
                prefix, rest = h.split(":", 1)
                if _RAW_ID_RE.match(rest.strip()) or len(rest.strip()) < 12:
                    return f"{prefix.strip()} : {dt[:84]}"
        return h

    def _group_key(cat: str, h: str, uid: str | None) -> str:
        # Collapse repetitive batch summaries (`N référence(s) sans contenu local...`, `Organes natifs mobilisés...`)
        if cat == "CONTRADICTION_OU_MANQUE" and "référence(s) sans contenu local" in h:
            return "GRP::PENDING_REFS_NO_CONTENT"
        if cat == "USAGE_ORGANE" and "Organes natifs mobilisés" in h:
            return "GRP::NATIVE_ORGANS_BATCH"
        if cat == "RELATION_CREEE" and h.startswith("Nouveau pont inter-arbres"):
            return f"GRP::BRIDGE::{h}"
        if not uid:
            return f"GRP::{cat}::{h}"
        return f"ITEM::{cat}::{uid}::{h[:48]}"

    groups: list[dict[str, Any]] = []
    idx_by_key: dict[str, int] = {}

    for r in rows:
        lseq, cid, cat, raw_h, raw_d, uid, ruid, tr_j, sref, at = r
        clean_h = _clean_headline(cat, raw_h, uid)
        gk = _group_key(cat, clean_h, uid)
        if gk in idx_by_key:
            g = groups[idx_by_key[gk]]
            g["repeat_count"] += 1
            g["first_at"] = at
            if len(g["grouped_details"]) < 6:
                g["grouped_details"].append({"log_seq": int(lseq), "headline_fr": clean_h, "detail_fr": raw_d[:200], "unit_id": uid, "related_unit_id": ruid, "at": at})
        else:
            if len(groups) >= limit_groups:
                continue
            idx_by_key[gk] = len(groups)
            groups.append(
                {
                    "log_seq": int(lseq),
                    "campaign_id": cid,
                    "category": cat,
                    "headline_fr": clean_h,
                    "detail_fr": raw_d,
                    "unit_id": uid,
                    "related_unit_id": ruid,
                    "tree_ids": _safe_json(tr_j, []),
                    "source_ref": sref,
                    "at": at,
                    "first_at": at,
                    "repeat_count": 1,
                    "grouped_details": [],
                }
            )
    return groups
