create or replace table `portfolio-data-platform.analytics.fct_order_items` as
select
  oi.id as order_item_id,
  oi.order_id,
  oi.user_id,
  oi.product_id,

  -- datas
  date(oi.created_at) as order_date,
  oi.created_at,
  oi.shipped_at,
  oi.delivered_at,

  --status
  o.status,

  -- produto
  p.name as product_name,
  p.category,
  p.brand,

  -- cliente
  u.first_name,
  u.last_name,
  u.gender,
  u.country,

  -- métricas
  oi.sale_price,

  -- derivadas
  timestamp_diff(oi.delivered_at, oi.created_at, day) as delivery_days

from `portfolio-data-platform.raw.orders` o
left join `bigquery-public-data.thelook_ecommerce.order_items` oi on (o.order_id = oi.id)
left join `bigquery-public-data.thelook_ecommerce.products` p on (oi.product_id = p.id)
left join `bigquery-public-data.thelook_ecommerce.users` u on (oi.user_id = u.id)
