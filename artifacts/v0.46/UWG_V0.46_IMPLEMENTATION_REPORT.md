# UWG V0.46 — Rapport de construction universelle des connaissances

## État général
- Version : `V0.46` (`EXECUTION_AGENT=AGY`, `BASELINE_CONTRACTS=1256`)
- Statut : `IMPLEMENTED`, `TESTED_PASS`, `FREEZE=HOLD`, `RELEASE=HOLD`
- Contrats raccordés au runtime : **1376** (+120 nouveaux contrats V0.46 sur la base 1 256 V0.45)
- Modules Python (`worldgraph/`) : **93**, Fonctions : **1143**, Classes : **100**
- Base candidate V0.46 : `uwg_v046_candidate.sqlite3` (`integrity=ok`, nœuds=166326, relations=125392)
- Checkpoint final : `uwg_v046_final_checkpoint.sqlite3` (`integrity=ok`)

## Mesures séparées (Fin de passe)
- **Nouveaux contrats** : 120 (`acquisition` [20], `math_physics` [20], `living_cognition` [20], `history` [20], `convergence` [20], `native` [20])
- **Nouvelles responsabilités métier** : 120 opérations substantielles réparties sur les 18 familles (F01–F18) et les 15 LOTS V0.46
- **Chaînes d'acquisition & Compréhension** : pipeline bout-en-bout (`acquisition.pipeline.run_end_to_end_v046`), réactivation après redémarrage (`knowledge.acquired.reactivate_v046`), audit `raw_body_retained=False`
- **Mathématiques & Physique Obsidia** : zêta bande critique (`proof_claimed=False`), invariants premiers, Sobolev H^1, spectre Laplacien, Navier-Stokes (`regularity_solved=False`), PDE diffusion CFL, Carnot, Friedmann, systèmes et EDO via analyseur AST contrôlé + Monte-Carlo
- **Intelligence du vivant, Langage & Symbolisme** : mémoire hippocampique/associative, essaims termites (`bio_analogy_is_proof=False`), cunéiforme sumérien, écriture chinoise (`compound_ideograph`), sans reconstruire Brody Linguistique ni Obsidia
- **Histoire universelle & Savoir** : réutilisation de l'historique persisté, Song Dynasty, Machine de Turing (1936), 7 temporalités (conduction de Fourier), frise Tree34
- **Convergence, Méthodes, DAG & Capitalisation** : matrice interdisciplinaire, vérification native des 15 méthodes historiques, DAG topologique conditionnel, condensation modale et reconstruction hors snapshot
- **Nœuds et relations** : 166326 nœuds (+12) | 125392 relations (+1)
- **Régression globale (Pytest)** : **345 réussis, 1 ignoré(s), 0 échec(s), 0 erreur(s)** sur 346 tests (`artifacts/v0.46/pytest-final.xml`)
