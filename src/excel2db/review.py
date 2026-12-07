"""Step 1: detect keys/relationships and save them to a plan file
the developer can read and edit before exporting."""
import json
import sys
from pathlib import Path
from loader import load_excel
from schema import sql_type
from relations import detect


def plan_path(excel_path):
    """shop.xlsx -> shop.plan.json"""
    p = Path(excel_path)
    return p.with_name(p.stem + ".plan.json")


def build_plan(tables):
    pks, fks = detect(tables)
    plan = {"tables": {}, "relationships": []}
    for name, df in tables.items():
        pk = pks[name]
        plan["tables"][name] = {
            "primary_key": list(pk) if isinstance(pk, tuple) else ([pk] if pk else []),
            "columns": {c: sql_type(df[c]) for c in df.columns},
        }
    for table, column, ref_table, ref_column, kind in fks:
        plan["relationships"].append({
            "table": table, "column": column,
            "references": f"{ref_table}.{ref_column}", "kind": kind,
        })
    return plan


def save_plan(plan, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)


def load_plan(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def check_plan(plan, tables):
    """Return a list of problems (empty list = plan is fine)."""
    problems = []
    for name, info in plan["tables"].items():
        if name not in tables:
            problems.append(f"table '{name}' is not in the Excel file")
            continue
        for col in info["primary_key"]:
            if col not in tables[name].columns:
                problems.append(f"{name}: primary key column '{col}' does not exist")
        if info["primary_key"]:
            if tables[name].duplicated(subset=info["primary_key"]).any():
                problems.append(f"{name}: primary key {info['primary_key']} has duplicate values")
    for rel in plan["relationships"]:
        table, column = rel["table"], rel["column"]
        ref_table, ref_column = rel["references"].split(".", 1)
        if table not in tables or column not in tables[table].columns:
            problems.append(f"{table}.{column} does not exist")
            continue
        if ref_table not in tables or ref_column not in tables[ref_table].columns:
            problems.append(f"{rel['references']} does not exist")
            continue
        values = tables[table][column].dropna()
        missing = values[~values.isin(tables[ref_table][ref_column])].unique()
        if len(missing):
            shown = ", ".join(str(v) for v in missing[:5])
            problems.append(f"{table}.{column} has values not found in {rel['references']}: {shown}")
    return problems


def print_plan(plan):
    print("Primary keys:")
    for name, info in plan["tables"].items():
        print(f"  {name}: {', '.join(info['primary_key']) or '(none)'}")
    print("Relationships:")
    for rel in plan["relationships"]:
        print(f"  {rel['table']}.{rel['column']} -> {rel['references']} ({rel['kind']})")


if __name__ == "__main__":
    excel = sys.argv[1] if len(sys.argv) > 1 else "shop.xlsx"
    tables = load_excel(excel)
    path = plan_path(excel)
    if path.exists() and "--new" not in sys.argv:
        plan = load_plan(path)
        print(f"Checking your edited plan: {path}\n")
    else:
        plan = build_plan(tables)
        save_plan(plan, path)
        print(f"Plan saved to {path}  (open it, fix anything wrong, then run again)\n")
    print_plan(plan)
    problems = check_plan(plan, tables)
    print("\n" + ("Problems:\n  " + "\n  ".join(problems) if problems else "Plan looks good."))
