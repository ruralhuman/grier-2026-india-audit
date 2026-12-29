# Core Econometric Tables — Forensic Re-Audit of Grier & Grier (2026)

All numbers below are verified directly against `outputs/grier_audit_phases1_3_results.json`, `outputs/grier_audit_phase4_external_results.json`, `outputs/grier_audit_phase4b_local_wgi.json`, and `outputs/grier_audit_phase5_results.json`.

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
