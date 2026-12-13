"""
Step 7: dividend-yield traps -- can we predict dividend cuts, and does avoiding likely cutters help?
Data  : data/external/dividend-yield-traps.csv (Quotelinks Research, CC BY 4.0), 13,260 company-years,
        formation each June 2013-2025.
Output: outputs/dividend_study.md, outputs/dividend_*.csv, outputs/figures/dividend_study.png

Design
  * Label  : dividend_cut_next_fiscal_year (1 = cash dividends fall >= 25% or are eliminated).
  * Walk-forward: to score formation year t, train only on formation years <= t-1. Test years 2017-2025.
  * Baselines first: "high yield = risky" (the study's own idea), "cut last year -> cut again"
    (the persistence rule), then logistic regression and gradient boosting.
  * Features known at formation: yield, ln market value, within-year yield rank, sector, yield one year
    earlier and its change, and last year's dividend growth. Dividends are recovered as yield x market value:
    the June-t yield is built from the dividends of the fiscal year in the latest 10-K, so the dividend change
    since the previous June (and with it last year's cut flag, which it reproduces for 99.9% of rows) is public
    at formation. "gbm_no_divgrowth" is the earlier specification without the dividend-growth features.
  * Fair baselines: besides "yield" and "cut last year" there is a one-feature rule on |change in yield|
    and a logistic regression that is given the nonlinear terms the gradient-boosting model can find.
  * Early stopping is switched OFF so that every model really uses 200 boosting iterations in every year
    (scikit-learn turns it on automatically above 10,000 training rows, which changed 2024 and 2025).
  * Part 2: a yield-trap-avoidance portfolio built from the walk-forward model scores.
Run: python -I src/07_dividend_cut_study.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["pdf.fonttype"] = 42       # embed TrueType fonts (Type 3 fonts are rejected by some journals)
import matplotlib.pyplot as plt
import re

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
(OUT / "figures").mkdir(parents=True, exist_ok=True)
TEST_YEARS = list(range(2017, 2026))
LABEL = "dividend_cut_next_fiscal_year"


# ------------------------------------------------------------------------------ data
_LEGAL = {"inc", "corp", "corporation", "co", "company", "ltd", "limited", "plc", "llc", "lp", "holdings",
          "holding", "group", "the", "sa", "nv", "de", "ny"}


def _norm(name):
    """Company name without case, punctuation and legal suffixes ('Investors Bancorp Inc' == 'Investors Bancorp, Inc.')."""
    return " ".join(w for w in re.findall(r"[a-z0-9]+", str(name).lower()) if w not in _LEGAL)


def load(strict_link=False):
    """strict_link=True drops every lagged variable whose previous-year row carries a different (normalised)
    company name under the same ticker symbol: guards against ticker reuse, at the price of also dropping
    genuine renames such as Avago -> Broadcom."""
    d = pd.read_csv(ROOT / "data" / "external" / "dividend-yield-traps.csv")
    d["yr"] = d.formation_month_end // 10000
    d = d.rename(columns={"dividend_yield": "yld", "excess_vs_size_peers_12m": "excess"})
    d["ln_mv"] = np.log(d.market_value_usd)
    d["yld_rank"] = d.groupby("yr").yld.rank(pct=True)
    d["top5"] = d.yld_rank > 0.95                       # per-June top 5% (the README's definition)
    prev = d[["symbol", "yr", "company", "yld", LABEL, "market_value_usd"]].copy()
    prev["yr"] += 1
    prev = prev.rename(columns={"yld": "yld_lag", LABEL: "cut_lag", "company": "company_lag", "market_value_usd": "mv_lag"})
    d = d.merge(prev, on=["symbol", "yr"], how="left")
    prev_r = d[["symbol", "yr", "return_12m", "excess"]].copy()
    prev_r["yr"] += 1                           # return over the 12 months up to this June: known at formation
    prev_r = prev_r.rename(columns={"return_12m": "ret_lag", "excess": "exc_lag"})
    d = d.merge(prev_r, on=["symbol", "yr"], how="left")
    if strict_link:
        bad = d.company_lag.notna() & (d.company_lag.map(_norm) != d.company.map(_norm))
        d.loc[bad, ["yld_lag", "cut_lag", "ret_lag", "exc_lag", "mv_lag"]] = np.nan
    d["d_yld"] = d.yld - d.yld_lag
    d["has_lag"] = d.yld_lag.notna().astype(float)
    # dividends = yield x market value (both from the same June row), so last year's dividend change is known in June
    div_lag = d.yld_lag * d.mv_lag
    d["div_g"] = np.where(div_lag > 0, d.yld * d.market_value_usd / div_lag, np.nan)       # D_t / D_{t-1}
    d["ln_dg"] = np.log(d.div_g.clip(1e-3, 1e3))
    d["spike"] = (d.div_g >= 1.5).astype(float).where(d.div_g.notna())                       # dividend up 50%+: often a special
    # nonlinear terms: the change in yield matters in both directions (U-shape), so a fair linear model needs them
    d["abs_dyld"] = d.d_yld.abs()
    d["dyld_sq"] = d.d_yld ** 2
    d["yld_sq"] = d.yld ** 2
    d["dyld_up"] = d.d_yld.clip(lower=0)
    d["dyld_dn"] = (-d.d_yld).clip(lower=0)
    d = pd.concat([d, pd.get_dummies(d.sector, prefix="sec", dtype=float)], axis=1)
    return d


BASE_PRICE = ["yld", "ln_mv", "yld_rank", "yld_lag", "d_yld", "has_lag"]
DIVG = ["ln_dg", "spike"]                       # last year's dividend growth: reconstructed from yield x market value
BASE = BASE_PRICE + DIVG
NONLIN = ["abs_dyld", "dyld_sq", "yld_sq", "dyld_up", "dyld_dn"]


def models(feats):
    return {
        "logit": (make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                                LogisticRegression(C=0.5, max_iter=1000)), feats),
        "gbm": (HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=200,
                                               l2_regularization=1.0, early_stopping=False, random_state=0), feats),
    }


# ------------------------------------------------------------------------------ descriptive check
def descriptive(d):
    lab = d.dropna(subset=[LABEL])
    q = lab.groupby("yield_quintile").agg(n=("symbol", "size"), median_yield=("yld", "median"),
                                          cut_rate=(LABEL, "mean"))
    q["missing_label"] = d.groupby("yield_quintile")[LABEL].apply(lambda s: s.isna().mean())
    q["cut_ci95"] = 1.96 * np.sqrt(q.cut_rate * (1 - q.cut_rate) / q.n)
    q["mean_excess_pts"] = d.groupby("yield_quintile").excess.mean() * 100
    rows = [("Top 5% (per June)", lab[lab.top5]), ("Yield >= 10%", lab[lab.yld >= 0.10])]
    extra = pd.DataFrame([dict(group=g, n=len(x), median_yield=x.yld.median(), cut_rate=x[LABEL].mean(),
                               mean_excess_pts=x.excess.mean() * 100) for g, x in rows])
    sec = (lab[lab.yield_quintile == 5].groupby("sector")
           .agg(n=("symbol", "size"), cut_rate=(LABEL, "mean"), mean_excess_pts=("excess", lambda s: s.mean() * 100))
           .query("n >= 30").sort_values("cut_rate", ascending=False))
    return q.round(4), extra.round(4), sec.round(4)


# ------------------------------------------------------------------------------ walk-forward
def walk_forward(d, only=None, lag=1):
    """only=("basic",) restricts the model variants that are fitted.
    lag=1: train on labelled years <= t-1 (main design); lag=2 stops training one year earlier (robustness check)."""
    sec = [c for c in d.columns if c.startswith("sec_")]
    variants = {"basic": BASE + sec, "no_divgrowth": BASE_PRICE + sec,
                "no_sector": BASE, "sector_only": sec,
                "with_past_return": BASE + sec + ["ret_lag", "exc_lag"],
                "nonlinear": BASE + sec + NONLIN}
    if only:
        variants = {k: v for k, v in variants.items() if k in only}
    scored = []                                   # one row per test company-year with every score
    for t in TEST_YEARS:
        tr = d[(d.yr <= t - lag)].dropna(subset=[LABEL])
        te = d[d.yr == t].copy()
        te["s_yield_rule"] = te.yld
        te["s_cut_last_year"] = te.cut_lag.fillna(0.0)
        te["s_absdyld_rule"] = te.abs_dyld.fillna(tr.abs_dyld.median())   # one-feature rule: size of last year's yield move
        for vname, feats in variants.items():
            for mname, (mdl, f) in models(feats).items():
                mdl.fit(tr[f], tr[LABEL].astype(int))
                te[f"s_{mname}_{vname}"] = mdl.predict_proba(te[f])[:, 1]
        scored.append(te)
    return pd.concat(scored, ignore_index=True)


def top_k_hits(g, col, k):
    """Expected number of positives among the k highest scores in g. Companies tied at the cut-off score are
    treated as equally likely to be chosen, so the answer does not depend on how the sort breaks ties
    (matters for the persistence rule, which only takes the values 0 and 1)."""
    sc = g[col].to_numpy(); y = g[LABEL].to_numpy()
    thr = np.sort(sc)[::-1][k - 1]
    above, tied = sc > thr, sc == thr
    return y[above].sum() + (k - above.sum()) * y[tied].mean()


def evaluate(s):
    cols = [c for c in s.columns if c.startswith("s_")]
    lab = s.dropna(subset=[LABEL])
    rows, per_year = [], []
    for c in cols:
        aucs = {}
        for t, g in lab.groupby("yr"):
            aucs[t] = roc_auc_score(g[LABEL], g[c]) if g[LABEL].nunique() > 1 else np.nan
            per_year.append(dict(strategy=c[2:], year=t, auc=aucs[t]))
        # precision among the 5% of each year's companies with the highest score
        hit = []
        for t, g in lab.groupby("yr"):
            k = max(int(round(0.05 * len(g))), 1)
            hit.append(top_k_hits(g, c, k) / k)
        rows.append(dict(strategy=c[2:], pooled_auc=roc_auc_score(lab[LABEL], lab[c]),
                         mean_year_auc=np.nanmean(list(aucs.values())),
                         min_year_auc=np.nanmin(list(aucs.values())),
                         avg_precision=average_precision_score(lab[LABEL], lab[c]),
                         precision_top5pct=np.mean(hit)))
    res = pd.DataFrame(rows).sort_values("pooled_auc", ascending=False)   # unrounded: tables round once, at the end
    return res, pd.DataFrame(per_year)


# ------------------------------------------------------------------------------ portfolios
def portfolios(s):
    s = s.dropna(subset=["excess"]).copy()
    # model-flagged = riskiest 30% of the top quintile by the gbm (basic) score, ranked within each year
    q5 = s.yield_quintile == 5
    s["risk_rank_in_q5"] = np.nan
    s.loc[q5, "risk_rank_in_q5"] = s[q5].groupby("yr").s_gbm_basic.rank(pct=True)
    groups = {
        "All payers": s,
        "Lowest-yield quintile (Q1)": s[s.yield_quintile == 1],
        "Highest-yield quintile (Q5)": s[q5],
        "Q5 excluding yield >= 10%": s[q5 & (s.yld < 0.10)],
        "Q5 excluding model-flagged 30% (gbm)": s[q5 & (s.risk_rank_in_q5 <= 0.70)],
        "Q5 model-flagged 30% only (gbm)": s[q5 & (s.risk_rank_in_q5 > 0.70)],
        "Q5 excluding those that cut last year": s[q5 & (s.cut_lag.fillna(0) == 0)],
    }
    yr_tab, rows = {}, []
    for name, g in groups.items():
        y = g.groupby("yr").agg(ret=("return_12m", "mean"), exc=("excess", "mean"), n=("symbol", "size"))
        yr_tab[name] = y.exc
        rows.append(dict(portfolio=name, avg_names_per_year=y.n.mean(), mean_return_pct=y.ret.mean() * 100,
                         mean_excess_pts=y.exc.mean() * 100, std_excess_pts=y.exc.std(ddof=1) * 100,
                         years_beating_peers=f"{int((y.exc > 0).sum())}/{len(y)}"))
    tab = pd.DataFrame(rows).round(2)
    per_year = pd.DataFrame(yr_tab).mul(100).round(2)
    diff = per_year["Q5 excluding model-flagged 30% (gbm)"] - per_year["Highest-yield quintile (Q5)"]
    return tab, per_year, diff


# ------------------------------------------------------------------------------ main
def main():
    d = load()
    q, extra, sec = descriptive(d)
    s = walk_forward(d)
    res, per_year_auc = evaluate(s)
    ptab, pyear, diff = portfolios(s)

    q.to_csv(OUT / "dividend_quintile_check.csv")
    res = res.round(4)
    res.to_csv(OUT / "dividend_cut_model_results.csv", index=False)
    per_year_auc.to_csv(OUT / "dividend_cut_auc_by_year.csv", index=False)
    ptab.to_csv(OUT / "dividend_portfolio_results.csv", index=False)
    pyear.to_csv(OUT / "dividend_portfolio_excess_by_year.csv")

    # ---- figure
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.6))
    labels = [f"Q{i}" for i in q.index] + ["Top 5%", "≥10% yld"]
    vals = list(q.cut_rate * 100) + list(extra.cut_rate * 100)
    ax[0].bar(labels, vals, color=["#8aa6c1"] * 5 + ["#c0504d", "#c0504d"])
    ax[0].set_title("Dividend-cut rate by yield group"); ax[0].set_ylabel("% cutting ≥25% next fiscal year")
    for i, v in enumerate(vals):
        ax[0].text(i, v + 0.6, f"{v:.0f}%", ha="center", fontsize=8)
    for strat, c in [("yield_rule", "#999"), ("cut_last_year", "#bbb"), ("logit_basic", "#4f81bd"),
                     ("gbm_basic", "#1f4e79"), ("gbm_no_divgrowth", "#c0504d")]:
        g = per_year_auc[per_year_auc.strategy == strat]
        ax[1].plot(g.year, g.auc, marker="o", label=strat, color=c)
    ax[1].axhline(0.5, color="k", lw=0.5, ls=":"); ax[1].set_title("Walk-forward AUC by test year")
    ax[1].legend(fontsize=7); ax[1].set_xlabel("formation year")
    pyear[["Highest-yield quintile (Q5)", "Q5 excluding model-flagged 30% (gbm)", "All payers"]].plot(ax=ax[2], marker="o")
    ax[2].axhline(0, color="k", lw=0.5); ax[2].set_title("Excess return vs size peers (pts)")
    ax[2].legend(fontsize=7); ax[2].set_xlabel("formation year")
    plt.tight_layout(); plt.savefig(OUT / "figures" / "dividend_study.png", dpi=130); plt.close()

    # ---- report
    n_lab = d[LABEL].notna().sum()
    md = [
        "# Dividend-yield traps: predicting cuts and avoiding them", "",
        f"Data: Quotelinks Research, *High-Dividend Yield Traps* dataset (CC BY 4.0), {len(d):,} company-years, "
        f"formation June 2013-2025. {n_lab:,} have a cut label; {d[LABEL].isna().sum()} do not "
        "(label missing is not random: it plausibly includes firms that stopped filing, so cut rates may be "
        "understated). Walk-forward test years 2017-2025: to score year t the models are trained on years <= t-1 only.", "",
        "## 1. Replication of the dataset's headline numbers (all reproduce)", "",
        q.reset_index().to_markdown(index=False), "", extra.to_markdown(index=False), "",
        "Cut rate of the highest-yield quintile by sector (n >= 30):", "", sec.reset_index().to_markdown(index=False), "",
        "## 2. Can dividend cuts be predicted? (walk-forward, 2017-2025)", "",
        "`yield_rule` = score by yield alone; `cut_last_year` = persistence rule (last year's cut flag, public in June); "
        "`absdyld_rule` = size of last year's yield change; `no_divgrowth` = without last year's dividend growth. "
        "`no_sector` / `sector_only` are ablations: "
        "what the models do without sector, and with sector alone.", "",
        res.to_markdown(index=False), "",
        "## 3. Does avoiding predicted cutters help? (portfolio view, equal-weighted by year)", "",
        "Excess return is versus size-matched peers, as defined by the dataset. 'Model-flagged' = the 30% of "
        "highest-yield-quintile stocks with the highest walk-forward gbm cut probability.", "",
        ptab.to_markdown(index=False), "", "Excess return vs size peers by year (pts):", "", pyear.to_markdown(), "",
        f"Avoidance minus plain Q5, mean {diff.mean():.2f} pts/yr, positive in {int((diff > 0).sum())} of {len(diff)} years.", "",
        "## Caveats", "",
        "- Nine test years; portfolio differences are indicative, not significant. No statistical test claims are made.",
        "- Dataset has few features (yield, size, sector, one lag); models cannot see payout ratio, earnings or debt.",
        "- Returns are 12-month June-to-June and ignore transaction costs and taxes.",
        "- Cut definition is based on total cash paid, so it also flags the end of special dividends and share-count changes.",
        "- Yield is computed from dividends already paid, so it lags announced changes (dataset's own limitation).",
    ]
    (OUT / "dividend_study.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
