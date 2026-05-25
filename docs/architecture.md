# System Architecture

## Components

| Component | Technology | Role |
|-----------|------------|------|
| Web UI | HTML, CSS, JavaScript, Chart.js | User demo and visualization |
| API Service | Node.js, Express, KafkaJS, ws, pg | REST gateway, Kafka bridge, WebSocket push |
| ML Consumer | Python, scikit-learn, kafka-python | Inference worker |
| Message Bus | Apache Kafka 7.5 | Async decoupling between API and ML |
| Database | PostgreSQL 15 | Prediction audit log |
| ML Models | TF-IDF + Logistic Regression; TF-IDF + Naive Bayes | Parallel inference, metrics in `models_comparison.json` |

## Kafka topics

- **spam-input** — API produces `{ requestId, text, domain, length, timestamp }`
- **spam-output** — ML consumer produces `{ requestId, result, confidence, primaryModel, models }`

## Data flow

1. User submits text in the web UI.
2. API stores a `pending` row in PostgreSQL (keyed by `request_id`).
3. API publishes to `spam-input`.
4. ML consumer loads both `.pkl` artifacts, predicts with each model, publishes combined result to `spam-output`.
5. API consumer updates the row to `done` (including `models_json`) and pushes result via WebSocket.
6. Static metrics for the diploma comparison table are served from `GET /api/models` (reads `ml/artifacts/models_comparison.json`).

## Design decisions

- **Kafka** separates synchronous HTTP from ML latency and allows scaling consumers.
- **request_id (UUID)** ensures correct DB updates under concurrent requests.
- **WebSocket** delivers results without polling after async pipeline completion.
