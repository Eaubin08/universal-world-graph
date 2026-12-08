# Rapport d'implémentation V0.25

## Changements

- Opérations de caractérisation conceptuelle, extraction et construction de graphes depuis propositions, comparaison exacte, comparaison de sous-graphes, propriétés graphes, transformation par bijection, analyse mathématique explicite, résumés structurels/transversaux et réponse depuis références internes.
- Appariement avec NetworkX 3.5; parsing des expressions passe par l'AST allowlisté existant.
- Exposition via façade Python, CLI et HTTP structural.
- Graphe V0.25 cloné depuis la candidate V0.24; sources historiques conservées.
- Acquisitions PLOS CC BY 4.0 traitées via `scientific_campaign` et `world.query` canoniques.

## Mesures

- Nœuds: 43,756; relations: 28,752; sources: 70.
- Acquisition: COMPLETED_IN_SCOPE; 59,879 caractères réconciliés.
- Structures candidate: 4; paires comparées: 3; correspondances réelles trouvées: 0.
- Tests ciblés: see FINAL_TEST_RESULTS_V0.25.md.

## Limites

Les structures sont dérivées de propositions extraites qui restent candidates et parfois syntaxiques. Aucun modèle explicatif nouveau ni transfert méthodologique vérifié. Les synthèses décrivent la structure des enregistrements, pas le contenu scientifique profond. La recherche de sous-graphes a un périmètre technique borné. Les références scientifiques restent hors du graphe cognitif.

`RELEASE=HOLD`; aucun push, merge, déploiement ou modification des bases historiques.
