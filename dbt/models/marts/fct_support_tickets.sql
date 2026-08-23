select t.ticket_id, c.customer_sk, t.order_id, t.product_id, t.ticket_type, t.status, t.created_at::date created_date, extract(epoch from (t.resolved_at-t.created_at))/3600 resolution_hours, t.reopens
from {{ ref('stg_support_tickets') }} t left join {{ ref('dim_customers') }} c using(customer_id)
