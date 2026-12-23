# Data Audit

## Versions used
- Python: 3.14.2
- NumPy: 2.5.5
- pandas: 3.1.2

## Dataset overview

| Metric | Value |
|---|---:|
| Rows | 4080 |
| Columns | 21 |
| Duplicates | 80 |
| Unique orders | 4000 |
| Unique customers | 1048 |

## Column types and missing values
|                      | Data type   |   Missing values |
|:---------------------|:------------|-----------------:|
| order_id             | str         |                0 |
| customer_id          | str         |                0 |
| order_date           | str         |                0 |
| order_hour           | int64       |                0 |
| city                 | str         |                0 |
| city_tier            | str         |                0 |
| cuisine_category     | str         |                0 |
| membership_level     | str         |                0 |
| payment_mode         | str         |                0 |
| weather              | str         |                0 |
| items_count          | int64       |                0 |
| order_value_inr      | int64       |                0 |
| delivery_distance_km | float64     |                0 |
| promised_eta_min     | int64       |                0 |
| actual_delivery_min  | int64       |                0 |
| restaurant_rating    | float64     |              169 |
| customer_age         | float64     |              195 |
| customer_tenure_days | int64       |                0 |
| orders_last_90d      | int64       |                0 |
| avg_order_value_inr  | int64       |                0 |
| refund_requested     | int64       |                0 |

## Descriptive statistics
|       |   order_hour |   items_count |   order_value_inr |   delivery_distance_km |   promised_eta_min |   actual_delivery_min |   restaurant_rating |   customer_age |   customer_tenure_days |   orders_last_90d |   avg_order_value_inr |   refund_requested |
|:------|-------------:|--------------:|------------------:|-----------------------:|-------------------:|----------------------:|--------------------:|---------------:|-----------------------:|------------------:|----------------------:|-------------------:|
| count |    4080.0000 |     4080.0000 |         4080.0000 |              4080.0000 |          4080.0000 |             4080.0000 |           3911.0000 |      3885.0000 |              4080.0000 |         4080.0000 |             4080.0000 |          4080.0000 |
| mean  |      17.2833 |        3.5892 |          397.3439 |                 4.1320 |            36.5123 |               50.9583 |              4.0840 |        40.7977 |               557.5735 |           10.9130 |              370.7203 |             0.1069 |
| std   |       3.7804 |        1.5836 |          370.3997 |                 2.3687 |             9.9172 |               18.8397 |              0.4919 |        13.8887 |               293.4215 |            5.7751 |              184.1743 |             0.3090 |
| min   |      10.0000 |        1.0000 |           95.0000 |                 0.4000 |            15.0000 |               13.0000 |              2.5000 |        18.0000 |                 3.0000 |            1.0000 |              156.0000 |             0.0000 |
| 25%   |      14.0000 |        2.0000 |          244.7500 |                 2.4000 |            29.0000 |               39.0000 |              3.7000 |        28.0000 |               417.7500 |            5.0000 |              262.0000 |             0.0000 |
| 50%   |      18.0000 |        3.0000 |          312.0000 |                 3.7000 |            35.0000 |               49.0000 |              4.1000 |        41.0000 |               588.0000 |           13.0000 |              298.5000 |             0.0000 |
| 75%   |      20.0000 |        5.0000 |          430.0000 |                 5.4000 |            42.0000 |               59.0000 |              4.4000 |        53.0000 |               755.0000 |           15.0000 |              355.0000 |             0.0000 |
| max   |      23.0000 |        9.0000 |         8874.0000 |                14.0000 |            80.0000 |              290.0000 |              5.0000 |        65.0000 |              1309.0000 |           22.0000 |              963.0000 |             1.0000 |

## Cleaning decisions

- Removed exact duplicate rows, keeping the first occurrence.
- Converted order_date using DD-MM-YYYY format.
- Filled missing ratings with the median to reduce sensitivity to extreme ratings.
- Filled missing ages with the median to reduce sensitivity to unusual ages.
- Flagged order-value outliers rather than deleting them because expensive orders may be valid and relevant to refund risk.

- Clean rows: 4000
- Missing values: 0
- Flagged outliers: 410
- Unique orders: 4000

## Feature engineering decisions

- Distance bands: Short (up to 3 km), Medium (above 3 to 7 km), Long (above 7 km).
- Membership encoding: Basic = 0, Silver = 1, Gold = 2.
- Alphabetical encoding would place Gold before Silver. This would misrepresent the actual membership hierarchy.
- Nominal categorical variables use one-hot encoding.
- Scaling is postponed until model training so the scaler can be fitted on training data only.
- Cleaning and segmentation statistics computed across all rows are a known simplification required by the assessment.
