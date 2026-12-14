"""Task 3 - load the CSV files into the star schema with SQLAlchemy.

Every statement that takes a value (file path, date) is parameterised
(`:name` placeholders); nothing is glued into SQL strings.
Order: staging -> dim_date -> dim_branch -> dim_item -> dim_person (+ SCD2) -> fact_event.
"""
import sys

from sqlalchemy import text

import db
import scd2

STAGE_DDL = """
CREATE TABLE stg_people  (person_id INTEGER, name VARCHAR, branch VARCHAR, plan VARCHAR);
CREATE TABLE stg_items   (item_id INTEGER, title VARCHAR, category VARCHAR, price DECIMAL(8,2));
CREATE TABLE stg_events  (event_id INTEGER, person_id INTEGER, item_id INTEGER, branch VARCHAR,
                          event_date DATE, quantity SMALLINT);
CREATE TABLE stg_changes (person_id INTEGER, new_branch VARCHAR, new_plan VARCHAR, changed_at DATE);
"""

TABLES = ["dim_date", "dim_branch", "dim_item", "dim_person", "fact_event"]


def load_staging(conn, sid: int):
    db.run_script(conn, STAGE_DDL)
    for name in ["people", "items", "events", "changes"]:
        conn.execute(text(f"INSERT INTO stg_{name} SELECT * FROM read_csv(:path, header = true)"),
                     {"path": str(db.csv_path(sid, name))})


def load_dim_date(conn):
    start, end = conn.execute(text("""
        SELECT LEAST(MIN(e.event_date), (SELECT MIN(changed_at) FROM stg_changes)),
               GREATEST(MAX(e.event_date), (SELECT MAX(changed_at) FROM stg_changes))
        FROM stg_events e""")).one()
    conn.execute(text("""
        INSERT INTO dim_date
        SELECT CAST(strftime(d, '%Y%m%d') AS INTEGER), d,
               year(d), quarter(d), month(d), day(d), isodow(d), isodow(d) IN (6, 7)
        FROM (SELECT CAST(range AS DATE) AS d
              FROM range(CAST(:start AS DATE), CAST(:end AS DATE) + INTERVAL 1 DAY, INTERVAL 1 DAY))
    """), {"start": start, "end": end})
    return start, end


def load_dimensions(conn):
    conn.execute(text("""
        INSERT INTO dim_branch (branch_name)
        SELECT branch FROM (SELECT branch FROM stg_events UNION SELECT branch FROM stg_people
                            UNION SELECT new_branch FROM stg_changes)
        ORDER BY branch"""))
    conn.execute(text("""
        INSERT INTO dim_item (item_id, title, category, price)
        SELECT item_id, title, category, price FROM stg_items ORDER BY item_id"""))
    conn.execute(text("""
        INSERT INTO dim_person (person_id, name, branch, plan, valid_from)
        SELECT person_id, name, branch, plan, CAST(:start AS DATE) FROM stg_people ORDER BY person_id"""),
                 {"start": db.DATA_START})


def load_fact(conn):
    # The person version is the one valid on the event day (valid_from <= day < valid_to).
    conn.execute(text("""
        INSERT INTO fact_event
        SELECT e.event_id,
               CAST(strftime(e.event_date, '%Y%m%d') AS INTEGER),
               p.person_sk, i.item_key, b.branch_key,
               e.quantity, i.price, e.quantity * i.price
        FROM stg_events e
        JOIN dim_person p ON p.person_id = e.person_id
                         AND e.event_date >= p.valid_from AND e.event_date < p.valid_to
        JOIN dim_item   i ON i.item_id = e.item_id
        JOIN dim_branch b ON b.branch_name = e.branch
        ORDER BY e.event_id"""))


def main(sid: int) -> dict:
    gen_output = db.generate(sid)
    db.db_path(sid).unlink(missing_ok=True)
    eng = db.engine(sid)
    with eng.begin() as conn:
        db.run_script(conn, (db.ROOT / "schema.sql").read_text(encoding="utf-8"))
        load_staging(conn, sid)
        start, end = load_dim_date(conn)
        load_dimensions(conn)
        scd_stats = scd2.apply_changes(conn)
        load_fact(conn)
        staged = {n: conn.execute(text(f"SELECT COUNT(*) FROM stg_{n}")).scalar()
                  for n in ["people", "items", "events", "changes"]}
        counts = {t: conn.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar() for t in TABLES}
    eng.dispose()
    return {"generator": gen_output, "date_range": (str(start), str(end)),
            "staged": staged, "counts": counts, "scd": scd_stats}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    info = main(int(sys.argv[1]))
    print(info["generator"])
    print("staging:", info["staged"])
    print("star schema:", info["counts"])
    print("SCD2:", info["scd"])
