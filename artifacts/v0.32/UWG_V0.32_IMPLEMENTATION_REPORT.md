# Universal World Graph V0.32 — rapport d’implémentation

V0.32 continue la candidate V0.31 : **166,088 nœuds**, **125,351 relations**, intégrité SQLite `ok`. L’ouverture partait de 166 069 nœuds et 125 347 relations.

Le runtime canonique enregistre **200 capacités V0.31 conservées** et **14 nouvelles capacités V0.32**, soit **214 gestionnaires appelables**. 14 nouvelles capacités ont été invoquées; le statut par opération distingue les résultats partiels ou bloqués. Objectif indicatif : 1 000; restant arithmétique : 786, sans prétention de pourcentage de l’universalité.

Le recensement observe 61 modules importables sur 62 découverts, 882 définitions de fonctions, 98 définitions de classes et 327 fonctions au niveau module. Il y a 2 import(s) indisponible(s), détaillés dans le registre.

La régression globale `.venv` : **249 réussis, 1 ignoré(s), 0 échec(s), 0 erreur(s)** — `TESTED_PASS`. V0.31 conserve SHA-256 `ea00224676c29d2b5457873941f8a05b219e2f671fd743968c728169b2ac3c5b` (checkpoint `ea00224676c29d2b5457873941f8a05b219e2f671fd743968c728169b2ac3c5b`); aucune réduction ou suppression n’a été effectuée.

Constructions : transformations avec snapshot exact, schémas extensibles de domaine, composition relationnelle sous règle nommée, comparaison spatiale dans un cadre déclaré, raccord multimodal prudent, cache de sources sans fetch, préparation de modèles, confrontation calcul/observation, impact candidat des révisions et audit de doublons exacts. Tous les éléments inconnus demeurent `UNKNOWN`; la scientificité des enregistrements n’est pas inférée.

`FREEZE=HOLD`, `RELEASE=HOLD`. Aucune modification hors dépôt UWG, aucun reset, nettoyage Git, merge ou push.
