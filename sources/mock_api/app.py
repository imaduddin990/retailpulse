from __future__ import annotations
import os
from fastapi import FastAPI, HTTPException, Query
from sqlalchemy import create_engine, text

app = FastAPI(title="RetailPulse mock partner APIs")
engine = create_engine(os.getenv("DATABASE_URL", "postgresql+psycopg2://retailpulse:retailpulse@postgres:5432/retailpulse"))

def page(table: str, watermark: str | None, cursor: int, limit: int, malformed: bool):
    if malformed: raise HTTPException(422, "Deliberately malformed response toggle enabled")
    where, params = (" WHERE updated_at > :watermark", {"watermark": watermark}) if watermark else ("", {})
    sql = text(f"SELECT * FROM oltp.{table}{where} ORDER BY updated_at, 1 OFFSET :offset LIMIT :limit")
    with engine.connect() as c: rows = [dict(r) for r in c.execute(sql, params | {"offset": cursor, "limit": limit}).mappings()]
    return {"data": rows, "next_cursor": cursor + limit if len(rows) == limit else None}

@app.get("/health")
def health(): return {"status": "ok"}

@app.get("/v1/campaign-spend")
def campaign_spend(updated_after: str | None = None, cursor: int = 0, limit: int = Query(100, le=100), malformed: bool = False):
    return page("campaign_spend", updated_after, cursor, limit, malformed)

@app.get("/v1/support-tickets")
def support_tickets(updated_after: str | None = None, cursor: int = 0, limit: int = Query(100, le=100), malformed: bool = False):
    return page("support_tickets", updated_after, cursor, limit, malformed)
