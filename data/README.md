# Dataset: SMS Spam Collection (Kaggle)

| Field | Value |
|-------|--------|
| **Source** | [Kaggle — uciml/sms-spam-collection-dataset](https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset) |
| **UCI** | https://archive.ics.uci.edu/dataset/228/sms+spam+collection |
| **File** | `data/spam.csv` |
| **Columns** | `v1` (ham/spam), `v2` (message text) |
| **Size** | ~5,574 messages |

**Citation:** Almeida, T.A., et al. — SMS Spam Collection (DOCENG'11).

## Download

1. Open the [Kaggle dataset page](https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset).
2. Click **Download** and extract `spam.csv` into this folder: `data/spam.csv`.

## Verify

```bash
head -3 data/spam.csv
```

## After download

```bash
cd ml && python train_model.py
python scripts/build_web_examples.py   # from project root
```

`spam.csv` is in `.gitignore` (not committed to git).
