-- B2: Inside each city, which dark-store cluster has the worst late rate?
WITH cluster_stats AS (
    SELECT city,
           cluster,
           COUNT(*) AS orders,
           SUM(delivery_minutes > 10) AS late_orders,
           AVG(delivery_minutes > 10) AS late_rate
    FROM orders_clean
    WHERE status = 'delivered'
    GROUP BY city, cluster
)
SELECT city,
       cluster,
       orders,
       late_orders,
       ROUND(100.0 * (1 - late_rate), 2) AS compliance_pct,
       DENSE_RANK() OVER (PARTITION BY city ORDER BY late_rate DESC) AS worst_rank
FROM cluster_stats
ORDER BY city, worst_rank;
