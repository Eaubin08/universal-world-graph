"""UWG V1.08 Read-Only Chronological Frieze Query & Interdependency Chain Traversal."""
from __future__ import annotations

import json
import sqlite3
from collections import deque
from pathlib import Path
from typing import Any

from .generic_exploitation_v097 import _is_synthetic

FRIEZE_KINDS = ("historical_period", "historical_event", "geopolitical_problem")

CHAIN_PREDICATES = (
    "DISCOVERY_INTERDEPENDENCE_V107",
    "SYSTEMIC_INTERDEPENDENCE_V106",
    "KNOWLEDGE_TRANSMISSION_V105",
    "TEMPORAL_SUCCESSION_V105",
    "OCCURS_IN_PERIOD_V105",
    "OCCURS_IN_PERIOD_V106",
    "OCCURS_IN_PERIOD_V107",
    "LINKED_TO_TREE34_V105",
    "LINKED_TO_TREE34_V106",
    "LINKED_TO_TREE34_V107",
)


def _extract_interval(pobj: dict[str, Any]) -> tuple[int | None, int | None]:
    interval = pobj.get("time_interval")
    if isinstance(interval, list) and len(interval) >= 2:
        try:
            return int(interval[0]), int(interval[1])
        except (TypeError, ValueError):
            pass
    year = pobj.get("year")
    if year is not None:
        try:
            y = int(year)
            return y, y
        except (TypeError, ValueError):
            pass
    return None, None


def query_frieze_timeline_v108(
    db_path: str | Path | None,
    *,
    temporality: str | None = None,
    domain: str | None = None,
    start_year: int | None = None,
    end_year: int | None = None,
    trace_from: str | None = None,
    max_depth: int = 4,
    limit: int = 50,
    conn: sqlite3.Connection | None = None,
) -> dict[str, Any]:
    """Read-only chronological query over the Universal Frieze and multi-hop interdependency chains."""
    own_conn = conn is None
    if own_conn:
        conn = sqlite3.connect(str(db_path))
    prev_factory = conn.row_factory
    conn.row_factory = sqlite3.Row
    try:
        ph_kinds = ",".join("?" for _ in FRIEZE_KINDS)
        rows = conn.execute(
            f"SELECT id, kind, payload, updated_at FROM nodes WHERE kind IN ({ph_kinds})",
            FRIEZE_KINDS,
        ).fetchall()

        temp_filter = (temporality or "").strip().lower()
        dom_filter = (domain or "").strip().lower()

        # Build period temporality lookup so events inherit their parent period's temporality
        period_temp: dict[str, str] = {}
        parsed_nodes: list[tuple[str, str, dict[str, Any]]] = []
        for r in rows:
            pstr = r["payload"] or "{}"
            if _is_synthetic(r["updated_at"], pstr):
                continue
            try:
                pobj = json.loads(pstr)
            except Exception:
                pobj = {}
            parsed_nodes.append((r["id"], r["kind"], pobj))
            if r["kind"] == "historical_period" and pobj.get("temporality"):
                period_temp[r["id"]] = str(pobj["temporality"]).lower()

        entries: list[dict[str, Any]] = []
        for nid, kind, pobj in parsed_nodes:
            node_temp = str(pobj.get("temporality") or period_temp.get(str(pobj.get("period_id") or ""), "")).lower()
            node_dom = str(pobj.get("domain") or "").lower()
            s_yr, e_yr = _extract_interval(pobj)

            if temp_filter and node_temp != temp_filter:
                continue
            if dom_filter and dom_filter not in node_dom:
                continue
            if start_year is not None and e_yr is not None and e_yr < start_year:
                continue
            if end_year is not None and s_yr is not None and s_yr > end_year:
                continue
            if (start_year is not None or end_year is not None) and s_yr is None and e_yr is None:
                continue

            entries.append(
                {
                    "id": nid,
                    "kind": kind,
                    "label": pobj.get("label") or nid,
                    "domain": pobj.get("domain") or "universal_history",
                    "temporality": node_temp or None,
                    "start_year": s_yr,
                    "end_year": e_yr,
                    "region": pobj.get("region"),
                    "period_id": pobj.get("period_id"),
                    "summary": pobj.get("summary"),
                    "succession_is_causality": False,
                }
            )

        # Deterministic chronological sort (oldest first, then kind, then id)
        entries.sort(
            key=lambda item: (
                item["start_year"] is None,
                item["start_year"] if item["start_year"] is not None else 0,
                0 if item["kind"] == "historical_period" else 1,
                item["id"],
            )
        )
        entries = entries[:limit]

        # Optional multi-hop interdependency / transmission chain traversal (BFS)
        chain_edges: list[dict[str, Any]] = []
        chain_nodes: list[str] = []
        trace_root_resolved: str | None = None
        if trace_from:
            q_trace = trace_from.strip()
            # Exact ID match or case-insensitive substring match on label/id
            exact = conn.execute("SELECT id FROM nodes WHERE id = ?", (q_trace,)).fetchone()
            if exact:
                trace_root_resolved = exact["id"]
            else:
                q_low = q_trace.lower()
                for nid, _, pobj in parsed_nodes:
                    if q_low in nid.lower() or q_low in str(pobj.get("label", "")).lower():
                        trace_root_resolved = nid
                        break

            if trace_root_resolved:
                ph_preds = ",".join("?" for _ in CHAIN_PREDICATES)
                visited = {trace_root_resolved}
                chain_nodes.append(trace_root_resolved)
                queue: deque[tuple[str, int]] = deque([(trace_root_resolved, 0)])
                while queue:
                    curr, depth = queue.popleft()
                    if depth >= max_depth:
                        continue
                    out_rows = conn.execute(
                        f"""
                        SELECT id, source, predicate, target, payload, semantic_domain
                        FROM edges
                        WHERE source = ? AND predicate IN ({ph_preds})
                        ORDER BY predicate ASC, target ASC
                        """,
                        (curr, *CHAIN_PREDICATES),
                    ).fetchall()
                    for er in out_rows:
                        try:
                            epayload = json.loads(er["payload"] or "{}")
                        except Exception:
                            epayload = {}
                        chain_edges.append(
                            {
                                "edge_id": er["id"],
                                "source": er["source"],
                                "predicate": er["predicate"],
                                "target": er["target"],
                                "depth": depth + 1,
                                "relation": epayload.get("relation") or epayload.get("mechanism"),
                                "domain": er["semantic_domain"],
                            }
                        )
                        tgt = er["target"]
                        if tgt not in visited:
                            visited.add(tgt)
                            chain_nodes.append(tgt)
                            queue.append((tgt, depth + 1))

        return {
            "status": "OK",
            "version": "1.08",
            "read_only": True,
            "filters": {
                "temporality": temporality,
                "domain": domain,
                "start_year": start_year,
                "end_year": end_year,
                "trace_from": trace_from,
                "max_depth": max_depth,
            },
            "count": len(entries),
            "entries": entries,
            "trace_root_resolved": trace_root_resolved,
            "chain_nodes": chain_nodes,
            "chain_edges": chain_edges,
            "succession_is_causality": False,
        }
    finally:
        conn.row_factory = prev_factory
        if own_conn:
            conn.close()
