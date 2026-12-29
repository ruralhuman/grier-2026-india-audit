# Replication Runbook — Grier & Grier (2026) Forensic Re-Audit

## Step 0 — Stage & Verify External Archives

1. Place third-party files under `archive/` (see `archive/SOURCES.md`), including `pwt110.dta` (or `archive/pwt-11.0/pwt110.xlsx`), `archive/wjp-2026/2026_wjp_rule_of_law_index_HISTORICAL_DATA_FILE.xlsx`, WJP 2026 PDFs, and local WDI/CPI caches.
2. Generate local archive checksums: `find archive -type f ! -name 'CHECKSUMS.sha256' ! -name 'SOURCES.md' ! -name '.DS_Store' | sort | xargs shasum -a 256 > archive/CHECKSUMS.sha256`
3. Verify: `shasum -a 256 -c archive/CHECKSUMS.sha256`


## Prerequisites
- Python 3.10+ (`numpy`, `pandas`, `scipy`, `statsmodels`, `matplotlib`, `openpyxl`)
- Local copy of Grier & Grier's replication repository (`modi-promises-replication`, containing `data/income_panel.csv`, `data/governance_panel.csv`, `data/descriptive_figures_A11_A12.csv`, and `output/governance_ppsynth/paths_india_synthetic.csv`)
- Optional local WGI archive (`wgidataset.dta` for WGI 2024 and `wgidataset_with_sourcedata-2026.dta` for WGI 2026) for Phase 4B
- Internet access for World Bank WDI API (`NY.GDP.PCAP.PP.KD`, `NY.GDP.PCAP.KD`), Our World in Data TI CPI mirror, and Penn World Table 11.0 (or stage `archive/pwt-11.0/pwt110.xlsx` & `pwt110_trade_detail.dta` plus `archive/wjp-2026/2026_wjp_rule_of_law_index_HISTORICAL_DATA_FILE.xlsx`)

## Sequential Execution

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

GRIER_REPO="/path/to/modi-promises-replication"          # clone of Grier & Grier (2026) repo
WGI_ARCHIVE="/path/to/wgi-sovereign-audit/archive"       # folder with WGI 2024 & 2026 .dta files

# Phase 1–3: Internal decomposition, Ferman-Pinto SCM, corruption leave-out & Section 4A forensics
python3 scripts/grier_audit_phases1_3.py --repo-dir "$GRIER_REPO" --out-json outputs/grier_audit_phases1_3_results.json

# Phase 4A: World Bank WDI real GDP (PPP 2021 $ & Const 2015 USD)
python3 scripts/grier_audit_phase4_external.py --out-json outputs/grier_audit_phase4_external_results.json

# Phase 4B: World Bank WGI 2024 & WGI 2026 cross-index & 2023 vintage-shift audit
python3 scripts/grier_audit_phase4b_local_wgi.py --grier-dir "$GRIER_REPO" --wgi-archive "$WGI_ARCHIVE" --out-json outputs/grier_audit_phase4b_local_wgi.json

# Phase 5: Arkhangelsky et al. SDID, 2011–13 in-time placebos, No-Greece, WDI-2025, TI CPI & PWT 11.0 rgdpna/rtfpna
python3 scripts/grier_audit_phase5_sdid_external.py --repo-dir "$GRIER_REPO" --out-json outputs/grier_audit_phase5_results.json

# Phase 5B, WJP 2026 & Phase 6 (must run before Figures 5–7)
python3 scripts/grier_audit_phase5b_pwt11_referee_check.py --pwt-file archive/pwt-11.0/pwt110.xlsx --out-json outputs/grier_audit_phase5b_pwt11_referee_check.json --out-csv outputs/pwt11_19country_rgdpe_vs_rgdpna_decomposition.csv
python3 scripts/grier_audit_wjp_rule_of_law.py --wjp-file archive/wjp-2026/2026_wjp_rule_of_law_index_HISTORICAL_DATA_FILE.xlsx --out-json outputs/grier_audit_wjp_rule_of_law.json
python3 scripts/grier_audit_phase6_referee_extensions.py

# Publication Figures 1–7 (300-DPI PNG + Vector SVG)
python3 scripts/plot_grier_income_waterfall.py --income-csv "$GRIER_REPO/data/income_panel.csv" --out-dir figures
python3 scripts/plot_grier_wgi_vs_vdem_reversal.py --wgi-json outputs/grier_audit_phase4b_local_wgi.json --p13-json outputs/grier_audit_phases1_3_results.json --wdi-json outputs/grier_audit_phase4_external_results.json --out-dir figures
python3 scripts/plot_grier_phase5_reversal.py --phase5-json outputs/grier_audit_phase5_results.json --p13-json outputs/grier_audit_phases1_3_results.json --out-dir figures
python3 scripts/plot_grier_phase5b_wedge.py
python3 scripts/plot_grier_wjp2026_split_screen.py
python3 scripts/plot_grier_phase5b_6_prism_and_placebo.py

# Optional: Render Publication-Grade PDFs (requires markdown & weasyprint)
python3 scripts/build_publication_pdfs.py

# Optional: Cross-Study Synthesis (Tests 1-3 across V-Dem, WGI & Grier)
python3 scripts/meta_audit_tests_1_to_3.py --workspace .. --out-dir outputs/meta_cross_audit

# Pre-submission link, title & path-leak QA
python3 scripts/qa_check.py

# Refresh cryptographic SHA-256 manifest
find scripts outputs figures docs LICENSE README.md REPLICATION.md CITATION.cff requirements.txt \
  -type f ! -name '.DS_Store' ! -name '*.pyc' ! -path '*/__pycache__/*' | sort | xargs shasum -a 256 > SHA256SUMS.txt
shasum -a 256 -c SHA256SUMS.txt | tail -n 5
```
