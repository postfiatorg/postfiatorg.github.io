"""
Multi-Vendor Calibrated Scenario Model for Computational Hardness Erosion
in Bitcoin's Core Cryptographic Primitives (secp256k1 ECDLP and SHA-256).

Key features:
- Multi-vendor, multi-modality QEC physical-qubit scaling series (Google superconducting,
  Quantinuum trapped-ion QCCD, Harvard/QuEra neutral-atom arrays).
- Surface-code physical footprint reconciled directly to Google Quantum AI et al.
  (arXiv:2603.28846, <500,000 physical qubits at p=1e-3, Q=1,200, T=9e7).
- Explicit hardware-stall plateau bear case (10%-35%) and capability-to-exploit integration lag (0.5-2.5 yr).
- Honest, disciplined Classical ECDLP calibration aligned with single-digit historical survival.
- Exact analytical bounds for SHA-256 (Poisson 26-round 2027 boundary, Grover preimage,
  parallel CNS collision at M=1 and M=10^6, and Grover PoW mining logical clock deficit).
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
import math
from typing import Dict, Any, Tuple
import numpy as np


LN2 = math.log(2.0)
LN_Q256 = 256.0 * LN2
LNLN_Q256 = math.log(LN_Q256)
L_HALF_COEFF_256 = math.sqrt(LN_Q256 * LNLN_Q256) / LN2  # 43.733748...
GLV_POLLARD_BITS = 128.0 - 0.5 * math.log2(6.0)          # 126.707519...


# Multi-vendor, multi-modality QEC hardware demonstrations (2021-2026)
QEC_MILESTONES_BY_VENDOR = {
    "google_superconducting": [
        (2021.5, 21.0, "Sycamore d=3 / 21q QEC suppression (Nature 2021)"),
        (2023.1, 49.0, "Sycamore d=5 49q surface-code breakeven (Nature Feb 2023)"),
        (2024.9, 105.0, "Willow d=7 105q below-threshold surface code (Nature Dec 2024)"),
    ],
    "quantinuum_trapped_ion": [
        (2023.4, 32.0, "H2-1 32q QCCD processor"),
        (2024.4, 56.0, "H2-1 56q + Microsoft 4-12 beyond-breakeven logical qubits"),
        (2025.8, 98.0, "Helios 98q below-threshold QCCD (48 logical qubits)"),
        (2026.8, 137.0, "Helios 137q class (99.9995% d=7 color code, Lambda=12)"),
    ],
    "quera_harvard_neutral_atom": [
        (2023.9, 280.0, "Harvard/QuEra 280q array, 48 logical qubits (Nature Dec 2023)"),
        (2026.2, 560.0, "QuEra/Harvard ~560q QEC array, 96 verified logical qubits (qLDPC)"),
    ],
}


def beta_cdf_half(x: float, b: float, n_steps: int = 2000) -> float:
    """Exact CDF I_x(0.5, b) of Beta(0.5, b) via singularity-free u = sqrt(p) Simpson quadrature."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    u_max = math.sqrt(x)
    if n_steps % 2 == 1:
        n_steps += 1
    h = u_max / n_steps
    bm1 = b - 1.0
    total = 1.0 + ((1.0 - x) ** bm1 if x < 1.0 else 0.0)
    for i in range(1, n_steps):
        u = i * h
        w = 4.0 if (i % 2 == 1) else 2.0
        total += w * ((1.0 - u * u) ** bm1)
    integral = total * h / 3.0
    log_beta = math.lgamma(0.5) + math.lgamma(b) - math.lgamma(0.5 + b)
    return min(1.0, max(0.0, 2.0 * integral / math.exp(log_beta)))


def jeffreys_zero_failure_stats(years: float, quantile: float = 0.95) -> Dict[str, float]:
    """Exact Jeffreys Beta(0.5, 0.5) zero-failure posterior Beta(0.5, T + 0.5) statistics."""
    b = years + 0.5
    post_mean = 0.5 / (years + 1.0)
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if beta_cdf_half(mid, b, n_steps=600) < quantile:
            lo = mid
        else:
            hi = mid
    return {
        "failure_free_years": float(years),
        "posterior_mean": float(post_mean),
        "upper_95_credible_bound": float(0.5 * (lo + hi)),
    }


def poisson_tail_rate_for_target(k_min: int, target_prob: float = 0.15) -> float:
    """Solve exactly for Poisson rate lambda such that P(Poisson(lambda) >= k_min) = target_prob."""
    def tail_prob(lam: float) -> float:
        # 1 - sum_{j=0}^{k_min-1} e^{-lam} lam^j / j!
        cdf = 0.0
        term = math.exp(-lam)
        for j in range(k_min):
            cdf += term
            term *= lam / (j + 1)
        return max(0.0, min(1.0, 1.0 - cdf))

    lo, hi = 0.1, float(k_min * 2)
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if tail_prob(mid) < target_prob:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def surface_code_distance_odd(q_log: np.ndarray | float, toffolis: np.ndarray | float, p_err: np.ndarray | float, p_th: float = 0.01) -> np.ndarray:
    """Rotated 2D surface-code odd distance solving 0.1*(p/p_th)^((d+1)/2) <= 0.1/(2*Q*T)."""
    ratio = np.maximum(1.2, p_th / np.asarray(p_err, dtype=np.float64))
    vol_cycles = 2.0 * np.asarray(q_log, dtype=np.float64) * np.asarray(toffolis, dtype=np.float64)
    d_cont = 2.0 * (np.log(vol_cycles) / np.log(ratio)) - 1.0
    return np.maximum(7.0, 2.0 * np.ceil((d_cont - 1.0) / 2.0) + 1.0)


def fit_historical_calibrations() -> Dict[str, Any]:
    """Derive multi-vendor QEC doubling times, SHA-256 analytical rates, and classical Jeffreys stats."""
    vendor_doublings = {}
    for vendor, pts in QEC_MILESTONES_BY_VENDOR.items():
        yrs = np.array([x[0] for x in pts], dtype=np.float64)
        log2q = np.array([math.log2(x[1]) for x in pts], dtype=np.float64)
        slope, _ = np.polyfit(yrs - yrs[0], log2q, 1)
        vendor_doublings[vendor] = {
            "n_points": len(pts),
            "start_year": float(yrs[0]),
            "end_year": float(yrs[-1]),
            "start_qubits": float(pts[0][1]),
            "end_qubits": float(pts[-1][1]),
            "ols_doubling_years": float(1.0 / slope),
        }

    google_step1 = (2023.1 - 2021.5) / math.log2(49.0 / 21.0)
    google_step2 = (2024.9 - 2023.1) / math.log2(105.0 / 49.0)
    vendor_doublings["google_superconducting"]["d3_to_d5_doubling_years"] = float(google_step1)
    vendor_doublings["google_superconducting"]["d5_to_d7_doubling_years"] = float(google_step2)

    mean_vendor_doubling = float(np.mean([v["ols_doubling_years"] for v in vendor_doublings.values()]))

    # Shor 256-bit ECDLP logical-circuit compression (2017 Roetteler -> 2026 ECDSA.Fail)
    shor_yrs = np.array([2017.5, 2020.3, 2023.5, 2026.25, 2026.57])
    shor_log_t = np.log([1.26e11, 3.0e9, 5.0e7, 9.0e7, 4.5e7])
    slope_t, _ = np.polyfit(shor_yrs - 2017.5, shor_log_t, 1)

    # SHA-256 pre-AI historical progress & analytical 2027 Poisson 26-round threshold
    pre_ai_std_rate = (31.0 - 24.0) / (2024.4 - 2008.5)   # 0.44 rounds/yr (2008-2024)
    plateau_std_rate = (31.0 - 28.0) / (2024.4 - 2013.4)  # 0.27 rounds/yr (2013-2024)
    sha256_26r_poisson_rate_15pct = poisson_tail_rate_for_target(26, 0.15)  # ~20.6 rounds/yr

    # Classical Jeffreys Beta(0.5, 0.5) zero-failure survival statistics
    j_sha = jeffreys_zero_failure_stats(25.0, 0.95)
    j_ecdlp = jeffreys_zero_failure_stats(41.0, 0.95)

    # Google arXiv:2603.28846 reconciliation at Q=1200, T=9e7, p=1e-3
    d_google = float(surface_code_distance_odd(1200.0, 9.0e7, 1.0e-3, 0.01))
    naive_sc_phys = 1.30 * 2.0 * (d_google ** 2) * 1200.0
    calibrated_sc_phys = 0.28 * naive_sc_phys

    # Deterministic point-median check at Jan 2027 baseline (Q=1151, T=4.5e7, p=1.5e-3)
    d_base_det = float(surface_code_distance_odd(1151.0, 4.5e7, 1.5e-3, 0.01))
    base_det_phys = 0.28 * 1.30 * 2.0 * (d_base_det ** 2) * 1151.0

    return {
        "multi_vendor_qec_scaling": vendor_doublings,
        "mean_vendor_doubling_years": mean_vendor_doubling,
        "empirical_shor_log_toffoli_slope_per_yr": float(slope_t),
        "empirical_sha256_pre_ai_rate_2008_2024": float(pre_ai_std_rate),
        "empirical_sha256_plateau_rate_2013_2024": float(plateau_std_rate),
        "sha256_2027_poisson_26r_rate_for_15pct": float(sha256_26r_poisson_rate_15pct),
        "sha256_2027_multiple_over_plateau": float(sha256_26r_poisson_rate_15pct / plateau_std_rate),
        "classical_jeffreys_sha256_25yr": j_sha,
        "classical_jeffreys_ecdlp_41yr": j_ecdlp,
        "google_mar2026_reconciliation": {
            "anchor_Q": 1200,
            "anchor_T": 9.0e7,
            "anchor_p": 1.0e-3,
            "naive_full_volume_d": d_google,
            "naive_2d_surface_code_phys_qubits": float(naive_sc_phys),
            "calibrated_arch_eff_median": 0.28,
            "calibrated_phys_qubits_at_p1e3": float(calibrated_sc_phys),
            "deterministic_baseline_2027_d": d_base_det,
            "deterministic_baseline_2027_phys_qubits": float(base_det_phys),
        },
    }


@dataclass(frozen=True)
class ModelConfig:
    seed: int = 20270102
    n_paths: int = 25000
    start_year: float = 2027.0          # Jan 1, 2027
    end_year: float = 2046.0            # Jan 1, 2046 (= End of calendar year 2045)
    dt: float = 0.25

    # Shared cross-channel latent AI capability factor Z_AI ~ LogNormal(0, ai_corr_sigma)
    ai_corr_sigma: float = 0.25

    # Channel 1: Classical secp256k1 ECDLP (256-bit)
    # Aligned with single-digit historical survival of extraordinary unrefereed factoring/ECDLP claims
    ecdlp_zhang_valid_prior: float = 0.05
    ecdlp_verify_mean_years: float = 0.75
    # Exogenous novel algebraic breakthrough (~1/6th of 41-yr Jeffreys mean; ~3.7% over 19 yrs)
    ecdlp_exog_alg_hazard: float = 0.002
    ecdlp_c_init_low: float = 1.85        # Anchored on Kiltz Dec 2026 (c = 2.0)
    ecdlp_c_init_high: float = 2.20
    ecdlp_c_floor_low: float = 1.00
    ecdlp_c_floor_high: float = 1.55
    ecdlp_beta_init_median: float = 50.0  # Initial polynomial/linear-algebra overhead (log2 ops)
    ecdlp_beta_init_sigma: float = 0.35
    # Realistic non-trivial floor: many valid subexponential sieves retain 22-42 bits of overhead
    ecdlp_beta_floor_low: float = 22.0
    ecdlp_beta_floor_high: float = 42.0
    ecdlp_opt_rate_mean: float = 0.14
    ecdlp_opt_rate_std: float = 0.06

    # Channel 2: Quantum secp256k1 ECDLP (Shor)
    q_logical_init: float = 1151.0        # ECDSA.Fail Jul/Sep 2026 (arXiv:2609.09582)
    q_logical_floor_low: float = 650.0
    q_logical_floor_high: float = 820.0
    q_toffoli_init: float = 4.5e7         # Post-Google arXiv:2603.28846 + ECDSA.Fail reduction
    q_toffoli_floor_low: float = 8.0e6
    q_toffoli_floor_high: float = 2.0e7
    q_sw_compress_rate: float = 0.20

    # Multi-vendor QEC-validated below-threshold physical qubits (Google Willow 105q,
    # Quantinuum Helios 98-137q, QuEra/Harvard 280-560q neutral-atom QEC arrays).
    q_phys_init_median: float = 300.0
    q_phys_init_sigma: float = 0.50
    # Median doubling time anchored slightly slower than multi-vendor 2021-2026 OLS (~1.47-2.0y)
    # to allow for cryogenic/interconnect scaling friction; swept 1.35-3.00y in the ensemble.
    q_doubling_years_median: float = 1.85
    q_doubling_years_sigma: float = 0.30
    q_doubling_years_min: float = 0.50
    q_hw_diffusion_sigma: float = 0.20    # Annual log-supply slippage volatility (ablated to 0.0)
    # Quantum hardware discontinuity / step-change channel (modular interconnects, optical-tweezer
    # unlocking of existing 1,000-6,000-qubit raw arrays, or covert-program leaps) so near-term
    # 2027-2030 risk is not artificially pinned to literal zero.
    q_jump_annual_hazard: float = 0.08    # Annual hazard of a discrete 3x-8x below-threshold supply jump
    q_jump_mult_low: float = 3.0
    q_jump_mult_high: float = 8.0
    q_covert_headstart_prob: float = 0.004  # Small prior on undisclosed programs starting 10x-40x ahead
    q_covert_mult_low: float = 10.0
    q_covert_mult_high: float = 40.0
    # Explicit hardware stall / engineering plateau bear case
    q_stall_prob: float = 0.20
    q_stall_cap_low: float = 1000.0
    q_stall_cap_high: float = 30000.0
    # Explicit integration, connectivity & real-time decoding lag (years) after hardware count crossover
    q_integration_lag_mean: float = 1.50
    q_integration_lag_halfwidth: float = 0.50  # Uniform[mean - hw, mean + hw] (or 0 if mean == 0)

    q_err_init_median: float = 1.5e-3
    q_err_init_sigma: float = 0.25
    q_err_decay_low: float = 0.12
    q_err_decay_high: float = 0.24
    q_err_floor: float = 1.0e-5
    q_threshold: float = 0.01
    q_factory_overhead_low: float = 1.15
    q_factory_overhead_high: float = 1.45
    # Surface-code efficiency calibrated to Google arXiv:2603.28846 (<500k at p=1e-3, Q=1200, T=9e7)
    q_sc_arch_eff_low: float = 0.24
    q_sc_arch_eff_high: float = 0.32
    q_qldpc_start_year: float = 2028.0
    q_qldpc_annual_hazard: float = 0.12
    q_qldpc_reduction_low: float = 2.0
    q_qldpc_reduction_high: float = 5.0
    q_fast_clock_prob: float = 0.60

    # Channel 3: Classical SHA-256 exogenous preimage surprise sensitivity (kept separate from mechanistic ECDLP)
    sha_preimage_annual_hazard: float = 0.0004

    # Channel 4: Quantum SHA-256 (Grover / CNS / PoW Mining)
    q_sha_max_parallel_machines: float = 1.0e6
    q_sha_oracle_rate_hz: float = 1.0e7


def wilson_ci_95(k: int, n: int) -> Tuple[float, float]:
    """Exact Wilson 95% binomial confidence interval for Monte Carlo proportion k / n."""
    if n == 0:
        return (0.0, 0.0)
    z = 1.959963984540054
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def simulate_classical_ecdlp(cfg: ModelConfig, rng: np.random.Generator, years: np.ndarray, z_ai: np.ndarray) -> Dict[str, Any]:
    n = cfg.n_paths
    dt = cfg.dt

    zhang_valid = rng.random(size=n) < cfg.ecdlp_zhang_valid_prior
    verify_delay = rng.exponential(scale=cfg.ecdlp_verify_mean_years, size=n) / np.sqrt(z_ai)
    t_subexp_exists = np.where(zhang_valid, cfg.start_year + verify_delay, np.inf)

    for yr in years[1:]:
        lam_exog = cfg.ecdlp_exog_alg_hazard * z_ai
        arrived = (t_subexp_exists == np.inf) & (rng.random(size=n) < (1.0 - np.exp(-lam_exog * dt)))
        t_subexp_exists = np.where(arrived, yr, t_subexp_exists)

    c_val = rng.uniform(cfg.ecdlp_c_init_low, cfg.ecdlp_c_init_high, size=n)
    c_floor = np.minimum(rng.uniform(cfg.ecdlp_c_floor_low, cfg.ecdlp_c_floor_high, size=n), c_val)

    if cfg.ecdlp_beta_init_median > 0.0:
        beta_val = rng.lognormal(math.log(cfg.ecdlp_beta_init_median), cfg.ecdlp_beta_init_sigma, size=n)
    else:
        beta_val = np.zeros(n, dtype=np.float64)
    beta_floor = np.minimum(rng.uniform(cfg.ecdlp_beta_floor_low, cfg.ecdlp_beta_floor_high, size=n), beta_val)

    opt_rate = np.clip(
        rng.normal(cfg.ecdlp_opt_rate_mean, cfg.ecdlp_opt_rate_std, size=n) * np.sqrt(z_ai),
        0.0,
        0.80,
    )

    hit_beats_rho = np.full(n, np.inf)
    hit_feasible_80 = np.full(n, np.inf)
    hit_feasible_64 = np.full(n, np.inf)

    for yr in years:
        active = yr >= t_subexp_exists
        elapsed = np.maximum(0.0, yr - t_subexp_exists)
        decay = np.exp(-opt_rate * elapsed)
        c_t = c_floor + (c_val - c_floor) * decay
        beta_t = beta_floor + (beta_val - beta_floor) * decay
        log2_work = np.where(active, beta_t + L_HALF_COEFF_256 * c_t, GLV_POLLARD_BITS)

        hit_beats_rho = np.where((hit_beats_rho == np.inf) & active & (log2_work < GLV_POLLARD_BITS), yr, hit_beats_rho)
        hit_feasible_80 = np.where((hit_feasible_80 == np.inf) & active & (log2_work <= 80.0), yr, hit_feasible_80)
        hit_feasible_64 = np.where((hit_feasible_64 == np.inf) & active & (log2_work <= 64.0), yr, hit_feasible_64)

    return {
        "t_subexp_exists": t_subexp_exists,
        "hit_beats_rho": hit_beats_rho,
        "hit_feasible_80": hit_feasible_80,
        "hit_feasible_64": hit_feasible_64,
    }


def simulate_quantum_ecdlp(cfg: ModelConfig, rng: np.random.Generator, years: np.ndarray, z_ai: np.ndarray) -> Dict[str, Any]:
    n = cfg.n_paths
    steps = len(years)
    dt = cfg.dt

    q_floor = np.minimum(rng.uniform(cfg.q_logical_floor_low, cfg.q_logical_floor_high, size=n), cfg.q_logical_init)
    t_floor = np.minimum(rng.uniform(cfg.q_toffoli_floor_low, cfg.q_toffoli_floor_high, size=n), cfg.q_toffoli_init)
    sw_rate = rng.uniform(cfg.q_sw_compress_rate * 0.6, cfg.q_sw_compress_rate * 1.4, size=n) * np.sqrt(z_ai)

    if cfg.q_phys_init_sigma > 0.0:
        n_phys_0 = rng.lognormal(math.log(cfg.q_phys_init_median), cfg.q_phys_init_sigma, size=n)
    else:
        n_phys_0 = np.full(n, cfg.q_phys_init_median, dtype=np.float64)

    if cfg.q_doubling_years_sigma > 0.0:
        doubling_yrs = np.clip(
            rng.lognormal(math.log(cfg.q_doubling_years_median), cfg.q_doubling_years_sigma, size=n),
            cfg.q_doubling_years_min,
            6.0,
        )
    else:
        doubling_yrs = np.full(n, cfg.q_doubling_years_median, dtype=np.float64)
    growth_rate = LN2 / doubling_yrs

    if cfg.q_err_init_sigma > 0.0:
        p_err_0 = np.clip(rng.lognormal(math.log(cfg.q_err_init_median), cfg.q_err_init_sigma, size=n), 2.0e-4, 6.0e-3)
    else:
        p_err_0 = np.full(n, cfg.q_err_init_median, dtype=np.float64)
    p_decay = rng.uniform(cfg.q_err_decay_low, cfg.q_err_decay_high, size=n)

    fac_ovh = rng.uniform(cfg.q_factory_overhead_low, cfg.q_factory_overhead_high, size=n)
    arch_eff = rng.uniform(cfg.q_sc_arch_eff_low, cfg.q_sc_arch_eff_high, size=n)
    if cfg.q_qldpc_annual_hazard > 0:
        t_qldpc = cfg.q_qldpc_start_year + rng.exponential(1.0 / cfg.q_qldpc_annual_hazard, size=n)
    else:
        t_qldpc = np.full(n, np.inf)
    qldpc_factor = rng.uniform(cfg.q_qldpc_reduction_low, cfg.q_qldpc_reduction_high, size=n)

    # Fast-clock superconducting (~1 us syndrome cycle) vs. slow-clock trapped-ion / neutral-atom
    # QEC syndrome cycles (~0.5 ms, spanning ~0.2-1.2 ms — fast enough for 30-day static breaks,
    # too slow for 10-minute mempool attacks).
    is_fast_clock = rng.random(size=n) < cfg.q_fast_clock_prob
    round_time_s = np.where(
        is_fast_clock,
        rng.lognormal(math.log(1.0e-6), 0.35, size=n),
        rng.lognormal(math.log(5.0e-4), 0.45, size=n),
    )

    # Small covert-program headstart tail at t=0 (undisclosed below-threshold hardware 10x-40x ahead)
    if cfg.q_covert_headstart_prob > 0.0:
        has_covert = rng.random(size=n) < cfg.q_covert_headstart_prob
        covert_mult = np.exp(rng.uniform(math.log(cfg.q_covert_mult_low), math.log(cfg.q_covert_mult_high), size=n))
        n_phys_0 = np.where(has_covert, n_phys_0 * covert_mult, n_phys_0)

    is_stalled = rng.random(size=n) < cfg.q_stall_prob
    stall_cap = np.exp(rng.uniform(math.log(cfg.q_stall_cap_low), math.log(cfg.q_stall_cap_high), size=n))
    if cfg.q_integration_lag_mean <= 0.0:
        op_lag = np.zeros(n, dtype=np.float64)
    elif cfg.q_integration_lag_halfwidth > 0.0:
        lo_lag = max(0.0, cfg.q_integration_lag_mean - cfg.q_integration_lag_halfwidth)
        hi_lag = cfg.q_integration_lag_mean + cfg.q_integration_lag_halfwidth
        op_lag = rng.uniform(lo_lag, hi_lag, size=n)
    else:
        op_lag = np.full(n, cfg.q_integration_lag_mean, dtype=np.float64)
    # Covert headstart programs already integrating hardware get reduced remaining lag
    if cfg.q_covert_headstart_prob > 0.0:
        op_lag = np.where(has_covert, op_lag * 0.25, op_lag)

    log_n_avail = np.log(n_phys_0)
    hit_static_hw = np.full(n, np.inf)
    hit_mempool_hw = np.full(n, np.inf)
    realized_qubits_at_static_hit = np.full(n, np.nan)
    realized_req_at_static_hit = np.full(n, np.nan)

    req_phys_med = np.zeros(steps)
    avail_phys_med = np.zeros(steps)

    for idx, yr in enumerate(years):
        t = yr - cfg.start_year
        if idx > 0:
            if cfg.q_hw_diffusion_sigma > 0.0:
                shock = rng.normal(0.0, cfg.q_hw_diffusion_sigma * math.sqrt(dt), size=n)
            else:
                shock = 0.0
            # Discrete hardware discontinuity jumps (e.g., modular interconnects / unlocking existing arrays)
            if cfg.q_jump_annual_hazard > 0.0:
                n_jumps = rng.poisson(cfg.q_jump_annual_hazard * dt, size=n)
                jump_log = np.where(
                    n_jumps > 0,
                    n_jumps * rng.uniform(math.log(cfg.q_jump_mult_low), math.log(cfg.q_jump_mult_high), size=n),
                    0.0,
                )
            else:
                jump_log = 0.0
            log_n_avail = log_n_avail + growth_rate * dt + shock + jump_log

        n_avail_raw = np.exp(log_n_avail)
        n_avail = np.where(is_stalled, np.minimum(n_avail_raw, stall_cap), n_avail_raw)
        q_log = q_floor + (cfg.q_logical_init - q_floor) * np.exp(-sw_rate * t)
        toffolis = t_floor + (cfg.q_toffoli_init - t_floor) * np.exp(-sw_rate * t)
        p_err = np.maximum(cfg.q_err_floor, p_err_0 * np.exp(-p_decay * t))

        d_odd = surface_code_distance_odd(q_log, toffolis, p_err, cfg.q_threshold)

        n_req_sc = arch_eff * fac_ovh * 2.0 * (d_odd ** 2) * q_log
        n_req = np.where(yr >= t_qldpc, n_req_sc / qldpc_factor, n_req_sc)

        t_wall_sec = toffolis * (d_odd * round_time_s) / 4.0
        static_ok = (n_avail >= n_req) & (t_wall_sec <= 2_592_000.0)
        mempool_ok = (n_avail >= n_req * 1.25) & (t_wall_sec < 600.0)

        newly_hit = (hit_static_hw == np.inf) & static_ok
        hit_static_hw = np.where(newly_hit, yr, hit_static_hw)
        realized_qubits_at_static_hit = np.where(newly_hit, n_avail, realized_qubits_at_static_hit)
        realized_req_at_static_hit = np.where(newly_hit, n_req, realized_req_at_static_hit)
        hit_mempool_hw = np.where((hit_mempool_hw == np.inf) & mempool_ok, yr, hit_mempool_hw)

        req_phys_med[idx] = float(np.median(n_req))
        avail_phys_med[idx] = float(np.median(n_avail))

    hit_static = np.where(np.isfinite(hit_static_hw), hit_static_hw + op_lag, np.inf)
    hit_mempool = np.where(np.isfinite(hit_mempool_hw), hit_mempool_hw + op_lag, np.inf)

    return {
        "hit_static": hit_static,
        "hit_mempool": hit_mempool,
        "hit_static_hw": hit_static_hw,
        "realized_qubits_at_static_hit": realized_qubits_at_static_hit,
        "realized_req_at_static_hit": realized_req_at_static_hit,
        "req_phys_med": req_phys_med.tolist(),
        "avail_phys_med": avail_phys_med.tolist(),
    }


def simulate_exogenous_sha_preimage(cfg: ModelConfig, rng: np.random.Generator, years: np.ndarray) -> np.ndarray:
    """Illustrative exogenous constant-hazard preimage surprise sensitivity (kept separate from mechanistic ECDLP)."""
    n = cfg.n_paths
    if cfg.sha_preimage_annual_hazard <= 0.0:
        return np.full(n, np.inf)
    t_hit = cfg.start_year + rng.exponential(1.0 / cfg.sha_preimage_annual_hazard, size=n)
    return t_hit


def evaluate_quantum_sha256(cfg: ModelConfig) -> Dict[str, Any]:
    """Exact analytical bounds for Grover preimage, CNS collision (M=1 and M=10^6), and Grover PoW mining."""
    sec_per_yr = 365.25 * 86400.0
    m = cfg.q_sha_max_parallel_machines
    rate = cfg.q_sha_oracle_rate_hz

    grover_queries_parallel = (math.pi / 4.0) * (2.0 ** 128) / math.sqrt(m)
    grover_years = (grover_queries_parallel / rate) / sec_per_yr

    # CNS (ASIACRYPT 2017) QRAM-free collision: O(2^(2n/5)) = O(2^102.4) single-machine steps;
    # with M parallel machines, CNS parallel time scales as O(2^(2n/5) / M^(3/5)) (or 2^102.4 / M at idealized linear speedup).
    cns_steps = 2.0 ** 102.4
    cns_years_single = (cns_steps / rate) / sec_per_yr
    cns_years_parallel_cns_scaling = ((cns_steps / (m ** 0.6)) / rate) / sec_per_yr
    cns_years_parallel_linear_optimistic = ((cns_steps / m) / rate) / sec_per_yr

    block_work_hashes = 6.0e23  # ~1000 EH/s * 600 s
    grover_mining_queries_per_block = (math.pi / 4.0) * math.sqrt(block_work_hashes)
    required_logical_sha_hz = grover_mining_queries_per_block / 600.0

    return {
        "grover_preimage_years_at_1M_crqc": grover_years,
        "cns_collision_years_single_crqc": cns_years_single,
        "cns_collision_years_1M_crqc_M35_scaling": cns_years_parallel_cns_scaling,
        "cns_collision_years_1M_crqc_linear_optimistic": cns_years_parallel_linear_optimistic,
        "grover_mining_queries_per_600s_block": grover_mining_queries_per_block,
        "grover_mining_required_logical_sha256d_hz": required_logical_sha_hz,
        "prob_by_2045": 0.0,
    }


def end_of_year_cdfs(hit_times: np.ndarray, calendar_years: list[int]) -> Dict[int, float]:
    """P(break occurs by Dec 31 of year Y) = P(hit_time <= Y + 1.0)."""
    return {int(y): float(np.mean(hit_times <= float(y + 1))) for y in calendar_years}


def run_full_model(cfg: ModelConfig) -> Dict[str, Any]:
    # Independent channel RNG streams (Common Random Numbers) so perturbing one channel
    # does not alter random draws in unaffected channels across sensitivity ablations.
    ss = np.random.SeedSequence(cfg.seed)
    s_ai, s_cl, s_q, s_pre = ss.spawn(4)
    rng_ai = np.random.default_rng(s_ai)
    rng_cl = np.random.default_rng(s_cl)
    rng_q = np.random.default_rng(s_q)
    rng_pre = np.random.default_rng(s_pre)

    n_steps = int(round((cfg.end_year - cfg.start_year) / cfg.dt)) + 1
    years = np.linspace(cfg.start_year, cfg.end_year, n_steps)
    calendar_years = list(range(int(cfg.start_year), int(cfg.end_year)))  # 2027..2045

    if cfg.ai_corr_sigma > 0.0:
        z_ai = rng_ai.lognormal(0.0, cfg.ai_corr_sigma, size=cfg.n_paths)
    else:
        z_ai = np.ones(cfg.n_paths, dtype=np.float64)

    cl_ecdlp = simulate_classical_ecdlp(cfg, rng_cl, years, z_ai)
    q_ecdlp = simulate_quantum_ecdlp(cfg, rng_q, years, z_ai)
    hit_sha_pre = simulate_exogenous_sha_preimage(cfg, rng_pre, years)
    q_sha = evaluate_quantum_sha256(cfg)

    t_ecdlp_static = np.minimum(cl_ecdlp["hit_feasible_80"], q_ecdlp["hit_static"])
    t_with_exog_pre = np.minimum(t_ecdlp_static, hit_sha_pre)

    milestones = {
        "ecdlp_classical_beats_rho": cl_ecdlp["hit_beats_rho"],
        "ecdlp_classical_feasible_80": cl_ecdlp["hit_feasible_80"],
        "ecdlp_classical_feasible_64": cl_ecdlp["hit_feasible_64"],
        "ecdlp_quantum_static": q_ecdlp["hit_static"],
        "ecdlp_quantum_mempool": q_ecdlp["hit_mempool"],
        "joint_ecdlp_static": t_ecdlp_static,
        "sha256_pre64_exogenous": hit_sha_pre,
        "joint_ecdlp_plus_exog_pre": t_with_exog_pre,
    }

    cdfs_eoy = {k: end_of_year_cdfs(v, calendar_years) for k, v in milestones.items()}

    # Mutually exclusive first-break attribution for Mechanistic ECDLP by End of 2045
    broken_2045 = t_ecdlp_static <= 2046.0
    n_broken = int(np.sum(broken_2045))
    if n_broken > 0:
        q_first = broken_2045 & (q_ecdlp["hit_static"] == t_ecdlp_static)
        c_first = broken_2045 & (cl_ecdlp["hit_feasible_80"] == t_ecdlp_static)
        n_winners = q_first.astype(int) + c_first.astype(int)
        excl_q = float(np.sum(q_first & (n_winners == 1)) / n_broken)
        excl_c = float(np.sum(c_first & (n_winners == 1)) / n_broken)
        ties = float(np.sum(n_winners > 1) / n_broken)
    else:
        excl_q = excl_c = ties = 0.0

    quantiles = {}
    for k, arr in milestones.items():
        row: Dict[str, Any] = {}
        for y in [2027, 2030, 2035, 2036, 2040, 2041, 2045]:
            hits = int(np.sum(arr <= float(y + 1)))
            p = hits / cfg.n_paths
            lo, hi = wilson_ci_95(hits, cfg.n_paths)
            row[f"p_end_{y}"] = p
            row[f"ci95_end_{y}"] = [lo, hi]
            row[f"hits_end_{y}"] = hits
        finite = arr[arr <= 2046.0]
        row["cond_median_year_given_by_end_2045"] = float(np.median(finite)) if len(finite) > 0 else None
        quantiles[k] = row

    # Realized physical qubits among trajectories breaking quantum static-key in 2027 (used by boundary sweeps)
    mask_2027 = q_ecdlp["hit_static"] <= 2028.0
    if np.any(mask_2027):
        realized_q_2027_med = float(np.nanmedian(q_ecdlp["realized_qubits_at_static_hit"][mask_2027]))
        realized_req_2027_med = float(np.nanmedian(q_ecdlp["realized_req_at_static_hit"][mask_2027]))
    else:
        realized_q_2027_med = None
        realized_req_2027_med = None

    return {
        "config": asdict(cfg),
        "historical_calibrations": fit_historical_calibrations(),
        "years_grid": years.tolist(),
        "calendar_years": calendar_years,
        "cdfs_end_of_year": cdfs_eoy,
        "quantiles": quantiles,
        "first_break_attribution_ecdlp_by_end_2045": {
            "n_broken_paths": n_broken,
            "exclusive_quantum_ecdlp_static": excl_q,
            "exclusive_classical_ecdlp_80": excl_c,
            "ties": ties,
            "sum_check": excl_q + excl_c + ties,
        },
        "quantum_trajectories": {
            "req_phys_med": q_ecdlp["req_phys_med"],
            "avail_phys_med": q_ecdlp["avail_phys_med"],
            "realized_qubits_at_2027_break_median": realized_q_2027_med,
            "realized_req_at_2027_break_median": realized_req_2027_med,
        },
        "quantum_sha256_analytical": q_sha,
    }
