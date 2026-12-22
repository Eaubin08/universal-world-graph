"""Run UWG V1.17 Tree34 x Anti-Ouroboros consolidation in derived layer (strictly read-only on canonical DB)."""
from __future__ import annotations

from worldgraph.tree34_anti_ouroboros_v117 import build_tree34_anti_ouroboros_v117


def main() -> None:
    s = build_tree34_anti_ouroboros_v117()
    dn = s["distinct_nodes_summary"]
    ao = s["anti_ouroboros_audit"]
    orp = s["orphan_and_pointer_consolidation"]
    rp = s["replayable_paths_summary"]
    print(
        f"V1.17 Consolidation complete in {s['elapsed_seconds']}s | db={s['derived_v117_db_size_mb']} MB | "
        f"canonical_bytes_unchanged={s['canonical_db_bytes_unchanged']}"
    )
    print(
        f"  Nodes: ESTABLISHED={dn['established_canonical']}, CONFIRMED_AO={dn['confirmed_anti_ouroboros']}, "
        f"DOWNGRADED_OUROBOROS={dn['downgraded_ouroboros_only']}, CANDIDATE={dn['candidate_unverified_only']}, "
        f"UNCLASSIFIED={dn['unclassified_isolated']} ({dn['unclassified_pct']}%)"
    )
    print(f"  Anti-Ouroboros blocked: {ao['artificial_corroborations_blocked']}")
    print(f"  Transitions V1.16->V1.17: {ao['v116_to_v117_link_transitions']}")
    print(f"  Orphans: {orp['orphan_edges_classification']} | Broken pointers: {orp['broken_native_pointers_classification']}")
    print(
        f"  Replayable paths: {rp['total_qualified_replayable_paths']} (all_passed={rp['all_replays_passed']}) | "
        f"pairs={rp['pairs_covered']} | reciprocals={rp['reciprocal_status_counts']}"
    )


if __name__ == "__main__":
    main()
