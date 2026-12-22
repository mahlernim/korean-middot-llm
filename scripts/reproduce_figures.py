"""Reproduce primary figures (Figs. 1-5), additional figures (Figs. A1-A3), and Figure_Source_Data.xlsx from data/*.csv.

Usage:
  python scripts/reproduce_figures.py --out-dir figures_reproduced
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from reproduce_stats import run_its

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SOURCE_DATA = ROOT / "source_data"

NPG = {
    "OpenAI": "#3C5488",
    "Anthropic": "#E64B35",
    "Google": "#00A087",
    "Qwen": "#C2185B",
    "DeepSeek": "#D9822B",
    "Mistral": "#2B8CBE",
    "Korean API": "#6A3D9A",
    "Korean open-weight": "#6A3D9A",
}

plt.rcParams.update({
    "font.family": ["Arial", "DejaVu Sans"],
    "font.size": 7.5,
    "axes.edgecolor": "#000000",
    "axes.linewidth": 0.6,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def clean_ax(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linestyle=":", alpha=0.4)


def _eco_label(eco: str) -> str:
    return {"KR_API": "Korean API", "KR_LOCAL": "Korean open-weight"}.get(str(eco), str(eco))


def _half_to_year(h: str) -> float:
    return int(h[:4]) + (0.25 if h.endswith("H1") else 0.75)


def export_source_data(out_dir: Path) -> Path:
    """Write a reference workbook inside out_dir without overwriting source_data/Figure_Source_Data.xlsx."""
    out_dir.mkdir(parents=True, exist_ok=True)
    xlsx = out_dir / "reference_source_data.xlsx"

    hg = pd.read_csv(DATA / "summary_human_genres.csv")
    llm = pd.read_csv(DATA / "summary_llm_benchmark.csv")
    cm = pd.read_csv(DATA / "summary_cross_marker_correlations.csv")
    pl = pd.read_csv(DATA / "summary_platforms_longitudinal.csv")
    ghm = pd.read_csv(DATA / "summary_github_monthly.csv")
    lex = pd.read_csv(DATA / "summary_kci_lexical_strata.csv")
    kd = pd.read_csv(DATA / "summary_kci_disciplines.csv")
    its = pd.read_csv(DATA / "summary_its_breaks.csv")
    kn = pd.read_csv(DATA / "summary_kci_halfyear_controls.csv")
    ow = pd.read_csv(DATA / "summary_openweight_pairs.csv")
    rm = pd.read_csv(DATA / "summary_reasoning_models.csv")
    we = pd.read_csv(DATA / "summary_within_model_experiments.csv")
    ar = pd.read_csv(DATA / "summary_historical_archives.csv")
    no = pd.read_csv(DATA / "summary_news_repeated_outlets.csv")
    gate = pd.read_csv(DATA / "summary_gatekeeping_contrast.csv")
    asub = pd.read_csv(DATA / "summary_anthropic_substitution.csv")

    # Fig 1: Exact 18 plotted bars (11 pre-LLM/baseline human genres + 7 LLM anchors)
    def pick_hg(g_sub: str, p_sub: str) -> pd.Series:
        m = hg["genre"].str.contains(g_sub, regex=False) & hg["period"].astype(str).str.contains(p_sub, regex=False)
        return hg[m].iloc[0]

    fig1_spec = [
        ("Everyday and pre-LLM digital writing", "Hotel reviews (MAiDE-up)", pick_hg("MAiDE-up", "Published 2025")),
        ("Everyday and pre-LLM digital writing", "Online messenger (NIKL OM 2021)", pick_hg("NIKL OM", "2021")),
        ("Everyday and pre-LLM digital writing", "Korean App Store mobile reviews", pick_hg("App Store", "2025-2026")),
        ("Everyday and pre-LLM digital writing", "Essays, poems and abstracts (KatFish)", pick_hg("KatFish", "Published 2025")),
        ("Everyday and pre-LLM digital writing", "Korean GitHub issues and PRs", pick_hg("GitHub", "2018-2022")),
        ("Everyday and pre-LLM digital writing", "Web, blog, and SNS postings (NIKL OPM 2022)", pick_hg("NIKL OPM", "2022")),
        ("Community and academic prose (pre-LLM)", "Korean Wikipedia introductions (paired)", pick_hg("Wikipedia introductions", "2022-10")),
        ("Community and academic prose (pre-LLM)", "KCI academic abstracts", pick_hg("KCI academic", "2018-2022")),
        ("Institutional edited prose (newsroom CMS and HWP)", "Korean online newspapers (CC-News)", pick_hg("CC-News", "2018-2022")),
        ("Institutional edited prose (newsroom CMS and HWP)", "Korean newspaper body (NIKL 2022)", pick_hg("NIKL cross-check", "2021")),
        ("Institutional edited prose (newsroom CMS and HWP)", "Government policy news (korea.kr)", pick_hg("korea.kr", "2018-2022")),
    ]
    fig1_rows = []
    for grp, lbl, r in fig1_spec:
        fig1_rows.append({
            "register_group": grp,
            "item_label": lbl,
            "period": r["period"],
            "n": int(r["n"]),
            "included": int(r["included"]),
            "prevalence_pct": round(float(r["prevalence_pct"]), 4),
            "ci_lo_pct": round(float(r["ci_lo_pct"]), 4),
            "ci_hi_pct": round(float(r["ci_hi_pct"]), 4),
            "density_per_1k": round(float(r["density_per_1k"]), 4),
        })
    llm_anchors = [
        ("gpt-4o-2024-11-20", "gpt-4o", "2024-11"),
        ("gpt-6.2-sol", "gpt-6.2-sol", "2026-11"),
        ("claude-sonnet-5-5", "claude-sonnet-5-5", "2026-09"),
        ("gemini-4-hydrogen", "gemini-4-hydrogen", "2026-11"),
        ("upstage/solar-pro4", "solar-pro4", "2026-08"),
        ("gpt-5-2025-08-07", "gpt-5", "2025-08"),
        ("o3-2025-04-16", "o3", "2025-04"),
    ]
    for mid, mlbl, mper in llm_anchors:
        r = llm[llm["model"] == mid].iloc[0]
        fig1_rows.append({
            "register_group": "LLM responses (200 Korean prompts)",
            "item_label": mlbl,
            "period": mper,
            "n": int(r["n"]),
            "included": int(r["included"]),
            "prevalence_pct": round(float(r["prevalence_pct"]), 4),
            "ci_lo_pct": round(float(r["ci_lo_pct"]), 4),
            "ci_hi_pct": round(float(r["ci_hi_pct"]), 4),
            "density_per_1k": round(float(r["density_per_1k"]), 4),
        })
    fig1_df = pd.DataFrame(fig1_rows)

    # Fig 2a_b: 83 models (necessary-and-sufficient plotted columns, clean ecosystem labels)
    fig2ab_df = pd.DataFrame({
        "model": llm["model"],
        "ecosystem": llm["ecosystem"],
        "release_date": llm["release_date"],
        "n": llm["n"].astype(int),
        "included": llm["included"].astype(int),
        "middle_dot_prevalence_pct": llm["prevalence_pct"].round(4),
        "ci_lo_pct": llm["ci_lo_pct"].round(4),
        "ci_hi_pct": llm["ci_hi_pct"].round(4),
        "middle_dot_density_per_1k": llm["density_per_1k"].round(4),
        "em_dash_prevalence_pct": llm["emdash_pct"].round(4),
    })

    # Fig 2c: 8 cross-marker correlations
    fig2c_df = pd.DataFrame({
        "control_feature": cm["control_feature"],
        "category": cm["category"],
        "spearman_rho": cm["spearman_rho_density"].round(4),
        "p_value": cm["p_density"],
    })

    # Fig 3a: All 6 longitudinal platforms
    fig3a_df = pd.DataFrame({
        "platform": pl["platform"],
        "time_label": pl["half"],
        "year_x": pl["half"].map(_half_to_year),
        "n": pl["n"].astype(int),
        "prevalence_pct": pl["prevalence_pct"].round(4),
        "ci_lo_pct": pl["ci_lo_pct"].round(4),
        "ci_hi_pct": pl["ci_hi_pct"].round(4),
    })

    # Fig 3b: Monthly GitHub (all rates in %)
    fig3b_df = pd.DataFrame({
        "month": ghm["month"],
        "unique_repositories": ghm["unique_repositories"].astype(int),
        "total_documents": ghm["total_documents"].astype(int),
        "middle_dot_prevalence_pct": ghm["middle_dot_prevalence_pct"].round(4),
        "em_dash_prevalence_pct": ghm["em_dash_prevalence_pct"].round(4),
        "middle_dot_density_per_1k": ghm["middle_dot_density_per_1k"].round(4),
    })

    # Fig 3c: KCI lexical marker stratification
    fig3c_df = pd.DataFrame({
        "period": lex["period"],
        "lexical_marker_count": lex["lexical_marker_count"],
        "n": lex["n"].astype(int),
        "prevalence_pct": lex["prevalence_pct"].round(4),
        "adjusted_or_any_vs_zero": lex["adjusted_or_any_vs_zero"].round(4),
        "or_ci_lo": lex["or_ci_lo"].round(4),
        "or_ci_hi": lex["or_ci_hi"].round(4),
    })

    # Fig 4a: 6 major KCI disciplines with >=4 repeated journals (all rates in %)
    order_4a = ["Interdisciplinary", "Arts/Sports", "Humanities", "Social Sciences", "Engineering/CS", "Medicine/Health"]
    kd6 = kd[kd["repeated_journals"] >= 4].set_index("discipline").reindex(order_4a).reset_index()
    fig4a_df = pd.DataFrame({
        "discipline": kd6["discipline"],
        "repeated_journals": kd6["repeated_journals"].astype(int),
        "pre_2018_2022_pct": kd6["pre_2018_2022_pct"].round(4),
        "post_2025_2026_pct": kd6["post_2025_2026_pct"].round(4),
        "middle_dot_change_pp": kd6["middle_dot_change_pp"].round(4),
        "journals_rising_pct": kd6["journals_rising_pct"].round(2),
        "sisahada_change_pp": kd6["sisahada_change_pp"].round(4),
    })

    # Fig 4b: Official ITS table (clean cutoff labels, exact n)
    fig4b_df = its.copy()

    # Fig 4c: KCI half-year negative controls (raw + exact plotted 2018-2022=1.0 indices)
    pre_mask = kn["half_year"] <= "2022H2"
    b_mid = float(kn.loc[pre_mask, "middle_dot_per_1k"].mean())
    b_sis = float(kn.loc[pre_mask, "sisahada_prevalence_pct"].mean())
    b_com = float(kn.loc[pre_mask, "comma_per_1k"].mean())
    b_len = float(kn.loc[pre_mask, "median_hangul_length"].mean())
    b_sl = float(kn.loc[pre_mask, "slash_per_1k"].mean())
    fig4c_df = pd.DataFrame({
        "half_year": kn["half_year"],
        "n": kn["n"].astype(int),
        "middle_dot_per_1k": kn["middle_dot_per_1k"].round(4),
        "sisahada_pct": kn["sisahada_prevalence_pct"].round(4),
        "comma_per_1k": kn["comma_per_1k"].round(4),
        "median_hangul_length": kn["median_hangul_length"].round(1),
        "slash_per_1k": kn["slash_per_1k"].round(4),
        "middle_dot_index": (kn["middle_dot_per_1k"] / b_mid).round(4),
        "sisahada_index": (kn["sisahada_prevalence_pct"] / b_sis).round(4),
        "comma_index": (kn["comma_per_1k"] / b_com).round(4),
        "length_index": (kn["median_hangul_length"] / b_len).round(4),
        "slash_index": (kn["slash_per_1k"] / b_sl).round(4),
    })

    # Fig 5a: Open-weight Base vs Post-trained pairs (clean labels, % units)
    fig5a_df = ow[[
        "model_pair", "ecosystem", "release_date",
        "base_2shot_prose_pct", "base_2shot_bullet_pct",
        "post_trained_2shot_prose_pct", "post_trained_2shot_bullet_pct",
        "post_trained_zeroshot_chat_pct",
    ]].copy()

    # Fig 5b: 13 exposed-reasoning models
    fig5b_df = pd.DataFrame({
        "ecosystem": rm["ecosystem"],
        "model": rm["model"],
        "n": rm["n"].astype(int),
        "reasoning_trace_pct": rm["reasoning_pct"].round(4),
        "final_response_pct": rm["final_pct"].round(4),
        "difference_pp": rm["diff_pp"].round(4),
        "reasoning_density_per_1k": rm["reasoning_density_1k"].round(4),
        "final_density_per_1k": rm["final_density_1k"].round(4),
        "mcnemar_p_value": rm["mcnemar_exact_p"],
    })

    # Fig 5c: Register and prohibition experiment (4 models x 5 readable conditions)
    c6_order = ["Conversational", "Default", "Report style", "Explicit prohibition", "Prohibition with alternatives"]
    m6_sub = we[we["experiment"] == "Register and prohibition"].copy()
    m6_sub["cond_order"] = m6_sub["condition"].map({c: i for i, c in enumerate(c6_order)})
    m6_sub = m6_sub.sort_values(["model", "cond_order"])
    fig5c_df = pd.DataFrame({
        "model": m6_sub["model"],
        "condition": m6_sub["condition"],
        "n": m6_sub["n"].astype(int),
        "prevalence_pct": m6_sub["prevalence_pct"].round(4),
        "density_per_1k": m6_sub["density_per_1k"].round(4),
    })

    # ED Fig 1a & 1b: Long-horizon archives (split cleanly to eliminate NaN columns)
    ed1a_df = pd.DataFrame({
        "archive": ar["archive"],
        "period": ar["period"],
        "year_midpoint": ar["x_mid"],
        "n": ar["n"].astype(int),
        "prevalence_pct": ar["prevalence_pct"].round(4),
        "ci_lo_pct": ar["ci_lo_pct"].round(4),
        "ci_hi_pct": ar["ci_hi_pct"].round(4),
        "density_per_1k": ar["density_per_1k"].round(4),
    })
    yh = ar[ar["archive"] == "Yonhap News"]
    ed1b_df = pd.DataFrame({
        "period": yh["period"],
        "year_midpoint": yh["x_mid"],
        "n": yh["n"].astype(int),
        "middle_dot_pct": yh["prevalence_pct"].round(4),
        "middle_dot_ci_lo_pct": yh["ci_lo_pct"].round(4),
        "middle_dot_ci_hi_pct": yh["ci_hi_pct"].round(4),
        "ascii_period_substitute_pct": yh["alt_period_sub_pct"].round(4),
        "ascii_ci_lo_pct": yh["alt_ci_lo_pct"].round(4),
        "ascii_ci_hi_pct": yh["alt_ci_hi_pct"].round(4),
    })

    # ED Fig 2a: Anthropic substitution (n=120 opus-5 em dash prompts, 4 plotted marks only)
    asub120 = asub[asub["subset"] == "Opus 5 em dash prompts (n=120)"].copy()
    ed2a_df = pd.DataFrame({
        "model": asub120["model"],
        "n_prompts": asub120["n"].astype(int),
        "em_dash_per_1k": asub120["em_dash_per_1k"].round(4),
        "middle_dot_per_1k": asub120["middle_dot_per_1k"].round(4),
        "colon_per_1k": asub120["colon_per_1k"].round(4),
        "hyphen_per_1k": asub120["hyphen_per_1k"].round(4),
    })

    # ED Fig 2b: Source availability (8 models + 8-model mean x 3 conditions)
    c2_order = ["Notice rewrite (with source)", "QA (with source)", "QA (no source)"]
    m2_sub = we[we["experiment"] == "Source availability"].copy()
    m2_sub["ord"] = m2_sub["condition"].map({c: i for i, c in enumerate(c2_order)})
    m2_sub = m2_sub.sort_values(["model", "ord"])
    ed2b_rows = [
        {"model": r["model"], "condition": r["condition"], "n": int(r["n"]), "prevalence_pct": round(float(r["prevalence_pct"]), 4)}
        for _, r in m2_sub.iterrows()
    ]
    for cond in c2_order:
        cs = m2_sub[m2_sub["condition"] == cond]
        ed2b_rows.append({"model": "8-model mean", "condition": cond, "n": int(cs["n"].iloc[0]),
                          "prevalence_pct": round(float(cs["prevalence_pct"].mean()), 4)})
    ed2b_df = pd.DataFrame(ed2b_rows)

    # ED Fig 2c: Length and format constraint (8 models + 8-model mean x 3 conditions)
    c1_order = ["Default", "300-500 characters", "Single paragraph (no lists)"]
    m1_sub = we[we["experiment"] == "Length and format"].copy()
    m1_sub["ord"] = m1_sub["condition"].map({c: i for i, c in enumerate(c1_order)})
    m1_sub = m1_sub.sort_values(["model", "ord"])
    ed2c_rows = [
        {"model": r["model"], "condition": r["condition"], "n": int(r["n"]), "prevalence_pct": round(float(r["prevalence_pct"]), 4)}
        for _, r in m1_sub.iterrows()
    ]
    for cond in c1_order:
        cs = m1_sub[m1_sub["condition"] == cond]
        ed2c_rows.append({"model": "8-model mean", "condition": cond, "n": int(cs["n"].iloc[0]),
                          "prevalence_pct": round(float(cs["prevalence_pct"].mean()), 4)})
    ed2c_df = pd.DataFrame(ed2c_rows)

    # Fig A3a: 13 repeated news outlets (clean English names + % units)
    ed3a_df = no.sort_values("prevalence_2025_2026H1_pct", ascending=False).reset_index(drop=True)

    # Fig A3b: Selective copy-editing gate contrast
    ed3b_df = gate.copy()

    sheets = {
        "Fig1": fig1_df,
        "Fig2a_b": fig2ab_df,
        "Fig2c": fig2c_df,
        "Fig3a": fig3a_df,
        "Fig3b": fig3b_df,
        "Fig3c": fig3c_df,
        "Fig4a": fig4a_df,
        "Fig4b": fig4b_df,
        "Fig4c": fig4c_df,
        "Fig5a": fig5a_df,
        "Fig5b": fig5b_df,
        "Fig5c": fig5c_df,
        "FigA1a": ed1a_df,
        "FigA1b": ed1b_df,
        "FigA2a": ed2a_df,
        "FigA2b": ed2b_df,
        "FigA2c": ed2c_df,
        "FigA3a": ed3a_df,
        "FigA3b": ed3b_df,
    }
    with pd.ExcelWriter(xlsx, engine="openpyxl") as writer:
        for name, df in sheets.items():
            df.to_excel(writer, sheet_name=name[:31], index=False)
    return xlsx


def save_both(fig: plt.Figure, out_dir: Path, stem: str) -> None:
    fig.tight_layout()
    fig.savefig(out_dir / f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(out_dir / f"{stem}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=str(ROOT / "figures_reproduced"))
    ap.add_argument("--source-data-only", action="store_true")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    its_df = pd.read_csv(DATA / "summary_its_breaks.csv")
    xlsx = export_source_data(out_dir)
    print(f"Exported reference workbook (authoritative source_data/Figure_Source_Data.xlsx untouched): {xlsx}")
    if args.source_data_only:
        return

    # Fig 1: Human genre spectrum
    hg = pd.read_csv(DATA / "summary_human_genres.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 4.2))
    y = np.arange(len(hg))
    ax1.barh(y, hg["prevalence_pct"], color="#3C5488", alpha=0.85)
    ax1.set_yticks(y); ax1.set_yticklabels(hg["genre"] + " (" + hg["period"] + ")", fontsize=6)
    ax1.invert_yaxis(); ax1.set_xlabel("Prevalence (%)"); clean_ax(ax1)
    ax2.barh(y, hg["density_per_1k"], color="#00A087", alpha=0.85)
    ax2.set_yticks(y); ax2.set_yticklabels([]); ax2.invert_yaxis(); ax2.set_xlabel("Density per 1,000 Hangul"); clean_ax(ax2)
    save_both(fig, out_dir, "fig1_friction_spectrum")

    # Fig 2: 83 models trajectory, em dash scatter, and correlations
    llm = pd.read_csv(DATA / "summary_llm_benchmark.csv")
    llm["dt"] = pd.to_datetime(llm["release_date"])
    cm = pd.read_csv(DATA / "summary_cross_marker_correlations.csv")
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(9.0, 3.2))
    for eco, grp in llm.groupby("ecosystem"):
        ax1.scatter(grp["dt"], grp["prevalence_pct"], s=18, color=NPG.get(eco, "#555"), label=eco, alpha=0.85)
        ax2.scatter(grp["emdash_pct"], grp["prevalence_pct"], s=18, color=NPG.get(eco, "#555"), alpha=0.85)
    ax1.set_ylabel("Middle dot prevalence (%)"); ax1.legend(fontsize=5.5, ncol=2); clean_ax(ax1)
    ax2.set_xlabel("Em dash prevalence (%)"); ax2.set_ylabel("Middle dot (%)"); clean_ax(ax2)
    ax3.barh(np.arange(len(cm)), cm["spearman_rho_density"], color="#3C5488")
    ax3.set_yticks(np.arange(len(cm))); ax3.set_yticklabels(cm["control_feature"], fontsize=6); ax3.invert_yaxis()
    ax3.set_xlabel("Spearman rho"); clean_ax(ax3)
    save_both(fig, out_dir, "fig2_ecosystem_cotrajectory")

    # Fig 3: Six-platform trajectories, GitHub monthly, KCI lexical
    pl = pd.read_csv(DATA / "summary_platforms_longitudinal.csv")
    ghm = pd.read_csv(DATA / "summary_github_monthly.csv")
    lex = pd.read_csv(DATA / "summary_kci_lexical_strata.csv")
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(9.0, 3.2))
    for p_name, grp in pl.groupby("platform"):
        ax1.plot(grp["half"], grp["prevalence_pct"], marker="o", ms=2.5, label=p_name)
    ax1.tick_params(axis="x", rotation=45, labelsize=5.5); ax1.set_ylabel("Prevalence (%)"); ax1.legend(fontsize=5); clean_ax(ax1)
    ax2.plot(ghm["month"], ghm["middle_dot_prevalence_pct"], marker="o", ms=2.5, color="#3C5488", label="Middle dot")
    ax2.plot(ghm["month"], ghm["em_dash_prevalence_pct"], marker="s", ms=2.5, color="#E64B35", label="Em dash")
    ax2.tick_params(axis="x", rotation=45, labelsize=5); ax2.legend(fontsize=6); clean_ax(ax2)
    for b, grp in lex.groupby("lexical_marker_count"):
        ax3.plot(grp["period"], grp["prevalence_pct"], marker="o", label=b)
    ax3.set_ylabel("KCI prevalence (%)"); ax3.legend(fontsize=5.5); clean_ax(ax3)
    save_both(fig, out_dir, "fig3_six_platform_spillover")

    # Fig 4: KCI disciplines, ITS forest plot, negative controls
    kd = pd.read_csv(DATA / "summary_kci_disciplines.csv")
    kd = kd[kd["repeated_journals"] >= 4]
    kn = pd.read_csv(DATA / "summary_kci_halfyear_controls.csv")
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(9.0, 3.2))
    ax1.barh(np.arange(len(kd)), kd["middle_dot_change_pp"], color="#3C5488")
    ax1.set_yticks(np.arange(len(kd))); ax1.set_yticklabels(kd["discipline"], fontsize=6); ax1.invert_yaxis(); ax1.set_xlabel("Delta (pp)"); clean_ax(ax1)
    yi = np.arange(len(its_df))
    ax2.errorbar(its_df["level_shift_pp"], yi, xerr=[its_df["level_shift_pp"] - its_df["ci_lo_pp"], its_df["ci_hi_pp"] - its_df["level_shift_pp"]], fmt="o", color="#E64B35")
    ax2.axvline(0, color="#111", lw=0.7, ls="--")
    ax2.set_yticks(yi); ax2.set_yticklabels(its_df["corpus"] + " " + its_df["cutoff_window"], fontsize=5.5); ax2.invert_yaxis(); ax2.set_xlabel("ITS level shift (pp)"); clean_ax(ax2)
    base_m = kn[kn["half_year"] <= "2022H2"]["middle_dot_per_1k"].mean()
    base_s = kn[kn["half_year"] <= "2022H2"]["slash_per_1k"].mean()
    ax3.plot(kn["half_year"], kn["middle_dot_per_1k"] / base_m, label="Middle dot idx", color="#3C5488")
    ax3.plot(kn["half_year"], kn["slash_per_1k"] / base_s, label="Slash idx", color="#E64B35")
    ax3.tick_params(axis="x", rotation=45, labelsize=5); ax3.legend(fontsize=6); clean_ax(ax3)
    save_both(fig, out_dir, "fig4_kci_disciplines_controls")

    # Fig 5: Open-weight pairs, 13 reasoning models, register/prohibition
    ow = pd.read_csv(DATA / "summary_openweight_pairs.csv")
    rm = pd.read_csv(DATA / "summary_reasoning_models.csv")
    we = pd.read_csv(DATA / "summary_within_model_experiments.csv")
    m6 = we[we["experiment"] == "Register and prohibition"]
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(9.0, 3.2))
    xo = np.arange(len(ow))
    ax1.bar(xo - 0.2, ow["base_2shot_prose_pct"], width=0.35, label="Base", color="#9CA3AF")
    ax1.bar(xo + 0.2, ow["post_trained_zeroshot_chat_pct"], width=0.35, label="Post-trained", color="#3C5488")
    ax1.set_xticks(xo); ax1.set_xticklabels(ow["model_pair"], rotation=30, ha="right", fontsize=5.5); ax1.legend(fontsize=6); clean_ax(ax1)
    yr = np.arange(len(rm))
    ax2.scatter(rm["reasoning_pct"], yr, facecolors="white", edgecolors="#3C5488", label="Reasoning")
    ax2.scatter(rm["final_pct"], yr, color="#3C5488", label="Final")
    ax2.set_yticks(yr); ax2.set_yticklabels(rm["model"], fontsize=5.5); ax2.invert_yaxis(); ax2.legend(fontsize=6); clean_ax(ax2)
    order = ["Conversational", "Default", "Report style", "Explicit prohibition", "Prohibition with alternatives"]
    for mod, grp in m6.groupby("model"):
        s = grp.set_index("condition").reindex(order)
        ax3.plot(np.arange(len(order)), s["prevalence_pct"], marker="o", ms=3, label=mod)
    ax3.set_xticks(np.arange(len(order))); ax3.set_xticklabels(["Conv.", "Default", "Report", "Ban", "Ban+alt"], rotation=25, fontsize=5.5)
    ax3.set_ylabel("Prevalence (%)"); ax3.legend(fontsize=5.5); clean_ax(ax3)
    save_both(fig, out_dir, "fig5_mechanism_and_control")

    # Fig A1: 1980-2026 archives
    ar = pd.read_csv(DATA / "summary_historical_archives.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.2))
    for name, grp in ar.groupby("archive"):
        ax1.plot(grp["x_mid"], grp["prevalence_pct"], marker="o", ms=3, label=name)
    ax1.set_ylabel("Prevalence (%)"); ax1.legend(fontsize=6); clean_ax(ax1)
    yh = ar[ar["archive"] == "Yonhap News"]
    ax2.plot(yh["x_mid"], yh["prevalence_pct"], marker="o", label="Middle dot", color="#3C5488")
    ax2.plot(yh["x_mid"], yh["alt_period_sub_pct"], marker="s", ls="--", label="ASCII period sub", color="#E64B35")
    ax2.legend(fontsize=6); clean_ax(ax2)
    save_both(fig, out_dir, "figA1_historical_archives")

    # Fig A2: Anthropic substitution & source/format controls
    asub = pd.read_csv(DATA / "summary_anthropic_substitution.csv")
    m1 = we[we["experiment"] == "Length and format"]
    m2 = we[we["experiment"] == "Source availability"]
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(9.0, 3.2))
    sub_em = asub[asub["subset"] == "Opus 5 em dash prompts (n=120)"]
    ax1.bar(np.arange(len(sub_em)), sub_em["colon_per_1k"], color="#3C5488", label="Colon/1k")
    ax1.set_xticks(np.arange(len(sub_em))); ax1.set_xticklabels(sub_em["model"], rotation=30, ha="right", fontsize=5.5); ax1.legend(fontsize=6); clean_ax(ax1)
    m2_order = ["Notice rewrite (with source)", "QA (with source)", "QA (no source)"]
    for mod, grp in m2.groupby("model"):
        s = grp.set_index("condition").reindex(m2_order)
        ax2.plot(np.arange(len(m2_order)), s["prevalence_pct"], marker="o", ms=2.5)
    ax2.set_xticks(np.arange(len(m2_order))); ax2.set_xticklabels(["Notice", "QA+src", "QA only"], fontsize=5.5)
    ax2.set_ylabel("Source availability (%)"); clean_ax(ax2)
    m1_order = ["Default", "300-500 characters", "Single paragraph (no lists)"]
    for mod, grp in m1.groupby("model"):
        s = grp.set_index("condition").reindex(m1_order)
        ax3.plot(np.arange(len(m1_order)), s["prevalence_pct"], marker="o", ms=2.5)
    ax3.set_xticks(np.arange(len(m1_order))); ax3.set_xticklabels(["Default", "300-500c", "1 para"], fontsize=5.5)
    ax3.set_ylabel("Length & format (%)"); clean_ax(ax3)
    save_both(fig, out_dir, "figA2_substitution_and_tasks")

    # Fig A3: 13 repeated news outlets & selective copy-editing gate contrast
    no = pd.read_csv(DATA / "summary_news_repeated_outlets.csv").sort_values("prevalence_2025_2026H1_pct", ascending=False)
    gate = pd.read_csv(DATA / "summary_gatekeeping_contrast.csv")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.2, 3.8))
    yn = np.arange(len(no))
    ax1.scatter(no["prevalence_2018_2022_pct"], yn, facecolors="white", edgecolors="#6A3D9A", label="2018-2022")
    ax1.scatter(no["prevalence_2025_2026H1_pct"], yn, color="#6A3D9A", label="2025-2026H1")
    ax1.set_yticks(yn); ax1.set_yticklabels(no["outlet_name"], fontsize=6); ax1.invert_yaxis()
    ax1.set_xlabel("Middle dot prevalence (%)"); ax1.legend(fontsize=6); clean_ax(ax1)
    xg = np.arange(len(gate))
    ax2.bar(xg - 0.18, gate["middle_dot_prevalence_pct"], width=0.35, color="#3C5488", label="Middle dot")
    ax2.bar(xg + 0.18, gate["em_dash_prevalence_pct"], width=0.35, color="#E64B35", label="Em dash")
    ax2.set_xticks(xg); ax2.set_xticklabels(gate["period_label"], rotation=30, ha="right", fontsize=5.5)
    ax2.set_ylabel("Prevalence (%)"); ax2.legend(fontsize=6); clean_ax(ax2)
    save_both(fig, out_dir, "figA3_newsroom_gatekeeping")
    print(f"Generated 8 figures in {out_dir}")


if __name__ == "__main__":
    main()
