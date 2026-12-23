# UWG V1.25 — Étendage Multidimensionnel des Données & Enrichissement Réel du Réseau Obsidia

- **Date** : `2026-12-23T16:00:25.486130+00:00` · **Durée pipeline** : `61.45s` (reprise idempotente : `3.21s`)
- **Couche dérivée versionnée** : `data/derived/v125_multidimensional_spreading.sqlite3` (`46.97 Mo`) — **Base canonique strictement intacte** (`3494367232` octets = `3494367232` octets, `208 346` nœuds, `208 797` relations).
- **Gouvernance** : `FREEZE=HOLD` · `WRITE_RELEASE=HOLD` · `KX108_ONLY` · `Tree34 ↛ ACT` · `brody_used_in_reasoning = 0` (`PENDING_MEGA11_ATTESTATION`).

## 1. Bilan Avant (V1.24) / Après (V1.25)

| Indicateur | Avant (V1.24) | Après (V1.25) | Écart mesuré |
|---|---:|---:|---:|
| Arbres natifs connectés aux adaptateurs P1 (sur 34) | 6 / 34 | **32 / 34** | **+26 arbres** (reste `T25, T28`) |
| Sous-domaines qualifiés (98) | 98 `DERIVED_CANDIDATE` | **22 validés** · **51 corroborés** · 25 candidats | Qualification sur sources indépendantes |
| Relations typées (12 familles) | 0 couche étendage | **39131** (dont **16481** inter-arbres) | **+39131** |
| Contradictions détectées | 0 explicite | **14** | **+14** |
| Rejets Anti-Ouroboros (cycles / auto-confirmations / GPU insuffisants) | — | **567** | Filtrage actif |
| Chemins de propagation contrôlée multi-sauts | 0 | **37** (dont chemin phare Oscillateur↔ODE↔RLC↔Dissipation) | **+37** |
| Objets isolés (degré 0 canonique) | 89824 | 89483 (couche dérivée) | **-341 isolés reliés** |
| Rattachements multi-arbres qualifiés (sans duplication d'identité) | 44 031 (V1.18) | **77569** entrées qualifiées V1.25 | Multi-appartenance vérifiée |

## 2. Distribution des 12 types de relations qualifiées

| Type de relation V1.25 | Nombre |
|---|---:|
| `ANALOGY` | 283 |
| `APPLICATION_CONDITION` | 1761 |
| `ATTESTED_CAUSALITY` | 224 |
| `CONTRADICTION` | 14 |
| `DEPENDENCY` | 1671 |
| `IMPLICATION` | 429 |
| `ISOMORPHISM` | 1079 |
| `OPPOSITION` | 5 |
| `PROOF` | 13714 |
| `RECIPROCITY` | 15 |
| `SEMANTIC_PROXIMITY` | 13070 |
| `TRANSFORMATION` | 6866 |

## 3. Exploitation réelle du GPU V1.23 (`ComputeBackend`)

| Opération | Backend / GPU | CPU (ms) | GPU (ms) | Gain | Candidats → Qualifiés / Rejetés |
|---|---|---:|---:|---:|---|
| `batch_cosine_similarity_multitree_spreading` | `OPENCL_3_0` (Intel(R) UHD Graphics) | 38.51 | 112.93 | **0.34×** | 6057 → 5271 / 786 |
| `spmv_csr_spreading_centrality` | `OPENCL_3_0` (Intel(R) UHD Graphics) | 6.08 | 3.61 | **1.68×** | 32963 → 39131 / 0 |

## 4. Ablation A/B sur 6 questions inédites (SANS vs AVEC étendage V1.25)

- **Questions améliorées mesurablement** : **6 / 6**
- **Total relations mobilisées** : `90` → **`183`** · **Chemins multi-sauts** : `13` → **`33`** · **Δ états B6 P1** : **`+12`**

| Question inédite | Arbres avant | Arbres après | Δ Relations | Δ Chemins | Δ B6 P1 | Contradictions |
|---|---|---|---:|---:|---:|---:|
| `V125_Q1_OSCILLATOR_RLC_DISSIPATION` | `T03,T11,T15,T16,T26,T31` | `T03,T11,T12,T15,T16,T21,T26,T31,T32` | +16 | +3 | +4 | 6 |
| `V125_Q2_BIOLOGY_EVOLUTION_THERMODYNAMICS` | `T02,T10,T11,T31` | `T02,T10,T11,T21,T24,T31,T32` | +16 | +3 | +0 | 0 |
| `V125_Q3_MEMORY_HISTORY_TRANSMISSION` | `T18,T23,T24,T29,T31` | `T01,T04,T11,T18,T19,T21,T23,T24,T25,T27,T29,T31` | +16 | +3 | +4 | 0 |
| `V125_Q4_CONTRADICTION_PROOF_EPISTEMOLOGY` | `T04,T14,T26,T32` | `T01,T04,T05,T07,T10,T11,T12,T13,T14,T15,T24,T25,T26,T32,T34` | +16 | +2 | +0 | 0 |
| `V125_Q5_COMPUTING_FLUX_NETWORK_TOPOLOGY` | `T11,T18,T24,T26,T28,T31` | `T04,T05,T10,T11,T12,T14,T15,T18,T24,T26,T27,T28,T29,T31,T32` | +13 | +6 | +4 | 0 |
| `V125_Q6_PERCEPTION_LANGUAGE_SENSE` | `T03,T04,T10,T15` | `T03,T04,T10,T11,T15,T18,T20,T27,T31` | +16 | +3 | +0 | 0 |

## 5. Reçus de consommation par organe

- **`B7_TRANSLATOR`** : `{"RETAINED": 40}`
- **`BRODY_MEGA11`** : `{"RETAINED": 97}`
- **`CAP-COMP-01`** : `{"REJECTED": 5, "USED_IN_CONSUMER": 92}`
- **`CAP-CTX-01`** : `{"REJECTED": 6, "USED_IN_CONSUMER": 92}`
- **`CAP-MEM-01`** : `{"RETAINED": 97}`
- **`CAP-ORCH-01`** : `{"REJECTED": 5, "USED_IN_CONSUMER": 92}`
- **`GMS_SIGMA_21D`** : `{"RETAINED": 40}`
