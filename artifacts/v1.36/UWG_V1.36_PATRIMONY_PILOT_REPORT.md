# UWG V1.36 — Rapport du Pilote d'Alimentation Autonome du Patrimoine & Qualification Robuste

- **Date** : `2026-12-24T03:24:30.016942+00:00`
- **Verdict global** : `ALL_V136_PROOFS_PASSED`
- **Service unique étendu** : `worldgraph.autonomous_daemon_v135` (aucun second service ni agent créé)
- **Budget pilote** : `3` cycles × `70` entrées (`unlimited_production_enabled=False`)
- **Base canonique** : `3,494,367,232` octets (intacte : `True`, `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `RELEASE=HOLD`, `KX108=UNCHANGED`)
- **Appels réseau externes pendant le pilote** : `0` (sonde `8.8.8.8:53` effectivement bloquée par `ExternalNetworkGuardV136` : `True`)

## 1. État initial → État final (Pilote 3 cycles sur le backlog de 202 341 entrées)

| Indicateur | État initial | État final | Delta |
|---|---:|---:|---:|
| Entrées backlog examinées | `0` | `201` | `+201` |
| Unités de connaissance V1.35/V1.36 | `10` | `44` | `+34` |
| Branches dérivées | `7` | `14` | `+7` |
| Termes lexique dynamique | `162` | `345` | `+183` |
| Références en attente (`PENDING_REFERENCE_UNRESOLVED`) | `0` | `158` | `+158` |

### Détail par cycle borné

| Cycle | Examinées | Propositions segmentées | Nouvelles unités | Réf. en attente | SENS FR | GMS 21D | Réseau ext. |
|---|---:|---:|---:|---:|---:|---:|---:|
| `v136_pilot_cycle_1` | `66` | `22` | `14` | `44` | `0` | `22` | `0` |
| `v136_pilot_cycle_2` | `70` | `12` | `10` | `58` | `0` | `12` | `0` |
| `v136_pilot_cycle_3` | `65` | `9` | `9` | `56` | `0` | `9` | `0` |

## 2. Qualification robuste & Règle anti-majorité (Section 2)

- Rejet des copies / quasi-reformulations (2 IDs distincts, même texte) : `REJECTED_NON_INDEPENDENT_COPY_OR_REFORMULATION` (`NEAR_VERBATIM_COPY_OR_REFORMULATION`)
- Rejet du recouvrement lexical sans identité de quantification/modalité (`all` vs `some ... might`) : `CANDIDATE_SCOPE_OR_MODALITY_DISTINCT`
- Corroboration indépendante réelle (7 slots + origines disjointes) : `CORROBORATED_BY_INDEPENDENT_SOURCE` (`sources=2`, `ATTESTED_CAUSALITY`)
- **Refus du vote à la majorité (2 sources vs 1 source)** : `HOLD_CONTESTED_NO_MAJORITY_TRUTH` (`winner=None`, deux versions préservées : `True`)
- Résolution réversible uniquement sur réfutation explicite (`FORMAL_PROOF_REFUTATION`) + rollback : `RESOLVED_EXPLICIT_REFUTATION_REVERSIBLE` → `CORRECTION_ROLLED_BACK_REVERSIBLY`

## 3. Contrats natifs Brody / SENS / GMS 21D et verrous qualifiés honnêtement (Section 3)

- SENS FR (`parse_utterance` + `decipher_frame` + `read_sens_structure`) : `1` unité(s) prédicative(s) native(s), `decipher_ok=True`.
- GMS 21D (`BrodyPointCloud21DSelector.compute_vector`) : exécuté en lecture seule (`layers=['authority_layer', 'cic_core_layer']`).
- Verrous natifs qualifiés sans simulation :
  - `NATIVE_SENS_LOCK_NO_PREDICATE_UNITS_EN` et `NATIVE_SENS_DECIPHER_LOCK_EN:ValueError:P4_P1_STRUCTURE_REQUIRED` (la grammaire SENS native est centrée FR).
  - `NATIVE_SENS_LOCK_QUANTIFIER_AND_TENSE_MODALITY_NOT_EXPOSED` (complété par le cadre structurel 7 slots V1.36, sans simuler SENS).

## 4. Réévaluation transitive par file, modifications, quarantaine & ré-entrée (Section 4)

- Segmentation Markdown en propositions contextualisées : `4` propositions
- Quarantaine des entrées JSON invalides : `1` (zéro boucle poison)
- Détection de modification de fichier + révision prémisse A → réévaluation transitive par la file (`2` jobs `REEVALUATE_DEPENDENT`) : B=`REEVALUATED_PREMISE_SUPERSEDED_HOLD`, C=`REEVALUATED_PREMISE_CONTESTED_HOLD`
- Ré-entrée automatique d'une référence en attente à l'arrivée d'une preuve locale : `RESOLVED_BY_NEW_LOCAL_EVIDENCE`

## 5. Évaluation 3 voies sur Brody MEGA11 (Restitution / Abstention / Inférence véritable)

| Cas Brody MEGA11 | Catégorie | Sans UWG | Avec UWG V1.36 | Verdict |
|---|---|---|---|---|
| `v136_restitution_patrimony_backlog` | `RESTITUTION` | `INSUFFICIENT_EVIDENCE` | `SUCCESS` | `PASS` |
| `v136_genuine_inference_anti_majority_hold` | `GENUINE_INFERENCE` | `INSUFFICIENT_EVIDENCE` | `CONTRADICTION_PRESERVED` | `PASS` |
| `v136_honest_abstention_absent_topic` | `ABSTENTION` | `INSUFFICIENT_EVIDENCE` | `INSUFFICIENT_EVIDENCE` | `PASS` |
