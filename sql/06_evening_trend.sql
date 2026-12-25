-- E3 (X3): Does the week 1 to 4 fall come from more Evening orders or worse Evening compliance?
WITH tagged AS (
    SELECT CAST(STRFTIME('%W', order_ts) AS INTEGER) - 43 AS week,
           CAST(STRFTIME('%H', order_ts) AS INTEGER) BETWEEN 19 AND 21 AS is_evening,
           delivery_minutes <= 10 AS on_time
    FROM orders_clean
    WHERE status = 'delivered'
)
SELECT week,
       COUNT(*) AS orders,
       ROUND(100.0 * AVG(is_evening), 2) AS evening_share_pct,
       ROUND(100.0 * AVG(CASE WHEN is_evening = 1 THEN on_time END), 2) AS evening_compliance_pct,
       ROUND(100.0 * AVG(CASE WHEN is_evening = 0 THEN on_time END), 2) AS other_compliance_pct,
       ROUND(100.0 * AVG(on_time), 2) AS compliance_pct
FROM tagged
GROUP BY week
ORDER BY week;
