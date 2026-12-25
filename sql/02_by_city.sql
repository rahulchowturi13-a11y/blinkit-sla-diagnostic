-- A3: How does compliance compare between the two cities?
SELECT city,
       COUNT(*) AS orders,
       SUM(delivery_minutes <= 10) AS on_time,
       ROUND(100.0 * AVG(delivery_minutes <= 10), 2) AS compliance_pct
FROM orders_clean
WHERE status = 'delivered'
GROUP BY city
ORDER BY city;
