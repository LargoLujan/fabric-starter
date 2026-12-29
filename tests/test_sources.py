"""What does not need Fabric: reading files, types, cleaning and totals. Run: python -m pytest tests"""
import contextlib
import json
import pathlib
import re
import sys
import types

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills/new-project/scripts"))
import build
import connections
import definitions
import fabric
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


@pytest.mark.parametrize("lang, names", [("en", ("Sales", "Units", "Sales lines")), ("es", ("Ventas", "Unidades", "Líneas de venta"))])
def test_the_example_has_the_same_totals_in_both_languages(tmp_path, monkeypatch, lang, names):
    monkeypatch.setattr(sys, "argv", ["build.py", "draft", str(tmp_path / "cafe"), "--project", "Cafe", "--workspace", "w", "--from", "example", "--lang", lang])
    build.main()
    plan = build.Project(tmp_path / "cafe").plan
    assert not build.validate(plan)
    totals = sources.totals(plan)
    assert [round(totals[name], 2) for name in names] == [18751.9, 8806, 364] and list(names) == [total["name"] for total in plan["gold"]["measures"]]
    guide = (pathlib.Path(__file__).parents[1] / "guide" / f"{lang}.md").read_text(encoding="utf-8")
    assert all(len(re.findall(rf"^> - {name}(?::|$)", guide, re.M)) == 2 for name in names)  # the guide proposes the same ones, and then says what each one adds up to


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


def test_a_plan_without_its_key_is_not_ready(tmp_path, monkeypatch, capsys):
    """A table in Fabric does not say its key: the plan said that it was ready, and two lines below asked for it."""
    facts = {"origin": "S/shop/dbo/orders", "rows": 6, "repeated": None, "key": [], "columns": {"id": {"type": "integer", "original": "id", "notes": []}, "sold_on": {"type": "date", "original": "sold_on", "notes": []},
                                                                                              "amount": {"type": "decimal", "original": "amount", "notes": []}}}
    monkeypatch.setattr(build, "look", lambda origin: facts)
    drafted = draft(tmp_path, monkeypatch, ["S/shop/dbo/orders"], "--lang", "en", "--by", "sold_on")
    said = capsys.readouterr().out
    assert "The plan is ready" not in said and "The plan is not ready yet: the questions below, with ASK, go first. Nothing has been created yet." in said
    assert said.index("not ready yet") < said.index("ASK before anything else: in orders, which column cannot repeat?")
    assert "S/shop/dbo/orders: 6 rows. Key: ASK" in said
    for rows, words in ((None, "rows not counted yet"), (1, "1 row")):
        build.print_look(facts | {"rows": rows})
        assert f"S/shop/dbo/orders: {words}. Key: ASK" in capsys.readouterr().out
    drafted["tables"]["orders"]["key"] = ["id"]
    assert build.print_plan(drafted) and "The plan is ready. Nothing has been created yet." in capsys.readouterr().out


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
        project.ours("report")


@pytest.mark.parametrize("answer", ["false", "sign in again", ""])
def test_an_item_is_only_forgotten_if_fabric_says_it_is_not_there(tmp_path, monkeypatch, answer):
    draft(tmp_path, monkeypatch, ["example"])
    project = build.Project(tmp_path / "p")
    project.state |= {"workspace": "w", "names": project.plan["names"], "items": {"report": "mine"}, "creating": "model"}
    monkeypatch.setattr(build, "fab", lambda *args: answer)
    monkeypatch.setattr(build, "api", lambda *args: fabric.stop("Fabric answered 404. EntityNotFound"))
    project.state["workspace_id"] = "W"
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
    ("SharePoint", "https://a.sharepoint.com/sites/s", "Shared Documents/b.csv", 'SharePoint.Files("https://a.sharepoint.com/sites/s", [ApiVersion = 15])', "Shared Documents/b.csv", ""),
    ("SharePoint", "https://a.sharepoint.com/sites/s", "Lists/Stock items", 'SharePoint.Tables("https://a.sharepoint.com/sites/s", [Implementation = "2.0", ViewMode = "Default"])', "Stock items", ""),
    ("SharePoint", "https://a.sharepoint.com/sites/s", "lists", 'SharePoint.Tables("https://a.sharepoint.com/sites/s", [Implementation = "2.0", ViewMode = "Default"])', "", ""),
])
def test_the_door_of_each_source(kind, path, address, step, rest, name):
    steps, left, file, _ = connections.door(connection(kind, path), address)
    assert (steps[0][0] + steps[0][1], left, file) == (step, rest, name)


def test_a_source_without_a_door_asks_for_a_query(tmp_path):
    with pytest.raises(SystemExit, match=".pq"):
        connections.door(connection("Snowflake", "x"), "SALES")
    query = tmp_path / "sales.pq"
    query.write_text("Snowflake.Databases(\"x\", \"w\")", encoding="utf-8")
    assert connections.door(connection("Snowflake", "x"), str(query)) == ([['(Snowflake.Databases("x", "w"))', ""]], "", "sales", None)


KIND = {"type": "SQL", "supportedCredentialTypes": ["Basic", "OAuth2"], "creationMethods": [{"name": "Sql", "parameters": [{"name": "server", "required": True, "dataType": "Text"}, {"name": "database", "required": False, "dataType": "Text"}]}]}


def test_what_needs_a_sign_in_is_not_created_here(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(connections, "types", lambda: [KIND])
    monkeypatch.setattr(connections, "every", lambda: [])
    monkeypatch.setattr(connections, "api", lambda *args, **more: pytest.fail("it tried to create it"))
    connections.connect(tmp_path, "Shop", "sql", {"server": "s"}, "Basic")
    said = capsys.readouterr().out
    assert "written there by the person" in said and not list(tmp_path.iterdir())
    assert "New ('Nuevo' in Spanish), and then Cloud ('Nube')" in said and "Authentication method: Basic ('Básica' in Spanish)." in said  # with Fabric in Spanish, the buttons have other names
    connections.connect(tmp_path, "Shop", "sql", {"server": "s"}, "OAuth2")
    said = capsys.readouterr().out
    assert said.index("Edit credentials ('Editar credenciales')") < said.index("7. Create") and "password" not in said  # with an account there is one more button to click before Create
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
    plan["load"] = "copy"  # without "opens", the table as a copy asks for it
    assert any("a notebook can bring it" in problem for problem in build.validate(plan))


SQL_QUERY = 'let\n    Source = Sql.Database("server", "sales"),\n    Step1 = Source{[Schema = "dbo", Item = "My ""old"" orders"]}[Data]\nin\n    Step1'


@pytest.mark.parametrize("kind, path, query, expected", [
    ("SQL", "server;sales", SQL_QUERY, {"kind": "SqlServer", "database": "sales", "schema": "dbo", "table": 'My "old" orders'}),
    ("SQL", "x.database.windows.net;sales", SQL_QUERY, {"kind": "AzureSql", "database": "sales", "schema": "dbo", "table": 'My "old" orders'}),
    ("SQL", "server", 'let\n    Source = Sql.Databases("server"),\n    Step1 = Source{[Name = "sales"]}[Data],\n    Step2 = Step1{[Schema = "dbo", Item = "orders"]}[Data]\nin\n    Step2', {"kind": "SqlServer", "database": "sales", "schema": "dbo", "table": "orders"}),
    ("SQL", "server;sales", '(let Source = Sql.Database("server", "sales") in Source{[Schema = "dbo", Item = "orders"]}[Data])', "query of your own"),
    ("SharePoint", "https://a.sharepoint.com", "", "other names"), ("Oracle", "server", "", "Oracle"), ("OData", "https://a.com/", "", "first row")])
def test_the_table_as_a_copy_asks_for_it(kind, path, query, expected):
    found = connections.table_of(connection(kind, path), query)
    assert found == expected if isinstance(expected, dict) else expected in found


@pytest.mark.parametrize("load", ["copy", "copyjob"])
def test_a_copy_from_a_connection(tmp_path, monkeypatch, load):
    behind(monkeypatch)
    monkeypatch.setattr(connections, "table_of", lambda one, query: {"kind": "SqlServer", "database": "sales", "schema": "dbo", "table": "orders"})
    plan = draft(tmp_path, monkeypatch, ["dbo.orders"], "--connection", "Shop", "--by", "sold_at", "--load", load)
    assert build.validate(plan) == [] and "bronze_notebook" not in plan["names"] and ("copy_job" in plan["names"]) == (load == "copyjob")
    state = {"workspace_id": "w", "items": {"lakehouse": "l", "copy_job": "j"}, "sources": {}}
    if load == "copyjob":
        job = definitions.copy_job(plan, state)
        assert job["properties"]["source"]["connectionSettings"]["externalReferences"] == {"connection": plan["connection"]["id"]}
        table = job["activities"][0]["properties"]
        assert table["source"]["datasetSettings"] == {"schema": "dbo", "table": "orders"} and table["translator"]["mappings"][0] == {"source": {"name": "ID"}, "destination": {"name": "id", "type": "Int64", "physicalType": "long"}}
        plan["second_connection"] = {"id": "c", "name": "jobs"}
        first = definitions.pipeline(plan, state, True)["properties"]["activities"][0]
        assert first["type"] == "InvokeCopyJob" and first["externalReferences"] == {"connection": "c"}
        with pytest.raises(SystemExit, match="type CopyJob"):
            build.pipeline(type("Project", (), {"plan": {**plan, "second_connection": None}, "folder": tmp_path}))
    else:
        copy = definitions.pipeline(plan, state, True)["properties"]["activities"][0]["typeProperties"]
        assert copy["source"]["type"] == "SqlServerSource" and copy["source"]["datasetSettings"]["typeProperties"] == {"database": "sales", "schema": "dbo", "table": "orders"}
        assert copy["translator"]["mappings"][0] == {"source": {"name": "ID"}, "sink": {"name": "id", "type": "Int64", "physicalType": "long"}}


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


@pytest.mark.parametrize("address", ["Orders?$top=100&$skip={0+100}", "Orders?$top=100&$skip={0 100}"])
def test_an_address_whose_pages_grow(address):
    steps, _, name, web = connections.door(connection("Web", "https://a.com/svc"), address)
    assert steps[0][0] == 'Web.Contents("https://a.com/svc", [RelativePath = "Orders", Query = [#"$top" = "100", #"$skip" = "0"]])'  # the first page, to look at it
    assert (name, web) == ("Orders", {"base": "https://a.com/svc", "relative": "Orders", "asked": {"$top": "100"}, "pages": {"by": "counter", "name": "$skip", "start": 0, "step": 100}})
    assert connections.door(connection("Web", "https://a.com/svc"), "Orders")[3] == {"base": "https://a.com/svc", "relative": "Orders", "asked": {}, "pages": None}
    with pytest.raises(SystemExit, match="only one part"):
        connections.door(connection("Web", "https://a.com/svc"), "items?page={1+1}&cursor={next}")
    with pytest.raises(SystemExit, match="grow"):
        connections.door(connection("Web", "https://a.com/svc"), "items?page={1+0}")


def test_an_address_whose_pages_come_with_a_token():
    steps, _, _, web = connections.door(connection("Web", "https://a.com/"), "works?per-page=50&cursor={next:*}")
    assert steps[0][0] == 'Web.Contents("https://a.com/", [RelativePath = "works", Query = [#"per-page" = "50", cursor = "*"]])'
    assert web["asked"] == {"per-page": "50"} and web["pages"] == {"by": "cursor", "name": "cursor", "field": None, "start": "*"}
    steps, _, _, web = connections.door(connection("Web", "https://a.com/"), "feed?limit=50&cursor={next}")
    assert steps[0][0] == 'Web.Contents("https://a.com/", [RelativePath = "feed", Query = [limit = "50"]])' and web["pages"]["start"] is None


WEB = {"base": "https://a.com/api/", "relative": "items", "asked": {"size": "50"}, "pages": None, "list": "data", "columns": ["id", "Updated At"]}


def test_the_query_of_an_api_reads_all_its_pages():
    one = sources.web_query(WEB)
    assert "pages = {rows_of(open(first))}" in one and 'Record.Field(page[body], "data")' in one and "since" not in one and "List.Generate" not in one
    assert 'first = [relative = "items", query = asked]' in one and 'names = {"id", "Updated At"}' in one and one.endswith("Table.FromRecords(found, names)")
    link = sources.web_query(WEB | {"pages": {"by": "link", "field": ["links", "next"]}})
    assert 'try Record.Field(Record.Field(page[body], "links"), "next") otherwise null' in link and "Uri.Combine(address(at), link)" in link
    counter = sources.web_query(WEB | {"pages": {"by": "counter", "name": "page", "start": 1, "step": 1}, "list": ""})
    assert 'query = asked & [page = "1"]' in counter and "[page = Text.From(1 + 1 * number)]" in counter and "rows_of = (page) => page[body]," in counter
    cursor = sources.web_query(WEB | {"pages": {"by": "cursor", "name": "cursor", "field": ["meta", "next_cursor"], "start": "*"}})
    assert 'query = asked & [cursor = "*"]' in cursor and "[cursor = Text.From(token)]" in cursor and "Value.Metadata" not in cursor
    for query in (one, link, counter, cursor):
        assert query.count("(") == query.count(")") and query.count("[") == query.count("]") and query.count("{") == query.count("}")
    for query in (link, counter, cursor):
        assert "The source gives the same page again" in query and "More than 1000 pages" in query and "List.IsEmpty(rows_of(page))" in query


def test_the_query_of_an_api_can_ask_only_for_what_is_new():
    query = sources.web_query(WEB | {"pages": {"by": "link", "field": ["next"]}}, "updated_since={since_date}")
    assert query.startswith("let" + sources.SINCE_LINE)  # the bronze notebook puts the last value there
    assert '[updated_since = Text.Replace(Text.Replace("{since_date}", "{since}", since_text), "{since_date}", Text.Start(since_text, 10))]' in query
    assert 'asked = [size = "50"] & (if since = null then []' in query


class Answer:
    """What Power Query gives back to a notebook: a text, or the rows of a table. Its errors come as one more row: here there are none."""
    columns, dtypes = ["id"], [("id", "bigint")]

    def __init__(self, text=None, many=0):
        self.text, self.many = text, many

    def filter(self, errors):
        return Answer()

    def select(self, column):
        return self

    drop = select

    def first(self):
        return None if self.text is None else (self.text, None)

    def collect(self):
        return [(number,) for number in range(self.many)]


def an_api(tmp_path, monkeypatch, near, many):
    """The notebook that looks behind a connection runs here, with its own code, and finds an API with many rows in its field data. near: what the answer says of its pages.
    Power Query is not here: each question is known by a piece of it. They stay in the list that this returns."""
    questions, kind = [], lambda name: Answer(json.dumps({"kind": name, "inside": "", "keys": [], "rows": []}))
    says = {"Table.FirstN(data": Answer(many=many), "rows = Table.RowCount(source)": Answer(json.dumps({"rows": many, "columns": [{"Name": "id", "Kind": "number"}]})),
            "Lines.FromBinary(": Answer('{"data": ['), "each Record.Field(found, _) is list": Answer("data"), "Json.FromValue(List.Union(": Answer('["id"]'),
            '"continu"': Answer(json.dumps([{"path": path, "value": value} for path, value in near])), "Text.From(List.Count(": Answer(str(many)),
            "Table.FromRecords(found, names)": kind("table"), "Web.Contents(": kind("binary")}

    def execute(name, query, connections):
        questions.append(query)
        return next(answer for piece, answer in says.items() if piece in query)

    def run_once(workspace, code):
        left, column = [], types.SimpleNamespace(isNotNull=lambda: None)
        monkeypatch.setitem(sys.modules, "pyspark.sql", types.SimpleNamespace(functions=types.SimpleNamespace(col=lambda name: column)))
        exec(code, {"notebookutils": types.SimpleNamespace(powerquery=types.SimpleNamespace(executeQuery=execute), notebook=types.SimpleNamespace(exit=left.append))})
        return json.loads(left[0])
    monkeypatch.setattr(connections, "run_once", run_once)
    monkeypatch.setattr(connections.tempfile, "gettempdir", lambda: str(tmp_path))  # the answers are kept there for two hours
    return questions


ONE = "Pages: only one, with {0} rows. The answer says nothing of a next one: ask the person if there should be more"
ROUND = "ASK: one page with exactly {0} rows: there can be more pages, given in a header that Power Query does not show."


@pytest.mark.parametrize("address, near, many, by, said", [
    ("items?size=37", [(["links", "next"], "https://a.com/api/items?size=37&page=2")], 37, "link", ["Pages: the answer has the address of the next page in links.next. All of them are read, one after another"]),
    ("items?page={1+1}", [], 100, "counter", ["Pages: page = 1, 2, 3... until a page comes empty"]),
    ("items?cursor={next}", [(["next_cursor"], "abc")], 100, "cursor", ["Pages: cursor takes the token that each answer gives in next_cursor, until there is none or a page comes empty"]),
    ("items", [], 37, None, [ONE]),
    ("items", [], 1, None, ["Pages: only one, with 1 row. The answer says nothing of a next one"]),
    ("items", [], 100, None, [ONE, ROUND]),
    ("items?size=37", [], 37, None, [ONE, ROUND]),
    ("items", [(["next_page"], 2)], 100, None, ["ASK: the source gives its data in pages (next_page = 2), and this is only the first one."]),
])
def test_the_pages_of_an_api_and_how_many_rows_came(tmp_path, monkeypatch, address, near, many, by, said):
    """The first page came alone, with 37 rows: data was missing, there was no error, and nobody asked."""
    questions = an_api(tmp_path, monkeypatch, near, many)
    found = connections.look("w", connection("Web", "https://a.com/api/"), [address])[address]
    notes = found["facts"]["notes"]
    assert len(notes) == len(said) and all(note.startswith(text.format(many)) for note, text in zip(notes, said)), notes
    assert (found["web"]["pages"] or {}).get("by") == by and found["facts"]["rows"] == many
    assert any("Text.From(List.Count(" in question for question in questions) == said[0].startswith("Pages: only one")  # one more question to the source: only if it does not speak of pages


def test_dates_as_apis_write_them():
    column, notes = sources.guess(["2026-12-01T10:30:00Z", "2026-12-02T08:00:00.125Z", "2026-12-03T09:15:00+01:00"], ",")
    assert column == {"type": "datetime", "format": "yyyy-M-d'T'H:mm:ss[.SSSSSS]XXX"} and not notes
    assert sources.convert("2026-12-02T08:00:00.125Z", column).isoformat() == "2026-12-02T08:00:00.125000+00:00"


def test_a_join_by_columns_with_other_names(tmp_path, monkeypatch):
    orders, customers = tmp_path / "orders.csv", tmp_path / "customers.csv"
    orders.write_text("id,date,customer_id,amount\n1,2026-01-01,1,10\n2,2026-01-01,2,5\n3,2026-01-02,1,7\n4,2026-01-02,1,1\n", encoding="utf-8")
    customers.write_text("id,city\n1,Madrid\n2,Sevilla\n", encoding="utf-8")
    plan = draft(tmp_path, monkeypatch, [str(orders), str(customers)], "--by", "date", "city")
    assert plan["gold"]["joins"] == [{"table": "customers", "main_column": "customer_id", "lookup_column": "id"}]  # never the id of the order itself
    assert not build.validate(plan) and sources.totals(plan)["Amount"] == 23
    cells, _, _ = definitions.gold_parts(plan)
    assert 'F.col("id").alias("customer_id")' in "".join(cells)


def chain(tmp_path):
    files = {"sales": "id,date,product_id,units,price\n1,2026-01-01,1,2,3.5\n2,2026-01-01,2,1,10\n3,2026-01-02,1,1,3.5\n4,2026-01-02,3,4,1\n5,2026-01-03,9,1,2\n",
             "products": "id,name,category_id\n1,Coffee,1\n2,Cake,2\n3,Tea,1\n",
             "categories": "id,name\n1,Drinks\n2,Food\n"}
    for name, text in files.items():
        (tmp_path / f"{name}.csv").write_text(text, encoding="utf-8")
    return [str(tmp_path / f"{name}.csv") for name in files]


def test_a_chain_of_joins(tmp_path, monkeypatch, capsys):
    plan = draft(tmp_path, monkeypatch, chain(tmp_path), "--lang", "en", "--by", "date", "category_name", "--total", "Sales=units * price", "Lines=count")
    assert plan["gold"]["joins"] == [{"table": "products", "main_column": "product_id", "lookup_column": "id"},
                                     {"table": "categories", "from": "products", "main_column": "category_id", "lookup_column": "id"}]
    assert list(plan["tables"]["products"]["columns"]) == ["id", "product_name", "category_id"]  # each one says what it is the name of
    assert list(plan["tables"]["categories"]["columns"]) == ["id", "category_name"] and plan["tables"]["categories"]["columns"]["category_name"]["original"] == "name"
    out = capsys.readouterr().out
    assert "NOTE: name is in more than one table, so it has the name of its table: product_name in products, category_name in categories" in out
    assert "(products.category_id = categories.id)" in out
    assert not build.validate(plan)
    assert sources.totals(plan) == {"Sales": 7 + 10 + 3.5 + 4 + 2, "Lines": 5}  # the sale of a product that does not exist still counts
    cells, _, _ = definitions.gold_parts(plan)
    code = "".join(cells)
    assert 'F.col("id").alias("product_id"), "category_id", F.lit(True)' in code  # not used by gold, but it leads to categories
    assert 'F.col("id").alias("category_id"), "category_name", F.lit(True)' in code and 'data.join(other, "category_id", "left")' in code
    assert code.index('"product_id", "left"') < code.index('"category_id", "left"')


def test_the_model_shows_decimals_and_days(tmp_path, monkeypatch):
    plan = draft(tmp_path, monkeypatch, chain(tmp_path), "--lang", "en", "--by", "date", "category_name", "--total", "Sales=units * price", "Units=units", "Lines=count")
    definitions.model(plan, {"workspace_id": "w", "destination": {"id": "d"}}, tmp_path / "model")
    table = next((tmp_path / "model" / "definition" / "tables").glob("*.tmdl")).read_text(encoding="utf-8")
    assert "measure 'Sales' = SUM('sales_summary'[total_sales])\n\t\tformatString: #,0.00\n" in table  # 3.34 is not shown as 3
    assert "measure 'Units' = SUM('sales_summary'[total_units])\n\t\tformatString: #,0\n" in table and "measure 'Lines' = SUM('sales_summary'[total_lines])\n\t\tformatString: #,0\n" in table
    assert definitions.day_column(plan) == "'sales_summary'[Date]"
    for days, axis in ((3, {"expr": {"Literal": {"Value": "'Categorical'"}}}), (91, None), (None, None)):  # a few days: each one a point, never hours
        definitions.report(plan, {"items": {"model": "m"}, "days": days}, tmp_path / f"report{days}")
        line = json.loads((tmp_path / f"report{days}/definition/pages/main/visuals/by_date/visual.json").read_text(encoding="utf-8"))["visual"]
        assert line["objects"]["categoryAxis"][0]["properties"].get("axisType") == axis


def test_a_chain_has_to_go_in_order(tmp_path, monkeypatch):
    plan = draft(tmp_path, monkeypatch, chain(tmp_path), "--lang", "en", "--by", "date", "name")
    assert plan["gold"]["by"] == ["date", "product_name"]  # the old name is the column of the first table that had it
    joins = plan["gold"]["joins"]
    plan["gold"]["joins"] = joins[::-1]
    assert any("has to be sales or a table joined before it" in problem for problem in build.validate(plan))
    plan["gold"]["joins"] = [joins[0], joins[0]]
    assert any("is joined twice" in problem for problem in build.validate(plan))
    plan["gold"]["joins"] = joins
    plan["tables"]["sales"]["columns"]["category_id"] = {"type": "integer"}
    assert any("'category_id' is also in 'sales'" in problem for problem in build.validate(plan))


def test_two_tables_with_a_column_of_the_same_name(tmp_path, monkeypatch):
    orders, customers = tmp_path / "orders.csv", tmp_path / "customers.csv"
    orders.write_text("id,date,customer_id,name,amount\n1,2026-01-01,1,a,10\n2,2026-01-01,2,b,5\n", encoding="utf-8")
    customers.write_text("id,name,city,amount\n1,Ana,Madrid,100\n2,Luis,Sevilla,200\n", encoding="utf-8")
    plan = draft(tmp_path, monkeypatch, [str(orders), str(customers)], "--lang", "es", "--by", "date", "name", "--total", "Total=amount * 2", "Pedidos=count")
    assert list(plan["tables"]["orders"]["columns"]) == ["id", "date", "customer_id", "name_order", "amount_order"]
    assert list(plan["tables"]["customers"]["columns"]) == ["id", "name_customer", "city", "amount_customer"]  # the singular that its join uses
    assert plan["gold"]["by"] == ["date", "name_order"] and plan["gold"]["measures"][0]["sum"] == "amount_order * 2"  # the old names, as before
    assert "from" not in plan["gold"]["joins"][0] and not build.validate(plan) and sources.totals(plan)["Total"] == 30


def test_the_singular_of_a_table():
    spanish = {"categorias": "categoria", "ciudades": "ciudad", "proveedores": "proveedor", "paises": "pais", "clientes": "cliente", "regiones": "region", "ventas": "venta", "pais": "pais"}
    english = {"categories": "category", "boxes": "box", "sales": "sale", "products": "product", "address": "address", "classes": "class", "data": "data", "status": "status"}
    assert {word: build.singular(word, "es") for word in spanish} == spanish and {word: build.singular(word, "en") for word in english} == english


def test_a_chain_written_by_hand(tmp_path, monkeypatch, capsys):
    origins = chain(tmp_path)
    (tmp_path / "categories.csv").write_text("id,Descripción\n1,Drinks\n2,Food\n", encoding="utf-8")
    (tmp_path / "products.csv").write_text("id,name,Descripción,family\n1,Coffee,c,1\n2,Cake,k,2\n3,Tea,t,1\n", encoding="utf-8")
    plan = draft(tmp_path, monkeypatch, origins, "--lang", "en", "--by", "date")
    assert [join["table"] for join in plan["gold"]["joins"]] == ["products"] and "ASK: how is categories joined" in capsys.readouterr().out
    plan["gold"]["joins"].append({"table": "categories", "from": "products", "main_column": "family", "lookup_column": "id"})
    assert build.hidden_columns(plan) == ["categories.descripcion"] and not build.validate(plan)
    build.print_plan(plan)
    assert "NOTE: gold cannot use categories.descripcion" in capsys.readouterr().out
    plan["tables"]["categories"]["columns"] = {"id": plan["tables"]["categories"]["columns"]["id"], "category": plan["tables"]["categories"]["columns"]["descripcion"]}
    plan["gold"]["by"] = ["date", "descripcion", "category"]
    assert not build.hidden_columns(plan) and not build.validate(plan)
    assert (definitions.label(plan, "descripcion"), definitions.label(plan, "category")) == ("Descripción", "Category")  # never two with the same name
    assert sorted(row["category"] for row in sources.clean(plan["tables"]["categories"]["from"], plan["tables"]["categories"])) == ["Drinks", "Food"]
    code = "".join(definitions.gold_parts(plan)[0])
    assert '"family", F.lit(True)' in code and 'F.col("id").alias("family"), "category", F.lit(True)' in code


def test_several_files_are_one_table(tmp_path, monkeypatch):
    for month, rows in (("01", "1,2026-01-05,10\n2,2026-01-09,5\n"), ("02", "3,2026-02-01,7\n")):
        (tmp_path / f"sales_{month}.csv").write_text("id,date,amount\n" + rows, encoding="utf-8")
    (tmp_path / "other.csv").write_text("id,date,amount\n9,2026-03-01,100\n", encoding="utf-8")
    plan = draft(tmp_path, monkeypatch, [str(tmp_path / "sales_*.csv")])
    assert list(plan["tables"]) == ["sales"] and sources.totals(plan)["Amount"] == 22
    assert sources.look(str(tmp_path / "sales_*.csv"))["files"] == ["sales_01.csv", "sales_02.csv"]
    (tmp_path / "sales_03.csv").write_text("id,day,amount\n4,2026-03-01,1\n", encoding="utf-8")
    with pytest.raises(sources.SourceError, match="same columns"):
        sources.read(str(tmp_path / "sales_*.csv"))
    with pytest.raises(sources.SourceError, match="No file matches"):
        sources.read(str(tmp_path / "nothing_*.csv"))


def test_json_files(tmp_path):
    lines = tmp_path / "events.jsonl"
    lines.write_text('{"id": 1, "at": "2026-12-01T10:30:00Z", "ok": true, "price": 0.00001}\n{"id": 2, "at": "2026-12-01T11:00:00.250Z", "extra": {"a": 1}}\n', encoding="utf-8")
    facts = sources.look(str(lines))
    assert facts["rows"] == 2 and facts["key"] == ["id"] and facts["columns"]["at"]["type"] == "datetime"
    table = sources.read(str(lines))
    assert table["rows"][0][3] == "0.00001" and table["rows"][1][4] == '{"a": 1}' and table["rows"][0][2] == "true"
    inside = tmp_path / "answer.json"
    inside.write_text('{"count": 2, "value": [{"id": 1, "name": "a"}, {"id": 2, "name": "b"}]}', encoding="utf-8")
    assert sources.read(str(inside))["rows"] == [["1", "a"], ["2", "b"]]


def test_parquet_files(tmp_path):
    pyarrow = pytest.importorskip("pyarrow")
    import datetime
    import pyarrow.parquet
    file = tmp_path / "orders.parquet"
    pyarrow.parquet.write_table(pyarrow.table({"id": [1, 2], "day": [datetime.date(2026, 1, 5), datetime.date(2026, 1, 6)], "amount": [1.5, 2.25],
                                               "at": [datetime.datetime(2026, 1, 5, 10, 0, tzinfo=datetime.timezone.utc), None]}), file)
    facts = sources.look(str(file))
    assert {name: column["type"] for name, column in facts["columns"].items()} == {"id": "integer", "day": "date", "amount": "decimal", "at": "datetime"}
    assert sources.read(str(file))["rows"][0] == ["1", "2026-01-05", "1.5", "2026-01-05 10:00:00"]


def test_dates_with_the_name_of_the_month(tmp_path, monkeypatch):
    origin = file(tmp_path, "id;fecha;importe\n1;21 dic 2026;5\n2;3 de enero de 2027;7\n3;1-Sept-2026;1\n")
    plan = draft(tmp_path, monkeypatch, [origin])
    assert plan["tables"]["data"]["columns"]["fecha"] == {"original": "fecha", "type": "date", "format": "d MMMM yyyy"} and not build.validate(plan)
    silver = definitions.silver_notebook(plan)
    assert "def convert(name, was, type" in silver and '"diciembre": 12' in silver
    compile("\n".join(line for line in silver.splitlines() if not line.startswith("#")), "silver", "exec")
    plain = file(tmp_path, "id;fecha;importe\n1;21/12/2026;5\n")
    assert "MONTHS" not in definitions.silver_notebook(draft(tmp_path / "other", monkeypatch, [plain]))  # only when a column needs it
    assert sources.convert("Dec 21, 2026", {"type": "date", "format": "MMMM d yyyy"}).day == 21


def test_the_id_is_the_key_before_a_title(tmp_path):
    """In a list of SharePoint the title comes first, and it may not repeat today."""
    assert sources.look(file(tmp_path, "Título;Unidades;ID\nCafé;10;1\nTé;5;2\n"))["key"] == ["id"]
    assert sources.look(file(tmp_path, "Título;Unidades\nCafé;10\nTé;5\n"))["key"] == ["titulo"]


def test_a_dataflow_from_a_connection(tmp_path, monkeypatch):
    behind(monkeypatch)
    plan = draft(tmp_path, monkeypatch, ["dbo.orders"], "--connection", "Shop", "--by", "sold_at", "--load", "dataflow")
    assert any("type Lakehouse" in problem for problem in build.validate(plan))  # it needs one more connection to write
    plan["second_connection"] = {"id": "L", "name": "lake"}
    assert build.validate(plan) == [] and "bronze_notebook" not in plan["names"]
    state = {"workspace_id": "w", "items": {"lakehouse": "l", "dataflow": "d"}, "sources": {}}
    about, mashup = definitions.dataflow(plan, state, {plan["connection"]["id"]: "A", "L": "B"})
    assert [json.loads(one["connectionId"]) for one in about["connections"]] == [{"ClusterId": "A", "DatasourceId": plan["connection"]["id"]}, {"ClusterId": "B", "DatasourceId": "L"}]
    name = next(iter(plan["tables"]))
    assert set(about["queriesMetadata"]) == {"AsText", "Tidy", name, f"{name}_DataDestination"}
    assert f'shared #"{name}" = let' in mashup and '{"ID", "id"}' in mashup and "shared Tidy = (source as table)" in mashup
    assert "gatewayObjectId" not in about  # the connections in the cloud have a gatewayId too: only the ones behind a real gateway say it
    plan["connection"]["gateway"] = "G"
    assert definitions.dataflow(plan, state, {plan["connection"]["id"]: "A", "L": "B"})[0]["gatewayObjectId"] == "G"
    first = definitions.pipeline(plan, state, True)["properties"]["activities"][0]
    assert first["type"] == "RefreshDataflow" and "externalReferences" not in first


def test_ask_again_only_what_changes_nothing(monkeypatch):
    asked, empty = [], (1, "[UnexpectedError] Expecting value: line 1 column 1 (char 0)")
    monkeypatch.setattr(fabric.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(fabric, "run_now", lambda *args: asked.append(args) or (empty if len(asked) == 1 else (0, "well")))
    assert fabric.run("get", "x") == (0, "well") and len(asked) == 2
    for order in (("job", "run", "x"), ("api", "-A", "fabric", "x", "-X", "post"), ("import", "x"), ("rm", "x")):
        asked.clear()
        assert fabric.run(*order) == empty and len(asked) == 1  # it could have arrived: it is not sent twice
    monkeypatch.setattr(fabric, "run_now", lambda *args: asked.append(args) or (1, "[AuthenticationFailed] Failed to get access token"))
    asked.clear()
    with pytest.raises(SystemExit, match="STOPPED: Fabric does not accept your sign-in.*fab auth login. Then do this same step again"):
        fabric.run("import", "x")
    assert len(asked) == 3  # without the sign-in nothing was sent


NO_NETWORK = "[UnexpectedError] HTTPSConnectionPool(host=&#x27;login.microsoftonline.com&#x27;, port=443): Max retries exceeded with url: /x (Caused by NameResolutionError(&quot;HTTPSConnection(host=&#x27;login.microsoftonline.com&#x27;, port=443): Failed to resolve&quot;))"


@pytest.mark.parametrize("said, why", [
    (NO_NETWORK, r"login\.microsoftonline\.com does not answer \(NameResolutionError\)"),
    ("Importing...\n[UnexpectedError] An unexpected error occurred: HTTPSConnectionPool(host='onelake.dfs.fabric.microsoft.com', port=443): Read timed out. (read timeout=240)", r"onelake\.dfs\.fabric\.microsoft\.com does not answer\."),
    ("[UnexpectedError] An unexpected error occurred: (&#x27;Connection aborted.&#x27;, ConnectionResetError(10054, &#x27;closed&#x27;))", "it does not answer"),
])
def test_without_a_connection_nothing_is_missing(monkeypatch, capsys, said, why):
    """Without a network, the workspace was said not to exist, and the guide proposed to create it."""
    asked = []
    monkeypatch.setattr(fabric.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(fabric, "run_now", lambda *args: asked.append(args) or (1, said))
    for question in (lambda: fabric.run("get", "Sales.Workspace"), lambda: build.fabric_table("Sales/shop/orders"), lambda: build.from_fabric("workspaces/x", "workspace with the id x")):
        with pytest.raises(SystemExit, match=f"STOPPED: there is no connection with Fabric: {why}.*Nothing is lost: when it is back, do this same step again"):
            question()
    asked.clear()
    with pytest.raises(SystemExit):
        fabric.run("import", "x")
    assert len(asked) == 1  # it could have arrived: it is not sent twice
    monkeypatch.setattr(build.shutil, "which", lambda name: name)
    for signed in (False, True):  # it can go away at any moment: also between the sign-in and the workspace
        monkeypatch.setattr(fabric, "run_now", lambda *args: (0, "Logged In: True") if signed and args[0] == "auth" else (1, said))
        assert not build.check("Sales")
        printed = capsys.readouterr().out
        assert "MISSING: there is no connection with Fabric" in printed and "does not exist" not in printed and "not signed in" not in printed


def test_a_short_cut_of_the_network_does_not_stop_a_question(monkeypatch):
    answers = [(1, NO_NETWORK), (1, NO_NETWORK), (0, "W")]
    monkeypatch.setattr(fabric.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(fabric, "run_now", lambda *args: answers.pop(0))
    assert fabric.run("get", "Sales.Workspace") == (0, "W")


def test_a_notebook_that_could_not_reach_its_source_is_not_a_cut_of_fabric(monkeypatch):
    failed = (1, "[JobFailed] The run failed: HTTPSConnectionPool(host='api.example.com', port=443): Max retries exceeded")
    monkeypatch.setattr(fabric, "run_now", lambda *args: failed)
    assert fabric.run("job", "run", "x") == failed


@pytest.mark.parametrize("said, printed", [
    ("[NotFound] The Workspace 'Sales.Workspace' could not be found", "The workspace 'Sales' does not exist or you cannot open it. Create it in"),
    ("[InternalServerError] something broke", "Fabric did not say if the workspace 'Sales' is there. Do this again.\n[InternalServerError] something broke"),
])
def test_a_workspace_that_is_not_there(monkeypatch, capsys, said, printed):
    monkeypatch.setattr(build.shutil, "which", lambda name: name)
    monkeypatch.setattr(fabric, "run_now", lambda *args: (0, "Logged In: True") if args[0] == "auth" else (1, said))
    assert not build.check("Sales") and f"MISSING: {printed}" in capsys.readouterr().out


def test_delete_after_a_pipeline_deleted_by_hand(tmp_path, monkeypatch, capsys):
    """Its pipeline, in the recycle bin, holds the dataflow: restored from there, the project goes on deleting."""
    import remove
    there, calls = {"dataflow": "D"}, []

    class Fake:
        folder, state = tmp_path, {"items": {"pipeline": "P", "dataflow": "D"}, "names": {"pipeline": "p"}}

        def __init__(self, folder): pass
        def path(self, kind): return kind
        def type(self, kind): return kind
        def exists(self, kind): return kind in there
        def runs_there(self, kind): return []
        def ours(self, kind): return kind in there or bool(self.state["items"].pop(kind, None)) and False
        def save(self): pass

    def run(*args):
        calls.append(args)
        if args[1] == "dataflow" and "pipeline" not in [name for _, name in emptied]:
            return 1, "[ItemHasAssociations] The item can't be deleted"
        there.pop(args[1])
        return 0, ""

    emptied = []
    monkeypatch.setattr(remove, "Project", Fake)
    monkeypatch.setattr(remove, "run", run)
    monkeypatch.setattr(remove, "fab", lambda *args: "P")
    monkeypatch.setattr(remove, "let_go", lambda project, target: emptied.append(("empty", target)))
    monkeypatch.setattr(sys, "argv", ["remove.py", str(tmp_path), "--yes"])
    with pytest.raises(SystemExit, match="restore it from there"):
        remove.main()
    assert Fake.state["items"] == {"dataflow": "D"} and not emptied
    there["pipeline"] = "P"  # the person restores it
    remove.main()
    assert emptied == [("empty", "pipeline")] and not there and [args[1] for args in calls] == ["dataflow", "pipeline", "dataflow"]


@pytest.mark.parametrize("value, form, kind", [
    ("2026-11-03 09:05", "yyyy-M-d H:mm", "datetime"), ("03-11-2026 09:05", "d-M-yyyy H:mm", "datetime"), ("23-11-2026 9:05:07", "d-M-yyyy H:mm:ss", "datetime"),
    ("2026/11/03 09:05", "yyyy/M/d H:mm", "datetime"), ("2026/11/03 09:05:07", "yyyy/M/d H:mm:ss", "datetime"), ("11/23/2026 09:05", "M/d/yyyy H:mm", "datetime"),
    ("11/23/2026 19:05:07", "M/d/yyyy H:mm:ss", "datetime"), ("11/23/2026 9:05 PM", "M/d/yyyy h:mm a", "datetime"), ("11/23/2026 9:05:07 am", "M/d/yyyy h:mm:ss a", "datetime"),
    ("23.11.2026", "d.M.yyyy", "date"), ("20261123", "yyyyMMdd", "date"), ("2026-11", "yyyy-M", "date")])
def test_more_formats_of_date(tmp_path, value, form, kind):
    column = sources.look(file(tmp_path, f"id;when\n1;{value}\n2;{value}\n"))["columns"]["when"]
    assert (column["type"], column["format"], column["not_readable"], column["notes"]) == (kind, form, 0, [])


def test_what_is_read_as_a_date_and_what_is_not():
    guess = lambda *values: sources.guess(list(values), ";")[0]
    assert guess("20260001", "20260002") == {"type": "integer"}  # a code of eight digits is not a date
    assert guess("20261301", "20261103") == {"type": "integer"}
    assert guess("18501103") == {"type": "integer"}
    assert guess("1234-5", "1235-6") == {"type": "text"}
    assert sources.convert("2026113", {"type": "date", "format": "yyyyMMdd"}) is None  # Spark wants the eight digits
    assert sources.convert("11/23/2026 9:05\u202fPM", {"type": "datetime", "format": "M/d/yyyy h:mm a"}) is None  # and a plain space
    assert sources.convert("11/23/2026 9:05 PM", {"type": "datetime", "format": "M/d/yyyy h:mm a"}).hour == 21


@pytest.mark.parametrize("values, form, asks", [
    (("01/02/2026 9:05", "03/04/2026 10:00"), "d/M/yyyy H:mm", True), (("01/02/2026 9:05:00", "03/04/2026 10:00:00"), "d/M/yyyy H:mm:ss", True),
    (("01/02/2026 9:05", "03/25/2026 10:00"), "M/d/yyyy H:mm", False), (("25/02/2026 9:05", "03/04/2026 10:00"), "d/M/yyyy H:mm", False),
    (("01/02/2026", "03/04/2026"), "d/M/yyyy", True), (("11/3/2026 9:05 AM",), "M/d/yyyy h:mm a", False)])
def test_day_or_month_first_with_a_time_too(values, form, asks):
    column, notes = sources.guess(list(values), ";")
    assert (column["format"], bool(notes)) == (form, asks)


TABLE = "id;day;product;amount\n1;03/11/2026;Tea;2,5\n2;04/11/2026;Total protein;3,5\n3;05/11/2026;Coffee;4,0\n"


def same_as_clean(tmp_path, text, clean=TABLE):
    found = sources.read(file(tmp_path, text))
    assert found["content"] == clean.encode("utf-8")
    return found.get("cut")


@pytest.mark.parametrize("above", ["Report, November 2026\n", "Report, November 2026\nFrom 1, to 30\n;;;\n", "Sales;;;\n", "Informe de ventas\n;Norte;;\n"])
def test_lines_of_title_above_the_names(tmp_path, above):
    assert same_as_clean(tmp_path, above + TABLE)["above"] == len([line for line in above.splitlines() if line.strip(";")])


@pytest.mark.parametrize("below", ["Total;;;10,0\n", "TOTALES;;;10,0\n;;Total general;10,0\n", "Total: Norte;;;6,0\nGrand total;;;10,0\n", "Total;10,0\n"])
def test_rows_of_totals_at_the_end(tmp_path, below):
    assert same_as_clean(tmp_path, TABLE + below) == {"totals": below.count("\n")}


@pytest.mark.parametrize("text", [
    TABLE, TABLE + "4;;Total protein;2,0\n", TABLE + "Total protein;06/11/2026;Tea;1,0\n", "product;amount\nTea;1\nTotal protein;2\n", TABLE + ";;;\n",
    "product;amount\nTotal;\n",  # without them there would be no data
    "id;day;product;amount\n1;;Total;\n2;04/11/2026;Tea;3,5\n"])
def test_what_is_read_well_does_not_change(tmp_path, text):
    assert same_as_clean(tmp_path, text, text) is None


@pytest.mark.parametrize("text, said", [
    ("id;day;;amount\n1;03/11/2026;Tea;2,5\n", "without a name"), ("id,\n1,a\n2,b\n", "without a name"), ("name,\nAna,Madrid\nLuis,Sevilla\n", "without a name"),
    ("a,b,,\n1,2,x,y\n3,4,x,y\n", "without a name"), ("a,b\n1,2\n1,2,3\n", "1 rows"), ("a;b;c\n1;2;3\n1;2\n", "1 rows"), ("Report\n", "does not look like a table")])
def test_a_missing_name_is_not_a_title(tmp_path, text, said):
    with pytest.raises(sources.SourceError, match=said):
        sources.read(file(tmp_path, text))


def test_it_says_what_to_do_when_the_titles_cannot_be_skipped(tmp_path):
    with pytest.raises(sources.SourceError, match="delete them"):
        sources.read(file(tmp_path, "Report,\nmonth,sales\n1,2\n"))


def test_empty_columns_without_a_name(tmp_path):
    assert sources.read(file(tmp_path, "id;a;;b;\n1;2;;3;\n4;5;;6;\n"))["content"] == b"id;a;b\n1;2;3\n4;5;6\n"


def test_what_was_left_out_is_said(tmp_path, capsys):
    build.print_look(sources.look(file(tmp_path, "Report\nNovember\n" + TABLE + "Total;;;10,0\n")))
    assert "NOTE: 2 lines above the names of the columns, and 1 row of totals at the end, were left out. Say it to the person" in capsys.readouterr().out
    build.print_look(sources.look(file(tmp_path, TABLE)))
    assert "NOTE" not in capsys.readouterr().out


def test_a_web_address_stays_as_it_is(monkeypatch):
    """The notebook downloads it again, as it is: what is left out here would still be in Fabric."""
    answer = types.SimpleNamespace(read=lambda size: b"a,b\n1,2\nTotal,\n")
    monkeypatch.setattr(sources.urllib.request, "urlopen", lambda *args, **more: contextlib.nullcontext(answer))
    assert sources.read("https://example.com/data.csv")["content"] == b"a,b\n1,2\nTotal,\n"


def test_an_excel_with_a_title_totals_and_empty_columns(tmp_path):
    openpyxl = pytest.importorskip("openpyxl")
    book = openpyxl.Workbook()
    for row in (["Sales of November"], [], ["id", "product", "amount"], [1, "Tea", 2.5], [2, "Coffee", 4], ["Total", None, 6.5]):
        book.active.append(row)
    book.active["F4"].number_format = "0.00"
    book.save(tmp_path / "a.xlsx")
    book.save(tmp_path / "b.xlsx")
    one = sources.read(str(tmp_path / "a.xlsx"))
    assert one["content"] == b"id,product,amount\n1,Tea,2.5\n2,Coffee,4\n" and one["cut"] == {"above": 1, "totals": 1, "columns": 3}  # D to F have nothing but a format in F4
    both = sources.read(str(tmp_path / "*.xlsx"))
    assert both["cut"] == {"above": 2, "totals": 2, "columns": 6} and len(both["rows"]) == 4
    spec = {"key": ["id"], "required": [], "columns": {"id": {"type": "integer"}, "amount": {"type": "decimal"}}}
    assert [row["amount"] for row in sources.clean(str(tmp_path / "a.xlsx"), spec)] == [2.5, 4.0]


@pytest.mark.parametrize("lang, word, label", [("es", "mes", "Mes (fecha)"), ("en", "month", "Month (date)")])
def test_a_column_of_the_file_called_like_the_month(tmp_path, monkeypatch, capsys, lang, word, label):
    rows = "\n".join(f"2026-{month:02};Email;{month * 10}" for month in range(1, 12))
    title = word.capitalize()
    plan = draft(tmp_path, monkeypatch, [file(tmp_path, f"{title};channel;cases\n{rows}\n")], "--lang", lang, "--total", f"Cases=cases", "--by", word)
    said = capsys.readouterr().out
    assert plan["tables"]["data"]["columns"][f"{word}_1"] == {"original": title, "type": "date", "format": "yyyy-M", "label": label}
    assert plan["gold"]["by"] == [f"{word}_1"] and build.validate(plan) == []
    assert definitions.name_in_model(plan, f"{word}_1") == label and definitions.label(plan, word) == title
    assert f"In the plan it is {word}_1, and in the report {label}." in said
    assert [row[f"{word}_1"].month for row in sources.clean(plan["tables"]["data"]["from"], plan["tables"]["data"])] == list(range(1, 12))


def test_the_month_can_be_the_key_and_is_not_added_up(tmp_path, monkeypatch):
    rows = "\n".join(f"{month};{month:02}/11/2026;{month * 1.5}" for month in range(1, 13))
    plan = draft(tmp_path, monkeypatch, [file(tmp_path, f"Mes;day;amount\n{rows}\n")], "--lang", "es")
    assert plan["tables"]["data"]["key"] == ["mes_1"] and "mes_1" not in json.dumps(plan["gold"]["measures"])
    assert plan["tables"]["data"]["columns"]["mes_1"]["label"] == "Mes (fichero)" and build.validate(plan) == []


def test_the_repeated_names_are_said(tmp_path, monkeypatch):
    plan = draft(tmp_path, monkeypatch, [file(tmp_path, "id,day\n1,2026-11-03\n")])
    plan["gold"]["measures"] = [{"name": "day", "count": True}]
    assert "Two columns or totals of the gold table have the same name: day. Give one of them another name." in build.validate(plan)
