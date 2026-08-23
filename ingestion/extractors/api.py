"""Incremental, paginated extraction from local partner API simulations."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

from ingestion.config import API_BASE_URL
from ingestion.extractors.common import load_records
from ingestion.logging import event, logger
from ingestion.schema_check import validate_api
from ingestion.watermarks import get, set_failure, set_success


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8), reraise=True)
def _get_page(endpoint: str, parameters: dict[str, Any]) -> dict[str, Any]:
    """Retry network failures; schema failures are handled separately and fail fast."""
    response = requests.get(f"{API_BASE_URL}/v1/{endpoint}", params=parameters, timeout=10)
    response.raise_for_status()
    return response.json()


def extract(source_name: str, endpoint: str, table_name: str, full_refresh: bool = False) -> int:
    watermark = None if full_refresh else get(source_name)
    log = logger(source_name)
    try:
        rows = _read_all_pages(endpoint, watermark)
        inserted_rows, high_watermark = load_records(source_name, table_name, rows, datetime.now(timezone.utc).isoformat())
        next_watermark = high_watermark or watermark
        set_success(source_name, next_watermark)
        event(log, "extract_success", source=source_name, inserted_rows=inserted_rows, next_watermark=next_watermark)
        return inserted_rows
    except Exception:
        set_failure(source_name)
        raise


def _read_all_pages(endpoint: str, watermark) -> list[dict[str, Any]]:
    cursor = 0
    rows: list[dict[str, Any]] = []
    while True:
        payload = _get_page(endpoint, {"updated_after": watermark.isoformat() if watermark else None, "cursor": cursor})
        validate_api(payload)
        rows.extend(payload["data"])
        cursor = payload["next_cursor"]
        if cursor is None:
            return rows
