-- ============================================================================
-- E-Commerce Sales Funnel & Channel Efficiency Analysis (Google BigQuery)
-- Dataset: ecommerce_project.user_events
-- ============================================================================

-- 1. Funnel Conversion by Traffic Source (30-Day Window)
WITH source_funnel AS (
  SELECT
    traffic_source,
    COUNT(DISTINCT CASE WHEN event_type = 'page_view' THEN user_id END) AS views,
    COUNT(DISTINCT CASE WHEN event_type = 'add_to_cart' THEN user_id END) AS carts, 
    COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN user_id END) AS purchases
  FROM `ecommerce_project.user_events`
  WHERE event_date >= TIMESTAMP(DATE_SUB(
    (SELECT MAX(DATE(event_date)) FROM `ecommerce_project.user_events`),
    INTERVAL 30 DAY
  ))
  GROUP BY traffic_source
)

SELECT 
  traffic_source,
  views,
  carts,
  purchases,
  ROUND(carts * 100.0 / NULLIF(views, 0), 2) AS cart_conversion_rate,
  ROUND(purchases * 100.0 / NULLIF(views, 0), 2) AS purchase_conversion_rate,
  ROUND(purchases * 100.0 / NULLIF(carts, 0), 2) AS cart_to_purchase_conversion_rate
FROM source_funnel
ORDER BY purchases DESC;


-- 2. Time-to-Conversion Analysis (Converted Buyers Only)
WITH user_journey AS (
  SELECT
    user_id,
    MIN(CASE WHEN event_type = 'page_view' THEN event_date END) AS view_time,
    MIN(CASE WHEN event_type = 'add_to_cart' THEN event_date END) AS cart_time,
    MIN(CASE WHEN event_type = 'purchase' THEN event_date END) AS purchase_time
  FROM `ecommerce_project.user_events`
  WHERE event_date >= TIMESTAMP(DATE_SUB(
    (SELECT MAX(DATE(event_date)) FROM `ecommerce_project.user_events`),
    INTERVAL 30 DAY
  ))
  GROUP BY user_id
  HAVING MIN(CASE WHEN event_type = 'purchase' THEN event_date END) IS NOT NULL
)

SELECT
  COUNT(*) AS converted_users,
  ROUND(AVG(TIMESTAMP_DIFF(cart_time, view_time, MINUTE)), 2) AS avg_view_to_cart_minutes,
  ROUND(AVG(TIMESTAMP_DIFF(purchase_time, cart_time, MINUTE)), 2) AS avg_cart_to_purchase_minutes,
  ROUND(AVG(TIMESTAMP_DIFF(purchase_time, view_time, MINUTE)), 2) AS avg_total_journey_minutes
FROM user_journey;


-- 3. Overall Revenue Funnel & Unit Economics
WITH revenue_funnel AS (
  SELECT
    COUNT(DISTINCT CASE WHEN event_type = 'page_view' THEN user_id END) AS total_visitors,
    COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN user_id END) AS total_buyers,
    ROUND(SUM(CASE WHEN event_type = 'purchase' THEN amount END), 2) AS total_revenue,
    COUNT(CASE WHEN event_type = 'purchase' THEN 1 END) AS total_orders
  FROM `ecommerce_project.user_events`
  WHERE event_date >= TIMESTAMP(DATE_SUB(
    (SELECT MAX(DATE(event_date)) FROM `ecommerce_project.user_events`),
    INTERVAL 30 DAY
  ))
)

SELECT 
  total_visitors,
  total_buyers,
  total_revenue,
  total_orders,
  ROUND(total_revenue / NULLIF(total_orders, 0), 2) AS avg_order_value,
  ROUND(total_revenue / NULLIF(total_buyers, 0), 2) AS revenue_per_buyer,
  ROUND(total_revenue / NULLIF(total_visitors, 0), 2) AS revenue_per_visitor
FROM revenue_funnel;


-- 4. Product Performance & Conversion Breakdown
WITH product_funnel AS (
  SELECT
    product_id,
    COUNT(DISTINCT CASE WHEN event_type = 'page_view' THEN user_id END) AS views,
    COUNT(DISTINCT CASE WHEN event_type = 'add_to_cart' THEN user_id END) AS carts,
    COUNT(DISTINCT CASE WHEN event_type = 'purchase' THEN user_id END) AS purchases,
    ROUND(SUM(CASE WHEN event_type = 'purchase' THEN amount ELSE 0 END), 2) AS total_revenue
  FROM `ecommerce_project.user_events`
  WHERE event_date >= TIMESTAMP(DATE_SUB(
    (SELECT MAX(DATE(event_date)) FROM `ecommerce_project.user_events`),
    INTERVAL 30 DAY
  ))
  GROUP BY product_id
)

SELECT
  product_id,
  views,
  carts,
  purchases,
  ROUND(carts * 100.0 / NULLIF(views, 0), 2) AS view_to_cart_rate,
  ROUND(purchases * 100.0 / NULLIF(views, 0), 2) AS overall_conversion_rate,
  total_revenue,
  ROUND(total_revenue / NULLIF(purchases, 0), 2) AS avg_item_price
FROM product_funnel
ORDER BY total_revenue DESC;