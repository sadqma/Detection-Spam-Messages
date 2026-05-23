# Chapter 4 — Model evaluation (from training run)

Dataset: [Kaggle SMS Spam Collection](https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset) (`data/spam.csv`)

| Metric | Value |
|--------|-------|
| Accuracy | 97.22% |
| F1 (spam class) | 0.8848 |
| Ham precision | 0.97 |
| Ham recall | 1.00 |
| Spam precision | 0.99 |
| Spam recall | 0.80 |

Confusion matrix (test set, n=1115):

|  | Pred Ham | Pred Spam |
|--|----------|-----------|
| **Actual Ham** | 965 | 1 |
| **Actual Spam** | 30 | 119 |

Figure: `ml/artifacts/confusion_matrix.png`

Model pipeline: TF-IDF (5000 features, 1–2 grams) + Logistic Regression.
