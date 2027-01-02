# Beyond Level-Anchored Synthetics and Uncalibrated Expert Silos: A Forensic Methodological Re-Audit of Grier & Grier (2026) on India's Growth and Governance (1984–2025)

**Decomposing Penn World Table 11.0 Valuation Wedges (`rgdpe` vs. `rgdpna`), Exact 10-Predictor Nested-V Sensitivity, Two-Way Synthetic Difference-in-Differences (SDID), Exact Permutation Floors, Pre-Modi In-Time Placebos, and Quadruple-Index Governance Triangulation (V-Dem, WGI 2024/2026, TI CPI, and WJP 2026)**

By **Ajay Kumar** · Independent Researcher, Münster, Germany · `mutursprache.de` (ISSN 3056-6541) · January 2, 2027 · Version 1.2.1 (Phases 1–6 + Pool-Matched WJP 2026 Verified) · CC BY-SA 4.0

| Audit Metadata | Details |
| :--- | :--- |
| **Author & Series** | Ajay Kumar (Independent Researcher, Münster, Germany; *mutursprache*, ISSN 3056-6541); companion to the Open-Science V-Dem Audit Trilogy (Kumar, 2026a–c) and the WGI 2026 Sovereign Audit (Kumar, 2026d) |
| **Release Version & Date** | Version 1.2.1 (Phases 1–6 + Pool-Matched WJP 2026 Edition) · January 2, 2027 |
| **Paper DOI (Zenodo PDF)** | [10.5281/zenodo.25906015](https://doi.org/10.5281/zenodo.25906015) |
| **Archive DOI (Replication Code)** | [10.5281/zenodo.25905938](https://doi.org/10.5281/zenodo.25905938) |
| **Audited Specification** | Grier, K., & Grier, R. (2026), *"Populism in Power: Governance and Income in Modi's India"* (formerly *"Promises, Promises"*, SSRN 7248338; October 2026 rule-based 18-donor income & governance panels and Section 07 *The Wire* exchange) |
| **Primary Archives** | Grier & Grier (2026) replication package (`income_panel.csv`, `governance_panel.csv`, `descriptive_figures_A11_A12.csv`, `paths_india_synthetic.csv`); Penn World Table 11.0 (Oct 2025, DOI `10.34894/fabvlr`, `pwt110.xlsx`, `pwt110_trade_detail.dta`); World Bank WDI (`NY.GDP.PCAP.PP.KD`, `NY.GDP.PCAP.KD`, through 2025); World Bank WGI 2024 (`wgidataset.dta`) & WGI 2026 (`wgidataset_with_sourcedata-2026.dta`); Transparency International CPI (2013–2023); World Justice Project (WJP) Rule of Law Index 2026 Historical Data (2014–2026, `17/18` governance donors matched pre-2017–18; `BEN` enters post-2017–18) |
| **Analytical Scope** | Temporal gap decomposition, PWT 11.0 currency & variable audit, exact 10-predictor nested-V & LOO checks, 19-country valuation wedge & terms-of-trade attribution, Ferman–Pinto demeaned SCM, Arkhangelsky et al. SDID, exact $1/N$ permutation inference, 2004 & 2011–2013 in-time placebos, quadruple-index governance triangulation, and Section 4A measurement-break forensics |
| **Replication Repository** | `https://github.com/ruralhuman/grier-2026-india-audit` (`v1.2.1`; 15 open Python scripts under `scripts/`, 8 verified JSON/CSV outputs under `outputs/`, 7 vector/raster publication figures + 8 editorial illustrations (`00`–`07`) + 4 cross-study plates under `figures/`, cryptographic `SHA256SUMS.txt`) |
| **Companion Essay** | [https://mutursprache.de/2026/grier-2026-india-audit-double-fail-illusion/](https://mutursprache.de/2026/grier-2026-india-audit-double-fail-illusion/) |
| **Open License** | Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0) |

> **Methodological Transparency & AI Assistance Disclaimer:** This counter-paper—including local Python ingestion of Grier & Grier's (2026) replication files, Penn World Table 11.0, World Bank WDI/WGI archives, Transparency International CPI, and the WJP 2026 Historical Data workbook, econometric re-estimation (nested-V SCM, Ferman–Pinto demeaned SCM, Arkhangelsky et al. SDID, exact permutation sweeps), publication figure generation, and manuscript drafting—was directed, executed locally against official primary archives, and verified by Ajay Kumar with analytical and coding assistance from Google Gemini (December 2026). Every number, donor weight, pre-RMSPE, $p$-value, and figure is directly reproducible from public primary files using `scripts/` and verified via `SHA256SUMS.txt`.

> **Epistemic Boundary & Scientific Integrity Notice:** This audit finds **no evidence of data fabrication or fraud** in Grier & Grier (2026). Their primary `rgdpe/pop` series matches official Penn World Table 11.0 to four decimal places ($\text{ratio} = 1.0000$), and their Stata logs reproduce their reported tables. Our critique is strictly methodological, econometric, and cross-index. We explicitly concede genuine post-2014 declines in Lok Sabha committee referrals, Voice and Expression indicators, and WJP 2026 criminal-justice and judicial-checks sub-factors.

---

## Abstract

Grier & Grier (2026) apply Synthetic Control Methods (SCM) to rule-based 18-country donor pools (1984–2023) and conclude that India under Prime Minister Narendra Modi suffered a "double fail": a per-capita income shortfall of $-\$1,095$ by 2023 (mislabeled as "2017 international dollars") and an across-the-board institutional collapse—including a $+52\%$ surge in political corruption—measured exclusively via Varieties of Democracy (V-Dem). Auditing their October 2026 18-donor replication package across six empirical phases against Penn World Table (PWT) 11.0, World Bank WDI (through 2025), World Bank WGI (2024 and 2026 vintages), Transparency International CPI, and the World Justice Project (WJP) Rule of Law Index 2026 challenges the robustness of both halves of the "double fail" thesis.

First, even on Grier & Grier's own `rgdpe/pop` series, $70.6\%$ ($-\$773.45$) of the $-\$1,095.49$ gap stems from a pre-Modi 2013 deficit ($-\$197.52$, $18.0\%$) plus a single asymmetric 2020 COVID-19 lockdown step ($-\$575.93$, $52.6\%$), while India outperformed Synthetic India in 2021, 2022, and 2023 ($+\$127.24$). Second, Grier & Grier use PWT's expenditure-PPP level variable (`rgdpe`, denominated in Constant 2021 USD, not 2017 USD) rather than Groningen's constant national-accounts output-growth variable (`rgdpna`). Switching strictly to `rgdpna/pop` inside the exact same PWT 11.0 file flips all-lags levels SCM to $+\$552$ (cutting pre-RMSPE $23\%$–$37\%$ to $36.32$) and flips Grier & Grier's exact 10-predictor nested-V specification from $-\$1,070$ ($\text{RMSPE} = 57.45$) to $+\$431$ ($\text{RMSPE} = 40.74$, $p_{\text{exact}} = 0.211$), with log nested-V at $+5.89\%$ ($p_{\text{exact}} = 0.474$). Decomposing all 19 countries shows why: `rgdpe` inflated 2013–2023 growth relative to `rgdpna` by $+60.3\text{ pp}$ in Ethiopia ($36.3\%$ donor weight) and $+20.6\text{ pp}$ in Bangladesh ($31.3\%$ weight), while leaving India nearly unchanged ($-0.4\text{ pp}$); across the 19-country pool, this valuation wedge correlates at $r = 0.411$ with terms-of-trade shifts (`pl_x/pl_m`). Third, modern two-way estimators—Ferman–Pinto demeaned SCM ($+3.3\%$) and Arkhangelsky et al. (2021) Synthetic Difference-in-Differences (SDID)—flip all five `rgdpe/pop` specifications positive ($+\$426$ ATT; $+\$970$ in 2023), place PWT Total Factor Productivity (`rtfpna`) at $+6.4\%$ ATT, and extend India's World Bank WDI lead through 2025 to $+81.5\%$ cumulative growth (rank #4 of 19, overtaking Bangladesh at $+79.9\%$; SDID ATT $+10.6\%$, $+23.1\%$ in 2025). Fourth, exact permutation inference ($p_{\text{exact}} = \text{rank}/N$) sets a mathematical floor of $1/19 = 0.0526$—meaning zero outcomes reach $p < 0.05$—while Grier & Grier's nested-V SCM fails pre-Modi in-time placebos in 2012–2013 (`Fake T = 2013`: $-\$194.8$, rank $1/19$) and triggers an identical rank $2/19$ false alarm ($-\$788$, $p_{\text{strict}} = 0.056$) on the 2004–2013 UPA decade. Fifth, triangulating governance across three external benchmarks on the matched governance donor pool (BEN missing in WJP before 2017–2018) reveals a split screen rather than a uniform collapse: World Bank WGI reverses state capacity (Government Effectiveness $+0.464$, Regulatory Quality $+0.240$, Political Stability $+0.020$ in WGI 2026; 5 of 6 positive in WGI 2024), TI CPI rises from $36$ to $39$ ($\text{SDID ATT} = +3.10$, $p = 0.474$), and WJP 2026 (`2015–2026`, `17/18` governance donors matched; `BEN` absent pre-2017–18) shows a structural split screen—India outperforms on Executive Corruption ($+0.0487$ DiD), Audit & Review ($+0.0324$), Absence of Corruption ($+0.0287$, positive across all 17 active leave-one-out exclusions: $+0.0247$ to $+0.0339$), Judicial Corruption ($+0.0287$), and Civil Justice ($+0.0286$), while Overall Rule of Law is slightly negative ($-0.0050$ DiD; $+0.0177$ over `2014–2026`) and India trails on Judicial Checks ($-0.0954$), Criminal System Corruption ($-0.0791$), Criminal Justice ($-0.0616$), and Fundamental Rights ($-0.0517$).

---

## 1. Introduction: Epistemic Boundaries, the October 2026 Revision, and the "Double Fail" Thesis

In comparative political economy, Synthetic Control Methods (SCM; Abadie & Gardeazabal, 2003; Abadie, Diamond, & Hainmueller, 2010, 2015) have become the standard empirical tool for evaluating macroeconomic and institutional shifts under single-country leadership transitions. Yet SCM estimates are notoriously sensitive to four upstream design choices: (i) the measurement concept of the outcome variable, (ii) level-anchored versus demeaned or two-way matching across heterogeneous growth regimes, (iii) asymmetric post-treatment shocks concentrated in heavily weighted donors, and (iv) reliance on a single expert-coded governance index without cross-index triangulation.

Grier & Grier (2026), *"Populism in Power: Governance and Income in Modi's India"* (SSRN 7248338), apply SCM to India following Narendra Modi's May 26, 2014 inauguration and advance a sweeping "double fail" verdict: that India suffered both a $-\$1,095$ per-capita income shortfall by 2023 and a broad institutional deterioration across nine of ten V-Dem governance indicators—including a $+52\%$ surge in political corruption—concluding on their companion site that *"bure din aa gaye: the bad days have come."* In Section 07 of their companion site (*"The response"*), Grier & Grier document an August 25–26, 2026 exchange in *The Wire* with a Senior Advisor at India's Ministry of Information & Broadcasting, dismissing that critique as aimed at their earlier August draft's hand-chosen pools of 14 and 12 donors while defending their current October 2026 specification built on rule-based pools of 18 donors.

This counter-paper audits **exclusively the October 2026 18-donor specification** using Grier & Grier's own replication package and six official primary archives. To establish a rigorous, non-polemical baseline, we state our epistemic boundary upfront:

1. **No Fabrication or Fraud:** Grier & Grier's primary `rgdpe/pop` series matches official Penn World Table 11.0 to four decimal places ($\text{ratio} = 1.0000$), and their Stata logs reproduce their reported tables. Every critique in this paper is strictly methodological, econometric, and cross-index.
2. **Explicit Empirical Concessions:** Rejecting an overclaimed macroeconomic and governance "double fail" does not deny genuine institutional concerns. Across our audit, we explicitly confirm post-2014 declines in Lok Sabha bills referred to parliamentary committees ($60\%$–$71\%$ down to $16\%$–$28\%$), declines in Voice & Accountability / Freedom of Expression indicators (V-Dem and WGI 2026 `VA = -0.515`, though statistically insignificant at $p_{\text{exact}} = 0.211$), and relative declines on WJP 2026 criminal-justice ($-0.0616$ DiD) and judicial-checks ($-0.0954$ DiD) sub-factors.

Table 1.1 summarizes the six verified methodological flaws uncovered across Phases 1–6 of this re-audit.

### Table 1.1 — Master Inventory of Six Verified Methodological Flaws in Grier & Grier (2026)

| # | Methodological Flaw | Audit Layer | Verified Quantitative Evidence | Substantive Consequence |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **PWT 11.0 Concept Sensitivity (`rgdpe` vs. `rgdpna`) & Currency Mislabel** | PWT 11.0 (`1984–2023`, 18 donors) | `rgdpe/pop` is Constant 2021 USD ($\text{ratio} = 1.0000$), mislabeled as "2017 PPP USD." Swapping from `rgdpe/pop` to constant-price output-growth `rgdpna/pop` flips all-lags SCM to $+\$552$ ($\text{RMSPE} = 36.32$) and exact 10-predictor nested-V from $-\$1,070$ to $+\$431$ ($\text{RMSPE} = 40.74$). | Expenditure-PPP valuation wedges in ETH ($+60.3\text{ pp}$) and BGD ($+20.6\text{ pp}$) manufactured the negative income gap. |
| **2** | **Pre-Modi Drift & 2020 COVID Asymmetry** | `income_panel.csv` (`2011–2023`) | $70.6\%$ ($-\$773.45$) of the $-\$1,095.49$ gap comes from pre-Modi 2013 ($-\$197.52$, $18.0\%$) + single-year 2020 COVID ($-\$575.93$, $52.6\%$); India beat Synthetic India in 2021–2023 ($+\$127.24$). | Headline decade-loss framing conflates late-UPA slowdown and asymmetric lockdown timing with post-2014 policy. |
| **3** | **Estimator Reversal & Endpoint Trap** | SDID, Ferman–Pinto, WDI (`2013–2025`) | SDID flips all five `rgdpe/pop` specs positive ($+\$426$ ATT / $+\$970$ in 2023); `rtfpna` TFP SDID $= +6.4\%$ ATT. On WDI through 2025, India hits $+81.5\%$ (#4/19), overtaking BGD ($+79.9\%$); SDID ATT $= +10.6\%$ ($+23.1\%$ in 2025). | Stopping at 2023 under level-anchored SCM captures maximum post-COVID drag just before India overtakes Bangladesh. |
| **4** | **Exact Permutation Floors & Pre-Modi Placebos** | Exact $1/N$ inference & 2004 / 2011–13 placebos | With $N = 19$, exact $p$-value floor is $1/19 = 0.0526$ (zero outcomes reach $p < 0.05$). Un-demeaned SCM fails 2013 placebo ($-\$194.8$, rank $1/19$) and triggers rank $2/19$ ($-\$788$, $p_{\text{strict}} = 0.056$) on the **2004–2013 UPA decade**. | Software $p = 0.00$ optics overstate precision; the estimator rings the same crisis alarm ten years before Modi took office. |
| **5** | **Quadruple-Index Governance Split Screen** | V-Dem vs. WGI 2024/2026, TI CPI, WJP 2026 | WGI reverses state capacity (`GE +0.464`, `RQ +0.240`, `PV +0.020`; 5/6 positive in WGI 2024); TI CPI rises $36 \to 39$ ($\text{SDID ATT} = +3.10$); WJP 2026 (`17/18` donors; `BEN` absent pre-2017–18) shows $+0.0487$ Exec. Corruption & $+0.0324$ Audit vs. $-0.0954$ Judicial Checks & $-0.0616$ Criminal Justice (Overall RoL $-0.0050$); dropping Greece flips V-Dem `jucon` to $+0.034$. | Single-index V-Dem reliance hides institutional divergence between rising administrative/audit capacity and lagging criminal justice/expression. |
| **6** | **Section 4A Measurement Breaks** | `descriptive_figures_A11_A12.csv` | $22.7\%$ ($-5,933$) of FCRA's decline occurred on one statutory lapse day (Jan 1, 2022) under UPA-era FCRA 2010; Section 69A mixes *orders* (2013) with *URLs/accounts* (2014–23); Hate Crime Watch truncates in Dec 2018. | Administrative series discontinuities are presented as continuous regime deterioration without unit-break adjustments. |

---

## 2. Income Counterfactuals: Valuation Wedges, Temporal Decomposition, and Exact Covariate Reversal

### 2.1 Base-Year Currency Audit (`rgdpe/pop`)

Grier & Grier (2026) and their companion website report India's income shortfall in *"2017 international dollars per person"* while citing Penn World Table 11.0. Direct programmatic verification against Groningen's official PWT 11.0 release (published October 7, 2025; Feenstra, Inklaar, & Timmer, 2015, *AER*; DOI `10.34894/fabvlr`) shows that PWT 11.0 is denominated in **Constant 2021 US dollars**, and the ratio of official PWT 11.0 `rgdpe/pop` (2021 USD) to Grier & Grier's `income_panel.csv` is identically $1.0000$ across the panel (India $= \$5,473.42$ in 2013 and $\$8,723.44$ in 2023). While a base-year label error does not alter percentage gaps, it motivates a closer concept-sensitivity audit of PWT 11.0's GDP measures.

### 2.2 Temporal Decomposition of the $-\$1,095.49$ Headline Shortfall

Grier & Grier contend on their companion site that *"the income gap was already there before Covid."* Exact year-by-year reconstruction from `data/income_panel.csv` (using their main weights: $36.3\%$ Ethiopia, $31.3\%$ Bangladesh, $26.2\%$ China, $5.6\%$ Pakistan, $0.6\%$ South Korea—93.8% concentrated in three donors) reveals a far more specific anatomy (Table 2.1 and Figure 1).

#### Table 2.1 — Temporal Decomposition of Grier & Grier's Headline PWT Income Gap ($-\$1,095.49$)

| Decomposition Window | Gap / Change (2021 USD) | Share of 2023 Gap | Empirical Interpretation |
| :--- | :---: | :---: | :--- |
| Pre-Modi Deficit (2013) | $-\$197.52$ | $18.0\%$ | Deficit already open before May 26, 2014 ($-\$9.54$ in 2011; $-\$96.01$ in 2012) |
| Pre-COVID Divergence (2014–2019) | $-\$449.29$ | $41.0\%$ | India CAGR $5.13\%$ vs. Synthetic $5.98\%$ ($-0.85\text{ pp}$); driven by ETH ($+15.6\%$) & BGD ($+8.9\%$) 2014 surges |
| Single-Year COVID-19 Step (2020) | $-\$575.93$ | $52.6\%$ | India $-3.99\%$ lockdown vs. Synthetic $+3.49\%$ (ETH $+5.35\%$, BGD $+6.96\%$, CHN $+2.20\%$) |
| Post-COVID Recovery (2021–2023) | $+\$127.24$ | $-11.6\%$ | India outperformed Synthetic India three consecutive years (2021, 2022, 2023) |
| **Pre-Modi (2013) + COVID (2020) Combined** | **$-\$773.45$** | **$70.6\%$** | Non-policy inherited baseline plus single-year asymmetric lockdown shock |
| **Headline 2023 Gap ($\text{IND} - \text{SYN}$)** | **$-\$1,095.49$** | **$100.0\%$** | Main weights: $36.3\%$ ETH, $31.3\%$ BGD, $26.2\%$ CHN ($93.8\%$ top-3 share) |

![Figure 1 — Anatomy of the -$1,095 Income Shortfall (2011–2023)](../figures/fig_grier_income_waterfall_2011_2023.png)
*Figure 1 — Exact year-by-year reconstruction from Grier & Grier's `data/income_panel.csv` showing the pre-Modi 2013 inherited deficit ($18.0\%$), the single-year 2020 COVID-19 asymmetry ($52.6\%$), and India's three-year post-COVID outperformance ($+\$127.24$).*

Two empirical facts stand out. First, **70.6%** of the headline 2023 shortfall ($-\$773.45$ of $-\$1,095.49$) is accounted for by the pre-Modi 2013 baseline deficit ($-\$197.52$) and the single-year 2020 COVID-19 shock ($-\$575.93$), during which India imposed one of the strictest lockdowns globally ($-3.99\%$) while all three dominant synthetic donors reported positive growth. Second, in 2014 itself, India's YoY growth actually accelerated from $+1.72\%$ to $+2.91\%$; the apparent $-\$205$ first-year widening occurred solely because Ethiopia ($+15.6\%$) and Bangladesh ($+8.9\%$) posted extreme official surges—and two subsequent government-appointed audits in Bangladesh concluded that its 2014–2019 GDP series was systematically overstated.

### 2.3 Same-Dataset PWT 11.0 Reversal (`rgdpe/pop` vs. `rgdpna/pop`) and Exact 10-Predictor Nested-V Check

The decisive measure-sensitivity check lies inside PWT 11.0 itself. Per Feenstra, Inklaar, & Timmer (2015, *AER*, p. 3151) and PWT 11.0 guidance, `cgdpe` targets single-year cross-sections, `rgdpe` targets living standards across countries and over time, and `rgdpna` tracks constant-price output growth; swapping `rgdpe` to `rgdpna` is therefore a concept-sensitivity check rather than a coding error.

Swapping strictly from `rgdpe/pop` to `rgdpna/pop` inside the **exact same PWT 11.0 file and 18-donor pool** overturns Grier & Grier's economic result across both all-lags SCM and Grier & Grier's exact 10-predictor nested-V specification (6 outcome lags: 1986, 1991, 1996, 2001, 2006, 2011; plus 4 macro covariates: `csh_g`, `hc`, `csh_x`, `csh_i`) (Tables 2.2 and 2.3; Figures 4, 5, and 7).

#### Table 2.2 — Same-Dataset PWT 11.0 Reversal (`rgdpe/pop` vs. `rgdpna/pop`, `rtfpna` & SDID, 1984–2023)

| PWT 11.0 Specification (`1984–2023`, $T_0 = 2014$) | Pre-RMSPE | Avg. Post / ATT | 2023 Gap | Rank ($N$) | $p_{\text{exact}}$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Grier Main SCM (`rgdpe/pop`, All 18) | $57.68$ | $-\$737$ | $-\$1,095$ | $2 / 19$ | $0.105$ |
| Grier All-Lags SCM (`rgdpe/pop`, All 18) | $47.43$ | $-\$498$ | $-\$596$ | $2 / 19$ | $0.105$ |
| PWT `rgdpe/pop` Levels SDID (All 18) | $92.98$ | $+\$426$ ($z = +0.23$) | $+\$970$ | $15 / 19$ | $0.789$ |
| PWT `rgdpe/pop` Log SDID (All 18) | $0.0246$ | $+2.1\%$ ($z = +0.15$) | $+6.7\%$ | $18 / 19$ | $0.947$ |
| **PWT `rgdpna/pop` Levels SCM (All 18)** | **$36.32$** | **$+\$207$** | **$+\$552$** | $3 / 19$ | $0.158$ |
| **PWT `rgdpna/pop` Log SCM (All 18)** | **$0.0122$** | **$+2.9\%$** | **$+7.3\%$** | $7 / 19$ | $0.368$ |
| **PWT `rgdpna/pop` Demeaned Log SCM (All 18)** | **$0.0119$** | **$+3.3\%$** | **$+7.2\%$** | $9 / 19$ | $0.474$ |
| **PWT `rgdpna/pop` Log SDID (All 18)** | $0.0151$ | **$+7.5\%$** ($z = +0.72$) | **$+13.6\%$** | $12 / 19$ | $0.632$ |
| **PWT `rgdpna/pop` Log SDID (Excl. BGD/ETH/MMR)** | $0.0151$ | **$+8.3\%$** ($z = +0.83$) | **$+14.0\%$** | $7 / 16$ | $0.438$ |
| **PWT `rtfpna` (TFP) Log SDID ($n = 12$)** | $0.0173$ | **$+6.4\%$** ($z = +0.86$) | **$+6.3\%$** | $7 / 13$ | $0.538$ |

#### Table 2.3 — Phase 5B Exact 10-Predictor Nested-V Reversal, LOO Sensitivity & 2004 UPA Placebo (PWT 11.0)

| 10-Predictor Specification (`1984–2023`) | Pre-RMSPE | Last Pre Gap | Final Gap | Notes / Inference |
| :--- | :---: | :---: | :---: | :--- |
| Calibration on Grier's `rgdpe/pop` (Nested-V) | $57.45$ | $-\$185$ (2013) | $-\$1,070$ | Rank $2/19$, $p_{\text{strict}} = 0.056$, $p_{\text{exact}} = 0.105$; macro V-wt $= 0.05\%$ |
| **Exact 10 Predictors on `rgdpna/pop` (Nested-V)** | **$40.74$** | **$-\$17$** (2013) | **$+\$431$** | Mean post $+\$155$; rank $4/19$, $p_{\text{exact}} = 0.211$; macro V-wt $= 0.09\%$ |
| `rgdpna/pop` Log Nested-V (10 predictors) | $0.0137$ | $-0.35\%$ (2013) | **$+5.89\%$** | Mean post $+2.11\%$; rank $9/19$, $p_{\text{exact}} = 0.474$ |
| `rgdpna/pop` Nested-V — Drop Pakistan (`PAK`) | $55.21$ | $-\$41$ (2013) | **$+\$816$** | Mean post $+\$348$ |
| `rgdpna/pop` Nested-V — Drop Bangladesh (`BGD`) | $40.89$ | $-\$3$ (2013) | **$+\$641$** | Mean post $+\$255$ |
| `rgdpna/pop` Nested-V — Drop China (`CHN`) | $40.07$ | $+\$10$ (2013) | **$+\$470$** | Mean post $+\$187$; Vietnam enters at $22.0\%$ weight |
| `rgdpna/pop` Nested-V — Drop Ethiopia (`ETH`) | $44.34$ | $-\$81$ (2013) | $-\$25$ | $+\$57$ net post-2014 gain above 2013 offset |
| `rgdpna/pop` Regression-V (10 predictors) | $48.32$ | $-\$122$ (2013) | $-\$89$ | $+\$32$ net post-2014 gain; $p_{\text{exact}} = 0.211$ |
| `rgdpna/pop` Equal-V *(pre-fit failure)* | $364.17$ | $-\$1,112$ (2013) | $-\$2,424$ | $9\times$ worse pre-RMSPE; invalid counterfactual |
| **2004 UPA In-Time Placebo (`rgdpna/pop`, 2004–2013)** | $40.62$ | $-\$8$ (2003) | **$-\$788$** (2013) | **Rank $2/19$, $p_{\text{strict}} = 0.056$, $p_{\text{exact}} = 0.105$** (identical to Modi headline) |

![Figure 5 — Phase 5B Covariate Reversal & 19-Country Valuation Wedge](../figures/fig_grier_phase5b_covariate_and_wedge.png)
*Figure 5 — Exact 10-predictor nested-V gap paths on `rgdpe/pop` ($-\$1,070$) versus `rgdpna/pop` ($+\$431$) alongside the 19-country 2013–2023 valuation wedge (`rgdpe% − rgdpna%`).*

Two findings from Phase 5B and Phase 6 merit emphasis for referees:
1. **Nested-V Assigns $<0.1\%$ Weight to the Four Macro Covariates:** In Grier & Grier's own nested optimizer, the combined V-weight on `csh_g`, `hc`, `csh_x`, and `csh_i` is $0.0005$ ($0.05\%$) on `rgdpe/pop` and $0.0009$ ($0.09\%$) on `rgdpna/pop`. Over $99.9\%$ of V-weight rests on the six GDP lags—preempting any objection that all-lags specifications omit influential macroeconomic covariates.
2. **The 19-Country Valuation Prism:** Across all 19 countries (`2013–2023`, `209` country-year rows in `pwt110_trade_detail.dta`), the `rgdpe% − rgdpna%` growth wedge averages $+7.22\text{ pp}$ (median $+1.39\text{ pp}$, range $-10.71\text{ pp}$ to $+60.27\text{ pp}$) and correlates positively with terms-of-trade shifts (`tot_plx_plm_chg_13_23_pct`: $r = 0.411$) and PPP output price-level shifts (`pl_gdpo`: $r = 0.246$). Ethiopia ($+60.27\text{ pp}$ wedge, $36.3\%$ donor weight) and Bangladesh ($+20.63\text{ pp}$, $31.3\%$ weight) receive massive expenditure-PPP inflation while India's wedge is near zero ($-0.42\text{ pp}$). Removing this valuation distortion moves India from **#6** ($+59.4\%$) on `rgdpe` to **#4** ($+59.8\%$) on `rgdpna`, tied with Ethiopia's real national-accounts growth ($+59.8\%$).

### 2.4 World Bank WDI & the 2024–2025 Endpoint Trap

Stopping the panel in 2023 catches India shortly after its 2020 lockdown and immediately before Bangladesh's 2024–2025 slowdown. On World Bank WDI (`NY.GDP.PCAP.PP.KD`, Constant 2021 PPP USD), India grows $+59.9\%$ over 2013–2023 (rank #5 of 19) and $+81.5\%$ over 2013–2025 (rank #4 of 19), **overtaking Bangladesh ($+79.9\%$)** (Table 2.4; Figures 2 and 4).

#### Table 2.4 — World Bank WDI Counterfactuals (2023 Baseline & 2025 Extended, 18-Donor Pool)

| WDI Series & Specification | End Year | Avg. Post / ATT | Final Gap | Rank ($N$) | $p_{\text{exact}}$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `NY.GDP.PCAP.PP.KD` Log SCM (All 18) | 2023 | $+0.5\%$ | $+1.9\%$ | $8 / 19$ | $0.421$ |
| `NY.GDP.PCAP.PP.KD` Log SCM (All 18) | 2025 | $+1.2\%$ | **$+5.6\%$** | $8 / 19$ | $0.421$ |
| `NY.GDP.PCAP.PP.KD` Demeaned Log SCM (All 18) | 2025 | $+3.2\%$ | **$+9.0\%$** | $9 / 19$ | $0.474$ |
| `NY.GDP.PCAP.PP.KD` Log SDID (All 18) | 2025 | **$+10.6\%$** ($z = +0.81$) | **$+23.1\%$** | $9 / 19$ | $0.474$ |
| `NY.GDP.PCAP.PP.KD` Log SDID (Excl. BGD/ETH/MMR) | 2025 | **$+9.4\%$** ($z = +0.85$) | **$+18.0\%$** | $8 / 16$ | $0.500$ |
| `NY.GDP.PCAP.KD` (Const 2015 USD) Demeaned Log ($n = 17$) | 2023 | $+5.9\%$ | **$+8.8\%$** | $6 / 18$ | $0.333$ |
| `NY.GDP.PCAP.KD` Symmetric COVID Pool ($n = 11$) | 2023 | $+12.1\%$ | **$+30.4\%$** | $3 / 12$ | $0.250$ |

![Figure 2 — Income Counterfactual Refutation: PWT 11.0 vs. World Bank WDI (2023)](../figures/fig_grier_income_pwt_vs_wdi.png)
*Figure 2 — Sign reversal across demeaned SCM, symmetric COVID donor pools, and World Bank WDI benchmarks, paired with exact permutation $p$-values.*

![Figure 4 — Phase 5 Reversal: PWT 11.0 rgdpna vs. rgdpe, TFP (rtfpna), SDID & the 2025 Endpoint Trap](../figures/fig_grier_phase5_rgdpna_sdid_weo2025.png)
*Figure 4 — Same-dataset PWT 11.0 `rgdpna/pop` and `rtfpna` reversal, Arkhangelsky et al. (2021) SDID, and the 2024–2025 World Bank WDI extension.*

---

## 3. Estimator Sensitivity, Exact Permutation Inference, and Pre-Modi Placebos

### 3.1 Exact Permutation Inference ($p_{\text{exact}} = \text{rank}/N$)

Grier & Grier report $p = 0.00$ across nine of ten V-Dem governance outcomes by computing strict permutation shares excluding the treated unit ($\#\{\text{placebo} > \text{treated}\}/J$). As Phipson & Smyth (2010) demonstrate, valid exact permutation inference includes the treated unit in both numerator and denominator:

$$p_{\text{exact}} = \frac{1 + \sum_{j=1}^{J} \mathbb{I}(T_j \ge T_0)}{J + 1} = \frac{\text{rank}}{N}.$$

With $J = 18$ donors ($N = 19$ units), the minimum attainable exact $p$-value—even for rank $1/19$—is $1/19 = 0.0526$. **Zero** income or governance outcomes in Grier & Grier (2026) reach exact $p < 0.05$.

### 3.2 Two-Way Estimators: Ferman–Pinto Demeaned SCM & Arkhangelsky et al. SDID

Level-anchored SCM forces a convex combination of poor Ethiopia and richer China to match India's pre-2014 dollar level, conflating level interpolation with growth-trajectory matching. Applying Ferman & Pinto's (2021) demeaned SCM flips `rgdpe/pop` log gaps positive ($+3.3\%$, $p_{\text{exact}} = 0.579$). Applying Arkhangelsky et al.'s (2021, *AER*) Synthetic Difference-in-Differences (SDID)—which combines unit weights $\omega$ with time weights $\lambda$ and unit/time fixed effects—flips **all five** PWT `rgdpe/pop` specifications positive ($+\$426$ levels ATT / $+\$970$ in 2023; $+2.1\%$ to $+7.1\%$ log) and yields $+7.5\%$ ATT ($+13.6\%$ in 2023) on `rgdpna/pop` plus $+6.4\%$ ATT on Total Factor Productivity (`rtfpna`).

### 3.3 Pre-Modi In-Time Placebo Failures (2004 and 2011–2013)

A valid synthetic-control specification must remain quiet when tested on pre-treatment placebo dates. Grier & Grier's un-demeaned SCM fails both short-horizon (2011–2013) and full-decade (2004–2013) pre-Modi placebos (Table 3.1 and Figure 7):

#### Table 3.1 — Pre-Modi In-Time Placebo Sweep (100% Under UPA-I & UPA-II)

| Placebo Treatment Year | Income Levels SCM (End Gap) | Income Log SDID (ATT) | V-Dem Polyarchy SCM (2013 Gap) |
| :---: | :---: | :---: | :---: |
| `2011` (`2011–2013`) | $-\$293.2$ (Rank $4/19$, $p_{\text{strict}} = 0.167$) | $+0.2\%$ ($p = 1.000$) | $-0.055$ (Rank $2/19$, $p_{\text{strict}} = 0.056$) |
| `2012` (`2012–2013`) | $-\$244.8$ (Rank $3/19$, $p_{\text{strict}} = 0.111$) | $+1.7\%$ ($p = 0.842$) | **$-0.053$ (Rank $1/19$, $p_{\text{strict}} = 0.000$)** |
| `2013` (`2013` only) | **$-\$194.8$ (Rank $1/19$, $p_{\text{strict}} = 0.000$)** | $-1.9\%$ ($p = 0.789$) | **$-0.050$ (Rank $1/19$, $p_{\text{strict}} = 0.000$)** |
| **`2004` (`2004–2013`, `rgdpna` Nested-V)** | **$-\$787.9$ (Rank $2/19$, $p_{\text{strict}} = 0.056$)** | — | *Identical rank & $p$ to Grier Modi headline* |

![Figure 7 — PWT 11.0 Valuation Prism & Phase 5B LOO / 2004 Placebo Stress Test](../figures/fig_grier_phase5b_6_prism_and_placebo.png)
*Figure 7 — Panel A maps the 19-country `rgdpna` vs. `rgdpe` valuation prism ($r = 0.411$ with terms of trade). Panel B displays Phase 5B LOO checks alongside the 2004 UPA false-alarm placebo ($-\$788$, rank $2/19$, $p_{\text{strict}} = 0.056$).*

---

## 4. Quadruple-Index Governance Audit: V-Dem vs. WGI, TI CPI, and WJP 2026

### 4.1 V-Dem Donor Concentration and the Greece Distortion

Grier & Grier's governance conclusions rely exclusively on V-Dem expert-coded indices, optimizing separate donor weights for each indicator. In key judicial and rule-of-law synthetics, Eurozone-crisis **Greece** absorbs $74\%$–$90\%$ of total donor weight after temporarily qualifying under their pre-2014 cutoff. Dropping Greece alone flips V-Dem **Judicial Constraints** (`v2x_jucon`) from negative ($-0.069$) to **positive ($+0.034$)**. Similarly, $65.6\%$ of the 2023 V-Dem corruption gap ($+0.1985$ of $+0.3025$) reflects the total non-Indian-change residual (the 2013 baseline offset plus all 18 donors' synthetic drift), rather than **Malaysia** and **Benin** alone—though Malaysia ($w = 0.2759$) and Benin ($w = 0.1622$) still account for a major share ($40.8\%$ of the 2023 gap; $44.1\%$ reduction in the leave-out SCM).

### 4.2 World Bank WGI (2024 & 2026) and Transparency International CPI

Evaluating Grier & Grier's exact 18-donor governance pool on World Bank **Worldwide Governance Indicators (WGI)** and **Transparency International's Corruption Perceptions Index (CPI)** overturns the uniform-collapse narrative (Table 4.1 and Figure 3):

* **State Capacity Reverses Positive:** Under WGI 2026 demeaned SCM, India strongly outperforms Synthetic India on **Government Effectiveness ($+0.464$, $p = 0.053$)** and **Regulatory Quality ($+0.240$, $p = 0.211$)**, and remains positive on **Political Stability ($+0.020$, $p = 0.632$)**. Under legacy WGI 2024, India is positive on **5 of 6** dimensions (`GE +0.509`, `RQ +0.315`, `PV +0.450`, `RL +0.241`, `CC +0.235`).
* **Retroactive Vintage Revision Shock:** Between WGI 2024 and WGI 2026, the World Bank's methodological overhaul retroactively revised India's *already-completed* 2023 **Rule of Law** score by $-0.255$ SD (more than double the 18-donor median revision of $-0.111$), **Voice & Accountability** by $-0.189$ (vs. $-0.098$), and **Political Stability** by $-0.186$ (vs. $-0.055$) (see Kumar, 2026d).
* **TI CPI Contradicts the $+52\%$ Corruption Surge:** On Transparency International's CPI (0–100 scale), India's score *improved* from **$36$ in 2013 to $39$ in 2023** ($\text{SDID ATT} = +3.10$, $p = 0.474$; DiD $+2.78$ mean / $+3.50$ median).

#### Table 4.1 — Cross-Index Governance Reversal (WGI 2024, WGI 2026 & TI CPI vs. Grier V-Dem)

| Governance Dimension | WGI 2024 Demeaned ($p$) | WGI 2026 Demeaned ($p$) | 2023 Vintage Shift (`26−24`) | Grier V-Dem Proxy (Sign-Aligned*) |
| :--- | :---: | :---: | :---: | :---: |
| Gov. Effectiveness (`GE`) | $+0.509$ ($0.333$) | **$+0.464$** ($0.053$) | $+0.033$ (donors $+0.086$) | $-0.352$ (`polyarchy`) |
| Regulatory Quality (`RQ`) | $+0.315$ ($0.056$) | **$+0.240$** ($0.211$) | $+0.007$ (donors $-0.005$) | $-0.118$ (`eqprotec`) |
| Political Stability (`PV`) | $+0.450$ ($0.167$) | **$+0.020$** ($0.632$) | **$-0.186$** (donors $-0.055$) | $-0.068$ (`jucon`) |
| Rule of Law (`RL`) | $+0.241$ ($0.778$) | $-0.071$ ($0.684$) | **$-0.255$** (donors $-0.111$) | $-0.222$ (`v2xcl_rol`) |
| Control of Corruption (`CC`) | $+0.235$ ($0.111$) | $-0.096$ ($0.684$) | $+0.031$ (donors $+0.059$) | $-0.302$* (`-v2x_corr`) |
| Voice & Accountability (`VA`) | $-0.441$ ($0.056$) | $-0.515$ ($0.211$) | **$-0.189$** (donors $-0.098$) | $-0.387$ (`freexp`) |
| **TI CPI (`0–100`, 2013→2023)** | **India $36 \to 39$ ($+3.0$)** | **SDID ATT $+3.10$ ($p = 0.474$)** | DiD $+2.78$ mean / $+3.50$ med | Contradicts V-Dem $+52\%$ |

![Figure 3 — Cross-Index Governance Reversal: World Bank WGI vs. Grier V-Dem (2023)](../figures/fig_grier_wgi_vs_vdem_reversal.png)
*Figure 3 — World Bank WGI (2024 & 2026) vs. Grier & Grier V-Dem counterfactuals on the exact 18-donor governance pool, plus the retroactive 2023 vintage revision shock.*

### 4.3 WJP Rule of Law Index 2026 & Phase 6 Multi-Window / Leave-One-Out Robustness

To test whether India's institutional record is a uniform collapse or a structural split screen, we audited the **World Justice Project (WJP) Rule of Law Index 2026** (`2026_wjp_rule_of_law_index_HISTORICAL_DATA_FILE.xlsx`) across Grier & Grier's exact 18-country governance donor pool (`governance_panel.csv`). Because **Benin (`BEN`)** is absent from WJP prior to 2017–2018, the matched donor pool contains **$n = 17/18$ donors** for `2014–2026` and `2015–2026` (and all $n = 18/18$ donors for `2021–2026`).

> **Window, Vintage & Pool-Alignment Caveat:** The WJP 2026 balanced comparison window spans **`2015–2026`** (with `2014–2026` and `2021–2026` sensitivity windows in Phase 6). It must not be conflated with `2013–2023` WGI/TI CPI checks or Grier & Grier's `1984–2023` panel. WJP 2026 also documents a broad global rule-of-law recession (India overall score $0.48$, rank $88/143$). Aligning `GOV_DONORS_18` to `governance_panel.csv` in `v1.2.1` shifts overall Rule of Law DiD (`2015–2026`) from `+0.0082` to `−0.0050` while preserving the **5-up / 11-down split-screen** pattern across the 16 tracked metrics.

#### Table 4.2 — WJP Rule of Law Index 2026 (Pool-Matched Split Screen, 2015–2026, `17/18` Donors) & Phase 6 Robustness

| WJP Metric (`17/18` Donors Matched; `BEN` absent pre-2017–18) | India 2015 | India 2026 | $\Delta$ India | 17-Donor Mean $\Delta$ | Diff-in-Diff |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **2.1 Executive Corruption (`f_2_1`)** | $0.4095$ | $0.4222$ | $+0.0126$ | $-0.0361$ | **$+0.0487$** |
| **1.3 Audit & Review (`f_1_3`)** | $0.5072$ | $0.5084$ | $+0.0012$ | $-0.0312$ | **$+0.0324$** |
| **Factor 2: Absence of Corruption (`f_2`)** | $0.4056$ | $0.4044$ | $-0.0012$ | $-0.0299$ | **$+0.0287$** |
| **2.2 Judicial Corruption (`f_2_2`)** | $0.4587$ | $0.4704$ | $+0.0117$ | $-0.0170$ | **$+0.0287$** |
| **Factor 7: Civil Justice (`f_7`)** | $0.4121$ | $0.4163$ | $+0.0042$ | $-0.0243$ | **$+0.0286$** |
| **Overall Rule of Law Score (`rol_score`)** | $0.5142$ | $0.4828$ | $-0.0314$ | $-0.0264$ | **$-0.0050$** |
| 7.3 Civil Justice Corruption (`f_7_3`) | $0.4680$ | $0.4678$ | $-0.0002$ | $+0.0136$ | $-0.0138$ |
| 7.4 Civil: No Gov. Influence (`f_7_4`) | $0.6262$ | $0.5579$ | $-0.0683$ | $-0.0400$ | $-0.0283$ |
| Factor 3: Open Government (`f_3`) | $0.6313$ | $0.5798$ | $-0.0516$ | $-0.0208$ | $-0.0307$ |
| 1.1 Legislative Checks (`f_1_1`) | $0.6950$ | $0.6236$ | $-0.0714$ | $-0.0268$ | $-0.0446$ |
| Factor 1: Gov. Constraints (`f_1`) | $0.6175$ | $0.5385$ | $-0.0791$ | $-0.0338$ | $-0.0453$ |
| 8.6 Criminal: No Gov. Influence (`f_8_6`) | $0.6243$ | $0.5160$ | $-0.1083$ | $-0.0596$ | $-0.0487$ |
| **Factor 4: Fundamental Rights (`f_4`)** | $0.5424$ | $0.4433$ | $-0.0991$ | $-0.0474$ | **$-0.0517$** |
| **Factor 8: Criminal Justice (`f_8`)** | $0.4880$ | $0.3879$ | $-0.1001$ | $-0.0384$ | **$-0.0616$** |
| **8.5 Criminal System Corruption (`f_8_5`)** | $0.5619$ | $0.4552$ | $-0.1066$ | $-0.0276$ | **$-0.0791$** |
| **1.2 Judicial Checks (`f_1_2`)** | $0.7029$ | $0.5840$ | $-0.1189$ | $-0.0235$ | **$-0.0954$** |

Phase 6 multi-window and leave-one-out checks separate aggregate sensitivity from sub-factor stability: on `rol_score`, `2014–2026` DiD is positive ($+0.0177$), whereas `2015–2026` ($-0.0050$; 17-donor LOO range `-0.0090 (drop MEX) to -0.0020 (drop MYS)`) and `2021–2026` ($-0.0092$, $n = 18$) are slightly negative. By contrast, **Factor 2: Absence of Corruption (`f_2`)** remains strictly positive across every window (`2014–2026`: $+0.0492$; `2015–2026`: $+0.0287$; `2021–2026`: $+0.0059$) and across all 17 active leave-one-out exclusions (`+0.0247 (drop THA) to +0.0339 (drop IDN)`) (Figure 6). Exact permutation floors are $1/18 = 0.0556$ for `2014–2026` and `2015–2026` ($N = 18$) and $1/19 = 0.0526$ for `2021–2026` ($N = 19$).

![Figure 6 — WJP Rule of Law Index 2026: Pool-Matched Split Screen & Phase 6 Robustness](../figures/fig_grier_wjp2026_18donor_did_and_loo.png)
*Figure 6 — WJP 2026 16-metric pool-matched difference-in-differences (`2015–2026`, `17/18` governance donors; `BEN` absent pre-2017–18) alongside Phase 6 multi-window and 17-donor leave-one-out stability.*

### 4.4 Section 4A Descriptive Measurement Breaks & Explicit Concessions

Auditing Grier & Grier's Section 4A descriptive indicators (`descriptive_figures_A11_A12.csv`) separates genuine institutional declines from administrative series breaks:

* **Explicit Concessions:** PRS Legislative Research data confirm a genuine decline in Lok Sabha bills referred to parliamentary committees ($60\%$–$71\%$ in the 14th–15th Lok Sabhas down to $28\%$ in the 16th and $16\%$ in the 17th). Both V-Dem and WGI Voice & Accountability (`-0.515`, $p = 0.211$) record declines in expression/media indicators.
* **Measurement Breaks:** (i) **$22.7\%$ ($-5,933$ registrations)** of the FCRA NGO cancellation series occurred on a single statutory lapse day (**January 1, 2022**) triggered by automated five-year renewal rules enacted under the **UPA-era FCRA 2010**; (ii) **Section 69A** blocking counts mix *blocking orders* in 2013 with individual *URLs/accounts* from 2014 onward; and (iii) **Hate Crime Watch** truncates abruptly in December 2018.

---

## 5. Plain-English Illustrated Guide for Non-Expert Readers

To make the econometric audit accessible to journalists, policymakers, students, and citizens without technical training, this section translates all **seven audit figures** into everyday visual analogies paired with our custom editorial illustrations (`figures/illustrations/00`–`07`).

### What Is a "Synthetic Control"? The Patchwork Body Double

![The Patchwork Body Double](../figures/illustrations/00_patchwork_body_double.jpg)

Economists do not have a time machine to watch a parallel universe where Narendra Modi never became Prime Minister in May 2014. Instead, Synthetic Control stitches together a **"Body Double" ("Synthetic India")** from a weighted cocktail of other countries whose numbers moved like India's before 2014, then compares real India against that Body Double after 2014. That method works only if the Body Double is built from comparable peers, starts at the same line, uses the right measuring gauge, and is checked against independent witnesses.

### 5.1 Figure 1 — The Unfair Relay Race

![The Unfair Relay Race](../figures/illustrations/01_unfair_relay_race.jpg)

Imagine a relay race where your runner is handed the baton in 2014 **already trailing** ($-\$197.52$, $18.0\%$ of the gap), gets hit halfway through by a **freak thunderstorm** strictly in their lane (India's $-3.99\%$ 2020 COVID lockdown while Ethiopia, Bangladesh, and China all grew positively, creating $-\$575.93$ or $52.6\%$ of the gap), and then **outsprints the ghost runner for the final three laps straight** ($+\$127.24$ across 2021–2023). Calling the finish-line distance a "ten-year collapse" hides that $70.6\%$ of the gap came from an inherited pre-Modi deficit plus one lockdown year.

### 5.2 Figure 2 — A Warped Scale and Loaded Dice

![A Warped Scale and Loaded Dice](../figures/illustrations/02_warped_scale_loaded_dice.jpg)

Blending rich China and poor Ethiopia so their average dollar *level* equals India's is like blending a 7-foot basketball player with a 5-foot gymnast to predict a 6-foot sprinter's speed. Switch to matching actual *growth rates* (Ferman–Pinto demeaned SCM) or official World Bank WDI data, and India's 2023 gap flips positive ($+3.3\%$ to $+30.4\%$). Meanwhile, with 19 countries total, even finishing #1 has an exact random chance of $1/19 = 5.3\%$ ($p = 0.053$)—meaning zero specs clear the $5\%$ significance bar.

### 5.3 Figure 3 — One Red Magnifying Glass vs. the Full Inspection Team

![One Red Magnifying Glass vs. the Full Inspection Team](../figures/illustrations/03_red_lens_vs_inspection_team.jpg)

Inspecting India's Parliament through one red-tinted magnifying glass (V-Dem alone, weighted $74\%$–$90\%$ on Eurozone-crisis Greece) produces an across-the-board fail. Bringing in the full inspection team—World Bank WGI and Transparency International CPI—shows state capacity (`GE +0.46`, `RQ +0.24`) and CPI ($36 \to 39$) moving the *opposite* way, even as Voice & Accountability and parliamentary committee referrals show genuine declines.

### 5.4 Figure 4 — The Speedometer vs. Price-Tag Gauge & Stopping the Clock Early

![The Speedometer vs Price-Tag Gauge and Frozen Clock](../figures/illustrations/04_speedometer_and_frozen_clock.jpg)

Inside Penn World Table 11.0, Grier & Grier read the wobbling price-tag dial (`rgdpe`) instead of the speedometer (`rgdpna`) right next to it—and froze the stopwatch in 2023, two laps before India ($+81.5\%$) overtook Bangladesh ($+79.9\%$) in 2025. Reading `rgdpna` inside the exact same PWT 11.0 file flips $-\$1,095$ to $+\$552$, puts Total Factor Productivity (`rtfpna`) at $+6.4\%$, and letting the clock run to 2025 pushes India's SDID lead to $+10.6\%$ ATT ($+23.1\%$ in 2025).

### 5.5 Figure 5 — The Valuation Funhouse Mirror

![The Valuation Funhouse Mirror](../figures/illustrations/05_valuation_funhouse_mirror.jpg)

Stand Grier & Grier's exact 10-predictor recipe in front of the expenditure-PPP funhouse mirror (`rgdpe`), and Ethiopia stretches upward by $+60.3\text{ pp}$ and Bangladesh by $+20.6\text{ pp}$. Move the exact same 10 predictors in front of the flat national-accounts mirror (`rgdpna`), and the 2023 gap flips from $-\$1,070$ to $+\$431$ with a $29\%$ tighter pre-2014 fit ($\text{RMSPE} = 40.74$ vs. $57.45$).

### 5.6 Figure 6 — The Split-Screen Courthouse

![The Split-Screen Courthouse](../figures/illustrations/06_split_screen_courthouse.jpg)

On WJP 2026 (`2015–2026`, `17/18` governance donors matched; `BEN` absent pre-2017–18), India's justice system is a two-wing courthouse: the civil-justice, executive-corruption, and audit wing is sunlit and outperforms peers ($+0.0487$ Exec. Corruption, $+0.0324$ Audit & Review, $+0.0287$ Absence/Judicial Corruption—supported by a 17-donor arch where removing any single donor keeps Absence of Corruption DiD strictly positive at $+0.0247$ to $+0.0339$—and $+0.0286$ Civil Justice), while Overall Rule of Law sits slightly negative ($-0.0050$ DiD; $+0.0177$ over `2014–2026`) and the criminal-justice and judicial-checks wing trails ($-0.0954$ Judicial Checks, $-0.0791$ Criminal Corruption, $-0.0616$ Criminal Justice).

### 5.7 Figure 7 — The Valuation Prism & The False-Alarm Bell

![The Valuation Prism and The False-Alarm Bell](../figures/illustrations/07_valuation_prism_and_false_alarm.jpg)

Shine real national-accounts growth (`rgdpna`) through the `rgdpe` valuation prism, and relative price shifts refract Ethiopia and Bangladesh far above the 45° parity line while India passes straight through ($-0.4\text{ pp}$), rising from #6 to #4 in real growth. Next door, test Grier & Grier's exact synthetic-control smoke alarm on the cold, unlit stove of the **2004–2013 UPA decade**—ten years before Modi took office—and the bell still screams at rank $2/19$ ($-\$788$, $p_{\text{strict}} = 0.056$).

### Table 5.1 — One-Glance Reader Cheat Sheet (Figures 1–7)

| Audit Figure | Everyday Metaphor | Grier & Grier Claim | Verified Audit Ground Truth |
| :--- | :--- | :--- | :--- |
| **Figure 1** | **The Unfair Relay Race** | $-\$1,095$ decade-long loss | $70.6\%$ is pre-Modi 2013 ($18.0\%$) + 2020 COVID ($52.6\%$); India beat Synthetic India in 2021–2023 ($+\$127$) |
| **Figure 2** | **Warped Scale & Loaded Dice** | Statistically proven lag | India ranks #5/19 ($+59.9\%$) on WDI; demeaned/COVID pools flip $+3.3\%$ to $+30.4\%$; zero specs hit $p_{\text{exact}} < 0.05$ |
| **Figure 3** | **Red Lens vs. Inspection Team** | Uniform collapse & $+52\%$ corruption | WGI `GE` ($+0.46$), `RQ` ($+0.24$), and TI CPI ($36 \to 39$) move opposite; Voice & committees genuinely declined |
| **Figure 4** | **Wrong Gauge & Frozen Clock** | PWT 11.0 proves lag | `rgdpna` flips $-\$1,095 \to +\$552$; TFP $+6.4\%$; extending to 2025 puts India #4/19 ($+81.5\%$), overtaking BGD ($+79.9\%$) |
| **Figure 5** | **Valuation Funhouse Mirror** | Exact 10-predictor lag ($-\$1,070$) | Exact 10 predictors on `rgdpna/pop` flip to $+\$431$ ($\text{RMSPE } 40.74$ vs. $57.45$); ETH/BGD wedges drive the gap |
| **Figure 6** | **Split-Screen Courthouse** | Uniform institutional collapse | WJP 2026 (`2015–2026`, `17/18` donors): Exec. Corr. $+0.0487$, Audit $+0.0324$, Civil $+0.0286$ vs. Jud. Checks $-0.0954$, Crim. $-0.0616$ (RoL $-0.0050$); `f_2` 17/17 LOO positive |
| **Figure 7** | **Valuation Prism & False Alarm** | Macro covariates & placebos hold | $>99.9\%$ nested-V weight sits on GDP lags; India jumps #6→#4 (`+59.8%`); 2004 UPA placebo rings rank $2/19$ ($-\$788$) |

---

## 6. Preemptive Counterargument Matrix, Constructive Standards & Conclusion

### Table 6.1 — Preemptive Counterargument Inoculation Matrix

| Likely Author / Referee Defense | Verified Empirical Rebuttal From This Audit |
| :--- | :--- |
| **1. "Our October 2026 paper uses rule-based 18-donor pools, not the August hand-picked pools."** | Every single test in this audit uses **exclusively** the October 2026 18-donor replication files (`income_panel.csv` and `governance_panel.csv`). All reversals hold on their exact 18-donor pools. |
| **2. "All-lags SCM drops our four macroeconomic covariates (`csh_g`, `hc`, `csh_x`, `csh_i`)."** | Phase 5B replicates their **exact 10-predictor nested-V specification** and proves two things: (a) their own nested optimizer assigns only $0.05\%$ combined V-weight to the four macro covariates, and (b) swapping to `rgdpna/pop` with all 10 predictors flips 2023 from $-\$1,070$ to $+\$431$ while cutting pre-RMSPE from $57.45$ to $40.74$. |
| **3. "The income gap was already opening before COVID-19."** | Confirmed transparently in Table 2.1—and it cuts against their thesis: $18.0\%$ ($-\$197.52$) opened *before Modi took office* in 2013, 2013–2019 CAGRs differed by just $-0.85\text{ pp}$ ($5.13\%$ vs. $5.98\%$), and $52.6\%$ occurred in 2020 alone before India beat Synthetic India three years straight (2021–2023). |
| **4. "Equal-V or dropping Ethiopia on `rgdpna` still yields negative point estimates."** | Reported candidly in Table 2.3: `equal_v` fails pre-fit by $9\times$ ($\text{RMSPE} = 364.17$, starting $-\$1,112$ below Synthetic India in 2013), while `drop_ETH` ($-\$25$) starts at $-\$81$ in 2013—a **$+\$57$ net post-2014 gain**. |
| **5. "V-Dem captures liberal-democratic erosion that administrative indicators miss."** | We explicitly concede declines in Voice/Expression and Lok Sabha committee referrals. The critique is that V-Dem alone cannot support a blanket "institutional collapse" or "$+52\%$ corruption surge" when WGI state capacity, TI CPI ($36 \to 39$), and WJP 2026 Audit/Executive Corruption/Civil Justice move in the opposite direction. |
| **6. "WJP 2026 shows India's overall score fell from $0.5142$ to $0.4828$."** | Confirmed openly in Table 4.2. Because WJP 2026 documents a global rule-of-law recession (17-donor mean $\Delta = -0.0264$ across Grier & Grier's matched governance pool, with `BEN` absent pre-2017–18), India's overall Rule of Law DiD is slightly negative over `2015–2026` ($-0.0050$; positive at $+0.0177$ over `2014–2026`), while its sub-factors split sharply between Executive Corruption ($+0.0487$), Audit & Review ($+0.0324$), Absence of Corruption ($+0.0287$; strictly positive across all 17 active LOO exclusions), and Civil Justice ($+0.0286$) versus Judicial Checks ($-0.0954$), Criminal Corruption ($-0.0791$), and Criminal Justice ($-0.0616$). |

### Five Constructive Standards for Synthetic-Control Country Audits

1. **Match PWT Variables to Research Questions:** Pair `rgdpna` with `rgdpe` for cross-country growth comparisons over time (distinguishing constant-price output growth from expenditure-PPP living standards), and verify base-year currency units directly against GGDC metadata.
2. **Report Two-Way & Demeaned Estimators Alongside Level-Anchored SCM:** Pair classical SCM with Ferman–Pinto demeaned SCM and Arkhangelsky et al. SDID whenever donor pools span heterogeneous income levels.
3. **Enforce Exact $1/N$ Permutation Inference & Pre-Treatment In-Time Placebos:** Never report $p = 0.00$ when $N = 19$ ($p_{\text{floor}} = 0.0526$), and run both short-horizon and full-regime pre-treatment placebos.
4. **Triangulate Governance Across Independent Index Families:** Pair expert-coded panels (V-Dem) with multi-source composites (WGI), corruption surveys (TI CPI), and sub-factor rule-of-law audits (WJP), preserving explicit window boundaries.
5. **Audit Administrative Series for Statutory & Unit Breaks:** Adjust for statutory renewal cliffs (FCRA 2010) and unit-of-analysis changes (Section 69A orders vs. URLs) before attributing jumps to regime shifts.

### Conclusion

Healthy democracies require rigorous, independent scrutiny of both economic performance and institutional accountability. Auditing Grier & Grier (2026) on their own October 2026 18-donor panels demonstrates that their headline "double fail" narrative is an artifact of expenditure-PPP valuation wedges, pre-Modi baseline drift, asymmetric 2020 lockdown timing, level-anchored matching, and single-index governance reliance. Once Groningen's constant-price output-growth variable (`rgdpna/pop`), modern two-way estimators, 2024–2025 outturns, and quadruple-index governance benchmarks are applied, India's post-2014 record emerges not as a double collapse, but as resilient real macroeconomic and productivity growth paired with a split-screen institutional landscape—stronger administrative, audit, and civil-justice capacity alongside genuine, ongoing concerns over parliamentary oversight, criminal justice, and freedom of expression.

---

## Technical Appendix

### A1. Formal Econometric Specifications

1. **Nested-V Synthetic Control (Abadie et al., 2010):** Given treated unit $i = 0$ and $J = 18$ donors, donor weights $W^*(V) \in \Delta^{J-1}$ minimize $‖X_0 - X_1 W‖_V^2$ over the 10-predictor vector $X$, while outer diagonal matrix $V^*$ minimizes pre-treatment outcome MSPE $\sum_{t=1984}^{2013} (Y_{0t} - \sum_{j=1}^J w_j^*(V) Y_{jt})^2$.
2. **Demeaned SCM (Ferman & Pinto, 2021):** Replaces raw outcomes with pre-treatment demeaned series $\tilde{Y}_{it} = Y_{it} - \bar{Y}_{i,\text{pre}}$ prior to simplex optimization, eliminating level-interpolation bias.
3. **Synthetic Difference-in-Differences (Arkhangelsky et al., 2021, *AER*):** Estimates the average treatment effect on the treated via weighted two-way fixed effects:
   $$(\hat{\tau}^{\text{sdid}}, \hat{\mu}, \hat{\alpha}, \hat{\beta}) = \arg\min_{\tau,\mu,\alpha,\beta} \sum_{i=0}^{J} \sum_{t=1}^{T} \left(Y_{it} - \mu - \alpha_i - \beta_t - \tau D_{it}\right)^2 \hat{\omega}_i \hat{\lambda}_t,$$
   with regularized unit weights $\hat{\omega}$ and time weights $\hat{\lambda}$.
4. **WJP 2026 Difference-in-Differences & Leave-One-Out:** For each metric $m$ and window $[t_0, t_1] \in \{[2014, 2026], [2015, 2026], [2021, 2026]\}$,
   $$\text{DiD}_m = (Y_{\text{IND},t_1}^m - Y_{\text{IND},t_0}^m) - \frac{1}{|D|} \sum_{j \in D} (Y_{j,t_1}^m - Y_{j,t_0}^m),$$
   recomputed across all active leave-one-out pools $D \setminus \{j\}$ ($|D| = 17$ for `2014–2026` and `2015–2026` with `BEN` absent; $|D| = 18$ for `2021–2026`).

### A2. Open-Science Replication Protocol & Verified Checksums

Every table, figure, and statistic in this manuscript is locally reproducible via `REPLICATION.md` (`v1.2.1`):

```bash
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
GRIER_REPO="/path/to/modi-promises-replication"
WGI_ARCHIVE="/path/to/wgi-sovereign-audit/archive"

python3 scripts/grier_audit_phases1_3.py --repo-dir "$GRIER_REPO" --out-json outputs/grier_audit_phases1_3_results.json
python3 scripts/grier_audit_phase4_external.py --out-json outputs/grier_audit_phase4_external_results.json
python3 scripts/grier_audit_phase4b_local_wgi.py --grier-dir "$GRIER_REPO" --wgi-archive "$WGI_ARCHIVE" --out-json outputs/grier_audit_phase4b_local_wgi.json
python3 scripts/grier_audit_phase5_sdid_external.py --repo-dir "$GRIER_REPO" --out-json outputs/grier_audit_phase5_results.json
python3 scripts/grier_audit_phase5b_pwt11_referee_check.py --pwt-file archive/pwt-11.0/pwt110.xlsx --out-json outputs/grier_audit_phase5b_pwt11_referee_check.json --out-csv outputs/pwt11_19country_rgdpe_vs_rgdpna_decomposition.csv
python3 scripts/grier_audit_wjp_rule_of_law.py --wjp-file archive/wjp-2026/2026_wjp_rule_of_law_index_HISTORICAL_DATA_FILE.xlsx --out-json outputs/grier_audit_wjp_rule_of_law.json
python3 scripts/grier_audit_phase6_referee_extensions.py
python3 scripts/qa_check.py && shasum -a 256 -c SHA256SUMS.txt
```

### A3. Academic References & Recommended Citation

1. Abadie, A., Diamond, A., & Hainmueller, J. (2010). Synthetic control methods for comparative case studies: Estimating the effect of California's tobacco control program. *Journal of the American Statistical Association*, 105(490), 493–505.
2. Abadie, A., Diamond, A., & Hainmueller, J. (2015). Comparative politics and the synthetic control method. *American Journal of Political Science*, 59(2), 495–510.
3. Arkhangelsky, D., Athey, S., Hirshberg, D. A., Imbens, G. W., & Wager, S. (2021). Synthetic difference-in-differences. *American Economic Review*, 111(12), 4088–4118.
4. Feenstra, R. C., Inklaar, R., & Timmer, M. P. (2015). The next generation of the Penn World Table. *American Economic Review*, 105(10), 3150–3182. (And PWT 11.0, Oct 2025, DOI `10.34894/fabvlr`, CC BY 4.0.)
5. Ferman, B., & Pinto, C. (2021). Synthetic controls with imperfect pretreatment fit. *Quantitative Economics*, 12(4), 1197–1221.
6. Grier, K., & Grier, R. (2026). *Populism in Power: Governance and Income in Modi's India* (SSRN 7248338; October 2026 18-donor replication package). `https://rgrier88.github.io/modi-promises/`
7. Kumar, A. (2026a–c). *V-Dem Forensic Methodological Audit Trilogy (White Papers I–III)*. Münster: *mutursprache* (ISSN 3056-6541). `https://github.com/ruralhuman/vdem-v16-audit-india`
8. Kumar, A. (2026d). *From Perception Noise to Sovereign Credit & Aid Cliffs? A Forensic Methodological Audit of the World Bank Worldwide Governance Indicators (WGI 2026)* (v2.1). Münster: *mutursprache* (ISSN 3056-6541). `https://github.com/ruralhuman/wgi-sovereign-audit`
9. Phipson, B., & Smyth, G. K. (2010). Permutation P-values should never be zero: Calculating exact P-values when permutations are randomly drawn. *Statistical Applications in Genetics and Molecular Biology*, 9(1), Article 39.
10. World Bank (2025, 2026). *World Development Indicators (WDI)* & *Worldwide Governance Indicators (WGI 2024 & WGI 2026)*. Washington, DC: World Bank Group.
11. World Justice Project (2026). *WJP Rule of Law Index 2026 Historical Data*. Washington, DC: World Justice Project.

```bibtex
@report{Kumar2026GrierReAudit,
  author      = {Kumar, Ajay},
  title       = {Beyond Level-Anchored Synthetics and Uncalibrated Expert Silos:
                 A Forensic Methodological Re-Audit of Grier \& Grier (2026)
                 on India's Growth and Governance (1984--2025)},
  type        = {Open-Science Forensic Re-Audit Counter-Paper (v1.2.1)},
  institution = {mutursprache},
  issn        = {3056-6541},
  date        = {2027-01-02},
  doi         = {10.5281/zenodo.25906015},
  url         = {https://github.com/ruralhuman/grier-2026-india-audit},
  note        = {Replication archive DOI: 10.5281/zenodo.25905938; Licensed under CC BY-SA 4.0}
}
```