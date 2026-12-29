#!/usr/bin/env python3
"""Generate Figure 7 (PNG + SVG): PWT 11.0 Valuation Prism & Phase 5B LOO / 2004 Placebo Stress Test."""

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams["svg.fonttype"] = "path"
plt.rcParams["text.parse_math"] = False


def fmt_usd(val: float, suffix: str = "") -> str:
    sign = "+" if val >= 0 else "-"
    return f"{sign}${abs(val):,.0f}{suffix}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase5b-json", type=Path, default=Path("outputs/grier_audit_phase5b_pwt11_referee_check.json"))
    ap.add_argument("--phase6-json", type=Path, default=Path("outputs/grier_audit_phase6_extensions.json"))
    ap.add_argument("--decomp-csv", type=Path, default=Path("outputs/pwt11_19country_rgdpe_vs_rgdpna_decomposition.csv"))
    ap.add_argument("--out-dir", type=Path, default=Path("figures"))
    ap.add_argument("--dpi", type=int, default=300)
    args = ap.parse_args()

    p5b = json.loads(args.phase5b_json.read_text(encoding="utf-8"))
    p6 = json.loads(args.phase6_json.read_text(encoding="utf-8"))
    dec = pd.read_csv(args.decomp_csv)

    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.4, 6.7), gridspec_kw={"width_ratios": [1.08, 1.12]})
    fig.patch.set_facecolor("#FFFFFF")

    # Panel A: 19-country rgdpna vs rgdpe growth (Valuation Prism)
    ax1.set_facecolor("#FFFFFF")
    x = dec["rgdpna_growth_13_23_pct"].to_numpy()
    y = dec["rgdpe_growth_13_23_pct"].to_numpy()
    w = dec["grier_main_weight"].to_numpy()
    isos = dec["iso3code"].tolist()

    lims = (-24, 134)
    xx = np.linspace(lims[0], lims[1], 200)
    ax1.fill_between(xx, xx, lims[1], color="#FEF2F2", alpha=0.35, zorder=0)
    ax1.fill_between(xx, lims[0], xx, color="#EFF6FF", alpha=0.35, zorder=0)
    ax1.plot(xx, xx, linestyle="--", color="#334155", linewidth=1.1, zorder=1, label="45° Parity (rgdpe% = rgdpna%)")
    ax1.axhline(0, color="#CBD5E1", linewidth=0.7, zorder=1)
    ax1.axvline(0, color="#CBD5E1", linewidth=0.7, zorder=1)

    for xi, yi, wi, iso in zip(x, y, w, isos):
        if iso in ("ETH", "BGD", "COD", "CHN"):
            ax1.plot([xi, xi], [xi, yi], color="#C0392B" if yi > xi else "#004C97", linewidth=1.3, linestyle=":", zorder=2)

    sizes = [120 + wi * 950 if wi > 0 else (140 if iso == "IND" else 55) for wi, iso in zip(w, isos)]
    colors = [
        "#0F766E" if iso == "IND"
        else "#C0392B" if iso in ("ETH", "BGD")
        else "#D97706" if wi > 0
        else "#64748B"
        for wi, iso in zip(w, isos)
    ]
    ax1.scatter(x, y, s=sizes, c=colors, edgecolor="#0F172A", linewidth=0.8, alpha=0.92, zorder=4)

    offset_labels = {
        "ETH": (16, 2, "left", "ETH (36.3%w)\n+60.3 pp wedge"),
        "BGD": (-16, -2, "right", "BGD (31.3%w)\n+20.6 pp"),
        "CHN": (15, -3, "left", "CHN (26.2%w)\n-9.2 pp"),
        "PAK": (10, -13, "left", "PAK (5.6%w)"),
        "COD": (8, 2, "left", "COD (+41.4 pp)"),
        "VNM": (8, 7, "left", "VNM"),
        "ARG": (0, 9, "center", "ARG"),
        "IDN": (8, -6, "left", "IDN (-10.7 pp)"),
    }
    for xi, yi, iso in zip(x, y, isos):
        if iso == "IND":
            ax1.annotate(
                "IND (-0.4 pp)\nRank #4 rgdpna",
                xy=(xi, yi),
                xytext=(58.0, 35.0),
                arrowprops=dict(arrowstyle="->", color="#0F766E", lw=1.0, shrinkA=2, shrinkB=7),
                fontsize=7.7,
                fontweight="bold",
                color="#0F766E",
                ha="left",
                va="center",
                bbox=dict(boxstyle="round,pad=0.25", facecolor="#FFFFFF", edgecolor="#99F6E4", alpha=0.95),
                zorder=6,
            )
        elif iso in offset_labels:
            dx, dy, ha, txt = offset_labels[iso]
            fw = "bold" if iso in ("ETH", "BGD", "CHN") else "normal"
            col = "#991B1B" if iso in ("ETH", "BGD") else "#1E293B"
            ax1.annotate(
                txt, xy=(xi, yi), xytext=(dx, dy), textcoords="offset points",
                fontsize=7.6, fontweight=fw, color=col, ha=ha, va="center", zorder=6,
            )

    corrs = p6["pwt_wedge_diagnostics"]["correlations_with_wedge"]
    inset = (
        "Phase 6 Wedge Drivers (n = 19)\n"
        f"• Mean wedge: +{p6['pwt_wedge_diagnostics']['wedge_summary']['mean']:.2f} pp\n"
        f"• Terms of Trade (pl_x/pl_m): r = {corrs['tot_plx_plm_chg_13_23_pct']:.3f}\n"
        f"• Output Price Level (pl_gdpo): r = {corrs['pl_gdpo_chg_13_23_pct']:.3f}\n"
        "• Bubble size = Grier donor weight"
    )
    ax1.text(
        0.03, 0.96, inset, transform=ax1.transAxes, va="top", ha="left",
        fontsize=7.6, color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFFFFF", edgecolor="#CBD5E1", alpha=0.95),
    )

    ax1.set_xlim(-22, 108)
    ax1.set_ylim(-24, 134)
    ax1.set_title("A. The Valuation Prism: rgdpna vs. rgdpe Growth (2013–2023)", fontsize=10.8, fontweight="bold", color="#0F172A", loc="left", pad=10)
    ax1.set_xlabel("National-Accounts Real GDP/cap Growth: rgdpna (2013–2023, %)", fontsize=8.9, color="#334155")
    ax1.set_ylabel("Expenditure-PPP GDP/cap Growth: rgdpe (2013–2023, %)", fontsize=8.9, color="#334155")
    ax1.grid(linestyle=":", alpha=0.55, color="#94A3B8")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", fontsize=8.0)

    # Panel B: Phase 5B Robustness, LOO & 2004 UPA In-Time Placebo
    ax2.set_facecolor("#FFFFFF")
    cal = p5b["calibration_rgdpe"]
    main = p5b["rgdpna_main_covariate_spec"]
    loo = p5b["rgdpna_loo_and_placebo"]

    rows = [
        ("Grier Calibration: rgdpe\n(rank 2/19, p_strict=0.056)", cal["gap_last_post"], "#C0392B", fmt_usd(cal["gap_last_post"], " (p=0.105)")),
        ("2004 UPA Placebo: rgdpna\n(2004–2013, rank 2/19!)", loo["intime_placebo_2004_singh"]["gap_last_post"], "#D97706", fmt_usd(loo["intime_placebo_2004_singh"]["gap_last_post"], " (p_strict=0.056)")),
        ("rgdpna Regression-V\n(2013 pre-gap already -$122)", main["levels_regression_v"]["gap_last_post"], "#64748B", fmt_usd(main["levels_regression_v"]["gap_last_post"], " (+$32 net)")),
        ("rgdpna Nested-V: Drop ETH\n(2013 pre-gap already -$81)", loo["drop_ETH"]["gap_last_post"], "#64748B", fmt_usd(loo["drop_ETH"]["gap_last_post"], " (+$57 net)")),
        ("rgdpna Nested-V (Main)\n(RMSPE 40.7 vs 57.5)", main["levels_nested"]["gap_last_post"], "#004C97", fmt_usd(main["levels_nested"]["gap_last_post"], " (p=0.211)")),
        ("rgdpna Nested-V: Drop CHN\n(VNM enters at 22.0%w)", loo["drop_CHN"]["gap_last_post"], "#004C97", fmt_usd(loo["drop_CHN"]["gap_last_post"])),
        ("rgdpna Nested-V: Drop BGD\n(RMSPE 40.9)", loo["drop_BGD"]["gap_last_post"], "#004C97", fmt_usd(loo["drop_BGD"]["gap_last_post"])),
        ("rgdpna Nested-V: Drop PAK\n(RMSPE 55.2)", loo["drop_PAK"]["gap_last_post"], "#0F766E", fmt_usd(loo["drop_PAK"]["gap_last_post"])),
    ]

    labels_b = [r[0] for r in rows]
    vals_b = [r[1] for r in rows]
    cols_b = [r[2] for r in rows]
    ann_b = [r[3] for r in rows]
    y_pos = np.arange(len(rows))

    ax2.axvspan(0, 1280, color="#EFF6FF", alpha=0.40, zorder=0)
    ax2.axvspan(-1920, 0, color="#FEF2F2", alpha=0.35, zorder=0)
    bars = ax2.barh(y_pos, vals_b, color=cols_b, height=0.62, zorder=2)
    ax2.axvline(0, color="#0F172A", linewidth=0.95, zorder=3)

    for bar, v, txt in zip(bars, vals_b, ann_b):
        if v >= 0:
            ax2.text(v + 30, bar.get_y() + bar.get_height() / 2, txt, va="center", ha="left", fontsize=7.8, color="#0F172A", fontweight="bold" if v > 400 else "normal")
        else:
            ax2.text(v - 30, bar.get_y() + bar.get_height() / 2, txt, va="center", ha="right", fontsize=7.8, color="#0F172A", fontweight="bold" if v < -700 else "normal")

    callout = (
        "Additional Nested-V Diagnostics:\n"
        "• Log rgdpna/pop (2023): +5.9% (RMSPE 0.0137, p=0.474)\n"
        "• Covariate V-weight sum: 0.05% (rgdpe) / 0.09% (rgdpna)\n"
        "• Equal-V fails pre-fit (RMSPE 364.2; 2013 gap -$1,112)"
    )
    ax2.text(
        0.02, 0.97, callout, transform=ax2.transAxes, va="top", ha="left",
        fontsize=7.4, color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFFFFF", edgecolor="#CBD5E1", alpha=0.95),
    )

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels_b, fontsize=8.0)
    ax2.set_xlim(-1920, 1280)
    ax2.set_ylim(-0.65, len(rows) + 0.95)
    ax2.set_title("B. Phase 5B LOO Sensitivity & 2004 UPA False-Alarm Placebo", fontsize=10.8, fontweight="bold", color="#0F172A", loc="left", pad=10)
    ax2.set_xlabel("End-of-Window Gap: India − Synthetic India (2021 USD per capita)", fontsize=8.9, color="#334155")
    ax2.grid(axis="x", linestyle=":", alpha=0.55, color="#94A3B8")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.suptitle("Phase 5B & Phase 6 Diagnostics: The Valuation Prism & The 2004 False-Alarm Placebo", fontsize=13.0, fontweight="bold", color="#0F172A", y=0.97)
    fig.text(
        0.5, 0.925,
        "Valuation shifts bend ETH (+60.3 pp) & BGD (+20.6 pp) far above real national-accounts growth, while the same SCM triggers a rank 2/19 crisis alarm on 2004–2013.",
        ha="center", fontsize=8.8, style="italic", color="#475569",
    )
    fig.text(
        0.5, 0.012,
        "Source: PWT 11.0 (Constant 2021 USD), outputs/grier_audit_phase5b_pwt11_referee_check.json, outputs/grier_audit_phase6_extensions.json & decomposition CSV.",
        ha="center", fontsize=8.0, color="#475569",
    )

    args.out_dir.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(rect=[0, 0.035, 1, 0.90])
    plt.savefig(args.out_dir / "fig_grier_phase5b_6_prism_and_placebo.png", dpi=args.dpi)
    plt.savefig(args.out_dir / "fig_grier_phase5b_6_prism_and_placebo.svg")
    plt.close()
    print("[SAVED] Figure 7 PNG + SVG (polished)")


if __name__ == "__main__":
    main()
