# UWG V0.39 — checkpoint partiel de construction

V0.39 reprend la candidate V0.38 et conserve ses 916 contrats. La passe ajoute 84 opérations métier enregistrées dans le runtime commun, soit 1 000 descripteurs de capacité au total. Ce jalon décrit le registre du runtime; il ne certifie pas à lui seul 1 000 responsabilités universelles toutes validées. Les cinq approfondissements V0.38 sont conservés sans les recompter.

## Construction réalisée

Les opérations couvrent F01–F18 et raccordent la connaissance du monde, les concepts, les méthodes et les chemins. Elles incluent un pont fondé sur les relations persistées, la construction prudente de relations candidates, la reconstruction de sous-graphe par pages, les recherches reprenables, l'inspection de modèles, l'exploitation des provenances, la qualification contextuelle et des compositions transversales. Les contrats V0.39 déclarent les champs d'entrée/sortie par opération. Les acquisitions distantes restent explicites; les opérations locales ne déclenchent pas de réseau.

Les écritures métier requièrent un contexte en mémoire ou le stockage canonique autorisé. La base V0.38 a été utilisée en lecture seule. La passe n'a donc ajouté aucun nœud ou lien au patrimoine SQLite historique. Les tests exercent les écritures et reprises sur un runtime isolé.

## Exercices et limites

- Descripteurs runtime : 1000 (dont 916 conservés et 84 nouveaux).
- Opérations V0.39 référencées par les tests ciblés : 15 sur 84.
- Exercices sur patrimoine V0.38 en lecture seule : 9; résultats métier complets : 0; partiels : 1; bloqués : 0.
- Régression finale : TESTED_PASS, 312 réussis, 1 ignorés, 0 échecs et 0 erreurs.

Les neuf invocations persistées sont des exécutions techniques, pas neuf validations scientifiques. Aucune n'est déclarée métier complète. Les liens manquants demeurent des besoins à résoudre et non des relations inventées. Le rapport de régression de cette passe est `pytest-final-v039.xml`.

## Gouvernance

La candidate historique V0.38 (166 121 nœuds, 125 351 relations) passe `PRAGMA integrity_check=ok` et ses compteurs n'ont pas changé. Une deuxième copie de 1,64 Go n'a pas été créée, faute d'espace disque suffisant; aucun fichier historique n'a été remplacé. Aucun reset, nettoyage Git, merge ou push n'a été effectué. `FREEZE=HOLD`, `RELEASE=HOLD`.
