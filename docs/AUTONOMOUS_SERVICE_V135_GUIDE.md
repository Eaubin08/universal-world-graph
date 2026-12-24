# Guide d'Exploitation — Service Autonome Local UWG V1.35 (Indépendant d'AGY)

Le service autonome UWG V1.35 enrichit le patrimoine dérivé d'Universal World Graph localement, sans AGY dans la boucle, sans appel IA externe (`UWG_EXTERNAL_AI_DISABLED=1`), sans modification des paramètres Windows (aucune entrée Registre, Planificateur de tâches ou Démarrage automatique) et sans aucune mutation de la base canonique (`FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`).

---

## 1. Commandes PowerShell simples

Depuis la racine du dépôt (`universal-world-graph`) :

```powershell
# Démarrer le service local autonome en arrière-plan (détaché, verrou mono-instance)
.\scripts\uwg_autonomous_service.ps1 -Action start

# Vérifier l'état complet (PID, disque libre, file, unités, contradictions, branches)
.\scripts\uwg_autonomous_service.ps1 -Action status

# Déposer des connaissances locales (fichier JSON/TXT/MD ou répertoire entier)
.\scripts\uwg_autonomous_service.ps1 -Action ingest -Target ".\mes_sources_locales"

# Ou déposer directement des fichiers dans : data\derived\v135_service\inbox\
# (détection automatique par le service sans aucune commande d'agent)

# Consulter le journal structuré des actions
.\scripts\uwg_autonomous_service.ps1 -Action journal -Limit 25

# Interroger le graphe de sens contextualisé V1.35
.\scripts\uwg_autonomous_service.ps1 -Action search -Target "graphene supercapacitor"

# Mettre en pause proprement / Reprendre / Arrêter proprement
.\scripts\uwg_autonomous_service.ps1 -Action pause
.\scripts\uwg_autonomous_service.ps1 -Action resume
.\scripts\uwg_autonomous_service.ps1 -Action stop
```

### Exécution avant-plan (diagnostic ou bac à sable isolé)

```powershell
.\scripts\uwg_autonomous_service.ps1 -Action run -StateDir ".\sandbox_v135" -MinFreeDiskGb 10.0 -MaxCpuThreads 2 -Once
```

---

## 2. Gouvernance des ressources et protection disque

| Garde-fou | Valeur par défaut | Comportement garanti |
|---|---|---|
| **Seuil d'espace disque libre** (`-MinFreeDiskGb`) | `10.0 GB` | Vérifié avant chaque lot et avant chaque écriture. Sous le seuil, le service bascule immédiatement en `PAUSED_LOW_DISK_SPACE`, journalise `DISK_GUARD_PAUSED_LOW_SPACE` et n'écrit plus rien jusqu'au retour au-dessus du seuil. |
| **Verrou mono-instance** | `uwg_v135.lock` | Vérifie par appel OS natif (`OpenProcess` Windows / `kill(0)` POSIX) si le PID enregistré est vivant. Refuse toute seconde instance concurrente (`code 2`, `REJECTED_CONCURRENT_INSTANCE`). |
| **Reprise après arrêt brutal** | Automatique | Au redémarrage, tout verrou orphelin est récupéré (`recovered_stale_lock_pid`) et les tâches interrompues (`PROCESSING`) sont réinitialisées atomiquement en `PENDING` (zéro perte, zéro doublon grâce aux clés idempotentes SHA-256). |
| **Plafond CPU / Threads** (`-MaxCpuThreads`) | `2` | Fixe `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `NUMEXPR_NUM_THREADS`. Aucune boucle active : attente sur `Event.wait(poll_interval)` (CPU ~0% au repos). |
| **Retries bornés** | `max_retries = 3` | Toute tâche en erreur répétable est réessayée au plus 3 fois avant mise en quarantaine `FAILED_BOUNDED` (jamais de boucle infinie). |
| **Isolation IA externe** | Toujours active | `UWG_EXTERNAL_AI_DISABLED=1` et purge des clés API (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, etc.) dans l'environnement du worker. |
| **Paramètres Windows** | Jamais modifiés | Aucun démarrage automatique Windows installé. Le redémarrage se fait explicitement par commande PowerShell. |

---

## 3. Règles épistémiques et apprentissage réversible

- **6 strates épistémiques strictes** : `ASSERTION`, `HYPOTHESIS`, `OPPOSITION`, `CORRELATION`, `ATTESTED_CAUSALITY`, `EXECUTED_LAW`.
- **Résolution du sens contextualisée** : un mot identique est classé `LEXICAL_MATCH_CANDIDATE` (ou `POLYSEMOUS_CONTEXT_UNRESOLVED`) tant que le contexte ne résout pas `SENSE_IDENTITY_CONTEXTUALIZED`. Une proximité orthographique/morphologique reste strictement `MORPHOLOGICAL_CANDIDATE`.
- **Corroboration stricte** : deux arêtes incidentes ne corroborent pas une proposition (`independent_sources_count >= 2` familles de sources indépendantes requis).
- **Causalité attestée** : conditions + résultat de recherche ne prouvent pas la causalité (`ATTESTED_CAUSALITY` exige un mécanisme causal explicite attesté par `>= 2` sources indépendantes).
- **Contradictions automatiques** : détection d'incompatibilité sans dépendre de `contradicts_unit_id`.
  - Si indécidable → les deux versions sont préservées (`ACTIVE_CONTESTED_HOLD`, `HOLD_UNDECIDABLE_CONTRADICTION`) et transmises comme `OPEN / CONTRADICTION` à Brody.
  - Si strictement corroborée (`>= 2` sources indépendantes contre `1`) → correction justifiée et réversible (`SUPERSEDED_REVERSIBLE`), propagation aux dépendants (`NEEDS_REEVALUATION_PREMISE_CHANGED`) et réversibilité vérifiable (`rollback_correction_v135`).
- **Croissance architecturale dérivée** : les 34 arbres natifs et leurs 8 familles restent intacts ; les extensions dérivées sont créées comme `DERIVED_SUBTREE_V135`, `TRANSVERSAL_STRUCTURE_V135`, ou `NEW_TREE_PROPOSAL_FOUNDER_REVIEW` (`AWAITING_FOUNDER_VALIDATION`).

---

## 4. Matrice des dépendances natives Obsidia

| Composant / Dépôt | Chemin / Contrat | Mode d'accès V1.35 | Rôle exact dans UWG V1.35 | Autorité / Mutation |
|---|---|---|---|---|
| **Base canonique UWG** | `data/canonical/worldgraph.sqlite3` | Lecture seule (`?mode=ro`) | Patrimoine canonique de référence (208 346 nœuds) | `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, **0 octet modifié** |
| **Couche dérivée V1.34** | `data/derived/v134_autonomous_growth.sqlite3` | Lecture seule (`?mode=ro`) | Rattachement Tree34 corroboré par le graphe de sens V1.34 (zéro cluster figé) | Lecture seule |
| **Couche dérivée service V1.35** | `data/derived/v135_service/v135_autonomous_service.sqlite3` | Lecture / Écriture (WAL atomique) | File persistante, journal, unités V1.35, lexique dynamique, contradictions & branches dérivées | Couche dérivée réversible isolée |
| **Backend calcul CPU/GPU V1.23** | `worldgraph/compute_backend.py` (`ComputeBackend`) | Lecture / Exécution locale | Détection matérielle locale (`AUTO`/`CPU`/`GPU`), aucun calcul cloud | Local uniquement |
| **Brody MEGA11 & SENS** | Dépôt frère `BRODY_X138` (`brody/cognition/sens_structural_reading.py`, `BrodyConversationalPipeline`) | Lecture seule / Consommation native | Lecture structurelle & consommation réelle des connaissances V1.35 via contrat HTTP lecture seule | **Aucune modification de `BRODY_X138`** |
| **GMS 21D** | `BRODY_X138` (GMS natif) | Lecture seule via pipeline Brody | Représentations géométriques/sémantiques durant les tours Brody | Lecture seule |
| **Mémoire native (`CAP-MEM-01`)** | `OBSIDIA_UNIFIED` / `BRODY_X138` | Lecture seule via adaptateurs P1 | Continuité contextuelle sans duplication mémoire | Lecture seule |
| **World Physique** | Dépôt frère `brody-world-physique-obsidien-` | Lecture seule | Vérification dimensionnelle/physique des lois exécutables | **Aucune modification du dépôt frère** |
| **Noyau souverain KX108** | Périmètre souverain Obsidia | Hors périmètre de mutation | Seule autorité de décision (`decision_authority = KX108_ONLY`) | `KX108=UNCHANGED` |
| **Endpoints HTTP lecture seule** | `/v1/obsidia/v135/{status,journal,search}` | Lecture seule HTTP | Consultation de l'état, du journal et du graphe V1.35 depuis Stack Obsidia et les organes | `READ_ONLY_CONSUMER_MODE` |


---

## 5. Extension V1.36 — Alimentation autonome bornée du patrimoine & Qualification robuste

Le service unique V1.35 a été enrichi sans créer aucun second service ni agent :

### Commandes additionnelles (toutes les commandes V1.35 restent inchangées)

```powershell
# Exécuter un cycle borné d'alimentation du backlog patrimonial (202 341 entrées V1.34)
.\scripts\uwg_autonomous_service.ps1 -Action pilot-cycle -MaxItems 70

# Consulter le rapport d'avancement V1.36 (identique à GET /v1/obsidia/v136/progress)
.\scripts\uwg_autonomous_service.ps1 -Action progress
```

### Configuration de périmètre et de budget (`data/derived/v135_service/v136_acquisition_budget.json`)

- `unlimited_production_enabled: false` par défaut (aucun traitement illimité avant validation du pilote).
- `max_backlog_items_per_cycle: 70`, `max_cycles_per_pilot: 3`, `min_free_disk_gb: 10.0`, `block_external_network: true`.
- **Blocage réseau actif** (`ExternalNetworkGuardV136`) : bloque au niveau socket OS toute tentative non-loopback (`ExternalNetworkBlockedError`) et mesure le compteur réel d'appels externes (`0`).
- **Qualification 7 slots + Anti-majorité** : vérifie `(sujet, prédicat, objet, portée de négation, quantification, temps/modalité, conditions)`, rejette les copies/quasi-reformulations et origines partagées, et refuse de trancher la vérité par majorité de sources (`HOLD_CONTESTED_NO_MAJORITY_TRUTH`).
- **Réévaluation transitive par la file** : les dépendances `NEEDS_REEVALUATION_PREMISE_CHANGED` sont traitées réellement par des jobs `REEVALUATE_DEPENDENT` propagés transitivement (`A -> B -> C`), et les références en attente (`PENDING_REFERENCE_UNRESOLVED`) ré-entrent automatiquement dès l'arrivée d'une preuve locale substantielle.
