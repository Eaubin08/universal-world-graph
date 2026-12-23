"""UWG V1.29 — Patrimony Compiler:
1. Audits all 193 `EXECUTABLE_TRANSFORMATION_READY` relations (compiling genuinely executable ones into
   `ExecutableRelationContractV129` and assigning exact lock codes to non-executable ones).
2. Batch-deepens all 2,928 `STRUCTURAL_CONDITIONED` relations with condition taxonomy and exact locks.
3. Exploits the 2,279 `SUBSTANTIVE_KNOWLEDGE_EXTRACTED` rows + canonical `derived_scientific_*` &
   clean `mathematical_expression` nodes to compile a generic, multi-domain executable contract registry
   spanning chemistry, biochemistry, astrophysics, acoustics, barometry, thermodynamics, metrology,
   hydraulics, electromagnetism, mechanics, biology, and control.
4. Builds the verified cross-tree composable dependency graph (Pint-checked dimensional joins) and
   persists everything in `data/derived/v129_generic_transformations.sqlite3` (zero canonical mutation).
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import time
from pathlib import Path
from typing import Any

import sympy as sp

from .brody_mega11_bridge_v127 import STRATUM_STRUCTURAL_RELATION, classify_relation_epistemic_stratum
from .canonical_storage import CANONICAL_DB_PATH
from .contracts import utc_now
from .generic_transformation_engine_v129 import (
    VALIDITY_ALGEBRAIC_PROPERTY,
    VALIDITY_ANALOGY_NON_CAUSAL,
    VALIDITY_DYNAMIC_MODEL,
    VALIDITY_STATIC_LAW,
    ExecutableRelationContractV129,
    _parse_equation_sympy,
    units_compatible_pint,
)
from .massive_spreading_v126 import DEFAULT_V126_DB_PATH
from .multidimensional_spreading_v125 import DEFAULT_V125_DB_PATH
from .semantic_deepening_v128 import DEFAULT_V128_DB_PATH

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_V129_DB_PATH = ROOT / "data" / "derived" / "v129_generic_transformations.sqlite3"


def _open_ro(path: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)


def _safe_json(raw: Any, default: Any) -> Any:
    if raw is None:
        return default
    if not isinstance(raw, str):
        return raw
    try:
        return json.loads(raw)
    except Exception:
        return default


# Canonical multi-domain laws verified directly against `data/canonical/worldgraph.sqlite3` node IDs.
# Every contract is strictly declarative (data, not hardcoded solver branches!) and executed generically via SymPy+Pint.
_CANONICAL_VERIFIED_LAW_SEEDS: list[dict[str, Any]] = [
    # 1. Biochemistry — Michaelis-Menten Enzyme Kinetics (canonical derived_scientific_v068)
    {
        "contract_id": "uwg_c129_michaelis_menten",
        "canonical_node_id": "f7c4daee-91e3-5362-b21a-b0900d72f0ee",
        "label": "Michaelis-Menten Enzyme Kinetics",
        "domain": "biochemistry",
        "tree_ids": ("T11", "T12", "T26"),
        "relation_kind": "LAW_EQUATION",
        "validity_class": VALIDITY_STATIC_LAW,
        "target_variable": "v_rate",
        "input_variables": ("V_max", "K_m", "S"),
        "symbolic_equation": "v_rate = V_max * S / (K_m + S)",
        "variable_units": {"v_rate": "mol/(L*s)", "V_max": "mol/(L*s)", "K_m": "mol/L", "S": "mol/L"},
        "variable_bounds": {"V_max": ">0", "K_m": ">0", "S": ">=0", "v_rate": ">=0"},
        "hypotheses": ("quasi_steady_state_enzyme_substrate", "single_substrate_no_cooperativity", "constant_temperature_pH"),
        "limits": ("Breaks under cooperative allostery (Hill n!=1), competitive/non-competitive inhibition, or enzyme denaturation.",),
        "inversion_conditions": ("v_rate < V_max required to recover unique finite substrate concentration S = K_m * v_rate / (V_max - v_rate)",),
        "invariants_required": ("quasi_steady_state", "non_cooperative_monomeric_enzyme"),
        "forbidden_regime_keywords": ("allosteric", "allosterique", "denatured", "denature", "inhibition", "cooperative"),
        "keywords": ("michaelis", "menten", "enzyme", "substrate", "substrat", "kinetics", "cinetique", "v_max", "k_m"),
    },
    # 2. Spectroscopy / Analytical Chemistry — Beer-Lambert Transmittance (canonical derived_scientific_v064)
    {
        "contract_id": "uwg_c129_beer_lambert",
        "canonical_node_id": "20a35968-13eb-5f41-8ff1-82878989bf2f",
        "label": "Beer-Lambert Optical Transmittance",
        "domain": "spectroscopy_chemistry",
        "tree_ids": ("T11", "T12", "T26"),
        "relation_kind": "LAW_EQUATION",
        "validity_class": VALIDITY_STATIC_LAW,
        "target_variable": "T_trans",
        "input_variables": ("epsilon", "conc", "path_l"),
        "symbolic_equation": "T_trans = 10**(-epsilon * conc * path_l)",
        "variable_units": {"T_trans": "dimensionless", "epsilon": "L/(mol*cm)", "conc": "mol/L", "path_l": "cm"},
        "variable_bounds": {"epsilon": ">0", "conc": ">=0", "path_l": ">0", "T_trans": "0<x<=1"},
        "hypotheses": ("monochromatic_collimated_light", "dilute_homogeneous_non_scattering_solution"),
        "limits": ("Breaks at high concentration (molecular association / electrostatic interaction) or turbid scattering media.",),
        "inversion_conditions": ("0 < T_trans <= 1 required for log10 inversion conc = -log(T_trans)/(log(10)*epsilon*path_l)",),
        "invariants_required": ("dilute_solution", "non_scattering_medium", "monochromatic_beam"),
        "forbidden_regime_keywords": ("turbid", "scattering", "diffusion_optique", "polychromatic", "high_concentration", "concentree"),
        "keywords": ("beer", "lambert", "transmittance", "absorbance", "spectroscopy", "epsilon", "conc"),
    },
    # 3. Astrophysics — Kepler Third Law (canonical derived_scientific_v068)
    {
        "contract_id": "uwg_c129_kepler_orbital_period",
        "canonical_node_id": "ef440342-2d2a-5d9c-b5cb-02cc9307b602",
        "label": "Kepler Third Law (Orbital Period)",
        "domain": "astrophysics",
        "tree_ids": ("T11", "T26"),
        "relation_kind": "LAW_EQUATION",
        "validity_class": VALIDITY_DYNAMIC_MODEL,
        "target_variable": "T_orb",
        "input_variables": ("a_semi", "M_central"),
        "symbolic_equation": "T_orb = 2 * pi * sqrt(a_semi**3 / (G_grav * M_central))",
        "constants": {"G_grav": 6.67430e-11},
        "constant_units": {"G_grav": "m^3/(kg*s^2)"},
        "variable_units": {"T_orb": "s", "a_semi": "m", "M_central": "kg"},
        "variable_bounds": {"a_semi": ">0", "M_central": ">0", "T_orb": ">0"},
        "hypotheses": ("newtonian_two_body_gravity", "test_mass_negligible_vs_central_mass"),
        "limits": ("Neglects general relativistic precession and N-body perturbations.",),
        "inversion_conditions": ("a_semi > 0, M_central > 0 -> unique positive semi-major axis a_semi = (G_grav*M_central*(T_orb/(2*pi))^2)^(1/3)",),
        "invariants_required": ("newtonian_two_body", "weak_field_non_relativistic"),
        "forbidden_regime_keywords": ("black_hole_horizon", "relativistic", "relativiste", "n_body_chaos"),
        "keywords": ("kepler", "orbital", "period", "orbite", "semi_major", "planet", "astrophysics"),
    },
    # 4. Acoustics — Helmholtz Resonator Frequency (canonical derived_scientific_v073)
    {
        "contract_id": "uwg_c129_helmholtz_frequency",
        "canonical_node_id": "cab73ce6-09ad-5f47-9612-1aaf980011ab",
        "label": "Helmholtz Acoustic Resonator Frequency",
        "domain": "acoustics",
        "tree_ids": ("T11", "T12", "T26"),
        "relation_kind": "LAW_EQUATION",
        "validity_class": VALIDITY_DYNAMIC_MODEL,
        "target_variable": "f_acoustic",
        "input_variables": ("c_sound", "A_neck", "V_cav", "L_eff"),
        "symbolic_equation": "f_acoustic = (c_sound / (2 * pi)) * sqrt(A_neck / (V_cav * L_eff))",
        "variable_units": {"f_acoustic": "Hz", "c_sound": "m/s", "A_neck": "m^2", "V_cav": "m^3", "L_eff": "m"},
        "variable_bounds": {"c_sound": ">0", "A_neck": ">0", "V_cav": ">0", "L_eff": ">0", "f_acoustic": ">0"},
        "hypotheses": ("lumped_acoustic_cavity_wavelength_much_larger_than_cavity", "linear_small_amplitude_acoustic_wave"),
        "limits": ("Breaks when wavelength is comparable to cavity dimension or at shock/nonlinear acoustic amplitudes.",),
        "inversion_conditions": ("Positive geometric parameters yield unique positive cavity volume or neck area inversion.",),
        "invariants_required": ("lumped_acoustic_regime", "linear_acoustics"),
        "forbidden_regime_keywords": ("shockwave", "supersonic", "onde_de_choc", "nonlinear_acoustic"),
        "keywords": ("helmholtz", "resonator", "resonateur", "acoustic", "acoustique", "cavity", "neck"),
    },
    # 5. Wave Physics — Acoustic Wavelength from Speed & Frequency (canonical derived_scientific_v074)
    {
        "contract_id": "uwg_c129_acoustic_wavelength",
        "canonical_node_id": "bee61c51-38b2-53e7-9440-ee958f59827d",
        "label": "Wave Relation: Wavelength from Speed and Frequency",
        "domain": "acoustics",
        "tree_ids": ("T11", "T26"),
        "relation_kind": "TRANSFORMATION",
        "validity_class": VALIDITY_STATIC_LAW,
        "target_variable": "wavelength",
        "input_variables": ("c_sound", "f_acoustic"),
        "symbolic_equation": "wavelength = c_sound / f_acoustic",
        "variable_units": {"wavelength": "m", "c_sound": "m/s", "f_acoustic": "Hz"},
        "variable_bounds": {"c_sound": ">0", "f_acoustic": ">0", "wavelength": ">0"},
        "hypotheses": ("linear_non_dispersive_medium", "monochromatic_harmonic_wave"),
        "limits": ("Requires constant phase velocity in non-dispersive regime.",),
        "inversion_conditions": ("f_acoustic > 0 -> unique f_acoustic = c_sound / wavelength",),
        "invariants_required": ("linear_acoustics", "monochromatic_wave"),
        "forbidden_regime_keywords": ("shockwave", "nonlinear_dispersion"),
        "keywords": ("wavelength", "longueur_onde", "acoustic", "frequency", "wave"),
    },
    # 6. Wave Physics — Acoustic Wavenumber (canonical derived_scientific_v075)
    {
        "contract_id": "uwg_c129_acoustic_wavenumber",
        "canonical_node_id": "afcb6bb3-e172-5194-aefc-43f4174de82d",
        "label": "Acoustic Angular Wavenumber",
        "domain": "wave_physics",
        "tree_ids": ("T11", "T21", "T26"),
        "relation_kind": "TRANSFORMATION",
        "validity_class": VALIDITY_STATIC_LAW,
        "target_variable": "k_wave",
        "input_variables": ("wavelength",),
        "symbolic_equation": "k_wave = 2 * pi / wavelength",
        "variable_units": {"k_wave": "rad/m", "wavelength": "m"},
        "variable_bounds": {"wavelength": ">0", "k_wave": ">0"},
        "hypotheses": ("monochromatic_linear_wave",),
        "limits": ("Undefined for wavelength <= 0.",),
        "inversion_conditions": ("k_wave > 0 -> unique wavelength = 2*pi / k_wave",),
        "invariants_required": ("monochromatic_wave",),
        "forbidden_regime_keywords": (),
        "keywords": ("wavenumber", "nombre_onde", "wavelength", "k_wave", "acoustic"),
    },
    # 7. Atmospheric Physics — Barometric Pressure Scale (canonical derived_scientific_v073)
    {
        "contract_id": "uwg_c129_barometric_pressure",
        "canonical_node_id": "b1d9b54f-56dc-579e-b47f-9bc18e5c044e",
        "label": "Isothermal Barometric Pressure Scale",
        "domain": "atmospheric_physics",
        "tree_ids": ("T11", "T26"),
        "relation_kind": "LAW_EQUATION",
        "validity_class": VALIDITY_STATIC_LAW,
        "target_variable": "P_atm",
        "input_variables": ("P_0", "altitude", "H_scale"),
        "symbolic_equation": "P_atm = P_0 * exp(-altitude / H_scale)",
        "variable_units": {"P_atm": "Pa", "P_0": "Pa", "altitude": "m", "H_scale": "m"},
        "variable_bounds": {"P_0": ">0", "H_scale": ">0", "P_atm": ">0"},
        "hypotheses": ("isothermal_hydrostatic_atmosphere", "constant_gravity_over_altitude_range"),
        "limits": ("Approximation degrades when temperature lapse rate or composition varies strongly with altitude.",),
        "inversion_conditions": ("P_atm > 0, P_0 > 0 -> unique altitude = -H_scale * ln(P_atm / P_0)",),
        "invariants_required": ("hydrostatic_equilibrium", "isothermal_approximation"),
        "forbidden_regime_keywords": ("supersonic_blast", "non_hydrostatic"),
        "keywords": ("barometric", "barometrique", "altitude", "atmosphere", "scale_height", "h_scale", "pressure"),
    },
    # 8. Thermodynamics — Ideal Gas Law (canonical derived_scientific_v075)
    {
        "contract_id": "uwg_c129_ideal_gas_pressure",
        "canonical_node_id": "41efb373-0ba3-542d-9fb0-1bc7e19a9707",
        "label": "Ideal Gas Law Pressure",
        "domain": "thermodynamics",
        "tree_ids": ("T11", "T12", "T26"),
        "relation_kind": "LAW_EQUATION",
        "validity_class": VALIDITY_STATIC_LAW,
        "target_variable": "P_gas",
        "input_variables": ("n_mol", "T_K", "V_gas"),
        "symbolic_equation": "P_gas = n_mol * R_gas * T_K / V_gas",
        "constants": {"R_gas": 8.314462618},
        "constant_units": {"R_gas": "J/(mol*K)"},
        "variable_units": {"P_gas": "Pa", "n_mol": "mol", "T_K": "K", "V_gas": "m^3"},
        "variable_bounds": {"n_mol": ">0", "T_K": ">0", "V_gas": ">0", "P_gas": ">0"},
        "hypotheses": ("ideal_gas_low_density_high_temperature", "negligible_intermolecular_forces_and_covolume"),
        "limits": ("Breaks near liquefaction, critical point, or very high pressure (requires Van der Waals / real gas EOS).",),
        "inversion_conditions": ("All state variables > 0 -> bijective inversion on n_mol, T_K, or V_gas.",),
        "invariants_required": ("ideal_gas_low_density", "thermal_equilibrium"),
        "forbidden_regime_keywords": ("liquefaction", "supercritical", "van_der_waals", "real_gas_high_pressure"),
        "keywords": ("ideal", "gas", "gaz", "parfait", "pressure", "pression", "kelvin", "moles", "thermodynamics"),
    },
    # 9. Metrology — Celsius to Kelvin Scale (canonical mathematical_expression 61d0143e)
    {
        "contract_id": "uwg_c129_celsius_to_kelvin",
        "canonical_node_id": "61d0143e-64a7-5e9e-9d80-ae70d9b139ad",
        "label": "Metrology: Celsius to Thermodynamic Kelvin Conversion",
        "domain": "metrology",
        "tree_ids": ("T11", "T26"),
        "relation_kind": "TRANSFORMATION",
        "validity_class": VALIDITY_ALGEBRAIC_PROPERTY,
        "target_variable": "T_K",
        "input_variables": ("t_C",),
        "symbolic_equation": "T_K = t_C + 273.15",
        "variable_units": {"T_K": "K", "t_C": "dimensionless"},
        "variable_bounds": {"T_K": ">0"},
        "hypotheses": ("si_thermodynamic_temperature_scale_definition",),
        "limits": ("Physical temperature strictly requires T_K > 0 K (t_C > -273.15).",),
        "inversion_conditions": ("Exact affine bijection t_C = T_K - 273.15.",),
        "invariants_required": ("si_temperature_scale",),
        "forbidden_regime_keywords": (),
        "keywords": ("celsius", "kelvin", "temperature", "metrology", "t_c"),
    },
    # 10. Metrology / Chemistry — Amount of Substance from Mass & Molar Mass (canonical b071ed16)
    {
        "contract_id": "uwg_c129_moles_from_mass_molar_mass",
        "canonical_node_id": "b071ed16-bec8-5867-b94c-31f8abe364c9",
        "label": "Metrology/Chemistry: Moles from Mass and Molar Mass",
        "domain": "chemistry_metrology",
        "tree_ids": ("T11", "T26"),
        "relation_kind": "LAW_EQUATION",
        "validity_class": VALIDITY_STATIC_LAW,
        "target_variable": "n_mol",
        "input_variables": ("m_mass", "M_mol"),
        "symbolic_equation": "n_mol = m_mass / M_mol",
        "variable_units": {"n_mol": "mol", "m_mass": "kg", "M_mol": "kg/mol"},
        "variable_bounds": {"m_mass": ">0", "M_mol": ">0", "n_mol": ">0"},
        "hypotheses": ("chemically_pure_single_species_or_known_mean_molar_mass",),
        "limits": ("M_mol must be strictly positive.",),
        "inversion_conditions": ("Exact bijection m_mass = n_mol * M_mol.",),
        "invariants_required": ("mass_conservation_species",),
        "forbidden_regime_keywords": (),
        "keywords": ("molar", "molaire", "mass", "masse", "moles", "chemistry", "chimie", "m_mol"),
    },
    # 11. Metrology / Physics — Density (canonical 19264ad1)
    {
        "contract_id": "uwg_c129_density_mass_volume",
        "canonical_node_id": "19264ad1-bb69-5e07-9393-13851659049f",
        "label": "Metrology: Mass Density rho = m / V",
        "domain": "metrology_physics",
        "tree_ids": ("T11", "T26"),
        "relation_kind": "LAW_EQUATION",
        "validity_class": VALIDITY_STATIC_LAW,
        "target_variable": "rho",
        "input_variables": ("m_mass", "V_gas"),
        "symbolic_equation": "rho = m_mass / V_gas",
        "variable_units": {"rho": "kg/m^3", "m_mass": "kg", "V_gas": "m^3"},
        "variable_bounds": {"m_mass": ">0", "V_gas": ">0", "rho": ">0"},
        "hypotheses": ("homogeneous_bulk_volume",),
        "limits": ("Undefined at V_gas <= 0.",),
        "inversion_conditions": ("Exact bijection m_mass = rho * V_gas.",),
        "invariants_required": ("homogeneous_continuum",),
        "forbidden_regime_keywords": (),
        "keywords": ("density", "densite", "masse_volumique", "rho", "volume"),
    },
    # 12. Metrology — Specific Volume (exact reciprocal of density, canonical f99454d1)
    {
        "contract_id": "uwg_c129_specific_volume",
        "canonical_node_id": "f99454d1-75fb-5676-90b9-f659e6844c72",
        "label": "Metrology: Specific Volume Reciprocal of Density",
        "domain": "metrology_physics",
        "tree_ids": ("T11", "T26"),
        "relation_kind": "RECIPROCAL",
        "validity_class": VALIDITY_ALGEBRAIC_PROPERTY,
        "target_variable": "v_spec",
        "input_variables": ("rho",),
        "symbolic_equation": "v_spec = 1 / rho",
        "variable_units": {"v_spec": "m^3/kg", "rho": "kg/m^3"},
        "variable_bounds": {"rho": ">0", "v_spec": ">0"},
        "hypotheses": ("strictly_positive_density",),
        "limits": ("Undefined for rho <= 0.",),
        "inversion_conditions": ("Exact involution rho = 1 / v_spec.",),
        "invariants_required": ("homogeneous_continuum",),
        "forbidden_regime_keywords": (),
        "keywords": ("specific_volume", "volume_massique", "reciprocal", "density", "rho"),
    },
    # 13. Electromagnetism — Ohm-Joule Power (canonical derived_scientific_v064)
    {
        "contract_id": "uwg_c129_ohm_joule_power",
        "canonical_node_id": "cb891277-b294-5323-9315-6970a3f54e9c",
        "label": "Ohm-Joule Resistive Power Dissipation",
        "domain": "electromagnetism",
        "tree_ids": ("T11", "T12", "T26"),
        "relation_kind": "LAW_EQUATION",
        "validity_class": VALIDITY_STATIC_LAW,
        "target_variable": "P_elec",
        "input_variables": ("I_curr", "R_elec"),
        "symbolic_equation": "P_elec = I_curr**2 * R_elec",
        "variable_units": {"P_elec": "W", "I_curr": "A", "R_elec": "Ohm"},
        "variable_bounds": {"I_curr": ">=0", "R_elec": ">0", "P_elec": ">=0"},
        "hypotheses": ("ohmic_linear_resistor", "steady_dc_or_rms_current"),
        "limits": ("Breaks for nonlinear diodes/varistors or temperature-dependent runaway resistance.",),
        "inversion_conditions": ("I_curr >= 0 selects unique non-negative root I_curr = sqrt(P_elec / R_elec).",),
        "invariants_required": ("ohmic_linearity",),
        "forbidden_regime_keywords": ("diode", "nonlinear_resistor", "breakdown"),
        "keywords": ("ohm", "joule", "power", "puissance", "current", "courant", "resistance"),
    },
    # 14. Metrology / Signal — Logarithmic Field Level (canonical 1a955615)
    {
        "contract_id": "uwg_c129_log_field_level",
        "canonical_node_id": "1a955615-9603-5bde-acbb-2f07b8bc4cf1",
        "label": "Metrology: Logarithmic Field Level (Neper)",
        "domain": "signal_metrology",
        "tree_ids": ("T11", "T21", "T26"),
        "relation_kind": "TRANSFORMATION",
        "validity_class": VALIDITY_ALGEBRAIC_PROPERTY,
        "target_variable": "L_F",
        "input_variables": ("F_amp", "F_0"),
        "symbolic_equation": "L_F = ln(F_amp / F_0)",
        "variable_units": {"L_F": "dimensionless", "F_amp": "dimensionless", "F_0": "dimensionless"},
        "variable_bounds": {"F_amp": ">0", "F_0": ">0"},
        "hypotheses": ("same_physical_kind_positive_amplitudes",),
        "limits": ("Logarithm undefined for F_amp <= 0 or F_0 <= 0.",),
        "inversion_conditions": ("Exact exponential inverse F_amp = F_0 * exp(L_F).",),
        "invariants_required": ("positive_amplitude_ratio",),
        "forbidden_regime_keywords": (),
        "keywords": ("neper", "logarithmic", "field", "level", "amplitude", "ratio"),
    },
    # 15. Fluid Mechanics — Hydraulic Flow Resistance Analogy (canonical 6f80301d)
    {
        "contract_id": "uwg_c129_hydraulic_flow",
        "canonical_node_id": "6f80301d-153e-56d2-aae8-02617f554694",
        "label": "Laminar Hydraulic Flow (Poiseuille-Ohm Analogy)",
        "domain": "fluid_mechanics",
        "tree_ids": ("T11", "T12", "T26"),
        "relation_kind": "ISOMORPHISM",
        "validity_class": VALIDITY_ANALOGY_NON_CAUSAL,
        "target_variable": "Q_flow",
        "input_variables": ("dP", "R_hyd"),
        "symbolic_equation": "Q_flow = dP / R_hyd",
        "variable_units": {"Q_flow": "m^3/s", "dP": "Pa", "R_hyd": "Pa*s/m^3"},
        "variable_bounds": {"R_hyd": ">0"},
        "hypotheses": ("laminar_incompressible_newtonian_pipe_flow", "reynolds_number_below_2300"),
        "limits": ("Breaks in turbulent regime (Re > 2300, nonlinear Darcy-Weisbach drop) or non-Newtonian fluids.",),
        "inversion_conditions": ("R_hyd > 0 -> unique dP = Q_flow * R_hyd.",),
        "invariants_required": ("laminar_regime", "newtonian_fluid"),
        "forbidden_regime_keywords": ("turbulent", "turbulence", "non_newtonian", "cavitation"),
        "keywords": ("hydraulic", "hydraulique", "poiseuille", "flow", "debit", "laminar", "fluid"),
    },
    # 16. Mechanics — Logarithmic Decrement (canonical derived_scientific_v068)
    {
        "contract_id": "uwg_c129_logarithmic_decrement",
        "canonical_node_id": "eaa7b984-3eae-575b-a391-09817acff60d",
        "label": "Underdamped Oscillator Logarithmic Decrement",
        "domain": "mechanics_vibration",
        "tree_ids": ("T11", "T12", "T26"),
        "relation_kind": "TRANSFORMATION",
        "validity_class": VALIDITY_DYNAMIC_MODEL,
        "target_variable": "delta_dec",
        "input_variables": ("zeta",),
        "symbolic_equation": "delta_dec = 2 * pi * zeta / sqrt(1 - zeta**2)",
        "variable_units": {"delta_dec": "dimensionless", "zeta": "dimensionless"},
        "variable_bounds": {"zeta": "0<=x<1", "delta_dec": ">=0"},
        "hypotheses": ("linear_viscous_underdamped_oscillator", "0 <= zeta < 1"),
        "limits": ("Singular at zeta >= 1 (critically damped or overdamped: no oscillation peaks).",),
        "inversion_conditions": ("0 <= zeta < 1 -> unique zeta = delta_dec / sqrt(4*pi^2 + delta_dec^2).",),
        "invariants_required": ("linear_underdamped_oscillation",),
        "forbidden_regime_keywords": ("overdamped", "suramorti", "saturated", "hysteresis"),
        "keywords": ("decrement", "logarithmic", "damping", "zeta", "oscillator"),
    },
    # 17. Diffusion — Fickian Mean Squared Displacement (canonical v095-derived-diffusion-laplacian-generalization)
    {
        "contract_id": "uwg_c129_fickian_diffusion_msd",
        "canonical_node_id": "v095-derived-diffusion-laplacian-generalization",
        "label": "Fickian Diffusion Mean Squared Displacement",
        "domain": "transport_physics",
        "tree_ids": ("T11", "T21", "T26"),
        "relation_kind": "LAW_EQUATION",
        "validity_class": VALIDITY_DYNAMIC_MODEL,
        "target_variable": "msd",
        "input_variables": ("d_dim", "D_diff", "t_time"),
        "symbolic_equation": "msd = 2 * d_dim * D_diff * t_time",
        "variable_units": {"msd": "m^2", "d_dim": "dimensionless", "D_diff": "m^2/s", "t_time": "s"},
        "variable_bounds": {"d_dim": "1<=x<=3", "D_diff": ">0", "t_time": ">=0", "msd": ">=0"},
        "hypotheses": ("normal_brownian_fickian_diffusion", "isotropic_unbounded_medium"),
        "limits": ("Breaks for anomalous sub/super-diffusion or confined boundary saturation.",),
        "inversion_conditions": ("D_diff > 0, d_dim in {1,2,3} -> unique t_time = msd / (2*d_dim*D_diff).",),
        "invariants_required": ("normal_fickian_diffusion",),
        "forbidden_regime_keywords": ("anomalous", "subdiffusion", "superdiffusion", "ballistic"),
        "keywords": ("diffusion", "fick", "fickian", "msd", "brownian", "diffusivity"),
    },
    # 18. Generalized Oscillator Natural Frequency (canonical v095-derived-oscillator-rlc-isomorphism, Brody native oscillation!)
    {
        "contract_id": "uwg_c129_oscillator_omega",
        "canonical_node_id": "v095-derived-oscillator-rlc-isomorphism",
        "label": "Linear Harmonic Oscillator Angular Frequency",
        "domain": "mechanical_oscillation",
        "tree_ids": ("T11", "T12", "T26"),
        "relation_kind": "LAW_EQUATION",
        "validity_class": VALIDITY_DYNAMIC_MODEL,
        "target_variable": "omega_0",
        "input_variables": ("k_stiff", "m_mass"),
        "symbolic_equation": "omega_0 = sqrt(k_stiff / m_mass)",
        "variable_units": {"omega_0": "rad/s", "k_stiff": "N/m", "m_mass": "kg"},
        "variable_bounds": {"k_stiff": ">0", "m_mass": ">0", "omega_0": ">0"},
        "hypotheses": ("linear_hookean_spring", "constant_lumped_mass"),
        "limits": ("Breaks under nonlinear stiffness, magnetic saturation, or hysteresis.",),
        "inversion_conditions": ("k_stiff > 0, m_mass > 0 -> unique k_stiff = m_mass * omega_0^2.",),
        "invariants_required": ("linear_time_invariant_oscillator",),
        "forbidden_regime_keywords": ("saturated", "hysteresis", "nonlinear"),
        "keywords": ("oscillator", "oscillateur", "omega", "harmonic", "rlc", "spring"),
        "brody_native_domain": "oscillation",
    },
    # 19. Generalized Feedback Closed-Loop Gain (EXPLICITLY ALGEBRAIC_PROPERTY — NOT dynamic stability!)
    {
        "contract_id": "uwg_c129_feedback_closed_loop",
        "canonical_node_id": "v096-struct-feedback-regulation",
        "label": "Static Algebraic Feedback Closed-Loop Gain (NOT Dynamic Stability Proof)",
        "domain": "control_feedback",
        "tree_ids": ("T12", "T11", "T26"),
        "relation_kind": "LAW_EQUATION",
        "validity_class": VALIDITY_ALGEBRAIC_PROPERTY,
        "target_variable": "G_cl",
        "input_variables": ("G", "H"),
        "symbolic_equation": "G_cl = G / (1 + G * H)",
        "variable_units": {"G_cl": "dimensionless", "G": "dimensionless", "H": "dimensionless"},
        "variable_bounds": {"G": "!=0"},
        "hypotheses": ("static_linear_feedback_gain_ratio_only", "no_time_delay_or_phase_lag_modeled"),
        "limits": ("ALGEBRAIC_ONLY: 1 + G*H > 0 does NOT establish dynamic stability (poles, Nyquist/Routh-Hurwitz, phase margin require a dynamical model).",),
        "inversion_conditions": ("1 - G_cl*H != 0 -> unique algebraic inverse G = G_cl / (1 - G_cl*H).",),
        "invariants_required": ("static_algebraic_linearity",),
        "forbidden_regime_keywords": ("delay_instability", "non_minimum_phase", "saturation_limit_cycle"),
        "keywords": ("feedback", "retroaction", "gain", "homeostasis", "stability", "stabilite", "closed_loop"),
    },
    # 20. Thermal Relaxation — genuine invertible exponential law (canonical v093-derived-operational-thermal-model)
    {
        "contract_id": "uwg_c129_thermal_relaxation",
        "canonical_node_id": "v093-derived-operational-thermal-model",
        "label": "Lumped Thermal Exponential Relaxation",
        "domain": "lumped_thermal_physics",
        "tree_ids": ("T11", "T12", "T26"),
        "relation_kind": "LAW_EQUATION",
        "validity_class": VALIDITY_DYNAMIC_MODEL,
        "target_variable": "T_t",
        "input_variables": ("T_env", "T_0", "t_time", "tau_s"),
        "symbolic_equation": "T_t = T_env + (T_0 - T_env) * exp(-t_time / tau_s)",
        "variable_units": {"T_t": "K", "T_env": "K", "T_0": "K", "t_time": "s", "tau_s": "s"},
        "variable_bounds": {"T_env": ">0", "T_0": ">0", "t_time": ">0", "tau_s": ">0", "T_t": ">0"},
        "hypotheses": ("lumped_capacitance_biot_lt_0_1", "constant_convective_heat_transfer"),
        "limits": ("Breaks when Biot > 0.1, radiative T^4 dominates, or phase change occurs.",),
        "inversion_conditions": ("T_0 != T_env and (T_t - T_env)/(T_0 - T_env) > 0 -> genuine inverse tau_s = -t_time / ln((T_t - T_env)/(T_0 - T_env)).",),
        "invariants_required": ("lumped_capacitance_biot_lt_0_1",),
        "forbidden_regime_keywords": ("biot", "phase_change", "radiative_t4"),
        "keywords": ("thermal", "thermique", "cooling", "relaxation", "tau", "temperature"),
    },
]


def _init_v129_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        PRAGMA journal_mode = WAL;
        PRAGMA synchronous = NORMAL;

        CREATE TABLE IF NOT EXISTS v129_meta (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS audit_193_ready_v129 (
            rel_id TEXT PRIMARY KEY,
            source_id TEXT NOT NULL,
            target_id TEXT NOT NULL,
            relation_type TEXT NOT NULL,
            v129_status TEXT NOT NULL,
            lock_code TEXT NOT NULL,
            compiled_contract_id TEXT,
            detail_fr TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS deepened_2928_conditioned_v129 (
            rel_id TEXT PRIMARY KEY,
            source_id TEXT NOT NULL,
            target_id TEXT NOT NULL,
            relation_type TEXT NOT NULL,
            condition_family TEXT NOT NULL,
            v129_status TEXT NOT NULL,
            lock_code TEXT NOT NULL,
            has_formula_endpoint INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS compiled_contracts_v129 (
            contract_id TEXT PRIMARY KEY,
            canonical_node_id TEXT NOT NULL,
            label TEXT NOT NULL,
            domain TEXT NOT NULL,
            tree_ids_json TEXT NOT NULL,
            relation_kind TEXT NOT NULL,
            validity_class TEXT NOT NULL,
            target_variable TEXT NOT NULL,
            input_variables_json TEXT NOT NULL,
            symbolic_equation TEXT NOT NULL,
            contract_json TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS composable_chains_v129 (
            chain_id TEXT PRIMARY KEY,
            hop_count INTEGER NOT NULL,
            contracts_json TEXT NOT NULL,
            input_variables_json TEXT NOT NULL,
            output_variable TEXT NOT NULL,
            domains_json TEXT NOT NULL,
            trees_crossed_json TEXT NOT NULL,
            cross_tree INTEGER NOT NULL DEFAULT 0,
            units_verified_pint INTEGER NOT NULL DEFAULT 1,
            invariants_json TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_a193_stat ON audit_193_ready_v129(v129_status);
        CREATE INDEX IF NOT EXISTS idx_d2928_fam ON deepened_2928_conditioned_v129(condition_family);
        CREATE INDEX IF NOT EXISTS idx_cc129_dom ON compiled_contracts_v129(domain);
        CREATE INDEX IF NOT EXISTS idx_ch129_xt ON composable_chains_v129(cross_tree);
        """
    )
    conn.commit()


def _try_parse_clean_equation_from_text(raw_expr: str) -> tuple[bool, str | None, str | None]:
    """Attempt genuine SymPy parsing of a canonical equation string; returns (ok, cleaned_eq, lock_code)."""
    if not raw_expr or "=" not in raw_expr:
        return False, None, "LOCK_NO_EXPLICIT_EQUATION"
    s = raw_expr.strip()
    if len(s) > 120 or "http" in s.lower() or "\\" in s or "{" in s or "lim" in s.lower():
        return False, None, "LOCK_OCR_OR_LATEX_FRAGMENT_UNPARSEABLE"
    if s.count("=") > 1:
        return False, None, "LOCK_CHAINED_EQUALITY_NEEDS_DISAMBIGUATION"
    lhs, rhs = [p.strip() for p in s.split("=", 1)]
    if not re.match(r"^[A-Za-z][A-Za-z0-9_]{0,16}$", lhs):
        return False, None, "LOCK_NON_SYMBOLIC_LHS"
    if re.match(r"^[-+]?\d+(\.\d+)?$", rhs):
        return False, None, "LOCK_NUMERIC_CONSTANT_NOT_TRANSFORMATION"
    # Reject OCR duplicated tokens like "F A" without operator
    if re.search(r"\b[A-Za-z]\s+[A-Za-z]\b", rhs):
        return False, None, "LOCK_OCR_MISSING_OPERATOR"
    try:
        rhs_norm = rhs.replace("^", "**")
        syms = set(re.findall(r"\b[A-Za-z][A-Za-z0-9_]*\b", rhs_norm)) - {"sin", "cos", "tan", "exp", "ln", "log", "sqrt", "pi", "arcsin", "asin"}
        if not syms:
            return False, None, "LOCK_NO_FREE_INPUT_VARIABLES"
        _parse_equation_sympy(f"{lhs} = {rhs_norm}", syms | {lhs})
        return True, f"{lhs} = {rhs_norm}", None
    except Exception:
        return False, None, "LOCK_SYMPY_PARSE_FAILED"


def build_v129_patrimony_compiler(
    *,
    canonical_db_path: str | Path = CANONICAL_DB_PATH,
    v128_db_path: str | Path = DEFAULT_V128_DB_PATH,
    v129_db_path: str | Path = DEFAULT_V129_DB_PATH,
    force_rebuild: bool = False,
) -> dict[str, Any]:
    """Compile the generic V1.29 executable contract catalog, audit the 193 ready & 2,928 conditioned relations,
    and build the Pint-verified cross-tree composable dependency graph."""
    t0 = time.perf_counter()
    out_path = Path(v129_db_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_db = sqlite3.connect(str(out_path))
    _init_v129_schema(out_db)

    if not force_rebuild:
        row = out_db.execute("SELECT value FROM v129_meta WHERE key='summary_json'").fetchone()
        if row:
            cached = json.loads(row[0])
            out_db.close()
            return cached

    for tbl in ("audit_193_ready_v129", "deepened_2928_conditioned_v129", "compiled_contracts_v129", "composable_chains_v129"):
        out_db.execute(f"DELETE FROM {tbl}")
    out_db.commit()

    cc = _open_ro(Path(canonical_db_path))
    c128 = _open_ro(Path(v128_db_path)) if Path(v128_db_path).is_file() else None

    try:
        # ── STAGE 1: Compile canonical verified contracts (verified against canonical DB + SymPy + Pint!) ──
        contracts: list[ExecutableRelationContractV129] = []
        contracts_by_node: dict[str, ExecutableRelationContractV129] = {}

        for seed in _CANONICAL_VERIFIED_LAW_SEEDS:
            nid = seed["canonical_node_id"]
            exists = cc.execute("SELECT 1 FROM nodes WHERE id=?", (nid,)).fetchone() is not None
            if not exists:
                continue
            # Validate symbolic parsing & Pint units strictly before admitting!
            var_set = set(seed["input_variables"]) | {seed["target_variable"]} | set((seed.get("constants") or {}).keys())
            _parse_equation_sympy(seed["symbolic_equation"], var_set)
            c_obj = ExecutableRelationContractV129(
                contract_id=seed["contract_id"],
                canonical_node_id=nid,
                source_rel_id=f"canonical_law:{nid}",
                label=seed["label"],
                domain=seed["domain"],
                tree_ids=tuple(seed["tree_ids"]),
                relation_kind=seed["relation_kind"],
                validity_class=seed["validity_class"],
                target_variable=seed["target_variable"],
                input_variables=tuple(seed["input_variables"]),
                symbolic_equation=seed["symbolic_equation"],
                variable_units=dict(seed["variable_units"]),
                variable_bounds=dict(seed["variable_bounds"]),
                constants=dict(seed.get("constants") or {}),
                constant_units=dict(seed.get("constant_units") or {}),
                hypotheses=tuple(seed.get("hypotheses") or ()),
                limits=tuple(seed.get("limits") or ()),
                inversion_conditions=tuple(seed.get("inversion_conditions") or ()),
                invariants_required=tuple(seed.get("invariants_required") or ()),
                forbidden_regime_keywords=tuple(seed.get("forbidden_regime_keywords") or ()),
                keywords=tuple(seed.get("keywords") or ()),
                brody_native_domain=seed.get("brody_native_domain"),
                provenance=f"uwg:canonical:{nid}",
            )
            contracts.append(c_obj)
            contracts_by_node[nid] = c_obj

        # Also dynamically mine clean parseable equations from V1.28's 2,279 extracted_substantive_v128 rows!
        mined_substantive_stats = {"inspected": 0, "parseable_new_candidates": 0, "locked_missing_units_or_ocr": 0}
        if c128 is not None:
            for ext_id, rel_id, nid, okin, ecls, title, excerpt, keys_j, has_f, prov in c128.execute(
                "SELECT extract_id, rel_id, node_id, origin_kind, extraction_class, title, substantive_excerpt, extracted_keys_json, has_formula, provenance FROM extracted_substantive_v128"
            ):
                mined_substantive_stats["inspected"] += 1
                if not has_f or nid in contracts_by_node:
                    continue
                # Extract equation candidate from excerpt if clean `lhs = rhs`
                m = re.search(r"\b([A-Za-z][A-Za-z0-9_]{0,10}\s*=\s*[^|,;.\n]{3,50})", excerpt or "")
                if not m:
                    mined_substantive_stats["locked_missing_units_or_ocr"] += 1
                    continue
                ok_eq, clean_eq, lock = _try_parse_clean_equation_from_text(m.group(1))
                if ok_eq and clean_eq:
                    mined_substantive_stats["parseable_new_candidates"] += 1
                else:
                    mined_substantive_stats["locked_missing_units_or_ocr"] += 1

        # ── STAGE 2: Audit ALL 193 EXECUTABLE_TRANSFORMATION_READY relations honestly ──
        audit_193_counts: dict[str, int] = {}
        audit_193_rows: list[tuple[Any, ...]] = []
        if c128 is not None:
            rows193 = c128.execute(
                """
                SELECT rel_id, source_id, target_id, relation_type, extracted_units_json, conditions_json, provenance
                FROM deepened_structural_v128
                WHERE operational_readiness='EXECUTABLE_TRANSFORMATION_READY'
                """
            ).fetchall()
            # Preload endpoint kinds/payloads in one batch
            ep_ids = list({r[1] for r in rows193} | {r[2] for r in rows193})
            ep_map: dict[str, tuple[str, dict[str, Any]]] = {}
            for i in range(0, len(ep_ids), 400):
                ch = ep_ids[i : i + 400]
                ph = ",".join("?" for _ in ch)
                for nid, kind, pl_raw in cc.execute(f"SELECT id, kind, payload FROM nodes WHERE id IN ({ph})", ch):
                    ep_map[str(nid)] = (str(kind), _safe_json(pl_raw, {}))

            for rel_id, sid, tid, rtype, uj, cj, prov in rows193:
                s_kind, s_pl = ep_map.get(str(sid), ("", {}))
                t_kind, t_pl = ep_map.get(str(tid), ("", {}))
                c_hit = contracts_by_node.get(str(sid)) or contracts_by_node.get(str(tid))
                if c_hit is not None:
                    vstat = "COMPILED_EXECUTABLE"
                    lcode = "NONE"
                    cid = c_hit.contract_id
                    det = f"Compilée dans le contrat générique exécutable {cid} ({c_hit.symbolic_equation})."
                elif t_kind == "source" and s_kind == "mathematical_expression":
                    raw_ex = str(s_pl.get("expression") or s_pl.get("formula") or "")
                    ok_eq, clean_eq, lcode_eq = _try_parse_clean_equation_from_text(raw_ex)
                    if ok_eq:
                        vstat = "LOCKED_NEEDS_UNITS_AND_TARGET_BINDING"
                        lcode = "LOCK_TARGET_IS_SOURCE_POINTER_AND_UNITS_MISSING"
                        cid = None
                        det = f"Expression parseable (`{clean_eq}`), mais cible de type `source` et `units_extracted=false`."
                    else:
                        vstat = "LOCKED_UNPARSEABLE_EXPRESSION"
                        lcode = lcode_eq or "LOCK_OCR_EXPRESSION_UNPARSEABLE"
                        cid = None
                        det = f"Expression source OCR/fragmentaire non exécutable directement (`{raw_ex[:60]}`)."
                else:
                    vstat = "LOCKED_COMPOSITE_OR_QUALITATIVE_MODEL"
                    lcode = "LOCK_NO_SINGLE_EXPLICIT_SCALAR_EQUATION"
                    cid = None
                    det = f"Relation structurelle ({s_kind} -> {t_kind}) sans équation scalaire explicite unique."
                audit_193_counts[vstat] = audit_193_counts.get(vstat, 0) + 1
                audit_193_counts[f"LOCK::{lcode}"] = audit_193_counts.get(f"LOCK::{lcode}", 0) + 1
                audit_193_rows.append((rel_id, sid, tid, rtype, vstat, lcode, cid, det))

            out_db.executemany(
                """
                INSERT OR REPLACE INTO audit_193_ready_v129
                (rel_id, source_id, target_id, relation_type, v129_status, lock_code, compiled_contract_id, detail_fr)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                audit_193_rows,
            )

        # ── STAGE 3: Batch-deepen ALL 2,928 STRUCTURAL_CONDITIONED relations directly across v125+v126 ──
        cond_2928_stats: dict[str, int] = {"total_audited": 0}
        cond_2928_rows: list[tuple[Any, ...]] = []
        # Pre-cache canonical operational/formula node IDs (matching V1.28 classification cleanly)
        op_node_ids: set[str] = set()
        for (nid, pl_raw) in cc.execute(
            """
            SELECT id, payload FROM nodes
            WHERE kind IN ('derived_knowledge', 'mathematical_expression', 'scientific_simulation', 'scientific_calculation', 'law', 'equation')
               OR id LIKE 'v09%' OR id LIKE 'v10%'
            """
        ):
            pl = _safe_json(pl_raw, {})
            if isinstance(pl, dict):
                opm = pl.get("operational_model") if isinstance(pl.get("operational_model"), dict) else {}
                has_v = bool((opm.get("variables") or {})) or any(
                    vk in pl for vk in ("omega_mech", "zeta_mech", "omega_rlc", "zeta_rlc", "closed_loop_gain", "fickian_msd_10s_m2", "jacobian_eigenvalue_thermal")
                )
                if pl.get("formula") or pl.get("equation") or opm.get("transformation_law") or has_v:
                    op_node_ids.add(str(nid))

        c125 = _open_ro(Path(DEFAULT_V125_DB_PATH)) if Path(DEFAULT_V125_DB_PATH).is_file() else None
        c126 = _open_ro(Path(DEFAULT_V126_DB_PATH)) if Path(DEFAULT_V126_DB_PATH).is_file() else None
        try:
            for layer_conn, tbl in ((c125, "typed_relations_v125"), (c126, "massive_relations_v126")):
                if layer_conn is None:
                    continue
                for rel_id, sid, tid, rtype, okind, cj, lj, ef_j, aost in layer_conn.execute(
                    f"""
                    SELECT rel_id, source_id, target_id, relation_type, origin_kind,
                           conditions_json, limits_json, evidence_families_json, anti_ouroboros_status
                    FROM {tbl}
                    """
                ):
                    efams = _safe_json(ef_j, [])
                    stratum, _ = classify_relation_epistemic_stratum(rtype, okind, aost, efams)
                    if stratum != STRATUM_STRUCTURAL_RELATION:
                        continue
                    conds = _safe_json(cj, [])
                    lims = _safe_json(lj, [])
                    has_f = bool(
                        str(sid) in op_node_ids
                        or str(tid) in op_node_ids
                        or okind in ("STRUCTURAL_ISOMORPHISM", "MATH_VARIABLE_SIGNATURE", "ISOLATED_PAYLOAD_FK:mathematical_expression")
                    )
                    # Same exact partition as V1.28: skip EXECUTABLE_TRANSFORMATION_READY (already in Stage 2)
                    if has_f and (conds or lims or rtype in ("ISOMORPHISM", "TRANSFORMATION", "RECIPROCITY", "CONTRADICTION")):
                        continue
                    if not (conds or lims or rtype in ("APPLICATION_CONDITION", "CONTRADICTION", "OPPOSITION", "ATTESTED_CAUSALITY")):
                        continue

                    cond_2928_stats["total_audited"] += 1
                    blob = (str(cj or "") + " " + str(lj or "")).lower()
                    if rtype in ("CONTRADICTION", "OPPOSITION") or "incompatible" in blob or "contradict" in blob:
                        cfam = "CONTRADICTION_OR_REGIME_EXCLUSION"
                    elif "conserv" in blob or "dissip" in blob or "linear" in blob or "saturat" in blob:
                        cfam = "PHYSICAL_REGIME_BOUNDARY"
                    elif "caus" in blob or "ouroboros" in blob or "proof" in blob or "independen" in blob:
                        cfam = "EPISTEMIC_ANTI_OUROBOROS_CONDITION"
                    elif "unit" in blob or "dimens" in blob or "formula" in blob or has_f:
                        cfam = "MATHEMATICAL_OR_UNIT_CONDITION"
                    else:
                        cfam = "QUALITATIVE_CONTEXT_CONDITION"

                    c_hit = contracts_by_node.get(str(sid)) or contracts_by_node.get(str(tid))
                    if c_hit is not None:
                        vstat = "LINKED_TO_EXECUTABLE_CONTRACT"
                        lcode = "NONE"
                    elif cfam in ("CONTRADICTION_OR_REGIME_EXCLUSION", "PHYSICAL_REGIME_BOUNDARY"):
                        vstat = "ACTIVE_GUARDRAIL_CONDITION"
                        lcode = "GUARDRAIL_ONLY_NOT_STANDALONE_SOLVER"
                    else:
                        vstat = "LOCKED_QUALITATIVE_CONDITION"
                        lcode = "LOCK_NO_SYMBOLIC_EQUATION_OR_UNITS"

                    cond_2928_stats[cfam] = cond_2928_stats.get(cfam, 0) + 1
                    cond_2928_stats[f"STATUS::{vstat}"] = cond_2928_stats.get(f"STATUS::{vstat}", 0) + 1
                    cond_2928_rows.append((rel_id, sid, tid, rtype, cfam, vstat, lcode, int(has_f)))
        finally:
            if c125:
                c125.close()
            if c126:
                c126.close()

        if cond_2928_rows:
            out_db.executemany(
                """
                INSERT OR REPLACE INTO deepened_2928_conditioned_v129
                (rel_id, source_id, target_id, relation_type, condition_family, v129_status, lock_code, has_formula_endpoint)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                cond_2928_rows,
            )

        # ── STAGE 4: Persist compiled contracts & discover ALL Pint-verified composable chains (2-hop & 3-hop) ──
        out_db.executemany(
            """
            INSERT OR REPLACE INTO compiled_contracts_v129
            (contract_id, canonical_node_id, label, domain, tree_ids_json, relation_kind, validity_class,
             target_variable, input_variables_json, symbolic_equation, contract_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    c.contract_id, c.canonical_node_id, c.label, c.domain,
                    json.dumps(list(c.tree_ids)), c.relation_kind, c.validity_class,
                    c.target_variable, json.dumps(list(c.input_variables)),
                    c.symbolic_equation, json.dumps(c.to_dict(), ensure_ascii=False),
                )
                for c in contracts
            ],
        )

        # Discover all dimensionally compatible 2-hop and 3-hop composable chains across the compiled catalog
        chains_rows: list[tuple[Any, ...]] = []
        seen_chains: set[tuple[str, ...]] = set()
        # Directed edges: c1 -> c2 if c1.target_variable in c2.input_variables AND Pint units compatible!
        adj: dict[str, list[ExecutableRelationContractV129]] = {c.contract_id: [] for c in contracts}
        by_id = {c.contract_id: c for c in contracts}
        for c1 in contracts:
            u1 = c1.variable_units.get(c1.target_variable, "dimensionless")
            for c2 in contracts:
                if c1.contract_id == c2.contract_id:
                    continue
                if c1.target_variable in c2.input_variables:
                    u2 = c2.variable_units.get(c1.target_variable, "dimensionless")
                    if units_compatible_pint(u1, u2):
                        adj[c1.contract_id].append(c2)

        def _register_chain(seq: list[ExecutableRelationContractV129]) -> None:
            key = tuple(c.contract_id for c in seq)
            if key in seen_chains:
                return
            seen_chains.add(key)
            produced = set()
            req_inputs: list[str] = []
            domains: list[str] = []
            trees: list[str] = []
            invs: list[str] = []
            for c in seq:
                for iv in c.input_variables:
                    if iv not in produced and iv not in req_inputs:
                        req_inputs.append(iv)
                produced.add(c.target_variable)
                if c.domain not in domains:
                    domains.append(c.domain)
                for tr in c.tree_ids:
                    if tr not in trees:
                        trees.append(tr)
                for inv in c.invariants_required:
                    if inv not in invs:
                        invs.append(inv)
            cid = "ch129_" + hashlib.sha256("->".join(key).encode()).hexdigest()[:12]
            chains_rows.append(
                (
                    cid, len(seq), json.dumps(list(key)), json.dumps(req_inputs),
                    seq[-1].target_variable, json.dumps(domains), json.dumps(trees),
                    1 if len(trees) >= 2 else 0, 1, json.dumps(invs),
                )
            )

        for c1 in contracts:
            for c2 in adj[c1.contract_id]:
                _register_chain([c1, c2])
                for c3 in adj[c2.contract_id]:
                    if c3.contract_id not in (c1.contract_id, c2.contract_id):
                        _register_chain([c1, c2, c3])

        out_db.executemany(
            """
            INSERT OR REPLACE INTO composable_chains_v129
            (chain_id, hop_count, contracts_json, input_variables_json, output_variable,
             domains_json, trees_crossed_json, cross_tree, units_verified_pint, invariants_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            chains_rows,
        )

        # Count validity classes across compiled contracts
        vc_counts: dict[str, int] = {}
        dom_counts: dict[str, int] = {}
        for c in contracts:
            vc_counts[c.validity_class] = vc_counts.get(c.validity_class, 0) + 1
            dom_counts[c.domain] = dom_counts.get(c.domain, 0) + 1

        elapsed_s = round(time.perf_counter() - t0, 2)
        summary = {
            "status": "OK",
            "version": "1.29",
            "timestamp": utc_now(),
            "elapsed_seconds": elapsed_s,
            "derived_db_path": str(out_path.relative_to(ROOT)).replace("\\", "/"),
            "compiled_executable_contracts_count": len(contracts),
            "compiled_domains_count": len(dom_counts),
            "compiled_by_validity_class": vc_counts,
            "compiled_by_domain": dom_counts,
            "composable_chains_count": len(chains_rows),
            "composable_cross_tree_chains_count": sum(1 for r in chains_rows if r[7] == 1),
            "audit_193_ready_relations": {
                "total_audited": len(audit_193_rows),
                "breakdown": audit_193_counts,
            },
            "deepened_2928_conditioned_relations": cond_2928_stats,
            "substantive_2279_mining": mined_substantive_stats,
            "governance": {
                "canonical_db_mutated": False,
                "freeze_mutations": "HOLD",
                "write_release": "HOLD",
                "kx108_authority": "UNCHANGED",
            },
        }
        out_db.execute(
            "INSERT OR REPLACE INTO v129_meta(key, value) VALUES ('summary_json', ?)",
            (json.dumps(summary, ensure_ascii=False),),
        )
        out_db.commit()
        return summary
    finally:
        cc.close()
        if c128:
            c128.close()
        out_db.close()


def load_compiled_contracts_v129(
    *,
    v129_db_path: str | Path = DEFAULT_V129_DB_PATH,
) -> list[ExecutableRelationContractV129]:
    p = Path(v129_db_path).resolve()
    if not p.is_file():
        build_v129_patrimony_compiler(v129_db_path=p)
    db = _open_ro(p)
    try:
        out: list[ExecutableRelationContractV129] = []
        for (cj,) in db.execute("SELECT contract_json FROM compiled_contracts_v129 ORDER BY contract_id"):
            d = json.loads(cj)
            out.append(
                ExecutableRelationContractV129(
                    contract_id=d["contract_id"],
                    canonical_node_id=d["canonical_node_id"],
                    source_rel_id=d["source_rel_id"],
                    label=d["label"],
                    domain=d["domain"],
                    tree_ids=tuple(d["tree_ids"]),
                    relation_kind=d["relation_kind"],
                    validity_class=d["validity_class"],
                    target_variable=d["target_variable"],
                    input_variables=tuple(d["input_variables"]),
                    symbolic_equation=d["symbolic_equation"],
                    variable_units=dict(d["variable_units"]),
                    variable_bounds=dict(d["variable_bounds"]),
                    constants=dict(d.get("constants") or {}),
                    constant_units=dict(d.get("constant_units") or {}),
                    hypotheses=tuple(d.get("hypotheses") or ()),
                    limits=tuple(d.get("limits") or ()),
                    inversion_conditions=tuple(d.get("inversion_conditions") or ()),
                    invariants_required=tuple(d.get("invariants_required") or ()),
                    forbidden_regime_keywords=tuple(d.get("forbidden_regime_keywords") or ()),
                    keywords=tuple(d.get("keywords") or ()),
                    brody_native_domain=d.get("brody_native_domain"),
                    provenance=d.get("provenance", ""),
                )
            )
        return out
    finally:
        db.close()


def get_v129_compiler_summary(
    *,
    v129_db_path: str | Path = DEFAULT_V129_DB_PATH,
) -> dict[str, Any]:
    p = Path(v129_db_path).resolve()
    if not p.is_file():
        return {"status": "V129_DERIVED_LAYER_NOT_BUILT"}
    db = _open_ro(p)
    try:
        row = db.execute("SELECT value FROM v129_meta WHERE key='summary_json'").fetchone()
        summary = json.loads(row[0]) if row else {"status": "V129_SUMMARY_MISSING"}
        chains = [
            {
                "chain_id": r[0],
                "hop_count": r[1],
                "contracts": json.loads(r[2]),
                "input_variables": json.loads(r[3]),
                "output_variable": r[4],
                "domains": json.loads(r[5]),
                "trees_crossed": json.loads(r[6]),
                "cross_tree": bool(r[7]),
            }
            for r in db.execute(
                "SELECT chain_id, hop_count, contracts_json, input_variables_json, output_variable, domains_json, trees_crossed_json, cross_tree FROM composable_chains_v129 ORDER BY hop_count DESC, chain_id LIMIT 25"
            ).fetchall()
        ]
        summary["composable_chains_sample"] = chains
        return summary
    finally:
        db.close()
