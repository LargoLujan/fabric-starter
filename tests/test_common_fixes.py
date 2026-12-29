"""Small faults of the code that all the guides share, found by reading it. Each test is the one that failed before its fix."""
import json
import pathlib
import re
import shutil
import urllib.parse
import uuid

import pytest

import build
import connections
import definitions
import fabric
import govern
import incremental
import ship
import sources
import test_steps
from coffee import Coffee
from fake_fabric import FakeFabric
from test_apply_run import built, load
from test_coffee import until_the_second_day
from test_govern import cafe, do
from test_production import another_total
from test_ship import DAY_1, DAY_2, GOLD, Shop, Tables
from test_steps import ROOT, deletes, every_cut, new_project, state_of, step


@pytest.mark.parametrize("name, text, said", [
    ("plan.json", "{", " is not well written: "),
    ("plan.json", "{}", " is not a plan of this guide: it has no workspace"),
    ("state.json", "{", " is not well written: "),
])
def test_a_file_that_cannot_be_read_says_its_folder(tmp_path, name, text, said):
    """With Tests and Production there are two of each, and the person has to know which one to put right."""
    folder = tmp_path / "Ventas café - producción"
    definitions.write(folder / "plan.json", dict.fromkeys(("workspace", "destination", "names", "layers", "tables", "gold"), {}))
    (folder / name).write_text(text, encoding="utf-8")
    with pytest.raises(SystemExit) as stopped:
        build.Project(folder)
    assert f"{folder / name}{said}" in str(stopped.value)


def test_the_guide_of_new_data_knows_the_third_day():
    """Claude only uses what its guide says that there is: without this, nobody finds the file of the third day."""
    said = (ROOT / "skills/new-data/SKILL.md").read_text(encoding="utf-8").split("## The example")[1].split("\n## ")[0]
    days = [{lang: sources.read(str(build.EXAMPLE / lang / name)) for lang, name in day.items()} for day in (incremental.DAY_2, incremental.DAY_3)]
    assert '`arrive "<project folder>" --example 3`' in said and "with four new sales" in said
    for lang in ("es", "en"):
        before, new = (table[lang]["rows"] for table in days)
        assert len(new) == 4 and not {row[0] for row in new} & {row[0] for row in before}


def change(folder, how):
    """What Claude writes in plan.json when the person wants something else."""
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    how(plan)
    definitions.write(folder / "plan.json", plan)


def another_table(folder, more=lambda plan: None):
    """One more table: the section of each category. Its file is next to the project."""
    file = folder.parent / "secciones.csv"
    file.write_text("Categoría;Sección\nComida;Cocina\nBebida;Barra\n", encoding="utf-8")

    def how(plan):
        plan["tables"]["secciones"] = {"from": str(file), "key": ["categoria"], "required": [], "columns": {"categoria": {"original": "Categoría", "type": "text"}, "seccion": {"original": "Sección", "type": "text"}}}
        plan["gold"]["joins"].append({"table": "secciones", "from": "productos", "main_column": "categoria", "lookup_column": "categoria"})
        plan["gold"]["by"].append("seccion")
        more(plan)
    change(folder, how)
    return file


def takes_away(plan):
    """The table of the products, and all that gold had of it."""
    del plan["tables"]["productos"]
    plan["gold"] |= {"joins": [], "by": ["fecha"]}


def another_name(old, new):
    def how(plan):
        plan["tables"] = {new if name == old else name: spec for name, spec in plan["tables"].items()}
        plan["gold"]["main"] = new if plan["gold"]["main"] == old else plan["gold"]["main"]
        for join in plan["gold"]["joins"]:
            join |= {field: new for field in ("table", "from") if join.get(field) == old}
    return how


def uses_it(folder, monkeypatch):
    """What the guide of new-data does after a change of the plan."""
    incremental.draft(folder, None, [])
    incremental.apply(folder)
    load(folder, monkeypatch=monkeypatch)


def said_by(capsys, order, *words):
    """What an order says, also if it stops."""
    capsys.readouterr()
    try:
        order(*words)
    except SystemExit as stopped:
        return capsys.readouterr().out + str(stopped)
    return capsys.readouterr().out


@pytest.mark.parametrize("way", ["notebook", "copy"])
def test_another_table_when_it_already_loads_only_what_is_new(tmp_path, monkeypatch, capsys, way):
    """Nobody does the step bronze again, which is the one that wrote down where each table comes from."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch, load=way)
    coffee.files["secciones"] = {}  # bronze does not have this table yet
    file = another_table(folder)
    said = said_by(capsys, uses_it, folder, monkeypatch)
    assert "Uploading secciones.csv. The next load takes it..." in said and "NO, something is wrong" not in said and "NOTE" not in said
    assert coffee.totals() == [19004.1, 8932, 370] and [coffee.total("Ventas", seccion=[one]) for one in ("Cocina", "Barra")] == [10849.2, 8154.9]
    file.write_text("Categoría;Sección\nComida;Cocina\nBebida;Terraza\n", encoding="utf-8")
    assert "secciones__" in said_by(capsys, incremental.arrive, folder, "secciones", str(file), None)  # and it goes on as any other
    load(folder, "--full", monkeypatch=monkeypatch)
    assert "Uploading" not in said_by(capsys, incremental.apply, folder) and [len(batches) for batches in state_of(folder)["batches"].values()] == [2, 1, 2]
    if way == "notebook":  # with a copy, bronze keeps the two files, and here nobody says which version of a row is the last one
        assert [coffee.total("Ventas", seccion=[one]) for one in ("Cocina", "Barra", "Terraza")] == [10849.2, 0, 8154.9]


@pytest.mark.parametrize("how", ["before", "after", "late", "halfway"])
def test_apply_cut_while_a_table_comes(tmp_path, monkeypatch, capsys, how):
    """The same one again ends the work: the first file of the new table is there once, and whole."""
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    another_table(folder)
    incremental.draft(folder, None, [])
    for said, where in every_cut(folder, there, how, lambda: incremental.apply(folder), monkeypatch, capsys):
        state = state_of(folder)
        (batch,) = state["batches"]["secciones"]
        arrived, read = ({path: content for path, content in found.items() if path.startswith("landing/new/secciones")} for found in (there.files, there.read))
        assert arrived == read == {f"landing/new/{batch['file']}": pathlib.Path(batch["local"]).read_bytes()} and all(arrived.values()), where
        assert not batch["loaded"] and not {"left", "hidden"} & set(batch) and "applying" not in state and state["first_load"] and "secciones" in there.items["cafe_1_bronze.Notebook"]["text"], where


def test_what_the_old_version_left_of_a_table(tmp_path, monkeypatch, capsys):
    """Until 0.8.2, apply broke in the middle, and state.json said that bronze had a file that nobody had uploaded. The project goes on from there."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    coffee.files["secciones"] = {}
    another_table(folder)
    incremental.draft(folder, None, [])
    with monkeypatch.context() as old:
        old.setattr(incremental, "new_tables", lambda plan, known: {})
        with pytest.raises(KeyError):
            incremental.apply(folder)
    assert state_of(folder)["batches"]["secciones"][0]["loaded"] and state_of(folder)["applying"]
    uses_it(folder, monkeypatch)
    assert coffee.total("Ventas", seccion=["Cocina"]) == 10849.2 and len(state_of(folder)["batches"]["secciones"]) == 1


@pytest.mark.parametrize("source, way", [("web", "notebook"), ("fabric", "notebook"), ("fabric", "copy")])
def test_another_table_of_any_source(tmp_path, monkeypatch, capsys, source, way):
    """Not only a file: what the notebook, or the copy, needs to know of a table is found when it comes."""
    folder, there = new_project(tmp_path, monkeypatch, load=way)
    origin, where = there.make("origen.Lakehouse"), {"web": "https://example.com/{}.csv", "fabric": "w/origen/dbo/{}"}[source]
    there.rows |= {"dbo/ventas": 371, "dbo/productos": 4, "dbo/secciones": 2}
    monkeypatch.setattr(sources.urllib.request, "urlopen", lambda request, timeout: open(files[request.full_url], "rb"))
    files = {where.format(name): spec["from"] for name, spec in build.Project(folder).plan["tables"].items()} | {where.format("secciones"): str(tmp_path / "secciones.csv")}

    def comes_from(plan):
        plan["source"] = source
        for name, spec in plan["tables"].items():
            spec["from"] = where.format(name)
    change(folder, comes_from)
    for name in build.STEPS:
        step(folder, name, monkeypatch=monkeypatch)
    incremental.draft(folder, None, [])
    incremental.apply(folder)
    another_table(folder, comes_from)
    incremental.draft(folder, None, [])
    said = said_by(capsys, incremental.apply, folder)
    piece = there.items["cafe_pipeline.DataPipeline" if way == "copy" else "cafe_1_bronze.Notebook"]["text"]
    assert "Uploading" not in said and "The notebooks now load only what is new." in said and "secciones" in piece and not any("secciones" in path for path in there.files)
    assert piece.count(f"{origin}/Tables/dbo/" if source == "fabric" and way == "notebook" else origin if source == "fabric" else 'replace = fetch(') == 3


def test_a_new_table_that_is_not_as_the_plan_says(tmp_path, monkeypatch, capsys):
    """Nothing is written or uploaded with it: the notebook would break in the middle of the load."""
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    another_table(folder)
    incremental.draft(folder, None, [])
    before, _ = (folder / "state.json").read_bytes(), there.orders.clear()
    for wrong, name in (({"original": "Zona", "type": "text"}, "Zona"), ({"type": "text"}, "?")):
        change(folder, lambda plan: plan["tables"]["secciones"]["columns"].update(seccion=wrong))
        said = said_by(capsys, incremental.apply, folder)
        assert f"secciones.csv does not have the columns that plan.json says for secciones. It has: Categoría, Sección. The plan says: Categoría, {name}. Nothing was changed." in said
        assert not there.orders and (folder / "state.json").read_bytes() == before


@pytest.mark.parametrize("how", [takes_away, another_name("productos", "articulos"), another_name("ventas", "ventas_cafe")], ids=["goes", "another name", "another name of the main one"])
def test_a_table_that_goes_or_that_changes_its_name(tmp_path, monkeypatch, capsys, how):
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    coffee.files |= {"articulos": {}, "ventas_cafe": {}}
    change(folder, how)
    said = said_by(capsys, incremental.status, folder)
    assert "WARNING: plan.json has changed since apply. Run plan, and apply again to use it." in said
    said = said_by(capsys, incremental.print_plan, build.Project(folder).plan)
    assert said.count("FIX: ") == 1 and "FIX: incremental.tables has to have exactly: " in said
    incremental.draft(folder, None, [])
    said = said_by(capsys, incremental.apply, folder)
    if "ventas_cafe" in build.Project(folder).plan["tables"]:  # its second file was of the table with its old name: without it, the total goes down and nobody knows why
        (second,) = [batch["local"] for batch in state_of(folder)["batches"]["ventas"][1:]]
        assert "NOTE: ventas_cafe begins with the same file as ventas, which is not in plan.json any more." in said and second in said
        incremental.arrive(folder, "ventas_cafe", second, None)
    else:
        assert "NOTE" not in said
    load(folder, monkeypatch=monkeypatch)
    assert coffee.totals() == [19004.1, 8932, 370]


def test_a_table_that_apply_has_not_seen_yet(tmp_path, monkeypatch, capsys):
    """Only plan.json has it. A load would end in Fabric without its numbers, and there is nowhere to put its files."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    file = another_table(folder)
    there.orders.clear()
    said = said_by(capsys, lambda: load(folder, monkeypatch=monkeypatch))
    assert "plan.json has changed since apply. Run plan, and then apply, to use the new choices." in said and not there.orders
    said = said_by(capsys, incremental.arrive, folder, "secciones", str(file), None)
    assert "secciones is new in plan.json, and the notebooks do not know it yet. Nothing was uploaded." in said and not there.orders


def test_gold_still_uses_a_table_that_is_not_there(tmp_path, monkeypatch, capsys):
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    change(folder, lambda plan: plan["tables"].pop("productos"))
    there.orders.clear()
    for order in (incremental.look, incremental.status, incremental.apply, lambda folder: incremental.draft(folder, "merge", [])):
        assert "in plan.json, gold uses productos, which is not in tables any more. Nothing was changed." in said_by(capsys, order, folder) and not there.orders
    change(folder, lambda plan: plan["gold"].update(joins=[], by=["producto"]))  # and one of its columns
    assert "FIX: gold.by has 'producto', which is not in 'ventas'" in said_by(capsys, incremental.look, folder) + said_by(capsys, lambda: uses_it(folder, monkeypatch)) and not there.orders


def test_the_tables_that_come_and_go_travel_to_production(tmp_path, monkeypatch, capsys):
    """The first file of a new one goes with it, as the files of the first trip did, so nobody has to load it there."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    shop.tests.files["secciones"] = shop.production.files["secciones"] = {}
    another_table(shop.folder)
    uses_it(shop.folder, monkeypatch)
    shop.steps("model", "report")
    plan, said = shop.trip()
    assert "Tests has loaded files that Production has not" not in plan and "NO, something is wrong" not in said
    assert shop.production.totals() == shop.tests.totals() == DAY_2 and shop.production.total("Ventas", seccion=["Cocina"]) == 10849.2

    def goes(plan):
        del plan["tables"]["secciones"]
        plan["gold"]["joins"].pop()
        plan["gold"]["by"].remove("seccion")
    shop.write(goes)
    uses_it(shop.folder, monkeypatch)
    shop.steps("model", "report")
    plan, said = shop.trip()
    assert "secciones" not in plan + said and "NO, something is wrong" not in said and shop.production.totals() == shop.tests.totals() == DAY_2


def by_itself(there, coffee):
    """Fabric loads because of its schedule, and this computer does not see it."""
    coffee.run()
    there.checks |= {f"{layer}.json": json.dumps(facts) for layer, facts in coffee.facts.items()}  # each notebook leaves its numbers in the lakehouse, whoever runs it


@pytest.mark.parametrize("to", ["lakehouse", "warehouse"])
def test_the_model_after_the_load_of_a_schedule(tmp_path, monkeypatch, capsys, to):
    """Fabric loaded by itself last night, and this computer has not seen it. The model is right, and the totals that state.json has are the ones of before."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch, to=to)
    incremental.arrive(folder, None, None, 3)
    by_itself(there, coffee)
    for order in (lambda: step(folder, "model", monkeypatch=monkeypatch), lambda: incremental.check_model(build.Project(folder))):
        said = said_by(capsys, order)
        assert "Ventas: 19092.1 in the model, 19092.1 in gold. Match: yes" in said and said.count("Match: yes") == 3 and "yet" not in said, said


SALES, TAX = "(`unidades` * `precio`)", "(`unidades` * `precio` * 1.10)"  # the formula of the example, and the one of somebody who puts the tax inside, in Fabric itself
IN_SUMS, IN_CHECK = '["total_ventas", "{}"]', 'F.sum(F.expr("{}")).alias("total_ventas")'  # the gold notebook has it twice: to make the table, and to check it
IN_AGG = IN_CHECK + ",\n"  # the one of the first guide has no SUMS


def with_tax(gold, *places):
    for place in places:
        assert gold["text"].count(place.format(SALES)) == 1
        gold["text"] = gold["text"].replace(place.format(SALES), place.format(TAX))


def by_hand(checked, gold=20904.51, plan=19004.1, name="cafe_3_gold"):
    return (f"NOTE: {name}, as it is in Fabric, was changed by hand: it does not work out its totals as plan.json says. Ventas is {gold} in gold, and with the plan it is {plan}. "
            f"So the two cannot be compared, and only the person who changed it knows if it is right. The rest is compared as always: {checked}the model with gold. It is here: https://")


@pytest.mark.parametrize("places, line, checked", [
    ([IN_SUMS], "Ventas: 19004.1 in silver, 19004.1 in the files, worked out here without Fabric. Match: yes", "silver with the files, and "),
    ([IN_SUMS, IN_CHECK], "Ventas: 20904.51 in silver, 20904.51 in gold. Match: yes", "silver with gold, and "),
], ids=["in the table", "everywhere"])
def test_a_formula_of_gold_that_somebody_changed_by_hand(tmp_path, monkeypatch, capsys, places, line, checked):
    """Each load said NO, which stops the work, and nothing was wrong: what is worked out here has the formula of the plan. The rest is compared as always."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    with_tax(there.items["cafe_3_gold.Notebook"], *places)
    for more in (["--full"], []):  # and the next one, which finds nothing new
        said = said_by(capsys, lambda: load(folder, *more, monkeypatch=monkeypatch))
        assert "NO, something is wrong" not in said and f"  {line}\n" in said and "  " + by_hand(checked) in said, said
        assert "  Unidades: 8932 in silver, 8932 in gold, 8932 in the files, worked out here without Fabric. Match: yes\n" in said and "  Ventas: 20904.51 in the model, 20904.51 in gold. Match: yes\n" in said


@pytest.mark.parametrize("new", [False, True], ids=["the first guide", "only what is new"])
def test_the_step_gold_with_a_formula_changed_by_hand(tmp_path, monkeypatch, capsys, new):
    """It keeps the change, and then it said that it was a failure."""
    if new:
        folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    else:
        folder, there = new_project(tmp_path, monkeypatch)
        coffee = Coffee(folder, there)
        for name in build.STEPS:
            step(folder, name, monkeypatch=monkeypatch)
    with_tax(there.items["cafe_3_gold.Notebook"], IN_SUMS if new else IN_AGG)
    said = said_by(capsys, lambda: step(folder, "gold", monkeypatch=monkeypatch))
    assert "cafe_3_gold was changed in Fabric itself. The change is kept" in said and "NO, something is wrong" not in said, said
    assert by_hand("") in said if new else by_hand("silver with the files, and ", 20627.09, 18751.9) in said, said


def test_production_with_a_formula_changed_by_hand(tmp_path, monkeypatch, capsys):
    """It was changed in Tests, and it has travelled: here nobody sees it as a change by hand."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    with_tax(shop.there.items[GOLD], IN_SUMS)
    shop.tests.run(full=True)
    shop.to_production()
    said = said_by(capsys, shop.arrives, shop.copy, 3)
    assert "NO, something is wrong" not in said and by_hand("silver with the files, and ", 21001.31, 19092.1, "ventas_cafe_3_gold") in said, said


def test_a_real_failure_is_still_a_no(tmp_path, monkeypatch, capsys):
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    gold, count = there.items["cafe_3_gold.Notebook"], there.leaves["gold"]
    right = gold["text"]

    def loaded(part="totals_in_gold", **wrong):
        """A load whose gold counts something that is not so."""
        there.leaves["gold"] = lambda: (facts := count()) | {part: facts[part] | wrong}
        return said_by(capsys, lambda: load(folder, "--full", monkeypatch=monkeypatch))
    with_tax(gold, IN_SUMS)
    said = loaded(total_unidades=1)  # another total, whose formula is the one of the plan
    assert "Unidades: 8932 in silver, 1 in gold, 8932 in the files, worked out here without Fabric. Match: NO, something is wrong" in said and by_hand("silver with the files, and ") in said, said
    assert "Ventas: 1 in silver, 19004.1 in the files, worked out here without Fabric. Match: NO, something is wrong" in loaded("totals_in_silver", total_ventas=1)
    there.reply("/getDefinition", status=403)
    said = loaded()  # nobody can read the notebook, so nobody knows it
    assert "Ventas: 19004.1 in silver, 20904.51 in gold, 19004.1 in the files, worked out here without Fabric. Match: NO, something is wrong" in said and "by hand" not in said, said
    gold["text"] = right + "\n# mine\n"
    said = loaded(total_ventas=1)  # the change has nothing to do with it
    assert "Ventas: 19004.1 in silver, 1 in gold, 19004.1 in the files, worked out here without Fabric. Match: NO, something is wrong" in said and "by hand" not in said, said
    gold["text"] = right
    change(folder, lambda plan: plan["gold"]["measures"][0].update(sum="unidades * precio * 1.10"))
    said = loaded()  # the plan has changed, and nobody has done the step gold yet
    assert "Ventas: 19004.1 in silver, 19004.1 in gold, 20904.51 in the files, worked out here without Fabric. Match: NO, something is wrong" in said and "by hand" not in said, said


def from_tables(monkeypatch, where):
    """The plan of the coffee when its data are in tables of Fabric. What each table has is the file of the example."""
    monkeypatch.setattr(Tables, "source", {})  # and not what another test left
    does, columns = FakeFabric.does, [{"name": name} for name in ("id_venta", "fecha", "id_producto", "unidades", "precio", "producto", "categoria")]
    monkeypatch.setattr(FakeFabric, "does", lambda area, *words: (0, json.dumps({"result": {"data": columns}})) if words[:2] == ("table", "schema") else does(area, *words))

    def how(plan):
        Tables.source |= {name: spec["from"] for name, spec in plan["tables"].items()}
        plan["source"] = "fabric"
        for name, spec in plan["tables"].items():
            spec["from"] = f"Pruebas/{where}/dbo/{name}"
    return how


BRONZE, PIPELINE = "ventas_cafe_1_bronze.Notebook", "ventas_cafe_pipeline.DataPipeline"


@pytest.mark.parametrize("way, days", [("notebook", 0), ("notebook", 1), ("copy", 0)])
def test_a_change_by_hand_in_what_brings_the_data(tmp_path, monkeypatch, capsys, way, days):
    """They come from a table that is in the workspace of Tests. In Production it is the same one, and only what is of the project is another one."""
    shop = Shop(tmp_path, monkeypatch, capsys, way=way, days=days, change=from_tables(monkeypatch, "origen"), mine=["origen.Lakehouse"], coffee=Tables)
    name = BRONZE if way == "notebook" else PIPELINE
    piece, before = shop.there.items[name], json.loads(shop.there.items[PIPELINE]["text"])["properties"]["activities"]
    if way == "notebook":
        piece["text"] += "\n# mine\n"
    else:  # Fabric does not say that it keeps the order of what is inside
        piece["text"] = json.dumps({"properties": {"activities": [one | {"description": "mine"} for one in before], "concurrency": 1}}, sort_keys=True, indent=2)
    plan, _ = shop.to_production()
    text, tables = shop.other.items[name]["text"], shop.state(shop.folder)["sources"].values()
    assert "También viaja lo que cambiaste a mano en Pruebas" in plan and "mine" in text and shop.production.totals() == shop.tests.totals() == DAY_1
    if way == "notebook":
        assert [one["path"] for one in tables if one["path"] in text] == [f"abfss://{shop.there.number}@onelake.dfs.fabric.microsoft.com/{shop.there.items['origen.Lakehouse']['id']}/Tables/dbo/{table}" for table in ("ventas", "productos")]
    else:
        copies = [[one["typeProperties"][side]["datasetSettings"]["linkedService"]["properties"]["typeProperties"] for side in ("source", "sink")] for one in json.loads(text)["properties"]["activities"] if one["type"] == "Copy"]
        assert copies == [[{"workspaceId": area.number, "artifactId": area.items[house]["id"], "rootFolder": "Tables"} for area, house in ((shop.there, "origen.Lakehouse"), (shop.other, "ventas_cafe_data.Lakehouse"))]] * 2
    assert "No hay nada que llevar" in shop.do("plan")


@pytest.mark.parametrize("where, text", [("origen", 'AREA, HOUSE = "{area}", "{house}"'), ("ventas_cafe_data", 'HOUSE = "{house}"')])
def test_nobody_guesses_where_the_data_are_born(tmp_path, monkeypatch, capsys, where, text):
    """The same id can be of the table that the data come from, which does not change, and of the project, which does. Only the address in one piece says it."""
    shop = Shop(tmp_path, monkeypatch, capsys, days=0, coffee=Tables, mine=["origen.Lakehouse"])
    shop.write(from_tables(monkeypatch, where))
    shop.tests = Tables(shop.folder, shop.there)
    shop.steps(*build.STEPS)
    bronze, address = shop.there.items[BRONZE], shop.state(shop.folder)["sources"]["ventas"]["path"]
    right = bronze["text"]
    bronze["text"] += "\n" + text.format(area=shop.there.number, house=shop.there.items[f"{where}.Lakehouse"]["id"])
    shop.do("draft", "--production", "Producción")
    said = shop.do("plan", code=1)
    assert "FIX: ventas_cafe_1_bronze was changed by hand in Tests, and its data come from a lakehouse of that workspace. In Production that lakehouse is the same one, and the pieces of the project are others." in said and said.count("FIX: ") == 1, said
    assert "nothing was changed" in shop.do("deploy", code="stops") and not shop.other.orders
    bronze["text"] = right + "\n# mine\n"
    shop.trip()
    assert address in shop.other.items[BRONZE]["text"] and shop.other.items[BRONZE]["text"] == bronze["text"] and shop.production.totals() == DAY_1 and "No hay nada que llevar" in shop.do("plan")


@pytest.mark.parametrize("house, text, now", [
    ("origen", "abfss://AREA@onelake.dfs.fabric.microsoft.com/ORIGEN/Tables/dbo/otra", "stays"),
    ("origen", "https://onelake.dfs.fabric.microsoft.com/AREA/ORIGEN/Tables/dbo/ventas", "stays"),
    ("origen", '"default_lakehouse": "ORIGEN",\n# META       "default_lakehouse_name": "origen",\n# META       "default_lakehouse_workspace_id": "AREA"', "stays"),
    ("origen", '"default_lakehouse": "OWN",\n# META       "default_lakehouse_name": "own",\n# META       "default_lakehouse_workspace_id": "AREA"', "changes"),
    ("origen", 'notebookutils.fs.ls("abfss://AREA@onelake.dfs.fabric.microsoft.com/OWN/Files")', "changes"),
    ("origen", 'read("AREA", "ORIGEN")', "not clear"),
    ("own", "abfss://AREA@onelake.dfs.fabric.microsoft.com/OWN/Tables/dbo/ventas", "stays"),
    ("own", "abfss://AREA@onelake.dfs.fabric.microsoft.com/OWN/Tables/dbo/ventas_2", "not clear"),
    ("own", '{"workspaceId": "AREA", "artifactId": "OWN", "rootFolder": "Tables"}', "not clear"),  # a pipeline says the same of where it reads and of where it writes
    ("a connection", 'Lakehouse.Contents(null){[workspaceId = "AREA"]}[Data]{[lakehouseId = "ORIGEN"]}[Data]', "not clear"),
])
def test_what_a_piece_says_of_where_the_data_are_born(tmp_path, house, text, now):
    ids = {name: str(uuid.uuid4()) for name in ("AREA", "ORIGEN", "OWN", "NEW_AREA", "NEW_OWN")}

    def with_ids(text):
        for name in sorted(ids, key=len, reverse=True):
            text = text.replace(name, ids[name])
        return text

    def project(name, area, own):
        folder, where = tmp_path / name, ids["OWN" if house == "own" else "ORIGEN"]
        source = {} if house == "a connection" else {"workspace_id": ids["AREA"], "lakehouse_id": where, "table": "dbo/ventas", "path": f"abfss://{ids['AREA']}@onelake.dfs.fabric.microsoft.com/{where}/Tables/dbo/ventas"}
        definitions.write(folder / "plan.json", dict.fromkeys(("workspace", "destination", "names", "layers", "gold"), {}) | {"tables": {"ventas": {"query": with_ids(text)} if house == "a connection" else {}}})
        definitions.write(folder / "state.json", {"workspace_id": ids[area], "items": {"lakehouse": ids[own]}, "sources": {"ventas": source}})
        return build.Project(folder)
    tests, production, files = project("Tests", "AREA", "OWN"), project("Production", "NEW_AREA", "NEW_OWN"), {"notebook-content.py": with_ids(text).encode("utf-8")}
    production.these(files, tests.ids(), tests.where_born()[1])(tmp_path)
    assert tests.unclear(files) == (now == "not clear")
    if now != "not clear":
        assert (tmp_path / "notebook-content.py").read_text(encoding="utf-8") == with_ids(text if now == "stays" else text.replace("AREA", "NEW_AREA").replace("OWN", "NEW_OWN"))


def address_of(words):
    """What the real fab asks for (1.6.1, read in its code): it takes to pieces what goes after the ? of the address, adds what comes in -P, and writes each value once more for an address."""
    path, _, query = words[3].partition("?")
    asked = dict(one.split("=", 1) for one in words[words.index("-P") + 1].split(",")) if "-P" in words else {}
    for one in filter(None, query.split("&")):
        name, value = one.split("=")
        asked[name] = value
    return path + "?" * bool(asked) + urllib.parse.urlencode(asked)


@pytest.mark.parametrize("next_one, sent", [({"continuationUri": "https://api.fabric.microsoft.com/v1/connections?all=true&continuationToken=A%2BMTAw%2FLDA%3D"}, "A%2BMTAw%2FLDA%3D"), ({}, "A%252BMTAw%252FLDA%253D")],
                         ids=["with its address", "only with its token"])
def test_a_list_with_more_than_one_page(monkeypatch, next_one, sent):
    """Fabric gives the address of the next page, and it has to arrive as it is. When there is only a token, it goes as fab sends it when it follows the pages itself."""
    answers = {"connections?all=true": {"value": [1], "continuationToken": "A%2BMTAw%2FLDA%3D", **next_one}, f"connections?continuationToken={sent}&all=true": {"value": [2], "continuationToken": None}}
    monkeypatch.setattr(fabric, "run_now", lambda *words: (0, json.dumps({"status_code": 200, "text": answers[address_of(words)]})))
    assert connections.pages("connections?all=true") == [1, 2]


def test_a_total_that_is_empty(tmp_path, monkeypatch, capsys):
    """Fabric leaves what is empty out of its answer. That was an error of this program, and it is only a total with nothing to add up."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    count, ask = there.leaves["gold"], there.model
    there.leaves["gold"] = lambda: (facts := count()) | {part: facts[part] | {"total_ventas": None} for part in ("totals_in_silver", "totals_in_gold")}
    there.model = lambda query: ask(query) | {"[m0]": None}
    monkeypatch.setattr(incremental, "expected", lambda project: None)
    for order in (lambda: load(folder, "--full", monkeypatch=monkeypatch), lambda: step(folder, "model", monkeypatch=monkeypatch)):
        said = said_by(capsys, order)
        assert "Ventas: empty in the model, empty in gold. Match: yes" in said and "Unidades: 8932 in the model, 8932 in gold. Match: yes" in said and "NO, something is wrong" not in said, said
    there.model = lambda query: {}
    assert "Ventas: empty in the model, empty in gold. Match: yes\nUnidades: empty in the model, 8932 in gold. Match: NO, something is wrong" in said_by(capsys, order)
    with_tax(there.items["cafe_3_gold.Notebook"], IN_SUMS)
    there.leaves["gold"] = lambda: (facts := count()) | {"totals_in_gold": facts["totals_in_gold"] | {"total_ventas": None}}
    assert "  " + by_hand("", "empty") in said_by(capsys, lambda: load(folder, "--full", monkeypatch=monkeypatch))


def test_a_model_that_has_no_rows_yet(tmp_path, monkeypatch, capsys):
    """What is written in a warehouse takes a moment to reach the model. Until then all its totals are empty, and they are waited for."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch, to="warehouse")
    ask, asked = there.model, []
    there.model = lambda query: asked.append(query) or (ask(query) if len(asked) % 2 == 0 else {})
    for order, wait in ((lambda: step(folder, "model", monkeypatch=monkeypatch), "that the model reads is not ready yet. Waiting..."), (lambda: load(folder, "--full", monkeypatch=monkeypatch), "it does not have the new totals yet. Asking again in 30 seconds...")):
        said = said_by(capsys, order)
        assert wait in said and "Ventas: 19004.1 in the model, 19004.1 in gold. Match: yes" in said and "empty in" not in said, said


def test_two_roles_written_in_another_alphabet(tmp_path, monkeypatch, capsys):
    """Kitchen and Bar in Russian. Their names in Fabric keep only the letters of a to z, and without any they were taken as the same role."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    say = lambda *words: said_by(capsys, lambda: do(folder, *words, monkeypatch=monkeypatch))
    said = say("draft", "--role", "Кухня: Categoría = Comida", "Бар: Categoría = Bebida", "--hide", "бар: Ventas")
    assert "| Кухня | Categoría = Comida | " in said and "| Бар | Categoría = Bebida, sin Ventas | " in said and "The plan is ready. Nothing has been changed yet." in said, said
    say("apply")
    assert {name: condition.rpartition(" = ")[2] for name, (condition, closed) in model.roles().items()} == {"Кухня": '"Comida"', "Бар": '"Bebida"'}  # each one in its own file
    said = say("check")
    assert re.search("^Кухня: Ventas .+ Match: yes$", said, re.M) and re.search("^Бар: Unidades .+, Ventas hidden, as it has to be. Match: yes$", said, re.M), said
    say("draft", "--role", "КУХНЯ: todo", "Бар: Categoría = Comida")  # what the bar does not see goes on hidden, and only for the bar
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    assert [(role["name"], role["hide"]) for role in plan["rules"]["roles"]] == [("КУХНЯ", []), ("Бар", ["Ventas"])]
    assert "Two roles have the same name, or almost: 'Кухня' and 'КУХНЯ'." in say("draft", "--role", "Кухня: todo", "КУХНЯ: todo")
    plan["gold"]["measures"][0]["name"] = "Выручка"
    assert [govern.called(plan, name) for name in ("выручка", "Магазин", "CATEGORIA")] == ["Выручка", "Магазин", "categoria"]


def test_a_schedule_does_not_go_with_its_piece(tmp_path):
    """Fabric can give the schedules of a pipeline among its files. In Production they would load at the hours of Tests, and nobody would have asked for it."""
    definitions.write(tmp_path / "plan.json", dict.fromkeys(("workspace", "destination", "names", "layers", "tables", "gold"), {}))
    build.Project(tmp_path).these({"pipeline-content.json": b"{}", ".schedules": b'{"schedules": []}', ".platform": b"{}"}, {})(tmp_path / "piece")
    assert [file.name for file in (tmp_path / "piece").iterdir()] == ["pipeline-content.json"]


def test_the_drawing_that_fabric_keeps_in_a_report(tmp_path, monkeypatch, capsys):
    """It is the one of the tables of its model, and it says nothing of the report: nobody has changed it."""
    folder, there = test_steps.built(tmp_path, monkeypatch, "pipeline")
    report = there.items["cafe_report.Report"]["files"]
    report["semanticModelDiagramLayout.json"] = b'{"version": "1.1.0", "diagrams": []}'
    assert "was changed in Fabric" not in said_by(capsys, lambda: step(folder, "report", monkeypatch=monkeypatch))
    report["definition/report.json"] = report["definition/report.json"].replace(b"{", b'{"mine": 1,', 1)
    assert "STOPPED: cafe_report was changed in Fabric, after this guide wrote it. Nothing was changed now." in said_by(capsys, lambda: step(folder, "report", monkeypatch=monkeypatch))


def test_a_report_that_somebody_connected_to_another_model(tmp_path, monkeypatch, capsys):
    """Its pages are the same, so nobody saw it: the step said that the report was made, and it was showing the totals of another model."""
    folder, there = test_steps.built(tmp_path, monkeypatch, "pipeline")
    report, another = there.items["cafe_report.Report"], str(uuid.uuid4())
    again = lambda *more: said_by(capsys, lambda: step(folder, "report", *more, monkeypatch=monkeypatch))
    reads = lambda: re.search(rb'semanticmodelid=([^;"]+)', report["files"]["definition.pbir"]).group(1).decode()

    def connect():
        report["files"]["definition.pbir"] = report["files"]["definition.pbir"].replace(reads().encode(), another.encode())
    connect()
    said = again()
    assert "STOPPED: cafe_report was connected to another model in Fabric, after this guide wrote it. Nothing was changed now. This step writes it whole, so what they did there would go. ASK what they want." in said, said
    assert not there.said("import") and reads() == another and not (folder / "copies").exists()
    said = again("--replace")
    assert "cafe_report was connected to another model in Fabric, and it is written again now. A copy of how it was is in " in said and reads() == state_of(folder)["items"]["model"], said
    assert another.encode() in next((folder / "copies").rglob("definition.pbir")).read_bytes()

    # going back to another day does not ask: it says it, and it leaves it as it was
    connect()
    project = build.Project(folder)
    project.upload_as_is({"report": build.files_of(project.files("report"))})
    assert "cafe_report was connected to another model in Fabric, and it is written again now." in capsys.readouterr().out and reads() == state_of(folder)["items"]["model"]

    # the model was deleted, and there is another one: it was not anybody who connected the report
    del there.items["cafe_model.SemanticModel"]
    step(folder, "model", monkeypatch=monkeypatch)
    assert reads() != state_of(folder)["items"]["model"] and "another model" not in again() and reads() == state_of(folder)["items"]["model"]


@pytest.mark.parametrize("how", ["before", "after", "late"])
def test_the_report_of_a_model_that_was_made_again_cut_anywhere(tmp_path, monkeypatch, capsys, how):
    """Its files here can have the new model, and the ones of Fabric still the old one: it was the step that was cut, and nobody has to be asked."""
    folder, there = test_steps.built(tmp_path, monkeypatch, "pipeline")
    del there.items["cafe_model.SemanticModel"]
    step(folder, "model", monkeypatch=monkeypatch)
    for said, where in every_cut(folder, there, how, lambda: step(folder, "report", monkeypatch=monkeypatch), monkeypatch, capsys):
        assert "another model" not in said and state_of(folder)["items"]["model"].encode() in there.items["cafe_report.Report"]["files"]["definition.pbir"], where


def test_the_files_that_arrived_are_named_before_they_go(tmp_path, monkeypatch, capsys):
    """Their folder goes with the project, and the list that the person says yes to did not name it. It can be the only place where a file still is."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    said = said_by(capsys, deletes, folder, monkeypatch)
    assert f"And the folder {folder / 'batches'}, with the copies of the files that arrived. If they do not have those files in another place, copy that folder somewhere else first\nNothing was deleted." in said, said
    assert list((folder / "batches").iterdir())
    deletes(folder, monkeypatch, "--yes")
    assert not (folder / "batches").exists()


def test_no_time_to_wait_for_the_model(tmp_path, monkeypatch, capsys):
    """Inside deploy, run is the order of another guide, and it loads the files that wait: what the person has to do again is deploy."""
    shop = Shop(tmp_path, monkeypatch, capsys, days=1)
    shop.to_production()
    monkeypatch.setattr(incremental, "time_left", lambda: 0)
    note = "NOTE: there was no time to wait for the model in this command. Do {} again in a few minutes: it finds nothing new, and asks the model for its totals"
    said = shop.do("deploy")
    assert note.format("the same") in said and note.format("run") not in said, said
    for folder in (shop.folder, shop.copy):
        assert note.format("run") in said_by(capsys, lambda: load(folder, "--full", monkeypatch=monkeypatch))  # the same would load everything once more


def test_two_folders_of_production(tmp_path, monkeypatch, capsys):
    """Somebody copied the folder of Production beside it, to have it safe. The first one by its name was taken, without a word: it could be the old one."""
    shop = Shop(tmp_path, monkeypatch, capsys, days=0)
    shop.to_production()
    spare = shop.copy.with_name("A copy of Production")
    shutil.copytree(shop.copy, spare)
    before, stopped = len(shop.other.orders), f"STOPPED: there are 2 folders that say that they are the copy in Production of {shop.folder}: {spare} and {shop.copy}. Only one of them can be, and this guide does not know which. Nothing was changed. ASK"
    for command, more in (("look", ()), ("plan", ()), ("compare", ()), ("deploy", ()), ("draft", ("--production", "Producción"))):
        assert stopped in shop.do(command, *more, code="stops"), command
    for more in ((), ("--yes",)):
        assert stopped in said_by(capsys, deletes, shop.folder, monkeypatch, *more)
    assert shop.there.items and len(shop.other.orders) == before and (shop.folder / "state.json").exists()
    said = said_by(capsys, build.status, build.Project(shop.folder))  # it only looks if there is one
    assert "STOPPED" not in said and "done: De pruebas a producción" in said and build.Project(shop.folder).link("report") in said
    assert "No piece of Production reads the data of Tests." in shop.do("compare", folder=shop.copy)  # they say which one
    shutil.move(spare, tmp_path / "safe" / spare.name)
    assert "No piece of Production reads the data of Tests." in shop.do("compare")


def test_the_three_ways_after_a_new_total(tmp_path, monkeypatch, capsys):
    """Its three steps were done, and all was right. But the notebook of silver only adds up the totals that the plan had when apply wrote it, so the next file that arrived broke its load."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    another_total(folder)
    for name in ("gold", "model", "report"):
        step(folder, name, monkeypatch=monkeypatch)
    incremental.arrive(folder, None, None, 3)
    said = said_by(capsys, lambda: load(folder, monkeypatch=monkeypatch))
    ways = said.partition("\nTHE THREE WAYS, ")[2].partition("  Overwrite from all of bronze")[0].splitlines()[1:]
    assert ways == ["  rows: append 374 · merge (what was done) 374 · overwrite with what arrived 4", "  Ventas: append 19092.1 · merge (what was done) 19092.1 · overwrite with what arrived 88.0",
                    "  Unidades: append 8976 · merge (what was done) 8976 · overwrite with what arrived 44"], said
    assert "  Ventas con IVA: 21001.31 in the model, 21001.31 in gold. Match: yes\n" in said and all(batch["loaded"] for batch in state_of(folder)["batches"]["ventas"])


def comes(plan):
    plan["gold"]["measures"].append({"name": "Ventas con IVA", "sum": "unidades * precio * 1.10"})


def goes(plan):
    del plan["gold"]["measures"][1]


def is_called(plan):
    plan["gold"]["measures"][1]["name"] = "Piezas"


BEHIND = (" Its step was done before the last change, and what it has is from then.", "NEXT: ASK if they want to do it now: the step gold, of the new-project guide (/fabric-starter:new-project).")


def not_as_the_plan(lacks, why=BEHIND[0], then=BEHIND[1]):
    """What a load says at the end, if gold does not have the totals of the plan yet."""
    return f"\nNOTE: gold is not as plan.json says{lacks and ': it does not have ' + lacks}.{why} This load is done, and it does not have to be repeated.\n{then}\n"


@pytest.mark.parametrize("who", ["run", "a schedule"])
@pytest.mark.parametrize("how, lacks, third_day", [(comes, "Ventas con IVA", [19092.1, 8976, 374, 21001.31]), (is_called, "Piezas", [19092.1, 8976, 374]), (goes, "", [19092.1, 374])], ids=["comes", "another name", "goes"])
def test_a_load_before_gold_has_the_totals_of_the_plan(tmp_path, monkeypatch, capsys, how, lacks, third_day, who):
    """The load was done and it had ended well, and this computer broke while it read its numbers: the notebook of gold did not know the new total yet. The same in every load after it."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    change(folder, how)
    incremental.arrive(folder, None, None, 3)
    if who == "a schedule":
        by_itself(there, coffee)
    said = said_by(capsys, lambda: load(folder, monkeypatch=monkeypatch))
    assert said.endswith(not_as_the_plan(lacks)) and all(batch["loaded"] for batch in state_of(folder)["batches"]["ventas"]), said
    assert "  Ventas: 19092.1 in silver, 19092.1 in gold, 19092.1 in the files, worked out here without Fabric. Match: yes\n" in said and said.count("Match: yes") == said.count("Match: ") and "in the model" not in said, said
    assert f"\nNOTHING CHANGED: this load found nothing new, and nothing was written again.\n{not_as_the_plan(lacks)}" in said_by(capsys, lambda: load(folder, monkeypatch=monkeypatch))
    for name in ("gold", "model", "report"):  # what it says that goes now, and what each one says after it
        said = said_by(capsys, lambda: step(folder, name, monkeypatch=monkeypatch))
        assert "STOPPED" not in said and said.count("Match: yes") == (0 if name == "report" else len(third_day)), said
    said = said_by(capsys, lambda: load(folder, monkeypatch=monkeypatch))
    assert "NOTE" not in said and re.findall(r"in the model, (\S+) in gold\. Match: yes", said) == [str(total) for total in third_day], said


HERE, THERE = "in them. Nothing was changed in Fabric", "in the numbers that they leave, in their last cell. Gold was written again with them"


def not_in_theirs(folder, lacks, how):
    """What the step gold says when the notebook of the person does not have a total of the plan."""
    return (f"STOPPED: the files of cafe_3_gold were changed by hand, in {folder / 'fabric' / 'cafe_3_gold.Notebook'}, and {lacks} is not {how}. ASK what they want. To have the notebook written by the guide, with every total of plan.json: "
            "keep a copy of what they changed, delete that folder, and do this again. If they want their change too, put it then in the new files, and do this once more. To keep it as they have it: leave in plan.json only the totals that it has.")


def coffee_of(tmp_path, monkeypatch, new):
    """The project of the coffee, built: with new-data and its second day, or only with the first guide. Its folder, its Fabric, and its totals."""
    if new:
        folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
        return folder, there, {"Ventas": 19004.1, "Unidades": 8932, "Líneas de venta": 370, "Ventas con IVA": 20904.51, "Piezas": 8932}
    folder, there = new_project(tmp_path, monkeypatch)
    Coffee(folder, there)
    for name in build.STEPS:
        step(folder, name, monkeypatch=monkeypatch)
    return folder, there, {"Ventas": 18751.9, "Unidades": 8806, "Líneas de venta": 364, "Ventas con IVA": 20627.09, "Piezas": 8806}


@pytest.mark.parametrize("new", [False, True], ids=["the first guide", "only what is new"])
@pytest.mark.parametrize("where", ["here", "in Fabric"])
@pytest.mark.parametrize("how, lacks", [(comes, "Ventas con IVA"), (is_called, "Piezas")], ids=["comes", "another name"])
def test_the_step_gold_with_a_notebook_that_does_not_know_a_total(tmp_path, monkeypatch, capsys, how, lacks, where, new):
    """The guide respects the notebook that somebody changed by hand, and so the total that came later is not in it. It ran it, and this computer broke while it read its numbers, each time."""
    folder, there, totals = coffee_of(tmp_path, monkeypatch, new)
    gold, files = there.items["cafe_3_gold.Notebook"], folder / "fabric" / "cafe_3_gold.Notebook"
    if where == "here":
        mine = {"text": (files / "notebook-content.py").read_text(encoding="utf-8")}
        with_tax(mine, IN_SUMS if new else IN_AGG)
        (files / "notebook-content.py").write_text(mine["text"], encoding="utf-8")
    else:
        with_tax(gold, IN_SUMS if new else IN_AGG)
    before, text = (folder / "plan.json").read_bytes(), gold["text"]
    change(folder, how)
    there.orders.clear()
    again = lambda: said_by(capsys, lambda: step(folder, "gold", monkeypatch=monkeypatch))
    for time_ in range(2):
        said = again()
        assert said.endswith(not_in_theirs(folder, lacks, HERE)) and ("The change is kept" in said) == (where == "in Fabric" and not time_), said
    assert gold["text"] == text and not there.said("job") and not there.said("import")
    # what it says, one after the other. As they have it
    now = (folder / "plan.json").read_bytes()
    (folder / "plan.json").write_bytes(before)
    said = again()
    assert "STOPPED" not in said and f"Using your changes in {files}" in said and "was changed by hand: it does not work out its totals as plan.json says" in said, said
    (folder / "plan.json").write_bytes(now)
    assert again().endswith(not_in_theirs(folder, lacks, HERE))
    # as the guide writes it, with their copy in another place
    shutil.move(files, tmp_path / "their copy")
    said = again()
    names = [measure["name"] for measure in json.loads(now)["gold"]["measures"]]
    assert re.findall(r"^(.+): (\S+) in silver, \2 in gold.*\. Match: yes$", said, re.M) == [(name, str(totals[name])) for name in names] and "by hand" not in said, said
    # and their change in it
    mine = {"text": (files / "notebook-content.py").read_text(encoding="utf-8")}
    with_tax(mine, IN_SUMS if new else IN_AGG)
    (files / "notebook-content.py").write_text(mine["text"], encoding="utf-8")
    said = again()
    assert "STOPPED" not in said and f"{lacks}: {totals[lacks]} in silver, {totals[lacks]} in gold" in said and "was changed by hand: it does not work out its totals as plan.json says" in said, said


def takes_out(gold):
    """Somebody takes a total out of the notebook, in Fabric itself: of its table, and of its last cell."""
    for piece in ('    F.sum(F.expr("`unidades`")).alias("total_unidades"),\n', ', F.sum(F.expr("`unidades`")).alias("total_unidades")', ', F.sum("total_unidades").alias("total_unidades")', ', ["total_unidades", "`unidades`"]', ', "total_unidades"'):
        gold["text"] = gold["text"].replace(piece, "")
    assert "total_unidades" not in gold["text"]


@pytest.mark.parametrize("new", [False, True], ids=["the first guide", "only what is new"])
@pytest.mark.parametrize("seen", [False, True], ids=["gold", "a load, and gold"])
def test_a_total_that_somebody_took_out_of_the_notebook(tmp_path, monkeypatch, capsys, seen, new):
    """The plan still has it. Only the numbers of its run say that it is not there, and after them everybody knows it."""
    folder, there, totals = coffee_of(tmp_path, monkeypatch, new)
    takes_out(there.items["cafe_3_gold.Notebook"])
    if seen and new:
        said = said_by(capsys, lambda: load(folder, "--full", monkeypatch=monkeypatch))
        assert said.endswith(not_as_the_plan("Unidades", why="")) and said.count("Match: yes") == 2 and "in the model" not in said, said
    elif seen:
        step(folder, "bronze", monkeypatch=monkeypatch)
        said = said_by(capsys, lambda: step(folder, "pipeline", monkeypatch=monkeypatch))
        assert "finished: the pipeline ran all its steps." in said and "next step: gold, again: it was done before the last change" in said, said
    for how in [THERE] * (not seen) + [HERE] * 2:
        there.orders.clear()
        said = said_by(capsys, lambda: step(folder, "gold", monkeypatch=monkeypatch))
        assert said.endswith(not_in_theirs(folder, "Unidades", how)) and len(there.said("job")) == (how == THERE), said
        assert "STOPPED: the step 'gold' goes first" in said_by(capsys, lambda: step(folder, "model", monkeypatch=monkeypatch)) and "running" not in state_of(folder)
    shutil.rmtree(folder / "fabric" / "cafe_3_gold.Notebook")
    assert f"Unidades: {totals['Unidades']} in silver, {totals['Unidades']} in gold" in said_by(capsys, lambda: step(folder, "gold", monkeypatch=monkeypatch))
    assert said_by(capsys, lambda: step(folder, "model", monkeypatch=monkeypatch)).count("Match: yes") == 3


def test_what_a_step_gold_that_broke_left_behind(tmp_path, monkeypatch, capsys):
    """With the version of before, state.json still says that the step is running. A load does not stop because of it, and the step goes back to that run and says what happened."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    with_tax(there.items["cafe_3_gold.Notebook"], IN_SUMS)
    change(folder, comes)
    with monkeypatch.context() as before, pytest.raises(KeyError):
        before.setattr(build.Project, "not_in_gold", lambda project: [])
        before.setattr(build, "compare_gold", lambda *more: {}["total_ventas_con_iva"])
        step(folder, "gold", monkeypatch=monkeypatch)
    assert state_of(folder)["running"]["step"] == "gold"
    incremental.arrive(folder, None, None, 3)
    said = said_by(capsys, lambda: load(folder, monkeypatch=monkeypatch))
    assert said.endswith(not_as_the_plan("Ventas con IVA")) and "Unidades: 8976 in silver, 8976 in gold, 8976 in the files, worked out here without Fabric. Match: yes" in said, said
    for how in (THERE, HERE):
        there.orders.clear()
        said = said_by(capsys, lambda: step(folder, "gold", monkeypatch=monkeypatch))
        assert said.endswith(not_in_theirs(folder, "Ventas con IVA", how)) and not there.said("job"), said


def test_the_first_load_does_not_begin_again_because_of_a_total(tmp_path, monkeypatch, capsys):
    """It came between apply and its load, which is of everything: it was done again, whole, each time."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    change(folder, lambda plan: plan["incremental"].update(gold="merge"))
    incremental.apply(folder)
    change(folder, comes)
    said = said_by(capsys, lambda: load(folder, monkeypatch=monkeypatch))
    assert "This load brings everything again" in said and not_as_the_plan("Ventas con IVA") in said and "first_load" not in state_of(folder), said
    assert "NOTHING CHANGED" in said_by(capsys, lambda: load(folder, monkeypatch=monkeypatch))


@pytest.mark.parametrize("why", ["the model was deleted", "another total, in a project of an earlier version"])
def test_the_first_load_ends_when_nobody_can_ask_the_model(tmp_path, monkeypatch, capsys, why):
    """The data were right, and it was not complete because the model did not answer. So each run loaded everything again, and the step model waited for it: nobody could go on."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    change(folder, lambda plan: plan["incremental"].update(gold="merge"))
    if why == "the model was deleted":
        del there.items["cafe_model.SemanticModel"]
    else:
        state = state_of(folder)
        del state["made"]
        definitions.write(folder / "state.json", state)
        change(folder, comes)
    incremental.apply(folder)
    said = said_by(capsys, lambda: load(folder, monkeypatch=monkeypatch))
    assert "This load brings everything again" in said and "Líneas de venta: 370 in silver, 370 in gold" in said and "STOPPED: Fabric answered 404" in said and "first_load" not in state_of(folder), said
    for name in ("model", "report"):
        assert "STOPPED" not in (said := said_by(capsys, lambda: step(folder, name, monkeypatch=monkeypatch))), said
    said = said_by(capsys, lambda: load(folder, monkeypatch=monkeypatch))
    assert "NOTHING CHANGED" in said and "Ventas: 19004.1 in the model, 19004.1 in gold. Match: yes" in said and "NOTE" not in said, said


@pytest.mark.parametrize("new", [False, True], ids=["the first guide", "only what is new"])
@pytest.mark.parametrize("how, lacks", [(comes, "Ventas con IVA"), (is_called, "Piezas"), (goes, None)], ids=["comes", "another name", "goes"])
def test_the_totals_of_a_project_of_an_earlier_version(tmp_path, monkeypatch, capsys, how, lacks, new):
    """Its state.json does not say with which plan each step was done. The numbers of gold do say that a total is not there: the model was written with it, and then this computer broke."""
    folder, there, totals = coffee_of(tmp_path, monkeypatch, new)
    state = state_of(folder)
    del state["made"]
    definitions.write(folder / "state.json", state)
    change(folder, how)
    there.orders.clear()
    said = said_by(capsys, lambda: build.status(build.Project(folder)))
    assert ("next step: gold, again: it was done before the last change" in said) == bool(lacks), said
    if lacks:
        for name in ("model", "report", "pipeline"):
            assert said_by(capsys, lambda: step(folder, name, monkeypatch=monkeypatch)) == "STOPPED: the step 'gold' goes first: it was done before the last change, and what it has is from then. Nothing was changed."
        assert not there.orders
    if new:
        said = said_by(capsys, lambda: load(folder, monkeypatch=monkeypatch))
        assert said.endswith(not_as_the_plan(lacks, why="")) if lacks else "NOTE" not in said and said.count("in the model") == 2, said
    names = [measure["name"] for measure in json.loads((folder / "plan.json").read_text(encoding="utf-8"))["gold"]["measures"]]
    for name, place in (("gold", "silver"), ("model", "the model")):
        said = said_by(capsys, lambda: step(folder, name, monkeypatch=monkeypatch))
        assert re.findall(rf"^(.+): (\S+) in {place}, \2 in gold.*\. Match: yes$", said, re.M) == [(one, str(totals[one])) for one in names], said


def test_a_load_that_production_left_before_another_total(tmp_path, monkeypatch, capsys):
    """Deploy waits for the load that was cut there, and its gold does not know yet the total that travels now. And if it is deploy that is cut, only another one brings the total."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    incremental.arrive(shop.copy, None, None, 3)
    with monkeypatch.context() as short:
        short.setattr(fabric, "PATIENCE", 0)
        shop.other.story = ["InProgress"]
        assert "NEXT: do the same again." in said_by(capsys, shop.load, shop.copy) and "loading" in shop.state()
    shop.other.story = ["Completed"]
    shop.tax()
    with monkeypatch.context() as cut:
        cut.setattr(ship, "steps", lambda *more: fabric.stop("cut"))
        said = shop.do("deploy", code="stops")
    assert "Unidades: 8976 in silver, 8976 in gold" in said and "NOTE: gold is not as plan.json says" not in said and shop.state(name="plan")["gold"]["measures"][3]["name"] == "Ventas con IVA", said
    said = said_by(capsys, shop.load, shop.copy)
    assert said.endswith(not_as_the_plan("Ventas con IVA", then="NEXT: deploy, with the to-production guide (/fabric-starter:to-production).")), said
    shop.do("deploy")
    assert shop.production.totals() == [19092.1, 8976, 374, 21001.31] and "NOTE" not in said_by(capsys, shop.load, shop.copy)


def test_a_total_that_somebody_took_out_in_tests_does_not_break_deploy(tmp_path, monkeypatch, capsys):
    """No load of Tests has seen it, and the notebook travels as it is. What has to be put right is in Tests."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    takes_out(shop.there.items[GOLD])
    said = shop.do("deploy", code="stops")
    assert (f"STOPPED: the files of ventas_cafe_3_gold were changed by hand in Tests, and Unidades is not {THERE}. Do first its step gold in Tests, with the new-project guide (/fabric-starter:new-project): it says what to do. "
            f"The project of Tests is in {shop.folder}\nWhen it is solved, do deploy again") in said, said
    assert f"in {shop.folder / 'fabric' / GOLD}, and Unidades is not {THERE}. ASK what they want." in said_by(capsys, shop.steps, "gold")
    assert "FIX: Tests is not finished: its step gold is missing" in shop.do("deploy", code="stops")
    shutil.rmtree(shop.folder / "fabric" / GOLD)
    shop.steps("gold")
    shop.do("deploy")
    assert shop.production.totals() == shop.tests.totals() == DAY_2 and shop.do("compare").count("Match: yes") == 6 + 3
