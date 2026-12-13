# Dividend study: robustness checks

Same walk-forward scores as step 7 (train on years <= t-1, test 2017-2025). Model = gradient boosting, basic features.

## 1. Flag rule: if you flag the riskiest companies each June, how many really cut?

| rule                             |   flagged |   cut_rate |   base_rate |   lift |   share_of_all_cuts_caught |   worst_year_cut_rate |   best_year_cut_rate |
|:---------------------------------|----------:|-----------:|------------:|-------:|---------------------------:|----------------------:|---------------------:|
| gbm model, riskiest 5%           |       460 |      0.452 |       0.077 |  5.863 |                      0.293 |                 0.321 |                0.646 |
| gbm model, riskiest 10%          |       919 |      0.336 |       0.077 |  4.36  |                      0.435 |                 0.219 |                0.531 |
| highest yield only, riskiest 5%  |       460 |      0.322 |       0.077 |  4.172 |                      0.208 |                 0.189 |                0.625 |
| highest yield only, riskiest 10% |       919 |      0.248 |       0.077 |  3.217 |                      0.321 |                 0.143 |                0.573 |

`lift` = flagged cut rate / overall cut rate. `share_of_all_cuts_caught` = share of all cuts that fall inside the flagged group.

## 2. Calibration

|   decile |   n |   mean_predicted |   actual_cut_rate |
|---------:|----:|-----------------:|------------------:|
|        1 | 921 |            0.009 |             0.012 |
|        2 | 921 |            0.014 |             0.02  |
|        3 | 920 |            0.018 |             0.017 |
|        4 | 921 |            0.022 |             0.021 |
|        5 | 920 |            0.026 |             0.036 |
|        6 | 921 |            0.032 |             0.039 |
|        7 | 920 |            0.044 |             0.052 |
|        8 | 921 |            0.07  |             0.101 |
|        9 | 920 |            0.114 |             0.124 |
|       10 | 921 |            0.377 |             0.35  |

Brier score: model 0.0594 vs constant base-rate guess 0.0712 (lower is better).

## 3. Uncertainty

- AUC of the gbm: 95% interval 0.789-0.825 resampling companies, 0.782-0.847 resampling the 9 formation years.
- AUC gap, gbm minus yield-only rule: 0.197; 95% interval 0.167-0.231 (companies), 0.118-0.286 (years).
- Avoid-flagged-30% minus plain highest-yield quintile, mean excess return difference: **-0.22 pts/yr**. Primary interval, t-based on the 9 yearly differences (8 d.f.): [-2.54, +2.09], t = -0.22. Minimum detectable effect (80% power, 5% test) = 3.2 pts/yr. For reference, resampling companies within years (conditional on the 9 years, so too narrow): [-1.30, +0.83]. Yearly differences (pts): 2017: -0.6, 2018: +3.7, 2019: +1.1, 2020: -4.3, 2021: -0.4, 2022: -4.7, 2023: -0.6, 2024: +4.0, 2025: -0.3.
- Read: if the interval spans zero, the data cannot tell the avoidance strategy apart from doing nothing; effects smaller than the minimum detectable effect could not have been found.

## 4. Missing-label sensitivity (294 company-years have no cut label)

| assumption                   |   q5_cut_rate |   top5pct_cut_rate |   yield10_cut_rate |   gbm_auc |   yield_rule_auc |
|:-----------------------------|--------------:|-------------------:|-------------------:|----------:|-----------------:|
| drop missing (main analysis) |         0.184 |              0.359 |              0.487 |     0.808 |            0.609 |
| missing = no cut             |         0.18  |              0.35  |              0.474 |     0.806 |            0.609 |
| missing = cut (worst case)   |         0.204 |              0.375 |              0.501 |     0.759 |            0.589 |

## 5. Hindsight view inside the highest-yield quintile

| group                                            |    n |   mean_return_pct |   mean_excess_pts |   median_excess_pts |
|:-------------------------------------------------|-----:|------------------:|------------------:|--------------------:|
| all years: did not cut                           | 2104 |              9.8  |             -0.94 |               -2.17 |
| all years: cut >= 25%                            |  475 |             20.15 |              1.54 |               -2.14 |
| excluding June 2020 (COVID rebound): did not cut | 1990 |              6.68 |             -1.39 |               -2.28 |
| excluding June 2020 (COVID rebound): cut >= 25%  |  396 |              7.43 |             -2.99 |               -4.37 |

This uses the outcome, so it cannot be traded on. Cutters look better over all years only because of June 2020: 79 cutters in that group rebounded by about +84% after the COVID crash. Without 2020, raw returns are similar (cutters 7.4% vs 6.7%) and cutters trail size peers by about 1.6 points more, a modest gap. That is consistent with, but does not prove, prices already reflecting cut risk.