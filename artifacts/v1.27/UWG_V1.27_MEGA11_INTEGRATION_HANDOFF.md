# UWG V1.27 -> Chantier Brody MEGA11 : Contrat de raccordement précis

Aucun fichier de `BRODY_X138` n'a été modifié depuis `universal-world-graph` (conformément à la doctrine d'autonomie).
Le raccordement actif V1.27 fonctionne déjà en direct via `GET /v1/obsidia/v120/context-packet?q=` (`OBSIDIA_UWG_READONLY_URL`) : 
injection B6 (`assemble_context`), alignement Tree34 (`cooperating_trees`), producteur réciproque (`reciprocal_candidate`), 
et détection de contradiction structurelle (`evaluate_information_sufficiency` -> `GenericEvidenceReasoner` -> `CONTRADICTION_PRESERVED`).

## Points d'intégration recommandés côté chantier MEGA11 (pour exploiter 100 % des contrats V1.25–V1.27)

1. **`brody/knowledge/uwg_readonly_client.py:64-71`** :
   - Actuellement : lit `cap_comp_01_items`, `cap_ctx_01_states`, `brody_persisted_relations_payload`.
   - Évolution proposée : exposer aussi `oc.get('v127_qualified_spreading')` (`retained_relations` avec `epistemic_stratum`, `controlled_paths` avec `conditions`/`limits`/`unit_mappings`, et `regime_contradiction_check`).
2. **`brody/knowledge/uwg_contract_consumers.py:81-96` (`_select_with_tree_qualifiers`)** :
   - Actuellement : exige `all(t in text for t in topic)` en correspondance exacte de sous-chaîne, ce qui peut rejeter des prémisses valides lors d'un écart morphologique ou bilingue FR/EN (ex. `oscillateur`/`oscillator`, `semiconducteurs`/`semiconductor`).
   - Évolution proposée : autoriser la correspondance par lemmes/alignement Tree34 déjà calculé par UWG + vérification explicite des `epistemic_stratum in ('INDEPENDENT_PROOF', 'STRUCTURAL_RELATION')`.
3. **`brody/orchestration/session_orchestrator.py:7651-7694`** :
   - Actuellement : `uwg_attested_knowledge` n'est composé que si `turn.status == TURN_STATUS_INSUFFICIENT_EVIDENCE` (hors chemin contradiction B6 qui est déjà prioritaire à L11809).
   - Évolution proposée : alimenter `_mega05_method_inputs` avec les `mathematical_representations` et `controlled_paths.unit_mappings` d'UWG pour exécuter les vérifications numériques/dimensionnelles natives de Brody.
4. **Endpoints UWG V1.27 en lecture seule prêts à consommer (`GO_READONLY_CONSUMER`)** :
   - `GET /v1/obsidia/v120/context-packet?q=...` (enrichi rétrocompatibilité V1.27 + `v127_qualified_spreading`)
   - `GET /v1/obsidia/v127/bridge-status` (état runtime + audit 4 strates + tours attestés)
   - `GET /v1/obsidia/v127/qualify-links?q=...` (qualification à la demande en 4 strates épistémiques)
   - `GET /v1/obsidia/v127/live-turn?q=...&lang=fr|en` (exécution A/B lecture seule sur le vrai runtime Brody MEGA11)
