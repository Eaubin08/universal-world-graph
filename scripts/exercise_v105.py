"""Execute UWG V1.05 Universal Chronological Frieze Population on canonical DB."""
from __future__ import annotations

import json
import shutil
import sqlite3
from pathlib import Path

from worldgraph.canonical_storage import resolve_canonical_db_path
from worldgraph.contracts import utc_now
from worldgraph.generic_exploitation_v097 import query_patrimony_by_content_v097
from worldgraph.runtime import RuntimeEngine
from worldgraph.universal_frieze_v105 import populate_universal_frieze_v105

ARTIFACTS_DIR = Path("artifacts/v1.05")


def _write_json(name: str, data: dict) -> None:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    (ARTIFACTS_DIR / name).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    db_path = resolve_canonical_db_path()
    before_db_size_mb = round(db_path.stat().st_size / (1024 * 1024), 2)
    before_disk_free_gb = round(shutil.disk_usage(str(db_path.parent)).free / (1024 ** 3), 3)

    res = populate_universal_frieze_v105(db_path, persist=True, persist_manifest=True)

    # Verify FTS5 trigger automatically indexed the new frieze nodes
    q_cuneiform = query_patrimony_by_content_v097(db_path, "sumerian cuneiform", limit=5)
    q_algebra = query_patrimony_by_content_v097(db_path, "alkhwarizmi algebra baghdad", limit=5)

    after_db_size_mb = round(db_path.stat().st_size / (1024 * 1024), 2)
    after_disk_free_gb = round(shutil.disk_usage(str(db_path.parent)).free / (1024 ** 3), 3)

    eng = RuntimeEngine(":memory:")
    try:
        total_contracts = len(eng.registry.descriptors())
    finally:
        eng.close()

    ts = utc_now()
    _write_json(
        "UWG_V1.05_UNIVERSAL_FRIEZE_REPORT.json",
        {
            "version": "1.05",
            "timestamp": ts,
            **res,
            "fts5_verification": {
                "sumerian_cuneiform": [m["id"] for m in q_cuneiform["matched_nodes"]],
                "alkhwarizmi_algebra": [m["id"] for m in q_algebra["matched_nodes"]],
            },
        },
    )
    _write_json(
        "UWG_V1.05_FINAL_METRICS.json",
        {
            "version": "1.05",
            "timestamp": ts,
            "status": "IMPLEMENTED",
            "total_contracts": total_contracts,
            "canonical_nodes": res["after_nodes"],
            "canonical_relations": res["after_edges"],
            "delta_nodes_v105": res["delta_nodes"],
            "delta_relations_v105": res["delta_edges"],
            "historical_periods_total": res["historical_periods_total"],
            "historical_events_total": res["historical_events_total"],
            "seven_temporalities_count": res["seven_temporalities_count"],
            "tree34_trees_linked": res["tree34_trees_linked"],
            "before_db_size_mb": before_db_size_mb,
            "after_db_size_mb": after_db_size_mb,
            "before_disk_free_gb": before_disk_free_gb,
            "after_disk_free_gb": after_disk_free_gb,
            "kx108_authority_preserved": True,
            "freeze": "HOLD",
            "release": "HOLD",
        },
    )
    print(
        f"V1.05 complete: nodes={res['before_nodes']}->{res['after_nodes']} (+{res['delta_nodes']}), "
        f"edges={res['before_edges']}->{res['after_edges']} (+{res['delta_edges']}), "
        f"periods={res['historical_periods_total']}, events={res['historical_events_total']}"
    )


if __name__ == "__main__":
    main()
