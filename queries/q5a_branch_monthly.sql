-- Task 5a: events and revenue per branch per month (CTE).
-- Branch = where the event happened (fact_event.branch_key).
WITH monthly AS (
    SELECT b.branch_name, d.year, d.month,
           COUNT(*)       AS events,
           SUM(f.revenue) AS revenue
    FROM fact_event AS f
    JOIN dim_branch AS b ON b.branch_key = f.branch_key
    JOIN dim_date   AS d ON d.date_key = f.date_key
    GROUP BY b.branch_name, d.year, d.month
)
SELECT branch_name, year, month, events, revenue
FROM monthly
ORDER BY branch_name, year, month
