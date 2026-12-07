"""Command line:  excel2db review shop.xlsx  /  excel2db convert shop.xlsx"""
import argparse
import sys
from pathlib import Path
from . import __version__
from .loader import load_excel
from .review import build_plan, check_plan, load_plan, plan_path, print_plan, save_plan
from .export import QUOTES, to_sql, to_sqlite


def cmd_review(args):
    tables = load_excel(args.excel)
    path = plan_path(args.excel)
    if path.exists() and not args.new:
        plan = load_plan(path)
        print(f"Checking your edited plan: {path}\n")
    else:
        plan = build_plan(tables)
        save_plan(plan, path)
        print(f"Plan saved to {path}  (open it, fix anything wrong, then run again)\n")
    print_plan(plan)
    problems = check_plan(plan, tables)
    if problems:
        print("\nProblems:\n  " + "\n  ".join(problems))
        return 1
    print("\nPlan looks good.")
    return 0


def cmd_convert(args):
    tables = load_excel(args.excel)
    plan = None
    if plan_path(args.excel).exists():
        plan = load_plan(plan_path(args.excel))
        problems = check_plan(plan, tables)
        if problems:
            print(f"Fix these in {plan_path(args.excel)} first:\n  " + "\n  ".join(problems))
            return 1
        print(f"Using your plan: {plan_path(args.excel)}")
    if args.db:
        to_sqlite(tables, args.db, plan)
        print(f"SQLite database saved to {args.db}")
        return 0
    out = args.output or str(Path(args.excel).with_suffix(".sql"))
    with open(out, "w", encoding="utf-8") as f:
        f.write(to_sql(tables, args.dialect, plan))
    print(f"SQL ({args.dialect}) saved to {out}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="excel2db",
        description="Turn an Excel file into a database, with keys and relationships detected.")
    parser.add_argument("--version", action="version", version=f"excel2db {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    review = sub.add_parser("review", help="detect keys/relationships and save an editable plan")
    review.add_argument("excel")
    review.add_argument("--new", action="store_true", help="ignore the old plan and detect again")
    review.set_defaults(func=cmd_review)

    convert = sub.add_parser("convert", help="write the SQL file (or a SQLite database)")
    convert.add_argument("excel")
    convert.add_argument("-o", "--output", help="SQL file name (default: same name as the Excel file)")
    convert.add_argument("-d", "--dialect", choices=sorted(QUOTES), default="mysql")
    convert.add_argument("--db", help="create a SQLite database file instead of SQL text")
    convert.set_defaults(func=cmd_convert)

    args = parser.parse_args(argv)
    try:
        sys.exit(args.func(args))
    except FileNotFoundError as e:
        print(f"File not found: {e.filename}")
        sys.exit(1)


if __name__ == "__main__":
    main()
