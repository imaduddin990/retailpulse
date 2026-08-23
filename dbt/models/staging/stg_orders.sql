with ranked as (select *, row_number() over(partition by order_id order by _ingested_at desc) n from {{ source('raw','orders') }})
select order_id, customer_id, order_date::timestamptz, channel, campaign_id, discount::numeric, order_total::numeric, updated_at::timestamptz from ranked where n=1
