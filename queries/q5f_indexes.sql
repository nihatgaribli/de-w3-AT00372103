-- Task 5f: indexes created between the two EXPLAIN ANALYZE runs of the slowest query.
-- They cover the join columns used by the queries above.
CREATE INDEX idx_fact_person ON fact_event (person_sk);
CREATE INDEX idx_fact_item ON fact_event (item_key);
CREATE INDEX idx_fact_date ON fact_event (date_key);
CREATE INDEX idx_person_id ON dim_person (person_id)
