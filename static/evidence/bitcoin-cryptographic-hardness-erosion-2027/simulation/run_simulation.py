#!/usr/bin/env python3
"""
Run the v6 multi-vendor calibrated scenario simulation, 200-world joint prior ensemble
(sampling all 7 structural priors including integration lag), sensitivity perturbations,
and exact 15% End-2027 threshold boundary sweeps (reporting prior median, realized qubits
at break in the 15% tail, and deterministic zero-variance thresholds).
"""
from __future__ import annotations

import csv
from dataclasses import replace
import html
import json
import math
from pathlib import Path
from typing import Callable, Dict, Any
import numpy as np
from model import ModelConfig, run_full_model, L_HALF_COEFF_256, GLV_POLLARD_BITS


OUT_DIR = Path(__file__).resolve().parent / "outputs"


def _esc(text: str) -> str:
    return html.escape(text, quote=True)


def _svg_header(w: int, h: int, title: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
        f'  <title>{_esc(title)}</title>\n'
        f'  <rect width="{w}" height="{h}" fill="#ffffff"/>\n'
    )


def find_threshold_15pct(
    make_cfg: Callable[[float], ModelConfig],
    metric_key: str,
    lo: float,
    hi: float,
    target: float = 0.15,
    increasing: bool = True,
    iters: int = 14,
) -> Dict[str, Any]:
    best_x = hi if increasing else lo
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        res = run_full_model(make_cfg(mid))
        p = res["quantiles"][metric_key]["p_end_2027"]
        best_x = mid
        if increasing:
            if p < target:
                lo = mid
            else:
                hi = mid
        else:
            if p < target:
                hi = mid
            else:
                lo = mid
    final_res = run_full_model(replace(make_cfg(best_x), n_paths=25000))
    return {"threshold_param": best_x, "result": final_res}


def run_joint_prior_ensemble(base_cfg: ModelConfig, n_worlds: int = 200, inner_paths: int = 1000, seed: int = 20270900) -> Dict[str, Any]:
    """
    Hierarchical joint prior-uncertainty ensemble: samples ALL SEVEN structural priors
    simultaneously across 200 outer parameter worlds (200,000 trajectories).
    """
    rng = np.random.default_rng(seed)
    tracked_keys = [
        "ecdlp_quantum_static",
        "ecdlp_quantum_mempool",
        "ecdlp_classical_feasible_80",
        "joint_ecdlp_static",
        "sha256_pre64_exogenous",
        "joint_ecdlp_plus_exog_pre",
    ]
    target_years = [2027, 2030, 2035, 2036, 2040, 2041, 2045]
    samples = {k: {y: [] for y in target_years} for k in tracked_keys}

    param_samples = {
        "N0_init": [],
        "T_double": [],
        "p_stall": [],
        "lag_mean": [],
        "h_jump": [],
        "p_covert": [],
        "eta_arch": [],
        "h_qldpc": [],
        "p_valid": [],
    }

    for i in range(n_worlds):
        # Symmetric log-uniform priors centered cleanly on the multi-vendor QEC evidence
        # (N0 geom-mean ~397q spanning 105q Willow to 1,500q; doubling geom-mean ~1.85y spanning 1.35-2.55y)
        n0 = float(math.exp(rng.uniform(math.log(105.0), math.log(1500.0))))
        t_dbl = float(math.exp(rng.uniform(math.log(1.35), math.log(2.55))))
        stall_p = float(rng.uniform(0.10, 0.35))
        lag_mean = float(rng.uniform(0.50, 2.50))
        jump_h = float(rng.uniform(0.02, 0.15))
        covert_p = float(rng.uniform(0.001, 0.010))
        # LogUniform(0.24, 1.00) has geom-mean ~0.49, cleanly representing uncertainty over Google's <500k replication
        arch_eff = float(math.exp(rng.uniform(math.log(0.24), math.log(1.00))))
        qldpc_h = float(rng.uniform(0.0, 0.30))
        p_val = float(rng.uniform(0.0, 0.10))
        pre_h = float(math.exp(rng.uniform(math.log(0.0001), math.log(0.0020))))

        param_samples["N0_init"].append(n0)
        param_samples["T_double"].append(t_dbl)
        param_samples["p_stall"].append(stall_p)
        param_samples["lag_mean"].append(lag_mean)
        param_samples["h_jump"].append(jump_h)
        param_samples["p_covert"].append(covert_p)
        param_samples["eta_arch"].append(arch_eff)
        param_samples["h_qldpc"].append(qldpc_h)
        param_samples["p_valid"].append(p_val)

        w_cfg = replace(
            base_cfg,
            seed=seed + 1 + i,
            n_paths=inner_paths,
            q_phys_init_median=n0,
            q_doubling_years_median=t_dbl,
            q_stall_prob=stall_p,
            q_integration_lag_mean=lag_mean,
            q_integration_lag_halfwidth=0.25,
            q_jump_annual_hazard=jump_h,
            q_covert_headstart_prob=covert_p,
            q_sc_arch_eff_low=arch_eff,
            q_sc_arch_eff_high=arch_eff,
            q_qldpc_annual_hazard=qldpc_h,
            ecdlp_zhang_valid_prior=p_val,
            sha_preimage_annual_hazard=pre_h,
        )
        r = run_full_model(w_cfg)
        for k in tracked_keys:
            for y in target_years:
                samples[k][y].append(r["quantiles"][k][f"p_end_{y}"])

    bands: Dict[str, Any] = {
        "n_outer_worlds": n_worlds,
        "inner_paths_per_world": inner_paths,
        "total_trajectories": n_worlds * inner_paths,
        "priors_sampled_jointly": {
            "q_phys_init_median": "LogUniform(105, 1500)",
            "q_doubling_years_median": "LogUniform(1.35, 2.55)",
            "q_stall_prob": "Uniform(0.10, 0.35)",
            "q_integration_lag_mean": "Uniform(0.50, 2.50)",
            "q_jump_annual_hazard": "Uniform(0.02, 0.15)",
            "q_covert_headstart_prob": "Uniform(0.001, 0.010)",
            "q_sc_arch_eff": "LogUniform(0.24, 1.00)",
            "q_qldpc_annual_hazard": "Uniform(0.0, 0.30)",
            "ecdlp_zhang_valid_prior": "Uniform(0.0, 0.10)",
            "sha_preimage_annual_hazard": "LogUniform(0.0001, 0.0020)",
        },
        "quantiles_by_milestone": {},
    }
    for k in tracked_keys:
        bands["quantiles_by_milestone"][k] = {}
        for y in target_years:
            arr = np.array(samples[k][y], dtype=np.float64)
            bands["quantiles_by_milestone"][k][str(y)] = {
                "pooled_mean": float(np.mean(arr)),
                "p10": float(np.percentile(arr, 10)),
                "p50": float(np.percentile(arr, 50)),
                "p90": float(np.percentile(arr, 90)),
                "max": float(np.max(arr)),
            }

    # Global sensitivity: Spearman rank correlations across the 200 outer worlds
    def spearman_r(x_list, y_list) -> float:
        x = np.asarray(x_list, dtype=np.float64)
        y = np.asarray(y_list, dtype=np.float64)
        rx = np.argsort(np.argsort(x)).astype(np.float64)
        ry = np.argsort(np.argsort(y)).astype(np.float64)
        if np.std(rx) == 0.0 or np.std(ry) == 0.0:
            return 0.0
        return float(np.corrcoef(rx, ry)[0, 1])

    spearman_decomp: Dict[str, Dict[str, float]] = {}
    for y in [2035, 2040, 2045]:
        y_vals = samples["joint_ecdlp_static"][y]
        spearman_decomp[str(y)] = {
            pname: spearman_r(pvals, y_vals)
            for pname, pvals in param_samples.items()
        }
    bands["spearman_rank_correlations_joint_ecdlp"] = spearman_decomp
    return bands


def render_fig1_cdfs(res: dict, path: Path) -> None:
    w, h = 940, 560
    ml, mr, mt, mb = 78, 34, 58, 72
    pw, ph = w - ml - mr, h - mt - mb
    yrs = res["calendar_years"]
    x0, x1 = 2027, 2045

    def sx(y): return ml + (y - x0) / (x1 - x0) * pw
    def sy(p): return mt + (1.0 - p) * ph

    series = [
        ("joint_ecdlp_static", "Mechanistic secp256k1 Static-Key (Quantum + Classical)", "#111827", "3.2", ""),
        ("ecdlp_quantum_static", "Quantum Shor ECDLP (Static-Key <=30d)", "#2563eb", "2.6", ""),
        ("ecdlp_quantum_mempool", "Quantum Shor ECDLP (Mempool <10m)", "#0ea5e9", "2.2", "6,4"),
        ("ecdlp_classical_beats_rho", "Classical ECDLP < GLV-rho (Theoretical)", "#d97706", "2.0", "4,3"),
        ("ecdlp_classical_feasible_80", "Classical ECDLP Feasible (<=2^80)", "#dc2626", "2.4", ""),
        ("sha256_pre64_exogenous", "SHA-256 Preimage (Exogenous Tail Sensitivity)", "#059669", "2.0", "3,3"),
    ]

    lines = [_svg_header(w, h, "End-of-Year Cumulative Break Probability (2027-2045)")]
    lines.append(f'  <text x="{w/2:.1f}" y="28" text-anchor="middle" font-family="sans-serif" font-size="16" font-weight="bold" fill="#111827">Bitcoin secp256k1 Central Reference: End-of-Year Break Probability (2027-2045)</text>')
    lines.append(f'  <text x="{w/2:.1f}" y="46" text-anchor="middle" font-family="sans-serif" font-size="11.5" fill="#4b5563">Multi-Vendor QEC Calibration with Stall Plateau &amp; Integration Lag vs. Polymarket 15% 2027 Marker</text>')

    for p in [0.0, 0.15, 0.2, 0.4, 0.6, 0.8, 1.0]:
        y = sy(p)
        stroke = "#fca5a5" if abs(p - 0.15) < 1e-6 else "#e5e7eb"
        dash = ' stroke-dasharray="4,4"' if abs(p - 0.15) < 1e-6 else ""
        lines.append(f'  <line x1="{ml}" y1="{y:.1f}" x2="{w-mr}" y2="{y:.1f}" stroke="{stroke}" stroke-width="1"{dash}/>')
        if abs(p - 0.15) > 1e-6:
            lines.append(f'  <text x="{ml-10}" y="{y+4:.1f}" text-anchor="end" font-family="sans-serif" font-size="11" fill="#374151">{int(p*100)}%</text>')
    for yr in [2027, 2030, 2033, 2036, 2039, 2042, 2045]:
        x = sx(yr)
        lines.append(f'  <line x1="{x:.1f}" y1="{mt}" x2="{x:.1f}" y2="{h-mb}" stroke="#f3f4f6" stroke-width="1"/>')
        lines.append(f'  <text x="{x:.1f}" y="{h-mb+20}" text-anchor="middle" font-family="sans-serif" font-size="11" fill="#374151">{yr}</text>')

    lines.append(f'  <rect x="{ml}" y="{mt}" width="{pw}" height="{ph}" fill="none" stroke="#9ca3af" stroke-width="1.2"/>')
    lines.append(f'  <text x="{ml + pw/2:.1f}" y="{h-22}" text-anchor="middle" font-family="sans-serif" font-size="12" font-weight="bold" fill="#1f2937">End of Calendar Year (Dec 31)</text>')
    lines.append(f'  <text x="20" y="{mt + ph/2:.1f}" text-anchor="middle" font-family="sans-serif" font-size="12" font-weight="bold" fill="#1f2937" transform="rotate(-90 20 {mt + ph/2:.1f})">Cumulative Probability P(T &lt;= Dec 31, Year)</text>')

    for key, label, color, sw, dash in series:
        pts = " ".join(f"{sx(y):.1f},{sy(res['cdfs_end_of_year'][key][y]):.1f}" for y in yrs)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        lines.append(f'  <polyline fill="none" stroke="{color}" stroke-width="{sw}"{da} points="{pts}"/>')

    px, py = sx(2027), sy(0.15)
    lines.append(f'  <circle cx="{px:.1f}" cy="{py:.1f}" r="5.5" fill="#dc2626" stroke="#ffffff" stroke-width="1.5"/>')
    lines.append(f'  <text x="{px+10:.1f}" y="{py+4:.1f}" font-family="sans-serif" font-size="10.5" font-weight="bold" fill="#b91c1c">Polymarket ~15% (2027)</text>')

    lx, ly = ml + 16, mt + 14
    lines.append(f'  <rect x="{lx-8}" y="{ly-10}" width="340" height="{len(series)*20+14}" rx="6" fill="#ffffff" fill-opacity="0.94" stroke="#d1d5db"/>')
    for i, (_, label, color, sw, dash) in enumerate(series):
        yy = ly + i * 20 + 6
        da = f' stroke-dasharray="{dash}"' if dash else ""
        lines.append(f'  <line x1="{lx}" y1="{yy}" x2="{lx+26}" y2="{yy}" stroke="{color}" stroke-width="{sw}"{da}/>')
        lines.append(f'  <text x="{lx+34}" y="{yy+4}" font-family="sans-serif" font-size="11" fill="#111827">{_esc(label)}</text>')

    lines.append("</svg>\n")
    path.write_text("\n".join(lines), encoding="utf-8")


def render_fig2_sha256_empirical(path: Path) -> None:
    """Empirical historical SHA-256 reduced-round record (2008-2026) without speculative full-round extrapolation."""
    w, h = 900, 480
    ml, mr, mt, mb = 74, 34, 56, 68
    pw, ph = w - ml - mr, h - mt - mb
    x0, x1 = 2008.0, 2028.0
    y0, y1 = 20.0, 68.0

    def sx(x): return ml + (x - x0) / (x1 - x0) * pw
    def sy(y): return mt + (1.0 - (y - y0) / (y1 - y0)) * ph

    lines = [_svg_header(w, h, "SHA-256 Empirical Reduced-Round Collision Record (2008-2026)")]
    lines.append(f'  <text x="{w/2:.1f}" y="28" text-anchor="middle" font-family="sans-serif" font-size="16" font-weight="bold" fill="#111827">SHA-256 Empirical Reduced-Round Collision Record (2008-2026)</text>')
    lines.append(f'  <text x="{w/2:.1f}" y="46" text-anchor="middle" font-family="sans-serif" font-size="11.5" fill="#4b5563">Historical Progress and Remaining 26-Round Standard-IV Security Margin (No Full-Round Extrapolation)</text>')

    for r in [24, 32, 40, 48, 56, 64]:
        yy = sy(r)
        stroke = "#dc2626" if r == 64 else "#e5e7eb"
        sw = "1.8" if r == 64 else "1"
        dash = ' stroke-dasharray="6,4"' if r == 64 else ""
        lines.append(f'  <line x1="{ml}" y1="{yy:.1f}" x2="{w-mr}" y2="{yy:.1f}" stroke="{stroke}" stroke-width="{sw}"{dash}/>')
        lines.append(f'  <text x="{ml-10}" y="{yy+4:.1f}" text-anchor="end" font-family="sans-serif" font-size="11" fill="#374151">{r}</text>')
    lines.append(f'  <text x="{w-mr-6}" y="{sy(64)-6:.1f}" text-anchor="end" font-family="sans-serif" font-size="11" font-weight="bold" fill="#dc2626">Full 64-Round SHA-256</text>')

    for yr in [2008, 2012, 2016, 2020, 2024, 2027]:
        xx = sx(yr)
        lines.append(f'  <line x1="{xx:.1f}" y1="{mt}" x2="{xx:.1f}" y2="{h-mb}" stroke="#f3f4f6" stroke-width="1"/>')
        lines.append(f'  <text x="{xx:.1f}" y="{h-mb+20}" text-anchor="middle" font-family="sans-serif" font-size="11" fill="#374151">{yr}</text>')

    hist_std = [(2008.5, 24), (2011.9, 27), (2013.4, 28), (2024.4, 31), (2026.87, 38)]
    hist_sfs = [(2008.5, 27), (2011.9, 32), (2013.4, 38), (2024.4, 39), (2026.97, 42)]
    lines.append(f'  <polyline fill="none" stroke="#6d28d9" stroke-width="2.8" points="' + " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in hist_std) + '"/>')
    lines.append(f'  <polyline fill="none" stroke="#d97706" stroke-width="2.6" points="' + " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in hist_sfs) + '"/>')
    for x, y in hist_std:
        lines.append(f'  <circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="4.5" fill="#6d28d9"/>')
    for x, y in hist_sfs:
        lines.append(f'  <circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="4.5" fill="#d97706"/>')

    # Margin bracket at end of 2026
    bx = sx(2027.2)
    lines.append(f'  <line x1="{bx:.1f}" y1="{sy(38):.1f}" x2="{bx:.1f}" y2="{sy(64):.1f}" stroke="#dc2626" stroke-width="2" stroke-dasharray="3,3"/>')
    lines.append(f'  <text x="{bx-8:.1f}" y="{sy(51):.1f}" text-anchor="end" font-family="sans-serif" font-size="11" font-weight="bold" fill="#b91c1c">26 rounds remaining (40.6%)</text>')
    lines.append(f'  <text x="{sx(2026.87)-8:.1f}" y="{sy(38)+14:.1f}" text-anchor="end" font-family="sans-serif" font-size="10.5" fill="#6d28d9">Goldzweig Nov 2026 (38r Std-IV)</text>')
    lines.append(f'  <text x="{sx(2026.97)-8:.1f}" y="{sy(42)-8:.1f}" text-anchor="end" font-family="sans-serif" font-size="10.5" fill="#b45309">Benisek Dec 2026 (42r SFS)</text>')

    lines.append(f'  <rect x="{ml}" y="{mt}" width="{pw}" height="{ph}" fill="none" stroke="#9ca3af" stroke-width="1.2"/>')
    lines.append(f'  <text x="{ml + pw/2:.1f}" y="{h-20}" text-anchor="middle" font-family="sans-serif" font-size="12" font-weight="bold" fill="#1f2937">Year</text>')
    lines.append(f'  <text x="20" y="{mt + ph/2:.1f}" text-anchor="middle" font-family="sans-serif" font-size="12" font-weight="bold" fill="#1f2937" transform="rotate(-90 20 {mt + ph/2:.1f})">Broken Rounds (out of 64)</text>')

    lx, ly = ml + 16, mt + 16
    lines.append(f'  <rect x="{lx-8}" y="{ly-12}" width="250" height="58" rx="6" fill="#ffffff" fill-opacity="0.94" stroke="#d1d5db"/>')
    lines.append(f'  <line x1="{lx}" y1="{ly+4}" x2="{lx+24}" y2="{ly+4}" stroke="#6d28d9" stroke-width="2.8"/>')
    lines.append(f'  <text x="{lx+32}" y="{ly+8}" font-family="sans-serif" font-size="11" fill="#111827">Standard-IV Practical Collision</text>')
    lines.append(f'  <line x1="{lx}" y1="{ly+26}" x2="{lx+24}" y2="{ly+26}" stroke="#d97706" stroke-width="2.6"/>')
    lines.append(f'  <text x="{lx+32}" y="{ly+30}" font-family="sans-serif" font-size="11" fill="#111827">Semi-Free-Start (SFS) Collision</text>')

    lines.append("</svg>\n")
    path.write_text("\n".join(lines), encoding="utf-8")


def render_fig3_sensitivity(sens_rows: list[dict], path: Path) -> None:
    w, h = 980, 580
    ml, mr, mt, mb = 325, 76, 56, 56
    pw, ph = w - ml - mr, h - mt - mb
    n = len(sens_rows)
    row_h = ph / n
    max_p = max(r["joint_end_2040"] for r in sens_rows)
    xmax = max(0.80, math.ceil(max_p * 10.0) / 10.0)

    def sx(p): return ml + (p / xmax) * pw

    lines = [_svg_header(w, h, "Sensitivity Analysis: End-of-2040 secp256k1 Break Probability")]
    lines.append(f'  <text x="{w/2:.1f}" y="28" text-anchor="middle" font-family="sans-serif" font-size="16" font-weight="bold" fill="#111827">Sensitivity Analysis: Mechanistic secp256k1 Break Probability by End of 2040 (N=25,000)</text>')
    lines.append(f'  <text x="{w/2:.1f}" y="46" text-anchor="middle" font-family="sans-serif" font-size="11.5" fill="#4b5563">Central Reference vs. Pre-2025 Counterfactual, Hardware, Stall/Lag, Cultivation, qLDPC, and Classical Priors</text>')

    n_ticks = 5
    for i in range(n_ticks + 1):
        p = xmax * i / n_ticks
        xx = sx(p)
        lines.append(f'  <line x1="{xx:.1f}" y1="{mt}" x2="{xx:.1f}" y2="{h-mb}" stroke="#e5e7eb" stroke-width="1"/>')
        lines.append(f'  <text x="{xx:.1f}" y="{h-mb+20}" text-anchor="middle" font-family="sans-serif" font-size="11" fill="#374151">{p*100:.0f}%</text>')

    for idx, row in enumerate(sens_rows):
        yc = mt + idx * row_h + row_h * 0.5
        bh = row_h * 0.58
        p = row["joint_end_2040"]
        color = "#111827" if idx == 0 else ("#059669" if "Pre-2025" in row["scenario"] else ("#dc2626" if p > sens_rows[0]["joint_end_2040"] * 1.10 else "#2563eb"))
        lines.append(f'  <rect x="{ml}" y="{yc - bh/2:.1f}" width="{max(1.0, sx(p)-ml):.1f}" height="{bh:.1f}" rx="3" fill="{color}" fill-opacity="0.86"/>')
        lines.append(f'  <text x="{ml-10}" y="{yc+4:.1f}" text-anchor="end" font-family="sans-serif" font-size="10.8" fill="#111827">{_esc(row["scenario"])}</text>')
        lines.append(f'  <text x="{sx(p)+6:.1f}" y="{yc+4:.1f}" font-family="sans-serif" font-size="10.8" font-weight="bold" fill="#111827">{p*100:.0f}%</text>')

    lines.append(f'  <line x1="{ml}" y1="{mt}" x2="{ml}" y2="{h-mb}" stroke="#6b7280" stroke-width="1.2"/>')
    lines.append(f'  <text x="{ml + pw/2:.1f}" y="{h-16}" text-anchor="middle" font-family="sans-serif" font-size="12" font-weight="bold" fill="#1f2937">P(secp256k1 Static-Key Break by Dec 31, 2040)</text>')
    lines.append("</svg>\n")
    path.write_text("\n".join(lines), encoding="utf-8")


def render_fig4_crossover(path: Path) -> None:
    w, h = 920, 520
    ml, mr, mt, mb = 74, 34, 56, 68
    pw, ph = w - ml - mr, h - mt - mb
    bits = list(range(128, 1025, 16))
    y_max = 520.0

    def sx(n): return ml + (n - 128) / (1024 - 128) * pw
    def sy(b): return mt + (1.0 - min(b, y_max) / y_max) * ph

    def l_half_bits(n, c, beta=0.0):
        lnq = n * math.log(2.0)
        return beta + c * math.sqrt(lnq * math.log(lnq)) / math.log(2.0)

    lines = [_svg_header(w, h, "Asymptotic vs Concrete ECDLP Complexity Across Bit-Lengths")]
    lines.append(f'  <text x="{w/2:.1f}" y="28" text-anchor="middle" font-family="sans-serif" font-size="16" font-weight="bold" fill="#111827">Classical ECDLP: Generic Pollard-rho vs. L[1/2, c] Across Bit-Lengths</text>')
    lines.append(f'  <text x="{w/2:.1f}" y="46" text-anchor="middle" font-family="sans-serif" font-size="11.5" fill="#4b5563">Why Subexponential Asymptotics Do Not Automatically Break 256-Bit secp256k1</text>')

    for yv in [0, 80, 128, 200, 300, 400, 500]:
        yy = sy(yv)
        stroke = "#fca5a5" if yv == 80 else "#e5e7eb"
        dash = ' stroke-dasharray="4,4"' if yv == 80 else ""
        lines.append(f'  <line x1="{ml}" y1="{yy:.1f}" x2="{w-mr}" y2="{yy:.1f}" stroke="{stroke}" stroke-width="1"{dash}/>')
        lines.append(f'  <text x="{ml-10}" y="{yy+4:.1f}" text-anchor="end" font-family="sans-serif" font-size="11" fill="#374151">2^{yv}</text>')
    for nv in [128, 256, 384, 512, 768, 1024]:
        xx = sx(nv)
        stroke = "#2563eb" if nv == 256 else "#f3f4f6"
        dash = ' stroke-dasharray="4,4"' if nv == 256 else ""
        lines.append(f'  <line x1="{xx:.1f}" y1="{mt}" x2="{xx:.1f}" y2="{h-mb}" stroke="{stroke}" stroke-width="1.2"{dash}/>')
        lines.append(f'  <text x="{xx:.1f}" y="{h-mb+20}" text-anchor="middle" font-family="sans-serif" font-size="11" fill="#374151">{nv}</text>')

    curves = [
        ("Generic Pollard-rho (2^(n/2))", "#111827", "2.8", "", lambda n: n / 2.0),
        ("Zhang L[1/2, sqrt(12)] core (beta=0)", "#dc2626", "2.4", "", lambda n: l_half_bits(n, math.sqrt(12.0), 0.0)),
        ("Kiltz L[1/2, 2.0] + 50-bit overhead", "#d97706", "2.2", "6,4", lambda n: l_half_bits(n, 2.0, 50.0)),
        ("Kiltz L[1/2, 2.0] pure core (beta=0)", "#059669", "2.4", "", lambda n: l_half_bits(n, 2.0, 0.0)),
    ]
    for label, color, sw, dash, fn in curves:
        pts = " ".join(f"{sx(n):.1f},{sy(fn(n)):.1f}" for n in bits)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        lines.append(f'  <polyline fill="none" stroke="{color}" stroke-width="{sw}"{da} points="{pts}"/>')

    lines.append(f'  <text x="{sx(256)+6:.1f}" y="{mt+18}" font-family="sans-serif" font-size="11" font-weight="bold" fill="#2563eb">Bitcoin secp256k1 (n=256)</text>')
    lines.append(f'  <text x="{w-mr-6}" y="{sy(80)-5:.1f}" text-anchor="end" font-family="sans-serif" font-size="10.5" fill="#b91c1c">2^80 Concrete Feasibility (requires c &lt; 1.83 even at beta=0)</text>')
    lines.append(f'  <rect x="{ml}" y="{mt}" width="{pw}" height="{ph}" fill="none" stroke="#9ca3af" stroke-width="1.2"/>')
    lines.append(f'  <text x="{ml + pw/2:.1f}" y="{h-20}" text-anchor="middle" font-family="sans-serif" font-size="12" font-weight="bold" fill="#1f2937">Elliptic Curve Field Bit-Length n</text>')
    lines.append(f'  <text x="20" y="{mt + ph/2:.1f}" text-anchor="middle" font-family="sans-serif" font-size="12" font-weight="bold" fill="#1f2937" transform="rotate(-90 20 {mt + ph/2:.1f})">Concrete Work Complexity (log2 ops)</text>')

    lx, ly = w - mr - 292, mt + 14
    lines.append(f'  <rect x="{lx-8}" y="{ly-10}" width="286" height="{len(curves)*21+14}" rx="6" fill="#ffffff" fill-opacity="0.94" stroke="#d1d5db"/>')
    for i, (label, color, sw, dash, _) in enumerate(curves):
        yy = ly + i * 21 + 6
        da = f' stroke-dasharray="{dash}"' if dash else ""
        lines.append(f'  <line x1="{lx}" y1="{yy}" x2="{lx+24}" y2="{yy}" stroke="{color}" stroke-width="{sw}"{da}/>')
        lines.append(f'  <text x="{lx+32}" y="{yy+4}" font-family="sans-serif" font-size="11" fill="#111827">{_esc(label)}</text>')

    lines.append("</svg>\n")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base_cfg = ModelConfig()
    print(f"Running central reference ({base_cfg.n_paths} paths, seed={base_cfg.seed})...")
    base_res = run_full_model(base_cfg)

    cdf_csv = OUT_DIR / "cdfs_by_year.csv"
    keys = list(base_res["cdfs_end_of_year"].keys())
    with cdf_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["end_of_year"] + keys)
        for y in base_res["calendar_years"]:
            w.writerow([y] + [f"{base_res['cdfs_end_of_year'][k][y]:.6f}" for k in keys])

    # Central Reference, Pre-2025 Peer-Reviewed Counterfactual, and 11 Sensitivity Perturbations (N=25,000 each)
    # All perturbations share Common Random Numbers (seed=base_cfg.seed) with spawned channel streams
    # so single-parameter perturbations are strictly comparable without Monte Carlo seed inversions.
    ablations = [
        ("Google-Calibrated Scenario (Jan 2027)", base_cfg),
        ("Pre-2025 Peer-Reviewed Only", replace(
            base_cfg, n_paths=25000,
            ecdlp_zhang_valid_prior=0.0,
            q_logical_init=2124.0, q_toffoli_init=3.0e9,
            q_sc_arch_eff_low=1.0, q_sc_arch_eff_high=1.0,
        )),
        ("Frozen Technology (All Trends Off)", replace(
            base_cfg, n_paths=25000,
            ecdlp_zhang_valid_prior=0.0,
            ecdlp_exog_alg_hazard=0.0,
            q_jump_annual_hazard=0.0, q_covert_headstart_prob=0.0,
            q_err_decay_low=0.0, q_err_decay_high=0.0,
            q_sw_compress_rate=0.0,
            q_qldpc_annual_hazard=0.0,
            q_sc_arch_eff_low=1.0, q_sc_arch_eff_high=1.0,
        )),
        ("Trend-Extrapolated (No Jumps/qLDPC/Cultiv.)", replace(
            base_cfg, n_paths=25000,
            ecdlp_zhang_valid_prior=0.0,
            ecdlp_exog_alg_hazard=0.0,
            q_jump_annual_hazard=0.0, q_covert_headstart_prob=0.0,
            q_qldpc_annual_hazard=0.0,
            q_sc_arch_eff_low=1.0, q_sc_arch_eff_high=1.0,
        )),
        ("Trend + Cultivated 2D SC (No Jumps/qLDPC)", replace(
            base_cfg, n_paths=25000,
            ecdlp_zhang_valid_prior=0.0,
            ecdlp_exog_alg_hazard=0.0,
            q_jump_annual_hazard=0.0, q_covert_headstart_prob=0.0,
            q_qldpc_annual_hazard=0.0,
        )),
        ("Unoptimized 2D SC (No Cultivation)", replace(
            base_cfg, n_paths=25000,
            q_sc_arch_eff_low=1.0, q_sc_arch_eff_high=1.0,
        )),
        ("Frozen Gate Error (delta = 0)", replace(
            base_cfg, n_paths=25000,
            q_err_decay_low=0.0, q_err_decay_high=0.0,
        )),
        ("Frozen Circuit Compression (nu = 0)", replace(
            base_cfg, n_paths=25000,
            q_sw_compress_rate=0.0,
        )),
        ("Zero Discontinuity Jumps / Zero Covert", replace(
            base_cfg, n_paths=25000,
            q_jump_annual_hazard=0.0, q_covert_headstart_prob=0.0,
        )),
        ("Zero Classical L[1/2] Validity (p=0)", replace(base_cfg, n_paths=25000, ecdlp_zhang_valid_prior=0.0)),
        ("High Classical L[1/2] Validity (p=0.25)", replace(base_cfg, n_paths=25000, ecdlp_zhang_valid_prior=0.25)),
        ("Fast Quantum HW (1.35y doubling)", replace(base_cfg, n_paths=25000, q_doubling_years_median=1.35)),
        ("Slow Quantum HW (2.60y doubling)", replace(base_cfg, n_paths=25000, q_doubling_years_median=2.60)),
        ("No Hardware Stall / Zero Lag", replace(base_cfg, n_paths=25000, q_stall_prob=0.0, q_integration_lag_mean=0.0, q_integration_lag_halfwidth=0.0)),
        ("High Hardware Stall (40% plateau)", replace(base_cfg, n_paths=25000, q_stall_prob=0.40)),
        ("High Initial QEC Supply (N0=2,000q)", replace(base_cfg, n_paths=25000, q_phys_init_median=2000.0)),
        ("Early/Strong qLDPC (h=0.30, 3-6x)", replace(base_cfg, n_paths=25000, q_qldpc_annual_hazard=0.30, q_qldpc_reduction_low=3.0, q_qldpc_reduction_high=6.0)),
        ("No qLDPC (Cultivated 2D SC Only)", replace(base_cfg, n_paths=25000, q_qldpc_annual_hazard=0.0)),
    ]

    sens_rows = []
    for name, scfg in ablations:
        r = base_res if name.startswith("Google-Calibrated") else run_full_model(scfg)
        q = r["quantiles"]
        sens_rows.append({
            "scenario": name,
            "ecdlp_end_2027": q["joint_ecdlp_static"]["p_end_2027"],
            "q_static_end_2035": q["ecdlp_quantum_static"]["p_end_2035"],
            "q_mempool_end_2035": q["ecdlp_quantum_mempool"]["p_end_2035"],
            "cl_ecdlp80_end_2035": q["ecdlp_classical_feasible_80"]["p_end_2035"],
            "joint_end_2030": q["joint_ecdlp_static"]["p_end_2030"],
            "joint_end_2035": q["joint_ecdlp_static"]["p_end_2035"],
            "joint_end_2040": q["joint_ecdlp_static"]["p_end_2040"],
            "joint_end_2045": q["joint_ecdlp_static"]["p_end_2045"],
        })

    # Systematic 15% End-2027 threshold boundary sweeps (reporting BOTH prior median and realized qubits at break!)
    print("Running systematic 15% End-2027 boundary sweeps...")

    # Q1 sigma sweep (sigma = 0.25, 0.50, 1.00) to show sensitivity of required prior median vs stable realized break scale
    q1_sigma_sweep = {}
    for sig_label, sig_val in [("sigma_0.25", 0.25), ("sigma_0.50", 0.50), ("sigma_1.00", 1.00)]:
        r_sig = find_threshold_15pct(
            lambda n0, sv=sig_val: replace(
                base_cfg, seed=20270301, n_paths=6000,
                q_phys_init_median=n0, q_phys_init_sigma=sv,
                q_stall_prob=0.0, q_jump_annual_hazard=0.0, q_covert_headstart_prob=0.0,
                q_integration_lag_mean=0.0, q_integration_lag_halfwidth=0.0,
            ),
            metric_key="ecdlp_quantum_static",
            lo=2000.0, hi=800000.0, target=0.15, increasing=True, iters=14,
        )
        q1_sigma_sweep[sig_label] = {
            "sigma": sig_val,
            "prior_median_N0": r_sig["threshold_param"],
            "realized_qubits_at_break_median": r_sig["result"]["quantum_trajectories"]["realized_qubits_at_2027_break_median"],
            "realized_req_at_break_median": r_sig["result"]["quantum_trajectories"]["realized_req_at_2027_break_median"],
            "end_2027_prob": r_sig["result"]["quantiles"]["ecdlp_quantum_static"]["p_end_2027"],
        }
    q1 = {
        "threshold_param": q1_sigma_sweep["sigma_0.50"]["prior_median_N0"],
        "result": run_full_model(replace(
            base_cfg, seed=20270301, n_paths=25000,
            q_phys_init_median=q1_sigma_sweep["sigma_0.50"]["prior_median_N0"],
            q_stall_prob=0.0, q_jump_annual_hazard=0.0, q_covert_headstart_prob=0.0,
            q_integration_lag_mean=0.0, q_integration_lag_halfwidth=0.0,
        )),
    }

    # Q2 sigma sweep (aggressive: p0=1e-3, T_double=1.0y, instant qLDPC, smooth-growth benchmark)
    q2_sigma_sweep = {}
    for sig_label, sig_val in [("sigma_0.25", 0.25), ("sigma_0.50", 0.50), ("sigma_1.00", 1.00)]:
        r_sig = find_threshold_15pct(
            lambda n0, sv=sig_val: replace(
                base_cfg, seed=20270302, n_paths=6000,
                q_phys_init_median=n0, q_phys_init_sigma=sv,
                q_err_init_median=1.0e-3, q_doubling_years_median=1.0,
                q_qldpc_start_year=2027.0, q_qldpc_annual_hazard=4.0,
                q_stall_prob=0.0, q_jump_annual_hazard=0.0, q_covert_headstart_prob=0.0,
                q_integration_lag_mean=0.0, q_integration_lag_halfwidth=0.0,
            ),
            metric_key="ecdlp_quantum_static",
            lo=500.0, hi=300000.0, target=0.15, increasing=True, iters=14,
        )
        q2_sigma_sweep[sig_label] = {
            "sigma": sig_val,
            "prior_median_N0": r_sig["threshold_param"],
            "realized_qubits_at_break_median": r_sig["result"]["quantum_trajectories"]["realized_qubits_at_2027_break_median"],
            "realized_req_at_break_median": r_sig["result"]["quantum_trajectories"]["realized_req_at_2027_break_median"],
            "end_2027_prob": r_sig["result"]["quantiles"]["ecdlp_quantum_static"]["p_end_2027"],
        }
    q2 = {
        "threshold_param": q2_sigma_sweep["sigma_0.50"]["prior_median_N0"],
        "result": run_full_model(replace(
            base_cfg, seed=20270302, n_paths=25000,
            q_phys_init_median=q2_sigma_sweep["sigma_0.50"]["prior_median_N0"],
            q_err_init_median=1.0e-3, q_doubling_years_median=1.0,
            q_qldpc_start_year=2027.0, q_qldpc_annual_hazard=4.0,
            q_stall_prob=0.0, q_jump_annual_hazard=0.0, q_covert_headstart_prob=0.0,
            q_integration_lag_mean=0.0, q_integration_lag_halfwidth=0.0,
        )),
    }

    # C0: Classical ECDLP check at Kiltz c=2.0 fixed, p_valid=1.0, beta=0 (exact impossibility: 0.00%)
    c0_res = run_full_model(replace(
        base_cfg, seed=20270303, n_paths=25000,
        ecdlp_zhang_valid_prior=1.0, ecdlp_verify_mean_years=0.10,
        ecdlp_c_init_low=2.0, ecdlp_c_init_high=2.0, ecdlp_c_floor_low=2.0, ecdlp_c_floor_high=2.0,
        ecdlp_beta_init_median=0.0, ecdlp_beta_floor_low=0.0, ecdlp_beta_floor_high=0.0,
    ))

    # C1: Classical ECDLP boundary: c lowered below Kiltz 2.0 to U[1.45, 1.65], p_valid=0.35, verify=0.35y, opt=0.35/y
    c1 = find_threshold_15pct(
        lambda beta0: replace(
            base_cfg, seed=20270304, n_paths=6000,
            ecdlp_zhang_valid_prior=0.35, ecdlp_verify_mean_years=0.35,
            ecdlp_c_init_low=1.45, ecdlp_c_init_high=1.65, ecdlp_c_floor_low=0.90, ecdlp_c_floor_high=1.20,
            ecdlp_beta_init_median=beta0, ecdlp_beta_floor_low=min(6.0, beta0 * 0.5), ecdlp_beta_floor_high=min(12.0, beta0 * 0.8),
            ecdlp_opt_rate_mean=0.35,
        ),
        metric_key="ecdlp_classical_feasible_80",
        lo=2.0, hi=45.0, target=0.15, increasing=False, iters=14,
    )

    cal = base_res["historical_calibrations"]
    boundary_rows = [
        {
            "regime": "Central Reference (Jan 2027)",
            "qualifies_polymarket_quantum": True,
            "prior_threshold": "N0 median = 300q",
            "realized_qubits_at_break_median": None,
            "end_2027_target_prob": base_res["quantiles"]["ecdlp_quantum_static"]["p_end_2027"],
        },
        {
            "regime": "Quantum Q1 (Baseline SC, p0=1.5e-3, T_double=1.85y, no 2027 qLDPC, zero stall/lag)",
            "qualifies_polymarket_quantum": True,
            "prior_threshold": f"N0 prior median = {q1['threshold_param']:.0f}q (sigma=0.50)",
            "realized_qubits_at_break_median": q1["result"]["quantum_trajectories"]["realized_qubits_at_2027_break_median"],
            "realized_req_at_break_median": q1["result"]["quantum_trajectories"]["realized_req_at_2027_break_median"],
            "end_2027_target_prob": q1["result"]["quantiles"]["ecdlp_quantum_static"]["p_end_2027"],
        },
        {
            "regime": "Quantum Q2 (Aggressive: p0=1e-3, T_double=1.0y, immediate qLDPC, zero stall/lag)",
            "qualifies_polymarket_quantum": True,
            "prior_threshold": f"N0 prior median = {q2['threshold_param']:.0f}q (sigma=0.50)",
            "realized_qubits_at_break_median": q2["result"]["quantum_trajectories"]["realized_qubits_at_2027_break_median"],
            "realized_req_at_break_median": q2["result"]["quantum_trajectories"]["realized_req_at_2027_break_median"],
            "end_2027_target_prob": q2["result"]["quantiles"]["ecdlp_quantum_static"]["p_end_2027"],
        },
        {
            "regime": "Classical Check C0 (Kiltz c=2.0 fixed, p_valid=1.0, beta=0)",
            "qualifies_polymarket_quantum": False,
            "prior_threshold": "c=2.0, beta=0 (>87 bits; impossible to hit 2^80)",
            "realized_qubits_at_break_median": None,
            "end_2027_target_prob": c0_res["quantiles"]["ecdlp_classical_feasible_80"]["p_end_2027"],
        },
        {
            "regime": "Classical C1 (c lowered to U[1.45,1.65], p_valid=0.35, verify=0.35y, opt=0.35/y)",
            "qualifies_polymarket_quantum": False,
            "prior_threshold": f"max beta0 = {c1['threshold_param']:.1f} bits (down from ~50)",
            "realized_qubits_at_break_median": None,
            "end_2027_target_prob": c1["result"]["quantiles"]["ecdlp_classical_feasible_80"]["p_end_2027"],
        },
        {
            "regime": "SHA-256 S1 (Analytical Poisson 26 remaining Std-IV rounds, zero convex barrier)",
            "qualifies_polymarket_quantum": False,
            "prior_threshold": f"lambda >= {cal['sha256_2027_poisson_26r_rate_for_15pct']:.1f} rounds/yr (~{cal['sha256_2027_multiple_over_plateau']:.0f}x 2013-2024 plateau)",
            "realized_qubits_at_break_median": None,
            "end_2027_target_prob": 0.15,
        },
    ]

    print("Running exact 2^3 Shapley mechanism decomposition (Cultivation, qLDPC, Jumps/Covert)...")
    shapley_subsets = {}
    for c_on in (0, 1):
        for l_on in (0, 1):
            for j_on in (0, 1):
                scfg = replace(
                    base_cfg,
                    n_paths=25000,
                    ecdlp_zhang_valid_prior=0.0,
                    ecdlp_exog_alg_hazard=0.0,
                    q_sc_arch_eff_low=(base_cfg.q_sc_arch_eff_low if c_on else 1.0),
                    q_sc_arch_eff_high=(base_cfg.q_sc_arch_eff_high if c_on else 1.0),
                    q_qldpc_annual_hazard=(base_cfg.q_qldpc_annual_hazard if l_on else 0.0),
                    q_jump_annual_hazard=(base_cfg.q_jump_annual_hazard if j_on else 0.0),
                    q_covert_headstart_prob=(base_cfg.q_covert_headstart_prob if j_on else 0.0),
                )
                r_sub = run_full_model(scfg)["quantiles"]["ecdlp_quantum_static"]
                shapley_subsets[f"C{c_on}_L{l_on}_J{j_on}"] = {
                    "2035": r_sub["p_end_2035"],
                    "2040": r_sub["p_end_2040"],
                    "2045": r_sub["p_end_2045"],
                }
    shapley_values = {}
    for yr_s in ("2035", "2040", "2045"):
        def _shap(idx: int) -> float:
            tot = 0.0
            for c_on in (0, 1):
                for l_on in (0, 1):
                    for j_on in (0, 1):
                        bits = [c_on, l_on, j_on]
                        if bits[idx] == 0:
                            s = sum(bits)
                            w = (math.factorial(s) * math.factorial(2 - s)) / 6.0
                            k0 = f"C{bits[0]}_L{bits[1]}_J{bits[2]}"
                            bits[idx] = 1
                            k1 = f"C{bits[0]}_L{bits[1]}_J{bits[2]}"
                            tot += w * (shapley_subsets[k1][yr_s] - shapley_subsets[k0][yr_s])
            return tot
        shapley_values[yr_s] = {
            "base_trend_only": shapley_subsets["C0_L0_J0"][yr_s],
            "full_reference_quantum": shapley_subsets["C1_L1_J1"][yr_s],
            "total_delta": shapley_subsets["C1_L1_J1"][yr_s] - shapley_subsets["C0_L0_J0"][yr_s],
            "cultivation": _shap(0),
            "qldpc": _shap(1),
            "jumps_and_covert": _shap(2),
        }

    print("Running within-vendor hindcast, HASH160 checks, 8-10% Polymarket inversions, fast/slow platform sweep, and undisclosed AI-classical ECC stress scenarios...")
    sec_per_yr = 365.25 * 86400.0
    hash160_checks = {
        "grover_preimage_years_at_1M_crqc_1e7hz": ((math.pi / 4.0) * (2.0 ** 80) / (1e3 * 1e7)) / sec_per_yr,
        "cns_collision_years_1_crqc_1e7hz": ((2.0 ** 64) / 1e7) / sec_per_yr,
        "cns_collision_years_1M_crqc_1e7hz_M35": ((2.0 ** 64) / ((1e6 ** 0.6) * 1e7)) / sec_per_yr,
        "cns_collision_years_1M_crqc_10hz_M35": ((2.0 ** 64) / ((1e6 ** 0.6) * 10.0)) / sec_per_yr,
    }

    polymarket_target_sweep = {}
    for tgt_label, tgt_p in [("8pct", 0.08), ("10pct", 0.10), ("15pct", 0.15)]:
        r_q1 = find_threshold_15pct(
            lambda n0: replace(
                base_cfg, seed=20270301, n_paths=6000,
                q_phys_init_median=n0, q_phys_init_sigma=0.50,
                q_stall_prob=0.0, q_jump_annual_hazard=0.0, q_covert_headstart_prob=0.0,
                q_integration_lag_mean=0.0, q_integration_lag_halfwidth=0.0,
            ),
            metric_key="ecdlp_quantum_static",
            lo=2000.0, hi=800000.0, target=tgt_p, increasing=True, iters=14,
        )
        r_q2 = find_threshold_15pct(
            lambda n0: replace(
                base_cfg, seed=20270302, n_paths=6000,
                q_phys_init_median=n0, q_phys_init_sigma=0.50,
                q_err_init_median=1.0e-3, q_doubling_years_median=1.0,
                q_qldpc_start_year=2027.0, q_qldpc_annual_hazard=4.0,
                q_stall_prob=0.0, q_jump_annual_hazard=0.0, q_covert_headstart_prob=0.0,
                q_integration_lag_mean=0.0, q_integration_lag_halfwidth=0.0,
            ),
            metric_key="ecdlp_quantum_static",
            lo=500.0, hi=300000.0, target=tgt_p, increasing=True, iters=14,
        )
        polymarket_target_sweep[tgt_label] = {
            "target_prob": tgt_p,
            "Q1_prior_median_N0_sigma050": r_q1["threshold_param"],
            "Q2_prior_median_N0_sigma050": r_q2["threshold_param"],
        }

    # Undisclosed Frontier-AI Classical ECC Stress Scenarios (Dec 2-30, 2026 disclosures)
    # Analytical Gamma(shape=2, mean=tau_yr) maturation time combined with baseline quantum static-key CDF
    q_static_cdf = base_res["cdfs_end_of_year"]["ecdlp_quantum_static"]
    undisclosed_ai_classical_stress = {}
    for label, p_tr, mean_yr in [
        ("jeffreys_0of4_10pct_3.5yr", 0.5 / 5.0, 3.5),
        ("laplace_0of4_16.7pct_3.0yr", 1.0 / 6.0, 3.0),
        ("nist_uplift_30pct_2.5yr", 0.30, 2.5),
        ("low_transfer_5pct_4yr", 0.05, 4.0),
        ("moderate_transfer_20pct_3yr", 0.20, 3.0),
        ("high_transfer_50pct_2.5yr", 0.50, 2.5),
    ]:
        theta = mean_yr / 2.0
        by_yr = {}
        for yr in (2027, 2030, 2035, 2040, 2045):
            t = (yr + 1.0) - 2027.0
            f_cl = p_tr * (1.0 - (1.0 + t / theta) * math.exp(-t / theta))
            p_q = q_static_cdf[yr]
            by_yr[str(yr)] = {
                "classical_ai_prob": f_cl,
                "quantum_ref_prob": p_q,
                "combined_total_prob": 1.0 - (1.0 - p_q) * (1.0 - f_cl),
            }
        undisclosed_ai_classical_stress[label] = {
            "p_transfer": p_tr,
            "gamma2_mean_years": mean_yr,
            "by_year": by_yr,
        }

    td_g = (2023.1 - 2021.5) / math.log2(49.0 / 21.0)
    td_q = (2024.4 - 2023.4) / math.log2(56.0 / 32.0)
    hindcast = {
        "within_vendor_hardware": [
            {
                "vendor": "Google",
                "fit_points": "21q (2021.5) -> 49q (2023.1)",
                "fitted_doubling_years": td_g,
                "milestone": "Willow (2024.9)",
                "pred_qubits": 49.0 * (2.0 ** ((2024.9 - 2023.1) / td_g)),
                "actual_qubits": 105.0,
                "relative_error": (49.0 * (2.0 ** ((2024.9 - 2023.1) / td_g)) - 105.0) / 105.0,
            },
            {
                "vendor": "Quantinuum",
                "fit_points": "32q (2023.4) -> 56q (2024.4)",
                "fitted_doubling_years": td_q,
                "milestone": "Helios 98q (2025.8)",
                "pred_qubits": 56.0 * (2.0 ** ((2025.8 - 2024.4) / td_q)),
                "actual_qubits": 98.0,
                "relative_error": (56.0 * (2.0 ** ((2025.8 - 2024.4) / td_q)) - 98.0) / 98.0,
            },
            {
                "vendor": "Quantinuum",
                "fit_points": "32q (2023.4) -> 56q (2024.4)",
                "fitted_doubling_years": td_q,
                "milestone": "Helios 137q (2026.8)",
                "pred_qubits": 56.0 * (2.0 ** ((2026.8 - 2024.4) / td_q)),
                "actual_qubits": 137.0,
                "relative_error": (56.0 * (2.0 ** ((2026.8 - 2024.4) / td_q)) - 137.0) / 137.0,
            },
        ],
        "hash160_checks": hash160_checks,
        "polymarket_target_sweep_sigma050": polymarket_target_sweep,
        "undisclosed_ai_classical_ecc_stress": undisclosed_ai_classical_stress,
        "shor_toffoli_2017_2020_slope_per_yr": math.log(3.0e9 / 1.26e11) / 3.0,
        "shor_unbounded_2026_pred_toffolis": 3.0e9 * math.exp((math.log(3.0e9 / 1.26e11) / 3.0) * 6.25),
    }

    w_fast_sweep = {}
    for wf in (0.20, 0.40, 0.60, 0.85):
        rwf = run_full_model(replace(base_cfg, n_paths=25000, q_fast_clock_prob=wf))["quantiles"]
        w_fast_sweep[f"w_fast_{wf:.2f}"] = {
            "w_fast": wf,
            "static_2035": rwf["ecdlp_quantum_static"]["p_end_2035"],
            "mempool_2035": rwf["ecdlp_quantum_mempool"]["p_end_2035"],
            "static_2040": rwf["ecdlp_quantum_static"]["p_end_2040"],
            "mempool_2040": rwf["ecdlp_quantum_mempool"]["p_end_2040"],
            "ratio_2040": rwf["ecdlp_quantum_mempool"]["p_end_2040"] / rwf["ecdlp_quantum_static"]["p_end_2040"],
            "static_2045": rwf["ecdlp_quantum_static"]["p_end_2045"],
            "mempool_2045": rwf["ecdlp_quantum_mempool"]["p_end_2045"],
        }

    # Independent Structural Model B: Empirical vendor-roadmap schedule slip (NO shared stall cap or integration lag with Model A)
    L_ibm = (2029.5 - 2027.0) + 4.0 * math.log10(1151.0 / 200.0)
    model_b_regimes = {}
    for label, sm in [
        ("on_schedule_1.1x", 1.1),
        ("mid_slip_1.7x", 1.7),
        ("heavy_slip_2.4x", 2.4),
    ]:
        rb = np.random.default_rng(20270801)
        S = rb.lognormal(math.log(sm), 0.50, size=50000)
        dfid = rb.lognormal(math.log(2.0), 0.45, size=50000)
        T_b = 2027.0 + L_ibm * S + dfid
        model_b_regimes[label] = {
            str(yr): float(np.mean(T_b <= yr + 1.0))
            for yr in (2027, 2030, 2035, 2040, 2045)
        }
    r_out_b = np.random.default_rng(20270810)
    ens_b_samples = {yr: [] for yr in (2027, 2030, 2035, 2036, 2040, 2041, 2045)}
    for i in range(200):
        sm = float(r_out_b.uniform(1.1, 2.5))
        lb = float(r_out_b.uniform(4.0, 7.0))
        fm = float(r_out_b.uniform(1.0, 4.0))
        ri = np.random.default_rng(20270811 + i)
        S = ri.lognormal(math.log(sm), 0.50, size=1000)
        dfid = ri.lognormal(math.log(fm), 0.45, size=1000)
        T_b = 2027.0 + lb * S + dfid
        for yr in ens_b_samples:
            ens_b_samples[yr].append(float(np.mean(T_b <= yr + 1.0)))
    model_b_ensemble = {
        str(yr): {
            "pooled_mean": float(np.mean(ens_b_samples[yr])),
            "p10": float(np.percentile(ens_b_samples[yr], 10)),
            "p50": float(np.percentile(ens_b_samples[yr], 50)),
            "p90": float(np.percentile(ens_b_samples[yr], 90)),
        }
        for yr in ens_b_samples
    }

    print("Running hierarchical joint prior-uncertainty ensemble (200 worlds x 1,000 paths = 200,000 trajectories)...")
    joint_ensemble = run_joint_prior_ensemble(base_cfg, n_worlds=200, inner_paths=1000, seed=20270900)

    sens_csv = OUT_DIR / "sensitivity_table.csv"
    with sens_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(sens_rows[0].keys()))
        w.writeheader()
        for row in sens_rows:
            w.writerow({k: (f"{v:.6f}" if isinstance(v, float) else v) for k, v in row.items()})

    summary = {
        "historical_calibrations": cal,
        "out_of_sample_hindcast": hindcast,
        "fast_slow_platform_sweep": w_fast_sweep,
        "structural_model_b_logical_roadmaps": {
            "ibm_on_time_1151L_lead_years": L_ibm,
            "slip_regimes": model_b_regimes,
            "ensemble_200_worlds": model_b_ensemble,
        },
        "joint_prior_uncertainty_ensemble": joint_ensemble,
        "shapley_mechanism_decomposition_quantum_static": {
            "subsets_C_cultiv_L_qldpc_J_jumps": shapley_subsets,
            "shapley_values": shapley_values,
        },
        "baseline_quantiles": base_res["quantiles"],
        "baseline_cdfs_end_of_year": base_res["cdfs_end_of_year"],
        "first_break_attribution_ecdlp_by_end_2045": base_res["first_break_attribution_ecdlp_by_end_2045"],
        "quantum_sha256_analytical": base_res["quantum_sha256_analytical"],
        "quantum_hardware_crossover_median": {
            "req_phys_2027_sim_median": base_res["quantum_trajectories"]["req_phys_med"][0],
            "avail_phys_2027": base_res["quantum_trajectories"]["avail_phys_med"][0],
            "req_phys_end_2035": base_res["quantum_trajectories"]["req_phys_med"][36],
            "avail_phys_end_2035": base_res["quantum_trajectories"]["avail_phys_med"][36],
            "req_phys_end_2040": base_res["quantum_trajectories"]["req_phys_med"][56],
            "avail_phys_end_2040": base_res["quantum_trajectories"]["avail_phys_med"][56],
        },
        "sensitivity": sens_rows,
        "boundary_sweep_15pct_2027": boundary_rows,
        "boundary_sigma_sensitivity": {"Q1": q1_sigma_sweep, "Q2": q2_sigma_sweep},
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    render_fig1_cdfs(base_res, OUT_DIR / "fig1_ecdlp_cdfs.svg")
    render_fig2_sha256_empirical(OUT_DIR / "fig2_sha256_margins.svg")
    render_fig3_sensitivity(sens_rows, OUT_DIR / "fig3_sensitivity_2040.svg")
    render_fig4_crossover(OUT_DIR / "fig4_ecdlp_cost_vs_bits.svg")

    print("\n=== SIGMA SENSITIVITY FOR 15% 2027 INVERSION (Q1 & Q2) ===")
    print(json.dumps({"Q1": q1_sigma_sweep, "Q2": q2_sigma_sweep}, indent=2))

    print("\n=== JOINT PRIOR-UNCERTAINTY ENSEMBLE (200 WORLDS x 1,000 PATHS, MEAN [10th-90th PCT]) ===")
    for k, by_yr in joint_ensemble["quantiles_by_milestone"].items():
        parts = [f"{y}:mean={by_yr[str(y)]['pooled_mean']*100:4.1f}% [{by_yr[str(y)]['p10']*100:4.1f}-{by_yr[str(y)]['p90']*100:4.1f}]" for y in [2027, 2030, 2035, 2036, 2040, 2041, 2045]]
        print(f"  {k:28s} | " + " | ".join(parts))
    print("\n=== GOOGLE-CALIBRATED SCENARIO (2027, 2030, 2035, 2036, 2040, 2041, 2045) ===")
    for k in ["ecdlp_quantum_static", "ecdlp_quantum_mempool", "ecdlp_classical_feasible_80", "joint_ecdlp_static"]:
        q = base_res["quantiles"][k]
        parts = [f"{y}:{q[f'p_end_{y}']*100:5.2f}%" for y in [2027, 2030, 2035, 2036, 2040, 2041, 2045]]
        print(f"  {k:28s} | " + " | ".join(parts))
    print("\n=== 15% END-2027 THRESHOLD BOUNDARY SWEEPS ===")
    for r in boundary_rows:
        print(f"  {r['regime']}\n    -> {r['prior_threshold']} | realized_q={r.get('realized_qubits_at_break_median')} | realized_req={r.get('realized_req_at_break_median')} | p2027={r['end_2027_target_prob']*100:.2f}%")
    print("\n=== SPEARMAN RANK CORRELATIONS ACROSS 200 WORLDS (JOINT ECDLP) ===")
    print(json.dumps(joint_ensemble["spearman_rank_correlations_joint_ecdlp"], indent=2))
    print("\n=== SENSITIVITY (N=25,000) ===")
    for r in sens_rows:
        print(f"  {r['scenario']:40s} | E27={r['ecdlp_end_2027']*100:4.2f}% | E30={r['joint_end_2030']*100:4.2f}% | Q35={r['q_static_end_2035']*100:4.1f}% | QM35={r['q_mempool_end_2035']*100:4.1f}% | C35={r['cl_ecdlp80_end_2035']*100:3.1f}% | J35={r['joint_end_2035']*100:4.1f}% | J40={r['joint_end_2040']*100:4.1f}% | J45={r['joint_end_2045']*100:4.1f}%")


if __name__ == "__main__":
    main()
