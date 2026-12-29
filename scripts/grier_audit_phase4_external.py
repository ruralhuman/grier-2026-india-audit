#!/usr/bin/env python3
"""
Forensic Audit of Grier & Grier (2026) — "Populism in Power: Governance and Income in Modi's India"
Phase 4: Cross-Index & External Data Audit (World Bank WDI Real GDP & World Bank WGI)

Fetches official World Bank REST API series directly (no API key required) for Grier & Grier's
exact 18-donor income pool and 18-donor governance pool, then runs identical Synthetic Control
(All-Lags Levels, Log, and Ferman-Pinto 2021 Demeaned) with full placebo inference.

Usage (on macOS / Linux with internet access):
    python3 grier_audit_phase4_external.py
"""

from __future__ import annotations

import argparse
import json
import urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize

INC_DONORS = [
    "ARG", "BGD", "BRA", "CHN", "COD", "EGY", "ETH", "IDN", "KOR",
    "MEX", "MMR", "PAK", "PHL", "POL", "THA", "TUR", "VNM", "ZAF",
]
GOV_DONORS = [
    "ARG", "BEN", "BRA", "COL", "DOM", "GHA", "GRC", "IDN", "LKA",
    "MEX", "MYS", "PER", "PHL", "POL", "ROU", "THA", "ZAF", "ZMB",
]


def fetch_wb_indicator(iso3_list: list[str], indicator: str, start_yr: int, end_yr: int) -> pd.DataFrame:
    """Fetch annual panel from World Bank v2 REST API and return wide DataFrame (index=year, cols=iso3)."""
    codes = ";".join(sorted(set(iso3_list)))
    url = (
        f"https://api.worldbank.org/v2/country/{codes}/indicator/{indicator}"
        f"?date={start_yr}:{end_yr}&format=json&per_page=10000"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (WGI-Grier-Audit/1.0)"})
    with urllib.request.urlopen(req, timeout=45) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if not isinstance(payload, list) or len(payload) < 2 or not payload[1]:
        raise RuntimeError(f"Empty World Bank API response for {indicator}")
    rows = []
    for rec in payload[1]:
        iso = rec.get("countryiso3code")
        yr = rec.get("date")
        val = rec.get("value")
        if iso and yr and val is not None:
            rows.append({"iso3code": iso, "year": int(yr), "value": float(val)})
    df = pd.DataFrame(rows)
    piv = df.pivot(index="year", columns="iso3code", values="value").sort_index()
    return piv


def solve_scm(Y_tr_pre: np.ndarray, Y_don_pre: np.ndarray) -> np.ndarray:
    """Scale-invariant simplex-constrained Abadie et al. (2010) SCM."""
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


def run_scm_placebos(
    piv: pd.DataFrame,
    treated: str,
    donors: list[str],
    pre_years: list[int],
    post_years: list[int],
    demean: bool = False,
) -> dict:
    """Run All-Lags SCM (optionally demeaned) + full placebo inference on complete-case donors."""
    all_yrs = pre_years + post_years
    # Keep only donors with zero missing values across all_yrs
    valid_donors = [d for d in donors if d in piv.columns and piv.loc[all_yrs, d].notna().all()]
    units = [treated] + valid_donors
    df = piv.loc[all_yrs, units].copy()
    if demean:
        df = df - df.loc[pre_years].mean(axis=0)

    def fit_one(target: str, pool: list[str]):
        y_pre = df.loc[pre_years, target].values
        X_pre = df.loc[pre_years, pool].values
        w = solve_scm(y_pre, X_pre)
        y_all = df[target].values
        syn_all = df[pool].values @ w
        gap_all = y_all - syn_all
        pre_m = df.index.isin(pre_years)
        post_m = df.index.isin(post_years)
        pre_rmspe = float(np.sqrt(np.mean(gap_all[pre_m] ** 2)))
        post_rmspe = float(np.sqrt(np.mean(gap_all[post_m] ** 2)))
        ratio = post_rmspe / pre_rmspe if pre_rmspe > 1e-12 else np.inf
        return {
            "weights": dict(zip(pool, w)),
            "gap_2013": float(df.loc[2013, target] - (df.loc[2013, pool].values @ w)),
            "gap_2019": float(df.loc[2019, target] - (df.loc[2019, pool].values @ w)) if 2019 in df.index else float("nan"),
            "gap_2023": float(df.loc[2023, target] - (df.loc[2023, pool].values @ w)),
            "mean_post_gap": float(np.mean(gap_all[post_m])),
            "pre_rmspe": pre_rmspe,
            "ratio": ratio,
        }

    tr_res = fit_one(treated, valid_donors)
    ratios = {treated: tr_res["ratio"]}
    for d in valid_donors:
        ratios[d] = fit_one(d, [u for u in units if u != d])["ratio"]

    sorted_u = sorted(ratios.items(), key=lambda kv: kv[1], reverse=True)
    rank = [u for u, _ in sorted_u].index(treated) + 1
    n_tot = len(units)
    top_w = sorted(
        [(k, round(float(v), 3)) for k, v in tr_res["weights"].items() if v >= 0.01],
        key=lambda kv: kv[1],
        reverse=True,
    )
    return {
        "n_donors": len(valid_donors),
        "dropped_donors": [d for d in donors if d not in valid_donors],
        "pre_rmspe": round(tr_res["pre_rmspe"], 4),
        "gap_2013": round(tr_res["gap_2013"], 4),
        "gap_2019": round(tr_res["gap_2019"], 4),
        "gap_2023": round(tr_res["gap_2023"], 4),
        "mean_post_gap": round(tr_res["mean_post_gap"], 4),
        "rank": rank,
        "n_units": n_tot,
        "p_strict": round((rank - 1) / (n_tot - 1), 3),
        "p_exact": round(rank / n_tot, 3),
        "top_weights": top_w[:5],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-json", type=Path, default=Path("outputs/grier_audit_phase4_external_results.json"))
    parser.add_argument("--dry-run", action="store_true", help="Self-test with synthetic data (no network).")
    args = parser.parse_args()

    if args.dry_run:
        rng = np.random.default_rng(42)
        yrs = list(range(1990, 2024))
        mock = pd.DataFrame(rng.uniform(1000, 10000, size=(len(yrs), 19)), index=yrs, columns=["IND"] + INC_DONORS)
        r = run_scm_placebos(np.log(mock), "IND", INC_DONORS, list(range(1990, 2014)), list(range(2014, 2024)), demean=True)
        print("[DRY-RUN PASS]", r["n_donors"], "donors | rank:", r["rank"], "| p_exact:", r["p_exact"])
        return

    results: dict = {}

    # ------------------------------------------------------------------
    # PART 4A: WORLD BANK WDI REAL GDP PER CAPITA (PPP 2021 $ & Const 2015 USD)
    # ------------------------------------------------------------------
    print("=" * 78)
    print("PHASE 4A: WORLD BANK WDI REAL GDP PER CAPITA (EXACT GRIER 18-DONOR POOL)")
    print("=" * 78)

    wdi_series = [
        ("NY.GDP.PCAP.PP.KD", "WDI GDP/cap PPP (Constant 2021 Int'l $)", 1990, 2023),
        ("NY.GDP.PCAP.KD",    "WDI GDP/cap (Constant 2015 USD, National Accounts)", 1984, 2023),
    ]
    results["phase4a_wdi_gdp"] = {}

    for code, label, y0, y1 in wdi_series:
        print(f"\n--- {label} [{code}, {y0}–{y1}] ---")
        piv = fetch_wb_indicator(["IND"] + INC_DONORS, code, y0, y1)
        pre_yrs = list(range(y0, 2014))
        post_yrs = list(range(2014, y1 + 1))

        # 2013->2023 cumulative growth ranking
        g_list = []
        for c in piv.columns:
            if pd.notna(piv.loc[2013, c]) and pd.notna(piv.loc[2023, c]):
                tot = (piv.loc[2023, c] / piv.loc[2013, c] - 1.0) * 100.0
                g_list.append((c, round(float(tot), 1)))
        g_list.sort(key=lambda kv: kv[1], reverse=True)
        ind_rk = [c for c, _ in g_list].index("IND") + 1
        ind_tot = dict(g_list)["IND"]
        print(f"  2013->2023 Cumulative Growth: India = {ind_tot:+.1f}% (Rank #{ind_rk} of {len(g_list)})")
        print(f"  Top 6 growers: {g_list[:6]}")

        piv_log = np.log(piv)
        sym_covid = [d for d in INC_DONORS if d in piv.columns and pd.notna(piv.loc[2020, d]) and pd.notna(piv.loc[2019, d]) and piv.loc[2020, d] < piv.loc[2019, d]]

        specs = [
            ("Levels All-Lags (All 18)", piv, INC_DONORS, False),
            ("Log-Income All-Lags (All 18)", piv_log, INC_DONORS, False),
            ("Demeaned Log (Ferman-Pinto 2021, All 18)", piv_log, INC_DONORS, True),
            ("Demeaned Log Excl. BGD+ETH+MMR", piv_log, [d for d in INC_DONORS if d not in {"BGD", "ETH", "MMR"}], True),
            ("Log Symmetric COVID Pool (2020-Contracting)", piv_log, sym_covid, False),
        ]
        s_out = {"growth_rank_2013_2023": ind_rk, "india_cum_growth_pct": ind_tot, "top6_growers": g_list[:6], "specs": {}}
        for s_lbl, mat, pool, dm in specs:
            res = run_scm_placebos(mat, "IND", pool, pre_yrs, post_yrs, demean=dm)
            s_out["specs"][s_lbl] = res
            g23_s = f"{res['gap_2023']*100:+.1f}%" if mat is piv_log else f"${res['gap_2023']:+.0f}"
            g19_s = f"{res['gap_2019']*100:+.1f}%" if mat is piv_log else f"${res['gap_2019']:+.0f}"
            print(
                f"  {s_lbl:44s} | 2019={g19_s:>7s} | 2023={g23_s:>7s} | "
                f"Rank={res['rank']:2d}/{res['n_units']:2d} | p_exact={res['p_exact']:.3f} | TopW={res['top_weights'][:3]}"
            )
        results["phase4a_wdi_gdp"][code] = s_out

    # ------------------------------------------------------------------
    # PART 4B: WORLD BANK WGI CROSS-INDEX GOVERNANCE AUDIT (1996–2023)
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("PHASE 4B: WORLD BANK WGI GOVERNANCE AUDIT (EXACT GRIER 18-DONOR POOL, 1996–2023)")
    print("=" * 78)
    wgi_dims = [
        ("CC.EST", "Control of Corruption (Higher = Better)"),
        ("RL.EST", "Rule of Law (Higher = Better)"),
        ("GE.EST", "Government Effectiveness (Higher = Better)"),
        ("RQ.EST", "Regulatory Quality (Higher = Better)"),
        ("PV.EST", "Political Stability (Higher = Better)"),
        ("VA.EST", "Voice & Accountability (Higher = Better)"),
    ]
    results["phase4b_wgi_governance"] = {}

    for code, label in wgi_dims:
        try:
            piv = fetch_wb_indicator(["IND"] + GOV_DONORS, code, 1996, 2023)
        except Exception as exc:
            print(f"  [WARN] {code} unavailable via WDI REST API ({exc}); use scripts/grier_audit_phase4b_local_wgi.py")
            continue
        # WGI was biennial in 1996, 1998, 2000, then annual 2002-2023
        avail_pre = [y for y in piv.index if y <= 2013 and piv.loc[y, "IND"] == piv.loc[y, "IND"]]
        avail_post = [y for y in piv.index if 2014 <= y <= 2023]
        ind_13 = float(piv.loc[2013, "IND"])
        ind_23 = float(piv.loc[2023, "IND"])
        res_lvl = run_scm_placebos(piv, "IND", GOV_DONORS, avail_pre, avail_post, demean=False)
        res_dm = run_scm_placebos(piv, "IND", GOV_DONORS, avail_pre, avail_post, demean=True)
        print(f"\n  [{code}] {label}")
        print(f"    India Raw: 2013={ind_13:+.3f} -> 2023={ind_23:+.3f} (Δ={ind_23-ind_13:+.3f})")
        print(f"    Levels SCM:   2023 gap={res_lvl['gap_2023']:+.3f} | Rank={res_lvl['rank']:2d}/{res_lvl['n_units']} | p_exact={res_lvl['p_exact']:.3f} | TopW={res_lvl['top_weights'][:3]}")
        print(f"    Demeaned SCM: 2023 gap={res_dm['gap_2023']:+.3f} | Rank={res_dm['rank']:2d}/{res_dm['n_units']} | p_exact={res_dm['p_exact']:.3f} | TopW={res_dm['top_weights'][:3]}")
        results["phase4b_wgi_governance"][code] = {
            "label": label,
            "india_2013": round(ind_13, 4),
            "india_2023": round(ind_23, 4),
            "india_delta": round(ind_23 - ind_13, 4),
            "levels_scm": res_lvl,
            "demeaned_scm": res_dm,
        }

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {args.out_json}")


if __name__ == "__main__":
    main()
