# Dividend study: robustness checks

Same walk-forward scores as step 7 (train on years <= t-1, test 2017-2025). Model = gradient boosting, basic features.

## 1. Flag rule: if you flag the riskiest companies each June, how many really cut?

| rule                             |   flagged |   cut_rate |   base_rate |   lift |   share_of_all_cuts_caught |   worst_year_cut_rate |   best_year_cut_rate |
|:---------------------------------|----------:|-----------:|------------:|-------:|---------------------------:|----------------------:|---------------------:|
| gbm model, riskiest 5%           |       460 |      0.485 |       0.077 |  6.286 |                      0.314 |                 0.377 |                0.646 |
| gbm model, riskiest 10%          |       919 |      0.355 |       0.077 |  4.6   |                      0.459 |                 0.23  |                0.573 |
| highest yield only, riskiest 5%  |       460 |      0.322 |       0.077 |  4.172 |                      0.208 |                 0.189 |                0.625 |
| highest yield only, riskiest 10% |       919 |      0.248 |       0.077 |  3.217 |                      0.321 |                 0.143 |                0.573 |

`lift` = flagged cut rate / overall cut rate. `share_of_all_cuts_caught` = share of all cuts that fall inside the flagged group.

## 2. Calibration

|   decile |   n |   mean_predicted |   actual_cut_rate |
|---------:|----:|-----------------:|------------------:|
|        1 | 921 |            0.007 |             0.009 |
|        2 | 921 |            0.01  |             0.014 |
|        3 | 920 |            0.013 |             0.014 |
|        4 | 921 |            0.016 |             0.017 |
|        5 | 920 |            0.02  |             0.027 |
|        6 | 921 |            0.027 |             0.031 |
|        7 | 920 |            0.041 |             0.052 |
|        8 | 921 |            0.071 |             0.091 |
|        9 | 920 |            0.122 |             0.154 |
|       10 | 921 |            0.397 |             0.36  |

Brier score: model 0.0575 vs constant base-rate guess 0.0712 (lower is better).

## 3. Uncertainty

- AUC of the gbm: 95% interval 0.816-0.849 resampling companies, 0.800-0.870 resampling the 9 formation years.
- AUC gap, gbm minus yield-only rule: 0.223; 95% interval 0.193-0.257 (companies), 0.131-0.327 (years).
- Avoid-flagged-30% minus plain highest-yield quintile, mean excess return difference: **-0.53 pts/yr**. Primary interval, t-based on the 9 yearly differences (8 d.f.): [-3.06, +2.00], t = -0.48. Minimum detectable effect (80% power, 5% test) = 3.5 pts/yr. For reference, resampling companies within years (conditional on the 9 years, so too narrow): [-1.68, +0.60]. Yearly differences (pts): 2017: -0.8, 2018: +2.5, 2019: -0.4, 2020: -6.9, 2021: +0.9, 2022: -4.3, 2023: +0.0, 2024: +3.9, 2025: +0.2.
- Read: if the interval spans zero, the data cannot tell the avoidance strategy apart from doing nothing; effects smaller than the minimum detectable effect could not have been found.

## 4. Missing-label sensitivity (294 company-years have no cut label)

| assumption                   |   q5_cut_rate |   top5pct_cut_rate |   yield10_cut_rate |   gbm_auc |   yield_rule_auc |
|:-----------------------------|--------------:|-------------------:|-------------------:|----------:|-----------------:|
| drop missing (main analysis) |         0.184 |              0.359 |              0.487 |     0.834 |            0.609 |
| missing = no cut             |         0.18  |              0.35  |              0.474 |     0.832 |            0.609 |
| missing = cut (worst case)   |         0.204 |              0.375 |              0.501 |     0.777 |            0.589 |

## 5. Hindsight view inside the highest-yield quintile

| group                                            |    n |   mean_return_pct |   mean_excess_pts |   median_excess_pts |
|:-------------------------------------------------|-----:|------------------:|------------------:|--------------------:|
| all years: did not cut                           | 2104 |              9.8  |             -0.94 |               -2.17 |
| all years: cut >= 25%                            |  475 |             20.15 |              1.54 |               -2.14 |
| excluding June 2020 (COVID rebound): did not cut | 1990 |              6.68 |             -1.39 |               -2.28 |
| excluding June 2020 (COVID rebound): cut >= 25%  |  396 |              7.43 |             -2.99 |               -4.37 |

This conditions on the outcome, so it cannot be traded on and says nothing about whether cut risk was priced: even with perfectly priced risk, companies that turn out to cut would on average earn less, because the cut itself is news. Cutters look better over all years only because of June 2020: 79 cutters in that group rebounded by about +84% after the COVID crash. Without 2020 (an exclusion chosen after seeing the full-sample result), raw returns are similar (cutters 7.4% vs 6.7%) and cutters trail size peers by about 1.6 points more.