# Detection Spam Messages — Diploma Project

Event-driven spam classification using **Apache Kafka**, **two ML models** (TF-IDF + Logistic Regression and TF-IDF + Naive Bayes), **metrics comparison**, and a **web demo**.

**Team:** Nikita Bulava · Danel Khamit · Alina Khaibrahmanova

## Architecture

```
Browser → API (Express) → Kafka spam-input → ML Consumer → Kafka spam-output → API → WebSocket → Browser
                ↓
           PostgreSQL
```

## Prerequisites

- Docker Desktop
- Node.js 18+
- Python 3.11+

## Dataset

Download [SMS Spam Collection](https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset) → `data/spam.csv`.  
Details: [data/README.md](../data/README.md)

## Quick start

### 1. Infrastructure

```bash
docker compose up -d
```

Wait ~30s for Postgres and Kafka (topics are created automatically).

### 2. Train model & UI examples

```bash
cd ml
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python train_model.py   # trains both models + models_comparison.json
cd ..
python3 scripts/build_web_examples.py
```

### 3. ML consumer (keep running)

```bash
cd services/ml-consumer
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python consumer.py
```

### 4. API (keep running)

```bash
cd services/api
cp .env.example .env   # first time only
npm install
npm start
```

### 5. Demo

http://localhost:3000

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Service health |
| GET | `/api/models` | Test-set metrics for both trained models |
| POST | `/api/predict` | Enqueue classification (both models via Kafka) |
| GET | `/api/examples/:type` | Random example (`ham` or `spam`) |
| GET | `/api/logs` | Last 50 predictions |
| DELETE | `/api/logs/:requestId` | Delete one entry |
| DELETE | `/api/logs` | Clear all history |

WebSocket: `ws://localhost:8080` — send `{ "requestId": "<uuid>" }` before predict.

## Stress test (Artillery)

```bash
cd load-test/artillery
npm install
npm run stress
```

See [load-test/artillery/README.md](../load-test/artillery/README.md).

## Project structure

```
├── data/spam.csv              # Kaggle dataset (local, gitignored)
├── ml/                        # Training & model artifacts
├── services/api/              # REST, Kafka, WebSocket
├── services/ml-consumer/      # Python ML worker
├── web/                       # Demo UI
├── scripts/build_web_examples.py
├── load-test/artillery/       # Stress tests
├── docs/                      # Documentation
└── thesis/                    # Thesis outline (English)
```

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Kafka connection refused | Docker Desktop running? `docker compose ps` |
| Model not found | `python ml/train_model.py` |
| Examples error | `python3 scripts/build_web_examples.py` + restart API |
| WebSocket no result | ML consumer must be running |
| Delete buttons missing | Restart API after update (`npm start`) |
