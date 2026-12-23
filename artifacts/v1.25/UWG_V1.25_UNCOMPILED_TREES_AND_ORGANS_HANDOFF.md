# UWG V1.25 — Prérequis de compilation (18 arbres non compilés) & Contrats de raccordement organes

- **Périmètre** : dossier public-safe transmis aux chantiers responsables sans modifier Brody, GMS, P1 ou KX108.
- **Gouvernance** : `FREEZE=HOLD` · `WRITE_RELEASE=HOLD` · `KX108_ONLY` · `Tree34 ↛ ACT` · `USED_IN_REASONING = 0` (`PENDING_MEGA11_ATTESTATION`).

## 1. Les 18 arbres non encore compilés dans `periphery/cognitive_trees/tree_registry.py`

| ID | Arbre natif | Famille (`arbres_34`) | Domaine runtime | Prêt UWG P1 (V1.25) | Chantier responsable |
|---|---|---|---|---|---|
| `01` | Arbre de l’Humain | `I_FONDAMENTAUX` | `I_FONDAMENTAUX` | `True` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |
| `02` | Arbre de la Conscience | `I_FONDAMENTAUX` | `I_FONDAMENTAUX` | `True` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |
| `03` | Arbre de la Perception | `I_FONDAMENTAUX` | `I_FONDAMENTAUX` | `True` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |
| `09` | Arbre de l’Intelligence | `II_COGNITIFS` | `COGNITION` | `True` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |
| `10` | Arbre du Langage | `II_COGNITIFS` | `COGNITION` | `True` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |
| `11` | Arbre de la Science | `III_CONNAISSANCE` | `EPISTEMICS` | `True` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |
| `19` | Arbre de la Culture | `IV_RELATIONNELS_SOCIAUX` | `SOCIAL` | `True` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |
| `20` | Arbre de l’Action | `V_ACTION_TRANSFORMATION` | `PLANNING` | `True` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |
| `21` | Arbre de la Création | `V_ACTION_TRANSFORMATION` | `PLANNING` | `True` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |
| `23` | Arbre du Temps | `VI_TEMPORELS_MEMORIELS` | `TEMPORAL` | `True` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |
| `24` | Arbre de la Mémoire | `VI_TEMPORELS_MEMORIELS` | `TEMPORAL` | `True` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |
| `25` | Arbre de l’Histoire | `VI_TEMPORELS_MEMORIELS` | `TEMPORAL` | `False` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |
| `26` | Arbre de la Cohérence | `VII_META_STRUCTURELS` | `GOVERNANCE` | `True` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |
| `27` | Arbre de la Vérité | `VII_META_STRUCTURELS` | `GOVERNANCE` | `True` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |
| `28` | Arbre de la Valeur | `VII_META_STRUCTURELS` | `GOVERNANCE` | `False` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |
| `30` | Arbre Cognitif Global | `VIII_OBSIDIA_AGI` | `META` | `True` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |
| `31` | Arbre des Flux | `VIII_OBSIDIA_AGI` | `INFRASTRUCTURE` | `True` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |
| `33` | Arbre de l’Optimisation | `VIII_OBSIDIA_AGI` | `INFRASTRUCTURE` | `True` | `BRODY_X138 / periphery/cognitive_trees/tree_registry.py (batch 3+ compilation)` |

## 2. Prérequis par organe Obsidia

- **Brody MEGA11** : consommer `persisted_relations` via `/v1/spreading/v125/relations` et `/v1/spreading/v125/paths` en mode `advisory_only=True, readonly=True, KX108_ONLY`, puis émettre l'attestation MEGA11 lorsque les relations influencent effectivement la délibération.
- **GMS / Sigma** : consommer l'enveloppe non souveraine `gms_sigma_21d` (`evidence_refs`, `contradictions`, `unknowns`, `risk_flags`) sans jamais promouvoir un signal périphérique en verdict.
- **B7 Translator** : consommer les `context_refs` et `provenance_refs` UWG V1.25 dans le schéma fermé `CognitiveResolutionCandidate` (zéro champ d'autorité).
- **World Physique** : raccorder les invariants `WorldTransformationV0` aux chemins d'isomorphisme vérifiés (`path_flagship_oscillator_ode_rlc_dissipation`).
- **T28 (`Arbre de la Valeur`)** : seul arbre sans objet substantiel V1.19 (`0` objet substantiel ; `4` métadonnées fondatrices) — requiert une ingestion canonique dédiée après levée contrôlée de `FREEZE=HOLD`, jamais d'invention synthétique.
