"""UWG V1.15 Read-Only Reader for the Derived Tree34 & Quality Recovery Overlay Index.

Never mutates the canonical database or the overlay database (strictly ?mode=ro).
"""
from __future__ import annotations

import json
import sqlite3
import time
from pathlib import Path
from typing import Any

from .interactive_explorer_v112 import (
    EXCLUDED_KINDS,
    _extract_node_view,
    _humanize_edge_label,
)
from .patrimony_audit_tree34_v115 import DEFAULT_OVERLAY_PATH

CATEGORY_COLORS: dict[str, str] = {
    "I": "#38bdf8",    # Fondamentaux
    "II": "#818cf8",   # Cognitifs
    "III": "#34d399",  # Connaissance
    "IV": "#f97316",   # Relationnels & Sociaux
    "V": "#facc15",    # Action & Transformation
    "VI": "#f59e0b",   # Temporels & Mémoriels
    "VII": "#e879f9",  # Méta-Structurels
    "VIII": "#22d3ee", # Obsidia / AGI
}


def _open_overlay_ro(overlay_path: str | Path | None = None) -> sqlite3.Connection | None:
    p = Path(overlay_path) if overlay_path else DEFAULT_OVERLAY_PATH
    if not p.exists():
        return None
    return sqlite3.connect(f"file:{p.resolve().as_posix()}?mode=ro", uri=True)


def get_audit_summary_v115(overlay_path: str | Path | None = None) -> dict[str, Any]:
    """Return the full V1.15 quality audit and per-tree quantitative bilan from the derived overlay."""
    oconn = _open_overlay_ro(overlay_path)
    if oconn is None:
        return {"status": "OVERLAY_NOT_BUILT", "read_only": True, "per_tree_metrics": []}
    try:
        row = oconn.execute("SELECT value FROM audit_meta WHERE key='summary_json'").fetchone()
        if not row:
            return {"status": "OVERLAY_EMPTY", "read_only": True, "per_tree_metrics": []}
        data = json.loads(row[0])
        data["status"] = "OK"
        return data
    finally:
        oconn.close()


def get_node_overlay_enrichment_v115(
    node_id: str,
    overlay_path: str | Path | None = None,
) -> dict[str, Any]:
    """Return recovered title/definition (if genuinely recovered) and Tree34 multi-attachments for a node."""
    oconn = _open_overlay_ro(overlay_path)
    if oconn is None:
        return {"recovery": None, "tree34_attachments": [], "tree34_status": "UNCLASSIFIED"}
    try:
        rrow = oconn.execute(
            "SELECT original_status, original_title, recovered_title, recovered_definition, recovery_source_node_id, recovery_method FROM label_recovery WHERE node_id=?",
            (node_id,),
        ).fetchone()
        recovery = None
        if rrow:
            recovery = {
                "original_status": rrow[0],
                "original_title": rrow[1],
                "recovered_title": rrow[2] or None,
                "recovered_definition": rrow[3] or None,
                "recovery_source_node_id": rrow[4] or None,
                "recovery_method": rrow[5],
            }
        arows = oconn.execute(
            """
            SELECT a.tree_id, a.tree_code, a.tree_node_id, m.tree_name, m.category_id, m.category_name, a.attachment_status, a.evidence_basis
            FROM tree34_attachments a
            LEFT JOIN tree34_metrics m ON m.tree_id = a.tree_id
            WHERE a.node_id=?
            ORDER BY CASE a.attachment_status WHEN 'ESTABLISHED' THEN 0 ELSE 1 END, a.tree_id ASC
            """,
            (node_id,),
        ).fetchall()
        atts = [
            {
                "tree_id": int(r[0]),
                "tree_code": r[1],
                "tree_node_id": r[2],
                "tree_name": r[3] or r[1],
                "category_id": r[4] or "",
                "category_name": r[5] or "",
                "color": CATEGORY_COLORS.get(r[4] or "", "#38bdf8"),
                "status": r[6],
                "evidence_basis": r[7],
            }
            for r in arows
        ]
        if any(a["status"] == "ESTABLISHED" for a in atts):
            overall = "ESTABLISHED"
        elif atts:
            overall = "CANDIDATE"
        else:
            overall = "UNCLASSIFIED"
        return {"recovery": recovery, "tree34_attachments": atts, "tree34_status": overall}
    finally:
        oconn.close()


def get_tree34_root_view_v115(
    conn: sqlite3.Connection,
    *,
    overlay_path: str | Path | None = None,
    min_bridge_weight: int = 50,
) -> dict[str, Any]:
    """Return the Tree34 structural root map: all 34 trees (8 categories), quantitative bilan & top inter-tree bridges."""
    t0 = time.perf_counter()
    summary = get_audit_summary_v115(overlay_path)
    oconn = _open_overlay_ro(overlay_path)
    bridges: list[dict[str, Any]] = []
    trees_out: list[dict[str, Any]] = []

    if oconn is not None and summary.get("status") == "OK":
        try:
            for m in summary.get("per_tree_metrics", []):
                item = dict(m)
                item["color"] = CATEGORY_COLORS.get(m.get("category_id", ""), "#38bdf8")
                trees_out.append(item)
            brows = oconn.execute(
                """
                SELECT source_tree_id, target_tree_id, shared_nodes_count, direct_edges_count, sample_bridge_nodes
                FROM tree34_inter_bridges
                WHERE (shared_nodes_count + direct_edges_count) >= ?
                ORDER BY (shared_nodes_count + direct_edges_count) DESC
                LIMIT 85
                """,
                (min_bridge_weight,),
            ).fetchall()
            for a, b, shared, dedges, samples_raw in brows:
                bridges.append(
                    {
                        "source_tree_id": int(a),
                        "target_tree_id": int(b),
                        "source_code": f"T{int(a):02d}",
                        "target_code": f"T{int(b):02d}",
                        "shared_nodes_count": int(shared),
                        "direct_edges_count": int(dedges),
                        "weight": int(shared) + int(dedges),
                        "sample_bridge_nodes": json.loads(samples_raw) if samples_raw else [],
                    }
                )
        finally:
            oconn.close()
    else:
        # Graceful fallback directly from canonical DB if overlay not yet generated
        trows = conn.execute("SELECT id, payload FROM nodes WHERE kind='taxonomy_tree'").fetchall()
        for tid, raw in trows:
            p = json.loads(raw) if raw else {}
            tnum = int(p["tree_id"]) if str(p.get("tree_id", "")).isdigit() else 0
            if tnum <= 0:
                continue
            trees_out.append(
                {
                    "tree_id": tnum,
                    "tree_code": f"T{tnum:02d}",
                    "tree_node_id": tid,
                    "tree_name": str(p.get("name") or p.get("label") or tid),
                    "category_id": str(p.get("category_id") or ""),
                    "category_name": str(p.get("category_name") or ""),
                    "color": CATEGORY_COLORS.get(str(p.get("category_id") or ""), "#38bdf8"),
                    "established_count": 1,
                    "candidate_count": 0,
                    "total_attached": 1,
                    "correctly_identified_count": 1,
                    "unidentified_title_count": 0,
                    "missing_definition_count": 0,
                    "inter_tree_connections_count": 0,
                }
            )
        trees_out.sort(key=lambda x: x["tree_id"])

    # Group into 8 canonical categories
    cats_map: dict[str, dict[str, Any]] = {}
    for tr in trees_out:
        cid = tr["category_id"] or "0"
        if cid not in cats_map:
            cats_map[cid] = {
                "category_id": cid,
                "category_name": tr["category_name"],
                "color": tr["color"],
                "trees": [],
            }
        cats_map[cid]["trees"].append(tr)
    categories = sorted(cats_map.values(), key=lambda c: c["category_id"])

    return {
        "status": "OK",
        "version": "1.15",
        "read_only": True,
        "overlay_active": summary.get("status") == "OK",
        "compute_ms": round((time.perf_counter() - t0) * 1000, 2),
        "categories": categories,
        "trees": trees_out,
        "inter_tree_bridges": bridges,
        "tree34_organization": summary.get("tree34_organization", {}),
        "quality_audit_totals": {
            "total_nodes": summary.get("patrimony_totals", {}).get("total_nodes"),
            "total_edges": summary.get("patrimony_totals", {}).get("total_edges"),
            "recovered_titles": summary.get("quality_audit", {}).get("total_titles_recovered_without_invention"),
            "remaining_unidentified": summary.get("quality_audit", {}).get("remaining_unidentified_titles"),
            "duplicate_groups": summary.get("quality_audit", {}).get("duplicate_groups_count"),
            "orphan_edges": summary.get("quality_audit", {}).get("orphan_edges_count"),
        },
        "canonical_promotion_status": "PENDING_FOUNDER_APPROVAL",
    }


def get_tree34_branch_view_v115(
    conn: sqlite3.Connection,
    *,
    tree_id: int,
    status_filter: str = "ALL",
    limit: int = 26,
    overlay_path: str | Path | None = None,
) -> dict[str, Any]:
    """Return a navigable branch constellation for one canonical Tree34 tree (ESTABLISHED / CANDIDATE / inter-tree bridges)."""
    t0 = time.perf_counter()
    limit = max(8, min(int(limit), 40))
    status_filter = (status_filter or "ALL").upper()
    oconn = _open_overlay_ro(overlay_path)

    if oconn is None:
        return {"status": "OVERLAY_NOT_BUILT", "read_only": True, "nodes": [], "edges": []}

    try:
        mrow = oconn.execute(
            "SELECT tree_id, tree_code, tree_node_id, tree_name, category_id, category_name, established_count, candidate_count, total_attached, correctly_identified_count, unidentified_title_count, inter_tree_connections_count FROM tree34_metrics WHERE tree_id=?",
            (int(tree_id),),
        ).fetchone()
        if not mrow:
            return {"status": "NOT_FOUND", "read_only": True, "nodes": [], "edges": []}

        tree_meta = {
            "tree_id": int(mrow[0]),
            "tree_code": mrow[1],
            "tree_node_id": mrow[2],
            "tree_name": mrow[3],
            "category_id": mrow[4],
            "category_name": mrow[5],
            "color": CATEGORY_COLORS.get(mrow[4] or "", "#38bdf8"),
            "established_count": int(mrow[6]),
            "candidate_count": int(mrow[7]),
            "total_attached": int(mrow[8]),
            "correctly_identified_count": int(mrow[9]),
            "unidentified_title_count": int(mrow[10]),
            "inter_tree_connections_count": int(mrow[11]),
        }

        # Fetch root tree node from canonical DB
        root_id = tree_meta["tree_node_id"]
        root_row = conn.execute("SELECT id, kind, payload FROM nodes WHERE id=?", (root_id,)).fetchone()
        nodes_map: dict[str, dict[str, Any]] = {}
        if root_row:
            rv = _extract_node_view(root_row[0], root_row[1], root_row[2])
            rv["label"] = tree_meta["tree_name"]
            rv["is_center"] = True
            rv["hop"] = 0
            rv["color"] = tree_meta["color"]
            rv["tree34_status"] = "ESTABLISHED"
            rv["evidence_basis"] = "canonical_tree34_root"
            nodes_map[root_id] = rv

        # Select attached nodes: prioritize ESTABLISHED first, then clean identified CANDIDATE nodes (excluding raw numeric year_candidate junk)
        if status_filter in {"ESTABLISHED", "CANDIDATE"}:
            att_rows = oconn.execute(
                """
                SELECT a.node_id, a.attachment_status, a.evidence_basis, lr.original_status, lr.recovered_title, lr.recovered_definition
                FROM tree34_attachments a
                LEFT JOIN label_recovery lr ON lr.node_id = a.node_id
                WHERE a.tree_id = ? AND a.attachment_status = ?
                  AND a.node_id != ?
                  AND (lr.original_status IS NULL OR lr.original_status = 'VALID_TITLE' OR lr.recovered_title != '')
                ORDER BY CASE WHEN a.node_id LIKE 'v10%' OR a.node_id LIKE 'v09%' THEN 0 ELSE 1 END, a.node_id
                LIMIT ?
                """,
                (int(tree_id), status_filter, root_id, limit * 2),
            ).fetchall()
        else:
            att_rows = oconn.execute(
                """
                SELECT a.node_id, a.attachment_status, a.evidence_basis, lr.original_status, lr.recovered_title, lr.recovered_definition
                FROM tree34_attachments a
                LEFT JOIN label_recovery lr ON lr.node_id = a.node_id
                WHERE a.tree_id = ? AND a.node_id != ?
                  AND (lr.original_status IS NULL OR lr.original_status = 'VALID_TITLE' OR lr.recovered_title != '')
                ORDER BY
                  CASE a.attachment_status WHEN 'ESTABLISHED' THEN 0 ELSE 1 END,
                  CASE WHEN a.node_id LIKE 'v10%' OR a.node_id LIKE 'v09%' THEN 0 ELSE 1 END,
                  a.node_id
                LIMIT ?
                """,
                (int(tree_id), root_id, limit * 2),
            ).fetchall()

        edges_list: list[dict[str, Any]] = []
        seen_edges: set[tuple[str, str, str]] = set()

        for nid, att_stat, basis, orig_stat, rec_t, rec_d in att_rows:
            if len(nodes_map) >= limit:
                break
            nrow = conn.execute("SELECT id, kind, payload FROM nodes WHERE id=?", (nid,)).fetchone()
            if not nrow or nrow[1] in EXCLUDED_KINDS:
                continue
            v = _extract_node_view(nrow[0], nrow[1], nrow[2])
            if v["synthetic"]:
                continue
            if rec_t:
                v["label"] = rec_t
                v["title_recovered"] = True
            if rec_d and (not v["summary"] or v["summary"].startswith("Fiche de type ")):
                v["summary"] = rec_d
            v["is_center"] = False
            v["hop"] = 1 if att_stat == "ESTABLISHED" else 2
            v["tree34_status"] = att_stat
            v["evidence_basis"] = basis
            # Attach multi-tree list for this node
            multi = oconn.execute(
                """
                SELECT a.tree_id, a.tree_code, m.tree_name, a.attachment_status
                FROM tree34_attachments a
                LEFT JOIN tree34_metrics m ON m.tree_id = a.tree_id
                WHERE a.node_id = ?
                """,
                (nid,),
            ).fetchall()
            v["tree34_attachments"] = [
                {"tree_id": int(r[0]), "tree_code": r[1], "tree_name": r[2] or r[1], "status": r[3]}
                for r in multi
            ]
            v["is_inter_tree_bridge"] = len(multi) >= 2
            nodes_map[nid] = v

            # Add structural link from tree root to attached member (explicitly typed ESTABLISHED vs CANDIDATE!)
            ekey = (root_id, nid, f"TREE34_{att_stat}")
            if root_id in nodes_map and ekey not in seen_edges:
                seen_edges.add(ekey)
                edges_list.append(
                    {
                        "id": f"t34_{tree_id}_{nid}",
                        "source": root_id,
                        "target": nid,
                        "label_fr": "lien établi (base canonique)" if att_stat == "ESTABLISHED" else f"candidat ({basis.replace('_', ' ')})",
                        "raw_predicate": f"TREE34_{att_stat}",
                        "attachment_status": att_stat,
                        "cross_domain": len(multi) >= 2 or v["domain"] != "taxonomy",
                        "cross_tree": len(multi) >= 2,
                    }
                )

        # Also overlay REAL SQLite edges between the loaded nodes (never invented!)
        loaded_ids = list(nodes_map.keys())
        if len(loaded_ids) > 1:
            ph = ",".join("?" for _ in loaded_ids)
            real_erows = conn.execute(
                f"SELECT id, source, predicate, target, payload FROM edges WHERE source IN ({ph}) AND target IN ({ph}) LIMIT 80",
                (*loaded_ids, *loaded_ids),
            ).fetchall()
            for eid, src, pred, tgt, epayload in real_erows:
                if src == tgt:
                    continue
                ekey = (src, tgt, pred)
                if ekey not in seen_edges:
                    seen_edges.add(ekey)
                    edges_list.append(
                        {
                            "id": eid,
                            "source": src,
                            "target": tgt,
                            "label_fr": _humanize_edge_label(pred, epayload),
                            "raw_predicate": pred,
                            "attachment_status": "REAL_SQLITE_EDGE",
                            "cross_domain": nodes_map[src]["domain"] != nodes_map[tgt]["domain"],
                            "cross_tree": True,
                        }
                    )

        # Connected neighbor trees from tree34_inter_bridges
        nb_rows = oconn.execute(
            """
            SELECT CASE WHEN source_tree_id=? THEN target_tree_id ELSE source_tree_id END AS other_tid,
                   shared_nodes_count, direct_edges_count
            FROM tree34_inter_bridges
            WHERE source_tree_id=? OR target_tree_id=?
            ORDER BY (shared_nodes_count + direct_edges_count) DESC
            LIMIT 10
            """,
            (int(tree_id), int(tree_id), int(tree_id)),
        ).fetchall()
        connected_trees = []
        for other_tid, shared, dedges in nb_rows:
            ot = oconn.execute(
                "SELECT tree_code, tree_name, category_id FROM tree34_metrics WHERE tree_id=?", (int(other_tid),)
            ).fetchone()
            if ot:
                connected_trees.append(
                    {
                        "tree_id": int(other_tid),
                        "tree_code": ot[0],
                        "tree_name": ot[1],
                        "color": CATEGORY_COLORS.get(ot[2] or "", "#38bdf8"),
                        "shared_nodes_count": int(shared),
                        "direct_edges_count": int(dedges),
                    }
                )
    finally:
        oconn.close()

    dom_counts: dict[str, dict[str, Any]] = {}
    for v in nodes_map.values():
        dk = v["domain"]
        if dk not in dom_counts:
            dom_counts[dk] = {"domain": dk, "label_fr": v["domain_fr"], "color": v["color"], "count": 0}
        dom_counts[dk]["count"] += 1

    return {
        "status": "OK",
        "version": "1.15",
        "read_only": True,
        "tree": tree_meta,
        "status_filter": status_filter,
        "total_ms": round((time.perf_counter() - t0) * 1000, 2),
        "center_id": root_id,
        "nodes": list(nodes_map.values()),
        "edges": edges_list,
        "connected_trees": connected_trees,
        "domains_connected": sorted(dom_counts.values(), key=lambda d: (-d["count"], d["label_fr"])),
        "cross_domain_edges_count": sum(1 for e in edges_list if e["cross_domain"]),
    }
