# Part F: API Log


## Server startup command

```bash

python -m uvicorn app:app --host 127.0.0.1 --port 8000 > /tmp/swiggy_api.log 2>&1 &

```


## Health check

{
  "status": "healthy",
  "model_version": "v2"
}


## API request and response logs


### POST /predict-risk

HTTP status: 200

Response time: 189.368 ms


Request:

```json

{
  "order_id": "ORD001627",
  "customer_id": "C0878",
  "order_date": "2026-03-16",
  "order_hour": 22,
  "city": "Mumbai",
  "city_tier": "Metro",
  "cuisine_category": "Biryani",
  "membership_level": "Silver",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 4,
  "order_value_inr": 864,
  "delivery_distance_km": 3.0,
  "promised_eta_min": 33,
  "actual_delivery_min": 57,
  "restaurant_rating": 3.4,
  "customer_age": 29.0,
  "customer_tenure_days": 654,
  "orders_last_90d": 4,
  "avg_order_value_inr": 766,
  "is_high_value_order": true
}

```


Response:

```json

{
  "risk_probability": 0.24410668015480042,
  "threshold": 0.2,
  "flag": true
}

```


### POST /predict-risk

HTTP status: 200

Response time: 24.562 ms


Request:

```json

{
  "order_id": "ORD001259",
  "customer_id": "C0788",
  "order_date": "2026-06-17",
  "order_hour": 14,
  "city": "Jaipur",
  "city_tier": "Tier-2",
  "cuisine_category": "North Indian",
  "membership_level": "Gold",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 4,
  "order_value_inr": 276,
  "delivery_distance_km": 6.5,
  "promised_eta_min": 44,
  "actual_delivery_min": 55,
  "restaurant_rating": 4.1,
  "customer_age": 21.0,
  "customer_tenure_days": 633,
  "orders_last_90d": 21,
  "avg_order_value_inr": 337,
  "is_high_value_order": false
}

```


Response:

```json

{
  "risk_probability": 0.041976846754550934,
  "threshold": 0.2,
  "flag": false
}

```


### POST /predict-risk

HTTP status: 422

Response time: 3.185 ms


Request:

```json

{
  "order_id": "BAD"
}

```


Response:

```json

{
  "detail": [
    {
      "type": "string_pattern_mismatch",
      "loc": [
        "body",
        "order_id"
      ],
      "msg": "String should match pattern '^ORD\\d{6}$'",
      "input": "BAD",
      "ctx": {
        "pattern": "^ORD\\d{6}$"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_id"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "order_date"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "order_hour"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "city"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "city_tier"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "cuisine_category"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "membership_level"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "payment_mode"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "weather"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "items_count"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "order_value_inr"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "delivery_distance_km"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "promised_eta_min"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "actual_delivery_min"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "restaurant_rating"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_age"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_tenure_days"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "orders_last_90d"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "avg_order_value_inr"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "is_high_value_order"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "BAD"
      }
    }
  ]
}

```


### POST /triage

HTTP status: 200

Response time: 5437.432 ms


Request:

```json

{
  "text": "My food arrived very late"
}

```


Response:

```json

{
  "category": "late_delivery",
  "confidence": 0.5451787114143372
}

```


### POST /triage

HTTP status: 200

Response time: 18.356 ms


Request:

```json

{
  "text": "My refund is not credited"
}

```


Response:

```json

{
  "category": "refund_status",
  "confidence": 0.9546681642532349
}

```


### POST /triage

HTTP status: 422

Response time: 2.054 ms


Request:

```json

{
  "text": ""
}

```


Response:

```json

{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "text"
      ],
      "msg": "String should have at least 1 character",
      "input": "",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}

```


### POST /ask

HTTP status: 200

Response time: 36.573 ms


Request:

```json

{
  "message": "My order ORD000266 was very late.",
  "session_id": "demo"
}

```


Response:

```json

{
  "answer": "Order ORD000266 had a delay of 104 minutes. The applicable wallet compensation is INR 100. [P01]",
  "trace": [
    {
      "thought": "Validate that the referenced order exists.",
      "action": "get_order_details",
      "action_input": "ORD000266",
      "observation": {
        "order_id": "ORD000266",
        "city": "Bengaluru",
        "payment_mode": "UPI",
        "promised_eta_min": 30,
        "actual_delivery_min": 134,
        "delay_min": 104,
        "order_value_inr": 406.0,
        "membership_level": "Gold"
      }
    },
    {
      "thought": "Apply the P01 delay thresholds.",
      "action": "check_delay_compensation",
      "action_input": "ORD000266",
      "observation": {
        "order_id": "ORD000266",
        "delay_min": 104,
        "compensation_inr": 100,
        "policy_id": "P01"
      }
    }
  ],
  "perception": {
    "message": "My order ORD000266 was very late.",
    "order_id": "ORD000266",
    "category": "late_delivery",
    "confidence": 0.7185741066932678
  },
  "buffer_tokens": 22,
  "older_turns_dropped": false,
  "recalled": [],
  "memory_source": null
}

```


### POST /ask

HTTP status: 200

Response time: 50.895 ms


Request:

```json

{
  "message": "Will I get compensation?",
  "session_id": "demo"
}

```


Response:

```json

{
  "answer": "Order ORD000266 had a delay of 104 minutes. The applicable wallet compensation is INR 100. [P01]",
  "trace": [
    {
      "thought": "Validate that the referenced order exists.",
      "action": "get_order_details",
      "action_input": "ORD000266",
      "observation": {
        "order_id": "ORD000266",
        "city": "Bengaluru",
        "payment_mode": "UPI",
        "promised_eta_min": 30,
        "actual_delivery_min": 134,
        "delay_min": 104,
        "order_value_inr": 406.0,
        "membership_level": "Gold"
      }
    },
    {
      "thought": "Apply the P01 delay thresholds.",
      "action": "check_delay_compensation",
      "action_input": "ORD000266",
      "observation": {
        "order_id": "ORD000266",
        "delay_min": 104,
        "compensation_inr": 100,
        "policy_id": "P01"
      }
    }
  ],
  "perception": {
    "message": "Will I get compensation?",
    "order_id": null,
    "category": "refund_status",
    "confidence": 0.507256031036377
  },
  "buffer_tokens": 42,
  "older_turns_dropped": false,
  "recalled": [
    {
      "turn": 1,
      "text": "My order ORD000266 was very late.",
      "score": 0.06402986956529225
    }
  ],
  "memory_source": "key facts: remembered order"
}

```


### POST /ask

HTTP status: 422

Response time: 7.593 ms


Request:

```json

{
  "message": " ",
  "session_id": "demo"
}

```


Response:

```json

{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "message"
      ],
      "msg": "String should have at least 1 character",
      "input": " ",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}

```


## Batch versus real-time performance

| Mode      |   Orders |   Total ms |   Per-order ms |
|:----------|---------:|-----------:|---------------:|
| Real-time |      100 |  1483.88   |     14.8388    |
| Batch     |     4000 |    59.8088 |      0.0149522 |


Real-time prediction supports live customer chats.

Single-order prediction provides immediate risk feedback.

Batch prediction supports nightly proactive order review.

Batch execution reduces repeated processing overhead.

Flagged orders should be reviewed by customer-care staff.


## Prediction consistency

20 random orders: maximum difference = 0.0

Passed: True