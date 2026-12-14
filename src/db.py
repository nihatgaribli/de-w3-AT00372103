"""Paths, the SQLAlchemy engine and small helpers shared by all steps."""
import os
import subprocess
import sys
from pathlib import Path

from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"          # raw CSV + DuckDB file (git-ignored)
RESULTS = ROOT / "results"    # small result files (committed)
QUERIES = ROOT / "queries"

DOMAINS = {  # same order as in gen_w3.py: domains[sid % 4]
    0: ("kitabxana", "oxucu", "kitab", "götürmə"),
    1: ("kinoteatr", "tamaşaçı", "film", "bilet"),
    2: ("fitnes", "üzv", "məşq", "ziyarət"),
    3: ("onlayn_kurs", "tələbə", "kurs", "qeydiyyat"),
}
DATA_START = "2026-01-01"  # first day of the data; first SCD2 version starts here


def domain(sid: int):
    return DOMAINS[sid % 4]


def csv_path(sid: int, name: str) -> Path:
    return DATA / f"{domain(sid)[0]}_{name}_{sid}.csv"


def db_path(sid: int) -> Path:
    return DATA / f"w3_{sid}.duckdb"


def engine(sid: int):
    return create_engine(f"duckdb:///{db_path(sid).as_posix()}")


def generate(sid: int) -> str:
    """Run gen_w3.py in data/ and return what it prints (domain and branches)."""
    DATA.mkdir(exist_ok=True)
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    out = subprocess.run([sys.executable, str(ROOT / "gen_w3.py"), str(sid)], cwd=DATA,
                         check=True, env=env, capture_output=True, text=True, encoding="utf-8")
    return out.stdout.strip()


def read_query(name: str) -> str:
    return (QUERIES / name).read_text(encoding="utf-8")


def run_script(conn, sql: str):
    """Run a file with several ';'-separated statements (DDL only, no parameters)."""
    for stmt in sql.split(";"):
        body = "\n".join(line for line in stmt.splitlines() if not line.strip().startswith("--")).strip()
        if body:
            conn.execute(text(body))
