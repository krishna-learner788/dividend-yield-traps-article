# Dividend study: robustness checks

Same walk-forward scores as step 7 (train on years <= t-1, test 2017-2025). Model = gradient boosting, basic features.

## 1. Flag rule: if you flag the riskiest companies each June, how many really cut?

| rule                             |   flagged |   cut_rate |   base_rate |   lift |   share_of_all_cuts_caught |   worst_year_cut_rate |   best_year_cut_rate |
|:---------------------------------|----------:|-----------:|------------:|-------:|---------------------------:|----------------------:|---------------------:|
| gbm model, riskiest 5%           |       460 |      0.457 |       0.077 |  5.919 |                      0.296 |                 0.321 |                0.646 |
| gbm model, riskiest 10%          |       919 |      0.334 |       0.077 |  4.331 |                      0.432 |                 0.219 |                0.531 |
| highest yield only, riskiest 5%  |       460 |      0.322 |       0.077 |  4.172 |                      0.208 |                 0.189 |                0.625 |
| highest yield only, riskiest 10% |       919 |      0.248 |       0.077 |  3.217 |                      0.321 |                 0.143 |                0.573 |

`lift` = flagged cut rate / overall cut rate. `share_of_all_cuts_caught` = share of all cuts that fall inside the flagged group.

## 2. Calibration

|   decile |   n |   mean_predicted |   actual_cut_rate |
|---------:|----:|-----------------:|------------------:|
|        1 | 921 |            0.01  |             0.013 |
|        2 | 921 |            0.014 |             0.02  |
|        3 | 920 |            0.018 |             0.017 |
|        4 | 921 |            0.022 |             0.016 |
|        5 | 920 |            0.026 |             0.041 |
|        6 | 921 |            0.032 |             0.038 |
|        7 | 920 |            0.044 |             0.053 |
|        8 | 921 |            0.069 |             0.102 |
|        9 | 920 |            0.114 |             0.124 |
|       10 | 921 |            0.376 |             0.346 |

Brier score: model 0.0595 vs constant base-rate guess 0.0712 (lower is better).

## 3. Uncertainty

- AUC gap, gbm minus yield-only rule: 95% bootstrap interval [0.169, 0.226], median 0.197 (resampling companies).
- Avoid-flagged-30% minus plain highest-yield quintile, mean excess return difference: **-0.25 pts/yr**. 95% interval resampling companies within years: [-1.36, +0.88]; resampling the 9 years: [-2.20, +1.61]. Yearly differences (pts): 2017: -0.6, 2018: +3.7, 2019: +1.1, 2020: -4.3, 2021: -0.4, 2022: -4.7, 2023: -0.6, 2024: +3.8, 2025: -0.3.
- Read: if the interval spans zero, the data cannot tell the avoidance strategy apart from doing nothing.

## 4. Missing-label sensitivity (294 company-years have no cut label)

| assumption                   |   q5_cut_rate |   top5pct_cut_rate |   yield10_cut_rate |   gbm_auc |   yield_rule_auc |
|:-----------------------------|--------------:|-------------------:|-------------------:|----------:|-----------------:|
| drop missing (main analysis) |         0.184 |              0.359 |              0.487 |     0.807 |            0.609 |
| missing = no cut             |         0.18  |              0.35  |              0.474 |     0.805 |            0.609 |
| missing = cut (worst case)   |         0.204 |              0.375 |              0.501 |     0.758 |            0.589 |

## 5. Hindsight view inside the highest-yield quintile

| group                                            |    n |   mean_return_pct |   mean_excess_pts |   median_excess_pts |
|:-------------------------------------------------|-----:|------------------:|------------------:|--------------------:|
| all years: did not cut                           | 2104 |              9.8  |             -0.94 |               -2.17 |
| all years: cut >= 25%                            |  475 |             20.15 |              1.54 |               -2.14 |
| excluding June 2020 (COVID rebound): did not cut | 1990 |              6.68 |             -1.39 |               -2.28 |
| excluding June 2020 (COVID rebound): cut >= 25%  |  396 |              7.43 |             -2.99 |               -4.37 |

This uses the outcome, so it cannot be traded on. Cutters look better over all years only because of June 2020: 79 cutters in that group rebounded by about +84% after the COVID crash. Without 2020, raw returns are similar (cutters 7.4% vs 6.7%) and cutters trail size peers by about 1.6 points more, a modest gap. That is consistent with, but does not prove, prices already reflecting cut risk.