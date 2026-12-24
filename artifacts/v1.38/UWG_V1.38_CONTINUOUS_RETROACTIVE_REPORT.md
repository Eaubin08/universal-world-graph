# UWG V1.38 — Rapport de preuve : Apprentissage continu, boucle rétroactive & journal de compréhension

- **Statut global** : `PASS`
- **Base canonique** : intacte (`3494367232` octets, `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`)
- **Appels réseau externes** : `0` · **IA externe** : désactivée · **Service local unique** : oui

## 1. Suppression des plafonds artificiels & preuve 8 h par horloge de test

- Configuration `75 000` éléments acceptée sans bridage (`target_max_items=75000`).
- Configuration **8 heures (`28 800 s`)** en mode durée seule acceptée sans plafond de volume (`target_max_duration_s=28800`, `target_max_items=0`).
- Pause à 4 h simulées → reprise propre → arrêt exact à 8 h (`COMPLETED_MAX_DURATION`, `elapsed_seconds=28803.39`).

## 2. Convergence honnête (zéro fabrication)

- Sur patrimoine épuisé en bac à sable : `0` unité fabriquée, entrée `CONVERGENCE` journalisée (`Convergence honnête atteinte sur le patrimoine autorisé`).

## 3. Boucle rétroactive réelle & actualisation World Graph sans redémarrage

- Ancienne unité verrouillée : `u135_34fc6c097d8fa8` (`before_trees=[]`, `UNATTACHED_TREE34`, conditions vides).
- Nouvel acquis déclencheur : `u135_80b0573a2a8d85` (`T05`, `T12` + 2 conditions explicites).
- Après campagne `camp138_20261224T045640525_471620` (`COMPLETED_MAX_ITEMS`) : `u135_34fc6c097d8fa8` passe à `RETROACTIVELY_ATTACHED_V138` (`after_trees=['T05', 'T12']`), relation `RETROACTIVE_UNLOCK_CORRESPONDENCE` créée, entrée cliquable `VERROU_LEVE` publiée dans `/v1/obsidia/v138/comprehension-log` et immédiatement visible dans `/v1/obsidia/v120/object` **sans redémarrage**.

## 4. Captures UI & fenêtre native Rust/Tauri v1.38.0

- Fenêtre native Rust/Tauri : `artifacts/v1.38/v138_native_rust_window_learning.png` (`Universal World Graph — Knowledge Explorer V1.38 (Apprentissage Continu, Boucle Rétroactive & Journal de Compréhension)`)
- Onglet Apprentissage + Journal de compréhension cliquable + préréglage 8 h : `artifacts/v1.38/v138_tab_learning_journal.png`
- Ancienne unité déverrouillée ouverte dans Univers de la connaissance : `artifacts/v1.38/v138_world_graph_retroactive_unit.png`

## 5. Commandes de lancement PC fondateur

```powershell
cd <chemin_du_depot_universal-world-graph>
.\scripts\launch_uwg_explorer_v122.ps1
```
