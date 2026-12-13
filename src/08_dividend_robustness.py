"""
Step 8: robustness checks for the dividend-cut study (reuses step 7's walk-forward scores).
  1. Flag-rule table: flag the riskiest 5% / 10% of each June's companies, how many really cut?
  2. Calibration of the gbm cut probabilities (deciles + Brier score vs a constant guess).
  3. Uncertainty: clustered bootstrap CIs for the AUC and the AUC gap (by company and by year) and a t-interval,
     with minimum detectable effect, for 'avoid flagged' minus 'plain top quintile' (only 9 yearly observations,
     so a percentile bootstrap would undercover and depends on the seed).
  4. Missing-label sensitivity: treat the 294 unlabeled rows as cuts / as non-cuts.
  5. What happened to returns of eventual cutters vs non-cutters inside the top quintile (hindsight view).
Output: outputs/dividend_robustness.md, outputs/dividend_robustness_*.csv, outputs/figures/dividend_robustness.png
Run: python -I src/08_dividend_robustness.py
"""
import importlib.util
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["pdf.fonttype"] = 42       # embed TrueType fonts
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import brier_score_loss, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
(OUT / "figures").mkdir(parents=True, exist_ok=True)
spec = importlib.util.spec_from_file_location("study", ROOT / "src" / "07_dividend_cut_study.py")
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)
LABEL = study.LABEL
SCORE = "s_gbm_basic"
rng = np.random.default_rng(42)
B = 2000


def flag_table(lab):
    rows = []
    total_cuts = lab[LABEL].sum()
    for name, col in [("gbm model", SCORE), ("highest yield only", "s_yield_rule")]:
        for frac in (0.05, 0.10):
            flagged = []
            for t, g in lab.groupby("yr"):
                k = max(int(round(frac * len(g))), 1)
                flagged.append(g.sort_values(col, ascending=False).head(k))
            f = pd.concat(flagged)
            rows.append(dict(rule=f"{name}, riskiest {int(frac * 100)}%", flagged=len(f),
                             cut_rate=f[LABEL].mean(), base_rate=lab[LABEL].mean(),
                             lift=f[LABEL].mean() / lab[LABEL].mean(),
                             share_of_all_cuts_caught=f[LABEL].sum() / total_cuts,
                             worst_year_cut_rate=f.groupby("yr")[LABEL].mean().min(),
                             best_year_cut_rate=f.groupby("yr")[LABEL].mean().max()))
    return pd.DataFrame(rows).round(3)


def calibration(lab):
    d = lab[[SCORE, LABEL]].copy()
    d["decile"] = pd.qcut(d[SCORE].rank(method="first"), 10, labels=False) + 1
    cal = d.groupby("decile").agg(n=(LABEL, "size"), mean_predicted=(SCORE, "mean"), actual_cut_rate=(LABEL, "mean"))
    brier = brier_score_loss(d[LABEL], d[SCORE])
    brier_const = brier_score_loss(d[LABEL], np.full(len(d), d[LABEL].mean()))
    return cal.round(3), brier, brier_const


def boot_auc(lab, score, other=None, cluster="symbol", B=1000, seed=42):
    """95% percentile interval for AUC(score), or AUC(score) - AUC(other), resampling whole clusters
    (cluster='symbol': companies; cluster='yr': formation years; cluster=None: single company-years)."""
    r = np.random.default_rng(seed)
    y, a = lab[LABEL].values, lab[score].values
    b = lab[other].values if other else None
    keys = np.arange(len(y)) if cluster is None else lab[cluster].values
    groups = {k: np.where(keys == k)[0] for k in np.unique(keys)}
    ks = np.array(list(groups))
    out = []
    for _ in range(B):
        ii = np.concatenate([groups[k] for k in r.choice(ks, len(ks))])
        if y[ii].min() == y[ii].max():
            continue
        v = roc_auc_score(y[ii], a[ii])
        out.append(v - roc_auc_score(y[ii], b[ii]) if other else v)
    return np.percentile(out, [2.5, 50, 97.5])


def t_interval(x, level=0.95):
    """Mean, t-based interval and minimum detectable effect (80% power, 5% two-sided) of yearly values."""
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    n = len(x)
    se = x.std(ddof=1) / np.sqrt(n)
    tc = stats.t.ppf(1 - (1 - level) / 2, n - 1)
    mde = (tc + stats.t.ppf(0.80, n - 1)) * se
    return x.mean(), x.mean() - tc * se, x.mean() + tc * se, mde, x.mean() / se


def avoid_vs_plain(s):
    s = s.dropna(subset=["excess"]).copy()
    q5 = s[s.yield_quintile == 5].copy()
    q5["rk"] = q5.groupby("yr")[SCORE].rank(pct=True)
    yrs = sorted(q5.yr.unique())

    def stat(df):
        diffs = []
        for t in yrs:
            g = df[df.yr == t]
            diffs.append(g[g.rk <= 0.70].excess.mean() - g.excess.mean())
        return np.nanmean(diffs) * 100, np.array(diffs) * 100

    point, yearly = stat(q5)
    firm_boot = []
    groups = {t: q5[q5.yr == t] for t in yrs}
    for _ in range(B):
        parts = [g.iloc[rng.integers(0, len(g), len(g))] for g in groups.values()]
        firm_boot.append(stat(pd.concat(parts))[0])
    return point, yearly, np.percentile(firm_boot, [2.5, 97.5]), t_interval(yearly)


def missing_sensitivity(d, s):
    out = []
    lab_all = d[d.yr >= 2013]
    for name, fill in [("drop missing (main analysis)", None), ("missing = no cut", 0.0), ("missing = cut (worst case)", 1.0)]:
        x = lab_all.copy()
        if fill is not None:
            x[LABEL] = x[LABEL].fillna(fill)
        x = x.dropna(subset=[LABEL])
        q5 = x[x.yield_quintile == 5]
        top5 = x[x.top5]
        t = s.copy()
        if fill is not None:
            t[LABEL] = t[LABEL].fillna(fill)
        t = t.dropna(subset=[LABEL])
        out.append(dict(assumption=name, q5_cut_rate=q5[LABEL].mean(), top5pct_cut_rate=top5[LABEL].mean(),
                        yield10_cut_rate=x[x.yld >= 0.10][LABEL].mean(),
                        gbm_auc=roc_auc_score(t[LABEL], t[SCORE]), yield_rule_auc=roc_auc_score(t[LABEL], t["s_yield_rule"])))
    return pd.DataFrame(out).round(3)


def cutters_vs_not(d):
    base = d[(d.yield_quintile == 5)].dropna(subset=[LABEL, "excess"])
    frames = []
    for name, q in [("All years", base), ("Excluding June 2020 (COVID rebound)", base[base.yr != 2020])]:
        g = q.groupby(LABEL).agg(n=("symbol", "size"), mean_return_pct=("return_12m", lambda x: x.mean() * 100),
                                  mean_excess_pts=("excess", lambda x: x.mean() * 100),
                                  median_excess_pts=("excess", lambda x: x.median() * 100))
        g.index = [f"{name}: did not cut", f"{name}: cut >= 25%"]
        frames.append(g)
    return pd.concat(frames).round(2)


def main():
    d = study.load()
    s = study.walk_forward(d)
    lab = s.dropna(subset=[LABEL])
    ft = flag_table(lab)
    cal, brier, brier_c = calibration(lab)
    gap_co = boot_auc(lab, SCORE, "s_yield_rule", "symbol")
    gap_yr = boot_auc(lab, SCORE, "s_yield_rule", "yr")
    auc_co = boot_auc(lab, SCORE, None, "symbol")
    auc_yr = boot_auc(lab, SCORE, None, "yr")
    point, yearly, ci_firm, tint = avoid_vs_plain(s)
    ms = missing_sensitivity(d, s)
    cv = cutters_vs_not(d)

    ft.to_csv(OUT / "dividend_robustness_flag_rule.csv", index=False)
    cal.to_csv(OUT / "dividend_robustness_calibration.csv")
    ms.to_csv(OUT / "dividend_robustness_missing_labels.csv", index=False)

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.4))
    ax[0].plot([0, cal.mean_predicted.max() * 100 + 5], [0, cal.mean_predicted.max() * 100 + 5], "k:", lw=0.8, label="perfect")
    ax[0].plot(cal.mean_predicted * 100, cal.actual_cut_rate * 100, "o-", color="#1f4e79", label="model (deciles)")
    ax[0].set_xlabel("predicted cut probability (%)"); ax[0].set_ylabel("actual cut rate (%)")
    ax[0].set_title("Calibration, walk-forward 2017-2025"); ax[0].legend()
    labs = ft.rule.str.replace(", riskiest ", "\n")
    ax[1].bar(range(len(ft)), ft.cut_rate * 100, color=["#1f4e79", "#1f4e79", "#999", "#999"])
    ax[1].axhline(lab[LABEL].mean() * 100, color="#c0504d", ls="--", label="all companies")
    ax[1].set_xticks(range(len(ft))); ax[1].set_xticklabels(labs, fontsize=8)
    ax[1].set_ylabel("% that cut next fiscal year"); ax[1].set_title("Cut rate among flagged companies"); ax[1].legend()
    for i, v in enumerate(ft.cut_rate * 100):
        ax[1].text(i, v + 0.8, f"{v:.0f}%", ha="center", fontsize=9)
    plt.tight_layout(); plt.savefig(OUT / "figures" / "dividend_robustness.png", dpi=130); plt.close()

    md = [
        "# Dividend study: robustness checks", "",
        "Same walk-forward scores as step 7 (train on years <= t-1, test 2017-2025). Model = gradient boosting, basic features.", "",
        "## 1. Flag rule: if you flag the riskiest companies each June, how many really cut?", "",
        ft.to_markdown(index=False), "",
        "`lift` = flagged cut rate / overall cut rate. `share_of_all_cuts_caught` = share of all cuts that fall inside the flagged group.", "",
        "## 2. Calibration", "",
        cal.reset_index().to_markdown(index=False), "",
        f"Brier score: model {brier:.4f} vs constant base-rate guess {brier_c:.4f} (lower is better).", "",
        "## 3. Uncertainty", "",
        f"- AUC of the gbm: 95% interval {auc_co[0]:.3f}-{auc_co[2]:.3f} resampling companies, "
        f"{auc_yr[0]:.3f}-{auc_yr[2]:.3f} resampling the 9 formation years.",
        f"- AUC gap, gbm minus yield-only rule: {gap_co[1]:.3f}; 95% interval {gap_co[0]:.3f}-{gap_co[2]:.3f} (companies), "
        f"{gap_yr[0]:.3f}-{gap_yr[2]:.3f} (years).",
        f"- Avoid-flagged-30% minus plain highest-yield quintile, mean excess return difference: **{point:+.2f} pts/yr**. "
        f"Primary interval, t-based on the 9 yearly differences (8 d.f.): [{tint[1]:+.2f}, {tint[2]:+.2f}], t = {tint[4]:+.2f}. "
        f"Minimum detectable effect (80% power, 5% test) = {tint[3]:.1f} pts/yr. "
        f"For reference, resampling companies within years (conditional on the 9 years, so too narrow): "
        f"[{ci_firm[0]:+.2f}, {ci_firm[1]:+.2f}]. Yearly differences (pts): "
        + ", ".join(f"{t}: {v:+.1f}" for t, v in zip(study.TEST_YEARS, yearly)) + ".",
        "- Read: if the interval spans zero, the data cannot tell the avoidance strategy apart from doing nothing; "
        "effects smaller than the minimum detectable effect could not have been found.", "",
        "## 4. Missing-label sensitivity (294 company-years have no cut label)", "",
        ms.to_markdown(index=False), "",
        "## 5. Hindsight view inside the highest-yield quintile", "",
        cv.reset_index(names="group").to_markdown(index=False), "",
        "This conditions on the outcome, so it cannot be traded on and says nothing about whether cut risk was priced: "
        "even with perfectly priced risk, companies that turn out to cut would on average earn less, because the cut "
        "itself is news. Cutters look better over all years only because of June 2020: 79 cutters in that group "
        "rebounded by about +84% after the COVID crash. Without 2020 (an exclusion chosen after seeing the full-sample "
        "result), raw returns are similar (cutters 7.4% vs 6.7%) and cutters trail size peers by about 1.6 points more.",
    ]
    (OUT / "dividend_robustness.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
