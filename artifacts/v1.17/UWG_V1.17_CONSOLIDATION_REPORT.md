# UWG V1.17 — Consolidation Sémantique Tree34 × Anti-Ouroboros

- **Date** : `2026-12-22T18:21:35.858726+00:00` (durée : `247.68 s`)
- **Base canonique strictement intacte** : `208,346` objets · `208,797` relations · `3,490,471,936` octets (`FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`, 0 changement UI)
- **Couche dérivée V1.17** : `uwg_v117_tree34_anti_ouroboros.sqlite3` (`194.9 Mo`)

## 1. Audit du Référentiel Fondateur Tree34

- Corpus historique vérifié : `Eaubin08/obsidia-x108-proofs` (`48f0c2fb...`) — 34 arbres, 8 catégories, 9 domaines runtime.
- Sous-branches présentes dans le corpus canonique historique : **0** → les **43 sous-branches** introduites en V1.16 sont toutes explicitement marquées **`DERIVED_CANDIDATE`**.

## 2. Résultat de l'Audit Anti-Ouroboros & Ablation LOFO

- **`ESTABLISHED_CANONICAL`** : **174** objets
- **`CONFIRMED_ANTI_OUROBOROS`** (≥ 2 classes de preuves réellement indépendantes & acycliques) : **56,367** objets
- **`DOWNGRADED_CANDIDATE_OUROBOROS`** (rétrogradés depuis V1.16 après détection d'écho de même règle / double comptage d'arête) : **63,023** objets
- **`CANDIDATE_UNVERIFIED`** (mono-signal conservé candidat) : **86,651** objets
- **`UNCLASSIFIED_ISOLATED`** : **2,131** objets (`1.02 %`)
- Corroborations artificielles bloquées : `{"POINTER_SAME_RULE_ECHO_BLOCKED": 100448, "SAME_RULE_ECHO_CYCLE_BLOCKED": 116021, "SINGLE_EDGE_DOUBLE_COUNT_BLOCKED": 12604}`
- Transitions liens V1.16 → V1.17 : `{"V116_VERIFIED_CONFIRMED_ANTI_OUROBOROS": 46173, "V116_CANDIDATE_REMAINED_CANDIDATE": 352989, "V116_CANDIDATE_PROMOTED_MULTI_EVIDENCE": 14494, "V116_VERIFIED_DOWNGRADED_ANTI_OUROBOROS": 93680, "NEW_IN_V117_CANDIDATE_UNVERIFIED": 24942, "NEW_IN_V117_CONFIRMED_ANTI_OUROBOROS": 197, "NEW_IN_V117_ESTABLISHED_CANONICAL": 235}`

### Ablation Leave-One-Family-Out (LOFO)

| Ablation (classe retirée) | Établis | Confirmés multi-preuves | Candidats seuls | Liens perdus |
|---|---:|---:|---:|---:|
| `without_P1_OWN_EXPLICIT_DISCIPLINE` | 235 | 19,123 | 479,153 | 34,199 |
| `without_P2_NATIVE_STRUCTURAL_ROLE` | 235 | 42,060 | 250,418 | 239,997 |
| `without_P3_CONTENT_SEMANTIC_SIGNAL` | 235 | 45,776 | 479,128 | 7,571 |
| `without_P4_ACYCLIC_INDEPENDENT_LINK` | 235 | 16,577 | 326,054 | 189,844 |

## 3. Consolidation des 1 229 Arêtes Orphelines & 1 367 Pointeurs Natifs Cassés

- **Arêtes orphelines (`1229`)** : `{"TARGET_RECOVERED_IN_CANONICAL_EVENTS": 261, "ABSENT_OBJECT": 966, "TARGET_RECOVERED_ALIAS": 2}`
- **Pointeurs natifs cassés (`1367`)** : `{"TARGET_RECOVERED_IN_CANONICAL_EVENTS": 1153, "ABSENT_OBJECT": 214}`
- **Alias Tree34 récupérés (`corresponds_to_tree34`)** : `2` (`T19` et `T24` résolus sans créer de cible fictive).

## 4. Bilan Avant / Après par Arbre (V1.16 → V1.17)

| Code | Arbre | V1.16 Vérifiés | V1.17 Établis | V1.17 Confirmés Anti-Ouroboros | V1.17 Rétrogradés | V1.17 Candidats |
|---|---|---:|---:|---:|---:|---:|
| T01 | Arbre de l’Humain | 193 | 4 | 52 | 141 | 248 |
| T02 | Arbre de la Conscience | 0 | 6 | 0 | 0 | 0 |
| T03 | Arbre de la Perception | 3 | 5 | 0 | 3 | 970 |
| T04 | Arbre du Sens | 1,832 | 4 | 325 | 1,682 | 12,031 |
| T05 | Arbre de l’Identité | 0 | 4 | 0 | 0 | 0 |
| T06 | Arbre de la Compréhension | 641 | 5 | 0 | 641 | 56,612 |
| T07 | Arbre de l’Organisation | 0 | 7 | 0 | 0 | 401 |
| T08 | Arbre de la Pensée | 79 | 4 | 0 | 79 | 4,928 |
| T09 | Arbre de l’Intelligence | 19 | 5 | 6 | 13 | 5,866 |
| T10 | Arbre du Langage | 9,792 | 5 | 14,634 | 8,798 | 42,979 |
| T11 | Arbre de la Science | 54,640 | 16 | 35,591 | 19,258 | 39,017 |
| T12 | Arbre de la Technique | 2,524 | 5 | 816 | 1,712 | 2,445 |
| T13 | Arbre de l’Art | 4,621 | 5 | 1,642 | 2,980 | 3,886 |
| T14 | Arbre de la Philosophie | 126 | 4 | 45 | 81 | 16 |
| T15 | Arbre de la Spiritualité | 0 | 4 | 0 | 0 | 3 |
| T16 | Arbre de la Relation | 38 | 3 | 12 | 26 | 1 |
| T17 | Arbre du Collectif | 36 | 5 | 11 | 25 | 9 |
| T18 | Arbre de la Transmission | 794 | 7 | 90 | 792 | 48,747 |
| T19 | Arbre de la Culture | 0 | 28 | 12 | 0 | 507 |
| T20 | Arbre de l’Action | 1,467 | 5 | 0 | 1,467 | 23,481 |
| T21 | Arbre de la Création | 0 | 5 | 0 | 0 | 12 |
| T22 | Arbre de la Transformation | 200 | 5 | 0 | 200 | 8,478 |
| T23 | Arbre du Temps | 6,067 | 6 | 1,514 | 4,564 | 4,457 |
| T24 | Arbre de la Mémoire | 32,551 | 6 | 1,547 | 31,005 | 2,807 |
| T25 | Arbre de l’Histoire | 6,234 | 43 | 3,261 | 3,071 | 4,809 |
| T26 | Arbre de la Cohérence | 3 | 4 | 0 | 3 | 1,520 |
| T27 | Arbre de la Vérité | 5,219 | 5 | 879 | 4,382 | 85,447 |
| T28 | Arbre de la Valeur | 0 | 3 | 0 | 0 | 4 |
| T29 | Arbre de la Finalité | 5 | 5 | 2 | 5 | 616 |
| T30 | Arbre Cognitif Global | 20 | 6 | 14 | 9 | 73 |
| T31 | Arbre des Flux | 9,009 | 5 | 408 | 9,004 | 17,852 |
| T32 | Arbre des Connexions | 3,738 | 4 | 2 | 3,737 | 9,585 |
| T33 | Arbre de l’Optimisation | 0 | 3 | 0 | 0 | 20 |
| T34 | Arbre de la Stabilité | 2 | 4 | 1 | 2 | 104 |

## 5. Parcours Inter-Arbres Concrets Rejouables & Réciproques Vérifiés

- **Parcours qualifiés & rejoués avec succès sur la base canonique** : **29** (`all_replays_passed=True`)
- **Paires couvertes** : `T04<->T10, T11<->T12, T11<->T27, T11<->T31, T12<->T17, T18<->T24, T23<->T25, T31<->T32`

| Path ID | Paire | Départ | Relation | Arrivée | Replay | Réciproque |
|---|---|---|---|---|---|---|
| `v117-path-T11-T12-01` | Science <-> Technique | T11: code and | `CAUSES` | T12: an error if entered at a Pyt | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T11-T12-02` | Science <-> Technique | T11: “heterogeneous”, meaning tha | `CONTAINS` | T12: elements of a variety of typ | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T11-T12-03` | Science <-> Technique | T11: a new list, but slicing an a | `REFERS_TO` | T12: the | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T11-T12-04` | Science <-> Technique | T11: The shape of an array | `IS_A` | T12: tuple of non-negative intege | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-mhop-T04-T10-01` | Langage <-> Sens | T04: 71ad5de7-4248-5842-a | `SOURCE_SUPPORTS_PROPOSITION_CANDIDATE` | T10: Recovered grammar frame: en | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-mhop-T04-T10-02` | Langage <-> Sens | T04: 8193ee54-c2ec-59fd-b | `SOURCE_SUPPORTS_PROPOSITION_CANDIDATE` | T10: Recovered grammar frame: en | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-mhop-T04-T10-03` | Langage <-> Sens | T04: b757e7bc-d104-5624-b | `SOURCE_SUPPORTS_PROPOSITION_CANDIDATE` | T10: Recovered grammar frame: en | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-mhop-T18-T24-01` | Mémoire <-> Transmission | T18: Cuneiform writing emerges in | `HAS_TEMPORAL_FRAME` | T24: Cuneiform writing emerges in | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-mhop-T18-T24-02` | Mémoire <-> Transmission | T18: Laser Interferometry & Direc | `LINKED_TO_TREE34_V107` | T24: Cuneiform writing emerges in | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-mhop-T18-T24-03` | Mémoire <-> Transmission | T18: Arbre de la Transmission | `HAS_VERSIONED_COGNITIVE_TREE_MEMBERSHIP` | T24: Cuneiform writing emerges in | `True` | `EXACT_RECIPROCAL_DIRECTED_EDGE` |
| `v117-path-T27-T11-01` | Science <-> Vérité | T27: https://api.crossref.org/wor | `SOURCE_FOR` | T11: Acquired source representati | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T27-T11-02` | Science <-> Vérité | T27: https://api.crossref.org/wor | `SOURCE_FOR` | T11: PeerJ | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T27-T11-03` | Science <-> Vérité | T27: https://api.crossref.org/wor | `SOURCE_FOR` | T11: False | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T27-T11-04` | Science <-> Vérité | T27: https://api.crossref.org/wor | `SOURCE_FOR` | T11: DOI | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T25-T23-01` | Histoire <-> Temps | T25: https://www.wikidata.org/w/a | `SOURCE_FOR` | T23: Acquired source representati | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T23-T25-02` | Histoire <-> Temps | T23: Research path: Ada Lovelace  | `RETRIEVED_VIA` | T25: https://www.wikidata.org/w/a | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T25-T23-03` | Histoire <-> Temps | T25: https://api.crossref.org/wor | `SOURCE_FOR` | T23: Acquired source representati | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T25-T23-04` | Histoire <-> Temps | T25: https://api.crossref.org/wor | `SOURCE_FOR` | T23: message | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T12-T17-01` | Technique <-> Collectif | T12: Stored-Program Architecture, | `LINKED_TO_TREE34_V106` | T17: Arbre du Collectif | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T12-T17-02` | Technique <-> Collectif | T12: Packet-Switched Networks, TC | `SYSTEMIC_INTERDEPENDENCE_V106` | T17: Cyber-Sovereignty, Submarine | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T17-T12-03` | Technique <-> Collectif | T17: Energy Transition, Critical  | `SYSTEMIC_INTERDEPENDENCE_V106` | T12: Semiconductor Supply-Chain C | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T17-T12-04` | Technique <-> Collectif | T17: Nuclear Non-Proliferation Tr | `LINKED_TO_TREE34_V107` | T12: Arbre de la Technique | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T11-T31-01` | Science <-> Flux | T11: reverse exploration of Lasiu | `INTELLECTUAL_DOMAIN_BRIDGE` | T31: forward exploration of Lasiu | `True` | `EXACT_RECIPROCAL_DIRECTED_EDGE` |
| `v117-path-T11-T31-02` | Science <-> Flux | T11: cross_domain exploration of  | `INTELLECTUAL_DOMAIN_BRIDGE` | T31: forward exploration of Lasiu | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T11-T31-03` | Science <-> Flux | T11: upscale exploration of Lasiu | `INTELLECTUAL_DOMAIN_BRIDGE` | T31: forward exploration of Lasiu | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T11-T31-04` | Science <-> Flux | T11: alternate_representation exp | `INTELLECTUAL_DOMAIN_BRIDGE` | T31: forward exploration of Lasiu | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T31-T32-01` | Flux <-> Connexions | T31: Arbre des Flux | `MEMBER_OF_VERSIONED_TREE_CATEGORY` | T32: Arbres liés à Obsidia / AGI | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-path-T32-T31-02` | Flux <-> Connexions | T32: Arbre des Connexions | `MEMBER_OF_VERSIONED_TREE_CATEGORY` | T31: Arbres liés à Obsidia / AGI | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |
| `v117-mhop-T32-T31-03` | Flux <-> Connexions | T32: ARBRE_32__Arbre_des_Connexio | `SAME_ID_NAME_ACROSS_VERSIONED_REGISTRIES` | T31: Arbres liés à Obsidia / AGI | `True` | `REVERSE_TRAVERSAL_VERIFIED_ASYMMETRIC_DIRECTION` |