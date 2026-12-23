# UWG V1.24 — Ancrage Natif des 34 Arbres d'Obsidia (`arbres_34.canon.json`)

- **Date** : `2026-12-23T02:29:37.537358+00:00`
- **Source canonique vérifiée** : `EXTERNAL_ARBRES34_CANON_VERIFIED` (SHA-256 : `0b9af809dd8a4c865b8dbee07ec8f0c8d0b6a95ee364b9dafcb6656bba6d41ff`, correspondance exacte avec le bundle V0.29 : `True`)
- **Gouvernance** : `FREEZE=HOLD` · `WRITE_RELEASE=HOLD` · `KX108_ONLY` · `Tree34 ↛ ACT` · `USED_IN_REASONING = 0` (`PENDING_MEGA11_ATTESTATION`)
- **Intégrité base canonique** : `3494367232` octets avant = `3494367232` octets après (strictement inchangée).

## 1. Bilan d'alignement (34 arbres natifs Obsidia × 98 sous-domaines UWG)

- **Identité racine (34 arbres & 8 familles canoniques)** : **34 / 34 EXACT**, 0 partiel, 0 manquant (aucun arbre concurrent).
- **Sous-domaines UWG (`98`)** : **98** ancrés sous leurs arbres canoniques (0 orphelin), tous étiquetés `DERIVED_TAXONOMY_CANDIDATE` (`0` sous-domaine natif dans `arbres_34.canon.json`).
- **Couverture Stack Obsidia P1 sur les 34 arbres** :
  - `EXACT_ROOT_AND_STACK_CONNECTED` : **6 arbres** (`T04, T05, T10, T11, T12, T14` — `29` éléments disponibles via adaptateurs P1)
  - `PARTIAL_UWG_POPULATED_STACK_UNCONNECTED` : **23 arbres** (UWG peuplé, **0 relié P1** — lacune d'intégration explicite)
  - `MISSING_STACK_AND_SPARSE_PATRIMONY` : **5 arbres** (`T02, T15, T16, T28, T30` — patrimoine UWG minimal ≤ 10 objets & 0 relié P1)
- **Registre runtime `tree_registry.py`** : 16 arbres compilés (batch 1+2) / 18 non encore compilés ; arbres_34.canon.json définit 8 familles documentaires (I..VIII) ; tree_registry.py utilise 9 domaines runtime (VIII_OBSIDIA_AGI scindé en META pour T30 et INFRASTRUCTURE pour T31..T34).
- **Relations** : 65 liens séquentiels provisoires dans `links_to_other_trees.json` vs 27 ponts transversaux UWG vérifiés (`VERIFIED_BY_CANONICAL_DATA`), chevauchement exact : `['T04->06', 'T11->12']`.

## 2. Consommabilité par les contrats natifs P1 & Brody

- **Adaptateurs P1 (`OBSIDIA_UNIFIED/capabilities`)** : montés = `True`, `CAP-ORCH-01` = `True`, `CAP-CTX-01` = `True` (`2` états acceptés, ancres `[ARBRE_XX]` préservées = `True`), `CAP-COMP-01` = `True`, invariants gouvernance = `True`.
- **Contrat relations persistées Brody** : schéma valide = `True` (`12` relations ponts ancrées sur `arbres_34`), `advisory_only=True`, `readonly=True`, `can_decide=False`, `KX108_ONLY`.
- **Attestation honnête Brody** : `brody_used_in_reasoning = 0` · `brody_reasoning_influence_claimed = False` · `mega11_attestation_status = PENDING_MEGA11_ATTESTATION`.

## 3. Tableau complet des 34 arbres natifs

| ID | Famille canonique | Arbre natif (`arbres_34.canon.json`) | Sous-domaines UWG | Objets UWG | P1 dispo | Organes actifs | Statut d'alignement |
|---|---|---|---:|---:|---:|---|---|
| `01` | `I_FONDAMENTAUX` | Arbre de l’Humain | 2 | 584 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `02` | `I_FONDAMENTAUX` | Arbre de la Conscience | 2 | 6 | 0 | — (lacune P1) | Lacune · Patrimoine minimal & Stack non reliée |
| `03` | `I_FONDAMENTAUX` | Arbre de la Perception | 2 | 7241 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `04` | `I_FONDAMENTAUX` | Arbre du Sens | 3 | 15962 | 6 | CAP-COMP-01, CAP-CTX-01, CAP-ORCH-01, UWG_V119_QUALIFIER | Ancré · Connecté P1 |
| `05` | `I_FONDAMENTAUX` | Arbre de l’Identité | 1 | 4 | 2 | CAP-COMP-01, CAP-CTX-01, CAP-ORCH-01, UWG_V119_QUALIFIER | Ancré · Connecté P1 |
| `06` | `II_COGNITIFS` | Arbre de la Compréhension | 2 | 165 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `07` | `II_COGNITIFS` | Arbre de l’Organisation | 2 | 2166 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `08` | `II_COGNITIFS` | Arbre de la Pensée | 2 | 3809 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `09` | `II_COGNITIFS` | Arbre de l’Intelligence | 5 | 529 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `10` | `II_COGNITIFS` | Arbre du Langage | 5 | 56553 | 6 | CAP-COMP-01, CAP-CTX-01, CAP-ORCH-01, UWG_V119_QUALIFIER | Ancré · Connecté P1 |
| `11` | `III_CONNAISSANCE` | Arbre de la Science | 27 | 50269 | 3 | CAP-COMP-01, CAP-CTX-01, CAP-ORCH-01, UWG_V119_QUALIFIER | Ancré · Connecté P1 |
| `12` | `III_CONNAISSANCE` | Arbre de la Technique | 9 | 2099 | 6 | CAP-COMP-01, CAP-CTX-01, CAP-ORCH-01, UWG_V119_QUALIFIER | Ancré · Connecté P1 |
| `13` | `III_CONNAISSANCE` | Arbre de l’Art | 1 | 5226 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `14` | `III_CONNAISSANCE` | Arbre de la Philosophie | 4 | 865 | 6 | CAP-COMP-01, CAP-CTX-01, CAP-ORCH-01, UWG_V119_QUALIFIER | Ancré · Connecté P1 |
| `15` | `III_CONNAISSANCE` | Arbre de la Spiritualité | 1 | 6 | 0 | — (lacune P1) | Lacune · Patrimoine minimal & Stack non reliée |
| `16` | `IV_RELATIONNELS_SOCIAUX` | Arbre de la Relation | 1 | 4 | 0 | — (lacune P1) | Lacune · Patrimoine minimal & Stack non reliée |
| `17` | `IV_RELATIONNELS_SOCIAUX` | Arbre du Collectif | 5 | 50 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `18` | `IV_RELATIONNELS_SOCIAUX` | Arbre de la Transmission | 2 | 1448 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `19` | `IV_RELATIONNELS_SOCIAUX` | Arbre de la Culture | 1 | 220 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `20` | `V_ACTION_TRANSFORMATION` | Arbre de l’Action | 1 | 11807 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `21` | `V_ACTION_TRANSFORMATION` | Arbre de la Création | 1 | 108 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `22` | `V_ACTION_TRANSFORMATION` | Arbre de la Transformation | 3 | 8508 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `23` | `VI_TEMPORELS_MEMORIELS` | Arbre du Temps | 1 | 257 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `24` | `VI_TEMPORELS_MEMORIELS` | Arbre de la Mémoire | 2 | 32460 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `25` | `VI_TEMPORELS_MEMORIELS` | Arbre de l’Histoire | 2 | 6343 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `26` | `VII_META_STRUCTURELS` | Arbre de la Cohérence | 2 | 110 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `27` | `VII_META_STRUCTURELS` | Arbre de la Vérité | 2 | 31071 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `28` | `VII_META_STRUCTURELS` | Arbre de la Valeur | 1 | 4 | 0 | — (lacune P1) | Lacune · Patrimoine minimal & Stack non reliée |
| `29` | `VII_META_STRUCTURELS` | Arbre de la Finalité | 1 | 602 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `30` | `VIII_OBSIDIA_AGI` | Arbre Cognitif Global | 1 | 10 | 0 | — (lacune P1) | Lacune · Patrimoine minimal & Stack non reliée |
| `31` | `VIII_OBSIDIA_AGI` | Arbre des Flux | 1 | 13773 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `32` | `VIII_OBSIDIA_AGI` | Arbre des Connexions | 1 | 1188 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `33` | `VIII_OBSIDIA_AGI` | Arbre de l’Optimisation | 1 | 20 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |
| `34` | `VIII_OBSIDIA_AGI` | Arbre de la Stabilité | 1 | 47 | 0 | — (lacune P1) | Partiel · UWG peuplé, Stack P1 non reliée |

## 4. Vérification UI bidirectionnelle & fenêtre native Rust/Tauri

- **Parcours CDP bidirectionnels** : `PASS` (34 arbres natifs + 8 familles affichés dans Stack Obsidia, `Organe → Arbre → Connaissance` et `Connaissance → Arbre → Organe` sans quitter Stack, arbre lacunaire `T24` vérifié, `Univers de la connaissance` intact).
- **Fenêtre native Win32 (`uwg-knowledge-explorer.exe`)** : `PASS` — captures `native_v124_universe.png` et `native_v124_stack_34trees.png`.
