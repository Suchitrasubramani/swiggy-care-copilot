# Exploratory Data Analysis

Analysis uses the raw orders, including duplicates.

## Five-number summary
|                      |   Minimum |       Q1 |   Median |       Q3 |   Maximum |
|:---------------------|----------:|---------:|---------:|---------:|----------:|
| order_value_inr      |   95.0000 | 244.7500 | 312.0000 | 430.0000 | 8874.0000 |
| delivery_distance_km |    0.4000 |   2.4000 |   3.7000 |   5.4000 |   14.0000 |
| actual_delivery_min  |   13.0000 |  39.0000 |  49.0000 |  59.0000 |  290.0000 |
| restaurant_rating    |    2.5000 |   3.7000 |   4.1000 |   4.4000 |    5.0000 |

## Skewness
|                      |   Skewness |
|:---------------------|-----------:|
| order_value_inr      |  12.342    |
| delivery_distance_km |   1.05935  |
| actual_delivery_min  |   2.62939  |
| restaurant_rating    |  -0.138545 |

order_value_inr is the most skewed because it has the highest absolute skewness (12.3420), indicating a longer right tail.

## IQR outlier analysis
| Column               |   Lower fence |   Upper fence |   Outliers |
|:---------------------|--------------:|--------------:|-----------:|
| order_value_inr      |      -33.1250 |      707.8750 |        421 |
| delivery_distance_km |       -2.1000 |        9.9000 |        106 |
| actual_delivery_min  |        9.0000 |       89.0000 |        108 |
| restaurant_rating    |        2.6500 |        5.4500 |         13 |

## Correlation with refund_requested
|                      |   Correlation |
|:---------------------|--------------:|
| refund_requested     |    1          |
| actual_delivery_min  |    0.334324   |
| restaurant_rating    |   -0.120365   |
| order_hour           |    0.0769163  |
| items_count          |    0.0511569  |
| orders_last_90d      |   -0.03367    |
| avg_order_value_inr  |    0.0333707  |
| delivery_distance_km |    0.0197072  |
| promised_eta_min     |    0.0170142  |
| customer_tenure_days |   -0.0153894  |
| customer_age         |   -0.00618309 |
| order_value_inr      |    0.00040502 |
The target's correlation with itself is shown for reference.

## Refund rate by city_tier
| city_tier   |    orders |   refunds |   refund_rate_percent |
|:------------|----------:|----------:|----------------------:|
| Metro       | 3242.0000 |  326.0000 |               10.0555 |
| Tier-2      |  838.0000 |  110.0000 |               13.1265 |

## Refund rate by payment_mode
| payment_mode     |    orders |   refunds |   refund_rate_percent |
|:-----------------|----------:|----------:|----------------------:|
| Card             |  758.0000 |   83.0000 |               10.9499 |
| Cash on Delivery |  696.0000 |   84.0000 |               12.0690 |
| UPI              | 2208.0000 |  221.0000 |               10.0091 |
| Wallet           |  418.0000 |   48.0000 |               11.4833 |

## Refund rate by weather
| weather   |    orders |   refunds |   refund_rate_percent |
|:----------|----------:|----------:|----------------------:|
| Clear     | 3299.0000 |  323.0000 |                9.7908 |
| Rain      |  781.0000 |  113.0000 |               14.4686 |