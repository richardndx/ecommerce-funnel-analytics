-- BigQuery: one row per user, first observed view, 24-hour complete follow-up.
-- Validate unique event_id (or remove identical duplicates) before running.
-- Naive CSV timestamps are interpreted as UTC. Replace project/dataset if needed.
WITH events AS (
  SELECT DISTINCT event_id, user_id, event_type, event_date, traffic_source
  FROM `ecommerce_project.user_events`
), watermark AS (
  SELECT MAX(event_date) AS observed_through FROM events
), first_view AS (
  SELECT user_id, event_date AS index_time, traffic_source
  FROM events
  WHERE event_type = 'page_view'
  QUALIFY ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY event_date, traffic_source, CAST(event_id AS STRING)) = 1
), mature AS (
  SELECT v.* FROM first_view v CROSS JOIN watermark w
  WHERE TIMESTAMP_ADD(v.index_time, INTERVAL 24 HOUR) <= w.observed_through
)
SELECT v.user_id, v.index_time, v.traffic_source,
  MAX(IF(e.event_type = 'add_to_cart', 1, 0)) AS cart_24h,
  MAX(IF(e.event_type = 'purchase', 1, 0)) AS purchase_24h,
  'unknown' AS customer_segment -- complete pre-index purchase history not supplied
FROM mature v LEFT JOIN events e
  ON v.user_id = e.user_id
 AND e.event_date BETWEEN v.index_time AND TIMESTAMP_ADD(v.index_time, INTERVAL 24 HOUR)
GROUP BY v.user_id, v.index_time, v.traffic_source;
