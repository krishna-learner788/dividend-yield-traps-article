# Dividend study: extended analysis (step 9)

## Summary statistics (pooled)

| Variable                              |     N |   Mean |      SD |      P5 |   Median |     P95 |
|:--------------------------------------|------:|-------:|--------:|--------:|---------:|--------:|
| Dividend yield (\%)                   | 13260 |  2.734 |   2.997 |   0.295 |    1.985 |   7.584 |
| Market value (\$ bn)                  | 13260 | 24.266 | 106.74  |   1.203 |    5.438 |  92.847 |
| 12-month return (\%)                  | 13229 | 12.011 |  38.893 | -38.556 |    8.73  |  69.546 |
| Excess return vs size peers (pts)     | 13229 | -0.136 |  35.464 | -46.592 |   -2.17  |  49.022 |
| Dividend cut next fiscal year (share) | 12966 |  0.081 |   0.273 | nan     |  nan     | nan     |

## By formation year

|   yr |    n |   median_yield_pct |   cut_all |   cut_q5 |   cut_top5 |   exc_q5 |
|-----:|-----:|-------------------:|----------:|---------:|-----------:|---------:|
| 2013 |  893 |               2.05 |     16.74 |    39.43 |      60.47 |    -5.52 |
| 2014 |  961 |               1.7  |      5.48 |    16.49 |      43.75 |    -1.15 |
| 2015 | 1014 |               1.86 |      6.72 |    15.74 |      42    |    13.63 |
| 2016 |  997 |               2.1  |      8.14 |    18.32 |      36.17 |    -2.62 |
| 2017 | 1018 |               1.86 |      5.09 |    12    |      21.57 |    -5.5  |
| 2018 | 1076 |               1.83 |      4.37 |     9.95 |      19.61 |     0.35 |
| 2019 | 1059 |               2.06 |      4.89 |    12.44 |      32.08 |   -13.92 |
| 2020 |  993 |               2.53 |     17.75 |    40.93 |      62    |    13.77 |
| 2021 | 1102 |               1.66 |     13.16 |    14.69 |      22.22 |    16.67 |
| 2022 | 1022 |               2.06 |      6.34 |    18.81 |      34.62 |   -12.58 |
| 2023 | 1044 |               2.18 |      6.1  |    17.39 |      39.62 |     7.81 |
| 2024 | 1045 |               2.21 |      6.24 |    16.75 |      32.69 |    -3.39 |
| 2025 | 1036 |               2.16 |      5.88 |    10.31 |      25    |   -14.71 |

## By sector

| sector                 |    n |   share |   med_yld |   cut_all |   q5_n |   q5_share_of_sector |   cut_q5 |
|:-----------------------|-----:|--------:|----------:|----------:|-------:|---------------------:|---------:|
| Financial Services     | 2699 |   20.35 |      2.24 |      5.61 |    501 |                18.56 |    16.16 |
| Industrials            | 2292 |   17.29 |      1.3  |      7.66 |    178 |                 7.77 |    30.41 |
| Consumer Cyclical      | 1615 |   12.18 |      1.69 |     11.94 |    245 |                15.17 |    33.61 |
| Real Estate            | 1489 |   11.23 |      4.09 |      7.77 |    846 |                56.82 |    10.07 |
| Basic Materials        | 1005 |    7.58 |      1.66 |      7.7  |    116 |                11.54 |    25.44 |
| Technology             |  985 |    7.43 |      1.19 |      7.6  |     70 |                 7.11 |    36.76 |
| Consumer Defensive     |  771 |    5.81 |      2.02 |      7.79 |    104 |                13.49 |    26    |
| Utilities              |  768 |    5.79 |      3.04 |      3.58 |    199 |                25.91 |     7.18 |
| Energy                 |  685 |    5.17 |      2.38 |     16.94 |    211 |                30.8  |    27.09 |
| Healthcare             |  566 |    4.27 |      1.36 |      7.75 |     37 |                 6.54 |    28.57 |
| Communication Services |  340 |    2.56 |      2.2  |     12.69 |     95 |                27.94 |    21.74 |
| Other                  |   45 |    0.34 |      9.41 |      0    |     44 |                97.78 |     0    |

## Cut rate (%) by size tercile and yield quintile

| Size tercile   |   Q1 |   Q2 |   Q3 |   Q4 |   Q5 |
|:---------------|-----:|-----:|-----:|-----:|-----:|
| Small          | 11.8 |  5.3 |  8.1 |  6.2 | 19.3 |
| Mid            |  8.1 |  3.4 |  4.7 |  5.6 | 19.3 |
| Large          |  4   |  3.8 |  3.3 |  3.9 | 15.5 |

## Model comparison (pooled walk-forward)

| strategy             |   pooled_auc |   mean_year_auc |   min_year_auc |   avg_precision |   precision_top5pct |
|:---------------------|-------------:|----------------:|---------------:|----------------:|--------------------:|
| gbm_with_lag_cut     |       0.8266 |          0.8418 |         0.7666 |          0.3986 |              0.4713 |
| gbm_basic            |       0.8076 |          0.8223 |         0.7612 |          0.372  |              0.4544 |
| rf_basic             |       0.8156 |          0.8291 |         0.7601 |          0.372  |              0.4396 |
| gbm_with_past_return |       0.8138 |          0.8261 |         0.7712 |          0.3738 |              0.4566 |
| gbm_no_sector        |       0.7958 |          0.8053 |         0.755  |          0.3551 |              0.4458 |
| logit_with_lag_cut   |       0.782  |          0.7959 |         0.7339 |          0.3684 |              0.4542 |
| logit_basic          |       0.6937 |          0.7198 |         0.5692 |          0.2976 |              0.3821 |
| logit_no_sector      |       0.6522 |          0.6789 |         0.4735 |          0.2683 |              0.3334 |
| logit_nonlinear      |       0.7832 |          0.7835 |         0.6919 |          0.3526 |              0.4323 |
| yield_rule           |       0.6094 |          0.617  |         0.4593 |          0.2501 |              0.3244 |
| absdyld_rule         |       0.7075 |          0.6808 |         0.6407 |          0.2731 |              0.3686 |
| cut_last_year        |       0.5917 |          0.5898 |         0.5165 |          0.1365 |              0.3166 |
| gbm_sector_only      |       0.5394 |          0.5711 |         0.5039 |          0.0947 |              0.1459 |
| logit_sector_only    |       0.5405 |          0.5706 |         0.5039 |          0.0949 |              0.1394 |

## GBM hyperparameter sensitivity (pooled AUC)

|   Tree depth |   100 iterations |   200 iterations |   400 iterations |
|-------------:|-----------------:|-----------------:|-----------------:|
|            2 |            0.8   |            0.807 |            0.807 |
|            3 |            0.808 |            0.808 |            0.8   |
|            4 |            0.809 |            0.805 |            0.79  |

## Permutation importance

| feature                          |   auc_drop |   sd_across_years |
|:---------------------------------|-----------:|------------------:|
| Prior-year yield and its change  |     0.1216 |            0.0311 |
| Yield level and within-year rank |     0.0896 |            0.0276 |
| Sector                           |     0.0262 |            0.0183 |
| Market value (log)               |     0.0109 |            0.0106 |

## Sub-period stability

| period             |    n |   cut_rate |   gbm_auc |   yield_auc |   top5_cut |
|:-------------------|-----:|-----------:|----------:|------------:|-----------:|
| 2017--2021         | 5135 |      8.958 |     0.803 |       0.591 |     43.58  |
| 2022--2025         | 4071 |      6.141 |     0.832 |       0.649 |     47.291 |
| All excluding 2020 | 8248 |      6.547 |     0.823 |       0.581 |     42.961 |
| All 2017--2025     | 9206 |      7.712 |     0.808 |       0.609 |     45.217 |

## AUC by segment

| segment                    |    n |   cut_rate |   gbm_auc |   yield_auc |
|:---------------------------|-----:|-----------:|----------:|------------:|
| Size: Small                | 3071 |     11.332 |     0.782 |       0.599 |
| Size: Mid                  | 3065 |      7.21  |     0.813 |       0.606 |
| Size: Large                | 3070 |      4.593 |     0.794 |       0.604 |
| Sector: Basic Materials    |  695 |      6.187 |     0.821 |       0.66  |
| Sector: Consumer Cyclical  | 1101 |     13.261 |     0.762 |       0.604 |
| Sector: Financial Services | 1953 |      4.557 |     0.809 |       0.73  |
| Sector: Industrials        | 1621 |      7.341 |     0.821 |       0.6   |
| Sector: Real Estate        | 1029 |      8.358 |     0.722 |       0.661 |
| Sector: Technology         |  685 |      7.007 |     0.846 |       0.647 |

## Cut rate by change in yield since last June

| dq                   |    n |    med |   cut |
|:---------------------|-----:|-------:|------:|
| 1 (largest fall)     | 2186 |  -0.95 |  9.1  |
| 2                    | 2184 |  -0.19 |  1.92 |
| 3                    | 2187 |   0.03 |  3.43 |
| 4                    | 2186 |   0.34 |  2.65 |
| 5 (largest rise)     | 2182 |   1.26 | 15.77 |
| No prior-year record | 2041 | nan    | 16.41 |

## Test-year summary

|   year |    n |   cuts |   gbm |   yld |   pers |   top5 |
|-------:|-----:|-------:|------:|------:|-------:|-------:|
|   2017 | 1001 |     51 | 0.796 | 0.542 |  0.596 | 36     |
|   2018 | 1053 |     46 | 0.844 | 0.612 |  0.61  | 32.075 |
|   2019 | 1044 |     51 | 0.885 | 0.676 |  0.559 | 51.923 |
|   2020 |  958 |    170 | 0.761 | 0.672 |  0.517 | 64.583 |
|   2021 | 1079 |    142 | 0.778 | 0.459 |  0.7   | 35.185 |
|   2022 | 1010 |     64 | 0.827 | 0.68  |  0.536 | 50     |
|   2023 | 1032 |     63 | 0.815 | 0.658 |  0.589 | 44.231 |
|   2024 | 1025 |     64 | 0.871 | 0.686 |  0.606 | 50.98  |
|   2025 | 1004 |     59 | 0.823 | 0.569 |  0.596 | 44     |

## Flag rule

| rule                     |   flagged |   cut_rate |   base_rate |   lift |   share_of_all_cuts_caught |   worst_year_cut_rate |   best_year_cut_rate |
|:-------------------------|----------:|-----------:|------------:|-------:|---------------------------:|----------------------:|---------------------:|
| Model, riskiest 5%       |       460 |      0.452 |       0.077 |  5.863 |                      0.293 |                 0.321 |                0.646 |
| Model, riskiest 10%      |       919 |      0.336 |       0.077 |  4.36  |                      0.435 |                 0.219 |                0.531 |
| Yield only, riskiest 5%  |       460 |      0.322 |       0.077 |  4.172 |                      0.208 |                 0.189 |                0.625 |
| Yield only, riskiest 10% |       919 |      0.248 |       0.077 |  3.217 |                      0.321 |                 0.143 |                0.573 |

## Hindsight view

| group                                            |    n |   mean_return_pct |   mean_excess_pts |   median_excess_pts |
|:-------------------------------------------------|-----:|------------------:|------------------:|--------------------:|
| all years: did not cut                           | 2104 |              9.8  |             -0.94 |               -2.17 |
| all years: cut >= 25%                            |  475 |             20.15 |              1.54 |               -2.14 |
| excluding June 2020 (COVID rebound): did not cut | 1990 |              6.68 |             -1.39 |               -2.28 |
| excluding June 2020 (COVID rebound): cut >= 25%  |  396 |              7.43 |             -2.99 |               -4.37 |

## Deciles by predicted cut probability

|   decile |   n |   pcut |   cut |   ret |   exc |   t_stat |
|---------:|----:|-------:|------:|------:|------:|---------:|
|        1 | 933 |   0.96 |  1.08 | 10.29 | -2.49 |    -0.74 |
|        2 | 942 |   1.43 |  2.26 | 12.1  | -0.46 |    -0.23 |
|        3 | 931 |   1.83 |  1.41 | 10.89 | -1.78 |    -1.18 |
|        4 | 941 |   2.22 |  2.6  | 11.28 | -0.86 |    -0.58 |
|        5 | 938 |   2.63 |  3.71 | 10.96 | -0.78 |    -0.4  |
|        6 | 937 |   3.3  |  3.94 | 12.35 |  0.05 |    -0.02 |
|        7 | 939 |   4.5  |  6.16 | 12.69 |  0.27 |     0.12 |
|        8 | 934 |   7.04 |  9.38 | 11.79 | -0.55 |    -0.23 |
|        9 | 938 |  11.66 | 12.8  | 11.02 | -1    |    -0.3  |
|       10 | 940 |  37.24 | 33.84 | 14.06 |  1.23 |     0.31 |

## Cross-sectional regressions

| sample                      | spec                                         | variable            |    coef |     se |      t |
|:----------------------------|:---------------------------------------------|:--------------------|--------:|-------:|-------:|
| All companies               | Predicted-risk rank                          | Predicted-risk rank |   2.085 |  5.362 |  0.389 |
| All companies               | Yield rank                                   | Yield rank          |  -2.664 |  5.073 | -0.525 |
| All companies               | Predicted-risk rank + yield rank + size rank | Predicted-risk rank |   3.943 |  6.225 |  0.634 |
| All companies               | Predicted-risk rank + yield rank + size rank | Yield rank          |  -4.217 |  4.483 | -0.941 |
| All companies               | Predicted-risk rank + yield rank + size rank | Size rank           |   3.09  |  2.972 |  1.04  |
| Highest-yield quintile only | Predicted-risk rank                          | Predicted-risk rank |   6.188 | 10.68  |  0.579 |
| Highest-yield quintile only | Yield rank                                   | Yield rank          | -13.036 | 14.933 | -0.873 |
| Highest-yield quintile only | Predicted-risk rank + yield rank + size rank | Predicted-risk rank |  10.143 | 11.929 |  0.85  |
| Highest-yield quintile only | Predicted-risk rank + yield rank + size rank | Yield rank          | -28.639 | 14.278 | -2.006 |
| Highest-yield quintile only | Predicted-risk rank + yield rank + size rank | Size rank           |   3.284 |  3.219 |  1.02  |

## Avoidance sensitivity

| frac   | weighting   |   plain |   kept |   diff |    lo |   hi | pos   |
|:-------|:------------|--------:|-------:|-------:|------:|-----:|:------|
| 10%    | Equal       |   -1.28 |  -1.67 |  -0.39 | -1.17 | 0.38 | 4/9   |
| 10%    | Value       |    0.21 |  -0.03 |  -0.24 | -0.79 | 0.31 | 3/9   |
| 20%    | Equal       |   -1.28 |  -1.77 |  -0.49 | -1.83 | 0.85 | 2/9   |
| 20%    | Value       |    0.21 |  -0.1  |  -0.31 | -1.1  | 0.49 | 4/9   |
| 30%    | Equal       |   -1.28 |  -1.5  |  -0.22 | -2.54 | 2.09 | 3/9   |
| 30%    | Value       |    0.21 |   0.53 |   0.32 | -1.37 | 2    | 5/9   |
| 40%    | Equal       |   -1.28 |  -2.03 |  -0.75 | -3.48 | 1.98 | 5/9   |
| 40%    | Value       |    0.21 |  -0.18 |  -0.39 | -2.17 | 1.39 | 3/9   |
| 50%    | Equal       |   -1.28 |  -2.67 |  -1.39 | -5.31 | 2.53 | 4/9   |
| 50%    | Value       |    0.21 |  -0.66 |  -0.87 | -4.04 | 2.29 | 5/9   |

## Sector-adjusted avoidance test

| weighting   | measure         |   plain |   kept |   diff |    lo |   hi |     t |
|:------------|:----------------|--------:|-------:|-------:|------:|-----:|------:|
| Equal       | Raw             |   -1.28 |  -1.5  |  -0.22 | -2.54 | 2.09 | -0.22 |
| Equal       | Sector-adjusted |    0.52 |   0.9  |   0.37 | -1.24 | 1.99 |  0.53 |
| Value       | Raw             |    0.21 |   0.53 |   0.32 | -1.37 | 2    |  0.44 |
| Value       | Sector-adjusted |    1.13 |   1.69 |   0.56 | -0.8  | 1.92 |  0.96 |

## Portfolios

| portfolio                             |   avg_names_per_year |   mean_return_pct |   mean_excess_pts |   std_excess_pts | years_beating_peers   |
|:--------------------------------------|---------------------:|------------------:|------------------:|-----------------:|:----------------------|
| All payers                            |              1041.44 |             12.19 |             -0.71 |             4.82 | 2/9                   |
| Lowest-yield quintile (Q1)            |               208.67 |             14.57 |              1.98 |             6.18 | 5/9                   |
| Highest-yield quintile (Q5)           |               208    |             11.83 |             -1.28 |            11.85 | 4/9                   |
| Q5 excluding yield >= 10%             |               179.33 |             12.06 |             -0.9  |            11.85 | 4/9                   |
| Q5 excluding model-flagged 30% (gbm)  |               145.11 |             11.49 |             -1.5  |            11.89 | 5/9                   |
| Q5 model-flagged 30% only (gbm)       |                62.89 |             12.61 |             -0.77 |            14.4  | 3/9                   |
| Q5 excluding those that cut last year |               197.11 |             12.19 |             -0.92 |            11.46 | 4/9                   |

## Flagged vs unflagged within Q5

| flagged                       |    n |   yld |   mv |    re |   cut |   exc |
|:------------------------------|-----:|------:|-----:|------:|------:|------:|
| Flagged (riskiest 30\% of Q5) |  566 |  7.92 | 3.02 | 30.21 | 36.35 | -0.84 |
| Not flagged                   | 1306 |  5.03 | 3.77 | 62.94 |  8.47 | -1.38 |

## Replication table

| group             |    n |   med |   cut |   ret |   exc |
|:------------------|-----:|------:|------:|------:|------:|
| Quintile 1        | 2591 |  0.54 |  7.91 | 13.2  |  1.29 |
| Quintile 2        | 2597 |  1.24 |  4.12 | 12.73 |  0.71 |
| Quintile 3        | 2600 |  1.99 |  5.12 | 11.45 | -0.72 |
| Quintile 4        | 2597 |  2.99 |  5.12 | 10.91 | -1.49 |
| Quintile 5        | 2581 |  5.34 | 18.4  | 11.76 | -0.48 |
| Top 5\% each June |  652 | 10.28 | 35.89 |  8.41 | -3.78 |
| Yield $\geq$ 10\% |  353 | 13.55 | 48.73 | 16.75 | -2.21 |

## Special-dividend check

| group                   |     n |   cut |    n2 |   cut2 |
|:------------------------|------:|------:|------:|-------:|
| Highest quintile (Q5)   |  2581 | 18.4  |  2524 |  16.68 |
| Top 5\% each June       |   652 | 35.89 |   595 |  30.25 |
| Yield $\geq$ 10\%       |   353 | 48.73 |   296 |  39.86 |
| Q5, 2013 formation only |   175 | 39.43 |   169 |  37.28 |
| All companies           | 12966 |  8.12 | 12909 |   7.74 |

## Further checks on the prediction result

| check                       |    n |   cut |   gbm |   logit_nl |   absd |   yld |   top5 |
|:----------------------------|-----:|------:|------:|-----------:|-------:|------:|-------:|
| Main specification          | 9206 | 7.712 | 0.808 |      0.783 |  0.707 | 0.609 | 45.217 |
| Excluding yield $\geq$ 20\% | 9167 | 7.352 | 0.798 |      0.772 |  0.702 | 0.589 | 40.175 |
| Strict ticker link          | 9206 | 7.712 | 0.811 |      0.786 |  0.708 | 0.609 | 45.652 |
| Purged training             | 9206 | 7.712 | 0.803 |      0.768 |  0.706 | 0.609 | 43.913 |
