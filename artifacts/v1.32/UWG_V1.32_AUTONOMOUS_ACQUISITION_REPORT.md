# UWG V1.32 — Acquisition autonome du patrimoine et propagation sémantique profonde

- **Statut global** : `OK` (6/6 cas inédits validés : **3/3 non numériques** + **3/3 numériques V1.32**)
- **Reprise atomique vérifiée** : Pause lot 3 (`pending=998`) → Reprise lot 6 (`pending=0`, `CONVERGED_DIRTY_QUEUE_EMPTY`, zéro perte de résultats)
- **Base canonique intacte** : `3,494,367,232` octets (`FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`)
- **Mesure séparée 4 étapes** : Réception=`6/6` · Sélection native=`6/6` · Exécution native=`2/6` · Influence effective=`6/6`

## 1. Bilan avant/après ventilé par source, origine, maturité, domaine et arbre Tree34 effectif

- **Sens par origine** : `{"AUTO_EXTRACTED_FROM_SOURCE": 26, "HISTORICAL_MANUAL_REFERENCE": 155}` (chaque sens `AUTO_EXTRACTED_FROM_SOURCE` porte citation exacte + `source_id` + `quote_sha256`)
- **Classification 8 catégories (2 048 clauses)** : `{"CODE_OR_OCR_NOISE": 980, "RECOVERABLE_SCALAR_EQUATION": 606, "QUALITATIVE_RELATION": 15, "IMPLICIT_EQUATION": 49, "SEMANTIC_DEFINITION": 213, "PHYSICAL_CONSTANT_OR_VALUE": 181, "INEQUALITY_OR_CONSTRAINT": 4}`
- **Connaissances non calculables préservées & mobilisables** : **599** (`{"SEMANTIC_DEFINITION": 263, "PHYSICAL_CONSTANT_OR_VALUE": 181, "QUALITATIVE_RELATION": 150, "INEQUALITY_OR_CONSTRAINT": 5}`)
- **Niveaux de maturité (conditions propres à la loi obligatoires pour L3/L4)** : `{"L1_RECONSTRUCTED_ONLY": 1778, "L2_DIMENSIONALLY_CONSISTENT_ONLY": 180, "L3_SCIENTIFICALLY_SPECIFIED": 26, "L4_EXECUTED_OPERATIONAL": 64}`
- **Nouveaux contrats L4 V1.32** : **+3** (total opérationnel V1.29→V1.32 = **53**, domaines : `{"chemistry_metrology": 3}`)
- **Chaînes 3 états + Anti-Ouroboros** : Candidates=`170` · Composées vérifiées=`142` · **Exécutées bout-en-bout=`80`** (inter-arbres=`80`) · **Rejets Anti-Ouroboros=`28`**
- **Ventilation par arbres Tree34 effectifs (zéro défaut T11/T12/T26)** : `{"T01": 1, "T03": 163, "T10": 257, "T11": 231, "T12": 3, "T13": 2, "T14": 2, "T21": 135, "T24": 192, "T26": 3, "T30": 1, "T32": 3}`

## 2. Nouveaux contrats L4 V1.32 (conditions propres à la loi + ≥ 2 contre-exemples)

| Contrat L4 V1.32 | Domaine | Équation | Arbres effectifs | Cond. loi | Contre-ex. |
|---|---|---|---|---|---|
| `uwg_auto132_chemistry__V_molar_ec274c35e2` | `chemistry_metrology` | `V_molar = V_gas / n_mol` | `T03,T10` | 1 | 3/3 |
| `uwg_auto132_chemistry__b_molality_702f1c4103` | `chemistry_metrology` | `b_molality = n_solute_mol / m_solvent_kg` | `T03,T10` | 1 | 3/3 |
| `uwg_auto132_chemistry__c_molar_conc_adf21f9d29` | `chemistry_metrology` | `c_molar_conc = n_solute_mol / V_gas` | `T03,T10` | 1 | 3/3 |

## 3. Qualification cognitive sur 6 questions inédites (numériques & non numériques)

| Cas | Type | Statut UWG / Sémantique | Résultat | Brody SANS→AVEC UWG | 4 étapes (R/S/E/I) | Verdict |
|---|---|---|---|---|---|---|
| `N1_NON_NUMERIC_PRESSURE_DEFINITION` | `NON_NUMERIC_DEFINITION` | `SEMANTIC_HITS(3)` | `Citation exacte` | `INSUFFICIENT_EVIDENCE` → `SUCCESS` | `1/1/0/1` | **PASS** |
| `N2_NON_NUMERIC_LAMINAR_NO_SLIP_BOUNDARY` | `NON_NUMERIC_QUALITATIVE_CONDITION` | `SEMANTIC_HITS(3)` | `Citation exacte` | `SUCCESS` → `SUCCESS` | `1/1/0/1` | **PASS** |
| `N3_NON_NUMERIC_HONEST_ABSTENTION_ABSENT_CONCEPT` | `NON_NUMERIC_ABSTENTION` | `ABSTAIN_EMPTY` | `—` | `INSUFFICIENT_EVIDENCE` → `INSUFFICIENT_EVIDENCE` | `1/1/0/1` | **PASS** |
| `N4_NEW_V132_2HOP_MOLAR_VOLUME_CHAIN` | `NUMERIC_MULTIHOP_V132` | `COMPOSED_CHAIN_EXECUTED_VALID` | `0.025 m^3/mol` | `INSUFFICIENT_EVIDENCE` → `SUCCESS` | `1/1/1/1` | **PASS** |
| `N5_NEW_V132_IUPAC_MOLALITY_NON_SI` | `NUMERIC_SINGLE_V132` | `EXECUTED_VALID` | `2.0 mol/kg` | `INSUFFICIENT_EVIDENCE` → `SUCCESS` | `1/1/1/1` | **PASS** |
| `N6_NEW_V132_MOLALITY_NEGATIVE_SOLUTE_CONTRADICTION` | `NUMERIC_COUNTEREXAMPLE_V132` | `REJECTED_BOUND_OR_INVARIANT_VIOLATION` | `—` | `INSUFFICIENT_EVIDENCE` → `CONTRADICTION_PRESERVED` | `1/1/0/1` | **PASS** |
