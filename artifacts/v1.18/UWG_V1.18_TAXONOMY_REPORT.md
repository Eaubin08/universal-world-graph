# UWG V1.18 — Taxonomie Sémantique Hiérarchique des 34 Arbres (Couche Dérivée)

- **Date** : `2026-12-22T18:43:47.301414+00:00` (durée : `133.7 s`)
- **Base canonique strictement intacte** : `208,346` objets · `3,490,471,936` octets (`FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`, 0 changement UI)
- **Couche dérivée V1.18** : `uwg_v118_tree34_taxonomy.sqlite3` (`143.32 Mo`, statut : `PENDING_FOUNDER_APPROVAL`)

## 1. Architecture Hiérarchique à Profondeur Variable

- **Total nœuds taxonomiques** : **124** (`34` racines `HISTORICAL_CANONICAL` + `90` sous-domaines/disciplines `DERIVED_TAXONOMY_CANDIDATE`)
- **Profondeurs** : `{"depth_0": 34, "depth_1": 56, "depth_2": 34}` (`PARENT_OF` / `CHILD_OF` : `180` relations)
- **Ponts transversaux justifiés** : **27** définis, dont **25 vérifiés sur données canoniques réelles**

## 2. Classement Anti-Ouroboros & Séparation Connaissances / Support

- **Connaissances primaires classées** : **128,581** · **Objets support (preuves, sources, mémoires, traces)** : **75,903**
- **Non classés (incertitude assumée, zéro forçage)** : **3,862** (`1.85 %`)
- **Multi-rattachements disciplinaires** : **53,797** objets
- **Niveaux de vérification (Anti-Ouroboros)** : `{"CONFIRMED_MULTI_EVIDENCE": 69990, "CANDIDATE_SINGLE_SIGNAL": 134321, "ESTABLISHED_CANONICAL": 173}` (échos bloqués : `{"SAME_RULE_ECHO_BLOCKED": 59842, "SINGLE_EDGE_DOUBLE_COUNT_BLOCKED": 6444}`)
- **Liens Support → Connaissances documentées (`support_documents_knowledge`)** : **138,649** (`{"TRACES_EXECUTION": 8248, "DOCUMENTS_PROOF": 30718, "MEMORIZES_RECORD": 26368, "DOCUMENTS_SOURCE": 73315}`)

## 3. Ponts Transversaux Inter-Disciplines Vérifiés

| Pont | Source | Cible | Type | Arêtes canoniques | Objets partagés | Statut |
|---|---|---|---|---:|---:|---|
| `BR-T11.1.1-T12.1.2` | `T11.1.1` Mécanique quantique & Physique atomique/nucléaire | `T12.1.2` Semi-conducteurs, Transistors & Lithographie VLSI | `ENABLES_TECHNOLOGY` | 4 | 0 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T11.1.4-T12.1.1` | `T11.1.4` Mécanique, Ondes & Systèmes oscillants | `T12.1.1` Circuits électriques, RLC & Électrotechnique | `STRUCTURAL_ISOMORPHISM` | 0 | 1 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T11.1.2-T12.2.2` | `T11.1.2` Électromagnétisme, Optique & Lumière | `T12.2.2` Photonique, Lasers & Télécommunications fibre | `ENABLES_TECHNOLOGY` | 1 | 17 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T12.2.2-T17.2.2` | `T12.2.2` Photonique, Lasers & Télécommunications fibre | `T17.2.2` Cybersouveraineté & Chaînes critiques technologiques | `INFRASTRUCTURE_GEOPOLITICS` | 1 | 0 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T12.1.2-T17.2.2` | `T12.1.2` Semi-conducteurs, Transistors & Lithographie VLSI | `T17.2.2` Cybersouveraineté & Chaînes critiques technologiques | `SUPPLY_CHAIN_DEPENDENCY` | 1 | 1 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T12.1.2-T09.2.2` | `T12.1.2` Semi-conducteurs, Transistors & Lithographie VLSI | `T09.2.2` Apprentissage statistique, Réseaux neuronaux & Transformers | `COMPUTE_SUBSTRATE` | 1 | 0 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T09.2.2-T27.2` | `T09.2.2` Apprentissage statistique, Réseaux neuronaux & Transformers | `T27.2` Provenance, Indépendance & Alignement épistémique | `VERIFICATION_REQUIREMENT` | 0 | 0 | `CANDIDATE_UNBACKED` |
| `BR-T09.2-T30.1` | `T09.2` Intelligence Artificielle | `T30.1` Architecture cognitive Obsidia & Gouvernance KX108 | `COGNITIVE_INTEGRATION` | 1 | 0 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T11.5.1-T17.2.3` | `T11.5.1` Hydrologie & Cycle de l'eau | `T17.2.3` Gouvernance des biens communs (Eau, Climat, Énergie) | `COMMONS_GOVERNANCE` | 0 | 0 | `CANDIDATE_UNBACKED` |
| `BR-T11.5.2-T17.2.3` | `T11.5.2` Climatologie & Sciences atmosphériques | `T17.2.3` Gouvernance des biens communs (Eau, Climat, Énergie) | `COMMONS_GOVERNANCE` | 0 | 1 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T11.4.2-T11.5.1` | `T11.4.2` Cinétique chimique & Catalyse | `T11.5.1` Hydrologie & Cycle de l'eau | `BIOGEOCHEMICAL_IMPACT` | 1,211 | 1 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T03.1-T11.1` | `T03.1` Métrologie & Science de la mesure | `T11.1` Physique | `EMPIRICAL_GROUNDING` | 14,643 | 1,093 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T11.2.4-T12.1.3` | `T11.2.4` Informatique mathématique & Calcul formel | `T12.1.3` Architectures informatiques, Systèmes & Réseaux | `FORMAL_TO_SYSTEMS` | 506 | 1 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T10.1-T04.1` | `T10.1` Linguistique & Structures du langage | `T04.1` Sémantique & Propositions de sens | `SYNTAX_TO_SEMANTICS` | 10,741 | 124 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T04.1-T06.1` | `T04.1` Sémantique & Propositions de sens | `T06.1` Décodage logique & Analyse sémantique | `MEANING_TO_COMPREHENSION` | 8 | 0 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T11.3.3-T12.2.3` | `T11.3.3` Biologie cellulaire, Moléculaire & Génétique | `T12.2.3` Biotechnologie & Ingénierie génomique | `SCIENCE_TO_BIOTECH` | 4 | 1 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T25.2-T11.1` | `T25.2` Histoire des sciences, des techniques & de l'informatique | `T11.1` Physique | `HISTORICAL_TRAJECTORY` | 3,941 | 4 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T25.2-T12.1` | `T25.2` Histoire des sciences, des techniques & de l'informatique | `T12.1` Électronique, Informatique & Matériel | `HISTORICAL_TRAJECTORY` | 84 | 12 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T11.1.5-T23.1` | `T11.1.5` Astronomie, Relativité & Cosmologie | `T23.1` Chronologie universelle & Temps profonds | `DEEP_TIME_SCALE` | 146 | 104 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T11.5.3-T23.1` | `T11.5.3` Géologie, Géochronologie & Tectonique | `T23.1` Chronologie universelle & Temps profonds | `DEEP_TIME_SCALE` | 125 | 122 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T11.2.2-T32.1` | `T11.2.2` Théorie des graphes, Topologie & Analyse spectrale | `T32.1` Ponts inter-domaines & Topologie des connexions | `MATHEMATICAL_TOPOLOGY` | 991 | 4 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T26.1-T34.1` | `T26.1` Structures canoniques, Invariants & Isomorphismes | `T34.1` Homéostasie, Rétroaction & Régulation | `INVARIANCE_TO_STABILITY` | 53 | 1 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T24.1-T18.1` | `T24.1` Mémoire canonique & Payloads natifs | `T18.1` Sources documentaires & Métadonnées savantes | `MEMORY_TRANSMISSION` | 159 | 0 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T27.1-T11` | `T27.1` Preuves empiriques & Extraits vérifiés | `T11` Arbre de la Science | `PROOF_SUPPORTS_SCIENCE` | 566 | 1 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T08.1-T27.1` | `T08.1` Modélisation conceptuelle & Hypothèses | `T27.1` Preuves empiriques & Extraits vérifiés | `HYPOTHESIS_TO_PROOF_DISTINCTION` | 9 | 0 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T14.1.1-T27.2` | `T14.1.1` Logique formelle, Inférence & Non-contradiction | `T27.2` Provenance, Indépendance & Alignement épistémique | `LOGIC_TO_EPISTEMIC_PROOF` | 4 | 0 | `VERIFIED_BY_CANONICAL_DATA` |
| `BR-T22.2-T11.2` | `T22.2` Opérateurs de transformation, Équivalences & Passages de représentation | `T11.2` Mathématiques | `TRANSFORMATION_TO_MATHEMATICS` | 3 | 0 | `VERIFIED_BY_CANONICAL_DATA` |

## 4. Arborescence Complète des 34 Arbres, Sous-Domaines & Disciplines

| ID | Prof. | Nom | Origine | Direct | Cumulé | Confirmés | Candidats |
|---|---:|---|---|---:|---:|---:|---:|
| `T01` | 0 | Arbre de l’Humain | `HISTORICAL_CANONICAL` | 4 | 584 | 0 | 0 |
| `T01.1` | 1 | — Sciences humaines & Démographie | `DERIVED_TAXONOMY_CANDIDATE` | 558 | 558 | 181 | 377 |
| `T01.2` | 1 | — Biologie humaine, Santé & Médecine | `DERIVED_TAXONOMY_CANDIDATE` | 23 | 23 | 0 | 23 |
| `T02` | 0 | Arbre de la Conscience | `HISTORICAL_CANONICAL` | 6 | 6 | 0 | 0 |
| `T02.1` | 1 | — Espace de travail global & États internes | `DERIVED_TAXONOMY_CANDIDATE` | 1 | 1 | 0 | 1 |
| `T02.2` | 1 | — Métacognition & Auto-surveillance | `DERIVED_TAXONOMY_CANDIDATE` | 0 | 0 | 0 | 0 |
| `T03` | 0 | Arbre de la Perception | `HISTORICAL_CANONICAL` | 5 | 7,241 | 0 | 0 |
| `T03.1` | 1 | — Métrologie & Science de la mesure | `DERIVED_TAXONOMY_CANDIDATE` | 6,352 | 6,352 | 2,731 | 3,621 |
| `T03.2` | 1 | — Observation empirique & Instrumentation | `DERIVED_TAXONOMY_CANDIDATE` | 885 | 885 | 5 | 880 |
| `T04` | 0 | Arbre du Sens | `HISTORICAL_CANONICAL` | 4 | 15,962 | 0 | 0 |
| `T04.1` | 1 | — Sémantique & Propositions de sens | `DERIVED_TAXONOMY_CANDIDATE` | 15,815 | 15,866 | 516 | 15,299 |
| `T04.2` | 1 | — Intentionnalité & Interprétation contextuelle | `DERIVED_TAXONOMY_CANDIDATE` | 92 | 92 | 0 | 92 |
| `T04.1.1` | 2 | — — Rôles sémantiques, Prédicats & Relations de sens | `DERIVED_TAXONOMY_CANDIDATE` | 5,991 | 5,991 | 0 | 5,991 |
| `T05` | 0 | Arbre de l’Identité | `HISTORICAL_CANONICAL` | 4 | 4 | 0 | 0 |
| `T05.1` | 1 | — Identité canonique & Continuité référentielle | `DERIVED_TAXONOMY_CANDIDATE` | 1 | 1 | 0 | 1 |
| `T06` | 0 | Arbre de la Compréhension | `HISTORICAL_CANONICAL` | 5 | 165 | 0 | 0 |
| `T06.1` | 1 | — Décodage logique & Analyse sémantique | `DERIVED_TAXONOMY_CANDIDATE` | 119 | 119 | 0 | 119 |
| `T06.2` | 1 | — Explication & Modèles compréhensifs | `DERIVED_TAXONOMY_CANDIDATE` | 42 | 42 | 3 | 39 |
| `T07` | 0 | Arbre de l’Organisation | `HISTORICAL_CANONICAL` | 6 | 2,166 | 0 | 0 |
| `T07.1` | 1 | — Taxonomies, Ontologies & Classifications | `DERIVED_TAXONOMY_CANDIDATE` | 2,159 | 2,159 | 759 | 1,400 |
| `T07.2` | 1 | — Orchestration & Architecture des systèmes de savoir | `DERIVED_TAXONOMY_CANDIDATE` | 3 | 3 | 0 | 3 |
| `T08` | 0 | Arbre de la Pensée | `HISTORICAL_CANONICAL` | 4 | 3,809 | 0 | 0 |
| `T08.1` | 1 | — Modélisation conceptuelle & Hypothèses | `DERIVED_TAXONOMY_CANDIDATE` | 3,800 | 3,800 | 0 | 3,800 |
| `T08.2` | 1 | — Raisonnement inférentiel & Contrefactuel | `DERIVED_TAXONOMY_CANDIDATE` | 5 | 5 | 0 | 5 |
| `T09` | 0 | Arbre de l’Intelligence | `HISTORICAL_CANONICAL` | 5 | 529 | 0 | 0 |
| `T09.1` | 1 | — Résolution algorithmique & Heuristiques | `DERIVED_TAXONOMY_CANDIDATE` | 0 | 0 | 0 | 0 |
| `T09.2` | 1 | — Intelligence Artificielle | `DERIVED_TAXONOMY_CANDIDATE` | 13 | 14 | 4 | 9 |
| `T09.3` | 1 | — Expériences cognitives & Apprentissage méthodologique | `DERIVED_TAXONOMY_CANDIDATE` | 510 | 510 | 487 | 23 |
| `T09.2.1` | 2 | — — IA Symbolique & Graphes de connaissances | `DERIVED_TAXONOMY_CANDIDATE` | 1 | 1 | 0 | 1 |
| `T09.2.2` | 2 | — — Apprentissage statistique, Réseaux neuronaux & Transformers | `DERIVED_TAXONOMY_CANDIDATE` | 3 | 3 | 0 | 3 |
| `T10` | 0 | Arbre du Langage | `HISTORICAL_CANONICAL` | 5 | 56,553 | 0 | 0 |
| `T10.1` | 1 | — Linguistique & Structures du langage | `DERIVED_TAXONOMY_CANDIDATE` | 929 | 54,074 | 222 | 707 |
| `T10.2` | 1 | — Encodage symbolique & Langages formels | `DERIVED_TAXONOMY_CANDIDATE` | 2,474 | 2,474 | 0 | 2,474 |
| `T10.1.1` | 2 | — — Cadres linguistiques & Syntaxe | `DERIVED_TAXONOMY_CANDIDATE` | 40,105 | 40,105 | 37,297 | 2,808 |
| `T10.1.2` | 2 | — — Structures linguistiques apprises & Étymologie | `DERIVED_TAXONOMY_CANDIDATE` | 15,794 | 15,794 | 0 | 15,794 |
| `T11` | 0 | Arbre de la Science | `HISTORICAL_CANONICAL` | 16 | 50,269 | 0 | 0 |
| `T11.1` | 1 | — Physique | `DERIVED_TAXONOMY_CANDIDATE` | 16,800 | 18,284 | 12,166 | 4,634 |
| `T11.2` | 1 | — Mathématiques | `DERIVED_TAXONOMY_CANDIDATE` | 3,906 | 5,638 | 1,676 | 2,230 |
| `T11.3` | 1 | — Sciences du vivant | `DERIVED_TAXONOMY_CANDIDATE` | 8,143 | 13,241 | 3,373 | 4,770 |
| `T11.4` | 1 | — Chimie & Science de la matière | `DERIVED_TAXONOMY_CANDIDATE` | 5,723 | 7,228 | 1,877 | 3,846 |
| `T11.5` | 1 | — Sciences de la Terre, Eau, Climat & Géographie | `DERIVED_TAXONOMY_CANDIDATE` | 6,541 | 11,666 | 1,943 | 4,598 |
| `T11.1.1` | 2 | — — Mécanique quantique & Physique atomique/nucléaire | `DERIVED_TAXONOMY_CANDIDATE` | 97 | 97 | 0 | 97 |
| `T11.1.2` | 2 | — — Électromagnétisme, Optique & Lumière | `DERIVED_TAXONOMY_CANDIDATE` | 36 | 36 | 0 | 36 |
| `T11.1.3` | 2 | — — Thermodynamique & Mécanique des fluides | `DERIVED_TAXONOMY_CANDIDATE` | 114 | 114 | 34 | 80 |
| `T11.1.4` | 2 | — — Mécanique, Ondes & Systèmes oscillants | `DERIVED_TAXONOMY_CANDIDATE` | 29 | 29 | 16 | 13 |
| `T11.1.5` | 2 | — — Astronomie, Relativité & Cosmologie | `DERIVED_TAXONOMY_CANDIDATE` | 1,388 | 1,388 | 491 | 897 |
| `T11.2.1` | 2 | — — Algèbre, Groupes & Symétries | `DERIVED_TAXONOMY_CANDIDATE` | 222 | 222 | 0 | 222 |
| `T11.2.2` | 2 | — — Théorie des graphes, Topologie & Analyse spectrale | `DERIVED_TAXONOMY_CANDIDATE` | 56 | 56 | 1 | 55 |
| `T11.2.3` | 2 | — — Analyse, Équations différentielles & Systèmes dynamiques | `DERIVED_TAXONOMY_CANDIDATE` | 1,544 | 1,544 | 691 | 853 |
| `T11.2.4` | 2 | — — Informatique mathématique & Calcul formel | `DERIVED_TAXONOMY_CANDIDATE` | 657 | 657 | 257 | 400 |
| `T11.3.1` | 2 | — — Biologie évolutive & Paléontologie | `DERIVED_TAXONOMY_CANDIDATE` | 3,378 | 3,378 | 1,661 | 1,717 |
| `T11.3.2` | 2 | — — Écologie, Biodiversité & Milieux marins | `DERIVED_TAXONOMY_CANDIDATE` | 2,967 | 2,967 | 1,047 | 1,920 |
| `T11.3.3` | 2 | — — Biologie cellulaire, Moléculaire & Génétique | `DERIVED_TAXONOMY_CANDIDATE` | 63 | 63 | 0 | 63 |
| `T11.4.1` | 2 | — — Chimie physique & Thermochimie | `DERIVED_TAXONOMY_CANDIDATE` | 2,271 | 2,271 | 609 | 1,662 |
| `T11.4.2` | 2 | — — Cinétique chimique & Catalyse | `DERIVED_TAXONOMY_CANDIDATE` | 1,518 | 1,518 | 688 | 830 |
| `T11.5.1` | 2 | — — Hydrologie & Cycle de l'eau | `DERIVED_TAXONOMY_CANDIDATE` | 3,862 | 3,862 | 2,067 | 1,795 |
| `T11.5.2` | 2 | — — Climatologie & Sciences atmosphériques | `DERIVED_TAXONOMY_CANDIDATE` | 1,425 | 1,425 | 584 | 841 |
| `T11.5.3` | 2 | — — Géologie, Géochronologie & Tectonique | `DERIVED_TAXONOMY_CANDIDATE` | 157 | 157 | 43 | 114 |
| `T11.5.4` | 2 | — — Géographie & Systèmes territoriaux | `DERIVED_TAXONOMY_CANDIDATE` | 1,280 | 1,280 | 444 | 836 |
| `T12` | 0 | Arbre de la Technique | `HISTORICAL_CANONICAL` | 5 | 2,099 | 0 | 0 |
| `T12.1` | 1 | — Électronique, Informatique & Matériel | `DERIVED_TAXONOMY_CANDIDATE` | 658 | 681 | 260 | 398 |
| `T12.2` | 1 | — Énergie, Procédés & Ingénierie appliquée | `DERIVED_TAXONOMY_CANDIDATE` | 342 | 367 | 112 | 230 |
| `T12.3` | 1 | — Méthodes, Procédures & Savoir-faire opératoire | `DERIVED_TAXONOMY_CANDIDATE` | 1,075 | 1,075 | 90 | 985 |
| `T12.1.1` | 2 | — — Circuits électriques, RLC & Électrotechnique | `DERIVED_TAXONOMY_CANDIDATE` | 2 | 2 | 0 | 2 |
| `T12.1.2` | 2 | — — Semi-conducteurs, Transistors & Lithographie VLSI | `DERIVED_TAXONOMY_CANDIDATE` | 3 | 3 | 0 | 3 |
| `T12.1.3` | 2 | — — Architectures informatiques, Systèmes & Réseaux | `DERIVED_TAXONOMY_CANDIDATE` | 632 | 632 | 255 | 377 |
| `T12.2.1` | 2 | — — Machines thermiques, Énergie & Procédés industriels | `DERIVED_TAXONOMY_CANDIDATE` | 9 | 9 | 0 | 9 |
| `T12.2.2` | 2 | — — Photonique, Lasers & Télécommunications fibre | `DERIVED_TAXONOMY_CANDIDATE` | 18 | 18 | 0 | 18 |
| `T12.2.3` | 2 | — — Biotechnologie & Ingénierie génomique | `DERIVED_TAXONOMY_CANDIDATE` | 3 | 3 | 1 | 2 |
| `T13` | 0 | Arbre de l’Art | `HISTORICAL_CANONICAL` | 5 | 5,226 | 0 | 0 |
| `T13.1` | 1 | — Esthétique, Arts & Expressions culturelles | `DERIVED_TAXONOMY_CANDIDATE` | 5,221 | 5,221 | 1,286 | 3,935 |
| `T14` | 0 | Arbre de la Philosophie | `HISTORICAL_CANONICAL` | 4 | 865 | 0 | 0 |
| `T14.1` | 1 | — Épistémologie, Logique & Philosophie des sciences | `DERIVED_TAXONOMY_CANDIDATE` | 8 | 862 | 1 | 7 |
| `T14.1.1` | 2 | — — Logique formelle, Inférence & Non-contradiction | `DERIVED_TAXONOMY_CANDIDATE` | 156 | 156 | 45 | 111 |
| `T14.1.2` | 2 | — — Épistémologie, Hypothèse & Critères de preuve | `DERIVED_TAXONOMY_CANDIDATE` | 703 | 703 | 1 | 702 |
| `T15` | 0 | Arbre de la Spiritualité | `HISTORICAL_CANONICAL` | 4 | 6 | 0 | 0 |
| `T15.1` | 1 | — Métaphysique & Traditions spirituelles | `DERIVED_TAXONOMY_CANDIDATE` | 2 | 2 | 0 | 2 |
| `T16` | 0 | Arbre de la Relation | `HISTORICAL_CANONICAL` | 3 | 4 | 0 | 0 |
| `T16.1` | 1 | — Interactions duales & Protocoles relationnels | `DERIVED_TAXONOMY_CANDIDATE` | 1 | 1 | 0 | 1 |
| `T17` | 0 | Arbre du Collectif | `HISTORICAL_CANONICAL` | 5 | 50 | 0 | 0 |
| `T17.1` | 1 | — Dynamiques sociales & Signaux collectifs | `DERIVED_TAXONOMY_CANDIDATE` | 8 | 8 | 0 | 8 |
| `T17.2` | 1 | — Géopolitique & Gouvernance mondiale | `DERIVED_TAXONOMY_CANDIDATE` | 35 | 39 | 10 | 25 |
| `T17.2.1` | 2 | — — Souveraineté, Traités & Dissuasion stratégique | `DERIVED_TAXONOMY_CANDIDATE` | 10 | 10 | 0 | 10 |
| `T17.2.2` | 2 | — — Cybersouveraineté & Chaînes critiques technologiques | `DERIVED_TAXONOMY_CANDIDATE` | 2 | 2 | 0 | 2 |
| `T17.2.3` | 2 | — — Gouvernance des biens communs (Eau, Climat, Énergie) | `DERIVED_TAXONOMY_CANDIDATE` | 2 | 2 | 0 | 2 |
| `T18` | 0 | Arbre de la Transmission | `HISTORICAL_CANONICAL` | 7 | 1,448 | 0 | 0 |
| `T18.1` | 1 | — Sources documentaires & Métadonnées savantes | `DERIVED_TAXONOMY_CANDIDATE` | 1,401 | 1,401 | 0 | 1,401 |
| `T18.2` | 1 | — Diffusion, Éducation & Transfert intergénérationnel | `DERIVED_TAXONOMY_CANDIDATE` | 43 | 43 | 0 | 43 |
| `T19` | 0 | Arbre de la Culture | `HISTORICAL_CANONICAL` | 28 | 220 | 0 | 0 |
| `T19.1` | 1 | — Civilisations & Patrimoines culturels | `DERIVED_TAXONOMY_CANDIDATE` | 209 | 209 | 0 | 209 |
| `T20` | 0 | Arbre de l’Action | `HISTORICAL_CANONICAL` | 5 | 11,807 | 0 | 0 |
| `T20.1` | 1 | — Exécution opératoire & Traces d'action | `DERIVED_TAXONOMY_CANDIDATE` | 11,802 | 11,802 | 0 | 11,802 |
| `T21` | 0 | Arbre de la Création | `HISTORICAL_CANONICAL` | 5 | 108 | 0 | 0 |
| `T21.1` | 1 | — Synthèses originales & Compositions de connaissances | `DERIVED_TAXONOMY_CANDIDATE` | 103 | 103 | 5 | 98 |
| `T22` | 0 | Arbre de la Transformation | `HISTORICAL_CANONICAL` | 5 | 8,508 | 0 | 0 |
| `T22.1` | 1 | — Transformations structurelles & Approfondissements | `DERIVED_TAXONOMY_CANDIDATE` | 8,501 | 8,501 | 0 | 8,501 |
| `T22.2` | 1 | — Opérateurs de transformation, Équivalences & Passages de représentation | `DERIVED_TAXONOMY_CANDIDATE` | 2 | 2 | 0 | 2 |
| `T23` | 0 | Arbre du Temps | `HISTORICAL_CANONICAL` | 6 | 257 | 0 | 0 |
| `T23.1` | 1 | — Chronologie universelle & Temps profonds | `DERIVED_TAXONOMY_CANDIDATE` | 251 | 251 | 47 | 204 |
| `T24` | 0 | Arbre de la Mémoire | `HISTORICAL_CANONICAL` | 6 | 32,460 | 0 | 0 |
| `T24.1` | 1 | — Mémoire canonique & Payloads natifs | `DERIVED_TAXONOMY_CANDIDATE` | 32,115 | 32,115 | 0 | 32,115 |
| `T24.2` | 1 | — Représentations mémoire avancées (ARS/ARD/Fractal/Continuum) | `DERIVED_TAXONOMY_CANDIDATE` | 339 | 339 | 0 | 339 |
| `T25` | 0 | Arbre de l’Histoire | `HISTORICAL_CANONICAL` | 43 | 6,343 | 0 | 0 |
| `T25.1` | 1 | — Histoire mondiale & Trajectoires des sociétés | `DERIVED_TAXONOMY_CANDIDATE` | 6,341 | 6,341 | 1,600 | 4,741 |
| `T25.2` | 1 | — Histoire des sciences, des techniques & de l'informatique | `DERIVED_TAXONOMY_CANDIDATE` | 879 | 879 | 140 | 739 |
| `T26` | 0 | Arbre de la Cohérence | `HISTORICAL_CANONICAL` | 4 | 110 | 0 | 0 |
| `T26.1` | 1 | — Structures canoniques, Invariants & Isomorphismes | `DERIVED_TAXONOMY_CANDIDATE` | 106 | 106 | 0 | 106 |
| `T27` | 0 | Arbre de la Vérité | `HISTORICAL_CANONICAL` | 5 | 31,071 | 0 | 0 |
| `T27.1` | 1 | — Preuves empiriques & Extraits vérifiés | `DERIVED_TAXONOMY_CANDIDATE` | 29,542 | 29,542 | 0 | 29,542 |
| `T27.2` | 1 | — Provenance, Indépendance & Alignement épistémique | `DERIVED_TAXONOMY_CANDIDATE` | 1,524 | 1,524 | 0 | 1,524 |
| `T28` | 0 | Arbre de la Valeur | `HISTORICAL_CANONICAL` | 3 | 4 | 0 | 0 |
| `T28.1` | 1 | — Éthique, Normes & Hiérarchisation des valeurs | `DERIVED_TAXONOMY_CANDIDATE` | 1 | 1 | 0 | 1 |
| `T29` | 0 | Arbre de la Finalité | `HISTORICAL_CANONICAL` | 5 | 602 | 0 | 0 |
| `T29.1` | 1 | — Objectifs cognitifs & Lacunes de connaissance | `DERIVED_TAXONOMY_CANDIDATE` | 597 | 597 | 7 | 590 |
| `T30` | 0 | Arbre Cognitif Global | `HISTORICAL_CANONICAL` | 5 | 10 | 0 | 0 |
| `T30.1` | 1 | — Architecture cognitive Obsidia & Gouvernance KX108 | `DERIVED_TAXONOMY_CANDIDATE` | 6 | 6 | 0 | 6 |
| `T31` | 0 | Arbre des Flux | `HISTORICAL_CANONICAL` | 5 | 13,773 | 0 | 0 |
| `T31.1` | 1 | — Chemins d'exploration Ouroboros & Trajectoires | `DERIVED_TAXONOMY_CANDIDATE` | 13,768 | 13,768 | 410 | 13,358 |
| `T32` | 0 | Arbre des Connexions | `HISTORICAL_CANONICAL` | 4 | 1,188 | 0 | 0 |
| `T32.1` | 1 | — Ponts inter-domaines & Topologie des connexions | `DERIVED_TAXONOMY_CANDIDATE` | 1,184 | 1,184 | 886 | 298 |
| `T33` | 0 | Arbre de l’Optimisation | `HISTORICAL_CANONICAL` | 3 | 20 | 0 | 0 |
| `T33.1` | 1 | — Efficience algorithmique & Optimisation | `DERIVED_TAXONOMY_CANDIDATE` | 18 | 18 | 0 | 18 |
| `T34` | 0 | Arbre de la Stabilité | `HISTORICAL_CANONICAL` | 4 | 47 | 0 | 0 |
| `T34.1` | 1 | — Homéostasie, Rétroaction & Régulation | `DERIVED_TAXONOMY_CANDIDATE` | 43 | 43 | 0 | 43 |