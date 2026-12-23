# UWG Knowledge Explorer V1.22 (Rust / Tauri v2)

Explorateur de connaissances natif en lecture seule branché sur les API existantes d'Universal World Graph (V1.19–V1.21).

## Principes directeurs

- **Consommateur pur en lecture seule** : aucune écriture canonique (`FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`), aucune copie SQLite, aucun moteur parallèle.
- **Réutilisation intégrale du backend UWG** : consomme uniquement `/v1/obsidia/v120/tree34`, `/v1/obsidia/v120/object`, `/v1/obsidia/v120/search-objects`, `/v1/semantic/v119/search`, `/v1/obsidia/v120/context-packet`, `/v1/obsidia/v120/verify-influence`.
- **V1.21 préservée** : l'interface V1.21 reste intacte sur `GET /` comme référence fonctionnelle et point de retour.
- **Intégration future dans le gestionnaire de fichiers Obsidia** : la couche Rust (`api_client.rs`, `prefs.rs`, `lib.rs`) et l'UI (`ui/`) sont isolées dans `apps/uwg-explorer-rust/` sans imposer aucune dépendance à `worldgraph/`.

## Lancement en une seule commande

```powershell
.\scripts\launch_uwg_explorer_v122.ps1
```

Le binaire natif `uwg-knowledge-explorer.exe` se connecte automatiquement à `http://127.0.0.1:8765` (ou démarre automatiquement l'unique serveur UWG en mode `--read-only-consumer` s'il n'est pas encore lancé, et l'arrête proprement à la fermeture de la fenêtre).

## Compilation & tests Rust

```powershell
cd apps\uwg-explorer-rust\src-tauri
cargo test
cargo build --release
```
