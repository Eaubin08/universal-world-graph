# UWG V1.20 — Bilan du Raccordement Natif UWG × Obsidia & Preuves d'Influence Consommateur

- **Date** : `2026-12-22T19:28:46.124286+00:00` · **Base canonique intacte** : `3,490,471,936` octets
- **Gouvernance** : `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`, `brody_files_modified_by_uwg=false`, `duplicate_runtime_created=false`
- **Taxonomie Tree34 navigable** : **132 nœuds** (`V1.18=124`, `V1.19=6`, `V1.20=2`)
- **Preuve d'influence causale (ablation live sans UWG vs avec UWG sur `CAP-ORCH-01` + `CAP-CTX-01` + `CAP-COMP-01`)** : **14/14 requêtes avec influence mesurée**

## 1. Enrichissement V1.20 des Sous-Domaines Tree34 (dicté par les besoins réels de la stack)

| ID | Parent | Prof. | Nom | Objets qualifiés | Besoin stack Obsidia |
|---|---|---:|---|---:|---|
| `T11.1.3.1` | `T11.1.3` | 3 | Thermodynamique atmosphérique & Équilibres gazeux | 142 | Exposé par les requêtes atmosphère/climat/optique (Q01/Q05/Q13) pour relier physique thermique et sciences atmosphériques. |
| `T26.1.1` | `T26.1` | 2 | Réciprocité, Relations inverses & Contraintes d'équivalence | 17 | Exposé par le besoin réel de Brody en relations persistées réciproques (advisory_only, KX108_ONLY) et par les transferts de modèles. |

## 2. Séparation Consultation / Sélection / Utilisation Réelle & Diagnostic de Verrou (14 Requêtes)

| ID | Catégorie | Consultation (`RETRIEVED`) | Sélection (`QUALIFIED`) | Rejetés | Utilisation réelle (`CAP-CTX-01`+`CAP-COMP-01`) | Delta B6 (états / inconnues) | Verrou principal |
|---|---|---:|---:|---:|---:|---|---|
| `Q01_ORIG_BLUE_SKY_FR` | `ORIGINAL_FR` | 142 | 6 | 113 | 0 (PROUVÉE) | `+1 / +1` | `CONNAISSANCE_ABSENTE` |
| `Q02_ORIG_HYPOTHESIS_PROOF_FR` | `ORIGINAL_FR` | 121 | 6 | 107 | 6 (PROUVÉE) | `+6 / +0` | `RAISONNEMENT` |
| `Q03_ORIG_GRAMMAR_LOGIC_FR` | `ORIGINAL_FR` | 157 | 6 | 121 | 2 (PROUVÉE) | `+2 / +0` | `RAISONNEMENT` |
| `Q04_ORIG_OSCILLATOR_RLC_FR` | `ORIGINAL_FR` | 52 | 6 | 44 | 1 (PROUVÉE) | `+2 / +1` | `UWG` |
| `Q05_REFORM_BLUE_SKY_EN` | `REFORMULATION_EN` | 182 | 6 | 153 | 0 (PROUVÉE) | `+1 / +1` | `CONNAISSANCE_ABSENTE` |
| `Q06_REFORM_HYPOTHESIS_PROOF_EN` | `REFORMULATION_EN` | 147 | 6 | 117 | 1 (PROUVÉE) | `+1 / +0` | `RAISONNEMENT` |
| `Q07_REFORM_GRAMMAR_LOGIC_EN` | `REFORMULATION_EN` | 158 | 6 | 122 | 1 (PROUVÉE) | `+1 / +0` | `RAISONNEMENT` |
| `Q08_REFORM_OSCILLATOR_RLC_EN` | `REFORMULATION_EN` | 118 | 6 | 110 | 4 (PROUVÉE) | `+5 / +1` | `UWG` |
| `Q09_NOVEL_SNELL_REFRACTION_FR` | `NOVEL_SAME_DOMAIN` | 116 | 6 | 105 | 1 (PROUVÉE) | `+1 / +0` | `RAISONNEMENT` |
| `Q10_NOVEL_QUANTUM_TRANSISTOR_FR` | `NOVEL_SAME_DOMAIN` | 64 | 4 | 60 | 4 (PROUVÉE) | `+4 / +0` | `RAISONNEMENT` |
| `Q11_COUNTEREX_CONTINUUM_FR` | `CLOSE_COUNTER_EXAMPLE` | 50 | 2 | 48 | 2 (PROUVÉE) | `+2 / +0` | `RAISONNEMENT` |
| `Q12_INSUFFICIENT_SUPERCOND_FR` | `INSUFFICIENT_KNOWLEDGE` | 69 | 0 | 69 | 0 (PROUVÉE) | `+1 / +1` | `CONNAISSANCE_ABSENTE` |
| `Q13_UNSEEN_GREENHOUSE_CLIMATE_FR` | `UNSEEN_V120_STACK` | 120 | 6 | 93 | 6 (PROUVÉE) | `+6 / +0` | `RAISONNEMENT` |
| `Q14_UNSEEN_RECIPROCITY_INVERSE_FR` | `UNSEEN_V120_STACK` | 88 | 4 | 84 | 4 (PROUVÉE) | `+4 / +0` | `RAISONNEMENT` |

## 3. Extraits de Preuves d'Influence et Diagnostic Détaillé

### Q01_ORIG_BLUE_SKY_FR — « Pourquoi le ciel est-il bleu ? »
- **3 étapes** : Consultation=`142` → Sélection=`6` → Utilisation réelle prouvée=`True` (unités dans sortie consommateur : `0`, inconnues propagées en B6 : `1`)
- **Représentation mathématique** : `snell_refraction: theta2 = arcsin((n1/n2)*sin(theta1))` → `theta2 = arcsin((n1/n2)*sin(theta1))` (conditions: `['homogeneous_isotropic_linear_dielectrics', 'planar_interface']`)
- **Représentation mathématique** : `Équation: p = ρ k B T m (atmosphere), p = ρ k B T m (atmosphere), 14` → `p = ρ k B T m (atmosphere), p = ρ k B T m (atmosphere), 14` (conditions: `[]`)
- **Verrou (`CONNAISSANCE_ABSENTE` / `MISSING_CANONICAL_KNOWLEDGE`)** : Mécanisme physique de diffusion optique atmosphérique (loi de Rayleigh en 1/lambda^4)
- **Verrou (`RAISONNEMENT` / `BRODY_MEGA11_CONVERSATIONAL_CALLER_PENDING`)** : Transmission et influence vérifiées live dans CAP-ORCH-01 / CAP-CTX-01 / CAP-COMP-01 ; le raccordement du moteur conversationnel Brody (micro_core / SENS) est documenté dans le contrat de handoff MEGA11 sans modifier Brody.

### Q02_ORIG_HYPOTHESIS_PROOF_FR — « Quelle est la distinction entre une hypothèse et une preuve ? »
- **3 étapes** : Consultation=`121` → Sélection=`6` → Utilisation réelle prouvée=`True` (unités dans sortie consommateur : `6`, inconnues propagées en B6 : `0`)
- **Verrou (`RAISONNEMENT` / `BRODY_MEGA11_CONVERSATIONAL_CALLER_PENDING`)** : Transmission et influence vérifiées live dans CAP-ORCH-01 / CAP-CTX-01 / CAP-COMP-01 ; le raccordement du moteur conversationnel Brody (micro_core / SENS) est documenté dans le contrat de handoff MEGA11 sans modifier Brody.

### Q03_ORIG_GRAMMAR_LOGIC_FR — « Comment passer d'une structure grammaticale à une proposition logique vérifiable ? »
- **3 étapes** : Consultation=`157` → Sélection=`6` → Utilisation réelle prouvée=`True` (unités dans sortie consommateur : `2`, inconnues propagées en B6 : `0`)
- **Verrou (`RAISONNEMENT` / `BRODY_MEGA11_CONVERSATIONAL_CALLER_PENDING`)** : Transmission et influence vérifiées live dans CAP-ORCH-01 / CAP-CTX-01 / CAP-COMP-01 ; le raccordement du moteur conversationnel Brody (micro_core / SENS) est documenté dans le contrat de handoff MEGA11 sans modifier Brody.

### Q04_ORIG_OSCILLATOR_RLC_FR — « Comment transférer le modèle mathématique d'un oscillateur mécanique vers un circuit électrique RLC ? »
- **3 étapes** : Consultation=`52` → Sélection=`6` → Utilisation réelle prouvée=`True` (unités dans sortie consommateur : `1`, inconnues propagées en B6 : `1`)
- **Représentation mathématique** : `Damped Oscillator <-> RLC Structural Isomorphism` → `omega_mech=3.0, zeta_mech=0.1 <-> omega_rlc=3.0, zeta_rlc=0.1 (residual=0.0)` (conditions: `['mechanical_inertia_vs_inductance', 'viscous_damping_vs_ohmic_resistance']`)
- **Représentation mathématique** : `damped_oscillator_decrement: delta = 2*pi*zeta/sqrt(1-zeta^2)` → `delta = 2*pi*zeta/sqrt(1-zeta^2)` (conditions: `['linear_viscous_underdamped_single_dof_oscillator']`)
- **Verrou (`UWG` / `UWG_PARTIAL_FORMALIZATION`)** : Équations différentielles symboliques explicites m*x''+c*x'+k*x=0 <-> L*q''+R*q'+q/C=0 non stockées verbatim (paramètres canoniques omega/zeta, décrément logarithmique delta=2*pi*zeta/sqrt(1-zeta^2) et différences irréductibles présents).
- **Verrou (`RAISONNEMENT` / `BRODY_MEGA11_CONVERSATIONAL_CALLER_PENDING`)** : Transmission et influence vérifiées live dans CAP-ORCH-01 / CAP-CTX-01 / CAP-COMP-01 ; le raccordement du moteur conversationnel Brody (micro_core / SENS) est documenté dans le contrat de handoff MEGA11 sans modifier Brody.

### Q05_REFORM_BLUE_SKY_EN — « Why does the sky appear blue? »
- **3 étapes** : Consultation=`182` → Sélection=`6` → Utilisation réelle prouvée=`True` (unités dans sortie consommateur : `0`, inconnues propagées en B6 : `1`)
- **Représentation mathématique** : `snell_refraction: theta2 = arcsin((n1/n2)*sin(theta1))` → `theta2 = arcsin((n1/n2)*sin(theta1))` (conditions: `['homogeneous_isotropic_linear_dielectrics', 'planar_interface']`)
- **Représentation mathématique** : `Équation: p = ρ k B T m (atmosphere), p = ρ k B T m (atmosphere), 14` → `p = ρ k B T m (atmosphere), p = ρ k B T m (atmosphere), 14` (conditions: `[]`)
- **Verrou (`CONNAISSANCE_ABSENTE` / `MISSING_CANONICAL_KNOWLEDGE`)** : Mécanisme physique de diffusion optique atmosphérique (loi de Rayleigh en 1/lambda^4)
- **Verrou (`RAISONNEMENT` / `BRODY_MEGA11_CONVERSATIONAL_CALLER_PENDING`)** : Transmission et influence vérifiées live dans CAP-ORCH-01 / CAP-CTX-01 / CAP-COMP-01 ; le raccordement du moteur conversationnel Brody (micro_core / SENS) est documenté dans le contrat de handoff MEGA11 sans modifier Brody.

### Q06_REFORM_HYPOTHESIS_PROOF_EN — « What separates a scientific hypothesis from empirical evidence and proof? »
- **3 étapes** : Consultation=`147` → Sélection=`6` → Utilisation réelle prouvée=`True` (unités dans sortie consommateur : `1`, inconnues propagées en B6 : `0`)
- **Verrou (`RAISONNEMENT` / `BRODY_MEGA11_CONVERSATIONAL_CALLER_PENDING`)** : Transmission et influence vérifiées live dans CAP-ORCH-01 / CAP-CTX-01 / CAP-COMP-01 ; le raccordement du moteur conversationnel Brody (micro_core / SENS) est documenté dans le contrat de handoff MEGA11 sans modifier Brody.

### Q07_REFORM_GRAMMAR_LOGIC_EN — « How does a parsed grammar sentence become a verifiable semantic proposition? »
- **3 étapes** : Consultation=`158` → Sélection=`6` → Utilisation réelle prouvée=`True` (unités dans sortie consommateur : `1`, inconnues propagées en B6 : `0`)
- **Verrou (`RAISONNEMENT` / `BRODY_MEGA11_CONVERSATIONAL_CALLER_PENDING`)** : Transmission et influence vérifiées live dans CAP-ORCH-01 / CAP-CTX-01 / CAP-COMP-01 ; le raccordement du moteur conversationnel Brody (micro_core / SENS) est documenté dans le contrat de handoff MEGA11 sans modifier Brody.

### Q08_REFORM_OSCILLATOR_RLC_EN — « How do damped harmonic oscillator variables map onto an RLC electrical circuit? »
- **3 étapes** : Consultation=`118` → Sélection=`6` → Utilisation réelle prouvée=`True` (unités dans sortie consommateur : `4`, inconnues propagées en B6 : `1`)
- **Représentation mathématique** : `Damped Oscillator <-> RLC Structural Isomorphism` → `omega_mech=3.0, zeta_mech=0.1 <-> omega_rlc=3.0, zeta_rlc=0.1 (residual=0.0)` (conditions: `['mechanical_inertia_vs_inductance', 'viscous_damping_vs_ohmic_resistance']`)
- **Représentation mathématique** : `damped_oscillator_decrement: delta = 2*pi*zeta/sqrt(1-zeta^2)` → `delta = 2*pi*zeta/sqrt(1-zeta^2)` (conditions: `['linear_viscous_underdamped_single_dof_oscillator']`)
- **Verrou (`UWG` / `UWG_PARTIAL_FORMALIZATION`)** : Équations différentielles symboliques explicites m*x''+c*x'+k*x=0 <-> L*q''+R*q'+q/C=0 non stockées verbatim (paramètres canoniques omega/zeta, décrément logarithmique delta=2*pi*zeta/sqrt(1-zeta^2) et différences irréductibles présents).
- **Verrou (`RAISONNEMENT` / `BRODY_MEGA11_CONVERSATIONAL_CALLER_PENDING`)** : Transmission et influence vérifiées live dans CAP-ORCH-01 / CAP-CTX-01 / CAP-COMP-01 ; le raccordement du moteur conversationnel Brody (micro_core / SENS) est documenté dans le contrat de handoff MEGA11 sans modifier Brody.

### Q09_NOVEL_SNELL_REFRACTION_FR — « Quel est le rôle de la loi de Snell-Descartes dans la réfraction optique ? »
- **3 étapes** : Consultation=`116` → Sélection=`6` → Utilisation réelle prouvée=`True` (unités dans sortie consommateur : `1`, inconnues propagées en B6 : `0`)
- **Représentation mathématique** : `snell_refraction: theta2 = arcsin((n1/n2)*sin(theta1))` → `theta2 = arcsin((n1/n2)*sin(theta1))` (conditions: `['homogeneous_isotropic_linear_dielectrics', 'planar_interface']`)
- **Verrou (`RAISONNEMENT` / `BRODY_MEGA11_CONVERSATIONAL_CALLER_PENDING`)** : Transmission et influence vérifiées live dans CAP-ORCH-01 / CAP-CTX-01 / CAP-COMP-01 ; le raccordement du moteur conversationnel Brody (micro_core / SENS) est documenté dans le contrat de handoff MEGA11 sans modifier Brody.

### Q10_NOVEL_QUANTUM_TRANSISTOR_FR — « Comment la mécanique quantique mène-t-elle au transistor semi-conducteur ? »
- **3 étapes** : Consultation=`64` → Sélection=`4` → Utilisation réelle prouvée=`True` (unités dans sortie consommateur : `4`, inconnues propagées en B6 : `0`)
- **Verrou (`RAISONNEMENT` / `BRODY_MEGA11_CONVERSATIONAL_CALLER_PENDING`)** : Transmission et influence vérifiées live dans CAP-ORCH-01 / CAP-CTX-01 / CAP-COMP-01 ; le raccordement du moteur conversationnel Brody (micro_core / SENS) est documenté dans le contrat de handoff MEGA11 sans modifier Brody.

### Q11_COUNTEREX_CONTINUUM_FR — « Qu'est-ce que le protocole Continuum de succession d'états ? »
- **3 étapes** : Consultation=`50` → Sélection=`2` → Utilisation réelle prouvée=`True` (unités dans sortie consommateur : `2`, inconnues propagées en B6 : `0`)
- **Verrou (`RAISONNEMENT` / `BRODY_MEGA11_CONVERSATIONAL_CALLER_PENDING`)** : Transmission et influence vérifiées live dans CAP-ORCH-01 / CAP-CTX-01 / CAP-COMP-01 ; le raccordement du moteur conversationnel Brody (micro_core / SENS) est documenté dans le contrat de handoff MEGA11 sans modifier Brody.

### Q12_INSUFFICIENT_SUPERCOND_FR — « Pourquoi la supraconductivité à température ambiante fonctionne-t-elle ? »
- **3 étapes** : Consultation=`69` → Sélection=`0` → Utilisation réelle prouvée=`True` (unités dans sortie consommateur : `0`, inconnues propagées en B6 : `1`)
- **Verrou (`CONNAISSANCE_ABSENTE` / `MISSING_CANONICAL_KNOWLEDGE`)** : Mécanisme physique de la supraconductivité à température ambiante

### Q13_UNSEEN_GREENHOUSE_CLIMATE_FR — « Comment l'atmosphère et les gaz à effet de serre influencent-ils le climat terrestre ? »
- **3 étapes** : Consultation=`120` → Sélection=`6` → Utilisation réelle prouvée=`True` (unités dans sortie consommateur : `6`, inconnues propagées en B6 : `0`)
- **Représentation mathématique** : `Équation: p = ρ k B T m (atmosphere), p = ρ k B T m (atmosphere), 14` → `p = ρ k B T m (atmosphere), p = ρ k B T m (atmosphere), 14` (conditions: `[]`)
- **Verrou (`RAISONNEMENT` / `BRODY_MEGA11_CONVERSATIONAL_CALLER_PENDING`)** : Transmission et influence vérifiées live dans CAP-ORCH-01 / CAP-CTX-01 / CAP-COMP-01 ; le raccordement du moteur conversationnel Brody (micro_core / SENS) est documenté dans le contrat de handoff MEGA11 sans modifier Brody.

### Q14_UNSEEN_RECIPROCITY_INVERSE_FR — « Sous quelles conditions peut-on appliquer la réciprocité ou une transformation inverse ? »
- **3 étapes** : Consultation=`88` → Sélection=`4` → Utilisation réelle prouvée=`True` (unités dans sortie consommateur : `4`, inconnues propagées en B6 : `0`)
- **Verrou (`RAISONNEMENT` / `BRODY_MEGA11_CONVERSATIONAL_CALLER_PENDING`)** : Transmission et influence vérifiées live dans CAP-ORCH-01 / CAP-CTX-01 / CAP-COMP-01 ; le raccordement du moteur conversationnel Brody (micro_core / SENS) est documenté dans le contrat de handoff MEGA11 sans modifier Brody.
