"""Shared primitives for bronze ingestion.

Bronze keeps source values as text on purpose: it is a faithful, inspectable
landing zone. Type and business-rule decisions belong in dbt's reviewed models.
The SHA-256 payload hash is the replay boundary—identical deliveries are safe
to retry, while changed versions remain available for silver deduplication.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import text

from ingestion.db import engine
from ingestion.quarantine import record

NUMERIC_FIELDS = {"unit_price", "list_price", "unit_cost", "quantity", "quantity_on_hand", "spend"}


def ensure_raw_table(table_name: str, columns: list[str]) -> None:
    """Create a permissive bronze table and allow additive source columns."""
    source_columns = ", ".join(f'"{column}" text' for column in columns)
    create_table = f"""
        CREATE TABLE IF NOT EXISTS raw.{table_name} (
            _record_key text PRIMARY KEY, {source_columns},
            _ingested_at timestamptz NOT NULL, _source_batch_id text NOT NULL
        )
    """
    with engine.begin() as connection:
        connection.execute(text(create_table))
        for column in columns:
            connection.execute(text(f'ALTER TABLE raw.{table_name} ADD COLUMN IF NOT EXISTS "{column}" text'))


def load_records(source_name: str, table_name: str, rows: list[dict[str, Any]], batch_id: str) -> tuple[int, datetime | None]:
    """Validate and insert a batch; row problems are quarantined, not hidden."""
    if not rows:
        return 0, None

    columns = sorted({column for row in rows for column in row})
    ensure_raw_table(table_name, columns)
    inserted_rows = 0
    high_watermark: datetime | None = None

    with engine.begin() as connection:
        for row in rows:
            reason = _validation_reason(row)
            if reason:
                record(source_name, reason, row, batch_id)
                continue

            result = connection.execute(_insert_statement(table_name, columns), _insert_values(row, columns, batch_id))
            inserted_rows += result.rowcount
            high_watermark = _later_timestamp(high_watermark, row.get("updated_at"))

    return inserted_rows, high_watermark


def _validation_reason(row: dict[str, Any]) -> str | None:
    if any(value is None for value in row.values()):
        return "null_source_value"
    if any(field in row and _is_negative(row[field]) for field in NUMERIC_FIELDS):
        return "negative_value"
    return None


def _insert_statement(table_name: str, columns: list[str]):
    fields = ["_record_key", *columns, "_ingested_at", "_source_batch_id"]
    quoted_fields = ", ".join(f'"{field}"' for field in fields)
    parameters = ", ".join(f":{field}" for field in fields)
    return text(f"INSERT INTO raw.{table_name} ({quoted_fields}) VALUES ({parameters}) ON CONFLICT (_record_key) DO NOTHING")


def _insert_values(row: dict[str, Any], columns: list[str], batch_id: str) -> dict[str, Any]:
    record_key = hashlib.sha256(json.dumps(row, default=str, sort_keys=True).encode("utf-8")).hexdigest()
    return {
        "_record_key": record_key,
        **{column: str(row.get(column, "")) for column in columns},
        "_ingested_at": datetime.now(timezone.utc),
        "_source_batch_id": batch_id,
    }


def _later_timestamp(current: datetime | None, candidate: Any) -> datetime | None:
    if not candidate:
        return current
    timestamp = datetime.fromisoformat(str(candidate).replace("Z", "+00:00"))
    return timestamp if current is None or timestamp > current else current


def _is_negative(value: object) -> bool:
    try:
        return float(value) < 0
    except (TypeError, ValueError):
        return False
