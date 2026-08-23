# RetailPulse Data Platform

RetailPulse is a local portfolio project for a problem I have seen repeatedly:
sales, marketing, support, and inventory data exist, but they cannot be trusted
or compared without somebody repairing a spreadsheet by hand. This repository
shows the smallest version of a platform I would build to change that.

It uses simulated operational, API, support, and CSV sources; idempotent bronze
ingestion; dbt silver/gold models; Airflow orchestration; and Metabase-ready
marts. Everything runs locally and requires no paid APIs or credentials.

## Architecture

```mermaid
flowchart LR
  S[Postgres OLTP / Mock API / CSV drops] --> E[Python extractors]
  E --> R[raw bronze]
  E --> Q[quarantine.records]
  R --> D[dbt staging silver]
  D --> G[dbt marts gold]
  G --> B[Metabase]
  A[Airflow: retries, logs, backfills] --> E
  A --> D
```

See [the detailed architecture](docs/architecture.md) and [design decisions](docs/design-decisions.md). The PostgreSQL schemas are deliberately clear: `oltp` (source), `raw` (bronze), `analytics` (silver and gold), `meta` (watermarks/contracts), and `quarantine`.

## Quick start

Prerequisites: Docker Compose and Python 3.11+ (only for the direct-run demo). No cloud account is needed.

```bash
cp .env.example .env
docker compose up -d --build
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql+psycopg2://retailpulse:retailpulse@localhost:5432/retailpulse
python -m sources.data_generator.seed
python scripts/run_pipeline.py
```

Open Airflow at `http://localhost:8080` (admin / admin), the mock API docs at `http://localhost:8000/docs`, and Metabase at `http://localhost:3000`. In Metabase, add the Postgres database using host `postgres`, user/password `retailpulse`, database `retailpulse`, then paste the ready-made cards from [questions.sql](bi/metabase/questions.sql). This yields Sales & Marketing, Inventory, Support, and Data Health views.

For an Airflow-driven run, enable and trigger `extract_sources`, then `transform_and_publish`. Both DAGs retry twice with exponential backoff; Airflow persists logs in a Compose volume. To configure a failure webhook, create an Airflow variable named `retailpulse_alert_webhook`.

## Demo and verification

The full walkthrough is in [demo-script.md](docs/demo-script.md). Key checks:

```bash
pytest -q
python scripts/run_pipeline.py             # run once
python scripts/run_pipeline.py             # replay: no duplicate raw/mart records
./scripts/backfill_example.sh              # example date-parameterised Airflow replay
```

Schema drift: `product_catalog_broken.csv` lacks `product_id`; the loader rejects it before a bronze write. Additive CSV fields are retained in bronze. API payloads are JSON-schema validated before writes. Row-level null and negative numeric values go to `quarantine.records`; blocking contract failures leave watermarks unchanged. The `quality.py` anomaly gate blocks publish if the newest order day falls below half its trailing seven-day average.

## Design decisions and trade-offs

- PostgreSQL is both local source and warehouse engine (separate schemas), minimizing laptop overhead while preserving the SQL/dbt patterns that transfer to cloud warehouses.
- The bronze uniqueness key is a SHA-256 hash of the source payload. It makes exact retried payloads idempotent; silver additionally deduplicates business keys by newest ingestion.
- CSVs are snapshot-style sources. Their file batch name is retained in bronze; replay safety is enforced by the payload key.
- Marketing spend and orders are comparable only at date/channel grain. There is no click-level attribution, and the included BI SQL does not claim one.
- dbt tests are the primary model quality gate. The cross-source volume check is implemented as a small, inspectable Python expectation rather than pulling in the heavier Great Expectations runtime.
- SCD columns are represented by stable surrogate keys in this MVP; full historical `valid_from`/`valid_to` snapshots are a documented next extension rather than hidden pseudo-SCD behavior.

For the reasoning behind these choices—and what I would do differently in a
production implementation—see [design-decisions.md](docs/design-decisions.md).

## Project map

- `sources/`: deterministic seed generator, FastAPI partner simulation, CSV drops
- `ingestion/`: watermarks, contracts, retrying extractors, raw loader, quarantine
- `dbt/`: staging models, marts, quality tests
- `orchestration/airflow/dags/`: source and transform DAGs
- `bi/metabase/`: dashboard-ready SQL
- `tests/`: unit and chaos tests

If you are reviewing this as a portfolio project, begin with the short
[portfolio walkthrough](docs/portfolio-walkthrough.md).

Nothing is deployed or published by this project. Everything runs locally.
