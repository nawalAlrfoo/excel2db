import sys
import pandas as pd
from loader import load_excel
from schema import sql_type
from relations import detect


def table_order(tables, fks):
    """Put referenced tables before the tables that point to them."""
    needs = {name: {ref for t, _, ref, _, _ in fks if t == name} for name in tables}
    ordered = []
    while len(ordered) < len(tables):
        ready = [n for n in tables if n not in ordered and needs[n] <= set(ordered)]
        if not ready:  # circular references: just add the rest
            ready = [n for n in tables if n not in ordered]
        ordered.extend(ready)
    return ordered


def create_table(name, df, pk, fks):
    lines = []
    for column in df.columns:
        line = f"    {column} {sql_type(df[column])}"
        if df[column].notna().all():
            line += " NOT NULL"
        lines.append(line)
    if pk:
        lines.append(f"    PRIMARY KEY ({pk})")
    for table, column, ref_table, ref_column, _ in fks:
        if table == name:
            lines.append(f"    FOREIGN KEY ({column}) REFERENCES {ref_table}({ref_column})")
    return f"CREATE TABLE {name} (\n" + ",\n".join(lines) + "\n);"


def sql_value(value):
    if pd.isna(value):
        return "NULL"
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, pd.Timestamp):
        if value == value.normalize():
            return f"'{value.date()}'"
        return f"'{value}'"
    text = str(value).replace("'", "''")
    return f"'{text}'"


def insert_rows(name, df):
    columns = ", ".join(df.columns)
    rows = []
    for row in df.itertuples(index=False):
        values = ", ".join(sql_value(v) for v in row)
        rows.append(f"    ({values})")
    return f"INSERT INTO {name} ({columns}) VALUES\n" + ",\n".join(rows) + ";"


def to_sql(tables):
    pks, fks = detect(tables)
    parts = []
    for name in table_order(tables, fks):
        parts.append(create_table(name, tables[name], pks[name], fks))
    for name in table_order(tables, fks):
        if not tables[name].empty:
            parts.append(insert_rows(name, tables[name]))
    return "\n\n".join(parts) + "\n"


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "shop.xlsx"
    out = sys.argv[2] if len(sys.argv) > 2 else "output.sql"
    sql = to_sql(load_excel(path))
    with open(out, "w", encoding="utf-8") as f:
        f.write(sql)
    print(sql)
    print(f"Saved to {out}")
