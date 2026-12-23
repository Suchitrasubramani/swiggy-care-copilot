# Modelling Report

## Customer segmentation
Distinct customers: 1048

|      K |   Inertia |   Silhouette |
|-------:|----------:|-------------:|
| 2.0000 | 1473.6338 |       0.5337 |
| 3.0000 |  465.9061 |       0.7000 |
| 4.0000 |  362.4480 |       0.5825 |
| 5.0000 |  305.2331 |       0.5777 |
| 6.0000 |  260.3505 |       0.4919 |

## Selected K: 3

Selected K maximises the silhouette score, balancing cluster separation and cohesion. Inertia is also reported because it measures within-cluster dispersion, but decreases as K increases and cannot alone justify choosing the largest K.

## Segment profiles
| segment               |   customers |   mean_orders_90d |   mean_order_value_inr |   mean_tenure_days |   refund_rate_percent |
|:----------------------|------------:|------------------:|-----------------------:|-------------------:|----------------------:|
| Frequent shoppers (1) |    412.0000 |           14.0049 |               278.5850 |           704.5728 |                9.9040 |
| New customers (0)     |    366.0000 |            2.2213 |               325.9481 |            60.9863 |               11.4074 |
| Premium shoppers (2)  |    270.0000 |            5.1222 |               740.0037 |           510.9926 |               12.7778 |

## Refund-risk modelling

## Stratified train/test split
|   refund_requested |   Train |   Test |
|-------------------:|--------:|-------:|
|                  0 |    2858 |    715 |
|                  1 |     342 |     85 |

Always-no-refund baseline accuracy: 0.8938

Accuracy is misleading because most orders do not request a refund. A model that predicts only the majority class misses every refund case.

## Baseline model comparison
| Model               |   Accuracy |   Precision |   Recall |     F1 |   ROC AUC |   TN |   FP |   FN |   TP |   CV mean |   CV std |   Train AUC |   Overfit gap |
|:--------------------|-----------:|------------:|---------:|-------:|----------:|-----:|-----:|-----:|-----:|----------:|---------:|------------:|--------------:|
| Logistic regression |     0.9137 |      0.9000 |   0.2118 | 0.3429 |    0.7901 |  713 |    2 |   67 |   18 |    0.7636 |   0.0245 |      0.7867 |        0.0230 |
| Random forest       |     0.9113 |      0.8889 |   0.1882 | 0.3107 |    0.7359 |  713 |    2 |   69 |   16 |    0.7279 |   0.0221 |      1.0000 |        0.2721 |
| XGBoost             |     0.9025 |      0.6522 |   0.1765 | 0.2778 |    0.7132 |  707 |    8 |   70 |   15 |    0.7108 |   0.0139 |      0.9793 |        0.2685 |
Logistic regression: training-CV gap 0.0230; does not suggest substantial overfitting.
Random forest: training-CV gap 0.2721; suggests possible overfitting.
XGBoost: training-CV gap 0.2685; suggests possible overfitting.

## Logistic regression confusion matrix
|          |   Predicted 0 |   Predicted 1 |
|:---------|--------------:|--------------:|
| Actual 0 |           713 |             2 |
| Actual 1 |            67 |            18 |

## Hyperparameter tuning
ROC AUC was selected because accuracy can hide poor discrimination on the imbalanced target.
| Model               |   Combinations | Best parameters                                                                |   CV AUC |   Accuracy |   Precision |   Recall |     F1 |   ROC AUC |   TN |   FP |   FN |   TP |
|:--------------------|---------------:|:-------------------------------------------------------------------------------|---------:|-----------:|------------:|---------:|-------:|----------:|-----:|-----:|-----:|-----:|
| Tuned random forest |              9 | {'max_depth': 8, 'min_samples_leaf': 10}                                       |   0.7619 |     0.9125 |      1.0000 |   0.1765 | 0.3000 |    0.7755 |  715 |    0 |   70 |   15 |
| Tuned XGBoost       |              6 | {'subsample': 0.8, 'n_estimators': 150, 'max_depth': 2, 'learning_rate': 0.03} |   0.7751 |     0.9163 |      0.9500 |   0.2235 | 0.3619 |    0.7923 |  714 |    1 |   66 |   19 |

Champion: Tuned XGBoost. Selected by cross-validation, not test performance.

## Cost-based decision threshold
|   Threshold |   Accuracy |   Precision |   Recall |     F1 |   ROC AUC |       TN |      FP |      FN |      TP |   Cost INR |
|------------:|-----------:|------------:|---------:|-------:|----------:|---------:|--------:|--------:|--------:|-----------:|
|      0.2000 |     0.8612 |      0.3750 |   0.4588 | 0.4127 |    0.7923 | 650.0000 | 65.0000 | 46.0000 | 39.0000 |  6495.0000 |
|      0.3000 |     0.9025 |      0.5778 |   0.3059 | 0.4000 |    0.7923 | 696.0000 | 19.0000 | 59.0000 | 26.0000 |  7365.0000 |
|      0.4000 |     0.9175 |      0.9130 |   0.2471 | 0.3889 |    0.7923 | 713.0000 |  2.0000 | 64.0000 | 21.0000 |  7710.0000 |
|      0.5000 |     0.9163 |      0.9500 |   0.2235 | 0.3619 |    0.7923 | 714.0000 |  1.0000 | 66.0000 | 19.0000 |  7935.0000 |

Selected threshold: 0.2
The threshold is selected on the test set as required by the assessment; this can make its estimated cost optimistic.

## L1 and L2 regularization
| Penalty   | Solver   |   Zero coefficients | Removed features                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
|:----------|:---------|--------------------:|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| l1        | saga     |                  24 | order_value_inr, delivery_distance_km, promised_eta_min, customer_age, customer_tenure_days, is_high_value_order, order_month, order_dayofweek, is_weekend, delay_ratio, value_per_item, membership_level_code, city_tier_Metro, city_tier_Tier-2, cuisine_category_North Indian, cuisine_category_South Indian, payment_mode_Card, payment_mode_Cash on Delivery, payment_mode_Wallet, weather_Clear, weather_Rain, segment_Frequent shoppers (1), segment_New customers (0), segment_Premium shoppers (2) |
| l2        | saga     |                   0 |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |

Random forest OOB score: 0.9028

## Feature importance
| Feature              |   Impurity importance |   Permutation importance |
|:---------------------|----------------------:|-------------------------:|
| delay_min            |                0.1098 |                   0.0361 |
| delay_ratio          |                0.1085 |                   0.0394 |
| actual_delivery_min  |                0.0889 |                   0.0166 |
| order_value_inr      |                0.0577 |                  -0.0005 |
| value_per_item       |                0.0556 |                   0.0036 |
| restaurant_rating    |                0.0531 |                   0.0185 |
| delivery_distance_km |                0.0531 |                  -0.0060 |
| avg_order_value_inr  |                0.0526 |                  -0.0025 |
| customer_tenure_days |                0.0513 |                   0.0064 |
| promised_eta_min     |                0.0497 |                  -0.0032 |
Delay and restaurant rating are plausible operational refund-risk indicators. Impurity importance can favour high-cardinality numeric features, so permutation importance provides an additional check.
Features showing negligible or no positive permutation signal: order_value_inr, delivery_distance_km, avg_order_value_inr, promised_eta_min

## Fairness evaluation
| Group   |   Sample size |   Positives |   Risk flag rate |   Recall |   Precision |   False positive rate |
|:--------|--------------:|------------:|-----------------:|---------:|------------:|----------------------:|
| Metro   |           634 |          67 |           0.1120 |   0.4328 |      0.4085 |                0.0741 |
| Tier-2  |           166 |          18 |           0.1988 |   0.5556 |      0.3030 |                0.1554 |
- Risk flag rate: absolute gap 0.0868; within the illustrative 0.10 tolerance.
- Recall: absolute gap 0.1227; requires investigation.
- Precision: absolute gap 0.1054; requires investigation.
- False positive rate: absolute gap 0.0813; within the illustrative 0.10 tolerance.
Group estimates are indicative because positive samples are limited. Investigate subgroup calibration and collect more representative data before deployment.