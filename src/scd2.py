"""Task 4 - apply the changes file to dim_person as SCD type 2.

For every change, in date order (file order breaks ties):
- same branch and plan as the current version  -> nothing changes (no-op)
- current version started the same day         -> overwrite that version in place
  (a version of zero days would break CHECK valid_from < valid_to)
- otherwise: close the current version (valid_to = changed_at, is_current = false)
  and insert a new current version starting on changed_at.
All statements are parameterised.
"""
from sqlalchemy import text

CURRENT = text("""
    SELECT person_sk, name, branch, plan, valid_from
    FROM dim_person WHERE person_id = :pid AND is_current""")
CLOSE = text("""
    UPDATE dim_person SET valid_to = :day, is_current = FALSE WHERE person_sk = :sk""")
INSERT = text("""
    INSERT INTO dim_person (person_id, name, branch, plan, valid_from)
    VALUES (:pid, :name, :branch, :plan, :day)""")
OVERWRITE = text("""
    UPDATE dim_person SET branch = :branch, plan = :plan WHERE person_sk = :sk""")


def apply_changes(conn) -> dict:
    changes = conn.execute(text("""
        SELECT person_id, new_branch, new_plan, changed_at
        FROM (SELECT *, row_number() OVER () AS file_order FROM stg_changes)
        ORDER BY changed_at, file_order""")).all()
    stats = {"changes": len(changes), "new_versions": 0, "same_day_overwrite": 0, "no_op": 0}
    for pid, branch, plan, day in changes:
        sk, name, cur_branch, cur_plan, valid_from = conn.execute(CURRENT, {"pid": pid}).one()
        if (branch, plan) == (cur_branch, cur_plan):
            stats["no_op"] += 1
        elif valid_from == day:
            conn.execute(OVERWRITE, {"branch": branch, "plan": plan, "sk": sk})
            stats["same_day_overwrite"] += 1
        else:
            conn.execute(CLOSE, {"day": day, "sk": sk})
            conn.execute(INSERT, {"pid": pid, "name": name, "branch": branch, "plan": plan, "day": day})
            stats["new_versions"] += 1
    stats["people_with_changes"] = conn.execute(text(
        "SELECT COUNT(*) FROM (SELECT person_id FROM dim_person GROUP BY person_id HAVING COUNT(*) > 1)")).scalar()
    return stats
