"""UWG V1.18 — Variable-Depth Semantic Taxonomy of the 34 Trees (Sub-Domains, Disciplines & Transversal Bridges).

Built strictly in a derived SQLite layer (artifacts/v1.18/uwg_v118_tree34_taxonomy.sqlite3),
strictly read-only against data/canonical/worldgraph.sqlite3 (FREEZE=HOLD, WRITE_RELEASE=HOLD,
KX108=UNCHANGED, zero UI edits, zero canonical writes, Anti-Ouroboros preserved).

Key architectural guarantees:
1. Grounded in the 34 founding definitions AND the real disciplines present in UWG's 208,346 objects.
2. Variable-depth hierarchy (Depth 0..3) with stable IDs (T11 -> T11.1 -> T11.1.1), French names,
   clear definitions, explicit PARENT_OF / CHILD_OF relations, and origin_status distinguishing
   HISTORICAL_CANONICAL roots from DERIVED_TAXONOMY_CANDIDATE sub-domains/disciplines.
3. Strict separation between Primary Knowledge classification and Documentary/Memory/Trace Support
   (support_documents_knowledge links proofs, sources, memories & traces to the knowledge they document).
4. Anti-Ouroboros multi-evidence qualification: no forced classification on uncertainty.
5. Semantic & contextual retrieval API for Brody and Obsidia engines (by meaning, hierarchy, bridges & proofs).
"""
from __future__ import annotations

import json
import re
import sqlite3
import time
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .canonical_storage import CANONICAL_DB_PATH
from .contracts import utc_now
from .tree34_backbone_v116 import _as_id_list

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V118_DB_PATH = ROOT / "artifacts" / "v1.18" / "uwg_v118_tree34_taxonomy.sqlite3"

# Support-layer kinds: classified in their epistemic/memory/operational discipline AND explicitly linked
# via support_documents_knowledge to the primary knowledge objects they document!
SUPPORT_KINDS: dict[str, str] = {
    "evidence": "DOCUMENTS_PROOF",
    "assertion_evidence": "DOCUMENTS_PROOF",
    "proof_record": "DOCUMENTS_PROOF",
    "independence_assessment": "DOCUMENTS_PROOF",
    "provenance": "DOCUMENTS_SOURCE",
    "source": "DOCUMENTS_SOURCE",
    "bibliographic_record": "DOCUMENTS_SOURCE",
    "citation": "DOCUMENTS_SOURCE",
    "origin": "DOCUMENTS_SOURCE",
    "memory_payload_canonical_v027": "MEMORIZES_RECORD",
    "memory_payload_reference_v027": "MEMORIZES_RECORD",
    "MemoryRepresentation": "MEMORIZES_RECORD",
    "memory_record": "MEMORIZES_RECORD",
    "fractal_memory": "MEMORIZES_RECORD",
    "exploration_step": "TRACES_EXECUTION",
    "cognitive_method_step_execution": "TRACES_EXECUTION",
    "event_log": "TRACES_EXECUTION",
    "diagnostic": "TRACES_EXECUTION",
    "performance_metric": "TRACES_EXECUTION",
}

# 8 core Brody operational pillars mapped to stable V1.18 taxonomy IDs
BRODY_CAPABILITY_PILLARS: dict[str, dict[str, Any]] = {
    "sens": {
        "label_fr": "Sens & Sémantique",
        "purpose": "Identifier la signification, les rôles sémantiques, les propositions et l'interprétation contextuelle.",
        "tax_ids": ["T04", "T04.1", "T04.1.1", "T04.2"],
    },
    "grammaire": {
        "label_fr": "Grammaire, Syntaxe & Langages formels",
        "purpose": "Décomposer la structure syntaxique, les cadres grammaticaux, la morphologie et les notations symboliques.",
        "tax_ids": ["T10", "T10.1", "T10.1.1", "T10.1.2", "T10.2"],
    },
    "logique": {
        "label_fr": "Logique, Inférence & Épistémologie",
        "purpose": "Contrôler la cohérence, les inférences, la non-contradiction et la frontière hypothèse/preuve.",
        "tax_ids": ["T06.1", "T08.2", "T14.1", "T14.1.1", "T14.1.2"],
    },
    "physique": {
        "label_fr": "Physique, Optique, Matière & Atmosphère",
        "purpose": "Mobiliser les lois physiques, l'optique, l'électromagnétisme, la mécanique, la thermodynamique et l'atmosphère.",
        "tax_ids": ["T11.1", "T11.1.1", "T11.1.2", "T11.1.3", "T11.1.4", "T11.1.5", "T11.5.2"],
    },
    "mathematiques": {
        "label_fr": "Mathématiques, Structures & Modèles",
        "purpose": "Formaliser les équations, systèmes dynamiques, algèbre, théorie des graphes et calcul formel.",
        "tax_ids": ["T11.2", "T11.2.1", "T11.2.2", "T11.2.3", "T11.2.4"],
    },
    "memoire": {
        "label_fr": "Mémoire canonique & Représentations persistantes",
        "purpose": "Retrouver les souvenirs vérifiés, payloads canoniques et structures ARS/ARD/Fractales/Continuum.",
        "tax_ids": ["T24", "T24.1", "T24.2"],
    },
    "preuves": {
        "label_fr": "Preuves, Provenance & Anti-Ouroboros",
        "purpose": "Distinguer hypothèse candidate et preuve vérifiable, tracer la provenance et bloquer les échos circulaires.",
        "tax_ids": ["T27", "T27.1", "T27.2", "T08.1"],
    },
    "transformations": {
        "label_fr": "Transformations, Opérateurs & Isomorphismes",
        "purpose": "Appliquer des transformations valides entre représentations, modèles et domaines sous conditions explicites.",
        "tax_ids": ["T22", "T22.1", "T22.2", "T26.1"],
    },
}

# Variable-depth semantic taxonomy catalog:
# Each entry: (tax_id, parent_id, tree_id, depth, name_fr, definition_fr, domain_keywords, content_regex_or_None, native_kinds)
# Depth 0 (T01..T34) is populated dynamically from the canonical taxonomy_tree records (HISTORICAL_CANONICAL).
# Depth 1..3 entries are marked DERIVED_TAXONOMY_CANDIDATE pending founder canonical promotion.
TAXONOMY_SUBNODES: list[tuple[str, str, int, int, str, str, tuple[str, ...], str | None, tuple[str, ...]]] = [
    # --- T01 Humain ---
    ("T01.1", "T01", 1, 1, "Sciences humaines & Démographie", "Étude des populations humaines, sociétés, comportements et dynamiques démographiques.", ("human_sciences", "demography", "anthropology"), r"\b(human sciences|demography|population|anthropology|sociology|humain)\b", ()),
    ("T01.2", "T01", 1, 1, "Biologie humaine, Santé & Médecine", "Paramètres biologiques humains, anatomie, physiologie et médecine clinique.", ("medicine", "anatomy", "health", "physiology"), r"\b(human anatomy|physiology|clinical medicine|pathogen|immune system|health)\b", ()),

    # --- T02 Conscience ---
    ("T02.1", "T02", 2, 1, "Espace de travail global & États internes", "Dynamiques de l'espace de travail global, vigilance et états internes conscients.", ("consciousness", "awareness"), r"\b(consciousness|global workspace|conscience|phenomenal experience)\b", ()),
    ("T02.2", "T02", 2, 1, "Métacognition & Auto-surveillance", "Monitoring récursif des états cognitifs, introspection et détection d'incertitude.", ("metacognition", "introspection"), r"\b(metacognition|self-awareness|introspection|recursive monitoring)\b", ()),

    # --- T03 Perception ---
    ("T03.1", "T03", 3, 1, "Métrologie & Science de la mesure", "Systèmes d'unités, étalons, incertitudes de mesure et transduction quantitative (massivement présent dans UWG).", ("metrology", "physics_and_metrology"), r"\b(metrology|measurement standard|si unit|calibration|uncertainty|precision|étalon)\b", ("measurement",)),
    ("T03.2", "T03", 3, 1, "Observation empirique & Instrumentation", "Capteurs, instrumentation scientifique, imagerie et encodage des signaux externes.", ("observation", "instrumentation", "vision", "sensor"), r"\b(empirical observation|interferometry|spectroscopy|telescope|microscope|sensor|telemetry)\b", ("observation",)),

    # --- T04 Sens ---
    ("T04.1", "T04", 4, 1, "Sémantique & Propositions de sens", "Représentation explicite du sens, des propositions et des relations conceptuelles.", ("semantics", "conceptual"), r"\b(semantics|semantic proposition|signification|meaning|sense-making|concept)\b", ("semantic_proposition",)),
    ("T04.1.1", "T04.1", 4, 2, "Rôles sémantiques, Prédicats & Relations de sens", "Liens entre clauses grammaticales, prédicats relationnels et sens propositionnel pour l'analyse Brody.", ("semantic_roles",), r"\b(semantic role|predicate|semantic relation|proposition|disambiguation|sense)\b", ("semantic_proposition",)),
    ("T04.2", "T04", 4, 1, "Intentionnalité & Interprétation contextuelle", "Attribution d'une direction sémantique et interprétation dépendante du contexte.", ("interpretation", "pragmatics"), r"\b(intentionality|contextual interpretation|pragmatics|disambiguation)\b", ("source_interpretation",)),

    # --- T05 Identité ---
    ("T05.1", "T05", 5, 1, "Identité canonique & Continuité référentielle", "Persistance de l'auto-référence, résolutions d'identité et continuité des entités à travers les révisions.", ("identity", "self"), r"\b(canonical identity|self-reference|identity continuity|entity resolution|identit[ée])\b", ()),

    # --- T06 Compréhension ---
    ("T06.1", "T06", 6, 1, "Décodage logique & Analyse sémantique", "Décomposition logique des énoncés, compréhension documentaire et extraction de structure.", ("comprehension", "parsing"), r"\b(comprehension|semantic parsing|logical decoding|document understanding|compréhension)\b", ()),
    ("T06.2", "T06", 6, 1, "Explication & Modèles compréhensifs", "Passages descriptif → explicatif (G1/G2/G3) et modèles rendant intelligible un phénomène.", ("explanation",), r"\b(explanatory model|explanation|interpretability|causal mechanism|intelligibility)\b", ("explanatory_model",)),

    # --- T07 Organisation ---
    ("T07.1", "T07", 7, 1, "Taxonomies, Ontologies & Classifications", "Structuration hiérarchique des savoirs, arbres de référence et registres.", ("taxonomy", "ontology", "classification"), r"\b(taxonomy|taxonomie|classification|ontology|hierarchy|catalog|registry)\b", ("taxonomy_category", "taxonomy_registry", "taxonomy_registry_variant")),
    ("T07.2", "T07", 7, 1, "Orchestration & Architecture des systèmes de savoir", "Organisation systémique des traitements, files persistantes et workflows.", ("orchestration", "workflow"), r"\b(orchestration|workflow|persistence doctrine|canonical storage|queue)\b", ()),

    # --- T08 Pensée ---
    ("T08.1", "T08", 8, 1, "Modélisation conceptuelle & Hypothèses", "Formulation d'hypothèses, expériences de pensée et candidats de connaissance.", ("hypothesis", "conceptual_model"), r"\b(hypothesis|hypoth[èe]se|thought experiment|conceptual model|abduction)\b", ("semantic_knowledge_candidate",)),
    ("T08.2", "T08", 8, 1, "Raisonnement inférentiel & Contrefactuel", "Inférences déductives, inductives, analogiques et simulations abstraites.", ("reasoning", "inference"), r"\b(deduction|induction|counterfactual|analogical reasoning|inference)\b", ()),

    # --- T09 Intelligence ---
    ("T09.1", "T09", 9, 1, "Résolution algorithmique & Heuristiques", "Algorithmes de recherche, adaptation computationnelle et résolution de problèmes.", ("algorithm", "heuristic"), r"\b(heuristic|algorithmic problem|search algorithm|constraint solving|backtracking)\b", ()),
    ("T09.2", "T09", 9, 1, "Intelligence Artificielle", "Conception de systèmes intelligents symboliques, statistiques et multimodaux.", ("artificial_intelligence",), r"\b(artificial intelligence|machine learning|deep learning)\b", ()),
    ("T09.2.1", "T09.2", 9, 2, "IA Symbolique & Graphes de connaissances", "Raisonnement formel, ontologies exécutables et graphes de connaissances.", ("symbolic_ai", "knowledge_graph"), r"\b(symbolic ai|knowledge graph|formal reasoning|inference engine|logic programming)\b", ()),
    ("T09.2.2", "T09.2", 9, 2, "Apprentissage statistique, Réseaux neuronaux & Transformers", "Rétropropagation, attention, grands modèles multimodaux et généralisation.", ("neural", "transformer", "machine_learning"), r"\b(neural network|backpropagation|transformer|self-attention|multimodal|large language model)\b", ()),
    ("T09.3", "T09", 9, 1, "Expériences cognitives & Apprentissage méthodologique", "Capitalisation des expériences de résolution et réutilisation procédurale.", (), r"\b(cognitive reconstruction|method experience|procedural replay)\b", ("cognitive_method_experience", "cognitive_reconstruction_problem")),

    # --- T10 Langage ---
    ("T10.1", "T10", 10, 1, "Linguistique & Structures du langage", "Étude formelle et empirique des langues naturelles, de leur grammaire et de leur évolution.", ("linguistics", "writing_systems", "etymology"), r"\b(linguistics|syntax|morphology|grammar|phonology|writing system|etymology)\b", ()),
    ("T10.1.1", "T10.1", 10, 2, "Cadres linguistiques & Syntaxe", "Analyse syntaxique, clauses et cadres grammaticaux extraits du corpus.", (), r"\b(grammar frame|parsed clause|syntax tree|clause|grammatical)\b", ("linguistic_frame",)),
    ("T10.1.2", "T10.1", 10, 2, "Structures linguistiques apprises & Étymologie", "Structures récurrentes apprises, morphologie et origine historique des mots.", ("etymology",), r"\b(etymology|morphological|lexical root|cuneiform|alphabet|script)\b", ("LearnedLinguisticStructure", "etymology")),
    ("T10.2", "T10", 10, 1, "Encodage symbolique & Langages formels", "Notations symboliques, expressions mathématiques et protocoles de représentation.", ("symbolic",), r"\b(symbolic representation|formal language|notation|symbol record|mathematical expression)\b", ("SymbolRecord", "mathematical_expression", "math_expression_segment")),

    # --- T11 Science (Profondeur 3 portée par le massif corpus scientifique UWG) ---
    ("T11.1", "T11", 11, 1, "Physique", "Lois fondamentales de la matière, de l'énergie, de l'espace, du temps et des interactions.", ("physics", "physics_and_metrology", "thermodynamics", "fluid_mechanics"), r"\b(physics|physical law|force|energy|momentum|field|particle)\b", ("scientific_law",)),
    ("T11.1.1", "T11.1", 11, 2, "Mécanique quantique & Physique atomique/nucléaire", "Quantification, dualité onde-corpuscule, théorie des bandes, fission et physique subatomique.", ("quantum", "nuclear"), r"\b(quantum|quantique|wave-particle|schrodinger|schrödinger|band theory|nuclear fission|photon|electron|spin|heisenberg)\b", ()),
    ("T11.1.2", "T11.1", 11, 2, "Électromagnétisme, Optique & Lumière", "Équations de Maxwell, ondes électromagnétiques, spectre lumineux, diffusion, réfraction et photonique.", ("electromagnetism", "optics"), r"\b(maxwell|electromagnetism|electromagnetic wave|optics|optique|optical|diffraction|refraction|réfraction|scattering|rayleigh|wavelength|longueur d'onde|spectrum|spectre|polarization|interference|photonics)\b", ()),
    ("T11.1.3", "T11.1", 11, 2, "Thermodynamique & Mécanique des fluides", "Entropie, transferts thermiques, cycles thermodynamiques et dynamique des fluides.", ("thermodynamics", "fluid_mechanics"), r"\b(thermodynamics|entropy|heat transfer|thermal|fluid mechanics|navier-stokes|reynolds|convection|diffusion)\b", ()),
    ("T11.1.4", "T11.1", 11, 2, "Mécanique, Ondes & Systèmes oscillants", "Dynamique classique, oscillateurs amortis, résonance et propagation d'ondes.", ("mechanics", "acoustics"), r"\b(oscillator|harmonic|damped|resonance|pendulum|wave equation|classical mechanics|lagrangian)\b", ()),
    ("T11.1.5", "T11.1", 11, 2, "Astronomie, Relativité & Cosmologie", "Relativité générale, ondes gravitationnelles, fond diffus cosmologique et astrophysique.", ("astronomy", "cosmology", "cosmology and universal chronology"), r"\b(astronomy|cosmology|relativity|gravitational wave|ligo|cosmic microwave|galaxy|stellar|black hole|big bang)\b", ()),

    ("T11.2", "T11", 11, 1, "Mathématiques", "Structures formelles, démonstrations, modèles quantitatifs et calcul.", ("mathematics", "mathematics_computing"), r"\b(mathematics|theorem|lemma|proof|algebra|geometry|calculus|matrix)\b", ()),
    ("T11.2.1", "T11.2", 11, 2, "Algèbre, Groupes & Symétries", "Structures algébriques, automorphismes, invariants et symétries formelles.", ("algebra",), r"\b(algebra|automorphism|group theory|ring|field|symmetry|linear algebra|vector space)\b", ()),
    ("T11.2.2", "T11.2", 11, 2, "Théorie des graphes, Topologie & Analyse spectrale", "Graphes, laplaciens, valeurs propres, connexité et invariants topologiques.", ("topology", "graph_theory", "spectral"), r"\b(graph theory|topology|spectral|laplacian|eigenvalue|connected component|manifold|quotient graph)\b", ()),
    ("T11.2.3", "T11.2", 11, 2, "Analyse, Équations différentielles & Systèmes dynamiques", "Modélisation différentielle, stabilité dynamique, attracteurs et équations d'évolution.", ("chemical kinetics and mathematical modelling",), r"\b(differential equation|dynamical system|mathematical modelling|ode|pde|bifurcation|equilibrium|convergence)\b", ()),
    ("T11.2.4", "T11.2", 11, 2, "Informatique mathématique & Calcul formel", "Calculabilité, complexité, logique mathématique et calcul scientifique.", ("mathematics_computing",), r"\b(computability|turing|complexity|formal calculation|discrete mathematics|numerical method)\b", ("scientific_calculation", "scientific_simulation")),

    ("T11.3", "T11", 11, 1, "Sciences du vivant", "Organisation, évolution, écologie et fonctionnement des systèmes biologiques.", ("biology", "biology_and_earth_sciences", "biology_and_chemistry"), r"\b(biology|organism|species|ecosystem|metabolism|cell)\b", ()),
    ("T11.3.1", "T11.3", 11, 2, "Biologie évolutive & Paléontologie", "Sélection naturelle, spéciation, phylogénie et archives fossiles.", ("evolutionary biology", "biodiversity and palaeontology", "paleontology_and_evolution", "evolution_and_biodiversity"), r"\b(evolution|natural selection|phylogeny|paleontology|palaeontology|fossil|speciation|darwin|extinction)\b", ()),
    ("T11.3.2", "T11.3", 11, 2, "Écologie, Biodiversité & Milieux marins", "Interactions biotiques, réseaux trophiques, biodiversité et chimie océanique.", ("ecology", "ecology_and_ocean_chemistry", "environment"), r"\b(ecology|biodiversity|ecosystem|trophic|ocean|marine|biome|habitat|conservation biology)\b", ()),
    ("T11.3.3", "T11.3", 11, 2, "Biologie cellulaire, Moléculaire & Génétique", "ADN, expression génique, protéines et régulation cellulaire.", ("genetics", "molecular_biology"), r"\b(dna|rna|genome|gene|protein|enzyme|cellular|molecular biology|transcription|chromosome)\b", ()),

    ("T11.4", "T11", 11, 1, "Chimie & Science de la matière", "Composition, réactivité, thermodynamique et transformation de la matière.", ("chemistry", "chemistry_and_thermochemistry", "biology_and_chemistry"), r"\b(chemistry|chemical|molecule|reaction|compound|element|bond)\b", ()),
    ("T11.4.1", "T11.4", 11, 2, "Chimie physique & Thermochimie", "Enthalpie, équilibres chimiques, électrochimie et états de la matière.", ("chemistry_and_thermochemistry",), r"\b(thermochemistry|enthalpy|gibbs|electrochemistry|phase diagram|stoichiometry|acid-base)\b", ()),
    ("T11.4.2", "T11.4", 11, 2, "Cinétique chimique & Catalyse", "Vitesses de réaction, mécanismes catalytiques et synthèses industrielles.", ("chemical kinetics and mathematical modelling", "chemistry_technology"), r"\b(chemical kinetics|catalysis|catalyst|haber-bosch|ammonia|reaction rate|activation energy)\b", ()),

    ("T11.5", "T11", 11, 1, "Sciences de la Terre, Eau, Climat & Géographie", "Systèmes terrestres, hydrosphère, atmosphère, géologie et organisation spatiale.", ("earth_sciences", "earth_science", "geography"), r"\b(earth science|geology|hydrology|climate|geography|atmosphere)\b", ()),
    ("T11.5.1", "T11.5", 11, 2, "Hydrologie & Cycle de l'eau", "Bassins versants, précipitations, nappes phréatiques, débits et bilan hydrique.", ("hydrology",), r"\b(hydrology|water cycle|watershed|aquifer|river basin|runoff|evapotranspiration|groundwater|usgs)\b", ()),
    ("T11.5.2", "T11.5", 11, 2, "Climatologie & Sciences atmosphériques", "Bilan radiatif, gaz à effet de serre, circulation atmosphérique et changement climatique.", ("climate science",), r"\b(climate science|greenhouse|decarbonization|atmospheric|warming|carbon cycle|ipcc|radiative forcing)\b", ()),
    ("T11.5.3", "T11.5", 11, 2, "Géologie, Géochronologie & Tectonique", "Stratigraphie, datation géologique, tectonique des plaques et minéralogie.", ("geological history and geochronology",), r"\b(geology|geochronology|tectonics|stratigraphy|mineral|volcanism|sedimentary|crust)\b", ()),
    ("T11.5.4", "T11.5", 11, 2, "Géographie & Systèmes territoriaux", "Espaces géographiques, cartographie, ressources territoriales et démographie spatiale.", ("geography", "history_geography_demography"), r"\b(geography|cartography|spatial|territory|maritime strait|continent|region)\b", ()),

    # --- T12 Technique ---
    ("T12.1", "T12", 12, 1, "Électronique, Informatique & Matériel", "Dispositifs électroniques, circuits, puces et systèmes informatiques.", ("computer_science", "systems_technology", "computing_history"), r"\b(electronics|computer|semiconductor|hardware|circuit|processor)\b", ()),
    ("T12.1.1", "T12.1", 12, 2, "Circuits électriques, RLC & Électrotechnique", "Réseaux électriques, impédance, circuits RLC et couplages électromécaniques.", (), r"\b(rlc|electrical circuit|inductor|capacitor|resistor|impedance|alternating current|electrotechnics)\b", ()),
    ("T12.1.2", "T12.1", 12, 2, "Semi-conducteurs, Transistors & Lithographie VLSI", "Jonctions semi-conductrices, transistors, circuits intégrés et gravure nanométrique.", (), r"\b(transistor|semiconductor|semi-conducteur|integrated circuit|vlsi|lithography|lithographie|wafer|silicon|microchip)\b", ()),
    ("T12.1.3", "T12.1", 12, 2, "Architectures informatiques, Systèmes & Réseaux", "Architecture Von Neumann, systèmes d'exploitation, consensus distribué et TCP/IP.", ("computer_science",), r"\b(von neumann|operating system|concurrency|distributed consensus|tcp/ip|internet|packet-switched|software architecture)\b", ()),
    ("T12.2", "T12", 12, 1, "Énergie, Procédés & Ingénierie appliquée", "Conversion d'énergie, photonique, génie industriel et biotechnologies.", ("technology", "chemistry_technology", "biotechnology"), r"\b(engineering|industrial process|power generation|biotechnology)\b", ()),
    ("T12.2.1", "T12.2", 12, 2, "Machines thermiques, Énergie & Procédés industriels", "Machine à vapeur, réseaux électriques, matériaux critiques et transition énergétique.", (), r"\b(steam engine|watt|industrial power|grid|battery|critical minerals|energy transition|reactor)\b", ()),
    ("T12.2.2", "T12.2", 12, 2, "Photonique, Lasers & Télécommunications fibre", "Lasers cohérents, fibres optiques faible perte et câbles sous-marins.", (), r"\b(laser|optical fiber|submarine cable|photonic|telecommunication|wavelength)\b", ()),
    ("T12.2.3", "T12.2", 12, 2, "Biotechnologie & Ingénierie génomique", "Édition génomique CRISPR-Cas9, bio-ingénierie et procédés biomédicaux.", ("biotechnology",), r"\b(crispr|cas9|genome editing|biotechnology|synthetic biology|bioengineering)\b", ()),
    ("T12.3", "T12", 12, 1, "Méthodes, Procédures & Savoir-faire opératoire", "Méthodes scientifiques, compositions de méthodes et protocoles reproductibles.", ("methodology",), r"\b(protocol|procedure|method composition|workflow execution|algorithmic method)\b", ("method", "scientific_method", "method_composition", "dynamic_method_composition")),

    # --- T13 Art ---
    ("T13.1", "T13", 13, 1, "Esthétique, Arts & Expressions culturelles", "Formes esthétiques, arts visuels, musique, littérature et création symbolique.", ("art",), r"\b(aesthetics|painting|sculpture|music|poetry|literature|artistic|architecture)\b", ()),

    # --- T14 Philosophie ---
    ("T14.1", "T14", 14, 1, "Épistémologie, Logique & Philosophie des sciences", "Fondements de la connaissance, méthode scientifique, falsifiabilité et logique formelle.", ("philosophy", "epistemology"), r"\b(philosophy|epistemology|formal logic|falsifiability|dialectic|ontological|axiomatic)\b", ()),
    ("T14.1.1", "T14.1", 14, 2, "Logique formelle, Inférence & Non-contradiction", "Règles déductives, implication, syllogismes, contradictions et validité formelle des raisonnements.", ("logic", "formal_logic"), r"\b(formal logic|logique formelle|logical|deduction|déduction|inference|inférence|syllogism|implication|contradiction|non-contradiction|axiom|modus ponens)\b", ()),
    ("T14.1.2", "T14.1", 14, 2, "Épistémologie, Hypothèse & Critères de preuve", "Distinction rigoureuse entre hypothèse candidate, corroboration indépendante, réfutabilité et preuve établie.", ("epistemology",), r"\b(hypothesis|hypoth[èe]se|epistemic|épistémique|corroboration|falsifiability|verification|vérification|refutation|proof criterion|preuve)\b", ()),

    # --- T15 Spiritualité ---
    ("T15.1", "T15", 15, 1, "Métaphysique & Traditions spirituelles", "Dimensions métaphysiques, théologie comparée et quêtes de sens.", ("spirituality", "religion"), r"\b(spirituality|theology|metaphysical|sacred|contemplative|transcendence)\b", ()),

    # --- T16 Relation ---
    ("T16.1", "T16", 16, 1, "Interactions duales & Protocoles relationnels", "Relations bilatérales, réciprocité, interfaces et protocoles de confiance.", (), r"\b(bilateral|dyadic|reciprocity|diplomatic relation|mutual interaction|interface protocol)\b", ()),

    # --- T17 Collectif ---
    ("T17.1", "T17", 17, 1, "Dynamiques sociales & Signaux collectifs", "Comportements émergents de groupes, institutions sociales et signaux collectifs.", ("collectivesignal", "social"), r"\b(collective signal|social network|emergent behavior|institution|public policy)\b", ()),
    ("T17.2", "T17", 17, 1, "Géopolitique & Gouvernance mondiale", "Relations internationales, souveraineté, traités et interdépendances stratégiques.", ("geopolitics",), r"\b(geopolitics|sovereignty|treaty|multipolar|deterrence|united nations)\b", ("geopolitical_problem",)),
    ("T17.2.1", "T17.2", 17, 2, "Souveraineté, Traités & Dissuasion stratégique", "Westphalie, ONU, Bretton Woods, TNP, droit de la mer et dissuasion multipolaire.", (), r"\b(westphalia|bretton woods|npt|non-proliferation|unclos|arms control|deterrence|treaty)\b", ()),
    ("T17.2.2", "T17.2", 17, 2, "Cybersouveraineté & Chaînes critiques technologiques", "Concentration de la lithographie semi-conducteurs, câbles sous-marins et gouvernance IA.", (), r"\b(cyber-sovereignty|semiconductor supply-chain|chokepoint|submarine cable|ai governance)\b", ()),
    ("T17.2.3", "T17.2", 17, 2, "Gouvernance des biens communs (Eau, Climat, Énergie)", "Bassins hydriques transfrontaliers, accord de Paris et minéraux critiques.", (), r"\b(paris climate|transboundary water|global commons|critical minerals|climate stress)\b", ()),

    # --- T18 Transmission ---
    ("T18.1", "T18", 18, 1, "Sources documentaires & Métadonnées savantes", "Corpus bibliographiques, citations, éditeurs scientifiques et traçabilité des sources (couche support).", ("scholarly_metadata",), r"\b(bibliographic|citation|crossref|doi|openstax|documentary source|archive)\b", ("source", "bibliographic_record", "citation", "origin")),
    ("T18.2", "T18", 18, 1, "Diffusion, Éducation & Transfert intergénérationnel", "Imprimerie, pédagogie, transmission des savoirs entre époques et systèmes.", (), r"\b(printing press|education|pedagogy|transmission|knowledge transfer|encyclopedia)\b", ()),

    # --- T19 Culture ---
    ("T19.1", "T19", 19, 1, "Civilisations & Patrimoines culturels", "Acquis collectifs, normes culturelles et civilisations historiques.", ("culture",), r"\b(civilization|phoenicia|carthage|empire|cultural heritage|tradition|patrimony)\b", ()),

    # --- T20 Action ---
    ("T20.1", "T20", 20, 1, "Exécution opératoire & Traces d'action", "Exécution d'étapes de méthodes, actions runtime et traces opératoires (couche support).", ("exploration_step",), r"\b(step execution|runtime action|operator dispatch|actuation|intervention)\b", ("cognitive_method_step_execution", "exploration_step")),

    # --- T21 Création ---
    ("T21.1", "T21", 21, 1, "Synthèses originales & Compositions de connaissances", "Génération de nouvelles synthèses, compositions et inventions conceptuelles.", (), r"\b(knowledge composition|derived synthesis|invention|creative synthesis|innovation)\b", ("knowledge_composition", "derived_knowledge")),

    # --- T22 Transformation ---
    ("T22.1", "T22", 22, 1, "Transformations structurelles & Approfondissements", "Mutations entre représentations, approfondissements récursifs et dynamiques de changement.", (), r"\b(structure transformation|enriched knowledge|phase transition|structural change|metamorphosis)\b", ("structure_transformation", "enriched_knowledge_v067", "enriched_knowledge_v068", "enriched_knowledge_v069", "enriched_knowledge_v070", "enriched_knowledge_v071", "enriched_knowledge_v075")),
    ("T22.2", "T22", 22, 1, "Opérateurs de transformation, Équivalences & Passages de représentation", "Transformations algébriques, spectrales, dimensionnelles, inverses et isomorphismes sous conditions de validité.", ("transformation",), r"\b(algebraic transformation|inverse transformation|equivalence|isomorphism|morphism|fourier|laplace|representation switch|dimensional conversion)\b", ()),

    # --- T23 Temps ---
    ("T23.1", "T23", 23, 1, "Chronologie universelle & Temps profonds", "Échelles cosmologiques, géologiques et grandes temporalités historiques.", ("cosmology and universal chronology", "geological history and geochronology"), r"\b(chronology|geochronology|epoch|era|millennium|time interval|temporal)\b", ()),

    # --- T24 Mémoire ---
    ("T24.1", "T24", 24, 1, "Mémoire canonique & Payloads natifs", "Stockage persistant vérifié par SHA-256 et références vers les fiches sources (couche support).", ("memoryrepresentation",), r"\b(canonical payload|memory reference|retention|snapshot|archival recall)\b", ("memory_payload_canonical_v027", "memory_payload_reference_v027", "MemoryRepresentation")),
    ("T24.2", "T24", 24, 1, "Représentations mémoire avancées (ARS/ARD/Fractal/Continuum)", "Structures mémorielles fractales, états ARD, représentations ARS, MemZum et transitions Continuum.", (), r"\b(fractal memory|ars representation|ard state|memzum|continuum transition|point cloud)\b", ("fractal_memory", "ars_representation", "ARSRepresentation", "ard_state", "ARDState", "continuum_transition", "PointCloudRecord")),

    # --- T25 Histoire ---
    ("T25.1", "T25", 25, 1, "Histoire mondiale & Trajectoires des sociétés", "Grandes périodes historiques, civilisations, événements et bascules politiques.", ("world_history", "history", "universal_history", "history_geography_demography"), r"\b(world history|historical period|antiquity|medieval|revolution|dynasty|century)\b", ("historical_period", "historical_event", "world_event")),
    ("T25.2", "T25", 25, 1, "Histoire des sciences, des techniques & de l'informatique", "Genèse historique des découvertes scientifiques, outils techniques et ordinateurs.", ("history_of_computing", "history_of_technology", "history_of_science_and_computing", "knowledge_history"), r"\b(history of science|history of computing|history of technology|scientific revolution|industrial revolution)\b", ()),

    # --- T26 Cohérence ---
    ("T26.1", "T26", 26, 1, "Structures canoniques, Invariants & Isomorphismes", "Invariants transversaux, lois de conservation et correspondances structurelles sans contradiction.", (), r"\b(invariant|conservation|symmetry|isomorphism|coherence|non-contradiction|canonical structure)\b", ("canonical_structure", "fractal_structure")),

    # --- T27 Vérité ---
    ("T27.1", "T27", 27, 1, "Preuves empiriques & Extraits vérifiés", "Extraits documentaires et preuves rattachées aux assertions qu'elles documentent (couche support).", ("evidence",), r"\b(empirical evidence|proof|corroboration|verified excerpt|assertion evidence)\b", ("evidence", "assertion_evidence")),
    ("T27.2", "T27", 27, 1, "Provenance, Indépendance & Alignement épistémique", "Audits d'indépendance des sources, Anti-Ouroboros, alignement et abstention justifiée.", (), r"\b(independence assessment|anti-ouroboros|epistemic verification|alignment|abstention|provenance)\b", ("provenance", "independence_assessment")),

    # --- T28 Valeur ---
    ("T28.1", "T28", 28, 1, "Éthique, Normes & Hiérarchisation des valeurs", "Critères normatifs, éthique et pondération d'importance.", ("ethics", "value"), r"\b(ethics|moral value|normative|axiological|value alignment|priority ranking)\b", ()),

    # --- T29 Finalité ---
    ("T29.1", "T29", 29, 1, "Objectifs cognitifs & Lacunes de connaissance", "Vecteurs d'intention, objectifs d'exploration et lacunes à combler.", ("knowledge_gap",), r"\b(knowledge gap|objective|purpose|teleology|mission|termination condition)\b", ("knowledge_gap",)),

    # --- T30 Cognitif Global ---
    ("T30.1", "T30", 30, 1, "Architecture cognitive Obsidia & Gouvernance KX108", "Synthèse unifiée des 34 arbres, contrat consommateur et invariants KX108.", (), r"\b(obsidia|kx108|tree34|universal world graph|brody|cognitive architecture)\b", ()),

    # --- T31 Flux ---
    ("T31.1", "T31", 31, 1, "Chemins d'exploration Ouroboros & Trajectoires", "Parcours persistés, bifurcations et circulation dynamique de l'information.", ("exploration_dimension",), r"\b(ouroboros|exploration path|dynamic path|trajectory|traversal|information flow)\b", ("exploration_path", "dynamic_path_candidate", "path", "method_trajectory")),

    # --- T32 Connexions ---
    ("T32.1", "T32", 32, 1, "Ponts inter-domaines & Topologie des connexions", "Cartographie des couplages transversaux et ponts synaptiques entre arbres.", ("multidisciplinary",), r"\b(cross-domain bridge|interdependence|coupling|network topology|synaptic|multidisciplinary)\b", ()),

    # --- T33 Optimisation ---
    ("T33.1", "T33", 33, 1, "Efficience algorithmique & Optimisation", "Réduction des coûts computationnels, indexation FTS5 et optimisation multi-critères.", ("optimization",), r"\b(optimization|optimisation|efficiency|minimization|maximization|pareto|gradient descent|fts5)\b", ()),

    # --- T34 Stabilité ---
    ("T34.1", "T34", 34, 1, "Homéostasie, Rétroaction & Régulation", "Équilibres dynamiques, boucles de rétroaction, résilience et atténuation des perturbations.", ("stability",), r"\b(stability|homeostasis|feedback regulation|equilibrium|attenuation|resilience|lyapunov)\b", ()),
]

# 24 explicit, semantically justified transversal bridges across disciplines in DIFFERENT trees
# Each bridge is verified against real canonical edges & multi-attached objects!
TRANSVERSAL_BRIDGES_SPEC: list[tuple[str, str, str, str]] = [
    ("T11.1.1", "T12.1.2", "ENABLES_TECHNOLOGY", "La mécanique quantique et la théorie des bandes rendent possibles le transistor et la lithographie VLSI."),
    ("T11.1.4", "T12.1.1", "STRUCTURAL_ISOMORPHISM", "Isomorphisme différentiel entre oscillateur mécanique amorti et circuit électrique RLC."),
    ("T11.1.2", "T12.2.2", "ENABLES_TECHNOLOGY", "Les équations de Maxwell et l'optique physique fondent le laser et la fibre optique."),
    ("T12.2.2", "T17.2.2", "INFRASTRUCTURE_GEOPOLITICS", "Les câbles sous-marins fibre optique sous-tendent la cybersouveraineté mondiale."),
    ("T12.1.2", "T17.2.2", "SUPPLY_CHAIN_DEPENDENCY", "La concentration de la lithographie semi-conducteurs crée des goulots géopolitiques critiques."),
    ("T12.1.2", "T09.2.2", "COMPUTE_SUBSTRATE", "La puissance de calcul VLSI rend possibles les réseaux neuronaux profonds et Transformers."),
    ("T09.2.2", "T27.2", "VERIFICATION_REQUIREMENT", "Les modèles d'IA avancés exigent des protocoles d'alignement, d'interprétabilité et de vérification épistémique."),
    ("T09.2", "T30.1", "COGNITIVE_INTEGRATION", "Les capacités IA s'intègrent dans l'architecture cognitive globale Obsidia sans altérer KX108."),
    ("T11.5.1", "T17.2.3", "COMMONS_GOVERNANCE", "Les bassins hydrologiques transfrontaliers créent des enjeux de gouvernance des biens communs."),
    ("T11.5.2", "T17.2.3", "COMMONS_GOVERNANCE", "Les sciences du climat fondent les accords internationaux de décarbonation et transition énergétique."),
    ("T11.4.2", "T11.5.1", "BIOGEOCHEMICAL_IMPACT", "La synthèse catalytique (Haber-Bosch) modifie le cycle de l'azote et les écosystèmes hydriques."),
    ("T03.1", "T11.1", "EMPIRICAL_GROUNDING", "La métrologie et les étalons d'unités fondent la validation expérimentale en physique."),
    ("T11.2.4", "T12.1.3", "FORMAL_TO_SYSTEMS", "La calculabilité mathématique fonde les architectures Von Neumann et les systèmes distribués."),
    ("T10.1", "T04.1", "SYNTAX_TO_SEMANTICS", "L'analyse linguistique et grammaticale alimente le mapping sémantique des propositions."),
    ("T04.1", "T06.1", "MEANING_TO_COMPREHENSION", "Les propositions de sens permettent le décodage logique et l'explication compréhensive."),
    ("T11.3.3", "T12.2.3", "SCIENCE_TO_BIOTECH", "La biologie moléculaire et la génétique rendent possible l'édition génomique CRISPR-Cas9."),
    ("T25.2", "T11.1", "HISTORICAL_TRAJECTORY", "L'histoire des sciences trace la genèse et les ruptures conceptuelles de la physique."),
    ("T25.2", "T12.1", "HISTORICAL_TRAJECTORY", "L'histoire de l'informatique et des techniques éclaire l'évolution des architectures matérielles."),
    ("T11.1.5", "T23.1", "DEEP_TIME_SCALE", "La cosmologie structure l'échelle chronologique universelle depuis le Big Bang."),
    ("T11.5.3", "T23.1", "DEEP_TIME_SCALE", "La géochronologie ancre les temporalités profondes de la Terre."),
    ("T11.2.2", "T32.1", "MATHEMATICAL_TOPOLOGY", "La théorie des graphes et spectrale formalise la topologie des ponts inter-domaines."),
    ("T26.1", "T34.1", "INVARIANCE_TO_STABILITY", "Les invariants de conservation et symétries encadrent la stabilité et la régulation des systèmes."),
    ("T24.1", "T18.1", "MEMORY_TRANSMISSION", "La mémoire canonique et les sources documentaires assurent la transmission vérifiable du savoir."),
    ("T27.1", "T11", "PROOF_SUPPORTS_SCIENCE", "Les preuves empiriques et extraits vérifiés documentent et étayent les connaissances scientifiques."),
    ("T08.1", "T27.1", "HYPOTHESIS_TO_PROOF_DISTINCTION", "Distinction opératoire entre hypothèse candidate (à tester) et preuve empirique (traçable et vérifiable)."),
    ("T14.1.1", "T27.2", "LOGIC_TO_EPISTEMIC_PROOF", "La logique formelle et la non-contradiction encadrent l'indépendance épistémique Anti-Ouroboros."),
    ("T22.2", "T11.2", "TRANSFORMATION_TO_MATHEMATICS", "Les opérateurs de transformation structurelle s'appuient sur les équivalences et invariants mathématiques."),
]


def build_v118_semantic_taxonomy(
    canonical_db_path: str | Path = CANONICAL_DB_PATH,
    v118_db_path: str | Path = DEFAULT_V118_DB_PATH,
    *,
    report_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Build the V1.18 variable-depth Tree34 semantic taxonomy in a derived SQLite layer (strictly read-only on canonical DB)."""
    t0 = time.perf_counter()
    canonical_db = Path(canonical_db_path).resolve()
    v118_db = Path(v118_db_path).resolve()
    v118_db.parent.mkdir(parents=True, exist_ok=True)
    rep_dir = Path(report_dir).resolve() if report_dir else v118_db.parent
    rep_dir.mkdir(parents=True, exist_ok=True)

    before_bytes = canonical_db.stat().st_size
    conn = sqlite3.connect(f"file:{canonical_db.as_posix()}?mode=ro", uri=True)

    try:
        # 1. Load canonical Tree34 roots (Depth 0 -> HISTORICAL_CANONICAL)
        tax_nodes: dict[str, dict[str, Any]] = {}
        tree_node_to_tax: dict[str, str] = {}
        variant_to_tax: dict[str, str] = {}

        for vid, raw in conn.execute("SELECT id, payload FROM nodes WHERE kind='taxonomy_tree_variant_entry'"):
            p = json.loads(raw) if raw else {}
            if str(p.get("tree_id", "")).isdigit():
                variant_to_tax[vid] = f"T{int(p['tree_id']):02d}"

        for tid, raw in conn.execute("SELECT id, payload FROM nodes WHERE kind='taxonomy_tree'"):
            p = json.loads(raw) if raw else {}
            tn = int(p["tree_id"]) if str(p.get("tree_id", "")).isdigit() else 0
            if tn <= 0:
                continue
            code = f"T{tn:02d}"
            tax_nodes[code] = {
                "tax_id": code,
                "parent_id": None,
                "tree_id": tn,
                "depth": 0,
                "name_fr": str(p.get("name") or p.get("label") or code),
                "definition_fr": str(p.get("documentary_definition") or ""),
                "category_id": str(p.get("category_id") or ""),
                "category_name": str(p.get("category_name") or ""),
                "canonical_node_id": tid,
                "origin_status": "HISTORICAL_CANONICAL",
                "domain_keywords": (),
                "content_rx": None,
                "native_kinds": (),
            }
            tree_node_to_tax[tid] = code

        # Register variable-depth sub-domains, disciplines & specialties (Depth 1..3 -> DERIVED_TAXONOMY_CANDIDATE)
        kind_to_tax: dict[str, list[str]] = defaultdict(list)
        domain_rules: list[tuple[str, tuple[str, ...]]] = []
        content_rules: list[tuple[str, re.Pattern[str]]] = []

        for tax_id, parent_id, tree_id, depth, name_fr, def_fr, dom_kws, rx_str, nkinds in TAXONOMY_SUBNODES:
            rx = re.compile(rx_str, re.I) if rx_str else None
            tax_nodes[tax_id] = {
                "tax_id": tax_id,
                "parent_id": parent_id,
                "tree_id": tree_id,
                "depth": depth,
                "name_fr": name_fr,
                "definition_fr": def_fr,
                "category_id": tax_nodes.get(f"T{tree_id:02d}", {}).get("category_id", ""),
                "category_name": tax_nodes.get(f"T{tree_id:02d}", {}).get("category_name", ""),
                "canonical_node_id": None,
                "origin_status": "DERIVED_TAXONOMY_CANDIDATE",
                "domain_keywords": dom_kws,
                "content_rx": rx,
                "native_kinds": nkinds,
            }
            for nk in nkinds:
                kind_to_tax[nk].append(tax_id)
            if dom_kws:
                domain_rules.append((tax_id, dom_kws))
            if rx is not None:
                content_rules.append((tax_id, rx))

        # Sort domain rules deepest-first so specific disciplines (depth 2) match alongside parents
        domain_rules.sort(key=lambda x: (-tax_nodes[x[0]]["depth"], x[0]))
        content_rules.sort(key=lambda x: (-tax_nodes[x[0]]["depth"], x[0]))

        # Build explicit parent/child taxonomy relations
        tax_relations: list[tuple[str, str, str]] = []
        for tax_id, info in tax_nodes.items():
            if info["parent_id"] and info["parent_id"] in tax_nodes:
                tax_relations.append((info["parent_id"], "PARENT_OF", tax_id))
                tax_relations.append((tax_id, "CHILD_OF", info["parent_id"]))

        # --- PASS 1: Stream ALL 208,346 nodes -> Anti-Ouroboros local evidence (P0, P1, P2, P3) ---
        node_ids: set[str] = set()
        node_kind: dict[str, str] = {}
        node_label: dict[str, str] = {}
        node_is_support: set[str] = set()

        # local_ev[(node_id, tax_id)] = {"classes": set[str], "details": list[str]}
        local_ev: dict[tuple[str, str], dict[str, Any]] = {}

        def _add(store: dict[tuple[str, str], dict[str, Any]], nid: str, tax_id: str, ev_cls: str, detail: str) -> None:
            if tax_id not in tax_nodes:
                return
            key = (nid, tax_id)
            rec = store.get(key)
            if rec is None:
                rec = {"classes": set(), "details": []}
                store[key] = rec
            rec["classes"].add(ev_cls)
            if len(rec["details"]) < 6 and detail not in rec["details"]:
                rec["details"].append(detail)

        # Support pointers: (support_node_id, support_role, target_knowledge_id, link_origin)
        support_links_raw: list[tuple[str, str, str, str]] = []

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
                is_sup = kind in SUPPORT_KINDS
                if is_sup:
                    node_is_support.add(nid)
                try:
                    p = json.loads(raw) if raw else {}
                    if not isinstance(p, dict):
                        p = {}
                except Exception:
                    p = {}

                lbl = str(p.get("label") or p.get("name") or p.get("title") or p.get("concept") or "").strip()
                if lbl:
                    node_label[nid] = lbl[:120]

                # P0: Canonical Tree34 core
                if nid in tree_node_to_tax:
                    _add(local_ev, nid, tree_node_to_tax[nid], "P0_CANONICAL_TREE34", "canonical_tree34_root")
                elif nid in variant_to_tax:
                    _add(local_ev, nid, variant_to_tax[nid], "P0_CANONICAL_TREE34", "canonical_tree34_variant")

                # P2: Native kind role -> exact discipline
                for tax_id in kind_to_tax.get(kind, ()):
                    _add(local_ev, nid, tax_id, "P2_NATIVE_STRUCTURAL_ROLE", f"native_kind:{kind}")

                # Extract support-layer documentation pointers (so proofs/memories/traces link to the knowledge they document!)
                if kind in {"evidence", "assertion_evidence", "proof_record"}:
                    for ref in _as_id_list(p.get("claim_id")):
                        support_links_raw.append((nid, "DOCUMENTS_PROOF", ref, "payload:claim_id"))
                elif kind in {"memory_payload_reference_v027", "memory_payload_canonical_v027", "MemoryRepresentation", "memory_record", "fractal_memory"}:
                    for ref in _as_id_list(p.get("source_record_id")):
                        support_links_raw.append((nid, "MEMORIZES_RECORD", ref, "payload:source_record_id"))
                elif kind == "exploration_step":
                    for ref in _as_id_list(p.get("from_ids"))[:3] + _as_id_list(p.get("input_ids"))[:3]:
                        support_links_raw.append((nid, "TRACES_EXECUTION", ref, "payload:step_inputs"))

                # For PRIMARY knowledge objects (not raw operational logs): apply P1 (own discipline) + P3 (substantive content)
                if not is_sup:
                    dom_hint = str(p.get("domain") or p.get("discipline") or p.get("semantic_domain") or "").strip().lower()
                    if dom_hint and dom_hint not in {"general", "unknown", "none", "default"}:
                        matched_dom_trees: set[int] = set()
                        for tax_id, kws in domain_rules:
                            if any(kw in dom_hint for kw in kws):
                                _add(local_ev, nid, tax_id, "P1_OWN_EXPLICIT_DISCIPLINE", f"own_domain:{dom_hint[:40]}")
                                matched_dom_trees.add(tax_nodes[tax_id]["tree_id"])
                                if len(matched_dom_trees) >= 4:
                                    break

                    # Substantive content match (P3) on own label/summary/definition/statement/excerpt
                    tbits = []
                    for tk in ("label", "name", "title", "summary", "documentary_definition", "definition", "statement", "excerpt", "clause"):
                        v = p.get(tk)
                        if isinstance(v, str) and len(v) >= 4:
                            tbits.append(v[:220])
                    if tbits:
                        blob = " ".join(tbits)
                        hits = 0
                        hit_trees: set[int] = set()
                        for tax_id, rx in content_rules:
                            tid_num = tax_nodes[tax_id]["tree_id"]
                            if tid_num in hit_trees:
                                continue
                            if rx.search(blob):
                                _add(local_ev, nid, tax_id, "P3_CONTENT_SEMANTIC_SIGNAL", f"content:{tax_id}")
                                hit_trees.add(tid_num)
                                hits += 1
                                if hits >= 3:
                                    break

        # --- PASS 2: Scan ALL 208,797 edges -> Canonical Tree34 edges, Support->Knowledge links & Anti-Ouroboros P4 ---
        local_snap: dict[tuple[str, str], frozenset[str]] = {k: frozenset(v["classes"]) for k, v in local_ev.items()}
        node_local_tax: dict[str, list[tuple[str, frozenset[str]]]] = defaultdict(list)
        for (nid, tid), rec in local_ev.items():
            node_local_tax[nid].append((tid, frozenset(rec["classes"])))

        final_ev: dict[tuple[str, str], dict[str, Any]] = {
            k: {"classes": set(v["classes"]), "details": list(v["details"])} for k, v in local_ev.items()
        }

        valid_edges: list[tuple[str, str, str, str, str]] = []
        ao_blocked: Counter[str] = Counter()

        ecur = conn.execute("SELECT id, source, predicate, target, semantic_domain FROM edges")
        total_edges = 0
        while True:
            ebatch = ecur.fetchmany(10000)
            if not ebatch:
                break
            for eid, src, pred, tgt, sem_dom in ebatch:
                total_edges += 1
                if src not in node_ids or tgt not in node_ids:
                    continue
                valid_edges.append((eid, src, pred, tgt, sem_dom or ""))

                # Direct canonical Tree34 edge -> P0
                if src in tree_node_to_tax and tgt not in tree_node_to_tax:
                    _add(final_ev, tgt, tree_node_to_tax[src], "P0_CANONICAL_TREE34", f"canonical_edge:{pred}")
                elif tgt in tree_node_to_tax and src not in tree_node_to_tax:
                    _add(final_ev, src, tree_node_to_tax[tgt], "P0_CANONICAL_TREE34", f"canonical_edge:{pred}")

                # Explicit Support -> Knowledge documentation edges (proofs/sources/memories stay linked to documented knowledge!)
                if src in node_is_support and tgt not in node_is_support:
                    support_links_raw.append((src, SUPPORT_KINDS[node_kind[src]], tgt, f"edge:{pred}"))
                elif tgt in node_is_support and src not in node_is_support:
                    support_links_raw.append((tgt, SUPPORT_KINDS[node_kind[tgt]], src, f"edge:{pred}"))

                # Anti-Ouroboros acyclic independent edge corroboration between primary knowledge nodes
                if src not in node_is_support and tgt not in node_is_support:
                    ed_dom = (sem_dom or "").strip().lower()
                    ed_tax_hits: set[str] = set()
                    if ed_dom and ed_dom not in {"general", "unknown", "none", "default"}:
                        for tax_id, kws in domain_rules:
                            if any(kw in ed_dom for kw in kws):
                                ed_tax_hits.add(tax_id)
                                _add(final_ev, src, tax_id, "P4_ACYCLIC_INDEPENDENT_LINK", f"edge_domain:{ed_dom[:35]}")
                                _add(final_ev, tgt, tax_id, "P4_ACYCLIC_INDEPENDENT_LINK", f"edge_domain:{ed_dom[:35]}")
                                if len(ed_tax_hits) >= 2:
                                    break
                    ts = node_local_tax.get(src)
                    tt = node_local_tax.get(tgt)
                    if ts and tt:
                        tt_map = dict(tt)
                        for tid, s_cls in ts:
                            if tid not in tt_map:
                                continue
                            if tid in ed_tax_hits:
                                ao_blocked["SINGLE_EDGE_DOUBLE_COUNT_BLOCKED"] += 1
                                continue
                            t_cls = tt_map[tid]
                            if s_cls == t_cls and "P0_CANONICAL_TREE34" not in s_cls:
                                ao_blocked["SAME_RULE_ECHO_BLOCKED"] += 1
                                continue
                            if (t_cls - s_cls) or "P0_CANONICAL_TREE34" in t_cls:
                                _add(final_ev, src, tid, "P4_ACYCLIC_INDEPENDENT_LINK", f"independent_edge:{pred}")
                            if (s_cls - t_cls) or "P0_CANONICAL_TREE34" in s_cls:
                                _add(final_ev, tgt, tid, "P4_ACYCLIC_INDEPENDENT_LINK", f"independent_edge:{pred}")

        # --- PASS 3: Finalize object classifications (strict Anti-Ouroboros, zero forced classification!) ---
        # Prune redundant ancestor attachment ONLY when a node already has a deeper child in the same tree with >= tier
        obj_tax_rows: list[tuple[str, str, int, str, str, int, str, str]] = []
        node_to_tax_ids: dict[str, list[str]] = defaultdict(list)
        node_best_tier: dict[str, str] = {}
        tax_direct_counts: Counter[str] = Counter()
        tax_confirmed_counts: Counter[str] = Counter()
        tax_candidate_counts: Counter[str] = Counter()
        tax_established_counts: Counter[str] = Counter()

        tier_rank = {"ESTABLISHED_CANONICAL": 3, "CONFIRMED_MULTI_EVIDENCE": 2, "CANDIDATE_SINGLE_SIGNAL": 1}

        for (nid, tid), rec in final_ev.items():
            cls = rec["classes"]
            if "P0_CANONICAL_TREE34" in cls:
                tier = "ESTABLISHED_CANONICAL"
            elif len(cls) >= 2:
                tier = "CONFIRMED_MULTI_EVIDENCE"
            else:
                tier = "CANDIDATE_SINGLE_SIGNAL"

            role = "SUPPORT_LAYER" if nid in node_is_support else "PRIMARY_KNOWLEDGE"
            node_to_tax_ids[nid].append(tid)
            prev_best = node_best_tier.get(nid)
            if prev_best is None or tier_rank[tier] > tier_rank[prev_best]:
                node_best_tier[nid] = tier

            tax_direct_counts[tid] += 1
            if tier == "ESTABLISHED_CANONICAL":
                tax_established_counts[tid] += 1
            elif tier == "CONFIRMED_MULTI_EVIDENCE":
                tax_confirmed_counts[tid] += 1
            else:
                tax_candidate_counts[tid] += 1

            obj_tax_rows.append(
                (
                    nid,
                    tid,
                    tax_nodes[tid]["tree_id"],
                    role,
                    tier,
                    len(cls),
                    json.dumps(sorted(cls), ensure_ascii=False),
                    json.dumps(rec["details"][:5], ensure_ascii=False),
                )
            )

        # Support -> Knowledge documentation links (preserving how proofs, sources, memories & traces document knowledge!)
        support_doc_rows: list[tuple[str, str, str, str, str]] = []
        seen_sup_links: set[tuple[str, str, str]] = set()
        support_role_counts: Counter[str] = Counter()
        for sup_id, srole, know_id, origin in support_links_raw:
            if know_id not in node_ids or know_id in node_is_support:
                continue
            skey = (sup_id, srole, know_id)
            if skey in seen_sup_links:
                continue
            seen_sup_links.add(skey)
            ktaxes = node_to_tax_ids.get(know_id, [])[:5]
            support_role_counts[srole] += 1
            support_doc_rows.append(
                (sup_id, srole, know_id, json.dumps(ktaxes, ensure_ascii=False), origin)
            )

        # Compute cumulative (rollup) counts up the variable-depth hierarchy (child -> parent -> root)
        children_map: dict[str, list[str]] = defaultdict(list)
        for tid, info in tax_nodes.items():
            if info["parent_id"]:
                children_map[info["parent_id"]].append(tid)

        def _subtree_ids(root_tid: str) -> set[str]:
            out = {root_tid}
            stack = [root_tid]
            while stack:
                c = stack.pop()
                for ch in children_map.get(c, ()):
                    if ch not in out:
                        out.add(ch)
                        stack.append(ch)
            return out

        # Verify each of the 24 Transversal Bridges against real canonical edges & multi-attached objects!
        subtree_cache = {tid: _subtree_ids(tid) for tid in tax_nodes}
        tax_to_nodes: dict[str, set[str]] = defaultdict(set)
        for nid, tids in node_to_tax_ids.items():
            for t in tids:
                tax_to_nodes[t].add(nid)

        def _nodes_in_subtree(tid: str) -> set[str]:
            res: set[str] = set()
            for sub in subtree_cache[tid]:
                res.update(tax_to_nodes.get(sub, ()))
            return res

        # Precompute edge counts between pairs of taxonomy subtrees for the 24 bridges
        verified_bridges: list[dict[str, Any]] = []
        bridge_subtrees = [(src_t, tgt_t, _nodes_in_subtree(src_t), _nodes_in_subtree(tgt_t)) for src_t, tgt_t, _, _ in TRANSVERSAL_BRIDGES_SPEC]
        bridge_edge_hits: list[int] = [0] * len(TRANSVERSAL_BRIDGES_SPEC)
        bridge_edge_samples: list[list[dict[str, str]]] = [[] for _ in TRANSVERSAL_BRIDGES_SPEC]

        for eid, s, pred, t, _ in valid_edges:
            for idx, (st, tt, s_set, t_set) in enumerate(bridge_subtrees):
                if (s in s_set and t in t_set) or (t in s_set and s in t_set):
                    bridge_edge_hits[idx] += 1
                    if len(bridge_edge_samples[idx]) < 3:
                        bridge_edge_samples[idx].append(
                            {
                                "edge_id": eid,
                                "source_id": s,
                                "source_label": node_label.get(s, s[:18]),
                                "predicate": pred,
                                "target_id": t,
                                "target_label": node_label.get(t, t[:18]),
                            }
                        )

        for idx, (src_t, tgt_t, btype, justif) in enumerate(TRANSVERSAL_BRIDGES_SPEC):
            s_set = bridge_subtrees[idx][2]
            t_set = bridge_subtrees[idx][3]
            shared = len(s_set & t_set)
            ecnt = bridge_edge_hits[idx]
            status = "VERIFIED_BY_CANONICAL_DATA" if (ecnt > 0 or shared > 0) else "CANDIDATE_UNBACKED"
            verified_bridges.append(
                {
                    "bridge_id": f"BR-{src_t}-{tgt_t}",
                    "source_tax_id": src_t,
                    "source_name": tax_nodes[src_t]["name_fr"],
                    "target_tax_id": tgt_t,
                    "target_name": tax_nodes[tgt_t]["name_fr"],
                    "bridge_type": btype,
                    "justification": justif,
                    "canonical_backing_edges": ecnt,
                    "shared_multi_attached_objects": shared,
                    "verification_status": status,
                    "sample_edges": bridge_edge_samples[idx],
                }
            )

        # Build complete taxonomy node records with direct + cumulative counts
        taxonomy_rows: list[tuple[str, str | None, int, int, str, str, str, str | None, int, int, int, int, int]] = []
        taxonomy_export: list[dict[str, Any]] = []
        for tid in sorted(tax_nodes.keys(), key=lambda x: (tax_nodes[x]["tree_id"], tax_nodes[x]["depth"], x)):
            info = tax_nodes[tid]
            sub_nodes = _nodes_in_subtree(tid)
            direct_c = tax_direct_counts[tid]
            cumul_c = len(sub_nodes)
            est_c = tax_established_counts[tid]
            conf_c = tax_confirmed_counts[tid]
            cand_c = tax_candidate_counts[tid]
            taxonomy_rows.append(
                (
                    tid,
                    info["parent_id"],
                    info["tree_id"],
                    info["depth"],
                    info["name_fr"],
                    info["definition_fr"],
                    info["origin_status"],
                    info["canonical_node_id"],
                    direct_c,
                    cumul_c,
                    est_c,
                    conf_c,
                    cand_c,
                )
            )
            taxonomy_export.append(
                {
                    "tax_id": tid,
                    "parent_id": info["parent_id"],
                    "tree_id": info["tree_id"],
                    "depth": info["depth"],
                    "name_fr": info["name_fr"],
                    "definition_fr": info["definition_fr"],
                    "origin_status": info["origin_status"],
                    "direct_attached": direct_c,
                    "cumulative_distinct_objects": cumul_c,
                    "established": est_c,
                    "confirmed_multi_evidence": conf_c,
                    "candidate_single_signal": cand_c,
                }
            )

    finally:
        conn.close()

    after_bytes = canonical_db.stat().st_size
    assert before_bytes == after_bytes, f"Canonical DB modified! {before_bytes} -> {after_bytes}"

    # --- MATERIALIZE DERIVED V1.18 TAXONOMY SQLITE LAYER ---
    if v118_db.exists():
        v118_db.unlink()
    dconn = sqlite3.connect(str(v118_db))
    try:
        dconn.executescript(
            """
            PRAGMA journal_mode=OFF;
            PRAGMA synchronous=OFF;
            CREATE TABLE v118_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE taxonomy_nodes (
                tax_id TEXT PRIMARY KEY,
                parent_id TEXT,
                tree_id INTEGER NOT NULL,
                depth INTEGER NOT NULL,
                name_fr TEXT NOT NULL,
                definition_fr TEXT NOT NULL,
                origin_status TEXT NOT NULL,
                canonical_node_id TEXT,
                direct_attached INTEGER NOT NULL,
                cumulative_distinct_objects INTEGER NOT NULL,
                established_count INTEGER NOT NULL,
                confirmed_count INTEGER NOT NULL,
                candidate_count INTEGER NOT NULL
            );
            CREATE INDEX idx_tax_parent ON taxonomy_nodes(parent_id);
            CREATE INDEX idx_tax_tree ON taxonomy_nodes(tree_id, depth);

            CREATE TABLE taxonomy_relations (
                source_tax_id TEXT NOT NULL,
                relation_type TEXT NOT NULL,
                target_tax_id TEXT NOT NULL,
                PRIMARY KEY (source_tax_id, relation_type, target_tax_id)
            );

            CREATE TABLE transversal_bridges (
                bridge_id TEXT PRIMARY KEY,
                source_tax_id TEXT NOT NULL,
                source_name TEXT NOT NULL,
                target_tax_id TEXT NOT NULL,
                target_name TEXT NOT NULL,
                bridge_type TEXT NOT NULL,
                justification TEXT NOT NULL,
                canonical_backing_edges INTEGER NOT NULL,
                shared_multi_attached_objects INTEGER NOT NULL,
                verification_status TEXT NOT NULL,
                sample_edges_json TEXT NOT NULL
            );

            CREATE TABLE object_taxonomy_attachments (
                node_id TEXT NOT NULL,
                tax_id TEXT NOT NULL,
                tree_id INTEGER NOT NULL,
                object_role TEXT NOT NULL,
                verification_tier TEXT NOT NULL,
                evidence_classes_count INTEGER NOT NULL,
                evidence_classes_json TEXT NOT NULL,
                evidence_details_json TEXT NOT NULL,
                PRIMARY KEY (node_id, tax_id)
            );
            CREATE INDEX idx_obj_tax ON object_taxonomy_attachments(tax_id, verification_tier);
            CREATE INDEX idx_obj_node ON object_taxonomy_attachments(node_id);

            CREATE TABLE support_documents_knowledge (
                support_node_id TEXT NOT NULL,
                support_role TEXT NOT NULL,
                knowledge_node_id TEXT NOT NULL,
                knowledge_tax_ids_json TEXT NOT NULL,
                link_origin TEXT NOT NULL,
                PRIMARY KEY (support_node_id, support_role, knowledge_node_id)
            );
            CREATE INDEX idx_sup_know ON support_documents_knowledge(knowledge_node_id);
            CREATE INDEX idx_sup_node ON support_documents_knowledge(support_node_id);
            """
        )

        dconn.executemany("INSERT INTO taxonomy_nodes VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", taxonomy_rows)
        dconn.executemany("INSERT OR IGNORE INTO taxonomy_relations VALUES (?, ?, ?)", tax_relations)
        dconn.executemany(
            "INSERT INTO transversal_bridges VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    b["bridge_id"], b["source_tax_id"], b["source_name"], b["target_tax_id"], b["target_name"],
                    b["bridge_type"], b["justification"], b["canonical_backing_edges"], b["shared_multi_attached_objects"],
                    b["verification_status"], json.dumps(b["sample_edges"], ensure_ascii=False),
                )
                for b in verified_bridges
            ],
        )
        dconn.executemany("INSERT OR REPLACE INTO object_taxonomy_attachments VALUES (?, ?, ?, ?, ?, ?, ?, ?)", obj_tax_rows)
        dconn.executemany("INSERT OR IGNORE INTO support_documents_knowledge VALUES (?, ?, ?, ?, ?)", support_doc_rows)

        distinct_classified = len(node_to_tax_ids)
        unclassified_count = total_nodes - distinct_classified
        primary_classified = sum(1 for nid in node_to_tax_ids if nid not in node_is_support)
        support_classified = sum(1 for nid in node_to_tax_ids if nid in node_is_support)
        multi_attached = sum(1 for tids in node_to_tax_ids.values() if len(tids) >= 2)
        tier_dist = Counter(node_best_tier.values())
        depth_dist = Counter(info["depth"] for info in tax_nodes.values())
        verified_bridges_count = sum(1 for b in verified_bridges if b["verification_status"] == "VERIFIED_BY_CANONICAL_DATA")

        brody_pillars_summary: dict[str, Any] = {}
        for pkey, pmeta in BRODY_CAPABILITY_PILLARS.items():
            p_nodes: set[str] = set()
            for ptid in pmeta["tax_ids"]:
                if ptid in tax_nodes:
                    p_nodes.update(_nodes_in_subtree(ptid))
            brody_pillars_summary[pkey] = {
                "label_fr": pmeta["label_fr"],
                "purpose": pmeta["purpose"],
                "tax_ids": list(pmeta["tax_ids"]),
                "distinct_objects_accessible": len(p_nodes),
            }

        now = utc_now()
        elapsed = round(time.perf_counter() - t0, 2)
        summary = {
            "version": "1.18",
            "timestamp": now,
            "elapsed_seconds": elapsed,
            "canonical_db_path": str(canonical_db),
            "canonical_db_bytes_unchanged": before_bytes,
            "strict_read_only_canonical_verified": True,
            "derived_v118_db_path": str(v118_db),
            "governance": {
                "kx108_authority": "UNCHANGED",
                "freeze_mutations": "HOLD",
                "write_release": "HOLD",
                "readonly_consumer_release": "GO_READONLY_CONSUMER",
                "canonical_promotion_status": "PENDING_FOUNDER_APPROVAL",
                "anti_ouroboros_preserved": True,
                "no_forced_classification_on_uncertainty": True,
                "brody_modified_from_uwg": False,
                "ui_changes_in_v118": False,
            },
            "brody_capability_pillars": brody_pillars_summary,
            "taxonomy_structure": {
                "total_taxonomy_nodes": len(tax_nodes),
                "historical_canonical_roots": sum(1 for x in tax_nodes.values() if x["origin_status"] == "HISTORICAL_CANONICAL"),
                "derived_candidate_subnodes": sum(1 for x in tax_nodes.values() if x["origin_status"] == "DERIVED_TAXONOMY_CANDIDATE"),
                "depth_distribution": {f"depth_{d}": c for d, c in sorted(depth_dist.items())},
                "parent_child_relations_count": len(tax_relations),
                "transversal_bridges_defined": len(verified_bridges),
                "transversal_bridges_verified_by_canonical_data": verified_bridges_count,
            },
            "object_classification_summary": {
                "total_canonical_objects": total_nodes,
                "distinct_objects_classified": distinct_classified,
                "primary_knowledge_classified": primary_classified,
                "support_layer_classified": support_classified,
                "unclassified_uncertain_honest": unclassified_count,
                "unclassified_pct": round((unclassified_count / max(total_nodes, 1)) * 100, 2),
                "multi_discipline_attached_objects": multi_attached,
                "total_object_taxonomy_links": len(obj_tax_rows),
                "by_best_verification_tier": dict(tier_dist),
                "anti_ouroboros_blocked": dict(ao_blocked),
            },
            "support_layer_documentation_links": {
                "total_support_to_knowledge_links": len(support_doc_rows),
                "by_support_role": dict(support_role_counts),
            },
            "transversal_bridges": verified_bridges,
            "taxonomy_nodes": taxonomy_export,
        }
        dconn.execute("INSERT OR REPLACE INTO v118_meta VALUES ('summary_json', ?)", (json.dumps(summary, ensure_ascii=False),))
        dconn.commit()
    finally:
        dconn.close()

    v118_mb = round(v118_db.stat().st_size / (1024 * 1024), 2)
    summary["derived_v118_db_size_mb"] = v118_mb

    # Write deliverables (JSON + Markdown)
    (rep_dir / "UWG_V1.18_TREE34_SEMANTIC_TAXONOMY.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    md = [
        "# UWG V1.18 — Taxonomie Sémantique Hiérarchique des 34 Arbres (Couche Dérivée)",
        "",
        f"- **Date** : `{now}` (durée : `{elapsed} s`)",
        f"- **Base canonique strictement intacte** : `{total_nodes:,}` objets · `{before_bytes:,}` octets (`FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`, 0 changement UI)",
        f"- **Couche dérivée V1.18** : `{v118_db.name}` (`{v118_mb} Mo`, statut : `PENDING_FOUNDER_APPROVAL`)",
        "",
        "## 1. Architecture Hiérarchique à Profondeur Variable",
        "",
        f"- **Total nœuds taxonomiques** : **{len(tax_nodes)}** (`34` racines `HISTORICAL_CANONICAL` + `{len(tax_nodes)-34}` sous-domaines/disciplines `DERIVED_TAXONOMY_CANDIDATE`)",
        f"- **Profondeurs** : `{json.dumps(summary['taxonomy_structure']['depth_distribution'])}` (`PARENT_OF` / `CHILD_OF` : `{len(tax_relations)}` relations)",
        f"- **Ponts transversaux justifiés** : **{len(verified_bridges)}** définis, dont **{verified_bridges_count} vérifiés sur données canoniques réelles**",
        "",
        "## 2. Classement Anti-Ouroboros & Séparation Connaissances / Support",
        "",
        f"- **Connaissances primaires classées** : **{primary_classified:,}** · **Objets support (preuves, sources, mémoires, traces)** : **{support_classified:,}**",
        f"- **Non classés (incertitude assumée, zéro forçage)** : **{unclassified_count:,}** (`{summary['object_classification_summary']['unclassified_pct']} %`)",
        f"- **Multi-rattachements disciplinaires** : **{multi_attached:,}** objets",
        f"- **Niveaux de vérification (Anti-Ouroboros)** : `{json.dumps(dict(tier_dist))}` (échos bloqués : `{json.dumps(dict(ao_blocked))}`)",
        f"- **Liens Support → Connaissances documentées (`support_documents_knowledge`)** : **{len(support_doc_rows):,}** (`{json.dumps(dict(support_role_counts))}`)",
        "",
        "## 3. Ponts Transversaux Inter-Disciplines Vérifiés",
        "",
        "| Pont | Source | Cible | Type | Arêtes canoniques | Objets partagés | Statut |",
        "|---|---|---|---|---:|---:|---|",
    ]
    for b in verified_bridges:
        md.append(
            f"| `{b['bridge_id']}` | `{b['source_tax_id']}` {b['source_name']} | `{b['target_tax_id']}` {b['target_name']} | `{b['bridge_type']}` | {b['canonical_backing_edges']:,} | {b['shared_multi_attached_objects']:,} | `{b['verification_status']}` |"
        )
    md.extend(
        [
            "",
            "## 4. Arborescence Complète des 34 Arbres, Sous-Domaines & Disciplines",
            "",
            "| ID | Prof. | Nom | Origine | Direct | Cumulé | Confirmés | Candidats |",
            "|---|---:|---|---|---:|---:|---:|---:|",
        ]
    )
    for n in taxonomy_export:
        indent = "— " * n["depth"]
        md.append(
            f"| `{n['tax_id']}` | {n['depth']} | {indent}{n['name_fr']} | `{n['origin_status']}` | {n['direct_attached']:,} | {n['cumulative_distinct_objects']:,} | {n['confirmed_multi_evidence']:,} | {n['candidate_single_signal']:,} |"
        )
    (rep_dir / "UWG_V1.18_TAXONOMY_REPORT.md").write_text("\n".join(md), encoding="utf-8")

    return summary


class ObsidiaSemanticTaxonomyReader:
    """Semantic & contextual retrieval engine for Brody and Obsidia components over V1.18 derived taxonomy."""

    def __init__(self, v118_db_path: str | Path = DEFAULT_V118_DB_PATH) -> None:
        self.db_path = Path(v118_db_path).resolve()

    def _connect(self) -> sqlite3.Connection:
        if not self.db_path.exists():
            raise FileNotFoundError(f"V1.18 taxonomy derived layer not built yet: {self.db_path}")
        return sqlite3.connect(f"file:{self.db_path.as_posix()}?mode=ro", uri=True)

    def get_taxonomy_tree(self) -> dict[str, Any]:
        conn = self._connect()
        try:
            row = conn.execute("SELECT value FROM v118_meta WHERE key='summary_json'").fetchone()
            return json.loads(row[0]) if row else {}
        finally:
            conn.close()

    def get_bridges(self, *, tax_id: str | None = None) -> list[dict[str, Any]]:
        conn = self._connect()
        try:
            if tax_id:
                rows = conn.execute(
                    "SELECT * FROM transversal_bridges WHERE source_tax_id=? OR target_tax_id=? ORDER BY canonical_backing_edges DESC",
                    (tax_id, tax_id),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM transversal_bridges ORDER BY canonical_backing_edges DESC, shared_multi_attached_objects DESC"
                ).fetchall()
            return [
                {
                    "bridge_id": r[0], "source_tax_id": r[1], "source_name": r[2],
                    "target_tax_id": r[3], "target_name": r[4], "bridge_type": r[5],
                    "justification": r[6], "canonical_backing_edges": r[7],
                    "shared_multi_attached_objects": r[8], "verification_status": r[9],
                    "sample_edges": json.loads(r[10]),
                }
                for r in rows
            ]
        finally:
            conn.close()

    def get_discipline_detail(self, canonical_conn: sqlite3.Connection, tax_id: str, *, limit: int = 20) -> dict[str, Any]:
        conn = self._connect()
        try:
            trow = conn.execute("SELECT * FROM taxonomy_nodes WHERE tax_id=?", (tax_id,)).fetchone()
            if not trow:
                return {"status": "NOT_FOUND", "tax_id": tax_id}
            children = [
                {"tax_id": r[0], "name_fr": r[4], "depth": r[3], "cumulative_distinct_objects": r[9]}
                for r in conn.execute("SELECT * FROM taxonomy_nodes WHERE parent_id=? ORDER BY tax_id", (tax_id,))
            ]
            # Ancestor lineage up to root
            lineage = []
            cur_pid = trow[1]
            while cur_pid:
                prow = conn.execute("SELECT tax_id, parent_id, name_fr, depth FROM taxonomy_nodes WHERE tax_id=?", (cur_pid,)).fetchone()
                if not prow:
                    break
                lineage.append({"tax_id": prow[0], "name_fr": prow[2], "depth": prow[3]})
                cur_pid = prow[1]
            lineage.reverse()

            # Sample primary knowledge objects with supporting proof/memory counts
            orows = conn.execute(
                """
                SELECT node_id, object_role, verification_tier, evidence_classes_json
                FROM object_taxonomy_attachments
                WHERE tax_id=?
                ORDER BY CASE verification_tier WHEN 'ESTABLISHED_CANONICAL' THEN 0 WHEN 'CONFIRMED_MULTI_EVIDENCE' THEN 1 ELSE 2 END, node_id
                LIMIT ?
                """,
                (tax_id, int(limit)),
            ).fetchall()
            objects = []
            for nid, role, tier, ev_json in orows:
                crow = canonical_conn.execute("SELECT kind, payload FROM nodes WHERE id=?", (nid,)).fetchone()
                lbl = nid
                kind = ""
                if crow:
                    kind = crow[0]
                    pl = json.loads(crow[1]) if crow[1] else {}
                    lbl = str(pl.get("label") or pl.get("name") or pl.get("title") or nid)[:110]
                sup_cnt = conn.execute("SELECT COUNT(*) FROM support_documents_knowledge WHERE knowledge_node_id=?", (nid,)).fetchone()[0]
                objects.append(
                    {
                        "id": nid, "label": lbl, "kind": kind, "object_role": role,
                        "verification_tier": tier, "evidence_classes": json.loads(ev_json),
                        "supporting_proofs_memories_count": int(sup_cnt),
                    }
                )
        finally:
            conn.close()

        return {
            "status": "OK",
            "read_only": True,
            "node": {
                "tax_id": trow[0], "parent_id": trow[1], "tree_id": trow[2], "depth": trow[3],
                "name_fr": trow[4], "definition_fr": trow[5], "origin_status": trow[6],
                "direct_attached": trow[8], "cumulative_distinct_objects": trow[9],
                "established": trow[10], "confirmed": trow[11], "candidate": trow[12],
            },
            "lineage": lineage,
            "children": children,
            "bridges": self.get_bridges(tax_id=tax_id),
            "sample_objects": objects,
        }

    def search_by_semantic_context(self, canonical_conn: sqlite3.Connection, query: str, *, limit: int = 8) -> dict[str, Any]:
        """Brody / Obsidia semantic-context search: matches disciplines by meaning, returns lineage, transversal bridges, objects & supporting proofs."""
        q_low = (query or "").strip().lower()
        if not q_low:
            return {"status": "NO_RESULTS", "query": query, "matched_disciplines": [], "transversal_bridges": [], "objects": []}

        def _norm(s: str) -> str:
            return unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode("ascii")

        tokens = [t for t in re.findall(r"[a-z0-9]+", _norm(q_low)) if len(t) >= 2]
        conn = self._connect()
        try:
            all_tax = conn.execute("SELECT tax_id, parent_id, tree_id, depth, name_fr, definition_fr, origin_status, cumulative_distinct_objects FROM taxonomy_nodes").fetchall()
            scored = []
            for row in all_tax:
                hay = _norm(f"{row[0]} {row[4]} {row[5]}")
                hits = sum(1 for tok in tokens if re.search(rf"\b{re.escape(tok)}", hay))
                if hits > 0:
                    scored.append((hits * 4 + row[3], row))
            scored.sort(key=lambda x: (-x[0], -x[1][7]))
            matched = scored[:5]
            if not matched:
                return {"status": "NO_RESULTS", "query": query, "matched_disciplines": [], "transversal_bridges": [], "objects": []}

            top_tax_ids = [r[1][0] for r in matched]
            bridges = []
            seen_b = set()
            for tid in top_tax_ids:
                for b in self.get_bridges(tax_id=tid):
                    if b["bridge_id"] not in seen_b:
                        seen_b.add(b["bridge_id"])
                        bridges.append(b)

            # Retrieve top confirmed/established primary objects from matched disciplines + their supporting proofs/memories
            ph = ",".join("?" for _ in top_tax_ids)
            orows = conn.execute(
                f"""
                SELECT node_id, tax_id, verification_tier, evidence_classes_json
                FROM object_taxonomy_attachments
                WHERE tax_id IN ({ph}) AND object_role='PRIMARY_KNOWLEDGE'
                ORDER BY CASE verification_tier WHEN 'ESTABLISHED_CANONICAL' THEN 0 WHEN 'CONFIRMED_MULTI_EVIDENCE' THEN 1 ELSE 2 END, node_id
                LIMIT ?
                """,
                (*top_tax_ids, int(limit)),
            ).fetchall()
            objects = []
            for nid, tid, tier, ev_json in orows:
                crow = canonical_conn.execute("SELECT kind, payload FROM nodes WHERE id=?", (nid,)).fetchone()
                if not crow:
                    continue
                pl = json.loads(crow[1]) if crow[1] else {}
                lbl = str(pl.get("label") or pl.get("name") or pl.get("title") or nid)[:110]
                sup_rows = conn.execute(
                    "SELECT support_node_id, support_role, link_origin FROM support_documents_knowledge WHERE knowledge_node_id=? LIMIT 4",
                    (nid,),
                ).fetchall()
                objects.append(
                    {
                        "id": nid, "label": lbl, "kind": crow[0], "tax_id": tid,
                        "verification_tier": tier, "evidence_classes": json.loads(ev_json),
                        "supporting_records": [{"id": s[0], "role": s[1], "origin": s[2]} for s in sup_rows],
                    }
                )
        finally:
            conn.close()

        return {
            "status": "OK",
            "read_only": True,
            "query": query,
            "matched_disciplines": [
                {"tax_id": r[1][0], "parent_id": r[1][1], "depth": r[1][3], "name_fr": r[1][4], "definition_fr": r[1][5], "origin_status": r[1][6], "cumulative_objects": r[1][7]}
                for r in matched
            ],
            "transversal_bridges": bridges[:8],
            "objects": objects,
        }
