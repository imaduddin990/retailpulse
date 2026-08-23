with ranked as (select *, row_number() over(partition by product_id order by _ingested_at desc) n from {{ source('raw','product_catalog') }})
select product_id, product_name, category, unit_cost::numeric, list_price::numeric, updated_at::timestamptz from ranked where n=1 and list_price::numeric >= 0
