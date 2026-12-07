import sqlite3
import numpy as np
import pandas as pd
from .loader import load_excel
from .review import build_plan, load_plan, plan_path, check_plan

QUOTES = {"mysql": "`", "postgresql": '"', "sqlite": '"'}


def quote(name, dialect):
    """Quote names so 'order', 'group' or Arabic names never break the SQL."""
    q = QUOTES[dialect]
    return f"{q}{name}{q}"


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
        line = f"    {q(column)} {info['columns'][column]}"
        if df[column].notna().all():
            line += " NOT NULL"
        lines.append(line)
    if info["primary_key"]:
        lines.append(f"    PRIMARY KEY ({', '.join(q(k) for k in info['primary_key'])})")
    for table, column, ref_table, ref_column in fks:
        if table == name:
            lines.append(f"    FOREIGN KEY ({q(column)}) REFERENCES {q(ref_table)}({q(ref_column)})")
    end = ") DEFAULT CHARSET=utf8mb4;" if dialect == "mysql" else ");"  # Arabic text
    return f"CREATE TABLE {q(name)} (\n" + ",\n".join(lines) + "\n" + end


def sql_value(value):
    if pd.isna(value):
        return "NULL"
    if isinstance(value, (bool, np.bool_)):
        return "TRUE" if value else "FALSE"
    if isinstance(value, (int, np.integer)):
        return str(int(value))
    if isinstance(value, (float, np.floating)):
        return str(float(value))
    if isinstance(value, pd.Timestamp):
        if value == value.normalize():
            return f"'{value.date()}'"
        return f"'{value}'"
    text = str(value).replace("'", "''")
    return f"'{text}'"


def insert_rows(name, df, dialect):
    columns = ", ".join(quote(c, dialect) for c in df.columns)
    rows = []
    for row in df.itertuples(index=False):
        values = ", ".join(sql_value(v) for v in row)
        rows.append(f"    ({values})")
    return f"INSERT INTO {quote(name, dialect)} ({columns}) VALUES\n" + ",\n".join(rows) + ";"


def to_sql(tables, dialect="mysql", plan=None):
    plan = plan or build_plan(tables)
    fks = [(r["table"], r["column"], *r["references"].split(".", 1))
           for r in plan["relationships"]]
    order = table_order(tables, fks)
    parts = [create_table(n, tables[n], plan["tables"][n], fks, dialect) for n in order]
    parts += [insert_rows(n, tables[n], dialect) for n in order if not tables[n].empty]
    return "\n\n".join(parts) + "\n"


def to_sqlite(tables, db_path, plan=None):
    """Create a ready SQLite database file."""
    sql = to_sql(tables, "sqlite", plan)
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(sql)
