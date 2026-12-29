# External Data Sources & Archive Provenance

Raw third-party archives are staged locally under `archive/` and excluded from Git via `.gitignore` (except this provenance manifest and `archive/CHECKSUMS.sha256`).

| Dataset | Vintage / Release | Staged File(s) | Official Source |
| :--- | :--- | :--- | :--- |
| **Penn World Table** | 11.0 (2025) | `pwt110.dta` / `pwt-11.0/pwt110.xlsx` | https://www.rug.nl/ggdc/productivity/pwt/?lang=en |
| **WJP Rule of Law Index** | 2026 Historical Data | `wjp-2026/2026_wjp_rule_of_law_index_HISTORICAL_DATA_FILE.xlsx`, `Index-Methodology-2026.pdf`, `ROLIndex2026_Table_of_Variables.pdf`, `CountryProfiles_2026_WJP_RuleofLawIndex.pdf`, `WJPIndex2026.pdf` | https://worldjusticeproject.org/rule-of-law-index/ |
| **World Bank WDI** | 2025/2026 pull | Cached WDI export (local) | https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.KD |
| **Transparency International CPI** | 2023/2024 editions | Cached CPI export (local) | https://www.transparency.org/en/cpi/2023 |
