# UWG V1.39 — Rapport de consolidation de l'apprentissage autonome & approfondissement des 34 arbres

- **Statut global** : `PASS`
- **Base canonique** : intacte (`3494367232` octets, `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`)
- **Acquis de la nuit** : préservés intégralement (zéro reset, zéro suppression d'historique, aucune nouvelle campagne massive lancée).

## 1. Audit de convergence & des 121 997 entrées restantes

- Les 7 familles initiales V1.36 (83964 nœuds, dont 80344 examinés hors doublons V1.34) sont épuisées à 100 % ; les 121 997 entrées restantes provenaient des autres familles du canon : 90297 nœuds substantiels nouvellement ouverts (18 familles V1.39, 90297 encore à parcourir) et 34085 nœuds techniques/traces exclus. Ce n'était donc PAS une convergence globale véritable.
- Patrimoine canonique total : `208346` · 7 familles initiales (épuisées) : `83964` · 18 familles substantielles V1.39 nouvellement ouvertes : `90297` · Restant exploitable : `90297` · Nœuds techniques/traces exclus : `34085` · Références sans contenu : `68036`.

## 2. Audit qualité & corrélations de la nuit (zéro suppression d'historique)

- Unités auditées : `7764` (`962` intitulés bruts `evidence:`/`assertion:` détectés → reconstruits intelligibles en affichage).
- Relations auditées : `8028` → **`234` vérifiées V1.39** vs **`7794` rétrogradées** (`CANDIDAT`/`PISTE`/`MANQUE_DE_PREUVE`, historique conservé intact).
- Pistes non résolues indexées de façon persistante (sans fenêtre aveugle de 20 unités) : `4446`.

## 3. Approfondissement des 34 arbres natifs

- Arbres peuplés dans la couche dérivée : `27/34` · Sous-arbres émergents (sans listes de mots) : `121` · Chaînes multi-sauts vérifiées : `20` · Propositions d'extension canonique soumises au fondateur (`AWAITING_FOUNDER_VALIDATION`) : `5`.

## 4. Raccordements Obsidia, SENS & Memoriam Time (lecture seule)

- Chemins vérifiés prêts pour Brody : `12` (`attested_brody_usage=false`, runtime Brody non modifié, aucune simulation).
- **Memoriam Time** : absent du disque local (`LOCAL_SOURCE_ABSENT_CONTRACT_PREPARED`) — contrat léger lecture seule préparé sans contacter l'autre PC ; estimation d'un futur index léger : `5 à 45 Mo`.

## 5. Durée réelle (veille incluse), budget croissance UWG & interface Rust v1.39.0

- Durée murale 1 h avec 30 min veille + 10 min pause → auto-finalisation exacte à l'échéance même en veille (`COMPLETED_MAX_DURATION`, veille=`3605.4s`, pause=`600.0s`).
- Seuil fondateur préservé : `4.0 Go` · Budget croissance disque UWG vérifié (`PAUSED_DISK_BUDGET_REACHED`).
- Fenêtre native Rust/Tauri `v1.39.0` : `artifacts/v1.39/v139_native_rust_window_learning.png` · Journal regroupé : `artifacts/v1.39/v139_tab_learning_consolidated.png` · Fiche vérifiée : `artifacts/v1.39/v139_world_graph_verified_unit.png`.

## 6. Commande de lancement

```powershell
cd <chemin_du_depot_universal-world-graph>
.\scripts\launch_uwg_explorer_v122.ps1
```
