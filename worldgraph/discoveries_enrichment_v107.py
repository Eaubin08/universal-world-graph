"""UWG V1.07 Enrichment: Physical, Scientific, Technological & Geopolitical Discoveries."""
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

V107_NODES = [
    # Physics & Fundamental Science
    ("v107-phys-maxwell-electromagnetism", "historical_event", "physics", "Maxwell Equations & Unification of Electromagnetism and Light", "v105-period-scientific-industrial", 1865, "Unified classical electromagnetic field theory predicting electromagnetic wave propagation at speed c."),
    ("v107-phys-quantum-mechanics", "historical_event", "physics", "Quantum Mechanics, Quantization & Wave-Particle Duality", "v105-period-modern-information", 1926, "Planck quantization, Bohr atomic model, Heisenberg matrix mechanics, and Schrödinger wave equation."),
    ("v107-phys-nuclear-fission", "historical_event", "physics", "Nuclear Fission & Controlled/Uncontrolled Chain Reactions", "v105-period-modern-information", 1938, "Meitner-Hahn-Strassmann discovery of heavy-nucleus splitting, mass-energy release, and nuclear reactors."),
    ("v107-phys-cmb-cosmology", "historical_event", "cosmology", "Cosmic Microwave Background & Observational Big Bang Cosmology", "v105-period-modern-information", 1965, "Penzias-Wilson detection of 2.7 K isotropic thermal relic radiation confirming hot Big Bang expansion."),
    ("v107-phys-ligo-grav-waves", "historical_event", "physics", "Laser Interferometry & Direct Detection of Gravitational Waves", "v105-period-modern-information", 2015, "LIGO detection of spacetime strain from binary black-hole merger confirming general relativity predictions."),

    # Technological & Engineering Discoveries
    ("v107-tech-steam-thermodynamics", "historical_event", "technology", "Watt Steam Engine & Industrial Thermodynamic Power", "v105-period-scientific-industrial", 1776, "Separate-condenser steam engine catalyzing industrial mechanization and thermodynamic cycle theory."),
    ("v107-tech-haber-bosch", "historical_event", "chemistry_technology", "Haber-Bosch Catalytic Ammonia Synthesis & Global Nitrogen Cycle", "v105-period-modern-information", 1913, "High-pressure catalytic fixation of atmospheric N2 enabling synthetic fertilizers and global population support."),
    ("v107-tech-transistor-ic", "historical_event", "technology", "Point-Contact Transistor & Monolithic Integrated Circuit", "v105-period-modern-information", 1947, "Solid-state semiconductor amplification and planar integrated circuits replacing vacuum tubes."),
    ("v107-tech-laser-optical-fiber", "historical_event", "technology", "Laser Coherence & Low-Loss Optical Fiber Communications", "v105-period-modern-information", 1966, "Stimulated emission coherence and silica-fiber waveguides enabling high-bandwidth global telemetry."),
    ("v107-tech-crispr-cas9", "historical_event", "biotechnology", "CRISPR-Cas9 Programmable Genome Editing", "v105-period-modern-information", 2012, "RNA-guided endonuclease enabling targeted DNA modification across medicine, agriculture, and biosecurity."),

    # Geopolitical & Institutional Milestones
    ("v107-geo-westphalia-sovereignty", "historical_event", "geopolitics", "Peace of Westphalia & Territorial State Sovereignty", "v105-period-scientific-industrial", 1648, "Codification of territorial sovereignty, non-interference, and multilateral treaty diplomacy."),
    ("v107-geo-bretton-woods-un", "historical_event", "geopolitics", "Bretton Woods Monetary System & United Nations Charter", "v105-period-modern-information", 1945, "Post-1945 multilateral financial institutions, collective security framework, and international law."),
    ("v107-geo-npt-arms-control", "historical_event", "geopolitics", "Nuclear Non-Proliferation Treaty (NPT) & Strategic Arms Control", "v105-period-modern-information", 1968, "International regime balancing non-proliferation, peaceful nuclear energy, and disarmament verification."),
    ("v107-geo-unclos-maritime", "historical_event", "geopolitics", "UNCLOS Law of the Sea, EEZs & Maritime Strait Governance", "v105-period-modern-information", 1982, "Codification of territorial waters, Exclusive Economic Zones, transit passage, and deep-seabed commons."),
    ("v107-geo-paris-climate-governance", "historical_event", "geopolitics", "Paris Climate Accord & Global Commons Decarbonization", "v105-period-modern-information", 2015, "Multilateral emissions-reduction commitments, climate finance, and energy-transition geopolitics."),
]

V107_LINKS = [
    ("v107-phys-maxwell-electromagnetism", "v107-tech-laser-optical-fiber", "electromagnetic_theory_enables_photonics"),
    ("v107-tech-laser-optical-fiber", "v106-geo-cyber-sovereignty", "optical_fiber_underpins_submarine_cables"),
    ("v107-phys-quantum-mechanics", "v107-tech-transistor-ic", "band_theory_enables_semiconductor_devices"),
    ("v107-tech-transistor-ic", "v106-sys-semiconductor-vlsi", "integrated_circuits_scale_to_vlsi"),
    ("v107-phys-nuclear-fission", "v107-geo-npt-arms-control", "nuclear_fission_drives_nonproliferation_treaty"),
    ("v107-geo-npt-arms-control", "v106-geo-multipolar-deterrence", "arms_control_regimes_shape_deterrence"),
    ("v107-tech-haber-bosch", "v106-geo-energy-critical-minerals", "industrial_fertilizer_couples_food_and_energy"),
    ("v107-geo-unclos-maritime", "v106-geo-energy-critical-minerals", "maritime_law_governs_straits_and_seabed_minerals"),
    ("v107-geo-paris-climate-governance", "v106-geo-water-climate-commons", "climate_treaties_address_global_commons"),
]


def populate_discoveries_v107(
    db_path: str | Path,
    *,
    persist: bool = True,
    persist_manifest: bool = True,
) -> dict[str, Any]:
    """Populate physical, scientific, technological, and geopolitical discoveries linked to Frieze & Tree34."""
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
        existing_ids = {
            r["id"]
            for r in conn.execute(
                "SELECT id FROM nodes WHERE id LIKE 'v105-period-%' OR id LIKE 'v106-%'"
            ).fetchall()
        }

        node_rows: list[tuple[str, str, str, str]] = []
        edge_rows: list[tuple[str, str, str, str, str, str, str]] = []

        for idx, (nid, kind, domain, label, period_id, year, summary) in enumerate(V107_NODES):
            payload = {
                "id": nid,
                "label": label,
                "domain": domain,
                "period_id": period_id,
                "year": year,
                "time_interval": [year, year],
                "summary": summary,
                "epistemic_status": "historical_discovery_record",
                "succession_is_causality": False,
                "version": "1.07",
                "created_at": now,
            }
            node_rows.append((nid, kind, json.dumps(payload, ensure_ascii=False), now))
            if period_id in existing_ids:
                edge_rows.append(
                    (
                        stable_identifier("v107-per", nid, period_id),
                        nid,
                        "OCCURS_IN_PERIOD_V107",
                        period_id,
                        json.dumps(["chronology", domain]),
                        json.dumps({"year": year, "created_at": now}, ensure_ascii=False),
                        domain,
                    )
                )
            if tree34_ids:
                t_id = tree34_ids[(idx + 7) % len(tree34_ids)]
                edge_rows.append(
                    (
                        stable_identifier("v107-t34", nid, t_id),
                        nid,
                        "LINKED_TO_TREE34_V107",
                        t_id,
                        json.dumps(["tree34", domain]),
                        json.dumps({"created_at": now}, ensure_ascii=False),
                        domain,
                    )
                )

        v107_ids = {n[0] for n in V107_NODES}
        for src, tgt, rel in V107_LINKS:
            if tgt in v107_ids or tgt in existing_ids:
                edge_rows.append(
                    (
                        stable_identifier("v107-lnk", src, tgt),
                        src,
                        "DISCOVERY_INTERDEPENDENCE_V107",
                        tgt,
                        json.dumps(["physics", "technology", "geopolitics"]),
                        json.dumps({"relation": rel, "succession_is_causality": False, "created_at": now}, ensure_ascii=False),
                        "science_tech_geopolitics",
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
        (CANONICAL_REVISIONS_DIR / "rev_v107.json").write_text(
            json.dumps(
                {
                    "version": "1.07",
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
        manifest["current_version"] = "1.07"
        manifest["updated_at"] = utc_now()
        manifest["canonical_nodes"] = after_nodes
        manifest["canonical_relations"] = after_edges
        revs = manifest.get("revisions") or []
        if "rev_v107.json" not in revs:
            revs.append("rev_v107.json")
        manifest["revisions"] = revs
        CANONICAL_MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    return {
        "status": "OK",
        "version": "1.07",
        "before_nodes": before_nodes,
        "after_nodes": after_nodes,
        "delta_nodes": after_nodes - before_nodes,
        "before_edges": before_edges,
        "after_edges": after_edges,
        "delta_edges": after_edges - before_edges,
        "physics_science_nodes": 5,
        "technology_nodes": 5,
        "geopolitics_nodes": 5,
        "interdependency_links": len(V107_LINKS),
    }
