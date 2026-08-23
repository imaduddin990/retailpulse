with ranked as (select *, row_number() over(partition by customer_id order by _ingested_at desc) n from {{ source('raw','customers') }})
select customer_id, email, region, segment, created_at::timestamptz, updated_at::timestamptz from ranked where n=1
