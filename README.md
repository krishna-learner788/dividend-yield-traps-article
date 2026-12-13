# Dividend yield traps: predicting dividend cuts and testing whether avoiding them pays

**Status (13 Dec 2026):** the article is written and revised after an internal critical review. A 35-page manuscript in the Springer Nature journal template is built. Still open: confirm the AI-use and author-contribution wording with the supervisors, and choose the target journal. Faculty deadline: 15 Dec 2026.

Data: Quotelinks Research, *High-Dividend Yield Traps* (CC BY 4.0), 13,260 US company-years, formed each June 2013-2025. The file is `data/external/dividend-yield-traps.csv`, with the provider's README next to it. Source page: https://www.quotelinks.com/research/dividend-yield-traps.html

## Final results

| Question | Result |
|---|---|
| Does the provider's headline pattern reproduce? | Yes. Cut rate by yield quintile Q1-Q5: 7.9%, 4.1%, 5.1%, 5.1%, 18.4%. Top 5% of each June: 35.9% cut (n = 652). Yield of 10% or more: 48.7%. Overall 8.1% (12,966 labelled rows). **Caveat:** 57 labelled company-years yield 20% or more and 94.7% of them are "cuts" (special dividends that are not repeated). Without them the top 5% cuts 30.3%, yield >= 10% cuts 39.9%, Q5 cuts 16.7%. |
| Can cuts be predicted out of sample? | Yes. Walk-forward test 2017-2025 (9,206 scored company-years, 7.7% cut): gradient boosting AUC **0.808** (95% interval 0.789-0.825 resampling companies, 0.782-0.847 resampling years), random forest 0.816, logistic regression 0.694, ranking by yield 0.609, "cut again" rule 0.592. |
| How much of that is simple? | A one-variable rule (size of last year's change in yield) scores **0.707**. A logistic regression given nonlinear terms scores **0.783**. Gradient boosting beats them by 0.100 and 0.024. The 0.197 lead over the yield rule is a comparison with the weakest sensible benchmark. |
| How useful is the flag? | Riskiest 5% each June: **45.2%** cut (5.9 times the base rate), 29.3% of all cuts. Riskiest 10%: 33.6% and 43.5%. Yield alone: 32.2% and 20.8% (top 5%). Brier 0.0594 against 0.0712 for the base rate. |
| What drives it? | Prior-year yield and its change (AUC drop when shuffled 0.122), yield level and rank (0.090), sector (0.026), size (0.011). |
| Does avoiding flagged stocks improve returns? | **No detectable effect, and the test is weak.** Highest-yield quintile: -1.28 points a year against size peers; without the model's riskiest 30%: -1.50. Difference -0.22, 95% t-interval -2.54 to +2.09, minimum detectable effect about **3.2 points a year**. Ten variants range from -1.39 to +0.32, all intervals include zero. After a sector adjustment the sign turns positive (+0.37, interval -1.24 to +1.99). |
| Do high predicted risk deciles earn less? | No. Decile 1 -2.5, decile 10 +1.2, spread +4.1 (t = 0.63). Cross-sectional regressions are all insignificant. |

Conclusion: cuts are predictable, largely from one simple variable; the predictability did not show up as a detectable return benefit. With nine test years the return test cannot rule out effects of up to about 3 points a year in either direction, so it is inconclusive. It does not show that prices already reflect the risk.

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
| `references.bib` | 28 references. Brier (1950) and Lopez de Prado (2018) rest on secondary sources; Patel (2024) is online-first without volume or pages; Bulan (2010) is an unpublished working paper. |
| `template/` | Springer Nature `sn-jnl.cls` and `sn-basic.bst` (LPPL), needed by step 10 |
| `tables/`, `figures/` | Generated by step 9 |
| `build/`, `submission/`, `*.zip` | Generated, not tracked. Rebuild the submission folder from `build/` after the placeholders are settled. |

## Method in brief
- **Label:** cash dividends at least 25% lower in the next fiscal year, including eliminations (so also the end of special dividends).
- **Features known in June:** yield, log market value, within-year yield rank, prior-year yield and its change, a has-prior-record flag, sector. Variants add last year's cut flag, past returns, or nonlinear terms in the yield change.
- **Walk-forward:** to score year t, train only on labelled years up to t-1. Test years 2017-2025.
- **Main model:** gradient boosting (depth 3, learning rate 0.05, exactly 200 iterations; automatic early stopping is disabled because it would otherwise switch on for 2024-2025).
- **Returns:** deciles of predicted risk, Fama-MacBeth-style regressions, and avoidance portfolios with t-intervals over the nine yearly differences and a minimum detectable effect.
- **Further checks:** excluding yield >= 20%, strict ticker-and-company-name linking, purged training, a sector-adjusted return test.

## Limits
Nine test years and low power; no accounting variables; special dividends inflate the extreme yield groups and are not identifiable in the data; 294 missing cut labels (2.2%) with a worst-case check; excess returns are against size peers only (sector adjustment as one check, no factor model); returns ignore costs and taxes; the main model's configuration cannot be shown to have been fixed before results were seen (grid: best setting is 0.001 AUC above it); the 2013 cut-rate peak is unexplained.
