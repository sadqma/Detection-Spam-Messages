# Artillery stress tests

Load and stress testing for the spam detection API using [Artillery](https://www.artillery.io/).

## Prerequisites

Full stack must be running:

```bash
docker compose up -d
# ML consumer + API (see docs/README.md)
```

## Install

```bash
cd load-test/artillery
npm install
```

## Run

| Command | Description |
|---------|-------------|
| `npm run stress` | Full stress profile (~3.5 min): warm-up → ramp → 50 req/s peak → cool-down |
| `npm run spike` | Short spike (~70 s): burst at 80 req/s |
| `npm run stress:report` | Stress run + HTML report (`report.html`) |

Custom target:

```bash
TARGET=http://localhost:3000 npm run stress
```

## Scenarios

**spam-stress.yml**

- 85% `POST /api/predict` — random ham/spam-like messages, expects `202`
- 10% `GET /api/health`
- 5% `GET /api/logs`

**spam-spike.yml**

- Sudden burst on `/api/predict` to observe Kafka/ML backlog behavior

## Interpreting results

- **http.response_time p95** — API acceptance latency (enqueue only; ML is async)
- **http.codes.202** — successful enqueues
- **vusers.failed** — failed expectations (non-202, timeouts)

For end-to-end latency (including ML), monitor ML consumer logs and Postgres `predictions.status`.

## Thesis (Chapter 6)

Document: phases, peak arrival rate, and error rate for the thesis.
