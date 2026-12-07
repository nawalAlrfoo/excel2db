import re
import sys
import pandas as pd
from pandas.api import types as t

DATE_PATTERN = r"^\s*\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4}(\s.*)?$"


def clean_name(name, fallback):
    """'Course Name ' -> 'course_name'  (Arabic letters are kept)."""
    name = re.sub(r"\W+", "_", str(name).strip().lower()).strip("_")
    return name or fallback


def unique_names(names):
    seen, result = {}, []
    for name in names:
        seen[name] = seen.get(name, 0) + 1
        result.append(name if seen[name] == 1 else f"{name}_{seen[name]}")
    return result


def fix_types(df):
    for column in df.columns:
        col = df[column]
        values = col.dropna()
        if values.empty:
            continue
        # 1.0, 2.0, NaN  ->  1, 2, <NA>   (Excel turns ints with blanks into floats)
        if t.is_float_dtype(col) and (values == values.round()).all():
            df[column] = col.astype("Int64")
        # '2026-11-01' stored as text  ->  real date
        elif not t.is_numeric_dtype(col) and not t.is_datetime64_any_dtype(col):
            text = values.astype(str)
            if text.str.match(DATE_PATTERN).all():
                parsed = pd.to_datetime(col, errors="coerce", format="mixed", dayfirst=True)
                if parsed.notna().sum() == len(values):
                    df[column] = parsed
    return df


def load_excel(path):
    sheets = pd.read_excel(path, sheet_name=None)
    tables = {}
    for i, (name, df) in enumerate(sheets.items(), start=1):
        df = df.dropna(how="all").dropna(axis=1, how="all")   # empty rows / columns
        df.columns = unique_names(
            [clean_name(c, f"column_{j}") for j, c in enumerate(df.columns, start=1)]
        )
        tables[clean_name(name, f"table_{i}")] = fix_types(df.reset_index(drop=True))
    return tables


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "shop.xlsx"
    for name, df in load_excel(path).items():
        print(f"\n== {name} ({len(df)} rows)")
        print(dict(df.dtypes))
