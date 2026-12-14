-- Task 5b: top-3 items of every month by number of events.
-- DENSE_RANK: items with equal counts share a rank and no rank number is skipped,
-- so "top-3" always means the three highest counts, ties included.
-- QUALIFY filters on the window result without a subquery (DuckDB).
WITH item_month AS (
    SELECT d.year, d.month, i.title,
           COUNT(*)       AS events,
           SUM(f.revenue) AS revenue
    FROM fact_event AS f
    JOIN dim_item AS i ON i.item_key = f.item_key
    JOIN dim_date AS d ON d.date_key = f.date_key
    GROUP BY d.year, d.month, i.title
)
SELECT year, month, title, events, revenue,
       DENSE_RANK() OVER (PARTITION BY year, month ORDER BY events DESC) AS rnk
FROM item_month
QUALIFY rnk <= 3
ORDER BY year, month, rnk, title
