"""Quick look at the data: a profile of every column."""
import numpy as np
import pandas as pd
from pandas.api import types as t


def _kind(col):
    if t.is_bool_dtype(col):
        return "text"
    if t.is_numeric_dtype(col):
        return "number"
    if t.is_datetime64_any_dtype(col):
        return "date"
    return "text"


def _plain(value):
    """numpy / pandas values -> plain Python, for JSON."""
    if value is None or (not isinstance(value, str) and pd.isna(value)):
        return None
    if isinstance(value, pd.Timestamp):
        return str(value.date()) if value == value.normalize() else str(value)
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating, float)):
        return round(float(value), 2)
    return value if isinstance(value, (int, str, bool)) else str(value)


def profile(tables):
    """{table: {"rows": n, "columns": {column: {...stats}}}}"""
    out = {}
    for name, df in tables.items():
        cols = {}
        for column in df.columns:
            col = df[column]
            values = col.dropna()
            kind = _kind(col)
            info = {"kind": kind, "missing": int(col.isna().sum()), "unique": int(values.nunique())}
            if kind == "number" and not values.empty:
                info.update(min=_plain(values.min()), max=_plain(values.max()), mean=_plain(values.astype(float).mean()))
            elif kind == "date" and not values.empty:
                info.update(first=_plain(values.min()), last=_plain(values.max()))
            elif not values.empty:
                top = values.astype(str).value_counts().head(3)
                info["top"] = [[k, int(v)] for k, v in top.items()]
            cols[column] = info
        out[name] = {"rows": int(len(df)), "columns": cols}
    return out
