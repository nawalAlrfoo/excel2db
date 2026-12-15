"""Step 1: detect keys/relationships and save them to a plan file
the developer can read and edit before exporting."""
import json
from pathlib import Path
from .loader import load_excel
from .schema import sql_type
from .relations import detect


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
        # a Foreign Key must point to the whole Primary Key of the other table, or the database rejects it
        target_key = plan["tables"].get(ref_table, {}).get("primary_key", [])
        if target_key != [ref_column]:
            problems.append(f"{table}.{column} points to {rel['references']}, which is not the Primary Key of {ref_table}")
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
    # a table whose key is made only of foreign keys links two tables: many-to-many
    for name, info in plan["tables"].items():
        refs = [r["references"].split(".")[0] for r in plan["relationships"]
                if r["table"] == name and r["column"] in info["primary_key"]]
        if len(info["primary_key"]) == 2 and len(refs) == 2:
            print(f"  {refs[0]} <-> {refs[1]} (many-to-many via {name})")
