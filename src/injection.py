"""Task 6 - SQL injection, only on my own local test database.

The same search (number of events of a branch, by branch name) is written twice:
1. unsafe: the user's text is glued into the SQL string -> injection works
2. safe:   the text is passed as a parameter            -> the same input is just a name
The attack input only reads data (OR '1'='1'); nothing is changed or deleted.
"""
import sys

from sqlalchemy import text

import db

ATTACK = "x' OR '1'='1"


def events_by_branch_unsafe(conn, branch_name: str) -> int:
    sql = ("SELECT COUNT(*) FROM fact_event AS f "
           "JOIN dim_branch AS b ON b.branch_key = f.branch_key "
           "WHERE b.branch_name = '" + branch_name + "'")          # <- vulnerable
    return conn.exec_driver_sql(sql).scalar()


def events_by_branch_safe(conn, branch_name: str) -> int:
    sql = text("SELECT COUNT(*) FROM fact_event AS f "
               "JOIN dim_branch AS b ON b.branch_key = f.branch_key "
               "WHERE b.branch_name = :name")                      # <- parameter
    return conn.execute(sql, {"name": branch_name}).scalar()


def main(sid: int) -> dict:
    eng = db.engine(sid)
    with eng.connect() as conn:
        real = conn.execute(text("SELECT branch_name FROM dim_branch ORDER BY branch_key LIMIT 1")).scalar()
        total = conn.execute(text("SELECT COUNT(*) FROM fact_event")).scalar()
        out = {
            "real_branch": real, "total_events": total, "attack": ATTACK,
            "unsafe_real": events_by_branch_unsafe(conn, real),
            "unsafe_attack": events_by_branch_unsafe(conn, ATTACK),
            "safe_real": events_by_branch_safe(conn, real),
            "safe_attack": events_by_branch_safe(conn, ATTACK),
        }
    eng.dispose()
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    r = main(int(sys.argv[1]))
    print(f"Ümumi hadisə sayı: {r['total_events']}")
    print(f"unsafe('{r['real_branch']}') = {r['unsafe_real']}")
    print(f"unsafe(\"{r['attack']}\") = {r['unsafe_attack']}   <- injection: bütün filiallar qaytarıldı")
    print(f"safe('{r['real_branch']}')   = {r['safe_real']}")
    print(f"safe(\"{r['attack']}\")   = {r['safe_attack']}   <- parametr: belə adda filial yoxdur")
