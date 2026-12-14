"""
Step 9: extended analysis for the article. Produces every figure (article/figures) and LaTeX table
(article/tables) used in the manuscript, plus outputs/dividend_extended.md and outputs/ext_*.csv.

Builds on step 7 (walk-forward scores) and step 8 (robustness helpers).
Run: python -I src/09_dividend_extended.py
"""
import importlib.util
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["pdf.fonttype"] = 42       # embed TrueType fonts
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import precision_recall_curve, roc_auc_score, roc_curve, average_precision_score
from sklearn.pipeline import make_pipeline

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
(OUT / "figures").mkdir(parents=True, exist_ok=True)
FIG = ROOT / "article" / "figures"
TAB = ROOT / "article" / "tables"
FIG.mkdir(parents=True, exist_ok=True)
TAB.mkdir(parents=True, exist_ok=True)


def _load(name, fn):
    spec = importlib.util.spec_from_file_location(name, ROOT / "src" / fn)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


study = _load("study", "07_dividend_cut_study.py")
rob = _load("rob", "08_dividend_robustness.py")
LABEL, TEST_YEARS = study.LABEL, study.TEST_YEARS
rng = np.random.default_rng(7)
NUMS = {}                                       # key numbers, dumped to json for cross-checking

BLUE, GREY, RED, LBLUE = "#1f4e79", "#7f7f7f", "#b03a2e", "#8aa6c1"
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titlesize": 9.5, "axes.labelsize": 9,
                     "legend.fontsize": 8, "figure.dpi": 150})


# ------------------------------------------------------------------ helpers
def esc(x):
    s = str(x)
    if "\\" in s:          # already contains LaTeX markup: leave untouched
        return s
    for a, b in [("\\", "\\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#"),
                 (">=", r"$\geq$"), ("<=", r"$\leq$"), (">", r"$>$"), ("<", r"$<$"), ("≥", r"$\geq$"), ("−", "-"), ("≤", r"$\leq$"), ("×", r"$\times$")]:
        s = s.replace(a, b)
    return s


ALIGN_OVERRIDE = {"t_models": "p{4.3cm}rrrrr", "t_portfolios": "p{4.2cm}rrrrr", "t_segments": "p{3.4cm}rrrr",
                  "t_missing": "p{4.0cm}rrrrr", "t_flag": "p{3.0cm}rrrrrr", "t_flagged_profile": "p{3.2cm}rrrrrr",
                  "t_importance": "p{5cm}rr", "t_sector": "p{3.3cm}rrrrrrr", "t_hindsight": "p{4.8cm}rrrr", "t_dyld": "p{2.9cm}rrrrrrr",
                  "t_fm": "p{2.1cm}p{3.5cm}p{2.3cm}rrr"}


def wrap_header(h, first=False, width=10):
    if "shortstack" in h:
        return h
    words, lines, cur = h.split(" "), [], ""
    for w_ in words:
        vis = len(cur.replace("\\", "")) + 1 + len(w_.replace("\\", ""))
        if cur and vis > width:
            lines.append(cur); cur = w_
        else:
            cur = (cur + " " + w_).strip()
    lines.append(cur)
    if len(lines) == 1:
        return lines[0]
    return "\\shortstack[" + ("l" if first else "r") + "]{" + "\\\\".join(lines) + "}"


def tabular(df, name, header=None, fmt=None, align=None, bold_rows=()):
    fmt = fmt or {}
    cols = list(df.columns)
    header = header or cols
    align = ALIGN_OVERRIDE.get(name) or align or ("l" + "r" * (len(cols) - 1))
    align = re.sub(r"p\{([0-9.]+cm)\}", r">{\\raggedright\\arraybackslash}p{\1}", align)   # ragged-right text columns (needs the array package)
    hdr = [wrap_header(esc(h), first=(i == 0)) for i, h in enumerate(header)]
    lines = [r"\begin{tabular}{" + align + "}", r"\toprule", " & ".join(hdr) + r" \\", r"\midrule"]
    for i, (_, row) in enumerate(df.iterrows()):
        cells = []
        for c in cols:
            v = row[c]
            if isinstance(v, str):
                t = esc(v)
            elif pd.isna(v):
                t = "--"
            elif c in fmt:
                t = fmt[c].format(v) if isinstance(fmt[c], str) else fmt[c](v)
            elif isinstance(v, (int, np.integer)):
                t = f"{v:,}"
            else:
                t = f"{v:.3f}"
            cells.append(t.replace("-", "$-$") if (t[:1] == "-" and len(t) > 1 and t[1].isdigit()) else t)
        line = " & ".join(cells) + r" \\"
        if i in bold_rows:
            line = " & ".join(r"\textbf{" + c + "}" for c in cells) + r" \\"
        lines.append(line)
    lines += [r"\bottomrule", r"\end{tabular}"]
    (TAB / f"{name}.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def savefig(name):
    plt.tight_layout()
    plt.savefig(FIG / f"{name}.pdf")
    plt.savefig(FIG / f"{name}.png", dpi=200)
    plt.close()


MD = []


def md(title, df=None, note=None):
    MD.append(f"## {title}\n")
    if df is not None:
        MD.append(df.to_markdown(index=isinstance(df.index, pd.MultiIndex) or df.index.name is not None) + "\n")
    if note:
        MD.append(note + "\n")


# ------------------------------------------------------------------ data & walk-forward scores
d = study.load()
s = study.walk_forward(d)
SEC = [c for c in d.columns if c.startswith("sec_")]
FEATS = study.BASE + SEC

# extra model: random forest (walk-forward, same features)
s["s_rf_basic"] = np.nan
for t in TEST_YEARS:
    tr = d[d.yr <= t - 1].dropna(subset=[LABEL])
    rf = make_pipeline(SimpleImputer(strategy="median"),
                       RandomForestClassifier(n_estimators=300, min_samples_leaf=20, random_state=0, n_jobs=-1))
    rf.fit(tr[FEATS], tr[LABEL].astype(int))
    m = s.yr == t
    s.loc[m, "s_rf_basic"] = rf.predict_proba(s.loc[m, FEATS])[:, 1]
lab = s.dropna(subset=[LABEL]).copy()

# ------------------------------------------------------------------ A. descriptive
pooled = d.copy()
pooled["mv_bn"] = pooled.market_value_usd / 1e9
rows = []
for name, col, scale in [("Dividend yield (\\%)", "yld", 100), ("Market value (\\$ bn)", "mv_bn", 1),
                         ("12-month return (\\%)", "return_12m", 100), ("Excess return vs size peers (pts)", "excess", 100)]:
    x = pooled[col].dropna() * scale
    rows.append([name, len(x), x.mean(), x.std(), x.quantile(.05), x.median(), x.quantile(.95)])
x = pooled[LABEL].dropna()
rows.append(["Dividend cut next fiscal year (share)", len(x), x.mean(), x.std(), np.nan, np.nan, np.nan])
summ = pd.DataFrame(rows, columns=["Variable", "N", "Mean", "SD", "P5", "Median", "P95"])
tabular(summ, "t_summary",
        header=["Variable", "N", "Mean", "SD", "P5", "Median", "P95"],
        fmt={c: "{:,.2f}" for c in ["Mean", "SD", "P5", "Median", "P95"]})
md("Summary statistics (pooled)", summ.round(3))

yr = d.groupby("yr").apply(lambda g: pd.Series({
    "n": len(g), "median_yield_pct": g.yld.median() * 100,
    "cut_all": g[LABEL].mean() * 100,
    "cut_q5": g[g.yield_quintile == 5][LABEL].mean() * 100,
    "cut_top5": g[g.top5][LABEL].mean() * 100,
    "exc_q5": g[g.yield_quintile == 5].excess.mean() * 100}), include_groups=False).reset_index()
yr["yr"] = yr.yr.astype(int)
tabular(yr, "t_by_year", header=["Formation year", "Companies", "Median yield (\\%)", "Cut rate, all (\\%)",
        "Cut rate, Q5 (\\%)", "Cut rate, top 5\\% (\\%)", "Excess return, Q5 (pts)"],
        fmt={"yr": "{:.0f}", "n": "{:,.0f}", "median_yield_pct": "{:.2f}", "cut_all": "{:.1f}", "cut_q5": "{:.1f}",
             "cut_top5": "{:.1f}", "exc_q5": "{:+.1f}"})
md("By formation year", yr.round(2))
NUMS["peak_cut_q5_year"] = int(yr.loc[yr.cut_q5.idxmax(), "yr"]); NUMS["peak_cut_q5"] = round(float(yr.cut_q5.max()), 1)
NUMS["min_cut_q5"] = round(float(yr.cut_q5.min()), 1); NUMS["min_cut_q5_year"] = int(yr.loc[yr.cut_q5.idxmin(), "yr"])
# provider's statement: "the highest-yield group beat the middle group in only 6 of 13 years"
_qm = d.groupby(["yr", "yield_quintile"]).agg(exc=("excess", "mean"), raw=("return_12m", "mean")).unstack()
NUMS["q5_beats_q3_years"] = dict(excess=int((_qm[("exc", 5)] > _qm[("exc", 3)]).sum()), raw=int((_qm[("raw", 5)] > _qm[("raw", 3)]).sum()),
                                 of=int(_qm[("exc", 5)].notna().sum()))

sec = d.groupby("sector").apply(lambda g: pd.Series({
    "n": len(g), "share": len(g) / len(d) * 100, "med_yld": g.yld.median() * 100,
    "cut_all": g[LABEL].mean() * 100,
    "q5_n": (g.yield_quintile == 5).sum(),
    "q5_share_of_sector": (g.yield_quintile == 5).mean() * 100,
    "cut_q5": g[g.yield_quintile == 5][LABEL].mean() * 100}), include_groups=False).sort_values("n", ascending=False).reset_index()
tabular(sec, "t_sector", header=["Sector", "Obs.", "Share (\\%)", "Median yield (\\%)", "Cut rate, all (\\%)",
        "In Q5", "Q5 share of sector (\\%)", "Cut rate, Q5 (\\%)"],
        fmt={"n": "{:,.0f}", "share": "{:.1f}", "med_yld": "{:.2f}", "cut_all": "{:.1f}", "q5_n": "{:,.0f}",
             "q5_share_of_sector": "{:.1f}", "cut_q5": "{:.1f}"})
md("By sector", sec.round(2))

d["size_t"] = d.groupby("yr").market_value_usd.transform(lambda x: pd.qcut(x.rank(method="first"), 3, labels=["Small", "Mid", "Large"]))
mat = d.pivot_table(index="size_t", columns="yield_quintile", values=LABEL, aggfunc="mean", observed=True) * 100
cnt = d.pivot_table(index="size_t", columns="yield_quintile", values=LABEL, aggfunc="count", observed=True)
mat_t = mat.round(1).reset_index()
mat_t.columns = ["Size tercile"] + [f"Q{c}" for c in mat.columns]
tabular(mat_t, "t_size_yield", fmt={f"Q{c}": "{:.1f}" for c in mat.columns})
md("Cut rate (%) by size tercile and yield quintile", mat_t)
NUMS["size_x_yield"] = mat.round(1).to_dict()

# ------------------------------------------------------------------ figure: groups and years
q = d.dropna(subset=[LABEL]).groupby("yield_quintile")[LABEL].mean() * 100
top5 = d[d.top5][LABEL].mean() * 100
y10 = d[d.yld >= .10][LABEL].mean() * 100
fig, ax = plt.subplots(1, 2, figsize=(6.4, 2.9), gridspec_kw={"width_ratios": [1, 1.25]})
labels = [f"Q{i}" for i in q.index] + ["Top 5%", "Yield\n≥10%"]
vals = list(q.values) + [top5, y10]
ax[0].bar(labels, vals, color=[LBLUE] * 5 + [RED, RED])
for i, v in enumerate(vals):
    ax[0].text(i, v + 1, f"{v:.0f}", ha="center", fontsize=7.5)
ax[0].set_ylabel("Dividend cut next fiscal year (%)"); ax[0].set_title("(a) By yield group")
ax[0].tick_params(axis="x", labelsize=7)
ax[1].plot(yr.yr, yr.cut_top5, "o-", color=RED, ms=3.5, label="Top 5% of yield")
ax[1].plot(yr.yr, yr.cut_q5, "s-", color=BLUE, ms=3.5, label="Highest quintile (Q5)")
ax[1].plot(yr.yr, yr.cut_all, "^-", color=GREY, ms=3.5, label="All companies")
ax[1].set_title("(b) By formation year"); ax[1].set_xlabel("Formation year (June)"); ax[1].legend(frameon=False)
ax[1].set_xticks(range(2013, 2026, 2)); ax[1].set_ylim(0, 100)
savefig("fig1_cut_rates")

fig, ax = plt.subplots(figsize=(4.2, 2.8))
ax.hist(np.clip(d.yld * 100, 0, 30), bins=60, color=LBLUE, edgecolor="white")
for qv in d.groupby("yr").yld.quantile(.8).mean(), d.groupby("yr").yld.quantile(.95).mean():
    ax.axvline(qv * 100, color=RED, ls="--", lw=1)
ax.set_xlabel("Dividend yield (%), values above 30% shown at 30"); ax.set_ylabel("Company-years")
ax.text(d.groupby("yr").yld.quantile(.8).mean() * 100 + .3, ax.get_ylim()[1] * .85, "Q5 cut-off\n(avg.)", fontsize=7.5, color=RED)
ax.text(d.groupby("yr").yld.quantile(.95).mean() * 100 + .3, ax.get_ylim()[1] * .55, "Top 5%\ncut-off", fontsize=7.5, color=RED)
savefig("fig_yield_hist")

# ------------------------------------------------------------------ B. prediction
res, per_year = study.evaluate(s)
disp = {"gbm_no_divgrowth": "Gradient boosting, without dividend growth", "gbm_basic": "Gradient boosting (main model)",
        "gbm_no_sector": "Gradient boosting, no sector", "gbm_with_past_return": "Gradient boosting + past 12-month return", "rf_basic": "Random forest",
        "logit_basic": "Logistic regression",
        "logit_no_sector": "Logistic regression, no sector", "yield_rule": "Yield rule",
        "cut_last_year": "Persistence rule (cut last year)", "gbm_sector_only": "Gradient boosting, sector only",
        "logit_sector_only": "Logistic regression, sector only",
        "logit_nonlinear": "Logistic regression + nonlinear terms", "absdyld_rule": "Rule: size of last year's yield change"}
res2 = res.copy()
res2["Model"] = res2.strategy.map(disp)
order = ["gbm_basic", "gbm_no_divgrowth", "rf_basic", "gbm_with_past_return", "gbm_no_sector", "logit_basic", "logit_no_sector", "logit_nonlinear",
         "yield_rule", "absdyld_rule", "cut_last_year", "gbm_sector_only", "logit_sector_only"]
res2 = res2.set_index("strategy").loc[order].reset_index()
res2["Model"] = res2.strategy.map(disp)
tabular(res2[["Model", "pooled_auc", "mean_year_auc", "min_year_auc", "avg_precision", "precision_top5pct"]],
        "t_models", header=["Scorer", "Pooled AUC", "Mean yearly AUC", "Worst year AUC", "Average precision", "Precision, top 5\\%"],
        fmt={c: "{:.3f}" for c in ["pooled_auc", "mean_year_auc", "min_year_auc", "avg_precision", "precision_top5pct"]},
        align="lrrrrr", bold_rows=(0,))
md("Model comparison (pooled walk-forward)", res2.drop(columns="Model").round(4))

# grid for GBM hyperparameters
grid = []
for depth in (2, 3, 4):
    for iters in (100, 200, 400):
        sc = []
        for t in TEST_YEARS:
            tr = d[d.yr <= t - 1].dropna(subset=[LABEL]); te = d[(d.yr == t)].dropna(subset=[LABEL])
            m = HistGradientBoostingClassifier(max_depth=depth, learning_rate=0.05, max_iter=iters,
                                               l2_regularization=1.0, early_stopping=False, random_state=0).fit(tr[FEATS], tr[LABEL].astype(int))
            sc.append(pd.DataFrame({"y": te[LABEL].values, "p": m.predict_proba(te[FEATS])[:, 1]}))
        sc = pd.concat(sc)
        grid.append(dict(depth=depth, iterations=iters, pooled_auc=roc_auc_score(sc.y, sc.p)))
grid = pd.DataFrame(grid)
gp = grid.pivot(index="depth", columns="iterations", values="pooled_auc").round(3).reset_index()
gp.columns = ["Tree depth"] + [f"{c} iterations" for c in gp.columns[1:]]
tabular(gp, "t_grid", fmt={c: "{:.3f}" for c in gp.columns[1:]} | {"Tree depth": "{:.0f}"}, align="lrrr")
md("GBM hyperparameter sensitivity (pooled AUC)", gp)
NUMS["grid_min"] = round(float(grid.pooled_auc.min()), 3); NUMS["grid_max"] = round(float(grid.pooled_auc.max()), 3)

# clustered bootstrap intervals (companies; formation years) for the main model AUC and for AUC gaps
CI = {}
for tag, other in [("auc", None), ("gap_yield", "s_yield_rule"), ("gap_logit", "s_logit_basic"),
                   ("gap_logit_nl", "s_logit_nonlinear"), ("gap_absdyld", "s_absdyld_rule"), ("gap_nodivg", "s_gbm_no_divgrowth")]:
    for cl, cn in [("symbol", "company"), ("yr", "year")]:
        v = rob.boot_auc(lab, "s_gbm_basic", other, cl)
        CI[f"{tag}_{cn}"] = [round(float(v[0]), 3), round(float(v[1]), 3), round(float(v[2]), 3)]
NUMS["auc_ci"] = CI
_raw = {c[2:]: float(roc_auc_score(lab[LABEL], lab[c])) for c in lab.columns if c.startswith("s_")}
NUMS["auc_point"] = {k: round(v, 3) for k, v in _raw.items()}
NUMS["gap_point"] = {k: round(_raw["gbm_basic"] - _raw[k], 3) for k in ("yield_rule", "logit_basic", "logit_nonlinear", "absdyld_rule", "gbm_no_divgrowth", "cut_last_year")}

# ROC / PR figure
fig, ax = plt.subplots(1, 2, figsize=(6.4, 3.0))
for col, nm, c, ls in [("s_gbm_basic", "Gradient boosting", BLUE, "-"), ("s_rf_basic", "Random forest", LBLUE, "-"),
                       ("s_logit_basic", "Logistic regression", GREY, "-"), ("s_yield_rule", "Yield rule", RED, "--"),
                       ("s_absdyld_rule", "Yield-change rule", "#2e8b57", "-."), ("s_cut_last_year", "Persistence rule", "#c9a227", ":")]:
    fpr, tpr, _ = roc_curve(lab[LABEL], lab[col]); ax[0].plot(fpr, tpr, color=c, ls=ls, label=f"{nm} ({roc_auc_score(lab[LABEL], lab[col]):.2f})")
    pr, rc, _ = precision_recall_curve(lab[LABEL], lab[col]); ax[1].plot(rc, pr, color=c, ls=ls)
ax[0].plot([0, 1], [0, 1], color="k", lw=.5, ls=":")
ax[0].set_xlabel("False-positive rate"); ax[0].set_ylabel("True-positive rate"); ax[0].set_title("(a) ROC"); ax[0].legend(frameon=True, framealpha=.92, edgecolor="none", loc="lower right")
ax[1].axhline(lab[LABEL].mean(), color="k", lw=.5, ls=":"); ax[1].set_xlabel("Recall"); ax[1].set_ylabel("Precision"); ax[1].set_title("(b) Precision-recall")
savefig("fig3_roc_pr")

# AUC by year
fig, ax = plt.subplots(figsize=(4.8, 2.9))
for strat, nm, c, ls, mk in [("gbm_basic", "Gradient boosting", BLUE, "-", "o"), ("logit_basic", "Logistic regression", GREY, "-", "s"),
                             ("yield_rule", "Yield rule", RED, "--", "^"), ("absdyld_rule", "Yield-change rule", "#2e8b57", "-.", "v"),
                             ("cut_last_year", "Persistence rule", "#c9a227", ":", "d")]:
    g = per_year[per_year.strategy == strat]
    ax.plot(g.year, g.auc, ls=ls, marker=mk, ms=3.5, color=c, label=nm)
ax.axhline(.5, color="k", lw=.5, ls=":"); ax.set_xlabel("Test year (June formation)"); ax.set_ylabel("AUC")
ax.legend(frameon=False, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=7); ax.set_ylim(.4, .95)
savefig("fig4_auc_by_year")

# gain (capture) curve
fracs = np.linspace(0.01, 0.30, 30)
def capture(col):
    out = []
    for f in fracs:
        caught = tot = 0
        for _, g in lab.groupby("yr"):
            k = max(int(round(f * len(g))), 1)
            caught += study.top_k_hits(g, col, k); tot += g[LABEL].sum()
        out.append(caught / tot * 100)
    return np.array(out)
fig, ax = plt.subplots(figsize=(4.4, 3.0))
for col, nm, c, ls in [("s_gbm_basic", "Gradient boosting", BLUE, "-"), ("s_yield_rule", "Yield rule", RED, "--"), ("s_cut_last_year", "Persistence rule", "#c9a227", ":")]:
    ax.plot(fracs * 100, capture(col), color=c, ls=ls, label=nm)
ax.plot(fracs * 100, fracs * 100, color="k", lw=.5, ls=":", label="Random")
ax.set_xlabel("Share of companies flagged each June (%)"); ax.set_ylabel("Share of all cuts caught (%)"); ax.legend(frameon=False)
savefig("fig5_gain")
cg = capture("s_gbm_basic"); cy = capture("s_yield_rule")
NUMS["capture20_gbm"] = round(float(cg[19]), 1); NUMS["capture20_yield"] = round(float(cy[19]), 1)
NUMS["capture10_gbm"] = round(float(cg[9]), 1); NUMS["capture10_yield"] = round(float(cy[9]), 1)

# permutation importance (walk-forward, grouped)
groups = {"Yield level and within-year rank": ["yld", "yld_rank"], "Market value (log)": ["ln_mv"],
          "Prior-year yield and its change": ["yld_lag", "d_yld", "has_lag"], "Last year's dividend growth": ["ln_dg", "spike"], "Sector": SEC}
imp = {k: [] for k in groups}
for t in TEST_YEARS:
    tr = d[d.yr <= t - 1].dropna(subset=[LABEL]); te = d[d.yr == t].dropna(subset=[LABEL]).reset_index(drop=True)
    m = HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=200, l2_regularization=1.0,
                                       early_stopping=False, random_state=0).fit(tr[FEATS], tr[LABEL].astype(int))
    base = roc_auc_score(te[LABEL], m.predict_proba(te[FEATS])[:, 1])
    for k, cols in groups.items():
        drops = []
        for _ in range(20):
            x = te[FEATS].copy(); perm = rng.permutation(len(x))
            x[cols] = x[cols].values[perm]
            drops.append(base - roc_auc_score(te[LABEL], m.predict_proba(x)[:, 1]))
        imp[k].append(np.mean(drops))
imp = pd.DataFrame({"feature": list(imp), "auc_drop": [np.mean(v) for v in imp.values()],
                    "sd_across_years": [np.std(v, ddof=1) for v in imp.values()]}).sort_values("auc_drop", ascending=False)
tabular(imp, "t_importance", header=["Feature group", "Mean AUC drop when permuted", "Std. across test years"],
        fmt={"auc_drop": "{:.3f}", "sd_across_years": "{:.3f}"}, align="lrr")
md("Permutation importance", imp.round(4))
fig, ax = plt.subplots(figsize=(4.8, 2.4))
ax.barh(imp.feature[::-1], imp.auc_drop[::-1], xerr=imp.sd_across_years[::-1], color=BLUE, ecolor=GREY, capsize=2)
ax.set_xlabel("Mean AUC drop when group is shuffled"); savefig("fig6_importance")
NUMS["importance"] = {r.feature: round(float(r.auc_drop), 3) for r in imp.itertuples()}

# subperiods, by size tercile, by sector
sub = []
for nm, yrs in [("2017--2021", range(2017, 2022)), ("2022--2025", range(2022, 2026)), ("All excluding 2020", [y_ for y_ in TEST_YEARS if y_ != 2020]), ("All 2017--2025", TEST_YEARS)]:
    x = lab[lab.yr.isin(yrs)]
    k5 = pd.concat([g.sort_values("s_gbm_basic", ascending=False).head(max(int(round(.05 * len(g))), 1)) for _, g in x.groupby("yr")])
    sub.append(dict(period=nm, n=len(x), cut_rate=x[LABEL].mean() * 100, gbm_auc=roc_auc_score(x[LABEL], x.s_gbm_basic),
                    yield_auc=roc_auc_score(x[LABEL], x.s_yield_rule), top5_cut=k5[LABEL].mean() * 100))
sub = pd.DataFrame(sub)
tabular(sub, "t_subperiod", header=["Period", "Observations", "Cut rate (\\%)", "AUC, gradient boosting", "AUC, yield rule", "Cut rate, flagged top 5\\% (\\%)"],
        fmt={"cut_rate": "{:.1f}", "gbm_auc": "{:.3f}", "yield_auc": "{:.3f}", "top5_cut": "{:.1f}"}, align="lrrrrr")
md("Sub-period stability", sub.round(3))

lab["size_t"] = lab.groupby("yr").market_value_usd.transform(lambda x: pd.qcut(x.rank(method="first"), 3, labels=["Small", "Mid", "Large"]))
seg = []
for nm, g in list(lab.groupby("size_t", observed=True)) + [(f"Sector: {k}", g) for k, g in lab.groupby("sector") if len(g) >= 600 and g[LABEL].sum() >= 40]:
    seg.append(dict(segment=nm if "Sector" in str(nm) else f"Size: {nm}", n=len(g), cut_rate=g[LABEL].mean() * 100,
                    gbm_auc=roc_auc_score(g[LABEL], g.s_gbm_basic), yield_auc=roc_auc_score(g[LABEL], g.s_yield_rule)))
seg = pd.DataFrame(seg)
tabular(seg, "t_segments", header=["Segment", "Observations", "Cut rate (\\%)", "AUC, gradient boosting", "AUC, yield rule"],
        fmt={"cut_rate": "{:.1f}", "gbm_auc": "{:.3f}", "yield_auc": "{:.3f}"}, align="lrrrr")
md("AUC by segment", seg.round(3))

# direction of the strongest feature: change in yield from one year earlier
xl = d.dropna(subset=[LABEL]); yl = xl[xl.has_lag == 1].copy()
yl["mv_g"] = yl.market_value_usd / yl.mv_lag
yl["dq"] = pd.qcut(yl.d_yld, 5, labels=["1 (largest fall)", "2", "3", "4", "5 (largest rise)"])
dyt = yl.groupby("dq", observed=True).agg(n=(LABEL, "size"), med=("d_yld", lambda x: x.median() * 100),
                                          dg=("div_g", lambda x: (x.median() - 1) * 100), mg=("mv_g", lambda x: (x.median() - 1) * 100),
                                          up=("div_g", lambda x: (x >= 1.5).mean() * 100), dn=("div_g", lambda x: (x <= 0.75).mean() * 100),
                                          cut=(LABEL, lambda x: x.mean() * 100)).reset_index()
nl = xl[xl.has_lag == 0]
dyt = pd.concat([dyt, pd.DataFrame([dict(dq="No prior-year record", n=len(nl), med=np.nan, dg=np.nan, mg=np.nan, up=np.nan, dn=np.nan, cut=nl[LABEL].mean() * 100)])])
tabular(dyt, "t_dyld", header=["\\shortstack[l]{Quintile of\\\\yield change}", "Obs.", "\\shortstack[r]{Median\\\\yield\\\\change\\\\(pts)}", "\\shortstack[r]{Median\\\\dividend\\\\change\\\\(\\%)}",
        "\\shortstack[r]{Median\\\\mkt.\\ value\\\\change\\\\(\\%)}", "\\shortstack[r]{Dividend\\\\up $\\geq$\\\\50\\%\\\\(\\%)}", "\\shortstack[r]{Dividend\\\\down $\\geq$\\\\25\\%\\\\(\\%)}", "\\shortstack[r]{Cut\\\\rate\\\\(\\%)}"],
        fmt={"n": "{:,.0f}", "med": "{:+.2f}", "dg": "{:+.0f}", "mg": "{:+.0f}", "up": "{:.0f}", "dn": "{:.0f}", "cut": "{:.1f}"}, align="lrrrrrrr")
md("Cut rate by change in yield since last June", dyt.round(2))
NUMS["dyld_table"] = dyt.round(1).to_dict("records")
_top = yl[yl.dq == "5 (largest rise)"]
NUMS["dyld_top_quintile"] = dict(price_fall_gt10_pct=round(float((_top.mv_g < 0.9).mean() * 100), 1), spike_pct=round(float((_top.div_g >= 1.5).mean() * 100), 1))
q5l = yl[yl.yield_quintile == 5].copy(); q5l["dq"] = pd.qcut(q5l.d_yld, 4, labels=False) + 1
NUMS["q5_dyld_quartile_cut"] = {int(k): round(float(v) * 100, 1) for k, v in q5l.groupby("dq")[LABEL].mean().items()}
NUMS["dyld_cut"] = [round(float(v), 1) for v in dyt.cut]
NUMS["no_lag_share_pct"] = round(float((xl.has_lag == 0).mean() * 100), 1)
# the yield-change rule gives companies without a prior year the training median; how does it compare on companies that have one?
_lag = lab[lab.has_lag == 1]; _nol = lab[lab.has_lag == 0]
NUMS["rule_vs_gbm_with_prior"] = dict(n=int(len(_lag)), gbm=round(float(roc_auc_score(_lag[LABEL], _lag.s_gbm_basic)), 3),
                                      rule=round(float(roc_auc_score(_lag[LABEL], _lag.s_absdyld_rule)), 3),
                                      yield_rule=round(float(roc_auc_score(_lag[LABEL], _lag.s_yield_rule)), 3),
                                      n_no_prior=int(len(_nol)), cut_no_prior=round(float(_nol[LABEL].mean() * 100), 1),
                                      cut_with_prior=round(float(_lag[LABEL].mean() * 100), 1))

# per-test-year summary (appendix)
ty = []
for yy, g in lab.groupby("yr"):
    k = max(int(round(.05 * len(g))), 1)
    ty.append(dict(year=int(yy), n=len(g), cuts=int(g[LABEL].sum()), gbm=roc_auc_score(g[LABEL], g.s_gbm_basic),
                   yld=roc_auc_score(g[LABEL], g.s_yield_rule), pers=roc_auc_score(g[LABEL], g.s_cut_last_year),
                   top5=g.sort_values("s_gbm_basic", ascending=False).head(k)[LABEL].mean() * 100))
ty = pd.DataFrame(ty)
tabular(ty, "t_testyears", header=["Test year", "Labelled company-years", "Cuts", "AUC, gradient boosting", "AUC, yield rule", "AUC, persistence rule", "Cut rate, flagged top 5\\% (\\%)"],
        fmt={"year": "{:.0f}", "n": "{:,.0f}", "cuts": "{:,.0f}", "gbm": "{:.3f}", "yld": "{:.3f}", "pers": "{:.3f}", "top5": "{:.1f}"}, align="rrrrrrr")
md("Test-year summary", ty.round(3))

# flag-rule, calibration (from step 8)
ft = rob.flag_table(lab)
ft["rule"] = ft.rule.str.replace("gbm model", "Model").str.replace("highest yield only", "Yield only")
tabular(ft[["rule", "flagged", "cut_rate", "lift", "share_of_all_cuts_caught", "worst_year_cut_rate", "best_year_cut_rate"]], "t_flag",
        header=["Rule", "Flagged", "Cut rate", "Lift", "Share of cuts caught", "Worst year", "Best year"],
        fmt={"cut_rate": "{:.3f}", "lift": "{:.1f}", "share_of_all_cuts_caught": "{:.3f}", "worst_year_cut_rate": "{:.3f}", "best_year_cut_rate": "{:.3f}"},
        align="lrrrrrr")
md("Flag rule", ft)
NUMS["flag"] = ft.set_index("rule")[["cut_rate", "lift", "share_of_all_cuts_caught"]].round(3).to_dict("index")
cal, brier, brier_c = rob.calibration(lab)
cal_t = cal.reset_index()
tabular(cal_t, "t_calibration", header=["Risk decile", "Observations", "Mean predicted", "Actual cut rate"],
        fmt={"decile": "{:.0f}", "n": "{:,.0f}", "mean_predicted": "{:.3f}", "actual_cut_rate": "{:.3f}"}, align="rrrr")
NUMS["brier"] = [round(brier, 4), round(brier_c, 4)]
fig, ax = plt.subplots(figsize=(3.6, 3.2))
ax.plot([0, 40], [0, 40], "k:", lw=.8, label="Perfect calibration")
ax.plot(cal.mean_predicted * 100, cal.actual_cut_rate * 100, "o-", color=BLUE, ms=4, label="Model, by risk decile")
ax.set_xlabel("Predicted cut probability (%)"); ax.set_ylabel("Actual cut rate (%)"); ax.legend(frameon=False)
savefig("fig7_calibration")

# missing-label sensitivity and hindsight table (from step 8)
ms = rob.missing_sensitivity(d, s)
ms["assumption"] = ms.assumption.str.replace("drop missing (main analysis)", "Drop missing (main analysis)", regex=False) \
    .str.replace("missing = no cut", "Missing treated as no cut", regex=False).str.replace("missing = cut (worst case)", "Missing treated as cut (worst case)", regex=False)
tabular(ms, "t_missing", header=["Assumption", "Q5 cut rate", "Top 5\\% cut rate", "Yield $\\geq$10\\% cut rate", "AUC, gradient boosting", "AUC, yield rule"],
        fmt={c: "{:.3f}" for c in ms.columns[1:]}, align="lrrrrr")
cv = rob.cutters_vs_not(d).reset_index().rename(columns={"index": "group"})
tabular(cv, "t_hindsight", header=["Group (highest-yield quintile)", "N", "Mean return (\\%)", "Mean excess (pts)", "Median excess (pts)"],
        fmt={"mean_return_pct": "{:.2f}", "mean_excess_pts": "{:+.2f}", "median_excess_pts": "{:+.2f}"}, align="lrrrr")
md("Hindsight view", cv)

# ------------------------------------------------------------------ C. returns
s["pcut_rank"] = s.groupby("yr").s_gbm_basic.rank(pct=True)
rets = s.dropna(subset=["excess"]).copy()
rets["decile"] = rets.groupby("yr").pcut_rank.transform(lambda x: np.ceil(x * 10).clip(1, 10)).astype(int)
dec = rets.groupby("decile").agg(n=("symbol", "size"), pcut=("s_gbm_basic", lambda x: x.mean() * 100),
                                 cut=(LABEL, lambda x: x.mean() * 100), ret=("return_12m", lambda x: x.mean() * 100),
                                 exc=("excess", lambda x: x.mean() * 100))
by_dec_year = rets.groupby(["yr", "decile"]).excess.mean().unstack() * 100
dec["t_stat"] = by_dec_year.mean() / (by_dec_year.std(ddof=1) / np.sqrt(len(by_dec_year)))
dec = dec.reset_index()
tabular(dec, "t_deciles", header=["Risk decile", "Company-years", "Mean predicted cut (\\%)", "Actual cut rate (\\%)", "Mean return (\\%)",
        "Mean excess (pts)", "$t$-statistic (9 years)"],
        fmt={"decile": "{:.0f}", "n": "{:,.0f}", "pcut": "{:.1f}", "cut": "{:.1f}", "ret": "{:.1f}", "exc": "{:+.2f}", "t_stat": "{:+.2f}"}, align="rrrrrrr")
md("Deciles by predicted cut probability", dec.round(2))
spread = by_dec_year[10] - by_dec_year[1]
NUMS["decile_spread_mean"] = round(float(spread.mean()), 2)
NUMS["decile_spread_t"] = round(float(spread.mean() / (spread.std(ddof=1) / np.sqrt(len(spread)))), 2)
NUMS["decile_spread_pos_years"] = int((spread > 0).sum())
fig, ax = plt.subplots(1, 2, figsize=(6.4, 2.8))
ax[0].bar(dec.decile, dec.cut, color=BLUE); ax[0].set_xlabel("Predicted-risk decile (10 = riskiest)"); ax[0].set_ylabel("Actual cut rate (%)"); ax[0].set_title("(a) Cuts")
ax[1].bar(dec.decile, dec.exc, color=[RED if v < 0 else LBLUE for v in dec.exc]); ax[1].axhline(0, color="k", lw=.5)
ax[1].set_xlabel("Predicted-risk decile (10 = riskiest)"); ax[1].set_ylabel("Mean excess return (pts)"); ax[1].set_title("(b) Excess returns")
for a_ in ax: a_.set_xticks(range(1, 11))
savefig("fig8_deciles")

# Fama-MacBeth style cross-sectional regressions (rank regressors, winsorised excess)
# winsorised within each formation year, so no later year's returns set an earlier year's cut-offs
rets["exc_w"] = rets.groupby("yr").excess.transform(lambda x: x.clip(x.quantile(.01), x.quantile(.99))) * 100
rets["size_rank"] = rets.groupby("yr").ln_mv.rank(pct=True)
rets["yld_r"] = rets.groupby("yr").yld.rank(pct=True)
def fm(df, cols):
    betas = []
    for t, g in df.groupby("yr"):
        X = np.column_stack([np.ones(len(g))] + [g[c].values for c in cols])
        b = np.linalg.lstsq(X, g.exc_w.values, rcond=None)[0]; betas.append(b)
    B = np.array(betas); m = B.mean(0); se = B.std(0, ddof=1) / np.sqrt(len(B))
    return m, se, m / se
fm_rows = []
for sample_name, df in [("All companies", rets), ("Highest-yield quintile only", rets[rets.yield_quintile == 5])]:
    for spec_name, cols in [("Predicted-risk rank", ["pcut_rank"]), ("Yield rank", ["yld_r"]),
                            ("Predicted-risk rank + yield rank + size rank", ["pcut_rank", "yld_r", "size_rank"])]:
        m, se, t = fm(df, cols)
        for j, c in enumerate(cols, start=1):
            nm = {"pcut_rank": "Predicted-risk rank", "yld_r": "Yield rank", "size_rank": "Size rank"}[c]
            fm_rows.append(dict(sample=sample_name, spec=spec_name, variable=nm, coef=m[j], se=se[j], t=t[j]))
fmt_df = pd.DataFrame(fm_rows)
tabular(fmt_df, "t_fm", header=["Sample", "Specification", "Variable", "Coefficient (pts)", "Std. error", "$t$"],
        fmt={"coef": "{:+.2f}", "se": "{:.2f}", "t": "{:+.2f}"}, align="lllrrr")
md("Cross-sectional regressions", fmt_df.round(3))
NUMS["fm"] = fmt_df.round(2).to_dict("records")

# avoidance sensitivity: exclusion fraction, EW and VW
q5 = rets[rets.yield_quintile == 5].copy()
q5["risk_rank"] = q5.groupby("yr").s_gbm_basic.rank(pct=True)
def port(df, weight, col="excess"):
    if weight == "vw":
        return df.groupby("yr").apply(lambda g: np.average(g[col], weights=g.market_value_usd), include_groups=False) * 100
    return df.groupby("yr")[col].mean() * 100
plain = {w: port(q5, w) for w in ("ew", "vw")}
sens = []
for frac in (0.10, 0.20, 0.30, 0.40, 0.50):
    for w in ("ew", "vw"):
        kept = q5[q5.risk_rank <= 1 - frac]
        dif = port(kept, w) - plain[w]
        _, lo_b, hi_b, mde_, _ = rob.t_interval(dif.values)      # t-interval, 8 d.f.: deterministic and not too narrow
        sens.append(dict(frac=f"{int(frac * 100)}%", weighting="Equal" if w == "ew" else "Value", plain=plain[w].mean(), kept=port(kept, w).mean(),
                         diff=dif.mean(), lo=lo_b, hi=hi_b, pos=f"{int((dif > 0).sum())}/{len(dif)}"))
sens = pd.DataFrame(sens)
tabular(sens, "t_sensitivity", header=["Share removed", "Weighting", "Plain Q5 (pts)", "After removal (pts)", "Difference (pts)", "95\\% CI low", "95\\% CI high", "Years better"],
        fmt={"plain": "{:+.2f}", "kept": "{:+.2f}", "diff": "{:+.2f}", "lo": "{:+.2f}", "hi": "{:+.2f}"}, align="llrrrrrr")
md("Avoidance sensitivity", sens.round(2))
NUMS["sens_ew30"] = sens[(sens.frac == "30%") & (sens.weighting == "Equal")].round(2).to_dict("records")[0]
NUMS["sens_all_diff_range"] = [round(float(sens["diff"].min()), 2), round(float(sens["diff"].max()), 2)]
_d30 = port(q5[q5.risk_rank <= 0.70], "ew") - plain["ew"]
_m, _lo, _hi, _mde, _tt = rob.t_interval(_d30.values)
NUMS["avoid30_ew"] = dict(diff=round(float(_m), 2), lo=round(float(_lo), 2), hi=round(float(_hi), 2), mde=round(float(_mde), 2),
                          t=round(float(_tt), 2), yearly_sd=round(float(_d30.std(ddof=1)), 2),
                          q5_yearly_sd=round(float(plain["ew"].std(ddof=1)), 2),
                          q5_mean=round(float(plain["ew"].mean()), 2), q5_t=round(float(plain["ew"].mean() / (plain["ew"].std(ddof=1) / 3)), 2),
                          yr_min=[int(_d30.idxmin()), round(float(_d30.min()), 1)], yr_max=[int(_d30.idxmax()), round(float(_d30.max()), 1)])
# leave-one-year-out view of the main avoidance difference: how much does one year drive the mean?
_d30_x20 = _d30[_d30.index != 2020]
_m20, _lo20, _hi20, _mde20, _t20 = rob.t_interval(_d30_x20.values)
NUMS["avoid30_ew"]["ex2020"] = dict(n=int(len(_d30_x20)), diff=round(float(_m20), 2), lo=round(float(_lo20), 2), hi=round(float(_hi20), 2), t=round(float(_t20), 2))
NUMS["avoid30_ew"]["loo_range"] = [round(float(min(_d30.drop(y).mean() for y in _d30.index)), 2), round(float(max(_d30.drop(y).mean() for y in _d30.index)), 2)]

# sector-adjusted returns: excess minus the mean excess of all companies of the same sector in the same June
sec_mean = d.groupby(["yr", "sector"]).excess.mean().rename("sec_mean").reset_index()
q5 = q5.merge(sec_mean, on=["yr", "sector"], how="left")
q5["exc_sec"] = q5.excess - q5.sec_mean
adj = []
for w in ("ew", "vw"):
    for nm, col in [("Raw", "excess"), ("Sector-adjusted", "exc_sec")]:
        pl = port(q5, w, col); kp = port(q5[q5.risk_rank <= 0.70], w, col); df_ = kp - pl
        m_, lo_, hi_, mde_, t_ = rob.t_interval(df_.values)
        adj.append(dict(weighting="Equal" if w == "ew" else "Value", measure=nm, plain=pl.mean(), kept=kp.mean(), diff=m_, lo=lo_, hi=hi_, t=t_))
adj = pd.DataFrame(adj)
tabular(adj, "t_sector_adj", header=["Weighting", "Measure", "Plain Q5 (pts)", "Flagged 30\\% removed (pts)", "Difference (pts)", "95\\% CI low", "95\\% CI high", "$t$"],
        fmt={"plain": "{:+.2f}", "kept": "{:+.2f}", "diff": "{:+.2f}", "lo": "{:+.2f}", "hi": "{:+.2f}", "t": "{:+.2f}"}, align="llrrrrrr")
md("Sector-adjusted avoidance test", adj.round(2))
NUMS["sector_adj"] = adj.round(2).to_dict("records")

# per-year plot for the main avoidance result
ptab, pyear, diff = study.portfolios(s)
fig, ax = plt.subplots(figsize=(5.6, 3.0))
w = .38; x = np.arange(len(pyear))
ax.bar(x - w / 2, pyear["Highest-yield quintile (Q5)"], w, color=LBLUE, label="Highest-yield quintile (Q5)")
ax.bar(x + w / 2, pyear["Q5 excluding model-flagged 30% (gbm)"], w, color=BLUE, label="Q5 without model-flagged 30%")
ax.axhline(0, color="k", lw=.5); ax.set_xticks(x); ax.set_xticklabels(pyear.index.astype(int)); ax.set_ylabel("Excess return vs size peers (pts)")
ax.set_xlabel("Formation year (June)"); ax.legend(frameon=False, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=7.5)
savefig("fig9_avoidance_by_year")
pt = ptab.copy()
tabular(pt, "t_portfolios", header=["Portfolio", "Names per year", "Mean return (\\%)", "Mean excess (pts)", "Std. of yearly excess (pts)", "Years beating peers"],
        fmt={"avg_names_per_year": "{:,.0f}", "mean_return_pct": "{:.2f}", "mean_excess_pts": "{:+.2f}", "std_excess_pts": "{:.2f}"}, align="lrrrrr")
py = pyear.reset_index().rename(columns={"yr": "Year"})
py = py[["Year", "All payers", "Lowest-yield quintile (Q1)", "Highest-yield quintile (Q5)", "Q5 excluding model-flagged 30% (gbm)", "Q5 model-flagged 30% only (gbm)"]]
py["Year"] = py.Year.astype(int)
tabular(py, "t_portfolio_years", header=["Year", "All payers", "Q1", "Q5", "Q5 without flagged 30\\%", "Flagged 30\\% only"],
        fmt={c: "{:+.1f}" for c in py.columns[1:]} | {"Year": "{:.0f}"}, align="rrrrrr")
md("Portfolios", ptab)

# characteristics of flagged vs unflagged in Q5
q5["flagged"] = np.where(q5.risk_rank > .70, "Flagged (riskiest 30\\% of Q5)", "Not flagged")
ch = q5.groupby("flagged").agg(n=("symbol", "size"), yld=("yld", lambda x: x.median() * 100), mv=("market_value_usd", lambda x: x.median() / 1e9),
                               re=("sector", lambda x: x.isin(["Real Estate", "Financial Services"]).mean() * 100),
                               cut=(LABEL, lambda x: x.mean() * 100), exc=("excess", lambda x: x.mean() * 100)).reset_index()
tabular(ch, "t_flagged_profile", header=["Group within Q5", "Company-years", "Median yield (\\%)", "Median market value (\\$ bn)", "Real estate or financial (\\%)", "Cut rate (\\%)", "Mean excess (pts)"],
        fmt={"n": "{:,.0f}", "yld": "{:.1f}", "mv": "{:.1f}", "re": "{:.0f}", "cut": "{:.1f}", "exc": "{:+.2f}"}, align="lrrrrrr")
md("Flagged vs unflagged within Q5", ch.round(2))

# Quintile replication table (for the article)
qt = d.groupby("yield_quintile").agg(n=(LABEL, "count"), med=("yld", lambda x: x.median() * 100), cut=(LABEL, lambda x: x.mean() * 100),
                                      ret=("return_12m", lambda x: x.mean() * 100), exc=("excess", lambda x: x.mean() * 100)).reset_index()
qt["group"] = "Quintile " + qt.yield_quintile.astype(str)
extra = pd.DataFrame([
    dict(group="Top 5\\% each June", n=d[d.top5][LABEL].count(), med=d[d.top5].yld.median() * 100, cut=d[d.top5][LABEL].mean() * 100,
         ret=d[d.top5].return_12m.mean() * 100, exc=d[d.top5].excess.mean() * 100),
    dict(group="Yield $\\geq$ 10\\%", n=d[d.yld >= .1][LABEL].count(), med=d[d.yld >= .1].yld.median() * 100, cut=d[d.yld >= .1][LABEL].mean() * 100,
         ret=d[d.yld >= .1].return_12m.mean() * 100, exc=d[d.yld >= .1].excess.mean() * 100)])
qt = pd.concat([qt[["group", "n", "med", "cut", "ret", "exc"]], extra])
lines = ["\\begin{tabular}{lrrrrr}", "\\toprule", "Group & Labelled & Median yield (\\%) & Cut rate (\\%) & Mean return (\\%) & Excess (pts) \\\\", "\\midrule"]
for r in qt.itertuples():
    lines.append(f"{r.group} & {r.n:,} & {r.med:.2f} & {r.cut:.1f} & {r.ret:.1f} & {r.exc:+.1f} \\\\".replace("+-", "$-$").replace("& -", "& $-$"))
lines += ["\\bottomrule", "\\end{tabular}"]
(TAB / "t_replication.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
md("Replication table", qt.round(2))

# ------------------------------------------------------------------ D. robustness of the prediction result
# D1. special dividends: a company that paid a one-off dividend "cuts" the next year by construction.
# Two screens: yield of 20% or more, and a dividend at least twice last year's (identifiable because dividend = yield x market value)
dl = d.dropna(subset=[LABEL])
m20 = dl.yld >= .20
mspec = m20 | (dl.div_g >= 2.0)
sp_rows = []
for nm, sel in [("Highest quintile (Q5)", dl.yield_quintile == 5), ("Top 5\\% each June", dl.top5), ("Yield $\\geq$ 10\\%", dl.yld >= .10),
                ("Q5, 2013 formation only", (dl.yield_quintile == 5) & (dl.yr == 2013)), ("All companies", dl.yld >= 0)]:
    a_, b_, c_ = dl[sel], dl[sel & ~m20], dl[sel & ~mspec]
    sp_rows.append(dict(group=nm, n=len(a_), cut=a_[LABEL].mean() * 100, n2=len(b_), cut2=b_[LABEL].mean() * 100, n3=len(c_), cut3=c_[LABEL].mean() * 100))
sp = pd.DataFrame(sp_rows)
tabular(sp, "t_special", header=["Group", "Labelled", "Cut rate (\\%)", "Without yield $\\geq$ 20\\%: labelled", "Cut rate (\\%)",
        "Also without dividend $\\geq$ 2$\\times$ prior year: labelled", "Cut rate (\\%)"],
        fmt={"n": "{:,.0f}", "cut": "{:.1f}", "n2": "{:,.0f}", "cut2": "{:.1f}", "n3": "{:,.0f}", "cut3": "{:.1f}"}, align="lrrrrrr")
md("Special-dividend check", sp.round(2))
ge20 = dl[m20]
spk = dl[dl.div_g >= 1.5]; spk2 = dl[dl.div_g >= 2.0]
NUMS["ge20"] = dict(n=int(len(ge20)), cut=round(float(ge20[LABEL].mean() * 100), 1), n_all=int((d.yld >= .20).sum()),
                    by_year=ge20.groupby("yr").size().to_dict(),
                    y10_to_20_n=int(((dl.yld >= .10) & (dl.yld < .20)).sum()),
                    y10_to_20_cut=round(float(dl[(dl.yld >= .10) & (dl.yld < .20)][LABEL].mean() * 100), 1))
NUMS["spike"] = dict(n15=int(len(spk)), cut15=round(float(spk[LABEL].mean() * 100), 1), share_of_cuts15=round(float(spk[LABEL].sum() / dl[LABEL].sum() * 100), 1),
                     n2=int(len(spk2)), cut2=round(float(spk2[LABEL].mean() * 100), 1), n_either=int(mspec.sum()), cut_either=round(float(dl[mspec][LABEL].mean() * 100), 1))
NUMS["special"] = sp.round(1).to_dict("records")

# D2. other checks on the main AUC result
def chk_row(name, sc):
    x = sc.dropna(subset=[LABEL])
    k5 = pd.concat([g.sort_values("s_gbm_basic", ascending=False).head(max(int(round(.05 * len(g))), 1)) for _, g in x.groupby("yr")])
    return dict(check=name, n=len(x), cut=x[LABEL].mean() * 100, gbm=roc_auc_score(x[LABEL], x.s_gbm_basic),
                logit_nl=roc_auc_score(x[LABEL], x.s_logit_nonlinear), absd=roc_auc_score(x[LABEL], x.s_absdyld_rule),
                yld=roc_auc_score(x[LABEL], x.s_yield_rule), top5=k5[LABEL].mean() * 100)
d_strict = study.load(strict_link=True)
s_strict = study.walk_forward(d_strict, only=("basic", "nonlinear"))
sp_all = (d.yld >= .20) | (d.div_g >= 2.0)
s_nospec = study.walk_forward(d[~sp_all].copy(), only=("basic", "nonlinear"))        # excluded from training AND testing
NUMS["strict_link_dropped_lags"] = int(((d.has_lag == 1) & (d_strict.has_lag == 0)).sum())
NUMS["special_excluded_rows"] = int(sp_all.sum())
# D3. training stops one year earlier (t-2): no training label depends on a fiscal year that may be unreported in June
s_lag2 = study.walk_forward(d, only=("basic", "nonlinear"), lag=2)
# D4. hyperparameters chosen by an inner walk-forward (fit on years <= t-2, validate on t-1), then refit on years <= t-1
GRID_CFG = [(dp, it) for dp in (2, 3, 4) for it in (100, 200, 400)]
def _gbm(dp, it):
    return HistGradientBoostingClassifier(max_depth=dp, learning_rate=0.05, max_iter=it, l2_regularization=1.0, early_stopping=False, random_state=0)
nested, chosen = s.copy(), {}
for t in TEST_YEARS:
    itr = d[d.yr <= t - 2].dropna(subset=[LABEL]); iva = d[d.yr == t - 1].dropna(subset=[LABEL])
    best = max(GRID_CFG, key=lambda c: roc_auc_score(iva[LABEL], _gbm(*c).fit(itr[FEATS], itr[LABEL].astype(int)).predict_proba(iva[FEATS])[:, 1]))
    chosen[t] = best
    tr_ = d[d.yr <= t - 1].dropna(subset=[LABEL]); te_ = d[d.yr == t]
    mdl = _gbm(*best).fit(tr_[FEATS], tr_[LABEL].astype(int))
    nested.loc[nested.yr == t, "s_gbm_basic"] = mdl.predict_proba(nested.loc[nested.yr == t, FEATS])[:, 1]
NUMS["nested_choice"] = {int(k): list(v) for k, v in chosen.items()}
rb = pd.DataFrame([chk_row("Main specification", s), chk_row("No special dividends", s_nospec), chk_row("Strict ticker link", s_strict),
                   chk_row("Training to year $t-2$", s_lag2), chk_row("Inner-tuned settings", nested)])
rb.loc[rb.check.str.startswith("Inner-tuned"), ["logit_nl", "absd", "yld"]] = np.nan
tabular(rb, "t_checks", header=["Check", "Obs.", "\\shortstack[r]{Cut\\\\rate\\\\(\\%)}", "\\shortstack[r]{AUC\\\\GBM}", "\\shortstack[r]{AUC\\\\logit +\\\\nonlin.}", "\\shortstack[r]{AUC\\\\yield-\\\\change\\\\rule}", "\\shortstack[r]{AUC\\\\yield\\\\rule}", "\\shortstack[r]{Flagged\\\\top 5\\%:\\\\cut\\\\rate (\\%)}"],
        fmt={"n": "{:,.0f}", "cut": "{:.1f}", "gbm": "{:.3f}", "logit_nl": "{:.3f}", "absd": "{:.3f}", "yld": "{:.3f}", "top5": "{:.1f}"}, align="p{3.4cm}rrrrrrr")
md("Further checks on the prediction result", rb.round(3))
NUMS["checks"] = rb.round(3).to_dict("records")

# ------------------------------------------------------------------ E. numbers quoted in the prose (so none is typed from memory)
P = {}
_x = d.dropna(subset=["cut_lag"]); _x = _x[_x.div_g.notna()]
_rec = (_x.div_g <= 0.75).astype(float)
P["cutlag_recon"] = dict(n=int(len(_x)), agree_pct=round(float((_rec == _x.cut_lag).mean() * 100), 2), mismatches=int((_rec != _x.cut_lag).sum()))
P["n_symbols"] = int(d.symbol.nunique()); P["median_obs_per_symbol"] = float(d.groupby("symbol").size().median())
cnt = d.groupby("yr").size(); P["companies_per_year"] = [int(cnt.idxmin()), int(cnt.min()), int(cnt.idxmax()), int(cnt.max())]
qc = d.groupby("yr").yld.quantile(.8)
P["q5_cutoff"] = [round(float(qc.mean() * 100), 1), round(float(qc.min() * 100), 1), round(float(qc.max() * 100), 1)]
P["top5_cutoff"] = round(float(d.groupby("yr").yld.quantile(.95).mean() * 100), 1)
P["n_yield_ge10"] = int((d.yld >= .10).sum()); P["share_yield_ge10_pct"] = round(float((d.yld >= .10).mean() * 100), 1)
P["max_yield_pct"] = round(float(d.yld.max() * 100), 1)
P["sector_share_pct"] = {k: round(float(v * 100), 1) for k, v in d.sector.value_counts(normalize=True).items()}
q5all = d[d.yield_quintile == 5]
P["re_in_q5_pct"] = round(float((d[d.sector == "Real Estate"].yield_quintile == 5).mean() * 100), 1)
P["re_share_of_q5_pct"] = round(float((q5all.sector == "Real Estate").mean() * 100), 1)
P["re_fin_share_of_q5_pct"] = round(float(q5all.sector.isin(["Real Estate", "Financial Services"]).mean() * 100), 1)
miss = d[d[LABEL].isna()].groupby("yr").size()
P["missing_label_per_year"] = [int(miss.min()), int(miss.max())]; P["missing_return"] = int(d.return_12m.isna().sum())
nl = dl[dl.has_lag == 0]
first = d.groupby("symbol").yr.min(); d["_first"] = d.symbol.map(first)
later = d[(d.has_lag == 0) & (d.yr > 2013)]
P["no_record"] = dict(n=int(len(nl)), share_pct=round(float(len(nl) / len(dl) * 100), 1), cut=round(float(nl[LABEL].mean() * 100), 1),
                      n2013=int((nl.yr == 2013).sum()), n_later=int((nl.yr > 2013).sum()),
                      cut_later=round(float(nl[nl.yr > 2013][LABEL].mean() * 100), 1),
                      cut_with_record=round(float(dl[dl.has_lag == 1][LABEL].mean() * 100), 1),
                      later_all=int(len(later)), later_reentrants=int((later.yr > later._first).sum()))
P["symbols_with_gaps"] = int((d.groupby("symbol").yr.apply(lambda s: (s.max() - s.min() + 1) - len(s)) > 0).sum())
P["symbols_multi_name"] = int((d.groupby("symbol").company.nunique() > 1).sum())
P["duplicate_company_years"] = int(d.duplicated(["company", "yr"]).sum())
P["return_at_cap"] = int((d.return_12m == 10).sum()); P["return_min"] = float(d.return_12m.min())
P["pooled_top5_cut_pct"] = round(float(dl[dl.yld >= d.yld.quantile(.95)][LABEL].mean() * 100), 1)
tr_sizes = [int(len(d[d.yr <= t_ - 1].dropna(subset=[LABEL]))) for t_ in TEST_YEARS]
P["train_sizes"] = [tr_sizes[0], tr_sizes[-1]]; P["n_test"] = int(len(lab)); P["n_test_cuts"] = int(lab[LABEL].sum())
q5l_ = dl[(dl.yield_quintile == 5) & dl.excess.notna()]
c20 = q5l_[(q5l_.yr == 2020) & (q5l_[LABEL] == 1)]
P["q5_cutters_2020"] = dict(n=int(len(c20)), mean_ret_pct=round(float(c20.return_12m.mean() * 100), 0))
ex20 = q5l_[q5l_.yr != 2020].groupby(LABEL)[["return_12m", "excess"]].mean() * 100
P["q5_ex2020"] = ex20.round(2).to_dict("index")
P["q5_by_year_excess_range"] = [round(float(yr.exc_q5.min()), 1), round(float(yr.exc_q5.max()), 1)]
P["q5_yearly_excess_sd_13y"] = round(float(yr.exc_q5.std(ddof=1)), 1)
NUMS["prose"] = P

(OUT / "dividend_extended.md").write_text("# Dividend study: extended analysis (step 9)\n\n" + "\n".join(MD), encoding="utf-8")
(OUT / "dividend_extended_numbers.json").write_text(json.dumps(NUMS, indent=1, default=str), encoding="utf-8")
print("done;", len(list(FIG.glob('*.pdf'))), "figures,", len(list(TAB.glob('*.tex'))), "tables")
print(json.dumps(NUMS, indent=1, default=str)[:3500])
