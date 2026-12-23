# UWG V1.29 — Moteur générique de transformations et étendage cognitif

- **Statut global** : `OK` (7/7 cas inédits hors V1.28 validés en aveugle)
- **Base canonique intacte** : `3,494,367,232` octets (`canonical_db_mutated = false`, `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`)
- **Séparation stricte d'attribution** : `NATIVE_BRODY_EXECUTION = 7/7` (dont auto-sélection native exécutée = `5/7`, `USED_IN_REASONING` attesté = `7/7`) vs `UWG_GENERIC_ENGINE_EXECUTION = 7/7`

## 1. Compilateur générique & Audit du patrimoine (193 prêtes + 2 928 conditionnées + 2 279 extraites)

- **Contrats exécutables compilés (`ExecutableRelationContractV129`)** : **20** sur **18 domaines** (tous vérifiés 20/20 en aller-retour symbolique `sympy.solve` + `COG-RECIPROCAL-OUROBOROS` + Pint).
  - Par classe de validité : `{"STATIC_LAW": 9, "DYNAMIC_MODEL": 6, "ALGEBRAIC_PROPERTY": 4, "ANALOGY_NON_CAUSAL": 1}`
- **Chaînes composables multi-arbres vérifiées Pint** : **6** (dont **6** inter-arbres : ex. `Helmholtz -> Wavelength -> Wavenumber`, `Celsius->Kelvin + Moles -> Ideal Gas`, `Density -> Specific Volume`).
- **Audit honnête des 193 relations `EXECUTABLE_TRANSFORMATION_READY`** :
  - `COMPILED_EXECUTABLE` : **17**
  - `LOCKED_NEEDS_UNITS_AND_TARGET_BINDING` : **15** (parseables SymPy mais cible=`source` et unités absentes)
  - `LOCKED_COMPOSITE_OR_QUALITATIVE_MODEL` : **4**
  - `LOCKED_UNPARSEABLE_EXPRESSION` : **157** (OCR, LaTeX, constantes numériques, égalités chaînées)
- **Approfondissement par lots des 2928 relations `STRUCTURAL_CONDITIONED`** :
  - `LINKED_TO_EXECUTABLE_CONTRACT` : **2**
  - `ACTIVE_GUARDRAIL_CONDITION` (exclusions de régime / contradictions) : **199**
  - `LOCKED_QUALITATIVE_CONDITION` : **2727**
- **Exploration des 2279 connaissances substantielles extraites (V1.28)** : `841` formules verrouillées (unités manquantes/OCR), zéro promotion artificielle.

## 2. Qualification en aveugle sur 7 cas inédits hors familles V1.28

| Cas | Domaine | Statut UWG V1.29 | Résultat | Réciprocité | Brody SANS→AVEC UWG | Auto-sél. Brody | Verdict |
|---|---|---|---|---|---|---|---|
| `G1_BIOCHEMISTRY_MICHAELIS_MENTEN_UNITS` | Biochemistry (Enzyme Kinetics — non-SI mmol/(L*s) & mmol/L) | `EXECUTED_VALID` | `0.015 mol/(L*s)` | OUI | `INSUFFICIENT_EVIDENCE` → `SUCCESS` | `1/2` | **PASS** |
| `G2_ACOUSTICS_3HOP_COMPOSITION_UNITS` | Acoustics -> Wave Physics (3-hop automatic composition T11/T12/T26 -> T21) | `COMPOSED_CHAIN_EXECUTED_VALID` | `3.16227766 rad/m` | OUI | `INSUFFICIENT_EVIDENCE` → `SUCCESS` | `1/2` | **PASS** |
| `G3_CHEMISTRY_THERMO_3HOP_COMPOSITION_UNITS` | Metrology + Chemistry + Thermodynamics (3-hop DAG composition) | `COMPOSED_CHAIN_EXECUTED_VALID` | `99158.281182268 Pa` | OUI | `INSUFFICIENT_EVIDENCE` → `SUCCESS` | `1/2` | **PASS** |
| `G4_BAROMETRY_MISSING_PARAM_ABSTENTION` | Atmospheric Physics (Missing H_scale -> zero silent defaults abstention) | `ABSTAIN_MISSING_PARAMETERS` | `—` | N/A | `INSUFFICIENT_EVIDENCE` → `INSUFFICIENT_EVIDENCE` | `0/2` | **PASS** |
| `G5A_FEEDBACK_ALGEBRAIC_NOT_DYNAMIC_STABILITY` | Control / Algebraic Property (1+G*H > 0 MUST NOT claim dynamic stability) | `EXECUTED_VALID` | `1.2 dimensionless` | OUI | `INSUFFICIENT_EVIDENCE` → `SUCCESS` | `1/2` | **PASS** |
| `G5B_SPECTROSCOPY_COUNTEREXAMPLE_REJECTION` | Spectroscopy (Beer-Lambert turbid scattering + negative conc counter-example) | `REJECTED_BOUND_OR_INVARIANT_VIOLATION` | `—` | N/A | `INSUFFICIENT_EVIDENCE` → `CONTRADICTION_PRESERVED` | `0/4` | **PASS** |
| `G6_SESSION_MEMORY_PROPAGATION_AND_GMS_SHIFT` | Multi-Turn Session Memory + GMS 21D Transition (Ideal Gas Turn 1 -> Turn 2) | `EXECUTED_VALID` | `124716.93927 Pa` | OUI | `INSUFFICIENT_EVIDENCE` → `SUCCESS` | `1/2` | **PASS** |
