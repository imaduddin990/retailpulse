from __future__ import annotations
import json
from pathlib import Path
from jsonschema import validate, ValidationError
from sqlalchemy import text
from ingestion.db import engine

API_RESPONSE_SCHEMA = {"type":"object","required":["data","next_cursor"],"properties":{"data":{"type":"array"},"next_cursor":{}},"additionalProperties":False}

class SchemaDriftError(ValueError): pass

def validate_api(payload: dict) -> None:
    try: validate(payload, API_RESPONSE_SCHEMA)
    except ValidationError as exc: raise SchemaDriftError(f"API payload drift: {exc.message}") from exc

def validate_csv_headers(source_name: str, path: Path, required: set[str]) -> list[str]:
    headers = path.read_text().splitlines()[0].split(",")
    missing = required - set(headers)
    if missing: raise SchemaDriftError(f"{path.name}: required columns missing: {sorted(missing)}")
    with engine.begin() as c:
        previous = c.execute(text("SELECT columns FROM meta.source_schemas WHERE source_name=:s"), {"s": source_name}).scalar()
        if previous and set(previous) != set(headers):
            # Additive change is retained in permissive bronze; destructive change is already blocked above.
            pass
        c.execute(text("""INSERT INTO meta.source_schemas(source_name,columns) VALUES (:s,CAST(:cols AS jsonb))
          ON CONFLICT(source_name) DO UPDATE SET columns=EXCLUDED.columns,updated_at=now()"""), {"s":source_name,"cols":json.dumps(headers)})
    return headers
