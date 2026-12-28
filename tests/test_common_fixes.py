"""Small faults of the code that all the guides share, found by reading it. Each test is the one that failed before its fix."""
import json
import pathlib

import pytest

import build
import definitions
import incremental
import sources
from coffee import Coffee
from test_apply_run import built, load
from test_coffee import until_the_second_day
from test_ship import DAY_2, GOLD, Shop
from test_steps import ROOT, every_cut, new_project, state_of, step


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


@pytest.mark.parametrize("to", ["lakehouse", "warehouse"])
def test_the_model_after_the_load_of_a_schedule(tmp_path, monkeypatch, capsys, to):
    """Fabric loaded by itself last night, and this computer has not seen it. The model is right, and the totals that state.json has are the ones of before."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch, to=to)
    incremental.arrive(folder, None, None, 3)
    coffee.run()
    there.checks |= {f"{layer}.json": json.dumps(facts) for layer, facts in coffee.facts.items()}  # each notebook leaves its numbers in the lakehouse, whoever runs it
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
