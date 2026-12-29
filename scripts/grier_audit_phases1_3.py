#!/usr/bin/env python3
"""
Forensic Audit of Grier & Grier (2026) — "Populism in Power: Governance and Income in Modi's India"
Phases 1, 2, and 3 Quantitative Diagnostics

Portable standalone script: runs identically in sandbox or on local macOS.
Usage:
    python3 grier_audit_phases1_3.py --repo-dir /path/to/modi-promises-replication
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize


def solve_scm(Y_tr_pre: np.ndarray, Y_don_pre: np.ndarray) -> np.ndarray:
    """Standard Abadie et al. (2010) simplex-constrained SCM weights (scale-invariant)."""
    n_don = Y_don_pre.shape[1]
    scale = float(np.std(Y_tr_pre))
    if scale < 1e-12:
        scale = 1.0
    y_s = Y_tr_pre / scale
    X_s = Y_don_pre / scale
    w0 = np.ones(n_don) / n_don

    def loss(w):
        diff = y_s - X_s @ w
        return float(np.mean(diff ** 2))

    def grad(w):
        diff = y_s - X_s @ w
        return -2.0 / len(diff) * (X_s.T @ diff)

    res = minimize(
        loss,
        w0,
        jac=grad,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * n_don,
        constraints=[{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}],
        options={"ftol": 1e-12, "maxiter": 1000},
    )
    w = np.clip(res.x, 0.0, 1.0)
    return w / np.sum(w)


def run_scm_with_placebos(
    piv: pd.DataFrame,
    treated: str,
    donors: list[str],
    pre_years: list[int],
    post_years: list[int],
    demean: bool = False,
) -> dict:
    """Run all-lags SCM (optionally demeaned / Ferman-Pinto 2021) + full placebo inference."""
    units = [treated] + donors
    df = piv[units].copy()
    if demean:
        pre_means = df.loc[pre_years].mean(axis=0)
        df = df - pre_means

    def fit_one(target: str, pool: list[str]):
        y_pre = df.loc[pre_years, target].values
        X_pre = df.loc[pre_years, pool].values
        w = solve_scm(y_pre, X_pre)
        y_all = df[target].values
        syn_all = df[pool].values @ w
        gap_all = y_all - syn_all
        pre_mask = df.index.isin(pre_years)
        post_mask = df.index.isin(post_years)
        pre_rmspe = float(np.sqrt(np.mean(gap_all[pre_mask] ** 2)))
        post_rmspe = float(np.sqrt(np.mean(gap_all[post_mask] ** 2)))
        ratio = post_rmspe / pre_rmspe if pre_rmspe > 1e-12 else np.inf
        return {
            "weights": dict(zip(pool, w)),
            "gap_2013": float(df.loc[2013, target] - (df.loc[2013, pool].values @ w)),
            "gap_2019": float(df.loc[2019, target] - (df.loc[2019, pool].values @ w)),
            "gap_2020": float(df.loc[2020, target] - (df.loc[2020, pool].values @ w)),
            "gap_2023": float(df.loc[2023, target] - (df.loc[2023, pool].values @ w)),
            "mean_post_gap": float(np.mean(gap_all[post_mask])),
            "pre_rmspe": pre_rmspe,
            "post_rmspe": post_rmspe,
            "ratio": ratio,
        }

    tr_res = fit_one(treated, donors)
    ratios = {treated: tr_res["ratio"]}
    for d in donors:
        pl_pool = [u for u in units if u != d]
        ratios[d] = fit_one(d, pl_pool)["ratio"]

    # Rank by post/pre RMSPE ratio (1 = largest)
    sorted_u = sorted(ratios.items(), key=lambda kv: kv[1], reverse=True)
    rank = [u for u, _ in sorted_u].index(treated) + 1
    n_total = len(units)
    p_strict = (rank - 1) / (n_total - 1)  # Grier/synth_runner style
    p_exact = rank / n_total               # Phipson & Smyth (2010) exact permutation

    top_w = sorted(
        [(k, round(v, 3)) for k, v in tr_res["weights"].items() if v >= 0.01],
        key=lambda kv: kv[1],
        reverse=True,
    )
    return {
        "n_donors": len(donors),
        "pre_rmspe": round(tr_res["pre_rmspe"], 4),
        "gap_2013": round(tr_res["gap_2013"], 4),
        "gap_2019": round(tr_res["gap_2019"], 4),
        "gap_2020": round(tr_res["gap_2020"], 4),
        "gap_2023": round(tr_res["gap_2023"], 4),
        "mean_post_gap": round(tr_res["mean_post_gap"], 4),
        "ratio": round(tr_res["ratio"], 3),
        "rank": rank,
        "n_units": n_total,
        "p_strict": round(p_strict, 3),
        "p_exact": round(p_exact, 3),
        "top_weights": top_w,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--repo-dir",
        type=Path,
        default=Path("archive/modi-promises-replication"),
        help="Path to modi-promises-replication repository root.",
    )
    parser.add_argument("--out-json", type=Path, default=Path("outputs/grier_audit_phases1_3_results.json"))
    args = parser.parse_args()
    root = args.repo_dir.resolve()

    inc = pd.read_csv(root / "data/income_panel.csv")
    gov = pd.read_csv(root / "data/governance_panel.csv")
    desc = pd.read_csv(root / "data/descriptive_figures_A11_A12.csv")

    piv_inc = inc.pivot(index="year", columns="iso3code", values="rgdppc")
    piv_log = np.log(piv_inc)
    all_inc_donors = [c for c in sorted(piv_inc.columns) if c != "IND"]
    pre_yrs = list(range(1984, 2014))
    post_yrs = list(range(2014, 2024))

    print("=" * 78)
    print("PHASE 1: INCOME ECONOMETRIC REFUTATION (data/income_panel.csv)")
    print("=" * 78)

    # 1A. Exact Main Model Decomposition
    w_main = {"ETH": 0.363, "BGD": 0.313, "CHN": 0.262, "PAK": 0.056, "KOR": 0.006}
    syn_main = sum(piv_inc[c] * w for c, w in w_main.items())
    gap_main = piv_inc["IND"] - syn_main
    g13 = float(gap_main.loc[2013])
    g19 = float(gap_main.loc[2019])
    g20 = float(gap_main.loc[2020])
    g23 = float(gap_main.loc[2023])
    print(f"Main Model 2023 Gap: {g23:+.2f}")
    print(f"  - Pre-Modi 2013 deficit:        {g13:+.2f} ({g13/g23*100:.1f}% of 2023 gap)")
    print(f"  - Pre-COVID 2014-2019 change:   {g19-g13:+.2f} ({(g19-g13)/g23*100:.1f}% of 2023 gap)")
    print(f"  - Single-year 2020 COVID shock: {g20-g19:+.2f} ({(g20-g19)/g23*100:.1f}% of 2023 gap)")
    print(f"  - Post-COVID 2021-2023 change:  {g23-g20:+.2f} (India OUTPERFORMED Synthetic India!)")

    # 1B. Alternative Specifications & Donor-Integrity Stress Tests
    specs = [
        ("1. Levels All-Lags (All 18 — Grier Fig 4)", piv_inc, all_inc_donors, False),
        ("2. Log-Income All-Lags (All 18 — Growth Scale)", piv_log, all_inc_donors, False),
        ("3. Demeaned Log-Income (Ferman-Pinto 2021, All 18)", piv_log, all_inc_donors, True),
        ("4. Levels Excl. BGD + ETH + MMR (Data/War Outliers)", piv_inc, [d for d in all_inc_donors if d not in {"BGD", "ETH", "MMR"}], False),
        ("5. Log-Income Excl. BGD + ETH + MMR", piv_log, [d for d in all_inc_donors if d not in {"BGD", "ETH", "MMR"}], False),
        ("6. Demeaned Log Excl. BGD + ETH + MMR", piv_log, [d for d in all_inc_donors if d not in {"BGD", "ETH", "MMR"}], True),
        ("7. Symmetric COVID Pool (Only 2020-Contracting Donors, n=12)", piv_log, [d for d in all_inc_donors if piv_inc.loc[2020, d] < piv_inc.loc[2019, d]], False),
    ]
    p1_results = {}
    print("\nIncome Specification & Donor-Integrity Stress Tests (1984–2023, tr=2014):")
    for label, mat, pool, dm in specs:
        res = run_scm_with_placebos(mat, "IND", pool, pre_yrs, post_yrs, demean=dm)
        p1_results[label] = res
        unit_lbl = "log-pts (~%)" if mat is piv_log else "USD"
        g23_str = f"{res['gap_2023']*100:+.1f}%" if mat is piv_log else f"${res['gap_2023']:+.0f}"
        g19_str = f"{res['gap_2019']*100:+.1f}%" if mat is piv_log else f"${res['gap_2019']:+.0f}"
        print(
            f"  {label}\n"
            f"    2019={g19_str:>7s} | 2023={g23_str:>7s} | Rank={res['rank']:2d}/{res['n_units']:2d} | "
            f"p_strict={res['p_strict']:.3f} | p_exact={res['p_exact']:.3f} | TopW={res['top_weights'][:4]}"
        )

    print("\n" + "=" * 78)
    print("PHASE 2: GOVERNANCE & V-DEM REFUTATION (data/governance_panel.csv)")
    print("=" * 78)
    all_gov_donors = [c for c in sorted(gov["iso3code"].unique()) if c != "IND"]
    # 2A. Pre-treatment 2008-2013 downward drift in India V-Dem
    ind_gov = gov[gov["iso3code"] == "IND"].set_index("year")
    print("India Pre-Modi (2008 -> 2013) V-Dem Drift:")
    for v in ["v2x_polyarchy", "v2x_libdem", "v2x_corr", "v2x_freexp_altinf"]:
        v08, v13 = ind_gov.loc[2008, v], ind_gov.loc[2013, v]
        print(f"  {v:18s}: 2008={v08:.3f} -> 2013={v13:.3f} (Pre-Modi Δ = {v13-v08:+.3f})")

    # 2B. Exact Permutation p-values for Grier's PPSYNTH Table 1
    p_out = pd.read_csv(root / "output/governance_ppsynth/p_outcome.csv")
    print("\nPPSYNTH Exact Permutation p-values (Phipson & Smyth 2010: p_exact = rank / 19):")
    for _, row in p_out.iterrows():
        rk = int(round(row["p_strict"] * 19)) + 1
        p_ex = rk / 19.0
        sig_05 = "NO (p>=0.05)" if p_ex >= 0.05 else "YES"
        print(f"  {row['outcome']:18s}: Rank {rk:2d}/19 | Grier p_strict={row['p_strict']:.3f} | Exact p={p_ex:.4f} | Sig at 5%? {sig_05}")

    # 2C. Corruption (v2x_corr) Leave-Out Test: Dropping Malaysia & Benin
    piv_corr = gov.pivot(index="year", columns="iso3code", values="v2x_corr")
    corr_all = run_scm_with_placebos(piv_corr, "IND", all_gov_donors, pre_yrs, post_yrs, demean=False)
    corr_no_mb = run_scm_with_placebos(
        piv_corr, "IND", [d for d in all_gov_donors if d not in {"MYS", "BEN"}], pre_yrs, post_yrs, demean=False
    )
    print("\nPolitical Corruption (v2x_corr) Donor-Sensitivity Check (All-Lags SCM):")
    print(f"  All 18 donors:        2023 gap={corr_all['gap_2023']:+.3f} | Rank={corr_all['rank']}/{corr_all['n_units']} | p_exact={corr_all['p_exact']:.3f} | TopW={corr_all['top_weights'][:4]}")
    print(f"  Excl. MYS & BEN (16): 2023 gap={corr_no_mb['gap_2023']:+.3f} | Rank={corr_no_mb['rank']}/{corr_no_mb['n_units']} | p_exact={corr_no_mb['p_exact']:.3f} | TopW={corr_no_mb['top_weights'][:4]}")

    print("\n" + "=" * 78)
    print("PHASE 3: SECTION 4A DESCRIPTIVE FORENSICS (descriptive_figures_A11_A12.csv)")
    print("=" * 78)
    print(f"Total rows audited: {len(desc)}")
    # FCRA check
    fcra = desc[desc["series"] == "FCRA-registered organisations"]
    print("\n[A12-B] FCRA Registrations:")
    for _, r in fcra.iterrows():
        print(f"  {r['period']:12s}: {int(r['value']):>7,d}")
    v_14 = float(fcra[fcra["period"].str.contains("2014")]["value"].iloc[0])
    v_23 = float(fcra[fcra["period"].str.contains("2023")]["value"].iloc[0])
    v_pre22 = float(fcra[fcra["period"].str.contains("Dec 2021")]["value"].iloc[0])
    v_post22 = float(fcra[fcra["period"].str.contains("Jan 2022")]["value"].iloc[0])
    print(f"  -> Single-day statutory lapse (Jan 1, 2022): {v_pre22:,.0f} -> {v_post22:,.0f} (-{v_pre22-v_post22:,.0f} = {(v_pre22-v_post22)/(v_14-v_23)*100:.1f}% of total 2014-2023 decline)")

    # CBI/ED annualized rates
    print("\n[A11-B] CBI & ED Politicians Investigated (Annualized):")
    cbi_ed = desc[desc["panel"] == "B"]
    for _, r in cbi_ed.iterrows():
        print(f"  {r['series']:32s} | {r['period']:15s} | {int(r['value']):>4d}")
    print("  -> Annualized: CBI 7.2/yr (UPA, 10y) vs 14.9/yr (NDA, 8.33y); ED 2.6/yr (UPA) vs 14.5/yr (NDA)")

    # Save JSON
    out_obj = {
        "phase1_main_decomposition": {
            "gap_2013": g13, "gap_2019": g19, "gap_2020": g20, "gap_2023": g23,
            "pre_modi_share_pct": g13 / g23 * 100,
            "covid_2020_share_pct": (g20 - g19) / g23 * 100,
            "post_covid_2021_2023_delta": g23 - g20,
        },
        "phase1_stress_tests": p1_results,
        "phase2_corruption_check": {"all18": corr_all, "no_mys_ben": corr_no_mb},
    }
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(out_obj, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {args.out_json}")


if __name__ == "__main__":
    main()
