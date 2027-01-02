#!/usr/bin/env python3
"""Generate Figure 6 (PNG + SVG): WJP 2026 18-Donor Split Screen & Phase 6 Window/LOO Robustness."""

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["svg.fonttype"] = "path"
plt.rcParams["text.parse_math"] = False


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--wjp-json", type=Path, default=Path("outputs/grier_audit_wjp_rule_of_law.json"))
    ap.add_argument("--p6-json", type=Path, default=Path("outputs/grier_audit_phase6_extensions.json"))
    ap.add_argument("--out-dir", type=Path, default=Path("figures"))
    ap.add_argument("--dpi", type=int, default=300)
    args = ap.parse_args()

    wjp = json.loads(args.wjp_json.read_text(encoding="utf-8"))["metrics"]
    p6 = json.loads(args.p6_json.read_text(encoding="utf-8"))

    labels_map = {
        "audit_review_f1_3": "1.3 Audit & Review",
        "executive_corr_f2_1": "2.1 Executive Corruption",
        "corruption_f2": "Factor 2: Absence of Corruption",
        "civil_justice_f7": "Factor 7: Civil Justice",
        "judicial_corr_f2_2": "2.2 Judicial Corruption",
        "overall_rol": "Overall Rule of Law Score",
        "civil_no_gov_inf_f7_4": "7.4 Civil: No Gov. Influence",
        "legislative_checks_f1_1": "1.1 Legislative Checks",
        "civil_corr_f7_3": "7.3 Civil Justice Corruption",
        "constraints_f1": "Factor 1: Gov. Constraints",
        "open_gov_f3": "Factor 3: Open Government",
        "crim_no_gov_inf_f8_6": "8.6 Criminal: No Gov. Influence",
        "fundamental_rights_f4": "Factor 4: Fundamental Rights",
        "criminal_justice_f8": "Factor 8: Criminal Justice",
        "judicial_checks_f1_2": "1.2 Judicial Checks",
        "crim_corr_f8_5": "8.5 Criminal System Corruption",
    }

    keys = list(labels_map.keys())
    dids = [wjp[k]["did_mean"] for k in keys]
    order = np.argsort(dids)
    names_s = [labels_map[keys[i]] for i in order]
    dids_s = [dids[i] for i in order]
    colors_a = ["#004C97" if v >= 0 else "#C0392B" for v in dids_s]

    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["axes.linewidth"] = 0.8

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.0, 6.6), gridspec_kw={"width_ratios": [1.25, 0.95]})
    fig.patch.set_facecolor("#FFFFFF")

    ax1.set_facecolor("#FFFFFF")
    ax1.axvspan(0, 0.105, color="#EFF6FF", alpha=0.45, zorder=0)
    ax1.axvspan(-0.115, 0, color="#FEF2F2", alpha=0.35, zorder=0)
    bars = ax1.barh(names_s, dids_s, color=colors_a, height=0.68, zorder=2)
    ax1.axvline(0, color="#0F172A", linewidth=0.95, zorder=3)

    for bar, v in zip(bars, dids_s):
        if v >= 0:
            ax1.text(v + 0.0022, bar.get_y() + bar.get_height() / 2, f"+{v:.4f}", va="center", ha="left", fontsize=8.0, color="#0F172A")
        else:
            ax1.text(v - 0.0022, bar.get_y() + bar.get_height() / 2, f"{v:.4f}", va="center", ha="right", fontsize=8.0, color="#0F172A")

    ax1.set_xlim(-0.112, 0.102)
    ax1.set_title("A. 16-Metric Split Screen (2015–2026, 17/18 Donors; BEN missing pre-2017–18)", fontsize=11.0, fontweight="bold", color="#0F172A", loc="left", pad=10)
    ax1.set_xlabel("Difference-in-Differences: (India Δ 2015→2026) − (17-Donor Mean Δ)", fontsize=9.0, color="#334155")
    ax1.tick_params(axis="y", labelsize=8.4)
    ax1.grid(axis="x", linestyle=":", alpha=0.55, color="#94A3B8")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    ax2.set_facecolor("#FFFFFF")
    ax2.axvspan(0, 0.088, color="#EFF6FF", alpha=0.45, zorder=0)
    ax2.axvspan(-0.025, 0, color="#FEF2F2", alpha=0.35, zorder=0)
    ax2.axvline(0, color="#0F172A", linewidth=0.95, zorder=3)

    rol_w = p6["wjp_rol_sensitivity"]["windows"]
    f2_w = p6["wjp_corruption_sensitivity"]["windows"]
    rol_loo = list(p6["wjp_rol_sensitivity"]["loo_2015_2026_did"].values())
    f2_loo = list(p6["wjp_corruption_sensitivity"]["loo_2015_2026_did"].values())

    b_labels = [
        "Overall ROL\n(2021–2026)",
        "Overall ROL\n(2015–2026 + 18 LOO)",
        "Overall ROL\n(2014–2026)",
        "Corruption F2\n(2021–2026)",
        "Corruption F2\n(2015–2026 + 18 LOO)",
        "Corruption F2\n(2014–2026)",
    ]
    b_vals = [
        rol_w["2021_2026"]["did_mean"],
        rol_w["2015_2026"]["did_mean"],
        rol_w["2014_2026"]["did_mean"],
        f2_w["2021_2026"]["did_mean"],
        f2_w["2015_2026"]["did_mean"],
        f2_w["2014_2026"]["did_mean"],
    ]
    b_colors = ["#C0392B" if v < 0 else ("#004C97" if i < 3 else "#0F766E") for i, v in enumerate(b_vals)]
    y_pos = np.arange(len(b_labels))

    bars2 = ax2.barh(y_pos, b_vals, color=b_colors, height=0.52, alpha=0.88, zorder=2)

    ax2.hlines(1, min(rol_loo), max(rol_loo), color="#0F172A", linewidth=2.2, zorder=4)
    ax2.scatter(rol_loo, np.full(len(rol_loo), 1.0), color="#FFFFFF", edgecolor="#0F172A", s=22, zorder=5, label="LOO DiDs (17 donors in WJP) (2015–2026)")
    ax2.hlines(4, min(f2_loo), max(f2_loo), color="#0F172A", linewidth=2.2, zorder=4)
    ax2.scatter(f2_loo, np.full(len(f2_loo), 4.0), color="#FFFFFF", edgecolor="#0F172A", s=22, zorder=5)

    for i, (bar, v) in enumerate(zip(bars2, b_vals)):
        extra = ""
        if i == 1:
            extra = f" [LOO: +{min(rol_loo):.4f}..+{max(rol_loo):.4f}]"
        elif i == 4:
            extra = f" [LOO: +{min(f2_loo):.4f}..+{max(f2_loo):.4f}]"
        if v >= 0:
            x_txt = max(v, max(rol_loo) if i == 1 else (max(f2_loo) if i == 4 else v)) + 0.002
            ax2.text(x_txt, i, f"+{v:.4f}{extra}", va="center", ha="left", fontsize=7.6, color="#0F172A")
        else:
            ax2.text(v - 0.002, i, f"{v:.4f}", va="center", ha="right", fontsize=7.6, color="#0F172A")

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(b_labels, fontsize=8.4)
    ax2.set_xlim(-0.022, 0.088)
    ax2.set_title("B. Phase 6 Window & Leave-One-Out Stability", fontsize=11.0, fontweight="bold", color="#0F172A", loc="left", pad=10)
    ax2.set_xlabel("Difference-in-Differences (Positive = India Outperforms)", fontsize=9.0, color="#334155")
    ax2.grid(axis="x", linestyle=":", alpha=0.55, color="#94A3B8")
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", fontsize=8.0)

    fig.suptitle("WJP Rule of Law Index 2026: 18-Donor Split Screen & Phase 6 Robustness", fontsize=13.2, fontweight="bold", color="#0F172A", y=0.97)
    fig.text(
        0.5, 0.925,
        "Across Grier & Grier's 18-donor governance pool, India outperforms on Audit/Review, Corruption & Civil Justice while trailing on Criminal Justice & Judicial Checks.",
        ha="center", fontsize=8.8, style="italic", color="#475569",
    )
    fig.text(
        0.5, 0.012,
        "Source: WJP Rule of Law Index 2026 Historical Data (17/18 matched in WJP; BEN absent pre-2017–18; window 2015–2026 ≠ 2013–2023 WGI/CPI). Exact rank floor = 1/19 (0.0526).",
        ha="center", fontsize=8.0, color="#475569",
    )

    args.out_dir.mkdir(parents=True, exist_ok=True)
    plt.tight_layout(rect=[0, 0.035, 1, 0.90])
    plt.savefig(args.out_dir / "fig_grier_wjp2026_18donor_did_and_loo.png", dpi=args.dpi)
    plt.savefig(args.out_dir / "fig_grier_wjp2026_18donor_did_and_loo.svg")
    plt.close()
    print("[SAVED] Figure 6 PNG + SVG")


if __name__ == "__main__":
    main()
