import sys
import pandas as pd

def load_excel(path):
    sheets = pd.read_excel(path, sheet_name=None)
    tables = {}
    for name, df in sheets.items():
        df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
        tables[name.strip().lower()] = df
    return tables

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "shop.xlsx"
    for name, df in load_excel(path).items():
        print(f"\n== {name} ({len(df)} rows)")
        print(dict(df.dtypes))
