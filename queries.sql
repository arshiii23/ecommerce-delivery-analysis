-- 1. How many delivered orders arrived late?
SELECT
    COUNT(*) AS delivered_orders,
    SUM(date(order_delivered_customer_date)
        > date(order_estimated_delivery_date)) AS late_orders,
    ROUND(100.0 * AVG(date(order_delivered_customer_date)
        > date(order_estimated_delivery_date)), 2) AS late_percent
FROM orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL;

-- 2. Do late orders get lower review scores?
WITH reviews AS (
    SELECT order_id, AVG(review_score) AS score
    FROM order_reviews
    GROUP BY order_id
)
SELECT
    CASE
        WHEN date(o.order_delivered_customer_date)
             > date(o.order_estimated_delivery_date) THEN 'Late'
        ELSE 'On time'
    END AS delivery_status,
    COUNT(*) AS orders,
    ROUND(AVG(r.score), 2) AS avg_score,
    ROUND(100.0 * AVG(r.score <= 2), 2) AS low_score_percent
FROM orders AS o
JOIN reviews AS r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY delivery_status;

-- 3. Does a longer delay mean a worse score?
WITH reviews AS (
    SELECT order_id, AVG(review_score) AS score
    FROM order_reviews
    GROUP BY order_id
),
delivered AS (
    SELECT order_id,
           julianday(date(order_delivered_customer_date))
           - julianday(date(order_estimated_delivery_date)) AS days_late
    FROM orders
    WHERE order_status = 'delivered'
      AND order_delivered_customer_date IS NOT NULL
)
SELECT
    CASE
        WHEN d.days_late <= 0 THEN '1. On time'
        WHEN d.days_late <= 3 THEN '2. 1-3 days late'
        WHEN d.days_late <= 7 THEN '3. 4-7 days late'
        ELSE '4. 8+ days late'
    END AS delay_group,
    COUNT(*) AS orders,
    ROUND(AVG(r.score), 2) AS avg_score,
    ROUND(100.0 * AVG(r.score <= 2), 2) AS low_score_percent
FROM delivered AS d
JOIN reviews AS r ON d.order_id = r.order_id
GROUP BY delay_group
ORDER BY delay_group;

-- 4. Which states have the highest share of late orders?
WITH state_stats AS (
    SELECT
        c.customer_state AS state,
        COUNT(*) AS orders,
        ROUND(100.0 * AVG(date(o.order_delivered_customer_date)
            > date(o.order_estimated_delivery_date)), 2) AS late_percent
    FROM orders AS o
    JOIN customers AS c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
    GROUP BY c.customer_state
    HAVING COUNT(*) >= 500
)
SELECT
    RANK() OVER (ORDER BY late_percent DESC) AS late_rank,
    state,
    orders,
    late_percent
FROM state_stats
ORDER BY late_rank
LIMIT 10;