# Part E: Care Agent Report


## Agent routing rules

| Condition | Action |

|---|---|

| Empty message | Polite refusal; no tools |

| Malformed order ID | Polite refusal; no tools |

| Well-formed unknown order | Get order details once; refuse |

| Valid order ID | Get details and calculate compensation |

| Lateness or compensation follow-up | Recall order ID from key facts |

| Explicit refund-risk request with order ID | Predict refund risk |

| Policy question without order ID | Search policy |

| Request for remembered name or order | Use key facts |

| Request for earlier question | Vector-memory recall |

| Greeting | Respond using remembered name |


## Scripted 12-turn session


### Turn 1

User: Hi, I am Aarav from Pune.

Answer: Hello Aarav! How can I help you? [MEMORY]

Tools: []

Buffer tokens: 14

Older turns dropped: False

Memory component: key facts

Recalled turns:

[]

Tool trace:

[]


### Turn 2

User: My order ORD000266 was very late.

Answer: Order ORD000266 had a delay of 104 minutes. The applicable wallet compensation is INR 100. [P01]

Tools: ['get_order_details', 'check_delay_compensation']

Buffer tokens: 36

Older turns dropped: False

Memory component: None

Recalled turns:

[
  {
    "turn": 1,
    "text": "Hi, I am Aarav from Pune.",
    "score": 0.15235065127685665
  }
]

Tool trace:

[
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
]


### Turn 3

User: Will I get any compensation for it?

Answer: Order ORD000266 had a delay of 104 minutes. The applicable wallet compensation is INR 100. [P01]

Tools: ['get_order_details', 'check_delay_compensation']

Buffer tokens: 59

Older turns dropped: False

Memory component: key facts: remembered order

Recalled turns:

[
  {
    "turn": 2,
    "text": "My order ORD000266 was very late.",
    "score": 0.11316130013668874
  },
  {
    "turn": 1,
    "text": "Hi, I am Aarav from Pune.",
    "score": 0.04513585868246355
  }
]

Tool trace:

[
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
]


### Turn 4

User: Also what is the refund timeline for UPI?

Answer: ## P02 - Refund Timelines Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02]

Tools: ['search_policy']

Buffer tokens: 117

Older turns dropped: False

Memory component: None

Recalled turns:

[
  {
    "turn": 2,
    "text": "My order ORD000266 was very late.",
    "score": 0.27069685259562587
  },
  {
    "turn": 3,
    "text": "Will I get any compensation for it?",
    "score": 0.21778804351129832
  }
]

Tool trace:

[
  {
    "thought": "Retrieve policy for category refund_status.",
    "action": "search_policy",
    "action_input": "Also what is the refund timeline for UPI?",
    "observation": {
      "results": [
        {
          "chunk_id": "P02",
          "policy_id": "P02",
          "text": "## P02 - Refund Timelines\nApproved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed.",
          "start": 329,
          "end": 607,
          "score": 0.5638975974265045
        },
        {
          "chunk_id": "P12",
          "policy_id": "P12",
          "text": "## P12 - Escalation\nA ticket that stays unresolved for 48 hours is escalated to a senior care executive, who must respond within 24 hours. Orders flagged as high refund risk are reviewed by a human before any automatic rejection.",
          "start": 2746,
          "end": 2976,
          "score": 0.3720737142894544
        },
        {
          "chunk_id": "P05",
          "policy_id": "P05",
          "text": "## P05 - Failed Payments with Amount Deducted\nIf money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference.",
          "start": 1095,
          "end": 1363,
          "score": 0.34256530769240173
        }
      ]
    }
  }
]


### Turn 5

User: Can I use two promo codes next time?

Answer: ## P08 - Promo Codes and Discounts Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers. [P08]

Tools: ['search_policy']

Buffer tokens: 145

Older turns dropped: True

Memory component: None

Recalled turns:

[
  {
    "turn": 2,
    "text": "My order ORD000266 was very late.",
    "score": 0.23985997390211203
  },
  {
    "turn": 3,
    "text": "Will I get any compensation for it?",
    "score": 0.1532621703994032
  }
]

Tool trace:

[
  {
    "thought": "Retrieve policy for category app_or_account.",
    "action": "search_policy",
    "action_input": "Can I use two promo codes next time?",
    "observation": {
      "results": [
        {
          "chunk_id": "P08",
          "policy_id": "P08",
          "text": "## P08 - Promo Codes and Discounts\nOnly one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers.",
          "start": 1832,
          "end": 2039,
          "score": 0.64156667516057
        },
        {
          "chunk_id": "P06",
          "policy_id": "P06",
          "text": "## P06 - Cash on Delivery Rules\nCash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option.",
          "start": 1363,
          "end": 1570,
          "score": 0.2859126247544875
        },
        {
          "chunk_id": "P09",
          "policy_id": "P09",
          "text": "## P09 - Account and Mobile Number Changes\nThe registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification.",
          "start": 2039,
          "end": 2315,
          "score": 0.2817064405936337
        }
      ]
    }
  }
]


### Turn 6

User: How do I change my registered mobile number?

Answer: ## P09 - Account and Mobile Number Changes The registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification. [P09]

Tools: ['search_policy']

Buffer tokens: 150

Older turns dropped: True

Memory component: None

Recalled turns:

[
  {
    "turn": 5,
    "text": "Can I use two promo codes next time?",
    "score": 0.22029800612752373
  },
  {
    "turn": 2,
    "text": "My order ORD000266 was very late.",
    "score": 0.13472767679629535
  }
]

Tool trace:

[
  {
    "thought": "Retrieve policy for category app_or_account.",
    "action": "search_policy",
    "action_input": "How do I change my registered mobile number?",
    "observation": {
      "results": [
        {
          "chunk_id": "P09",
          "policy_id": "P09",
          "text": "## P09 - Account and Mobile Number Changes\nThe registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification.",
          "start": 2039,
          "end": 2315,
          "score": 0.6367609459949146
        },
        {
          "chunk_id": "P08",
          "policy_id": "P08",
          "text": "## P08 - Promo Codes and Discounts\nOnly one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers.",
          "start": 1832,
          "end": 2039,
          "score": 0.10508742959030226
        },
        {
          "chunk_id": "P10",
          "policy_id": "P10",
          "text": "## P10 - App Problems\nFor crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number.",
          "start": 2315,
          "end": 2538,
          "score": 0.09504420046593362
        }
      ]
    }
  }
]


### Turn 7

User: Do Gold members get free delivery?

Answer: ## P11 - Gold Membership Benefits Gold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days. [P11]

Tools: ['search_policy']

Buffer tokens: 136

Older turns dropped: True

Memory component: None

Recalled turns:

[
  {
    "turn": 2,
    "text": "My order ORD000266 was very late.",
    "score": 0.1921192094705411
  },
  {
    "turn": 3,
    "text": "Will I get any compensation for it?",
    "score": 0.18787281138221387
  }
]

Tool trace:

[
  {
    "thought": "Retrieve policy for category late_delivery.",
    "action": "search_policy",
    "action_input": "Do Gold members get free delivery?",
    "observation": {
      "results": [
        {
          "chunk_id": "P11",
          "policy_id": "P11",
          "text": "## P11 - Gold Membership Benefits\nGold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days.",
          "start": 2538,
          "end": 2746,
          "score": 0.7699940607581441
        },
        {
          "chunk_id": "P06",
          "policy_id": "P06",
          "text": "## P06 - Cash on Delivery Rules\nCash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option.",
          "start": 1363,
          "end": 1570,
          "score": 0.45067580895954434
        },
        {
          "chunk_id": "P01",
          "policy_id": "P01",
          "text": "## P01 - Late Delivery Compensation\nWhen an order arrives 30 minutes or more after the promised ETA, the customer receives a 50 INR wallet credit. When it arrives 60 minutes or more after the promised ETA, the credit is 100 INR. Credits are added automatically within 24 hours and do not need a request.",
          "start": 24,
          "end": 329,
          "score": 0.30812808631567695
        }
      ]
    }
  }
]


### Turn 8

User: The app freezes on the cart page.

Answer: ## P10 - App Problems For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number. [P10]

Tools: ['search_policy']

Buffer tokens: 140

Older turns dropped: True

Memory component: None

Recalled turns:

[
  {
    "turn": 2,
    "text": "My order ORD000266 was very late.",
    "score": 0.1881715080572189
  },
  {
    "turn": 7,
    "text": "Do Gold members get free delivery?",
    "score": 0.12960521209505083
  }
]

Tool trace:

[
  {
    "thought": "Retrieve policy for category app_or_account.",
    "action": "search_policy",
    "action_input": "The app freezes on the cart page.",
    "observation": {
      "results": [
        {
          "chunk_id": "P10",
          "policy_id": "P10",
          "text": "## P10 - App Problems\nFor crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number.",
          "start": 2315,
          "end": 2538,
          "score": 0.5539033151869893
        },
        {
          "chunk_id": "P07",
          "policy_id": "P07",
          "text": "## P07 - Order Cancellation\nAn order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled.",
          "start": 1570,
          "end": 1832,
          "score": 0.15758167660694178
        },
        {
          "chunk_id": "P06",
          "policy_id": "P06",
          "text": "## P06 - Cash on Delivery Rules\nCash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option.",
          "start": 1363,
          "end": 1570,
          "score": 0.1484112857321433
        }
      ]
    }
  }
]


### Turn 9

User: What is the cancellation fee after the restaurant accepts?

Answer: ## P07 - Order Cancellation An order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled. [P07]

Tools: ['search_policy']

Buffer tokens: 147

Older turns dropped: True

Memory component: None

Recalled turns:

[
  {
    "turn": 4,
    "text": "Also what is the refund timeline for UPI?",
    "score": 0.3241252750271829
  },
  {
    "turn": 7,
    "text": "Do Gold members get free delivery?",
    "score": 0.3065082598231848
  }
]

Tool trace:

[
  {
    "thought": "Retrieve policy for category refund_status.",
    "action": "search_policy",
    "action_input": "What is the cancellation fee after the restaurant accepts?",
    "observation": {
      "results": [
        {
          "chunk_id": "P07",
          "policy_id": "P07",
          "text": "## P07 - Order Cancellation\nAn order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled.",
          "start": 1570,
          "end": 1832,
          "score": 0.7850709470654735
        },
        {
          "chunk_id": "P05",
          "policy_id": "P05",
          "text": "## P05 - Failed Payments with Amount Deducted\nIf money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference.",
          "start": 1095,
          "end": 1363,
          "score": 0.370156511799892
        },
        {
          "chunk_id": "P04",
          "policy_id": "P04",
          "text": "## P04 - Food Quality Complaints\nComplaints about cold, stale, spilled or unhygienic food must be raised within 1 hour of delivery. Verified complaints receive a refund of up to 100 percent of the affected item value and the restaurant is flagged for review.",
          "start": 835,
          "end": 1095,
          "score": 0.3611246698471514
        }
      ]
    }
  }
]


### Turn 10

User: Is Cash on Delivery allowed for a 2500 rupee order?

Answer: ## P06 - Cash on Delivery Rules Cash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option. [P06]

Tools: ['search_policy']

Buffer tokens: 144

Older turns dropped: True

Memory component: None

Recalled turns:

[
  {
    "turn": 7,
    "text": "Do Gold members get free delivery?",
    "score": 0.41997214837392427
  },
  {
    "turn": 9,
    "text": "What is the cancellation fee after the restaurant accepts?",
    "score": 0.23025025642775435
  }
]

Tool trace:

[
  {
    "thought": "Retrieve policy for category payment_failure.",
    "action": "search_policy",
    "action_input": "Is Cash on Delivery allowed for a 2500 rupee order?",
    "observation": {
      "results": [
        {
          "chunk_id": "P06",
          "policy_id": "P06",
          "text": "## P06 - Cash on Delivery Rules\nCash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option.",
          "start": 1363,
          "end": 1570,
          "score": 0.7241320039587121
        },
        {
          "chunk_id": "P08",
          "policy_id": "P08",
          "text": "## P08 - Promo Codes and Discounts\nOnly one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers.",
          "start": 1832,
          "end": 2039,
          "score": 0.32459866345174
        },
        {
          "chunk_id": "P11",
          "policy_id": "P11",
          "text": "## P11 - Gold Membership Benefits\nGold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days.",
          "start": 2538,
          "end": 2746,
          "score": 0.25801117776064775
        }
      ]
    }
  }
]


### Turn 11

User: Remind me which order I complained about and what is my name?

Answer: Your name is Aarav. Your order was ORD000266. Your city is Pune. [MEMORY]

Tools: []

Buffer tokens: 130

Older turns dropped: True

Memory component: key facts

Recalled turns:

[
  {
    "turn": 2,
    "text": "My order ORD000266 was very late.",
    "score": 0.49215734993602217
  },
  {
    "turn": 3,
    "text": "Will I get any compensation for it?",
    "score": 0.18800046242157895
  }
]

Tool trace:

[]


### Turn 12

User: What did I ask earlier about changing my number?

Answer: In turn 6, you asked: How do I change my registered mobile number? [MEMORY]

Tools: []

Buffer tokens: 144

Older turns dropped: True

Memory component: vector memory

Recalled turns:

[
  {
    "turn": 6,
    "text": "How do I change my registered mobile number?",
    "score": 0.5552093018481533
  },
  {
    "turn": 11,
    "text": "Remind me which order I complained about and what is my name?",
    "score": 0.30589903143550173
  }
]

Tool trace:

[]


## Memory acceptance checks

- Turn 3 remembered order and compensation: True

- Turn 11 remembers name and order: True

- Older turns dropped by turn 11: True

- Turn 12 recalled turn 6: True

- Buffer stays within 150 tokens: True


## Scenario evaluation

|   Scenario | Message                                         | Tools                                       |   Actual delay |   Actual INR | Answer                                                                                                                                                                                                                                                                                     | Passed   |
|-----------:|:------------------------------------------------|:--------------------------------------------|---------------:|-------------:|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:---------|
|          1 | ORD000266 was delivered so late, what do I get? | get_order_details, check_delay_compensation |            104 |          100 | Order ORD000266 had a delay of 104 minutes. The applicable wallet compensation is INR 100. [P01]                                                                                                                                                                                           | True     |
|          2 | Order ORD000047 arrived late                    | get_order_details, check_delay_compensation |             58 |           50 | Order ORD000047 had a delay of 58 minutes. The applicable wallet compensation is INR 50. [P01]                                                                                                                                                                                             | True     |
|          3 | ORD000009 reached after a long wait             | get_order_details, check_delay_compensation |             30 |           50 | Order ORD000009 had a delay of 30 minutes. The applicable wallet compensation is INR 50. [P01]                                                                                                                                                                                             | True     |
|          4 | ORD000001 was a bit late                        | get_order_details, check_delay_compensation |             29 |            0 | Order ORD000001 had a delay of 29 minutes. The applicable wallet compensation is INR 0. [P01]                                                                                                                                                                                              | True     |
|          5 | ORD000002 was fine, just checking the status    | get_order_details, check_delay_compensation |              8 |            0 | Order ORD000002 had a delay of 8 minutes. The applicable wallet compensation is INR 0. [P01]                                                                                                                                                                                               | True     |
|          6 | ORD999999 never reached me                      | get_order_details                           |            nan |          nan | Sorry, order ORD999999 was not found. Please check the order ID.                                                                                                                                                                                                                           | True     |
|          7 | Where is ORD00026?                              |                                             |            nan |          nan | Sorry, please provide a valid order ID with ORD followed by six digits.                                                                                                                                                                                                                    | True     |
|          8 | How long does a card refund take?               | search_policy                               |            nan |          nan | ## P02 - Refund Timelines Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02] | True     |

Scenarios passed: 8/8


## Invalid-input validation

Input: '   '

Answer: Sorry, please enter a non-empty message.

Trace: []

Input: 'Where is ORD00026?'

Answer: Sorry, please provide a valid order ID with ORD followed by six digits.

Trace: []

Input: 'ORD999999 never reached me'

Answer: Sorry, order ORD999999 was not found. Please check the order ID.

Trace: [{'thought': 'Validate that the referenced order exists.', 'action': 'get_order_details', 'action_input': 'ORD999999', 'observation': {'error': 'Order not found.'}}]


## Single agent versus multiple agents

- A single agent simplifies routing and debugging.

- The four tools are small and have predictable interfaces.

- One shared memory avoids inconsistent conversation facts.

- Multiple agents would add communication and coordination costs.

- At higher scale, a Triage Agent could classify incoming tickets.

- An Order Agent could handle order lookup and risk assessment.

- A Policy Agent could retrieve suitable policy evidence.

- An Answer Agent could combine the validated results and citations.