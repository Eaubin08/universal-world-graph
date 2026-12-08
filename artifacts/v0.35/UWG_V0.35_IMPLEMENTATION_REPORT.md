# UWG V0.35 — Universal exploitation and functional convergence

**État : IMPLEMENTED_PARTIAL** · `FREEZE=HOLD` · `RELEASE=HOLD`

V0.35 poursuit la candidate V0.34 sans modifier son fichier historique. Le runtime unique expose **554 capacités enregistrées** : les 434 précédentes sont conservées et 120 opérateurs distincts ont été ajoutés. Le total est dans la cible de passe 554–584; l’écart arithmétique jusqu’à l’horizon global de 1 000 est 446, sans prétendre mesurer l’universalité du système.

## Blocs construits

F13 méthodes: décomposition de procédures, prérequis, conditions, contrats typés, dépendances et ordre partiel, compatibilité, alternatives, transfert conditionnel, rejeu d’opérations enregistrées, comparaison et capitalisation d’expériences.

F14 chemins: recherche directe/indirecte/inverse, traversées multidomaines et transversales bornées, contraintes, coûts déclarés, chemins manquants, qualification, reprise, associations et composition. Aucun accès réseau ni contournement de restriction n’est effectué.

F15 sciences: parsing symbolique borné, systèmes d’équations, unités Pint, arithmétique d’intervalles, propagation au premier ordre sous hypothèse d’indépendance, statistiques, interpolation, approximation, bissection, erreur, convergence, sensibilité, résidus et confrontation d’observations compatibles.

F16 confrontation/révision: comparaison contextuelle, classification des contradictions candidates, compatibilité temporelle et dimensionnelle, traçage déclaré des sources/dépendances, révision non appliquée et plan d’impact. Les cycles épistémiques sont séparés des cycles du monde.

F17 capitalisation: références versionnées, reconstruction bornée depuis les identifiants persistés, résumés à plusieurs granularités, pertes explicites, récupération et cycle de vie sans suppression.

F18 interfaces: recherche et consultation typées, export borné, découverte des capacités, compatibilité de contrats et reprise candidate d’une composition.

Huit opérations supplémentaires composent ces familles. Les opérateurs utilisent les résultats de la candidate et des capacités V0.34; leurs contrats sont enregistrés dans le même runtime.

## Exercices

Les 120 opérateurs ont tous été invoqués sur fixtures synthétiques. Sept chaînes A–G ont été exécutées; elles ont produit 39 appels d’étapes au total, puis leurs reçus ont été retrouvés après fermeture et réouverture de la base.

La passe a interrogé les **754 observations persistées** et conservé leur type/provenance; elle n’a pas transformé les objets de réponse structurée en mesures scientifiques. Les exercices temporels réutilisent événements/périodes stockés. Les deux régions historiques n’ont pas de géométrie, donc la comparaison de territoire est une fixture synthétique distincte. Tree34 a été consulté comme registre d’identités sans fabriquer d’appartenance événement-arbre.

Les opérations distinguent observation, réanalyse, calcul, projection et simulation. Elles ne remplissent pas les unités ou valeurs manquantes. La propagation d’incertitude scientifique ne s’applique qu’au modèle explicitement déclaré. Les calculs ne valident pas les lois ni leurs domaines.

## Candidat et vérifications

Candidate V0.35: **166,113 nœuds, 125,351 relations**, intégrité SQLite `ok`. V0.34 reste intègre et son SHA-256 de checkpoint est inchangé : `True`. Résultats de composition, expérience méthodologique et révision candidate sont persistés sans réécriture automatique des sources.

Régression globale : **273 réussis, 1 ignoré(s), 0 échec(s), 0 erreur(s)** — `TESTED_PASS`.

Recensement du code UWG : 65 modules détectés, 64 importables, 378 fonctions de module, 964 définitions de fonctions, 100 classes définies et 113 classes d’exécution. Le BOM parasite du module local `clause_scope` a été retiré; `occurrence_projection` demeure non importable sans le paquet externe `brody`.

## Gouvernance et limites

Les capacités restent `IMPLEMENTED`, `RUNTIME_CONNECTED` et `EXECUTED` selon leurs états; la suite ciblée et globale donne les statuts de test, sans transformer ces résultats en validation scientifique générale. Les moteurs Obsidia ne sont pas reconstruits, aucune autorité KX108 n’est modifiée, aucun service distant n’est appelé. La construction A–R et les capacités des familles non traitées restent ouvertes.
