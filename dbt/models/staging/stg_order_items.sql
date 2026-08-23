with ranked as (select *, row_number() over(partition by order_item_id order by _ingested_at desc) n from {{ source('raw','order_items') }})
select order_item_id, order_id, product_id, quantity::integer, unit_price::numeric, updated_at::timestamptz from ranked where n=1 and quantity::integer > 0 and unit_price::numeric >= 0
