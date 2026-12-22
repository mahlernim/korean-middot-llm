"""Reproduce core manuscript statistics directly from data/*.csv (standalone, offline).

Usage:
  python scripts/reproduce_stats.py
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy.stats import binomtest, norm, spearmanr

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def fe_cluster_ols(df: pd.DataFrame, y_col: str, x_cols: list[str], cluster_col: str) -> dict:
    """Within-cluster demeaned OLS with Liang-Zeger cluster-robust standard errors."""
    sub = df[[y_col, cluster_col] + x_cols].dropna().copy()
    vc = sub[cluster_col].value_counts()
    sub = sub[sub[cluster_col].isin(vc[vc >= 2].index)].copy()
    g_means = sub.groupby(cluster_col)[[y_col] + x_cols].transform("mean")
    y = (sub[y_col] - g_means[y_col]).to_numpy(dtype=float)
    X = (sub[x_cols] - g_means[x_cols]).to_numpy(dtype=float)
    XtX = X.T @ X
    beta = np.linalg.solve(XtX, X.T @ y)
    resid = y - X @ beta
    G = sub[cluster_col].nunique()
    N = len(sub)
    k = len(x_cols)
    meat = np.zeros((k, k))
    for _, idx in sub.groupby(cluster_col).groups.items():
        pos = sub.index.get_indexer(idx)
        s = X[pos].T @ resid[pos]
        meat += np.outer(s, s)
    # Match the original panel-specific finite-sample corrections.
    absorbed = G if cluster_col == "journal_id" else 0
    critical = 1.96 if cluster_col == "journal_id" else norm.ppf(0.975)
    dfc = (G / (G - 1)) * ((N - 1) / (N - k - absorbed))
    XtX_inv = np.linalg.inv(XtX)
    vcov = dfc * (XtX_inv @ meat @ XtX_inv)
    se = np.sqrt(np.diag(vcov))
    out = {"n": int(N), "n_clusters": int(G), "coefs": {}}
    for i, col in enumerate(x_cols):
        z = float(beta[i] / se[i]) if se[i] > 0 else math.nan
        p = float(2.0 * norm.sf(abs(z))) if not math.isnan(z) else math.nan
        out["coefs"][col] = {
            "beta": float(beta[i]),
            "se": float(se[i]),
            "ci95": [float(beta[i] - critical * se[i]), float(beta[i] + critical * se[i])],
            "p": p,
        }
    return out


def run_its(df: pd.DataFrame, cluster_col: str, cut_idx: int, max_idx: int) -> dict:
    sub = df[df["half_idx"] <= max_idx].copy()
    sub["t"] = sub["half_idx"].astype(float)
    sub["post"] = (sub["half_idx"] >= cut_idx).astype(float)
    sub["t_post"] = np.maximum(0.0, sub["t"] - float(cut_idx))
    sub["log_hangul"] = np.log(sub["hangul_chars"].clip(lower=1))
    return fe_cluster_ols(sub, "has_middot", ["t", "post", "t_post", "log_hangul"], cluster_col)


def its_summary():
    """Table S3d. Apply the size threshold inside each estimation window."""
    rows = []
    for name, file, cluster, last in [
        ("KCI academic abstracts", "panel_kci_abstracts.csv", "journal_id", 17),
        ("Korean newspapers", "panel_news_articles.csv", "outlet_id", 16),
    ]:
        panel = pd.read_csv(DATA / file)
        windows = [(10, 13), (11, 13), (14, last), (15, last)]
        if last == 17:
            windows.extend([(14, 16), (15, 16)])
        for cut, end in windows:
            fit = run_its(panel, cluster, cut, end)
            level, slope = (fit["coefs"][key] for key in ("post", "t_post"))
            label = f"{2018 + cut//2}H{1 + cut%2}"
            if cut < 14:
                label += " (placebo)"
            elif end < last:
                label += " (excl. 2026H2)"
            rows.append(dict(corpus=name, cutoff_window=label, n_documents=fit["n"],
                             n_entities=fit["n_clusters"], level_shift_pp=100*level["beta"],
                             ci_lo_pp=100*level["ci95"][0], ci_hi_pp=100*level["ci95"][1],
                             p_value=level["p"], slope_change_pp_per_halfyear=100*slope["beta"],
                             slope_p_value=slope["p"]))
    return pd.DataFrame(rows)


def main() -> None:
    table = its_summary()
    pd.testing.assert_frame_equal(table, pd.read_csv(DATA / "summary_its_breaks.csv"),
                                  check_exact=False, rtol=1e-7, atol=0)
    print("Table S3d checked against article panels")
    print(table.to_string(index=False))
    print("=== 1. Human Genre Stratification ===")
    hg = pd.read_csv(DATA / "summary_human_genres.csv")
    ev = hg[hg["tier"] == "Everyday digital"]
    inst = hg[hg["tier"] == "Institutional edited"]
    print(f"Everyday digital range: {ev['prevalence_pct'].min():.2f}% to {ev['prevalence_pct'].max():.2f}%")
    print(f"Institutional edited range: {inst['prevalence_pct'].min():.1f}% to {inst['prevalence_pct'].max():.1f}%")

    print("\n=== 2. 83-Model Benchmark, Correlations and GEE Standardization ===")
    llm = pd.read_csv(DATA / "summary_llm_benchmark.csv")
    resp = pd.read_csv(DATA / "panel_llm_benchmark_responses.csv")
    print(f"Models: {len(llm)}, Analysable responses: {len(resp):,}")
    rho_obs_std, p_obs_std = spearmanr(llm["prevalence_pct"], llm["standardized_pct"])
    print(f"Observed vs GEE standardized rank correlation: rho = {rho_obs_std:.3f} (P = {p_obs_std:.2e})")

    # Recompute cross-marker density correlations directly from response matrix
    g = resp.groupby("model", as_index=False).agg(
        hangul=("hangul_chars", "sum"),
        middot=("middot_count", "sum"),
        emdash=("n_emdash", "sum"),
        endash=("n_endash", "sum"),
        tilde=("n_tilde", "sum"),
        slash=("n_slash_ko", "sum"),
    )
    for col in ("middot", "emdash", "endash", "tilde", "slash"):
        g[col + "_1k"] = 1000.0 * g[col] / g["hangul"].clip(lower=1)
    for col in ("emdash_1k", "endash_1k", "tilde_1k", "slash_1k"):
        r, p = spearmanr(g["middot_1k"], g[col])
        print(f"  Density Spearman (middot vs {col}): rho = {r:.3f} (P = {p:.2e})")

    # Point-estimate binomial GEE standardization check on response matrix
    resp["log_hangul"] = np.log1p(resp["hangul_chars"])
    resp["bullet_share"] = resp["hangul_bullet"] / resp["hangul_chars"].clip(lower=1)
    resp["heading_any"] = (resp["n_heading"] > 0).astype(int)
    resp["table_any"] = (resp["n_table"] > 0).astype(int)
    pos_models = sorted(resp.groupby("model")["has_middot"].sum().pipe(lambda s: s[s > 0]).index)
    sub_gee = resp[resp["model"].isin(pos_models)].copy()
    gee = smf.gee(
        "has_middot ~ C(model) + log_hangul + bullet_share + heading_any + table_any",
        groups="prompt_id",
        data=sub_gee,
        family=sm.families.Binomial(),
    ).fit()
    base_cov = resp[["log_hangul", "bullet_share", "heading_any", "table_any"]].copy()
    std_rates = {}
    for m in sorted(resp["model"].unique()):
        if m not in pos_models:
            std_rates[m] = 0.0
        else:
            tmp = base_cov.copy()
            tmp["model"] = m
            std_rates[m] = float(gee.predict(tmp).mean())
    print("GEE max absolute difference (pp):", max(abs(std_rates[row.model]*100 - row.standardized_pct) for row in llm.itertuples()))
    obs_rates = resp.groupby("model")["has_middot"].mean().to_dict()
    ms = sorted(obs_rates)
    rho_re, _ = spearmanr([obs_rates[m] for m in ms], [std_rates[m] for m in ms])
    print(f"  Recomputed GEE observed-vs-standardized rho = {rho_re:.3f}")

    print("\n=== 3. Korean Wikipedia Paired McNemar Test ===")
    wk = pd.read_csv(DATA / "panel_wikipedia_paired.csv")
    gained = int(((wk["p22_has"] == 0) & (wk["c26_has"] == 1)).sum())
    lost = int(((wk["p22_has"] == 1) & (wk["c26_has"] == 0)).sum())
    p_wk = binomtest(min(gained, lost), gained + lost, 0.5).pvalue if (gained + lost) > 0 else 1.0
    print(f"Paired n={len(wk):,}: 2022={wk['p22_has'].mean()*100:.2f}%, 2026={wk['c26_has'].mean()*100:.2f}%, gained={gained}, lost={lost}, McNemar P={p_wk:.3f}")

    print("\n=== 4. KCI Repeated-Journal FE LPM and Placebo/Post-2025 ITS ===")
    kci = pd.read_csv(DATA / "panel_kci_abstracts.csv")
    pre_c = kci[kci["pub_year"] <= 2022].groupby("journal_id").size()
    post_c = kci[kci["pub_year"] >= 2025].groupby("journal_id").size()
    rep_j = sorted(set(pre_c[pre_c >= 5].index) & set(post_c[post_c >= 5].index))
    krep = kci[kci["journal_id"].isin(rep_j) & ((kci["pub_year"] <= 2022) | (kci["pub_year"] >= 2025))].copy()
    krep["post"] = (krep["pub_year"] >= 2025).astype(float)
    krep["log_hangul"] = np.log(krep["hangul_chars"].clip(lower=1))
    res_kfe = fe_cluster_ols(krep, "has_middot", ["post", "log_hangul"], "journal_id")
    c_post = res_kfe["coefs"]["post"]
    print(f"KCI repeated journals (J={res_kfe['n_clusters']}, n={res_kfe['n']:,}): FE LPM = +{c_post['beta']*100:.2f} pp (95% CI {c_post['ci95'][0]*100:.2f} to {c_post['ci95'][1]*100:.2f}, P={c_post['p']:.2e})")

    eligible = krep[(krep["half"] != "2026H2") & (krep["post"] == 1)].groupby("journal_id").size()
    krep_no26h2 = krep[(krep["half"] != "2026H2") & krep["journal_id"].isin(eligible[eligible >= 5].index)].copy()
    res_kfe_no = fe_cluster_ols(krep_no26h2, "has_middot", ["post", "log_hangul"], "journal_id")
    c_no = res_kfe_no["coefs"]["post"]
    print(f"KCI excl. 2026H2 (J={res_kfe_no['n_clusters']}, n={res_kfe_no['n']:,}): FE LPM = +{c_no['beta']*100:.2f} pp (95% CI {c_no['ci95'][0]*100:.2f} to {c_no['ci95'][1]*100:.2f}, P={c_no['p']:.2e})")

    for label, cut, mx in [("Placebo 2023H1", 10, 13), ("Placebo 2023H2", 11, 13), ("Cutoff 2025H1", 14, 17), ("Cutoff 2025H2", 15, 17)]:
        r = run_its(kci, "journal_id", cut, mx)
        lv, sl = r["coefs"]["post"], r["coefs"]["t_post"]
        print(f"  KCI ITS {label}: level={lv['beta']*100:+.2f} pp (P={lv['p']:.3g}), slope={sl['beta']*100:+.2f} pp/half (P={sl['p']:.3g})")

    print("\n=== 5. Korean Newspapers Repeated-Outlet FE LPM and Placebo/Post-2025 ITS ===")
    nw = pd.read_csv(DATA / "panel_news_articles.csv")
    pre_o = nw[nw["year"] <= 2022].groupby("outlet_id").size()
    post_o = nw[nw["year"] >= 2025].groupby("outlet_id").size()
    rep_o = sorted(set(pre_o[pre_o >= 20].index) & set(post_o[post_o >= 20].index))
    nrep = nw[nw["outlet_id"].isin(rep_o) & ((nw["year"] <= 2022) | (nw["year"] >= 2025))].copy()
    nrep["post"] = (nrep["year"] >= 2025).astype(float)
    nrep["log_hangul"] = np.log(nrep["hangul_chars"].clip(lower=1))
    res_nfe = fe_cluster_ols(nrep, "has_middot", ["post", "log_hangul"], "outlet_id")
    cn = res_nfe["coefs"]["post"]
    print(f"News repeated outlets (O={res_nfe['n_clusters']}, n={res_nfe['n']:,}): FE LPM = +{cn['beta']*100:.2f} pp (95% CI {cn['ci95'][0]*100:.2f} to {cn['ci95'][1]*100:.2f}, P={cn['p']:.3f})")
    for label, cut, mx in [("Placebo 2023H1", 10, 13), ("Placebo 2023H2", 11, 13), ("Cutoff 2025H1", 14, 16), ("Cutoff 2025H2", 15, 16)]:
        r = run_its(nw, "outlet_id", cut, mx)
        lv, sl = r["coefs"]["post"], r["coefs"]["t_post"]
        print(f"  News ITS {label}: level={lv['beta']*100:+.2f} pp (P={lv['p']:.3g}), slope={sl['beta']*100:+.2f} pp/half (P={sl['p']:.3g})")

    print("\n=== 6. Exposed-Reasoning Models (Final vs Reasoning) ===")
    rm = pd.read_csv(DATA / "summary_reasoning_models.csv")
    print(f"Reasoning models: {len(rm)}, all final > reasoning: {bool((rm['diff_pp'] > 0).all())}, max diff = +{rm['diff_pp'].max():.1f} pp")



    print("\n=== 7. Within-Model Paired Contrasts (from panel_within_model_experiments.csv) ===")
    wm = pd.read_csv(DATA / "panel_within_model_experiments.csv")
    wm["has_middot"] = (wm["middot_count"] > 0).astype(int)
    for exp_lbl, c1, c2 in [
        ("Register and prohibition", "Conversational", "Report style"),
        ("Length and format", "300-500 characters", "Single paragraph (no lists)"),
        ("Source availability", "QA (with source)", "QA (no source)"),
    ]:
        sub = wm[wm["experiment"] == exp_lbl]
        keys = ["model", "item_id", "repeat"]
        pairs = sub[sub.condition == c1].merge(sub[sub.condition == c2], on=keys, validate="1:1")
        cap = pairs[["hangul_chars_x","hangul_chars_y"]].min(axis=1)
        for mode in ("full", "equal length"):
            use = pairs.copy()
            for side in ("x","y"):
                hit = use["first_right_syllable_" + side]
                assert hit.notna().all() and (hit.gt(0) == use["has_middot_" + side]).all()
                if mode == "equal length":
                    use["has_middot_" + side] = (hit.gt(0) & hit.le(cap)).astype(int)
            if mode == "equal length":
                use = use[cap >= 50]
            use["delta"] = use.has_middot_y - use.has_middot_x
            delta = use.groupby(["item_id","model"]).delta.mean().groupby(level=0).mean().to_numpy()
            boot = np.random.default_rng(20261213).choice(delta, (10000,len(delta))).mean(axis=1)
            lo, hi = np.quantile(100 * boot, [.025,.975])
            print(f"  {c2} minus {c1}, {mode}: {len(use)} pairs, {100*delta.mean():+.2f} pp ({lo:.2f}, {hi:.2f})")
    o3_ban = wm[(wm["experiment"] == "Register and prohibition") & (wm["model"] == "o3-2025-04-16")]
    c3 = o3_ban[o3_ban["condition"] == "Explicit prohibition"].set_index("item_id")["has_middot"]
    c4 = o3_ban[o3_ban["condition"] == "Prohibition with alternatives"].set_index("item_id")["has_middot"]
    lost = int(((c3 == 1) & (c4 == 0)).sum())
    gained = int(((c3 == 0) & (c4 == 1)).sum())
    p_o3 = binomtest(min(lost, gained), lost + gained, 0.5).pvalue
    print(f"  o3 Explicit prohibition vs. with alternatives: lost={lost}, gained={gained}, exact McNemar P={p_o3:.6f}")

    print("\n=== 8. Repeated Usage (>=3 middle dots) in Pre-LLM GitHub vs. Seven Post-Spring-2025 Anchor Models ===")
    gh_panel = pd.read_csv(DATA / "panel_github_issues.csv")
    gh_pre = gh_panel[gh_panel["half"].isin([f"{y}H{h}" for y in range(2018, 2023) for h in (1, 2)])]
    gh_ge3 = int((gh_pre["middot_count"] >= 3).sum())
    print(f"  GitHub 2018-2022 (>=3 dots): {gh_ge3}/{len(gh_pre)} ({100.0 * gh_ge3 / len(gh_pre):.2f}%)")
    bench_panel = pd.read_csv(DATA / "panel_llm_benchmark_responses.csv")
    anchors = [
        "mistralai/mistral-large-4-0", "claude-sonnet-5-5", "gemini-4-hydrogen",
        "upstage/solar-pro4", "deepseek/deepseek-v4.1-flash-1017", "qwen/qwen4-max", "o3-2025-04-16",
    ]
    rates = []
    for mid in anchors:
        sub = bench_panel[bench_panel["model"] == mid]
        pct = 100.0 * (sub["middot_count"] >= 3).mean()
        rates.append((mid, pct))
    print(f"  Seven post-spring-2025 anchors (>=3 dots): min={min(r[1] for r in rates):.2f}% ({min(rates, key=lambda x: x[1])[0]}), max={max(r[1] for r in rates):.2f}% ({max(rates, key=lambda x: x[1])[0]})")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--write-its"]:
        its_summary().to_csv(DATA / "summary_its_breaks.csv", index=False)
    else:
        main()
