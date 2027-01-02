#!/usr/bin/env python3
"""Phase 6 referee extensions: PWT 11.0 trade/factor checks & WJP 2026 LOO/window sensitivity."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd

GOV_DONORS_18 = [
    "ARG", "BEN", "BRA", "COL", "DOM", "GHA",
    "GRC", "IDN", "LKA", "MEX", "MYS", "PER",
    "PHL", "POL", "ROU", "THA", "ZAF", "ZMB",
]


def load_wjp_historical(path: Path) -> pd.DataFrame:
    raw = pd.read_excel(path, sheet_name="Historical Data", engine="openpyxl")
    df = raw.iloc[1:].copy().rename(columns={
        "Unnamed: 0": "country",
        "Unnamed: 1": "year",
        "Unnamed: 2": "country_year",
        "Unnamed: 3": "iso3",
        "Unnamed: 4": "region",
    })
    df["iso3"] = df["iso3"].astype(str).str.strip().str.upper()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df.dropna(subset=["year"]).copy()
    df["year"] = df["year"].astype(int)
    return df


def wjp_loo_and_windows(wjp_path: Path, col: str = "rol_score") -> dict:
    df = load_wjp_historical(wjp_path)
    df[col] = pd.to_numeric(df[col], errors="coerce")
    piv = df[df["iso3"].isin(["IND"] + GOV_DONORS_18)].pivot_table(
        index="iso3", columns="year", values=col, aggfunc="mean"
    )

    windows = {}
    for y0, y1 in [(2014, 2026), (2015, 2026), (2021, 2026)]:
        if y0 in piv.columns and y1 in piv.columns:
            avail = [c for c in GOV_DONORS_18 if c in piv.index and pd.notna(piv.loc[c, y0]) and pd.notna(piv.loc[c, y1])]
            ind_d = float(piv.loc["IND", y1] - piv.loc["IND", y0])
            donor_deltas = piv.loc[avail, y1] - piv.loc[avail, y0]
            all_abs = [abs(float(piv.loc["IND", y1] - piv.loc["IND", y0]))] + [
                abs(float(v)) for v in donor_deltas.values
            ]
            rank_abs = sum(1 for x in all_abs if x >= abs(ind_d))
            windows[f"{y0}_{y1}"] = {
                "n_donors": len(avail),
                "ind_delta": round(ind_d, 4),
                "donors_mean_delta": round(float(donor_deltas.mean()), 4),
                "did_mean": round(float(ind_d - donor_deltas.mean()), 4),
                "abs_delta_rank_of_pool": f"{rank_abs}/{len(avail) + 1}",
                "exact_floor_1_over_n": round(1.0 / (len(avail) + 1), 4),
            }

    loo = {}
    for drop_iso in GOV_DONORS_18:
        pool = [c for c in GOV_DONORS_18 if c != drop_iso and c in piv.index and pd.notna(piv.loc[c, 2015]) and pd.notna(piv.loc[c, 2026])]
        ind_d = float(piv.loc["IND", 2026] - piv.loc["IND", 2015])
        d_mean = float((piv.loc[pool, 2026] - piv.loc[pool, 2015]).mean())
        loo[f"drop_{drop_iso}"] = round(ind_d - d_mean, 4)

    return {"metric": col, "windows": windows, "loo_2015_2026_did": loo}


def pwt_wedge_diagnostics(decomp_csv: Path, trade_dta: Path | None) -> dict:
    dec = pd.read_csv(decomp_csv)
    corr_cols = [c for c in ["wedge_rgdpe_minus_rgdpna_pp", "tot_plx_plm_chg_13_23_pct", "pl_gdpo_chg_13_23_pct", "pl_c_chg_13_23_pct", "pl_i_chg_13_23_pct"] if c in dec.columns]
    out = {
        "n_countries": int(len(dec)),
        "wedge_summary": {
            "mean": round(float(dec["wedge_rgdpe_minus_rgdpna_pp"].mean()), 2),
            "median": round(float(dec["wedge_rgdpe_minus_rgdpna_pp"].median()), 2),
            "min": round(float(dec["wedge_rgdpe_minus_rgdpna_pp"].min()), 2),
            "max": round(float(dec["wedge_rgdpe_minus_rgdpna_pp"].max()), 2),
        },
        "correlations_with_wedge": dec[corr_cols].corr()["wedge_rgdpe_minus_rgdpna_pp"].round(3).to_dict(),
    }
    if trade_dta and trade_dta.exists():
        tdf = pd.read_stata(trade_dta)
        tdf.columns = [str(c).strip().lower() for c in tdf.columns]
        code_col = "countrycode" if "countrycode" in tdf.columns else "iso3code"
        sub = tdf[tdf[code_col].isin(["IND"] + GOV_DONORS_18) & tdf["year"].between(2013, 2023)]
        out["trade_detail_rows_2013_2023"] = int(len(sub))
        out["trade_detail_columns"] = list(tdf.columns[:25])
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--wjp-file", type=Path, default=Path("archive/wjp-2026/2026_wjp_rule_of_law_index_HISTORICAL_DATA_FILE.xlsx"))
    ap.add_argument("--decomp-csv", type=Path, default=Path("outputs/pwt11_19country_rgdpe_vs_rgdpna_decomposition.csv"))
    ap.add_argument("--trade-dta", type=Path, default=Path("archive/pwt-11.0/pwt110_trade_detail.dta"))
    ap.add_argument("--out-json", type=Path, default=Path("outputs/grier_audit_phase6_extensions.json"))
    args = ap.parse_args()

    report = {
        "wjp_rol_sensitivity": wjp_loo_and_windows(args.wjp_file, "rol_score"),
        "wjp_corruption_sensitivity": wjp_loo_and_windows(args.wjp_file, "f_2"),
        "pwt_wedge_diagnostics": pwt_wedge_diagnostics(args.decomp_csv, args.trade_dta if args.trade_dta.exists() else None),
    }
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"[SAVED] {args.out_json}")


if __name__ == "__main__":
    main()
