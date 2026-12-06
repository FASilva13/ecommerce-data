SELECT
    oi.id AS order_item_id,
    oi.order_id,
    oi.user_id,
    oi.product_id,
    DATE(oi.created_at) AS order_date,
    oi.created_at,
    oi.shipped_at,
    oi.delivered_at,
    o.status AS order_status,
    oi.status AS item_status,
    -- Compatibility with the existing dashboard.
    o.status AS status,
    p.name AS product_name,
    p.category,
    p.brand,
    u.first_name,
    u.last_name,
    u.gender,
    u.country,
    oi.sale_price,
    TIMESTAMP_DIFF(oi.delivered_at, oi.created_at, DAY) AS delivery_days
FROM `$order_items` AS oi
INNER JOIN `$raw_orders` AS o ON oi.order_id = o.order_id
LEFT JOIN `$products` AS p ON oi.product_id = p.id
LEFT JOIN `$users` AS u ON oi.user_id = u.id
