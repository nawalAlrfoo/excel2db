import re
from pathlib import Path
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
                # 2026-09-02 is year-month-day; 02/09/2026 is day/month/year (as written in Jordan)
                year_first = text.str.match(r"^\s*\d{4}[-/.]").all()
                parsed = pd.to_datetime(col, errors="coerce", format="mixed", dayfirst=not year_first)
                if parsed.notna().sum() == len(values):
                    df[column] = parsed
    return df


EXCEL = {".xlsx", ".xlsm", ".xls"}
TEXT = {".csv", ".tsv", ".txt"}
SUPPORTED = EXCEL | TEXT | {".ods"}


def _read_text(path):
    """A CSV saved by Excel on Arabic Windows is often cp1256, not UTF-8."""
    for encoding in ("utf-8-sig", "cp1256"):
        try:
            return pd.read_csv(path, sep=None, engine="python", encoding=encoding)
        except UnicodeDecodeError:
            continue
    return pd.read_csv(path, sep=None, engine="python", encoding="latin-1")


def _read_sheets(path):
    """Return {sheet or file name: DataFrame} for one file."""
    path = Path(path)
    ext = path.suffix.lower()
    if ext in EXCEL:
        return pd.read_excel(path, sheet_name=None)
    if ext == ".ods":
        try:
            return pd.read_excel(path, sheet_name=None, engine="odf")
        except ImportError as e:
            raise ImportError("Reading .ods files needs odfpy: pip install odfpy") from e
    if ext in TEXT:
        return {path.stem: _read_text(path)}
    raise ValueError(f"Unsupported file type '{ext}'. Use one of: {', '.join(sorted(SUPPORTED))}")


def load_file(path):
    """Read an Excel/ODS workbook (one table per sheet), a CSV file, or a folder of such files."""
    path = Path(path)
    if path.is_dir():
        files = sorted(f for f in path.iterdir() if f.suffix.lower() in SUPPORTED and not f.name.startswith("~$"))
        if not files:
            raise FileNotFoundError(f"No Excel or CSV files in {path}")
        sheets = {}
        for f in files:
            sheets.update(_read_sheets(f))
    else:
        if not path.exists():
            raise FileNotFoundError(2, "No such file", str(path))
        sheets = _read_sheets(path)
    tables = {}
    for i, (name, df) in enumerate(sheets.items(), start=1):
        df = df.dropna(how="all").dropna(axis=1, how="all")   # empty rows / columns
        df.columns = unique_names(
            [clean_name(c, f"column_{j}") for j, c in enumerate(df.columns, start=1)]
        )
        tables[clean_name(name, f"table_{i}")] = fix_types(df.reset_index(drop=True))
    return tables


load_excel = load_file  # the original name keeps working
