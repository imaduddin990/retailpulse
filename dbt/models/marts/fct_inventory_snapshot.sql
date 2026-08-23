with velocity as (select i.product_sk, sum(i.quantity)/7.0 daily_sales_velocity from {{ ref('fct_order_items') }} i group by 1)
select s.product_id, p.product_sk, s.warehouse_id, s.snapshot_date, s.quantity_on_hand, s.quantity_reserved, coalesce(v.daily_sales_velocity,0) daily_sales_velocity,
case when coalesce(v.daily_sales_velocity,0)>0 then round(s.quantity_on_hand/v.daily_sales_velocity,1) end days_stock_remaining
from {{ ref('stg_inventory_snapshot') }} s left join {{ ref('dim_products') }} p using(product_id) left join velocity v using(product_sk)
