import sys
from pandas.api import types as t
from loader import load_excel


def sql_type(col):
    """Guess an SQL type from a pandas column."""
    if t.is_bool_dtype(col):
        return "BOOLEAN"
    if t.is_integer_dtype(col):
        return "INTEGER"
    if t.is_float_dtype(col):
        return "DECIMAL(10, 2)"
    if t.is_datetime64_any_dtype(col):
        values = col.dropna()
        if (values == values.dt.normalize()).all():
            return "DATE"
        return "DATETIME"
    longest = col.dropna().astype(str).str.len().max()
    size = 50 if not longest or longest <= 50 else 255
    return f"VARCHAR({size})"


def create_table(name, df):
    lines = []
    for column in df.columns:
        line = f"    {column} {sql_type(df[column])}"
        if df[column].notna().all():
            line += " NOT NULL"
        lines.append(line)
    return f"CREATE TABLE {name} (\n" + ",\n".join(lines) + "\n);"


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "shop.xlsx"
    for name, df in load_excel(path).items():
        print(create_table(name, df))
        print()
