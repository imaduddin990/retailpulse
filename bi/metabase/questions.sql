-- Paste these into Metabase's native-query editor after connecting to Postgres.
-- Attribution is directional only: campaign and order metrics align by channel/date, not click-level identity.
select o.order_date, o.channel, count(*) order_count, sum(o.order_total) revenue, coalesce(sum(s.spend),0) spend
from analytics.fct_orders o left join analytics.fct_marketing_spend s on s.spend_date=o.order_date and s.channel=o.channel
group by 1,2 order by 1,2;

select p.product_name, i.warehouse_id, i.quantity_on_hand, i.daily_sales_velocity, i.days_stock_remaining
from analytics.fct_inventory_snapshot i join analytics.dim_products p using(product_sk)
order by i.days_stock_remaining nulls last;

select p.category, count(*) ticket_count, round(avg(t.resolution_hours),2) avg_resolution_hours
from analytics.fct_support_tickets t left join analytics.fct_orders o on o.order_id=t.order_id
left join analytics.fct_order_items oi on oi.order_id=o.order_id left join analytics.dim_products p on p.product_sk=oi.product_sk
group by 1 order by 2 desc;

select * from analytics.data_health order by health_date desc, quarantined_rows desc;
