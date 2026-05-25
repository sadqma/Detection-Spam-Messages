# Chapter 4 — Model evaluation (dual models)

Dataset: [Kaggle SMS Spam Collection](https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset) (`data/spam.csv`)

Train/test split: 80/20, stratified, `random_state=42`.

## Model comparison

| Metric | Logistic Regression | Naive Bayes | Best |
|--------|---------------------|-------------|------|
| Accuracy | 97.76% | 97.58% | LR |
| Precision (spam) | 100% | 99.19% | LR |
| Recall (spam) | 83.22% | 82.55% | LR |
| F1 (spam) | 90.84% | 90.11% | LR |
| F1 (macro) | 94.78% | 94.37% | LR |

### Logistic Regression — confusion matrix (n=1115)

|  | Pred Ham | Pred Spam |
|--|----------|-----------|
| **Actual Ham** | 966 | 0 |
| **Actual Spam** | 25 | 124 |

Figure: `ml/artifacts/confusion_matrix_lr.png`

Pipeline: TF-IDF (5000 features, 1–2 grams, English stop words) + Logistic Regression.

### Naive Bayes — confusion matrix (n=1115)

|  | Pred Ham | Pred Spam |
|--|----------|-----------|
| **Actual Ham** | 965 | 1 |
| **Actual Spam** | 26 | 123 |

Figure: `ml/artifacts/confusion_matrix_nb.png`

Pipeline: TF-IDF (same vectorizer settings) + Multinomial Naive Bayes.

Full JSON: `ml/artifacts/models_comparison.json`
