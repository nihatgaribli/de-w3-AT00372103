-- Task 5e: revenue per person's branch, two ways.
-- SCD2: the branch of the version valid on the event day (history as it was).
-- SCD1: the person's current branch for every event (history rewritten).
WITH scd2 AS (
    SELECT v.branch, SUM(f.revenue) AS revenue_scd2
    FROM fact_event AS f
    JOIN dim_person AS v ON v.person_sk = f.person_sk
    GROUP BY v.branch
),
scd1 AS (
    SELECT cur.branch, SUM(f.revenue) AS revenue_scd1
    FROM fact_event AS f
    JOIN dim_person AS v   ON v.person_sk = f.person_sk
    JOIN dim_person AS cur ON cur.person_id = v.person_id AND cur.is_current
    GROUP BY cur.branch
)
SELECT COALESCE(a.branch, b.branch) AS branch,
       a.revenue_scd2,
       b.revenue_scd1,
       b.revenue_scd1 - a.revenue_scd2 AS difference
FROM scd2 AS a
FULL JOIN scd1 AS b ON b.branch = a.branch
ORDER BY branch
