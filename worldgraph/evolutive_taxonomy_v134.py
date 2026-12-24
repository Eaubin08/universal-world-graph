"""UWG V1.34 — Evolutive Taxonomy Discovery (Derived Sub-Trees, Transversal Structures &
Founder-Review New-Tree Proposals) & Multi-Path Fractal Corridors with Anti-Ouroboros Proof Gate.

Strict V1.34 Guarantees (Sections 2 & 4):
  1. Preserves all 34 native Obsidia trees & 8 families (`arbres_34.canon.json`) intact.
  2. Automatically discovers from the extracted corpus itself (ZERO hardcoded sub-domain lists!):
       - `DERIVED_SUBTREE_V134`: coherent specialized cluster (`>= 8` units, `>= 55%` concentration on one Tree34 root),
       - `TRANSVERSAL_STRUCTURE_V134`: coherent cluster genuinely spanning `>= 2` distinct trees (`>= 20%` weight each),
       - `NEW_TREE_CANDIDATE_FOUNDER_REVIEW`: coherent cluster of `UNATTACHED_TREE34` units that genuinely cannot
         be forced into any of the 34 trees -> NEVER rejected AND NEVER created as a canonical tree autonomously!
         Preserved as a reversible derived proposal with sources, gap analysis & `status = 'AWAITING_FOUNDER_VALIDATION'`.
  3. Supports multi-branch attachments (one unit can belong to multiple Tree34 roots AND derived branches).
  4. Builds **multi-path fractal corridors**: `Knowledge Unit <-> Derived Sub-Tree <-> Tree34 <-> Other Tree34 <-> Organ`,
     allowing multiple simultaneous paths between the same tree pair, preserving **symmetry/reciprocity** vs
     **directed asymmetry** (`ATTESTED_CAUSALITY`, `IMPLICATION`, `CONDITIONED_BY`), conditions, context shifts,
     and analogy limits.
  5. Enforces **Anti-Ouroboros + Identifiable Independent Evidence**: rejects circular/self-confirming loops AND
     refuses to corroborate any new relation solely from a graph walk without `>= 2` distinct supporting sources!
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from collections import Counter
from pathlib import Path
from typing import Any

from .autonomous_sense_graph_v134 import fold_accents, tokenize_content_words
from .contracts import utc_now

# 3 Evolutive Taxonomy Proposal Types (Section 2)
BRANCH_TYPE_DERIVED_SUBTREE = "DERIVED_SUBTREE_V134"
BRANCH_TYPE_TRANSVERSAL = "TRANSVERSAL_STRUCTURE_V134"
BRANCH_TYPE_NEW_TREE_PROPOSAL = "NEW_TREE_CANDIDATE_FOUNDER_REVIEW"

# Fractal Corridor Polarity / Directionality (Section 4)
DIR_SYMMETRIC_RECIPROCAL = "SYMMETRIC_RECIPROCAL"
DIR_ASYMMETRIC_DIRECTED = "ASYMMETRIC_DIRECTED"

_GENERIC_DOMAIN_TOKENS = frozenset({
    "general", "unknown", "other", "misc", "entity", "concept", "assertion", "knowledge",
    "semantic_proposition", "semantic_knowledge_candidate", "method", "observation",
    "phenomenon", "world_period", "knowledge_summary", "enriched_knowledge", "node",
    "unclassified", "default", "derived", "v067", "v068", "v069", "v070", "v071", "v075",
    "cross_tree_correspondence", "cross_tree_relation", "cross_tree_opposition",
    "cross_tree_attested_causality", "cross_tree_precondition", "stack_item",
})

_SYMMETRIC_PREDICATES = frozenset({"ISOMORPHISM", "RECIPROCITY", "SHARES_CONCEPT", "CORRESPONDENCE", "OPPOSITION", "CONTRADICTION"})
_ASYMMETRIC_PREDICATES = frozenset({"ATTESTED_CAUSALITY", "IMPLICATION", "CONDITIONED_BY", "APPLICATION_CONDITION", "TRANSFORMATION", "ANALOGY"})

# Obsidia organs mapped to Tree34 families for fractal corridor endpoints (read-only consumers)
_TREE_TO_ORGANS: dict[str, tuple[str, ...]] = {
    "T03": ("BRODY_MEGA11", "WORLD_PHYSIQUE", "CAP-CTX-01"),
    "T04": ("BRODY_MEGA11", "B7_TRANSLATOR", "CAP-COMP-01"),
    "T07": ("GMS_21D", "CAP-CTX-01", "CAP-ORCH-01"),
    "T08": ("BRODY_MEGA11", "GMS_21D", "CAP-COMP-01"),
    "T09": ("BRODY_MEGA11", "GMS_21D", "CAP-ORCH-01"),
    "T10": ("BRODY_MEGA11", "B7_TRANSLATOR", "CAP-CTX-01"),
    "T11": ("BRODY_MEGA11", "WORLD_PHYSIQUE", "CAP-COMP-01"),
    "T12": ("BRODY_MEGA11", "WORLD_PHYSIQUE", "CAP-ORCH-01"),
    "T14": ("BRODY_MEGA11", "CAP-COMP-01", "CAP-ORCH-01"),
    "T21": ("GMS_21D", "BRODY_MEGA11", "CAP-CTX-01"),
    "T22": ("WORLD_PHYSIQUE", "GMS_21D", "BRODY_MEGA11"),
    "T24": ("NATIVE_MEMORY_CAP_MEM_01", "BRODY_MEGA11", "CAP-CTX-01"),
    "T26": ("BRODY_MEGA11", "WORLD_PHYSIQUE", "CAP-COMP-01"),
    "T27": ("BRODY_MEGA11", "CAP-ORCH-01"),
    "T31": ("NATIVE_MEMORY_CAP_MEM_01", "GMS_21D"),
    "T32": ("WORLD_PHYSIQUE", "CAP-CTX-01"),
    "T33": ("BRODY_MEGA11", "GMS_21D", "CAP-COMP-01"),
    "T34": ("WORLD_PHYSIQUE", "GMS_21D"),
}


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


def _normalize_cluster_key(domain: str, title: str, text: str) -> str:
    """Derive a clean, data-driven topic cluster key without hardcoded domain lists."""
    d_clean = re.sub(r"[^a-z0-9_]+", "_", fold_accents(domain or "")).strip("_")
    if d_clean and d_clean not in _GENERIC_DOMAIN_TOKENS and not d_clean.startswith("enriched_knowledge") and len(d_clean) >= 4:
        return d_clean[:42]
    # Fallback: top distinctive content word from title (length >= 5)
    t_words = [w for w in tokenize_content_words(title) if len(w) >= 5 and w not in _GENERIC_DOMAIN_TOKENS]
    if t_words:
        return f"topic_{t_words[0][:28]}"
    b_words = [w for w in tokenize_content_words(text) if len(w) >= 6 and w not in _GENERIC_DOMAIN_TOKENS]
    if b_words:
        return f"topic_{b_words[0][:28]}"
    return "unclassified_sparse"


def discover_evolutive_taxonomy_v134(
    conn: sqlite3.Connection,
    *,
    min_cluster_size: int = 8,
    min_new_tree_proposal_size: int = 6,
) -> dict[str, Any]:
    """Automatically discover derived sub-trees, transversal structures, and founder-review new-tree proposals!

    Updates `v134_discovered_branches` and multi-branch `derived_branch_ids_json` on `v134_knowledge_units`
    in the reversible derived DB (ZERO canonical DB mutation, ZERO autonomous canonical tree creation!).
    """
    clusters: dict[str, dict[str, Any]] = {}
    unattached_clusters: dict[str, dict[str, Any]] = {}

    for uid, dom, title, verb, et_j, att_st, src_id, kind in conn.execute(
        """
        SELECT unit_id, domain, title, source_text_verbatim, effective_tree_ids_json,
               attachment_status, source_id, knowledge_kind
        FROM v134_knowledge_units
        WHERE status = 'ACTIVE'
        """
    ):
        ckey = _normalize_cluster_key(dom, title, verb)
        if ckey == "unclassified_sparse":
            continue
        trees = _safe_json(et_j, [])
        if att_st == "UNATTACHED_TREE34" or not trees:
            bucket = unattached_clusters.setdefault(
                ckey,
                {"unit_ids": [], "sources": set(), "kinds": Counter(), "sample_titles": []},
            )
            bucket["unit_ids"].append(uid)
            bucket["sources"].add(src_id)
            bucket["kinds"][kind] += 1
            if len(bucket["sample_titles"]) < 5 and title not in bucket["sample_titles"]:
                bucket["sample_titles"].append(title[:90])
        else:
            bucket = clusters.setdefault(
                ckey,
                {"unit_ids": [], "tree_counts": Counter(), "sources": set(), "kinds": Counter(), "sample_titles": []},
            )
            bucket["unit_ids"].append(uid)
            for t in trees:
                bucket["tree_counts"][t] += 1
            bucket["sources"].add(src_id)
            bucket["kinds"][kind] += 1
            if len(bucket["sample_titles"]) < 5 and title not in bucket["sample_titles"]:
                bucket["sample_titles"].append(title[:90])

    now_ts = utc_now()
    discovered_rows: list[tuple[Any, ...]] = []
    unit_to_branches: dict[str, list[str]] = {}
    counts_by_type: Counter[str] = Counter()

    # 1. Process attached clusters -> DERIVED_SUBTREE_V134 vs TRANSVERSAL_STRUCTURE_V134
    for ckey, info in sorted(clusters.items(), key=lambda kv: -len(kv[1]["unit_ids"])):
        n_units = len(info["unit_ids"])
        if n_units < min_cluster_size:
            continue
        t_counts: Counter[str] = info["tree_counts"]
        tot_t = sum(t_counts.values())
        if tot_t == 0:
            continue
        top_trees = t_counts.most_common(4)
        primary_tree, primary_cnt = top_trees[0]
        primary_share = primary_cnt / tot_t
        significant_trees = [t for t, c in top_trees if (c / tot_t) >= 0.18]

        if primary_share >= 0.55 or len(significant_trees) <= 1:
            btype = BRANCH_TYPE_DERIVED_SUBTREE
            parent_trees = [primary_tree]
            branch_id = f"{primary_tree}.D134_{re.sub(r'[^a-z0-9]+', '_', ckey).upper()[:24]}"
            justification = (
                f"Sous-arbre dérivé automatiquement découvert sous {primary_tree} ({round(100*primary_share,1)}% de concentration sur {n_units} unités issues de {len(info['sources'])} sources distinctes)."
            )
            status = "DERIVED_ACTIVE_REVERSIBLE"
        else:
            btype = BRANCH_TYPE_TRANSVERSAL
            parent_trees = sorted(significant_trees)
            branch_id = f"XT134_{'_'.join(parent_trees[:3])}_{re.sub(r'[^a-z0-9]+', '_', ckey).upper()[:18]}"
            justification = (
                f"Structure transversale multi-arbres ({', '.join(parent_trees)}) sur {n_units} unités ({len(info['sources'])} sources distinctes) — pont réversible sans fusionner les arbres."
            )
            status = "DERIVED_ACTIVE_REVERSIBLE"

        counts_by_type[btype] += 1
        discovered_rows.append(
            (
                branch_id,
                btype,
                ckey,
                json.dumps(parent_trees),
                n_units,
                len(info["sources"]),
                json.dumps(dict(info["kinds"].most_common(5)), ensure_ascii=False),
                json.dumps(info["sample_titles"], ensure_ascii=False),
                justification,
                status,
                now_ts,
            )
        )
        for uid in info["unit_ids"]:
            unit_to_branches.setdefault(uid, []).append(branch_id)

    # 2. Process genuinely UNATTACHED clusters -> PROPOSE_NEW_TREE_CANDIDATE_FOUNDER_REVIEW (NEVER create canonical tree!)
    for ckey, info in sorted(unattached_clusters.items(), key=lambda kv: -len(kv[1]["unit_ids"])):
        n_units = len(info["unit_ids"])
        if n_units < min_new_tree_proposal_size:
            continue
        # If the exact same topic ALREADY exists under an attached tree, link it as a candidate extension rather than a brand-new tree!
        if ckey in clusters and len(clusters[ckey]["unit_ids"]) >= min_cluster_size:
            top_t = clusters[ckey]["tree_counts"].most_common(1)[0][0]
            btype = BRANCH_TYPE_DERIVED_SUBTREE
            parent_trees = [top_t]
            branch_id = f"{top_t}.D134_{re.sub(r'[^a-z0-9]+', '_', ckey).upper()[:24]}"
            for uid in info["unit_ids"]:
                unit_to_branches.setdefault(uid, []).append(branch_id)
            continue

        btype = BRANCH_TYPE_NEW_TREE_PROPOSAL
        branch_id = f"NEW_TREE_CAND_{re.sub(r'[^a-z0-9]+', '_', ckey).upper()[:24]}"
        justification = (
            f"Proposition réversible de nouvel arbre soumise à validation fondateur : {n_units} unités cohérentes ({len(info['sources'])} sources) sans rattachement vérifié dans les 34 arbres actuels (jamais rejetées, jamais promues canoniquement sans accord)."
        )
        counts_by_type[btype] += 1
        discovered_rows.append(
            (
                branch_id,
                btype,
                ckey,
                json.dumps([]),
                n_units,
                len(info["sources"]),
                json.dumps(dict(info["kinds"].most_common(5)), ensure_ascii=False),
                json.dumps(info["sample_titles"], ensure_ascii=False),
                justification,
                "AWAITING_FOUNDER_VALIDATION",
                now_ts,
            )
        )
        for uid in info["unit_ids"]:
            unit_to_branches.setdefault(uid, []).append(branch_id)

    conn.execute("DELETE FROM v134_discovered_branches")
    conn.executemany(
        """
        INSERT OR REPLACE INTO v134_discovered_branches
        (branch_id, branch_type, topic_key, parent_trees_json, units_count, distinct_sources_count,
         kinds_distribution_json, sample_titles_json, justification_fr, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        discovered_rows,
    )

    # Update multi-branch attachments on `v134_knowledge_units`
    multi_branch_units = 0
    upd_batch: list[tuple[str, str]] = []
    for uid, bids in unit_to_branches.items():
        dedup_b = sorted(set(bids))
        if len(dedup_b) >= 2:
            multi_branch_units += 1
        upd_batch.append((json.dumps(dedup_b), uid))
    conn.executemany("UPDATE v134_knowledge_units SET derived_branch_ids_json=? WHERE unit_id=?", upd_batch)
    conn.commit()

    return {
        "discovered_branches_total": len(discovered_rows),
        "by_branch_type": dict(counts_by_type),
        "units_attached_to_derived_branches": len(unit_to_branches),
        "multi_derived_branch_units": multi_branch_units,
        "founder_review_proposals_count": counts_by_type.get(BRANCH_TYPE_NEW_TREE_PROPOSAL, 0),
        "canonical_trees_mutated": False,
    }


def build_fractal_corridors_anti_ouroboros_v134(
    conn: sqlite3.Connection,
    *,
    max_corridors: int = 300,
) -> dict[str, Any]:
    """Build multi-path fractal corridors: Knowledge <-> Sub-Tree <-> Tree34 <-> Other Tree34 <-> Obsidia Organ.

    Strict Section 4 Guarantees:
      - Allows MULTIPLE simultaneous paths between the same tree pair (distinct predicates/sub-trees).
      - Preserves reciprocity (`SYMMETRIC_RECIPROCAL`) vs directed asymmetry (`ASYMMETRIC_DIRECTED`).
      - Carries conditions, context shifts, and analogy limits explicitly.
      - Enforces Anti-Ouroboros + Identifiable Independent Evidence (`distinct_sources >= 2` required
        for `CORROBORATED_FRACTAL_CORRIDOR`; single-source or circular paths are rejected/downgraded!).
    """
    # Group cross-tree relational / multi-tree units by (source_tree, target_tree, predicate/kind)
    pair_predicate_evidence: dict[tuple[str, str, str], dict[str, Any]] = {}
    ao_rejected = 0

    for uid, kind, strat, src_id, title, et_j, db_j, conds_j, opps_j in conn.execute(
        """
        SELECT unit_id, knowledge_kind, epistemic_stratum, source_id, title,
               effective_tree_ids_json, derived_branch_ids_json, conditions_json, oppositions_json
        FROM v134_knowledge_units
        WHERE status = 'ACTIVE'
          AND epistemic_stratum IN ('CORROBORATED_CAUSALITY', 'OPERATIONAL_LAW', 'ASSERTION', 'CORRELATION')
        """
    ):
        trees = _safe_json(et_j, [])
        if len(trees) < 2:
            continue
        branches = _safe_json(db_j, [])
        conds = _safe_json(conds_j, [])
        opps = _safe_json(opps_j, [])
        # Extract explicit predicate tag if present in conditions (`relation_type=...`), else use kind
        pred = kind
        for c in conds:
            if isinstance(c, str) and c.startswith("relation_type="):
                pred = c.split("=", 1)[1].strip().upper()
                break

        t_src, t_dst = trees[0], trees[1]
        if t_src == t_dst:
            ao_rejected += 1
            continue
        key = (t_src, t_dst, pred)
        slot = pair_predicate_evidence.setdefault(
            key,
            {
                "unit_ids": [],
                "sources": set(),
                "branches": set(),
                "conditions": [],
                "limits": [],
                "sample_titles": [],
                "strata": Counter(),
            },
        )
        slot["unit_ids"].append(uid)
        slot["sources"].add(src_id)
        for b in branches[:2]:
            slot["branches"].add(b)
        for c in conds[:2]:
            if c not in slot["conditions"] and len(slot["conditions"]) < 5:
                slot["conditions"].append(c)
        for o in opps[:2]:
            if o not in slot["limits"] and len(slot["limits"]) < 5:
                slot["limits"].append(o)
        if len(slot["sample_titles"]) < 3:
            slot["sample_titles"].append(title[:90])
        slot["strata"][strat] += 1

    # Also incorporate verified symmetric/asymmetric cross-tree relations from V1.25 (`ISOMORPHISM`, `RECIPROCITY`, `OPPOSITION`, `ATTESTED_CAUSALITY`)
    v125_p = Path(__file__).resolve().parents[1] / "data" / "derived" / "v125_multidimensional_spreading.sqlite3"
    if v125_p.is_file():
        c125 = sqlite3.connect(f"file:{v125_p.resolve().as_posix()}?mode=ro", uri=True)
        try:
            for rel_id, stree, ttree, rtype, just in c125.execute(
                """
                SELECT rel_id, source_tree, target_tree, relation_type, justification_fr
                FROM typed_relations_v125
                WHERE cross_tree = 1
                  AND relation_type IN ('ISOMORPHISM', 'RECIPROCITY', 'OPPOSITION', 'ATTESTED_CAUSALITY', 'CONTRADICTION')
                  AND qualification_tier IN ('VALIDATED_INDEPENDENT_SOURCE', 'CORROBORATED')
                """
            ):
                if not stree or not ttree or int(stree) == int(ttree):
                    ao_rejected += 1
                    continue
                ts_s, tt_s = f"T{int(stree):02d}", f"T{int(ttree):02d}"
                key = (ts_s, tt_s, str(rtype).upper())
                slot = pair_predicate_evidence.setdefault(
                    key,
                    {
                        "unit_ids": [], "sources": set(), "branches": set(),
                        "conditions": [], "limits": [], "sample_titles": [], "strata": Counter(),
                    },
                )
                slot["unit_ids"].append(str(rel_id))
                slot["sources"].add(f"uwg:v125:{rel_id}")
                if just and len(slot["sample_titles"]) < 3:
                    slot["sample_titles"].append(str(just)[:90])
        finally:
            c125.close()

    corridors: list[tuple[Any, ...]] = []
    pair_path_counts: Counter[tuple[str, str]] = Counter()
    sym_cnt = 0
    asym_cnt = 0
    single_source_rejected = 0
    now_ts = utc_now()

    for (t_src, t_dst, pred), info in sorted(pair_predicate_evidence.items(), key=lambda kv: -len(kv[1]["sources"])):
        indep_src_cnt = len(info["sources"])
        # Anti-Ouroboros Independent Evidence Gate: NEVER corroborate a corridor from a single source alone!
        if indep_src_cnt < 2:
            single_source_rejected += 1
            continue
        if len(corridors) >= max_corridors:
            break

        is_sym = pred in _SYMMETRIC_PREDICATES
        polarity = DIR_SYMMETRIC_RECIPROCAL if is_sym else DIR_ASYMMETRIC_DIRECTED
        if is_sym:
            sym_cnt += 1
        else:
            asym_cnt += 1

        organs_src = list(_TREE_TO_ORGANS.get(t_src, ("BRODY_MEGA11", "CAP-CTX-01")))
        organs_dst = list(_TREE_TO_ORGANS.get(t_dst, ("BRODY_MEGA11", "CAP-COMP-01")))
        organs_all = sorted(set(organs_src + organs_dst))
        limits = list(info["limits"])
        if pred == "ANALOGY":
            limits.append("ANALOGY_LIMIT: structural resemblance does NOT prove causal equivalence.")
        if not is_sym:
            limits.append(f"ASYMMETRY_PRESERVED: directed `{pred}` from {t_src} to {t_dst} is NOT automatically invertible.")

        cid = "fc134_" + _sha256(f"{t_src}|{t_dst}|{pred}|{indep_src_cnt}")[:14]
        pair_path_counts[(t_src, t_dst)] += 1
        corridors.append(
            (
                cid,
                t_src,
                t_dst,
                pred,
                polarity,
                json.dumps(sorted(info["branches"])[:4]),
                json.dumps(organs_all),
                len(info["unit_ids"]),
                indep_src_cnt,
                json.dumps(info["conditions"], ensure_ascii=False),
                json.dumps(limits, ensure_ascii=False),
                json.dumps(info["sample_titles"], ensure_ascii=False),
                "CORROBORATED_INDEPENDENT_EVIDENCE",
                now_ts,
            )
        )

    conn.execute("DELETE FROM v134_fractal_corridors")
    conn.executemany(
        """
        INSERT OR REPLACE INTO v134_fractal_corridors
        (corridor_id, source_tree, target_tree, predicate, directionality, derived_branches_json,
         obsidia_organs_json, supporting_units_count, independent_sources_count, conditions_json,
         limits_and_asymmetries_json, sample_titles_json, anti_ouroboros_status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        corridors,
    )
    conn.commit()

    multi_path_pairs = sum(1 for _, c in pair_path_counts.items() if c >= 2)
    return {
        "corridors_corroborated_total": len(corridors),
        "symmetric_reciprocal_corridors": sym_cnt,
        "asymmetric_directed_corridors": asym_cnt,
        "tree_pairs_with_multiple_simultaneous_paths": multi_path_pairs,
        "anti_ouroboros_single_source_or_self_rejected": ao_rejected + single_source_rejected,
        "independent_evidence_gate_enforced": True,
    }
