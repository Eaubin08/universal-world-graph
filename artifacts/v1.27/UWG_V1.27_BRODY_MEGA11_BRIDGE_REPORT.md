# UWG V1.27 — Rapport de raccordement cognitif natif UWG × Brody MEGA11

- **Date** : 2026-12-23T17:43:11.121121+00:00
- **Runtime Brody réel** : `BRODY_X138` (branche `obsidia/x138-native-convergence-20261215`, HEAD `f72f421e`, 2059 modifications MEGA11 en cours, **0 fichier Brody modifié**)
- **Point d'entrée natif consommé** : `brody.orchestration.session_orchestrator.BrodyConversationalPipeline.process_turn` via `OBSIDIA_UWG_READONLY_URL` -> `GET /v1/obsidia/v120/context-packet` (loopback lecture seule)
- **Empreinte Phase 1 (blind, avant évaluation)** : `1e9961f52b966dd4e4fdd579d802107e127a9b35d148559a57d4e5206a460a59`
- **Résultat Phase 2 (post-hoc)** : **5 / 5 cas validés**, **3 tours attestés `USED_IN_REASONING`** sur le vrai runtime Brody MEGA11

## 1. Qualification des 225 412 relations V1.25+V1.26 en 4 strates épistémiques

Les **225412** relations d'étendage sont qualifiées à la consommation (et ne sont jamais présentées comme 225 412 lois acquises) :

| Strate épistémique | Nombre | Part (%) | Rôle à la consommation |
| --- | ---: | ---: | --- |
| `INDEPENDENT_PROOF` | 3845 | 1.71 % | Preuves et évaluations d'indépendance Anti-Ouroboros |
| `STRUCTURAL_RELATION` | 37665 | 16.71 % | Relations typées porteuses de conditions, limites, isomorphismes, contradictions |
| `SEMANTIC_PROXIMITY` | 13425 | 5.96 % | Pistes consultatives non causales (exclues des preuves causales) |
| `DOCUMENTARY_REFERENCE` | 170477 | 75.63 % | Références documentaires et traces (séparées des lois structurelles) |

- **1 721 objets isolés résiduels** : `HONEST_ISOLATED_RESIDUE_PRESERVED` (aucun rattachement forcé vers 100 %).
- **T28 (Arbre de la Valeur)** : `AXIO_NORMATIVE_PRIMARY_GAP` (0 source primaire canonique).

## 2. Tours conversationnels réels sur Brody MEGA11 (SANS UWG vs AVEC UWG)

| Cas | Session | SANS UWG | AVEC UWG | `USED_IN_REASONING` | Réciproque | GMS | Verdict Phase 2 |
| --- | --- | --- | --- | :---: | --- | --- | :---: |
| `T1_VALID_TRANSFER_OSCILLATOR_RLC` | MULTITURN_CONTEXT_SHIFT_A (#1) | `INSUFFICIENT_EVIDENCE` | `SUCCESS` | OUI | `RECIPROCAL_CANDIDATES_FROM_UWG_PERSISTED_RELATIONS` (20) | `GMS_TURN1_INITIALIZED` | PASS |
| `T2_INVALID_TRANSFER_SATURATED_CONSERVATIVE` | MULTITURN_CONTEXT_SHIFT_A (#2) | `INSUFFICIENT_EVIDENCE` | `CONTRADICTION_PRESERVED` | OUI | `RECIPROCAL_CANDIDATES_FROM_UWG_PERSISTED_RELATIONS` (20) | `GMS_SESSION_TRANSITION_VERIFIED` | PASS |
| `T3_CONTEXT_SHIFT_SEMICONDUCTOR_GEOPOLITICS` | MULTITURN_CONTEXT_SHIFT_A (#3) | `INSUFFICIENT_EVIDENCE` | `SUCCESS` | OUI | `RECIPROCAL_CANDIDATES_FROM_UWG_PERSISTED_RELATIONS` (20) | `GMS_SESSION_TRANSITION_VERIFIED` | PASS |
| `T4_EPISTEMIC_CONTRADICTION_CORRELATION_CAUSALITY` | SINGLE_TURN_EPISTEMIC (#1) | `SUCCESS` | `SUCCESS` | NON | `BLOCKED_NO_RELATION_PRODUCER` (0) | `GMS_TURN1_INITIALIZED` | PASS |
| `T5_HONEST_GAP_T28_AXIOLOGY` | SINGLE_TURN_HONEST_GAP (#1) | `INSUFFICIENT_EVIDENCE` | `INSUFFICIENT_EVIDENCE` | NON | `BLOCKED_NO_RELATION_PRODUCER` (0) | `GMS_TURN1_INITIALIZED` | PASS |

## 3. Circulation réelle multi-organes (reçus dynamiques en 4 étapes, zéro reçu prérempli)

| Organe réel | Tours exécutés | 1. Réception | 2. Sélection | 3. Utilisation | 4. Conséquence observable |
| --- | ---: | ---: | ---: | ---: | ---: |
| `BRODY_MEGA11` | 5 | 4 | 3 | 3 | 4 |
| `GMS_21D` | 5 | 5 | 3 | 2 | 2 |
| `NATIVE_MEMORY_CAP_MEM_01` | 5 | 5 | 4 | 4 | 4 |
| `B7_TRANSLATOR` | 5 | 5 | 3 | 3 | 3 |
| `P1_ADAPTERS` | 5 | 5 | 5 | 5 | 5 |

## 4. Gouvernance et invariants

- `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`, `READ_ONLY=True`.
- Aucune copie de Brody dans UWG, aucun runtime concurrent, aucune modification des dépôts frères.
