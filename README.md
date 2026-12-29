# Grier & Grier (2026) Forensic Methodological Re-Audit: India's Growth & Governance (1984–2025)

[![License: CC BY-SA 4.0](https://img.shields.io/badge/License-CC%20BY--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/4.0/)
[![ISSN](https://img.shields.io/badge/ISSN-3056--6541-blue.svg)](https://mutursprache.de)
[![Status](https://img.shields.io/badge/Audit-Phases%201--5%20Verified-00539B.svg)](#headline-findings)

Open-science replication repository for the independent forensic methodological re-audit of **Grier & Grier (2026)**, *"Populism in Power: Governance and Income in Modi's India"* (formerly *"Promises, Promises"*, SSRN 7248338).

Companion to the [V-Dem Forensic Methodological Audit Trilogy](https://github.com/ruralhuman/vdem-v16-audit-india) and the [WGI 2026 Sovereign Audit](https://github.com/ruralhuman/wgi-sovereign-audit).

> **Epistemic Boundary & Scientific Integrity Note:** This audit finds **no evidence of data fabrication or fraud** in Grier & Grier (2026). Their primary `rgdpe/pop` series matches official Penn World Table 11.0 to four decimal places, and their Stata logs reproduce their reported tables. Our critique is strictly methodological, econometric, and cross-index: we show that their headline "double fail" narrative reverses once PWT's own prescribed growth variable (`rgdpna/pop`), modern two-way estimators (Ferman–Pinto demeaned SCM; Arkhangelsky et al. SDID), external benchmarks (World Bank WDI, World Bank WGI, Transparency International CPI), and 2024–2025 outturns are tested. We explicitly concede genuine post-2014 declines in Lok Sabha committee referrals and Voice/Expression indicators.

---

## Plain-English Reader Guide & Core Tables

* **For General Readers & Journalists:** [`docs/PLAIN_ENGLISH_EXPLAINER.md`](./docs/PLAIN_ENGLISH_EXPLAINER.md) — Metaphor-driven walkthrough of all four audit figures with editorial illustrations and a one-glance cheat sheet.
* **For Econometricians & Referees:** [`docs/AUDIT_SUMMARY_TABLES.md`](./docs/AUDIT_SUMMARY_TABLES.md) — Complete verified Tables 1–6 across Phases 1–5.
* **Developer Runbook:** [`REPLICATION.md`](./REPLICATION.md) — Step-by-step instructions to reproduce every JSON artifact and 300-DPI figure locally.

---

## Headline Findings

| # | Audit Dimension | Grier & Grier (2026) Headline Claim | Verified Re-Audit Finding (Phases 1–5) |
| :-: | :--- | :--- | :--- |
| **1** | **Wrong PWT 11.0 Variable & Misstated Currency** | `−$1,095` main / `−$593` all-lags gap using `rgdpe/pop` (labeled "2017 PPP USD") | `PWT 11.0 (2021 USD) / Grier CSV = 1.0000` (currency mislabeled as 2017). Switching strictly to Groningen's prescribed growth variable **`rgdpna/pop`** inside the *same* PWT 11.0 file flips Levels SCM to **`+$552`** (cutting pre-RMSPE **23%–37%** to `36.3`), Log SCM to **`+7.3%`**, Log SDID to **`+7.5%` ATT (`+13.6%` in 2023)**, and TFP (`rtfpna`) SDID to **`+6.4%` ATT**. |
| **2** | **Pre-Modi Baseline & Asymmetric 2020 COVID Shock** | Decade-long economic underperformance starting Day 1 (`−$402` in 2014) | Even on Grier's `rgdpe/pop`, **70.6%** of the `−$1,095.49` gap comes from a pre-Modi 2013 deficit (`−$197.52`, `18.0%`) + single-year 2020 COVID lockdown asymmetry (`−$575.93`, `52.6%`), while **India outperformed Synthetic India in 2021, 2022 & 2023 (`+$127.24`)**. |
| **3** | **Estimator Reversal (SDID / Demeaned) & Pre-Modi Placebo Failure** | Negative income gap is robust (`p = 0.06`) | **Arkhangelsky et al. (2021, *AER*) SDID** flips *all five* PWT `rgdpe/pop` specs positive (**`+$426` levels ATT / `+$970` in 2023**; **`+2.1%` to `+7.1%` log**). **Ferman–Pinto (2021)** demeaned log SCM flips positive (**`+3.3%`**). Grier's un-demeaned SCM fails **2012–2013 in-time placebos strictly pre-Modi** (`Fake T = 2013`: `−$194.8`, `Rank 1/19`, `p_strict = 0.000`). |
| **4** | **World Bank WDI & the 2024–2025 Endpoint Trap** | Panel ends in 2023 (`−11%` gap) | On World Bank WDI (`NY.GDP.PCAP.PP.KD`), India ranks **#5/19 (`+59.9%`)** through 2023 and **#4/19 (`+81.5%`)** through 2025—**overtaking Bangladesh (`+79.9%`)**. Extending 2023 → 2025 widens India's Log SCM lead **`2.9×`** (`+1.9% → +5.6%`), Demeaned Log SCM to **`+9.0%`**, and Log SDID to **`+10.6%` ATT (`+23.1%` in 2025)**. |
| **5** | **Exact Permutation Inference & Triple-Index Governance Reversal** | 9 of 10 V-Dem indicators significantly worse (`p = 0.00`); corruption `+52%` | Under exact Phipson & Smyth (2010) inference (`p = rank / 19`), the floor is **`0.0526`**—**zero** outcomes reach `p < 0.05`. On Grier's exact 18-donor pool, **World Bank WGI** reverses state capacity (`GE +0.46`, `RQ +0.24`, `PV +0.02` in WGI 2026; 5/6 positive in WGI 2024), and **TI CPI** rises **`36 → 39`** (`SDID ATT = +3.10`, `p = 0.474`). Dropping crisis-era Greece flips V-Dem Judicial Constraints positive (`+0.034`). |
| **6** | **Descriptive Measurement Breaks & Fair Concessions** | Section 4A confirms institutional decline across 5 indicators | **Fair concession:** PRS committee referrals (`60%/71% → 28%/16%`) and Voice/Expression declines are genuine. **Measurement breaks:** `22.7%` (`−5,933`) of FCRA's decline occurred on one statutory lapse day (`Jan 1, 2022`) under UPA-era FCRA 2010; Section 69A mixes *orders* (2013) with *URLs/accounts* (2014–23); Hate Crime Watch truncates in Dec 2018. |

---

## Visual Gallery (300-DPI Audit Figures)

### Figure 1 — Anatomy of the `−$1,095` Income Shortfall (2011–2023 Waterfall & YoY Growth)
![Figure 1 — Income Waterfall 2011-2023](./figures/fig_grier_income_waterfall_2011_2023.png)

### Figure 2 — Income Counterfactual Refutation: PWT 11.0 vs. World Bank WDI (2023)
![Figure 2 — PWT vs WDI Income Refutation](./figures/fig_grier_income_pwt_vs_wdi.png)

### Figure 3 — Cross-Index Governance Reversal: World Bank WGI (2024 & 2026) vs. Grier V-Dem
![Figure 3 — WGI vs V-Dem Governance Reversal](./figures/fig_grier_wgi_vs_vdem_reversal.png)

### Figure 4 — Phase 5 Reversal: PWT 11.0 `rgdpna` vs. `rgdpe`, TFP (`rtfpna`), SDID & the 2025 Endpoint Trap
![Figure 4 — Phase 5 Reversal](./figures/fig_grier_phase5_rgdpna_sdid_weo2025.png)

---

## Quick Start

```bash
git clone https://github.com/ruralhuman/grier-2026-india-audit.git
cd grier-2026-india-audit
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Point --grier-repo to Grier & Grier's replication folder (contains data/income_panel.csv & data/governance_panel.csv)
python3 scripts/grier_audit_phases1_3.py --repo-dir /path/to/modi-promises-replication --out-json outputs/grier_audit_phases1_3_results.json
python3 scripts/grier_audit_phase4_external.py --out-json outputs/grier_audit_phase4_external_results.json
python3 scripts/grier_audit_phase4b_local_wgi.py --grier-dir /path/to/modi-promises-replication --wgi-archive /path/to/wgi/archive --out-json outputs/grier_audit_phase4b_local_wgi.json
python3 scripts/grier_audit_phase5_sdid_external.py --repo-dir /path/to/modi-promises-replication --out-json outputs/grier_audit_phase5_results.json

# Regenerate all 4 publication figures (PNG + SVG)
python3 scripts/plot_grier_income_waterfall.py --income-csv /path/to/modi-promises-replication/data/income_panel.csv --out-dir figures
python3 scripts/plot_grier_wgi_vs_vdem_reversal.py --wgi-json outputs/grier_audit_phase4b_local_wgi.json --p13-json outputs/grier_audit_phases1_3_results.json --wdi-json outputs/grier_audit_phase4_external_results.json --out-dir figures
python3 scripts/plot_grier_phase5_reversal.py --phase5-json outputs/grier_audit_phase5_results.json --p13-json outputs/grier_audit_phases1_3_results.json --out-dir figures
```

---

## Repository Structure

```text
grier-2026-india-audit/
├── README.md                                       # Project overview, findings & Visual Gallery
├── LICENSE                                         # CC BY-SA 4.0 license & data attributions
├── CITATION.cff                                    # Machine-readable citation manifest
├── REPLICATION.md                                  # Sequential Phases 1–5 replication runbook
├── SHA256SUMS.txt                                  # Tracked-artifact SHA-256 checksum manifest
├── requirements.txt                                # Python dependencies
├── .gitignore                                      # Excludes .venv/, raw third-party .dta/.xlsx archives
├── docs/
│   ├── PLAIN_ENGLISH_EXPLAINER.md                  # Non-expert visual explainer with metaphors
│   └── AUDIT_SUMMARY_TABLES.md                     # Core econometric tables (Tables 1–6)
├── scripts/
│   ├── grier_audit_phases1_3.py                    # Phases 1–3: Income decomposition, stress tests, V-Dem & Section 4A
│   ├── grier_audit_phase4_external.py              # Phase 4A: World Bank WDI real GDP (PPP & const USD)
│   ├── grier_audit_phase4b_local_wgi.py            # Phase 4B: Local WGI 2024 & WGI 2026 cross-index & vintage audit
│   ├── grier_audit_phase5_sdid_external.py         # Phase 5: SDID, 2011–13 placebos, No-Greece, PWT 11.0 rgdpna/rtfpna, WDI 2025, TI CPI
│   ├── plot_grier_income_waterfall.py              # Figure 1 generator (PNG + SVG)
│   ├── plot_grier_wgi_vs_vdem_reversal.py          # Figures 2 & 3 generator (PNG + SVG)
│   └── plot_grier_phase5_reversal.py               # Figure 4 generator (PNG + SVG)
├── outputs/
│   ├── grier_audit_phases1_3_results.json
│   ├── grier_audit_phase4_external_results.json
│   ├── grier_audit_phase4b_local_wgi.json
│   └── grier_audit_phase5_results.json
└── figures/
    ├── fig_grier_income_waterfall_2011_2023.{png,svg}
    ├── fig_grier_income_pwt_vs_wdi.{png,svg}
    ├── fig_grier_wgi_vs_vdem_reversal.{png,svg}
    ├── fig_grier_phase5_rgdpna_sdid_weo2025.{png,svg}
    └── illustrations/
        ├── 00_patchwork_body_double.jpg
        ├── 01_unfair_relay_race.jpg
        ├── 02_warped_scale_loaded_dice.jpg
        ├── 03_red_lens_vs_inspection_team.jpg
        └── 04_speedometer_and_frozen_clock.jpg
```

---

## AI Transparency & Citation

This audit pipeline, econometric checks, visual explainers, and figures were directed, executed locally against official primary archives, and verified by **Ajay Kumar** (*mutursprache*, ISSN 3056-6541) with analytical and coding assistance from **Google Gemini** (December 2026).

```bibtex
@report{Kumar2026GrierReAudit,
  author      = {Kumar, Ajay},
  title       = {Beyond Level-Anchored Synthetics and Uncalibrated Expert Silos:
                 A Forensic Methodological Re-Audit of Grier \& Grier (2026)
                 on India's Growth and Governance (1984--2025)},
  type        = {Open-Science Forensic Re-Audit},
  institution = {mutursprache},
  issn        = {3056-6541},
  date        = {2026-12-29},
  url         = {https://github.com/ruralhuman/grier-2026-india-audit},
  note        = {Licensed under CC BY-SA 4.0}
}
```
