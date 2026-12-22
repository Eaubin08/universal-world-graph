"""Build UWG V1.18 Variable-Depth Tree34 Semantic Taxonomy & Brody Research Cases (strictly read-only on canonical DB)."""
from __future__ import annotations

import sqlite3

from worldgraph.brody_knowledge_interface_v118 import run_brody_research_cases_v118
from worldgraph.canonical_storage import CANONICAL_DB_PATH
from worldgraph.tree34_taxonomy_v118 import (
    DEFAULT_V118_DB_PATH,
    ObsidiaSemanticTaxonomyReader,
    build_v118_semantic_taxonomy,
)


def main() -> None:
    s = build_v118_semantic_taxonomy()
    ts = s["taxonomy_structure"]
    oc = s["object_classification_summary"]
    sup = s["support_layer_documentation_links"]
    print(
        f"V1.18 Taxonomy built in {s['elapsed_seconds']}s | db={s['derived_v118_db_size_mb']} MB | "
        f"canonical_bytes_unchanged={s['canonical_db_bytes_unchanged']}"
    )
    print(
        f"  Taxonomy: {ts['total_taxonomy_nodes']} nodes (roots={ts['historical_canonical_roots']}, subnodes={ts['derived_candidate_subnodes']}) | "
        f"depths={ts['depth_distribution']} | parent/child={ts['parent_child_relations_count']} | "
        f"bridges={ts['transversal_bridges_verified_by_canonical_data']}/{ts['transversal_bridges_defined']} verified"
    )
    print(
        f"  Objects: classified={oc['distinct_objects_classified']} (primary={oc['primary_knowledge_classified']}, support={oc['support_layer_classified']}) | "
        f"unclassified_uncertain={oc['unclassified_uncertain_honest']} ({oc['unclassified_pct']}%) | multi_discipline={oc['multi_discipline_attached_objects']}"
    )
    print(f"  Tiers (Anti-Ouroboros): {oc['by_best_verification_tier']} | blocked={oc['anti_ouroboros_blocked']}")
    print(f"  Support -> Knowledge documentation links: {sup['total_support_to_knowledge_links']} | {sup['by_support_role']}")
    print(
        "  Brody 8 Pillars:",
        {k: v["distinct_objects_accessible"] for k, v in s.get("brody_capability_pillars", {}).items()},
    )

    # Execute the 4 Brody research cases live in strict read-only mode
    cc = sqlite3.connect(f"file:{CANONICAL_DB_PATH.resolve().as_posix()}?mode=ro", uri=True)
    try:
        reader = ObsidiaSemanticTaxonomyReader(DEFAULT_V118_DB_PATH)
        bundle = run_brody_research_cases_v118(cc, reader, report_dir=DEFAULT_V118_DB_PATH.parent)
    finally:
        cc.close()
    print(f"  Brody Research Cases executed: {bundle['research_cases_count']} | brody_modified_from_uwg={bundle['brody_modified_from_uwg']}")
    for c in bundle["research_cases"]:
        cnt = c["counts"]
        print(
            f"    - {c['case_id']}: {c['sufficiency_status']} | "
            f"USED={cnt['used_in_reasoning_count']} | RETRIEVED_ONLY={cnt['retrieved_only_count']} | GAPS={cnt['missing_premises_gaps_count']}"
        )


if __name__ == "__main__":
    main()
