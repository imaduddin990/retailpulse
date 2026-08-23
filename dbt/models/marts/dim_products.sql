select md5(product_id) product_sk, product_id, product_name, category, unit_cost, list_price, updated_at from {{ ref('stg_product_catalog') }}
union all select md5('UNKNOWN'), 'UNKNOWN', 'Unknown product', 'Unknown', 0, 0, now() where not exists (select 1 from {{ ref('stg_product_catalog') }} where product_id='UNKNOWN')
