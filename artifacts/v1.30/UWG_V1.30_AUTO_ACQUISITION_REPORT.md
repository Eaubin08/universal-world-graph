# UWG V1.30 — Acquisition automatique et compilation des lois du patrimoine

- **Statut global** : `OK` (6/6 compositions inédites sur lois auto-acquises validées en aveugle)
- **Zéro ajout manuel au catalogue** : `zero_manual_catalog_additions = true`
- **Base canonique intacte** : `3,494,367,232` octets (`canonical_db_mutated = false`, `FREEZE=HOLD`, `WRITE_RELEASE=HOLD`, `KX108=UNCHANGED`)
- **Attribution séparée** : `NATIVE_BRODY_EXECUTION = 6/6` (auto-sélection exécutée = `4/6`, `USED_IN_REASONING` = `6/6`) vs `UWG_GENERIC_ENGINE_EXECUTION = 6/6`

## 1. Bilan de la boucle continue multi-passes (Passe 1 → Passe 2 déblocage automatique)

- **Expressions découvertes** : **1702** (UWG canonique, 176 verrouillées/193, 2 279 extraites V1.28, Brody AST physique + `MATH_MEMORY_INDEX.json`)
- **Clauses reconstruites (sûr, zéro `eval`)** : **2166** (`651` symboliques propres, `8` ambiguïtés OCR préservées avec candidats multiples sans réécriture arbitraire)
- **Passe 1 (sources à unités explicites)** : **4** contrats opérationnels compilés, **709** mis en file de déblocage
- **Passe 2 (relance automatique des bloqués)** : **114** candidats débloqués → **15** nouveaux contrats distincts opérationnels (après déduplication SymPy préservant toutes les provenances : **63** clusters multi-provenances)
- **Contrats opérationnels auto-compilés V1.30 (testés en direct + contre-exemples)** : **+19** (total actif V1.29+V1.30 = **39**)
- **Chaînes composables Pint (avant → après V1.30)** : **6 → 57** (**+51** nouvelles chaînes composables!)
- **Rejets dimensionnels / garde-fous** : **11** · **Encore verrouillés (sans forçage 100 %)** : **2029**
- **Benchmark GPU V1.23 (`ComputeBackend` AUTO)** : backend=`NUMPY_CPU`, device=`Intel64 Family 6 Model 186 Stepping 3, GenuineIntel`, AUTO=`4.283 ms` vs CPU=`1.002 ms` (`AUTO_CPU_SMALL_WORKLOAD(flops=6291456<60000000)`)

## 2. Nouvelles lois auto-compilées opérationnelles (échantillon complet V1.30)

| Passe | Contrat auto-compilé | Domaine | Équation symbolique | Provenances | Classe épistémique |
|---|---|---|---|---|---|
| P1 | `uwg_auto130_brody_kinema_v_t_79f18fef16` | `brody_kinematics` | `v_t = v0 + a * t_time` | 1 | `DYNAMIC_MODEL` |
| P1 | `uwg_auto130_brody_mechan_F_net_150fa474cd` | `brody_mechanics` | `F_net = m_mass * a` | 1 | `DYNAMIC_MODEL` |
| P1 | `uwg_auto130_brody_energy_E_kin_135e8039c9` | `brody_energy` | `E_kin = 0.5 * m_mass * v_flow * v_flow` | 1 | `DYNAMIC_MODEL` |
| P1 | `uwg_auto130_brody_energy_E_pot_062a2c0a4d` | `brody_energy` | `E_pot = m_mass * g * h_depth` | 1 | `DYNAMIC_MODEL` |
| P2 | `uwg_auto130_fluid_mechan_Q_flow_1bd18463a0` | `fluid_mechanics` | `Q_flow = A_section * v_flow` | 12 | `PHYSICAL_LAW` |
| P2 | `uwg_auto130_fluid_mechan_V_gas_b5bdb5284f` | `fluid_mechanics` | `V_gas = A_section * d_dist` | 4 | `PHYSICAL_LAW` |
| P2 | `uwg_auto130_fluid_mechan_Q_flow_b7f60c43fd` | `fluid_mechanics` | `Q_flow = V_gas / t_time` | 4 | `PHYSICAL_LAW` |
| P2 | `uwg_auto130_fluid_mechan_v_flow_47f3ced0c4` | `fluid_mechanics` | `v_flow = d_dist / t_time` | 4 | `PHYSICAL_LAW` |
| P2 | `uwg_auto130_fluid_mechan_m_mass_efa65dcdb5` | `fluid_mechanics` | `m_mass = rho * V_gas` | 4 | `PHYSICAL_LAW` |
| P2 | `uwg_auto130_fluid_mechan_w_cb7b938f36` | `fluid_mechanics` | `w = m_mass * g` | 2 | `PHYSICAL_LAW` |
| P2 | `uwg_auto130_fluid_mechan_w_dbdaa2b38f` | `fluid_mechanics` | `w = rho*V_gas*g` | 2 | `PHYSICAL_LAW` |
| P2 | `uwg_auto130_fluid_mechan_w_a1404a4db5` | `fluid_mechanics` | `w = rho*A_section*h_depth*g` | 2 | `PHYSICAL_LAW` |
| P2 | `uwg_auto130_fluid_mechan_p_fluid_a84a670bd6` | `fluid_mechanics` | `p_fluid = p_0 + rho*h_depth*g` | 14 | `PHYSICAL_LAW` |
| P2 | `uwg_auto130_fluid_mechan_F_fluid_3fe6fd93f6` | `fluid_mechanics` | `F_fluid = p_fluid * A_section` | 2 | `PHYSICAL_LAW` |
| P2 | `uwg_auto130_fluid_mechan_p_fluid_1ac2f7abbe` | `fluid_mechanics` | `p_fluid = h_depth*rho*g` | 2 | `PHYSICAL_LAW` |
| P2 | `uwg_auto130_thermodynami_eta_max_71d2795e3e` | `thermodynamics` | `eta_max = 1 - T_cold / T_K` | 1 | `PHYSICAL_LAW` |
| P2 | `uwg_auto130_radiative_th_j_rad_9f0d9d25f5` | `radiative_thermodynamics` | `j_rad = eps_emiss * sigma * T_K**4` | 1 | `PHYSICAL_LAW` |
| P2 | `uwg_auto130_geometric_op_theta2_0842abe1ae` | `geometric_optics` | `theta2 = arcsin((n1/n2)*sin(theta1))` | 1 | `PHYSICAL_LAW` |
| P2 | `uwg_auto130_signal_metro_L_P_e9277377b4` | `signal_metrology` | `L_P = (1/2)*ln( P_elec / P_ref )` | 20 | `MATHEMATICAL_FORMULA` |

## 3. Qualification en aveugle : 6 compositions inédites sur lois auto-acquises

| Cas | Composition / Scénario | Statut UWG | Résultat | Sauts | Brody SANS→AVEC UWG | Auto-sél. | Verdict |
|---|---|---|---|---|---|---|---|
| `A1_AUTO_CELSIUS_TO_STEFAN_BOLTZMANN_RADIANCE` | Metrology + Auto-Acquired Stefan-Boltzmann Radiance (2-hop cross-domain) | `COMPOSED_CHAIN_EXECUTED_VALID` | `2835.1872095 W/m^2` | 2 | `INSUFFICIENT_EVIDENCE` → `SUCCESS` | `1/2` | **PASS** |
| `A2_AUTO_DENSITY_HYDROSTATIC_FORCE_3HOP_UNITS` | Metrology + Auto-Acquired Fluid Hydrostatics (3-hop with g, L, cm, cm^2) | `COMPOSED_CHAIN_EXECUTED_VALID` | `980.665 N` | 3 | `INSUFFICIENT_EVIDENCE` → `SUCCESS` | `1/2` | **PASS** |
| `A3_AUTO_UWG_SPEED_TO_BRODY_KINETIC_ENERGY_2HOP` | Auto-Acquired UWG Kinematics + Brody Native AST Kinetic Energy (2-hop with g -> kg) | `COMPOSED_CHAIN_EXECUTED_VALID` | `72.0 J` | 2 | `INSUFFICIENT_EVIDENCE` → `SUCCESS` | `1/2` | **PASS** |
| `A4_AUTO_OHM_POWER_TO_NEPER_LEVEL_2HOP` | Electromagnetism + Auto-Acquired Signal Metrology Neper (2-hop, 20 provenances dedup) | `COMPOSED_CHAIN_EXECUTED_VALID` | `1.151292546 dimensionless` | 2 | `INSUFFICIENT_EVIDENCE` → `SUCCESS` | `1/2` | **PASS** |
| `A5_AUTO_CARNOT_MISSING_PARAM_ABSTENTION` | Auto-Acquired Carnot Efficiency (Missing T_cold -> zero silent defaults abstention) | `ABSTAIN_MISSING_PARAMETERS` | `—` | 0 | `INSUFFICIENT_EVIDENCE` → `INSUFFICIENT_EVIDENCE` | `0/2` | **PASS** |
| `A6_AUTO_STEFAN_BOLTZMANN_DIMENSIONAL_COUNTEREXAMPLE` | Auto-Acquired Stefan-Boltzmann Counter-Example (eps_emiss=1.5 > 1 & T_K=500 kg mismatch) | `REJECTED_BOUND_OR_INVARIANT_VIOLATION` | `—` | 1 | `INSUFFICIENT_EVIDENCE` → `CONTRADICTION_PRESERVED` | `0/2` | **PASS** |
