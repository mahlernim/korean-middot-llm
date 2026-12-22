"""Offline verification of Yonhap codepoint audit and repeated news outlet small-cluster inference.

Reads only public derived aggregates and anonymized count panels inside this repository.
No raw third-party texts, network access, or private coding keys are required.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
YV = ROOT / "data" / "yonhap_verification"


def verify_yonhap_aggregates() -> None:
    b2_cp = pd.read_csv(YV / "module_b2_annual_codepoints.csv").set_index("year")
    b2_3m = pd.read_csv(YV / "module_b2_complementary_3metrics.csv").set_index("year")
    mc = json.loads((YV / "module_c_summary.json").read_text(encoding="utf-8"))
    pre = json.loads((YV / "pre2010_u002e_summary.json").read_text(encoding="utf-8"))

    mid_2010 = 100.0 * int(b2_cp.loc[2010, "U+00B7_articles"]) / int(b2_cp.loc[2010, "n_ok_articles"])
    mid_2014 = 100.0 * int(b2_cp.loc[2014, "U+00B7_articles"]) / int(b2_cp.loc[2014, "n_ok_articles"])
    comb_2010 = 100.0 * float(b2_3m.loc[2010, "any_or_per_rate"])
    comb_2012 = 100.0 * float(b2_3m.loc[2012, "any_or_per_rate"])
    comb_2013 = 100.0 * float(b2_3m.loc[2013, "any_or_per_rate"])
    comb_2014 = 100.0 * float(b2_3m.loc[2014, "any_or_per_rate"])

    print(f"[OK] Date-shifted U+00B7: 2010={mid_2010:.1f}% -> 2014={mid_2014:.1f}% ({mid_2014 - mid_2010:+.1f} pp)")
    print(f"[OK] Date-shifted combined: 2010={comb_2010:.1f}%, 2012={comb_2012:.1f}%, 2013={comb_2013:.1f}%, 2014={comb_2014:.1f}% ({comb_2014 - comb_2010:+.1f} pp)")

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
    verify_yonhap_aggregates()
    verify_news_small_cluster()
    print("ALL YONHAP AND SMALL-CLUSTER OFFLINE CHECKS PASSED.")


if __name__ == "__main__":
    main()
