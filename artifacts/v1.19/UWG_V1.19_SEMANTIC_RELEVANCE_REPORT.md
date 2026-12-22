# UWG V1.19 — Vérification & Généralisation de la Pertinence Sémantique (12 Requêtes)

- **Date** : `2026-12-22T19:16:54.557041+00:00` · **Mode** : strictement lecture seule (`FREEZE=HOLD`, `KX108=UNCHANGED`, 0 simulation Brody)
- **Cycle de vie à 4 statuts** : `RETRIEVED` → `REJECTED_AS_IRRELEVANT` | `QUALIFIED_FOR_PREMISE` (max UWG) → `USED_IN_REASONING` (preuve externe Brody requise).

## Synthèse des 12 requêtes (4 originales FR, 4 reformulations EN, 2 inédites, 2 contre-exemples / lacunes)

| ID | Catégorie | Intention | Retrouvés | Qualifiés (`QUALIFIED_FOR_PREMISE`) | Rejetés (`REJECTED_AS_IRRELEVANT`) | `USED_IN_REASONING` | Parcours | Lacunes | Verdict |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| `Q01_ORIG_BLUE_SKY_FR` | `ORIGINAL_FR` | `WHY_MECHANISM` | 142 | 6 | 113 | 0 | 0 | 1 | `PARTIAL_INSUFFICIENT_GAP_DETECTED` |
| `Q02_ORIG_HYPOTHESIS_PROOF_FR` | `ORIGINAL_FR` | `DISTINCTION_DEFINITION` | 121 | 6 | 107 | 0 | 4 | 0 | `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING` |
| `Q03_ORIG_GRAMMAR_LOGIC_FR` | `ORIGINAL_FR` | `PIPELINE_TRANSFORMATION` | 157 | 6 | 121 | 0 | 2 | 0 | `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING` |
| `Q04_ORIG_OSCILLATOR_RLC_FR` | `ORIGINAL_FR` | `MODEL_TRANSFER_EQUIVALENCE` | 52 | 6 | 44 | 0 | 4 | 1 | `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING` |
| `Q05_REFORM_BLUE_SKY_EN` | `REFORMULATION_EN` | `WHY_MECHANISM` | 182 | 6 | 153 | 0 | 0 | 1 | `PARTIAL_INSUFFICIENT_GAP_DETECTED` |
| `Q06_REFORM_HYPOTHESIS_PROOF_EN` | `REFORMULATION_EN` | `DISTINCTION_DEFINITION` | 147 | 6 | 117 | 0 | 4 | 0 | `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING` |
| `Q07_REFORM_GRAMMAR_LOGIC_EN` | `REFORMULATION_EN` | `PIPELINE_TRANSFORMATION` | 158 | 6 | 122 | 0 | 2 | 0 | `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING` |
| `Q08_REFORM_OSCILLATOR_RLC_EN` | `REFORMULATION_EN` | `MODEL_TRANSFER_EQUIVALENCE` | 118 | 6 | 110 | 0 | 2 | 1 | `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING` |
| `Q09_NOVEL_SNELL_REFRACTION_FR` | `NOVEL_SAME_DOMAIN` | `DISTINCTION_DEFINITION` | 116 | 6 | 105 | 0 | 0 | 0 | `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING` |
| `Q10_NOVEL_QUANTUM_TRANSISTOR_FR` | `NOVEL_SAME_DOMAIN` | `PIPELINE_TRANSFORMATION` | 64 | 4 | 60 | 0 | 4 | 0 | `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING` |
| `Q11_COUNTEREX_CONTINUUM_FR` | `CLOSE_COUNTER_EXAMPLE` | `DISTINCTION_DEFINITION` | 50 | 2 | 48 | 0 | 0 | 0 | `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING` |
| `Q12_INSUFFICIENT_SUPERCOND_FR` | `INSUFFICIENT_KNOWLEDGE` | `WHY_MECHANISM` | 69 | 0 | 69 | 0 | 0 | 1 | `INSUFFICIENT_NO_GROUNDING_IN_PATRIMONY` |

## Détail des objets qualifiés, rejetés, parcours réels et lacunes

### Q01_ORIG_BLUE_SKY_FR — « Pourquoi le ciel est-il bleu ? »
- **Intention** : `WHY_MECHANISM` · **Verdict** : `PARTIAL_INSUFFICIENT_GAP_DETECTED`
- **Qualifiés (`QUALIFIED_FOR_PREMISE`)** :
  - `e3b386a1-5a2e-5751-b8fc-9b129fd80f65` (**LAW_OR_EQUATION**, `derived_scientific_v064`) — *snell_refraction: theta2 = arcsin((n1/n2)*sin(theta1))* · Formule: `theta2 = arcsin((n1/n2)*sin(theta1))` · Conditions: `homogeneous_isotropic_linear_dielectrics; planar_interface`
  - `bf7712cb-197f-57f4-8db7-cbe7dcd649de` (**LAW_OR_EQUATION**, `mathematical_expression`) — *Équation: p = ρ k B T m (atmosphere), p = ρ k B T m (atmosphere), 14* · Formule: `p = ρ k B T m (atmosphere), p = ρ k B T m (atmosphere), 14`
  - `56e65794-da4b-538a-8498-ea9a7173065b` (**COMPLETE_NOTION**, `knowledge`) — *Mathematical expression in Variation of atmospheric pressure with height*
  - `583af28f-2428-5d39-97b8-acc80518862e` (**COMPLETE_NOTION**, `knowledge`) — *law of thermodynamics describes the atmosphere to a*
- **Rejetés (`REJECTED_AS_IRRELEVANT`)** :
  - `0488669e-45f3-598f-af2a-0e2fbd097934` (**MEMORY_OR_SOURCE**, `MemoryRepresentation`) — *Native representation for NIST Guide to the SI, Chapter 8 | NIST Lock* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `0500d163-8ad4-5fa3-a256-1d5115c36296` (**LINGUISTIC_FRAGMENT**, `linguistic_frame`) — *Parsed clause: wavelength [source: https://physics.nist.gov/cuu/Constants/Table/allascii.t* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `0bf35231-7b6e-5d11-a15c-90e3be747e0c` (**MEMORY_OR_SOURCE**, `MemoryRepresentation`) — *Composed semantic summary* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
- **Lacunes détectées** :
  - `atmospheric_optics_sky` (`MISSING_IN_CANONICAL_PATRIMONY`) : Mécanisme physique de diffusion optique atmosphérique (loi de Rayleigh en 1/lambda^4)

### Q02_ORIG_HYPOTHESIS_PROOF_FR — « Quelle est la distinction entre une hypothèse et une preuve ? »
- **Intention** : `DISTINCTION_DEFINITION` · **Verdict** : `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING`
- **Qualifiés (`QUALIFIED_FOR_PREMISE`)** :
  - `43d5cac1-bf9e-5b29-a3b5-d3b5b1d548ef` (**PROOF_OR_EVIDENCE**, `independence_assessment`) — *Évaluation d'indépendance (citation=unknown, données=unknown, document=unknown)* · Conditions: `No dataset-level lineage is inferred unless explicitly represented.; Absence of a known shared origin is not evidence that origins are independent.`
  - `6afe3fd2-8a0e-5307-a7f7-3ffcfd4a2d4d` (**METHOD_OR_OPERATOR**, `method`) — *Anti-Ouroboros V1 — contrôle mathématique des dépendances* · Conditions: `La portée originale reste celle de la preuve mathématique.; L’extension à d’autres domaines est une conception distincte et doit suivre leurs critères.`
  - `7dbb0782-7a7b-55ed-a05a-90d8a8865093` (**METHOD_OR_OPERATOR**, `method`) — *Anti-Ouroboros — extension transversale UWG* · Conditions: `Diagnostic contextuel; critères de progression propres au domaine.; Conception d’extension, non un protocole transversal historiquement validé.`
  - `afa865ad-baf5-57c4-8752-e19ace2c4622` (**METHOD_OR_OPERATOR**, `method`) — *Réciprocité* · Conditions: `La relation ou transformation inverse doit être définie dans le domaine.; La navigation inverse ne garantit pas la réversibilité.`
- **Rejetés (`REJECTED_AS_IRRELEVANT`)** :
  - `06ac755d-eb57-561b-a078-174cff18ef2f` (**LINGUISTIC_FRAGMENT**, `method`) — *Method candidate (first) at sentence:2* · Motif : `LINGUISTIC_FRAGMENT_OR_EXTRACTION_STUB_NOT_CRITERION` (Fragment linguistique ou candidat d'extraction locale (ex. exemple biologique isolé), impropre à définir un critère épistémique général.)
  - `08e69a18-2bf8-5be1-a4ed-a9c1ea6d7f11` (**LINGUISTIC_FRAGMENT**, `linguistic_frame`) — *Recovered grammar frame: fr [source: The Discovery of Stromatolites Developing at 3570 m a* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `0d170390-60e0-5a5f-9540-9b9c22b8e636` (**METHOD_OR_OPERATOR**, `method`) — *Inférence fractale* · Motif : `DOMAIN_SPECIFIC_OBJECT_NOT_GENERAL_EPISTEMIC_CRITERION` (Objet spécifique à un domaine particulier sans critère épistémique général hypothèse/preuve.)
- **Parcours canoniques réels** :
  - `Anti-Ouroboros V1 — contrôle mathématique des dépendances` —`COMPLEMENTARY_RESPONSIBILITIES`→ `Ouroboros — mémoire de recherche`
  - `Anti-Ouroboros V1 — contrôle mathématique des dépendances` —`conceptual_activation_chain`→ `Ouroboros — mémoire de recherche`

### Q03_ORIG_GRAMMAR_LOGIC_FR — « Comment passer d'une structure grammaticale à une proposition logique vérifiable ? »
- **Intention** : `PIPELINE_TRANSFORMATION` · **Verdict** : `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING`
- **Qualifiés (`QUALIFIED_FOR_PREMISE`)** :
  - `069a4848-ab71-5609-90d8-053024de53ba` (**PROOF_OR_EVIDENCE**, `evidence`) — *Preuve rattachée à l'assertion a4302993-2db*
  - `32f90cfe-6d1a-5d96-9617-f24e0e5e3917` (**LINGUISTIC_FRAGMENT**, `LearnedLinguisticStructure`) — *Observed clause structure: en/is_a*
  - `42886a31-f923-5d8c-84e7-fd2000c82164` (**LINGUISTIC_FRAGMENT**, `LearnedLinguisticStructure`) — *Observed clause structure: en/give*
  - `46a9308d-ecbe-5764-9ded-f480927a7666` (**PROOF_OR_EVIDENCE**, `evidence`) — *Preuve rattachée à l'assertion e8c21c10-99d*
- **Rejetés (`REJECTED_AS_IRRELEVANT`)** :
  - `03a90042-cb9b-5b1e-91b0-2264a8c6e3fe` (**LINGUISTIC_FRAGMENT**, `LearnedLinguisticStructure`) — *Observed clause structure: en/is_a* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `04a0d733-4d3d-59a2-9dd4-499e646eec2a` (**PROOF_OR_EVIDENCE**, `evidence`) — *Preuve rattachée à l'assertion 47945304-f58* · Motif : `SUBJECT_MISMATCH_NOT_GRAMMAR_OR_VERIFICATION_STEP` (Méthode ou notion hors chaîne grammaire → proposition sémantique → vérification logique (ex. protocole d'états Continuum non grammatical).)
  - `04ec6414-369d-595c-91c5-06d034878f0e` (**LINGUISTIC_FRAGMENT**, `LearnedLinguisticStructure`) — *Observed clause structure: en/depends_on* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
- **Parcours canoniques réels** :
  - `1_SYNTAX_STRUCTURE` (Observed clause structure: en/give) → `2_SEMANTIC_PROPOSITION` (evolution — gives → rise to groups of organis) → `3_FORMAL_ASSERTION` (Assertion sur evolution) → `4_TRACEABLE_EVIDENCE` (Preuve rattachée à l'assertion e8c21c10-99d)
  - `1_SYNTAX_STRUCTURE` (Observed clause structure: en/is_a) → `2_SEMANTIC_PROPOSITION` (These — are → only two of many examples of pr) → `3_FORMAL_ASSERTION` (Assertion sur These) → `4_TRACEABLE_EVIDENCE` (Preuve rattachée à l'assertion a4302993-2db)

### Q04_ORIG_OSCILLATOR_RLC_FR — « Comment transférer le modèle mathématique d'un oscillateur mécanique vers un circuit électrique RLC ? »
- **Intention** : `MODEL_TRANSFER_EQUIVALENCE` · **Verdict** : `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING`
- **Qualifiés (`QUALIFIED_FOR_PREMISE`)** :
  - `v095-derived-oscillator-rlc-isomorphism` (**LAW_OR_EQUATION**, `derived_knowledge`) — *Damped Oscillator <-> RLC Structural Isomorphism* · Formule: `omega_mech=3.0, zeta_mech=0.1 <-> omega_rlc=3.0, zeta_rlc=0.1 (residual=0.0)` · Conditions: `mechanical_inertia_vs_inductance; viscous_damping_vs_ohmic_resistance`
  - `eaa7b984-3eae-575b-a391-09817acff60d` (**LAW_OR_EQUATION**, `derived_scientific_v068`) — *damped_oscillator_decrement: delta = 2*pi*zeta/sqrt(1-zeta^2)* · Formule: `delta = 2*pi*zeta/sqrt(1-zeta^2)` · Conditions: `linear_viscous_underdamped_single_dof_oscillator`
  - `766b32d6-5930-5604-86c2-3499e37fdea0` (**METHOD_OR_OPERATOR**, `method`) — *Balance exponentielle* · Conditions: `Chaque transformation algébrique doit préserver l’équivalence sous ses conditions.; L’archive ne spécifie pas un algorithme général complet ni un gain de vitesse mesuré.`
  - `v096-struct-conservation-invariance` (**COMPLETE_NOTION**, `derived_knowledge`) — *Conservation-Symmetry Invariance Structure* · Conditions: `continuous_differentiable_symmetry; no_external_nonconservative_forcing`
- **Rejetés (`REJECTED_AS_IRRELEVANT`)** :
  - `1a8c8870-db6a-5951-8a3c-2713dc1e6815` (**LAW_OR_EQUATION**, `derived_scientific_v070`) — *1a8c8870-db6a-5951-8a3c-2713dc1e6815* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `22b1ff46-2480-5b4c-8d82-5a74b09872db` (**LAW_OR_EQUATION**, `explanatory_model`) — *Evidence-linked candidate model: How Streamflow is Measured — discharge, area and velocity* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `2a0f5111-b7b7-5f11-a350-e5c093c6a46d` (**COMPLETE_NOTION**, `derived_scientific_v072`) — *2a0f5111-b7b7-5f11-a350-e5c093c6a46d* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
- **Parcours canoniques réels** :
  - `Damped Oscillator <-> RLC Structural Isomorphism` —`STRUCTURE_PREMISE_BRIDGE_V096`→ `Conservation-Symmetry Invariance Structure`
  - `Balance exponentielle` —`DISTINCT_METHOD_RECORD`→ `Balance mathématique réversible`
- **Lacunes détectées** :
  - `oscillator_rlc_explicit_symbolic_ode` (`PARTIAL_FORMALIZATION_IN_CANONICAL`) : Équations différentielles symboliques explicites m*x''+c*x'+k*x=0 <-> L*q''+R*q'+q/C=0 non stockées verbatim (paramètres canoniques omega/zeta, décrément logarithmique delta=2*pi*zeta/sqrt(1-zeta^2) et différences irréductibles présents).

### Q05_REFORM_BLUE_SKY_EN — « Why does the sky appear blue? »
- **Intention** : `WHY_MECHANISM` · **Verdict** : `PARTIAL_INSUFFICIENT_GAP_DETECTED`
- **Qualifiés (`QUALIFIED_FOR_PREMISE`)** :
  - `e3b386a1-5a2e-5751-b8fc-9b129fd80f65` (**LAW_OR_EQUATION**, `derived_scientific_v064`) — *snell_refraction: theta2 = arcsin((n1/n2)*sin(theta1))* · Formule: `theta2 = arcsin((n1/n2)*sin(theta1))` · Conditions: `homogeneous_isotropic_linear_dielectrics; planar_interface`
  - `bf7712cb-197f-57f4-8db7-cbe7dcd649de` (**LAW_OR_EQUATION**, `mathematical_expression`) — *Équation: p = ρ k B T m (atmosphere), p = ρ k B T m (atmosphere), 14* · Formule: `p = ρ k B T m (atmosphere), p = ρ k B T m (atmosphere), 14`
  - `56e65794-da4b-538a-8498-ea9a7173065b` (**COMPLETE_NOTION**, `knowledge`) — *Mathematical expression in Variation of atmospheric pressure with height*
  - `583af28f-2428-5d39-97b8-acc80518862e` (**COMPLETE_NOTION**, `knowledge`) — *law of thermodynamics describes the atmosphere to a*
- **Rejetés (`REJECTED_AS_IRRELEVANT`)** :
  - `0500d163-8ad4-5fa3-a256-1d5115c36296` (**LINGUISTIC_FRAGMENT**, `linguistic_frame`) — *Parsed clause: wavelength [source: https://physics.nist.gov/cuu/Constants/Table/allascii.t* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `0931bb99-a3d3-568b-bddf-b8743eaa8380` (**COMPLETE_NOTION**, `entity`) — *Thermodynamics Research Center* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `0941c68b-a1c5-56f7-b825-f9aafef8a901` (**LINGUISTIC_FRAGMENT**, `entity`) — *Electron* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
- **Lacunes détectées** :
  - `atmospheric_optics_sky` (`MISSING_IN_CANONICAL_PATRIMONY`) : Mécanisme physique de diffusion optique atmosphérique (loi de Rayleigh en 1/lambda^4)

### Q06_REFORM_HYPOTHESIS_PROOF_EN — « What separates a scientific hypothesis from empirical evidence and proof? »
- **Intention** : `DISTINCTION_DEFINITION` · **Verdict** : `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING`
- **Qualifiés (`QUALIFIED_FOR_PREMISE`)** :
  - `43d5cac1-bf9e-5b29-a3b5-d3b5b1d548ef` (**PROOF_OR_EVIDENCE**, `independence_assessment`) — *Évaluation d'indépendance (citation=unknown, données=unknown, document=unknown)* · Conditions: `No dataset-level lineage is inferred unless explicitly represented.; Absence of a known shared origin is not evidence that origins are independent.`
  - `6afe3fd2-8a0e-5307-a7f7-3ffcfd4a2d4d` (**METHOD_OR_OPERATOR**, `method`) — *Anti-Ouroboros V1 — contrôle mathématique des dépendances* · Conditions: `La portée originale reste celle de la preuve mathématique.; L’extension à d’autres domaines est une conception distincte et doit suivre leurs critères.`
  - `7dbb0782-7a7b-55ed-a05a-90d8a8865093` (**METHOD_OR_OPERATOR**, `method`) — *Anti-Ouroboros — extension transversale UWG* · Conditions: `Diagnostic contextuel; critères de progression propres au domaine.; Conception d’extension, non un protocole transversal historiquement validé.`
  - `afa865ad-baf5-57c4-8752-e19ace2c4622` (**METHOD_OR_OPERATOR**, `method`) — *Réciprocité* · Conditions: `La relation ou transformation inverse doit être définie dans le domaine.; La navigation inverse ne garantit pas la réversibilité.`
- **Rejetés (`REJECTED_AS_IRRELEVANT`)** :
  - `06ac755d-eb57-561b-a078-174cff18ef2f` (**LINGUISTIC_FRAGMENT**, `method`) — *Method candidate (first) at sentence:2* · Motif : `LINGUISTIC_FRAGMENT_OR_EXTRACTION_STUB_NOT_CRITERION` (Fragment linguistique ou candidat d'extraction locale (ex. exemple biologique isolé), impropre à définir un critère épistémique général.)
  - `0a31104b-df49-5601-9bb2-2f56193b33cf` (**LINGUISTIC_FRAGMENT**, `LearnedLinguisticStructure`) — *Dependency template fr:parataxis:VERB|nsubj:PROPN* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `0d170390-60e0-5a5f-9540-9b9c22b8e636` (**METHOD_OR_OPERATOR**, `method`) — *Inférence fractale* · Motif : `DOMAIN_SPECIFIC_OBJECT_NOT_GENERAL_EPISTEMIC_CRITERION` (Objet spécifique à un domaine particulier sans critère épistémique général hypothèse/preuve.)
- **Parcours canoniques réels** :
  - `Anti-Ouroboros V1 — contrôle mathématique des dépendances` —`COMPLEMENTARY_RESPONSIBILITIES`→ `Ouroboros — mémoire de recherche`
  - `Anti-Ouroboros V1 — contrôle mathématique des dépendances` —`conceptual_activation_chain`→ `Ouroboros — mémoire de recherche`

### Q07_REFORM_GRAMMAR_LOGIC_EN — « How does a parsed grammar sentence become a verifiable semantic proposition? »
- **Intention** : `PIPELINE_TRANSFORMATION` · **Verdict** : `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING`
- **Qualifiés (`QUALIFIED_FOR_PREMISE`)** :
  - `069a4848-ab71-5609-90d8-053024de53ba` (**PROOF_OR_EVIDENCE**, `evidence`) — *Preuve rattachée à l'assertion a4302993-2db*
  - `46a9308d-ecbe-5764-9ded-f480927a7666` (**PROOF_OR_EVIDENCE**, `evidence`) — *Preuve rattachée à l'assertion e8c21c10-99d*
  - `a4302993-2db3-585a-914c-a34a41533bff` (**PROPOSITION**, `assertion`) — *Assertion sur These*
  - `e8c21c10-99d3-5a7e-ac24-30c229e3dea3` (**PROPOSITION**, `assertion`) — *Assertion sur evolution*
- **Rejetés (`REJECTED_AS_IRRELEVANT`)** :
  - `03a90042-cb9b-5b1e-91b0-2264a8c6e3fe` (**LINGUISTIC_FRAGMENT**, `LearnedLinguisticStructure`) — *Observed clause structure: en/is_a* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `04a0d733-4d3d-59a2-9dd4-499e646eec2a` (**PROOF_OR_EVIDENCE**, `evidence`) — *Preuve rattachée à l'assertion 47945304-f58* · Motif : `SUBJECT_MISMATCH_NOT_GRAMMAR_OR_VERIFICATION_STEP` (Méthode ou notion hors chaîne grammaire → proposition sémantique → vérification logique (ex. protocole d'états Continuum non grammatical).)
  - `04ec6414-369d-595c-91c5-06d034878f0e` (**LINGUISTIC_FRAGMENT**, `LearnedLinguisticStructure`) — *Observed clause structure: en/depends_on* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
- **Parcours canoniques réels** :
  - `1_SYNTAX_STRUCTURE` (Observed clause structure: en/give) → `2_SEMANTIC_PROPOSITION` (evolution — gives → rise to groups of organis) → `3_FORMAL_ASSERTION` (Assertion sur evolution) → `4_TRACEABLE_EVIDENCE` (Preuve rattachée à l'assertion e8c21c10-99d)
  - `1_SYNTAX_STRUCTURE` (Observed clause structure: en/is_a) → `2_SEMANTIC_PROPOSITION` (These — are → only two of many examples of pr) → `3_FORMAL_ASSERTION` (Assertion sur These) → `4_TRACEABLE_EVIDENCE` (Preuve rattachée à l'assertion a4302993-2db)

### Q08_REFORM_OSCILLATOR_RLC_EN — « How do damped harmonic oscillator variables map onto an RLC electrical circuit? »
- **Intention** : `MODEL_TRANSFER_EQUIVALENCE` · **Verdict** : `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING`
- **Qualifiés (`QUALIFIED_FOR_PREMISE`)** :
  - `v095-derived-oscillator-rlc-isomorphism` (**LAW_OR_EQUATION**, `derived_knowledge`) — *Damped Oscillator <-> RLC Structural Isomorphism* · Formule: `omega_mech=3.0, zeta_mech=0.1 <-> omega_rlc=3.0, zeta_rlc=0.1 (residual=0.0)` · Conditions: `mechanical_inertia_vs_inductance; viscous_damping_vs_ohmic_resistance`
  - `eaa7b984-3eae-575b-a391-09817acff60d` (**LAW_OR_EQUATION**, `derived_scientific_v068`) — *damped_oscillator_decrement: delta = 2*pi*zeta/sqrt(1-zeta^2)* · Formule: `delta = 2*pi*zeta/sqrt(1-zeta^2)` · Conditions: `linear_viscous_underdamped_single_dof_oscillator`
  - `afa865ad-baf5-57c4-8752-e19ace2c4622` (**METHOD_OR_OPERATOR**, `method`) — *Réciprocité* · Conditions: `La relation ou transformation inverse doit être définie dans le domaine.; La navigation inverse ne garantit pas la réversibilité.`
  - `v096-struct-conservation-invariance` (**COMPLETE_NOTION**, `derived_knowledge`) — *Conservation-Symmetry Invariance Structure* · Conditions: `continuous_differentiable_symmetry; no_external_nonconservative_forcing`
- **Rejetés (`REJECTED_AS_IRRELEVANT`)** :
  - `03a90042-cb9b-5b1e-91b0-2264a8c6e3fe` (**LINGUISTIC_FRAGMENT**, `LearnedLinguisticStructure`) — *Observed clause structure: en/is_a* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `03cb40ce-082c-55c1-aa75-f4b45733aa6c` (**COMPLETE_NOTION**, `concept`) — *a quasi - equilibrium state of the Small et al 19* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `04ec6414-369d-595c-91c5-06d034878f0e` (**LINGUISTIC_FRAGMENT**, `LearnedLinguisticStructure`) — *Observed clause structure: en/depends_on* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
- **Parcours canoniques réels** :
  - `Damped Oscillator <-> RLC Structural Isomorphism` —`STRUCTURE_PREMISE_BRIDGE_V096`→ `Conservation-Symmetry Invariance Structure`
  - `Conservation-Symmetry Invariance Structure` —`STRUCTURE_PREMISE_BRIDGE_V096`→ `Damped Oscillator <-> RLC Structural Isomorphism`
- **Lacunes détectées** :
  - `oscillator_rlc_explicit_symbolic_ode` (`PARTIAL_FORMALIZATION_IN_CANONICAL`) : Équations différentielles symboliques explicites m*x''+c*x'+k*x=0 <-> L*q''+R*q'+q/C=0 non stockées verbatim (paramètres canoniques omega/zeta, décrément logarithmique delta=2*pi*zeta/sqrt(1-zeta^2) et différences irréductibles présents).

### Q09_NOVEL_SNELL_REFRACTION_FR — « Quel est le rôle de la loi de Snell-Descartes dans la réfraction optique ? »
- **Intention** : `DISTINCTION_DEFINITION` · **Verdict** : `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING`
- **Qualifiés (`QUALIFIED_FOR_PREMISE`)** :
  - `e3b386a1-5a2e-5751-b8fc-9b129fd80f65` (**LAW_OR_EQUATION**, `derived_scientific_v064`) — *snell_refraction: theta2 = arcsin((n1/n2)*sin(theta1))* · Formule: `theta2 = arcsin((n1/n2)*sin(theta1))` · Conditions: `homogeneous_isotropic_linear_dielectrics; planar_interface`
  - `9a71b600-2056-5007-8193-a1b48571a625` (**LAW_OR_EQUATION**, `scientific_model`) — *Maxwell Equations & Electromagnetic Wave Unification* · Conditions: `Displacement current completes Ampere's law`
  - `v107-phys-maxwell-electromagnetism` (**COMPLETE_NOTION**, `historical_event`) — *Maxwell Equations & Unification of Electromagnetism and Light*
  - `0d1e633a-9faa-53f7-817e-18a51afb22fd` (**COMPLETE_NOTION**, `knowledge`) — *Progressive source representation*
- **Rejetés (`REJECTED_AS_IRRELEVANT`)** :
  - `0500d163-8ad4-5fa3-a256-1d5115c36296` (**LINGUISTIC_FRAGMENT**, `linguistic_frame`) — *Parsed clause: wavelength [source: https://physics.nist.gov/cuu/Constants/Table/allascii.t* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `0d4674be-d9c6-5c22-9e34-465e6d3dbbf0` (**LINGUISTIC_FRAGMENT**, `linguistic_frame`) — *Parsed clause: modify [source: SI Units | NIST Lock]* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `0e0b8865-caa1-589c-9285-de4420407e95` (**LINGUISTIC_FRAGMENT**, `entity`) — *Sarawak Energy Berhad* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)

### Q10_NOVEL_QUANTUM_TRANSISTOR_FR — « Comment la mécanique quantique mène-t-elle au transistor semi-conducteur ? »
- **Intention** : `PIPELINE_TRANSFORMATION` · **Verdict** : `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING`
- **Qualifiés (`QUALIFIED_FOR_PREMISE`)** :
  - `v106-sys-semiconductor-vlsi` (**COMPLETE_NOTION**, `historical_event`) — *Semiconductor Lithography, VLSI Scaling & Compute Hardware*
  - `v106-geo-semiconductor-chokepoints` (**COMPLETE_NOTION**, `geopolitical_problem`) — *Semiconductor Supply-Chain Concentration & Lithography Chokepoints*
  - `v107-tech-transistor-ic` (**COMPLETE_NOTION**, `historical_event`) — *Point-Contact Transistor & Monolithic Integrated Circuit*
  - `cdbeac76-ad1c-523f-8aef-7ccf713f4285` (**COMPLETE_NOTION**, `concept`) — *We designate this as 1 s 1 , where the superscripted 1*
- **Rejetés (`REJECTED_AS_IRRELEVANT`)** :
  - `0941c68b-a1c5-56f7-b825-f9aafef8a901` (**LINGUISTIC_FRAGMENT**, `entity`) — *Electron* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `0ab7038a-3dac-523e-9cbb-fb795f92decc` (**COMPLETE_NOTION**, `exploration_dimension`) — *Méthode* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `0b106d72-2f59-5e60-890f-d10e5d5cf44e` (**LINGUISTIC_FRAGMENT**, `linguistic_frame`) — *Parsed clause: limit [source: A Guide to the NIST Chemistry WebBook]* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
- **Parcours canoniques réels** :
  - `Semiconductor Lithography, VLSI Scaling & Compute Hardware` —`SYSTEMIC_INTERDEPENDENCE_V106`→ `Semiconductor Supply-Chain Concentration & Lithography Chokepoints`
  - `Semiconductor Lithography, VLSI Scaling & Compute Hardware` —`DISCOVERY_INTERDEPENDENCE_V107`→ `Point-Contact Transistor & Monolithic Integrated Circuit`

### Q11_COUNTEREX_CONTINUUM_FR — « Qu'est-ce que le protocole Continuum de succession d'états ? »
- **Intention** : `DISTINCTION_DEFINITION` · **Verdict** : `QUALIFIED_PREMISES_READY_FOR_CONSUMER_REASONING`
- **Qualifiés (`QUALIFIED_FOR_PREMISE`)** :
  - `4bcd8dd5-6fff-5185-b341-4db9cda01454` (**METHOD_OR_OPERATOR**, `method`) — *Continuum — protocole de succession d’états* · Conditions: `La carte historique distingue le protocole complet de prototypes réduits.; Le document source original du protocole n’est pas inclus dans l’archive; description secondaire seulement.`
  - `7dbb0782-7a7b-55ed-a05a-90d8a8865093` (**METHOD_OR_OPERATOR**, `method`) — *Anti-Ouroboros — extension transversale UWG* · Conditions: `Diagnostic contextuel; critères de progression propres au domaine.; Conception d’extension, non un protocole transversal historiquement validé.`
- **Rejetés (`REJECTED_AS_IRRELEVANT`)** :
  - `0b74342f-02c6-55e1-b38b-10276c18978a` (**COMPLETE_NOTION**, `concept`) — *the sacred idol or image of the temple ’s deity* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `13d1c66a-1cd4-59d5-9946-0db468f1a498` (**LINGUISTIC_FRAGMENT**, `linguistic_frame`) — *Recovered grammar frame: fr [source: Food Web Topology in High Mountain Lakes | PLOS One]* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `18e05135-c068-5d0c-ba09-30ae93f674e1` (**LINGUISTIC_FRAGMENT**, `entity`) — *Gibbs* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)

### Q12_INSUFFICIENT_SUPERCOND_FR — « Pourquoi la supraconductivité à température ambiante fonctionne-t-elle ? »
- **Intention** : `WHY_MECHANISM` · **Verdict** : `INSUFFICIENT_NO_GROUNDING_IN_PATRIMONY`
- **Rejetés (`REJECTED_AS_IRRELEVANT`)** :
  - `0500d163-8ad4-5fa3-a256-1d5115c36296` (**LINGUISTIC_FRAGMENT**, `linguistic_frame`) — *Parsed clause: wavelength [source: https://physics.nist.gov/cuu/Constants/Table/allascii.t* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `056df68d-f3e2-41db-b3d9-af4c02d657a4` (**COMPLETE_NOTION**, `entity`) — *The International Treaty of the Meter* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
  - `0ab7038a-3dac-523e-9cbb-fb795f92decc` (**COMPLETE_NOTION**, `exploration_dimension`) — *Méthode* · Motif : `METADATA_OR_EMPTY_FRAGMENT` (Jeton de métadonnée, pronom isolé ou fiche sans contenu substantiel exploitable.)
- **Lacunes détectées** :
  - `room_temp_superconductivity` (`MISSING_IN_CANONICAL_PATRIMONY`) : Mécanisme physique de la supraconductivité à température ambiante
