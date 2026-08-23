#!/usr/bin/env bash
set -euo pipefail
# The raw unique record key makes this safe to replay; adjust dates as needed.
docker compose exec airflow-scheduler airflow dags backfill extract_sources --start-date 2026-08-07 --end-date 2026-08-20
