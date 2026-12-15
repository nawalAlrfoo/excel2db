# excel2db

Turn an Excel file into a ready database. Every sheet becomes a table, and
excel2db works out the **primary keys**, **foreign keys** and the
**relationships** between your tables for you.

```
orders.customer_id -> customers.id (one-to-many)
students <-> courses (many-to-many via student_courses)
```

## Install

```bash
pip install -e .          # from this folder
```

## Use it from the command line

Two example files are in `demo/`: `shop.xlsx` (clean) and `messy.xlsx` (empty rows, mixed dates, odd names).

```bash
excel2db review shop.xlsx                 # detect keys + relationships -> shop.plan.json
# open shop.plan.json, fix anything wrong, then check it again:
excel2db review shop.xlsx
excel2db convert shop.xlsx                # -> shop.sql (MySQL)
excel2db convert shop.xlsx -d postgresql -o shop_pg.sql
excel2db convert shop.xlsx --db shop.db   # -> ready SQLite database
excel2db convert shop.xlsx -d mssql       # SQL Server (also: mariadb, oracle, sqlite)
excel2db profile shop.xlsx                # types, empty values, min/max, top values
```

Input can be `.xlsx`, `.xlsm`, `.xls`, `.ods` (needs `pip install odfpy`), `.csv`, `.tsv`,
or a folder of these files. Output can be MySQL, MariaDB, PostgreSQL, SQL Server, Oracle or SQLite.

## Use it from Python

```python
import excel2db

tables = excel2db.load_excel("shop.xlsx")
plan = excel2db.build_plan(tables)        # keys, types and relationships
print(excel2db.to_sql(tables, "mysql", plan))
excel2db.to_sqlite(tables, "shop.db", plan)
```

## What it handles

- Messy sheets: empty rows/columns, `Course Name ` -> `course_name`, Arabic names
- Whole numbers that Excel stored as `1.0` because of blank cells
- Dates typed as text (`2026-11-01`, `01/11/2026`)
- Reserved words such as `order` and `group` (all names are quoted)
- Link tables with no `id` -> composite primary key + many-to-many
- MySQL tables use `utf8mb4` so Arabic text is stored correctly

## How relationships are detected

- **Primary key**: a column with unique, non-empty values; `id` and integer columns score higher.
- **Foreign key**: a `*_id` column whose values all exist in another table's primary key
  (`customer_id` prefers a table called `customers`).
- **Kind**: repeated values -> one-to-many, unique values -> one-to-one.

Detection is a guess, so the plan file lets you confirm or fix it before exporting.

## Web app

A website for this library lives in its own repository:
[nawalAlrfoo/excel2db-web](https://github.com/nawalAlrfoo/excel2db-web).
It runs the library inside the browser, so files never leave the computer.

## Tests

```bash
pip install -e ".[dev]"
pytest
```
