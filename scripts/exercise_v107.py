"""Execute UWG V1.07 Physical, Scientific, Technological & Geopolitical Discoveries Enrichment on canonical DB."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from worldgraph.canonical_storage import resolve_canonical_db_path
from worldgraph.contracts import utc_now
from worldgraph.discoveries_enrichment_v107 import populate_discoveries_v107
from worldgraph.generic_exploitation_v097 import query_patrimony_by_content_v097
from worldgraph.runtime import RuntimeEngine

ARTIFACTS_DIR = Path("artifacts/v1.07")


def _write_json(name: str, data: dict) -> None:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    (ARTIFACTS_DIR / name).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    db_path = resolve_canonical_db_path()
    before_db_size_mb = round(db_path.stat().st_size / (1024 * 1024), 2)
    before_disk_free_gb = round(shutil.disk_usage(str(db_path.parent)).free / (1024 ** 3), 3)

    res = populate_discoveries_v107(db_path, persist=True, persist_manifest=True)

    q_ligo = query_patrimony_by_content_v097(db_path, "ligo gravitational waves", limit=5)
    q_crispr = query_patrimony_by_content_v097(db_path, "crispr genome editing", limit=5)
    q_unclos = query_patrimony_by_content_v097(db_path, "unclos maritime strait", limit=5)

    after_db_size_mb = round(db_path.stat().st_size / (1024 * 1024), 2)
    after_disk_free_gb = round(shutil.disk_usage(str(db_path.parent)).free / (1024 ** 3), 3)

    eng = RuntimeEngine(":memory:")
    try:
        total_contracts = len(eng.registry.descriptors())
    finally:
        eng.close()

    ts = utc_now()
    _write_json(
        "UWG_V1.07_DISCOVERIES_REPORT.json",
        {
            "version": "1.07",
            "timestamp": ts,
            **res,
            "fts5_verification": {
                "ligo_gravitational_waves": [m["id"] for m in q_ligo["matched_nodes"]],
                "crispr_genome_editing": [m["id"] for m in q_crispr["matched_nodes"]],
                "unclos_maritime_strait": [m["id"] for m in q_unclos["matched_nodes"]],
            },
        },
    )
    _write_json(
        "UWG_V1.07_FINAL_METRICS.json",
        {
            "version": "1.07",
            "timestamp": ts,
            "status": "IMPLEMENTED",
            "total_contracts": total_contracts,
            "canonical_nodes": res["after_nodes"],
            "canonical_relations": res["after_edges"],
            "delta_nodes_v107": res["delta_nodes"],
            "delta_relations_v107": res["delta_edges"],
            "physics_science_nodes": res["physics_science_nodes"],
            "technology_nodes": res["technology_nodes"],
            "geopolitics_nodes": res["geopolitics_nodes"],
            "interdependency_links": res["interdependency_links"],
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
        f"V1.07 complete: nodes={res['before_nodes']}->{res['after_nodes']} (+{res['delta_nodes']}), "
        f"edges={res['before_edges']}->{res['after_edges']} (+{res['delta_edges']})"
    )


if __name__ == "__main__":
    main()
