"""Incremental extracts from RetailPulse's simulated operational database."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import text

from ingestion.db import engine
from ingestion.extractors.common import load_records
from ingestion.logging import event, logger
from ingestion.watermarks import get, set_failure, set_success

SOURCE_TABLES = {"oltp_customers": "customers", "oltp_orders": "orders", "oltp_order_items": "order_items"}


def extract(source_name: str, full_refresh: bool = False) -> int:
    """Load changed source rows and advance the checkpoint only after commit."""
    table_name = SOURCE_TABLES[source_name]
    watermark = None if full_refresh else get(source_name)
    log = logger(source_name)

    try:
        rows = _read_source_rows(table_name, watermark)
        inserted_rows, high_watermark = load_records(source_name, table_name, rows, datetime.now(timezone.utc).isoformat())
        next_watermark = high_watermark or watermark
        set_success(source_name, next_watermark)
        event(log, "extract_success", source=source_name, inserted_rows=inserted_rows, next_watermark=next_watermark)
        return inserted_rows
    except Exception:
        # Do not move the watermark on failure: the next run is a safe retry.
        set_failure(source_name)
        raise


def _read_source_rows(table_name: str, watermark):
    predicate = " WHERE updated_at > :watermark" if watermark else ""
    statement = text(f"SELECT * FROM oltp.{table_name}{predicate} ORDER BY updated_at")
    parameters = {"watermark": watermark} if watermark else {}
    with engine.connect() as connection:
        return [dict(row) for row in connection.execute(statement, parameters).mappings()]
