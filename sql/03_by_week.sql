-- A3: Is compliance falling from week 1 to week 4? (%W gives 44 to 47, so subtract 43)
SELECT CAST(STRFTIME('%W', order_ts) AS INTEGER) - 43 AS week,
       COUNT(*) AS orders,
       SUM(delivery_minutes <= 10) AS on_time,
       ROUND(100.0 * AVG(delivery_minutes <= 10), 2) AS compliance_pct
FROM orders_clean
WHERE status = 'delivered'
GROUP BY week
ORDER BY week;
