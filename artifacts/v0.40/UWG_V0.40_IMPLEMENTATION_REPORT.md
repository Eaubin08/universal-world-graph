# UWG V0.40 — checkpoint partiel de convergence

V0.40 reprend les 1 000 contrats logiciels V0.39 et sa continuité d’implémentation. Le volume C: permet désormais une candidate persistée : elle a été créée par l’API de sauvegarde cohérente SQLite depuis la base V0.38 en lecture seule. La candidate et ses checkpoints versionnés restent distincts des bases historiques. Le jalon de 1 000 descripteurs demeure un compteur logiciel, pas un plafond ni une certification de maturité universelle.

## Construction

Quatorze capacités substantielles V0.40 sont raccordées au runtime unique. Elles construisent des ponts quatre-formes, des explications conceptuelles, des contextes méthodologiques, des chemins vers les ressources, des représentations G1/G2/G3, le triage et la reprise de lacunes, la découverte de connexions indirectes, l’intégration examinée de relations candidates, des synthèses structurelles, des projections natives, des chaînes scientifiques et la comparaison de structures.

Les vues et synthèses persistées référencent le graphe existant et portent le statut `derived_structure`; elles n’ajoutent pas de faits mondiaux. Le travail de cette passe a écrit deux objets dérivés et un lien de représentation. Il n’a pas résolu automatiquement les liens sémantiques manquants. Les intégrations de relations exigent un évaluateur explicite et restent `reviewed_candidate`; aucune autorité KX108 n’est modifiée.

## Exploitation et régression

La candidate persistée a exécuté 13 opérations sur des enregistrements historiques. Résultats complets de lacunes : 0; résultats partiels ou prérequis manquants parmi l’ensemble des opérations : 10; blocages : 0. Les recherches sont locales et bornées; aucun accès réseau n’a été déclenché. Aucun résultat n’est présenté comme validation scientifique.

Régression globale : TESTED_PASS — 320 réussis, 1 ignoré, 0 échec, 0 erreur.

## Persistance

La candidate active compte 166123 nœuds, 125352 relations, 10826 événements, 614 révisions et 1 opérations reprenables. Son intégrité SQLite est `ok`. Le checkpoint post-convergence a les mêmes comptes logiques et sa propre empreinte SHA-256; le checkpoint de base V0.40 est conservé séparément. La restauration vérifiée vers un nouveau chemin est implémentée et testée sur un SQLite isolé; elle refuse d’écraser une candidate existante. V0.38 est restée en lecture seule.

Aucune donnée historique n’a été supprimée. Aucun reset, nettoyage Git, merge ou push n’a été effectué. `FREEZE=HOLD`, `RELEASE=HOLD`. La phase de convergence reste inachevée.
