# UWG V1.37 — Rapport de Validation : Onglet Apprentissage Autonome, Pilotage des Campagnes & Actualisation World Graph

- **Date** : `2026-12-24T04:10:50.812002+00:00`
- **Verdict global** : `ALL_V137_PROOFS_PASSED`
- **Base canonique** : `3,494,367,232` octets (intacte : `True`, `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `RELEASE=HOLD`, `KX108=UNCHANGED`)

## 1. Commandes exactes de lancement sur le PC du fondateur

```powershell
cd <chemin_du_depot_universal-world-graph>
.\scripts\launch_uwg_explorer_v122.ps1
```

*(Si besoin de recompiler le binaire Rust release : `.\scripts\launch_uwg_explorer_v122.ps1 -Rebuild`)*

1. L'application native **UWG Knowledge Explorer V1.37** s'ouvre avec les 3 espaces dans la barre supérieure : **Univers de la connaissance**, **Stack Obsidia**, et **⚡ Apprentissage autonome**.
2. Rust vérifie automatiquement `/v1/obsidia/v137/learning/status` sur `127.0.0.1:8765` : si un ancien serveur tourne déjà, il lance automatiquement son propre serveur V1.37 compatible sur un port loopback libre.
3. Cliquez sur **⚡ Apprentissage autonome** : chargement immédiat indépendamment des graphes, choix de la durée ou du nombre d'éléments, clic sur **▶ Démarrer la campagne**, suivi en direct, consultation du rapport final et accès direct aux connaissances stabilisées dans le World Graph sans redémarrage.

## 2. Reçus des campagnes vérifiées

| Campagne | Condition d'arrêt | Statut final | Examinées | Acquises | Durée | Réseau ext. | Rapport final |
|---|---|---|---:|---:|---:|---:|---|
| `camp137_20261224T041011681_7d579e` | `MAX_ITEMS` (28) | `COMPLETED_MAX_ITEMS` | `28` | `+6` | `2.93s` | `0` | `OK` |
| `camp137_20261224T041020253_b72d8c` | `MAX_DURATION` (4s) | `COMPLETED_MAX_DURATION` | `56` | `+18` | `4.1s` | `0` | `OK` |

## 3. Actualisation du World Graph sans redémarrage & Captures natives

- Backlog examiné : `270 -> 354` (reflété instantanément dans `/v1/obsidia/v120/tree34` : `354` sans redémarrage)
- Acquisitions réelles stabilisées : `42 -> 66` ; fiche `u135_*` inspectable et navigable directement dans **Univers de la connaissance** (`derived_autonomous_layer=True`)
- Chargement indépendant de l'onglet `Apprentissage autonome` : `828.1 ms`, `0` erreur JS
- Capture fenêtre native Rust/Tauri `uwg-knowledge-explorer.exe` (onglet Apprentissage autonome) : `artifacts/v1.37/v137_native_rust_window_learning.png`
- Capture complète de l'onglet Apprentissage autonome : `artifacts/v1.37/v137_tab_learning_workspace.png`
- Capture saut direct vers le World Graph actualisé : `artifacts/v1.37/v137_world_graph_refreshed_unit.png`
