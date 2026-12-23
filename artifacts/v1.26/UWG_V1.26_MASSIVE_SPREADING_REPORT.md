# UWG V1.26 — Étendage Massif, Corrélation Inter-Arbres (Ordres 2 & 3) & Circulation Réelle Obsidia

- **Date** : `2026-12-23T16:37:40.459311+00:00` · **Passe incrémentale reprenable** : `11.21s`
- **Couche dérivée versionnée** : `data/derived/v126_massive_spreading.sqlite3` (`159.27 Mo`) — **Base canonique strictement intacte** (`3494367232` octets, `208 346` nœuds, `208 797` relations).
- **Gouvernance** : `FREEZE=HOLD` · `WRITE_RELEASE=HOLD` · `KX108_ONLY` · `Tree34 ↛ ACT` · `brody_used_in_reasoning = 0` (`PENDING_MEGA11_ATTESTATION`) · **aucune couverture forcée à 100 %**.

## 1. Évolution des objets isolés, de la couverture & des relations (V1.24 → V1.25 → V1.26)

| Indicateur | V1.24 | V1.25 | **V1.26** |
|---|---:|---:|---:|
| Objets isolés restants (sur 89 824 initiaux) | 89 824 | 89 483 | **1721** (**-87762 en V1.26**, réduction cumulée **98.08 %**) |
| Arbres natifs connectés aux adaptateurs P1 | 6 / 34 | 32 / 34 | **33 / 34** (reste honnêtement : `T28`) |
| Sous-domaines `VALIDATED_INDEPENDENT_SOURCE` (sur 98) | 0 | 22 | **48** (`42` corroborés · `8` candidats · `42` promus sur sources indépendantes) |
| Relations typées cumulées (12 familles) | 0 | 39131 | **225412** (**+186281 en V1.26**) |
| Relations inter-arbres cumulées | 0 | 16481 | **150485** (**+134004 en V1.26**) |
| Chemins contrôlés exploitables (ordres 1 + 2 + 3) | 0 | 37 | **117** (`45` ordre 2 · `35` ordre 3) |
| Rejets Anti-Ouroboros cumulés | — | 567 | **572** |
| Rattachements multidimensionnels secondaires V1.26 | — | — | **108804** (sans duplication d'identité) |

## 2. Relations cumulées (V1.25 + V1.26) par type & par angle V1.26

| Type de relation | V1.25 | +V1.26 | **Cumulé** |
|---|---:|---:|---:|
| `SEMANTIC_PROXIMITY` | 13070 | +3 | **13073** |
| `DEPENDENCY` | 1671 | +73700 | **75371** |
| `RECIPROCITY` | 15 | +11936 | **11951** |
| `OPPOSITION` | 5 | +182 | **187** |
| `ANALOGY` | 283 | +69 | **352** |
| `ISOMORPHISM` | 1079 | +166 | **1245** |
| `TRANSFORMATION` | 6866 | +30632 | **37498** |
| `IMPLICATION` | 429 | +6006 | **6435** |
| `ATTESTED_CAUSALITY` | 224 | +148 | **372** |
| `APPLICATION_CONDITION` | 1761 | +2029 | **3790** |
| `CONTRADICTION` | 14 | +0 | **14** |
| `PROOF` | 13714 | +61410 | **75124** |

- **Angles V1.26** : `{"CONTEXTE": 73797, "MATHEMATIQUES": 244, "RECIPROCITE": 11936, "SENS": 40110, "STRUCTURE": 39850, "TRANSFORMATIONS": 20344}`
- **T25 (`Arbre de l'Histoire`)** : `CONNECTED_P1_VIA_REAL_HISTORICAL_EVENTS`
- **T28 (`Arbre de la Valeur`)** : `AXIO_NORMATIVE_PRIMARY_GAP_WITH_SECONDARY_GOVERNANCE_CONTEXT`

## 3. Accélération CPU / GPU (V1.23 ComputeBackend)

| Opération | Backend | Charge | CPU (ms) | GPU/Auto (ms) | Gain | Candidats → Qualifiés / Rejetés |
|---|---|---|---:|---:|---:|---|
| `batch_cosine_similarity_isolated_to_anchors` | `NUMPY_CPU` (Intel64 Family 6 Model 186 Stepping 3, GenuineIntel) | `23x1600x256` | 21.75 | 23.9 | **0.91×** | 8 → 3 / 5 |
| `spmv_csr_massive_v125_v126_graph` | `OPENCL_3_0` (Intel(R) UHD Graphics) | `89708_nodes_129131_edges` | 44.53 | 15.44 | **2.88×** | 89708 → 129131 / 0 |

## 4. Évaluation qualitative & détection de contradictions (8 nouvelles questions, SANS vs AVEC étendage)

- **Exactitude** : `4/8` → **`8/8`**
- **Pertinence domaine moyenne** : `0.249` → **`0.833`**
- **Détection de contradictions** : `0/2` → **`2/2`**
- **Influence effective P1 (Étape 3 mesurée)** : **`7/8`** (`brody_used_in_reasoning = 0`)

## 5. Circulation 3 étapes vers les organes Obsidia (`RECEPTION` / `SELECTION` / `EFFECTIVE_INFLUENCE`)

- **`B7_TRANSLATOR`** : `{"RETAINED_CLOSED_SCHEMA": {"count": 32, "reception_verified": 32, "effective_influence_verified": 0}}`
- **`BRODY_MEGA11`** : `{"RETAINED_CONTRACT_ONLY": {"count": 32, "reception_verified": 32, "effective_influence_verified": 0}}`
- **`CAP-COMP-01`** : `{"SELECTED": {"count": 6, "reception_verified": 6, "effective_influence_verified": 6}}`
- **`CAP-CTX-01`** : `{"CANDIDATE_SECONDARY_ONLY": {"count": 2, "reception_verified": 2, "effective_influence_verified": 0}, "SELECTED": {"count": 6, "reception_verified": 6, "effective_influence_verified": 6}}`
- **`CAP-MEM-01`** : `{"RETAINED_READONLY_SCHEMA": {"count": 32, "reception_verified": 32, "effective_influence_verified": 0}}`
- **`CAP-ORCH-01`** : `{"SELECTED": {"count": 6, "reception_verified": 6, "effective_influence_verified": 6}}`
- **`GMS_SIGMA_21D`** : `{"RETAINED_NON_SOVEREIGN": {"count": 32, "reception_verified": 32, "effective_influence_verified": 0}}`
- **`P1_CAP_ORCH_CTX_COMP`** : `{"SELECTED": {"count": 32, "reception_verified": 32, "effective_influence_verified": 32}}`

## 6. Lacunes restantes (transparentes)

- **Types d'objets encore isolés (`1721`)** : `{"provenance": 432, "contextual_reference_resolution": 162, "cognitive_method_experience": 154, "semantic_repetition_audit": 112, "knowledge_connection_candidate_v042": 102, "phenomenon_structure_candidate": 68, "concept_characterization_candidate": 50, "g1_g2_g3_synthesis_v067": 50, "multi_era_composition_v072": 50, "doctrine_source_reference": 36}`
- **Arbre encore non relié P1** : `T28` (`T28` : lacune axiologique primaire dans le corpus canonique).
