#!/usr/bin/env python3
"""
Automated mathematical & invariant verification tests for the v6 scenario model.
"""
from __future__ import annotations

from dataclasses import replace
import math
from model import (
    ModelConfig,
    run_full_model,
    fit_historical_calibrations,
    jeffreys_zero_failure_stats,
    poisson_tail_rate_for_target,
    L_HALF_COEFF_256,
    GLV_POLLARD_BITS,
)


def test_deterministic_reproducibility():
    cfg = replace(ModelConfig(), n_paths=2000, seed=12345)
    r1 = run_full_model(cfg)
    r2 = run_full_model(cfg)
    assert r1["cdfs_end_of_year"] == r2["cdfs_end_of_year"]


def test_monotonicity_hierarchies_and_attribution_sum():
    cfg = replace(ModelConfig(), n_paths=5000, seed=20270102)
    res = run_full_model(cfg)
    cdfs = res["cdfs_end_of_year"]
    yrs = res["calendar_years"]

    for name, series in cdfs.items():
        prev = 0.0
        for y in yrs:
            v = series[y]
            assert 0.0 <= v <= 1.0, f"{name} out of [0,1] at {y}: {v}"
            assert v >= prev - 1e-12, f"{name} decreased at {y}: {v} < {prev}"
            prev = v

    for y in yrs:
        assert cdfs["ecdlp_quantum_mempool"][y] <= cdfs["ecdlp_quantum_static"][y] + 1e-12
        assert cdfs["ecdlp_classical_feasible_64"][y] <= cdfs["ecdlp_classical_feasible_80"][y] + 1e-12
        assert cdfs["ecdlp_classical_feasible_80"][y] <= cdfs["ecdlp_classical_beats_rho"][y] + 1e-12
        p_q = cdfs["ecdlp_quantum_static"][y]
        p_c = cdfs["ecdlp_classical_feasible_80"][y]
        p_j = cdfs["joint_ecdlp_static"][y]
        assert p_j >= max(p_q, p_c) - 1e-12
        assert p_j <= p_q + p_c + 1e-12
        assert cdfs["joint_ecdlp_plus_exog_pre"][y] >= p_j - 1e-12

    attr = res["first_break_attribution_ecdlp_by_end_2045"]
    if attr["n_broken_paths"] > 0:
        assert abs(attr["sum_check"] - 1.0) < 1e-12


def test_epistemic_prior_monotonicity():
    low = run_full_model(replace(ModelConfig(), n_paths=5000, seed=99, ecdlp_zhang_valid_prior=0.0))
    high = run_full_model(replace(ModelConfig(), n_paths=5000, seed=99, ecdlp_zhang_valid_prior=0.25))
    assert high["quantiles"]["ecdlp_classical_beats_rho"]["p_end_2035"] > low["quantiles"]["ecdlp_classical_beats_rho"]["p_end_2035"]
    assert high["quantiles"]["ecdlp_classical_feasible_80"]["p_end_2040"] >= low["quantiles"]["ecdlp_classical_feasible_80"]["p_end_2040"]


def test_lean_subexponential_and_poisson_consistency():
    assert L_HALF_COEFF_256 * math.sqrt(12.0) > 151.0
    assert 87.0 < L_HALF_COEFF_256 * 2.0 < 88.0
    assert 2.92 < 128.0 / L_HALF_COEFF_256 < 2.93
    assert 1.82 < 80.0 / L_HALF_COEFF_256 < 1.83
    assert 126.7 < GLV_POLLARD_BITS < 126.8
    lam26 = poisson_tail_rate_for_target(26, 0.15)
    assert 20.0 < lam26 < 21.5


def test_google_reconciliation_cns_and_jeffreys():
    cal = fit_historical_calibrations()
    g = cal["google_mar2026_reconciliation"]
    assert 400_000.0 < g["calibrated_phys_qubits_at_p1e3"] < 500_000.0
    assert 600_000.0 < g["deterministic_baseline_2027_phys_qubits"] < 620_000.0
    j25 = jeffreys_zero_failure_stats(25.0, 0.95)
    j41 = jeffreys_zero_failure_stats(41.0, 0.95)
    assert abs(j25["posterior_mean"] - 0.5 / 26.0) < 1e-12
    assert 0.070 < j25["upper_95_credible_bound"] < 0.078
    assert 0.043 < j41["upper_95_credible_bound"] < 0.048
    res = run_full_model(replace(ModelConfig(), n_paths=500, seed=7))
    cns = res["quantum_sha256_analytical"]
    assert cns["cns_collision_years_1M_crqc_M35_scaling"] < cns["cns_collision_years_single_crqc"]
    assert cns["cns_collision_years_1M_crqc_linear_optimistic"] > 1.0e10


def main():
    for fn in [
        test_deterministic_reproducibility,
        test_monotonicity_hierarchies_and_attribution_sum,
        test_epistemic_prior_monotonicity,
        test_lean_subexponential_and_poisson_consistency,
        test_google_reconciliation_cns_and_jeffreys,
    ]:
        fn()
        print(f"PASS: {fn.__name__}")
    print("All 5 verification tests passed.")


if __name__ == "__main__":
    main()
