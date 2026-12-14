"""Run any SQL against the week-3 database and print the result.

Handy during the oral defense, when a query has to be changed on the spot.
Usage:
    python src/sql.py <ID> queries/q5b_top3_items_per_month.sql
    python src/sql.py <ID> "SELECT COUNT(*) FROM fact_event"
"""
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import text

import db


def main(sid: int, arg: str):
    path = Path(arg)
    sql = path.read_text(encoding="utf-8") if path.suffix == ".sql" and path.exists() else arg
    eng = db.engine(sid)
    with eng.connect() as conn:
        res = conn.execute(text(sql))
        df = pd.DataFrame(res.fetchall(), columns=list(res.keys())) if res.returns_rows else None
    eng.dispose()
    if df is None:
        print("OK")
    else:
        pd.set_option("display.width", 200)
        print(df.to_string(index=False, max_rows=40))
        print(f"({len(df)} sətir)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(int(sys.argv[1]), sys.argv[2])
