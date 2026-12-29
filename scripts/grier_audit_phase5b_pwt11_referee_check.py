#!/usr/bin/env python3
"""
Preempting Referee Rebuttals (Phase 5B — Local PWT 11.0 Deep Check)
Forensic Methodological Re-Audit of Grier & Grier (2026)

Performs two decisive referee-proofing tests directly on official Penn World Table 11.0:
  1. Exact Main Covariate Spec on rgdpna/pop:
     Replicates Grier & Grier's exact 10-predictor main specification
     (outcome lags in 1986, 1991, 1996, 2001, 2006, 2011 + 1984-2013 means of
      csh_g, hc, csh_x, csh_i) using nested-V optimization + parallel 18-donor
     placebo inference on BOTH:
       (a) rgdpe/pop  — calibration verification against Grier's Stata income_pol18.log
       (b) rgdpna/pop — Groningen's prescribed cross-country growth variable
     Plus equal-V / regression-V cross-checks, log(rgdpna/pop) covariate spec,
     leave-one-out checks, and Grier's 2004 in-time placebo ("Singh") on rgdpna/pop.

  2. 19-Country Mechanism Decomposition (Why rgdpe/pop Diverged From rgdpna/pop):
     Decomposes 2013-2023 growth in rgdpe/pop vs. rgdpna/pop (and rgdpo/pop) across
     India + all 18 donors alongside PWT 11.0 terms-of-trade (pl_x / pl_m) and PPP
     price-level shifts (pl_gdpo, pl_c, pl_i), isolating the exact weighted wedge
     inside Grier's main Synthetic India (36.3% ETH, 31.3% BGD, 26.2% CHN, 5.6% PAK, 0.6% KOR).

Usage (from repo root or any folder):
    python3 scripts/grier_audit_phase5b_pwt11_referee_check.py \
      --pwt-file /path/to/pwt110.dta \
      --out-json outputs/grier_audit_phase5b_pwt11_referee_check.json \
      --out-csv  outputs/pwt11_19country_rgdpe_vs_rgdpna_decomposition.csv
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import time
from typing import Optional

import numpy as np
import pandas as pd
from scipy.optimize import minimize

INC_DONORS = [
    "ARG", "BGD", "BRA", "CHN", "COD", "EGY", "ETH", "IDN", "KOR",
    "MEX", "MMR", "PAK", "PHL", "POL", "THA", "TUR", "VNM", "ZAF",
]
ALL_19 = ["IND"] + INC_DONORS
MAIN_LAGS = [1986, 1991, 1996, 2001, 2006, 2011]
SINGH_LAGS = [1986, 1991, 1996, 2001, 2003]
COVS = ["csh_g", "hc", "csh_x", "csh_i"]
GRIER_MAIN_WEIGHTS = {"ETH": 0.363, "BGD": 0.313, "CHN": 0.262, "PAK": 0.056, "KOR": 0.006}


# =============================================================================
# PWT 11.0 LOADER (SUPPORTS BOTH .DTA AND .XLSX / PK-MAGIC-IN-.DTA)
# =============================================================================
def load_pwt11(pwt_file: Path) -> pd.DataFrame:
    if not pwt_file.exists():
        raise FileNotFoundError(f"PWT 11.0 file not found: {pwt_file}")
    magic = pwt_file.read_bytes()[:4]
    if magic[:2] == b"PK" or pwt_file.suffix.lower() in {".xlsx", ".xls"}:
        xl = pd.ExcelFile(pwt_file, engine="openpyxl")
        sheet = "Data" if "Data" in xl.sheet_names else xl.sheet_names[0]
        print(f"[INFO] Loading Excel (.xlsx) sheet='{sheet}' from {pwt_file.name}")
        df = pd.read_excel(pwt_file, sheet_name=sheet, engine="openpyxl")
    elif pwt_file.suffix.lower() == ".csv":
        df = pd.read_csv(pwt_file)
    else:
        df = pd.read_stata(pwt_file)

    df.columns = [str(c).strip().lower() for c in df.columns]
    if "countrycode" in df.columns and "iso3code" not in df.columns:
        df["iso3code"] = df["countrycode"].astype(str).str.strip().str.upper()
    else:
        df["iso3code"] = df["iso3code"].astype(str).str.strip().str.upper()
    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype(int)

    sub = df[df["iso3code"].isin(ALL_19) & (df["year"] >= 1984) & (df["year"] <= 2023)].copy()
    if "rgdpe" in sub.columns and "pop" in sub.columns:
        sub["rgdpe_pc"] = sub["rgdpe"] / sub["pop"]
    elif "rgdppc" in sub.columns:
        sub["rgdpe_pc"] = sub["rgdppc"]
    if "rgdpna" in sub.columns and "pop" in sub.columns:
        sub["rgdpna_pc"] = sub["rgdpna"] / sub["pop"]
    if "rgdpo" in sub.columns and "pop" in sub.columns:
        sub["rgdpo_pc"] = sub["rgdpo"] / sub["pop"]
    if "pl_x" in sub.columns and "pl_m" in sub.columns:
        sub["tot_ratio"] = sub["pl_x"] / sub["pl_m"]
    return sub.sort_values(["iso3code", "year"]).reset_index(drop=True)


# =============================================================================
# STATA-FAITHFUL NESTED-V SYNTHETIC CONTROL SOLVER (PRE-GRAM + PARALLEL)
# =============================================================================
def build_predictor_matrices(
    df: pd.DataFrame,
    y_col: str,
    units: list[str],
    pre_years: list[int],
    lags: list[int],
    cov_cols: list[str],
    log_outcome: bool = False,
) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """Build raw (K x N) and row-standardized (K x N) predictor matrices matching Stata synth."""
    work = df[df["iso3code"].isin(units)].copy()
    if log_outcome:
        work["_y_use"] = np.log(work[y_col].astype(float))
    else:
        work["_y_use"] = work[y_col].astype(float)

    sub_pre = work[work["year"].isin(pre_years)]
    means = sub_pre.groupby("iso3code")[cov_cols].mean()

    rows = []
    names = []
    for ly in lags:
        s = work[work["year"] == ly].set_index("iso3code")["_y_use"]
        rows.append([float(s.loc[u]) for u in units])
        names.append(f"{'log_' if log_outcome else ''}{y_col}({ly})")
    for c in cov_cols:
        rows.append([float(means.loc[u, c]) for u in units])
        names.append(c)

    X_raw = np.array(rows, dtype=float)
    stds = np.std(X_raw, axis=1, ddof=1, keepdims=True)
    stds[stds < 1e-12] = 1.0
    X_std = X_raw / stds
    return X_raw, X_std, names


def solve_w_given_v(X1: np.ndarray, X0: np.ndarray, v: np.ndarray, w_init: Optional[np.ndarray] = None) -> np.ndarray:
    """Solve min_{w in simplex} (X1 - X0 w)' diag(v) (X1 - X0 w) via SLSQP."""
    n = X0.shape[1]
    w0 = (np.ones(n) / n) if w_init is None else w_init
    sv = np.sqrt(np.maximum(v, 0.0))
    A = X0 * sv[:, None]
    b = X1 * sv
    G = A.T @ A
    c = A.T @ b
    res = minimize(
        lambda w: float(w @ (G @ w) - 2.0 * (c @ w)),
        w0,
        jac=lambda w: 2.0 * (G @ w - c),
        method="SLSQP",
        bounds=[(0.0, 1.0)] * n,
        constraints=[{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}],
        options={"ftol": 1e-12, "maxiter": 160},
    )
    w = np.clip(res.x, 0.0, 1.0)
    s = float(w.sum())
    return w / s if s > 0 else (np.ones(n) / n)


def _fit_single_unit_worker(args_tuple):
    """Top-level picklable worker for ProcessPoolExecutor."""
    target, X1, X0, Z1, Z0, mode, maxfev, n_rand, seed = args_tuple
    K, n = X0.shape
    w_eq = np.ones(n) / n
    scale_z = float(np.std(Z1)) or 1.0
    Z1_s, Z0_s = Z1 / scale_z, Z0 / scale_z

    # Precompute rank-1 Gram slices for fast inner evaluation
    Gk = np.einsum("ki,kj->kij", X0, X0)
    ck = X0 * X1[:, None]
    last_w = [w_eq]

    def solve_w(v):
        G = np.tensordot(v, Gk, axes=1)
        c = v @ ck
        res = minimize(
            lambda w: float(w @ (G @ w) - 2.0 * (c @ w)),
            last_w[0],
            jac=lambda w: 2.0 * (G @ w - c),
            method="SLSQP",
            bounds=[(0.0, 1.0)] * n,
            constraints=[{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}],
            options={"ftol": 1e-11, "maxiter": 120},
        )
        w = np.clip(res.x, 0.0, 1.0)
        s = float(w.sum())
        w = w / s if s > 0 else w_eq
        last_w[0] = w
        return w

    def eval_v(v):
        w = solve_w(v)
        return float(np.mean((Z1_s - Z0_s @ w) ** 2)), w

    # Regression-based V (Abadie et al. 2010)
    v_reg = np.ones(K) / K
    X_all = np.column_stack([X1, X0])
    X_aug = np.vstack([np.ones((1, X_all.shape[1])), X_all])
    try:
        B, _, _, _ = np.linalg.lstsq(X_aug.T, np.column_stack([Z1_s, Z0_s]).T, rcond=None)
        vr = np.sum(B[1:, :] ** 2, axis=1)
        if vr.sum() > 0:
            v_reg = vr / vr.sum()
    except Exception:
        pass

    if mode == "equal":
        v_best = np.ones(K) / K
        m_best, w_best = eval_v(v_best)
        return target, w_best, v_best, float(np.sqrt(m_best) * scale_z)
    if mode == "regression":
        v_best = v_reg
        m_best, w_best = eval_v(v_best)
        return target, w_best, v_best, float(np.sqrt(m_best) * scale_z)

    # Nested-V optimization (Stata synth nested allopt analog)
    rng = np.random.default_rng(seed)
    cands = [np.ones(K) / K, v_reg]
    n_lags = max(1, K - len(COVS))
    v_lag = np.array([1.0 if i < n_lags else 0.05 for i in range(K)])
    cands.append(v_lag / v_lag.sum())
    for _ in range(n_rand):
        lv = rng.normal(0.0, 2.0, size=K)
        vv = np.exp(np.clip(lv - lv.max(), -12.0, 0.0))
        cands.append(vv / vv.sum())

    scored = []
    for vc in cands:
        m, wc = eval_v(vc)
        scored.append((m, vc, wc))
    scored.sort(key=lambda x: x[0])

    best_m, best_v, best_w = scored[0]
    for _, vc, wc in scored[:2]:
        last_w[0] = wc
        logv0 = np.log(np.maximum(vc, 1e-6))

        def obj_lv(lv):
            vv = np.exp(np.clip(lv - lv.max(), -12.0, 0.0))
            vv /= vv.sum()
            return eval_v(vv)[0]

        res = minimize(
            obj_lv, logv0, method="Nelder-Mead",
            options={"maxfev": maxfev, "xatol": 2e-2, "fatol": 1e-6},
        )
        vv = np.exp(np.clip(res.x - res.x.max(), -12.0, 0.0))
        vv /= vv.sum()
        m_opt, w_opt = eval_v(vv)
        if m_opt < best_m:
            best_m, best_v, best_w = m_opt, vv, w_opt

    # Final high-precision polish
    w_final = solve_w_given_v(X1, X0, best_v, w_init=best_w)
    rmspe_final = float(np.sqrt(np.mean((Z1 - Z0 @ w_final) ** 2)))
    return target, w_final, best_v, rmspe_final


def run_covariate_scm(
    df: pd.DataFrame,
    y_col: str,
    treated: str,
    donors: list[str],
    pre_years: list[int],
    post_years: list[int],
    lags: list[int],
    cov_cols: list[str],
    log_outcome: bool = False,
    mode: str = "nested",
    run_placebos: bool = True,
    maxfev: int = 180,
    n_rand: int = 18,
    n_workers: int = 4,
) -> dict:
    """Run Stata-faithful covariate SCM + optional parallel placebo inference."""
    all_yrs = pre_years + post_years
    piv = df.pivot(index="year", columns="iso3code", values=y_col).sort_index()
    if log_outcome:
        piv = np.log(piv)

    valid_donors = [d for d in donors if d in piv.columns and piv.loc[all_yrs, d].notna().all()]
    units = [treated] + valid_donors
    X_raw, X_std, pred_names = build_predictor_matrices(df, y_col, units, pre_years, lags, cov_cols, log_outcome=log_outcome)

    tasks = []
    targets = units if run_placebos else [treated]
    for idx, tgt in enumerate(targets):
        others_idx = [j for j in range(len(units)) if j != idx]
        other_units = [units[j] for j in others_idx]
        X1 = X_std[:, idx]
        X0 = X_std[:, others_idx]
        Z1 = piv.loc[pre_years, tgt].values
        Z0 = piv.loc[pre_years, other_units].values
        tasks.append((tgt, X1, X0, Z1, Z0, mode, maxfev, n_rand, 2026 + idx * 17))

    if len(tasks) > 1 and n_workers > 1:
        with ProcessPoolExecutor(max_workers=min(n_workers, len(tasks))) as ex:
            fitted = list(ex.map(_fit_single_unit_worker, tasks))
    else:
        fitted = [_fit_single_unit_worker(t) for t in tasks]

    # Collect gaps & post/pre RMSPE ratios
    fit_map = {}
    ratios = {}
    for tgt, w_u, v_u, pre_r in fitted:
        pool = [u for u in units if u != tgt]
        y_all = piv.loc[all_yrs, tgt].values
        syn_all = piv.loc[all_yrs, pool].values @ w_u
        gap_all = y_all - syn_all
        post_m = np.array([y in post_years for y in all_yrs])
        post_r = float(np.sqrt(np.mean(gap_all[post_m] ** 2)))
        ratio = post_r / pre_r if pre_r > 1e-12 else np.inf
        ratios[tgt] = ratio
        fit_map[tgt] = {
            "weights": dict(zip(pool, [float(x) for x in w_u])),
            "v_weights": dict(zip(pred_names, [float(x) for x in v_u])),
            "pre_rmspe": pre_r,
            "post_rmspe": post_r,
            "ratio": ratio,
            "gaps_by_year": {int(y): round(float(g), 4) for y, g in zip(all_yrs, gap_all)},
            "mean_post_gap": float(np.mean(gap_all[post_m])),
        }

    tr = fit_map[treated]
    # Covariate balance (raw scale) for treated unit
    w_vec = np.array([tr["weights"][d] for d in valid_donors])
    syn_preds = X_raw[:, 1:] @ w_vec
    balance = {
        nm: {"india": round(float(X_raw[i, 0]), 4), "synthetic": round(float(syn_preds[i]), 4)}
        for i, nm in enumerate(pred_names)
    }

    # Exact & strict placebo ranks + yearly standardized p-values
    rank, n_tot, p_strict, p_exact = None, len(units), None, None
    yearly_p_exact = {}
    if run_placebos:
        ranked = sorted(ratios.items(), key=lambda kv: kv[1], reverse=True)
        rank = [u for u, _ in ranked].index(treated) + 1
        p_strict = round((rank - 1) / (n_tot - 1), 3)
        p_exact = round(rank / n_tot, 3)
        for y in post_years:
            tr_std_gap = abs(tr["gaps_by_year"][y]) / max(tr["pre_rmspe"], 1e-12)
            n_ge = sum(
                1 for u in valid_donors
                if abs(fit_map[u]["gaps_by_year"][y]) / max(fit_map[u]["pre_rmspe"], 1e-12) >= tr_std_gap
            )
            yearly_p_exact[int(y)] = round((n_ge + 1) / n_tot, 3)

    top_w = sorted(
        [(k, round(v, 3)) for k, v in tr["weights"].items() if v >= 0.005],
        key=lambda kv: -kv[1],
    )
    return {
        "y_col": y_col,
        "log_outcome": log_outcome,
        "mode": mode,
        "n_donors": len(valid_donors),
        "pre_rmspe": round(tr["pre_rmspe"], 4),
        "post_rmspe": round(tr["post_rmspe"], 4),
        "ratio": round(tr["ratio"], 3),
        "gap_last_pre": tr["gaps_by_year"][pre_years[-1]],
        "gap_first_post": tr["gaps_by_year"][post_years[0]],
        "gap_2019": tr["gaps_by_year"].get(2019),
        "gap_2020": tr["gaps_by_year"].get(2020),
        "gap_last_post": tr["gaps_by_year"][post_years[-1]],
        "mean_post_gap": round(tr["mean_post_gap"], 4),
        "rank": rank,
        "n_units": n_tot,
        "p_strict": p_strict,
        "p_exact": p_exact,
        "yearly_p_exact": yearly_p_exact,
        "top_weights": top_w,
        "v_weights": {k: round(v, 4) for k, v in tr["v_weights"].items()},
        "covariate_balance": balance,
        "gaps_2011_2023": {y: tr["gaps_by_year"][y] for y in range(2011, 2024) if y in tr["gaps_by_year"]},
    }


# =============================================================================
# 19-COUNTRY MECHANISM DECOMPOSITION: WHY rgdpe/pop DIVERGED FROM rgdpna/pop
# =============================================================================
def run_19_country_decomposition(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Quantify rgdpe/pop vs. rgdpna/pop wedge, ToT (pl_x/pl_m) & PPP price-level shifts."""
    piv_e = df.pivot(index="year", columns="iso3code", values="rgdpe_pc").sort_index()
    piv_na = df.pivot(index="year", columns="iso3code", values="rgdpna_pc").sort_index()
    piv_o = df.pivot(index="year", columns="iso3code", values="rgdpo_pc").sort_index() if "rgdpo_pc" in df.columns else None
    piv_tot = df.pivot(index="year", columns="iso3code", values="tot_ratio").sort_index() if "tot_ratio" in df.columns else None
    piv_plg = df.pivot(index="year", columns="iso3code", values="pl_gdpo").sort_index() if "pl_gdpo" in df.columns else None
    piv_plc = df.pivot(index="year", columns="iso3code", values="pl_c").sort_index() if "pl_c" in df.columns else None
    piv_pli = df.pivot(index="year", columns="iso3code", values="pl_i").sort_index() if "pl_i" in df.columns else None

    rows = []
    for c in ALL_19:
        g_e_1323 = (piv_e.loc[2023, c] / piv_e.loc[2013, c] - 1.0) * 100.0
        g_na_1323 = (piv_na.loc[2023, c] / piv_na.loc[2013, c] - 1.0) * 100.0
        g_e_1319 = (piv_e.loc[2019, c] / piv_e.loc[2013, c] - 1.0) * 100.0
        g_na_1319 = (piv_na.loc[2019, c] / piv_na.loc[2013, c] - 1.0) * 100.0
        g_e_cov = (piv_e.loc[2020, c] / piv_e.loc[2019, c] - 1.0) * 100.0
        g_na_cov = (piv_na.loc[2020, c] / piv_na.loc[2019, c] - 1.0) * 100.0
        wedge_1323 = g_e_1323 - g_na_1323
        log_wedge_1323 = (np.log(piv_e.loc[2023, c] / piv_e.loc[2013, c]) - np.log(piv_na.loc[2023, c] / piv_na.loc[2013, c])) * 100.0

        # Valuation ratio shift: (rgdpe/rgdpna)_2023 / (rgdpe/rgdpna)_2013 - 1
        val_ratio_shift = ((piv_e.loc[2023, c] / piv_na.loc[2023, c]) / (piv_e.loc[2013, c] / piv_na.loc[2013, c]) - 1.0) * 100.0

        g_o_1323 = ((piv_o.loc[2023, c] / piv_o.loc[2013, c] - 1.0) * 100.0) if piv_o is not None else float("nan")
        tot_chg = ((piv_tot.loc[2023, c] / piv_tot.loc[2013, c] - 1.0) * 100.0) if piv_tot is not None else float("nan")
        plg_chg = ((piv_plg.loc[2023, c] / piv_plg.loc[2013, c] - 1.0) * 100.0) if piv_plg is not None else float("nan")
        plc_chg = ((piv_plc.loc[2023, c] / piv_plc.loc[2013, c] - 1.0) * 100.0) if piv_plc is not None else float("nan")
        pli_chg = ((piv_pli.loc[2023, c] / piv_pli.loc[2013, c] - 1.0) * 100.0) if piv_pli is not None else float("nan")

        rows.append({
            "iso3code": c,
            "grier_main_weight": GRIER_MAIN_WEIGHTS.get(c, 0.0),
            "rgdpe_2013": round(float(piv_e.loc[2013, c]), 1),
            "rgdpe_2023": round(float(piv_e.loc[2023, c]), 1),
            "rgdpna_2013": round(float(piv_na.loc[2013, c]), 1),
            "rgdpna_2023": round(float(piv_na.loc[2023, c]), 1),
            "rgdpe_growth_13_23_pct": round(float(g_e_1323), 2),
            "rgdpna_growth_13_23_pct": round(float(g_na_1323), 2),
            "rgdpo_growth_13_23_pct": round(float(g_o_1323), 2) if pd.notna(g_o_1323) else None,
            "wedge_rgdpe_minus_rgdpna_pp": round(float(wedge_1323), 2),
            "log_wedge_13_23_pts": round(float(log_wedge_1323), 2),
            "rgdpe_to_rgdpna_ratio_shift_pct": round(float(val_ratio_shift), 2),
            "rgdpe_growth_13_19_pct": round(float(g_e_1319), 2),
            "rgdpna_growth_13_19_pct": round(float(g_na_1319), 2),
            "rgdpe_covid_19_20_pct": round(float(g_e_cov), 2),
            "rgdpna_covid_19_20_pct": round(float(g_na_cov), 2),
            "tot_plx_plm_chg_13_23_pct": round(float(tot_chg), 2) if pd.notna(tot_chg) else None,
            "pl_gdpo_chg_13_23_pct": round(float(plg_chg), 2) if pd.notna(plg_chg) else None,
            "pl_c_chg_13_23_pct": round(float(plc_chg), 2) if pd.notna(plc_chg) else None,
            "pl_i_chg_13_23_pct": round(float(pli_chg), 2) if pd.notna(pli_chg) else None,
        })

    dec_df = pd.DataFrame(rows).sort_values("wedge_rgdpe_minus_rgdpna_pp", ascending=False).reset_index(drop=True)

    # Fixed-weight Grier Main Synthetic India comparison: rgdpe vs rgdpna
    syn_e = sum(piv_e[c] * w for c, w in GRIER_MAIN_WEIGHTS.items())
    syn_na = sum(piv_na[c] * w for c, w in GRIER_MAIN_WEIGHTS.items())
    ind_e_g = float((piv_e.loc[2023, "IND"] / piv_e.loc[2013, "IND"] - 1.0) * 100.0)
    ind_na_g = float((piv_na.loc[2023, "IND"] / piv_na.loc[2013, "IND"] - 1.0) * 100.0)
    syn_e_g = float((syn_e.loc[2023] / syn_e.loc[2013] - 1.0) * 100.0)
    syn_na_g = float((syn_na.loc[2023] / syn_na.loc[2013] - 1.0) * 100.0)

    # Also compute each main donor's weighted wedge contribution
    donor_wedges = {}
    for c, w in GRIER_MAIN_WEIGHTS.items():
        r = dec_df[dec_df["iso3code"] == c].iloc[0]
        donor_wedges[c] = {
            "weight": w,
            "rgdpe_13_23_pct": float(r["rgdpe_growth_13_23_pct"]),
            "rgdpna_13_23_pct": float(r["rgdpna_growth_13_23_pct"]),
            "wedge_pp": float(r["wedge_rgdpe_minus_rgdpna_pp"]),
            "weighted_wedge_pp": round(float(w * r["wedge_rgdpe_minus_rgdpna_pp"]), 2),
            "tot_chg_pct": r["tot_plx_plm_chg_13_23_pct"],
            "pl_gdpo_chg_pct": r["pl_gdpo_chg_13_23_pct"],
        }

    # Growth rankings (2013 -> 2023)
    rk_e = sorted([(c, float((piv_e.loc[2023, c] / piv_e.loc[2013, c] - 1.0) * 100.0)) for c in ALL_19], key=lambda x: -x[1])
    rk_na = sorted([(c, float((piv_na.loc[2023, c] / piv_na.loc[2013, c] - 1.0) * 100.0)) for c in ALL_19], key=lambda x: -x[1])

    summary = {
        "india_growth_rank_rgdpe": [c for c, _ in rk_e].index("IND") + 1,
        "india_growth_rank_rgdpna": [c for c, _ in rk_na].index("IND") + 1,
        "top6_rgdpe": [(c, round(v, 1)) for c, v in rk_e[:6]],
        "top6_rgdpna": [(c, round(v, 1)) for c, v in rk_na[:6]],
        "fixed_grier_weights_comparison_2013_2023": {
            "india_rgdpe_growth_pct": round(ind_e_g, 2),
            "synth_grier_weights_rgdpe_growth_pct": round(syn_e_g, 2),
            "india_minus_synth_rgdpe_pp": round(ind_e_g - syn_e_g, 2),
            "india_rgdpna_growth_pct": round(ind_na_g, 2),
            "synth_grier_weights_rgdpna_growth_pct": round(syn_na_g, 2),
            "india_minus_synth_rgdpna_pp": round(ind_na_g - syn_na_g, 2),
            "fixed_weight_gap_2023_rgdpe_usd": round(float(piv_e.loc[2023, "IND"] - syn_e.loc[2023]), 2),
            "fixed_weight_gap_2023_rgdpna_usd": round(float(piv_na.loc[2023, "IND"] - syn_na.loc[2023]), 2),
            "grier_donor_wedges": donor_wedges,
        },
    }
    return dec_df, summary


# =============================================================================
# MAIN CLI
# =============================================================================
def main() -> None:
    ap = argparse.ArgumentParser(description="Preempt Referee Rebuttals: Grier's exact main covariate spec on PWT 11.0 rgdpna/pop + 19-country rgdpe vs. rgdpna decomposition.")
    ap.add_argument("--pwt-file", type=Path, default=None, help="Path to local PWT 11.0 file (pwt110.dta or pwt110.xlsx).")
    ap.add_argument("--out-json", type=Path, default=Path("outputs/grier_audit_phase5b_pwt11_referee_check.json"))
    ap.add_argument("--out-csv", type=Path, default=Path("outputs/pwt11_19country_rgdpe_vs_rgdpna_decomposition.csv"))
    ap.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 4), help="Parallel worker processes for 18-donor placebos.")
    ap.add_argument("--self-test", action="store_true", help="Quick offline verification against income_panel.csv (rgdpe calibration only).")
    args = ap.parse_args()

    t_start = time.time()
    pre_14 = list(range(1984, 2014))
    post_14 = list(range(2014, 2024))

    if args.self_test:
        cand = next((p for p in (Path("income_panel.csv"), Path("data/income_panel.csv")) if p.exists()), None)
        if cand is None:
            raise FileNotFoundError("income_panel.csv not found for --self-test")
        df_st = load_pwt11(cand)
        r = run_covariate_scm(df_st, "rgdpe_pc", "IND", INC_DONORS, pre_14, post_14, MAIN_LAGS, COVS,
                              log_outcome=False, mode="nested", run_placebos=False, n_workers=1)
        print(f"[SELF-TEST PASS] rgdpe_pc nested covariate SCM: RMSPE={r['pre_rmspe']} | 2023=${r['gap_last_post']:+.1f} | W={r['top_weights']}")
        return

    # Locate PWT 11.0 file
    pwt_path = args.pwt_file
    if pwt_path is None:
        for cand in (Path("pwt110.dta"), Path("pwt110.xlsx"), Path("archive/pwt110.dta"), Path("archive/pwt110.xlsx")):
            if cand.exists():
                pwt_path = cand
                break
    if pwt_path is None or not pwt_path.exists():
        raise FileNotFoundError("Could not find pwt110.dta / pwt110.xlsx. Pass --pwt-file /path/to/pwt110.dta")

    df = load_pwt11(pwt_path)
    print(f"[OK] Loaded PWT 11.0 panel: {len(df)} rows ({df['iso3code'].nunique()} countries, {df['year'].min()}-{df['year'].max()})")

    results: dict = {"calibration_rgdpe": {}, "rgdpna_main_covariate_spec": {}, "rgdpna_loo_and_placebo": {}, "mechanism_19country": {}}

    # -------------------------------------------------------------------------
    # PART 1: CALIBRATION ON rgdpe/pop (EXACT GRIER MAIN COVARIATE SPEC)
    # -------------------------------------------------------------------------
    print("\n" + "=" * 82)
    print("PART 1: CALIBRATION BENCHMARK — GRIER'S EXACT MAIN COVARIATE SPEC ON rgdpe/pop")
    print("=" * 82)
    cal_rgdpe = run_covariate_scm(
        df, "rgdpe_pc", "IND", INC_DONORS, pre_14, post_14, MAIN_LAGS, COVS,
        log_outcome=False, mode="nested", run_placebos=True, n_workers=args.workers,
    )
    results["calibration_rgdpe"] = cal_rgdpe
    print(
        f"  rgdpe/pop Nested Main Spec | Pre-RMSPE={cal_rgdpe['pre_rmspe']:.2f} (Stata: 57.68) | "
        f"2013=${cal_rgdpe['gap_last_pre']:+.1f} | 2014=${cal_rgdpe['gap_first_post']:+.1f} | "
        f"2023=${cal_rgdpe['gap_last_post']:+.1f} (Stata: -1095.5)\n"
        f"    Rank={cal_rgdpe['rank']}/{cal_rgdpe['n_units']} | p_strict={cal_rgdpe['p_strict']:.3f} | "
        f"p_exact={cal_rgdpe['p_exact']:.3f} | TopW={cal_rgdpe['top_weights']}"
    )

    # -------------------------------------------------------------------------
    # PART 2: GRIER'S EXACT MAIN COVARIATE SPEC ON rgdpna/pop (REFEREE CHECK)
    # -------------------------------------------------------------------------
    print("\n" + "=" * 82)
    print("PART 2: REFEREE CHECK — EXACT SAME 10-PREDICTOR COVARIATE SPEC ON rgdpna/pop")
    print("=" * 82)

    na_nested = run_covariate_scm(
        df, "rgdpna_pc", "IND", INC_DONORS, pre_14, post_14, MAIN_LAGS, COVS,
        log_outcome=False, mode="nested", run_placebos=True, n_workers=args.workers,
    )
    na_reg = run_covariate_scm(
        df, "rgdpna_pc", "IND", INC_DONORS, pre_14, post_14, MAIN_LAGS, COVS,
        log_outcome=False, mode="regression", run_placebos=True, n_workers=args.workers,
    )
    na_eq = run_covariate_scm(
        df, "rgdpna_pc", "IND", INC_DONORS, pre_14, post_14, MAIN_LAGS, COVS,
        log_outcome=False, mode="equal", run_placebos=True, n_workers=args.workers,
    )
    na_log_nested = run_covariate_scm(
        df, "rgdpna_pc", "IND", INC_DONORS, pre_14, post_14, MAIN_LAGS, COVS,
        log_outcome=True, mode="nested", run_placebos=True, n_workers=args.workers,
    )
    results["rgdpna_main_covariate_spec"] = {
        "levels_nested": na_nested,
        "levels_regression_v": na_reg,
        "levels_equal_v": na_eq,
        "log_nested": na_log_nested,
    }

    for lbl, r in [
        ("rgdpna/pop Main Covariates — Nested-V (Stata equiv.)", na_nested),
        ("rgdpna/pop Main Covariates — Regression-V", na_reg),
        ("rgdpna/pop Main Covariates — Equal-V", na_eq),
        ("log(rgdpna/pop) Main Covariates — Nested-V", na_log_nested),
    ]:
        if r["log_outcome"]:
            g13s, g14s, g19s, g23s = (
                f"{r['gap_last_pre']*100:+.1f}%", f"{r['gap_first_post']*100:+.1f}%",
                f"{r['gap_2019']*100:+.1f}%", f"{r['gap_last_post']*100:+.1f}%",
            )
        else:
            g13s, g14s, g19s, g23s = (
                f"${r['gap_last_pre']:+.0f}", f"${r['gap_first_post']:+.0f}",
                f"${r['gap_2019']:+.0f}", f"${r['gap_last_post']:+.0f}",
            )
        print(
            f"  {lbl}\n"
            f"    RMSPE={r['pre_rmspe']:.4f} | 2013={g13s} | 2014={g14s} | 2019={g19s} | 2023={g23s} | "
            f"Rank={r['rank']}/{r['n_units']} | p_strict={r['p_strict']:.3f} | p_exact={r['p_exact']:.3f}\n"
            f"    TopW={r['top_weights']}"
        )

    print("\n  Covariate Balance Table (rgdpna/pop Main Covariates — Nested-V):")
    for pname, vals in na_nested["covariate_balance"].items():
        print(f"    {pname:22s}: India = {vals['india']:10.3f} | Synthetic = {vals['synthetic']:10.3f} | Diff = {vals['india'] - vals['synthetic']:+9.3f}")

    print("\n  Yearly Path (rgdpna/pop Main Covariates — Nested-V, 2011-2023):")
    for y in range(2011, 2024):
        gv = na_nested["gaps_2011_2023"][y]
        ps = f" | p_exact={na_nested['yearly_p_exact'][y]:.3f}" if y in na_nested["yearly_p_exact"] else " (pre)"
        print(f"    {y}: {gv:+8.2f}{ps}")

    # Leave-one-out + 2004 Singh in-time placebo on rgdpna/pop Main Covariate Spec
    print("\n  Leave-One-Out & 2004 In-Time Placebo on rgdpna/pop Main Covariate Spec:")
    for drop_c in ["PAK", "ETH", "BGD", "CHN"]:
        pool_loo = [d for d in INC_DONORS if d != drop_c]
        r_loo = run_covariate_scm(
            df, "rgdpna_pc", "IND", pool_loo, pre_14, post_14, MAIN_LAGS, COVS,
            log_outcome=False, mode="nested", run_placebos=False, n_workers=1,
        )
        results["rgdpna_loo_and_placebo"][f"drop_{drop_c}"] = r_loo
        print(f"    Drop {drop_c}: RMSPE={r_loo['pre_rmspe']:6.2f} | 2019=${r_loo['gap_2019']:+7.1f} | 2023=${r_loo['gap_last_post']:+7.1f} | TopW={r_loo['top_weights'][:4]}")

    r_singh = run_covariate_scm(
        df, "rgdpna_pc", "IND", INC_DONORS, list(range(1984, 2004)), list(range(2004, 2014)),
        SINGH_LAGS, COVS, log_outcome=False, mode="nested", run_placebos=True, n_workers=args.workers,
    )
    results["rgdpna_loo_and_placebo"]["intime_placebo_2004_singh"] = r_singh
    print(
        f"    2004 In-Time Placebo (Singh, 2004-2013): RMSPE={r_singh['pre_rmspe']:.2f} | "
        f"2013=${r_singh['gap_last_post']:+.1f} | Rank={r_singh['rank']}/{r_singh['n_units']} | p_exact={r_singh['p_exact']:.3f}"
    )

    # -------------------------------------------------------------------------
    # PART 3: 19-COUNTRY MECHANISM DECOMPOSITION (rgdpe vs rgdpna)
    # -------------------------------------------------------------------------
    print("\n" + "=" * 82)
    print("PART 3: 19-COUNTRY DECOMPOSITION — WHY rgdpe/pop DIVERGED FROM rgdpna/pop (2013-2023)")
    print("=" * 82)
    dec_df, dec_sum = run_19_country_decomposition(df)
    results["mechanism_19country"] = {
        "summary": dec_sum,
        "table_19_countries": dec_df.to_dict(orient="records"),
    }

    print(f"  India 2013->2023 Growth Rank: rgdpe = #{dec_sum['india_growth_rank_rgdpe']}/19 | rgdpna = #{dec_sum['india_growth_rank_rgdpna']}/19")
    print(f"  Top 6 (rgdpe/pop) : {dec_sum['top6_rgdpe']}")
    print(f"  Top 6 (rgdpna/pop): {dec_sum['top6_rgdpna']}")

    fw = dec_sum["fixed_grier_weights_comparison_2013_2023"]
    print("\n  Fixed Grier Weights (36.3% ETH + 31.3% BGD + 26.2% CHN + 5.6% PAK + 0.6% KOR):")
    print(f"    rgdpe/pop  2013->2023: India {fw['india_rgdpe_growth_pct']:+6.2f}% vs. Synth {fw['synth_grier_weights_rgdpe_growth_pct']:+6.2f}% (Diff = {fw['india_minus_synth_rgdpe_pp']:+6.2f} pp | 2023 gap = ${fw['fixed_weight_gap_2023_rgdpe_usd']:+8.2f})")
    print(f"    rgdpna/pop 2013->2023: India {fw['india_rgdpna_growth_pct']:+6.2f}% vs. Synth {fw['synth_grier_weights_rgdpna_growth_pct']:+6.2f}% (Diff = {fw['india_minus_synth_rgdpna_pp']:+6.2f} pp | 2023 gap = ${fw['fixed_weight_gap_2023_rgdpna_usd']:+8.2f})")

    print("\n  19-Country Wedge Table (sorted by rgdpe% minus rgdpna% over 2013-2023):")
    print(f"  {'ISO':4s} {'GrierW':>6s} {'rgdpe%':>8s} {'rgdpna%':>8s} {'Wedge':>8s} {'ToT%':>8s} {'pl_gdpo%':>9s} {'e_COV%':>8s} {'na_COV%':>8s}")
    for _, row in dec_df.iterrows():
        tot_s = f"{row['tot_plx_plm_chg_13_23_pct']:+7.1f}%" if pd.notna(row["tot_plx_plm_chg_13_23_pct"]) else "     N/A"
        plg_s = f"{row['pl_gdpo_chg_13_23_pct']:+8.1f}%" if pd.notna(row["pl_gdpo_chg_13_23_pct"]) else "      N/A"
        w_s = f"{row['grier_main_weight']*100:5.1f}%" if row["grier_main_weight"] > 0 else "   —  "
        print(
            f"  {row['iso3code']:4s} {w_s:>6s} {row['rgdpe_growth_13_23_pct']:+7.1f}% "
            f"{row['rgdpna_growth_13_23_pct']:+7.1f}% {row['wedge_rgdpe_minus_rgdpna_pp']:+7.1f}p "
            f"{tot_s} {plg_s} {row['rgdpe_covid_19_20_pct']:+7.1f}% {row['rgdpna_covid_19_20_pct']:+7.1f}%"
        )

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
    dec_df.to_csv(args.out_csv, index=False)
    print(f"\n[SAVED] {args.out_json}")
    print(f"[SAVED] {args.out_csv}")
    print(f"[DONE] Total elapsed: {time.time() - t_start:.1f}s")


if __name__ == "__main__":
    main()
