#!/usr/bin/env python3
"""
Phase 4B Fix (v2): Local WGI Archive Cross-Index & Vintage-Shift Audit
Handles exact World Bank WGI schemas:
  - WGI 2024: archive/wgidataset.dta (code, year, indicator, estimate)
  - WGI 2026: archive/wgidataset_with_sourcedata-2026.dta (econ_code, wgi_year, dimension, estimate)
  - Also supports archive/WGICSV.csv if present.

Usage (on macOS / Linux):
    python3 grier_audit_phase4b_local_wgi.py \
      --grier-dir /path/to/modi-promises-replication \
      --wgi-archive /path/to/wgi-archive
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize

GOV_DONORS = [
    "ARG", "BEN", "BRA", "COL", "DOM", "GHA", "GRC", "IDN", "LKA",
    "MEX", "MYS", "PER", "PHL", "POL", "ROU", "THA", "ZAF", "ZMB",
]
WGI_CODES = ["CC", "RL", "GE", "RQ", "PV", "VA"]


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
        loss, w0, jac=grad, method="SLSQP",
        bounds=[(0.0, 1.0)] * n_don,
        constraints=[{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}],
        options={"ftol": 1e-12, "maxiter": 1000},
    )
    w = np.clip(res.x, 0.0, 1.0)
    return w / np.sum(w)


def load_wgi2024_tidy(wgi_archive: Path) -> pd.DataFrame:
    """Load WGI 2024 from wgidataset.dta (preferred) or wgidataset_with_sourcedata.dta."""
    dta_24 = wgi_archive / "wgidataset.dta"
    if dta_24.exists():
        df = pd.read_stata(dta_24)
        df.columns = [str(c).strip().lower() for c in df.columns]
        sub = df[df["indicator"].astype(str).str.upper().isin(WGI_CODES)].copy()
        sub["iso3"] = sub["code"].astype(str).str.strip().str.upper()
        sub["year"] = pd.to_numeric(sub["year"], errors="coerce").astype("Int64")
        sub["dim"] = sub["indicator"].astype(str).str.strip().str.upper()
        sub["estimate"] = pd.to_numeric(sub["estimate"], errors="coerce")
        piv = sub.pivot_table(index=["iso3", "year"], columns="dim", values="estimate", aggfunc="first").reset_index()
        piv["year"] = piv["year"].astype(int)
        return piv

    dta_24_src = wgi_archive / "reproducibility-package/2. output/wgidataset_with_sourcedata.dta"
    if dta_24_src.exists():
        df = pd.read_stata(dta_24_src)
        df.columns = [str(c).strip().lower() for c in df.columns]
        sub = df[df["dimension"].astype(str).str.upper().isin(WGI_CODES)].copy()
        sub["iso3"] = sub["econ_code"].astype(str).str.strip().str.upper()
        sub["year"] = pd.to_numeric(sub["wgi_year"], errors="coerce").astype("Int64")
        sub["dim"] = sub["dimension"].astype(str).str.strip().str.upper()
        sub["estimate"] = pd.to_numeric(sub["estimate"], errors="coerce")
        piv = sub.pivot_table(index=["iso3", "year"], columns="dim", values="estimate", aggfunc="first").reset_index()
        piv["year"] = piv["year"].astype(int)
        return piv

    raise FileNotFoundError("No WGI 2024 dataset found in archive/")


def load_wgi2026_tidy(wgi_archive: Path) -> pd.DataFrame:
    """Load WGI 2026 from wgidataset_with_sourcedata-2026.dta."""
    dta_26 = wgi_archive / "wgidataset_with_sourcedata-2026.dta"
    if not dta_26.exists():
        raise FileNotFoundError("wgidataset_with_sourcedata-2026.dta not found in archive/")
    df = pd.read_stata(dta_26)
    df.columns = [str(c).strip().lower() for c in df.columns]
    sub = df[df["dimension"].astype(str).str.upper().isin(WGI_CODES)].copy()
    sub["iso3"] = sub["econ_code"].astype(str).str.strip().str.upper()
    sub["year"] = pd.to_numeric(sub["wgi_year"], errors="coerce").astype("Int64")
    sub["dim"] = sub["dimension"].astype(str).str.strip().str.upper()
    sub["estimate"] = pd.to_numeric(sub["estimate"], errors="coerce")
    piv = sub.pivot_table(index=["iso3", "year"], columns="dim", values="estimate", aggfunc="first").reset_index()
    piv["year"] = piv["year"].astype(int)
    return piv


def run_scm_summary(piv: pd.DataFrame, donors: list[str], pre_yrs: list[int], post_yrs: list[int], demean: bool) -> dict:
    all_yrs = pre_yrs + post_yrs
    valid = [d for d in donors if d in piv.columns and piv.loc[all_yrs, d].notna().all()]
    units = ["IND"] + valid
    df = piv.loc[all_yrs, units].copy()
    if demean:
        df = df - df.loc[pre_yrs].mean(axis=0)

    def fit_one(target: str, pool: list[str]):
        w = solve_scm(df.loc[pre_yrs, target].values, df.loc[pre_yrs, pool].values)
        syn = df[pool].values @ w
        gap = df[target].values - syn
        pre_m = df.index.isin(pre_yrs)
        post_m = df.index.isin(post_yrs)
        pre_r = float(np.sqrt(np.mean(gap[pre_m] ** 2)))
        post_r = float(np.sqrt(np.mean(gap[post_m] ** 2)))
        ratio = post_r / pre_r if pre_r > 1e-12 else np.inf
        return w, float(gap[list(df.index).index(2023)]), pre_r, ratio

    w_ind, gap_23, pre_r, ratio_ind = fit_one("IND", valid)
    ratios = {"IND": ratio_ind}
    for d in valid:
        _, _, _, r_d = fit_one(d, [u for u in units if u != d])
        ratios[d] = r_d

    ranked = sorted(ratios.items(), key=lambda kv: kv[1], reverse=True)
    rank = [u for u, _ in ranked].index("IND") + 1
    n_tot = len(units)
    top_w = sorted([(k, round(float(v), 3)) for k, v in zip(valid, w_ind) if v >= 0.02], key=lambda x: -x[1])
    return {
        "n_donors": len(valid),
        "pre_rmspe": round(pre_r, 4),
        "gap_2023": round(gap_23, 4),
        "rank": rank,
        "n_units": n_tot,
        "p_exact": round(rank / n_tot, 3),
        "top_weights": top_w[:4],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--grier-dir", type=Path, default=Path("."))
    ap.add_argument("--wgi-archive", type=Path, required=True)
    ap.add_argument("--out-json", type=Path, default=Path("outputs/grier_audit_phase4b_local_wgi.json"))
    args = ap.parse_args()

    panels: dict[str, pd.DataFrame] = {}
    for key, loader in (("wgi2024", load_wgi2024_tidy), ("wgi2026", load_wgi2026_tidy)):
        try:
            tidy = loader(args.wgi_archive)
            panels[key] = tidy
            print(f"[OK] Loaded {key}: {len(tidy)} country-years, years {tidy['year'].min()}–{tidy['year'].max()}")
        except Exception as exc:
            print(f"[WARN] Could not load {key}: {exc}")

    # Grier V-Dem 2023 proxy gaps if available
    grier_gaps_path = args.grier_dir / "output/governance_ppsynth/paths_india_synthetic.csv"
    grier_2023 = {}
    if grier_gaps_path.exists():
        gp = pd.read_csv(grier_gaps_path).set_index("year")
        vdem_map = {
            "CC": "v2x_corr", "RL": "v2xcl_rol", "GE": "v2x_polyarchy",
            "RQ": "v2xeg_eqprotec", "PV": "v2x_jucon", "VA": "v2x_freexp_altinf",
        }
        for k, vc in vdem_map.items():
            if f"{vc}_gap" in gp.columns:
                grier_2023[k] = float(gp.loc[2023, f"{vc}_gap"])

    results: dict = {"vintage_shifts_2023": {}, "scm_audit": {}}

    if "wgi2024" in panels and "wgi2026" in panels:
        p24, p26 = panels["wgi2024"], panels["wgi2026"]
        print("\n=== 2023 VINTAGE SHIFTS (WGI 2026 MINUS WGI 2024) ===")
        for dim in WGI_CODES:
            if dim not in p24.columns or dim not in p26.columns:
                continue
            m = pd.merge(
                p24[p24["year"] == 2023][["iso3", dim]].rename(columns={dim: "w24"}),
                p26[p26["year"] == 2023][["iso3", dim]].rename(columns={dim: "w26"}),
                on="iso3",
            )
            m["shift"] = m["w26"] - m["w24"]
            ind_r = m[m["iso3"] == "IND"]
            if len(ind_r) == 0:
                continue
            w24_v, w26_v, sh_v = float(ind_r["w24"].iloc[0]), float(ind_r["w26"].iloc[0]), float(ind_r["shift"].iloc[0])
            don_med = float(m[m["iso3"].isin(GOV_DONORS)]["shift"].median())
            results["vintage_shifts_2023"][dim] = {
                "india_w24": round(w24_v, 4),
                "india_w26": round(w26_v, 4),
                "india_shift_26_minus_24": round(sh_v, 4),
                "donor_18_median_shift": round(don_med, 4),
            }
            print(f"  [{dim}] India {w24_v:+.3f} -> {w26_v:+.3f} (Δ={sh_v:+.3f}) | 18-donor med Δ={don_med:+.3f}")

    for v_key, tidy in panels.items():
        results["scm_audit"][v_key] = {}
        print(f"\n=== SCM AUDIT ON {v_key.upper()} (GOV_DONORS) ===")
        for dim in WGI_CODES:
            if dim not in tidy.columns:
                continue
            piv = tidy.pivot(index="year", columns="iso3", values=dim).sort_index()
            if "IND" not in piv.columns or 2013 not in piv.index or 2023 not in piv.index:
                continue
            pre_yrs = [y for y in piv.index if y <= 2013 and pd.notna(piv.loc[y, "IND"])]
            post_yrs = [y for y in piv.index if 2014 <= y <= 2023 and pd.notna(piv.loc[y, "IND"])]
            ind_13, ind_23 = float(piv.loc[2013, "IND"]), float(piv.loc[2023, "IND"])
            lvl = run_scm_summary(piv, GOV_DONORS, pre_yrs, post_yrs, demean=False)
            dm = run_scm_summary(piv, GOV_DONORS, pre_yrs, post_yrs, demean=True)
            results["scm_audit"][v_key][dim] = {
                "india_2013": round(ind_13, 4),
                "india_2023": round(ind_23, 4),
                "india_delta": round(ind_23 - ind_13, 4),
                "grier_vdem_proxy_2023_gap": grier_2023.get(dim),
                "levels_scm": lvl,
                "demeaned_scm": dm,
            }
            print(
                f"  [{dim}] IND {ind_13:+.2f}->{ind_23:+.2f} (Δ={ind_23-ind_13:+.2f}) | "
                f"Lvl gap={lvl['gap_2023']:+.2f} (p={lvl['p_exact']:.3f}) | "
                f"Dm gap={dm['gap_2023']:+.2f} (p={dm['p_exact']:.3f}) | "
                f"V-Dem proxy={grier_2023.get(dim, float('nan')):+.2f}"
            )

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {args.out_json}")


if __name__ == "__main__":
    main()
