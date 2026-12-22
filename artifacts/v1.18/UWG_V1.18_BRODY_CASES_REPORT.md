# UWG V1.18 — Contrat de Lecture Typé & Cas de Recherche pour Brody

- **Date** : `2026-12-22T18:44:55.206365+00:00` · **Mode** : strictement lecture seule (`brody_modified_from_uwg=false`, `FREEZE=HOLD`, `KX108=UNCHANGED`)
- **Distinction explicite** : chaque connaissance retournée porte `usage_status` ∈ `{USED_IN_REASONING, RETRIEVED_ONLY}` + `conditions` + `relations` + `provenance`.

## 1. Les 8 Piliers Tree34 pour Brody

| Pilier Brody | Disciplines Tree34 | Objets distincts accessibles | Finalité |
|---|---|---:|---|
| **sens** (Sens & Sémantique) | `T04, T04.1, T04.1.1, T04.2` | 15,962 | Identifier la signification, les rôles sémantiques, les propositions et l'interprétation contextuelle. |
| **grammaire** (Grammaire, Syntaxe & Langages formels) | `T10, T10.1, T10.1.1, T10.1.2, T10.2` | 56,553 | Décomposer la structure syntaxique, les cadres grammaticaux, la morphologie et les notations symboliques. |
| **logique** (Logique, Inférence & Épistémologie) | `T06.1, T08.2, T14.1, T14.1.1, T14.1.2` | 981 | Contrôler la cohérence, les inférences, la non-contradiction et la frontière hypothèse/preuve. |
| **physique** (Physique, Optique, Matière & Atmosphère) | `T11.1, T11.1.1, T11.1.2, T11.1.3, T11.1.4, T11.1.5, T11.5.2` | 19,686 | Mobiliser les lois physiques, l'optique, l'électromagnétisme, la mécanique, la thermodynamique et l'atmosphère. |
| **mathematiques** (Mathématiques, Structures & Modèles) | `T11.2, T11.2.1, T11.2.2, T11.2.3, T11.2.4` | 5,638 | Formaliser les équations, systèmes dynamiques, algèbre, théorie des graphes et calcul formel. |
| **memoire** (Mémoire canonique & Représentations persistantes) | `T24, T24.1, T24.2` | 32,460 | Retrouver les souvenirs vérifiés, payloads canoniques et structures ARS/ARD/Fractales/Continuum. |
| **preuves** (Preuves, Provenance & Anti-Ouroboros) | `T27, T27.1, T27.2, T08.1` | 34,871 | Distinguer hypothèse candidate et preuve vérifiable, tracer la provenance et bloquer les échos circulaires. |
| **transformations** (Transformations, Opérateurs & Isomorphismes) | `T22, T22.1, T22.2, T26.1` | 8,614 | Appliquer des transformations valides entre représentations, modèles et domaines sous conditions explicites. |

## 2. Cas de Recherche Brody Exécutés sur Données Canoniques Réelles

### CASE_BRODY_01_BLUE_SKY — Pourquoi le ciel est-il bleu ?
- **Question** : « Pourquoi le ciel est-il bleu ? »
- **Piliers mobilisés** : `physique, sens, preuves`
- **Verdict de suffisance** : `PARTIAL_INSUFFICIENT_GAP_DETECTED` → Action Brody : `ABSTAIN_FROM_COMPLETE_CLAIM_AND_REPORT_EXACT_MISSING_PREMISES`
- **Séparation Retrouvé / Utilisé** : `94` candidats retrouvés → **4 `USED_IN_REASONING`** · **5 `RETRIEVED_ONLY`** · **1 lacune(s) détectée(s)**

**Connaissances effectivement utilisées dans le raisonnement (`USED_IN_REASONING`)** :
- `[STEP_01]` `56e65794-da4b-538a-8498-ea9a7173065b` (**knowledge**, `HYPOTHESIS_OR_CANDIDATE`) — *Mathematical expression in Variation of atmospheric pressure with height* · Conditions : `NONE_DECLARED_IN_CANONICAL` · Relations : `9` · Justification : Mobilisé pour l'étape STEP_01 (P_ATMOSPHERE_MEDIUM) : Existence d'une atmosphère gazeuse terrestre (pression, densité moléculaire, couches atmosphériques).
- `[STEP_01]` `583af28f-2428-5d39-97b8-acc80518862e` (**knowledge**, `HYPOTHESIS_OR_CANDIDATE`) — *law of thermodynamics describes the atmosphere to a* · Conditions : `NONE_DECLARED_IN_CANONICAL` · Relations : `9` · Justification : Mobilisé pour l'étape STEP_01 (P_ATMOSPHERE_MEDIUM) : Existence d'une atmosphère gazeuse terrestre (pression, densité moléculaire, couches atmosphériques).
- `[STEP_02]` `51dfbcd7-4ea5-5720-9a63-592627cf27e8` (**concept**, `CONCEPT_OR_PROPOSITION`) — *the first satellite - based millimeter - wavelength cloud radar an instrument that is 1000 times more sensitive than existing weather radars* · Conditions : `NONE_DECLARED_IN_CANONICAL` · Relations : `2` · Justification : Mobilisé pour l'étape STEP_02 (P_OPTICAL_SPECTRUM_WAVELENGTH) : Propriétés ondulatoires de la lumière visible (longueur d'onde, spectre électromagnétique, optique, réfraction).
- `[STEP_02]` `00e7fc01-8c10-5c76-b180-39f991f9a875` (**concept**, `HYPOTHESIS_OR_CANDIDATE`) — *timestamp* · Conditions : `NONE_DECLARED_IN_CANONICAL` · Relations : `2` · Justification : Mobilisé pour l'étape STEP_02 (P_OPTICAL_SPECTRUM_WAVELENGTH) : Propriétés ondulatoires de la lumière visible (longueur d'onde, spectre électromagnétique, optique, réfraction).

**Connaissances retrouvées mais NON utilisées dans le raisonnement (`RETRIEVED_ONLY`)** :
- `0b4745cb-3535-5f56-9e25-09b1eabfffa8` (**LearnedLinguisticStructure**) — *Dependency template fr:ROOT:VERB|advcl:VERB|advmod:ADV|advmod:VERB|amod:X|conj:VERB|dep:X|nsubj:X|obl:mod:NOUN|obl:mod:NUM|xcomp:ADJ* · Motif d'exclusion : `RETRIEVED_SURFACE_OR_PERIPHERAL_NOT_SELECTED_FOR_REASONING_CHAIN (source=CANONICAL_FTS5)`
- `0b539abc-215b-5767-b2c3-3c732b46dd99` (**LearnedLinguisticStructure**) — *Dependency template fr:acl:VERB* · Motif d'exclusion : `RETRIEVED_SURFACE_OR_PERIPHERAL_NOT_SELECTED_FOR_REASONING_CHAIN (source=CANONICAL_FTS5)`
- `0efb7dcb-8bf5-5448-bb55-d081b32a7d27` (**linguistic_frame**) — *Parsed clause: differer* · Motif d'exclusion : `LEXICAL_OR_GRAMMAR_SURFACE_MATCH_WITHOUT_EXPLANATORY_MECHANISM (source=CANONICAL_FTS5)`

**Lacunes détectées dans le patrimoine canonique (zéro hallucination)** :
- `[STEP_03]` `P_RAYLEIGH_SCATTERING_LAW` — Loi physique de diffusion élastique de Rayleigh (intensité diffusée proportionnelle à 1/lambda^4 favorisant les courtes longueurs d'onde bleues). (`gap_status=MISSING_IN_CANONICAL_PATRIMONY`, `canonical_fts_hits=0`)

### CASE_BRODY_02_HYPOTHESIS_VS_PROOF — Distinction opératoire entre hypothèse et preuve
- **Question** : « Quelle est la distinction entre une hypothèse et une preuve ? »
- **Piliers mobilisés** : `logique, preuves, sens, memoire`
- **Verdict de suffisance** : `SUFFICIENT_FOR_GROUNDED_REASONING` → Action Brody : `EXECUTE_GROUNDED_REASONING_WITH_PROVENANCE`
- **Séparation Retrouvé / Utilisé** : `85` candidats retrouvés → **6 `USED_IN_REASONING`** · **5 `RETRIEVED_ONLY`** · **0 lacune(s) détectée(s)**

**Connaissances effectivement utilisées dans le raisonnement (`USED_IN_REASONING`)** :
- `[STEP_01]` `0b7dbbeb-3afc-5aa4-bf75-c4a1bf753454` (**semantic_knowledge_candidate**, `HYPOTHESIS_OR_CANDIDATE`) — *We is also named this phenomenon genetic drift* · Conditions : `NONE_DECLARED_IN_CANONICAL` · Relations : `0` · Justification : Mobilisé pour l'étape STEP_01 (P_HYPOTHESIS_STATUS) : Définition opératoire d'une hypothèse / connaissance candidate (non encore définitivement établie, révisable).
- `[STEP_01]` `3cc9cf92-4682-58d9-bee0-24856fbffaf5` (**semantic_knowledge_candidate**, `HYPOTHESIS_OR_CANDIDATE`) — *We is also named this phenomenon genetic drift* · Conditions : `NONE_DECLARED_IN_CANONICAL` · Relations : `0` · Justification : Mobilisé pour l'étape STEP_01 (P_HYPOTHESIS_STATUS) : Définition opératoire d'une hypothèse / connaissance candidate (non encore définitivement établie, révisable).
- `[STEP_02]` `4a926c0c-042c-5176-ace8-2d9365dd4416` (**evidence**, `EMPIRICAL_EVIDENCE_OR_PROOF`) — *4a926c0c-042c-5176-ace8-2d9365dd4416* · Conditions : `NONE_DECLARED_IN_CANONICAL` · Relations : `0` · Justification : Mobilisé pour l'étape STEP_02 (P_EMPIRICAL_PROOF_EVIDENCE) : Preuve empirique ou formelle traçable, rattachée à une assertion et soumise à des conditions de validité.
- `[STEP_02]` `56067eeb-08ee-5502-961a-9a69503dba32` (**evidence**, `EMPIRICAL_EVIDENCE_OR_PROOF`) — *56067eeb-08ee-5502-961a-9a69503dba32* · Conditions : `NONE_DECLARED_IN_CANONICAL` · Relations : `0` · Justification : Mobilisé pour l'étape STEP_02 (P_EMPIRICAL_PROOF_EVIDENCE) : Preuve empirique ou formelle traçable, rattachée à une assertion et soumise à des conditions de validité.
- `[STEP_03]` `6afe3fd2-8a0e-5307-a7f7-3ffcfd4a2d4d` (**method**, `HYPOTHESIS_OR_CANDIDATE`) — *Anti-Ouroboros V1 — contrôle mathématique des dépendances* · Conditions : `La portée originale reste celle de la preuve mathématique.` · Relations : `8` · Justification : Mobilisé pour l'étape STEP_03 (P_INDEPENDENCE_ANTI_OUROBOROS) : Critère d'indépendance des sources et garde-fou Anti-Ouroboros empêchant une auto-corroboration circulaire.
- `[STEP_03]` `7dbb0782-7a7b-55ed-a05a-90d8a8865093` (**method**, `HYPOTHESIS_OR_CANDIDATE`) — *Anti-Ouroboros — extension transversale UWG* · Conditions : `Diagnostic contextuel; critères de progression propres au domaine.` · Relations : `6` · Justification : Mobilisé pour l'étape STEP_03 (P_INDEPENDENCE_ANTI_OUROBOROS) : Critère d'indépendance des sources et garde-fou Anti-Ouroboros empêchant une auto-corroboration circulaire.

**Connaissances retrouvées mais NON utilisées dans le raisonnement (`RETRIEVED_ONLY`)** :
- `0d170390-60e0-5a5f-9540-9b9c22b8e636` (**method**) — *Inférence fractale* · Motif d'exclusion : `RETRIEVED_SURFACE_OR_PERIPHERAL_NOT_SELECTED_FOR_REASONING_CHAIN (source=CANONICAL_FTS5)`
- `0e4cfb89-4692-5fb7-8ac4-5f62212aa5fd` (**method**) — *Fil cognitif multibranche / carte mentale holographique* · Motif d'exclusion : `RETRIEVED_SURFACE_OR_PERIPHERAL_NOT_SELECTED_FOR_REASONING_CHAIN (source=CANONICAL_FTS5)`
- `18237d43-e420-54e2-9ec9-fef6538136c1` (**doctrine_source_reference**) — *CARTE_METHODES_DOMAINES_HISTORIQUES_2025_FEV2026.md* · Motif d'exclusion : `RETRIEVED_SURFACE_OR_PERIPHERAL_NOT_SELECTED_FOR_REASONING_CHAIN (source=CANONICAL_FTS5)`

### CASE_BRODY_03_GRAMMAR_TO_LOGIC_MEANING — Passage grammaire -> sens -> logique -> preuve
- **Question** : « Comment passer d'une structure grammaticale à une proposition logique vérifiable ? »
- **Piliers mobilisés** : `grammaire, sens, logique, preuves`
- **Verdict de suffisance** : `SUFFICIENT_FOR_GROUNDED_REASONING` → Action Brody : `EXECUTE_GROUNDED_REASONING_WITH_PROVENANCE`
- **Séparation Retrouvé / Utilisé** : `96` candidats retrouvés → **6 `USED_IN_REASONING`** · **5 `RETRIEVED_ONLY`** · **0 lacune(s) détectée(s)**

**Connaissances effectivement utilisées dans le raisonnement (`USED_IN_REASONING`)** :
- `[STEP_01]` `4bcd8dd5-6fff-5185-b341-4db9cda01454` (**method**, `HYPOTHESIS_OR_CANDIDATE`) — *Continuum — protocole de succession d’états* · Conditions : `La carte historique distingue le protocole complet de prototypes réduits.` · Relations : `6` · Justification : Mobilisé pour l'étape STEP_01 (P_GRAMMAR_STRUCTURE) : Cadre linguistique ou structure syntaxique extraite du langage naturel.
- `[STEP_01]` `6afe3fd2-8a0e-5307-a7f7-3ffcfd4a2d4d` (**method**, `HYPOTHESIS_OR_CANDIDATE`) — *Anti-Ouroboros V1 — contrôle mathématique des dépendances* · Conditions : `La portée originale reste celle de la preuve mathématique.` · Relations : `8` · Justification : Mobilisé pour l'étape STEP_01 (P_GRAMMAR_STRUCTURE) : Cadre linguistique ou structure syntaxique extraite du langage naturel.
- `[STEP_02]` `00050370-a7cd-5fdf-a459-215473e69fcc` (**semantic_proposition**, `CONCEPT_OR_PROPOSITION`) — *00050370-a7cd-5fdf-a459-215473e69fcc* · Conditions : `NONE_DECLARED_IN_CANONICAL` · Relations : `5` · Justification : Mobilisé pour l'étape STEP_02 (P_SEMANTIC_PROPOSITION) : Proposition de sens explicite reliant concepts et prédicats.
- `[STEP_02]` `000a4857-0d18-5d4d-a4a8-6b6086bcd109` (**semantic_proposition**, `CONCEPT_OR_PROPOSITION`) — *000a4857-0d18-5d4d-a4a8-6b6086bcd109* · Conditions : `NONE_DECLARED_IN_CANONICAL` · Relations : `12` · Justification : Mobilisé pour l'étape STEP_02 (P_SEMANTIC_PROPOSITION) : Proposition de sens explicite reliant concepts et prédicats.
- `[STEP_03]` `7dbb0782-7a7b-55ed-a05a-90d8a8865093` (**method**, `HYPOTHESIS_OR_CANDIDATE`) — *Anti-Ouroboros — extension transversale UWG* · Conditions : `Diagnostic contextuel; critères de progression propres au domaine.` · Relations : `6` · Justification : Mobilisé pour l'étape STEP_03 (P_LOGICAL_EQUIVALENCE_VERIFICATION) : Règle logique ou méthode de vérification préservant la validité sous conditions.
- `[STEP_03]` `06ac755d-eb57-561b-a078-174cff18ef2f` (**method**, `HYPOTHESIS_OR_CANDIDATE`) — *Method candidate (first) at sentence:2* · Conditions : `Consult source at sentence:2 before reuse.` · Relations : `8` · Justification : Mobilisé pour l'étape STEP_03 (P_LOGICAL_EQUIVALENCE_VERIFICATION) : Règle logique ou méthode de vérification préservant la validité sous conditions.

**Connaissances retrouvées mais NON utilisées dans le raisonnement (`RETRIEVED_ONLY`)** :
- `0ab7038a-3dac-523e-9cbb-fb795f92decc` (**exploration_dimension**) — *Méthode* · Motif d'exclusion : `RETRIEVED_SURFACE_OR_PERIPHERAL_NOT_SELECTED_FOR_REASONING_CHAIN (source=CANONICAL_FTS5)`
- `0d170390-60e0-5a5f-9540-9b9c22b8e636` (**method**) — *Inférence fractale* · Motif d'exclusion : `RETRIEVED_SURFACE_OR_PERIPHERAL_NOT_SELECTED_FOR_REASONING_CHAIN (source=CANONICAL_FTS5)`
- `0e4cfb89-4692-5fb7-8ac4-5f62212aa5fd` (**method**) — *Fil cognitif multibranche / carte mentale holographique* · Motif d'exclusion : `RETRIEVED_SURFACE_OR_PERIPHERAL_NOT_SELECTED_FOR_REASONING_CHAIN (source=CANONICAL_FTS5)`

### CASE_BRODY_04_PHYSICS_MATH_TRANSFORMATION — Transfert structurel oscillateur mécanique -> circuit électrique RLC
- **Question** : « Comment transférer le modèle mathématique d'un oscillateur mécanique vers un circuit électrique RLC ? »
- **Piliers mobilisés** : `physique, mathematiques, transformations, memoire`
- **Verdict de suffisance** : `SUFFICIENT_FOR_GROUNDED_REASONING` → Action Brody : `EXECUTE_GROUNDED_REASONING_WITH_PROVENANCE`
- **Séparation Retrouvé / Utilisé** : `89` candidats retrouvés → **6 `USED_IN_REASONING`** · **5 `RETRIEVED_ONLY`** · **0 lacune(s) détectée(s)**

**Connaissances effectivement utilisées dans le raisonnement (`USED_IN_REASONING`)** :
- `[STEP_01]` `v095-derived-oscillator-rlc-isomorphism` (**derived_knowledge**, `CONCEPT_OR_PROPOSITION`) — *Damped Oscillator <-> RLC Structural Isomorphism* · Conditions : `NONE_DECLARED_IN_CANONICAL` · Relations : `5` · Justification : Mobilisé pour l'étape STEP_01 (P_OSCILLATOR_MODEL) : Modèle d'oscillateur harmonique ou amorti en physique / dynamique.
- `[STEP_01]` `5e662cc8-40ef-5fcb-b395-e9bfb2f94387` (**concept**, `CONCEPT_OR_PROPOSITION`) — *Harmonic Series* · Conditions : `NONE_DECLARED_IN_CANONICAL` · Relations : `1` · Justification : Mobilisé pour l'étape STEP_01 (P_OSCILLATOR_MODEL) : Modèle d'oscillateur harmonique ou amorti en physique / dynamique.
- `[STEP_02]` `afa865ad-baf5-57c4-8752-e19ace2c4622` (**method**, `HYPOTHESIS_OR_CANDIDATE`) — *Réciprocité* · Conditions : `La relation ou transformation inverse doit être définie dans le domaine.` · Relations : `10` · Justification : Mobilisé pour l'étape STEP_02 (P_TRANSFORMATION_EQUIVALENCE) : Opérateur ou méthode de transformation préservant l'équivalence algébrique ou structurelle sous conditions.
- `[STEP_02]` `766b32d6-5930-5604-86c2-3499e37fdea0` (**method**, `HYPOTHESIS_OR_CANDIDATE`) — *Balance exponentielle* · Conditions : `Chaque transformation algébrique doit préserver l’équivalence sous ses conditions.` · Relations : `12` · Justification : Mobilisé pour l'étape STEP_02 (P_TRANSFORMATION_EQUIVALENCE) : Opérateur ou méthode de transformation préservant l'équivalence algébrique ou structurelle sous conditions.
- `[STEP_03]` `7ff571b1-cba0-5af2-9fa7-a1e5dbb8a6d4` (**derived_knowledge**, `CONCEPT_OR_PROPOSITION`) — *V0.97 Generic Query Receipt: oscillator rlc diffusion isomorphism* · Conditions : `NONE_DECLARED_IN_CANONICAL` · Relations : `0` · Justification : Mobilisé pour l'étape STEP_03 (P_RLC_TARGET_ANALOGY) : Domaine cible électrique RLC partageant la même forme différentielle.
- `[STEP_03]` `v096-struct-conservation-invariance` (**derived_knowledge**, `CONCEPT_OR_PROPOSITION`) — *Conservation-Symmetry Invariance Structure* · Conditions : `continuous_differentiable_symmetry; no_external_nonconservative_forcing` · Relations : `12` · Justification : Mobilisé pour l'étape STEP_03 (P_RLC_TARGET_ANALOGY) : Domaine cible électrique RLC partageant la même forme différentielle.

**Connaissances retrouvées mais NON utilisées dans le raisonnement (`RETRIEVED_ONLY`)** :
- `03d3160d-8e46-5c93-a0c7-e4c10a6560f9` (**dynamic_path_candidate**) — *DISTINCT_METHOD_RECORD → HISTORICAL_DEVELOPMENT_REPORTED* · Motif d'exclusion : `EXECUTION_TRACE_OR_META_WRAPPER_EXCLUDED_FROM_PREMISES (kind=dynamic_path_candidate, source=CANONICAL_FTS5)`
- `0b31b2c1-afd7-4068-a412-590e37ac8727` (**exploration_path**) — *cross_domain exploration of symmetry transformation invariance automorphism mathematics* · Motif d'exclusion : `EXECUTION_TRACE_OR_META_WRAPPER_EXCLUDED_FROM_PREMISES (kind=exploration_path, source=CANONICAL_FTS5)`
- `1bfd6ef6-0d36-4e68-9f24-6f35cd2c789b` (**exploration_step**) — *1bfd6ef6-0d36-4e68-9f24-6f35cd2c789b* · Motif d'exclusion : `EXECUTION_TRACE_OR_META_WRAPPER_EXCLUDED_FROM_PREMISES (kind=exploration_step, source=CANONICAL_FTS5)`
