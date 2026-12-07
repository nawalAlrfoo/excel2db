import sys
from pandas.api import types as t
from loader import load_excel


def find_primary_key(name, df):
    """Return the column that looks like this table's primary key, or None."""
    candidates = []
    for column in df.columns:
        col = df[column]
        if col.isna().any() or not col.is_unique:
            continue
        score = 0
        if column == "id":
            score += 3
        elif column in (f"{name}_id", f"{name.rstrip('s')}_id"):
            score += 2
        elif column.endswith("id"):
            score += 1
        if t.is_integer_dtype(col):
            score += 1
        candidates.append((score, column))
    if not candidates:
        return None
    score, column = max(candidates)
    return column if score >= 2 else None


def name_matches(column, table):
    """customer_id -> customers / customer"""
    base = column[:-3] if column.endswith("_id") else column
    return table in (base, base + "s", base + "es")


def find_foreign_keys(tables, primary_keys):
    """Return a list of (table, column, ref_table, ref_column, kind)."""
    relations = []
    for name, df in tables.items():
        for column in df.columns:
            if column == primary_keys.get(name):
                continue
            values = df[column].dropna()
            if values.empty or not column.endswith("_id"):
                continue
            matches = []
            for ref_name, ref_df in tables.items():
                ref_pk = primary_keys.get(ref_name)
                if ref_name == name or ref_pk is None:
                    continue
                if values.isin(ref_df[ref_pk]).all():
                    matches.append((name_matches(column, ref_name), ref_name, ref_pk))
            if not matches:
                continue
            _, ref_name, ref_pk = max(matches)
            kind = "one-to-one" if values.is_unique else "one-to-many"
            relations.append((name, column, ref_name, ref_pk, kind))
    return relations


def detect(tables):
    primary_keys = {name: find_primary_key(name, df) for name, df in tables.items()}
    return primary_keys, find_foreign_keys(tables, primary_keys)


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "shop.xlsx"
    pks, fks = detect(load_excel(path))
    print("Primary keys:")
    for table, pk in pks.items():
        print(f"  {table}.{pk}")
    print("Relationships:")
    for table, column, ref_table, ref_column, kind in fks:
        print(f"  {table}.{column} -> {ref_table}.{ref_column} ({kind})")
