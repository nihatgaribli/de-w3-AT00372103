-- Task 5c: month-over-month revenue growth per branch (LAG).
-- The first month of each branch has no previous month, so growth is NULL.
WITH monthly AS (
    SELECT b.branch_name, d.year, d.month, SUM(f.revenue) AS revenue
    FROM fact_event AS f
    JOIN dim_branch AS b ON b.branch_key = f.branch_key
    JOIN dim_date   AS d ON d.date_key = f.date_key
    GROUP BY b.branch_name, d.year, d.month
)
SELECT branch_name, year, month, revenue,
       LAG(revenue) OVER w AS prev_revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER w) / LAG(revenue) OVER w, 2) AS growth_pct
FROM monthly
WINDOW w AS (PARTITION BY branch_name ORDER BY year, month)
ORDER BY branch_name, year, month
