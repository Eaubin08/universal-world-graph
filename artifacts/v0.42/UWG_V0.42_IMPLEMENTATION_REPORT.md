# UWG V0.42 — rapport de construction partielle

## État

La candidate V0.42 poursuit V0.41, avec une copie SQLite cohérente du checkpoint historique. Les 1 020 contrats de départ ont été conservés; 16 opérations natives nouvelles sont enregistrées et raccordées au runtime commun, soit 1036 contrats dans le registre courant.

La régression globale est **0 réussis, 0 ignoré(s), 0 échec(s)**. Le résultat `TESTED_PASS` décrit uniquement cette suite locale. Le statut de version reste `FREEZE=HOLD`, `RELEASE=HOLD`.

## Construction et résultats

- Les 100 correspondances de V0.41 ont été retrouvées, comparées sur propriétés, contexte, structure des relations et provenance, puis conservées comme candidates révisables. Aucune n’a été convertie en relation-fait.
- 4 relations candidates provenant de chemins persistés ont été conservées avec leurs deux relations justificatives; aucune composition de chemin n’a été déclarée relation établie.
- 37 liens attribués à la source ont été persistés pour les coefficients et modèles Shomate. Ils rapportent le contenu des tables NIST, sans affirmer une démonstration scientifique.
- La reprise de lacune a avancé le curseur local et augmenté le lot de résultats disponibles; le job reste `PARTIAL_RESULT` et `semantic_question_resolved=false`.
- La reconstruction de concept et G3 reste partielle pour les constituants, mécanismes, conditions et autres champs non présents dans le graphe. Le croisement G1/G2/G3 expose deux transitions encore non justifiées.
- La verticale thermochimique a extrait puis réutilisé localement des champs NIST structurés. À 1 000 K, le calcul Shomate donne Cp=41.265608 J/mol/K, Hcorr=26.002376 kJ/mol et S=232.740035 J/mol/K. Les données sont valides selon l’intervalle déclaré 500–1700 K. Il s’agit d’un calcul, sans observation indépendante ni validation empirique.
- Les verticales hydrologie et thermochimie ont rendu des structures exploitables. La verticale biologique est limitée par son budget d’exploration; l’événement examiné n’a pas de territoire relié; aucun patrimoine adapté n’a été trouvé pour le domaine de musique non anticipé.

## Compteurs de candidate

- Nœuds : 166,268 (+144 depuis V0.41)
- Relations : 125,389 (+37 depuis V0.41)
- Contrats runtime : 1036 (16 nouveaux contrats / responsabilités métier)
- Correspondances requalifiées : 100; candidates persistées : 100; relations issues de similarité affirmées : 0
- Relations candidates de chemins persistées : 4
- Calculs persistés : 2; comparaison empirique compatible : non disponible

Les détails, limites, provenances et statuts figurent dans les reçus JSON. Les compteurs ne certifient ni exhaustivité universelle ni validité scientifique générale.

## Persistance

La candidate V0.41 demeure conservée. Le checkpoint actif V0.42 a une intégrité SQLite `ok` et a été copié vers un checkpoint cohérent final; les empreintes logiques actif/checkpoint concordent (bfe3d19dea1184ed2934721b011980bfe218f79bbc076f07fef29fbc44bc8cb5). Les corps NIST bruts n’ont pas été persistés; seules les valeurs typées retenues, les références source, les unités et intervalles sont conservés.

## État de construction

`IMPLEMENTED` et `RUNTIME_CONNECTED` : 16 opérateurs V0.42. `EXECUTED` : 16 dans la campagne persistée. `TESTED_PASS` : suite complète locale. `PARTIAL` : circulation de lacune, explications de concepts/phénomènes et certaines verticales. Les liens non justifiés restent ouverts. La vision UWG n’est pas déclarée achevée.
