#!/usr/bin/env python3
"""
Standalone Publication Figure Generator — Income Waterfall & Growth Decomposition
Forensic Re-Audit of Grier & Grier (2026) ("Populism in Power")

Reads data/income_panel.csv directly, reconstructs Grier & Grier's exact October 2026
main-model Synthetic India (36.3% ETH + 31.3% BGD + 26.2% CHN + 5.6% PAK + 0.6% KOR),
and generates a 3-panel publication figure (300-DPI PNG + vector SVG):

  Panel A: Year-by-Year Income Gap Waterfall (2011–2023) showing exact annual changes
           leading to the headline -$1,095.49 gap.
  Panel B: Four-Regime Attribution Bridge (-$197.52 pre-Modi + -$449.29 pre-COVID +
           -$575.93 single-year 2020 COVID vs. +$127.24 post-COVID recovery; 70.6%
           from pre-Modi 2013 + single-year COVID 2020).
  Panel C: Annual Real GDP per Capita YoY Growth (India vs. Synthetic India, 2011–2023),
           highlighting the 2020 asymmetric shock and three straight years of Indian
           outperformance (2021–2023).

Usage (from modi-promises-replication or any folder containing data/income_panel.csv):
    python3 plot_grier_income_waterfall.py
    python3 plot_grier_income_waterfall.py --income-csv data/income_panel.csv --out-dir figures_audit
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Institutional Editorial Palette (consistent with Figures 1 & 2)
BG         = "#FAFCFF"
NAVY       = "#002244"
COBALT     = "#00539B"
CYAN       = "#009FDA"
TEAL       = "#1D6F8A"
SLATE      = "#64748B"
AMBER      = "#B45309"
AMBER_LT   = "#FEF3C7"
CRIMSON    = "#C83E37"
CRIMSON_DK = "#991B1B"
CRIMSON_LT = "#FDECEC"
ROSE_MID   = "#D97770"
BLUE_LT    = "#E8F4FD"
TEXT       = "#162231"
MUTED      = "#475A6E"
GRID       = "#D5E2EE"

MAIN_WEIGHTS = {
    "ETH": 0.363,
    "BGD": 0.313,
    "CHN": 0.262,
    "PAK": 0.056,
    "KOR": 0.006,
}

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica Neue", "DejaVu Sans", "Arial"],
    "axes.edgecolor": "#B8CFE2",
    "axes.linewidth": 0.9,
    "pdf.fonttype": 42,
    "svg.fonttype": "none",
})


def style_ax(ax, grid_axis: str = "y") -> None:
    ax.set_facecolor(BG)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#B8CFE2")
    ax.spines["bottom"].set_color("#B8CFE2")
    ax.tick_params(colors=TEXT, labelsize=8.6)
    if grid_axis in ("x", "y", "both"):
        ax.grid(axis=grid_axis, linestyle=":", linewidth=0.8, color=GRID, alpha=0.95)
        ax.set_axisbelow(True)


def compute_series(income_csv: Path) -> pd.DataFrame:
    """Compute India, Synthetic India, gap, annual gap delta, and YoY growth (2011–2023)."""
    df = pd.read_csv(income_csv)
    piv = df.pivot(index="year", columns="iso3code", values="rgdppc").sort_index()
    syn = sum(piv[c] * w for c, w in MAIN_WEIGHTS.items())
    ind = piv["IND"]
    gap = ind - syn

    rows = []
    for y in range(2011, 2024):
        rows.append({
            "year": y,
            "india": float(ind.loc[y]),
            "synth": float(syn.loc[y]),
            "gap": float(gap.loc[y]),
            "delta_gap": float(gap.loc[y]) if y == 2011 else float(gap.loc[y] - gap.loc[y - 1]),
            "ind_yoy": float((ind.loc[y] / ind.loc[y - 1] - 1.0) * 100.0),
            "syn_yoy": float((syn.loc[y] / syn.loc[y - 1] - 1.0) * 100.0),
        })
    return pd.DataFrame(rows).set_index("year")


def plot_income_waterfall(income_csv: Path, out_dir: Path, dpi: int = 300) -> list[Path]:
    s = compute_series(income_csv)

    g13 = float(s.loc[2013, "gap"])                       # -197.52
    d14_19 = float(s.loc[2019, "gap"] - g13)              # -449.29
    d20 = float(s.loc[2020, "gap"] - s.loc[2019, "gap"])  # -575.93
    d21_23 = float(s.loc[2023, "gap"] - s.loc[2020, "gap"])  # +127.24
    g23 = float(s.loc[2023, "gap"])                       # -1095.49

    pct_pre = g13 / g23 * 100.0
    pct_1419 = d14_19 / g23 * 100.0
    pct_20 = d20 / g23 * 100.0
    pct_2123 = d21_23 / g23 * 100.0
    pct_pre_plus_cov = pct_pre + pct_20

    print("=== VERIFIED INCOME WATERFALL (FROM CSV) ===")
    print(f"  2011 Base Gap:         {s.loc[2011, 'gap']:+8.2f}")
    print(f"  Pre-Modi 2013 Total:   {g13:+8.2f} ({pct_pre:5.1f}%)")
    print(f"  Pre-COVID 2014–2019:   {d14_19:+8.2f} ({pct_1419:5.1f}%)")
    print(f"  Single-Yr COVID 2020:  {d20:+8.2f} ({pct_20:5.1f}%)")
    print(f"  Post-COVID 2021–2023:  {d21_23:+8.2f} ({pct_2123:+5.1f}%)")
    print(f"  2023 Headline Gap:     {g23:+8.2f} (100.0%) | Pre-Modi + COVID = {pct_pre_plus_cov:.1f}%")

    fig = plt.figure(figsize=(14.4, 9.8), facecolor=BG)
    # Use two clean GridSpecs so Panel A spans full width while Panel B has generous left room for labels
    gs_top = gridspec.GridSpec(1, 1, left=0.085, right=0.975, top=0.865, bottom=0.495)
    gs_bot = gridspec.GridSpec(1, 2, width_ratios=[1.05, 1.25], wspace=0.26, left=0.145, right=0.975, top=0.395, bottom=0.095)

    # =========================================================================
    # PANEL A: YEAR-BY-YEAR 2011–2023 WATERFALL
    # =========================================================================
    ax1 = fig.add_subplot(gs_top[0, 0])
    style_ax(ax1, "y")

    years = list(range(2011, 2024))
    bar_labels = (
        ["2011\nBase"]
        + [str(y) for y in range(2012, 2020)]
        + ["2020\nCOVID"]
        + [str(y) for y in range(2021, 2024)]
        + ["2023\nNet Gap"]
    )
    x_pos = np.arange(len(bar_labels))

    ax1.axvspan(-0.5, 2.5, color=AMBER_LT, alpha=0.38, zorder=0)
    ax1.axvspan(8.5, 9.5, color=CRIMSON_LT, alpha=0.65, zorder=0)
    ax1.axvspan(9.5, 12.5, color=BLUE_LT, alpha=0.55, zorder=0)
    ax1.axhline(0.0, color=NAVY, linewidth=1.15, zorder=3)
    ax1.axvline(2.5, color=NAVY, linestyle="--", linewidth=1.3, zorder=3)

    ax1.text(
        1.0, 130, f"Pre-Modi UPA-II (2011–2013)\nCumulative: −${abs(g13):.2f} ({pct_pre:.1f}%)",
        ha="center", va="center", fontsize=8.1, fontweight="bold", color=AMBER,
        bbox=dict(boxstyle="round,pad=0.30", facecolor="#FFFBEB", edgecolor="#F59E0B", lw=0.8),
    )
    ax1.text(
        2.62, 130, "May 26, 2014:\nModi inaugurated", ha="left", va="center",
        fontsize=7.9, fontweight="bold", color=NAVY,
    )
    ax1.text(
        9.0, 130, f"Single-Year Lockdown\n−${abs(d20):.2f} ({pct_20:.1f}%)",
        ha="center", va="center", fontsize=8.1, fontweight="bold", color=CRIMSON_DK,
        bbox=dict(boxstyle="round,pad=0.30", facecolor="#FEF2F2", edgecolor=CRIMSON, lw=0.9),
    )
    ax1.text(
        11.0, 130, f"Post-COVID Outperformance\n+${d21_23:.2f} (3 straight yrs)",
        ha="center", va="center", fontsize=8.1, fontweight="bold", color=COBALT,
        bbox=dict(boxstyle="round,pad=0.30", facecolor="#EFF6FF", edgecolor=COBALT, lw=0.8),
    )

    running = 0.0
    for idx, y in enumerate(years):
        val = float(s.loc[y, "delta_gap"])
        start = 0.0 if y == 2011 else running
        end = start + val
        bottom = min(start, end)
        height = abs(val)

        if y <= 2013:
            col = AMBER
        elif y == 2020:
            col = CRIMSON
        elif val >= 0:
            col = COBALT
        else:
            col = ROSE_MID

        ax1.bar(
            idx, height, bottom=bottom, width=0.62, color=col,
            edgecolor=NAVY if y == 2020 else "none", linewidth=0.8, zorder=4,
        )
        ax1.plot([idx + 0.31, idx + 0.69], [end, end], color="#94A3B8", linestyle=":", linewidth=0.9, zorder=3)

        lbl = f"+${val:.0f}" if val >= 0 else f"−${abs(val):.0f}"
        if y == 2011:
            ax1.text(idx, end - 26, f"−${abs(val):.1f}", ha="center", va="top", fontsize=7.6, fontweight="bold", color=AMBER)
        elif y == 2020:
            ax1.text(
                idx, (start + end) / 2.0, f"−${abs(val):.0f}\n({pct_20:.1f}%)",
                ha="center", va="center", fontsize=8.4, fontweight="bold", color="white", zorder=5,
            )
        elif y == 2021:
            ax1.text(idx, end + 24, f"+${val:.0f}", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=COBALT)
        elif y == 2022:
            ax1.text(idx, end + 24, f"+${val:.1f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=COBALT)
        elif y == 2023:
            ax1.text(idx, end + 72, f"+${val:.1f}", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=COBALT)
            ax1.plot([idx, idx], [end + 10, end + 64], color=COBALT, lw=0.75, ls="-", zorder=3)
        elif val >= 0:
            ax1.text(idx, end + 22, lbl, ha="center", va="bottom", fontsize=8.0, fontweight="bold", color=COBALT)
        else:
            ax1.text(
                idx, end - 22, lbl, ha="center", va="top", fontsize=7.9, fontweight="bold",
                color=AMBER if y <= 2013 else CRIMSON_DK,
            )

        running = end

    net_idx = len(bar_labels) - 1
    ax1.bar(net_idx, abs(g23), bottom=g23, width=0.66, color=NAVY, zorder=4)
    ax1.text(net_idx, g23 - 26, f"−${abs(g23):,.2f}", ha="center", va="top", fontsize=8.6, fontweight="bold", color=NAVY)
    ax1.text(net_idx, g23 / 2.0, "2023\nNet Gap", ha="center", va="center", fontsize=7.8, fontweight="bold", color="white", zorder=5)

    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(bar_labels, fontsize=8.4, fontweight="bold", color=TEXT)
    ax1.set_xlim(-0.6, net_idx + 0.6)
    ax1.set_ylim(-1370, 245)
    ax1.set_ylabel("India minus Synthetic India\n(PWT Real GDP/cap, USD)", fontsize=8.8, color=MUTED)
    ax1.set_title(
        "A. Year-by-Year Income Gap Waterfall (2011–2023): Pre-Modi Slowdown + Single-Year 2020 COVID Shock vs. 2021–2023 Recovery",
        fontsize=10.1, fontweight="bold", color=NAVY, loc="left", pad=8,
    )

    # =========================================================================
    # PANEL B: FOUR-REGIME ATTRIBUTION SUMMARY
    # =========================================================================
    ax2 = fig.add_subplot(gs_bot[0, 0])
    style_ax(ax2, "x")
    reg_labels = [
        "Pre-Modi Inherited\n(2011–2013)",
        "Pre-COVID Era\n(2014–2019)",
        "Single-Year COVID\n(2020 Lockdown)",
        "Post-COVID Recovery\n(2021–2023)",
        "Net 2023 Headline\n(Sum of 4 Blocks)",
    ]
    reg_vals = [g13, d14_19, d20, d21_23, g23]
    reg_pcts = [pct_pre, pct_1419, pct_20, pct_2123, 100.0]
    reg_cols = [AMBER, ROSE_MID, CRIMSON, COBALT, NAVY]
    ry = np.arange(len(reg_labels))

    ax2.axvline(0.0, color=NAVY, linewidth=1.1, zorder=3)
    ax2.barh(ry, reg_vals, height=0.58, color=reg_cols, zorder=4)

    for i, (v, pct) in enumerate(zip(reg_vals, reg_pcts)):
        if v >= 0:
            ax2.text(v + 24, i, f"+${v:.2f} ({pct:+.1f}%)", va="center", ha="left",
                     fontsize=8.2, fontweight="bold", color=COBALT)
        else:
            txt = f"−${abs(v):,.2f} ({pct:.1f}%)" if i < 4 else f"−${abs(v):,.2f} (100%)"
            if abs(v) > 650:
                ax2.text(v + 28, i, txt, va="center", ha="left", fontsize=8.3, fontweight="bold", color="white", zorder=5)
            else:
                ax2.text(v - 24, i, txt, va="center", ha="right", fontsize=8.2, fontweight="bold",
                         color=AMBER if i == 0 else CRIMSON_DK)

    ax2.set_yticks(ry)
    ax2.set_yticklabels(reg_labels, fontsize=8.3, fontweight="bold", color=TEXT)
    ax2.invert_yaxis()
    ax2.set_xlim(-1260, 520)
    ax2.set_xlabel("Contribution to 2023 Gap (USD; Share of −$1,095.49)", fontsize=8.5, color=MUTED)
    ax2.set_title(
        f"B. Regime Attribution: {pct_pre_plus_cov:.1f}% Is Pre-Modi (2013) + COVID (2020)",
        fontsize=9.5, fontweight="bold", color=NAVY, loc="left", pad=8,
    )

    # =========================================================================
    # PANEL C: ANNUAL REAL GDP/CAP GROWTH (INDIA VS. SYNTHETIC INDIA)
    # =========================================================================
    ax3 = fig.add_subplot(gs_bot[0, 1])
    style_ax(ax3, "y")
    yrs_arr = np.array(years)
    ax3.axvspan(2020.55, 2023.45, color=BLUE_LT, alpha=0.55, zorder=0)
    ax3.axvspan(2019.55, 2020.45, color=CRIMSON_LT, alpha=0.65, zorder=0)
    ax3.axhline(0.0, color=NAVY, linewidth=1.0, zorder=2)
    ax3.axvline(2013.5, color=NAVY, linestyle="--", linewidth=1.1, zorder=2)

    ax3.plot(yrs_arr, s["ind_yoy"].values, color=COBALT, lw=2.5, marker="o", ms=5.6,
             label="India Actual YoY Growth (%)", zorder=5)
    ax3.plot(yrs_arr, s["syn_yoy"].values, color=SLATE, lw=2.1, ls="--", marker="s", ms=4.6,
             label="Grier Synthetic India YoY Growth (%)", zorder=4)

    # Clean non-overlapping annotations
    ax3.annotate(
        "2014: India accelerates (+1.7% to +2.9%),\nwhile ETH (+15.6%) & BGD (+8.9%)\npull Synthetic to +6.4%",
        xy=(2014, float(s.loc[2014, "syn_yoy"])), xytext=(2014.3, 12.1),
        fontsize=7.5, color=TEXT, ha="left", va="center",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#B8CFE2", lw=0.8),
        arrowprops=dict(arrowstyle="->", color=SLATE, lw=0.9),
    )
    ax3.annotate(
        "2020 COVID Asymmetry:\nIndia −4.0% vs. Synth +3.5%",
        xy=(2020, float(s.loc[2020, "ind_yoy"])), xytext=(2014.0, -4.3),
        fontsize=7.8, fontweight="bold", color=CRIMSON_DK, ha="left", va="center",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#FEF2F2", edgecolor=CRIMSON, lw=0.85),
        arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=1.0),
    )
    ax3.text(
        2022.0, 14.5, "India beats Synthetic\n2021, 2022 & 2023",
        ha="center", va="center", fontsize=7.8, fontweight="bold", color=COBALT,
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#EFF6FF", edgecolor=COBALT, lw=0.85),
    )

    ax3.set_xticks(yrs_arr)
    ax3.set_xticklabels([str(y)[2:] for y in years], fontsize=8.3, fontweight="bold")
    ax3.set_xlabel("Calendar Year (2011–2023)", fontsize=8.5, color=MUTED)
    ax3.set_ylabel("Real GDP/cap YoY Growth (%)", fontsize=8.5, color=MUTED)
    ax3.set_ylim(-6.5, 16.8)
    ax3.set_title("C. Annual YoY Growth: Asymmetric 2020 Drop & 2021–2023 Outperformance",
                  fontsize=9.5, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax3.legend(loc="upper left", frameon=True, facecolor=BG, edgecolor="#C8DBEC", fontsize=7.6)

    fig.suptitle(
        "Anatomy of Grier & Grier's −$1,095 Income Shortfall: Pre-Modi Baseline & COVID-19 Asymmetry (2011–2023)",
        fontsize=12.8, fontweight="bold", color=NAVY, x=0.5, y=0.962,
    )
    fig.text(
        0.5, 0.922,
        "Exact reconstruction from data/income_panel.csv (PWT 11.0 rgdpe/pop) using Grier & Grier's October 2026 main weights: 36.3% Ethiopia + 31.3% Bangladesh + 26.2% China + 5.6% Pakistan + 0.6% South Korea.",
        ha="center", fontsize=8.5, color=MUTED, style="italic",
    )
    fig.text(
        0.085, 0.018,
        "Source: Computed directly from Grier & Grier (2026) replication file data/income_panel.csv. Positive bars/deltas indicate India outperforming Synthetic India.",
        ha="left", fontsize=7.8, color=MUTED,
    )

    out_png = out_dir / "fig_grier_income_waterfall_2011_2023.png"
    out_svg = out_dir / "fig_grier_income_waterfall_2011_2023.svg"
    fig.savefig(out_png, dpi=dpi, facecolor=BG)
    fig.savefig(out_svg, facecolor=BG)
    plt.close(fig)
    print(f"[OK] Wrote {out_png.name} and {out_svg.name}")
    return [out_png, out_svg]


def main() -> None:
    ap = argparse.ArgumentParser(description="Plot 2011–2023 Income Waterfall & YoY Growth Decomposition directly from data/income_panel.csv.")
    ap.add_argument("--income-csv", type=Path, default=None, help="Path to income_panel.csv (auto-detects data/income_panel.csv or ./income_panel.csv).")
    ap.add_argument("--out-dir", type=Path, default=Path("figures"))
    ap.add_argument("--dpi", type=int, default=300)
    args = ap.parse_args()

    csv_path = args.income_csv
    if csv_path is None:
        for cand in (Path("data/income_panel.csv"), Path("income_panel.csv")):
            if cand.exists():
                csv_path = cand
                break
    if csv_path is None or not csv_path.exists():
        raise FileNotFoundError("Could not locate income_panel.csv. Pass --income-csv /path/to/income_panel.csv.")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    plot_income_waterfall(csv_path, args.out_dir, dpi=args.dpi)


if __name__ == "__main__":
    main()
