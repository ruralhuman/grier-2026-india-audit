#!/usr/bin/env python3
"""WJP Rule of Law Index check: India vs. 18-donor governance comparison."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import pandas as pd

GOV_DONORS_18 = [
    "ARG", "BEN", "BRA", "COL", "DOM", "GHA",
    "GRC", "IDN", "LKA", "MEX", "MYS", "PER",
    "PHL", "POL", "ROU", "THA", "ZAF", "ZMB",
]

METRICS = {
    "overall_rol": "rol_score",
    "constraints_f1": "f_1",
    "legislative_checks_f1_1": "f_1_1",
    "judicial_checks_f1_2": "f_1_2",
    "audit_review_f1_3": "f_1_3",
    "corruption_f2": "f_2",
    "executive_corr_f2_1": "f_2_1",
    "judicial_corr_f2_2": "f_2_2",
    "open_gov_f3": "f_3",
    "fundamental_rights_f4": "f_4",
    "civil_justice_f7": "f_7",
    "civil_corr_f7_3": "f_7_3",
    "civil_no_gov_inf_f7_4": "f_7_4",
    "criminal_justice_f8": "f_8",
    "crim_corr_f8_5": "f_8_5",
    "crim_no_gov_inf_f8_6": "f_8_6",
}


def load_historical_panel(path: Path) -> tuple[pd.DataFrame, dict[str, str]]:
    if path.suffix.lower() == ".csv":
        raw = pd.read_csv(path)
        labels = raw.iloc[0].to_dict() if len(raw) and str(raw.iloc[0, 0]).strip().lower() == "country" else {}
        df = raw.iloc[1:].copy() if labels else raw.copy()
    else:
        xl = pd.ExcelFile(path, engine="openpyxl")
        if "Historical Data" not in xl.sheet_names:
            raise RuntimeError(f"'Historical Data' sheet not found. Available: {xl.sheet_names}")
        raw = pd.read_excel(path, sheet_name="Historical Data", engine="openpyxl")
        labels = raw.iloc[0].to_dict()
        df = raw.iloc[1:].copy()

    rename_map = {
        "Unnamed: 0": "country",
        "Unnamed: 1": "year",
        "Unnamed: 2": "country_year",
        "Unnamed: 3": "iso3",
        "Unnamed: 4": "region",
    }
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})
    if "Country Code" in df.columns and "iso3" not in df.columns:
        df["iso3"] = df["Country Code"]
    if "Year" in df.columns and "year" not in df.columns:
        df["year"] = df["Year"]

    df["iso3"] = df["iso3"].astype(str).str.strip().str.upper()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df.dropna(subset=["year"]).copy()
    df["year"] = df["year"].astype(int)
    return df, {str(k): str(v) for k, v in labels.items()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--wjp-file", type=Path, required=True)
    ap.add_argument("--out-json", type=Path, default=Path("outputs/grier_audit_wjp_rule_of_law.json"))
    ap.add_argument("--start-year", type=int, default=2015)
    ap.add_argument("--end-year", type=int, default=2026)
    args = ap.parse_args()

    df, labels = load_historical_panel(args.wjp_file)
    years_avail = sorted(df["year"].unique().tolist())
    y0 = args.start_year if args.start_year in years_avail else min(years_avail)
    y1 = args.end_year if args.end_year in years_avail else max(years_avail)
    y_2014 = 2014 if 2014 in years_avail else None

    sub = df[df["iso3"].isin(["IND"] + GOV_DONORS_18)].copy()
    for col in METRICS.values():
        if col in sub.columns:
            sub[col] = pd.to_numeric(sub[col], errors="coerce")

    report = {
        "source_file": args.wjp_file.name,
        "sheet": "Historical Data",
        "years_available": years_avail,
        "baseline_year": y0,
        "end_year": y1,
        "donors_target": GOV_DONORS_18,
        "metrics": {},
    }

    for key, col in METRICS.items():
        if col not in sub.columns:
            report["metrics"][key] = {"column": col, "status": "missing_column"}
            continue
        piv = sub.pivot_table(index="iso3", columns="year", values=col, aggfunc="mean")
        donors_ok = [c for c in GOV_DONORS_18 if c in piv.index and y0 in piv.columns and y1 in piv.columns and pd.notna(piv.loc[c, y0]) and pd.notna(piv.loc[c, y1])]
        ind_ok = "IND" in piv.index and y0 in piv.columns and y1 in piv.columns and pd.notna(piv.loc["IND", y0]) and pd.notna(piv.loc["IND", y1])

        ind_s = float(piv.loc["IND", y0]) if ind_ok else None
        ind_e = float(piv.loc["IND", y1]) if ind_ok else None
        ind_d = (ind_e - ind_s) if (ind_s is not None and ind_e is not None) else None

        if donors_ok:
            deltas = piv.loc[donors_ok, y1] - piv.loc[donors_ok, y0]
            d_mean = float(deltas.mean())
            d_med = float(deltas.median())
            d_s_mean = float(piv.loc[donors_ok, y0].mean())
            d_e_mean = float(piv.loc[donors_ok, y1].mean())
        else:
            d_mean = d_med = d_s_mean = d_e_mean = None

        ind_14 = float(piv.loc["IND", y_2014]) if (y_2014 and "IND" in piv.index and y_2014 in piv.columns and pd.notna(piv.loc["IND", y_2014])) else None
        d_14_mean = float(piv.loc[donors_ok, y_2014].mean()) if (y_2014 and donors_ok and y_2014 in piv.columns) else None

        report["metrics"][key] = {
            "column": col,
            "label": labels.get(col, col),
            "n_donors_matched": len(donors_ok),
            "donors_missing": [c for c in GOV_DONORS_18 if c not in donors_ok],
            "ind_2014": round(ind_14, 4) if ind_14 is not None else None,
            f"ind_{y0}": round(ind_s, 4) if ind_s is not None else None,
            f"ind_{y1}": round(ind_e, 4) if ind_e is not None else None,
            "ind_delta": round(ind_d, 4) if ind_d is not None else None,
            "donors_2014_mean": round(d_14_mean, 4) if d_14_mean is not None else None,
            f"donors_{y0}_mean": round(d_s_mean, 4) if d_s_mean is not None else None,
            f"donors_{y1}_mean": round(d_e_mean, 4) if d_e_mean is not None else None,
            "donors_mean_delta": round(d_mean, 4) if d_mean is not None else None,
            "donors_median_delta": round(d_med, 4) if d_med is not None else None,
            "did_mean": round(ind_d - d_mean, 4) if (ind_d is not None and d_mean is not None) else None,
        }

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"[SAVED] {args.out_json} ({y0}->{y1}, donors={report['metrics']['overall_rol']['n_donors_matched']}/18)")


if __name__ == "__main__":
    main()
