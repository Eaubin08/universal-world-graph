"""Run UWG V1.20 Native Read-Only UWG x Obsidia Bridge Verification & Generate Reports + Brody Handoff Contract."""
from __future__ import annotations

import sqlite3

from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.obsidia_native_bridge_v120 import (
    DEFAULT_V120_REPORT_DIR,
    run_v120_obsidia_bridge_verification,
)


def main() -> None:
    cc = sqlite3.connect(f"file:{CANONICAL_DB_PATH.resolve().as_posix()}?mode=ro", uri=True)
    try:
        b = run_v120_obsidia_bridge_verification(cc, report_dir=DEFAULT_V120_REPORT_DIR)
    finally:
        cc.close()
    print(
        f"V1.20 Obsidia Native Bridge verified | queries={b['queries_executed']} | "
        f"causal_influence_proven={b['queries_with_proven_causal_consumer_influence']}/{b['queries_executed']} | "
        f"canonical_bytes_unchanged={b['canonical_db_bytes_unchanged']}"
    )
    print(f"  Tree34 navigable nodes: {b['tree34_navigation_summary']['total_taxonomy_nodes']} ({b['tree34_navigation_summary']['counts_by_layer']})")
    for r in b["results"]:
        sep = r["three_stage_separation"]
        diff = r["consumer_influence_verification"].get("causal_ablation_diff", {})
        print(
            f"  - {r['query_id']}: CONS={sep['1_CONSULTATION_retrieved_count']} SEL={sep['2_SELECTION_qualified_for_premise_count']} "
            f"INFL={sep['3_REAL_UTILIZATION_obsidia_influenced_units_count']} PROVEN={sep['3_REAL_UTILIZATION_proven_by_ablation']} "
            f"B6_DELTA=+{diff.get('packet_state_delta',0)}/+{diff.get('packet_unknowns_delta',0)} LOCK={r['lock_diagnosis']['primary_lock_owner']}"
        )


if __name__ == "__main__":
    main()
