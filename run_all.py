"""Run the whole week-3 pipeline for one student ID.

Usage: python run_all.py <ID>

1. gen_w3.py <ID> -> data/<domain>_*_<ID>.csv
2. schema.sql + load (staging, dim_date, dimensions, SCD2, fact) -> data/w3_<ID>.duckdb
3. every query in queries/ -> results/*.csv, EXPLAIN ANALYZE before/after indexes
4. SQL injection demo
5. REPORT.md and DECISIONS.md with this ID's numbers
"""
import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

import db  # noqa: E402
import injection  # noqa: E402
import load  # noqa: E402
import queries  # noqa: E402
import report  # noqa: E402


def main(sid: int):
    sys.stdout.reconfigure(encoding="utf-8")
    L = load.main(sid)
    print(f"[1-3] {L['generator']}")
    print(f"      star schema: {L['counts']}")
    print(f"[4]   SCD2: {L['scd']}")
    Q = queries.main(sid)
    print(f"[5]   {len(Q['results'])} queries -> results/, slowest: {Q['slowest']} "
          f"({Q['time_before_ms']:.1f} -> {Q['time_after_ms']:.1f} ms with indexes)")
    I = injection.main(sid)
    print(f"[6]   injection: unsafe={I['unsafe_attack']}, safe={I['safe_attack']}")
    branches = ast.literal_eval(L["generator"].split("filiallar:")[1].strip())
    report.write_all(ROOT, dict(sid=sid, load=L, queries=Q, injection=I, branches=branches))
    print("[7]   REPORT.md, DECISIONS.md")


if __name__ == "__main__":
    if len(sys.argv) != 2 or not sys.argv[1].isdigit():
        sys.exit("Usage: python run_all.py <ID>")
    main(int(sys.argv[1]))
