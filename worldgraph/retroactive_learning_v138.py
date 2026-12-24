"""UWG V1.38 — Cumulative Retroactive Learning Loop, Automatic Lock-Unlocking,
Cross-Tree Bridge Discovery & Human-Readable Clickable Comprehension Journal.

Works strictly inside the EXISTING single autonomous service DB (`v135_autonomous_service.sqlite3`).
Zero second service, zero external AI, zero canonical DB mutation, zero KX108 mutation.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from typing import Any

from .autonomous_sense_graph_v134 import tokenize_content_words
from .contracts import utc_now
from .safe_epistemic_learning_v135 import SENSE_CONTEXTUAL_IDENTITY

COMPREHENSION_CATEGORIES = (
    "NOTION_EXAMINEE",
    "NOUVELLE_CONNAISSANCE",
    "RATTACHEMENT_ARBRE",
    "RELATION_CREEE",
    "RETRO_REEVALUATION",
    "VERROU_LEVE",
    "CONTRADICTION_OU_MANQUE",
    "CORROBORATION",
    "USAGE_ORGANE",
    "CONVERGENCE",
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


def ensure_v138_tables(conn: sqlite3.Connection) -> None:
    """Idempotently create additive V1.38 retroactive & comprehension journal tables in the SAME service DB."""
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS v138_retroactive_events (
            retro_id TEXT PRIMARY KEY,
            campaign_id TEXT,
            target_unit_id TEXT NOT NULL,
            trigger_unit_id TEXT NOT NULL,
            action_type TEXT NOT NULL,
            before_state_json TEXT NOT NULL DEFAULT '{}',
            after_state_json TEXT NOT NULL DEFAULT '{}',
            justification_fr TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_v138_retro_camp ON v138_retroactive_events(campaign_id);
        CREATE INDEX IF NOT EXISTS idx_v138_retro_target ON v138_retroactive_events(target_unit_id);

        CREATE TABLE IF NOT EXISTS v138_comprehension_log (
            log_seq INTEGER PRIMARY KEY AUTOINCREMENT,
            campaign_id TEXT,
            category TEXT NOT NULL,
            headline_fr TEXT NOT NULL,
            detail_fr TEXT NOT NULL,
            unit_id TEXT,
            related_unit_id TEXT,
            tree_ids_json TEXT NOT NULL DEFAULT '[]',
            source_ref TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_v138_clog_camp ON v138_comprehension_log(campaign_id);
        """
    )


def log_comprehension_v138(
    conn: sqlite3.Connection,
    *,
    category: str,
    headline_fr: str,
    detail_fr: str,
    campaign_id: str | None = None,
    unit_id: str | None = None,
    related_unit_id: str | None = None,
    tree_ids: list[str] | None = None,
    source_ref: str = "",
) -> int:
    """Record one human-readable, clickable comprehension event for the live `Apprentissage autonome` journal."""
    cat = category if category in COMPREHENSION_CATEGORIES else "NOTION_EXAMINEE"
    cur = conn.execute(
        """
        INSERT INTO v138_comprehension_log
        (campaign_id, category, headline_fr, detail_fr, unit_id, related_unit_id, tree_ids_json, source_ref, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            campaign_id,
            cat,
            headline_fr[:220],
            detail_fr[:520],
            unit_id,
            related_unit_id,
            json.dumps(list(tree_ids or []), ensure_ascii=False),
            str(source_ref or "")[:140],
            utc_now(),
        ),
    )
    return int(cur.lastrowid or 0)


def read_comprehension_log_v138(
    conn: sqlite3.Connection,
    *,
    campaign_id: str | None = None,
    limit: int = 35,
) -> list[dict[str, Any]]:
    tabs = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    if "v138_comprehension_log" not in tabs:
        return []
    if campaign_id:
        rows = conn.execute(
            """
            SELECT log_seq, campaign_id, category, headline_fr, detail_fr, unit_id, related_unit_id, tree_ids_json, source_ref, created_at
            FROM v138_comprehension_log
            WHERE campaign_id=?
            ORDER BY log_seq DESC LIMIT ?
            """,
            (campaign_id, limit),
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT log_seq, campaign_id, category, headline_fr, detail_fr, unit_id, related_unit_id, tree_ids_json, source_ref, created_at
            FROM v138_comprehension_log
            ORDER BY log_seq DESC LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [
        {
            "log_seq": int(r[0]),
            "campaign_id": r[1],
            "category": r[2],
            "headline_fr": r[3],
            "detail_fr": r[4],
            "unit_id": r[5],
            "related_unit_id": r[6],
            "tree_ids": _safe_json(r[7], []),
            "source_ref": r[8],
            "at": r[9],
        }
        for r in rows
    ]


def run_retroactive_unlock_pass_v138(
    conn: sqlite3.Connection,
    *,
    campaign_id: str | None = None,
    trigger_unit_ids: list[str] | None = None,
    max_unlocks: int = 12,
) -> dict[str, Any]:
    """Section 2: Targeted retroactive re-evaluation using domain & token overlap (NEVER rescans whole corpus!).

    Detects older units whose locks can now be lifted thanks to newly acquired units:
      1. Older unit is `UNATTACHED_TREE34` (missing Tree34 attachment) -> inherits corroborated Tree34
         context from a newly acquired unit sharing domain + >=2 substantive subject tokens!
      2. Older unit lacks explicit `conditions` (`conditions_json == '[]'`) -> inherits contextual
         conditions from a matching newer unit in the same domain, tagged transparently as
         `RETROACTIVE_CONDITION_LINKED`, and creates an explicit typed relation `RETROACTIVE_UNLOCK_CORRESPONDENCE`!
      3. Older `v136_pending_references` (`PENDING_REFERENCE_UNRESOLVED`) matching recent acquisitions ->
         re-admits and links (`RESOLVED_BY_NEW_LOCAL_EVIDENCE`)!
    """
    ensure_v138_tables(conn)
    now_ts = utc_now()

    triggers_map: dict[str, tuple[Any, ...]] = {}
    if trigger_unit_ids:
        ph = ",".join("?" for _ in trigger_unit_ids)
        for row in conn.execute(
            f"""
            SELECT unit_id, title, domain, source_text_verbatim, conditions_json, hypotheses_json,
                   effective_tree_ids_json, independent_sources_json, subject_signature_json
            FROM v135_units
            WHERE unit_id IN ({ph}) AND status IN ('ACTIVE', 'ACTIVE_CONTESTED_HOLD')
            """,
            tuple(trigger_unit_ids),
        ).fetchall():
            triggers_map[row[0]] = row

    # Always include the latest incremental window of recently active units (never rescans whole corpus!)
    for row in conn.execute(
        """
        SELECT unit_id, title, domain, source_text_verbatim, conditions_json, hypotheses_json,
               effective_tree_ids_json, independent_sources_json, subject_signature_json
        FROM v135_units
        WHERE status='ACTIVE'
        ORDER BY updated_at DESC LIMIT 20
        """
    ).fetchall():
        triggers_map.setdefault(row[0], row)
    triggers = list(triggers_map.values())

    if not triggers:
        return {"retro_reevaluated": 0, "locks_lifted": 0, "pending_refs_resolved": 0, "events": []}

    trigger_domains = sorted({r[2] for r in triggers if r[2]})
    if not trigger_domains:
        return {"retro_reevaluated": 0, "locks_lifted": 0, "pending_refs_resolved": 0, "events": []}

    ph_d = ",".join("?" for _ in trigger_domains)
    # Candidate older units that actually have an open lock (UNATTACHED_TREE34 or empty conditions)
    older_locked = conn.execute(
        f"""
        SELECT unit_id, title, domain, source_text_verbatim, conditions_json, hypotheses_json,
               effective_tree_ids_json, attachment_status, promotion_gate, subject_signature_json, created_at
        FROM v135_units
        WHERE domain IN ({ph_d})
          AND status='ACTIVE'
          AND (attachment_status='UNATTACHED_TREE34' OR conditions_json='[]' OR effective_tree_ids_json='[]')
        ORDER BY created_at ASC
        LIMIT 80
        """,
        tuple(trigger_domains),
    ).fetchall()

    # Check already-processed `(target, trigger)` pairs so we NEVER re-trigger the same retroactive pair infinitely!
    done_pairs = {
        (r[0], r[1])
        for r in conn.execute("SELECT target_unit_id, trigger_unit_id FROM v138_retroactive_events").fetchall()
    }

    events_out: list[dict[str, Any]] = []
    locks_lifted = 0
    retro_reevaluated = 0

    for old in older_locked:
        if len(events_out) >= max_unlocks:
            break
        ouid, otitle, odom, otext, ocond_j, ohyp_j, otree_j, oatt, ogate, osubj_j, ocreated = old
        oconds = _safe_json(ocond_j, [])
        otrees = _safe_json(otree_j, [])
        otoks = set(_safe_json(osubj_j, [])) | set(tokenize_content_words(f"{otitle} {otext}"))

        for tr in triggers:
            tuid, ttitle, tdom, ttext, tcond_j, thyp_j, ttree_j, tsrc_j, tsubj_j = tr
            if tuid == ouid or tdom != odom or (ouid, tuid) in done_pairs:
                continue
            tconds = _safe_json(tcond_j, [])
            ttrees = _safe_json(ttree_j, [])
            ttoks = set(_safe_json(tsubj_j, [])) | set(tokenize_content_words(f"{ttitle} {ttext}"))
            shared = sorted(otoks & ttoks)
            if len(shared) < 2:
                continue

            new_trees = list(otrees)
            new_att = oatt
            new_conds = list(oconds)
            lifted_reasons: list[str] = []

            # 1. Lift UNATTACHED_TREE34 lock if the newer unit brings corroborated Tree34 roots!
            if (not otrees or oatt == "UNATTACHED_TREE34") and ttrees:
                new_trees = sorted(set(otrees) | set(ttrees))
                new_att = "RETROACTIVELY_ATTACHED_V138"
                lifted_reasons.append(f"rattachement Tree34 levé ({', '.join(new_trees)})")

            # 2. Lift missing-condition lock if the newer unit brings explicit domain conditions!
            if not oconds and tconds:
                for c_item in tconds[:3]:
                    tagged = f"[Rétroactif V1.38 via {tuid}] {c_item}"
                    if tagged not in new_conds:
                        new_conds.append(tagged)
                lifted_reasons.append(f"{len(tconds[:3])} condition(s) de validité complétée(s)")

            if not lifted_reasons:
                continue

            before_st = {"attachment_status": oatt, "effective_tree_ids": otrees, "conditions_count": len(oconds)}
            after_st = {"attachment_status": new_att, "effective_tree_ids": new_trees, "conditions_count": len(new_conds)}
            just_fr = (
                f"Verrou levé rétroactivement sur « {otitle[:70]} » grâce au nouvel acquis « {ttitle[:70]} » "
                f"(termes communs : {', '.join(shared[:4])}) : {' ; '.join(lifted_reasons)}."
            )

            conn.execute(
                """
                UPDATE v135_units
                SET effective_tree_ids_json=?, attachment_status=?, conditions_json=?, updated_at=?
                WHERE unit_id=?
                """,
                (json.dumps(new_trees), new_att, json.dumps(new_conds, ensure_ascii=False), now_ts, ouid),
            )
            rel_id = "rel138_retro_" + _sha256(f"{ouid}|{tuid}")[:12]
            conn.execute(
                """
                INSERT OR IGNORE INTO v135_relations
                (rel_id, source_unit_id, target_unit_id, relation_type, sense_resolution_label, directionality,
                 independent_evidence_json, status, created_at)
                VALUES (?, ?, ?, 'RETROACTIVE_UNLOCK_CORRESPONDENCE', ?, 'DIRECTED_RETROACTIVE', ?, 'ACTIVE', ?)
                """,
                (
                    rel_id,
                    tuid,
                    ouid,
                    SENSE_CONTEXTUAL_IDENTITY,
                    json.dumps({"shared_tokens": shared[:6], "lifted": lifted_reasons, "campaign_id": campaign_id}, ensure_ascii=False),
                    now_ts,
                ),
            )
            retro_id = "ret138_" + _sha256(f"{ouid}|{tuid}|{now_ts}")[:14]
            conn.execute(
                """
                INSERT OR IGNORE INTO v138_retroactive_events
                (retro_id, campaign_id, target_unit_id, trigger_unit_id, action_type, before_state_json, after_state_json, justification_fr, created_at)
                VALUES (?, ?, ?, ?, 'LOCK_UNLOCKED_BY_NEW_ACQUISITION', ?, ?, ?, ?)
                """,
                (retro_id, campaign_id, ouid, tuid, json.dumps(before_st), json.dumps(after_st), just_fr, now_ts),
            )
            log_comprehension_v138(
                conn,
                category="VERROU_LEVE",
                headline_fr=f"Verrou levé rétroactivement : {otitle[:75]}",
                detail_fr=just_fr,
                campaign_id=campaign_id,
                unit_id=ouid,
                related_unit_id=tuid,
                tree_ids=new_trees,
                source_ref=f"retro:{tuid}->{ouid}",
            )
            done_pairs.add((ouid, tuid))
            locks_lifted += 1
            retro_reevaluated += 1
            events_out.append(
                {
                    "retro_id": retro_id,
                    "target_unit_id": ouid,
                    "trigger_unit_id": tuid,
                    "lifted": lifted_reasons,
                    "new_trees": new_trees,
                    "justification_fr": just_fr,
                }
            )
            break

    # 3. Also retroactively re-check `v136_pending_references` against recent triggers!
    pending_resolved = 0
    tabs = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    if "v136_pending_references" in tabs:
        prefs = conn.execute(
            f"""
            SELECT ref_id, canonical_node_id, title, domain, subject_tokens_json
            FROM v136_pending_references
            WHERE status='PENDING_REFERENCE_UNRESOLVED' AND (domain IN ({ph_d}) OR domain='canonical_patrimony')
            LIMIT 100
            """,
            tuple(trigger_domains),
        ).fetchall()
        for ref_id, cnid, rtitle, rdom, rtoks_j in prefs:
            rtoks = set(_safe_json(rtoks_j, []))
            if len(rtoks) < 2:
                continue
            for tr in triggers:
                tuid, ttitle, tdom, ttext, _, _, ttree_j, _, tsubj_j = tr
                ttoks = set(_safe_json(tsubj_j, [])) | set(tokenize_content_words(f"{ttitle} {ttext}"))
                shared = sorted(rtoks & ttoks)
                if len(shared) >= 2 and (len(shared) / max(1, min(len(rtoks), len(ttoks))) >= 0.45):
                    conn.execute(
                        "UPDATE v136_pending_references SET status='RESOLVED_BY_NEW_LOCAL_EVIDENCE', resolved_by_unit_id=?, updated_at=? WHERE ref_id=?",
                        (tuid, now_ts, ref_id),
                    )
                    rel_id = "rel138_pref_" + _sha256(f"{ref_id}|{tuid}")[:12]
                    conn.execute(
                        """
                        INSERT OR IGNORE INTO v135_relations
                        (rel_id, source_unit_id, target_unit_id, relation_type, sense_resolution_label, directionality, independent_evidence_json, status, created_at)
                        VALUES (?, ?, ?, 'REFERENCE_RESOLVED_RETROACTIVELY', ?, 'DIRECTED_EVIDENCE', ?, 'ACTIVE', ?)
                        """,
                        (rel_id, ref_id, tuid, SENSE_CONTEXTUAL_IDENTITY, json.dumps({"canonical_node_id": cnid, "shared_tokens": shared}), now_ts),
                    )
                    just_p = f"Référence en attente « {rtitle[:65]} » résolue rétroactivement grâce à « {ttitle[:65]} » (termes : {', '.join(shared[:4])})."
                    conn.execute(
                        """
                        INSERT OR IGNORE INTO v138_retroactive_events
                        (retro_id, campaign_id, target_unit_id, trigger_unit_id, action_type, before_state_json, after_state_json, justification_fr, created_at)
                        VALUES (?, ?, ?, ?, 'PENDING_REF_RESOLVED_BY_NEW_ACQUISITION', ?, ?, ?, ?)
                        """,
                        ("ret138_p_" + _sha256(f"{ref_id}|{tuid}")[:12], campaign_id, ref_id, tuid, '{"status":"PENDING_REFERENCE_UNRESOLVED"}', '{"status":"RESOLVED_BY_NEW_LOCAL_EVIDENCE"}', just_p, now_ts),
                    )
                    log_comprehension_v138(
                        conn,
                        category="RETRO_REEVALUATION",
                        headline_fr=f"Référence en attente résolue : {rtitle[:70]}",
                        detail_fr=just_p,
                        campaign_id=campaign_id,
                        unit_id=tuid,
                        tree_ids=_safe_json(ttree_j, []),
                        source_ref=f"pending_ref:{cnid}",
                    )
                    pending_resolved += 1
                    locks_lifted += 1
                    retro_reevaluated += 1
                    break

    return {
        "retro_reevaluated": retro_reevaluated,
        "locks_lifted": locks_lifted,
        "pending_refs_resolved": pending_resolved,
        "events": events_out,
    }


def discover_cross_tree_bridges_v138(
    conn: sqlite3.Connection,
    *,
    campaign_id: str | None = None,
    max_bridges: int = 6,
) -> dict[str, Any]:
    """Section 2: Discover justified cross-tree bridges between recently acquired units across distinct Tree34 roots
    with independent sources (Anti-Ouroboros: never links two units from the same source!)."""
    ensure_v138_tables(conn)
    now_ts = utc_now()
    recent = conn.execute(
        """
        SELECT unit_id, title, domain, effective_tree_ids_json, independent_sources_json, subject_signature_json
        FROM v135_units
        WHERE status='ACTIVE' AND effective_tree_ids_json != '[]'
        ORDER BY created_at DESC LIMIT 35
        """
    ).fetchall()
    existing_rels = {
        (r[0], r[1])
        for r in conn.execute("SELECT source_unit_id, target_unit_id FROM v135_relations WHERE relation_type='CROSS_TREE_BRIDGE_V138'").fetchall()
    }
    created: list[dict[str, Any]] = []
    for i in range(len(recent)):
        if len(created) >= max_bridges:
            break
        u1, t1, d1, tr1_j, s1_j, tok1_j = recent[i]
        tr1 = set(_safe_json(tr1_j, []))
        s1 = set(_safe_json(s1_j, []))
        tok1 = set(_safe_json(tok1_j, []))
        if not tr1 or len(tok1) < 2:
            continue
        for j in range(i + 1, len(recent)):
            if len(created) >= max_bridges:
                break
            u2, t2, d2, tr2_j, s2_j, tok2_j = recent[j]
            if (u1, u2) in existing_rels or (u2, u1) in existing_rels:
                continue
            tr2 = set(_safe_json(tr2_j, []))
            s2 = set(_safe_json(s2_j, []))
            # Anti-Ouroboros: require disjoint source IDs and at least one distinct Tree34 root!
            if not tr2 or tr1 == tr2 or (s1 & s2):
                continue
            tok2 = set(_safe_json(tok2_j, []))
            shared = sorted(tok1 & tok2)
            if len(shared) < 2:
                continue
            rel_id = "rel138_xt_" + _sha256(f"{min(u1, u2)}|{max(u1, u2)}")[:12]
            trees_union = sorted(tr1 | tr2)
            just = f"Pont inter-arbres ({', '.join(sorted(tr1))} <-> {', '.join(sorted(tr2))}) entre « {t1[:55]} » et « {t2[:55]} » via termes communs {shared[:4]} (sources indépendantes)."
            conn.execute(
                """
                INSERT OR IGNORE INTO v135_relations
                (rel_id, source_unit_id, target_unit_id, relation_type, sense_resolution_label, directionality, independent_evidence_json, status, created_at)
                VALUES (?, ?, ?, 'CROSS_TREE_BRIDGE_V138', ?, 'SYMMETRIC_CROSS_TREE', ?, 'ACTIVE', ?)
                """,
                (rel_id, u1, u2, SENSE_CONTEXTUAL_IDENTITY, json.dumps({"shared_tokens": shared[:6], "trees_a": sorted(tr1), "trees_b": sorted(tr2)}, ensure_ascii=False), now_ts),
            )
            log_comprehension_v138(
                conn,
                category="RELATION_CREEE",
                headline_fr=f"Nouveau pont inter-arbres ({', '.join(trees_union[:3])})",
                detail_fr=just,
                campaign_id=campaign_id,
                unit_id=u1,
                related_unit_id=u2,
                tree_ids=trees_union,
                source_ref=rel_id,
            )
            existing_rels.add((u1, u2))
            created.append({"rel_id": rel_id, "source_unit_id": u1, "target_unit_id": u2, "trees": trees_union, "shared_tokens": shared[:4]})
    return {"bridges_created": len(created), "bridges": created}
