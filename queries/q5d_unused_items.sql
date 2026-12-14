-- Task 5d: items that never appear in fact_event (anti-join with NOT EXISTS).
SELECT i.item_id, i.title, i.category, i.price
FROM dim_item AS i
WHERE NOT EXISTS (
    SELECT 1 FROM fact_event AS f WHERE f.item_key = i.item_key
)
ORDER BY i.item_id
