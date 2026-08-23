"""Snapshot CSV loader for the product catalog and inventory feeds."""
from __future__ import annotations

import csv
import re
from datetime import datetime, timezone
from pathlib import Path

from ingestion.extractors.common import load_records
from ingestion.schema_check import validate_csv_headers
from ingestion.watermarks import get, set_success

SOURCES = {
    "product_catalog": ("product_catalog", {"product_id", "product_name", "category", "unit_cost", "list_price", "updated_at"}),
    "inventory_snapshot": ("inventory_snapshot", {"product_id", "warehouse_id", "snapshot_date", "quantity_on_hand", "quantity_reserved"}),
}


def extract(source_name: str, path: str, full_refresh: bool = False) -> int:
    """Load each dated snapshot once; its filename is the source checkpoint."""
    table_name, required_columns = SOURCES[source_name]
    file_path = Path(path)
    validate_csv_headers(source_name, file_path, required_columns)
    snapshot_at = _snapshot_timestamp(file_path.name)
    watermark = get(source_name)
    if not full_refresh and watermark and watermark >= snapshot_at:
        return 0

    with file_path.open(newline="") as source_file:
        rows = list(csv.DictReader(source_file))
    inserted_rows, _ = load_records(source_name, table_name, rows, file_path.name)
    set_success(source_name, snapshot_at)
    return inserted_rows


def _snapshot_timestamp(file_name: str) -> datetime:
    match = re.search(r"(\d{4}-\d{2}-\d{2})", file_name)
    if not match:
        raise ValueError(f"CSV filename must contain an ISO snapshot date: {file_name}")
    return datetime.fromisoformat(match.group(1)).replace(tzinfo=timezone.utc)
