# UWG V1.22.3 — Correction du chargement autonome Stack Obsidia

- **Date** : `2026-12-23T02:02:31.195946+00:00` · **Base canonique strictement intacte** : `3,494,367,232` octets (lecture seule)
- **Cause racine corrigée** : An already-running older worldgraph.cli server on 127.0.0.1:8765 returned HTTP 403 on /v1/obsidia/v122/stack-scope while lib.rs only checked TCP connect, and app.js had no error guard around apiStackScope(). Fixed in Rust (active HTTP 200 compatibility probe + automatic managed read-only V1.22.3 server on free loopback port if 8765 is stale, without killing existing processes) + JS (default ALL organs + ADAPTER_AVAILABLE 29 items, clear zero-result Brody explanation keeping sidebar navigable, explicit try/catch diagnostics).
- **Test fenêtre native sur serveur ancien (`HTTP 403` sur port `55105`)** : serveur V1.22.3 géré démarré automatiquement = **`True`**, Univers sombre = `True`, Stack sombre = `True`.
- **Test démarrage à froid fenêtre native (port `50369`)** : `200 OK` = **`True`**, éléments `ADAPTER_AVAILABLE` = **`29`**, `USED_IN_REASONING` = **`0`**.

## Captures réelles (`artifacts/v1.22.3/screenshots/`)

- `artifacts/v1.22.3/screenshots/01_native_rust_univers_stale_recovery.png` (202.7 Ko) — Fenêtre native Rust/Tauri — Univers global (après reprise sur serveur 403 existant)
- `artifacts/v1.22.3/screenshots/02_native_rust_stack_obsidia_live.png` (213.1 Ko) — Fenêtre native Rust/Tauri — Stack Obsidia ouverte dans le binaire réel
- `artifacts/v1.22.3/screenshots/03_stack_default_29_adapter_p1.png` (317.3 Ko) — Stack Obsidia à l'ouverture — Défaut Tous les organes + Disponible via adaptateur P1 (29 éléments)
- `artifacts/v1.22.3/screenshots/04_stack_zero_brody_reasoning_honest.png` (262.4 Ko) — Filtre Mobilisé dans le raisonnement (0) — Explication claire + organes & arborescence toujours navigables
- `artifacts/v1.22.3/screenshots/05_stack_live_analyze_and_inspector.png` (305.6 Ko) — Analyser en direct — Graphe & inspecteur autonome alimentés dans Stack Obsidia

## Parcours vérifiés (`4/4 PASS`, `0` erreur console)

- **`J1_STACK_DEFAULT_OPEN_ALL_ORGANS_AND_29_P1_ITEMS`** (`PASS`) : `{"organ": "ALL", "integration": "ADAPTER_AVAILABLE", "cards": 29, "graph_nodes": 14, "tree_branches": 16}`
- **`J2_ZERO_BRODY_FILTER_KEEPS_SIDEBAR_AND_EXPLAINS_CLEARLY`** (`PASS`) : `{"brody_zero_msg_in_graph_and_inspector": true, "organs_still_5": true, "tree_still_navigable": true}`
- **`J3_ANALYSER_EN_DIRECT_CLICK_ITEM_AND_STACK_BACK_FORWARD`** (`PASS`) : `{"stayed_in_stack": true, "live_chain_rendered": true, "stack_back_ok": true}`
- **`J4_EXPLICIT_GLOBAL_JUMP_AND_UNIVERS_INTACT`** (`PASS`) : `{"univers_active": true, "title": "Harmonic Series"}`