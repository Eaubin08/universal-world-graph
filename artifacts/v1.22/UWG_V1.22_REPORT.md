# UWG V1.22 — UWG Knowledge Explorer × Rust (Validation, Captures & Mesures Comparatives)

- **Date** : `2026-12-23T00:05:02.434730+00:00` · **Base canonique strictement intacte** : `3,490,471,936` octets
- **Gouvernance** : `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`, V1.21 préservée sur `/` comme référence de retour, zéro copie SQLite, zéro moteur parallèle.
- **Commande unique de lancement** : `.\scripts\launch_uwg_explorer_v122.ps1`

## 1. Mesures comparatives réelles sur cette machine (V1.21 vs V1.22)

| Métrique mesurée | V1.21 (Chrome `/`) | V1.22 Explorer (`/v122`) | V1.22 Natif Rust/Tauri (`uwg-knowledge-explorer.exe`) |
|---|---:|---:|---:|
| Premier affichage (34 arbres + 98 sous-domaines) | 1541.4 ms | 870.3 ms | Binaire `10.74 Mo` (lancé : `True`) |
| Ouverture `T11 Science` (à froid) | 1147.8 ms | 884.9 ms | Cache LRU Rust côté client |
| Réouverture `T11 Science` (cache) | — | **56.9 ms** | Cache TTL 120s Rust (`api_client.rs`) |
| RAM mesurée (WorkingSet arbre de processus) | 528.09 Mo | (même Chrome) | **141.77 Mo** (Rust + WebView2) |

## 2. Captures réelles générées (`artifacts/v1.22/screenshots/`)

- `artifacts/v1.22/screenshots/01_v122_explorer_list_root.png` (179.4 Ko) — Univers — Liste des 34 arbres fondateurs
- `artifacts/v1.22/screenshots/02_v122_oscillator_cards_preview.png` (164.5 Ko) — Oscillateur/RLC — Vue Cartes V1.12/V1.13 + Aperçu contextuel + Favori
- `artifacts/v1.22/screenshots/03_v122_integrated_graph_bridge.png` (359.5 Ko) — Graphe dynamique intégré (sans perdre le contexte)
- `artifacts/v1.22/screenshots/04_v122_stack_obsidia_chain.png` (122.5 Ko) — Stack Obsidia — Chaîne V1.19/V1.20 + Ablation P1 + Statut Brody honnête

## 3. Parcours interactifs vérifiés (`5/5 PASS`, `0` erreur console JS)

- **`J1_V122_EXPLORER_ROOT_LIST_AND_SIDEBAR`** (`PASS`) : `{"rows": 34, "sidebar_nodes": 132, "mode_list_active": true, "tech_default": false}`
- **`J2_DRILLDOWN_LIST_TO_CARDS_PREVIEW_AND_FAVORITE`** (`PASS`) : `{"path": "Univers›Science›Physique›Mécanique, Ondes & Systèmes oscillants", "cards_count": 15, "fav_count": "1", "has_formula": true}`
- **`J3_INTEGRATED_GRAPH_LIST_SWITCH_BACK_AND_PARENT`** (`PASS`) : `{"graph_to_list_ok": true, "back_restored_graph": true, "parent_up_path": "Univers›Science›Physique›Mécanique, Ondes & Systèmes oscillants"}`
- **`J4_STACK_OBSIDIA_RLC_BLUE_SKY_AND_JUMP_TO_EXPLORER`** (`PASS`) : `{"rlc_p1_proven": true, "blue_sky_rayleigh_gap": true, "jump_to_universe_path": "Univers›Science›Physique›Mécanique, Ondes & Systèmes oscillants"}`
- **`J5_HONEST_ZERO_HIT_SEARCH`** (`PASS`) : `{"empty_state_visible": true}`