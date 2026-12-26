"""Loading only what is new, without Fabric: the choices, the code of the notebooks and what the totals must be."""
import ast
import datetime
import json
import pathlib
import os
import re
import subprocess
import sys
import types

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills/new-project/scripts"))
import build
import changes
import definitions
import incremental
import sources
from fake_fabric import FakeFabric

DAY_2 = {"es": "ventas_dia_2.csv", "en": "sales_day_2.csv"}
DESTINATIONS = {
    "lakehouse": {"type": "Lakehouse", "name": "cafe_data", "ours": True, "workspace_id": "W", "id": "L", "path": "w.Workspace/cafe_data.Lakehouse"},
    "warehouse": {"type": "Warehouse", "name": "cafe_wh", "ours": True, "workspace_id": "W", "id": "D", "path": "p", "url": "jdbc:sqlserver://s:1433;database={cafe_wh}"},
    "sqldatabase": {"type": "SQLDatabase", "name": "cafe_db", "ours": True, "workspace_id": "W", "id": "D", "path": "p", "url": "jdbc:sqlserver://s:1433;database={cafe_db}"},
}


def example(tmp_path, monkeypatch, lang="es", to="lakehouse", load="notebook"):
    monkeypatch.setattr(sys, "argv", ["build.py", "draft", str(tmp_path / "cafe"), "--project", "Cafe", "--workspace", "w", "--from", "example", "--lang", lang, "--to", to, "--load", load, "--again"])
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

    assert totals(sources.clean(day_1, spec)) == [18751.9, 8806, 364]
    assert totals(sources.clean([day_1, day_2], spec)) == [19004.1, 8932, 370]  # merge
    assert totals(sources.clean(day_1, spec) + sources.clean(day_2, spec)) == [19067.9, 8961, 371]  # append
    assert totals(sources.clean(day_2, spec)) == [316.0, 155, 7]  # overwrite with only what arrived


@pytest.mark.parametrize("lang", ["es", "en"])
def test_what_the_third_day_must_leave(tmp_path, monkeypatch, lang):
    """Four new sales, that arrive only in Production: with them its totals are not the ones of Tests any more."""
    plan = example(tmp_path, monkeypatch, lang)
    main, days = plan["gold"]["main"], [*files(plan, lang), str(build.EXAMPLE / lang / incremental.DAY_3[lang])]
    plan["gold"]["measures"].append({"name": "with tax", "sum": f"{plan['gold']['measures'][0]['sum']} * 1.1"})
    lookups = {name: sources.clean(spec["from"], spec) for name, spec in plan["tables"].items() if name != main}

    def totals(files):
        found = sources.totals(plan, {main: sources.clean(files, plan["tables"][main]), **lookups})
        return [round(found[measure["name"]], 2) for measure in plan["gold"]["measures"]]

    assert totals(days[:2]) == [19004.1, 8932, 370, 20904.51] and totals(days[2:]) == [88.0, 44, 4, 96.8] and totals(days) == [19092.1, 8976, 374, 21001.31]
    assert [pathlib.Path(day).read_bytes().count(b"\r") for day in days] == [0, 0, 0] and all(pathlib.Path(day).read_bytes().endswith(b"\n") for day in days)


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
    assert content["concurrency"] == 1  # pressed twice, the second run waits for the first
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


@pytest.mark.parametrize("language, start, words", [("en", "It understands", "“(.+?)”"), ("es", "Entiende", "«(.+?)»")])
def test_the_words_of_the_guide_mark_a_deleted_row(language, start, words):
    """The guide says what a column can say in a deleted row. The notebook has to understand each word: with another one the row stays, and nothing warns."""
    guide = (pathlib.Path(__file__).parents[1] / "guide" / f"{language}.md").read_text(encoding="utf-8")
    said = re.findall(words, next(line for line in guide.splitlines() if start in line).split(start)[1])
    assert len(said) == 6 and set(said) <= set(changes.FLAGGED)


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
    assert "| sales | each file that arrives | append | merge by sale_id | not seen |" in out
    assert "only the days that changed are added up again, by date" in out


@pytest.mark.parametrize("load", ["notebook", "copy"])
@pytest.mark.parametrize("other", [False, True])  # True: another run (the button of the pipeline in Fabric) loaded the batch before
def test_what_a_load_of_the_second_day_says(tmp_path, monkeypatch, capsys, load, other):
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
    sums = {definitions.measure_column(plan, measure): value for measure, value in zip(plan["gold"]["measures"], (19004.1, 8932, 370))}
    nothing_new = {"first": False, "mode": "merge", "rows_before": 4, "rows_read": 0, "repeated_removed": 0, "empty_removed": 0, "gone": 0, "same_key_other_values_in_one_batch": 0, "values_not_readable": {}}
    checks = {
        "silver": {
            "ventas": {"first": False, "mode": "merge", "rows_before": 364, "rows_read": 7, "repeated_removed": 0, "empty_removed": 0, "gone": 0, "same_key_other_values_in_one_batch": 0,
                       "values_not_readable": {}, "inserted": 6, "updated": 1, "deleted": 0, "rows_after": 370,
                       "compare": {"before": {"rows": 364, "Ventas": 18751.9, "Unidades": 8806, "Líneas de venta": 364}, "arrived": {"rows": 7, "Ventas": 316.0, "Unidades": 155, "Líneas de venta": 7},
                                   "after": {"rows": 370, "Ventas": 19004.1, "Unidades": 8932, "Líneas de venta": 370}}},
            "productos": nothing_new | {"inserted": 0, "updated": 0, "deleted": 0, "rows_after": 4}},
        "gold": {"mode": "merge", "why_everything": None, "days_changed": 2, "rows": {"inserted": 4, "changed": 1, "deleted": 0, "same": 3}, "rows_added_by_the_joins": 0,
                 "rows_saved": 120, "totals_in_silver": sums, "totals_in_gold": sums}}
    if load == "notebook":
        nothing = {"mode": "overwrite", "new": "files", "files": [], "files_not_loaded": [], "files_already_in_bronze": [], "rows_before": 4, "rows_added": 0, "rows_after": 4}
        checks["bronze"] = {"ventas": {"mode": "append", "new": "files", "files": [batch], "files_not_loaded": [], "files_already_in_bronze": [], "rows_before": 371, "rows_added": 7, "rows_after": 378},
                            "productos": nothing}
        if other:
            checks["bronze"]["ventas"] |= {"files": [], "files_already_in_bronze": [batch], "in_bronze": ["ventas.csv", batch]}
    else:
        checks["silver"]["ventas"]["files_copied"], checks["silver"]["productos"]["files_copied"] = ([] if other else [batch]), []
        checks["silver"]["ventas"]["in_bronze"] = [batch]
    incremental.report(project, checks, False)
    out = capsys.readouterr().out
    assert "NO, something is wrong" not in out and out.count("Match: yes") == 3 + (1 if load == "notebook" and not other else 0) + 1, out
    assert "the files, worked out here without Fabric" in out and state["batches"]["ventas"][1]["loaded"]
    assert "Ventas: append 19067.9 · merge (what was done) 19004.1 · overwrite with what arrived 316.0" in out
    assert "6 added, 1 changed, 0 deleted. 364 rows before, 370 now" in out and "2 days added up again: 4 rows added, 1 changed, 0 deleted, 3 the same" in out
    assert "THE THREE WAYS, with ventas: what each one would leave in silver, starting from what was there just before this load" in out
    if load == "copy":
        assert f"the copy added {'0 files' if other else '1 file: ' + batch}\n" in out
    elif other:
        assert "no new file. Nothing changed (1 file already in bronze, not loaded again)" in out


def said_of(capsys, name, facts, *, full=False, bronze=None, plan=None, **state):
    """What run prints of one table, from the numbers that its notebooks left."""
    import types
    plan = plan or tables_in_fabric() | {"source": "fabric"}
    plan.setdefault("incremental", incremental.propose(plan))
    gold = {"why_everything": None, "days_changed": 1, "rows": {"inserted": 1, "changed": 0, "deleted": 0, "same": 0}, "rows_added_by_the_joins": 0, "rows_saved": 1, "without_match": {"shops": 1},
            "totals_in_silver": {"total_amount": 1.0}, "totals_in_gold": {"total_amount": 1.0}}
    checks = {"bronze": {name: {"mode": "append", "new": "all", "files": [], "rows_before": 1, "rows_added": 1, "rows_after": 2} | (bronze or {})}, "gold": gold,
              "silver": {name: {"first": False, "mode": "merge", "repeated_removed": 0, "empty_removed": 0, "gone": 0, "inserted": 0, "updated": 0, "deleted": 0} | facts}}
    incremental.report(types.SimpleNamespace(plan=plan, state={"done": [], **state}, save=lambda: None), checks, full)
    return capsys.readouterr().out


@pytest.mark.parametrize("deletes, facts, said", [
    ("full", {"rows_read": 5, "deleted": 1, "rows_before": 6, "rows_after": 5}, "5 rows came from bronze. 0 added, 0 changed, 1 deleted (5 were already the same). 6 rows before, 5 now. Match: yes"),
    ("flag", {"rows_read": 5, "deleted": 1, "gone": 1, "rows_before": 6, "rows_after": 5}, "5 rows came from bronze. 0 added, 0 changed, 1 deleted (4 were already the same). 6 rows before, 5 now. Match: yes"),
    ("flag", {"rows_read": 5, "gone": 1, "rows_before": 5, "rows_after": 5}, "0 deleted (4 were already the same, 1 left out: repeated, empty, without a value they need or marked as deleted). 5 rows before"),
    ("none", {"rows_read": 9, "inserted": 2, "updated": 3, "repeated_removed": 2, "empty_removed": 1, "rows_before": 6, "rows_after": 8},
     "2 added, 3 changed, 0 deleted (1 was already the same, 3 left out: repeated, empty, without a value they need or marked as deleted). 6 rows before, 8 now"),
    ("none", {"rows_read": 1, "updated": 1, "rows_before": 1, "rows_after": 1}, "orders: 1 row came from bronze. 0 added, 1 changed, 0 deleted. 1 row before, 1 now. Match: yes"),
])
def test_the_rows_of_a_merge_add_up(capsys, deletes, facts, said):
    """With deletes = full, the row that was deleted is the one that did not come: it was taken from the ones that did."""
    plan = tables_in_fabric() | {"source": "fabric"}
    plan["incremental"] = incremental.propose(plan)
    plan["incremental"]["tables"]["orders"]["deletes"] = deletes
    out = said_of(capsys, "orders", facts, plan=plan)
    assert said in out
    assert "1 day added up again: 1 row added" in out and "1 row in gold, one for each order_date" in out and "1 row of orders without a match in shops: it is added up without its columns" in out


def test_loading_everything_again_counts_older_versions(capsys):
    """The rows that go when all of bronze is read again are not only repeated: most of them are earlier versions."""
    out = said_of(capsys, "orders", {"first": True, "rows_read": 10, "repeated_removed": 2, "rows_after": 8}, full=True)
    assert "orders: loaded everything again, as asked: 10 rows read from bronze - 2 repeated or older versions of the same row - 0 empty - 0 without a value they need or marked as deleted = 8 rows" in out


def test_the_first_load_says_why_a_watermark_adds_nothing(capsys):
    facts = {"first": True, "rows_read": 6, "rows_after": 6}
    bronze = {"new": "watermark", "watermark": "modified_at", "watermark_before": "2026-12-23 11:15:00", "rows_before": 6, "rows_added": 0, "rows_after": 6}
    why = "orders: bronze already had its rows up to there, from before, and they are not brought again. Silver and gold, below, are made again with all of them"
    out = said_of(capsys, "orders", facts, bronze=bronze, first_load={"full": False, "started": True})
    assert "orders: rows with modified_at above 2026-12-23 11:15:00: 6 rows before + 0 added = 6 now. Match: yes\n  " + why in out and "NOTHING CHANGED" not in out
    assert why not in said_of(capsys, "orders", {"rows_read": 0, "rows_before": 6, "rows_after": 6}, bronze=bronze)  # in the loads after it, there is nothing to explain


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
    assert "keep the history by product_id (SCD type 2)" in out and "Gold joins each row of sales with the version of products that was valid on its date" in out
    assert "_valid_from and _valid_to, the dates of each version, are in UTC and not in the local time" in out
    plan["language"] = "es"
    incremental.print_plan(plan)
    out = capsys.readouterr().out
    assert "Gold une cada fila de sales con la versión de products" in out and "_valid_from y _valid_to, las fechas de cada versión, van en hora UTC y no en la hora local" in out
    plan["incremental"]["tables"]["sales"] |= {"silver": "history", "deletes": "full"}
    assert not incremental.validate(plan)
    assert 'data = spark.read.format("delta").load(f"{base}/Tables/silver/sales").filter("_current")' in compiles(changes.gold_notebook(plan, DESTINATIONS["lakehouse"]))
    assert 'deletes="full"' in compiles(changes.silver_notebook(plan))
    plan["tables"]["products"]["key"] = []
    assert any("history needs a key" in problem for problem in incremental.validate(plan))


KEEPS = {"en": "products keeps the history: a change closes the version that was valid and opens a new one. Nothing is deleted.",
         "es": "products guarda el historial: un cambio cierra la versión que valía y abre otra nueva. No se borra nada."}
GONE = {"en": "A row deleted in the source closes its last version.", "es": "Una fila borrada en el origen cierra su última versión."}


@pytest.mark.parametrize("lang, deletes, cell", [
    ("en", "none", "not seen"), ("en", "full", "they close their version: each batch is the whole source"), ("en", "flag", "they close their version when category says so"),
    ("es", "none", "no se ven"), ("es", "full", "cierran su versión: cada lote es el origen entero"), ("es", "flag", "cierran su versión cuando lo dice category"),
])
def test_the_plan_of_a_history_only_speaks_of_deleted_rows_if_it_sees_them(tmp_path, monkeypatch, capsys, lang, deletes, cell):
    """The table said that they are not seen and, two lines below, the plan said what each one does."""
    plan = example(tmp_path, monkeypatch, "en")
    plan["language"] = lang
    plan["incremental"]["tables"]["products"] |= {"silver": "history", "bronze": "append", "deletes": deletes, "flag": "category" if deletes == "flag" else None}
    capsys.readouterr()
    assert incremental.print_plan(plan)
    lines = capsys.readouterr().out.splitlines()
    assert [line for line in lines if line.startswith("| products |")][0].endswith(f"| {cell} |")
    assert KEEPS[lang] + ("" if deletes == "none" else f" {GONE[lang]}") in lines


def test_what_a_load_with_history_says(capsys):
    facts = {"first": False, "mode": "history", "rows_before": 4, "rows_read": 4, "inserted": 1, "updated": 1, "deleted_in_the_source": 0, "rows_after": 5, "current_after": 4}
    assert incremental.report_history("products", facts, False)
    out = capsys.readouterr().out
    assert "products: 4 rows came from bronze. 1 new version (a new row or a changed one), 1 version closed. Nothing is deleted: 4 versions before + 1 = 5 now, 4 of them valid now. Match: yes" in out
    incremental.report_history("products", facts | {"rows_read": 1, "inserted": 2, "updated": 0, "rows_after": 6}, False)
    assert "products: 1 row came from bronze. 2 new versions (new rows or changed ones), 0 versions closed." in capsys.readouterr().out


ONLY_NEW = {"en": "WARNING: {} only grows with new rows. If a row that is already here changes, that change will not be seen, and no load will give an error.",
            "es": "AVISO: {} solo crece con filas nuevas. Si cambia una fila que ya está aquí, ese cambio no se verá, y ninguna carga dará error."}
IF_NEW = {"en": "WARNING: if {} stays the same when a row of orders is corrected, that change will not be seen, and no load will give an error.",
          "es": "AVISO: si {} no cambia cuando se corrige una fila de orders, esa corrección no se verá, y ninguna carga dará error."}


@pytest.mark.parametrize("lang", ["en", "es"])
@pytest.mark.parametrize("change, silver, mark, said", [
    ("fix", "merge", "order_id", ONLY_NEW), ("hist", "merge", "order_id", ONLY_NEW), ("fix", "merge", "ticket_number", ONLY_NEW), ("new", "history", "order_id", ONLY_NEW),
    ("fix", "merge", "order_date", IF_NEW), ("fix", "merge", "modified_at", None), ("new", "merge", "order_id", None), ("new", "append", "order_date", None),
])
def test_a_watermark_that_does_not_see_the_changes(capsys, lang, change, silver, mark, said):
    """The plan came out clean, and the corrections were lost in silence."""
    plan = tables_in_fabric() | {"source": "fabric", "language": lang, "needs": {"change": change}}
    plan["tables"]["orders"]["columns"]["ticket_number"] = {"original": "Ticket", "type": "integer"}
    plan["incremental"] = incremental.propose(plan)
    plan["incremental"]["tables"]["orders"] |= {"new": "watermark", "watermark": mark, "bronze": "append", "silver": silver}
    assert incremental.print_plan(plan)
    out = capsys.readouterr().out
    assert [text for text in (*ONLY_NEW.values(), *IF_NEW.values()) if text.format(mark) in out] == ([said[lang]] if said else [])
    assert ("{0}" in out or "{1}" in out) is False
    if silver == "history":
        assert ("are in UTC" if lang == "en" else "van en hora UTC") in out


@pytest.mark.parametrize("lang, said", [("en", "the dates of each version, are the ones of modified_at, as the source writes them"), ("es", "las fechas de cada versión, son las de modified_at, tal como las escribe el origen")])
def test_the_dates_of_a_history_with_a_watermark(capsys, lang, said):
    plan = tables_in_fabric() | {"source": "fabric", "language": lang}
    plan["incremental"] = incremental.propose(plan)
    plan["incremental"]["tables"]["orders"]["silver"] = "history"
    assert incremental.print_plan(plan)
    out = capsys.readouterr().out
    assert said in out and "UTC" not in out and 'moment="modified_at"' in changes.silver_notebook(plan)


def waiting(tmp_path, monkeypatch, plan, delimiter):
    """The example, after apply, where files can arrive, and its Fabric."""
    there, folder = FakeFabric(monkeypatch), tmp_path / "cafe"
    definitions.write(folder / "plan.json", plan)
    definitions.write(folder / "state.json", {"done": ["bronze", "silver", "gold"], "items": {"lakehouse": there.make("cafe_data.Lakehouse")}, "workspace": "w", "workspace_id": "W", "names": plan["names"], "layers": plan["layers"],
                                              "goes_to": plan["destination"], "tables": [], "incremental": plan["incremental"], "sources": {name: {"delimiter": delimiter} for name in plan["tables"]}})
    return folder, there


def test_a_file_with_one_row(tmp_path, monkeypatch, capsys):
    folder, there = waiting(tmp_path, monkeypatch, example(tmp_path, monkeypatch, "en"), ",")
    (tmp_path / "one.csv").write_text("SaleId,Date,ProductId,Units,Price\n372,2026-12-02,1,3,1.5\n", encoding="utf-8")
    incremental.arrive(folder, "sales", str(tmp_path / "one.csv"), False)
    assert ".csv, with 1 row, to Files/landing/new of" in capsys.readouterr().out


def test_a_folder_that_is_not_a_project(tmp_path):
    with pytest.raises(SystemExit, match=r"is not a project: it has no plan\.json.*/fabric-starter:new-project"):  # new-data without a project points to the first guide
        build.Project(tmp_path / "old")


def test_a_file_that_arrives(tmp_path, monkeypatch, capsys):
    folder, there = waiting(tmp_path, monkeypatch, example(tmp_path, monkeypatch), ";")
    lines = (build.EXAMPLE / "es" / DAY_2["es"]).read_text(encoding="utf-8").splitlines()
    moved = tmp_path / "otro orden.csv"  # the same columns in another order: they are put back in the order of the first file
    moved.write_text("".join(";".join(line.split(";")[number] for number in (1, 0, 4, 3, 2)) + "\n" for line in lines), encoding="utf-8")
    incremental.arrive(folder, "ventas", str(moved), False)
    (name, content), = there.files.items()  # with its name, and nothing else
    assert re.fullmatch(r"landing/new/ventas__\d{8}T\d{6}_[0-9a-f]{12}\.csv", name) and content.decode("utf-8").splitlines() == lines
    incremental.arrive(folder, "ventas", str(build.EXAMPLE / "es" / DAY_2["es"]), False)  # the same rows as the last one, with another name: not uploaded
    assert "It was not uploaded again" in capsys.readouterr().out and len(there.files) == 1
    other = tmp_path / "otro.csv"
    other.write_text(lines[0] + "\n" + "372;02/12/2026;1;10;1,5\n", encoding="utf-8")
    incremental.arrive(folder, "ventas", str(other), False)
    monkeypatch.setattr(incremental, "datetime", types.SimpleNamespace(datetime=types.SimpleNamespace(now=lambda zone: datetime.datetime(2026, 12, 3)), timezone=datetime.timezone))
    incremental.arrive(folder, "ventas", str(moved), False)  # A, B and A again: it can be right, so it goes, and the person is asked
    assert "NOTE: it is the same as" in capsys.readouterr().out and len(there.files) == 3
    short = tmp_path / "corto.csv"
    short.write_text("".join(line.rsplit(";", 1)[0] + "\n" for line in lines), encoding="utf-8")
    with pytest.raises(SystemExit, match="Missing: Precio. ventas has: Id venta, Fecha, Id producto, Unidades, Precio. Nothing was uploaded"):
        incremental.arrive(folder, "ventas", str(short), False)


@pytest.mark.parametrize("lang", ["es", "en"])
def test_each_day_of_the_example_arrives_with_its_number(tmp_path, monkeypatch, capsys, lang):
    """Without a number it is the second one, as always, also with the folder after it."""
    folder, there = waiting(tmp_path, monkeypatch, example(tmp_path, monkeypatch, lang), {"es": ";", "en": ","}[lang])

    def arrives(*words):
        capsys.readouterr()
        monkeypatch.setattr(sys, "argv", ["load.py", "arrive", *words])
        incremental.main()
        said = capsys.readouterr().out
        return next((rows for rows in (7, 4) if f"with {rows} rows, to Files/landing/new" in said), "the same as the last file" if "is the same as the last file" in said else said)
    assert [arrives(str(folder), "--example"), arrives("--example", str(folder)), arrives(str(folder), "--example", "2")] == [7, "the same as the last file", "the same as the last file"]
    assert [arrives(str(folder), "--example", "3"), arrives("--example", "3", str(folder))] == [4, "the same as the last file"]
    assert [content.decode("utf-8") for content in there.files.values()] == [(build.EXAMPLE / lang / name[lang]).read_text(encoding="utf-8") for name in (incremental.DAY_2, incremental.DAY_3)]
    with pytest.raises(SystemExit):
        arrives(str(folder), "--example", "4")
    assert len(there.files) == 2


def test_a_row_without_its_key_is_left_out(tmp_path):
    origin = tmp_path / "pedidos.csv"
    origin.write_text("id;importe\n1;5\n;7\n;9\n2;3\n", encoding="utf-8")
    spec = {"key": ["id"], "required": [], "columns": {"id": {"original": "id", "type": "integer"}, "importe": {"original": "importe", "type": "integer"}}}
    assert sorted(row["importe"] for row in sources.clean(str(origin), spec)) == [3, 5]  # a merge could not find them again: they go in every load


def test_one_load_at_a_time(tmp_path):
    (tmp_path / "loading.lock").write_text(f"{os.getpid()}\n", encoding="utf-8")  # another load of this project is running
    project = types.SimpleNamespace(folder=tmp_path, plan={}, state={})
    with pytest.raises(SystemExit, match="another load of this project started at .* Nothing was done"):
        incremental.load(project, False)
    assert (tmp_path / "loading.lock").exists()  # it is the other one's: it stays


def test_a_load_that_was_cut_does_not_stop_the_next_one(tmp_path, monkeypatch, capsys):
    ended = subprocess.Popen([sys.executable, "-c", ""])
    ended.wait()
    assert incremental.alive(os.getpid()) and not incremental.alive(ended.pid)
    (tmp_path / "loading.lock").write_text(f"{ended.pid}\n", encoding="utf-8")
    runs = [{"status": "InProgress"}]
    project = types.SimpleNamespace(folder=tmp_path, plan={}, state={"items": {"pipeline": "P"}}, runs_there=lambda kind: runs, name=lambda kind: kind, link=lambda kind: "https://x")
    done = []
    monkeypatch.setattr(incremental, "load_once", lambda *_: done.append(True))
    with pytest.raises(SystemExit, match="pipeline is running now in Fabric"):  # cut here, but it goes on there
        incremental.load(project, False)
    runs[0] = {"status": "Completed"}
    (tmp_path / "loading.lock").write_text(f"{ended.pid}\n", encoding="utf-8")
    incremental.load(project, False)
    assert done and not (tmp_path / "loading.lock").exists() and "was cut on this computer" in capsys.readouterr().out


def test_a_plan_changed_by_hand(tmp_path):
    for text, problem in (("[]", "is not a plan of this guide"), ("{}", "it has no workspace"), ('{"a": ', "is not well written")):
        (tmp_path / "plan.json").write_text(text, encoding="utf-8")
        with pytest.raises(SystemExit, match=problem):
            build.Project(tmp_path)


def test_a_change_made_in_fabric_itself(tmp_path, monkeypatch, capsys):
    project = object.__new__(build.Project)
    project.folder, project.plan = tmp_path, {}
    target = tmp_path / "fabric" / "cafe_2_silver.Notebook"
    target.mkdir(parents=True)
    (target / "notebook-content.py").write_text("# as the guide wrote it\n", encoding="utf-8")
    project.state = {"names": {"silver_notebook": "cafe_2_silver"}, "items": {"silver_notebook": "S"}, "written": {"silver_notebook": build.mark(target)}, "in_fabric": {"silver_notebook": "seen"}}
    there = {"now": ("seen", {"notebook-content.py": b"# as the guide wrote it\n"})}
    monkeypatch.setattr(project, "in_fabric", lambda kind: there["now"])
    assert not project.changed_in_fabric("silver_notebook")  # as the guide left it
    there["now"] = None
    assert not project.changed_in_fabric("silver_notebook")  # not in Fabric any more: it is written again
    there["now"] = ("other", {"notebook-content.py": b"# changed in Fabric\n"})
    assert project.changed_in_fabric("silver_notebook") and "was changed in Fabric itself" in capsys.readouterr().out
    assert (target / "notebook-content.py").read_text(encoding="utf-8") == "# changed in Fabric\n"
    there["now"] = ("another", {"notebook-content.py": b"# changed in Fabric once more\n"})
    assert project.changed_in_fabric("silver_notebook") and (target / "notebook-content.py").read_text(encoding="utf-8") == "# changed in Fabric once more\n"
    (target / "notebook-content.py").write_text("# changed here too\n", encoding="utf-8")
    there["now"] = ("the last one", {"notebook-content.py": b"# and in Fabric\n"})
    assert not project.changed_in_fabric("silver_notebook")  # changed in both places: the one of here is kept, and the guide stops
    assert (target / "notebook-content.py").read_text(encoding="utf-8") == "# changed here too\n"


def test_a_sql_database_keeps_its_table(tmp_path, monkeypatch):
    """Deleted and created again, the report is without the table for minutes: it is emptied and filled, also when loading only what is new."""
    import definitions
    plan = example(tmp_path, monkeypatch, "en", to="sqldatabase")
    place = DESTINATIONS["sqldatabase"]
    for notebook in (definitions.gold_notebook(plan, place), changes.gold_notebook(plan, place)):
        assert 'sql("DELETE FROM gold.' in notebook and 'mode("append" if same else "overwrite")' in notebook and "save(table)" in notebook


def test_an_upload_cut_halfway_is_not_a_change_of_the_person(tmp_path, monkeypatch):
    project = build.Project.__new__(build.Project)
    project.folder, project.plan = tmp_path, {}
    project.state = {"names": {"silver_notebook": "cafe_2_silver"}, "items": {"silver_notebook": "S"}, "written": {"silver_notebook": "old"}, "in_fabric": {"silver_notebook": "seen"}}
    monkeypatch.setattr(project, "look_at", lambda kinds: {"silver_notebook": (("seen", {}), True)})
    monkeypatch.setattr(project, "path", lambda kind: "x")
    monkeypatch.setattr(project, "upload", lambda *args: (_ for _ in ()).throw(SystemExit("STOPPED: cut")))
    with pytest.raises(SystemExit):
        project.publish("silver_notebook", lambda target: definitions.write(target / "notebook-content.py", "# new"))
    saved = json.loads((tmp_path / "state.json").read_text(encoding="utf-8"))
    target = tmp_path / "fabric" / "cafe_2_silver.Notebook"
    assert saved["written"]["silver_notebook"] == build.mark(target) and "silver_notebook" not in saved["in_fabric"]


def test_status_does_not_ask_to_approve_a_plan_that_is_already_applied(tmp_path, monkeypatch, capsys):
    plan = example(tmp_path, monkeypatch)
    capsys.readouterr()
    incremental.print_plan(plan)
    assert "Nothing has been changed yet" in capsys.readouterr().out
    incremental.print_plan(plan, done=True)
    said = capsys.readouterr().out
    assert "This is how the project loads now." in said and "Nothing has been changed yet" not in said and "ask if it is right" not in said
