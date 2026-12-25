-- A3: What share of all delivered orders arrived within 10 minutes?
SELECT COUNT(*) AS orders,
       SUM(delivery_minutes <= 10) AS on_time,
       ROUND(100.0 * AVG(delivery_minutes <= 10), 2) AS compliance_pct
FROM orders_clean
WHERE status = 'delivered';
