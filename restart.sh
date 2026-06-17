#!/bin/bash

# 1. Docker
docker compose up -d

# 2. ML consumer (фоновый процесс)
cd services/ml-consumer
python3 consumer.py &
CD_PID=$!
cd ../..

# 3. API
cd services/api
npm start
