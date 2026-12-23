# UWG V1.29 — Verrous résiduels côté organes Obsidia & Contrat de raccordement

> Document purement consultatif (`FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`). Aucun dépôt frère (`BRODY_X138`, `brody-world-physique-obsidien-`, `OBSIDIA_UNIFIED`) n'a été modifié.

## 1. Ce qui est désormais raccordé et prouvé en direct (V1.29)
- **Contrat générique `ExecutableRelationContractV129`** : 20 lois multi-domaines (biochimie, spectroscopie, astrophysique, acoustique, barométrie, thermodynamique, métrologie, hydraulique, électromagnétisme, diffusion, vibration, contrôle) exécutées génériquement par SymPy + Pint, sans aucun solveur codé en dur par domaine.
- **Réciprocité symbolique authentique** : chaque contrat inverse réellement son équation via `sympy.solve` et vérifie le résidu relatif dans `BRODY_NATIVE:COG-RECIPROCAL-OUROBOROS` (20/20 PASS).
- **Vérification dimensionnelle** : Pint + `BRODY_NATIVE:WORLD-DIMENSIONAL-HYGIENE`.
- **Auto-sélection native Brody** : `brody.methods.selector.select_and_execute` est invoqué sans forçage d'`explicit_method_ids` ; ses exécutions sont comptabilisées séparément dans `NATIVE_BRODY_EXECUTION`.
- **Mémoire de session multi-tours** : propagation vérifiée des paramètres Turn 1 → Turn 2 avec transition `GMS_SESSION_TRANSITION_VERIFIED`.

## 2. Verrous résiduels identifiés (à lever côté chantiers frères)
1. **Brody `WORLD-PHYSICS-MODEL` (`_mega05_method_inputs`)** : ne couvre nativement que 10 domaines physiques (`oscillation`, `optics_snell`, `energy`, `kinematics`, `mechanics`, `gravity_fall`, `collision_1d`, `optics_thin_lens`, `geometry`, `state_transition`). Pour la biochimie (Michaelis-Menten), la spectroscopie (Beer-Lambert), la barométrie, la chimie molaire et la composition multi-sauts, le calcul reste exécuté dans `UWG_GENERIC_ENGINE_EXECUTION` et consommé par Brody via `CAP-CTX-01`/`CAP-COMP-01` (séparation explicitement tracée).
2. **Brody `select_and_execute` — méthodes exécutables sans arguments** : plusieurs méthodes sélectionnées par contexte attendent des `method_inputs` typés spécifiques à chaque méthode dans `brody/methods/registry.py` ; un pont déclaratif côté Brody permettant d'alimenter `method_inputs` depuis `ExecutableRelationContractV129` rendrait l'exécution native encore plus large.
3. **157 relations `LOCKED_UNPARSEABLE_EXPRESSION` & 15 `LOCKED_NEEDS_UNITS_AND_TARGET_BINDING`** : les formules OCR/LaTeX fragmentaires issues des anciennes sources PDF ne disposent ni d'unités extraites ni de cible sémantique distincte du nœud `source`. Elles restent honnêtement verrouillées tant qu'un corpus source structuré avec unités SI n'est pas fourni.
4. **Statut `ALGEBRAIC_PROPERTY` vs `DYNAMIC_MODEL`** : `uwg_c129_feedback_closed_loop` porte désormais explicitement `dynamic_stability_established = false`. Pour conclure sur la stabilité dynamique d'une boucle, un modèle dynamique (pôles, Routh-Hurwitz, Nyquist/marge de phase) devra être fourni dans un contrat `DYNAMIC_MODEL` dédié.
