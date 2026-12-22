"""Build UWG V1.19 Native Content Semantic Qualification (208,346 objects) & Run 12-Query Verification Battery."""
from __future__ import annotations

import sqlite3

from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.semantic_qualification_v119 import (
    DEFAULT_V119_DB_PATH,
    build_v119_semantic_qualification,
)
from worldgraph.semantic_relevance_v119 import run_v119_generalization_battery


def main() -> None:
    s = build_v119_semantic_qualification()
    print(
        f"V1.19 Qualification built in {s['elapsed_seconds']}s | db={s['derived_v119_db_size_mb']} MB | "
        f"canonical_bytes_unchanged={s['canonical_db_bytes_unchanged']}"
    )
    print(f"  Total objects qualified: {s['total_canonical_objects_qualified']}")
    print(f"  Semantic natures: {s['semantic_nature_distribution']}")
    print(f"  Title reconstruction: {s['title_reconstruction_summary']}")
    print(
        "  V1.19 enriched subdomains:",
        {x["tax_id"]: x["attached_objects_count"] for x in s["v119_enriched_subdomains"]},
    )

    cc = sqlite3.connect(f"file:{CANONICAL_DB_PATH.resolve().as_posix()}?mode=ro", uri=True)
    try:
        bat = run_v119_generalization_battery(cc, report_dir=DEFAULT_V119_DB_PATH.parent)
    finally:
        cc.close()
    print(f"  V1.19 Verification Battery: {bat['queries_executed']} queries executed (uwg_simulates_brody_reasoning={bat['uwg_simulates_brody_reasoning']})")
    for r in bat["results"]:
        c = r["counts"]
        print(
            f"    - {r['query_id']} [{r['pipeline']['1_intention']['intention']}]: "
            f"{r['sufficiency_status']} | RETR={c['retrieved_total']} QUAL={c['qualified_for_premise_count']} "
            f"REJ={c['rejected_as_irrelevant_count']} USED={c['used_in_reasoning_count']} PATHS={c['pertinent_paths_count']} GAPS={c['missing_gaps_count']}"
        )


if __name__ == "__main__":
    main()
