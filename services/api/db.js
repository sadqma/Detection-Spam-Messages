const { Pool } = require('pg');

const pool = new Pool({
  host: process.env.POSTGRES_HOST || 'localhost',
  port: Number(process.env.POSTGRES_PORT) || 5432,
  user: process.env.POSTGRES_USER || 'postgres',
  password: process.env.POSTGRES_PASSWORD || 'postgres',
  database: process.env.POSTGRES_DB || 'spamdb',
});

async function initDB() {
  await pool.query(`
    CREATE TABLE IF NOT EXISTS predictions (
      id SERIAL PRIMARY KEY,
      request_id UUID NOT NULL UNIQUE,
      text TEXT NOT NULL,
      domain VARCHAR(255),
      length INTEGER NOT NULL,
      result VARCHAR(10),
      confidence REAL,
      models_json JSONB,
      status VARCHAR(20) NOT NULL DEFAULT 'pending',
      created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    )
  `);
  await pool.query(`
    ALTER TABLE predictions
    ADD COLUMN IF NOT EXISTS models_json JSONB
  `);
  await pool.query(`
    CREATE INDEX IF NOT EXISTS idx_predictions_created_at
    ON predictions (created_at DESC)
  `);
}

module.exports = { pool, initDB };
