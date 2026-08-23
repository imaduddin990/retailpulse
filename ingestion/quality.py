"""A cross-source anomaly check, run after dbt staging and before marts publish."""
from decimal import Decimal
from sqlalchemy import text
from ingestion.db import engine

def assert_order_volume_not_collapsed() -> None:
    query = text("""
      with daily as (select order_date::date d, count(*) n from analytics.stg_orders group by 1),
      current as (select d,n from daily order by d desc limit 1),
      baseline as (select avg(n) n from daily where d < (select d from current) and d >= (select d from current)-7)
      select current.n, baseline.n from current cross join baseline
    """)
    with engine.connect() as c: row = c.execute(query).first()
    if row and row[1] is not None and row[0] < row[1] * Decimal("0.5"):
        raise ValueError(f"Order-volume anomaly: {row[0]} is below 50% of trailing average {row[1]:.1f}")
