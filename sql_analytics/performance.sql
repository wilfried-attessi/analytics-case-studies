-- One row per quarter and category, including quarters with no orders.
WITH RECURSIVE
quarters(q) AS (
    VALUES(1)
    UNION ALL SELECT q + 1 FROM quarters WHERE q < 4
),
grid AS (
    SELECT q, category FROM quarters CROSS JOIN categories
),
history AS (
    SELECT *,
           MIN(day) OVER (PARTITION BY buyer_id) AS first_day
    FROM orders
),
year_orders AS (
    SELECT *,
           1 + (CAST(strftime('%m', day) AS INTEGER) - 1) / 3 AS q
    FROM history
    WHERE day >= :year || '-01-01' AND day <= :year || '-12-31'
),
summary AS (
    SELECT g.q, g.category,
           COUNT(o.order_id) AS orders,
           COALESCE(SUM(o.sales), 0) AS sales,
           COALESCE(SUM(o.sales - o.cost), 0) AS profit,
           COUNT(DISTINCT o.buyer_id) AS buyers,
           COUNT(DISTINCT CASE
               WHEN o.first_day < printf('%04d-%02d-01', :year, 3*g.q-2)
               THEN o.buyer_id END) AS returning_buyers
    FROM grid g
    LEFT JOIN year_orders o USING (q, category)
    GROUP BY g.q, g.category
),
performance AS (
    SELECT *,
           LAG(sales) OVER (PARTITION BY category ORDER BY q) AS prior_sales,
           SUM(profit) OVER (PARTITION BY category ORDER BY q
                             ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS ytd_profit,
           DENSE_RANK() OVER (PARTITION BY q ORDER BY profit DESC) AS profit_rank
    FROM summary
)
SELECT *,
       ROUND(100.0 * profit / NULLIF(sales, 0), 2) AS margin_pct,
       ROUND(100.0 * (sales - prior_sales) / NULLIF(prior_sales, 0), 2) AS growth_pct,
       ROUND(100.0 * returning_buyers / NULLIF(buyers, 0), 2) AS returning_pct
FROM performance
ORDER BY q, profit_rank, category;
