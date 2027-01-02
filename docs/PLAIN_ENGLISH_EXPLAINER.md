> **Published Web Essay:** [https://mutursprache.de/2026/grier-2026-india-audit-double-fail-illusion/](https://mutursprache.de/2026/grier-2026-india-audit-double-fail-illusion/)

# Plain-English Explainer: Auditing Grier & Grier (2026) on India's Economy and Governance

When a viral economics paper claims India lost **$1,095 per person** and suffered a **"double fail"** in both growth and governance after 2014, most readers have no way to check the math behind the headlines. They see academic charts, Greek letters, and `p`-values, and assume the verdict is settled.

This plain-English guide walks through all **seven audit figures (Figures 1–7)** we built to test Grier & Grier’s (2026) study—translating the econometrics into everyday analogies so anyone can see *why* their headline conclusions fall apart once you look under the hood.

---

## First, What Is a "Synthetic Control"? The Patchwork Body Double

![The Patchwork Body Double](../figures/illustrations/00_patchwork_body_double.jpg)

We do not have a time machine to watch a parallel universe where Narendra Modi never became Prime Minister in May 2014. To guess what *would* have happened, economists use a method called **Synthetic Control**: they stitch together a **"Body Double" ("Synthetic India")** by blending a weighted cocktail of other countries whose numbers moved like India’s before 2014, and then compare real India against that Body Double from 2014 onward.

That trick works **only** if four common-sense rules hold:
1. The Body Double is stitched from credible, comparable countries.
2. Both real India and its Body Double start the race at the same line and face the same weather.
3. You measure both using the right instrument—not a warped ruler.
4. You check more than one independent witness.

Our seven audit figures test those rules, check Grier & Grier's exact 10-predictor specification on `rgdpna/pop`, and triangulate governance with the WJP 2026 Rule of Law Index.

---

## Figure 1 — The Unfair Relay Race

![The Unfair Relay Race](../figures/illustrations/01_unfair_relay_race.jpg)

**What Grier & Grier claim:** By 2023, real India fell **$1,095 per person** behind Synthetic India—proof of a decade-long economic underperformance.

**The everyday metaphor:** Imagine a relay race. Your runner is handed the baton in 2014 **already trailing** the ghost runner. Halfway through the race, a **freak thunderstorm** dumps torrential rain strictly onto your runner’s lane while the ghost runner’s lane stays sunny and dry. Once the rain stops, your runner **sprints faster than the ghost runner for the final three laps in a row**. Calling the final distance at the finish line a "ten-year collapse by the runner" completely hides what actually happened on the track.

![Figure 1 — Income Waterfall 2011–2023](../figures/fig_grier_income_waterfall_2011_2023.png)
*Figure 1 — Exact year-by-year reconstruction from Grier & Grier's `data/income_panel.csv` ([PNG](../figures/fig_grier_income_waterfall_2011_2023.png) · [Vector SVG](../figures/fig_grier_income_waterfall_2011_2023.svg) · [Generator Script](../scripts/plot_grier_income_waterfall.py)).*

**What Figure 1 shows when you break their $1,095 gap down year by year:**
* **18.0% of the gap (`−$197.52`) already existed in 2013—before Modi took office.** Because of the late-UPA economic slowdown, the Body Double was already nearly $200 ahead before voters went to the polls in May 2014. Trick Grier & Grier’s model into pretending Modi took office in **2013** (when Manmohan Singh was still Prime Minister), and their model *still* flashes a "statistically significant" `−$195` collapse—like a smoke alarm that rings before anyone turns on the stove.
* **52.6% of the gap (`−$575.93`) happened in one single lockdown year (2020).** Grier & Grier built **93.8%** of Synthetic India from just three countries: **Ethiopia (36.3%), Bangladesh (31.3%), and China (26.2%)**. In 2020, India imposed one of the strictest COVID-19 lockdowns on Earth (`−3.99%`), while Ethiopia (`+5.35%`), Bangladesh (`+6.96%`), and China (`+2.20%`) all reported *positive* growth. More than half of the entire ten-year "loss" appeared overnight during that single asymmetric shock.
* **India beat its Body Double three years straight after COVID (`+$127.24` in 2021–2023).** Once economies reopened, India outgrew Synthetic India in 2021, 2022, and 2023.
* **The "Year 1" optical illusion:** Modi took office on May 26, 2014, and India’s growth actually *sped up* that year (`+1.72%` to `+2.91%`). The gap only widened in 2014 because Ethiopia (`+15.6%`) and Bangladesh (`+8.9%`) posted extreme official surges—and two separate official government-appointed audits in Bangladesh later concluded that its 2014–2019 GDP numbers were systematically inflated.

> **Plain-English translation of Figure 1:** **70.6%** of Grier & Grier’s headline income loss (`$773` out of `$1,095`) comes from a pre-2014 deficit they inherited plus one localized 2020 lockdown year.

---

## Figure 2 — A Warped Scale and Loaded Dice

![A Warped Scale and Loaded Dice](../figures/illustrations/02_warped_scale_loaded_dice.jpg)

**What Grier & Grier claim:** Their negative economic gap is statistically robust and proves India lagged comparable peers.

**The everyday metaphor:** Suppose you try to match a 6-foot-tall athlete’s *speed* by blending a 7-foot basketball player with a 5-foot gymnast just so their *average height* equals 6 feet—and then you roll a 20-sided die and call landing on #2 "beyond a reasonable doubt." The moment you switch to comparing actual *growth rates* on an official World Bank scale, the loss vanishes and flips into a gain.

![Figure 2 — PWT 11.0 vs World Bank WDI](../figures/fig_grier_income_pwt_vs_wdi.png)
*Figure 2 — Exact 18-donor income pool across PWT 11.0 and World Bank WDI benchmarks ([PNG](../figures/fig_grier_income_pwt_vs_wdi.png) · [Vector SVG](../figures/fig_grier_income_pwt_vs_wdi.svg) · [Generator Script](../scripts/plot_grier_wgi_vs_vdem_reversal.py)).*

**What Figure 2 shows:**
* **India beat 14 of Grier & Grier’s own 18 peer countries.** On the **World Bank’s official WDI** real GDP per capita dataset (2013–2023), India grew **`+59.9%`**, finishing **#5 out of 19 countries**.
* **Matching trajectories flips the sign positive.** When you apply modern **demeaned growth matching** (Ferman & Pinto, 2021—matching how fast economies grow rather than forcing rich China and poor Ethiopia to average out to India’s dollar level), India’s 2023 result flips from negative to **`+3.3%`** on Grier’s own data, **`+3.8%`** on World Bank PPP dollars, and **`+8.8%`** on World Bank constant USD.
* **Compare apples to apples on COVID:** If you build the Body Double strictly from the **12 peer countries that also shrank during COVID-19**, India outperforms its Body Double by **`+8.7%` to `+30.4%`**.
* **The `p`-value dice trick:** Scientists use a `p`-value to ask, *"Could this result just be random luck?"*—usually demanding less than a **5% chance** (`p < 0.05`). With 19 countries total, even finishing **#1 out of 19** has an exact random chance of `1/19 = 5.3%` (`p = 0.053`). On World Bank data, India’s `p`-values sit between **`0.25` and `0.53`**—meaning the difference is statistically indistinguishable from flipping a coin.

> **Plain-English translation of Figure 2:** A finding that flips from a `−$1,095` loss to a `+3.3%` to `+30.4%` gain the moment you use World Bank data or match growth rates instead of raw dollars is a math artifact, not an economic collapse.

---

## Figure 3 — One Red Magnifying Glass vs. the Full Inspection Team

![One Red Magnifying Glass vs. the Full Inspection Team](../figures/illustrations/03_red_lens_vs_inspection_team.jpg)

**What Grier & Grier claim:** India suffered an across-the-board institutional meltdown—including a **`+52%` surge in political corruption**—based exclusively on one expert-survey dataset (**V-Dem**).

**The everyday metaphor:** Imagine inspecting India’s Parliament (*Sansad Bhavan*). On the left, one small club of critics peering through a **red-tinted magnifying glass** gives the entire institution a failing grade—while grading a 1.4-billion-person federal republic against a Body Double made **74% to 90% out of Eurozone-crisis Greece**. On the right, a broader inspection team (**World Bank WGI** and **Transparency International**, pooling business surveys, risk agencies, and citizen polls) checks the exact same republic against the exact same 18 countries—and finds administrative capacity, regulatory quality, and anti-corruption controls actually **improved**. Meanwhile, someone on a ladder behind them quietly erases and redraws the old chart on the wall.

![Figure 3 — WGI vs V-Dem Governance Reversal](../figures/fig_grier_wgi_vs_vdem_reversal.png)
*Figure 3 — World Bank WGI (2024 & 2026 vintages) vs. Grier & Grier V-Dem PPSYNTH proxies on the exact 18-donor governance pool ([PNG](../figures/fig_grier_wgi_vs_vdem_reversal.png) · [Vector SVG](../figures/fig_grier_wgi_vs_vdem_reversal.svg) · [Generator Script](../scripts/plot_grier_wgi_vs_vdem_reversal.py)).*

**What Figure 3 shows:**
* **State capacity moved in the *opposite* direction.** Using Grier & Grier’s exact 18 governance peers on the World Bank’s **Worldwide Governance Indicators (WGI)**, India strongly *beat* its Body Double on **Government Effectiveness (`+0.46` to `+0.51`)** and **Regulatory Quality (`+0.24` to `+0.32`)**, and stayed positive on **Political Stability (`+0.02` to `+0.45`)**.
* **Three witnesses vs. one on corruption:** Grier & Grier’s V-Dem chart claims corruption exploded `+52%`. Yet on **World Bank Control of Corruption**, India’s own score *improved* (`+0.14` to `+0.15`), and on **Transparency International’s Corruption Perceptions Index (CPI)**, India climbed from **36 in 2013 to 39 in 2023**—beating the 18-donor pool by **`+3.1` points** (`SDID ATT`, `p = 0.474`). Nearly **two-thirds (`65.6%`, `+0.1985` of `+0.3025`)** of Grier & Grier’s 2023 corruption gap reflects the total non-Indian-change residual (2013 baseline offset plus donor drift), rather than **Malaysia** and **Benin** alone—though Malaysia (`w = 0.2759`) and Benin (`w = 0.1622`) still account for **`40.8%`** of the 2023 gap (`44.1%` reduction in the leave-out SCM).
* **The Greece distortion:** Greece only qualified for their governance donor pool because the Eurozone debt crisis temporarily pushed it under their cutoff. Removing Greece flips **Judicial Constraints** from negative (`−0.069`) to **positive (`+0.034`)**.
* **The eraser on the wall (retroactive vintage drift):** Between WGI 2024 and WGI 2026, the World Bank changed its math and retroactively revised India’s *already-finished* 2023 **Rule of Law** score from positive (`+0.188`) to negative (`−0.067`)—more than double the revision applied to the 18 peer countries.
* **The honest concession (what *is* real):** Both V-Dem and World Bank **Voice & Accountability** show declines (`−0.51` in WGI 2026, though statistically insignificant at `p = 0.211`), alongside genuine drops in Indian parliamentary bills sent to committees (`60%–71%` down to `16%–28%`). Admitting what is genuinely concerning separates real debate from bad math.

> **Plain-English translation of Figure 3:** India’s institutional record is a **split screen**—stronger administrative delivery alongside genuine debates over media freedom and executive checks—not the across-the-board institutional collapse Grier & Grier advertise.

---

## Figure 4 — The Speedometer vs. Price-Tag Gauge & Stopping the Clock Early

![The Speedometer vs Price-Tag Gauge and Frozen Clock](../figures/illustrations/04_speedometer_and_frozen_clock.jpg)

**What Figure 4 tests:** What happens if you keep **Grier & Grier’s exact same Penn World Table 11.0 database**, their **exact same 18 countries**, and their **exact same 1984–2023 timeline**—and simply fix two technical mistakes they made?

**The everyday metaphor (two halves):**
1. **Reading the wrong gauge in the cockpit:** Imagine judging how fast a train is accelerating by staring at a **price-tag dial** that wobbles whenever fuel prices or exchange rates bounce around, while ignoring the actual **speedometer** sitting right next to it—even though the train’s own owner’s manual has a warning sticker saying *"Use the speedometer to measure speed over time!"*
2. **Freezing the stopwatch two laps early:** Imagine stopping a marathon clock right after your rival tripped in a puddle, two laps before the finish line—just before they surge past the competitor you were comparing them against.

![Figure 4 — Phase 5 Reversal: PWT rgdpna, TFP, SDID & WDI 2025](../figures/fig_grier_phase5_rgdpna_sdid_weo2025.png)
*Figure 4 — Same-dataset PWT 11.0 `rgdpna/pop` & `rtfpna` reversal, Arkhangelsky et al. (2021) SDID, and 2024–2025 World Bank WDI extension ([PNG](../figures/fig_grier_phase5_rgdpna_sdid_weo2025.png) · [Vector SVG](../figures/fig_grier_phase5_rgdpna_sdid_weo2025.svg) · [Generator Script](../scripts/plot_grier_phase5_reversal.py)).*

**What Figure 4 proves directly from the numbers:**
* **Same database, right gauge → a `+$1,648` reversal:** Inside Penn World Table 11.0, Grier & Grier grabbed **`rgdpe`** (an expenditure-PPP living-standards measure that absorbs terms-of-trade and relative price-level shifts over time, whereas `cgdpe` targets single-year cross-sections) and mislabeled its 2021 US dollars as `"2017 PPP USD"` (`ratio = 1.0000`). To track real constant-price national-accounts output growth over time without terms-of-trade valuation wedges, PWT provides **`rgdpna`**. Swapping strictly from `rgdpe` to `rgdpna` inside the **exact same PWT 11.0 file** flips India’s 2023 result from a **`−$1,095` loss** to a **`+$552` gain**—while fitting pre-2014 India **23% to 37% more accurately** (`RMSPE` drops to `36.3`).
* **Modern gold-standard math & real engine efficiency (`TFP`) both turn positive:** Even if you *keep* Grier & Grier’s `rgdpe` variable, running **Synthetic Difference-in-Differences (SDID)**—published in the *American Economic Review*—flips India positive (**`+$426` average / `+$970` in 2023**). On the right `rgdpna` variable, SDID shows **`+7.5%` average (`+13.6%` in 2023)**, and India’s underlying economic engine efficiency (**Total Factor Productivity, `rtfpna`**) beats its Body Double by **`+6.4%`**.
* **Unfreezing the clock from 2023 to 2025:** Grier & Grier stopped their clock in **2023**, catching India right after COVID and right before Bangladesh’s growth stalled. Extending official **World Bank data** by just two years to **2025**, India’s cumulative growth hits **`+81.5%`**, **overtaking Bangladesh (`+79.9%`)** to rank **#4 out of 19**. India’s lead over its Body Double nearly triples in standard log matching (**`+1.9%` → `+5.6%`**), hits **`+9.0%`** in demeaned matching, and surges to **`+10.6%` average (`+23.1%` in 2025)** under SDID.

> **Plain-English translation of Figure 4:** You do not even have to leave Grier & Grier’s own dataset to overturn their economic conclusion. Reading the right gauge (`rgdpna`) flips a `$1,095` loss into a `$552` gain—and letting the clock run to 2025 turns it into a clear outperformance.

---

## Figure 5 — The Valuation Funhouse Mirror

![The Valuation Funhouse Mirror](../figures/illustrations/05_valuation_funhouse_mirror.jpg)

**What Figure 5 tests:** Critics often ask whether swapping `rgdpe/pop` for `rgdpna/pop` still reverses Grier & Grier's result when you preserve their **exact 10-predictor nested-V specification** (6 outcome lags plus 4 macroeconomic covariates) rather than outcome lags alone.

**The everyday metaphor:** Put the exact same measurements in front of a wavy funhouse mirror (`rgdpe`, which absorbs cross-country price-level and terms-of-trade swings) and two peer countries stretch wildly upward while another shrinks. Place the exact same measurements in front of a calibrated flat mirror (`rgdpna`, constant national-accounts volume) and the distortion disappears.

![Figure 5 — Phase 5B Covariate Reversal & 19-Country Valuation Wedge](../figures/fig_grier_phase5b_covariate_and_wedge.png)
*Figure 5 — Exact 10-predictor nested-V reversal on PWT 11.0 (`-$1,070` to `+$431`) and 19-country `rgdpe% − rgdpna%` wedge decomposition ([PNG](../figures/fig_grier_phase5b_covariate_and_wedge.png) · [Vector SVG](../figures/fig_grier_phase5b_covariate_and_wedge.svg) · [Generator Script](../scripts/plot_grier_phase5b_wedge.py)).*

**What Figure 5 proves directly from the numbers:**
* **Exact 10-predictor reversal:** Keeping Grier & Grier's exact predictor recipe and swapping only from `rgdpe/pop` to `rgdpna/pop` flips the 2023 gap from **`-$1,070`** to **`+$431`** while cutting pre-2014 RMSPE from **`57.45`** to **`40.74`**.
* **Where the gap came from:** Over 2013–2023, `rgdpe` inflated growth relative to `rgdpna` by **`+60.3 pp`** in **Ethiopia** (`36.3%` donor weight) and **`+20.6 pp`** in **Bangladesh** (`31.3%` weight), while deflating **China** (`-9.2 pp`) and leaving **India** nearly unchanged (`-0.4 pp`). Across all 19 countries, this valuation wedge correlates at **`r = 0.411`** with terms-of-trade shifts (`pl_x / pl_m`).

---

## Figure 6 — The Split-Screen Courthouse

![The Split-Screen Courthouse](../figures/illustrations/06_split_screen_courthouse.jpg)

**What Figure 6 tests:** Adding a fourth independent governance benchmark—the **World Justice Project (WJP) Rule of Law Index 2026** (`Historical Data`, `17/18` governance donors matched pre-2017–18 because `BEN` enters WJP post-2017–18)—to test whether India's institutional record is a uniform collapse or a split screen, and whether removing any single donor changes the verdict.

**The everyday metaphor:** Walk into a two-wing courthouse. On the left, the civil-justice and independent-audit wing is bright and orderly, anchored on Absence of Corruption by a 17-block stone arch that holds firm even when any single donor block is pulled out. On the right, the criminal-justice wing is dim and buried under leaning towers of red-ribbon case files. Calling both wings "equally collapsed" misses what actually works and what actually needs reform.

![Figure 6 — WJP Rule of Law Index 2026: Pool-Matched Split Screen & Phase 6 Robustness](../figures/fig_grier_wjp2026_18donor_did_and_loo.png)
*Figure 6 — WJP 2026 16-metric pool-matched difference-in-differences (`2015–2026`, `17/18` donors; `BEN` absent pre-2017–18) and Phase 6 multi-window / leave-one-out stability ([PNG](../figures/fig_grier_wjp2026_18donor_did_and_loo.png) · [Vector SVG](../figures/fig_grier_wjp2026_18donor_did_and_loo.svg) · [Generator Script](../scripts/plot_grier_wjp2026_split_screen.py)).*

**What Figure 6 shows:**
* **Split-screen governance (`2015–2026`, distinct from `2013–2023` WGI/CPI):** Across the 17 matched governance donors (`BEN` absent pre-2017–18), India outperforms on **Executive Corruption (`+0.0487` DiD)**, **Audit & Review (`+0.0324`)**, **Absence of Corruption (`+0.0287`)**, **Judicial Corruption (`+0.0287`)**, and **Civil Justice (`+0.0286`)**, while **Overall Rule of Law (`-0.0050`; `+0.0177` over `2014–2026`)** sits slightly negative and India trails on **Judicial Checks (`-0.0954`)**, **Criminal System Corruption (`-0.0791`)**, **Criminal Justice (`-0.0616`)**, and **Fundamental Rights (`-0.0517`)**.
* **Leave-one-out stability:** Dropping any one of the 17 active donors keeps **Absence of Corruption (`f_2`)** strictly positive (**`+0.0247` to `+0.0339`**), while **Overall Rule of Law** remains slightly negative (**`-0.0090` to `-0.0020`**). Exact permutation floors are `1/18 = 0.0556` (`2014/2015–2026`) and `1/19 = 0.0526` (`2021–2026`).

---

## Figure 7 — The Valuation Prism & The False-Alarm Bell

![The Valuation Prism and The False-Alarm Bell](../figures/illustrations/07_valuation_prism_and_false_alarm.jpg)

**What Figure 7 tests:** Two final referee questions from Phases 5B and 6: (1) visually, how sharply does PWT's expenditure-PPP measure (`rgdpe`) bend donor growth away from real national-accounts growth (`rgdpna`), and (2) does Grier & Grier's exact 10-predictor nested-V recipe pass leave-one-out donor drops and a **2004 UPA in-time placebo**?

**The everyday metaphor:** Shine one steady beam of real economic growth through a glass valuation prism (`rgdpe`), and relative price shifts refract Ethiopia (`+60.3 pp`) and Bangladesh (`+20.6 pp`) wildly upward while India passes straight through (`-0.4 pp`). Next door, test the same synthetic-control smoke alarm on a quiet, unlit stove — the **2004–2013 Manmohan Singh decade**, ten years before Modi entered office — and the alarm still screams at full volume (`-$788`, rank `2/19`, `p_strict = 0.056`).

![Figure 7 — PWT 11.0 Valuation Prism & Phase 5B LOO / 2004 Placebo Stress Test](../figures/fig_grier_phase5b_6_prism_and_placebo.png)
*Figure 7 — 19-country `rgdpna` vs. `rgdpe` growth prism (2013–2023) alongside Phase 5B nested-V leave-one-out checks and the 2004 UPA in-time placebo ([PNG](../figures/fig_grier_phase5b_6_prism_and_placebo.png) · [Vector SVG](../figures/fig_grier_phase5b_6_prism_and_placebo.svg) · [Generator Script](../scripts/plot_grier_phase5b_6_prism_and_placebo.py)).*

**What Figure 7 proves directly from the JSON ledger:**
* **India rises from `#6` to `#4` in real growth:** On `rgdpna` (`2013–2023`), India grows **`+59.8%`** (virtually identical to its `+59.4%` `rgdpe` figure), tying Ethiopia's real **`+59.8%`** once Ethiopia's `+60.3 pp` valuation inflation is removed.
* **Nested-V ignores the 4 macro covariates:** Grier & Grier's own nested optimizer assigns only **`0.05%`** combined V-weight to `csh_g`, `hc`, `csh_x`, and `csh_i` (`0.09%` on `rgdpna`), placing **`>99.9%`** of weight on the 6 outcome lags.
* **LOO & 2004 false-alarm placebo:** On `rgdpna/pop`, dropping Pakistan (`+$816`), Bangladesh (`+$641`), or China (`+$470`) strengthens India's lead; dropping Ethiopia yields `-$25` (`+$57` net of its `-$81` pre-2014 gap); log nested-V yields **`+5.9%`** (`p_exact = 0.474`); and running the exact spec on **2004–2013 (UPA era)** triggers a **`-$788`** false alarm at the exact same **`rank 2/19`** (`p_strict = 0.056`, `p_exact = 0.105`) as Grier's Modi headline.

---

## One-Glance Reader Cheat Sheet

| Audit Figure | Everyday Metaphor | Grier & Grier Claim | What the Verified Data Actually Show |
| :--- | :--- | :--- | :--- |
| **Figure 1** (`income_waterfall`) | **The Unfair Relay Race** | `−$1,095` decade-long loss | **70.6%** is pre-Modi 2013 (`18.0%`) + one 2020 COVID year (`52.6%`); India beat its Body Double in **2021, 2022 & 2023 (`+$127`)** |
| **Figure 2** (`income_pwt_vs_wdi`) | **Warped Scale & Loaded Dice** | Statistically proven lag | India ranks **#5/19 (`+59.9%`)** on World Bank WDI; growth-rate matching flips positive (**`+3.3%` to `+30.4%`**); zero specs hit exact `p < 0.05` |
| **Figure 3** (`wgi_vs_vdem_reversal`) | **Red Lens vs. Inspection Team** | Across-the-board collapse & `+52%` corruption | World Bank **Gov. Effectiveness (`+0.46`)**, **Reg. Quality (`+0.24`)**, **WGI Corruption**, and **TI CPI (`36 → 39`)** all move the *opposite* way; Voice/committees genuinely declined |
| **Figure 4** (`phase5_rgdpna_sdid_weo2025`) | **Wrong Gauge & Frozen Clock** | PWT 11.0 proves underperformance | Switching to PWT’s constant-price output-growth **`rgdpna`** flips `−$1,095` to **`+$552`** (tighter fit); **TFP `+6.4%`**; extending to **2025** puts India **#4/19 (`+81.5%`)**, overtaking Bangladesh (`+79.9%`) |
| **Figure 5** (`phase5b_covariate_and_wedge`) | **The Valuation Funhouse Mirror** | Exact 10-predictor SCM proves lag (`-$1,070`) | Swapping to **`rgdpna/pop`** with the *exact* 10 predictors flips 2023 to **`+$431`** (`RMSPE 40.74 vs 57.45`); ETH (`+60.3 pp`) & BGD (`+20.6 pp`) wedges drive the gap |
| **Figure 6** (`wjp2026_18donor_did_and_loo`) | **The Split-Screen Courthouse** | Uniform institutional collapse | On **WJP 2026 (`2015–2026`, `17/18` donors; `BEN` absent pre-2017–18)**, India leads on **Exec. Corruption (`+0.0487`)**, **Audit (`+0.0324`)**, **Absence of Corruption (`+0.0287`)**, & **Civil Justice (`+0.0286`)**, while trailing on **Judicial Checks (`-0.0954`)** & **Criminal Justice (`-0.0616`)** (Overall RoL `-0.0050`); 17/17 LOO stays positive on Corruption (`f_2`) |
| **Figure 7** (`phase5b_6_prism_and_placebo`) | **The Valuation Prism & False-Alarm Bell** | Macro covariates & placebo rigor validate `-$1,095` | `>99.9%` of nested-V weight sits on GDP lags (`0.05%` on macro covariates); India jumps `#6 → #4` in real growth (`+59.8%`); `rgdpna` LOO stays positive (`+$470` to `+$816`; drop ETH `-$25`); and the **2004 UPA placebo** rings the exact same **`rank 2/19` (`p_strict = 0.056`, `-$788`)** false alarm |

Healthy democracies need tough, independent scrutiny of their economic policies and public institutions. Questioning a flawed statistical model does not mean ignoring genuine concerns over press freedom, executive accountability, or parliamentary oversight—it means insisting that serious claims about a country of 1.4 billion people rest on calibrated gauges, fair comparators, and honest math.
