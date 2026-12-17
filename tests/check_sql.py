"""Load the cleaned CSV with sql/create_tables.sql and run every query of sql/analysis_queries.sql.

DuckDB is used as a lightweight stand-in for PostgreSQL in CI (same syntax for these queries).
"""
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
con = duckdb.connect()
con.execute((ROOT / "sql/create_tables.sql").read_text(encoding="utf-8"))
con.execute(f"COPY sales FROM '{(ROOT / 'data/cleaned_superstore.csv').as_posix()}' (FORMAT csv, HEADER true)")
assert con.execute("SELECT COUNT(*) FROM sales").fetchone()[0] == 9800

sql = (ROOT / "sql/analysis_queries.sql").read_text(encoding="utf-8")
sql = "\n".join(line for line in sql.splitlines() if not line.strip().startswith("--"))
queries = [q.strip() for q in sql.split(";") if q.strip()]
for i, query in enumerate(queries, 1):
    rows = con.execute(query).fetchall()
    assert rows, f"query {i} returned no rows"
print(f"{len(queries)} queries OK")
