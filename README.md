# Dividend yield traps

Can a model tell which high-yield US stocks are about to cut their dividend, and does staying away from them pay off? This repository holds the code, results and manuscript for a study of 13,260 US company-years (formed each June, 2013 to 2025) from the Quotelinks Research *High-Dividend Yield Traps* dataset.

The manuscript is in `article/` (Springer Nature template, 35 pages).

## What we found

- **The dataset's headline pattern holds.** 18.4% of the highest-yield quintile cut their dividend by at least 25% the next fiscal year, against 4.1% to 7.9% in the other quintiles. For the top 5% of each June the rate is 35.9%, and for yields of 10% or more it is 48.7%. Part of that is special dividends, which count as a "cut" the following year. With them screened out, the top 5% falls to 26.6% and yields of 10% or more to 36.1%.
- **Cuts can be predicted.** Trained only on earlier years (test years 2017 to 2025), gradient boosting reaches an AUC of 0.834, against 0.609 for ranking by yield. The 5% of companies it flags each June cut 48.5% of the time, 6.3 times the base rate (38.2% without special-dividend cases).
- **Most of the signal is simple.** Last year's dividend growth and the change in yield carry it. A logistic regression with nonlinear terms reaches 0.795, so a flexible model adds about 0.04 AUC.
- **The predictions did not show up as a trading gain.** Dropping the riskiest 30% of the highest-yield quintile changed excess returns by -0.53 points a year (95% interval -3.06 to +2.00). With nine test years the smallest effect the test can reliably detect is about 3.5 points a year, so the result is inconclusive rather than a finding of no effect.
- **A timing caveat applies.** The cut window can start before the June formation date, so part of the prediction is a nowcast of cuts already under way. The file has no fiscal year-end or announcement dates, so we cannot measure how much.

All figures are regenerated from the raw file by the scripts and are listed in `outputs/`.

## Running it

The dataset is not stored here. Download `dividend-yield-traps.csv` from the [provider](https://www.quotelinks.com/research/dividend-yield-traps.html) and place it in `data/external/`. The provider's own README is already there.

```
pip install -r requirements.txt
python src/07_dividend_cut_study.py      # features, walk-forward models, portfolios
python src/08_dividend_robustness.py     # flag rules, calibration, confidence intervals, missing labels
python src/09_dividend_extended.py       # all figures and LaTeX tables, further checks (about 10 minutes)
python src/10_build_article.py           # compiles the manuscript
```

Step 10 needs `pdflatex` and `bibtex` on the PATH. On Windows it falls back to the per-user MiKTeX folder. The Springer Nature class and bibliography style are in `article/template/`. The scripts use fixed random seeds, so reruns give the same numbers.

## What is where

| Path | Contents |
|---|---|
| `src/` | The four analysis and build scripts above |
| `outputs/` | Result tables (CSV), markdown summaries, and `dividend_extended_numbers.json` with the numbers quoted in the text |
| `article/main_src.tex` | Manuscript source. Table markers `@@name@@` are filled in from `article/tables/` at build time |
| `article/Dividend_yield_traps_Springer_manuscript.pdf` | The compiled manuscript |
| `article/tables/`, `article/figures/` | Written by step 9 |
| `article/references.bib` | 32 references |
| `data/external/` | Provider's README. The CSV goes here and is not tracked |

`article/build/`, `article/submission/` and the zip archive are generated and not tracked.

## Method

- **Label.** Cash dividends in the next fiscal year at least 25% below the year used for the yield, including eliminations.
- **Features.** Everything is computed from the dataset's own columns: yield, log market value, within-year yield rank, prior-year yield and its change, last year's dividend growth, and sector. Dividends are recovered as yield times market value. This reproduces the provider's lagged cut flag for 99.87% of 11,085 company-years, so last year's dividend growth is public in June.
- **Validation.** Walk-forward: to score year t, train only on labelled years up to t-1.
- **Main model.** Gradient boosting (depth 3, learning rate 0.05, 200 iterations, no early stopping).
- **Returns.** Deciles of predicted risk, Fama-MacBeth-style regressions, and avoidance portfolios with t-intervals over the nine yearly differences.
- **Checks.** Special-dividend cases removed, strict ticker-and-name linking, training only to year t-2 (AUC 0.829), hyperparameters chosen inside the walk-forward (AUC 0.829, so the main 0.834 is about 0.005 optimistic), and a sector-adjusted return test.

## Limitations

- Only nine out-of-sample years, so the return tests have low power.
- The timing issue described above.
- No accounting variables, only yield, size and sector.
- Special dividends inflate the extreme yield groups, and only the clearest ones (yield of 20% or more, or a dividend at least twice the prior year's) can be screened out.
- 294 company-years (2.2%) have no cut label. A worst-case check is reported.
- Excess returns are measured against size peers, with sector adjustment as one check. There is no factor model, and returns ignore costs and taxes.
- The main model's settings cannot be shown to have been fixed before the test results were seen.

## Data and licence

Quotelinks Research, *High-Dividend Yield Traps* (CC BY 4.0).
