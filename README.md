# Detection Spam Messages

Diploma project: spam detection with **Kafka**, **two ML models** (Logistic Regression + Naive Bayes), **metrics comparison**, and a **web demo**.

**Team:** Nikita Bulava · Danel Khamit · Alina Khaibrahmanova

Detailed docs: [docs/README.md](docs/README.md) · Architecture: [docs/architecture.md](docs/architecture.md)

---

## Project goal

The goal of this project is to build a **spam detection system**
and compare two machine learning algorithms:
**Logistic Regression** and **Support Vector Machine (SVM)**.

Both models use **TF-IDF combined with additional text features**,
including message length, URLs, numbers, and selected keywords.

## How the system works

A user submits a message through the web interface.
The API sends it to **Apache Kafka**, and a Python consumer
classifies it using **both trained models**.

Results are stored in **PostgreSQL** and delivered to the browser
through **WebSocket**.

The web demo allows users to classify messages, compare model
predictions, view evaluation metrics, and review prediction history.

## Evaluation results

The project uses the **SMS Spam Collection** dataset.
The saved evaluation results include **4,457 training messages**
and **1,115 test messages**.

| Model | Accuracy | F1 score for Spam |
| --- | --- | --- |
| Logistic Regression | **98.12%** | **0.9258** |
| SVM | **99.01%** | **0.9622** |

**SVM achieved higher accuracy and spam-class F1 on this test split.**

These results describe performance on the evaluated dataset
and do not guarantee the same performance on other message sources.

Detailed metrics are available in
[models_comparison.json](ml/artifacts/models_comparison.json).

---

## Prerequisites

| Tool | Version |
|------|---------|
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | running |
| [Python](https://www.python.org/downloads/) | 3.11+ |
| [Node.js](https://nodejs.org/) | 18+ |

Clone the repo and open a terminal in the project root.

---

## Quick setup (first time)

You need **three terminals** after setup: infrastructure runs in Docker; ML consumer and API run locally.

### Step 0 — Dataset (`data/spam.csv`)

The model trains on [SMS Spam Collection](https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset). Place `spam.csv` in the `data/` folder (see [data/README.md](data/README.md)).

**Option A — Kaggle:** download the archive, extract `spam.csv` → `data/spam.csv`.

**Option B — UCI (PowerShell, no Kaggle account):**

```powershell
Invoke-WebRequest -Uri "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip" -OutFile "data/spam.zip" -UseBasicParsing
Expand-Archive -Path "data/spam.zip" -DestinationPath "data/uci_extract" -Force
python -c "import pandas as pd; from pathlib import Path; p=Path('data/uci_extract/SMSSpamCollection'); rows=[{'v1':l.split(chr(9))[0],'v2':l.split(chr(9),1)[1]} for l in p.read_text(encoding='utf-8').splitlines() if chr(9) in l]; pd.DataFrame(rows).to_csv('data/spam.csv', index=False); print(len(rows), 'rows')"
```

Check: `data/spam.csv` exists and is not empty.

### Step 1 — Infrastructure (Terminal 1)

```powershell
docker compose up -d
```

Wait ~30 seconds for Postgres and Kafka. Check: `docker compose ps` — all services **running**.

### Step 2 — Train models & web examples (same terminal, project root)

**Windows (PowerShell 5.x)** — use `;` between commands (not `&&`):

```powershell
cd ml; pip install -r requirements.txt; python train_model.py
cd ..; python scripts/build_web_examples.py
```

**macOS / Linux:**

```bash
cd ml
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python train_model.py
cd ..
python3 scripts/build_web_examples.py
```

Creates `ml/artifacts/spam_model_lr.pkl`, `spam_model_nb.pkl`, and `models_comparison.json`.

### Step 3 — ML consumer (Terminal 2, keep open)

From project root:

```powershell
cd services\ml-consumer; pip install -r requirements.txt; python consumer.py
```

```bash
cd services/ml-consumer
pip install -r requirements.txt   # or use a venv
python consumer.py
```

Expected: `Loaded models: logistic_regression, naive_bayes` and `ML consumer ready`.

### Step 4 — API (Terminal 3, keep open)

First time only:

```powershell
cd services\api
copy .env.example .env
npm install
npm start
```

```bash
cd services/api
cp .env.example .env
npm install
npm start
```

Expected: `API http://localhost:3000` and `WebSocket ws://localhost:8080`.

### Step 5 — Open the demo

**http://localhost:3000**

- Analyze a message (Kafka → both models → WebSocket result).
- **Model comparison** table loads from `GET /api/models`.

---

## Daily run (already set up)

If models are trained and `data/spam.csv` exists, only start services:

| Terminal | Command |
|----------|---------|
| 1 | `docker compose up -d` |
| 2 | `cd services\ml-consumer; python consumer.py` |
| 3 | `cd services\api; npm start` |

Retrain after dataset change: `cd ml; python train_model.py`

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `&&` is not valid (PowerShell) | Use `;` or run commands on separate lines |
| `Dataset not found` | Add `data/spam.csv` (Step 0) |
| `Model not found` | Run `python ml/train_model.py` |
| Kafka / DB connection error | Start Docker: `docker compose up -d`, wait 30s |
| No WebSocket result | Terminal 2 must run `consumer.py` |
| Examples not loading | `python scripts/build_web_examples.py`, restart API |
| Port 3000 in use | Change `PORT` in `services/api/.env` |

---

## Project layout

```
data/spam.csv              # dataset (local, gitignored)
ml/                        # training, artifacts, metrics JSON
services/api/              # REST + Kafka + WebSocket
services/ml-consumer/      # dual-model inference worker
web/                       # demo UI
docker-compose.yml         # Postgres, Kafka, Zookeeper
```
