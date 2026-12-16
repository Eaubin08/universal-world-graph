# UWG V0.38 — checkpoint partiel de construction

V0.38 poursuit directement la candidate V0.37 et conserve ses 796 contrats. La passe ajoute 120 responsabilités métier distinctes et approfondit séparément cinq responsabilités existantes. Le runtime expose 916 capacités enregistrées; l'objectif indicatif reste 1 000, avec 84 restantes.

## Constructions

Les 18 familles F01–F18 reçoivent des opérateurs pour l'acquisition locale reprenable, les schémas de domaines, les connaissances documentaires et conceptuelles, les relations, les phénomènes, les transformations, les structures multiscalaires, les nuages multidimensionnels, le temps, l'espace, les méthodes, les chemins, les calculs scientifiques, la révision, la capitalisation et les compositions. Les contrats des compositions métier et des opérations sensibles sont explicités au niveau des champs et des résultats.

Les compositions V0.37 `composite.concept.explain`, `composite.law.calculate`, `composite.phenomenon.reconstruct` et `composite.event.context` ont été approfondies en place. Elles séparent `EXECUTED` de `PARTIAL_RESULT`, `PREREQUISITES_MISSING`, `BLOCKED` et `BUSINESS_RESULT_COMPLETE`. Leur achèvement exige la présence de parties métier attendues. La composition de loi peut appeler le calcul scientifique canonique lorsque modèle, expression sourcée, valeurs, unités et conditions sont disponibles; ce calcul n'établit pas une validation empirique.

La navigation consomme les pages indexées successives avec curseurs et budgets. L'épuisement d'une recherche signifie seulement « aucun chemin trouvé dans le rayon, les filtres et le budget déclarés »; l'absence absolue n'est jamais affirmée.

## Mesures

- Capacités de départ conservées : 796.
- Nouvelles capacités substantielles raccordées : 120.
- Capacités existantes approfondies, comptées séparément : 5.
- Total runtime : 916; horizon restant vers 1 000 : 84.
- Familles couvertes : 18.
- Opérations nouvelles nommées dans les assertions ciblées : 4.
- Exercices sur le graphe V0.38 persisté : 6; résultats métier complets : 0, partiels : 6.
- Régression finale : TESTED_PASS — 303 réussis, 1 ignorés, 0 en échec.

Les compteurs hérités de connaissances et le détail des sorties se trouvent dans les métriques et reçus JSON. Les opérations du graphe conservé ont été exercées en lecture; les fixtures métier sont séparées dans les tests.

## Gouvernance

La base candidate V0.38 passe l'intégrité SQLite et ses comptes nœuds/relations correspondent à la copie V0.37. Les versions antérieures sont préservées. `FREEZE=HOLD`, `RELEASE=HOLD`. Aucun reset, nettoyage Git, merge ou push n'a été exécuté.
