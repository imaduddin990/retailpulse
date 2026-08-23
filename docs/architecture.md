# Architecture

```mermaid
flowchart LR
  OLTP[(OLTP PostgreSQL)] --> I[Python incremental extractors]
  API[Mock FastAPI marketing + support] --> I
  CSV[Catalog + inventory CSV drops] --> I
  I --> B[(raw / bronze)]
  B --> Q[Schema + row quality checks]
  Q -->|bad rows| R[(quarantine.records)]
  Q --> D[dbt staging / silver]
  D --> G[dbt marts / gold]
  G --> M[Metabase]
  A[Airflow] -. retries, logs, backfills .-> I
  A -. build + anomaly gate .-> D
```

Bronze is append-only and idempotent through a content-derived record key. Silver models choose the newest ingestion per business key. Gold tables are star-schema-oriented and live in `analytics` for simple BI access.
