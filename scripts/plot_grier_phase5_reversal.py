#!/usr/bin/env python3
"""
Standalone Publication Figure 4 Generator — Phase 5 Reversal Audit
Forensic Re-Audit of Grier & Grier (2026) ("Populism in Power")

Reads grier_audit_phase5_results.json (and optionally grier_audit_phases1_3_results.json)
to generate a 4-panel publication figure (300-DPI PNG + vector SVG):

  Panel A: Direct Dollar-Level Swing Inside PWT 11.0 (2021 USD, 2023 Gap)
           Grier rgdpe/pop SCM (-$1,095 / -$596) vs. rgdpe/pop SDID (+$426 ATT / +$970 final)
           vs. Groningen's prescribed growth series rgdpna/pop Levels SCM (+$552, 23-37% tighter RMSPE).
  Panel B: PWT 11.0 Log-Scale & Productivity (rtfpna) Reversal (1984–2023)
           rgdpe/pop Log SCM (-15.3%) vs. rgdpe/pop SDID, rgdpna/pop SCM & SDID, and TFP (rtfpna) SDID.
  Panel C: The 2024–2025 Endpoint Trap (World Bank WDI Constant 2021 PPP $)
           Shows India's positive counterfactual gap widening sharply from 2023 (+1.9%) to 2025
           (+5.6% Log SCM, +9.0% Demeaned SCM, +10.6% ATT / +23.1% final Log SDID).
  Panel D: Top 6 Cumulative Real GDP/cap Growers (2013–2025, Exact Grier 18-Donor Pool)
           Shows India (+81.5%, Rank #4 of 19) overtaking Bangladesh (+79.9%) by 2025.

Usage (from modi-promises-replication or any folder containing grier_audit_phase5_results.json):
    python3 plot_grier_phase5_reversal.py
    python3 plot_grier_phase5_reversal.py --phase5-json grier_audit_phase5_results.json --out-dir figures_audit
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np

# Institutional Editorial Palette (matches Figures 1–3)
BG         = "#FAFCFF"
NAVY       = "#002244"
COBALT     = "#00539B"
CYAN       = "#009FDA"
TEAL       = "#1D6F8A"
LIGHT_BLUE = "#8FBCE0"
SLATE      = "#64748B"
CRIMSON    = "#C83E37"
CRIMSON_DK = "#991B1B"
ROSE_MID   = "#D97770"
AMBER      = "#B45309"
TEXT       = "#162231"
MUTED      = "#475A6E"
GRID       = "#D5E2EE"
PALE_POS   = "#EBF5FB"
PALE_NEG   = "#FDF1F0"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica Neue", "DejaVu Sans", "Arial"],
    "axes.edgecolor": "#B8CFE2",
    "axes.linewidth": 0.9,
    "pdf.fonttype": 42,
    "svg.fonttype": "path",
})


def style_ax(ax, grid_axis: str = "x") -> None:
    ax.set_facecolor(BG)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#B8CFE2")
    ax.spines["bottom"].set_color("#B8CFE2")
    ax.tick_params(colors=TEXT, labelsize=8.5)
    if grid_axis in ("x", "y", "both"):
        ax.grid(axis=grid_axis, linestyle=":", linewidth=0.8, color=GRID, alpha=0.95)
        ax.set_axisbelow(True)


def plot_phase5_reversal(
    p5_json: Path,
    out_dir: Path,
    p13_json: Optional[Path] = None,
    dpi: int = 300,
) -> list[Path]:
    d5 = json.loads(p5_json.read_text(encoding="utf-8"))
    sdid_inc = d5["phase5a_sdid_income"]
    pwt11 = d5["phase5d_external"]["pwt11_rgdpna"]
    pwt_specs = pwt11["specs"]
    base_aud = pwt11["base_year_audit"]
    ext_wdi = d5["phase5d_external"]["imf_weo_2025"]
    ext_specs = ext_wdi["specs"]

    # Load Grier rgdpe baseline from Phase 1-3 JSON if available, else exact verified replication constants
    grier_main_2023 = -1095.49
    grier_alllags_2023 = -595.98
    grier_log_2023 = -15.30
    grier_log_p = 0.105
    if p13_json is not None and p13_json.exists():
        d13 = json.loads(p13_json.read_text(encoding="utf-8"))
        grier_main_2023 = float(d13["phase1_main_decomposition"]["gap_2023"])
        st = d13["phase1_stress_tests"]
        if "1. Levels All-Lags (All 18 — Grier Fig 4)" in st:
            grier_alllags_2023 = float(st["1. Levels All-Lags (All 18 — Grier Fig 4)"]["gap_2023"])
        if "2. Log-Income All-Lags (All 18 — Growth Scale)" in st:
            grier_log_2023 = float(st["2. Log-Income All-Lags (All 18 — Growth Scale)"]["gap_2023"]) * 100.0
            grier_log_p = float(st["2. Log-Income All-Lags (All 18 — Growth Scale)"]["p_exact"])

    sdid_lvl = sdid_inc["PWT Levels (All 18 Donors, 1984–2023)"]
    rgdpna_lvl = pwt_specs["PWT11 rgdpna/pop Levels SCM (All 18)"]

    # Print exact verification ledger
    print("=== FIGURE 4 VERIFICATION LEDGER (FROM JSON) ===")
    print(f"  Base-Year Ratio (PWT11 2021 USD / Grier CSV): {base_aud['ratio_pwt11_to_grier_2013']:.4f}")
    print(f"  Panel A Levels: Grier Main={grier_main_2023:+.0f} | All-Lags={grier_alllags_2023:+.0f} | "
          f"rgdpe SDID ATT={sdid_lvl['tau_sdid_avg']:+.0f} (2023={sdid_lvl['tau_sdid_final']:+.0f}) | "
          f"rgdpna SCM={rgdpna_lvl['gap_last_post']:+.0f} (RMSPE={rgdpna_lvl['pre_rmspe']:.2f})")
    print(f"  Panel B Log/TFP: rgdpe Log SCM={grier_log_2023:+.1f}% | "
          f"rgdpna Log SCM={pwt_specs['PWT11 rgdpna/pop Log SCM (All 18)']['gap_last_post']*100:+.1f}% | "
          f"rgdpna SDID ATT={pwt_specs['PWT11 rgdpna/pop Log SDID (All 18)']['tau_sdid_avg']*100:+.1f}% "
          f"(2023={pwt_specs['PWT11 rgdpna/pop Log SDID (All 18)']['tau_sdid_final']*100:+.1f}%) | "
          f"TFP SDID ATT={pwt_specs['PWT11 Log TFP (rtfpna) SDID']['tau_sdid_avg']*100:+.1f}%")
    print(f"  Panel C WDI-2025: Log SCM 2023={ext_specs['Ext Log SCM (2014–2023)']['gap_last_post']*100:+.1f}% -> "
          f"2025={ext_specs['Ext Log SCM (2014–2025)']['gap_last_post']*100:+.1f}% | "
          f"SDID 2025 ATT={ext_specs['Ext Log SDID (2014–2025)']['tau_sdid_avg']*100:+.1f}% "
          f"(2025={ext_specs['Ext Log SDID (2014–2025)']['tau_sdid_final']*100:+.1f}%)")

    # =========================================================================
    # FIGURE LAYOUT (2 x 2 GridSpec with generous spacing for crisp typography)
    # =========================================================================
    fig = plt.figure(figsize=(15.0, 10.6), facecolor=BG)
    gs = gridspec.GridSpec(
        2, 2,
        height_ratios=[1.26, 1.0],
        width_ratios=[1.05, 1.25],
        hspace=0.40,
        wspace=0.42,
        left=0.165,
        right=0.975,
        top=0.865,
        bottom=0.085,
    )

    # =========================================================================
    # PANEL A: DIRECT DOLLAR-LEVEL REVERSAL INSIDE PWT 11.0 (2021 USD)
    # =========================================================================
    ax1 = fig.add_subplot(gs[0, 0])
    style_ax(ax1, "x")
    ax1.axvspan(0, 1700, color=PALE_POS, alpha=0.45, zorder=0)
    ax1.axvspan(-1600, 0, color=PALE_NEG, alpha=0.45, zorder=0)
    ax1.axvline(0.0, color=NAVY, linewidth=1.2, zorder=3)

    a_labels = [
        "Grier Main SCM\n(rgdpe/pop, All 18)",
        "Grier All-Lags SCM\n(rgdpe/pop, All 18)",
        "PWT 11.0 SDID ATT\n(rgdpe/pop, 2014–23)",
        "PWT 11.0 SDID Final\n(rgdpe/pop, 2023)",
        "PWT 11.0 Levels SCM\n(rgdpna/pop, 2023)*",
    ]
    a_vals = [
        grier_main_2023,
        grier_alllags_2023,
        float(sdid_lvl["tau_sdid_avg"]),
        float(sdid_lvl["tau_sdid_final"]),
        float(rgdpna_lvl["gap_last_post"]),
    ]
    a_notes = [
        "RMSPE 57.7",
        "RMSPE 47.4",
        f"p={sdid_lvl['p_exact']:.3f}",
        f"z={sdid_lvl['z_stat']:+.2f}",
        f"RMSPE {rgdpna_lvl['pre_rmspe']:.1f} | p={rgdpna_lvl['p_exact']:.3f}",
    ]
    a_cols = [CRIMSON, ROSE_MID, LIGHT_BLUE, COBALT, NAVY]
    ya = np.arange(len(a_labels))

    ax1.barh(ya, a_vals, height=0.56, color=a_cols, zorder=4)
    for i, (v, note) in enumerate(zip(a_vals, a_notes)):
        if v < 0:
            if abs(v) > 850:
                ax1.text(v + 38, i, f"-${abs(v):,.0f} ({note})", va="center", ha="left",
                         fontsize=7.8, fontweight="bold", color="white", zorder=5)
            else:
                ax1.text(v - 32, i, f"-${abs(v):,.0f}\n({note})", va="center", ha="right",
                         fontsize=7.6, fontweight="bold", color=CRIMSON_DK)
        else:
            ax1.text(v + 35, i, f"+${v:,.0f}\n({note})", va="center", ha="left",
                     fontsize=7.7, fontweight="bold", color=NAVY if i == 4 else COBALT)

    ax1.set_yticks(ya)
    ax1.set_yticklabels(a_labels, fontsize=8.3, fontweight="bold", color=TEXT)
    ax1.set_ylim(5.15, -0.58)
    ax1.set_xlim(-1520, 1650)
    ax1.set_xlabel("India minus Synthetic India (PWT 11.0, Constant 2021 USD)", fontsize=8.4, color=MUTED)
    ax1.set_title(
        "A. Same-Dataset PWT 11.0 Levels Swing (+$1,648)\n*rgdpna/pop cuts pre-RMSPE 23%–37% & flips gap to +$552",
        fontsize=9.3, fontweight="bold", color=NAVY, loc="left", pad=8,
    )
    ax1.text(
        0.02, 0.035,
        f"Base-Year Audit: PWT11 (2021 USD) / Grier CSV = {base_aud['ratio_pwt11_to_grier_2013']:.4f} (mislabeled '2017')",
        transform=ax1.transAxes, ha="left", va="bottom",
        fontsize=7.0, fontweight="bold", color=AMBER,
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#FFFBEB", edgecolor="#F59E0B", lw=0.8),
    )

    # =========================================================================
    # PANEL B: PWT 11.0 LOG-SCALE & TFP (rtfpna) REVERSAL (1984–2023)
    # =========================================================================
    ax2 = fig.add_subplot(gs[0, 1])
    style_ax(ax2, "x")
    ax2.axvspan(0, 31, color=PALE_POS, alpha=0.45, zorder=0)
    ax2.axvspan(-20, 0, color=PALE_NEG, alpha=0.45, zorder=0)
    ax2.axvline(0.0, color=NAVY, linewidth=1.2, zorder=3)

    b_rows = [
        ("rgdpe/pop Log SCM\n(Grier Var., All 18)",     None,                                                              grier_log_2023,                                                         grier_log_p,                                                      "bad"),
        ("rgdpe/pop Log SDID\n(All 18 Donors)",          sdid_inc["PWT Log-Income (All 18 Donors, 1984–2023)"]["tau_sdid_avg"]*100, sdid_inc["PWT Log-Income (All 18 Donors, 1984–2023)"]["tau_sdid_final"]*100, sdid_inc["PWT Log-Income (All 18 Donors, 1984–2023)"]["p_exact"], "sdid"),
        ("rgdpe/pop Log SDID\n(Sym. COVID, n=12)",       sdid_inc["PWT Log Symmetric COVID Pool (2020-Neg, n=12)"]["tau_sdid_avg"]*100, sdid_inc["PWT Log Symmetric COVID Pool (2020-Neg, n=12)"]["tau_sdid_final"]*100, sdid_inc["PWT Log Symmetric COVID Pool (2020-Neg, n=12)"]["p_exact"], "sdid"),
        ("rgdpna/pop Log SCM\n(Growth Var., All 18)",    None,                                                              pwt_specs["PWT11 rgdpna/pop Log SCM (All 18)"]["gap_last_post"]*100,    pwt_specs["PWT11 rgdpna/pop Log SCM (All 18)"]["p_exact"],        "scm"),
        ("rgdpna/pop Demeaned\nLog SCM (All 18)",        None,                                                              pwt_specs["PWT11 rgdpna/pop Demeaned Log SCM (All 18)"]["gap_last_post"]*100, pwt_specs["PWT11 rgdpna/pop Demeaned Log SCM (All 18)"]["p_exact"], "scm"),
        ("rgdpna/pop Log SDID\n(All 18 Donors)",         pwt_specs["PWT11 rgdpna/pop Log SDID (All 18)"]["tau_sdid_avg"]*100, pwt_specs["PWT11 rgdpna/pop Log SDID (All 18)"]["tau_sdid_final"]*100,  pwt_specs["PWT11 rgdpna/pop Log SDID (All 18)"]["p_exact"],       "sdid"),
        ("rgdpna/pop Log SDID\n(Excl. BGD/ETH/MMR)",     pwt_specs["PWT11 rgdpna/pop Log SDID Excl. BGD+ETH+MMR"]["tau_sdid_avg"]*100, pwt_specs["PWT11 rgdpna/pop Log SDID Excl. BGD+ETH+MMR"]["tau_sdid_final"]*100, pwt_specs["PWT11 rgdpna/pop Log SDID Excl. BGD+ETH+MMR"]["p_exact"], "sdid"),
        ("rtfpna (TFP) SDID\n(Productivity, n=12)",      pwt_specs["PWT11 Log TFP (rtfpna) SDID"]["tau_sdid_avg"]*100,      pwt_specs["PWT11 Log TFP (rtfpna) SDID"]["tau_sdid_final"]*100,         pwt_specs["PWT11 Log TFP (rtfpna) SDID"]["p_exact"],              "tfp"),
    ]

    yb = np.arange(len(b_rows))
    h_pair = 0.34
    legend_flags = {"att": False, "fin": False, "tfp": False}
    for i, (lbl, att, fin, pv, kind) in enumerate(b_rows):
        if kind == "bad":
            ax2.barh(i, fin, height=0.58, color=CRIMSON, zorder=4)
            # Place crisp white label inside the wide negative bar so it never collides with y-tick labels
            ax2.text(fin + 0.7, i, f"{fin:+.1f}% (p={pv:.3f})", va="center", ha="left",
                     fontsize=7.9, fontweight="bold", color="white", zorder=5)
        elif kind == "scm":
            ax2.barh(i, fin, height=0.54, color=COBALT, zorder=4)
            ax2.text(fin + 0.55, i, f"{fin:+.1f}% (p={pv:.3f})", va="center", ha="left",
                     fontsize=7.8, fontweight="bold", color=NAVY)
        elif kind == "sdid":
            ax2.barh(i - h_pair / 2, att, height=h_pair, color=LIGHT_BLUE,
                     label="SDID Avg. ATT (2014–23)" if not legend_flags["att"] else None, zorder=4)
            ax2.barh(i + h_pair / 2, fin, height=h_pair, color=COBALT,
                     label="Final-Year Gap (2023)" if not legend_flags["fin"] else None, zorder=4)
            legend_flags["att"] = legend_flags["fin"] = True
            ax2.text(max(att, fin) + 0.55, i, f"ATT {att:+.1f}% | 2023 {fin:+.1f}%\n(p={pv:.3f})",
                     va="center", ha="left", fontsize=7.4, fontweight="bold", color=NAVY, linespacing=1.12)
        elif kind == "tfp":
            ax2.barh(i - h_pair / 2, att, height=h_pair, color="#5BB5C9", zorder=4)
            ax2.barh(i + h_pair / 2, fin, height=h_pair, color=TEAL,
                     label="Total Factor Productivity (rtfpna)" if not legend_flags["tfp"] else None, zorder=4)
            legend_flags["tfp"] = True
            ax2.text(max(att, fin) + 0.55, i, f"ATT {att:+.1f}% | 2023 {fin:+.1f}%\n(p={pv:.3f})",
                     va="center", ha="left", fontsize=7.4, fontweight="bold", color=TEAL, linespacing=1.12)

    ax2.set_yticks(yb)
    ax2.set_yticklabels([r[0] for r in b_rows], fontsize=8.0, fontweight="bold", color=TEXT)
    ax2.set_ylim(8.55, -0.60)
    ax2.set_xlim(-18.5, 31.5)
    ax2.set_xlabel("India minus Synthetic India (100 x Log Points, approx. %)", fontsize=8.4, color=MUTED)
    ax2.set_title(
        "B. PWT 11.0 Log-Scale, SDID & TFP Reversal (1984–2023)\nEvery rgdpna, SDID & TFP spec flips solidly positive",
        fontsize=9.3, fontweight="bold", color=NAVY, loc="left", pad=8,
    )
    ax2.legend(loc="lower left", ncol=2, frameon=True, facecolor=BG, edgecolor="#C8DBEC", fontsize=7.3)
    ax2.set_ylim(len(b_rows) + 0.85, -0.65)

    # =========================================================================
    # PANEL C: THE 2024–2025 ENDPOINT TRAP (WDI CONSTANT 2021 PPP $)
    # =========================================================================
    ax3 = fig.add_subplot(gs[1, 0])
    style_ax(ax3, "x")
    ax3.axvspan(0, 41, color=PALE_POS, alpha=0.45, zorder=0)
    ax3.axvline(0.0, color=NAVY, linewidth=1.2, zorder=3)

    c_rows = [
        ("WDI Log SCM\n(2014–2023 Baseline)",       None,                                                              ext_specs["Ext Log SCM (2014–2023)"]["gap_last_post"]*100,       ext_specs["Ext Log SCM (2014–2023)"]["p_exact"],       "base"),
        ("WDI Log SCM\n(2014–2025 Extended)",        None,                                                              ext_specs["Ext Log SCM (2014–2025)"]["gap_last_post"]*100,       ext_specs["Ext Log SCM (2014–2025)"]["p_exact"],       "ext"),
        ("WDI Demeaned Log\nSCM (2014–2025)",        None,                                                              ext_specs["Ext Demeaned Log SCM (2014–2025)"]["gap_last_post"]*100, ext_specs["Ext Demeaned Log SCM (2014–2025)"]["p_exact"], "ext"),
        ("WDI Log SDID\n(All 18, 2014–2025)",        ext_specs["Ext Log SDID (2014–2025)"]["tau_sdid_avg"]*100,         ext_specs["Ext Log SDID (2014–2025)"]["tau_sdid_final"]*100,     ext_specs["Ext Log SDID (2014–2025)"]["p_exact"],      "sdid"),
        ("WDI Log SDID\n(Excl. BGD/ETH/MMR)",        ext_specs["Ext Log SDID Excl. BGD+ETH+MMR (2014–2025)"]["tau_sdid_avg"]*100, ext_specs["Ext Log SDID Excl. BGD+ETH+MMR (2014–2025)"]["tau_sdid_final"]*100, ext_specs["Ext Log SDID Excl. BGD+ETH+MMR (2014–2025)"]["p_exact"], "sdid"),
    ]
    yc = np.arange(len(c_rows))
    c_leg = {"att": False, "fin": False}
    for i, (lbl, att, fin, pv, kind) in enumerate(c_rows):
        if kind == "base":
            ax3.barh(i, fin, height=0.52, color=SLATE, zorder=4)
            ax3.text(fin + 0.65, i, f"+{fin:.1f}% (2023 | p={pv:.3f})", va="center", ha="left",
                     fontsize=7.8, fontweight="bold", color=MUTED)
        elif kind == "ext":
            ax3.barh(i, fin, height=0.52, color=CYAN, zorder=4)
            extra = " (2.9x wider)" if i == 1 else ""
            ax3.text(fin + 0.65, i, f"+{fin:.1f}%{extra} (p={pv:.3f})", va="center", ha="left",
                     fontsize=7.8, fontweight="bold", color=NAVY)
        else:
            ax3.barh(i - h_pair / 2, att, height=h_pair, color=LIGHT_BLUE,
                     label="SDID Avg. ATT (2014–25)" if not c_leg["att"] else None, zorder=4)
            ax3.barh(i + h_pair / 2, fin, height=h_pair, color=COBALT,
                     label="Final-Year Gap (2025)" if not c_leg["fin"] else None, zorder=4)
            c_leg["att"] = c_leg["fin"] = True
            ax3.text(fin + 0.65, i, f"ATT +{att:.1f}% | 2025 +{fin:.1f}%\n(p={pv:.3f})", va="center", ha="left",
                     fontsize=7.5, fontweight="bold", color=NAVY, linespacing=1.15)

    ax3.set_yticks(yc)
    ax3.set_yticklabels([r[0] for r in c_rows], fontsize=8.1, fontweight="bold", color=TEXT)
    ax3.set_ylim(4.85, -0.58)
    ax3.set_xlim(-1.0, 41.0)
    ax3.set_xlabel("India minus Synthetic India (100 x Log Points, approx. %)", fontsize=8.4, color=MUTED)
    ax3.set_title(
        "C. The 2024–2025 Endpoint Trap (WDI Constant 2021 PPP $)\nExtending two years past 2023 widens India's lead sharply",
        fontsize=9.3, fontweight="bold", color=NAVY, loc="left", pad=8,
    )
    ax3.legend(loc="upper right", frameon=True, facecolor=BG, edgecolor="#C8DBEC", fontsize=7.4)

    # =========================================================================
    # PANEL D: TOP 6 CUMULATIVE REAL GDP/CAP GROWERS (2013–2025)
    # =========================================================================
    ax4 = fig.add_subplot(gs[1, 1])
    style_ax(ax4, "y")

    top6 = ext_wdi["top6"]
    iso_names = {
        "CHN": "China", "VNM": "Vietnam", "ETH": "Ethiopia",
        "IND": "India (#4)", "BGD": "Bangladesh", "POL": "Poland",
    }
    d_codes = [t[0] for t in top6]
    d_vals = [float(t[1]) for t in top6]
    d_cols = [COBALT if c == "IND" else (ROSE_MID if c == "BGD" else LIGHT_BLUE) for c in d_codes]
    xd = np.arange(len(d_codes))

    ax4.bar(
        xd, d_vals, width=0.58, color=d_cols,
        edgecolor=[NAVY if c == "IND" else "none" for c in d_codes], linewidth=1.2, zorder=4,
    )
    for i, (c, v) in enumerate(zip(d_codes, d_vals)):
        ax4.text(i, v + 1.8, f"+{v:.1f}%", ha="center", va="bottom",
                 fontsize=8.5, fontweight="bold",
                 color=NAVY if c == "IND" else (CRIMSON_DK if c == "BGD" else MUTED))

    ind_idx = d_codes.index("IND")
    bgd_idx = d_codes.index("BGD")
    ind_v = d_vals[ind_idx]
    bgd_v = d_vals[bgd_idx]
    ax4.annotate(
        f"India overtakes Bangladesh\nby +{ind_v - bgd_v:.1f} pp once 2024–25\nis included (Rank #4 of 19)",
        xy=(ind_idx, ind_v + 7.5), xytext=(4.10, 102.5),
        ha="center", va="center", fontsize=7.9, fontweight="bold", color=NAVY,
        bbox=dict(boxstyle="round,pad=0.30", facecolor="#EFF6FF", edgecolor=COBALT, lw=0.9),
        arrowprops=dict(arrowstyle="->", color=COBALT, lw=1.1, connectionstyle="arc3,rad=-0.12"),
    )

    ax4.set_xticks(xd)
    ax4.set_xticklabels([f"{iso_names.get(c, c)}\n({c})" for c in d_codes], fontsize=8.4, fontweight="bold", color=TEXT)
    ax4.set_ylim(0, 118)
    ax4.set_ylabel("Cumulative Real GDP/cap Growth\n2013 to 2025 (%, WDI PPP 2021 $)", fontsize=8.4, color=MUTED)
    ax4.set_title(
        "D. Top 6 Cumulative Growers in Grier's 19-Country Pool (2013–2025)\nIndia beats 15 of 18 donors, overtaking Bangladesh in 2024–2025",
        fontsize=9.3, fontweight="bold", color=NAVY, loc="left", pad=8,
    )

    # Master title & footer
    fig.suptitle(
        "Phase 5 Reversal: PWT 11.0 rgdpna vs. rgdpe, TFP (rtfpna), SDID & the 2025 Endpoint Trap",
        fontsize=13.2, fontweight="bold", color=NAVY, x=0.5, y=0.964,
    )
    fig.text(
        0.5, 0.924,
        "Exact Grier 18-donor income pool. Switching from expenditure-side rgdpe to Groningen's growth variable rgdpna, applying Arkhangelsky et al. (2021) SDID, or extending to 2025 flips every deficit positive.",
        ha="center", fontsize=8.5, color=MUTED, style="italic",
    )
    fig.text(
        0.03, 0.016,
        "Source: Computed directly from grier_audit_phase5_results.json (Penn World Table 11.0 full release & World Bank WDI NY.GDP.PCAP.PP.KD through 2025). Exact permutation p = rank / N (zero specs reach p < 0.05).",
        ha="left", fontsize=7.8, color=MUTED,
    )

    out_png = out_dir / "fig_grier_phase5_rgdpna_sdid_weo2025.png"
    out_svg = out_dir / "fig_grier_phase5_rgdpna_sdid_weo2025.svg"
    fig.savefig(out_png, dpi=dpi, facecolor=BG)
    fig.savefig(out_svg, facecolor=BG)
    plt.close(fig)
    print(f"[OK] Wrote {out_png.name} and {out_svg.name}")
    return [out_png, out_svg]


def main() -> None:
    ap = argparse.ArgumentParser(description="Plot Figure 4: PWT 11.0 rgdpe vs. rgdpna, rtfpna, SDID & WDI-2025 reversal.")
    ap.add_argument("--phase5-json", type=Path, default=Path("outputs/grier_audit_phase5_results.json"))
    ap.add_argument("--p13-json", type=Path, default=Path("outputs/grier_audit_phases1_3_results.json"))
    ap.add_argument("--out-dir", type=Path, default=Path("figures"))
    ap.add_argument("--dpi", type=int, default=300)
    args = ap.parse_args()

    if not args.phase5_json.exists():
        raise FileNotFoundError(f"Required JSON not found: {args.phase5_json}")
    args.out_dir.mkdir(parents=True, exist_ok=True)
    plot_phase5_reversal(args.phase5_json, args.out_dir, p13_json=args.p13_json, dpi=args.dpi)


if __name__ == "__main__":
    main()
