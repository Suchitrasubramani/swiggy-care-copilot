# Part C: Ticket Classification


## Text cleaning examples

| Original                                                                              | Cleaned                                                                           | Preprocessed                                       |
|:--------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------|:---------------------------------------------------|
| I was promised a refund but nothing has come back to my account, very disappointed!!! | i was promised a refund but nothing has come back to my account very disappointed | promis refund come account disappoint              |
| GOT PANEER INSTEAD OF CHICKEN, WRONG ITEM DELIVERED, THIS IS URGENT                   | got paneer instead of chicken wrong item delivered this is urgent                 | got paneer instead chicken wrong item deliv urgent |
| CARD WAS CHARGED AND THE APP SAYS PAYMENT PENDING, THIS IS URGENT                     | card was charged and the app says payment pending this is urgent                  | card charg app say payment pend urgent             |
| incomplete order delivered, the raita is absent https://help.example.com/t/6474       | incomplete order delivered the raita is absent                                    | incomplet order deliv raita absent                 |
| order delayed by almost an hour, nobody is updating me, thanks                        | order delayed by almost an hour nobody is updating me thanks                      | order delay hour updat thank                       |


## Stemming versus lemmatization

Porter stemming was chosen to reduce vocabulary variation and group related complaint words.

| Word        | Stem    | Noun lemma   |
|:------------|:--------|:-------------|
| already     | alreadi | already      |
| application | applic  | application  |
| arrive      | arriv   | arrive       |


## Bag of Words and TF-IDF

- Bag of Words: vocabulary=170, shape=(900, 170), zeros=96.1255%

- TF-IDF: vocabulary=170, shape=(900, 170), zeros=96.1255%


## Manual TF-IDF calculation

Ticket: I was promised a refund but nothing has come back to my account, very disappointed!!!

- TF = 1/5

- IDF = ln(900/129)

- TF-IDF = 0.38851647

| Term       |   Manual TF-IDF |
|:-----------|----------------:|
| come       |        0.716704 |
| promis     |        0.562682 |
| account    |        0.522548 |
| disappoint |        0.507943 |
| refund     |        0.388516 |


## Class balance

| category              |   Count |
|:----------------------|--------:|
| refund_status         |     150 |
| wrong_or_missing_item |     150 |
| payment_failure       |     150 |
| late_delivery         |     150 |
| app_or_account        |     150 |
| food_quality          |     150 |


## Classifier 1: Logistic regression

|                       |   precision |   recall |   f1-score |    support |
|:----------------------|------------:|---------:|-----------:|-----------:|
| app_or_account        |    0.933333 | 0.933333 |   0.933333 |  30        |
| food_quality          |    1        | 0.966667 |   0.983051 |  30        |
| late_delivery         |    0.935484 | 0.966667 |   0.95082  |  30        |
| payment_failure       |    0.9375   | 1        |   0.967742 |  30        |
| refund_status         |    0.964286 | 0.9      |   0.931034 |  30        |
| wrong_or_missing_item |    0.966667 | 0.966667 |   0.966667 |  30        |
| accuracy              |    0.955556 | 0.955556 |   0.955556 |   0.955556 |
| macro avg             |    0.956212 | 0.955556 |   0.955441 | 180        |
| weighted avg          |    0.956212 | 0.955556 |   0.955441 | 180        |


Macro-F1: 0.95544116


## Confusion matrix

|                       |   app_or_account |   food_quality |   late_delivery |   payment_failure |   refund_status |   wrong_or_missing_item |
|:----------------------|-----------------:|---------------:|----------------:|------------------:|----------------:|------------------------:|
| app_or_account        |               28 |              0 |               1 |                 1 |               0 |                       0 |
| food_quality          |                0 |             29 |               0 |                 0 |               1 |                       0 |
| late_delivery         |                1 |              0 |              29 |                 0 |               0 |                       0 |
| payment_failure       |                0 |              0 |               0 |                30 |               0 |                       0 |
| refund_status         |                1 |              0 |               0 |                 1 |              27 |                       1 |
| wrong_or_missing_item |                0 |              0 |               1 |                 0 |               0 |                      29 |


## Classifier 2: PyTorch MLP

Embedding model: all-MiniLM-L6-v2 (384 dimensions).

Architecture: 384 → 128 → ReLU → Dropout → 6.

Dropout 0.2 reduces reliance on individual neurons.

Adam learning rate: 0.001.

Cross-entropy loss uses raw logits and integer labels.

Seed: 42. Training epochs: 100.


## Training loss

|   Epoch |     Loss |
|--------:|---------:|
|       1 | 1.79256  |
|      10 | 1.69054  |
|      20 | 1.52109  |
|      30 | 1.29794  |
|      40 | 1.03774  |
|      50 | 0.780133 |
|      60 | 0.569942 |
|      70 | 0.417452 |
|      80 | 0.323778 |
|      90 | 0.258821 |
|     100 | 0.204958 |


## MLP test metrics

|                       |   precision |   recall |   f1-score |    support |
|:----------------------|------------:|---------:|-----------:|-----------:|
| app_or_account        |    0.909091 | 1        |   0.952381 |  30        |
| food_quality          |    1        | 0.933333 |   0.965517 |  30        |
| late_delivery         |    0.965517 | 0.933333 |   0.949153 |  30        |
| payment_failure       |    1        | 1        |   1        |  30        |
| refund_status         |    0.933333 | 0.933333 |   0.933333 |  30        |
| wrong_or_missing_item |    0.966667 | 0.966667 |   0.966667 |  30        |
| accuracy              |    0.961111 | 0.961111 |   0.961111 |   0.961111 |
| macro avg             |    0.962435 | 0.961111 |   0.961175 | 180        |
| weighted avg          |    0.962435 | 0.961111 |   0.961175 | 180        |


## MLP confusion matrix

|                       |   app_or_account |   food_quality |   late_delivery |   payment_failure |   refund_status |   wrong_or_missing_item |
|:----------------------|-----------------:|---------------:|----------------:|------------------:|----------------:|------------------------:|
| app_or_account        |               30 |              0 |               0 |                 0 |               0 |                       0 |
| food_quality          |                1 |             28 |               0 |                 0 |               1 |                       0 |
| late_delivery         |                1 |              0 |              28 |                 0 |               1 |                       0 |
| payment_failure       |                0 |              0 |               0 |                30 |               0 |                       0 |
| refund_status         |                1 |              0 |               0 |                 0 |              28 |                       1 |
| wrong_or_missing_item |                0 |              0 |               1 |                 0 |               0 |                      29 |


Training macro-F1: 0.961164

Test macro-F1: 0.961175

Loss changed from 1.792561 to 0.204958.

Train-test F1 gap: -0.000011. There is no large observed F1 gap, although synthetic template overlap limits this conclusion.


## Classifier comparison

| Category              |   TF-IDF F1 |   MLP F1 |
|:----------------------|------------:|---------:|
| app_or_account        |    0.933333 | 0.952381 |
| food_quality          |    0.983051 | 0.965517 |
| late_delivery         |    0.95082  | 0.949153 |
| payment_failure       |    0.967742 | 1        |
| refund_status         |    0.931034 | 0.933333 |
| wrong_or_missing_item |    0.966667 | 0.966667 |
| Macro-F1              |    0.955441 | 0.961175 |


Chosen routing classifier: mlp.

Selection uses test macro-F1 and the required late-delivery routing check; an independent test set would be needed for an unbiased final estimate.


## Misclassification analysis

| Classifier   | Ticket                                                                                                                                                       | True                  | Predicted             | Likely cause                                       |
|:-------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------|:----------------------|:----------------------|:---------------------------------------------------|
| MLP          | food quality was terrible, soggy and undercooked, also unable to update my delivery address in the application, kindly resolve                               | food_quality          | app_or_account        | A secondary complaint may distract the classifier. |
| MLP          | My order is very late, it was supposed to arrive 54 minutes ago, also where is my refund!!! https://help.example.com/t/4665                                  | late_delivery         | refund_status         | A secondary complaint may distract the classifier. |
| MLP          | Cancelled my order last week and the money has not returned, also they packed the wrong item and forgot the extra side, this is urgent!!!                    | refund_status         | wrong_or_missing_item | A secondary complaint may distract the classifier. |
| MLP          | cancelled my order last week and the money has not returned, also the app crashes every time I open the cart, thanks order #ORD000755 @support #worstservice | refund_status         | app_or_account        | A secondary complaint may distract the classifier. |
| MLP          | MY COLD COFFEE WAS NOT IN THE PACKAGE AT ALL, ALSO THE DELIVERY PARTNER IS TAKING FOREVER AND THE TRACKER IS STUCK order #ORD000288 @support #worstservice   | wrong_or_missing_item | late_delivery         | A secondary complaint may distract the classifier. |