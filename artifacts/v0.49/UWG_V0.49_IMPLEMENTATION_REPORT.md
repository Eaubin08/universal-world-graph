# UWG V0.49 — Rapport d'expansion universelle des connaissances et connexions structurelles

## État général
- Version : `V0.49` (`EXECUTION_AGENT=AGY`, `BASELINE_CONTRACTS=1646`)
- Statut : `IMPLEMENTED`, `TESTED_PASS`, `FREEZE=HOLD`, `RELEASE=HOLD`
- Contrats raccordés au runtime : **1796** (+150 nouveaux contrats V0.49 sur la base 1 646 V0.48)
- Modules Python (`worldgraph/`) : **114**, Fonctions : **1206**, Classes : **100**
- Base candidate V0.49 : `uwg_v049_candidate.sqlite3` (`integrity=ok`, nœuds=166413, relations=125474)
- Checkpoint final : `uwg_v049_final_checkpoint.sqlite3` (`integrity=ok`)

## Mesures séparées (Fin de passe)
- **Nouveaux contrats** : 150 (`acquisition` [30], `math_physics` [30], `living_lang` [30], `history` [30], `convergence` [30])
- **Responsabilités métier distinctes** : 150 opérations substantielles réparties sur les 18 familles (F01–F18) et les 17 LOTS V0.49
- **Acquisitions guidées par requête & Matérialisation connectée** : 6 acquisitions HTTP réussies sur `['api.crossref.org', 'dlmf.nist.gov', 'en.wikipedia.org', 'export.arxiv.org']` | 29057 caractères interprétés | 39 nœuds matérialisés | **84 relations sourcées persistées** (sans graphe complet ni clique aveugle)
- **Mathématiques & Physique** : balayage Hardy Z(t) (`mpmath`, `proof_claimed=False`), pôles et résidus (`SymPy`), norme de Sobolev discrète $H^1$, loi d'Arrhenius, cycle de Hess
- **Écriture chinoise & Histoire du savoir** : distinction historique formation vs usage (`language.chinese_formation_usage.analyze_v049`), généalogie méthode historique → application moderne (`knowledge_history.method_to_modern.trace_v049`)
- **Nœuds et relations** : 166413 nœuds (+48) | 125474 relations (+79)
- **Régression globale (Pytest)** : **355 réussis, 1 ignoré(s), 0 échec(s), 0 erreur(s)** sur 356 tests (`artifacts/v0.49/pytest-final.xml`)
