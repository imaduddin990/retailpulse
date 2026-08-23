from airflow.decorators import dag, task
from pendulum import datetime
from common import DEFAULT_ARGS, failure_alert

@dag(schedule="@daily", start_date=datetime(2026,8,1,tz="UTC"), catchup=False, default_args=DEFAULT_ARGS, on_failure_callback=failure_alert, tags=["retailpulse","extract"])
def extract_sources():
    @task
    def database():
        from ingestion.extractors.database import extract
        return [extract(s) for s in ("oltp_customers","oltp_orders","oltp_order_items")]
    @task
    def apis():
        from ingestion.extractors.api import extract
        return [extract("marketing_api","campaign-spend","campaign_spend"), extract("support_api","support-tickets","support_tickets")]
    @task
    def csvs():
        from ingestion.extractors.csv import extract
        return [extract("product_catalog","/opt/retailpulse/sources/csv_drops/product_catalog_2026-08-20.csv"), extract("inventory_snapshot","/opt/retailpulse/sources/csv_drops/inventory_snapshot_2026-08-20.csv")]
    [database(), apis(), csvs()]
extract_sources()
