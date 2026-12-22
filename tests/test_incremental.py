"""Loading only what is new, without Fabric: the choices, the code of the notebooks and what the totals must be."""
import ast
import json
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills/new-project/scripts"))
import build
import changes
import incremental
import sources

DAY_2 = {"es": "ventas_dia_2.csv", "en": "sales_day_2.csv"}
DESTINATIONS = {
    "lakehouse": {"type": "Lakehouse", "name": "cafe_data", "ours": True, "workspace_id": "W", "id": "L", "path": "w.Workspace/cafe_data.Lakehouse"},
    "warehouse": {"type": "Warehouse", "name": "cafe_wh", "ours": True, "workspace_id": "W", "id": "D", "path": "p", "url": "jdbc:sqlserver://s:1433;database={cafe_wh}"},
    "sqldatabase": {"type": "SQLDatabase", "name": "cafe_db", "ours": True, "workspace_id": "W", "id": "D", "path": "p", "url": "jdbc:sqlserver://s:1433;database={cafe_db}"},
}


def example(tmp_path, monkeypatch, lang="es", to="lakehouse", load="notebook"):
    monkeypatch.setattr(sys, "argv", ["build.py", "draft", str(tmp_path / "cafe"), "--project", "Cafe", "--workspace", "w", "--from", "example", "--lang", lang, "--to", to, "--load", load])
    build.main()
    plan = build.Project(tmp_path / "cafe").plan
    plan["incremental"] = incremental.propose(plan)
    return plan


def compiles(notebook):
    """The notebook is Python that can be read: the cells, without the lines that Fabric uses to separate them."""
    ast.parse("\n".join(line for line in notebook.splitlines() if not line.startswith("# ")))
    return notebook


def files(plan, lang):
    day_1 = plan["tables"][plan["gold"]["main"]]["from"]
    return [day_1, str(build.EXAMPLE / lang / DAY_2[lang])]


def test_the_proposal_for_the_example(tmp_path, monkeypatch):
    plan = example(tmp_path, monkeypatch)
    assert plan["incremental"] == {"gold": "overwrite", "tables": {
        "ventas": {"new": "files", "watermark": None, "deletes": "none", "flag": None, "bronze": "append", "silver": "merge"},
        "productos": {"new": "files", "watermark": None, "deletes": "none", "flag": None, "bronze": "overwrite", "silver": "merge"}}}
    assert not incremental.validate(plan)
    plan["incremental"]["gold"] = "merge"
    assert not incremental.validate(plan) and incremental.date_column(plan) == "fecha"


@pytest.mark.parametrize("change, problem", [
    ({"silver": "merge", "key": []}, "merge needs a key"),
    ({"new": "watermark", "watermark": "unidades"}, "a watermark is for tables in Fabric"),
    ({"new": "all", "bronze": "append"}, "bronze rewrites it"),
    ({"deletes": "flag", "flag": "nothing"}, "flag has to be the column"),
    ({"deletes": "full", "silver": "append"}, "silver has to be merge"),
    ({"bronze": "overwrite", "silver": "overwrite"}, "only the last file"),
    ({"silver": "sometimes"}, "silver has to be one of"),
    ({"new": "watermark", "watermark": "fecha", "bronze": "overwrite"}, "bronze = append"),
])
def test_choices_that_do_not_work_are_refused(tmp_path, monkeypatch, change, problem):
    plan = example(tmp_path, monkeypatch)
    if "key" in change:
        plan["tables"]["ventas"]["key"] = change.pop("key")
    plan["incremental"]["tables"]["ventas"] |= change
    assert any(problem in found for found in incremental.validate(plan)), incremental.validate(plan)


def test_gold_merge_needs_a_date_and_to_know_what_changed(tmp_path, monkeypatch):
    plan = example(tmp_path, monkeypatch)
    plan["incremental"]["gold"] = "merge"
    plan["incremental"]["tables"]["ventas"]["silver"] = "overwrite"
    assert any("cannot be overwrite" in problem for problem in incremental.validate(plan))
    plan = example(tmp_path, monkeypatch)
    plan["incremental"]["gold"] = "merge"
    plan["gold"]["by"] = ["categoria"]
    assert any("has to be seen by a date" in problem for problem in incremental.validate(plan))


def test_with_a_copy_files_are_always_added(tmp_path, monkeypatch):
    plan = example(tmp_path, monkeypatch, load="copy")
    assert {choice["bronze"] for choice in plan["incremental"]["tables"].values()} == {"append"}
    plan["incremental"]["tables"]["productos"]["bronze"] = "overwrite"
    assert any("bronze = append" in problem for problem in incremental.validate(plan))


@pytest.mark.parametrize("lang", ["es", "en"])
def test_what_the_second_day_must_leave(tmp_path, monkeypatch, lang):
    """The truth of the demo: a sale corrected and six new. Merge keeps the latest version, append keeps both, overwrite only the new."""
    plan = example(tmp_path, monkeypatch, lang)
    main, (day_1, day_2) = plan["gold"]["main"], files(plan, lang)
    spec, lookups = plan["tables"][main], {name: sources.clean(spec["from"], spec) for name, spec in plan["tables"].items() if name != main}
    names = [measure["name"] for measure in plan["gold"]["measures"]]

    def totals(rows):
        found = sources.totals(plan, {main: rows, **lookups})
        return [round(found[name], 2) for name in names]

    assert totals(sources.clean(day_1, spec)) == [18751.9, 8806]
    assert totals(sources.clean([day_1, day_2], spec)) == [19004.1, 8932]  # merge
    assert totals(sources.clean(day_1, spec) + sources.clean(day_2, spec)) == [19067.9, 8961]  # append
    assert totals(sources.clean(day_2, spec)) == [316.0, 155]  # overwrite with only what arrived


def test_the_latest_batch_wins_and_columns_must_be_the_same(tmp_path):
    first, second, other = tmp_path / "1.csv", tmp_path / "2.csv", tmp_path / "3.csv"
    first.write_text("id,units\n1,5\n2,7\n", encoding="utf-8")
    second.write_text("id,units\n2,\n3,4\n", encoding="utf-8")
    other.write_text("id,amount\n1,5\n", encoding="utf-8")
    spec = {"key": ["id"], "required": ["units"], "columns": {"id": {"original": "id", "type": "integer"}, "units": {"original": "units", "type": "integer"}}}
    assert sorted(row["id"] for row in sources.clean([str(first), str(second)], spec)) == [1, 3]  # the last version of 2 has no units: it goes
    with pytest.raises(sources.SourceError):
        sources.clean([str(first), str(other)], spec)


@pytest.mark.parametrize("lang", ["es", "en"])
@pytest.mark.parametrize("to", list(DESTINATIONS))
@pytest.mark.parametrize("load", ["notebook", "copy"])
@pytest.mark.parametrize("gold", ["overwrite", "merge"])
def test_the_notebooks_can_be_read(tmp_path, monkeypatch, lang, to, load, gold):
    plan = example(tmp_path, monkeypatch, lang, to, load)
    plan["incremental"]["gold"] = gold
    assert not incremental.validate(plan)
    found = {name: {"file": f"{name}.csv", "delimiter": ";" if lang == "es" else ",", "encoding": "utf-8"} for name in plan["tables"]}
    if load == "notebook":
        assert "load_files(" in compiles(changes.bronze_notebook(plan, found))
    silver = compiles(changes.silver_notebook(plan))
    assert "full = False" in silver and ("copied=True" in silver) == (load == "copy")
    notebook = compiles(changes.gold_notebook(plan, DESTINATIONS[to]))
    assert f'MAIN, DATE, MODE = "{plan["gold"]["main"]}", "{incremental.date_column(plan)}", "{gold}"' in notebook
    assert ("WHEN NOT MATCHED BY SOURCE" in notebook) == (to != "lakehouse")


def test_the_pipeline_adds_the_new_files_and_can_load_everything_again(tmp_path, monkeypatch):
    plan = example(tmp_path, monkeypatch, "en", load="copy")
    state = {"workspace_id": "W", "items": {"lakehouse": "L", "silver_notebook": "S", "gold_notebook": "G"},
             "sources": {name: {"file": f"{name}.csv", "delimiter": ",", "encoding": "utf-8"} for name in plan["tables"]}}
    content = changes.pipeline(plan, state, True)["properties"]
    copies = {activity["name"]: activity["typeProperties"] for activity in content["activities"] if activity["type"] == "Copy"}
    assert copies["Copy sales"]["source"]["storeSettings"]["wildcardFileName"] == "sales__*.csv"
    assert copies["Copy sales"]["source"]["additionalColumns"][0]["value"] == "$$FILEPATH"
    assert {copy["sink"]["tableActionOption"] for copy in copies.values()} == {"Append"}
    assert content["parameters"]["full"]["defaultValue"] is False
    notebooks = [activity for activity in content["activities"] if activity["type"] == "TridentNotebook"]
    assert len(notebooks) == 2 and all("full" in activity["typeProperties"]["parameters"] for activity in notebooks)


def tables_in_fabric():
    """A table in Fabric with a column that grows when a row changes, and another that marks the deleted ones."""
    return {"project": "Shop", "language": "en", "workspace": "w", "load": "notebook", "destination": {"type": "Lakehouse", "existing": None},
            "names": {"lakehouse": "shop_data"}, "layers": {"bronze": "bronze", "silver": "silver", "gold": "gold"},
            "tables": {"orders": {"from": "w/l/dbo/orders", "key": ["order_id"], "required": [], "query": 'let Source = Sql.Database("s", "d") in Source{[Schema="dbo",Item="orders"]}[Data]',
                                  "columns": {"order_id": {"original": "Order ID", "type": "integer"}, "order_date": {"original": "OrderDate", "type": "date"},
                                              "modified_at": {"original": "Modified At", "type": "datetime"}, "amount": {"original": "Amount", "type": "decimal"},
                                              "is_deleted": {"original": "IsDeleted", "type": "text"}}}},
            "gold": {"table": "orders_by_day", "main": "orders", "joins": [], "by": ["order_date"], "measures": [{"name": "Amount", "sum": "amount"}]}}


@pytest.mark.parametrize("source", ["fabric", "connection"])
def test_a_watermark_for_tables_and_connections(source):
    plan = tables_in_fabric() | {"source": source}
    if source == "connection":
        plan["connection"] = {"id": "C", "name": "Shop"}
    plan["incremental"] = incremental.propose(plan)
    assert plan["incremental"]["tables"]["orders"] == {"new": "watermark", "watermark": "modified_at", "deletes": "none", "flag": None, "bronze": "append", "silver": "merge"}
    plan["incremental"]["tables"]["orders"] |= {"deletes": "flag", "flag": "is_deleted"}
    plan["incremental"]["gold"] = "merge"
    assert not incremental.validate(plan)
    bronze = compiles(changes.bronze_notebook(plan, {"orders": {"path": "abfss://x/Tables/dbo/orders"}}))
    assert ('"append", "modified_at", "Modified At", "datetime", None)' in bronze) == (source == "connection")  # the source itself filters, by its own name of the column
    assert ('"append", "modified_at")' in bronze) == (source == "fabric")
    assert 'flag="is_deleted"' in compiles(changes.silver_notebook(plan))
    compiles(changes.gold_notebook(plan, DESTINATIONS["lakehouse"]))
    plan["incremental"]["tables"]["orders"]["deletes"] = "full"
    assert any("deletes = full" in problem for problem in incremental.validate(plan))


def test_the_watermark_as_power_query_writes_it():
    namespace = {}
    exec("import datetime\n" + changes.CONNECTION.split("def load(")[0], namespace)
    import datetime
    assert namespace["m_literal"](datetime.datetime(2026, 12, 1, 8, 30, 5, 500000)) == "#datetime(2026, 12, 1, 8, 30, 5.5)"
    assert namespace["m_literal"](datetime.date(2026, 12, 1)) == "#date(2026, 12, 1)"
    assert namespace["m_literal"](365) == "365"
    assert namespace["m_literal"]('2026-12-01T10:30:00Z "x"') == '"2026-12-01T10:30:00Z ""x"""'  # as it came from an API: a text


def test_a_plan_written_by_hand_is_read(tmp_path, monkeypatch, capsys):
    plan = example(tmp_path, monkeypatch, "en")
    plan["incremental"]["gold"] = "merge"
    assert incremental.print_plan(plan)
    out = capsys.readouterr().out
    assert "| sales | each file that arrives | append | merge (upsert) by sale_id | not seen |" in out
    assert "only the days that changed are added up again, by date" in out


@pytest.mark.parametrize("load", ["notebook", "copy"])
def test_what_a_load_of_the_second_day_says(tmp_path, monkeypatch, capsys, load):
    """The numbers that the notebooks leave after the second day, as run reads them: every Match has to be yes."""
    import types

    import definitions
    plan = example(tmp_path, monkeypatch, "es", load=load)
    plan["incremental"]["gold"] = "merge"
    day_1, day_2 = files(plan, "es")
    batch = "ventas__20261222T080000_0123456789ab.csv"
    state = {"done": ["bronze", "silver", "gold"], "batches": {
        "ventas": [{"file": "ventas.csv", "local": day_1, "loaded": True}, {"file": batch, "local": day_2, "loaded": False}],
        "productos": [{"file": "productos.csv", "local": plan["tables"]["productos"]["from"], "loaded": True}]}}
    project = types.SimpleNamespace(plan=plan, state=state, save=lambda: None)
    sums = {definitions.measure_column(plan, measure): value for measure, value in zip(plan["gold"]["measures"], (19004.1, 8932))}
    nothing_new = {"first": False, "mode": "merge", "rows_before": 4, "rows_read": 0, "repeated_removed": 0, "empty_removed": 0, "gone": 0, "same_key_other_values_in_one_batch": 0, "values_not_readable": {}}
    checks = {
        "silver": {
            "ventas": {"first": False, "mode": "merge", "rows_before": 364, "rows_read": 7, "repeated_removed": 0, "empty_removed": 0, "gone": 0, "same_key_other_values_in_one_batch": 0,
                       "values_not_readable": {}, "inserted": 6, "updated": 1, "deleted": 0, "rows_after": 370,
                       "compare": {"before": {"rows": 364, "Ventas": 18751.9, "Unidades vendidas": 8806}, "arrived": {"rows": 7, "Ventas": 316.0, "Unidades vendidas": 155},
                                   "after": {"rows": 370, "Ventas": 19004.1, "Unidades vendidas": 8932}}},
            "productos": nothing_new | {"inserted": 0, "updated": 0, "deleted": 0, "rows_after": 4}},
        "gold": {"mode": "merge", "why_everything": None, "days_changed": 2, "rows": {"inserted": 4, "changed": 1, "deleted": 0, "same": 3}, "rows_added_by_the_joins": 0,
                 "rows_saved": 120, "totals_in_silver": sums, "totals_in_gold": sums}}
    if load == "notebook":
        nothing = {"mode": "overwrite", "new": "files", "files": [], "files_not_loaded": [], "files_already_in_bronze": [], "rows_before": 4, "rows_added": 0, "rows_after": 4}
        checks["bronze"] = {"ventas": {"mode": "append", "new": "files", "files": [batch], "files_not_loaded": [], "files_already_in_bronze": [], "rows_before": 371, "rows_added": 7, "rows_after": 378},
                            "productos": nothing}
    else:
        checks["silver"]["ventas"]["files_copied"], checks["silver"]["productos"]["files_copied"] = [batch], []
    incremental.report(project, checks, False)
    out = capsys.readouterr().out
    assert "NO, something is wrong" not in out and out.count("Match: yes") == 2 + (1 if load == "notebook" else 0) + 1, out
    assert "the files, worked out here without Fabric" in out and state["batches"]["ventas"][1]["loaded"]
    assert "Ventas: append 19067.9 · merge (what was done) 19004.1 · overwrite with what arrived 316.0" in out
    assert "6 added, 1 changed, 0 deleted" in out and "2 day(s) added up again: 4 rows added, 1 changed, 0 deleted, 3 the same" in out


def an_api():
    """An API in a web connection, whose answers have the address of the next page, and dates written as text."""
    plan = tables_in_fabric() | {"source": "connection", "connection": {"id": "C", "name": "Shop"}}
    orders = plan["tables"]["orders"]
    orders["columns"]["modified_at"] |= {"format": "yyyy-M-d'T'H:mm:ss[.SSSSSS]XXX"}
    orders["web"] = {"base": "https://a.com/api", "relative": "orders", "asked": {}, "list": "value", "pages": {"by": "link", "field": ["@odata.nextLink"]},
                     "columns": [column["original"] for column in orders["columns"].values()]}
    orders["query"] = sources.web_query(orders["web"])
    plan["incremental"] = incremental.propose(plan)
    return plan


def test_an_api_asks_only_for_what_is_new():
    plan = an_api()
    plan["incremental"]["tables"]["orders"]["since_in_address"] = "$filter=ModifiedAt gt {since}"
    assert not incremental.validate(plan)
    bronze = compiles(changes.bronze_notebook(plan, {}))
    assert "    since = null,\n" in bronze and '#"$filter" = Text.Replace(' in bronze
    assert '"modified_at", "Modified At", "datetime", "yyyy-M-d\'T\'H:mm:ss[.SSSSSS]XXX")' in bronze  # its highest moment, not the last text in alphabetical order
    namespace = {}
    exec("import datetime\n" + changes.CONNECTION.split("def load(")[0], namespace)
    asked = plan["tables"]["orders"]["query"]
    assert namespace["SINCE"] not in asked  # what the first guide loads reads everything
    for wrong, problem in [("$filter=ModifiedAt gt 2026", "{since}"), ("size", "{since}")]:
        plan["incremental"]["tables"]["orders"]["since_in_address"] = wrong
        assert any(problem in found for found in incremental.validate(plan))
    plan["tables"]["orders"]["web"]["asked"] = {"$filter": "x"}
    plan["incremental"]["tables"]["orders"]["since_in_address"] = "$filter={since}"
    assert any("already has $filter" in found for found in incremental.validate(plan))
    del plan["tables"]["orders"]["web"]
    assert any("looked at before" in found for found in incremental.validate(plan))


def test_a_watermark_written_day_first_is_refused():
    plan = an_api()
    plan["tables"]["orders"]["columns"]["modified_at"]["format"] = "d/M/yyyy H:mm"
    assert any("comes written as d/M/yyyy H:mm" in problem for problem in incremental.validate(plan))


def test_the_history_of_a_table(tmp_path, monkeypatch, capsys):
    plan = example(tmp_path, monkeypatch, "en", "warehouse")
    plan["incremental"]["tables"]["products"]["silver"] = "history"
    assert not incremental.validate(plan)
    silver = compiles(changes.silver_notebook(plan))
    assert 'history("products", key=["product_id"], required=[], columns=' in silver and 'update("sales"' in silver
    gold = compiles(changes.gold_notebook(plan, DESTINATIONS["warehouse"]))
    assert "goes with the version that was valid on its date" in gold and '(F.col("product_id") == F.col("_key")) & fits' in gold and '.filter("_current")' not in gold
    incremental.print_plan(plan)
    out = capsys.readouterr().out
    assert "keep the history by product_id (SCD type 2)" in out and "Gold joins each sales with the version of products that was valid on its date" in out
    plan["incremental"]["tables"]["sales"] |= {"silver": "history", "deletes": "full"}
    assert not incremental.validate(plan)
    assert 'data = spark.read.format("delta").load(f"{base}/Tables/silver/sales").filter("_current")' in compiles(changes.gold_notebook(plan, DESTINATIONS["lakehouse"]))
    assert 'deletes="full"' in compiles(changes.silver_notebook(plan))
    plan["tables"]["products"]["key"] = []
    assert any("history needs a key" in problem for problem in incremental.validate(plan))


def test_what_a_load_with_history_says(capsys):
    facts = {"first": False, "mode": "history", "rows_before": 4, "rows_read": 4, "inserted": 1, "updated": 1, "deleted_in_the_source": 0, "rows_after": 5, "current_after": 4}
    assert incremental.report_history("products", facts, False)
    out = capsys.readouterr().out
    assert "1 new versions (new rows or changed ones), 1 versions closed. Nothing is deleted: 4 versions before + 1 = 5 now, 4 of them valid now. Match: yes" in out


def test_a_folder_that_is_not_a_project(tmp_path):
    with pytest.raises(SystemExit, match=r"is not a project: it has no plan\.json.*/fabric-starter:new-project"):  # new-data without a project points to the first guide
        build.Project(tmp_path / "old")
