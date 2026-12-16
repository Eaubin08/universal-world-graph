# UWG V0.48 — Rapport de patrimoine fonctionnel et intellectuel universel

## État général
- Version : `V0.48` (`EXECUTION_AGENT=AGY`, `BASELINE_CONTRACTS=1506`)
- Statut : `IMPLEMENTED`, `TESTED_PASS`, `FREEZE=HOLD`, `RELEASE=HOLD`
- Contrats raccordés au runtime : **1646** (+140 nouveaux contrats V0.48 sur la base 1 506 V0.47)
- Modules Python (`worldgraph/`) : **109**, Fonctions : **1189**, Classes : **100**
- Base candidate V0.48 : `uwg_v048_candidate.sqlite3` (`integrity=ok`, nœuds=166365, relations=125395)
- Checkpoint final : `uwg_v048_final_checkpoint.sqlite3` (`integrity=ok`)

## Mesures séparées (Fin de passe)
- **Nouveaux contrats** : 140 (`acquisition` [28], `math_physics` [28], `living_lang` [28], `history` [28], `convergence` [28])
- **Responsabilités métier distinctes** : 140 opérations substantielles réparties sur les 18 familles (F01–F18) et les 17 LOTS V0.48
- **Acquisitions externes multi-fournisseurs** : 6/6 réussies sur fournisseurs ouverts `['api.crossref.org', 'api.gbif.org', 'dlmf.nist.gov', 'en.wikipedia.org', 'export.arxiv.org', 'webbook.nist.gov']` | 26096 caractères interprétés | 6 connaissances substantielles construites (corps bruts non conservés)
- **Mathématiques & Physique** : fonctions L de Dirichlet (`mpmath`), transformation de Laplace, invariance par symétrie, enstrophie/Kolmogorov Navier-Stokes (`regularity_solved=False`), Schwarzschild, classification épistémique en 5 classes (`synthetic_calculation`, `sourced_calculation`, `simulation`, `reanalysis`, `observation`)
- **Vivant, Langage & Écriture chinoise** : simulation de phéromones (`bio_analogy_is_proof=False`), analyse des 6 catégories Liu Shu (`ideographs_only_rejected=True`), chaîne symbolique en 8 étapes
- **DAG versionné aux entrées & opérateurs** : `dag.input_versioned.execute_v048` lie les résultats intermédiaires à `(plan_id, plan_version_hash, inputs_hash, operator_versions_hash)` et invalide les caches obsolètes
- **Nœuds et relations** : 166365 nœuds (+13) | 125395 relations (+0)
- **Régression globale (Pytest)** : **352 réussis, 1 ignoré(s), 0 échec(s), 0 erreur(s)** sur 353 tests (`artifacts/v0.48/pytest-final.xml`)
