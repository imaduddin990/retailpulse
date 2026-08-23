"""Seed realistic, deterministic retail source data. Safe to run repeatedly."""
from __future__ import annotations
import os
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from sqlalchemy import create_engine, text

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://retailpulse:retailpulse@localhost:5432/retailpulse")

DDL = """
CREATE TABLE IF NOT EXISTS oltp.customers (customer_id text PRIMARY KEY, email text, region text, segment text, created_at timestamptz, updated_at timestamptz);
CREATE TABLE IF NOT EXISTS oltp.orders (order_id text PRIMARY KEY, customer_id text, order_date timestamptz, channel text, campaign_id text, discount numeric, order_total numeric, updated_at timestamptz);
CREATE TABLE IF NOT EXISTS oltp.order_items (order_item_id text PRIMARY KEY, order_id text, product_id text, quantity integer, unit_price numeric, updated_at timestamptz);
CREATE TABLE IF NOT EXISTS oltp.campaign_spend (campaign_id text, spend_date date, channel text, campaign_name text, spend numeric, impressions integer, clicks integer, conversions integer, updated_at timestamptz, PRIMARY KEY(campaign_id, spend_date));
CREATE TABLE IF NOT EXISTS oltp.support_tickets (ticket_id text PRIMARY KEY, customer_id text, order_id text, product_id text, ticket_type text, status text, created_at timestamptz, resolved_at timestamptz, reopens integer, updated_at timestamptz);
"""

def seed() -> None:
    engine = create_engine(DATABASE_URL)
    base = datetime(2026, 8, 1, tzinfo=UTC)
    with engine.begin() as c:
        for stmt in DDL.strip().split(";\n"):
            c.execute(text(stmt))
        for i in range(1, 21):
            dt = base + timedelta(days=i % 5)
            c.execute(text("""INSERT INTO oltp.customers VALUES (:id,:email,:region,:segment,:created,:updated)
              ON CONFLICT (customer_id) DO UPDATE SET region=EXCLUDED.region, segment=EXCLUDED.segment, updated_at=EXCLUDED.updated_at"""),
              {"id": f"C{i:03}", "email": f"customer{i}@example.test", "region": ["North", "South", "East", "West"][i % 4], "segment": ["New", "Loyal", "VIP"][i % 3], "created": base, "updated": dt})
        for day in range(20):
            for n in range(1, 7):
                oid, cid, pid = f"O{day:02}{n:02}", f"C{((day+n)%20)+1:03}", f"P{((day+n)%8)+1:03}"
                ts = base + timedelta(days=day, hours=n)
                total = Decimal("19.99") * ((n % 3) + 1)
                c.execute(text("""INSERT INTO oltp.orders VALUES (:oid,:cid,:date,:channel,:campaign,:discount,:total,:updated)
                 ON CONFLICT (order_id) DO UPDATE SET updated_at=EXCLUDED.updated_at, order_total=EXCLUDED.order_total"""),
                 {"oid":oid,"cid":cid,"date":ts,"channel":["web","store","marketplace"][n%3],"campaign":f"CMP{(day%3)+1:02}","discount":Decimal("0"),"total":total,"updated":ts})
                c.execute(text("""INSERT INTO oltp.order_items VALUES (:id,:oid,:pid,:qty,:price,:updated)
                 ON CONFLICT (order_item_id) DO UPDATE SET updated_at=EXCLUDED.updated_at"""), {"id":f"I{oid}","oid":oid,"pid":pid,"qty":(n%3)+1,"price":Decimal("19.99"),"updated":ts})
            for campaign in range(1, 4):
                ts = base + timedelta(days=day)
                c.execute(text("""INSERT INTO oltp.campaign_spend VALUES (:id,:date,:channel,:name,:spend,:impressions,:clicks,:conversions,:updated)
                  ON CONFLICT (campaign_id, spend_date) DO NOTHING"""), {"id":f"CMP{campaign:02}","date":ts.date(),"channel":["web","social","search"][campaign-1],"name":f"August campaign {campaign}","spend":Decimal(100+campaign*10),"impressions":10000*campaign,"clicks":500*campaign,"conversions":30*campaign,"updated":ts})
        for i in range(1, 31):
            created = base + timedelta(days=i % 20)
            c.execute(text("""INSERT INTO oltp.support_tickets VALUES (:id,:customer,:order,:product,:type,:status,:created,:resolved,:reopens,:updated)
              ON CONFLICT (ticket_id) DO NOTHING"""), {"id":f"T{i:03}","customer":f"C{((i%20)+1):03}","order":f"O{(i%20):02}{((i%6)+1):02}","product":f"P{((i%8)+1):03}","type":["shipping","return","product"][i%3],"status":"resolved","created":created,"resolved":created+timedelta(hours=(i%24)+1),"reopens":i%2,"updated":created+timedelta(hours=2)})
    print("Seeded RetailPulse OLTP source data.")

if __name__ == "__main__": seed()
