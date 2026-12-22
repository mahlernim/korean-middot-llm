"""Offline verification of Yonhap codepoint audit, bootstrap CIs, and news small-cluster inference.

Reads only public derived aggregates and anonymized count panels inside this repository.
No raw third-party texts, article IDs, network access, or private coding keys are required.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
YV = ROOT / "data" / "yonhap_verification"


def verify_yonhap_aggregates_and_bootstrap() -> None:
    b2_cp = pd.read_csv(YV / "module_b2_annual_codepoints.csv").set_index("year")
    b2_3m = pd.read_csv(YV / "module_b2_complementary_3metrics.csv").set_index("year")
    by_date = pd.read_csv(YV / "date_shifted_2010_2014_by_date.csv")
    mc = json.loads((YV / "module_c_summary.json").read_text(encoding="utf-8"))
    pre = json.loads((YV / "pre2010_u002e_summary.json").read_text(encoding="utf-8"))

    assert len(by_date) == 60 and int(by_date["n_articles"].sum()) == 597

    mid_2010 = 100.0 * int(b2_cp.loc[2010, "U+00B7_articles"]) / int(b2_cp.loc[2010, "n_ok_articles"])
    mid_2014 = 100.0 * int(b2_cp.loc[2014, "U+00B7_articles"]) / int(b2_cp.loc[2014, "n_ok_articles"])
    comb_2010 = 100.0 * float(b2_3m.loc[2010, "any_or_per_rate"])
    comb_2012 = 100.0 * float(b2_3m.loc[2012, "any_or_per_rate"])
    comb_2013 = 100.0 * float(b2_3m.loc[2013, "any_or_per_rate"])
    comb_2014 = 100.0 * float(b2_3m.loc[2014, "any_or_per_rate"])

    print(f"[OK] Date-shifted U+00B7: 2010={mid_2010:.1f}% -> 2014={mid_2014:.1f}% ({mid_2014 - mid_2010:+.1f} pp)")
    print(f"[OK] Date-shifted combined: 2010={comb_2010:.1f}%, 2012={comb_2012:.1f}%, 2013={comb_2013:.1f}%, 2014={comb_2014:.1f}% ({comb_2014 - comb_2010:+.1f} pp)")

    # Exact date-clustered bootstrap (B=10,000, seed=20261221) from 60-row date table
    d10 = by_date[by_date["year"] == 2010].sort_values("target_date")[["n_articles", "n_u00b7", "n_all_dots_or_period"]].to_numpy(dtype=float)
    d14 = by_date[by_date["year"] == 2014].sort_values("target_date")[["n_articles", "n_u00b7", "n_all_dots_or_period"]].to_numpy(dtype=float)
    rng = np.random.default_rng(20261221)
    B = 10000
    i10 = rng.integers(0, len(d10), size=(B, len(d10)))
    i14 = rng.integers(0, len(d14), size=(B, len(d14)))
    m10 = d10[i10, 1].sum(axis=1) / d10[i10, 0].sum(axis=1) * 100.0
    m14 = d14[i14, 1].sum(axis=1) / d14[i14, 0].sum(axis=1) * 100.0
    c10 = d10[i10, 2].sum(axis=1) / d10[i10, 0].sum(axis=1) * 100.0
    c14 = d14[i14, 2].sum(axis=1) / d14[i14, 0].sum(axis=1) * 100.0
    dm = m14 - m10
    dc = c14 - c10
    dd = dm - dc

    dm_ci = (round(float(np.percentile(dm, 2.5)), 1), round(float(np.percentile(dm, 97.5)), 1))
    dc_ci = (round(float(np.percentile(dc, 2.5)), 1), round(float(np.percentile(dc, 97.5)), 1))
    dd_ci = (round(float(np.percentile(dd, 2.5)), 1), round(float(np.percentile(dd, 97.5)), 1))
    assert dm_ci == (20.8, 42.5), f"Unexpected U+00B7 CI: {dm_ci}"
    assert dc_ci == (-6.7, 19.2), f"Unexpected combined CI: {dc_ci}"
    assert dd_ci == (16.7, 33.3), f"Unexpected contrast CI: {dd_ci}"
    print(f"[OK] Date-clustered bootstrap (B=10,000, seed=20261221):")
    print(f"     U+00B7 change: +{(mid_2014 - mid_2010):.1f} pp (95% CI {dm_ci[0]:.1f} to {dm_ci[1]:.1f})")
    print(f"     Combined change: +{(comb_2014 - comb_2010):.1f} pp (95% CI {dc_ci[0]:.1f} to {dc_ci[1]:.1f})")
    print(f"     Difference: +{((mid_2014 - mid_2010) - (comb_2014 - comb_2010)):.1f} pp (95% CI {dd_ci[0]:.1f} to {dd_ci[1]:.1f})")

    expected_tok = {
        "B2_core|U+002E": (68, 78, "87.2"),
        "B2_core|U+00B7": (63, 68, "92.6"),
        "B2_core|U+318D": (83, 85, "97.6"),
        "early_2005_2009_318D|U+318D": (28, 29, "96.6"),
    }
    for k, (exp_c, exp_n, exp_pct) in expected_tok.items():
        tv = mc["token_level_by_block_and_codepoint"][k]
        c, n = tv["counts"]["coordinate"], tv["n_tokens"]
        pct = f"{100.0 * c / n:.1f}"
        assert (c, n, pct) == (exp_c, exp_n, exp_pct), f"Mismatch {k}: {(c, n, pct)} != {(exp_c, exp_n, exp_pct)}"
        print(f"[OK] Token coding {k}: {c}/{n} = {pct}%")

    wt = {int(r["year"]): float(r["adj_any_or_per_strict_pct"]) for r in mc["weighted_b2_2010_2014"]}
    print(f"[OK] Weighted coordinate-adjusted combined rates: {wt}")
    sens_2014 = (39.0 / 12.0) / 120.0 * 100.0
    assert f"{sens_2014:.2f}" == "2.71"
    print(f"[OK] 2014 single-article sensitivity: {sens_2014:.2f} pp")

    p90_04 = pre["pooled_1990_2004"]
    p90_09 = pre["pooled_1990_2009"]
    assert (p90_04["coord_k"], p90_04["n_tokens"]) == (27, 30)
    assert (p90_09["coord_k"], p90_09["n_tokens"]) == (36, 40)
    assert pre["weighted_by_bin_pop_n"]["1990_2009_strict_pct"] == 90.4
    print(f"[OK] Pre-2010 U+002E: 1990-2009={p90_09['coord_k']}/{p90_09['n_tokens']} ({p90_09['coord_pct_strict']:.1f}%, pop-wt 90.4%)")


def verify_news_small_cluster() -> None:
    df = pd.read_csv(ROOT / "data" / "panel_news_articles.csv")
    pre_c = df[df["year"] <= 2022].groupby("outlet_id").size()
    post_c = df[df["year"] >= 2025].groupby("outlet_id").size()
    rep_o = sorted(set(pre_c[pre_c >= 20].index) & set(post_c[post_c >= 20].index))
    sub = df[df["outlet_id"].isin(rep_o) & ((df["year"] <= 2022) | (df["year"] >= 2025))].copy()
    sub["post"] = (sub["year"] >= 2025).astype(float)
    sub["log_len"] = np.log(sub["hangul_chars"].clip(lower=1))
    sub["y"] = sub["has_middot"].astype(float)
    for col in ("y", "post", "log_len"):
        sub[col + "_dm"] = sub[col] - sub.groupby("outlet_id")[col].transform("mean")

    gids = sub["outlet_id"].values
    X = sub[["post_dm", "log_len_dm"]].values
    y = sub["y_dm"].values
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ (X.T @ y)
    resid = y - X @ beta
    G = len(rep_o)
    meat = np.zeros((2, 2))
    Xe0 = np.zeros((G, 2))
    XX_g = np.zeros((G, 2, 2))
    x1 = sub["log_len_dm"].values
    b0_len = (x1 @ y) / (x1 @ x1)
    e0 = y - b0_len * x1

    for idx_g, g in enumerate(rep_o):
        m = gids == g
        Xg = X[m]
        s = Xg.T @ resid[m]
        meat += np.outer(s, s)
        Xe0[idx_g] = Xg.T @ e0[m]
        XX_g[idx_g] = Xg.T @ Xg

    V_obs = (G / (G - 1)) * (XtX_inv @ meat @ XtX_inv)
    se_pp = float(np.sqrt(V_obs[0, 0]) * 100.0)
    beta_pp = float(beta[0] * 100.0)
    t_obs = abs(beta_pp / se_pp)
    p_t12 = float(2.0 * (1.0 - stats.t.cdf(t_obs, df=G - 1)))
    tcrit = float(stats.t.ppf(0.975, df=G - 1))

    bits = ((np.arange(1 << G)[:, None] >> np.arange(G)) & 1)
    W = 2.0 * bits - 1.0
    b_diff = (W @ Xe0) @ XtX_inv.T
    s_star = W[:, :, None] * Xe0[None, :, :] - np.einsum("gij,nj->ngi", XX_g, b_diff)
    v_proj = np.einsum("i,ngi->ng", XtX_inv[0], s_star)
    se_star = np.sqrt((G / (G - 1)) * np.sum(v_proj ** 2, axis=1))
    p_wcb = float(np.mean(np.abs(b_diff[:, 0] / se_star) >= t_obs - 1e-12))

    assert G == 13 and len(sub) == 29058
    print(f"[OK] News FE (G={G}, n={len(sub)}): {beta_pp:+.2f} pp (SE {se_pp:.2f}), t(12) 95% CI [{beta_pp - tcrit*se_pp:.2f}, {beta_pp + tcrit*se_pp:.2f}] P={p_t12:.4f}, exact WCB P={p_wcb:.4f}")


def main() -> None:
    verify_yonhap_aggregates_and_bootstrap()
    verify_news_small_cluster()
    print("ALL YONHAP, BOOTSTRAP, AND SMALL-CLUSTER OFFLINE CHECKS PASSED.")


if __name__ == "__main__":
    main()
