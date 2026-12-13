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


def test_text_dates_keep_month_and_day(tmp_path):
    path = tmp_path / "d.xlsx"
    pd.DataFrame({"id": [1, 2], "iso": ["2023-09-02", "2023-12-25"], "local": ["02/09/2023", "25/12/2023"]}) \
        .to_excel(path, sheet_name="t", index=False)
    df = excel2db.load_excel(path)["t"]
    assert [str(d.date()) for d in df["iso"]] == ["2023-09-02", "2023-12-25"]
    assert [str(d.date()) for d in df["local"]] == ["2023-09-02", "2023-12-25"]


@pytest.mark.parametrize("dialect,expect", [
    ("mssql", ["[customers]", "NVARCHAR(", "N'Sara O''Neil'"]),
    ("oracle", ['NUMBER(10)', "DATE '2026-11-01'", "N'نوال'"]),
    ("mariadb", ["DEFAULT CHARSET=utf8mb4"]),
    ("postgresql", ['"order"']),
])
def test_dialects(shop, dialect, expect):
    sql = excel2db.to_sql(excel2db.load_excel(shop), dialect)
    for part in expect:
        assert part in sql


def test_postgres_has_no_datetime():
    from excel2db.export import map_type
    assert map_type("DATETIME", "postgresql") == "TIMESTAMP"
    assert map_type("DECIMAL(10, 2)", "oracle") == "NUMBER(10, 2)"
    assert map_type("VARCHAR(50)", "mssql") == "NVARCHAR(50)"


def test_csv_folder_and_cp1256(tmp_path):
    folder = tmp_path / "data"
    folder.mkdir()
    (folder / "customers.csv").write_bytes("id,name\n1,نوال\n2,سارة\n".encode("cp1256"))
    (folder / "orders.csv").write_text("id;customer_id;total\n1;1;5.5\n2;1;7\n3;2;1\n", encoding="utf-8")
    tables = excel2db.load_file(folder)
    assert tables["customers"]["name"].tolist() == ["نوال", "سارة"]
    plan = excel2db.build_plan(tables)
    assert plan["relationships"][0]["references"] == "customers.id"


def test_ods(tmp_path):
    pytest.importorskip("odf")
    path = tmp_path / "s.ods"
    pd.DataFrame({"id": [1, 2], "x": ["a", "b"]}).to_excel(path, sheet_name="things", index=False, engine="odf")
    assert list(excel2db.load_file(path)) == ["things"]


def test_unsupported_type(tmp_path):
    p = tmp_path / "a.pdf"
    p.write_text("x")
    with pytest.raises(ValueError):
        excel2db.load_file(p)


def test_profile(shop):
    prof = excel2db.profile(excel2db.load_excel(shop))
    assert prof["order"]["columns"]["customer_id"]["missing"] == 1
    assert prof["customers"]["columns"]["id"]["max"] == 3


def test_plural_with_ies(tmp_path):
    path = tmp_path / "s.xlsx"
    with pd.ExcelWriter(path) as w:
        pd.DataFrame({"id": [1, 2, 3, 4, 5]}).to_excel(w, sheet_name="customers", index=False)
        pd.DataFrame({"id": [1, 2]}).to_excel(w, sheet_name="categories", index=False)
        pd.DataFrame({"id": [7, 8, 9], "category_id": [1, 2, 1]}).to_excel(w, sheet_name="products", index=False)
    plan = excel2db.build_plan(excel2db.load_excel(path))
    assert plan["relationships"][0]["references"] == "categories.id"


def test_web_loads_every_module_the_package_needs():
    """The website copies only the files in LIB_FILES into the browser; a missing one breaks the import."""
    import re
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    app = (root / "web" / "app.js").read_text(encoding="utf-8")
    listed = set(re.findall(r'"(\w+\.py)"', re.search(r"LIB_FILES = \[(.*?)\]", app).group(1)))
    needed, todo = set(), ["__init__"]
    while todo:
        mod = todo.pop()
        if mod in needed:
            continue
        needed.add(mod)
        src = (root / "src" / "excel2db" / f"{mod}.py").read_text(encoding="utf-8")
        todo += re.findall(r"^from \.(\w+) import", src, re.M)
    assert {f"{m}.py" for m in needed} <= listed
