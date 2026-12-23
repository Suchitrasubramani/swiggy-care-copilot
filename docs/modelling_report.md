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