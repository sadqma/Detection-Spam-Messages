# System Architecture

## Components

| Component | Technology | Role |
|-----------|------------|------|
| Web UI | HTML, CSS, JavaScript, Chart.js | User demo and visualization |
| API Service | Node.js, Express, KafkaJS, ws, pg | REST gateway, Kafka bridge, WebSocket push |
| ML Consumer | Python, scikit-learn, kafka-python | Inference worker |
| Message Bus | Apache Kafka 7.5 | Async decoupling between API and ML |
| Database | PostgreSQL 15 | Prediction audit log |
| ML Model | TF-IDF + Logistic Regression | Binary spam/ham classification |

## Kafka topics

- **spam-input** — API produces `{ requestId, text, domain, length, timestamp }`
- **spam-output** — ML consumer produces `{ requestId, result, confidence }`

## Data flow

1. User submits text in the web UI.
2. API stores a `pending` row in PostgreSQL (keyed by `request_id`).
3. API publishes to `spam-input`.
4. ML consumer loads `spam_model.pkl`, predicts, publishes to `spam-output`.
5. API consumer updates the row to `done` and pushes result via WebSocket.

## Design decisions

- **Kafka** separates synchronous HTTP from ML latency and allows scaling consumers.
- **request_id (UUID)** ensures correct DB updates under concurrent requests.
- **WebSocket** delivers results without polling after async pipeline completion.
