-- B1: Which part of the day has the lowest compliance?
WITH tagged AS (
    SELECT delivery_minutes,
           CASE
               WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 7 AND 10 THEN '1 Morning'
               WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 11 AND 14 THEN '2 Midday'
               WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 15 AND 18 THEN '3 Afternoon'
               WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 19 AND 21 THEN '4 Evening'
               ELSE '5 Night'
           END AS day_part
    FROM orders_clean
    WHERE status = 'delivered'
)
SELECT day_part,
       COUNT(*) AS orders,
       SUM(delivery_minutes > 10) AS late_orders,
       ROUND(100.0 * AVG(delivery_minutes <= 10), 2) AS compliance_pct
FROM tagged
GROUP BY day_part
ORDER BY day_part;
