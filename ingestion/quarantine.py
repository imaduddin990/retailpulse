from __future__ import annotations
import json
from sqlalchemy import text
from ingestion.db import engine

def record(source_name: str, reason_code: str, payload: dict, source_batch_id: str | None = None) -> None:
    with engine.begin() as c: c.execute(text("INSERT INTO quarantine.records(source_name,reason_code,payload,source_batch_id) VALUES (:s,:r,CAST(:p AS jsonb),:b)"), {"s":source_name,"r":reason_code,"p":json.dumps(payload,default=str),"b":source_batch_id})
