"""What does not need Fabric: reading files, types, cleaning and totals. Run: python -m pytest tests"""
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills/new-project/scripts"))
import build
import connections
import definitions
import sources


def file(tmp_path, text, encoding="utf-8"):
    path = tmp_path / "data.csv"
    path.write_bytes(text.encode(encoding))
    return str(path)


@pytest.mark.parametrize("value, decimal, expected", [
    ("1234.5", ".", "1234.5"), ("1,234.50", ".", "1234.50"), ("1.234,50 €", ",", "1234.50"), ("-3", ".", "-3"), ("12,34", ".", None), ("pending", ".", None)])
def test_numbers(value, decimal, expected):
    assert sources.number_text(value, decimal) == expected


def test_names():
    assert [sources.safe_name(name) for name in ("Nº Pedido", "ProductId", "2024", "Categoría")] == ["no_pedido", "product_id", "c_2024", "categoria"]


def test_a_spanish_file_from_excel(tmp_path):
    facts = sources.look(file(tmp_path, "Nº;Fecha;Importe;Código\r\n1;31/01/2026;1.234,50 €;007\r\n2;15/02/2026;3,5 €;008\r\n2;15/02/2026;3,5 €;008\r\n", "cp1252"))
    assert (facts["rows"], facts["repeated"], facts["key"]) == (3, 1, ["no"])
    assert {name: column["type"] for name, column in facts["columns"].items()} == {"no": "integer", "fecha": "date", "importe": "decimal", "codigo": "text"}
    assert facts["columns"]["fecha"]["format"] == "d/M/yyyy" and facts["columns"]["importe"]["decimal"] == ","


def test_it_asks_when_the_date_can_be_read_in_two_ways(tmp_path):
    facts = sources.look(file(tmp_path, "id,date\n1,01/02/2026\n2,03/04/2026\n"))
    assert "ASK" in facts["columns"]["date"]["notes"][0]


def test_rows_with_another_number_of_columns_stop_it(tmp_path):
    with pytest.raises(sources.SourceError, match="1 rows"):
        sources.look(file(tmp_path, "a,b\n1,2\n1,2,3\n"))


def test_a_calculation_is_not_code():
    columns = {"units": {"type": "integer"}, "price": {"type": "decimal"}}
    assert sources.to_sql(sources.parse("units * (price - 1)", columns)) == "(`units` * (`price` - 1))"
    for bad in ("__import__('os')", "units ** 2", "name * 2", "units;"):
        with pytest.raises(sources.SourceError):
            sources.parse(bad, columns)


@pytest.mark.parametrize("lang, names", [("en", ("Revenue", "Units sold")), ("es", ("Ventas", "Unidades vendidas"))])
def test_the_example_has_the_same_totals_in_both_languages(tmp_path, monkeypatch, lang, names):
    monkeypatch.setattr(sys, "argv", ["build.py", "draft", str(tmp_path / "cafe"), "--project", "Cafe", "--workspace", "w", "--from", "example", "--lang", lang])
    build.main()
    plan = build.Project(tmp_path / "cafe").plan
    assert not build.validate(plan)
    totals = sources.totals(plan)
    assert (round(totals[names[0]], 2), totals[names[1]]) == (18751.9, 8806)


def test_a_join_that_would_repeat_rows_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["build.py", "draft", str(tmp_path / "cafe"), "--project", "Cafe", "--workspace", "w", "--from", "example", "--lang", "en"])
    build.main()
    plan = build.Project(tmp_path / "cafe").plan
    plan["tables"]["products"]["key"] = []
    assert any("repeat rows" in problem for problem in build.validate(plan))


def draft(tmp_path, monkeypatch, origins, *more):
    monkeypatch.setattr(sys, "argv", ["build.py", "draft", str(tmp_path / "p"), "--project", "P", "--workspace", "w", "--from", *origins, *more])
    build.main()
    return build.Project(tmp_path / "p").plan


def test_blank_rows_and_spaces_in_the_names(tmp_path):
    origin = file(tmp_path, "id, amount \n1,5\n,\n2,7\n,\n\n")
    facts = sources.look(origin)
    assert (facts["rows"], facts["blank"], facts["repeated"]) == (4, 2, 0)
    assert sources.read(origin)["header"] == ["id", "amount"]
    spec = {"key": ["id"], "required": [], "columns": {"id": {"type": "integer"}, "amount": {"type": "integer"}}}
    assert sorted(row["amount"] for row in sources.clean(origin, spec)) == [5, 7]


def test_an_excel_with_several_sheets_asks_which_one(tmp_path):
    openpyxl = pytest.importorskip("openpyxl")
    book = openpyxl.Workbook()
    book.active.title = "Enero"
    book.active.append(["id", "rate"])
    book.create_sheet("Febrero")
    for row in (["id", "rate"], [1, 0.00001], [2, 0.5]):
        book["Febrero"].append(row)
    book.save(tmp_path / "ventas.xlsx")
    with pytest.raises(sources.SourceError, match="Enero, Febrero"):
        sources.look(str(tmp_path / "ventas.xlsx"))
    assert sources.look(str(tmp_path / "ventas.xlsx") + "#Febrero")["columns"]["rate"]["type"] == "decimal"


def test_a_gap_only_removes_a_row_if_the_total_needs_it(tmp_path, monkeypatch):
    rows = "\n".join(f"{number},{number * 2},{'' if number == 3 else 1},{'' if number == 4 else 9}" for number in range(1, 41))
    plan = draft(tmp_path, monkeypatch, [file(tmp_path, "id,amount,units,discount\n" + rows)], "--total", "Sales=amount * units", "--by", "units")
    assert plan["tables"]["data"]["required"] == ["units"]


def test_a_column_called_month_without_dates(tmp_path, monkeypatch):
    plan = draft(tmp_path, monkeypatch, [file(tmp_path, "id,mes,class\n1,enero,3\n2,enero,4\n3,marzo,4\n")], "--total", "Total=class_", "--by", "mes", "--lang", "es")
    assert build.validate(plan) == []


def test_names_that_would_break_the_model_are_refused(tmp_path, monkeypatch):
    plan = draft(tmp_path, monkeypatch, ["example"])
    plan["gold"]["measures"][0]["name"] = "Sales]"
    assert any("without [ or ]" in problem for problem in build.validate(plan))


def test_an_item_of_somebody_else_is_never_touched(tmp_path, monkeypatch):
    draft(tmp_path, monkeypatch, ["example"])
    project = build.Project(tmp_path / "p")
    project.state |= {"workspace": "w", "names": project.plan["names"], "items": {"report": "mine"}}
    monkeypatch.setattr(build, "fab", lambda command, *rest: "true" if command == "exists" else "another")
    monkeypatch.setattr(build, "run", lambda *args: pytest.fail("it tried to change it"))
    with pytest.raises(SystemExit, match="did not create it"):
        project.create("report", "import")


@pytest.mark.parametrize("answer", ["false", "sign in again", ""])
def test_an_item_is_only_forgotten_if_fabric_says_it_is_not_there(tmp_path, monkeypatch, answer):
    draft(tmp_path, monkeypatch, ["example"])
    project = build.Project(tmp_path / "p")
    project.state |= {"workspace": "w", "names": project.plan["names"], "items": {"report": "mine"}, "creating": "model"}
    monkeypatch.setattr(build, "fab", lambda *args: answer)
    if answer == "false":
        assert project.ours("report") is False and "report" not in project.state["items"]
        project.recover()
        assert "creating" not in project.state and "model" not in project.state["items"]
    else:
        with pytest.raises(SystemExit):
            project.ours("report")
        assert project.state["items"] == {"report": "mine"}


@pytest.mark.parametrize("variable, language", [("es_ES.UTF-8", "es"), ("en_US", "en"), ("fr", "fr"), ("C.UTF-8", ""), ("POSIX", ""), ("", "")])
def test_the_language_of_the_computer(monkeypatch, variable, language):
    monkeypatch.setattr(sys, "platform", "linux")
    for name in ("LC_ALL", "LC_MESSAGES"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("LANG", variable)
    assert build.system_language() == language


# ---------------------------------------------------------------- connections and destinations

@pytest.mark.parametrize("value, expected", [('a"b', '"a""b"'), ("#(tab)", '"#(#)(tab)"'), (None, "null"), (True, "true"), (5, "5")])
def test_values_for_power_query(value, expected):
    assert sources.m_value(value) == expected


def test_names_for_power_query():
    assert [sources.m_name(name) for name in ("Item", "Folder Path", "Año", "a-b", '"x"')] == ["Item", "Folder Path", '#"Año"', '#"a-b"', '#"""x"""']


def connection(kind, path):
    return {"id": "1", "displayName": "Shop", "connectionDetails": {"type": kind, "path": path}, "credentialDetails": {"credentialType": "OAuth2"}}


@pytest.mark.parametrize("kind, path, address, step, rest, name", [
    ("SQL", "server;sales", "dbo.orders", 'Sql.Database("server", "sales")', "dbo.orders", ""),
    ("SQL", "server", "sales/dbo.orders", 'Sql.Databases("server")', "sales/dbo.orders", ""),
    ("Web", "https://a.com/", "b/c.csv", 'Web.Contents("https://a.com/", [RelativePath = "b/c.csv"])', "", "c.csv"),
    ("Web", "https://a.com/", "https://a.com/b.xlsx/Sheet 1", 'Web.Contents("https://a.com/", [RelativePath = "b.xlsx"])', "Sheet 1", "b.xlsx"),
    ("Web", "https://a.com/api", "?year=2026&top=5&all=", 'Web.Contents("https://a.com/api", [Query = [year = "2026", top = "5", all = ""]])', "", "api"),
    ("Web", "https://a.com/data.csv", "", 'Web.Contents("https://a.com/data.csv")', "", "data.csv"),
    ("Oracle", "server", "HR/EMPLOYEES", 'Oracle.Database("server", [HierarchicalNavigation = true])', "HR/EMPLOYEES", ""),
])
def test_the_door_of_each_source(kind, path, address, step, rest, name):
    steps, left, file = connections.door(connection(kind, path), address)
    assert (steps[0][0] + steps[0][1], left, file) == (step, rest, name)


def test_a_source_without_a_door_asks_for_a_query(tmp_path):
    with pytest.raises(SystemExit, match=".pq"):
        connections.door(connection("Snowflake", "x"), "SALES")
    query = tmp_path / "sales.pq"
    query.write_text("Snowflake.Databases(\"x\", \"w\")", encoding="utf-8")
    assert connections.door(connection("Snowflake", "x"), str(query)) == ([['(Snowflake.Databases("x", "w"))', ""]], "", "sales")


KIND = {"type": "SQL", "supportedCredentialTypes": ["Basic", "OAuth2"], "creationMethods": [{"name": "Sql", "parameters": [{"name": "server", "required": True, "dataType": "Text"}, {"name": "database", "required": False, "dataType": "Text"}]}]}


def test_what_needs_a_sign_in_is_not_created_here(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(connections, "types", lambda: [KIND])
    monkeypatch.setattr(connections, "every", lambda: [])
    monkeypatch.setattr(connections, "api", lambda *args, **more: pytest.fail("it tried to create it"))
    connections.connect(tmp_path, "Shop", "sql", {"server": "s"}, "Basic")
    assert "written there by the person" in capsys.readouterr().out and not list(tmp_path.iterdir())
    for fields, way in (({"database": "d"}, "Basic"), ({"server": "s"}, "Anonymous"), ({"server": "s", "password": "p"}, "Basic")):
        with pytest.raises(SystemExit):
            connections.connect(tmp_path, "Shop", "SQL", fields, way)


def behind(monkeypatch, notes=()):
    facts = {"rows": 3, "repeated": 0, "blank": 0, "key": ["id"], "notes": list(notes), "left_out": [], "columns": {
        "id": {"type": "integer", "original": "ID", "notes": []}, "amount": {"type": "decimal", "original": "Amount", "notes": []}, "sold_at": {"type": "datetime", "original": "SoldAt", "notes": []}}}
    monkeypatch.setattr(connections, "find", lambda name: connection("SQL", "server;sales"))
    monkeypatch.setattr(connections, "look", lambda workspace, one, addresses: {address: {"name": "orders", "query": 'let\n    x = "a"\nin\n    x', "facts": facts} for address in addresses})


def test_a_plan_from_a_connection(tmp_path, monkeypatch):
    behind(monkeypatch)
    plan = draft(tmp_path, monkeypatch, ["dbo.orders"], "--connection", "Shop", "--to", "warehouse", "--by", "sold_at")
    assert build.validate(plan) == [] and plan["source"] == "connection" and plan["names"]["destination"] == "p_warehouse" and plan["tables"]["orders"]["from"] == "dbo.orders"
    content = definitions.bronze_notebook(plan, {})
    compile("\n".join(line for line in content.splitlines() if not line.startswith("#")), "bronze", "exec")
    assert 'load("orders", query, {"ID": "id", "Amount": "amount", "SoldAt": "sold_at"}, "dbo.orders")' in content
    plan["load"] = "copy"
    assert any("only uses a notebook" in problem for problem in build.validate(plan))


@pytest.mark.parametrize("to, kind, existing, new", [("lakehouse", "Lakehouse", None, False), ("Sales.lakehouse", "Lakehouse", "Sales", False), ("sqldatabase", "SQLDatabase", None, True), ("My sales.v2.Warehouse", "Warehouse", "My sales.v2", False)])
def test_the_destination(tmp_path, monkeypatch, to, kind, existing, new):
    plan = draft(tmp_path, monkeypatch, ["example"], "--to", to)
    assert plan["destination"] == {"type": kind, "existing": existing} and ("destination" in plan["names"]) == new and build.validate(plan) == []
    place = {"type": kind, "name": existing or "x", "ours": not existing, "workspace_id": "w", "id": "i", "url": "jdbc:x"}
    content = definitions.gold_notebook(plan, place)
    compile("\n".join(line for line in content.splitlines() if not line.startswith("#")), "gold", "exec")


def test_a_table_of_somebody_else_in_the_destination_is_never_replaced(tmp_path, monkeypatch):
    draft(tmp_path, monkeypatch, ["example"], "--to", "Sales.Warehouse")
    project = build.Project(tmp_path / "p")
    project.state |= {"workspace": "w", "workspace_id": "w", "names": project.plan["names"]}
    monkeypatch.setattr(build, "place", lambda project: {"type": "Warehouse", "name": "Sales", "url": "jdbc:x", "ours": False})
    monkeypatch.setattr(build, "run_once", lambda workspace, code: [12345, 7])
    monkeypatch.setattr(build.Project, "notebook", lambda *args: pytest.fail("it tried to write"))
    with pytest.raises(SystemExit, match="did not create it"):
        build.gold(project)
    assert project.state["tables"] == []


def fabric_answers(answers):
    """A pretend Fabric CLI: the answer to each command, and a failure for anything else."""
    return lambda *args: answers.get(" ".join(args), (1, "[NotFound] could not be found"))


@pytest.mark.parametrize("given", ["5f0c1e2a-7b3d-4c8e-9a61-2d4b8f7e3c10", "https://app.fabric.microsoft.com/groups/5f0c1e2a-7b3d-4c8e-9a61-2d4b8f7e3c10/lakehouses/a7e4d2c9-1f58-4b6a-8e3d-9c0b5a6f4e21?experience=fabric-developer"])
def test_a_workspace_by_its_id_or_by_the_address_of_a_page(monkeypatch, given):
    monkeypatch.setattr(build, "run", fabric_answers({"api -A fabric workspaces/5f0c1e2a-7b3d-4c8e-9a61-2d4b8f7e3c10": (0, '{"status_code": 200, "text": {"displayName": "Shop"}}')}))
    assert build.workspace_name(given) == "Shop"
    assert build.workspace_name("My shop") == "My shop"


def test_a_table_in_another_schema_is_found(monkeypatch):
    monkeypatch.setattr(build, "run", fabric_answers({
        "get Shop.Workspace -q id": (0, "w1"), "get Shop.Workspace/Data.Lakehouse -q id": (0, "l1"),
        "ls Shop.Workspace/Data.Lakehouse/Tables": (0, "dbo\narchive"), "ls Shop.Workspace/Data.Lakehouse/Tables/dbo": (0, "orders"),
        "ls Shop.Workspace/Data.Lakehouse/Tables/archive": (0, "OldOrders")}))
    with pytest.raises(SystemExit, match="archive/OldOrders"):
        build.look("Shop/Data/dbo/OldOrders")


def test_a_lakehouse_that_is_not_there_shows_the_ones_there_are(monkeypatch):
    monkeypatch.setattr(build, "run", fabric_answers({"get Shop.Workspace -q id": (0, "w1"), "ls Shop.Workspace": (0, "Sales.Lakehouse\nreport.Report")}))
    with pytest.raises(SystemExit, match="The lakehouses there: Sales$"):
        build.look("Shop/Data/dbo/orders")
