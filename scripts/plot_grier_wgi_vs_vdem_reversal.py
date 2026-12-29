#!/usr/bin/env python3
"""
Standalone Publication Figure Generator — Forensic Re-Audit of Grier & Grier (2026)

Reads your Phase 4B WGI audit JSON (and optionally Phase 1-3 & Phase 4A WDI JSONs)
to produce publication-ready 300-DPI PNG and vector SVG figures:

  1. fig_grier_wgi_vs_vdem_reversal.{png,svg}
     - Panel A: WGI 2024 vs. WGI 2026 Demeaned SCM 2023 Gaps (WGI z-score units, higher = better)
     - Panel B: Grier & Grier V-Dem PPSYNTH 2023 Proxy Gaps (V-Dem 0-1 units, sign-aligned: higher = better)
     - Panel C: Retroactive 2023 Vintage Revision Shock (WGI 2026 minus WGI 2024), India vs. 18-Donor Median

  2. fig_grier_income_pwt_vs_wdi.{png,svg} (generated automatically when Phase 1-3 & 4A JSONs are found)
     - Panel A: 2023 India vs. Synthetic Income Gap (%) across PWT 11.0 and World Bank WDI specifications
     - Panel B: Exact Permutation p-values (Phipson & Smyth 2010) vs. 5% significance threshold

Usage (from modi-promises-replication or any folder containing the JSON files):
    python3 plot_grier_wgi_vs_vdem_reversal.py
    python3 plot_grier_wgi_vs_vdem_reversal.py --wgi-json grier_audit_phase4b_local_wgi.json --out-dir .
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np

# Institutional Editorial Palette
BG         = "#FAFCFF"
NAVY       = "#002244"
COBALT     = "#00539B"
CYAN       = "#009FDA"
TEAL       = "#1D6F8A"
LIGHT_BLUE = "#8FBCE0"
CRIMSON    = "#C83E37"
CRIMSON_DK = "#991B1B"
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
    ax.tick_params(colors=TEXT, labelsize=8.8)
    if grid_axis in ("x", "y", "both"):
        ax.grid(axis=grid_axis, linestyle=":", linewidth=0.8, color=GRID, alpha=0.95)
        ax.set_axisbelow(True)


def plot_wgi_vs_vdem(wgi_json_path: Path, out_dir: Path, dpi: int = 300) -> list[Path]:
    """Generate 3-panel WGI vs. V-Dem Reversal & 2023 Vintage Shift figure."""
    data = json.loads(wgi_json_path.read_text(encoding="utf-8"))
    vs = data["vintage_shifts_2023"]
    w24 = data["scm_audit"]["wgi2024"]
    w26 = data["scm_audit"]["wgi2026"]

    # Order dimensions from strongest state-capacity outperformance to rights/voice
    dims = ["GE", "RQ", "PV", "RL", "CC", "VA"]
    wgi_labels = [
        "Gov. Effectiveness (GE)",
        "Regulatory Quality (RQ)",
        "Political Stability (PV)",
        "Rule of Law (RL)",
        "Control of Corruption (CC)",
        "Voice & Accountability (VA)",
    ]
    vdem_labels = [
        "Polyarchy (v2x_polyarchy)",
        "Equal Protection (eqprotec)",
        "Judicial Constr. (v2x_jucon)",
        "Equality Before Law (rol)",
        "Corruption Control (−v2x_corr)*",
        "Freedom of Expr. (freexp)",
    ]

    g24 = [w24[d]["demeaned_scm"]["gap_2023"] for d in dims]
    p24 = [w24[d]["demeaned_scm"]["p_exact"] for d in dims]
    g26 = [w26[d]["demeaned_scm"]["gap_2023"] for d in dims]
    p26 = [w26[d]["demeaned_scm"]["p_exact"] for d in dims]

    # Sign-align Grier V-Dem proxies so positive ALWAYS = better governance (invert v2x_corr)
    gv_aligned = [
        (-w26[d]["grier_vdem_proxy_2023_gap"] if d == "CC" else w26[d]["grier_vdem_proxy_2023_gap"])
        for d in dims
    ]

    sh_ind = [vs[d]["india_shift_26_minus_24"] for d in dims]
    sh_don = [vs[d]["donor_18_median_shift"] for d in dims]

    fig = plt.figure(figsize=(13.6, 9.2), facecolor=BG)
    gs = gridspec.GridSpec(
        2, 2, height_ratios=[1.42, 1.0], width_ratios=[1.25, 1.0],
        hspace=0.46, wspace=0.48, left=0.17, right=0.97, top=0.835, bottom=0.10
    )

    # ---- Panel A: WGI 2024 vs. WGI 2026 Demeaned SCM (Exact Grier 18-Donor Pool) ----
    ax1 = fig.add_subplot(gs[0, 0])
    style_ax(ax1, "x")
    y = np.arange(len(dims))
    h = 0.34

    ax1.axvspan(0, 1.02, color=PALE_POS, alpha=0.45, zorder=0)
    ax1.axvspan(-1.02, 0, color=PALE_NEG, alpha=0.45, zorder=0)
    ax1.axvline(0.0, color=NAVY, linewidth=1.2, zorder=3)

    ax1.barh(y - h / 2, g24, height=h, color=COBALT, label="WGI 2024 Vintage (Demeaned SCM)", zorder=4)
    ax1.barh(y + h / 2, g26, height=h, color=CYAN, label="WGI 2026 Vintage (Demeaned SCM)", zorder=4)

    for i, (v4, pv4, v6, pv6) in enumerate(zip(g24, p24, g26, p26)):
        ax1.text(
            v4 + (0.022 if v4 >= 0 else -0.022), i - h / 2,
            f"{v4:+.2f} (p={pv4:.2f})", va="center",
            ha="left" if v4 >= 0 else "right", fontsize=7.8, fontweight="bold", color=NAVY,
        )
        ax1.text(
            v6 + (0.022 if v6 >= 0 else -0.022), i + h / 2,
            f"{v6:+.2f} (p={pv6:.2f})", va="center",
            ha="left" if v6 >= 0 else "right", fontsize=7.8, fontweight="bold", color=TEAL,
        )

    ax1.set_yticks(y)
    ax1.set_yticklabels(wgi_labels, fontsize=8.8, fontweight="bold", color=TEXT)
    ax1.set_ylim(6.25, -0.58)
    ax1.set_xlim(-0.98, 0.98)
    ax1.set_xlabel("2023 India minus Synthetic Gap (WGI SD Units; Positive = Better)", fontsize=8.6, color=MUTED)
    ax1.set_title(
        "A. World Bank WGI Demeaned SCM (18-Donor Pool)\nZero dimensions p < 0.05; 5 of 6 positive in WGI 2024",
        fontsize=9.5, fontweight="bold", color=NAVY, loc="left", pad=8,
    )
    ax1.legend(loc="lower right", frameon=True, facecolor=BG, edgecolor="#C8DBEC", fontsize=7.7)

    # ---- Panel B: Grier & Grier V-Dem PPSYNTH Proxies (Sign-Aligned) ----
    ax2 = fig.add_subplot(gs[0, 1])
    style_ax(ax2, "x")
    ax2.axvspan(0, 0.12, color=PALE_POS, alpha=0.45, zorder=0)
    ax2.axvspan(-0.58, 0, color=PALE_NEG, alpha=0.45, zorder=0)
    ax2.axvline(0.0, color=NAVY, linewidth=1.2, zorder=3)

    ax2.barh(y, gv_aligned, height=0.50, color=CRIMSON, alpha=0.90, label="Grier & Grier V-Dem PPSYNTH (2023)", zorder=4)
    for i, val in enumerate(gv_aligned):
        ax2.text(
            val - 0.014, i, f"{val:+.3f}",
            va="center", ha="right", fontsize=8.2, fontweight="bold", color=CRIMSON_DK,
        )

    ax2.set_yticks(y)
    ax2.set_yticklabels(vdem_labels, fontsize=8.4, color=TEXT)
    ax2.set_ylim(6.25, -0.58)
    ax2.set_xlim(-0.55, 0.10)
    ax2.set_xlabel("2023 Gap (V-Dem 0–1 Scale; Sign-Aligned: Positive = Better)", fontsize=8.6, color=MUTED)
    ax2.set_title(
        "B. Grier & Grier (2026) V-Dem Counterfactuals\nUniformly negative across all 6 matched pillars",
        fontsize=9.5, fontweight="bold", color=NAVY, loc="left", pad=8,
    )
    ax2.legend(loc="lower left", frameon=True, facecolor=BG, edgecolor="#C8DBEC", fontsize=7.8)

    # ---- Panel C: Retroactive 2023 Vintage Revision Shock (WGI 2026 minus WGI 2024) ----
    ax3 = fig.add_subplot(gs[1, :])
    style_ax(ax3, "y")
    x = np.arange(len(dims))
    w_bar = 0.34
    ax3.axhline(0.0, color=NAVY, linewidth=1.1, zorder=3)

    cols_ind = [CRIMSON if v < -0.10 else NAVY for v in sh_ind]
    ax3.bar(x - w_bar / 2, sh_ind, width=w_bar, color=cols_ind, label="India 2023 Vintage Revision (WGI 2026 − WGI 2024)", zorder=4)
    ax3.bar(x + w_bar / 2, sh_don, width=w_bar, color=LIGHT_BLUE, label="Grier 18-Donor Pool Median 2023 Revision", zorder=4)

    for i, (si, sd) in enumerate(zip(sh_ind, sh_don)):
        ax3.text(
            i - w_bar / 2, si + (0.012 if si >= 0 else -0.014), f"{si:+.3f}",
            ha="center", va="bottom" if si >= 0 else "top",
            fontsize=8.4, fontweight="bold", color=CRIMSON_DK if si < -0.10 else NAVY,
        )
        ax3.text(
            i + w_bar / 2, sd + (0.012 if sd >= 0 else -0.014), f"{sd:+.3f}",
            ha="center", va="bottom" if sd >= 0 else "top",
            fontsize=8.0, color=MUTED,
        )

    ax3.set_xticks(x)
    ax3.set_xticklabels([f"{d}\n({lbl.split(' (')[0]})" for d, lbl in zip(dims, wgi_labels)], fontsize=8.6, fontweight="bold")
    ax3.set_ylim(-0.33, 0.20)
    ax3.set_ylabel("2023 Estimate Shift\n(WGI 2026 − WGI 2024)", fontsize=8.7, color=MUTED)
    ax3.set_title(
        "C. Retroactive 2023 Vintage Revision Shock: WGI 2026 Revised India Downward More Sharply Than the 18-Donor Median on RL, PV & VA",
        fontsize=9.5, fontweight="bold", color=NAVY, loc="left", pad=8,
    )
    ax3.legend(loc="upper center", ncol=2, frameon=True, facecolor=BG, edgecolor="#C8DBEC", fontsize=8.2)

    fig.suptitle(
        "Cross-Index Governance Reversal: World Bank WGI vs. Grier & Grier (2026) V-Dem Results (2023)",
        fontsize=13.0, fontweight="bold", color=NAVY, x=0.5, y=0.968,
    )
    fig.text(
        0.5, 0.926,
        "Exact Grier 18-donor governance pool (1996–2023); *V-Dem v2x_corr inverted so positive = cleaner governance uniformly across Panels A & B. Exact permutation p = rank / N.",
        ha="center", fontsize=8.6, color=MUTED, style="italic",
    )
    fig.text(
        0.17, 0.018,
        "Source: Local WGI 2024 (wgidataset.dta) & WGI 2026 (wgidataset_with_sourcedata-2026.dta) archives; Grier & Grier (2026) replication package (paths_india_synthetic.csv).",
        ha="left", fontsize=7.8, color=MUTED,
    )

    out_png = out_dir / "fig_grier_wgi_vs_vdem_reversal.png"
    out_svg = out_dir / "fig_grier_wgi_vs_vdem_reversal.svg"
    fig.savefig(out_png, dpi=dpi, facecolor=BG)
    fig.savefig(out_svg, facecolor=BG)
    plt.close(fig)
    print(f"[OK] Wrote {out_png.name} and {out_svg.name}")
    return [out_png, out_svg]


def plot_income_refutation(p13_json_path: Path, wdi_json_path: Path, out_dir: Path, dpi: int = 300) -> list[Path]:
    """Generate 2-panel PWT vs. WDI Income Refutation & Exact Inference figure."""
    p13 = json.loads(p13_json_path.read_text(encoding="utf-8"))
    p4a = json.loads(wdi_json_path.read_text(encoding="utf-8"))

    sp = p13["phase1_stress_tests"]
    w_ppp = p4a["phase4a_wdi_gdp"]["NY.GDP.PCAP.PP.KD"]["specs"]
    w_kd = p4a["phase4a_wdi_gdp"]["NY.GDP.PCAP.KD"]["specs"]

    rows = [
        ("PWT 11.0 Log All-Lags\n(All 18 Donors)",              sp["2. Log-Income All-Lags (All 18 — Growth Scale)"]["gap_2023"] * 100, sp["2. Log-Income All-Lags (All 18 — Growth Scale)"]["p_exact"]),
        ("PWT 11.0 Demeaned Log\n(Ferman–Pinto, All 18)",       sp["3. Demeaned Log-Income (Ferman-Pinto 2021, All 18)"]["gap_2023"] * 100, sp["3. Demeaned Log-Income (Ferman-Pinto 2021, All 18)"]["p_exact"]),
        ("PWT 11.0 Symmetric COVID\n(2020-Contracting, n=12)",  sp["7. Symmetric COVID Pool (Only 2020-Contracting Donors, n=12)"]["gap_2023"] * 100, sp["7. Symmetric COVID Pool (Only 2020-Contracting Donors, n=12)"]["p_exact"]),
        ("WDI PPP Log All-Lags\n(Const 2021 $, All 18)",        w_ppp["Log-Income All-Lags (All 18)"]["gap_2023"] * 100, w_ppp["Log-Income All-Lags (All 18)"]["p_exact"]),
        ("WDI PPP Demeaned Log\n(Ferman–Pinto, All 18)",        w_ppp["Demeaned Log (Ferman-Pinto 2021, All 18)"]["gap_2023"] * 100, w_ppp["Demeaned Log (Ferman-Pinto 2021, All 18)"]["p_exact"]),
        ("WDI PPP Demeaned Log\n(Excl. BGD+ETH+MMR, n=15)",     w_ppp["Demeaned Log Excl. BGD+ETH+MMR"]["gap_2023"] * 100, w_ppp["Demeaned Log Excl. BGD+ETH+MMR"]["p_exact"]),
        ("WDI Const-$ Demeaned Log\n(2015 USD, n=17)",          w_kd["Demeaned Log (Ferman-Pinto 2021, All 18)"]["gap_2023"] * 100, w_kd["Demeaned Log (Ferman-Pinto 2021, All 18)"]["p_exact"]),
        ("WDI Const-$ Sym. COVID\n(2020-Contracting, n=11)",    w_kd["Log Symmetric COVID Pool (2020-Contracting)"]["gap_2023"] * 100, w_kd["Log Symmetric COVID Pool (2020-Contracting)"]["p_exact"]),
    ]

    labels = [r[0] for r in rows]
    gaps = [r[1] for r in rows]
    pvals = [r[2] for r in rows]
    y = np.arange(len(rows))

    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(13.2, 6.0), facecolor=BG,
        gridspec_kw={"width_ratios": [1.30, 1.05], "wspace": 0.14},
    )

    style_ax(ax1, "x")
    ax1.axvline(0.0, color=NAVY, linewidth=1.2, zorder=3)
    cols = [CRIMSON if g < 0 else COBALT for g in gaps]
    ax1.barh(y, gaps, height=0.60, color=cols, zorder=4)
    for i, g in enumerate(gaps):
        ax1.text(g + (0.9 if g >= 0 else -0.9), i, f"{g:+.1f}%", va="center",
                 ha="left" if g >= 0 else "right", fontsize=8.4, fontweight="bold",
                 color=NAVY if g >= 0 else CRIMSON_DK)
    ax1.set_yticks(y)
    ax1.set_yticklabels(labels, fontsize=8.4, fontweight="bold", color=TEXT)
    ax1.invert_yaxis()
    ax1.set_xlim(-23, 39)
    ax1.set_xlabel("2023 India vs. Synthetic Income Gap (100 × Log Points ≈ %)", fontsize=8.7, color=MUTED)
    ax1.set_title("A. Sign Reversal Across Estimators & External WDI Data", fontsize=9.8, fontweight="bold", color=NAVY, loc="left", pad=8)

    style_ax(ax2, "x")
    ax2.axvline(0.05, color=CRIMSON, linestyle="--", linewidth=1.5, label="5% exact significance threshold", zorder=3)
    ax2.barh(y, pvals, height=0.60, color=TEAL, zorder=4)
    for i, pv in enumerate(pvals):
        ax2.text(pv + 0.022, i, f"p = {pv:.3f}", va="center", fontsize=8.3, fontweight="bold", color=NAVY)
    ax2.set_yticks(y)
    ax2.set_yticklabels([""] * len(rows))
    ax2.invert_yaxis()
    ax2.set_xlim(0, 1.22)
    ax2.set_xlabel("Exact Permutation p-value (Phipson & Smyth 2010: rank / N)", fontsize=8.7, color=MUTED)
    ax2.set_title("B. Zero Income Specs Reach p < 0.05 (Exact Inference)", fontsize=9.8, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax2.legend(loc="lower right", frameon=True, facecolor=BG, edgecolor="#C8DBEC", fontsize=8.2)

    fig.suptitle(
        "Income Counterfactual Refutation: PWT 11.0 vs. World Bank WDI (Exact Grier 18-Donor Pool, 2023)",
        fontsize=12.4, fontweight="bold", color=NAVY, y=0.965,
    )
    fig.subplots_adjust(left=0.20, right=0.97, top=0.84, bottom=0.14)
    fig.text(
        0.02, 0.025,
        "Source: Grier & Grier (2026) income_panel.csv (PWT 11.0 rgdpe/pop) and World Bank WDI REST API (NY.GDP.PCAP.PP.KD & NY.GDP.PCAP.KD). India ranks #5 of 19 in WDI 2013–2023 growth (+59.9%).",
        fontsize=7.8, color=MUTED,
    )

    out_png = out_dir / "fig_grier_income_pwt_vs_wdi.png"
    out_svg = out_dir / "fig_grier_income_pwt_vs_wdi.svg"
    fig.savefig(out_png, dpi=dpi, facecolor=BG)
    fig.savefig(out_svg, facecolor=BG)
    plt.close(fig)
    print(f"[OK] Wrote {out_png.name} and {out_svg.name}")
    return [out_png, out_svg]


def main() -> None:
    ap = argparse.ArgumentParser(description="Plot WGI vs. V-Dem Reversal & PWT vs. WDI Income Refutation from audit JSONs.")
    ap.add_argument("--wgi-json", type=Path, default=Path("outputs/grier_audit_phase4b_local_wgi.json"))
    ap.add_argument("--p13-json", type=Path, default=Path("outputs/grier_audit_phases1_3_results.json"))
    ap.add_argument("--wdi-json", type=Path, default=Path("outputs/grier_audit_phase4_external_results.json"))
    ap.add_argument("--out-dir", type=Path, default=Path("figures"))
    ap.add_argument("--dpi", type=int, default=300)
    args = ap.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    if not args.wgi_json.exists():
        raise FileNotFoundError(f"Required JSON not found: {args.wgi_json}")

    plot_wgi_vs_vdem(args.wgi_json, args.out_dir, dpi=args.dpi)

    if args.p13_json.exists() and args.wdi_json.exists():
        plot_income_refutation(args.p13_json, args.wdi_json, args.out_dir, dpi=args.dpi)
    else:
        print("[INFO] Optional Phase 1-3 / Phase 4A WDI JSONs not both present; generated WGI vs. V-Dem figure only.")


if __name__ == "__main__":
    main()
