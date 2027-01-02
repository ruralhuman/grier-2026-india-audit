# Outreach & Errata Note — WJP 2026 Donor-Pool Alignment (`grier-2026-india-audit`)

**Summary:** Aligning `GOV_DONORS_18` with Grier & Grier's governance panel (`n = 17/18` in WJP because **Benin (`BEN`)** is absent prior to 2017–2018; `n = 18` for 2021–2026) shifts the 2015–2026 overall Rule of Law DiD from `+0.0082` to `−0.0050`, while preserving the core **split-screen** pattern across WJP sub-factors.

## Lead Framing (Split-Screen + `BEN` Missingness First)
* **Positive relative to donors (2015–2026 DiD):** Executive Corruption (`+0.0487`), Audit & Review (`+0.0324`), Judicial Corruption (`+0.0287`), Absence of Corruption (`+0.0287`), and Civil Justice (`+0.0286`).
* **Negative relative to donors (2015–2026 DiD):** Judicial Checks (`−0.0954`), Criminal System Corruption (`−0.0791`), Criminal Justice (`−0.0616`), Fundamental Rights (`−0.0517`), Government Constraints (`−0.0453`), and Legislative Checks (`−0.0446`).
* **Window sensitivity:** 2014–2026 overall RoL DiD is `+0.0177`, 2015–2026 is `−0.0050`, and 2021–2026 is `−0.0092`.

## What Was Updated
* Patched `GOV_DONORS_18` in `scripts/grier_audit_wjp_rule_of_law.py` and `scripts/grier_audit_phase6_referee_extensions.py`.
* Regenerated `outputs/grier_audit_wjp_rule_of_law.json`, `outputs/grier_audit_phase6_extensions.json`, and Figure 6 (`17/18 Donors; BEN missing pre-2017–18`).
* Clarified `v2x_corr` `65.6%` residual attribution and PWT 11.0 `rgdpe`/`rgdpna` sensitivity framing in `docs/GRIER_2026_FORENSIC_REAUDIT_COUNTERPAPER.md`.
