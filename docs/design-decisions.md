# Design decisions

This project is deliberately opinionated about a few things. These notes exist
so a reviewer can see the reasoning, not just the chosen tools.

## Why PostgreSQL everywhere locally?

Using Postgres for both the simulated OLTP system and warehouse keeps the demo
small enough to run on a laptop. The schemas (`oltp`, `raw`, `analytics`) make
the boundaries visible, and the modelling patterns transfer to Snowflake,
BigQuery, or Redshift later.

## Why retain raw revisions?

Source systems change records. Bronze therefore uses a hash of the complete
source payload as its idempotency key, rather than just `order_id`. A retried
delivery is ignored; a changed delivery is retained, and dbt picks the newest
version by business key. This preserves an audit trail without duplicating an
exact replay.

## Why quarantine instead of silently cleaning?

A negative price or null source value may be a source-system issue worth
fixing, not something a pipeline should invent a correction for. The pipeline
records the original payload and a reason in `quarantine.records`, allowing
the dashboard to stay trustworthy while making data health visible.

## What is intentionally not claimed?

Marketing spend is compared with orders at a date/channel grain. There is no
click-level attribution, so no model or dashboard should claim that a campaign
caused a particular order. SCD Type 2 history is also a next step, not
something this MVP pretends to implement fully.

## What I would change in production

I would move configuration and credentials into a secrets manager, replace
local volumes with object storage, add CI and alert routing, and model source
contracts with stronger ownership. I would also use database migrations rather
than relying on bootstrap SQL for schema evolution.
