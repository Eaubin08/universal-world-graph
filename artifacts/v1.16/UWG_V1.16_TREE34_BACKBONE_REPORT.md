# UWG V1.16 — Ossature Structurelle Tree34 & Chemins Inter-Arbres Obsidia

- **Date** : `2026-12-22T17:51:06.091917+00:00` (durée : `133.67 s`)
- **Base canonique strictement intacte** : `208,346` objets · `208,797` relations · `3,490,471,936` octets (`FREEZE=HOLD`, `KX108=UNCHANGED`, aucune modification UI)
- **Couche dérivée Tree34** : `uwg_v116_tree34_backbone.sqlite3` (`225.42 Mo`)

## 1. Vérification Multi-Preuves (Sans promotion abusive des candidats)

- **Établis canoniques (`ESTABLISHED_CANONICAL`)** : **174** objets
- **Vérifiés par corroboration multi-preuves (`VERIFIED_STRUCTURAL`, ≥ 2 familles de preuves indépendantes)** : **104,931** objets
- **Candidats mono-signal non promus (`CANDIDATE_UNVERIFIED`)** : **100,971** objets
- **Non classés / isolés honnêtement (`UNCLASSIFIED_ISOLATED`)** : **2,270** objets (`1.09 %`)
- **Relations manquantes / cassées isolées** : `1,229` arêtes SQLite orphelines · `1,367` pointeurs internes natifs sans cible
- **Nœuds pivots multi-arbres vérifiés** : **26,259** · **Paires inter-arbres exploitables** : **278**
- **Pointeurs natifs exploités** : `220,433` (mémoire v0.27 `source_record_id`, preuves `claim_id`, chemins Ouroboros `start/end_record_ids`, enrichissements `source_id`, `SymbolRecord.referenced_ids`)

## 2. Cartographie par Famille d'Objets

| Famille | Objets | Établis | Vérifiés | Candidats seuls | Non classés | Arbres principaux |
|---|---:|---:|---:|---:|---:|---|
| Langage & Parsing Sémantique | 53,071 | 0 | 3,579 | 49,492 | 0 | T10(53071), T06(53071) |
| Connaissances & Entités Générales (rattachées par preuves/domaines) | 43,435 | 49 | 38,087 | 3,029 | 2,270 | T27(40623), T18(40609), T11(34562), T25(5250) |
| Mémoire Native & Représentations | 32,445 | 0 | 32,372 | 73 | 0 | T24(32445), T20(6626), T31(3362), T09(3274) |
| Preuves & Vérification | 31,998 | 0 | 5,301 | 26,697 | 0 | T27(31998), T11(25911), T25(3997), T23(3665) |
| Chemins & Explorations Ouroboros | 23,971 | 0 | 13,211 | 10,760 | 0 | T31(23417), T11(22531), T20(14918), T32(13322) |
| Propositions Sémantiques | 9,215 | 0 | 9,131 | 84 | 0 | T04(9215), T11(8363), T10(5980), T08(3275) |
| Transformations & Approfondissements | 8,500 | 0 | 217 | 8,283 | 0 | T22(8500), T10(4066), T06(3867), T11(1849) |
| Méthodes & Savoir-faire | 3,179 | 0 | 674 | 2,505 | 0 | T20(2794), T09(2511), T27(1011), T18(1010) |
| Science, Lois & Modèles | 1,837 | 0 | 1,831 | 6 | 0 | T11(1837), T10(961), T18(883), T27(883) |
| Représentations Symboliques | 465 | 0 | 441 | 24 | 0 | T10(465), T24(465), T18(465), T27(465) |
| Chronologie & Histoire Universelle | 137 | 43 | 79 | 15 | 0 | T25(137), T23(137), T18(72), T27(71) |
| Référentiel Tree34 | 79 | 77 | 0 | 2 | 0 | T18(79), T27(79), T09(79), T23(20) |
| Structures & Invariants | 9 | 0 | 8 | 1 | 0 | T26(9), T11(9), T18(9), T27(9) |
| Géopolitique & Collectif | 5 | 5 | 0 | 0 | 0 | T17(5), T34(5), T16(5), T12(4) |

## 3. Bilan Structurel par Arbre (T01 à T34)

| Code | Arbre | Domaine Runtime | Établis | Vérifiés (multi-preuves) | Candidats seuls | Total | Force inter-arbres |
|---|---|---|---:|---:|---:|---:|---:|
| T01 | Arbre de l’Humain | I_FONDAMENTAUX | 4 | 193 | 155 | 352 | 9,716 |
| T02 | Arbre de la Conscience | I_FONDAMENTAUX | 6 | 0 | 7 | 13 | 47 |
| T03 | Arbre de la Perception | I_FONDAMENTAUX | 5 | 3 | 959 | 967 | 1,153 |
| T04 | Arbre du Sens | I_FONDAMENTAUX | 4 | 1,832 | 7,839 | 9,675 | 37,624 |
| T05 | Arbre de l’Identité | I_FONDAMENTAUX | 4 | 0 | 5 | 9 | 20 |
| T06 | Arbre de la Compréhension | COGNITION | 5 | 641 | 56,430 | 57,076 | 11,133 |
| T07 | Arbre de l’Organisation | COGNITION | 7 | 0 | 17 | 24 | 57 |
| T08 | Arbre de la Pensée | COGNITION | 4 | 79 | 3,861 | 3,944 | 4,238 |
| T09 | Arbre de l’Intelligence | COGNITION | 5 | 19 | 5,860 | 5,884 | 15,796 |
| T10 | Arbre du Langage | COGNITION | 5 | 9,792 | 56,612 | 66,409 | 80,043 |
| T11 | Arbre de la Science | EPISTEMICS | 16 | 54,640 | 42,300 | 96,956 | 377,611 |
| T12 | Arbre de la Technique | EPISTEMICS | 5 | 2,524 | 2,259 | 4,788 | 23,915 |
| T13 | Arbre de l’Art | EPISTEMICS | 5 | 4,621 | 3,203 | 7,829 | 36,319 |
| T14 | Arbre de la Philosophie | EPISTEMICS | 4 | 126 | 8 | 138 | 1,313 |
| T15 | Arbre de la Spiritualité | EPISTEMICS | 4 | 0 | 3 | 7 | 15 |
| T16 | Arbre de la Relation | SOCIAL | 3 | 38 | 0 | 41 | 227 |
| T17 | Arbre du Collectif | SOCIAL | 5 | 36 | 0 | 41 | 325 |
| T18 | Arbre de la Transmission | SOCIAL | 7 | 794 | 49,760 | 50,561 | 221,282 |
| T19 | Arbre de la Culture | SOCIAL | 28 | 0 | 321 | 349 | 125 |
| T20 | Arbre de l’Action | PLANNING | 5 | 1,467 | 23,539 | 25,011 | 50,441 |
| T21 | Arbre de la Création | PLANNING | 5 | 0 | 3 | 8 | 24 |
| T22 | Arbre de la Transformation | PLANNING | 5 | 200 | 8,306 | 8,511 | 12,146 |
| T23 | Arbre du Temps | TEMPORAL | 6 | 6,067 | 4,068 | 10,141 | 51,756 |
| T24 | Arbre de la Mémoire | TEMPORAL | 6 | 32,551 | 2,291 | 34,848 | 41,088 |
| T25 | Arbre de l’Histoire | TEMPORAL | 43 | 6,234 | 4,254 | 10,531 | 66,844 |
| T26 | Arbre de la Cohérence | GOVERNANCE | 4 | 3 | 1,122 | 1,129 | 1,873 |
| T27 | Arbre de la Vérité | GOVERNANCE | 5 | 5,219 | 76,067 | 81,291 | 287,933 |
| T28 | Arbre de la Valeur | GOVERNANCE | 3 | 0 | 0 | 3 | 12 |
| T29 | Arbre de la Finalité | GOVERNANCE | 5 | 5 | 554 | 564 | 84 |
| T30 | Arbre Cognitif Global | META | 6 | 20 | 5 | 31 | 154 |
| T31 | Arbre des Flux | INFRASTRUCTURE | 5 | 9,009 | 17,797 | 26,811 | 97,978 |
| T32 | Arbre des Connexions | INFRASTRUCTURE | 4 | 3,738 | 9,587 | 13,329 | 66,327 |
| T33 | Arbre de l’Optimisation | INFRASTRUCTURE | 3 | 0 | 0 | 3 | 6 |
| T34 | Arbre de la Stabilité | INFRASTRUCTURE | 4 | 2 | 46 | 52 | 45 |

## 4. Top 20 Chemins Inter-Arbres Réellement Exploitables par Obsidia

| Paire d'arbres | Arêtes SQLite vérifiées | Pivots multi-arbres | Chemins Ouroboros | Ponts mémoire/preuves | Prédicats dominants |
|---|---:|---:|---:|---:|---|
| T11 Arbre de la Science ↔ T27 Arbre de la Vérité | 22,308 | 118 | 346 | 79,710 | `SOURCE_FOR, SOURCE_SUPPORTS_PROPOSITION_CANDIDATE, SOURCE_INTERPRETS_AS` |
| T18 Arbre de la Transmission ↔ T27 Arbre de la Vérité | 5,931 | 786 | 572 | 78,209 | `SOURCE_INTERPRETS_AS, SOURCE_FOR, SOURCE_REPORTS_ORIGIN` |
| T11 Arbre de la Science ↔ T18 Arbre de la Transmission | 6,058 | 47 | 553 | 73,683 | `SOURCE_FOR, SOURCE_SUPPORTS_PROPOSITION_CANDIDATE, SOURCE_INTERPRETS_AS` |
| T11 Arbre de la Science ↔ T31 Arbre des Flux | 10,528 | 6,987 | 0 | 32,659 | `FIRST_PASS_COMPLETION_BRIDGE_V093, HISTORICAL_ACTIVATION_BRIDGE_V092, INTEGRAL_COMBINATORIAL_BRIDGE_V090` |
| T11 Arbre de la Science ↔ T32 Arbre des Connexions | 6,484 | 3,659 | 2,715 | 17,531 | `FIRST_PASS_COMPLETION_BRIDGE_V093, INTEGRAL_COMBINATORIAL_BRIDGE_V090, HISTORICAL_ACTIVATION_BRIDGE_V092` |
| T10 Arbre du Langage ↔ T11 Arbre de la Science | 23,709 | 4,876 | 136 | 471 | `SUMMARY_REFERENCES_PROPOSITION, SOURCE_SUPPORTS_PROPOSITION_CANDIDATE, OBSERVED_AS_LINGUISTIC_STRUCTURE` |
| T11 Arbre de la Science ↔ T13 Arbre de l’Art | 10,484 | 4,615 | 0 | 4,968 | `SOURCE_FOR, HAS_SOURCE_ASSERTION, MASSIVE_ACTIVATION_BRIDGE_V091` |
| T31 Arbre des Flux ↔ T32 Arbre des Connexions | 868 | 3,739 | 2 | 15,044 | `INTELLECTUAL_DOMAIN_BRIDGE, CONCEPTUALLY_COMPLEMENTS, HAS_EXPLORATION_STEP` |
| T18 Arbre de la Transmission ↔ T24 Arbre de la Mémoire | 0 | 2 | 0 | 19,076 | `` |
| T25 Arbre de l’Histoire ↔ T27 Arbre de la Vérité | 6,305 | 42 | 0 | 12,404 | `SOURCE_FOR, SOURCE_INTERPRETS_AS, RETRIEVED_VIA` |
| T24 Arbre de la Mémoire ↔ T27 Arbre de la Vérité | 23 | 0 | 0 | 18,628 | `HISTORICAL_RECENT_CONVERGENCE, RELATION_COMPOSITION_V090, COMPOSITION_OF_COMPOSITIONS_V091` |
| T11 Arbre de la Science ↔ T20 Arbre de l’Action | 158 | 20 | 2,877 | 15,106 | `INTEGRAL_COMBINATORIAL_BRIDGE_V090, EXAMINES, MULTILEVEL_ORG_LINK_V091` |
| T23 Arbre du Temps ↔ T25 Arbre de l’Histoire | 5,456 | 6,070 | 0 | 6,044 | `SOURCE_FOR, HAS_SOURCE_ASSERTION, P31` |
| T04 Arbre du Sens ↔ T10 Arbre du Langage | 15,001 | 1,760 | 0 | 172 | `SHARES_CONCEPT, CONDITIONED_BY, OBSERVED_AS_LINGUISTIC_STRUCTURE` |
| T23 Arbre du Temps ↔ T27 Arbre de la Vérité | 6,153 | 42 | 0 | 10,451 | `SOURCE_FOR, SOURCE_INTERPRETS_AS, RETRIEVED_VIA` |
| T20 Arbre de l’Action ↔ T31 Arbre des Flux | 283 | 1,373 | 2 | 13,973 | `EXAMINES, HAS_EXPLORATION_STEP, INTELLECTUAL_DOMAIN_BRIDGE` |
| T04 Arbre du Sens ↔ T11 Arbre de la Science | 10,042 | 1,609 | 0 | 0 | `SUMMARY_REFERENCES_PROPOSITION, SOURCE_SUPPORTS_PROPOSITION_CANDIDATE, COMPOSED_FROM_PROPOSITION` |
| T18 Arbre de la Transmission ↔ T25 Arbre de l’Histoire | 5,919 | 43 | 55 | 5,324 | `SOURCE_FOR, SOURCE_INTERPRETS_AS, SOURCE_SUPPORTS_PROPOSITION_CANDIDATE` |
| T18 Arbre de la Transmission ↔ T23 Arbre du Temps | 5,773 | 42 | 0 | 4,408 | `SOURCE_FOR, SOURCE_INTERPRETS_AS, RETRIEVED_VIA` |
| T13 Arbre de l’Art ↔ T27 Arbre de la Vérité | 917 | 2 | 0 | 8,779 | `SOURCE_FOR, RETRIEVED_VIA` |