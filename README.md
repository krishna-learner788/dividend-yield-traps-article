# Dividend yield traps: predicting dividend cuts and testing whether avoiding them pays

**Status (13 Dec 2026):** the article is written. A 30-page manuscript in the Springer Nature journal template is built and audited. The author still has to read it through and settle the AI-use wording and target journal with the supervisors. Faculty deadline: 15 Dec 2026.

Data: Quotelinks Research, *High-Dividend Yield Traps* (CC BY 4.0), 13,260 US company-years, formed each June 2013-2025. The file is `data/external/dividend-yield-traps.csv`, with the provider's README next to it. Source page: https://www.quotelinks.com/research/dividend-yield-traps.html

## Final results

| Question | Result |
|---|---|
| Does the provider's headline pattern reproduce? | Yes. Cut rate by yield quintile Q1-Q5: 7.9%, 4.1%, 5.1%, 5.1%, 18.4%. Top 5% of each June: 35.9% cut (n = 652). Yield of 10% or more: 48.7%. Overall cut rate 8.1% (12,966 labelled rows). |
| Can cuts be predicted out of sample? | Yes. Walk-forward test over 2017-2025 (9,206 scored company-years, 7.7% cut): gradient boosting AUC **0.807** (95% CI 0.789-0.824), random forest 0.816, logistic regression 0.694, ranking by yield 0.609, "cut again" rule 0.592. Beats the yield rule by 0.197 AUC (CI 0.169-0.226). |
| How useful is the flag? | The riskiest 5% each June cut **45.7%** of the time (5.9 times the base rate) and contain 29.6% of all cuts; the riskiest 10% cut 33.4% and contain 43.2%. Yield alone gives 32.2% and 20.8% for the top 5%. Brier score 0.0595 against 0.0712 for always guessing the base rate. |
| What drives the prediction? | Prior-year yield and its change (AUC drop when removed: 0.122), yield level and rank (0.086), sector (0.027), size (0.011). Adding the last-year cut flag gives 0.826; adding the past 12-month return gives only 0.813. |
| Does avoiding flagged stocks improve returns? | **No detectable benefit.** Highest-yield quintile: -1.28 points a year against size peers. Dropping the model's riskiest 30% of it: -1.52 (difference -0.25, 95% interval -2.18 to +1.53). Ten exclusion/weighting variants range from -1.41 to +0.31, all intervals include zero. |
| Do high predicted risk deciles earn less? | No. Decile 1 -2.4, decile 10 +1.5, spread +4.3 (t = 0.69). Cross-sectional regressions are all insignificant. |

Conclusion: cuts are predictable, but the predictability was not rewarded in returns. With only nine test years, effects smaller than about two points a year cannot be detected, so the return result is inconclusive rather than proof of no effect.

## Getting the data
The dataset is not stored in this repository. Download `dividend-yield-traps.csv` from the provider (https://www.quotelinks.com/research/dividend-yield-traps.html, CC BY 4.0) and place it in `data/external/`. The provider's README is already there.

## How to reproduce

```
pip install -r requirements.txt
python src/07_dividend_cut_study.py      # features, walk-forward models, portfolios -> outputs/dividend_study.md
python src/08_dividend_robustness.py     # flag rules, calibration, bootstrap, missing labels -> outputs/dividend_robustness.md
python src/09_dividend_extended.py       # every figure and LaTeX table for the article -> article/figures, article/tables
python src/10_build_article.py           # assembles and compiles the manuscript -> article/build/manuscript.pdf
```

Step 10 needs MiKTeX or TeX Live. It looks for MiKTeX at `%LOCALAPPDATA%/Programs/MiKTeX/miktex/bin/x64` (edit `TEXBIN` at the top of the script otherwise). All numbers in the article come from the scripts; nothing is typed by hand. The scripts were rerun from an empty folder and reproduced every output file exactly.

## Article files (`article/`)

| File | What it is |
|---|---|
| `Dividend_yield_traps_Springer_manuscript.pdf` | The finished manuscript (30 pages) |
| `Dividend_yield_traps_submission_source.zip` | Flat folder for submission: one `.tex`, `.bbl`, `.bib`, class and style files, figures. Compiles on its own. |
| `main_src.tex` | Editable source. Table markers `@@name@@` are filled in by step 10. |
| `references.bib` | 28 references, all checked for existence and page numbers |
| `submission/`, `build/`, `tables/`, `figures/` | Generated; safe to rebuild |

## Method in brief
- **Label:** cash dividends at least 25% lower in the next fiscal year, including eliminations.
- **Features known in June:** yield, log market value, within-year yield rank, prior-year yield and its change, a has-prior-record flag, sector. Optional variants add last year's cut flag or past returns.
- **Walk-forward:** to score year t, train only on labelled years up to t-1. Test years 2017-2025.
- **Main model:** gradient boosting (depth 3, learning rate 0.05, 200 iterations).
- **Returns:** deciles of predicted risk, Fama-MacBeth-style regressions, and avoidance portfolios with year-bootstrap intervals.

## Limits
Nine test years; no accounting variables; 294 missing cut labels (2.2%) with a worst-case check; returns ignore costs and taxes; AUC intervals treat rows as independent and are probably too narrow; the 2013 special-dividend explanation for early cut rates is untested.
