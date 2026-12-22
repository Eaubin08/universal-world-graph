"""Run the V1.15 full canonical audit (strictly read-only) and build the derived Tree34 overlay index."""
from __future__ import annotations

from worldgraph.patrimony_audit_tree34_v115 import run_full_audit_and_build_overlay_v115


def main() -> None:
    summary = run_full_audit_and_build_overlay_v115()
    qa = summary["quality_audit"]
    t34 = summary["tree34_organization"]
    print(
        f"V1.15 Audit complete in {summary['elapsed_seconds']}s | overlay={summary['overlay_db_size_mb']} MB | "
        f"canonical_bytes_unchanged={summary['canonical_db_bytes_unchanged']}"
    )
    print(f"  Original title status: {qa['original_title_status']}")
    print(
        f"  Recovered titles: {qa['total_titles_recovered_without_invention']} "
        f"(nested={qa['recovered_titles_from_nested_payload']}, linked={qa['recovered_titles_from_linked_sources']}), "
        f"remaining_unidentified={qa['remaining_unidentified_titles']}"
    )
    print(
        f"  Definitions: orig={qa['original_definition_status']}, recovered={qa['recovered_definitions_from_nested_payload']}, "
        f"missing={qa['remaining_missing_definitions']}"
    )
    print(
        f"  Duplicates: {qa['duplicate_groups_count']} groups ({qa['duplicate_extra_nodes_count']} extra) | "
        f"Orphan edges: {qa['orphan_edges_count']}"
    )
    print(
        f"  Tree34: established={t34['distinct_nodes_established']}, candidate_only={t34['distinct_nodes_candidate_only']}, "
        f"unclassified={t34['distinct_nodes_unclassified']} ({t34['unclassified_pct']}%), "
        f"multi_tree={t34['multi_tree_attached_nodes']}, inter_tree_pairs={t34['inter_tree_bridge_pairs']}"
    )


if __name__ == "__main__":
    main()
