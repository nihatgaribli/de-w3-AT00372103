"""Task 5 - run every query in queries/, time it, save the result,
then EXPLAIN ANALYZE the slowest one before and after creating indexes."""
import sys
import time

import pandas as pd
from sqlalchemy import text

import db

QUERY_FILES = [
    "q4_scd2_most_changed_person.sql",
    "q5a_branch_monthly.sql",
    "q5b_top3_items_per_month.sql",
    "q5c_branch_growth.sql",
    "q5d_unused_items.sql",
    "q5e_branch_revenue_scd2_vs_scd1.sql",
]
RUNS = 5


def run(conn, sql: str) -> pd.DataFrame:
    res = conn.execute(text(sql))
    return pd.DataFrame(res.fetchall(), columns=list(res.keys()))


def timed(conn, sql: str) -> float:
    times = []
    for _ in range(RUNS):
        t0 = time.perf_counter()
        conn.execute(text(sql)).fetchall()
        times.append(time.perf_counter() - t0)
    return sum(times) / len(times) * 1000  # ms


def explain(conn, sql: str) -> str:
    rows = conn.execute(text("EXPLAIN ANALYZE " + sql)).fetchall()
    return "\n".join(str(r[-1]) for r in rows)


def main(sid: int) -> dict:
    db.RESULTS.mkdir(exist_ok=True)
    eng = db.engine(sid)
    out = {"results": {}, "times_ms": {}}
    with eng.begin() as conn:
        for name in QUERY_FILES:
            sql = db.read_query(name)
            df = run(conn, sql)
            df.to_csv(db.RESULTS / f"{name[:-4]}_{sid}.csv", index=False, encoding="utf-8")
            out["results"][name] = df
            out["times_ms"][name] = timed(conn, sql)

        # RANK vs DENSE_RANK: how many rows would RANK return for top-3?
        rank_sql = db.read_query("q5b_top3_items_per_month.sql").replace("DENSE_RANK()", "RANK()")
        out["rank_rows"] = len(run(conn, rank_sql))

        # Unused items check: how many distinct items have at least one event?
        out["used_items"] = conn.execute(text("SELECT COUNT(DISTINCT item_key) FROM fact_event")).scalar()

        # 5f: slowest query, EXPLAIN ANALYZE before and after the indexes.
        slowest = max(out["times_ms"], key=out["times_ms"].get)
        sql = db.read_query(slowest)
        out["slowest"] = slowest
        out["explain_before"] = explain(conn, sql)
        out["time_before_ms"] = timed(conn, sql)
        db.run_script(conn, db.read_query("q5f_indexes.sql"))
        out["explain_after"] = explain(conn, sql)
        out["time_after_ms"] = timed(conn, sql)
        out["indexes"] = [r[0] for r in conn.execute(text(
            "SELECT index_name FROM duckdb_indexes() ORDER BY index_name")).fetchall()]
        db.run_script(conn, "DROP INDEX idx_fact_person; DROP INDEX idx_fact_item; "
                            "DROP INDEX idx_fact_date; DROP INDEX idx_person_id")
    eng.dispose()
    (db.RESULTS / f"explain_before_{sid}.txt").write_text(out["explain_before"], encoding="utf-8")
    (db.RESULTS / f"explain_after_{sid}.txt").write_text(out["explain_after"], encoding="utf-8")
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pd.set_option("display.width", 200)
    res = main(int(sys.argv[1]))
    for name, df in res["results"].items():
        print(f"\n-- {name}  ({res['times_ms'][name]:.1f} ms, {len(df)} rows)")
        print(df.head(10).to_string(index=False))
    print(f"\nslowest: {res['slowest']}  before {res['time_before_ms']:.1f} ms, after {res['time_after_ms']:.1f} ms")
