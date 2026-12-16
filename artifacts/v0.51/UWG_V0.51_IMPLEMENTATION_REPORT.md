# UWG V0.51 — Rapport de consolidation interne et d'expansion relationnelle

## État général
- Version : `V0.51` (`EXECUTION_AGENT=AGY`, `BASELINE_CONTRACTS=1956`)
- Statut : `IMPLEMENTED`, `TESTED_PASS`, `FREEZE=HOLD`, `RELEASE=HOLD`
- Contrats raccordés au runtime : **2016** (+60 nouveaux contrats substantiels V0.51 sur la base 1 956 V0.50, franchissant le jalon des 2 000 contrats)
- Modules Python (`worldgraph/`) : **123**, Fonctions : **1235**, Classes : **100**
- Base candidate V0.51 : `uwg_v051_candidate.sqlite3` (`integrity=ok`, nœuds=166444, relations=125603)
- Checkpoint final : `uwg_v051_final_checkpoint.sqlite3` (`integrity=ok`)

## Mesures de consolidation interne (Fin de passe)
- **Nouvelles opérations substantielles** : 60 (`relational` [15], `multidim_tree` [15], `g123_derived` [15], `campaign` [15])
- **Acquisitions externes exécutées** : 0 (priorité donnée à l'exploitation interne et conditionnelle)
- **Objets historiques balayés** : 120 nœuds historiques (V0.7–V0.50) via requêtes SQL indexées
- **File de consolidation persistante** : 6 tranches exécutées avec reprise (`UWG_V0.51_CONSOLIDATION_QUEUE.json`)
- **Connectivité avant / après** :
  - Avant : 2997 nœuds, 3205 arêtes (`sourced=127`, `derived=0`, `candidate=1001`)
  - Après : 3003 nœuds, 3241 arêtes (`sourced=127`, `derived=29`, `candidate=1004`)
- **Gain net de la base** : +5 nœuds (166444), +83 relations (125603)
- **Régression globale (Pytest)** : **361 réussis, 1 ignoré(s), 0 échec(s), 0 erreur(s)** sur 362 tests (`artifacts/v0.51/pytest-final.xml`)
