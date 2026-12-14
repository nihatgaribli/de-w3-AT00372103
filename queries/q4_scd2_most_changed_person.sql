-- Task 4: all versions of the person with the most SCD2 versions.
-- Ties are broken by the smaller person_id.
WITH version_counts AS (
    SELECT person_id, COUNT(*) AS n_versions
    FROM dim_person
    GROUP BY person_id
),
top_person AS (
    SELECT person_id
    FROM version_counts
    ORDER BY n_versions DESC, person_id
    LIMIT 1
)
SELECT p.person_sk, p.person_id, p.name, p.branch, p.plan,
       p.valid_from, p.valid_to, p.is_current
FROM dim_person AS p
JOIN top_person AS t ON t.person_id = p.person_id
ORDER BY p.valid_from
