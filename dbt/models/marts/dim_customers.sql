select md5(customer_id) customer_sk, customer_id, email, region, segment, created_at, updated_at from {{ ref('stg_customers') }}
