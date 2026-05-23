# Detection Spam Messages

Diploma project: spam detection with **Kafka**, **ML**, and a **web demo**.

**Team:** Nikita Bulava · Danel Khamit · Alina Khaibrahmanova

Full instructions: [docs/README.md](docs/README.md)

## Quick start

```bash
# 1. Put spam.csv in data/ (see data/README.md — Kaggle download)
docker compose up -d

# 2. Train model + UI examples
cd ml && python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && python train_model.py
cd .. && python3 scripts/build_web_examples.py

# 3. ML consumer (terminal 2)
cd services/ml-consumer && python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && python consumer.py

# 4. API (terminal 3)
cd services/api && npm install && npm start
```

Open http://localhost:3000
