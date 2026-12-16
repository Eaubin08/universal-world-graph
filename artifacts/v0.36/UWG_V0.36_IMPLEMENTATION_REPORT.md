# UWG V0.36 — deuxième traversée fonctionnelle

Checkpoint partiel; `FREEZE=HOLD`, `RELEASE=HOLD`. La candidate V0.35 a été copiée par SQLite backup dans `artifacts/v0.36/uwg_v036_candidate.sqlite3`; l'original V0.35 est conservé.

## Construction

Le runtime conserve les 554 capacités répertoriées en V0.35 et ajoute 122 opérateurs V0.36 enregistrés au runtime partagé, pour 676 contrats enregistrés. La passe approfondit aussi l'accès aux relations: filtres indexés, pages keyset et parcours depuis les extrémités. Les anciens parcours V0.35 ne construisent plus une adjacency depuis un préfixe global de 20 000 arêtes. Les recherches indiquent les budgets et distinguent absence démontrée et résultat non trouvé dans le budget.

Les familles F01 à F18 sont couvertes. Le code regroupe les primitives dans `worldgraph/universal_traversal_v036.py`; il n'ajoute pas un moteur par domaine. Les opérations documentaires, de schéma, conceptuelles, relationnelles, spatiotemporelles, scientifiques et de reconstruction réutilisent le même graphe SQLite.

## Exercice et régression

Les 122 opérations V0.36 ont toutes été invoquées; 0 ont échoué. Trois compositions transversales ont exécuté leurs étapes et transmis des sorties intermédiaires. Le test de parcours indexé a trouvé un chemin placé après plus de 20 000 arêtes sans rapport. La régression globale: **282 réussis, 1 ignoré(s), 0 échec(s), 0 erreur(s)** — `TESTED_PASS`.

## Candidat

Candidate V0.36: 166,121 nœuds, 125,351 relations, intégrité SQLite `ok`. V0.35: 166,113 nœuds, 125,351 relations, intégrité `ok`. La variation de la candidate reflète les reçus d'exercice, pas une validation des connaissances sous-jacentes. Les enregistrements de type `observation` ne sont pas assimilés automatiquement à des mesures quantitatives.

## Compteurs logiciels

54 modules source, 54 importables, 263 fonctions de module, 758 définitions de fonctions/async, 79 classes et 7 classes de runtime détectées.

## Limites et suite

Les 122 appels sont des preuves d'exécution de contrats avec des sondes bornées; ils ne démontrent pas que chaque opération est validée scientifiquement dans chaque domaine. Les jeux d'observations hérités n'ont pas tous une valeur, une unité et une provenance de mesure. Les chaînes spatiotemporelles et multimodales doivent encore être exercées sur davantage de données réelles sourcées. Les moteurs Obsidia et l'autorité KX108 restent hors de cette reconstruction UWG.
