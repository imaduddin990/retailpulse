with ranked as (select *, row_number() over(partition by product_id, warehouse_id, snapshot_date order by _ingested_at desc) n from {{ source('raw','inventory_snapshot') }})
select product_id, warehouse_id, snapshot_date::date, quantity_on_hand::integer, quantity_reserved::integer from ranked where n=1 and quantity_on_hand::integer >= 0
