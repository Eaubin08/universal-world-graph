# Rapport d'implémentation UWG V0.26

## Résultat

Statut : **PARTIAL**. Les transitions du contenu vers des candidats sémantiques et une structure de phénomène sont maintenant exécutables dans le runtime unique. Les deux exemples de calcul historique sont segmentés sans exécuter le code, puis passés au sélecteur et à l'exécuteur SymPy autorisé.

La nouvelle acquisition USGS a abouti via `scientific_campaign`: campagne `COMPLETED_IN_SCOPE`, source `21e04603-d57f-53b6-b1ff-c18fe42f1f46`, 78 propositions et 33 enregistrements de connaissance signalés par le job. Son compteur de caractères est 0, donc aucune mesure de volume textuel compris n'est avancée.

## Implémentation

- `content.segment_mixed` sépare l'affectation, le RHS mathématique et l'invite console; aucune instruction source n'est exécutée.
- `semantic.g1_to_g2` crée des relations candidates provenance-liées en conservant le statut d'analyse source.
- `semantic.g2_to_g3` construit un modèle de phénomène candidat depuis les seules relations sélectionnées, avec la distinction identité/provenance corrigée.
- `concept.characterize_from_evidence` assemble des candidats de définition source-liés et expose les lacunes.
- `summary.explain_g3` et `knowledge.answer_composed` consomment les objets précédents, sans prétendre à une validation scientifique.
- `method.execute_from_math_segment` demande une sélection et délègue à `method.execute`; l'allowlist symbolique est conservée.
- API publique, CLI `vertical-cognition` et endpoint HTTP `/v1/cognition/` utilisent les mêmes capacités et le même graphe.

## Exercices observés

- G1→G2: 78 propositions source-liées traitées.
- Concepts caractérisés: 4 avec 7 candidats de définition.
- G2→G3: 6 relations candidates retenues.
- Segmentation: 6 fragments source, dont 2 expressions mathématiques; exécutions: 2.
- Résultats dérivés: `-x**2*exp(-x) + 2*x*exp(-x)` et `exp(sin(x))*cos(x)`.
- Tests finaux: voir `FINAL_TEST_RESULTS_V0.26.md`.

## Mémoire et préservation

Candidate : `artifacts\v0.26\uwg_v026_candidate.sqlite3`; 45,356 nœuds, 30,215 relations, 892,485,632 octets; intégrité SQLite `ok`. L'empreinte V0.25 source correspond au manifeste de base : `True`. Pas de migration destructive ni de déduplication.

## Gouvernance

Un runtime et un graphe candidat partagés; sources historiques non modifiées; aucune publication, fusion, push ou promotion. `FREEZE=HOLD`, `RELEASE=HOLD`.

Les détails, traces complètes, exemples et limites figurent dans les livrables JSON/CSV de ce pack.
