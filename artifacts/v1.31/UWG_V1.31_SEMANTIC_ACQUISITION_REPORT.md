# UWG V1.31 — Acquisition automatique des unités, du sens et des conditions

- **Statut global** : `OK` (6/6 tests sémantiques en aveugle validés : variables signées négatives, désambiguïsation multi-sens, unités incompatibles, conditions manquantes L2, récusation d'analogie abusive)
- **Base canonique intacte** : `3,494,367,232` octets (`canonical_db_mutated = false`, `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`)
- **Séparation stricte d'attribution** : `NATIVE_BRODY_EXECUTION = 6/6` (auto-sélection exécutée = `3/6`, `USED_IN_REASONING` = `6/6`) vs `UWG_GENERIC_ENGINE_EXECUTION = 6/6`

## 1. Inventaire par cause des 2 029 clauses verrouillées V1.30 (2 048 non-opérationnelles)

- **EXPRESSION** : **764** (`{"LOCK_SYMPY_PARSE_FAILED:SyntaxError": 254, "LOCK_CALCULUS_OPERATOR_REQUIRES_ODE_SOLVER": 49, "LOCK_NON_EQUALITY_OR_ASYMPTOTIC_RELATION": 8, "LOCK_PROSE_NOT_SYMBOLIC_EXPRESSION": 52, "LOCK_SYMPY_PARSE_FAILED:TokenError": 60, "LOCK_NUMERIC_CONSTANT_OR_MEASUREMENT": 19, "LOCK_SYMPY_PARSE_FAILED:ValueError": 23, "LOCK_CODE_OR_DOCTEST_NOT_LAW": 79, "LOCK_SYMPY_PARSE_FAILED:TypeError": 214, "LOCK_MISSING_UNITS_AND_DOMAIN_CONTEXT": 1, "LOCK_NO_EXPLICIT_EQUALS": 5}`)
- **UNITE** : **366** (`{"LOCK_MISSING_UNITS_AND_DOMAIN_CONTEXT": 366}`)
- **SYMBOLE_AMBIGU** : **214** (`{"LOCK_AMBIGUOUS_OCR_DROPPED_OPERATOR": 8, "LOCK_MISSING_UNITS_AND_DOMAIN_CONTEXT": 206}`)
- **VARIABLE_CIBLE** : **690** (`{"LOCK_NON_SYMBOLIC_OR_COMPOUND_LHS": 141, "LOCK_SELF_REFERENTIAL_OR_EMPTY_VARS": 318, "LOCK_NO_FREE_INPUT_VARIABLES": 231}`)
- **CONDITIONS** : **2** (`{"LOCK_MISSING_UNITS_AND_DOMAIN_CONTEXT": 2}`)
- **PROVENANCE** : **1** (`{"LOCK_MISSING_UNITS_AND_DOMAIN_CONTEXT": 1}`)
- **INCOMPATIBILITE** : **11** (`{"LOCK_DIMENSIONAL_INCONSISTENCY": 11}`)

## 2. Lexique sémantique & dimensionnel multi-sens + 4 niveaux de maturité (L1 → L4)

- **Sens extraits automatiquement** : **159** (`155` Passe A + `4` Passe B) sur **107** symboles distincts
- **Symboles multi-sens préservés sans fusion globale** : **12** (dont **8** désambiguïsés dans des lois L4 : `F, P, Q, S, n, sigma, t, v`)
- **Sens signés (`SIGNED_REAL`, zéro borne `>0` artificielle)** : **31**
- **Répartition stricte L1 / L2 / L3 / L4** : `L1_RECONSTRUCTED_ONLY = 1786`, `L2_DIMENSIONALLY_CONSISTENT_ONLY = 54` (non promus faute de conditions physiques !), `L3_SCIENTIFICALLY_SPECIFIED = 0`, `L4_EXECUTED_OPERATIONAL = 211`
- **Nouveaux contrats opérationnels L4 V1.31** : **+14** (dont **9** avec variables signées `SIGNED_REAL`, total opérationnel combiné = **50**)
- **Chaînes multi-arbres valides** : **158** (dont **104** mobilisant les lois V1.31) · **Analogies abusives récusées** : **3** (couple `N·m` ≠ énergie `J`, Poiseuille laminaire ≠ turbulent)

## 3. Qualification en aveugle V1.31 (6 cas : variables signées, désambiguïsation, L2, récusation)

| Cas | Scénario | Statut UWG | Résultat | Brody SANS→AVEC UWG | Auto-sél. | Verdict |
|---|---|---|---|---|---|---|
| `S1_SIGNED_NEGATIVE_DECELERATION_KINEMATICS` | Signed 1D Kinematics (a = -4 m/s^2 -> negative v_t = -12 m/s, zero artificial >0 bound) | `EXECUTED_VALID` | `-12.0 m/s` | `INSUFFICIENT_EVIDENCE` → `SUCCESS` | `1/2` | **PASS** |
| `S2_MULTI_SENSE_DISAMBIGUATION_SIGNED_CHARGE_DENSITY` | Multi-Sense Disambiguation (sigma & Q as signed surface charge density, -500 uC / 25 cm^2) | `EXECUTED_VALID` | `-0.2 C/m^2` | `SUCCESS` → `SUCCESS` | `1/2` | **PASS** |
| `S3_V131_2HOP_FLUID_MASS_TO_SIGNED_MOMENTUM` | V1.31 2-Hop Cross-Tree Chain (m_mass = rho*A*x -> signed linear momentum p_mom with v = -6 m/s) | `COMPOSED_CHAIN_EXECUTED_VALID` | `-720.0 kg*m/s` | `INSUFFICIENT_EVIDENCE` → `SUCCESS` | `1/3` | **PASS** |
| `S4_INCOMPATIBLE_UNITS_CHARGE_REJECTION` | Incompatible Units Counter-Example (Q_charge = -500 kg instead of C -> Pint reject) | `REJECTED_BOUND_OR_INVARIANT_VIOLATION` | `—` | `SUCCESS` → `CONTRADICTION_PRESERVED` | `0/2` | **PASS** |
| `S5_MISSING_CONDITIONS_L2_NOT_PROMOTED` | L2 Dimensional-Only Honesty (P1 = ln(P_1/P_2) unconditioned -> ABSTAIN_L2_MISSING_CONDITIONS) | `ABSTAIN_L2_MISSING_CONDITIONS` | `—` | `INSUFFICIENT_EVIDENCE` → `INSUFFICIENT_EVIDENCE` | `0/3` | **PASS** |
| `S6_ABUSIVE_ISODIMENSIONAL_ANALOGY_TORQUE_VS_ENERGY` | Abusive Iso-Dimensional Analogy Recusal (Torque N*m != Scalar Energy J) | `ANALOGY_ABUSE_RECUSED` | `—` | `INSUFFICIENT_EVIDENCE` → `CONTRADICTION_PRESERVED` | `0/2` | **PASS** |
