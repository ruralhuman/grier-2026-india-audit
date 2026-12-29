# External Data Sources & Archive Provenance

Raw third-party archives are staged locally under `archive/` (or sibling local clones) and excluded from Git via `.gitignore` (except this provenance manifest and `archive/CHECKSUMS.sha256`).

| Dataset | Vintage / Release | License / Attribution | Staged File(s) / Inputs | Official Source |
| :--- | :--- | :--- | :--- | :--- |
| **Grier & Grier (2026) Replication** | Oct 2026 (18-donor rule-based pools) | Author replication terms | `data/income_panel.csv`, `data/governance_panel.csv`, `data/descriptive_figures_A11_A12.csv`, `output/governance_ppsynth/paths_india_synthetic.csv` | https://rgrier88.github.io/modi-promises/ |
| **Penn World Table (PWT)** | 11.0 (Oct 7, 2025; 1950–2023; 2021 US$) | CC BY 4.0 (cite Feenstra, Inklaar & Timmer 2015, *AER*; DOI `10.34894/fabvlr`) | `pwt-11.0/pwt110.xlsx`, `pwt110_na_data.xlsx`, `pwt110_trade_detail.dta`, `pwt110_capital_detail.xlsx`, `pwt110_labor_detail.dta`, `pwt110_sh_bilateral_cor_data.dta`, `pwt110_user_guide_to_data_files.pdf` | https://www.rug.nl/ggdc/productivity/pwt/?lang=en |
| **World Bank WDI** | 2025/2026 API pull | CC BY 4.0 | `NY.GDP.PCAP.PP.KD` (PPP 2021 $), `NY.GDP.PCAP.KD` (Const 2015 USD) | https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.KD |
| **World Bank WGI** | 2024 & 2026 vintages | CC BY 4.0 | Local `wgidataset.dta` (2024) & `wgidataset_with_sourcedata-2026.dta` (2026) | https://www.worldbank.org/en/publication/worldwide-governance-indicators |
| **V-Dem Dataset** | v16 (2026) | CC BY-SA 4.0 | Accessed via Grier & Grier `governance_panel.csv` and companion audit | https://v-dem.net/data/the-v-dem-dataset/ |
| **Transparency International CPI** | 2023/2024 editions | Check TI terms | Public-sector corruption scores (0–100) via OWID mirror / local cache | https://www.transparency.org/en/cpi/2023 |
| **WJP Rule of Law Index** | 2026 Historical Data (2014–2026) | Check WJP terms | `wjp-2026/2026_wjp_rule_of_law_index_HISTORICAL_DATA_FILE.xlsx`, `Index-Methodology-2026.pdf`, `ROLIndex2026_Table_of_Variables.pdf`, `CountryProfiles_2026_WJP_RuleofLawIndex.pdf`, `WJPIndex2026.pdf` | https://worldjusticeproject.org/rule-of-law-index/ |
