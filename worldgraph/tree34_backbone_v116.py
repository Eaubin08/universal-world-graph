"""UWG V1.16 — Tree34 Structural Backbone & Multi-Evidence Semantic Consolidation Layer.

Builds Tree34 as the genuine structural skeleton of Universal World Graph in a derived
SQLite layer (artifacts/v1.16/uwg_v116_tree34_backbone.sqlite3), strictly read-only
against data/canonical/worldgraph.sqlite3 (FREEZE=HOLD, KX108=UNCHANGED, zero deletion,
zero merging, zero invented relations).

Exploits:
- The historical Tree34 corpus (taxonomy_registry, 8 taxonomy_category, 34 taxonomy_tree,
  34 taxonomy_tree_variant_entry, 85 HAS_VERSIONED_COGNITIVE_TREE_MEMBERSHIP, LINKED_TO_TREE34_*)
- Native memory structures (memory_payload_canonical_v027, memory_payload_reference_v027.source_record_id,
  SymbolRecord.referenced_ids, NATIVE_MEMORY_REFERENCES, ARS/ARD/Fractal/Continuum)
- Ouroboros exploration paths & steps (exploration_path.start_record_ids/end_record_ids,
  exploration_step.from_ids/input_ids/exploration_id, HAS_EXPLORATION_PATH)
- Proofs, evidence & provenance (evidence.claim_id, SOURCE_FOR, HAS_SOURCE_ASSERTION,
  SOURCE_SUPPORTS_PROPOSITION_CANDIDATE, independence_assessment, provenance)
- Enriched & derived knowledge lineages (enriched_knowledge_v067..v075.source_id/discipline,
  transformed_and_deepened_*, SHARES_CONCEPT, MODEL_USES_PROPOSITION, CONDITIONED_BY, IS_A)
"""
from __future__ import annotations

import json
import sqlite3
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .canonical_storage import CANONICAL_DB_PATH
from .contracts import utc_now

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BACKBONE_PATH = ROOT / "artifacts" / "v1.16" / "uwg_v116_tree34_backbone.sqlite3"

# Canonical structural branches anchored directly to each Tree34's historical documentary definition
TREE34_BRANCH_CATALOG: dict[int, list[tuple[str, str]]] = {
    1: [("T01.B1_ONTOLOGIE_HUMAINE", "Ontologie de base et paramètres humains/biologiques")],
    2: [("T02.B1_ESPACE_TRAVAIL_GLOBAL", "Dynamiques de conscience et monitoring interne")],
    3: [("T03.B1_OBSERVATION_MESURE", "Encodage sensoriel, observations et mesures empiriques")],
    4: [("T04.B1_MAPPING_SEMANTIQUE", "Mapping sémantique initial et propositions de sens")],
    5: [("T05.B1_IDENTITE_CONTINUITE", "Persistance de l'auto-référence et continuité identitaire")],
    6: [("T06.B1_DECODAGE_COMPREHENSION", "Décodage logique, parsing sémantique et compréhension")],
    7: [("T07.B1_TAXONOMIE_ORGANISATION", "Taxonomie, organisation systémique et catalogues")],
    8: [("T08.B1_MODELISATION_HYPOTHESES", "Simulation abstraite, modélisation conceptuelle et hypothèses")],
    9: [("T09.B1_RESOLUTION_HEURISTIQUE", "Résolution algorithmique, IA cognitive et expériences méthodologiques")],
    10: [
        ("T10.B1_CADRES_LINGUISTIQUES", "Cadres linguistiques et clauses analysées"),
        ("T10.B2_STRUCTURES_APPRISES", "Structures linguistiques apprises et étymologie"),
        ("T10.B3_ENCODAGE_SYMBOLIQUE", "Encodage symbolique, expressions mathématiques et symboles"),
    ],
    11: [
        ("T11.B1_LOIS_MODELES_EQUATIONS", "Lois scientifiques, modèles explicatifs et expressions formelles"),
        ("T11.B2_CONNAISSANCES_DISCIPLINAIRES", "Connaissances empiriques et entités scientifiques par discipline"),
        ("T11.B3_METHODES_SCIENTIFIQUES", "Méthodes, calculs et simulations scientifiques"),
    ],
    12: [
        ("T12.B1_OUTILS_SYSTEMES_PROCEDES", "Systèmes techniques, ingénierie, électronique et calcul"),
        ("T12.B2_OPERATIONALISATION_METHODES", "Opérationnalisation technique et compositions de méthodes"),
    ],
    13: [("T13.B1_VECTEURS_ESTHETIQUES", "Création symbolique non-linéaire et esthétique")],
    14: [("T14.B1_FONDEMENTS_LOGIQUES", "Examen critique, logique et philosophie du savoir")],
    15: [("T15.B1_DIMENSIONS_METAPHYSIQUES", "Dimensions métaphysiques et quêtes de sens")],
    16: [("T16.B1_INTERACTIONS_DUALES", "Interfaces et protocoles relationnels entre unités")],
    17: [("T17.B1_COLLECTIF_GEOPOLITIQUE", "Dynamiques collectives, sociétés et enjeux géopolitiques")],
    18: [("T18.B1_SOURCES_TRANSMISSION", "Sources documentaires, citations et transfert asynchrone du savoir")],
    19: [("T19.B1_CULTURE_HERITAGES", "Acquis collectifs, normes et héritages culturels")],
    20: [("T20.B1_EXECUTION_ACTION", "Exécution de méthodes, étapes opératoires et actions")],
    21: [("T21.B1_SYNTHESE_CREATION", "Synthèses originales, connaissances dérivées et compositions nouvelles")],
    22: [("T22.B1_TRANSFORMATION_MUTATION", "Transformations structurelles, approfondissements et dynamiques")],
    23: [("T23.B1_CHRONOLOGIE_TEMPS", "Cadre chronologique, séquentialité et temporalités")],
    24: [
        ("T24.B1_MEMOIRE_CANONIQUE_NATIVE", "Payloads mémoire canoniques natifs (v0.27+)"),
        ("T24.B2_REFERENCES_MEMOIRE", "Références mémoire vers les fiches sources"),
        ("T24.B3_FRACTAL_ARS_ARD_CONTINUUM", "Représentations fractales, ARS, ARD, MemZum et Continuum"),
    ],
    25: [("T25.B1_HISTOIRE_TRAJECTOIRES", "Périodes historiques, événements mondiaux et trajectoires longues")],
    26: [("T26.B1_COHERENCE_INVARIANTS", "Structures canoniques, invariants, symétries et cohérence inter-arbres")],
    27: [
        ("T27.B1_PREUVES_EMPIRIQUES", "Preuves documentaires, extraits vérifiés et assertions étayées"),
        ("T27.B2_PROVENANCE_INDEPENDANCE", "Provenances, évaluations d'indépendance et audits épistémiques"),
    ],
    28: [("T28.B1_VALEUR_PRIORITES", "Hiérarchisation d'importance et critères de valeur")],
    29: [("T29.B1_FINALITE_OBJECTIFS", "Vecteurs d'intention, objectifs et lacunes de connaissance")],
    30: [("T30.B1_SYNTHESE_COGNITIVE_OBSIDIA", "Architecture cognitive globale et intégration Obsidia")],
    31: [
        ("T31.B1_CHEMINS_OUROBOROS", "Chemins d'exploration Ouroboros et trajectoires"),
        ("T31.B2_ETAPES_FLUX_DYNAMIQUES", "Étapes d'exploration et candidats de chemins dynamiques"),
    ],
    32: [("T32.B1_CONNEXIONS_PONTS_SYNAPTIQUES", "Cartographie des ponts inter-domaines et inter-arbres")],
    33: [("T33.B1_OPTIMISATION_EFFICIENCE", "Optimisation algorithmique et efficience computationnelle")],
    34: [("T34.B1_STABILITE_HOMEOSTASIE", "Homéostasie, rétroaction, régulation et équilibres")],
}

# Structural family specification: maps UWG native object kinds to (family_code, family_label_fr, [(tree_id, branch_id)], why_fr)
# NOTE: Generic kinds (entity, concept, assertion, knowledge, derived_knowledge, etc.) are intentionally NOT given a blanket tree here —
# they MUST earn their tree(s) from canonical Tree34 edges, explicit disciplines/domains, or corroborated structural pointers/edges!
STRUCTURAL_KIND_FAMILIES: dict[str, tuple[str, str, list[tuple[int, str]], str]] = {
    # Taxonomie canonique Tree34
    "taxonomy_tree": ("FAM_TREE34_CORE", "Référentiel Tree34", [], "Racine canonique des 34 arbres Obsidia."),
    "taxonomy_category": ("FAM_TREE34_CORE", "Référentiel Tree34", [(7, "T07.B1_TAXONOMIE_ORGANISATION")], "Catégorie canonique regroupant les arbres Tree34."),
    "taxonomy_tree_variant_entry": ("FAM_TREE34_CORE", "Référentiel Tree34", [], "Entrée de variante versionnée d'un arbre Tree34."),
    "taxonomy_registry": ("FAM_TREE34_CORE", "Référentiel Tree34", [(7, "T07.B1_TAXONOMIE_ORGANISATION"), (30, "T30.B1_SYNTHESE_COGNITIVE_OBSIDIA")], "Registre canonique global des 34 arbres."),
    "taxonomy_registry_variant": ("FAM_TREE34_CORE", "Référentiel Tree34", [(7, "T07.B1_TAXONOMIE_ORGANISATION")], "Variante versionnée du registre Tree34."),

    # Langage & Sémantique
    "linguistic_frame": ("FAM_LANGUAGE", "Langage & Parsing Sémantique", [(10, "T10.B1_CADRES_LINGUISTIQUES"), (6, "T06.B1_DECODAGE_COMPREHENSION")], "Cadre linguistique et parsing de clauses (T10 Langage + T06 Compréhension)."),
    "LearnedLinguisticStructure": ("FAM_LANGUAGE", "Langage & Parsing Sémantique", [(10, "T10.B2_STRUCTURES_APPRISES"), (6, "T06.B1_DECODAGE_COMPREHENSION")], "Structure linguistique apprise pour décodage sémantique."),
    "semantic_proposition": ("FAM_SEMANTIC_PROP", "Propositions Sémantiques", [(4, "T04.B1_MAPPING_SEMANTIQUE"), (10, "T10.B1_CADRES_LINGUISTIQUES")], "Proposition structurée portant le sens sémantique initial."),
    "semantic_knowledge_candidate": ("FAM_SEMANTIC_PROP", "Propositions Sémantiques", [(4, "T04.B1_MAPPING_SEMANTIQUE"), (8, "T08.B1_MODELISATION_HYPOTHESES")], "Candidat de connaissance issu de l'interprétation sémantique."),
    "SymbolRecord": ("FAM_SYMBOLIC", "Représentations Symboliques", [(10, "T10.B3_ENCODAGE_SYMBOLIQUE"), (24, "T24.B3_FRACTAL_ARS_ARD_CONTINUUM")], "Enregistrement symbolique natif reliant représentation et mémoire."),
    "etymology": ("FAM_LANGUAGE", "Langage & Parsing Sémantique", [(10, "T10.B2_STRUCTURES_APPRISES"), (25, "T25.B1_HISTOIRE_TRAJECTOIRES")], "Trajectoire historique et linguistique des mots."),

    # Preuves, Sources, Provenances & Indépendance
    "evidence": ("FAM_PROOFS_SOURCES", "Preuves & Vérification", [(27, "T27.B1_PREUVES_EMPIRIQUES")], "Extrait de preuve empirique confrontant une assertion à une source (claim_id)."),
    "assertion_evidence": ("FAM_PROOFS_SOURCES", "Preuves & Vérification", [(27, "T27.B1_PREUVES_EMPIRIQUES")], "Lien probant entre assertion et preuve."),
    "independence_assessment": ("FAM_PROOFS_SOURCES", "Preuves & Vérification", [(27, "T27.B2_PROVENANCE_INDEPENDANCE"), (26, "T26.B1_COHERENCE_INVARIANTS")], "Évaluation épistémique d'indépendance des sources."),
    "provenance": ("FAM_PROOFS_SOURCES", "Preuves & Vérification", [(27, "T27.B2_PROVENANCE_INDEPENDANCE"), (18, "T18.B1_SOURCES_TRANSMISSION")], "Chaîne de provenance assurant la traçabilité de transmission."),
    "origin": ("FAM_PROOFS_SOURCES", "Preuves & Vérification", [(18, "T18.B1_SOURCES_TRANSMISSION"), (27, "T27.B2_PROVENANCE_INDEPENDANCE")], "Origine documentaire rapportée par les sources."),
    "source": ("FAM_PROOFS_SOURCES", "Preuves & Vérification", [(18, "T18.B1_SOURCES_TRANSMISSION"), (27, "T27.B2_PROVENANCE_INDEPENDANCE")], "Source documentaire transmettant le savoir."),
    "bibliographic_record": ("FAM_PROOFS_SOURCES", "Preuves & Vérification", [(18, "T18.B1_SOURCES_TRANSMISSION"), (25, "T25.B1_HISTOIRE_TRAJECTOIRES")], "Notice bibliographique de transmission."),
    "citation": ("FAM_PROOFS_SOURCES", "Preuves & Vérification", [(18, "T18.B1_SOURCES_TRANSMISSION"), (27, "T27.B1_PREUVES_EMPIRIQUES")], "Citation explicite d'une source."),

    # Mémoire Native & Représentations (ARS/ARD/Fractal/Continuum)
    "memory_payload_canonical_v027": ("FAM_NATIVE_MEMORY", "Mémoire Native & Représentations", [(24, "T24.B1_MEMOIRE_CANONIQUE_NATIVE")], "Payload mémoire canonique indexé et vérifié par SHA-256."),
    "memory_payload_reference_v027": ("FAM_NATIVE_MEMORY", "Mémoire Native & Représentations", [(24, "T24.B2_REFERENCES_MEMOIRE")], "Référence mémoire pointant vers un source_record_id et un canonical_id."),
    "MemoryRepresentation": ("FAM_NATIVE_MEMORY", "Mémoire Native & Représentations", [(24, "T24.B3_FRACTAL_ARS_ARD_CONTINUUM")], "Représentation mémoire native partagée."),
    "fractal_memory": ("FAM_NATIVE_MEMORY", "Mémoire Native & Représentations", [(24, "T24.B3_FRACTAL_ARS_ARD_CONTINUUM"), (26, "T26.B1_COHERENCE_INVARIANTS")], "Mémoire fractale multi-échelle."),
    "fractal_structure": ("FAM_STRUCTURES", "Structures & Invariants", [(26, "T26.B1_COHERENCE_INVARIANTS"), (24, "T24.B3_FRACTAL_ARS_ARD_CONTINUUM")], "Structure fractale invariante d'échelle."),
    "ars_representation": ("FAM_NATIVE_MEMORY", "Mémoire Native & Représentations", [(24, "T24.B3_FRACTAL_ARS_ARD_CONTINUUM"), (26, "T26.B1_COHERENCE_INVARIANTS")], "Représentation native ARS."),
    "ARSRepresentation": ("FAM_NATIVE_MEMORY", "Mémoire Native & Représentations", [(24, "T24.B3_FRACTAL_ARS_ARD_CONTINUUM"), (26, "T26.B1_COHERENCE_INVARIANTS")], "Représentation native ARS."),
    "ard_state": ("FAM_NATIVE_MEMORY", "Mémoire Native & Représentations", [(24, "T24.B3_FRACTAL_ARS_ARD_CONTINUUM"), (34, "T34.B1_STABILITE_HOMEOSTASIE")], "État dynamique natif ARD."),
    "ARDState": ("FAM_NATIVE_MEMORY", "Mémoire Native & Représentations", [(24, "T24.B3_FRACTAL_ARS_ARD_CONTINUUM"), (34, "T34.B1_STABILITE_HOMEOSTASIE")], "État dynamique natif ARD."),
    "continuum_transition": ("FAM_NATIVE_MEMORY", "Mémoire Native & Représentations", [(24, "T24.B3_FRACTAL_ARS_ARD_CONTINUUM"), (22, "T22.B1_TRANSFORMATION_MUTATION")], "Transition mémoire Continuum."),
    "PointCloudRecord": ("FAM_NATIVE_MEMORY", "Mémoire Native & Représentations", [(24, "T24.B3_FRACTAL_ARS_ARD_CONTINUUM"), (11, "T11.B1_LOIS_MODELES_EQUATIONS")], "Nuage de points multidimensionnel."),

    # Chemins & Explorations Ouroboros
    "exploration_path": ("FAM_OUROBOROS", "Chemins & Explorations Ouroboros", [(31, "T31.B1_CHEMINS_OUROBOROS"), (32, "T32.B1_CONNEXIONS_PONTS_SYNAPTIQUES")], "Chemin d'exploration Ouroboros reliant start_record_ids à end_record_ids."),
    "exploration_step": ("FAM_OUROBOROS", "Chemins & Explorations Ouroboros", [(31, "T31.B2_ETAPES_FLUX_DYNAMIQUES"), (20, "T20.B1_EXECUTION_ACTION")], "Étape opératoire d'une trajectoire d'exploration Ouroboros."),
    "dynamic_path_candidate": ("FAM_OUROBOROS", "Chemins & Explorations Ouroboros", [(31, "T31.B2_ETAPES_FLUX_DYNAMIQUES"), (32, "T32.B1_CONNEXIONS_PONTS_SYNAPTIQUES")], "Candidat de chemin dynamique inter-enregistrements."),
    "path": ("FAM_OUROBOROS", "Chemins & Explorations Ouroboros", [(31, "T31.B1_CHEMINS_OUROBOROS")], "Chemin persisté de circulation de l'information."),
    "method_trajectory": ("FAM_OUROBOROS", "Chemins & Explorations Ouroboros", [(31, "T31.B1_CHEMINS_OUROBOROS"), (20, "T20.B1_EXECUTION_ACTION")], "Trajectoire d'application de méthodes."),
    "knowledge_gap": ("FAM_OUROBOROS", "Chemins & Explorations Ouroboros", [(29, "T29.B1_FINALITE_OBJECTIFS"), (8, "T08.B1_MODELISATION_HYPOTHESES")], "Lacune identifiée orientant l'objectif d'exploration."),

    # Science, Lois, Équations, Observations & Méthodes
    "mathematical_expression": ("FAM_SCIENCE_MATH", "Science, Lois & Modèles", [(11, "T11.B1_LOIS_MODELES_EQUATIONS"), (10, "T10.B3_ENCODAGE_SYMBOLIQUE")], "Expression mathématique formelle."),
    "math_expression_segment": ("FAM_SCIENCE_MATH", "Science, Lois & Modèles", [(11, "T11.B1_LOIS_MODELES_EQUATIONS"), (10, "T10.B3_ENCODAGE_SYMBOLIQUE")], "Segment mathématique formel."),
    "scientific_law": ("FAM_SCIENCE_MATH", "Science, Lois & Modèles", [(11, "T11.B1_LOIS_MODELES_EQUATIONS"), (26, "T26.B1_COHERENCE_INVARIANTS")], "Loi scientifique formalisée."),
    "explanatory_model": ("FAM_SCIENCE_MATH", "Science, Lois & Modèles", [(11, "T11.B1_LOIS_MODELES_EQUATIONS"), (8, "T08.B1_MODELISATION_HYPOTHESES")], "Modèle explicatif scientifique."),
    "observation": ("FAM_SCIENCE_MATH", "Science, Lois & Modèles", [(3, "T03.B1_OBSERVATION_MESURE"), (11, "T11.B2_CONNAISSANCES_DISCIPLINAIRES")], "Observation empirique issue de la perception/mesure."),
    "measurement": ("FAM_SCIENCE_MATH", "Science, Lois & Modèles", [(3, "T03.B1_OBSERVATION_MESURE"), (11, "T11.B2_CONNAISSANCES_DISCIPLINAIRES")], "Mesure quantitative."),
    "method": ("FAM_METHODS", "Méthodes & Savoir-faire", [(12, "T12.B2_OPERATIONALISATION_METHODES"), (20, "T20.B1_EXECUTION_ACTION")], "Méthode opératoire capitalisée."),
    "scientific_method": ("FAM_METHODS", "Méthodes & Savoir-faire", [(11, "T11.B3_METHODES_SCIENTIFIQUES"), (12, "T12.B2_OPERATIONALISATION_METHODES")], "Méthode scientifique vérifiable."),
    "cognitive_method_step_execution": ("FAM_METHODS", "Méthodes & Savoir-faire", [(9, "T09.B1_RESOLUTION_HEURISTIQUE"), (20, "T20.B1_EXECUTION_ACTION")], "Exécution d'une étape cognitive/algorithmique."),
    "cognitive_method_experience": ("FAM_METHODS", "Méthodes & Savoir-faire", [(9, "T09.B1_RESOLUTION_HEURISTIQUE"), (24, "T24.B1_MEMOIRE_CANONIQUE_NATIVE")], "Expérience méthodologique mémorisée."),
    "canonical_structure": ("FAM_STRUCTURES", "Structures & Invariants", [(26, "T26.B1_COHERENCE_INVARIANTS"), (11, "T11.B1_LOIS_MODELES_EQUATIONS")], "Structure canonique transversale."),
    "structure_transformation": ("FAM_STRUCTURES", "Structures & Invariants", [(22, "T22.B1_TRANSFORMATION_MUTATION"), (26, "T26.B1_COHERENCE_INVARIANTS")], "Transformation entre structures."),

    # Histoire, Chronologie & Géopolitique
    "historical_period": ("FAM_FRIEZE_HISTORY", "Chronologie & Histoire Universelle", [(25, "T25.B1_HISTOIRE_TRAJECTOIRES"), (23, "T23.B1_CHRONOLOGIE_TEMPS")], "Grande période chronologique de la frise universelle."),
    "historical_event": ("FAM_FRIEZE_HISTORY", "Chronologie & Histoire Universelle", [(25, "T25.B1_HISTOIRE_TRAJECTOIRES"), (23, "T23.B1_CHRONOLOGIE_TEMPS")], "Événement ou découverte datée dans la frise universelle."),
    "world_event": ("FAM_FRIEZE_HISTORY", "Chronologie & Histoire Universelle", [(25, "T25.B1_HISTOIRE_TRAJECTOIRES"), (23, "T23.B1_CHRONOLOGIE_TEMPS")], "Événement du monde historique."),
    "geopolitical_problem": ("FAM_GEOPOLITICS", "Géopolitique & Collectif", [(17, "T17.B1_COLLECTIF_GEOPOLITIQUE"), (34, "T34.B1_STABILITE_HOMEOSTASIE")], "Enjeu géopolitique affectant collectifs et stabilité."),

    # Connaissances enrichies (V0.67-V0.75) -> rattachées à Transformation + discipline réelle via source_id
    "enriched_knowledge_v067": ("FAM_ENRICHED_TRANSFORM", "Transformations & Approfondissements", [(22, "T22.B1_TRANSFORMATION_MUTATION")], "Approfondissement structurel V0.67 relié à son source_id."),
    "enriched_knowledge_v068": ("FAM_ENRICHED_TRANSFORM", "Transformations & Approfondissements", [(22, "T22.B1_TRANSFORMATION_MUTATION")], "Approfondissement structurel V0.68 relié à son source_id."),
    "enriched_knowledge_v069": ("FAM_ENRICHED_TRANSFORM", "Transformations & Approfondissements", [(22, "T22.B1_TRANSFORMATION_MUTATION")], "Approfondissement structurel V0.69 relié à son source_id."),
    "enriched_knowledge_v070": ("FAM_ENRICHED_TRANSFORM", "Transformations & Approfondissements", [(22, "T22.B1_TRANSFORMATION_MUTATION")], "Approfondissement structurel V0.70 relié à son source_id."),
    "enriched_knowledge_v071": ("FAM_ENRICHED_TRANSFORM", "Transformations & Approfondissements", [(22, "T22.B1_TRANSFORMATION_MUTATION")], "Approfondissement structurel V0.71 relié à son source_id."),
    "enriched_knowledge_v075": ("FAM_ENRICHED_TRANSFORM", "Transformations & Approfondissements", [(22, "T22.B1_TRANSFORMATION_MUTATION")], "Approfondissement structurel V0.75 relié à son source_id."),
}

# Explicit discipline/domain -> (tree_id, branch_id) for corroboration & discipline-anchored nodes (NO catch-all!)
DISCIPLINE_TO_BRANCH: list[tuple[tuple[str, ...], list[tuple[int, str]]]] = [
    (("physic", "quantum", "electromag", "thermo", "optic", "relativ", "mechanic", "cosmo", "astro", "math", "algebra", "geometr", "topolog", "spectral", "metrolog", "chem", "molecul", "cataly", "kinet", "biolog", "ecolog", "evolut", "biodivers", "palaeont", "genet", "hydrolog", "earth", "geolog", "climat", "weather", "ocean", "science"), [(11, "T11.B2_CONNAISSANCES_DISCIPLINAIRES")]),
    (("technolog", "engineer", "system", "computer", "comput", "software", "hardware", "semiconductor", "vlsi", "lithograph", "biotech", "crispr", "fiber", "laser", "steam", "internet", "tcp"), [(12, "T12.B1_OUTILS_SYSTEMES_PROCEDES")]),
    (("artificial_intelligence", "machine_learning", "neural", "transformer", "cognitive", "agi"), [(9, "T09.B1_RESOLUTION_HEURISTIQUE"), (30, "T30.B1_SYNTHESE_COGNITIVE_OBSIDIA")]),
    (("geopolit", "sovereign", "deterrence", "treaty", "social", "politic", "econom", "law", "governance", "commons"), [(17, "T17.B1_COLLECTIF_GEOPOLITIQUE"), (16, "T16.B1_INTERACTIONS_DUALES")]),
    (("histor", "civiliz", "archaeo", "world_history", "universal_history", "knowledge_history"), [(25, "T25.B1_HISTOIRE_TRAJECTOIRES"), (23, "T23.B1_CHRONOLOGIE_TEMPS")]),
    (("linguist", "writing", "etymolog", "language", "lexical", "grammar"), [(10, "T10.B1_CADRES_LINGUISTIQUES")]),
    (("philosoph", "logic"), [(14, "T14.B1_FONDEMENTS_LOGIQUES")]),
    (("art", "aesthetic", "music", "literature"), [(13, "T13.B1_VECTEURS_ESTHETIQUES")]),
    (("culture", "anthropolog", "heritage"), [(19, "T19.B1_CULTURE_HERITAGES")]),
    (("evidence", "epistem", "provenance", "verif", "alignment"), [(27, "T27.B2_PROVENANCE_INDEPENDANCE")]),
    (("stabilit", "feedback", "regulat", "equilibr", "homeostas"), [(34, "T34.B1_STABILITE_HOMEOSTASIE")]),
    (("invarian", "symmetr", "conserv", "isomorph", "coheren"), [(26, "T26.B1_COHERENCE_INVARIANTS")]),
    (("optimiz", "efficien"), [(33, "T33.B1_OPTIMISATION_EFFICIENCE")]),
    (("human", "medicin", "anatomy"), [(1, "T01.B1_ONTOLOGIE_HUMAINE")]),
]

CANONICAL_TREE34_EDGE_PREDS = frozenset({
    "HAS_VERSIONED_COGNITIVE_TREE_MEMBERSHIP",
    "MEMBER_OF_VERSIONED_TREE_CATEGORY",
    "SAME_ID_NAME_ACROSS_VERSIONED_REGISTRIES",
    "LINKED_TO_TREE34_V105",
    "LINKED_TO_TREE34_V106",
    "LINKED_TO_TREE34_V107",
})


def _as_id_list(val: Any) -> list[str]:
    if isinstance(val, list):
        return [str(x) for x in val if isinstance(x, (str, int)) and str(x).strip()]
    if isinstance(val, str):
        s = val.strip()
        if not s:
            return []
        if s.startswith("["):
            try:
                parsed = json.loads(s.replace("'", '"'))
                if isinstance(parsed, list):
                    return [str(x) for x in parsed if str(x).strip()]
            except Exception:
                return []
        return [s]
    return []


def _match_discipline_branches(text: str) -> list[tuple[int, str]]:
    if not text:
        return []
    low = text.strip().lower()
    if low in {"general", "unknown", "none", "default", "unclassified", ""}:
        return []
    out: list[tuple[int, str]] = []
    seen: set[tuple[int, str]] = set()
    for kws, pairs in DISCIPLINE_TO_BRANCH:
        if any(kw in low for kw in kws):
            for pair in pairs:
                if pair not in seen:
                    seen.add(pair)
                    out.append(pair)
    return out


def build_tree34_semantic_backbone_v116(
    canonical_db_path: str | Path = CANONICAL_DB_PATH,
    backbone_db_path: str | Path = DEFAULT_BACKBONE_PATH,
    *,
    report_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Construct the V1.16 Tree34 semantic backbone in a derived SQLite layer (strictly read-only on canonical DB)."""
    t0 = time.perf_counter()
    canonical_db = Path(canonical_db_path).resolve()
    backbone_db = Path(backbone_db_path).resolve()
    backbone_db.parent.mkdir(parents=True, exist_ok=True)
    rep_dir = Path(report_dir).resolve() if report_dir else backbone_db.parent
    rep_dir.mkdir(parents=True, exist_ok=True)

    before_bytes = canonical_db.stat().st_size
    conn = sqlite3.connect(f"file:{canonical_db.as_posix()}?mode=ro", uri=True)

    try:
        # 1. Load canonical Tree34 registry, categories, trees, and variants
        variant_runtime: dict[int, str] = {}
        variant_to_num: dict[str, int] = {}
        for vid, raw in conn.execute("SELECT id, payload FROM nodes WHERE kind='taxonomy_tree_variant_entry'"):
            p = json.loads(raw) if raw else {}
            if str(p.get("tree_id", "")).isdigit():
                tn = int(p["tree_id"])
                variant_to_num[vid] = tn
                variant_runtime[tn] = str(p.get("runtime_domain") or "")

        trees_by_num: dict[int, dict[str, Any]] = {}
        tree_node_to_num: dict[str, int] = {}
        for tid, raw in conn.execute("SELECT id, payload FROM nodes WHERE kind='taxonomy_tree'"):
            p = json.loads(raw) if raw else {}
            tn = int(p["tree_id"]) if str(p.get("tree_id", "")).isdigit() else 0
            if tn <= 0:
                continue
            trees_by_num[tn] = {
                "tree_id": tn,
                "tree_code": f"T{tn:02d}",
                "tree_node_id": tid,
                "tree_name": str(p.get("name") or p.get("label") or tid),
                "category_id": str(p.get("category_id") or ""),
                "category_name": str(p.get("category_name") or ""),
                "runtime_domain": variant_runtime.get(tn, ""),
                "documentary_definition": str(p.get("documentary_definition") or ""),
                "branches": [
                    {"branch_id": bid, "branch_label": blbl}
                    for bid, blbl in TREE34_BRANCH_CATALOG.get(tn, [(f"T{tn:02d}.B1_RACINE", "Branche principale")])
                ],
            }
            tree_node_to_num[tid] = tn

        # 2. Single streaming scan of ALL 208,346 nodes:
        #    Collect native internal pointers (claim_id, source_record_id, canonical_id, source_id,
        #    start_record_ids/end_record_ids, from_ids/input_ids/exploration_id, referenced_ids, provenance_ids)
        #    AND evidence signals per (node_id, tree_id)
        node_ids: set[str] = set()
        node_kind: dict[str, str] = {}
        node_label: dict[str, str] = {}
        node_domain: dict[str, str] = {}
        kind_counts: Counter[str] = Counter()

        # Evidence accumulator: (node_id, tree_id) -> {"branch": str, "evidences": set[str], "provenance": list[str], "canonical_established": bool}
        ev_map: dict[tuple[str, int], dict[str, Any]] = {}

        def _add_evidence(nid: str, tid: int, branch_id: str, ev_type: str, prov_ref: str = "", *, established: bool = False) -> None:
            if tid not in trees_by_num:
                return
            key = (nid, tid)
            rec = ev_map.get(key)
            if rec is None:
                rec = {
                    "branch_id": branch_id,
                    "evidences": set(),
                    "provenance": [],
                    "canonical_established": False,
                }
                ev_map[key] = rec
            if established:
                rec["canonical_established"] = True
            rec["evidences"].add(ev_type)
            if prov_ref and len(rec["provenance"]) < 4 and prov_ref not in rec["provenance"]:
                rec["provenance"].append(prov_ref)

        # Native internal pointers to resolve in Pass 2 (after all node_ids are known)
        # (src_nid, pointer_type, target_nid)
        native_pointers: list[tuple[str, str, str]] = []
        ouroboros_paths: list[tuple[str, list[str], list[str], str]] = []  # (path_id, starts, ends, label)

        cur = conn.execute("SELECT id, kind, payload FROM nodes")
        total_nodes = 0
        while True:
            batch = cur.fetchmany(5000)
            if not batch:
                break
            for nid, kind, raw in batch:
                total_nodes += 1
                node_ids.add(nid)
                node_kind[nid] = kind
                kind_counts[kind] += 1
                try:
                    p = json.loads(raw) if raw else {}
                    if not isinstance(p, dict):
                        p = {}
                except Exception:
                    p = {}

                lbl = str(p.get("label") or p.get("name") or p.get("title") or p.get("concept") or "").strip()
                if lbl:
                    node_label[nid] = lbl[:120]

                dom_hint = str(p.get("domain") or p.get("discipline") or p.get("semantic_domain") or "").strip()
                if dom_hint:
                    node_domain[nid] = dom_hint

                # Canonical Tree34 core nodes -> ESTABLISHED_CANONICAL
                if nid in tree_node_to_num:
                    tn = tree_node_to_num[nid]
                    b0 = TREE34_BRANCH_CATALOG[tn][0][0]
                    _add_evidence(nid, tn, b0, "canonical_tree34_root", nid, established=True)
                elif nid in variant_to_num:
                    tn = variant_to_num[nid]
                    b0 = TREE34_BRANCH_CATALOG[tn][0][0]
                    _add_evidence(nid, tn, b0, "canonical_tree34_variant", nid, established=True)
                elif kind == "taxonomy_category":
                    for t_str in _as_id_list(p.get("tree_ids")):
                        if t_str.isdigit():
                            tn = int(t_str)
                            if tn in trees_by_num:
                                _add_evidence(nid, tn, TREE34_BRANCH_CATALOG[tn][0][0], "canonical_tree34_category", nid, established=True)
                elif kind == "taxonomy_registry":
                    _add_evidence(nid, 7, "T07.B1_TAXONOMIE_ORGANISATION", "canonical_tree34_registry", nid, established=True)
                    _add_evidence(nid, 30, "T30.B1_SYNTHESE_COGNITIVE_OBSIDIA", "canonical_tree34_registry", nid, established=True)

                # Native family structural role signal (1 evidence -> CANDIDATE_UNVERIFIED unless corroborated!)
                fam_spec = STRUCTURAL_KIND_FAMILIES.get(kind)
                if fam_spec and fam_spec[2]:
                    for tn, bid in fam_spec[2]:
                        _add_evidence(nid, tn, bid, f"native_kind_role:{kind}", kind)

                # Explicit discipline/domain signal (1 independent evidence)
                if dom_hint:
                    for tn, bid in _match_discipline_branches(dom_hint):
                        _add_evidence(nid, tn, bid, f"explicit_discipline:{dom_hint[:40]}", dom_hint[:60])

                # Extract native internal structural pointers (Ouroboros, Native Memory, Proofs, Enriched)
                if kind == "memory_payload_reference_v027":
                    for ref in _as_id_list(p.get("source_record_id")):
                        native_pointers.append((nid, "NATIVE_MEMORY_SOURCE_RECORD", ref))
                    for ref in _as_id_list(p.get("canonical_id")):
                        native_pointers.append((nid, "NATIVE_MEMORY_CANONICAL_PAYLOAD", ref))
                elif kind == "evidence":
                    for ref in _as_id_list(p.get("claim_id")):
                        native_pointers.append((nid, "EVIDENCE_CLAIM_POINTER", ref))
                elif kind.startswith("enriched_knowledge_"):
                    for ref in _as_id_list(p.get("source_id")):
                        native_pointers.append((nid, "ENRICHED_SOURCE_POINTER", ref))
                elif kind == "exploration_path":
                    starts = _as_id_list(p.get("start_record_ids"))
                    ends = _as_id_list(p.get("end_record_ids"))
                    if starts or ends:
                        ouroboros_paths.append((nid, starts[:8], ends[:8], lbl or nid))
                    for ref in starts[:5]:
                        native_pointers.append((nid, "OUROBOROS_PATH_START", ref))
                    for ref in ends[:5]:
                        native_pointers.append((nid, "OUROBOROS_PATH_END", ref))
                    for ref in _as_id_list(p.get("exploration_id"))[:2]:
                        native_pointers.append((nid, "OUROBOROS_EXPLORATION_PARENT", ref))
                elif kind == "exploration_step":
                    for ref in _as_id_list(p.get("from_ids"))[:4]:
                        native_pointers.append((nid, "OUROBOROS_STEP_FROM", ref))
                    for ref in _as_id_list(p.get("input_ids"))[:4]:
                        native_pointers.append((nid, "OUROBOROS_STEP_INPUT", ref))
                    for ref in _as_id_list(p.get("exploration_id"))[:2]:
                        native_pointers.append((nid, "OUROBOROS_STEP_PARENT", ref))
                elif kind == "SymbolRecord":
                    for ref in _as_id_list(p.get("referenced_ids"))[:6]:
                        native_pointers.append((nid, "SYMBOL_REFERENCED_RECORD", ref))
                # General provenance pointers across all kinds
                for pk in ("provenance_ids", "source_ids", "evidence_ids"):
                    for ref in _as_id_list(p.get(pk))[:4]:
                        native_pointers.append((nid, f"PAYLOAD_{pk.upper()}", ref))

        # 3. Single streaming scan of ALL 208,797 SQLite edges:
        #    - Isolate orphan edges (never invent!)
        #    - Record canonical direct Tree34 edges -> ESTABLISHED_CANONICAL
        #    - Collect valid edges & semantic_domain corroborations
        orphan_edges: list[tuple[str, str, str, str, str]] = []
        valid_edges: list[tuple[str, str, str, str, str]] = []
        canonical_direct_tree_edges = 0

        ecur = conn.execute("SELECT id, source, predicate, target, semantic_domain FROM edges")
        total_edges = 0
        while True:
            ebatch = ecur.fetchmany(10000)
            if not ebatch:
                break
            for eid, src, pred, tgt, sem_dom in ebatch:
                total_edges += 1
                if src not in node_ids or tgt not in node_ids:
                    issue = "ORPHAN_MISSING_BOTH" if (src not in node_ids and tgt not in node_ids) else (
                        "ORPHAN_MISSING_SOURCE" if src not in node_ids else "ORPHAN_MISSING_TARGET"
                    )
                    orphan_edges.append((eid, src, pred, tgt, issue))
                    continue

                valid_edges.append((eid, src, pred, tgt, sem_dom or ""))

                # Direct canonical edge to a Tree34 root -> ESTABLISHED_CANONICAL!
                if src in tree_node_to_num and tgt not in tree_node_to_num:
                    tn = tree_node_to_num[src]
                    _add_evidence(tgt, tn, TREE34_BRANCH_CATALOG[tn][0][0], f"canonical_tree34_edge:{pred}", eid, established=True)
                    canonical_direct_tree_edges += 1
                elif tgt in tree_node_to_num and src not in tree_node_to_num:
                    tn = tree_node_to_num[tgt]
                    _add_evidence(src, tn, TREE34_BRANCH_CATALOG[tn][0][0], f"canonical_tree34_edge:{pred}", eid, established=True)
                    canonical_direct_tree_edges += 1

                # Non-general edge semantic_domain -> independent corroboration signal
                if sem_dom:
                    for tn, bid in _match_discipline_branches(sem_dom):
                        _add_evidence(src, tn, bid, f"edge_semantic_domain:{sem_dom[:35]}", eid)
                        _add_evidence(tgt, tn, bid, f"edge_semantic_domain:{sem_dom[:35]}", eid)

        # 4. Resolve native internal pointers (Memory references, Evidence claims, Ouroboros paths/steps, Enriched sources)
        #    Isolate broken pointers honestly instead of inventing!
        valid_native_pointers: list[tuple[str, str, str]] = []
        broken_native_pointers: Counter[str] = Counter()
        for src_nid, ptype, tgt_nid in native_pointers:
            if tgt_nid not in node_ids:
                broken_native_pointers[ptype] += 1
                continue
            valid_native_pointers.append((src_nid, ptype, tgt_nid))

        # Index current anchor trees per node (before pointer/edge corroboration)
        node_trees_pass1: dict[str, list[tuple[int, str]]] = defaultdict(list)
        for (nid, tn), rec in ev_map.items():
            node_trees_pass1[nid].append((tn, rec["branch_id"]))

        # Propagate corroborating structural evidence across native pointers (1-hop, bounded & provenance-tracked)
        for src_nid, ptype, tgt_nid in valid_native_pointers:
            # Memory reference / enriched knowledge / evidence inherits & corroborates its real source/claim tree!
            if tgt_nid in node_trees_pass1:
                for tn, bid in node_trees_pass1[tgt_nid][:3]:
                    _add_evidence(src_nid, tn, bid, f"native_pointer:{ptype}", tgt_nid)
            # And a source/claim corroborated by an evidence/memory/ouroboros pointer gets structural corroboration on its own existing trees!
            if src_nid in node_trees_pass1 and tgt_nid in node_trees_pass1:
                src_tset = {t for t, _ in node_trees_pass1[src_nid]}
                for tn, bid in node_trees_pass1[tgt_nid]:
                    if tn in src_tset:
                        _add_evidence(tgt_nid, tn, bid, f"corroborated_by_pointer:{ptype}", src_nid)

        # Corroborate across REAL SQLite edges:
        # When an edge connects two nodes sharing a candidate tree OR connects a node to an ESTABLISHED_CANONICAL tree member,
        # record the real SQLite edge as an independent corroborating evidence!
        established_nodes_trees: dict[str, set[int]] = defaultdict(set)
        for (nid, tn), rec in ev_map.items():
            if rec["canonical_established"]:
                established_nodes_trees[nid].add(tn)

        for eid, src, pred, tgt, _ in valid_edges:
            # If src & tgt both have candidate tree T -> corroborate BOTH with this real SQLite edge!
            ts = node_trees_pass1.get(src)
            tt = node_trees_pass1.get(tgt)
            if ts and tt:
                tt_map = dict(tt)
                for tn, bid in ts:
                    if tn in tt_map:
                        _add_evidence(src, tn, bid, f"corroborated_edge:{pred}", eid)
                        _add_evidence(tgt, tn, tt_map[tn], f"corroborated_edge:{pred}", eid)
            # 1-hop propagation from established canonical members via semantic edges
            if src in established_nodes_trees and tgt not in tree_node_to_num:
                for tn in established_nodes_trees[src]:
                    _add_evidence(tgt, tn, TREE34_BRANCH_CATALOG[tn][0][0], f"edge_to_established:{pred}", eid)
            if tgt in established_nodes_trees and src not in tree_node_to_num:
                for tn in established_nodes_trees[tgt]:
                    _add_evidence(src, tn, TREE34_BRANCH_CATALOG[tn][0][0], f"edge_to_established:{pred}", eid)

        # 5. Classify EVERY (node_id, tree_id) into strict verification tiers:
        #    - ESTABLISHED_CANONICAL: canonical_established == True
        #    - VERIFIED_STRUCTURAL: len(distinct evidence families) >= 2 (independent multi-evidence verification!)
        #    - CANDIDATE_UNVERIFIED: len(distinct evidence families) == 1 (kept as candidate, NOT promoted!)
        final_attachments: list[tuple[str, int, str, str, str, int, str, str]] = []
        node_final_trees: dict[str, dict[int, str]] = defaultdict(dict)  # node_id -> {tree_id: tier}
        tier_node_sets: dict[str, set[str]] = {
            "ESTABLISHED_CANONICAL": set(),
            "VERIFIED_STRUCTURAL": set(),
            "CANDIDATE_UNVERIFIED": set(),
        }

        for (nid, tn), rec in ev_map.items():
            evs = sorted(rec["evidences"])
            # Count distinct evidence families (prefix before ':') so 2 rules of the same family don't fake corroboration!
            ev_families = {e.split(":", 1)[0] for e in evs}
            if rec["canonical_established"]:
                tier = "ESTABLISHED_CANONICAL"
            elif len(ev_families) >= 2:
                tier = "VERIFIED_STRUCTURAL"
            else:
                tier = "CANDIDATE_UNVERIFIED"
            tier_node_sets[tier].add(nid)
            node_final_trees[nid][tn] = tier
            final_attachments.append(
                (
                    nid,
                    tn,
                    trees_by_num[tn]["tree_code"],
                    rec["branch_id"],
                    tier,
                    len(ev_families),
                    json.dumps(evs[:6], ensure_ascii=False),
                    json.dumps(rec["provenance"][:4], ensure_ascii=False),
                )
            )

        # Identify UNCLASSIFIED_ISOLATED nodes (never artificially padded!)
        attached_nodes = set(node_final_trees.keys())
        unclassified_nodes = node_ids - attached_nodes
        unclassified_by_kind = Counter(node_kind[nid] for nid in unclassified_nodes)

        # 6. Build Family-by-Family Structural Mapping Bilan
        family_stats: dict[str, dict[str, Any]] = {}
        for kind, cnt in kind_counts.most_common():
            spec = STRUCTURAL_KIND_FAMILIES.get(kind)
            fam_code = spec[0] if spec else "FAM_DOMAIN_KNOWLEDGE_GENERIC"
            fam_label = spec[1] if spec else "Connaissances & Entités Générales (rattachées par preuves/domaines)"
            if fam_code not in family_stats:
                family_stats[fam_code] = {
                    "family_code": fam_code,
                    "family_label_fr": fam_label,
                    "node_count": 0,
                    "kinds": [],
                    "established_nodes": 0,
                    "verified_structural_nodes": 0,
                    "candidate_only_nodes": 0,
                    "unclassified_nodes": 0,
                    "trees_reached": Counter(),
                    "communication_predicates": Counter(),
                    "why_structural": spec[3] if spec else "Objets transversaux rattachés uniquement via arêtes canoniques Tree34, disciplines explicites ou corroboration structurelle.",
                }
            family_stats[fam_code]["node_count"] += cnt
            if len(family_stats[fam_code]["kinds"]) < 15:
                family_stats[fam_code]["kinds"].append({"kind": kind, "count": cnt})

        for nid in node_ids:
            k = node_kind[nid]
            spec = STRUCTURAL_KIND_FAMILIES.get(k)
            fam_code = spec[0] if spec else "FAM_DOMAIN_KNOWLEDGE_GENERIC"
            fs = family_stats[fam_code]
            tdict = node_final_trees.get(nid)
            if not tdict:
                fs["unclassified_nodes"] += 1
            else:
                tiers = set(tdict.values())
                if "ESTABLISHED_CANONICAL" in tiers:
                    fs["established_nodes"] += 1
                elif "VERIFIED_STRUCTURAL" in tiers:
                    fs["verified_structural_nodes"] += 1
                else:
                    fs["candidate_only_nodes"] += 1
                for tn in tdict:
                    fs["trees_reached"][trees_by_num[tn]["tree_code"]] += 1

        # Track real inter-tree communication paths (ONLY from verified/established or real SQLite edges + Ouroboros paths!)
        # 6A. Real SQLite edges crossing two different trees
        edge_inter_tree: dict[tuple[int, int, str], dict[str, Any]] = {}
        # 6B. Ouroboros multi-tree paths (exploration_path start_record_ids -> end_record_ids across trees)
        ouroboros_inter_tree: Counter[tuple[int, int]] = Counter()
        ouroboros_samples: dict[tuple[int, int], list[dict[str, Any]]] = defaultdict(list)
        # 6C. Native pointer inter-tree bridges (memory/evidence/enriched pointers crossing trees)
        pointer_inter_tree: Counter[tuple[int, int, str]] = Counter()
        # 6D. Multi-tree pivot nodes (anchored in >= 2 trees at VERIFIED_STRUCTURAL or ESTABLISHED_CANONICAL)
        pivot_inter_tree: Counter[tuple[int, int]] = Counter()
        pivot_samples: dict[tuple[int, int], list[str]] = defaultdict(list)

        for nid, tdict in node_final_trees.items():
            verified_trees = sorted(tn for tn, tr in tdict.items() if tr in {"ESTABLISHED_CANONICAL", "VERIFIED_STRUCTURAL"})
            if len(verified_trees) >= 2:
                for i in range(len(verified_trees)):
                    for j in range(i + 1, len(verified_trees)):
                        pair = (verified_trees[i], verified_trees[j])
                        pivot_inter_tree[pair] += 1
                        if len(pivot_samples[pair]) < 5:
                            pivot_samples[pair].append(nid)

        for eid, src, pred, tgt, _ in valid_edges:
            ks = node_kind[src]
            fam_code = STRUCTURAL_KIND_FAMILIES[ks][0] if ks in STRUCTURAL_KIND_FAMILIES else "FAM_DOMAIN_KNOWLEDGE_GENERIC"
            family_stats[fam_code]["communication_predicates"][pred] += 1

            ts = node_final_trees.get(src)
            tt = node_final_trees.get(tgt)
            if not ts or not tt:
                continue
            # Use strongest verified trees on each endpoint (up to 2)
            s_trees = [tn for tn, tr in ts.items() if tr in {"ESTABLISHED_CANONICAL", "VERIFIED_STRUCTURAL"}][:2]
            t_trees = [tn for tn, tr in tt.items() if tr in {"ESTABLISHED_CANONICAL", "VERIFIED_STRUCTURAL"}][:2]
            if not s_trees or not t_trees:
                continue
            for a in s_trees:
                for b in t_trees:
                    if a == b:
                        continue
                    key = (a, b, pred)
                    rec = edge_inter_tree.get(key)
                    if rec is None:
                        rec = {"count": 0, "sample_edges": []}
                        edge_inter_tree[key] = rec
                    rec["count"] += 1
                    if len(rec["sample_edges"]) < 4:
                        rec["sample_edges"].append({"edge_id": eid, "source": src, "target": tgt, "source_label": node_label.get(src, src[:14]), "target_label": node_label.get(tgt, tgt[:14])})

        for path_id, starts, ends, plbl in ouroboros_paths:
            st_trees = set()
            en_trees = set()
            for s in starts:
                st_trees.update(node_final_trees.get(s, {}).keys())
            for e in ends:
                en_trees.update(node_final_trees.get(e, {}).keys())
            for a in list(st_trees)[:2]:
                for b in list(en_trees)[:2]:
                    if a != b:
                        pair = (a, b)
                        ouroboros_inter_tree[pair] += 1
                        if len(ouroboros_samples[pair]) < 3:
                            ouroboros_samples[pair].append({"path_id": path_id, "label": plbl})

        for src_nid, ptype, tgt_nid in valid_native_pointers:
            ts = list(node_final_trees.get(src_nid, {}).keys())[:2]
            tt = list(node_final_trees.get(tgt_nid, {}).keys())[:2]
            for a in ts:
                for b in tt:
                    if a != b:
                        pointer_inter_tree[(a, b, ptype)] += 1

        # 7. Per-tree structural bilan (T01..T34)
        per_tree_bilan: list[dict[str, Any]] = []
        inter_tree_summary_pairs: dict[tuple[int, int], dict[str, Any]] = {}

        for (a, b, pred), rec in edge_inter_tree.items():
            pair = (a, b) if a < b else (b, a)
            ps = inter_tree_summary_pairs.setdefault(
                pair,
                {
                    "tree_a": pair[0],
                    "tree_a_code": trees_by_num[pair[0]]["tree_code"],
                    "tree_a_name": trees_by_num[pair[0]]["tree_name"],
                    "tree_b": pair[1],
                    "tree_b_code": trees_by_num[pair[1]]["tree_code"],
                    "tree_b_name": trees_by_num[pair[1]]["tree_name"],
                    "verified_sqlite_edges": 0,
                    "top_predicates": Counter(),
                    "ouroboros_paths": 0,
                    "native_pointer_bridges": 0,
                    "verified_pivot_nodes": 0,
                    "sample_edges": [],
                    "sample_pivots": [],
                },
            )
            ps["verified_sqlite_edges"] += rec["count"]
            ps["top_predicates"][pred] += rec["count"]
            if len(ps["sample_edges"]) < 4:
                ps["sample_edges"].extend(rec["sample_edges"][: 4 - len(ps["sample_edges"])])

        for (a, b), cnt in pivot_inter_tree.items():
            pair = (a, b) if a < b else (b, a)
            ps = inter_tree_summary_pairs.setdefault(
                pair,
                {
                    "tree_a": pair[0], "tree_a_code": trees_by_num[pair[0]]["tree_code"], "tree_a_name": trees_by_num[pair[0]]["tree_name"],
                    "tree_b": pair[1], "tree_b_code": trees_by_num[pair[1]]["tree_code"], "tree_b_name": trees_by_num[pair[1]]["tree_name"],
                    "verified_sqlite_edges": 0, "top_predicates": Counter(), "ouroboros_paths": 0,
                    "native_pointer_bridges": 0, "verified_pivot_nodes": 0, "sample_edges": [], "sample_pivots": [],
                },
            )
            ps["verified_pivot_nodes"] += cnt
            ps["sample_pivots"] = [{"id": nid, "label": node_label.get(nid, nid[:16]), "kind": node_kind.get(nid, "")} for nid in pivot_samples[(a, b)][:4]]

        for (a, b), cnt in ouroboros_inter_tree.items():
            pair = (a, b) if a < b else (b, a)
            if pair in inter_tree_summary_pairs:
                inter_tree_summary_pairs[pair]["ouroboros_paths"] += cnt

        for (a, b, _), cnt in pointer_inter_tree.items():
            pair = (a, b) if a < b else (b, a)
            if pair in inter_tree_summary_pairs:
                inter_tree_summary_pairs[pair]["native_pointer_bridges"] += cnt

        exploitable_inter_tree_paths: list[dict[str, Any]] = []
        tree_inter_counts: Counter[int] = Counter()
        for pair, ps in inter_tree_summary_pairs.items():
            total_strength = ps["verified_sqlite_edges"] + ps["verified_pivot_nodes"] + ps["ouroboros_paths"] + ps["native_pointer_bridges"]
            if total_strength == 0:
                continue
            tree_inter_counts[pair[0]] += total_strength
            tree_inter_counts[pair[1]] += total_strength
            exploitable_inter_tree_paths.append(
                {
                    "tree_a": ps["tree_a"],
                    "tree_a_code": ps["tree_a_code"],
                    "tree_a_name": ps["tree_a_name"],
                    "tree_b": ps["tree_b"],
                    "tree_b_code": ps["tree_b_code"],
                    "tree_b_name": ps["tree_b_name"],
                    "verified_sqlite_edges": ps["verified_sqlite_edges"],
                    "verified_pivot_nodes": ps["verified_pivot_nodes"],
                    "ouroboros_paths": ps["ouroboros_paths"],
                    "native_pointer_bridges": ps["native_pointer_bridges"],
                    "total_verified_strength": total_strength,
                    "top_predicates": dict(ps["top_predicates"].most_common(6)),
                    "sample_edges": ps["sample_edges"][:3],
                    "sample_pivots": ps["sample_pivots"][:3],
                }
            )
        exploitable_inter_tree_paths.sort(key=lambda x: -x["total_verified_strength"])

        for tn in sorted(trees_by_num.keys()):
            tinfo = trees_by_num[tn]
            est_c = 0
            ver_c = 0
            cand_c = 0
            branch_counts: Counter[str] = Counter()
            for (nid, tid), rec in ev_map.items():
                if tid != tn:
                    continue
                tier = node_final_trees[nid][tn]
                if tier == "ESTABLISHED_CANONICAL":
                    est_c += 1
                elif tier == "VERIFIED_STRUCTURAL":
                    ver_c += 1
                else:
                    cand_c += 1
                branch_counts[rec["branch_id"]] += 1
            per_tree_bilan.append(
                {
                    "tree_id": tn,
                    "tree_code": tinfo["tree_code"],
                    "tree_node_id": tinfo["tree_node_id"],
                    "tree_name": tinfo["tree_name"],
                    "category_id": tinfo["category_id"],
                    "category_name": tinfo["category_name"],
                    "runtime_domain": tinfo["runtime_domain"],
                    "documentary_definition": tinfo["documentary_definition"],
                    "established_canonical_count": est_c,
                    "verified_structural_count": ver_c,
                    "candidate_unverified_count": cand_c,
                    "total_attached_count": est_c + ver_c + cand_c,
                    "branches": [
                        {
                            "branch_id": b["branch_id"],
                            "branch_label": b["branch_label"],
                            "attached_count": int(branch_counts[b["branch_id"]]),
                        }
                        for b in tinfo["branches"]
                    ],
                    "verified_inter_tree_strength": int(tree_inter_counts[tn]),
                }
            )

        # Finalize family stats serialization
        families_out = []
        for fs in sorted(family_stats.values(), key=lambda x: -x["node_count"]):
            families_out.append(
                {
                    "family_code": fs["family_code"],
                    "family_label_fr": fs["family_label_fr"],
                    "node_count": fs["node_count"],
                    "established_nodes": fs["established_nodes"],
                    "verified_structural_nodes": fs["verified_structural_nodes"],
                    "candidate_only_nodes": fs["candidate_only_nodes"],
                    "unclassified_nodes": fs["unclassified_nodes"],
                    "top_trees": dict(fs["trees_reached"].most_common(8)),
                    "top_communication_predicates": dict(fs["communication_predicates"].most_common(8)),
                    "kinds_sample": fs["kinds"][:10],
                    "why_structural": fs["why_structural"],
                }
            )

    finally:
        conn.close()

    after_bytes = canonical_db.stat().st_size
    assert before_bytes == after_bytes, f"Canonical DB modified! {before_bytes} -> {after_bytes}"

    # 8. Materialize the derived V1.16 Tree34 Backbone SQLite layer (zero canonical mutation!)
    if backbone_db.exists():
        backbone_db.unlink()
    bconn = sqlite3.connect(str(backbone_db))
    try:
        bconn.executescript(
            """
            PRAGMA journal_mode=OFF;
            PRAGMA synchronous=OFF;
            CREATE TABLE backbone_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE tree34_nodes_backbone (
                node_id TEXT NOT NULL,
                tree_id INTEGER NOT NULL,
                tree_code TEXT NOT NULL,
                branch_id TEXT NOT NULL,
                verification_tier TEXT NOT NULL,
                evidence_families_count INTEGER NOT NULL,
                evidences_json TEXT NOT NULL,
                provenance_json TEXT NOT NULL,
                PRIMARY KEY (node_id, tree_id)
            );
            CREATE INDEX idx_bb_tree_tier ON tree34_nodes_backbone(tree_id, verification_tier);
            CREATE INDEX idx_bb_branch ON tree34_nodes_backbone(branch_id, verification_tier);
            CREATE INDEX idx_bb_node ON tree34_nodes_backbone(node_id);

            CREATE TABLE obsidia_inter_tree_paths (
                tree_a INTEGER NOT NULL,
                tree_b INTEGER NOT NULL,
                tree_a_code TEXT NOT NULL,
                tree_b_code TEXT NOT NULL,
                verified_sqlite_edges INTEGER NOT NULL,
                verified_pivot_nodes INTEGER NOT NULL,
                ouroboros_paths INTEGER NOT NULL,
                native_pointer_bridges INTEGER NOT NULL,
                total_verified_strength INTEGER NOT NULL,
                top_predicates_json TEXT NOT NULL,
                sample_edges_json TEXT NOT NULL,
                sample_pivots_json TEXT NOT NULL,
                PRIMARY KEY (tree_a, tree_b)
            );

            CREATE TABLE missing_relations_isolation (
                item_id TEXT NOT NULL,
                item_kind TEXT NOT NULL,
                isolation_status TEXT NOT NULL,
                detail TEXT NOT NULL
            );
            CREATE INDEX idx_miss_status ON missing_relations_isolation(isolation_status);
            """
        )

        bconn.executemany(
            "INSERT OR REPLACE INTO tree34_nodes_backbone VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            final_attachments,
        )
        bconn.executemany(
            "INSERT OR REPLACE INTO obsidia_inter_tree_paths VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    p["tree_a"],
                    p["tree_b"],
                    p["tree_a_code"],
                    p["tree_b_code"],
                    p["verified_sqlite_edges"],
                    p["verified_pivot_nodes"],
                    p["ouroboros_paths"],
                    p["native_pointer_bridges"],
                    p["total_verified_strength"],
                    json.dumps(p["top_predicates"], ensure_ascii=False),
                    json.dumps(p["sample_edges"], ensure_ascii=False),
                    json.dumps(p["sample_pivots"], ensure_ascii=False),
                )
                for p in exploitable_inter_tree_paths
            ],
        )

        # Isolate unclassified nodes & orphan edges explicitly (never invent missing relations!)
        miss_rows: list[tuple[str, str, str, str]] = [
            (nid, node_kind[nid], "ISOLATED_NO_TREE34_LINK", f"domain={node_domain.get(nid, 'none')}")
            for nid in sorted(unclassified_nodes)
        ]
        for eid, src, pred, tgt, issue in orphan_edges:
            miss_rows.append((eid, pred, issue, f"{src} -> {tgt}"))
        bconn.executemany("INSERT INTO missing_relations_isolation VALUES (?, ?, ?, ?)", miss_rows)

        distinct_est = len(tier_node_sets["ESTABLISHED_CANONICAL"])
        distinct_ver_only = len(tier_node_sets["VERIFIED_STRUCTURAL"] - tier_node_sets["ESTABLISHED_CANONICAL"])
        distinct_cand_only = len(
            tier_node_sets["CANDIDATE_UNVERIFIED"]
            - tier_node_sets["ESTABLISHED_CANONICAL"]
            - tier_node_sets["VERIFIED_STRUCTURAL"]
        )
        multi_tree_verified = sum(
            1
            for tdict in node_final_trees.values()
            if sum(1 for tr in tdict.values() if tr in {"ESTABLISHED_CANONICAL", "VERIFIED_STRUCTURAL"}) >= 2
        )

        now = utc_now()
        elapsed = round(time.perf_counter() - t0, 2)
        summary = {
            "version": "1.16",
            "timestamp": now,
            "elapsed_seconds": elapsed,
            "canonical_db_path": str(canonical_db),
            "canonical_db_bytes_unchanged": before_bytes,
            "strict_read_only_canonical_verified": True,
            "backbone_db_path": str(backbone_db),
            "governance": {
                "kx108_authority": "UNCHANGED",
                "freeze_mutations": "HOLD",
                "write_release": "HOLD",
                "readonly_consumer_release": "GO_READONLY_CONSUMER",
                "canonical_promotion_status": "PENDING_FOUNDER_APPROVAL",
                "ui_changes_in_v116": False,
            },
            "totals": {
                "total_nodes": total_nodes,
                "total_edges": total_edges,
                "valid_edges": len(valid_edges),
                "orphan_edges_isolated": len(orphan_edges),
                "native_pointers_valid": len(valid_native_pointers),
                "native_pointers_broken_isolated": dict(broken_native_pointers),
                "ouroboros_paths_analyzed": len(ouroboros_paths),
                "tree34_canonical_direct_edges": canonical_direct_tree_edges,
            },
            "verification_tiers": {
                "established_canonical_nodes": distinct_est,
                "verified_structural_nodes_corroborated": distinct_ver_only,
                "candidate_unverified_nodes_only": distinct_cand_only,
                "unclassified_isolated_nodes": len(unclassified_nodes),
                "unclassified_pct": round((len(unclassified_nodes) / max(total_nodes, 1)) * 100, 2),
                "multi_tree_verified_pivot_nodes": multi_tree_verified,
                "total_node_tree_links": len(final_attachments),
                "exploitable_inter_tree_pairs": len(exploitable_inter_tree_paths),
            },
            "unclassified_by_kind_top15": dict(unclassified_by_kind.most_common(15)),
            "family_mappings": families_out,
            "per_tree_structural_bilan": per_tree_bilan,
            "top_exploitable_inter_tree_paths": exploitable_inter_tree_paths[:60],
        }
        bconn.execute("INSERT OR REPLACE INTO backbone_meta VALUES ('summary_json', ?)", (json.dumps(summary, ensure_ascii=False),))
        bconn.commit()
    finally:
        bconn.close()

    backbone_mb = round(backbone_db.stat().st_size / (1024 * 1024), 2)
    summary["backbone_db_size_mb"] = backbone_mb

    # Write deliverables (JSON + Markdown)
    (rep_dir / "UWG_V1.16_TREE34_STRUCTURAL_BILAN.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (rep_dir / "UWG_V1.16_OBSIDIA_INTER_TREE_PATHS.json").write_text(
        json.dumps(
            {
                "version": "1.16",
                "timestamp": now,
                "governance": summary["governance"],
                "exploitable_inter_tree_pairs_count": len(exploitable_inter_tree_paths),
                "inter_tree_paths": exploitable_inter_tree_paths,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    md = [
        "# UWG V1.16 — Ossature Structurelle Tree34 & Chemins Inter-Arbres Obsidia",
        "",
        f"- **Date** : `{now}` (durée : `{elapsed} s`)",
        f"- **Base canonique strictement intacte** : `{total_nodes:,}` objets · `{total_edges:,}` relations · `{before_bytes:,}` octets (`FREEZE=HOLD`, `KX108=UNCHANGED`, aucune modification UI)",
        f"- **Couche dérivée Tree34** : `{backbone_db.name}` (`{backbone_mb} Mo`)",
        "",
        "## 1. Vérification Multi-Preuves (Sans promotion abusive des candidats)",
        "",
        f"- **Établis canoniques (`ESTABLISHED_CANONICAL`)** : **{distinct_est:,}** objets",
        f"- **Vérifiés par corroboration multi-preuves (`VERIFIED_STRUCTURAL`, ≥ 2 familles de preuves indépendantes)** : **{distinct_ver_only:,}** objets",
        f"- **Candidats mono-signal non promus (`CANDIDATE_UNVERIFIED`)** : **{distinct_cand_only:,}** objets",
        f"- **Non classés / isolés honnêtement (`UNCLASSIFIED_ISOLATED`)** : **{len(unclassified_nodes):,}** objets (`{summary['verification_tiers']['unclassified_pct']} %`)",
        f"- **Relations manquantes / cassées isolées** : `{len(orphan_edges):,}` arêtes SQLite orphelines · `{sum(broken_native_pointers.values()):,}` pointeurs internes natifs sans cible",
        f"- **Nœuds pivots multi-arbres vérifiés** : **{multi_tree_verified:,}** · **Paires inter-arbres exploitables** : **{len(exploitable_inter_tree_paths):,}**",
        f"- **Pointeurs natifs exploités** : `{len(valid_native_pointers):,}` (mémoire v0.27 `source_record_id`, preuves `claim_id`, chemins Ouroboros `start/end_record_ids`, enrichissements `source_id`, `SymbolRecord.referenced_ids`)",
        "",
        "## 2. Cartographie par Famille d'Objets",
        "",
        "| Famille | Objets | Établis | Vérifiés | Candidats seuls | Non classés | Arbres principaux |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for f in families_out:
        top_t = ", ".join(f"{k}({v})" for k, v in list(f["top_trees"].items())[:4])
        md.append(
            f"| {f['family_label_fr']} | {f['node_count']:,} | {f['established_nodes']:,} | {f['verified_structural_nodes']:,} | {f['candidate_only_nodes']:,} | {f['unclassified_nodes']:,} | {top_t} |"
        )
    md.extend(
        [
            "",
            "## 3. Bilan Structurel par Arbre (T01 à T34)",
            "",
            "| Code | Arbre | Domaine Runtime | Établis | Vérifiés (multi-preuves) | Candidats seuls | Total | Force inter-arbres |",
            "|---|---|---|---:|---:|---:|---:|---:|",
        ]
    )
    for m in per_tree_bilan:
        md.append(
            f"| {m['tree_code']} | {m['tree_name']} | {m['runtime_domain']} | {m['established_canonical_count']:,} | {m['verified_structural_count']:,} | {m['candidate_unverified_count']:,} | {m['total_attached_count']:,} | {m['verified_inter_tree_strength']:,} |"
        )
    md.extend(
        [
            "",
            "## 4. Top 20 Chemins Inter-Arbres Réellement Exploitables par Obsidia",
            "",
            "| Paire d'arbres | Arêtes SQLite vérifiées | Pivots multi-arbres | Chemins Ouroboros | Ponts mémoire/preuves | Prédicats dominants |",
            "|---|---:|---:|---:|---:|---|",
        ]
    )
    for p in exploitable_inter_tree_paths[:20]:
        preds = ", ".join(list(p["top_predicates"].keys())[:3])
        md.append(
            f"| {p['tree_a_code']} {p['tree_a_name']} ↔ {p['tree_b_code']} {p['tree_b_name']} | {p['verified_sqlite_edges']:,} | {p['verified_pivot_nodes']:,} | {p['ouroboros_paths']:,} | {p['native_pointer_bridges']:,} | `{preds}` |"
        )
    (rep_dir / "UWG_V1.16_TREE34_BACKBONE_REPORT.md").write_text("\n".join(md), encoding="utf-8")

    return summary


class ObsidiaTree34BackboneReader:
    """Strictly read-only query interface for Obsidia components over the V1.16 Tree34 Backbone layer."""

    def __init__(self, backbone_db_path: str | Path = DEFAULT_BACKBONE_PATH) -> None:
        self.db_path = Path(backbone_db_path).resolve()

    def _connect(self) -> sqlite3.Connection:
        if not self.db_path.exists():
            raise FileNotFoundError(f"V1.16 Tree34 backbone layer not built yet: {self.db_path}")
        return sqlite3.connect(f"file:{self.db_path.as_posix()}?mode=ro", uri=True)

    def get_summary(self) -> dict[str, Any]:
        conn = self._connect()
        try:
            row = conn.execute("SELECT value FROM backbone_meta WHERE key='summary_json'").fetchone()
            return json.loads(row[0]) if row else {}
        finally:
            conn.close()

    def get_inter_tree_paths(
        self,
        source_tree_id: int | None = None,
        target_tree_id: int | None = None,
        *,
        limit: int = 30,
    ) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            if source_tree_id is not None and target_tree_id is not None:
                a, b = (min(source_tree_id, target_tree_id), max(source_tree_id, target_tree_id))
                rows = conn.execute(
                    "SELECT * FROM obsidia_inter_tree_paths WHERE tree_a=? AND tree_b=?", (a, b)
                ).fetchall()
            elif source_tree_id is not None:
                rows = conn.execute(
                    "SELECT * FROM obsidia_inter_tree_paths WHERE tree_a=? OR tree_b=? ORDER BY total_verified_strength DESC LIMIT ?",
                    (int(source_tree_id), int(source_tree_id), int(limit)),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM obsidia_inter_tree_paths ORDER BY total_verified_strength DESC LIMIT ?",
                    (int(limit),),
                ).fetchall()
            return [
                {
                    "tree_a": r[0],
                    "tree_b": r[1],
                    "tree_a_code": r[2],
                    "tree_b_code": r[3],
                    "verified_sqlite_edges": r[4],
                    "verified_pivot_nodes": r[5],
                    "ouroboros_paths": r[6],
                    "native_pointer_bridges": r[7],
                    "total_verified_strength": r[8],
                    "top_predicates": json.loads(r[9]),
                    "sample_edges": json.loads(r[10]),
                    "sample_pivots": json.loads(r[11]),
                }
                for r in rows
            ]
        finally:
            conn.close()

    def trace_node_backbone(self, node_id: str) -> dict[str, Any]:
        conn = self._connect()
        try:
            rows = conn.execute(
                """
                SELECT tree_id, tree_code, branch_id, verification_tier, evidence_families_count, evidences_json, provenance_json
                FROM tree34_nodes_backbone
                WHERE node_id=?
                ORDER BY CASE verification_tier WHEN 'ESTABLISHED_CANONICAL' THEN 0 WHEN 'VERIFIED_STRUCTURAL' THEN 1 ELSE 2 END, tree_id
                """,
                (node_id,),
            ).fetchall()
            if not rows:
                iso = conn.execute(
                    "SELECT isolation_status, detail FROM missing_relations_isolation WHERE item_id=? LIMIT 1",
                    (node_id,),
                ).fetchone()
                return {
                    "node_id": node_id,
                    "status": iso[0] if iso else "UNCLASSIFIED_ISOLATED",
                    "detail": iso[1] if iso else "not_present_in_backbone",
                    "attachments": [],
                }
            return {
                "node_id": node_id,
                "status": rows[0][3],
                "multi_tree": len(rows) >= 2,
                "attachments": [
                    {
                        "tree_id": r[0],
                        "tree_code": r[1],
                        "branch_id": r[2],
                        "verification_tier": r[3],
                        "evidence_families_count": r[4],
                        "evidences": json.loads(r[5]),
                        "provenance": json.loads(r[6]),
                    }
                    for r in rows
                ],
            }
        finally:
            conn.close()
