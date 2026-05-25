const fs = require('fs');
const path = require('path');
const express = require('express');
const { WebSocketServer } = require('ws');
const { Kafka } = require('kafkajs');
const { v4: uuidv4 } = require('uuid');
const { pool, initDB } = require('./db');
const { getRandomExample, getPool } = require('./datasetExamples');

require('dotenv').config();

const PORT = Number(process.env.PORT) || 3000;
const WS_PORT = Number(process.env.WS_PORT) || 8080;
const KAFKA_BROKER = process.env.KAFKA_BROKER || 'localhost:9092';
const INPUT_TOPIC = process.env.KAFKA_INPUT_TOPIC || 'spam-input';
const OUTPUT_TOPIC = process.env.KAFKA_OUTPUT_TOPIC || 'spam-output';
const COMPARISON_PATH = path.join(
  __dirname,
  '../../ml/artifacts/models_comparison.json'
);

const app = express();
app.use(express.json());

const kafka = new Kafka({ brokers: [KAFKA_BROKER] });
const producer = kafka.producer();
const consumer = kafka.consumer({ groupId: 'api-result-group' });

const clients = new Map();

const wss = new WebSocketServer({ port: WS_PORT });
wss.on('connection', (ws) => {
  ws.on('message', (raw) => {
    try {
      const { requestId } = JSON.parse(raw.toString());
      if (requestId) clients.set(requestId, ws);
    } catch {
      ws.send(JSON.stringify({ error: 'Invalid message' }));
    }
  });
  ws.on('close', () => {
    for (const [id, socket] of clients.entries()) {
      if (socket === ws) clients.delete(id);
    }
  });
});

app.get('/api/health', async (_req, res) => {
  let dbOk = false;
  let kafkaOk = false;

  try {
    await pool.query('SELECT 1');
    dbOk = true;
  } catch {
    dbOk = false;
  }

  try {
    const admin = kafka.admin();
    await admin.connect();
    await admin.listTopics();
    await admin.disconnect();
    kafkaOk = true;
  } catch {
    kafkaOk = false;
  }

  const ok = dbOk && kafkaOk;
  res.status(ok ? 200 : 503).json({
    status: ok ? 'ok' : 'degraded',
    database: dbOk,
    kafka: kafkaOk,
  });
});

app.post('/api/predict', async (req, res) => {
  const { text, domain } = req.body;
  const requestId = req.body.requestId || uuidv4();

  if (!text || typeof text !== 'string' || !text.trim()) {
    return res.status(400).json({ error: 'text is required' });
  }

  const length = text.length;

  await pool.query(
    `INSERT INTO predictions (request_id, text, domain, length, status)
     VALUES ($1, $2, $3, $4, 'pending')
     ON CONFLICT (request_id) DO NOTHING`,
    [requestId, text, domain || null, length]
  );

  await producer.send({
    topic: INPUT_TOPIC,
    messages: [
      {
        value: JSON.stringify({
          requestId,
          text,
          domain: domain || null,
          length,
          timestamp: new Date().toISOString(),
        }),
      },
    ],
  });

  res.status(202).json({ status: 'processing', requestId });
});

app.get('/api/models', (_req, res) => {
  try {
    if (!fs.existsSync(COMPARISON_PATH)) {
      return res.status(404).json({
        error: 'Model metrics not found. Run: python ml/train_model.py',
      });
    }
    const data = JSON.parse(fs.readFileSync(COMPARISON_PATH, 'utf-8'));
    res.json(data);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

app.get('/api/examples/:type', (req, res) => {
  const type = req.params.type?.toLowerCase();
  if (type !== 'ham' && type !== 'spam') {
    return res.status(400).json({ error: 'type must be ham or spam' });
  }
  try {
    res.json(getRandomExample(type));
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

app.get('/api/logs', async (_req, res) => {
  const { rows } = await pool.query(
    `SELECT request_id, text, domain, length, result, confidence, models_json, status, created_at
     FROM predictions
     ORDER BY created_at DESC
     LIMIT 50`
  );
  res.json(rows);
});

app.delete('/api/logs', async (_req, res) => {
  const result = await pool.query('DELETE FROM predictions');
  res.json({ deleted: result.rowCount });
});

app.delete('/api/logs/:requestId', async (req, res) => {
  const { requestId } = req.params;
  const result = await pool.query(
    'DELETE FROM predictions WHERE request_id = $1::uuid',
    [requestId]
  );
  if (result.rowCount === 0) {
    return res.status(404).json({ error: 'not found' });
  }
  res.json({ deleted: requestId });
});

app.use(express.static(path.join(__dirname, '../../web')));

async function startResultConsumer() {
  await consumer.connect();
  await consumer.subscribe({ topic: OUTPUT_TOPIC, fromBeginning: false });

  await consumer.run({
    eachMessage: async ({ message }) => {
      const payload = JSON.parse(message.value.toString());
      const { requestId, result, confidence, models, primaryModel } = payload;

      await pool.query(
        `UPDATE predictions
         SET result = $1, confidence = $2, models_json = $3, status = 'done'
         WHERE request_id = $4`,
        [
          result,
          confidence ?? null,
          models ? JSON.stringify(models) : null,
          requestId,
        ]
      );

      const ws = clients.get(requestId);
      if (ws && ws.readyState === 1) {
        ws.send(
          JSON.stringify({
            requestId,
            result,
            confidence,
            models,
            primaryModel,
          })
        );
        clients.delete(requestId);
      }
    },
  });
}

async function start() {
  await initDB();
  try {
    getRandomExample('ham');
    const pool = getPool();
    console.log(`Dataset examples loaded (${pool.source}: ${pool.ham.length} ham, ${pool.spam.length} spam)`);
  } catch (err) {
    console.warn('Examples from CSV unavailable:', err.message);
  }
  await producer.connect();
  await startResultConsumer();

  app.listen(PORT, () => {
    console.log(`API http://localhost:${PORT}`);
    console.log(`WebSocket ws://localhost:${WS_PORT}`);
    console.log('Examples: GET /api/examples/ham | /api/examples/spam');
  });
}

start().catch((err) => {
  console.error('Failed to start API:', err);
  process.exit(1);
});
