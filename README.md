# Dividend yield traps: predicting dividend cuts among high-yield US stocks and testing whether avoiding them pays

**Krishna Gupta**¹\*

¹\* Manipal Institute of Technology, Manipal Academy of Higher Education, Manipal, 576104, Karnataka, India.

Corresponding author: krishna.mitmpl2024@learner.manipal.edu

## Abstract

High dividend yields attract income investors, but the highest yields often come shortly before a dividend cut. We study 13,260 company-years of US dividend payers worth at least one billion dollars, formed each June from 2013 to 2025. In the highest-yield quintile 18% cut their cash dividend by at least 25% in the next fiscal year, and 49% of stocks yielding 10% or more did so (36% without special-dividend cases). We then ask two questions. First, can a model trained only on earlier years identify the companies that will cut? Using walk-forward tests over 2017–2025, gradient boosting reaches an area under the ROC curve of 0.83 (0.81 without special-dividend cases), against 0.61 for ranking by yield alone; the 5% of companies it flags each June cut 48% of the time (38% without special dividends), against 7.7% overall. The cut window can start before the June formation date, so part of this is a nowcast of cuts already under way. The strongest predictor is last year's dividend growth, which can be recovered from yield and market value, and a logistic regression with nonlinear terms already reaches 0.80. Second, does avoiding the flagged companies improve returns? We find no detectable effect: removing the riskiest 30% of the highest-yield quintile changed excess returns by −0.53 points a year (95% interval −3.1 to +2.0), and nine test years detect only effects above about 3.5 points. Cuts were predictable, but this did not translate into a detectable trading gain, and the test is too weak to rule one out.

**Keywords:** Dividend cuts, Yield traps, Walk-forward validation, Gradient boosting, Return predictability

**JEL Classification:** G11, G12, G35, C53

> The sections below are the opening of the manuscript. The full paper, with all tables and figures, is `article/Dividend_yield_traps_Springer_manuscript.pdf`.

## 1 Introduction

A stock that pays ten percent a year looks like a bargain until the company stops paying. The idea behind a "yield trap" is that a very high dividend yield is often a symptom rather than a reward. The yield is dividends divided by price, so it rises when the price falls, and prices fall when investors expect trouble. A high yield can therefore mean that the market already doubts the dividend. An investor who buys on yield alone may then suffer twice, first through the lost income and then through the falling price.

Whether this story holds in the data is an empirical question, and a recent public dataset makes it easy to ask. Quotelinks Research sorted US dividend payers worth at least one billion dollars by yield every June from 2013 to 2025 and recorded what happened next (Quotelinks Research 2026). Its headline result is that the highest yields were the riskiest: stocks in the top yield quintile cut their dividends several times as often as the rest, and the top five percent cut more than a third of the time. The same stocks lagged similar-sized companies over the following year.

That description is useful, but it is backward-looking. It sorts companies by yield and reports the outcome afterwards. It does not tell us two things that matter to someone deciding what to buy. First, whether the risk could have been seen in advance, using only what was known in June and without peeking at later years. Second, whether acting on that information would have improved returns, or whether the market had already priced the risk in. Prediction and profit are different questions, and a model can do well at the first and still fail at the second.

This article takes up both questions. Its contributions are as follows.

1. We reproduce the main figures of the dataset directly from the raw file and document how they vary over time, by sector and by company size (Sections 3 and 4).
2. We build a dividend-cut predictor under strict walk-forward validation, so that every year is scored by a model trained only on earlier years. We compare simple rules that investors might use (rank by yield, or assume a company that cut last year will cut again) with logistic regression, random forests and gradient boosting, and we examine where the predictive signal comes from (Section 6).
3. We test whether the predictions are worth acting on. We sort companies into deciles of predicted risk, run cross-sectional return regressions, and compare the highest-yield quintile with and without the companies the model flags, under several exclusion thresholds and weighting schemes (Section 7).

The answers differ. Cuts are predictable: the model identifies likely cutters far better than yield does, and its probabilities are reasonably well calibrated. The returns evidence is much weaker. Avoiding the flagged companies produced no statistically detectable improvement in excess returns in any specification. The riskiest decile of predicted risk did not earn lower returns than the safest. Every return estimate is uncertain, because the dataset has only nine out-of-sample years. We report both findings, and we are explicit about the limits of the second. One caveat applies to both results: the cut window begins at the fiscal year after the latest annual report, which for many companies is already under way in June, so the model partly nowcasts cuts that have started (Section 3). Much of the predictive signal comes from a few simple variables, above all last year's dividend growth, which yield and market value let us recover. A flexible learner adds comparatively little to a well-specified logistic regression.

## 2 Background and research questions

### 2.1 Why firms cut dividends, and why cuts are informative

Early theory gave dividends a limited role. In frictionless markets the value of a firm does not depend on how it splits earnings between dividends and retained cash (Miller and Modigliani 1961). Real-world dividend behaviour looks very different from that benchmark. Lintner (1956) showed that managers set dividends with reference to a target payout and adjust toward it slowly, so that dividends are smoother than earnings. A survey of financial executives half a century later found that the habit persists: maintaining the dividend level is treated almost as seriously as investment decisions, even though the link between dividends and current earnings has weakened (Brav et al. 2005).

Signalling models explain why a smooth dividend is informative. If managers know more about future cash flows than investors do, and if a cut is costly, then dividend changes carry news (Bhattacharya 1979; Miller and Rock 1985). The evidence on cuts and omissions broadly fits this view. Healy and Palepu (1988) found that firms omitting dividends experienced negative earnings changes, and that the price reaction to the announcement tracked those changes, as if the announcement were a forecast by management. DeAngelo and DeAngelo (1990) studied eighty NYSE firms with repeated losses and found that managers were reluctant to omit the dividend even in distress. Benartzi et al. (1997) added a twist: firms that cut dividends had already seen earnings fall, but went on to show significant earnings increases in the following year, so that a cut reflects the past as much as it predicts the future. Taken together, this literature says that a cut is a costly and therefore rare event that usually follows a period of weakness. That is the setting in which a very high yield, produced by a falling price, may be a warning.

The structure of payout has also shifted. The share of listed US firms paying dividends fell from about two-thirds in 1978 to about one-fifth in 1999, and the decline reflected a lower propensity to pay across firm types as well as a change in the mix of firms (Fama and French 2001). The sample studied here, which consists only of large current payers, is therefore a selected group, and results for it may not carry over to the wider market.

### 2.2 Dividend yields, cuts and returns

Dividend yields have a long history as return predictors, mostly at the level of the aggregate market. Fama and French (1988) showed that yields help forecast returns on broad stock portfolios. Cross-sectional evidence is mixed. Naranjo et al. (1998) reported that risk-adjusted returns on NYSE stocks rose with yield over 1963–1994, with an effect too large to be explained by taxes. Value strategies more generally have earned higher average returns (Lakonishok et al. 1994). Why investors want high yields at all is a long-standing question (Black 1976). Firms appear to respond to that demand (Baker and Wurgler 2004), and investors may treat dividends as a payment separate from price changes rather than as part of total return (Hartzmark and Solomon 2019), which would make a high yield attractive whatever it says about the safety of the payment. A cut can also reflect a firm's maturity and lower risk rather than trouble (Grullon et al. 2002), so a cut is not always bad news.

Evidence on the market's response to cuts is more directly relevant. Michaely et al. (1995) found that stocks of firms omitting dividends earned market-adjusted returns of about −11% over the following twelve months, and that initiators earned about +7.5%, which points to a slow reaction by prices. If cuts are priced slowly, a screen that anticipates them could in principle earn something. If instead the risk is already in the price by the time the yield is high, a screen would have little to add. We test which of the two holds for high-yield stocks.

### 2.3 Predicting cuts

Several studies model the determinants of cuts. Bulan (2010) sorts firms by their likelihood of cutting, estimated from observable operating and financial characteristics, and finds that the market's reaction to a cut grows with how surprising it is. Patel (2025) estimates a dynamic random-effects probit on 3,546 Indian manufacturing and non-financial services firms from 2011 to 2020 and reports that a cut in the previous year, profitability, operating cash flow, risk and extraordinary income are the main determinants of cuts. Ivașcu (2024) applies principal component analysis and several machine-learning models to the decision to pay dividends, a related but different question. Two features of this literature set it apart from our approach. Most of it explains payout decisions and cuts within the estimation sample rather than predicting them out of sample, and it rarely follows the prediction through to a portfolio test.

Machine learning has been shown to add value in return prediction mainly through nonlinearities and interactions among predictors, for which tree-based methods and neural networks work best (Gu et al. 2020). The same logic suggests that a tree-based model could help with cuts, where the relationship between yield and risk is unlikely to be linear. Out-of-sample discipline is essential. The bankruptcy-prediction literature provides a precedent for careful forecast evaluation: Shumway (2001) showed that single-period bankruptcy models, which ignore the time structure of the data, give biased and inconsistent probability estimates, and that a hazard model produced more accurate out-of-sample forecasts. López de Prado (2018) stresses more broadly that information leakage between training and test data is a common source of inflated results in financial machine learning. Our walk-forward design is intended to rule out that problem.

### 2.4 Research questions

We organise the study around three questions.

- **RQ1 (replication).** Do the dataset's reported cut rates and return gaps reproduce from the raw file, and how stable are they over time and across sectors and sizes?
- **RQ2 (prediction).** Can a model trained only on earlier years identify which companies will cut, and does it improve on the obvious benchmarks of ranking by yield and extrapolating last year's cut?
- **RQ3 (value).** Does avoiding the companies the model flags improve the returns of a high-yield portfolio, or do prices already reflect the risk?

We did not fix hypotheses about the direction of RQ3 in advance. The two plausible stories, slow-moving prices and already-priced risk, point in opposite directions.

## 3 Data

### 3.1 Source and construction

We use the *High-Dividend Yield Traps* dataset published by Quotelinks Research on 1 December 2026 under a CC BY 4.0 licence (Quotelinks Research 2026). It contains one row for each company and each June from 2013 to 2025, 13,260 rows in total. Formation dates are the last trading day of June, for example 28 June 2013 and 30 June 2014. The universe is US dividend payers with a market value of at least one billion dollars at the end of June. The provider's documentation defines the variables as follows.

- **Dividend yield:** cash dividends paid in the company's latest fiscal year, taken from the cash-flow statement of the most recent 10-K filed before the end of June, divided by market value at the end of June. Yields above 50% were treated as errors and excluded; the largest yield remaining is 48.4%.
- **Yield quintile:** companies are sorted into five equal groups by yield each June (Q1 lowest, Q5 highest). The top 5% is the highest-yielding twentieth.
- **Twelve-month return:** total return, adjusted for splits and dividends, over the twelve months after the end of June, taken to the last trading price for stocks that stopped trading.
- **Excess return:** the twelve-month return minus the average return of US stocks worth at least \$100 million in the same market-value quintile.
- **Dividend cut:** equal to one if cash dividends paid in the next fiscal year were at least 25% below the year used for the yield, including dividends that were eliminated, and zero otherwise.

Dividends are measured as total cash paid. The cut indicator therefore also flags the end of special dividends and changes in share count, and the provider notes that companies paying distributions to preferred shareholders or partnership units may have their yields overstated. Because yield uses dividends already paid, it lags announced changes. The dataset contains no accounting variables other than market value, no payout ratios, no analyst information and no credit measures. The only company characteristics available are yield, market value and sector. Three further features of the file matter. First, only companies that paid a dividend in their latest fiscal year are included, so a company that eliminates its dividend leaves the sample in the following year. Second, twelve-month returns appear to be capped at 1,000% (two rows equal 10.0). Third, companies are identified only by ticker symbol and company name; we return to this in Appendix A.

**Timing of the label.** The cut window is the fiscal year after the one used for the yield, and the file has neither fiscal year-end dates nor announcement dates. For a company with a December year-end, the yield comes from the 10-K for the previous calendar year. The "next fiscal year" is then the calendar year of formation, so about half of it has passed by the end of June and some cuts have already been announced. For a company whose year ends in June, the whole window ends at formation. The prediction task is therefore partly a nowcast of cuts that have started or been announced, and the return window follows part of the price reaction. The pandemic shows this most clearly, because many cuts were announced in spring 2020, before the 30 June formation date. We cannot measure what share of cuts was already announced (Sections 8 and 9).

### 3.2 Sample description

The panel covers 1,760 distinct ticker symbols, with a median of eight annual observations per symbol, and between 893 (2013) and 1,102 (2021) companies a year. Table 1 gives pooled summary statistics. The median company yields 2.0%, the 95th percentile is 7.6%, and the median market value is \$5.4 billion, with a long right tail (mean \$24.3 billion). Twelve-month returns average 12.0% and have a standard deviation of 38.9 percentage points, which is large compared with any plausible effect of the variables we study; this matters for the power of the portfolio tests in Section 7. The cut indicator equals one in 8.1% of the 12,966 company-years for which it is observed.

---

## Reproducing the results

The dataset is not stored in this repository. Download `dividend-yield-traps.csv` from the [provider](https://www.quotelinks.com/research/dividend-yield-traps.html) (CC BY 4.0) and place it in `data/external/`. The provider's own README is already there.

```
pip install -r requirements.txt
python src/07_dividend_cut_study.py      # features, walk-forward models, portfolios
python src/08_dividend_robustness.py     # flag rules, calibration, confidence intervals, missing labels
python src/09_dividend_extended.py       # all figures and LaTeX tables, further checks (about 10 minutes)
python src/10_build_article.py           # compiles the manuscript
```

Step 10 needs `pdflatex` and `bibtex` on the PATH. The scripts use fixed random seeds, so reruns give the same numbers.

## Repository contents

| Path | Contents |
|---|---|
| `src/` | The four analysis and build scripts above |
| `outputs/` | Result tables (CSV), markdown summaries, and `dividend_extended_numbers.json` with the numbers quoted in the text |
| `article/main_src.tex` | Manuscript source. Table markers `@@name@@` are filled in from `article/tables/` at build time |
| `article/Dividend_yield_traps_Springer_manuscript.pdf` | The compiled manuscript |
| `article/tables/`, `article/figures/` | Written by step 9 |
| `article/references.bib` | 32 references |
| `data/external/` | Provider's README. The CSV goes here and is not tracked |
