select o.order_id, c.customer_sk, o.order_date::date order_date, o.channel, o.campaign_id, o.discount, o.order_total, count(i.order_item_id) item_count
from {{ ref('stg_orders') }} o left join {{ ref('dim_customers') }} c using(customer_id) left join {{ ref('stg_order_items') }} i using(order_id)
group by 1,2,3,4,5,6,7
