"""UWG V1.05 Universal Chronological Frieze Population (7 Temporalities, World Civilizations, Tree34)."""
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

SEVEN_TEMPORALITIES = [
    "cosmological",
    "geological",
    "biological",
    "prehistoric_anthropological",
    "civilizational_historical",
    "scientific_technological",
    "contemporary_digital",
]

FRIEZE_PERIODS = [
    {
        "id": "v105-period-cosmological-origin",
        "label": "Cosmological Expansion & Stellar Nucleosynthesis",
        "temporality": "cosmological",
        "interval": [-13800000000, -4600000000],
        "region": "Observable Universe",
        "summary": "Big Bang expansion, primordial nucleosynthesis, first galaxies, and stellar element formation.",
    },
    {
        "id": "v105-period-earth-geological",
        "label": "Formation of Earth & Geological Differentiation",
        "temporality": "geological",
        "interval": [-4540000000, -4000000000],
        "region": "Earth / Solar System",
        "summary": "Accretion of Earth, Moon-forming impact, core-mantle differentiation, oceans, and plate tectonics.",
    },
    {
        "id": "v105-period-biological-evolution",
        "label": "Origin of Life, Cellularity & Cambrian Diversification",
        "temporality": "biological",
        "interval": [-3800000000, -2500000],
        "region": "Global Biosphere",
        "summary": "Prokaryotes, oxygenic photosynthesis, eukaryotes, multicellularity, mycelium, plants, and nervous systems.",
    },
    {
        "id": "v105-period-prehistory-neolithic",
        "label": "Hominization, Paleolithic Tools & Neolithic Transition",
        "temporality": "prehistoric_anthropological",
        "interval": [-2500000, -3300],
        "region": "Africa, Eurasia, Americas, Oceania",
        "summary": "Lithic industries, fire control, symbolic art, agriculture, domestication, and early settlements.",
    },
    {
        "id": "v105-period-bronze-iron-antiquity",
        "label": "Early Civilizations, Writing Systems & Axial Antiquity",
        "temporality": "civilizational_historical",
        "interval": [-3300, 500],
        "region": "Mesopotamia, Egypt, Indus, China, Mediterranean, Mesoamerica",
        "summary": "Cuneiform, hieroglyphs, oracle-bone script, alphabets, Maya glyphs, geometry, and metallurgy.",
    },
    {
        "id": "v105-period-postclassical-transmissions",
        "label": "Transregional Knowledge Networks & Golden Ages",
        "temporality": "civilizational_historical",
        "interval": [500, 1500],
        "region": "Islamic World, India, East Asia, Africa, Americas, Europe",
        "summary": "Positional zero, algebra, optics, movable-type printing, magnetic compass, astronomy, and Silk Road exchange.",
    },
    {
        "id": "v105-period-scientific-industrial",
        "label": "Scientific Revolution & Thermodynamic-Industrial Era",
        "temporality": "scientific_technological",
        "interval": [1500, 1900],
        "region": "Global",
        "summary": "Heliocentrism, calculus, classical mechanics, thermodynamics, electromagnetism, and evolutionary theory.",
    },
    {
        "id": "v105-period-modern-information",
        "label": "Relativity, Quantum Theory, Molecular Biology & Information Age",
        "temporality": "contemporary_digital",
        "interval": [1900, 2026],
        "region": "Global",
        "summary": "General relativity, quantum mechanics, DNA structure, computing, neural networks, and global knowledge graphs.",
    },
]

FRIEZE_EVENTS = [
    ("v105-event-sumer-cuneiform", "Sumerian Cuneiform & Sexagesimal Accounting", "v105-period-bronze-iron-antiquity", -3200, "Mesopotamia", "cuneiform"),
    ("v105-event-egypt-hieroglyphs", "Egyptian Hieroglyphs, Surveying & Solar Calendar", "v105-period-bronze-iron-antiquity", -3100, "Egypt", "hieroglyphs"),
    ("v105-event-indus-urbanism", "Indus Valley Urban Planning & Standardized Weights", "v105-period-bronze-iron-antiquity", -2600, "Indus Valley", "indus_script"),
    ("v105-event-shang-oracle-bones", "Shang Dynasty Oracle-Bone Script & Bronze Metallurgy", "v105-period-bronze-iron-antiquity", -1250, "China", "chinese_writing"),
    ("v105-event-maya-long-count", "Maya Long Count Calendar & Positional Vigecimal Zero", "v105-period-bronze-iron-antiquity", -300, "Mesoamerica", "maya_glyphs"),
    ("v105-event-euclid-elements", "Euclid Elements & Deductive Axiomatic Geometry", "v105-period-bronze-iron-antiquity", -300, "Alexandria", "greek_alphabet"),
    ("v105-event-aryabhata-zero", "Aryabhata Decimal Place-Value & Trigonometric Sine Tables", "v105-period-postclassical-transmissions", 499, "India", "brahmi_devanagari"),
    ("v105-event-alkhwarizmi-algebra", "Al-Khwarizmi Al-Jabr & Algorithmic Arithmetic", "v105-period-postclassical-transmissions", 820, "Baghdad", "arabic_script"),
    ("v105-event-ibnalhaytham-optics", "Ibn al-Haytham Book of Optics & Controlled Experiment", "v105-period-postclassical-transmissions", 1021, "Cairo", "arabic_script"),
    ("v105-event-bisheng-printing", "Bi Sheng Movable-Type Printing & Song Compass Navigation", "v105-period-postclassical-transmissions", 1040, "China", "chinese_writing"),
    ("v105-event-madhava-series", "Madhava of Sangamagrama Infinite Trigonometric Series", "v105-period-postclassical-transmissions", 1400, "Kerala, India", "malayalam_sanskrit"),
    ("v105-event-newton-principia", "Newton Principia: Universal Gravitation & Calculus", "v105-period-scientific-industrial", 1687, "England", "mathematical_notation"),
    ("v105-event-carnot-clausius", "Carnot-Clausius Thermodynamic Laws & Entropy", "v105-period-scientific-industrial", 1850, "Europe", "mathematical_notation"),
    ("v105-event-darwin-evolution", "Darwin-Wallace Natural Selection & Evolutionary Biology", "v105-period-scientific-industrial", 1859, "Global", "scientific_prose"),
    ("v105-event-einstein-relativity", "Einstein Special & General Relativity", "v105-period-modern-information", 1915, "Europe", "tensor_notation"),
    ("v105-event-turing-computation", "Turing Computability & Digital Information Theory", "v105-period-modern-information", 1936, "Global", "formal_logic"),
    ("v105-event-dna-double-helix", "Franklin-Watson-Crick DNA Structure & Molecular Genetics", "v105-period-modern-information", 1953, "Global", "biochemical_notation"),
]

TRANSMISSION_LINKS = [
    ("v105-event-aryabhata-zero", "v105-event-alkhwarizmi-algebra", "decimal_positional_zero_transmission"),
    ("v105-event-alkhwarizmi-algebra", "v105-event-newton-principia", "algebraic_formalism_transmission"),
    ("v105-event-ibnalhaytham-optics", "v105-event-newton-principia", "experimental_optics_transmission"),
    ("v105-event-bisheng-printing", "v105-event-darwin-evolution", "print_knowledge_dissemination"),
]


def populate_universal_frieze_v105(
    db_path: str | Path,
    *,
    persist: bool = True,
    persist_manifest: bool = True,
) -> dict[str, Any]:
    """Populate the Universal Chronological Frieze (7 temporalities, world periods/events, Tree34 links)."""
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

        node_rows: list[tuple[str, str, str, str]] = []
        edge_rows: list[tuple[str, str, str, str, str, str, str]] = []

        for p in FRIEZE_PERIODS:
            payload = {
                "id": p["id"],
                "label": p["label"],
                "domain": "universal_history",
                "temporality": p["temporality"],
                "time_interval": p["interval"],
                "region": p["region"],
                "summary": p["summary"],
                "seven_temporalities": SEVEN_TEMPORALITIES,
                "succession_is_causality": False,
                "frieze_version": "1.05",
                "created_at": now,
            }
            node_rows.append((p["id"], "historical_period", json.dumps(payload, ensure_ascii=False), now))

        for i in range(len(FRIEZE_PERIODS) - 1):
            p1, p2 = FRIEZE_PERIODS[i], FRIEZE_PERIODS[i + 1]
            edge_rows.append(
                (
                    stable_identifier("v105-succ", p1["id"], p2["id"]),
                    p1["id"],
                    "TEMPORAL_SUCCESSION_V105",
                    p2["id"],
                    json.dumps(["chronology", "universal_frieze", p1["temporality"], p2["temporality"]]),
                    json.dumps({"succession_is_causality": False, "created_at": now}, ensure_ascii=False),
                    "universal_history",
                )
            )

        for idx, (eid, label, period_id, year, region, writing) in enumerate(FRIEZE_EVENTS):
            payload = {
                "id": eid,
                "label": label,
                "domain": "universal_history",
                "period_id": period_id,
                "year": year,
                "time_interval": [year, year],
                "region": region,
                "writing_or_symbolic_system": writing,
                "succession_is_causality": False,
                "frieze_version": "1.05",
                "created_at": now,
            }
            node_rows.append((eid, "historical_event", json.dumps(payload, ensure_ascii=False), now))
            edge_rows.append(
                (
                    stable_identifier("v105-evp", eid, period_id),
                    eid,
                    "OCCURS_IN_PERIOD_V105",
                    period_id,
                    json.dumps(["chronology", "event", region]),
                    json.dumps({"year": year, "created_at": now}, ensure_ascii=False),
                    "universal_history",
                )
            )
            if tree34_ids:
                t_id = tree34_ids[idx % len(tree34_ids)]
                edge_rows.append(
                    (
                        stable_identifier("v105-t34", eid, t_id),
                        eid,
                        "LINKED_TO_TREE34_V105",
                        t_id,
                        json.dumps(["tree34", "universal_history"]),
                        json.dumps({"created_at": now}, ensure_ascii=False),
                        "universal_history",
                    )
                )

        for src, tgt, mechanism in TRANSMISSION_LINKS:
            edge_rows.append(
                (
                    stable_identifier("v105-tx", src, tgt),
                    src,
                    "KNOWLEDGE_TRANSMISSION_V105",
                    tgt,
                    json.dumps(["transmission", "universal_history"]),
                    json.dumps({"mechanism": mechanism, "succession_is_causality": False, "created_at": now}, ensure_ascii=False),
                    "universal_history",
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
        periods_total = conn.execute("SELECT COUNT(*) FROM nodes WHERE kind = 'historical_period'").fetchone()[0]
        events_total = conn.execute("SELECT COUNT(*) FROM nodes WHERE kind = 'historical_event'").fetchone()[0]
    finally:
        conn.close()

    if persist_manifest:
        CANONICAL_REVISIONS_DIR.mkdir(parents=True, exist_ok=True)
        (CANONICAL_REVISIONS_DIR / "rev_v105.json").write_text(
            json.dumps(
                {
                    "version": "1.05",
                    "timestamp": utc_now(),
                    "canonical_db_path": str(db_p),
                    "canonical_nodes": after_nodes,
                    "canonical_relations": after_edges,
                    "historical_periods_total": periods_total,
                    "historical_events_total": events_total,
                    "doctrine": "PERMANENT_CANONICAL_PERSISTENCE_V057+_AND_UNIFIED_RUNTIME_V086+",
                    "per_version_sqlite_copies": 0,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        manifest = json.loads(CANONICAL_MANIFEST_PATH.read_text(encoding="utf-8")) if CANONICAL_MANIFEST_PATH.exists() else {}
        manifest["current_version"] = "1.05"
        manifest["updated_at"] = utc_now()
        manifest["canonical_nodes"] = after_nodes
        manifest["canonical_relations"] = after_edges
        revs = manifest.get("revisions") or []
        if "rev_v105.json" not in revs:
            revs.append("rev_v105.json")
        manifest["revisions"] = revs
        CANONICAL_MANIFEST_PATH.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    return {
        "status": "OK",
        "version": "1.05",
        "before_nodes": before_nodes,
        "after_nodes": after_nodes,
        "delta_nodes": after_nodes - before_nodes,
        "before_edges": before_edges,
        "after_edges": after_edges,
        "delta_edges": after_edges - before_edges,
        "periods_seeded": len(FRIEZE_PERIODS),
        "events_seeded": len(FRIEZE_EVENTS),
        "historical_periods_total": periods_total,
        "historical_events_total": events_total,
        "seven_temporalities_count": len(SEVEN_TEMPORALITIES),
        "tree34_trees_linked": min(len(tree34_ids), len(FRIEZE_EVENTS)),
        "succession_is_causality": False,
    }
