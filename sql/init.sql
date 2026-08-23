CREATE DATABASE airflow;
CREATE DATABASE metabase;
\connect retailpulse
CREATE SCHEMA IF NOT EXISTS oltp;
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS meta;
CREATE SCHEMA IF NOT EXISTS quarantine;
CREATE SCHEMA IF NOT EXISTS analytics;
CREATE TABLE IF NOT EXISTS meta.extraction_watermarks (
  source_name text PRIMARY KEY, last_watermark timestamptz, last_run_at timestamptz,
  status text NOT NULL DEFAULT 'never', updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS meta.source_schemas (
  source_name text PRIMARY KEY, columns jsonb NOT NULL, updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS quarantine.records (
  quarantine_id bigserial PRIMARY KEY, source_name text NOT NULL, reason_code text NOT NULL,
  payload jsonb NOT NULL, source_batch_id text, quarantined_at timestamptz NOT NULL DEFAULT now()
);
