# UWG V0.47 — Rapport d'expansion fonctionnelle et intellectuelle universelle

## État général
- Version : `V0.47` (`EXECUTION_AGENT=AGY`, `BASELINE_CONTRACTS=1376`)
- Statut : `IMPLEMENTED`, `TESTED_PASS`, `FREEZE=HOLD`, `RELEASE=HOLD`
- Contrats raccordés au runtime : **1506** (+130 nouveaux contrats V0.47 sur la base 1 376 V0.46)
- Modules Python (`worldgraph/`) : **104**, Fonctions : **1171**, Classes : **100**
- Base candidate V0.47 : `uwg_v047_candidate.sqlite3` (`integrity=ok`, nœuds=166352, relations=125395)
- Checkpoint final : `uwg_v047_final_checkpoint.sqlite3` (`integrity=ok`)

## Mesures séparées (Fin de passe)
- **Nouveaux contrats** : 130 (`acquisition` [26], `math_physics` [26], `living_lang` [26], `history` [26], `convergence` [26])
- **Responsabilités métier distinctes** : 130 opérations substantielles réparties sur les 18 familles (F01–F18) et les 17 LOTS V0.47
- **Acquisitions externes exécutées & réussies** : 1 (NIST Chemistry WebBook via `acquisition.external_http.execute_v047`, sans rétention du corps brut) ; classification stricte séparant `external_http_succeeded`, `local_ingestion` et `synthetic_fixture`
- **Mathématiques & Zêta** : qualification corrigée de la somme finie de Dirichlet sur la droite critique, série êta convergente ($\operatorname{Re}(s)>0$), équation fonctionnelle vérifiée à haute précision via `mpmath` (`dps=30`), analyse d'erreur comparée, Parseval FFT, théorie de la mesure & Sobolev
- **Physique & Sciences** : relativité restreinte (Lorentz), oscillateur harmonique quantique, fonction de partition de Boltzmann, Gibbs thermochimie, Fourier/Stefan-Boltzmann, Lagrange, Snell/diffraction
- **DAG versionné** : `dag.versioned.execute_v047` lie chaque résultat intermédiaire à `plan_id` et `plan_version_hash` et invalide les caches obsolètes dès que le plan est modifié
- **Nœuds et relations** : 166352 nœuds (+26) | 125395 relations (+3)
- **Régression globale (Pytest)** : **349 réussis, 1 ignoré(s), 0 échec(s), 0 erreur(s)** sur 350 tests (`artifacts/v0.47/pytest-final.xml`)
