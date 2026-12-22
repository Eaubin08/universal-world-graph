"""Build the V1.16 Tree34 Structural Backbone derived layer (strictly read-only on canonical DB)."""
from __future__ import annotations

from worldgraph.tree34_backbone_v116 import build_tree34_semantic_backbone_v116


def main() -> None:
    s = build_tree34_semantic_backbone_v116()
    t = s["totals"]
    vt = s["verification_tiers"]
    print(
        f"V1.16 Tree34 Backbone built in {s['elapsed_seconds']}s | db={s['backbone_db_size_mb']} MB | "
        f"canonical_bytes_unchanged={s['canonical_db_bytes_unchanged']}"
    )
    print(
        f"  Totals: nodes={t['total_nodes']}, edges={t['total_edges']} (valid={t['valid_edges']}, orphan_isolated={t['orphan_edges_isolated']}), "
        f"native_pointers_valid={t['native_pointers_valid']}, ouroboros_paths={t['ouroboros_paths_analyzed']}"
    )
    print(
        f"  Verification Tiers: ESTABLISHED_CANONICAL={vt['established_canonical_nodes']}, "
        f"VERIFIED_STRUCTURAL={vt['verified_structural_nodes_corroborated']}, "
        f"CANDIDATE_UNVERIFIED={vt['candidate_unverified_nodes_only']}, "
        f"UNCLASSIFIED_ISOLATED={vt['unclassified_isolated_nodes']} ({vt['unclassified_pct']}%)"
    )
    print(
        f"  Multi-tree verified pivots={vt['multi_tree_verified_pivot_nodes']} | "
        f"Exploitable inter-tree pairs={vt['exploitable_inter_tree_pairs']}"
    )
    print("  Broken native pointers isolated:", t["native_pointers_broken_isolated"])


if __name__ == "__main__":
    main()
