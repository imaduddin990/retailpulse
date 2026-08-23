with ranked as (select *, row_number() over(partition by ticket_id order by _ingested_at desc) n from {{ source('raw','support_tickets') }})
select ticket_id, customer_id, nullif(order_id,'') as order_id, product_id, ticket_type, status, created_at::timestamptz, resolved_at::timestamptz, reopens::integer from ranked where n=1
