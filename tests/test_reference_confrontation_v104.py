"""Tests for UWG V1.04 Analytical & Reference-Constant Confrontation."""
from __future__ import annotations

import math

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def test_v104_reference_confrontation_v089_v091_v094_v095():
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v104-ref")

        # 1. Solar constant & planetary radiative equilibrium (IAU 2012 TSI ~1361 W/m^2)
        s89 = eng.registry.invoke("science.novel_compositions_v089.exec_v089", ctx, {})
        tsi = s89["derived_1au_solar_constant_w_m2"]
        rel_err_tsi = abs(tsi - 1361.0) / 1361.0
        assert rel_err_tsi < 0.005
        assert 254.0 < s89["derived_planetary_t_eq_k"] < 256.0
        assert s89["empirical_validation_claimed"] is False

        # 2. Gibbs free energy thermodynamic identity: Delta G = -R * T * ln(K_eq)
        s91 = eng.registry.invoke(
            "science.bio_history_interdisciplinary_v091.exec_v091",
            ctx,
            {"read_only_fast": True},
        )
        dg = s91["gibbs_delta_g_j_mol"]
        keq = s91["equilibrium_constant_k_eq"]
        dg_from_keq = -8.314462618 * 298.15 * math.log(keq)
        assert abs(dg - dg_from_keq) < 5.0

        # 3. Dynamical coupling & oscillator-RLC isomorphism residuals
        s94 = eng.registry.invoke(
            "model.dynamical_coupling_v094.exec_v094",
            ctx,
            {"persist": False, "read_only_fast": True},
        )
        assert s94["global_equivalence_claimed"] is False
        assert s94["linearization_residual_at_2d"] > 0.0

        s95 = eng.registry.invoke(
            "generalization.cross_domain_and_network_v095.exec_v095",
            ctx,
            {"persist": False, "read_only_fast": True},
        )
        assert s95["compatible_method_transfer"]["residual"] < 1e-6
        assert s95["incompatible_method_transfer"]["transferred"] is False
    finally:
        eng.close()
