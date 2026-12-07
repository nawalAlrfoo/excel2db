import sqlite3
import pandas as pd
import pytest
import excel2db
from excel2db.cli import main


@pytest.fixture
def shop(tmp_path):
    path = tmp_path / "shop.xlsx"
    with pd.ExcelWriter(path) as w:
        pd.DataFrame({"id": [1, 2, 3], "name": ["Ahmad", "Sara O'Neil", "نوال"]}) \
            .to_excel(w, sheet_name="customers", index=False)
        pd.DataFrame({"id": [10, 11, 12, 13], "customer_id": [1, 1, 2, None],
                      "date": ["2026-11-01", "2026-11-02", "2026-11-03", "2026-11-04"]}) \
            .to_excel(w, sheet_name="Order ", index=False)
    return path


def test_load_cleans_names_and_types(shop):
    tables = excel2db.load_excel(shop)
    assert set(tables) == {"customers", "order"}
    assert str(tables["order"]["customer_id"].dtype) == "Int64"
    assert str(tables["order"]["date"].dtype).startswith("datetime64")


def test_plan_finds_keys_and_relationship(shop):
    plan = excel2db.build_plan(excel2db.load_excel(shop))
    assert plan["tables"]["customers"]["primary_key"] == ["id"]
    assert plan["relationships"] == [{"table": "order", "column": "customer_id",
                                      "references": "customers.id", "kind": "one-to-many"}]


def test_sql_runs_in_sqlite(shop, tmp_path):
    db = tmp_path / "shop.db"
    excel2db.to_sqlite(excel2db.load_excel(shop), db)
    rows = sqlite3.connect(db).execute(
        'SELECT c.name FROM "order" o JOIN customers c ON c.id = o.customer_id').fetchall()
    assert len(rows) == 3


def test_bad_plan_is_rejected(shop):
    tables = excel2db.load_excel(shop)
    plan = excel2db.build_plan(tables)
    plan["relationships"][0]["references"] = "customers.name"
    assert excel2db.check_plan(plan, tables)


def test_cli_review_and_convert(shop):
    with pytest.raises(SystemExit) as e:
        main(["review", str(shop)])
    assert e.value.code == 0
    with pytest.raises(SystemExit) as e:
        main(["convert", str(shop)])
    assert e.value.code == 0
    sql = shop.with_suffix(".sql").read_text(encoding="utf-8")
    assert "FOREIGN KEY (`customer_id`) REFERENCES `customers`(`id`)" in sql
