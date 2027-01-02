# Core Econometric Tables — Forensic Re-Audit of Grier & Grier (2026)

All numbers below are verified directly against `outputs/grier_audit_phases1_3_results.json`, `outputs/grier_audit_phase4_external_results.json`, `outputs/grier_audit_phase4b_local_wgi.json`, `outputs/grier_audit_phase5_results.json`, `outputs/grier_audit_phase5b_pwt11_referee_check.json`, `outputs/pwt11_19country_rgdpe_vs_rgdpna_decomposition.csv`, `outputs/grier_audit_wjp_rule_of_law.json`, and `outputs/grier_audit_phase6_extensions.json`.

## Table 1 — Temporal Decomposition of Grier & Grier's Headline PWT Income Gap (`−$1,095.49`)

| Decomposition Window | Gap / Change (USD) | Share of 2023 Gap | Interpretation |
| :--- | :---: | :---: | :--- |
| Pre-Modi Deficit (2013) | `−$197.52` | `18.0%` | Deficit already present before May 26, 2014 |
| Pre-COVID Divergence (2014–2019) | `−$449.29` | `41.0%` | Driven by ETH (`+15.6%`) & BGD (`+8.9%`) surges |
| Single-Year COVID-19 Step (2020) | `−$575.93` | `52.6%` | India `−3.99%` vs. Synthetic India `+3.49%` |
| Post-COVID Recovery (2021–2023) | `+$127.24` | `−11.6%` | India beat Synthetic India 3 straight years |
| **Pre-Modi (2013) + COVID (2020) Combined** | **`−$773.45`** | **`70.6%`** | Non-policy baseline + asymmetric lockdown |
| **Headline 2023 Gap (`IND − SYN`)** | **`−$1,095.49`** | **`100.0%`** | Main weights: `36.3% ETH, 31.3% BGD, 26.2% CHN` |

## Table 2 — Same-Dataset PWT 11.0 Reversal (`rgdpe/pop` vs. `rgdpna/pop`, `rtfpna` & SDID)

| PWT 11.0 Specification (`1984–2023`, `tr = 2014`) | Pre-RMSPE | Avg. Post / ATT | 2023 Gap | Rank (`N`) | `p_exact` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Grier Main SCM (`rgdpe/pop`, All 18) | `57.68` | `−$737` | `−$1,095` | `2 / 19` | `0.105` |
| Grier All-Lags SCM (`rgdpe/pop`, All 18) | `47.43` | `−$498` | `−$596` | `2 / 19` | `0.105` |
| PWT `rgdpe/pop` Levels SDID (All 18) | `92.98` | `+$426` (`z=+0.23`) | `+$970` | `15 / 19` | `0.789` |
| PWT `rgdpe/pop` Log SDID (All 18) | `0.0246` | `+2.1%` (`z=+0.15`) | `+6.7%` | `18 / 19` | `0.947` |
| **PWT `rgdpna/pop` Levels SCM (All 18)** | **`36.32`** | **`+$207`** | **`+$552`** | `3 / 19` | `0.158` |
| **PWT `rgdpna/pop` Log SCM (All 18)** | **`0.0122`** | **`+2.9%`** | **`+7.3%`** | `7 / 19` | `0.368` |
| **PWT `rgdpna/pop` Demeaned Log SCM (All 18)** | **`0.0119`** | **`+3.3%`** | **`+7.2%`** | `9 / 19` | `0.474` |
| **PWT `rgdpna/pop` Log SDID (All 18)** | `0.0151` | **`+7.5%`** (`z=+0.72`) | **`+13.6%`** | `12 / 19` | `0.632` |
| **PWT `rgdpna/pop` Log SDID (Excl. BGD/ETH/MMR)** | `0.0151` | **`+8.3%`** (`z=+0.83`) | **`+14.0%`** | `7 / 16` | `0.438` |
| **PWT `rtfpna` (TFP) Log SDID (`n = 12`)** | `0.0173` | **`+6.4%`** (`z=+0.86`) | **`+6.3%`** | `7 / 13` | `0.538` |

*Base-year checksum: `PWT 11.0 rgdpe/pop (2021 USD) / Grier CSV = 1.0000` (`5,473.42` in 2013; `8,723.44` in 2023).*

## Table 2B — Phase 5B Exact 10-Predictor Nested-V Reversal & Key Valuation Wedges (PWT 11.0)

| Nested-V 10-Predictor Specification (`1984–2023`) | Pre-RMSPE | 2013 Pre-Modi Gap | 2023 Headline Gap |
| :--- | :---: | :---: | :---: |
| Calibration on Grier's `rgdpe/pop` | `57.45` | `-$185` | `-$1,070` |
| **Exact Same 10 Predictors on `rgdpna/pop`** | **`40.74`** | **`-$17`** | **`+$431`** (`p_exact = 0.211`) |
| `rgdpna/pop` Log Nested-V (10 predictors) | `0.0137` | `-0.35%` | **`+5.89%`** (`p_exact = 0.474`) |
| `rgdpna/pop` Nested-V — Drop Pakistan (`PAK`) | `55.21` | `-$41` | **`+$816`** (`mean +$348`) |
| `rgdpna/pop` Nested-V — Drop Bangladesh (`BGD`) | `40.89` | `-$3` | **`+$641`** (`mean +$255`) |
| `rgdpna/pop` Nested-V — Drop China (`CHN`) | `40.07` | `+$10` | **`+$470`** (`mean +$187`) |
| `rgdpna/pop` Nested-V — Drop Ethiopia (`ETH`) | `44.34` | `-$81` | `-$25` (`+$57` net of 2013) |
| `rgdpna/pop` Regression-V (10 predictors) | `48.32` | `-$122` | `-$89` (`+$32` net; `p_exact = 0.211`) |
| `rgdpna/pop` Equal-V *(pre-fit failure)* | `364.17` | `-$1,112` | `-$2,424` *(9× worse pre-RMSPE)* |
| **2004 UPA In-Time Placebo (`rgdpna/pop`, 2004–2013)** | `40.62` | `-$8` (2003) | **`-$788`** (2013; **`rank 2/19`, `p_strict = 0.056`**) |

*Key weighted donors & India in `outputs/pwt11_19country_rgdpe_vs_rgdpna_decomposition.csv` (`2013–2023` growth wedge = `rgdpe% − rgdpna%`):*

| Country (`ISO3`) | Grier Main Donor Weight | 2013–2023 Wedge (`rgdpe% − rgdpna%`) |
| :---: | :---: | :---: |
| `ETH` | `36.3%` | `+60.3 pp` |
| `BGD` | `31.3%` | `+20.6 pp` |
| `KOR` | `0.6%` | `+5.0 pp` |
| `IND` | `0.0%` | `-0.4 pp` |
| `PAK` | `5.6%` | `-7.6 pp` |
| `CHN` | `26.2%` | `-9.2 pp` |

## Table 3 — World Bank WDI (2023 & 2025 Extended) Counterfactuals

| WDI Series & Specification | End Year | Avg. Post / ATT | Final Gap | Rank (`N`) | `p_exact` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `NY.GDP.PCAP.PP.KD` Log SCM (All 18) | `2023` | `+0.5%` | `+1.9%` | `8 / 19` | `0.421` |
| `NY.GDP.PCAP.PP.KD` Log SCM (All 18) | `2025` | `+1.2%` | **`+5.6%`** | `8 / 19` | `0.421` |
| `NY.GDP.PCAP.PP.KD` Demeaned Log SCM (All 18) | `2025` | `+3.2%` | **`+9.0%`** | `9 / 19` | `0.474` |
| `NY.GDP.PCAP.PP.KD` Log SDID (All 18) | `2025` | **`+10.6%`** (`z=+0.81`) | **`+23.1%`** | `9 / 19` | `0.474` |
| `NY.GDP.PCAP.PP.KD` Log SDID (Excl. BGD/ETH/MMR) | `2025` | **`+9.4%`** (`z=+0.85`) | **`+18.0%`** | `8 / 16` | `0.500` |
| `NY.GDP.PCAP.KD` (Const 2015 $) Demeaned Log (`n=17`) | `2023` | `+5.9%` | **`+8.8%`** | `6 / 18` | `0.333` |
| `NY.GDP.PCAP.KD` Symmetric COVID Pool (`n=11`) | `2023` | `+12.1%` | **`+30.4%`** | `3 / 12` | `0.250` |

*2013–2025 cumulative growth rank (WDI PPP 2021 $): India = `+81.5%` (**#4 of 19**), overtaking Bangladesh (`+79.9%`).*

## Table 4 — 2011–2013 Pre-Modi In-Time Placebo Sweep (100% Under UPA-II)

| Fake Treatment Year | Income Levels SCM (2013 Gap) | Income Log SDID (ATT) | V-Dem Polyarchy SCM (2013 Gap) |
| :---: | :---: | :---: | :---: |
| `2011` (`2011–2013`) | `−$293.2` (`Rank 4/19`, `p_strict=0.167`) | `+0.2%` (`p=1.000`) | `−0.055` (`Rank 2/19`, `p_strict=0.056`) |
| `2012` (`2012–2013`) | `−$244.8` (`Rank 3/19`, `p_strict=0.111`) | `+1.7%` (`p=0.842`) | **`−0.053` (`Rank 1/19`, `p_strict=0.000`)** |
| `2013` (`2013` only) | **`−$194.8` (`Rank 1/19`, `p_strict=0.000`)** | `−1.9%` (`p=0.789`) | **`−0.050` (`Rank 1/19`, `p_strict=0.000`)** |

## Table 5 — Cross-Index Governance Reversal (WGI 2024, WGI 2026 & TI CPI vs. Grier V-Dem)

| Dimension | WGI 2024 Demeaned (`p`) | WGI 2026 Demeaned (`p`) | 2023 Vintage Shift (`26−24`) | Grier V-Dem Proxy (Sign-Aligned*) |
| :--- | :---: | :---: | :---: | :---: |
| Gov. Effectiveness (`GE`) | `+0.509` (`0.333`) | **`+0.464`** (`0.053`) | `+0.033` (donors `+0.086`) | `−0.352` (`polyarchy`) |
| Regulatory Quality (`RQ`) | `+0.315` (`0.056`) | **`+0.240`** (`0.211`) | `+0.007` (donors `−0.005`) | `−0.118` (`eqprotec`) |
| Political Stability (`PV`) | `+0.450` (`0.167`) | **`+0.020`** (`0.632`) | **`−0.186`** (donors `−0.055`) | `−0.068` (`jucon`) |
| Rule of Law (`RL`) | `+0.241` (`0.778`) | `−0.071` (`0.684`) | **`−0.255`** (donors `−0.111`) | `−0.222` (`v2xcl_rol`) |
| Control of Corruption (`CC`) | `+0.235` (`0.111`) | `−0.096` (`0.684`) | `+0.031` (donors `+0.059`) | `−0.302`* (`−v2x_corr`) |
| Voice & Accountability (`VA`) | `−0.441` (`0.056`) | `−0.515` (`0.211`) | **`−0.189`** (donors `−0.098`) | `−0.387` (`freexp`) |
| **TI CPI (`0–100`, 2013→23)** | **India `36 → 39` (`+3.0`)** | **SDID ATT `+3.10` (`p=0.474`)** | DID `+2.78` mean / `+3.50` med | Contradicts V-Dem `+52%` |

## Table 6 — Anonymized Public & Referee Commentary Cross-Check (Grier & Grier, 2026)

Independent public threads raise several methodological objections that overlap with our audit, alongside imprecise details that require empirical reconciliation before citation.

| Claim / Objection | Audit Status | Verified Ground Truth (`data/income_panel.csv` & Audit Outputs) |
| :--- | :--- | :--- |
| **Pre-2014 divergence & 2014 break framing** | Confirmed (minor gap drift) | Main-model gap (`IND - SYN`) is already `-$9.54` (2011), `-$96.01` (2012), `-$197.52` (2013), and `-$402.24` (2014); a `2011: +6` recall is off by ~$15.5, but the pre-Modi drift holds. |
| **Pre-COVID growth gap is modest** | Partially confirmed | Over `2013-2019`, CAGR is `5.13%` (India) vs. `5.98%` (Synthetic India, `-0.85 pp`); the sharpest jump occurs during the 2020 COVID shock (`-$575.93`). |
| **Donor concentration & RMSPE fragility** | Confirmed | Top three donors (`ETH 36.3%`, `BGD 31.3%`, `CHN 26.2%`) supply `93.8%` of main weights; pre-treatment RMSPE and donor-exclusion effects bear on identification, not automatically a larger true penalty. |
| **Exact permutation floors (`p = 0.00` optics)** | Confirmed | Exact rank-based floor is `1/N`: `1/19 = 0.053` (18 donors), `1/15 = 0.067` (14 donors), `1/13 = 0.077` (12 donors). Software `0.00` output is a convention, not zero probability. |
| **Separate synthetics & V-Dem scale limits** | Confirmed | Each V-Dem indicator uses separately optimized weights; percentage-drop claims on latent interval indices omit coder-uncertainty propagation. |
| **Exact donor lists & approximate weights** | Imprecise (do not quote) | Social posts mix donor pools and approximate weights (`25%`/`28%`); cite `outputs/` and the replication files for exact sets. |
| **Governance category error / welfare vs. V-Dem** | Normative (keep empirical) | Delivery metrics (DBT, UPI, infrastructure) differ conceptually from liberal-democratic indices; anchor rebuttals on WGI, TI CPI, `rgdpna`, SDID, placebos, and explicit concessions. |

> **Rejoinder Draft:** Valid concerns about parliamentary committee referrals and press freedom don't require overclaiming a macroeconomic or governance "double fail" — especially when the underlying data points the other way on key checks: India's 2013-2023 gap was already opening before 2014 (from `-$9.54` in 2011 to `-$197.52` in 2013), switching to PWT 11.0's constant-price output-growth series `rgdpna/pop` flips the main nested-covariate specification to `+$431` (with `2013-2019` CAGRs of `5.13%` vs. `5.98%` for synthetic India), exact permutation floors (`1/N`, such as `1/19 = 0.053`) undercut `p = 0.00` rhetoric, and World Bank WGI plus Transparency International CPI (`36` to `39`) push back against a uniform corruption surge.

## Table 7 — WJP Rule of Law Index 2026 (Pool-Matched Governance Donors; `17/18` in WJP pre-2017–18)

> **Window & Vintage Caveat:** The WJP 2026 `Historical Data` workbook (`2026_wjp_rule_of_law_index_HISTORICAL_DATA_FILE.xlsx`, `17/18` governance donors matched; `BEN` absent prior to 2017–2018) spans `2014–2026` with `2015–2026` as the balanced comparison window here. Do **not** conflate these `2015–2026` deltas with `2013–2023` WGI/TI CPI checks or Grier & Grier's `1984–2023` panel; WJP 2026 also reflects a broad global rule-of-law recession (India overall score `0.48`, rank `88/143`).

| Metric | Donors | India 2015 | India 2026 | Δ India | 17-Donor Mean Δ | Diff-in-Diff |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 2.1 Executive Corruption (`f_2_1`) | 17/18 | 0.4095 | 0.4222 | +0.0126 | -0.0361 | +0.0487 |
| 1.3 Audit & Review (`f_1_3`) | 17/18 | 0.5072 | 0.5084 | +0.0012 | -0.0312 | +0.0324 |
| Factor 2: Absence of Corruption (`f_2`) | 17/18 | 0.4056 | 0.4044 | -0.0012 | -0.0299 | +0.0287 |
| 2.2 Judicial Corruption (`f_2_2`) | 17/18 | 0.4587 | 0.4704 | +0.0117 | -0.0170 | +0.0287 |
| Factor 7: Civil Justice (`f_7`) | 17/18 | 0.4121 | 0.4163 | +0.0042 | -0.0243 | +0.0286 |
| Overall Rule of Law Score (`rol_score`) | 17/18 | 0.5142 | 0.4828 | -0.0314 | -0.0264 | -0.0050 |
| 7.3 Civil Justice Corruption (`f_7_3`) | 17/18 | 0.4680 | 0.4678 | -0.0002 | +0.0136 | -0.0138 |
| 7.4 Civil: No Gov. Influence (`f_7_4`) | 17/18 | 0.6262 | 0.5579 | -0.0683 | -0.0400 | -0.0283 |
| Factor 3: Open Government (`f_3`) | 17/18 | 0.6313 | 0.5798 | -0.0516 | -0.0208 | -0.0307 |
| 1.1 Legislative Checks (`f_1_1`) | 17/18 | 0.6950 | 0.6236 | -0.0714 | -0.0268 | -0.0446 |
| Factor 1: Gov. Constraints (`f_1`) | 17/18 | 0.6175 | 0.5385 | -0.0791 | -0.0338 | -0.0453 |
| 8.6 Criminal: No Gov. Influence (`f_8_6`) | 17/18 | 0.6243 | 0.5160 | -0.1083 | -0.0596 | -0.0487 |
| Factor 4: Fundamental Rights (`f_4`) | 17/18 | 0.5424 | 0.4433 | -0.0991 | -0.0474 | -0.0517 |
| Factor 8: Criminal Justice (`f_8`) | 17/18 | 0.4880 | 0.3879 | -0.1001 | -0.0384 | -0.0616 |
| 8.5 Criminal System Corruption (`f_8_5`) | 17/18 | 0.5619 | 0.4552 | -0.1066 | -0.0276 | -0.0791 |
| 1.2 Judicial Checks (`f_1_2`) | 17/18 | 0.7029 | 0.5840 | -0.1189 | -0.0235 | -0.0954 |

## Table 8 — Phase 6 WJP Window/LOO Sensitivity & PWT 11.0 Wedge Diagnostics

| Check / Window | Matched Donors | India Δ | Donor Mean Δ | Diff-in-Diff | Abs-Delta Rank (`1/N` Floor) | LOO 2015–2026 DiD Range (17 Active Donors) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| WJP `rol_score` (`2014–2026`) | 17/18 | +0.0057 | -0.0119 | +0.0177 | 16/18 (0.0556) | — |
| WJP `rol_score` (`2015–2026`) | 17/18 | -0.0314 | -0.0264 | -0.0050 | 8/18 (0.0556) | -0.0090 (drop MEX) to -0.0020 (drop MYS) |
| WJP `rol_score` (`2021–2026`) | 18/18 | -0.0162 | -0.0070 | -0.0092 | 8/19 (0.0526) | — |
| WJP `f_2` (`2014–2026`) | 17/18 | +0.0185 | -0.0307 | +0.0492 | 16/18 (0.0556) | — |
| WJP `f_2` (`2015–2026`) | 17/18 | -0.0012 | -0.0299 | +0.0287 | 18/18 (0.0556) | +0.0247 (drop THA) to +0.0339 (drop IDN) |
| WJP `f_2` (`2021–2026`) | 18/18 | +0.0003 | -0.0055 | +0.0059 | 19/19 (0.0526) | — |

*PWT 11.0 19-country wedge (`2013–2023`, `n = 19`, `trade_detail` rows = `209`): mean `+7.22 pp`, median `+1.39 pp`, range `-10.71` to `+60.27 pp`; correlations with wedge: `tot_plx_plm_chg_13_23_pct` (`0.411`), `pl_gdpo_chg_13_23_pct` (`0.246`), `pl_c_chg_13_23_pct` (`0.173`), `pl_i_chg_13_23_pct` (`0.155`).*
