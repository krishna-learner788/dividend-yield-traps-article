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
| gbm_basic            |       0.8336 |          0.8489 |         0.7684 |          0.4052 |              0.4866 |
| gbm_no_divgrowth     |       0.8076 |          0.8223 |         0.7612 |          0.372  |              0.4544 |
| rf_basic             |       0.8308 |          0.8472 |         0.7625 |          0.3854 |              0.4524 |
| gbm_with_past_return |       0.835  |          0.8487 |         0.7893 |          0.401  |              0.4783 |
| gbm_no_sector        |       0.8254 |          0.8385 |         0.7686 |          0.3868 |              0.4517 |
| logit_basic          |       0.7502 |          0.7758 |         0.6945 |          0.32   |              0.4019 |
| logit_no_sector      |       0.7284 |          0.759  |         0.663  |          0.2914 |              0.3696 |
| logit_nonlinear      |       0.7948 |          0.8027 |         0.7303 |          0.3543 |              0.4301 |
| yield_rule           |       0.6094 |          0.617  |         0.4593 |          0.2501 |              0.3244 |
| absdyld_rule         |       0.7075 |          0.6808 |         0.6407 |          0.2731 |              0.3686 |
| cut_last_year        |       0.5917 |          0.5898 |         0.5165 |          0.1365 |              0.2608 |
| gbm_sector_only      |       0.5394 |          0.5711 |         0.5039 |          0.0947 |              0.1514 |
| logit_sector_only    |       0.5405 |          0.5706 |         0.5039 |          0.0949 |              0.1514 |

## GBM hyperparameter sensitivity (pooled AUC)

|   Tree depth |   100 iterations |   200 iterations |   400 iterations |
|-------------:|-----------------:|-----------------:|-----------------:|
|            2 |            0.826 |            0.833 |            0.831 |
|            3 |            0.832 |            0.834 |            0.824 |
|            4 |            0.832 |            0.829 |            0.814 |

## Permutation importance

| feature                          |   auc_drop |   sd_across_years |
|:---------------------------------|-----------:|------------------:|
| Last year's dividend growth      |     0.0908 |            0.0491 |
| Prior-year yield and its change  |     0.0694 |            0.0342 |
| Yield level and within-year rank |     0.0484 |            0.0227 |
| Sector                           |     0.0166 |            0.0076 |
| Market value (log)               |     0.0041 |            0.0078 |

## Sub-period stability

| period             |    n |   cut_rate |   gbm_auc |   yield_auc |   top5_cut |
|:-------------------|-----:|-----------:|----------:|------------:|-----------:|
| 2017--2021         | 5135 |      8.958 |     0.832 |       0.591 |     46.693 |
| 2022--2025         | 4071 |      6.141 |     0.857 |       0.649 |     50.739 |
| All excluding 2020 | 8248 |      6.547 |     0.854 |       0.581 |     46.602 |
| All 2017--2025     | 9206 |      7.712 |     0.834 |       0.609 |     48.478 |

## AUC by segment

| segment                    |    n |   cut_rate |   gbm_auc |   yield_auc |
|:---------------------------|-----:|-----------:|----------:|------------:|
| Size: Small                | 3071 |     11.332 |     0.809 |       0.599 |
| Size: Mid                  | 3065 |      7.21  |     0.837 |       0.606 |
| Size: Large                | 3070 |      4.593 |     0.83  |       0.604 |
| Sector: Basic Materials    |  695 |      6.187 |     0.826 |       0.66  |
| Sector: Consumer Cyclical  | 1101 |     13.261 |     0.783 |       0.604 |
| Sector: Financial Services | 1953 |      4.557 |     0.832 |       0.73  |
| Sector: Industrials        | 1621 |      7.341 |     0.833 |       0.6   |
| Sector: Real Estate        | 1029 |      8.358 |     0.791 |       0.661 |
| Sector: Technology         |  685 |      7.007 |     0.875 |       0.647 |

## Cut rate by change in yield since last June

| dq                   |    n |    med |     dg |     mg |     up |     dn |   cut |
|:---------------------|-----:|-------:|-------:|-------:|-------:|-------:|------:|
| 1 (largest fall)     | 2186 |  -0.95 |   0.42 |  35.88 |   0.55 |  24.79 |  9.1  |
| 2                    | 2184 |  -0.19 |   6.13 |  21.9  |   0.64 |   2.11 |  1.92 |
| 3                    | 2187 |   0.03 |   7.7  |   5.28 |   3.57 |   1.14 |  3.43 |
| 4                    | 2186 |   0.34 |  10.35 |  -6.88 |  10.52 |   0.14 |  2.65 |
| 5 (largest rise)     | 2182 |   1.26 |  14.74 | -21.31 |  26.67 |   0.32 | 15.77 |
| No prior-year record | 2041 | nan    | nan    | nan    | nan    | nan    | 16.41 |

## Test-year summary

|   year |    n |   cuts |   gbm |   yld |   pers |   top5 |
|-------:|-----:|-------:|------:|------:|-------:|-------:|
|   2017 | 1001 |     51 | 0.836 | 0.542 |  0.596 | 38     |
|   2018 | 1053 |     46 | 0.866 | 0.612 |  0.61  | 37.736 |
|   2019 | 1044 |     51 | 0.895 | 0.676 |  0.559 | 55.769 |
|   2020 |  958 |    170 | 0.768 | 0.672 |  0.517 | 64.583 |
|   2021 | 1079 |    142 | 0.844 | 0.459 |  0.7   | 38.889 |
|   2022 | 1010 |     64 | 0.832 | 0.68  |  0.536 | 54     |
|   2023 | 1032 |     63 | 0.867 | 0.658 |  0.589 | 46.154 |
|   2024 | 1025 |     64 | 0.885 | 0.686 |  0.606 | 58.824 |
|   2025 | 1004 |     59 | 0.848 | 0.569 |  0.596 | 44     |

## Flag rule

| rule                     |   flagged |   cut_rate |   base_rate |   lift |   share_of_all_cuts_caught |   worst_year_cut_rate |   best_year_cut_rate |
|:-------------------------|----------:|-----------:|------------:|-------:|---------------------------:|----------------------:|---------------------:|
| Model, riskiest 5%       |       460 |      0.485 |       0.077 |  6.286 |                      0.314 |                 0.377 |                0.646 |
| Model, riskiest 10%      |       919 |      0.355 |       0.077 |  4.6   |                      0.459 |                 0.23  |                0.573 |
| Yield only, riskiest 5%  |       460 |      0.322 |       0.077 |  4.172 |                      0.208 |                 0.189 |                0.625 |
| Yield only, riskiest 10% |       919 |      0.248 |       0.077 |  3.217 |                      0.321 |                 0.143 |                0.573 |

## Hindsight view

| group                                            |    n |   mean_return_pct |   mean_excess_pts |   median_excess_pts |
|:-------------------------------------------------|-----:|------------------:|------------------:|--------------------:|
| All years: did not cut                           | 2104 |              9.8  |             -0.94 |               -2.17 |
| All years: cut >= 25%                            |  475 |             20.15 |              1.54 |               -2.14 |
| Excluding June 2020 (COVID rebound): did not cut | 1990 |              6.68 |             -1.39 |               -2.28 |
| Excluding June 2020 (COVID rebound): cut >= 25%  |  396 |              7.43 |             -2.99 |               -4.37 |

## Deciles by predicted cut probability

|   decile |   n |   pcut |   cut |   ret |   exc |   t_stat |
|---------:|----:|-------:|------:|------:|------:|---------:|
|        1 | 933 |   0.74 |  1.08 | 10.49 | -2.24 |    -0.67 |
|        2 | 939 |   1.07 |  1.84 | 12.1  | -0.42 |    -0.22 |
|        3 | 935 |   1.35 |  1.2  | 10.89 | -1.52 |    -0.71 |
|        4 | 936 |   1.67 |  1.64 | 11.5  | -0.83 |    -0.45 |
|        5 | 941 |   2.09 |  3.14 | 11.68 | -0.32 |    -0.24 |
|        6 | 935 |   2.77 |  2.93 | 13.66 |  1.49 |     0.75 |
|        7 | 939 |   4.24 |  5.51 | 12.06 | -0.44 |    -0.18 |
|        8 | 937 |   7.13 |  9.04 | 10.79 | -1.48 |    -0.84 |
|        9 | 939 |  12.6  | 15.09 | 10.02 | -2    |    -0.59 |
|       10 | 939 |  39.19 | 35.75 | 14.23 |  1.42 |     0.4  |

## Cross-sectional regressions

| sample                      | spec                                         | variable            |    coef |     se |      t |
|:----------------------------|:---------------------------------------------|:--------------------|--------:|-------:|-------:|
| All companies               | Predicted-risk rank                          | Predicted-risk rank |   0.987 |  6.051 |  0.163 |
| All companies               | Yield rank                                   | Yield rank          |  -3.47  |  5.528 | -0.628 |
| All companies               | Predicted-risk rank + yield rank + size rank | Predicted-risk rank |   3.298 |  6.902 |  0.478 |
| All companies               | Predicted-risk rank + yield rank + size rank | Yield rank          |  -5.251 |  4.865 | -1.079 |
| All companies               | Predicted-risk rank + yield rank + size rank | Size rank           |   2.814 |  3.069 |  0.917 |
| Highest-yield quintile only | Predicted-risk rank                          | Predicted-risk rank |   5.152 | 10.692 |  0.482 |
| Highest-yield quintile only | Yield rank                                   | Yield rank          | -12.364 | 15.075 | -0.82  |
| Highest-yield quintile only | Predicted-risk rank + yield rank + size rank | Predicted-risk rank |   9.624 | 12.954 |  0.743 |
| Highest-yield quintile only | Predicted-risk rank + yield rank + size rank | Yield rank          | -26.896 | 18.852 | -1.427 |
| Highest-yield quintile only | Predicted-risk rank + yield rank + size rank | Size rank           |   2.914 |  3.26  |  0.894 |

## Avoidance sensitivity

| frac   | weighting   |   plain |   kept |   diff |    lo |   hi | pos   |
|:-------|:------------|--------:|-------:|-------:|------:|-----:|:------|
| 10%    | Equal       |   -1.28 |  -1.69 |  -0.41 | -1.02 | 0.19 | 2/9   |
| 10%    | Value       |    0.21 |   0.09 |  -0.12 | -0.56 | 0.31 | 4/9   |
| 20%    | Equal       |   -1.28 |  -1.64 |  -0.36 | -1.94 | 1.21 | 4/9   |
| 20%    | Value       |    0.21 |   0.15 |  -0.06 | -1.34 | 1.22 | 6/9   |
| 30%    | Equal       |   -1.28 |  -1.81 |  -0.53 | -3.06 | 2    | 5/9   |
| 30%    | Value       |    0.21 |   0.47 |   0.26 | -1.06 | 1.57 | 7/9   |
| 40%    | Equal       |   -1.28 |  -1.97 |  -0.7  | -4.4  | 3.01 | 7/9   |
| 40%    | Value       |    0.21 |   0.34 |   0.13 | -1.58 | 1.84 | 5/9   |
| 50%    | Equal       |   -1.28 |  -2.52 |  -1.24 | -4.92 | 2.44 | 4/9   |
| 50%    | Value       |    0.21 |  -0.7  |  -0.91 | -3.64 | 1.81 | 4/9   |

## Sector-adjusted avoidance test

| weighting   | measure         |   plain |   kept |   diff |    lo |   hi |     t |
|:------------|:----------------|--------:|-------:|-------:|------:|-----:|------:|
| Equal       | Raw             |   -1.28 |  -1.81 |  -0.53 | -3.06 | 2    | -0.48 |
| Equal       | Sector-adjusted |    0.52 |   0.82 |   0.3  | -1.7  | 2.31 |  0.35 |
| Value       | Raw             |    0.21 |   0.47 |   0.26 | -1.06 | 1.57 |  0.45 |
| Value       | Sector-adjusted |    1.13 |   2    |   0.87 | -0.43 | 2.18 |  1.54 |

## Portfolios

| portfolio                             |   avg_names_per_year |   mean_return_pct |   mean_excess_pts |   std_excess_pts | years_beating_peers   |
|:--------------------------------------|---------------------:|------------------:|------------------:|-----------------:|:----------------------|
| All payers                            |              1041.44 |             12.19 |             -0.71 |             4.82 | 2/9                   |
| Lowest-yield quintile (Q1)            |               208.67 |             14.57 |              1.98 |             6.18 | 5/9                   |
| Highest-yield quintile (Q5)           |               208    |             11.83 |             -1.28 |            11.85 | 4/9                   |
| Q5 excluding yield >= 10%             |               179.33 |             12.06 |             -0.9  |            11.85 | 4/9                   |
| Q5 excluding model-flagged 30% (gbm)  |               145.11 |             11.21 |             -1.81 |            11.92 | 5/9                   |
| Q5 model-flagged 30% only (gbm)       |                62.89 |             13.25 |             -0.07 |            14.81 | 3/9                   |
| Q5 excluding those that cut last year |               197.11 |             12.19 |             -0.92 |            11.46 | 4/9                   |

## Flagged vs unflagged within Q5

| flagged                       |    n |   yld |   mv |    re |   cut |   exc |
|:------------------------------|-----:|------:|-----:|------:|------:|------:|
| Flagged (riskiest 30\% of Q5) |  566 |  7.64 | 3.02 | 31.45 | 38.77 | -0.16 |
| Not flagged                   | 1306 |  5.06 | 3.78 | 62.4  |  7.45 | -1.67 |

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

| group                   |     n |   cut |    n2 |   cut2 |    n3 |   cut3 |
|:------------------------|------:|------:|------:|-------:|------:|-------:|
| Highest quintile (Q5)   |  2581 | 18.4  |  2524 |  16.68 |  2390 |  14.52 |
| Top 5\% each June       |   652 | 35.89 |   595 |  30.25 |   545 |  26.61 |
| Yield $\geq$ 10\%       |   353 | 48.73 |   296 |  39.86 |   266 |  36.09 |
| Q5, 2013 formation only |   175 | 39.43 |   169 |  37.28 |   169 |  37.28 |
| All companies           | 12966 |  8.12 | 12909 |   7.74 | 12439 |   7.15 |

## Further checks on the prediction result

| check                  |    n |   cut |   gbm |   logit_nl |    absd |     yld |   top5 |
|:-----------------------|-----:|------:|------:|-----------:|--------:|--------:|-------:|
| Main specification     | 9206 | 7.712 | 0.834 |      0.795 |   0.707 |   0.609 | 48.478 |
| No special dividends   | 8847 | 6.759 | 0.811 |      0.764 |   0.676 |   0.562 | 38.235 |
| Strict ticker link     | 9206 | 7.712 | 0.836 |      0.796 |   0.708 |   0.609 | 48.913 |
| Training to year $t-2$ | 9206 | 7.712 | 0.829 |      0.782 |   0.706 |   0.609 | 49.13  |
| Inner-tuned settings   | 9206 | 7.712 | 0.829 |    nan     | nan     | nan     | 48.696 |
