import re
import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
from .loader import load_excel
from .review import build_plan, load_plan, plan_path, check_plan

# name: (opening quote, closing quote)
QUOTES = {
    "mysql": ("`", "`"),
    "mariadb": ("`", "`"),
    "postgresql": ('"', '"'),
    "sqlite": ('"', '"'),
    "mssql": ("[", "]"),
    "oracle": ('"', '"'),
}
DIALECTS = sorted(QUOTES)
# rows per INSERT statement (SQL Server accepts at most 1000; Oracle has no multi-row VALUES)
BATCH = {"mssql": 1000, "oracle": 1}


def quote(name, dialect):
    """Quote names so 'order', 'group' or Arabic names never break the SQL."""
    left, right = QUOTES[dialect]
    return f"{left}{str(name).replace(right, right + right)}{right}"


def map_type(sql_type, dialect):
    """The plan keeps general types (INTEGER, DECIMAL(10, 2), VARCHAR(50), DATE, DATETIME, BOOLEAN).
    Turn them into what each database calls them. Unknown types are kept as written."""
    t = sql_type.strip()
    up = t.upper()
    size = re.match(r"^(N?VARCHAR2?|DECIMAL|NUMERIC)\s*(\(.*\))$", up)
    if dialect == "postgresql":
        return {"DATETIME": "TIMESTAMP"}.get(up, t)
    if dialect == "mssql":
        if size and size.group(1).endswith("CHAR"):
            return f"NVARCHAR{size.group(2)}"
        return {"INTEGER": "INT", "DATETIME": "DATETIME2", "BOOLEAN": "BIT", "TEXT": "NVARCHAR(MAX)"}.get(up, t)
    if dialect == "oracle":
        if size and size.group(1).endswith("CHAR"):
            return f"NVARCHAR2{size.group(2)}"
        if size:
            return f"NUMBER{size.group(2)}"
        return {"INTEGER": "NUMBER(10)", "DATETIME": "TIMESTAMP", "BOOLEAN": "NUMBER(1)", "TEXT": "NCLOB"}.get(up, t)
    return t


def table_order(tables, fks):
    """Put referenced tables before the tables that point to them."""
    needs = {name: {ref for t, _, ref, _ in fks if t == name and ref != name} for name in tables}
    ordered = []
    while len(ordered) < len(tables):
        ready = [n for n in tables if n not in ordered and needs[n] <= set(ordered)]
        if not ready:  # circular references: just add the rest
            ready = [n for n in tables if n not in ordered]
        ordered.extend(ready)
    return ordered


def create_table(name, df, info, fks, dialect):
    q = lambda n: quote(n, dialect)
    lines = []
    for column in df.columns:
        line = f"    {q(column)} {map_type(info['columns'][column], dialect)}"
        if df[column].notna().all():
            line += " NOT NULL"
        lines.append(line)
    if info["primary_key"]:
        lines.append(f"    PRIMARY KEY ({', '.join(q(k) for k in info['primary_key'])})")
    for table, column, ref_table, ref_column in fks:
        if table == name:
            lines.append(f"    FOREIGN KEY ({q(column)}) REFERENCES {q(ref_table)}({q(ref_column)})")
    end = ") DEFAULT CHARSET=utf8mb4;" if dialect in ("mysql", "mariadb") else ");"  # Arabic text
    return f"CREATE TABLE {q(name)} (\n" + ",\n".join(lines) + "\n" + end


def sql_value(value, dialect="mysql"):
    if pd.isna(value):
        return "NULL"
    if isinstance(value, (bool, np.bool_)):
        if dialect in ("mssql", "oracle"):
            return "1" if value else "0"
        return "TRUE" if value else "FALSE"
    if isinstance(value, (int, np.integer)):
        return str(int(value))
    if isinstance(value, (float, np.floating)):
        return str(float(value))
    if isinstance(value, pd.Timestamp):
        text = str(value.date()) if value == value.normalize() else value.strftime("%Y-%m-%d %H:%M:%S")
        if dialect == "oracle":
            return f"DATE '{text}'" if value == value.normalize() else f"TIMESTAMP '{text}'"
        return f"'{text}'"
    text = str(value).replace("'", "''")
    return f"N'{text}'" if dialect in ("mssql", "oracle") else f"'{text}'"


def insert_rows(name, df, dialect):
    columns = ", ".join(quote(c, dialect) for c in df.columns)
    head = f"INSERT INTO {quote(name, dialect)} ({columns}) VALUES"
    rows = [f"({', '.join(sql_value(v, dialect) for v in row)})" for row in df.itertuples(index=False)]
    size = BATCH.get(dialect, 1000)
    if size == 1:
        return "\n".join(f"{head} {r};" for r in rows)
    chunks = [rows[i:i + size] for i in range(0, len(rows), size)]
    return "\n\n".join(head + "\n" + ",\n".join("    " + r for r in c) + ";" for c in chunks)


def to_sql(tables, dialect="mysql", plan=None):
    plan = plan or build_plan(tables)
    fks = [(r["table"], r["column"], *r["references"].split(".", 1))
           for r in plan["relationships"]]
    order = table_order(tables, fks)
    parts = [create_table(n, tables[n], plan["tables"][n], fks, dialect) for n in order]
    parts += [insert_rows(n, tables[n], dialect) for n in order if not tables[n].empty]
    return "\n\n".join(parts) + "\n"


def to_sqlite(tables, db_path, plan=None):
    """Create a ready SQLite database file (an old file with the same name is replaced)."""
    sql = to_sql(tables, "sqlite", plan)
    Path(db_path).unlink(missing_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(sql)
