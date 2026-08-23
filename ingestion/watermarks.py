from datetime import datetime
from sqlalchemy import text
from ingestion.db import engine

def get(source_name: str) -> datetime | None:
    with engine.connect() as c: return c.execute(text("SELECT last_watermark FROM meta.extraction_watermarks WHERE source_name=:s"), {"s": source_name}).scalar()

def set_success(source_name: str, watermark: datetime | None) -> None:
    with engine.begin() as c: c.execute(text("""INSERT INTO meta.extraction_watermarks(source_name,last_watermark,last_run_at,status)
      VALUES (:s,:w,now(),'success') ON CONFLICT(source_name) DO UPDATE SET last_watermark=EXCLUDED.last_watermark,last_run_at=now(),status='success',updated_at=now()"""), {"s":source_name,"w":watermark})

def set_failure(source_name: str) -> None:
    with engine.begin() as c: c.execute(text("""INSERT INTO meta.extraction_watermarks(source_name,last_run_at,status) VALUES (:s,now(),'failed')
      ON CONFLICT(source_name) DO UPDATE SET last_run_at=now(),status='failed',updated_at=now()"""), {"s":source_name})
