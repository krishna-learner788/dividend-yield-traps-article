# Dividend-yield traps: predicting cuts and avoiding them

Data: Quotelinks Research, *High-Dividend Yield Traps* dataset (CC BY 4.0), 13,260 company-years, formation June 2013-2025. 12,966 have a cut label; 294 do not (label missing is not random: it plausibly includes firms that stopped filing, so cut rates may be understated). Walk-forward test years 2017-2025: to score year t the models are trained on years <= t-1 only.

## 1. Replication of the dataset's headline numbers (all reproduce)

|   yield_quintile |    n |   median_yield |   cut_rate |   missing_label |   cut_ci95 |   mean_excess_pts |
|-----------------:|-----:|---------------:|-----------:|----------------:|-----------:|------------------:|
|                1 | 2591 |         0.0054 |     0.0791 |          0.0252 |     0.0104 |            1.2902 |
|                2 | 2597 |         0.0124 |     0.0412 |          0.0207 |     0.0076 |            0.7122 |
|                3 | 2600 |         0.0199 |     0.0512 |          0.0196 |     0.0085 |           -0.7217 |
|                4 | 2597 |         0.0299 |     0.0512 |          0.0207 |     0.0085 |           -1.4868 |
|                5 | 2581 |         0.0534 |     0.184  |          0.0246 |     0.015  |           -0.4758 |

| group             |   n |   median_yield |   cut_rate |   mean_excess_pts |
|:------------------|----:|---------------:|-----------:|------------------:|
| Top 5% (per June) | 652 |         0.1027 |     0.3589 |           -3.7408 |
| Yield >= 10%      | 353 |         0.1349 |     0.4873 |           -2.2421 |

Cut rate of the highest-yield quintile by sector (n >= 30):

| sector                 |   n |   cut_rate |   mean_excess_pts |
|:-----------------------|----:|-----------:|------------------:|
| Technology             |  68 |     0.3676 |            2.834  |
| Consumer Cyclical      | 241 |     0.3361 |           -0.878  |
| Industrials            | 171 |     0.3041 |            0.5425 |
| Healthcare             |  35 |     0.2857 |           -3.2106 |
| Energy                 | 203 |     0.2709 |            1.3681 |
| Consumer Defensive     | 100 |     0.26   |            0.7563 |
| Basic Materials        | 114 |     0.2544 |           -2.6708 |
| Communication Services |  92 |     0.2174 |          -10.2828 |
| Financial Services     | 495 |     0.1616 |            6.2764 |
| Real Estate            | 824 |     0.1007 |           -5.1664 |
| Utilities              | 195 |     0.0718 |            7.7142 |
| Other                  |  43 |     0      |          -15.6451 |

## 2. Can dividend cuts be predicted? (walk-forward, 2017-2025)

`yield_rule` = score by yield alone; `cut_last_year` = persistence rule; `with_lag_cut` models also see last year's cut flag (mildly optimistic, see script header). `no_sector` / `sector_only` are ablations: what the models do without sector, and with sector alone.

| strategy               |   pooled_auc |   mean_year_auc |   min_year_auc |   avg_precision |   precision_top5pct |
|:-----------------------|-------------:|----------------:|---------------:|----------------:|--------------------:|
| gbm_with_lag_cut       |       0.8266 |          0.8418 |         0.7666 |          0.3986 |              0.4713 |
| gbm_nonlinear          |       0.8158 |          0.8254 |         0.7701 |          0.3808 |              0.4588 |
| gbm_with_past_return   |       0.8138 |          0.8261 |         0.7712 |          0.3738 |              0.4566 |
| gbm_basic              |       0.8076 |          0.8223 |         0.7612 |          0.372  |              0.4544 |
| gbm_no_sector          |       0.7958 |          0.8053 |         0.755  |          0.3551 |              0.4458 |
| logit_nonlinear        |       0.7832 |          0.7835 |         0.6919 |          0.3526 |              0.4323 |
| logit_with_lag_cut     |       0.782  |          0.7959 |         0.7339 |          0.3684 |              0.4542 |
| absdyld_rule           |       0.7075 |          0.6808 |         0.6407 |          0.2731 |              0.3686 |
| logit_basic            |       0.6937 |          0.7198 |         0.5692 |          0.2976 |              0.3821 |
| logit_with_past_return |       0.6789 |          0.718  |         0.5355 |          0.2995 |              0.3929 |
| logit_no_sector        |       0.6522 |          0.6789 |         0.4735 |          0.2683 |              0.3334 |
| yield_rule             |       0.6094 |          0.617  |         0.4593 |          0.2501 |              0.3244 |
| cut_last_year          |       0.5917 |          0.5898 |         0.5165 |          0.1365 |              0.3166 |
| logit_sector_only      |       0.5405 |          0.5706 |         0.5039 |          0.0949 |              0.1394 |
| gbm_sector_only        |       0.5394 |          0.5711 |         0.5039 |          0.0947 |              0.1459 |

## 3. Does avoiding predicted cutters help? (portfolio view, equal-weighted by year)

Excess return is versus size-matched peers, as defined by the dataset. 'Model-flagged' = the 30% of highest-yield-quintile stocks with the highest walk-forward gbm cut probability.

| portfolio                             |   avg_names_per_year |   mean_return_pct |   mean_excess_pts |   std_excess_pts | years_beating_peers   |
|:--------------------------------------|---------------------:|------------------:|------------------:|-----------------:|:----------------------|
| All payers                            |              1041.44 |             12.19 |             -0.71 |             4.82 | 2/9                   |
| Lowest-yield quintile (Q1)            |               208.67 |             14.57 |              1.98 |             6.18 | 5/9                   |
| Highest-yield quintile (Q5)           |               208    |             11.83 |             -1.28 |            11.85 | 4/9                   |
| Q5 excluding yield >= 10%             |               179.33 |             12.06 |             -0.9  |            11.85 | 4/9                   |
| Q5 excluding model-flagged 30% (gbm)  |               145.11 |             11.49 |             -1.5  |            11.89 | 5/9                   |
| Q5 model-flagged 30% only (gbm)       |                62.89 |             12.61 |             -0.77 |            14.4  | 3/9                   |
| Q5 excluding those that cut last year |               197.11 |             12.19 |             -0.92 |            11.46 | 4/9                   |

Excess return vs size peers by year (pts):

|   yr |   All payers |   Lowest-yield quintile (Q1) |   Highest-yield quintile (Q5) |   Q5 excluding yield >= 10% |   Q5 excluding model-flagged 30% (gbm) |   Q5 model-flagged 30% only (gbm) |   Q5 excluding those that cut last year |
|-----:|-------------:|-----------------------------:|------------------------------:|----------------------------:|---------------------------------------:|----------------------------------:|----------------------------------------:|
| 2017 |        -2.43 |                        -1.97 |                         -5.5  |                       -4.5  |                                  -6.12 |                             -4.08 |                                   -4.93 |
| 2018 |        -0.06 |                        -1.24 |                          0.35 |                        0.06 |                                   4.03 |                             -8.22 |                                    0.31 |
| 2019 |        -5.95 |                         2.39 |                        -13.92 |                      -13.4  |                                 -12.77 |                            -16.56 |                                  -13.92 |
| 2020 |        -0.98 |                        -7.25 |                         13.77 |                       11.57 |                                   9.48 |                             23.65 |                                   12.73 |
| 2021 |        10.15 |                         1.57 |                         16.67 |                       17.26 |                                  16.32 |                             17.5  |                                   16.36 |
| 2022 |        -3.91 |                         5.23 |                        -12.58 |                      -13.75 |                                 -17.32 |                             -1.72 |                                  -11.36 |
| 2023 |         3.1  |                         5.3  |                          7.81 |                       10.42 |                                   7.26 |                              9.08 |                                    9.1  |
| 2024 |        -2.65 |                        -0.95 |                         -3.39 |                       -1.64 |                                   0.61 |                            -12.61 |                                   -2.77 |
| 2025 |        -3.68 |                        14.77 |                        -14.71 |                      -14.08 |                                 -15.02 |                            -14    |                                  -13.81 |

Avoidance minus plain Q5, mean -0.23 pts/yr, positive in 3 of 9 years.

## Caveats

- Nine test years; portfolio differences are indicative, not significant. No statistical test claims are made.
- Dataset has few features (yield, size, sector, one lag); models cannot see payout ratio, earnings or debt.
- Returns are 12-month June-to-June and ignore transaction costs and taxes.
- Cut definition is based on total cash paid, so it also flags the end of special dividends and share-count changes.
- Yield is computed from dividends already paid, so it lags announced changes (dataset's own limitation).