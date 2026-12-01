# Universal World Graph

**Moteur autonome de compréhension universelle du monde** — vision d'Etienne Aubin, 1er décembre 2026.

> Statut : conception V0.1. La présence de cette documentation ne signifie pas que les capacités sont implémentées ou validées.

## Finalité

Construire un runtime autonome capable de consulter des sources autorisées, représenter le monde, les concepts, les méthodes et les chemins de connaissance, relier les domaines, synthétiser, vérifier et réviser ses représentations.

Le projet ne vise pas à accumuler une copie d'Internet. Il vise la compréhension **traçable, évolutive et réutilisable**, avec distinction des preuves, hypothèses et contradictions.

## Invariants

- Un dépôt, un runtime, une entrée canonique et un orchestrateur.
- Contrats communs et interfaces publiques versionnées.
- Graphe universel typé, temporel et multidimensionnel.
- Mémoire native fractale à récupérer avec provenance vérifiable ; aucune réécriture fictive.
- Lecture extérieure initialement autorisée et en lecture seule.
- Proposition et validation séparées ; intervention humaine possible.
- Autonomie initiale : aucun service Obsidia requis au démarrage.
- Raccordement à Obsidia/X108 différé ; autorité KX108 inchangée.

## Documentation

- [Vision globale](docs/VISION_GLOBALE.md)
- [Doctrine](docs/DOCTRINE.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Contrats](docs/CONTRATS.md)
- [Mémoire native](docs/MEMOIRE_NATIVE.md)
- [Graphe universel](docs/GRAPHE_UNIVERSEL.md)
- [Familles de capacités](docs/CAPACITES.md)
- [Roadmap](docs/ROADMAP.md)
- [Consignes de contribution](AGENTS.md)

## Confidentialité et publication

Ce dépôt est actuellement **public** et pourra devenir privé ultérieurement. Aucun secret, clé, code privé Obsidia ou archive confidentielle ne doit être commité pendant sa phase publique. Un passage ultérieur en privé ne retire pas les copies déjà effectuées.

## Construction

Le code opérationnel et ses tests seront ajoutés par passes de construction. Les états `IMPLEMENTED`, `TESTED_PASS` et `RELEASE` doivent provenir exclusivement de preuves d'exécution.
