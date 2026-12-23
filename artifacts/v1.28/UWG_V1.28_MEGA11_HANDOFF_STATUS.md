# UWG V1.28 -> Chantier Brody MEGA11 : État de coordination et blocages résiduels

- **Consommation native active sans modification concurrente de `BRODY_X138`** :
  - `BrodyConversationalPipeline.process_turn(..., world_physics_request=...)` exécute déjà `_mega05_method_inputs['WORLD-PHYSICS-MODEL']` sur `oscillation` et `optics_snell` à partir des paramètres transformés par UWG V1.28.
  - Les contradictions paramétriques/stabilité (`E2` saturation/hystérésis + conservation, `E4` instabilité `1 + G*H < 0`) déclenchent directement `CONTRADICTION_PRESERVED` via B6 `evaluate_information_sufficiency` + `GenericEvidenceReasoner`.
  - `WORLD-DIMENSIONAL-HYGIENE`, `COG-RECIPROCAL-OUROBOROS`, `periphery.gms.trajectory_adapter_v0`, `app.cognition.b7`, `brody.translator.native_translator` et `brody-world-physique-obsidien-` (`NegativeTransferDetectorV1`) sont exécutés en lecture seule.
- **Blocages transmis au chantier MEGA11 (hors périmètre autonome UWG)** :
  1. `brody/knowledge/uwg_readonly_client.py:64-71` : parser directement `obsidia_contracts.v128_active_exploitation` pour auto-alimenter `_mega05_method_inputs` sans passage par l'argument appelant `world_physics_request`.
  2. `brody/orchestration/session_orchestrator.py:6872-6880` : étendre `evaluate_world_physics_model` aux domaines `thermal_rc` et `feedback_regulation` (actuellement seuls `oscillation`, `optics_snell`, `energy`, etc. sont câblés nativement).
  3. `brody/knowledge/uwg_contract_consumers.py:81-96` : assouplir le filtre exact `all(t in text for t in topic)` pour les requêtes bilingues/morphologiques FR/EN.
