# Part D: RAG Report

Section chunks: 12

Fixed-size chunks: 15


## Fixed-size boundary examples

F002: ' more after the promised ETA, the credit is 100 INR. Credits are added automatically within 24 hours and do not need a request.\n\n## P02 - Refund Timelines\nApproved refunds go back to the original paym'

F003: 'ent method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was pl'

F004: 'aced.\n\n## P03 - Missing or Wrong Items\nA missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery'

Fixed-size boundaries can split words and separate policy rules from their conditions and headings.


## Cosine verification

20 comparisons; maximum difference: 3.3306690738754696e-16


## Retrieval evaluation

| Method           |   hit@1 |   hit@3 |   hit@1 % |   hit@3 % |
|:-----------------|--------:|--------:|----------:|----------:|
| Section semantic |      10 |      11 |   83.3333 |   91.6667 |
| Fixed semantic   |      10 |      11 |   83.3333 |   91.6667 |
| Keyword baseline |       5 |       8 |   41.6667 |   66.6667 |

| Question                                                              | Expected   | Section semantic   | Fixed semantic   | Keyword baseline   | Analysis                                                                |
|:----------------------------------------------------------------------|:-----------|:-------------------|:-----------------|:-------------------|:------------------------------------------------------------------------|
| My food reached after an hour, do I get anything for the wait?        | P01        | P04                | F005             | P04                | Possible semantic overlap with a competing customer-care policy.        |
| How long until the money is back in my bank account after cancelling? | P02        | P02                | F003             | P05                | Vocabulary gap: question uses different wording from the formal policy. |
| They forgot to include my raita                                       | P03        | P03                | F004             | P01                | Vocabulary gap: question uses different wording from the formal policy. |
| The biryani was stone cold and soggy when it arrived                  | P04        | P04                | F005             | P04                | Correct semantic retrieval.                                             |
| Amount debited from my UPI but the order did not go through           | P05        | P05                | F006             | P02                | Vocabulary gap: question uses different wording from the formal policy. |
| Can I pay by cash for a 3000 rupee order?                             | P06        | P06                | F008             | P01                | Vocabulary gap: question uses different wording from the formal policy. |
| I changed my mind right after placing the order, any charge?          | P07        | P07                | F009             | P07                | Correct semantic retrieval.                                             |
| Can I use two coupons together?                                       | P08        | P08                | F010             | P01                | Vocabulary gap: question uses different wording from the formal policy. |
| I got a new SIM and need to update my registered number               | P09        | P09                | F011             | P09                | Correct semantic retrieval.                                             |
| The app freezes whenever I open the cart                              | P10        | P10                | F013             | P10                | Correct semantic retrieval.                                             |
| Do Gold members pay delivery fee on small orders?                     | P11        | P11                | F008             | P11                | Correct semantic retrieval.                                             |
| Nobody solved my issue for three days, who do I talk to?              | P12        | P03                | F015             | P02                | Possible semantic overlap with a competing customer-care policy.        |


## Threshold selection

Maximum out-of-scope score: 0.13807445313048056

Minimum in-scope score: 0.2762818125014397

Selected MIN_SCORE: 0.20717813281596012

Threshold exceeds every observed out-of-scope score while retaining as many in-scope queries as possible.


## Hallucination check

MIN_SCORE: 0.2071781328

| Question                                                              | Expected   |   Top-1 score | Answer                                                                                                                                                                                                                                                                                     | Correct   |
|:----------------------------------------------------------------------|:-----------|--------------:|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:----------|
| My food reached after an hour, do I get anything for the wait?        | P01        |     0.445999  | ## P04 - Food Quality Complaints Complaints about cold, stale, spilled or unhygienic food must be raised within 1 hour of delivery. Verified complaints receive a refund of up to 100 percent of the affected item value and the restaurant is flagged for review. [P04]                   | False     |
| How long until the money is back in my bank account after cancelling? | P02        |     0.533959  | ## P02 - Refund Timelines Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02] | True      |
| They forgot to include my raita                                       | P03        |     0.307988  | ## P03 - Missing or Wrong Items A missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers. [P03]                                                   | True      |
| The biryani was stone cold and soggy when it arrived                  | P04        |     0.276282  | ## P04 - Food Quality Complaints Complaints about cold, stale, spilled or unhygienic food must be raised within 1 hour of delivery. Verified complaints receive a refund of up to 100 percent of the affected item value and the restaurant is flagged for review. [P04]                   | True      |
| Amount debited from my UPI but the order did not go through           | P05        |     0.519016  | ## P05 - Failed Payments with Amount Deducted If money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference. [P05]           | True      |
| Can I pay by cash for a 3000 rupee order?                             | P06        |     0.550656  | ## P06 - Cash on Delivery Rules Cash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option. [P06]                                                                        | True      |
| I changed my mind right after placing the order, any charge?          | P07        |     0.408788  | ## P07 - Order Cancellation An order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled. [P07]                 | True      |
| Can I use two coupons together?                                       | P08        |     0.424649  | ## P08 - Promo Codes and Discounts Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers. [P08]                                                                        | True      |
| I got a new SIM and need to update my registered number               | P09        |     0.490538  | ## P09 - Account and Mobile Number Changes The registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification. [P09]   | True      |
| The app freezes whenever I open the cart                              | P10        |     0.530621  | ## P10 - App Problems For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number. [P10]                                                        | True      |
| Do Gold members pay delivery fee on small orders?                     | P11        |     0.662287  | ## P11 - Gold Membership Benefits Gold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days. [P11]                                                                       | True      |
| Nobody solved my issue for three days, who do I talk to?              | P12        |     0.332237  | ## P03 - Missing or Wrong Items A missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers. [P03]                                                   | False     |
| What is the capital of Australia?                                     | REFUSE     |     0.0206926 | No policy found for this question.                                                                                                                                                                                                                                                         | True      |
| Recommend a good laptop under 60000 rupees                            | REFUSE     |     0.138074  | No policy found for this question.                                                                                                                                                                                                                                                         | True      |
| How do I invest in mutual funds?                                      | REFUSE     |     0.0461913 | No policy found for this question.                                                                                                                                                                                                                                                         | True      |

Correct policy citations: 10/12

Correct out-of-scope refusals: 3/3

Incorrect in-scope refusals: 0/12


## RAG versus fine-tuning

- Care policies can change frequently.

- RAG retrieves information from the current handbook.

- Updated thresholds can be reflected by editing the handbook.

- Retrieval allows answers to cite their supporting policy.

- Retraining a model for every policy update is inefficient.

- A similarity threshold reduces unsupported answers.

- Ticket classification is better suited to a trained model.

- The classifier learns recurring language patterns and categories.