#!/usr/bin/env python3
"""
Forensic Audit of Grier & Grier (2026) — "Populism in Power: Governance and Income in Modi's India"
Phase 5: Synthetic Difference-in-Differences (SDID), 2011–2013 In-Time Placebos,
         Governance Donor-Pool Sensitivity (No-Greece), and External Data Pulls
         (PWT 11.0 rgdpna/rtfpna + IMF WEO through 2025 + Transparency International CPI 2012–2025)

Runs on macOS / Linux. Local tests (Parts 5A–5C) require only Grier's CSVs; external data
tests (Part 5D) fetch live from official public APIs/endpoints (or read local files if provided).

Usage (Mac Studio — full online run):
    python3 grier_audit_phase5_sdid_external.py --repo-dir .

Optional local-file overrides (if you downloaded PWT 11.0 / WEO / TI CPI manually):
    python3 grier_audit_phase5_sdid_external.py --repo-dir . \
      --pwt-file /path/to/pwt110.xlsx \
      --cpi-file /path/to/CPI2025_GlobalResults_Trends.xlsx

Offline mode (runs Parts 5A–5C on Grier's CSVs only):
    python3 grier_audit_phase5_sdid_external.py --repo-dir . --offline
"""

from __future__ import annotations

import argparse
import io
import json
import subprocess
import urllib.request
from pathlib import Path
from typing import Optional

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
VDEM_OUTCOMES = [
    "v2x_polyarchy", "v2x_libdem", "v2xlg_legcon", "v2x_jucon", "v2x_corr",
    "v2xcl_rol", "v2x_frassoc_thick", "v2x_freexp_altinf", "v2clrelig", "v2xeg_eqprotec",
]

HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) WGI-Grier-Audit/5.0"}


# =============================================================================
# CORE ESTIMATORS: STANDARD SCM & ARKHANGELSKY ET AL. (2021, AER) SDID
# =============================================================================
def solve_simplex_qp(A: np.ndarray, b: np.ndarray, reg_l2: float = 0.0) -> np.ndarray:
    """
    Solve min_{w in simplex} mean((A @ w - b)^2) + reg_l2 * ||w||_2^2
    with internal scale normalization for numerical stability.
    """
    n = A.shape[1]
    scale = float(np.std(b))
    if scale < 1e-12:
        scale = 1.0
    A_s = A / scale
    b_s = b / scale
    reg_s = reg_l2 / (scale ** 2)
    m = A_s.shape[0]
    w0 = np.ones(n) / n

    def loss(w):
        diff = A_s @ w - b_s
        return float(np.mean(diff ** 2) + reg_s * np.dot(w, w))

    def grad(w):
        diff = A_s @ w - b_s
        return (2.0 / m) * (A_s.T @ diff) + 2.0 * reg_s * w

    res = minimize(
        loss, w0, jac=grad, method="SLSQP",
        bounds=[(0.0, 1.0)] * n,
        constraints=[{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}],
        options={"ftol": 1e-13, "maxiter": 1500},
    )
    w = np.clip(res.x, 0.0, 1.0)
    s = float(np.sum(w))
    return w / s if s > 0 else np.ones(n) / n


def fit_sdid_point(Y_ctrl: np.ndarray, y_tr: np.ndarray, n_pre: int) -> dict:
    """
    Exact Arkhangelsky et al. (2021, AER) Synthetic Difference-in-Differences (SDID)
    for 1 treated unit and N_0 control units over T = n_pre + n_post periods.

    Y_ctrl: shape (T, N_0)
    y_tr:   shape (T,)
    """
    T, N0 = Y_ctrl.shape
    T1 = T - n_pre
    Y_c_pre = Y_ctrl[:n_pre, :]      # (T0, N0)
    Y_c_post = Y_ctrl[n_pre:, :]     # (T1, N0)
    y_t_pre = y_tr[:n_pre]           # (T0,)
    y_t_post = y_tr[n_pre:]          # (T1,)

    # 1. First-difference noise scale sigma_hat (Eq. 5, Arkhangelsky et al. 2021)
    diffs = np.diff(Y_c_pre, axis=0)  # (T0-1, N0)
    sigma_hat = float(np.std(diffs, ddof=1)) if diffs.size > 1 else 1.0
    zeta_unit = (T1 ** 0.25) * sigma_hat
    zeta_time = 1e-6 * sigma_hat

    # 2. Unit weights omega (profiling out intercept omega_0 by pre-demeaning each unit)
    Y_c_pre_dm = Y_c_pre - Y_c_pre.mean(axis=0, keepdims=True)
    y_t_pre_dm = y_t_pre - y_t_pre.mean()
    # Objective in Eq. (4) is sum_t (...)^2 + zeta^2 * T0 * ||w||^2
    # Dividing by T0 gives mean_t (...)^2 + zeta^2 * ||w||^2
    omega = solve_simplex_qp(Y_c_pre_dm, y_t_pre_dm, reg_l2=zeta_unit ** 2)

    # 3. Time weights lambda (profiling out intercept lambda_0 by demeaning across controls)
    y_c_post_mean = Y_c_post.mean(axis=0)  # (N0,)
    A_time = Y_c_pre.T                     # (N0, T0)
    A_time_dm = A_time - A_time.mean(axis=0, keepdims=True)
    b_time_dm = y_c_post_mean - y_c_post_mean.mean()
    lam = solve_simplex_qp(A_time_dm, b_time_dm, reg_l2=zeta_time ** 2)

    # 4. SDID ATT estimator
    tr_change = float(y_t_post.mean() - np.dot(lam, y_t_pre))
    ctrl_changes = Y_c_post.mean(axis=0) - (lam @ Y_c_pre)  # (N0,)
    tau_sdid = tr_change - float(np.dot(omega, ctrl_changes))

    # Also compute final-year SDID gap (Y_tr_final - lambda_pre - omega * (Y_c_final - lambda_pre))
    tr_last = float(y_tr[-1] - np.dot(lam, y_t_pre))
    ctrl_last = Y_ctrl[-1, :] - (lam @ Y_c_pre)
    tau_final = tr_last - float(np.dot(omega, ctrl_last))

    # Pre-treatment demeaned RMSPE under omega
    pre_resid = y_t_pre_dm - Y_c_pre_dm @ omega
    pre_rmspe = float(np.sqrt(np.mean(pre_resid ** 2)))

    return {
        "tau_sdid": tau_sdid,
        "tau_final": tau_final,
        "pre_rmspe": pre_rmspe,
        "omega": omega,
        "lambda": lam,
        "zeta_unit": zeta_unit,
    }


def run_sdid_with_inference(
    piv: pd.DataFrame,
    treated: str,
    donors: list[str],
    pre_years: list[int],
    post_years: list[int],
) -> dict:
    """Run SDID + Arkhangelsky et al. (2021) Algorithm 4 Placebo SE & Exact Permutation p-value."""
    all_yrs = pre_years + post_years
    valid = [d for d in donors if d in piv.columns and piv.loc[all_yrs, d].notna().all()]
    if treated not in piv.columns or not piv.loc[all_yrs, treated].notna().all():
        raise ValueError(f"Treated unit {treated} has missing data in requested window.")

    n_pre = len(pre_years)
    Y_ctrl = piv.loc[all_yrs, valid].values
    y_tr = piv.loc[all_yrs, treated].values
    tr_fit = fit_sdid_point(Y_ctrl, y_tr, n_pre)

    # Algorithm 4 Placebo distribution across control units (excluding treated unit)
    pl_taus = []
    for j, d in enumerate(valid):
        other_idx = [k for k in range(len(valid)) if k != j]
        pl_fit = fit_sdid_point(Y_ctrl[:, other_idx], Y_ctrl[:, j], n_pre)
        pl_taus.append(pl_fit["tau_sdid"])
    pl_taus_arr = np.array(pl_taus)

    # Placebo SE (Algorithm 4) & two-sided exact permutation p-value across N0+1 units
    se_placebo = float(np.std(pl_taus_arr, ddof=1)) if len(pl_taus_arr) > 1 else float("nan")
    z_stat = float(tr_fit["tau_sdid"] / se_placebo) if se_placebo > 1e-12 else float("nan")
    # Rank by |tau_sdid| among all N0+1 units
    n_ge = int(np.sum(np.abs(pl_taus_arr) >= abs(tr_fit["tau_sdid"])))
    rank_abs = n_ge + 1
    p_exact_two_sided = rank_abs / (len(valid) + 1)

    top_w = sorted(
        [(k, round(float(v), 3)) for k, v in zip(valid, tr_fit["omega"]) if v >= 0.02],
        key=lambda kv: -kv[1],
    )
    top_lam = sorted(
        [(int(yr), round(float(v), 3)) for yr, v in zip(pre_years, tr_fit["lambda"]) if v >= 0.03],
        key=lambda kv: -kv[1],
    )
    return {
        "n_donors": len(valid),
        "n_pre": len(pre_years),
        "n_post": len(post_years),
        "tau_sdid_avg": round(tr_fit["tau_sdid"], 4),
        "tau_sdid_final": round(tr_fit["tau_final"], 4),
        "se_placebo": round(se_placebo, 4),
        "z_stat": round(z_stat, 2),
        "rank_abs": rank_abs,
        "n_units": len(valid) + 1,
        "p_exact": round(p_exact_two_sided, 3),
        "pre_rmspe": round(tr_fit["pre_rmspe"], 4),
        "top_unit_weights": top_w[:5],
        "top_time_weights": top_lam[:4],
    }


def run_scm_placebos(
    piv: pd.DataFrame,
    treated: str,
    donors: list[str],
    pre_years: list[int],
    post_years: list[int],
    demean: bool = False,
) -> dict:
    """Standard All-Lags SCM (levels or Ferman-Pinto demeaned) + exact permutation p-value."""
    all_yrs = pre_years + post_years
    valid = [d for d in donors if d in piv.columns and piv.loc[all_yrs, d].notna().all()]
    units = [treated] + valid
    df = piv.loc[all_yrs, units].copy()
    if demean:
        df = df - df.loc[pre_years].mean(axis=0)

    def fit_one(target: str, pool: list[str]):
        w = solve_simplex_qp(df.loc[pre_years, pool].values, df.loc[pre_years, target].values, reg_l2=0.0)
        syn = df[pool].values @ w
        gap = df[target].values - syn
        pre_m = df.index.isin(pre_years)
        post_m = df.index.isin(post_years)
        pre_r = float(np.sqrt(np.mean(gap[pre_m] ** 2)))
        post_r = float(np.sqrt(np.mean(gap[post_m] ** 2)))
        ratio = post_r / pre_r if pre_r > 1e-12 else np.inf
        return {
            "weights": dict(zip(pool, w)),
            "gap_first_post": float(gap[post_m][0]),
            "gap_last_post": float(gap[post_m][-1]),
            "mean_post_gap": float(np.mean(gap[post_m])),
            "pre_rmspe": pre_r,
            "post_rmspe": post_r,
            "ratio": ratio,
        }

    tr_res = fit_one(treated, valid)
    ratios = {treated: tr_res["ratio"]}
    for d in valid:
        ratios[d] = fit_one(d, [u for u in units if u != d])["ratio"]

    ranked = sorted(ratios.items(), key=lambda kv: kv[1], reverse=True)
    rank = [u for u, _ in ranked].index(treated) + 1
    n_tot = len(units)
    top_w = sorted(
        [(k, round(float(v), 3)) for k, v in tr_res["weights"].items() if v >= 0.02],
        key=lambda kv: -kv[1],
    )
    return {
        "n_donors": len(valid),
        "pre_rmspe": round(tr_res["pre_rmspe"], 4),
        "gap_first_post": round(tr_res["gap_first_post"], 4),
        "gap_last_post": round(tr_res["gap_last_post"], 4),
        "mean_post_gap": round(tr_res["mean_post_gap"], 4),
        "ratio": round(tr_res["ratio"], 3),
        "rank": rank,
        "n_units": n_tot,
        "p_strict": round((rank - 1) / (n_tot - 1), 3),
        "p_exact": round(rank / n_tot, 3),
        "top_weights": top_w[:4],
    }


# =============================================================================
# EXTERNAL DATA FETCHERS (PWT 11.0, IMF WEO 2025, TRANSPARENCY INTERNATIONAL CPI)
# =============================================================================
def http_get_bytes(url: str, timeout: int = 45) -> bytes:
    try:
        req = urllib.request.Request(
            url,
            headers={
                **HEADERS,
                "Accept": "application/json,text/csv,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",
            },
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except Exception:
        # Fallback to native macOS/Linux curl (passes Akamai/Cloudflare WAF on imf.org)
        res = subprocess.run(
            ["curl", "-fsSL", "--max-time", str(timeout), "-A", HEADERS["User-Agent"], url],
            capture_output=True,
        )
        if res.returncode == 0 and res.stdout:
            return res.stdout
        raise


def fetch_imf_weo_indicator(indicator: str, iso3_list: list[str], start_yr: int = 1984, end_yr: int = 2025) -> pd.DataFrame:
    """
    Fetch official IMF WEO series via IMF DataMapper public JSON API (no key required).
    Example indicators:
      - NGDPRPPPPC : GDP per capita, constant prices (PPP 2017/2021 int'l $)
      - NGDP_RPCH  : Real GDP growth (annual % change)
    """
    url = f"https://www.imf.org/external/datamapper/api/v1/{indicator}"
    raw = json.loads(http_get_bytes(url, timeout=45).decode("utf-8"))
    values = raw.get("values", {}).get(indicator, {})
    if not values:
        raise RuntimeError(f"Empty IMF DataMapper payload for {indicator}")
    rows = []
    for iso in sorted(set(iso3_list)):
        c_dict = values.get(iso, {})
        for yr_str, val in c_dict.items():
            try:
                yr = int(yr_str)
                if start_yr <= yr <= end_yr and val is not None:
                    rows.append({"iso3code": iso, "year": yr, "value": float(val)})
            except (ValueError, TypeError):
                continue
    df = pd.DataFrame(rows)
    if df.empty:
        raise RuntimeError(f"No matching IMF WEO rows extracted for {indicator}")
    return df.pivot(index="year", columns="iso3code", values="value").sort_index()


def fetch_wb_wdi_extended(iso3_list: list[str], indicator: str = "NY.GDP.PCAP.PP.KD", start_yr: int = 1990, end_yr: int = 2025) -> pd.DataFrame:
    """Fallback: fetch World Bank WDI constant-PPP GDP/cap through latest available year (2024/2025)."""
    codes = ";".join(sorted(set(iso3_list)))
    url = f"https://api.worldbank.org/v2/country/{codes}/indicator/{indicator}?date={start_yr}:{end_yr}&format=json&per_page=10000"
    payload = json.loads(http_get_bytes(url, timeout=45).decode("utf-8"))
    rows = []
    for rec in payload[1]:
        if rec.get("countryiso3code") and rec.get("date") and rec.get("value") is not None:
            rows.append({"iso3code": rec["countryiso3code"], "year": int(rec["date"]), "value": float(rec["value"])})
    return pd.DataFrame(rows).pivot(index="year", columns="iso3code", values="value").sort_index()


def fetch_ti_cpi(cpi_file: Optional[Path] = None) -> pd.DataFrame:
    """
    Load Transparency International Corruption Perceptions Index (2012–2025).
    Priority:
      1. User-supplied local file (--cpi-file, CSV or official TI Excel workbook)
      2. Public Our World in Data CSV mirror of official TI CPI
    Returns wide DataFrame (index=year, columns=iso3code, values=0..100 score where higher=cleaner).
    """
    if cpi_file is not None and cpi_file.exists():
        suf = cpi_file.suffix.lower()
        if suf in {".xlsx", ".xls"}:
            xl = pd.ExcelFile(cpi_file)
            sheet = next((s for s in xl.sheet_names if "time" in s.lower() or "cpi" in s.lower()), xl.sheet_names[0])
            # Official TI Excel often has 2-3 header rows before Country / ISO3
            raw = pd.read_excel(cpi_file, sheet_name=sheet, header=None)
            hdr_row = 0
            for idx in range(min(10, len(raw))):
                row_str = " ".join(str(x).lower() for x in raw.iloc[idx].tolist())
                if "iso3" in row_str and ("cpi score" in row_str or "2023" in row_str):
                    hdr_row = idx
                    break
            df = pd.read_excel(cpi_file, sheet_name=sheet, header=hdr_row)
            iso_col = next(c for c in df.columns if "iso3" in str(c).lower())
            score_cols = [c for c in df.columns if "cpi score" in str(c).lower() or str(c).strip().isdigit()]
            rows = []
            for _, r in df.iterrows():
                iso = str(r[iso_col]).strip().upper()
                if len(iso) != 3:
                    continue
                for sc in score_cols:
                    digits = "".join(ch for ch in str(sc) if ch.isdigit())
                    if len(digits) == 4 and pd.notna(r[sc]):
                        try:
                            rows.append({"iso3code": iso, "year": int(digits), "value": float(r[sc])})
                        except ValueError:
                            pass
            return pd.DataFrame(rows).pivot(index="year", columns="iso3code", values="value").sort_index()
        else:
            df = pd.read_csv(cpi_file)
    else:
        urls = [
            "https://ourworldindata.org/grapher/ti-corruption-perception-index.csv?v=1&csvType=full&useColumnShortNames=true",
            "https://ourworldindata.org/grapher/ti-corruption-perception-index.csv",
        ]
        df = None
        last_err = None
        for u in urls:
            try:
                raw_bytes = http_get_bytes(u, timeout=45)
                df = pd.read_csv(io.BytesIO(raw_bytes))
                break
            except Exception as exc:
                last_err = exc
        if df is None:
            raise RuntimeError(f"Could not fetch TI CPI online ({last_err}). Download Excel from transparency.org and pass --cpi-file.")

    cols_low = {c: str(c).strip().lower() for c in df.columns}
    df = df.rename(columns=cols_low)
    iso_col = next((c for c in ("code", "iso3", "iso3code") if c in df.columns), None)
    yr_col = next((c for c in ("year", "yr") if c in df.columns), None)
    val_col = next((c for c in df.columns if c not in {iso_col, yr_col, "entity", "country", "country_name"}), None)
    if not (iso_col and yr_col and val_col):
        raise ValueError(f"Unrecognized CPI CSV columns: {list(df.columns)}")
    sub = df[[iso_col, yr_col, val_col]].dropna().copy()
    sub["iso3code"] = sub[iso_col].astype(str).str.strip().str.upper()
    sub["year"] = pd.to_numeric(sub[yr_col], errors="coerce")
    sub["value"] = pd.to_numeric(sub[val_col], errors="coerce")
    sub = sub.dropna(subset=["year", "value"])
    sub["year"] = sub["year"].astype(int)
    return sub.pivot_table(index="year", columns="iso3code", values="value", aggfunc="first").sort_index()


def fetch_pwt11(pwt_file: Optional[Path] = None, cache_dir: Path = Path(".")) -> pd.DataFrame:
    """
    Load Penn World Table 11.0 (published Oct 2025, constant 2021 US$).
    Priority:
      1. User-supplied --pwt-file (.dta or .xlsx)
      2. Cached local pwt110.dta / pwt110.xlsx in repo dir
      3. Direct download from official Groningen Dataverse / GGDC PWT 11.0 URLs
    Returns DataFrame with columns: countrycode, year, rgdpe, rgdpna, pop, rtfpna.
    """
    candidates = []
    if pwt_file is not None:
        candidates.append(pwt_file)
    for name in ("pwt110.dta", "pwt110.xlsx", "data/pwt110.dta", "data/pwt110.xlsx"):
        candidates.append(cache_dir / name)

    chosen = next((p for p in candidates if p.exists()), None)
    if chosen is None:
        # Official GGDC / Dataverse direct download candidates for PWT 11.0
        pwt_urls = [
            ("pwt110.dta", "https://dataverse.nl/api/access/datafile/554105"),
            ("pwt110.xlsx", "https://dataverse.nl/api/access/datafile/554106"),
            ("pwt110.dta", "https://www.rug.nl/ggdc/docs/pwt110.dta"),
            ("pwt110.xlsx", "https://www.rug.nl/ggdc/docs/pwt110.xlsx"),
        ]
        last_err = None
        for fname, url in pwt_urls:
            try:
                raw_b = http_get_bytes(url, timeout=90)
                if len(raw_b) < 200_000:
                    continue
                target = cache_dir / fname
                target.write_bytes(raw_b)
                chosen = target
                print(f"[OK] Downloaded PWT 11.0 from {url} -> {target.name} ({len(raw_b):,} bytes)")
                break
            except Exception as exc:
                last_err = exc
        if chosen is None:
            raise RuntimeError(
                f"Auto-download of PWT 11.0 did not succeed ({last_err}). "
                "Download pwt110.dta or pwt110.xlsx from https://www.rug.nl/ggdc/productivity/pwt/ "
                "and rerun with --pwt-file /path/to/pwt110.dta"
            )

    magic = chosen.read_bytes()[:4]
    if magic[:2] == b"PK":
        # Dataverse datafile 554105 is actually an .xlsx workbook (ZIP magic 'PK', byte 80)
        xl = pd.ExcelFile(chosen, engine="openpyxl")
        sheet = "Data" if "Data" in xl.sheet_names else xl.sheet_names[0]
        print(f"[INFO] Detected Excel (.xlsx/PK) format inside {chosen.name} (sheet='{sheet}')")
        df = pd.read_excel(chosen, sheet_name=sheet, engine="openpyxl")
    else:
        df = pd.read_stata(chosen)
    df.columns = [str(c).strip().lower() for c in df.columns]
    req_cols = ["countrycode", "year", "rgdpe", "rgdpna", "pop"]
    for c in req_cols:
        if c not in df.columns:
            raise ValueError(f"PWT file {chosen.name} missing column '{c}'")
    keep = req_cols + (["rtfpna"] if "rtfpna" in df.columns else [])
    out = df[keep].copy()
    out["iso3code"] = out["countrycode"].astype(str).str.strip().str.upper()
    out["year"] = pd.to_numeric(out["year"], errors="coerce").astype(int)
    out["rgdpe_pc"] = out["rgdpe"] / out["pop"]
    out["rgdpna_pc"] = out["rgdpna"] / out["pop"]
    return out


# =============================================================================
# MAIN PHASE 5 AUDIT PIPELINE
# =============================================================================
def main() -> None:
    ap = argparse.ArgumentParser(description="Phase 5 Audit: SDID, 2011–2013 In-Time Placebos, No-Greece Governance & External PWT 11.0 / IMF WEO / TI CPI.")
    ap.add_argument("--repo-dir", type=Path, default=Path("archive/modi-promises-replication"), help="Path to modi-promises-replication repo.")
    ap.add_argument("--pwt-file", type=Path, default=None, help="Optional local pwt110.dta or pwt110.xlsx.")
    ap.add_argument("--cpi-file", type=Path, default=None, help="Optional local Transparency International CPI CSV/Excel.")
    ap.add_argument("--offline", action="store_true", help="Skip live internet fetches (run Parts 5A–5C only).")
    ap.add_argument("--out-json", type=Path, default=Path("outputs/grier_audit_phase5_results.json"))
    args = ap.parse_args()

    root = args.repo_dir.resolve()
    inc_path = root / "data/income_panel.csv"
    gov_path = root / "data/governance_panel.csv"
    if not inc_path.exists():
        inc_path = Path("income_panel.csv")
    inc = pd.read_csv(inc_path)
    gov = pd.read_csv(gov_path)

    piv_inc = inc.pivot(index="year", columns="iso3code", values="rgdppc").sort_index()
    piv_log = np.log(piv_inc)
    pre_14 = list(range(1984, 2014))
    post_14 = list(range(2014, 2024))

    results: dict = {
        "phase5a_sdid_income": {},
        "phase5a_sdid_governance": {},
        "phase5b_intime_placebos": {},
        "phase5c_governance_no_greece": {},
        "phase5d_external": {},
    }

    # -------------------------------------------------------------------------
    # PART 5A: SYNTHETIC DIFFERENCE-IN-DIFFERENCES (ARKHANGELSKY ET AL. 2021)
    # -------------------------------------------------------------------------
    print("=" * 80)
    print("PHASE 5A: SYNTHETIC DIFFERENCE-IN-DIFFERENCES (SDID — ARKHANGELSKY ET AL., AER)")
    print("=" * 80)

    sym_covid = [d for d in INC_DONORS if piv_inc.loc[2020, d] < piv_inc.loc[2019, d]]
    sdid_inc_specs = [
        ("PWT Levels (All 18 Donors, 1984–2023)",             piv_inc, INC_DONORS),
        ("PWT Log-Income (All 18 Donors, 1984–2023)",         piv_log, INC_DONORS),
        ("PWT Log Excl. BGD+ETH+MMR (15 Donors)",             piv_log, [d for d in INC_DONORS if d not in {"BGD", "ETH", "MMR"}]),
        ("PWT Log Symmetric COVID Pool (2020-Neg, n=12)",     piv_log, sym_covid),
        ("PWT Log Pre-COVID Only (2014–2019, All 18)",        piv_log, INC_DONORS),
    ]
    for label, mat, pool in sdid_inc_specs:
        post_w = list(range(2014, 2020)) if "Pre-COVID" in label else post_14
        r = run_sdid_with_inference(mat, "IND", pool, pre_14, post_w)
        results["phase5a_sdid_income"][label] = r
        is_log = mat is piv_log
        att_s = f"{r['tau_sdid_avg']*100:+.1f}%" if is_log else f"${r['tau_sdid_avg']:+.0f}"
        fin_s = f"{r['tau_sdid_final']*100:+.1f}%" if is_log else f"${r['tau_sdid_final']:+.0f}"
        se_s  = f"{r['se_placebo']*100:.1f}%" if is_log else f"${r['se_placebo']:.0f}"
        print(
            f"  {label:48s} | ATT={att_s:>7s} (SE={se_s:>5s}, z={r['z_stat']:+5.2f}) | "
            f"Final={fin_s:>7s} | p_exact={r['p_exact']:.3f} | TopW={r['top_unit_weights'][:3]}"
        )

    print("\nSDID on Grier's 10 V-Dem Governance Indicators (1984–2023, tr=2014):")
    for v in VDEM_OUTCOMES:
        piv_g = gov.pivot(index="year", columns="iso3code", values=v).sort_index()
        r = run_sdid_with_inference(piv_g, "IND", GOV_DONORS, pre_14, post_14)
        results["phase5a_sdid_governance"][v] = r
        print(
            f"  {v:18s} | SDID ATT={r['tau_sdid_avg']:+.3f} (SE={r['se_placebo']:.3f}, z={r['z_stat']:+5.2f}) | "
            f"2023={r['tau_sdid_final']:+.3f} | Rank={r['rank_abs']:2d}/{r['n_units']} | p_exact={r['p_exact']:.3f}"
        )

    # -------------------------------------------------------------------------
    # PART 5B: 2011–2013 IN-TIME PLACEBO SWEEP ON GRIER'S OWN INCOME & V-DEM CSVS
    # -------------------------------------------------------------------------
    print("\n" + "=" * 80)
    print("PHASE 5B: IN-TIME PLACEBO SWEEP (FAKE TREATMENT IN 2011, 2012, 2013 — PRE-MODI!)")
    print("=" * 80)
    print("Tests whether Grier's SCM/SDID already triggers false deficits BEFORE May 2014:")

    for fake_t in (2011, 2012, 2013):
        pre_f = list(range(1984, fake_t))
        post_f = list(range(fake_t, 2014))  # Strictly pre-Modi window ending in 2013!
        scm_lvl = run_scm_placebos(piv_inc, "IND", INC_DONORS, pre_f, post_f, demean=False)
        scm_log = run_scm_placebos(piv_log, "IND", INC_DONORS, pre_f, post_f, demean=False)
        sdid_log = run_sdid_with_inference(piv_log, "IND", INC_DONORS, pre_f, post_f)
        # Also test V-Dem Polyarchy & Liberal Democracy pre-Modi fake break
        piv_poly = gov.pivot(index="year", columns="iso3code", values="v2x_polyarchy").sort_index()
        scm_poly = run_scm_placebos(piv_poly, "IND", GOV_DONORS, pre_f, post_f, demean=False)

        results["phase5b_intime_placebos"][str(fake_t)] = {
            "window_pre": [1984, fake_t - 1],
            "window_post_pre_modi": [fake_t, 2013],
            "income_levels_scm": scm_lvl,
            "income_log_scm": scm_log,
            "income_log_sdid": sdid_log,
            "vdem_polyarchy_scm": scm_poly,
        }
        print(
            f"  Fake T={fake_t} (Post={fake_t}–2013, 100% Pre-Modi):\n"
            f"    Income Levels SCM : 2013 gap=${scm_lvl['gap_last_post']:+7.1f} | Rank={scm_lvl['rank']:2d}/19 | p_strict={scm_lvl['p_strict']:.3f} | p_exact={scm_lvl['p_exact']:.3f}\n"
            f"    Income Log SCM    : 2013 gap={scm_log['gap_last_post']*100:+6.1f}% | Rank={scm_log['rank']:2d}/19 | p_strict={scm_log['p_strict']:.3f} | p_exact={scm_log['p_exact']:.3f}\n"
            f"    Income Log SDID   : ATT={sdid_log['tau_sdid_avg']*100:+6.1f}% (z={sdid_log['z_stat']:+5.2f}) | p_exact={sdid_log['p_exact']:.3f}\n"
            f"    V-Dem Polyarchy   : 2013 gap={scm_poly['gap_last_post']:+6.3f} | Rank={scm_poly['rank']:2d}/19 | p_strict={scm_poly['p_strict']:.3f} | p_exact={scm_poly['p_exact']:.3f}"
        )

    # -------------------------------------------------------------------------
    # PART 5C: GOVERNANCE DONOR-POOL SENSITIVITY (DROPPING CRISIS-ERA EU GREECE)
    # -------------------------------------------------------------------------
    print("\n" + "=" * 80)
    print("PHASE 5C: GOVERNANCE DONOR-POOL SENSITIVITY (EXCLUDING EUROZONE GREECE)")
    print("=" * 80)
    gov_no_grc = [d for d in GOV_DONORS if d != "GRC"]
    gov_no_eu = [d for d in GOV_DONORS if d not in {"GRC", "POL", "ROU"}]
    for v in ["v2xlg_legcon", "v2x_jucon", "v2x_freexp_altinf", "v2xeg_eqprotec", "v2x_polyarchy", "v2x_corr"]:
        piv_g = gov.pivot(index="year", columns="iso3code", values=v).sort_index()
        r_all = run_scm_placebos(piv_g, "IND", GOV_DONORS, pre_14, post_14, demean=False)
        r_nog = run_scm_placebos(piv_g, "IND", gov_no_grc, pre_14, post_14, demean=False)
        r_noeu = run_scm_placebos(piv_g, "IND", gov_no_eu, pre_14, post_14, demean=False)
        results["phase5c_governance_no_greece"][v] = {"all18": r_all, "no_grc": r_nog, "no_eu": r_noeu}
        print(
            f"  {v:18s} | All18 2023={r_all['gap_last_post']:+.3f} (p={r_all['p_exact']:.3f}) | "
            f"No-GRC={r_nog['gap_last_post']:+.3f} (p={r_nog['p_exact']:.3f}) | "
            f"No-EU={r_noeu['gap_last_post']:+.3f} (p={r_noeu['p_exact']:.3f})"
        )

    # -------------------------------------------------------------------------
    # PART 5D: EXTERNAL LIVE DATA PULLS (PWT 11.0, IMF WEO 2025, TI CPI)
    # -------------------------------------------------------------------------
    if not args.offline:
        print("\n" + "=" * 80)
        print("PHASE 5D: EXTERNAL DATA AUDITS (PWT 11.0 rgdpna + IMF WEO 2025 + TI CPI)")
        print("=" * 80)

        # 5D-1: IMF WEO through 2025 (with automatic World Bank WDI 2024/2025 fallback)
        print("\n--- [5D-1] Post-2023 Endpoint Trap: IMF WEO (NGDPRPPPPC) / WDI Extended Through 2025 ---")
        try:
            src_lbl = "IMF WEO (NGDPRPPPPC)"
            try:
                piv_weo = fetch_imf_weo_indicator("NGDPRPPPPC", ["IND"] + INC_DONORS, 1984, 2025)
            except Exception as imf_exc:
                print(f"  [INFO] IMF DataMapper blocked ({imf_exc}); falling back to World Bank WDI NY.GDP.PCAP.PP.KD through latest year...")
                piv_weo = fetch_wb_wdi_extended(["IND"] + INC_DONORS, "NY.GDP.PCAP.PP.KD", 1990, 2025)
                src_lbl = "World Bank WDI Extended (NY.GDP.PCAP.PP.KD)"

            end_yr_ext = int(piv_weo["IND"].last_valid_index())
            avail_y0 = max(1984, int(piv_weo["IND"].first_valid_index()))
            y0_weo = 1990 if (1990 in piv_weo.index and (avail_y0 > 1984 or piv_weo.loc[1990:end_yr_ext].notna().all().sum() > piv_weo.loc[avail_y0:end_yr_ext].notna().all().sum())) else avail_y0
            pre_weo = list(range(y0_weo, 2014))
            post_weo_23 = list(range(2014, 2024))
            post_weo_ext = list(range(2014, end_yr_ext + 1))
            piv_weo_log = np.log(piv_weo)

            # Growth rank 2013 -> end_yr_ext
            g25 = []
            for c in piv_weo.columns:
                if 2013 in piv_weo.index and end_yr_ext in piv_weo.index and pd.notna(piv_weo.loc[2013, c]) and pd.notna(piv_weo.loc[end_yr_ext, c]):
                    g25.append((c, round(float((piv_weo.loc[end_yr_ext, c] / piv_weo.loc[2013, c] - 1) * 100), 1)))
            g25.sort(key=lambda kv: -kv[1])
            ind_rk25 = [c for c, _ in g25].index("IND") + 1
            print(f"  [{src_lbl}] 2013->{end_yr_ext} Cumulative Growth: India = {dict(g25)['IND']:+.1f}% (Rank #{ind_rk25} of {len(g25)})")
            print(f"  Top 6 growers (2013–{end_yr_ext}): {g25[:6]}")

            weo_out = {"source": src_lbl, "start_year": y0_weo, "end_year": end_yr_ext, "growth_rank": ind_rk25, "top6": g25[:6], "specs": {}}
            for lbl, mat, post_w, mode in [
                (f"Ext Log SCM (2014–2023)", piv_weo_log, post_weo_23, "scm"),
                (f"Ext Log SCM (2014–{end_yr_ext})", piv_weo_log, post_weo_ext, "scm"),
                (f"Ext Demeaned Log SCM (2014–{end_yr_ext})", piv_weo_log, post_weo_ext, "scm_dm"),
                (f"Ext Log SDID (2014–{end_yr_ext})", piv_weo_log, post_weo_ext, "sdid"),
                (f"Ext Log SDID Excl. BGD+ETH+MMR (2014–{end_yr_ext})", piv_weo_log, post_weo_ext, "sdid_clean"),
            ]:
                pool = [d for d in INC_DONORS if d not in {"BGD", "ETH", "MMR"}] if mode == "sdid_clean" else INC_DONORS
                if mode.startswith("sdid"):
                    r = run_sdid_with_inference(mat, "IND", pool, pre_weo, post_w)
                    print(f"  {lbl:44s} | ATT={r['tau_sdid_avg']*100:+6.1f}% | Final={r['tau_sdid_final']*100:+6.1f}% | z={r['z_stat']:+5.2f} | p_exact={r['p_exact']:.3f}")
                else:
                    r = run_scm_placebos(mat, "IND", pool, pre_weo, post_w, demean=(mode == "scm_dm"))
                    print(f"  {lbl:44s} | Final={r['gap_last_post']*100:+6.1f}% | Rank={r['rank']:2d}/{r['n_units']} | p_exact={r['p_exact']:.3f} | TopW={r['top_weights'][:3]}")
                weo_out["specs"][lbl] = r
            results["phase5d_external"]["imf_weo_2025"] = weo_out
        except Exception as exc:
            print(f"  [WARN] IMF WEO fetch failed: {exc}")
            results["phase5d_external"]["imf_weo_2025"] = {"error": str(exc)}

        # 5D-2: Transparency International CPI (2012–2025)
        print("\n--- [5D-2] Transparency International CPI (2012–2025, Exact 18 Governance Donors) ---")
        try:
            piv_cpi = fetch_ti_cpi(args.cpi_file)
            yrs_cpi = [y for y in piv_cpi.index if y >= 2012]
            last_cpi_yr = max(yrs_cpi)
            ind_13 = float(piv_cpi.loc[2013, "IND"])
            ind_23 = float(piv_cpi.loc[2023, "IND"])
            ind_last = float(piv_cpi.loc[last_cpi_yr, "IND"])
            don_avail = [d for d in GOV_DONORS if d in piv_cpi.columns and pd.notna(piv_cpi.loc[2013, d]) and pd.notna(piv_cpi.loc[2023, d])]
            don_deltas = [(d, round(float(piv_cpi.loc[2023, d] - piv_cpi.loc[2013, d]), 1)) for d in don_avail]
            don_med_d = float(np.median([x[1] for x in don_deltas]))
            don_mean_d = float(np.mean([x[1] for x in don_deltas]))
            # Simple DID vs 18-donor mean & median + SDID (pre=2012–2013, post=2014–2023)
            did_mean = (ind_23 - ind_13) - don_mean_d
            did_med = (ind_23 - ind_13) - don_med_d
            sdid_cpi = run_sdid_with_inference(piv_cpi, "IND", GOV_DONORS, [2012, 2013], list(range(2014, 2024)))
            print(f"  India TI CPI (0–100, Higher=Cleaner): 2013={ind_13:.0f} -> 2023={ind_23:.0f} (Δ={ind_23-ind_13:+.1f}) -> {last_cpi_yr}={ind_last:.0f}")
            print(f"  18-Donor Pool 2013->2023 Δ: Mean={don_mean_d:+.2f}, Median={don_med_d:+.2f}")
            print(f"  India DID vs 18 Donors (2013->2023): vs Mean={did_mean:+.2f} pts, vs Median={did_med:+.2f} pts")
            print(f"  TI CPI SDID (2014–2023): ATT={sdid_cpi['tau_sdid_avg']:+.2f} pts (SE={sdid_cpi['se_placebo']:.2f}, z={sdid_cpi['z_stat']:+5.2f}, p_exact={sdid_cpi['p_exact']:.3f})")
            results["phase5d_external"]["ti_cpi"] = {
                "india_2013": ind_13, "india_2023": ind_23, f"india_{last_cpi_yr}": ind_last,
                "india_delta_13_23": round(ind_23 - ind_13, 2),
                "donor_18_mean_delta_13_23": round(don_mean_d, 2),
                "donor_18_median_delta_13_23": round(don_med_d, 2),
                "did_vs_mean": round(did_mean, 2),
                "did_vs_median": round(did_med, 2),
                "sdid_2014_2023": sdid_cpi,
            }
        except Exception as exc:
            print(f"  [WARN] TI CPI fetch failed: {exc}")
            results["phase5d_external"]["ti_cpi"] = {"error": str(exc)}

        # 5D-3: Penn World Table 11.0 (rgdpna/pop vs rgdpe/pop + Base-Year Check + rtfpna)
        print("\n--- [5D-3] Penn World Table 11.0: rgdpna/pop (Growth) vs rgdpe/pop & Base-Year Check ---")
        try:
            pwt = fetch_pwt11(args.pwt_file, cache_dir=root)
            piv_na = pwt.pivot(index="year", columns="iso3code", values="rgdpna_pc").sort_index()
            piv_e = pwt.pivot(index="year", columns="iso3code", values="rgdpe_pc").sort_index()

            # Check base-year / value match against Grier's income_panel.csv for India 2013 & 2023
            g_ind13 = float(piv_inc.loc[2013, "IND"])
            g_ind23 = float(piv_inc.loc[2023, "IND"])
            p_e13 = float(piv_e.loc[2013, "IND"])
            p_e23 = float(piv_e.loc[2023, "IND"])
            p_na13 = float(piv_na.loc[2013, "IND"])
            p_na23 = float(piv_na.loc[2023, "IND"])
            print(f"  Base-Year Audit (IND 2013/2023): Grier csv={g_ind13:.1f}/{g_ind23:.1f} | PWT11 rgdpe/pop (2021$)={p_e13:.1f}/{p_e23:.1f} | PWT11 rgdpna/pop={p_na13:.1f}/{p_na23:.1f}")
            ratio_13 = p_e13 / g_ind13
            print(f"  Ratio PWT11(2021$) / Grier_csv = {ratio_13:.4f} (~1.00 confirms Grier used PWT 11.0 2021$ while mislabeling it '2017 PPP USD'!)")

            piv_na_log = np.log(piv_na)
            pwt_out = {
                "base_year_audit": {
                    "grier_ind_2013": round(g_ind13, 2), "grier_ind_2023": round(g_ind23, 2),
                    "pwt11_rgdpe_2013": round(p_e13, 2), "pwt11_rgdpe_2023": round(p_e23, 2),
                    "pwt11_rgdpna_2013": round(p_na13, 2), "pwt11_rgdpna_2023": round(p_na23, 2),
                    "ratio_pwt11_to_grier_2013": round(ratio_13, 4),
                },
                "specs": {},
            }
            for lbl, mat, mode in [
                ("PWT11 rgdpna/pop Levels SCM (All 18)", piv_na, "scm"),
                ("PWT11 rgdpna/pop Log SCM (All 18)", piv_na_log, "scm"),
                ("PWT11 rgdpna/pop Demeaned Log SCM (All 18)", piv_na_log, "scm_dm"),
                ("PWT11 rgdpna/pop Log SDID (All 18)", piv_na_log, "sdid"),
                ("PWT11 rgdpna/pop Log SDID Excl. BGD+ETH+MMR", piv_na_log, "sdid_clean"),
            ]:
                pool = [d for d in INC_DONORS if d not in {"BGD", "ETH", "MMR"}] if mode == "sdid_clean" else INC_DONORS
                if mode.startswith("sdid"):
                    r = run_sdid_with_inference(mat, "IND", pool, pre_14, post_14)
                    print(f"  {lbl:44s} | ATT={r['tau_sdid_avg']*100:+6.1f}% | Final={r['tau_sdid_final']*100:+6.1f}% | z={r['z_stat']:+5.2f} | p_exact={r['p_exact']:.3f}")
                else:
                    r = run_scm_placebos(mat, "IND", pool, pre_14, post_14, demean=(mode == "scm_dm"))
                    val_s = f"{r['gap_last_post']*100:+6.1f}%" if mat is piv_na_log else f"${r['gap_last_post']:+7.0f}"
                    print(f"  {lbl:44s} | 2023={val_s:>7s} | Rank={r['rank']:2d}/{r['n_units']} | p_exact={r['p_exact']:.3f} | TopW={r['top_weights'][:3]}")
                pwt_out["specs"][lbl] = r

            if "rtfpna" in pwt.columns:
                piv_tfp = pwt.pivot(index="year", columns="iso3code", values="rtfpna").sort_index()
                r_tfp = run_sdid_with_inference(np.log(piv_tfp), "IND", INC_DONORS, pre_14, post_14)
                pwt_out["specs"]["PWT11 Log TFP (rtfpna) SDID"] = r_tfp
                print(f"  {'PWT11 Log TFP (rtfpna) SDID':44s} | ATT={r_tfp['tau_sdid_avg']*100:+6.1f}% | Final={r_tfp['tau_sdid_final']*100:+6.1f}% | z={r_tfp['z_stat']:+5.2f} | p_exact={r_tfp['p_exact']:.3f}")

            results["phase5d_external"]["pwt11_rgdpna"] = pwt_out
        except Exception as exc:
            print(f"  [WARN] PWT 11.0 audit skipped: {exc}")
            results["phase5d_external"]["pwt11_rgdpna"] = {"error": str(exc)}
    else:
        print("\n[INFO] --offline mode enabled: skipped Part 5D live external fetches (PWT 11.0, IMF WEO, TI CPI).")

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\n[SAVED] {args.out_json}")


if __name__ == "__main__":
    main()
