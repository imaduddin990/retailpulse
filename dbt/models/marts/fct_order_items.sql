select i.order_item_id, i.order_id, coalesce(p.product_sk, md5('UNKNOWN')) product_sk, i.quantity, i.unit_price, i.quantity * i.unit_price line_revenue
from {{ ref('stg_order_items') }} i left join {{ ref('dim_products') }} p using(product_id)
