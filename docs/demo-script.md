# 10-minute demo

1. Start the stack and seed source data (`docker compose up -d --build`, then `docker compose exec mock-api python -m sources.data_generator.seed` is not necessary—run the seed from the host or Postgres container using the README command).
2. Run `python scripts/run_pipeline.py`; inspect `raw`, then `analytics.stg_orders`, then `analytics.fct_orders` in any SQL client.
3. Open Airflow at `http://localhost:8080` (admin/admin), enable `extract_sources`, and trigger it twice. Raw and mart counts remain unchanged on the replay.
4. Open Metabase at `http://localhost:3000`, connect it to `postgres:5432` / database `retailpulse`, and use the queries in `bi/metabase/questions.sql` to make Sales & Marketing, Inventory, Support, and Data Health cards.
5. Run `python -c "from ingestion.extractors.csv import extract; extract('product_catalog','sources/csv_drops/product_catalog_broken.csv')"`; it fails before a raw row is written, naming the missing column.
