# Dividend yield traps

Will a model be able to predict which high-yielding stocks in the United States are next for a dividend cut, and will it be profitable to avoid them? This repository provides the code, results and manuscript for a research project involving analysis of 13,260 company-years of US companies that have paid dividends (one company-year per company for each June, 2013–2025).

The manuscript is in `article/` (Springer format template, 35 pages).

## What I found

- **The overall trend of the dataset holds.** The share of companies in the highest-yield quintile that cut their dividend by at least 25% in the next fiscal year was 18.4%, against 4.1% to 7.9% for the other quintiles. For the top 5% of each June the rate is 35.9%, and for yields of 10% or more it is 48.7%. Some of that is special dividends, which show up as a "cut" a year later. With them removed, the top 5% drops to 26.6% and yields of 10% or more drop to 36.1%.
- **Cuts can be anticipated.** Gradient boosting, trained only on previous years (test years 2017–2025), has an AUC of 0.834 compared with 0.609 for ranking by yield. The 5% of companies it flags each June cut their dividend 48.5% of the time, which is 6.3 times the base rate (38.2% without special-dividend cases).
- **The majority of the signal is straightforward.** It comes from last year's dividend growth and the change in yield. A logistic regression with nonlinear terms already reaches an AUC of 0.795, and a flexible model adds only about 0.04 on top of that.
- **The forecasts did not turn into a trading profit.** Dropping the riskiest 30% of the highest-yield quintile changed excess returns by −0.53 points per year (95% interval: −3.06 to +2.00). The result doesn't mean there is no effect. It means that the test, with nine test years, can only detect an effect of approximately 3.5 points per year. The sign of the estimate also depends on 2020: without that year the change is +0.26 points.
- **There is a timing caveat.** Part of the prediction is a nowcast of cuts that have already happened, because the cut window can start before the June formation date. The file has no fiscal year-end or announcement dates, so I can't measure how much.

All figures are regenerated from the raw file by the scripts, and their outputs are listed in `outputs/`.

## Running it

The data is not stored in this repository. Download `dividend-yield-traps.csv` from the provider and copy it into `data/external/`. The provider's README is already there.

```
pip install -r requirements.txt
python src/07_dividend_cut_study.py      # features, walk-forward models, portfolios
python src/08_dividend_robustness.py     # flag rules, calibration, confidence intervals, missing labels
python src/09_dividend_extended.py       # all figures and LaTeX tables, further checks (about 10 minutes)
python src/10_build_article.py           # compiles the manuscript
```

`pdflatex` and `bibtex` must be on the PATH for step 10. On Windows it falls back to the per-user MiKTeX folder. The Springer Nature class and bibliography style are in `article/template/`. The scripts use fixed random seeds, so if you rerun them you will get the same numbers.

## What is where

| Path | Contents |
|---|---|
| `src/` | The four analysis and build scripts above. They are numbered from 07 because the numbering continues from an earlier, separate project whose scripts 01–06 are not part of this repository |
| `outputs/` | Result tables (CSV), markdown summaries and `dividend_extended_numbers.json` with the key numbers quoted in the text. Step 10 stops if any of them is missing from the manuscript text |
| `article/main_src.tex` | Manuscript source. Table markers `@@name@@` are filled in from `article/tables/` at build time |
| `article/Dividend_yield_traps_Springer_manuscript.pdf` | The compiled manuscript |
| `article/tables/`, `article/figures/` | Written by step 9 |
| `article/references.bib` | 32 references |
| `data/external/` | The provider's README. The CSV goes here and is not tracked |

`article/build/`, `article/submission/` and the zip archive are generated and not tracked.

## Method

- **Label.** Cash dividends in the next fiscal year at least 25% below the year used for the yield, including eliminations.
- **Features.** All calculations use the columns of the dataset: yield, log market value, rank of the yield within the year, yield of the previous year and its change, last year's dividend growth, and sector. Dividends are recovered as yield × market value. This matches the provider's lagged cut flag for 99.87% of 11,085 company-years, so last year's dividend growth is public in June.
- **Validation.** Walk-forward: to score year t, train only on labelled years before t.
- **Main model.** Gradient boosting (trees of depth 3, learning rate 0.05, 200 boosting iterations, no early stopping).
- **Returns.** Deciles of predicted risk, Fama–MacBeth-style regressions, and avoidance portfolios with t-intervals for the nine yearly differences.
- **Checks.** Special-dividend cases removed, strict ticker-and-name linking, training only to year t−2 (AUC 0.829), hyperparameters chosen inside the walk-forward (AUC 0.829, so the main 0.834 is about 0.005 optimistic), and a sector-adjusted return test.

## Limitations

- The return tests have low power, with only nine out-of-sample years.
- The timing problem described above.
- Only yield, size and sector are available.
- Special dividends inflate the extreme yield groups, and only the clearest ones (a yield of 20% or more, or a dividend at least double last year's) can be screened out.
- 294 company-years (2.2%) have no cut label. A worst-case check is reported.
- Excess returns are measured against size peers, with sector adjustment as one check. There is no factor model, and returns ignore costs and taxes.
- There is no evidence that the settings of the main model were fixed before the test results were seen.

## Data and licence

*High-Dividend Yield Traps* (CC BY 4.0) by Quotelinks Research.
