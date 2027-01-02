#!/usr/bin/env python3
"""Figure 6: WJP 2026 Pool-Matched Split Screen (17/18 pre-2017-18) & Phase 6 Stability."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parent.parent
WJP_JSON = REPO / "outputs" / "grier_audit_wjp_rule_of_law.json"
P6_JSON = REPO / "outputs" / "grier_audit_phase6_extensions.json"
OUT_PNG = REPO / "figures" / "fig_grier_wjp2026_18donor_did_and_loo.png"
OUT_SVG = REPO / "figures" / "fig_grier_wjp2026_18donor_did_and_loo.svg"

SHORT_LABELS = {
    "executive_corr_f2_1": "2.1 Executive Corruption",
    "audit_review_f1_3": "1.3 Audit & Review",
    "judicial_corr_f2_2": "2.2 Judicial Corruption",
    "corruption_f2": "Factor 2: Absence of Corruption",
    "civil_justice_f7": "Factor 7: Civil Justice",
    "overall_rol": "Overall Rule of Law Score",
    "civil_corr_f7_3": "7.3 Civil Justice Corruption",
    "civil_no_gov_inf_f7_4": "7.4 Civil: No Gov. Influence",
    "open_gov_f3": "Factor 3: Open Government",
    "legislative_checks_f1_1": "1.1 Legislative Checks",
    "constraints_f1": "Factor 1: Gov. Constraints",
    "crim_no_gov_inf_f8_6": "8.6 Criminal: No Gov. Influence",
    "fundamental_rights_f4": "Factor 4: Fundamental Rights",
    "criminal_justice_f8": "Factor 8: Criminal Justice",
    "crim_corr_f8_5": "8.5 Criminal System Corruption",
    "judicial_checks_f1_2": "1.2 Judicial Checks",
}


def main():
    wjp = json.loads(WJP_JSON.read_text(encoding="utf-8"))
    p6 = json.loads(P6_JSON.read_text(encoding="utf-8"))

    metrics = wjp["metrics"]
    items = sorted(
        [(SHORT_LABELS.get(k, v["label"]), float(v["did_mean"])) for k, v in metrics.items()],
        key=lambda x: x[1],
    )
    labels_a = [x[0] for x in items]
    vals_a = [x[1] for x in items]

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CBD5E1"})
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(15.5, 7.2), gridspec_kw={"width_ratios": [1.28, 1.0]}
    )
    fig.patch.set_facecolor("white")

    # Panel A: 16-metric split screen
    y_a = np.arange(len(items))
    colors_a = ["#0B4F93" if v >= 0 else "#C0392B" for v in vals_a]
    ax1.axvspan(-0.115, 0, color="#FDF2F2", alpha=0.55, zorder=0)
    ax1.axvspan(0, 0.085, color="#EFF6FF", alpha=0.55, zorder=0)
    ax1.axvline(0, color="#1E293B", lw=1.1, zorder=2)
    ax1.barh(y_a, vals_a, height=0.66, color=colors_a, zorder=3)
    for y, v in zip(y_a, vals_a):
        if v >= 0:
            ax1.text(v + 0.0022, y, f"{v:+.4f}", va="center", ha="left", fontsize=8.5, color="#0F172A")
        else:
            ax1.text(v - 0.0022, y, f"{v:+.4f}", va="center", ha="right", fontsize=8.5, color="#0F172A")
    ax1.set_yticks(y_a)
    ax1.set_yticklabels(labels_a, fontsize=9)
    ax1.set_xlim(-0.115, 0.085)
    ax1.grid(axis="x", linestyle=":", alpha=0.5, zorder=1)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_xlabel("Difference-in-Differences: (India Δ 2015→2026) − (17-Donor Mean Δ)", fontsize=9.2, color="#334155")
    ax1.set_title(
        "A. 16-Metric Split Screen (2015–2026, 17/18 Donors; BEN missing pre-2017–18)",
        fontsize=10.8, fontweight="bold", loc="left", pad=10, color="#0F172A",
    )

    # Panel B: Multi-window & 17-donor active LOO
    rol_w = p6["wjp_rol_sensitivity"]["windows"]
    f2_w = p6["wjp_corruption_sensitivity"]["windows"]
    rol_loo = [v for k, v in p6["wjp_rol_sensitivity"]["loo_2015_2026_did"].items() if k != "drop_BEN"]
    f2_loo = [v for k, v in p6["wjp_corruption_sensitivity"]["loo_2015_2026_did"].items() if k != "drop_BEN"]

    rows_b = [
        ("Overall ROL\n(2021–2026; n=18)", rol_w["2021_2026"]["did_mean"], "#C0392B", None),
        ("Overall ROL\n(2015–2026 + 17 LOO)", rol_w["2015_2026"]["did_mean"], "#C0392B", rol_loo),
        ("Overall ROL\n(2014–2026; n=17)", rol_w["2014_2026"]["did_mean"], "#1D5B9B", None),
        ("Corruption F2\n(2021–2026; n=18)", f2_w["2021_2026"]["did_mean"], "#268075", None),
        ("Corruption F2\n(2015–2026 + 17 LOO)", f2_w["2015_2026"]["did_mean"], "#268075", f2_loo),
        ("Corruption F2\n(2014–2026; n=17)", f2_w["2014_2026"]["did_mean"], "#268075", None),
    ]
    y_b = np.arange(len(rows_b))
    ax2.axvspan(-0.025, 0, color="#FDF2F2", alpha=0.55, zorder=0)
    ax2.axvspan(0, 0.095, color="#EFF6FF", alpha=0.55, zorder=0)
    ax2.axvline(0, color="#1E293B", lw=1.1, zorder=2)

    loo_plotted = False
    for y, (_, val, col, loo_vals) in zip(y_b, rows_b):
        ax2.barh(y, val, height=0.52, color=col, zorder=3)
        if loo_vals is not None:
            ax2.scatter(
                loo_vals, [y] * len(loo_vals),
                facecolors="white", edgecolors="#0F172A", s=24, lw=1.0, zorder=5,
                label="17 Active Leave-One-Out DiDs (2015–2026)" if not loo_plotted else None,
            )
            loo_plotted = True
            lo, hi = min(loo_vals), max(loo_vals)
            # Place label cleanly to the right of zero/dots so it never collides with markers
            x_txt = max(hi, val, 0.0) + 0.0032
            ax2.text(x_txt, y, f"{val:+.4f} [LOO: {lo:+.4f}..{hi:+.4f}]", va="center", ha="left", fontsize=8.3, color="#0F172A")
        else:
            if val >= 0:
                ax2.text(val + 0.0022, y, f"{val:+.4f}", va="center", ha="left", fontsize=8.5, color="#0F172A")
            else:
                ax2.text(val - 0.0020, y, f"{val:+.4f}", va="center", ha="right", fontsize=8.5, color="#0F172A")

    ax2.set_yticks(y_b)
    ax2.set_yticklabels([r[0] for r in rows_b], fontsize=8.8)
    ax2.set_xlim(-0.025, 0.095)
    ax2.grid(axis="x", linestyle=":", alpha=0.5, zorder=1)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.set_xlabel("Difference-in-Differences (Positive = India Outperforms)", fontsize=9.2, color="#334155")
    ax2.set_title("B. Phase 6 Window & Leave-One-Out Stability", fontsize=10.8, fontweight="bold", loc="left", pad=10, color="#0F172A")
    ax2.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.2)

    fig.suptitle(
        "WJP Rule of Law Index 2026: Pool-Matched Split Screen & Phase 6 Robustness",
        fontsize=14, fontweight="bold", y=0.975, color="#0F172A",
    )
    fig.text(
        0.5, 0.935,
        "Across Grier & Grier's governance pool (17/18 in WJP pre-2017–18; BEN enters post-2017–18), India leads on Corruption, Audit & Civil Justice while trailing on Judicial Checks & Criminal Justice.",
        ha="center", fontsize=9.2, style="italic", color="#475569",
    )
    fig.text(
        0.5, 0.015,
        "Source: WJP Rule of Law Index 2026 Historical Data (17/18 matched pre-2017–18; window 2015–2026 ≠ 2013–2023 WGI/CPI). Exact rank floor = 1/18 (0.0556) for 2014/2015–2026; 1/19 (0.0526) for 2021–2026.",
        ha="center", fontsize=8.2, color="#475569",
    )
    plt.tight_layout(rect=[0.0, 0.04, 1.0, 0.905])
    fig.savefig(OUT_PNG, dpi=300)
    fig.savefig(OUT_SVG)
    plt.close(fig)
    print("[SAVED] Figure 6 PNG + SVG (pool-matched 17/18, clean Panel B labels)")


if __name__ == "__main__":
    main()
