"""UWG V1.06 Enrichment: Systems Technology, Artificial Intelligence & Geopolitical Problems."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from .canonical_storage import (
    CANONICAL_MANIFEST_PATH,
    CANONICAL_REVISIONS_DIR,
    guard_no_legacy_or_duplicate_production_db,
    resolve_canonical_db_path,
)
from .contracts import stable_identifier, utc_now

V106_NODES = [
    # Systems Technology
    ("v106-sys-cybernetics-control", "historical_event", "systems_technology", "Cybernetics, Feedback Control & System Stability", "v105-period-modern-information", 1948, "Closed-loop feedback regulation, stability margins, and information-control coupling in engineered and biological systems."),
    ("v106-sys-von-neumann-os", "historical_event", "systems_technology", "Stored-Program Architecture, Operating Systems & Concurrency", "v105-period-modern-information", 1945, "Von Neumann memory-compute separation, process scheduling, virtual memory, and deterministic concurrency primitives."),
    ("v106-sys-distributed-consensus", "historical_event", "systems_technology", "Distributed Systems, Fault Tolerance & Consensus Protocols", "v105-period-modern-information", 1978, "Byzantine fault tolerance, Paxos/Raft state-machine replication, and partition-consistency trade-offs."),
    ("v106-sys-tcpip-internet", "historical_event", "systems_technology", "Packet-Switched Networks, TCP/IP & Global Internet Architecture", "v105-period-modern-information", 1983, "Layered packet routing, end-to-end congestion control, and decentralized network interconnection."),
    ("v106-sys-semiconductor-vlsi", "historical_event", "systems_technology", "Semiconductor Lithography, VLSI Scaling & Compute Hardware", "v105-period-modern-information", 1971, "Photolithography, CMOS transistor integration, parallel GPU/accelerator architectures, and thermal/energy limits."),

    # Artificial Intelligence
    ("v106-ai-symbolic-kg", "historical_event", "artificial_intelligence", "Symbolic AI, Formal Reasoning & Knowledge Graphs", "v105-period-modern-information", 1956, "Rule-based inference, semantic networks, ontologies, and provenance-grounded graph reasoning."),
    ("v106-ai-neural-backprop", "historical_event", "artificial_intelligence", "Statistical Learning, Neural Networks & Backpropagation", "v105-period-modern-information", 1986, "Gradient-based optimization, distributed representations, and empirical generalization bounds."),
    ("v106-ai-transformers-multimodal", "historical_event", "artificial_intelligence", "Self-Attention, Transformer Models & Multimodal Systems", "v105-period-modern-information", 2017, "Parallel sequence modeling via attention mechanisms, scaling laws, and cross-modal representation learning."),
    ("v106-ai-alignment-verification", "historical_event", "artificial_intelligence", "AI Safety, Alignment, Interpretability & Epistemic Verification", "v105-period-modern-information", 2023, "Bounded autonomy, hallucination mitigation, mechanistic interpretability, and invariant verification."),

    # Geopolitical Problems
    ("v106-geo-semiconductor-chokepoints", "geopolitical_problem", "geopolitics", "Semiconductor Supply-Chain Concentration & Lithography Chokepoints", "v105-period-modern-information", 2020, "Geographic concentration of EUV lithography, wafer fabrication, packaging, and strategic export controls."),
    ("v106-geo-energy-critical-minerals", "geopolitical_problem", "geopolitics", "Energy Transition, Critical Minerals & Maritime Strait Chokepoints", "v105-period-modern-information", 2022, "Competition over lithium, cobalt, rare earths, fossil-to-renewable grid transition, and strategic maritime corridors."),
    ("v106-geo-cyber-sovereignty", "geopolitical_problem", "geopolitics", "Cyber-Sovereignty, Submarine Cables & Information Infrastructure", "v105-period-modern-information", 2021, "Protection of submarine fiber-optic cables, cloud data jurisdiction, cyber resilience, and disinformation risks."),
    ("v106-geo-water-climate-commons", "geopolitical_problem", "geopolitics", "Transboundary Water Basins, Climate Stress & Global Commons Governance", "v105-period-modern-information", 2024, "Shared river-basin tensions, agricultural stress, polar/orbital commons governance, and multilateral treaty fragility."),
    ("v106-geo-multipolar-deterrence", "geopolitical_problem", "geopolitics", "Multipolar Strategic Competition, Deterrence & AI Governance Treaties", "v105-period-modern-information", 2025, "Asymmetric deterrence, autonomous systems proliferation, and international verification frameworks."),
]

V106_INTERDEPENDENCIES = [
    ("v106-sys-semiconductor-vlsi", "v106-ai-transformers-multimodal", "compute_hardware_enables_scaling"),
    ("v106-sys-semiconductor-vlsi", "v106-geo-semiconductor-chokepoints", "hardware_concentration_creates_geopolitical_chokepoint"),
    ("v106-ai-transformers-multimodal", "v106-ai-alignment-verification", "capability_scaling_requires_epistemic_safety"),
    ("v106-ai-symbolic-kg", "v106-ai-alignment-verification", "structured_provenance_supports_verification"),
    ("v106-sys-cybernetics-control", "v106-ai-alignment-verification", "feedback_control_principles_inform_bounded_autonomy"),
    ("v106-sys-tcpip-internet", "v106-geo-cyber-sovereignty", "network_infrastructure_shapes_cyber_sovereignty"),
    ("v106-ai-alignment-verification", "v106-geo-multipolar-deterrence", "verification_protocols_inform_ai_governance_treaties"),
    ("v106-geo-energy-critical-minerals", "v106-geo-semiconductor-chokepoints", "mineral_and_energy_supply_constrains_fab_capacity"),
]


def populate_tech_ai_geopolitics_v106(
    db_path: str | Path,
    *,
    persist: bool = True,
    persist_manifest: bool = True,
) -> dict[str, Any]:
    """Enrich canonical graph with Systems Technology, AI, and Geopolitical Problems linked to Frieze & Tree34."""
    db_p = Path(db_path)
    if persist and db_p == resolve_canonical_db_path():
        guard_no_legacy_or_duplicate_production_db(db_p)

    now = utc_now()
    conn = sqlite3.connect(str(db_p))
    conn.row_factory = sqlite3.Row
    try:
        before_nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        before_edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]

        tree34_ids = [
            r["id"]
            for r in conn.execute("SELECT id FROM nodes WHERE kind = 'taxonomy_tree' ORDER BY id ASC LIMIT 34").fetchall()
        ]
        period_exists = (
            conn.execute("SELECT COUNT(*) FROM nodes WHERE id = 'v105-period-modern-information'").fetchone()[0] > 0
        )

        node_rows: list[tuple[str, str, str, str]] = []
        edge_rows: list[tuple[str, str, str, str, str, str, str]] = []

        for idx, (nid, kind, domain, label, period_id, year, summary) in enumerate(V106_NODES):
            payload = {
                "id": nid,
                "label": label,
                "domain": domain,
                "period_id": period_id,
                "year": year,
                "time_interval": [year, year],
                "summary": summary,
                "epistemic_status": "structural_representation",
                "succession_is_causality": False,
                "version": "1.06",
                "created_at": now,
            }
            node_rows.append((nid, kind, json.dumps(payload, ensure_ascii=False), now))
            if period_exists:
                edge_rows.append(
                    (
                        stable_identifier("v106-per", nid, period_id),
                        nid,
                        "OCCURS_IN_PERIOD_V106",
                        period_id,
                        json.dumps(["chronology", domain]),
                        json.dumps({"year": year, "created_at": now}, ensure_ascii=False),
                        domain,
                    )
                )
            if tree34_ids:
                t_id = tree34_ids[(idx + 17) % len(tree34_ids)]
                edge_rows.append(
                    (
                        stable_identifier("v106-t34", nid, t_id),
                        nid,
                        "LINKED_TO_TREE34_V106",
                        t_id,
                        json.dumps(["tree34", domain]),
                        json.dumps({"created_at": now}, ensure_ascii=False),
                        domain,
                    )
                )

        for src, tgt, relation_desc in V106_INTERDEPENDENCIES:
            edge_rows.append(
                (
                    stable_identifier("v106-dep", src, tgt),
                    src,
                    "SYSTEMIC_INTERDEPENDENCE_V106",
                    tgt,
                    json.dumps(["systems_technology", "artificial_intelligence", "geopolitics"]),
                    json.dumps({"relation": relation_desc, "succession_is_causality": False, "created_at": now}, ensure_ascii=False),
                    "systems_ai_geopolitics",
                )
            )

        if persist:
            with conn:
                conn.executemany(
                    "INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, ?, ?, ?)",
                    node_rows,
                )
                conn.executemany(
                    "INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload, semantic_domain) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    edge_rows,
                )

        after_nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        after_edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        conn.close()

    if persist_manifest:
        CANONICAL_REVISIONS_DIR.mkdir(parents=True, exist_ok=True)
        (CANONICAL_REVISIONS_DIR / "rev_v106.json").write_text(
            json.dumps(
                {
                    "version": "1.06",
                    "timestamp": utc_now(),
                    "canonical_db_path": str(db_p),
                    "canonical_nodes": after_nodes,
                    "canonical_relations": after_edges,
                    "doctrine": "PERMANENT_CANONICAL_PERSISTENCE_V057+_AND_UNIFIED_RUNTIME_V086+",
                    "per_version_sqlite_copies": 0,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        manifest = json.loads(CANONICAL_MANIFEST_PATH.read_text(encoding="utf-8")) if CANONICAL_MANIFEST_PATH.exists() else {}
        manifest["current_version"] = "1.06"
        manifest["updated_at"] = utc_now()
        manifest["canonical_nodes"] = after_nodes
        manifest["canonical_relations"] = after_edges
        revs = manifest.get("revisions") or []
        if "rev_v106.json" not in revs:
            revs.append("rev_v106.json")
        manifest["revisions"] = revs
        CANONICAL_MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    return {
        "status": "OK",
        "version": "1.06",
        "before_nodes": before_nodes,
        "after_nodes": after_nodes,
        "delta_nodes": after_nodes - before_nodes,
        "before_edges": before_edges,
        "after_edges": after_edges,
        "delta_edges": after_edges - before_edges,
        "systems_tech_nodes": 5,
        "ai_nodes": 4,
        "geopolitical_problem_nodes": 5,
        "interdependency_edges": len(V106_INTERDEPENDENCIES),
    }
