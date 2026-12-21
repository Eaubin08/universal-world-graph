"""Execute UWG V1.06 Systems Technology, AI & Geopolitical Problems Enrichment on canonical DB."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from worldgraph.canonical_storage import resolve_canonical_db_path
from worldgraph.contracts import utc_now
from worldgraph.generic_exploitation_v097 import query_patrimony_by_content_v097
from worldgraph.runtime import RuntimeEngine
from worldgraph.tech_ai_geopolitics_v106 import populate_tech_ai_geopolitics_v106

ARTIFACTS_DIR = Path("artifacts/v1.06")


def _write_json(name: str, data: dict) -> None:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    (ARTIFACTS_DIR / name).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    db_path = resolve_canonical_db_path()
    before_db_size_mb = round(db_path.stat().st_size / (1024 * 1024), 2)
    before_disk_free_gb = round(shutil.disk_usage(str(db_path.parent)).free / (1024 ** 3), 3)

    res = populate_tech_ai_geopolitics_v106(db_path, persist=True, persist_manifest=True)

    q_geo = query_patrimony_by_content_v097(db_path, "semiconductor lithography chokepoints", limit=5)
    q_ai = query_patrimony_by_content_v097(db_path, "transformer alignment interpretability", limit=5)
    q_sys = query_patrimony_by_content_v097(db_path, "distributed consensus fault tolerance", limit=5)

    after_db_size_mb = round(db_path.stat().st_size / (1024 * 1024), 2)
    after_disk_free_gb = round(shutil.disk_usage(str(db_path.parent)).free / (1024 ** 3), 3)

    eng = RuntimeEngine(":memory:")
    try:
        total_contracts = len(eng.registry.descriptors())
    finally:
        eng.close()

    ts = utc_now()
    _write_json(
        "UWG_V1.06_TECH_AI_GEOPOLITICS_REPORT.json",
        {
            "version": "1.06",
            "timestamp": ts,
            **res,
            "fts5_verification": {
                "semiconductor_chokepoints": [m["id"] for m in q_geo["matched_nodes"]],
                "ai_alignment": [m["id"] for m in q_ai["matched_nodes"]],
                "distributed_consensus": [m["id"] for m in q_sys["matched_nodes"]],
            },
        },
    )
    _write_json(
        "UWG_V1.06_FINAL_METRICS.json",
        {
            "version": "1.06",
            "timestamp": ts,
            "status": "IMPLEMENTED",
            "total_contracts": total_contracts,
            "canonical_nodes": res["after_nodes"],
            "canonical_relations": res["after_edges"],
            "delta_nodes_v106": res["delta_nodes"],
            "delta_relations_v106": res["delta_edges"],
            "systems_tech_nodes": res["systems_tech_nodes"],
            "ai_nodes": res["ai_nodes"],
            "geopolitical_problem_nodes": res["geopolitical_problem_nodes"],
            "interdependency_edges": res["interdependency_edges"],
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
        f"V1.06 complete: nodes={res['before_nodes']}->{res['after_nodes']} (+{res['delta_nodes']}), "
        f"edges={res['before_edges']}->{res['after_edges']} (+{res['delta_edges']})"
    )


if __name__ == "__main__":
    main()
