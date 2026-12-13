# Dividend yield traps: predicting dividend cuts and testing whether avoiding them pays

**Status (13 Dec 2026):** the article is written and revised after an internal critical review. A 35-page manuscript in the Springer Nature journal template is built. Still open: confirm the AI-use and author-contribution wording with the supervisors, and choose the target journal. Faculty deadline: 15 Dec 2026.

Data: Quotelinks Research, *High-Dividend Yield Traps* (CC BY 4.0), 13,260 US company-years, formed each June 2013-2025. The file is `data/external/dividend-yield-traps.csv`, with the provider's README next to it. Source page: https://www.quotelinks.com/research/dividend-yield-traps.html

## Final results

| Question | Result |
|---|---|
| Does the provider's headline pattern reproduce? | Yes. Cut rate by yield quintile Q1-Q5: 7.9%, 4.1%, 5.1%, 5.1%, 18.4%. Top 5% of each June: 35.9% cut (n = 652). Yield of 10% or more: 48.7%. Overall 8.1% (12,966 labelled rows). **Caveat:** special dividends are mechanically "cut" the next year. Removing yield >= 20% and dividends at least twice the previous year's (dividend = yield x market value) gives: top 5% 26.6%, yield >= 10% 36.1%, Q5 14.5%. |
| Can cuts be predicted out of sample? | Yes. Walk-forward test 2017-2025 (9,206 scored company-years, 7.7% cut): gradient boosting AUC **0.834** (95% interval 0.816-0.849 resampling companies, 0.800-0.870 resampling years), random forest 0.831, logistic regression 0.750, ranking by yield 0.609, "cut again" rule 0.592. Without the two dividend-growth features the AUC is 0.808. |
| How much of that is simple? | A one-variable rule (size of last year's change in yield) scores **0.707**. A logistic regression given nonlinear terms scores **0.795**. Gradient boosting beats them by 0.126 and 0.039. The 0.224 lead over the yield rule is a comparison with the weakest sensible benchmark. |
| How useful is the flag? | Riskiest 5% each June: **48.5%** cut (6.3 times the base rate), 31.4% of all cuts (38.2% when special-dividend cases are removed from training and testing). Riskiest 10%: 35.5% and 45.9%. Yield alone: 32.2% and 20.8% (top 5%). Brier 0.0575 against 0.0712 for the base rate. |
| What drives it? | Last year's dividend growth (AUC drop when shuffled 0.091), prior-year yield and its change (0.069), yield level and rank (0.048), sector (0.017), size (0.004). |
| Does avoiding flagged stocks improve returns? | **No detectable effect, and the test is weak.** Highest-yield quintile: -1.28 points a year against size peers; without the model's riskiest 30%: -1.81. Difference -0.53, 95% t-interval -3.06 to +2.00, minimum detectable effect about **3.5 points a year** (sample SD, independent years assumed). Ten variants range from -1.24 to +0.26, all intervals include zero. After a sector adjustment the sign turns positive (+0.30, interval -1.70 to +2.31). |
| Do high predicted risk deciles earn less? | No. Decile 1 -2.2, decile 10 +1.4, spread +4.0 (t = 0.63). Cross-sectional regressions are all insignificant. |

Conclusion: cuts are predictable, largely from simple variables (last year's dividend growth and yield change); the predictability did not show up as a detectable return benefit. With nine test years the return test cannot rule out effects of up to about 3.5 points a year in either direction, so it is inconclusive. It does not show that prices already reflect the risk.

## Getting the data
The dataset is not stored in this repository. Download `dividend-yield-traps.csv` from the provider (https://www.quotelinks.com/research/dividend-yield-traps.html, CC BY 4.0) and place it in `data/external/`. The provider's README is already there.

## How to reproduce

```
pip install -r requirements.txt
python src/07_dividend_cut_study.py      # features, walk-forward models, portfolios -> outputs/dividend_study.md
python src/08_dividend_robustness.py     # flag rules, calibration, clustered CIs, t-intervals, missing labels -> outputs/dividend_robustness.md
python src/09_dividend_extended.py       # every figure and LaTeX table, further checks -> article/figures, article/tables, outputs/dividend_extended_numbers.json
python src/10_build_article.py           # assembles and compiles the manuscript -> article/build/manuscript.pdf
```

Step 10 needs a LaTeX distribution with `pdflatex` and `bibtex` on the PATH (on Windows it falls back to the per-user MiKTeX folder). The Springer Nature class and bibliography style are in `article/template/` and are copied into the build folder automatically. Step 9 takes roughly 10 minutes.

All tables and figures in the article are written by the scripts. Many numbers quoted in the prose (sample counts, sector shares, interval bounds, special-dividend counts) are written to `outputs/dividend_extended_numbers.json`; a few prose numbers (for example the page-level descriptive remarks) were checked by hand against the outputs and are not generated. The scripts were rerun from the raw CSV after the revision and are deterministic (fixed seeds).

## Article files (`article/`)

| File | What it is |
|---|---|
| `Dividend_yield_traps_Springer_manuscript.pdf` | The manuscript (35 pages) |
| `main_src.tex` | Editable source. Table markers `@@name@@` are filled in by step 10. |
| `references.bib` | 32 references. Brier (1950) and Lopez de Prado (2018) rest on secondary sources; Patel is Managerial Finance 51(1), 76-91 (2025; online 10 Sep 2024, checked against Crossref; the key is still `patel2024`); Bulan (2010) is an unpublished working paper. |
| `template/` | Springer Nature `sn-jnl.cls` and `sn-basic.bst` (LPPL), needed by step 10 |
| `tables/`, `figures/` | Generated by step 9 |
| `build/`, `submission/`, `*.zip` | Generated, not tracked. Rebuild the submission folder from `build/` after the placeholders are settled. |

## Method in brief
- **Label:** cash dividends at least 25% lower in the next fiscal year, including eliminations (so also the end of special dividends).
- **Features known in June:** yield, log market value, within-year yield rank, prior-year yield and its change, a has-prior-record flag, last year's dividend growth (ln D_t/D_{t-1} with D = yield x market value) and a dividend-jump flag, sector. Dividend growth reproduces the provider's lagged cut flag for 99.87% of 11,085 rows, so it is public in June. Variants drop the dividend-growth features, add past returns, or add nonlinear terms in the yield change.
- **Walk-forward:** to score year t, train only on labelled years up to t-1. Test years 2017-2025.
- **Main model:** gradient boosting (depth 3, learning rate 0.05, exactly 200 iterations; automatic early stopping is disabled because it would otherwise switch on for 2024-2025).
- **Returns:** deciles of predicted risk, Fama-MacBeth-style regressions, and avoidance portfolios with t-intervals over the nine yearly differences and a minimum detectable effect.
- **Further checks:** removing special-dividend cases from training and testing, strict ticker-and-company-name linking (normalised names), training only to year t-2 (AUC 0.829), hyperparameters chosen by an inner walk-forward (AUC 0.829), a sector-adjusted return test. Fama-MacBeth excess returns are winsorised within each year.

## Limits
Nine test years and low power; the cut window (fiscal year after the latest 10-K) can start before the June formation date, so the model partly nowcasts cuts already under way and the return window starts after part of the price reaction (no fiscal year-end or announcement dates in the file); no accounting variables; special dividends inflate the extreme yield groups and only the clearest ones (yield >= 20%, dividend at least doubled) can be screened; 294 missing cut labels (2.2%) with a worst-case check; excess returns are against size peers only (sector adjustment as one check, no factor model); returns ignore costs and taxes; the main model's configuration cannot be shown to have been fixed before results were seen (it is the best of the nine grid settings; choosing the setting inside the walk-forward gives 0.829 instead of 0.834); the 2013 cut-rate peak is unexplained; the hindsight table conditions on the realised outcome and says nothing about pricing.
