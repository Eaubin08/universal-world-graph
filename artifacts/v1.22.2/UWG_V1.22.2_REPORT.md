# UWG V1.22.2 — Navigation autonome de la Stack Obsidia

- **Date** : `2026-12-23T01:28:46.589678+00:00` · **Base canonique strictement intacte** : `3,494,367,232` octets (lecture seule)
- **Visuel & navigation V1.22.1 de `Univers de la connaissance`** : conservés intégralement.
- **Périmètre réel Stack Obsidia** : Adaptateur P1 = `29` · Mobilisé dans le raisonnement (Brody) = **`0`** · Non intégrés (non acquis) = `14`
- **Fenêtre native Windows (`uwg-knowledge-explorer.exe`)** : `styled_dark_ui_confirmed = True` (`dark=88.9%`, `white=4.1%`)

## Captures réelles (`artifacts/v1.22.2/screenshots/`)

- `artifacts/v1.22.2/screenshots/01_native_rust_v122_2.png` (201.3 Ko) — Véritable fenêtre native Rust/Tauri V1.22.2
- `artifacts/v1.22.2/screenshots/02_stack_autonomous_overview.png` (297.9 Ko) — Stack Obsidia autonome — Arborescence filtrée, organes, graphe SVG & inspecteur
- `artifacts/v1.22.2/screenshots/03_stack_item_graph_and_inspector.png` (279.6 Ko) — Stack Obsidia — Fiche & graphe centré dans Stack (bouton explicite Voir dans l'univers global)
- `artifacts/v1.22.2/screenshots/04_stack_non_integrated_honest_filter.png` (283.7 Ko) — Stack Obsidia — Filtre Non intégrés (marqués NON ACQUIS, distincts de l'adaptateur P1)

## Parcours autonomes vérifiés (`4/4 PASS`, `0` erreur console)

- **`J1_STACK_OWN_SIDEBAR_ORGANS_TREE_AND_GRAPH`** (`PASS`) : `{"organs": 5, "tree_branches": 12, "graph_nodes": 14, "counts_bar": "Adaptateur P1 : 30Raisonnement Brody : 0Non intégrés : 14"}`
- **`J2_STACK_CLICKS_STAY_IN_STACK_AND_OWN_HISTORY_WORKS`** (`PASS`) : `{"stayed_in_stack": true, "stack_path_with_focus": "Stack Obsidia›Arbre de l’Identité›v095-derived-oscillator-rlc-isomo…", "own_back_forward_ok": true}`
- **`J3_FILTER_NOT_INTEGRATED_AND_HONEST_ZERO_REASONING`** (`PASS`) : `{"not_integrated_marked_non_acquired": true, "used_in_reasoning_honest_zero": true}`
- **`J4_EXPLICIT_SEE_IN_GLOBAL_UNIVERSE_BUTTON`** (`PASS`) : `{"explicit_global_jump_worked": true, "universe_title": "Changement de référentiel"}`