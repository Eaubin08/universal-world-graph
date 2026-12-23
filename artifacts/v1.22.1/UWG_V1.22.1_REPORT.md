# UWG V1.22.1 — Restauration Visuelle V1.12/V1.13 × Explorateur UWG Rust/Tauri

- **Date** : `2026-12-23T01:04:35.907337+00:00` · **Base canonique strictement intacte** : `3,494,367,232` octets
- **Corrections Tauri/Rust** : suppression de tous les gestionnaires `onerror`, chemins embarqués directs (`./styles.css`, `./app.js`), CSP WebView2 (`tauri.localhost` + `ipc.localhost`), redirection HTTP `/v122` → `/v122/`, rollback V1.22 conservé sur `/v122-rollback/` et commit `e006fec`.

## 1. Preuve sur la véritable fenêtre native Windows (`uwg-knowledge-explorer.exe`)

- **Titre fenêtre native** : `Universal World Graph — Knowledge Explorer V1.22.1 (Tree34 · Lecture seule)` (`1456×959`)
- **Binaire compilé** : `11.55 Mo` · **Capture Win32 `PrintWindow`** : `True`
- **Analyse pixels du rendu natif** : thème sombre V1.12/V1.13 = **`94.8%`**, blanc brut = **`3.3%`** → **`styled_dark_ui_confirmed = True`**

## 2. Captures générées (`artifacts/v1.22.1/screenshots/`)

- `artifacts/v1.22.1/screenshots/01_native_rust_tauri_window.png` (102.2 Ko) — Véritable fenêtre native Rust/Tauri (uwg-knowledge-explorer.exe)
- `artifacts/v1.22.1/screenshots/02_accueil_constellation_v113.png` (312.2 Ko) — Accueil — Constellation globale V1.13 + Cartes .gcard + 34 arbres
- `artifacts/v1.22.1/screenshots/03_exploration_arbre_science_mindmap.png` (361.6 Ko) — Exploration d'un arbre (Science > Physique > Mécanique) — Carte vivante SVG V1.12/V1.13 + Cartes
- `artifacts/v1.22.1/screenshots/04_relations_interdomaines_oscillator_rlc.png` (328.6 Ko) — Relations entre domaines — Oscillateur <-> RLC (Carte vivante + Inspecteur V1.12/V1.13)
- `artifacts/v1.22.1/screenshots/05_stack_obsidia_v113_v120.png` (143.1 Ko) — Stack Obsidia — Étapes V1.13 + Chaîne réelle V1.19/V1.20 + Ablation P1

## 3. Parcours validés (`4/4 PASS`, `0` erreur console)

- **`J1_ACCUEIL_CONSTELLATION_AND_TREE34_SIDEBAR`** (`PASS`) : `{"macro_nodes": 8, "macro_cards": 8, "sidebar_nodes": 44, "visual_default": true}`
- **`J2_TREE_EXPLORATION_MINDMAP_AND_SIDEBAR_SYNC`** (`PASS`) : `{"path": "Univers (34 arbres)›Science›Physique›Mécanique, Ondes & Systèmes oscillants", "map_nodes": 18, "map_edges": 17, "sub_cards": 15}`
- **`J3_INTER_DOMAIN_RELATIONS_AND_MODE_SWITCH_NO_CONTEXT_LOSS`** (`PASS`) : `{"oscillator_mindmap_ok": true, "list_alternative_preserved_context": true, "browser_back_restored_visual": true}`
- **`J4_STACK_OBSIDIA_V113_STAGES_AND_REAL_V120_PROOF`** (`PASS`) : `{"sim_stages_done": 4, "p1_proven": true, "brody_honest_zero": true}`