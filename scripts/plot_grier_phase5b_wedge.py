#!/usr/bin/env python3
"""Generate Figure 5 (PNG + SVG) from Phase 5B JSON and 19-country CSV."""

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams["svg.fonttype"] = "path"
plt.rcParams["text.parse_math"] = False


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase5b-json", type=Path, default=Path("outputs/grier_audit_phase5b_pwt11_referee_check.json"))
    ap.add_argument("--decomp-csv", type=Path, default=Path("outputs/pwt11_19country_rgdpe_vs_rgdpna_decomposition.csv"))
    ap.add_argument("--out-dir", type=Path, default=Path("figures"))
    ap.add_argument("--dpi", type=int, default=300)
    args = ap.parse_args()

    data = json.loads(args.phase5b_json.read_text(encoding="utf-8"))
    dec = pd.read_csv(args.decomp_csv)

    cal_gaps = data["calibration_rgdpe"]["gaps_2011_2023"]
    na_gaps = data["rgdpna_main_covariate_spec"]["levels_nested"]["gaps_2011_2023"]

    years = sorted(int(y) for y in cal_gaps.keys())
    y_cal = [cal_gaps[str(y)] if str(y) in cal_gaps else cal_gaps[y] for y in years]
    y_na = [na_gaps[str(y)] if str(y) in na_gaps else na_gaps[y] for y in years]
    dec_sorted = dec.sort_values("wedge_rgdpe_minus_rgdpna_pp", ascending=True).reset_index(drop=True)

    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 6.4), gridspec_kw={"width_ratios": [1.05, 1.15]})
    fig.patch.set_facecolor("#FFFFFF")

    ax1.set_facecolor("#FFFFFF")
    ax1.axvspan(2013.5, 2023.4, color="#EFF6FF", alpha=0.55, zorder=0)
    ax1.axvline(2013.5, color="#334155", linestyle="--", linewidth=1.0, zorder=1)
    ax1.axhline(0, color="#0F172A", linewidth=0.9, zorder=1)

    ax1.plot(years, y_cal, marker="o", linewidth=2.4, markersize=5.2, color="#C0392B", label="rgdpe/pop (Nested-V, 2023: -$1,070)")
    ax1.plot(years, y_na, marker="s", linewidth=2.6, markersize=5.2, color="#004C97", label="rgdpna/pop (Nested-V, 2023: +$431)")
    ax1.fill_between(years, y_cal, y_na, where=np.array(y_na) >= np.array(y_cal), color="#93C5FD", alpha=0.18, interpolate=True)

    ax1.annotate(
        "Pre-Modi 2013\n(-$185 vs. -$17)",
        xy=(2013, -185),
        xytext=(2011.2, -640),
        arrowprops=dict(arrowstyle="->", color="#475569", lw=1.0),
        fontsize=8.3,
        color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.3", fc="#FFFFFF", ec="#CBD5E1"),
    )
    ax1.annotate(
        "2020 COVID\nlockdown dip",
        xy=(2020, -1199),
        xytext=(2016.8, -1380),
        arrowprops=dict(arrowstyle="->", color="#991B1B", lw=1.0),
        fontsize=8.3,
        color="#7F1D1D",
        bbox=dict(boxstyle="round,pad=0.3", fc="#FEF2F2", ec="#FCA5A5"),
    )
    ax1.text(2013.7, 520, "Post-2014", fontsize=8.5, color="#334155", fontweight="bold")
    ax1.set_title("A. Exact 10-Predictor Spec: Gap Path (2011–2023)", fontsize=11.0, fontweight="bold", color="#0F172A", loc="left", pad=10)
    ax1.set_xlabel("Year", fontsize=9.2, color="#334155")
    ax1.set_ylabel("India − Synthetic India (USD per capita)", fontsize=9.2, color="#334155")
    ax1.set_xticks(years)
    ax1.set_xticklabels([str(y) for y in years], rotation=35, fontsize=8.3)
    ax1.set_xlim(2010.6, 2023.5)
    ax1.set_ylim(-1520, 680)
    ax1.grid(axis="y", linestyle=":", alpha=0.55, color="#94A3B8")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="lower left", frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", fontsize=8.2)

    ax2.set_facecolor("#FFFFFF")
    ax2.axvspan(0, 92, color="#FEF2F2", alpha=0.30, zorder=0)
    ax2.axvspan(-32, 0, color="#EFF6FF", alpha=0.35, zorder=0)

    isos = dec_sorted["iso3code"].tolist()
    wedges = dec_sorted["wedge_rgdpe_minus_rgdpna_pp"].tolist()
    weights = dec_sorted["grier_main_weight"].tolist()

    colors = [
        "#0F766E" if iso == "IND"
        else "#C0392B" if iso in ("ETH", "BGD")
        else "#D97706" if w > 0
        else "#64748B" if val >= 0
        else "#004C97"
        for iso, val, w in zip(isos, wedges, weights)
    ]
    bars = ax2.barh(isos, wedges, color=colors, height=0.70, edgecolor="none", zorder=2)
    ax2.axvline(0, color="#0F172A", linewidth=0.9, zorder=3)

    for bar, iso, val, w in zip(bars, isos, wedges, weights):
        tag = f" ({w*100:.1f}%w)" if w >= 0.005 else (" (IND)" if iso == "IND" else "")
        if val >= 0:
            ax2.text(val + 1.2, bar.get_y() + bar.get_height() / 2, f"+{val:.1f} pp{tag}", va="center", ha="left", fontsize=7.8, color="#0F172A")
        else:
            ax2.text(val - 1.2, bar.get_y() + bar.get_height() / 2, f"{val:.1f} pp{tag}", va="center", ha="right", fontsize=7.8, color="#0F172A")

    ax2.set_title("B. 19-Country Growth Wedge: rgdpe% − rgdpna% (2013–2023)", fontsize=11.0, fontweight="bold", color="#0F172A", loc="left", pad=10)
    ax2.set_xlabel("Percentage-Point Wedge (positive = rgdpe inflates growth vs. rgdpna)", fontsize=9.0, color="#334155")
    ax2.set_xlim(-32, 92)
    ax2.tick_params(axis="y", labelsize=8.6)
    ax2.grid(axis="x", linestyle=":", alpha=0.55, color="#94A3B8")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.suptitle("Phase 5B Referee Check: Exact Covariate Reversal & PWT 11.0 Valuation Wedge", fontsize=13.2, fontweight="bold", color="#0F172A", y=0.97)
    fig.text(
        0.5, 0.925,
        "Grier & Grier's exact 10-predictor nested-V spec on PWT 11.0 flips from -$1,070 (rgdpe/pop) to +$431 (rgdpna/pop) as ETH (+60.3 pp) & BGD (+20.6 pp) valuation wedges drop out.",
        ha="center", fontsize=8.8, style="italic", color="#475569",
    )
    fig.text(
        0.5, 0.012,
        "Source: PWT 11.0 (Constant 2021 USD), outputs/grier_audit_phase5b_pwt11_referee_check.json & decomposition CSV. Labels in (B) show Grier main donor weights >= 0.5%.",
        ha="center", fontsize=8.0, color="#475569",
    )

    args.out_dir.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(rect=[0, 0.035, 1, 0.90])
    plt.savefig(args.out_dir / "fig_grier_phase5b_covariate_and_wedge.png", dpi=args.dpi)
    plt.savefig(args.out_dir / "fig_grier_phase5b_covariate_and_wedge.svg")
    plt.close()
    print("[SAVED] Figure 5 PNG + SVG")


if __name__ == "__main__":
    main()
