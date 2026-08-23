"""Run the demonstrable local pipeline without waiting for a scheduler."""
import os, subprocess
from ingestion.extractors.database import extract as db_extract
from ingestion.extractors.api import extract as api_extract
from ingestion.extractors.csv import extract as csv_extract
for name in ("oltp_customers", "oltp_orders", "oltp_order_items"): db_extract(name)
api_extract("marketing_api", "campaign-spend", "campaign_spend")
api_extract("support_api", "support-tickets", "support_tickets")
csv_extract("product_catalog", "sources/csv_drops/product_catalog_2026-08-20.csv")
csv_extract("inventory_snapshot", "sources/csv_drops/inventory_snapshot_2026-08-20.csv")
env = os.environ | {"DBT_PROFILES_DIR":"dbt"}
subprocess.run(["dbt","build"], cwd="dbt", env=env, check=True)
from ingestion.quality import assert_order_volume_not_collapsed
assert_order_volume_not_collapsed()
print("RetailPulse pipeline completed.")
