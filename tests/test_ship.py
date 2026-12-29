"""From Tests to Production, without Fabric: the story of the coffee as the guide and the video tell it, and everything that can go wrong on the way. The numbers come out of the files."""
import copy
import inspect
import json
import os
import pathlib
import re
import runpy
import shutil
import sys
import uuid

import pytest

import build
import care
import definitions
import fabric
import fake_fabric
import incremental
import live
import remove
import ship
from coffee import Coffee, rows_in
from conftest import begin
from fake_fabric import FakeFabric
from test_apply_run import load
from test_production import each_one_with_its_ids, everything
from test_rules import put
from test_steps import ROOT, Cut, deletes, every_cut, every_end, step

STORY = {
    "es": {"project": "Ventas café", "tests": "Pruebas", "production": "Producción", "folder": "Ventas café - producción", "piece": "ventas_cafe", "tax": "Ventas con IVA", "totals": ("Ventas", "Unidades", "Líneas de venta"), "day_3": "ventas_dia_3.csv"},
    "en": {"project": "Coffee sales", "tests": "Tests", "production": "Production", "folder": "Coffee sales - production", "piece": "coffee_sales", "tax": "Sales with tax", "totals": ("Sales", "Units", "Sales lines"), "day_3": "sales_day_3.csv"},
}
DAY_1, DAY_2, DAY_3 = [18751.9, 8806, 364], [19004.1, 8932, 370], [19092.1, 8976, 374]
STILL_SHARED = " was written again. If Production is shared already, look that it still reads with the identity of its workspace"
JUMP = int(os.environ.get("JUMP", 46))  # deploy asks Fabric almost two hundred things: it is cut in one of so many. With JUMP=1, in all of them, which takes more than an hour


class Shop:
    """The coffee in its two workspaces, and the orders of this guide as Claude writes them. folder, there and tests: the project, its workspace and its numbers. copy, other and production: the same, in
    Production. days: 0, only the usual steps; 1, it loads only what is new; 2, the file of the second day has arrived too. change: what the person wants in another way, in the plan. mine: what
    was already in the workspace of Tests. coffee: who does the work of the notebooks."""

    def __init__(self, tmp_path, monkeypatch, capsys, lang="es", to="lakehouse", way="notebook", days=2, change=lambda plan: None, mine=(), coffee=Coffee, **names):
        self.place, self.monkeypatch, self.capsys, self.story = tmp_path, monkeypatch, capsys, STORY[lang] | names
        self.folder, self.copy = (tmp_path / self.story[name] for name in ("project", "folder"))
        self.there = FakeFabric(monkeypatch, self.story["tests"], str(uuid.uuid4()))
        self.there.answer = lambda code: {"rows": dict.fromkeys(json.loads((self.folder / "plan.json").read_text(encoding="utf-8"))["tables"])} if "RowCount" in code else [None, None]  # a source that does not say its rows, and a warehouse without the table yet
        self.other = self.there.also(self.story["production"])
        self.there.reply("/shortcuts", {"value": []})
        for name in mine:
            self.there.make(name)
        monkeypatch.setattr(build.shutil, "which", lambda name: name)
        monkeypatch.setattr(sys, "argv", ["build.py", "draft", str(self.folder), "--project", self.story["project"], "--workspace", self.story["tests"], "--from", "example", "--lang", lang, "--to", to, "--load", way])
        build.main()
        self.write(change)
        self.tests, self.production = coffee(self.folder, self.there), coffee(self.copy, self.other)
        self.steps(*build.STEPS)
        if days:
            incremental.draft(self.folder, None, [])
            incremental.apply(self.folder)
            self.load()
        if days == 2:
            self.arrives(self.folder, 2)

    def write(self, change):
        """What the person changes in the plan of Tests."""
        plan = json.loads((self.folder / "plan.json").read_text(encoding="utf-8"))
        change(plan)
        definitions.write(self.folder / "plan.json", plan)

    def steps(self, *names):
        for name in names:
            step(self.folder, name, monkeypatch=self.monkeypatch)

    def load(self, folder=None, *more):
        load(folder or self.folder, *more, monkeypatch=self.monkeypatch)

    def arrives(self, folder, day):
        """The file of a day of the example, in one of the two workspaces, and its load."""
        incremental.arrive(folder, None, None, day)
        self.load(folder)

    def tax(self, name=None):
        """Another total, in Tests, with its three steps."""
        self.write(lambda plan: plan["gold"]["measures"].append({"name": name or self.story["tax"], "sum": f"{plan['gold']['measures'][0]['sum']} * 1.1"}))
        self.steps("gold", "model", "report")

    def described(self, items):
        """What the data-rules guide leaves in Tests when it has put these descriptions in Fabric, and no other ones."""
        project = build.Project(self.folder)
        for one in (project.plan, project.state):
            one.setdefault("rules", {}).setdefault("describe", {})["items"] = items
        definitions.write(self.folder / "plan.json", project.plan)
        project.save()

    def do(self, command, *more, folder=None, code=0):
        """What an order prints and, if it stops, what it says then. code: how it ends, "stops" if it says why, and None if it is the same. The ones that say that they change nothing, change
        nothing: neither in Fabric nor in the folders. Only draft writes, and it is the plan of Production."""
        areas, before = (self.there, self.other), everything(self.place)
        orders = [len(area.orders) for area in areas]
        self.capsys.readouterr()
        begin(self.monkeypatch)
        self.monkeypatch.setattr(sys, "argv", ["production.py", command, str(folder or self.folder), *more])
        try:
            ship.main("deploy") if command == "deploy" else ship.main("look", "draft", "plan", "compare")
            ended = 0
        except SystemExit as ending:
            ended = ending.code
        said = self.capsys.readouterr().out
        if command != "deploy":
            after = everything(self.place)
            assert orders == [len(area.orders) for area in areas] and {file for file in {**before, **after} if before.get(file) != after.get(file)} <= ({f"{self.copy.name}/{name}.json" for name in ("plan", "state")} if command == "draft" else set()), command
        assert code in ("stops" if isinstance(ended, str) else int(ended or 0), None), f"{said}\n{ended}"
        return said + (ended if isinstance(ended, str) else "")

    def to_production(self, *more):
        """The first trip."""
        self.do("draft", "--production", self.story["production"], *more)
        return self.trip()

    def trip(self, *more):
        """A plan, its yes and its deploy. The pieces that the plan names are the ones that are written, and no other one. What the two of them say."""
        plan, now = self.do("plan"), self.state(name="plan")
        named = {kind for kind in [*now["names"], "care_notebook"] for line in lines(plan) if line.startswith(("- Las piezas", "- Se crea", "- Cambia")) and ship.called([kind], now)[0] in line}
        self.other.orders.clear()
        said = self.do("deploy", *more)
        project, written = build.Project(self.copy), {name for name in self.other.said("import") if not name.startswith("fabric_starter_look_")}
        assert {f"{project.name(kind)}.{project.type(kind)}" for kind in named & set(project.state["items"]) if project.type(kind) in build.FILES} == written and named <= set(project.state["items"]), f"{plan}\n{self.other.orders}"
        for one, area in ((build.Project(self.folder), self.other), (project, self.there)):  # and no piece of a workspace has inside an id of the other one, but the table where the data are born
            inside = b"".join(content for files in self.pieces(area).values() for content in files.values()).decode("utf-8")
            assert not [what for what, number in one.ids().items() if number in inside and number not in json.dumps([project.state["sources"], project.plan["tables"]])]
        return plan, said

    def state(self, folder=None, name="state"):
        return json.loads(((folder or self.copy) / f"{name}.json").read_text(encoding="utf-8"))

    def pieces(self, area=None):
        """What each piece of a workspace has inside, byte by byte."""
        return {name: item["sent"] for name, item in (area or self.other).items.items() if "sent" in item}


def lines(said):
    return [line.strip() for line in said.splitlines() if line.strip()]


@pytest.mark.parametrize("lang", ["es", "en"])
def test_the_story_of_the_coffee(tmp_path, monkeypatch, capsys, lang):
    """Step by step, as the guide and the video tell it, with its words and its numbers."""
    shop = Shop(tmp_path, monkeypatch, capsys, lang)
    story, tests, production, other = shop.story, shop.tests, shop.production, shop.other
    said = shop.do("plan", code="stops")
    assert "there is no copy in Production" in said and "ASK which workspace it goes to" in said and "Workspaces, New workspace, its name and, in Advanced, the same capacity as the one of Tests. Then, Apply" in said
    assert "PRODUCTION: there is none yet. ASK which workspace it goes to." in shop.do("look")
    shop.do("draft", "--production", story["production"])
    said = lines(shop.do("plan"))
    assert said[2:8] == {"es": ["| Qué | En Producción |", "|---|---|", "| Las piezas | se crean, con el mismo nombre |", "| Los datos | entran otra vez, de tus ficheros |", "| Quién lo ve, y el horario | los pones tú, allí |",
                                "- Las piezas son siete: el lakehouse, el cuaderno de bronze, el cuaderno de silver, el cuaderno de gold, el modelo, el informe y el pipeline."],
                         "en": ["| What | In Production |", "|---|---|", "| The pieces | are created, with the same names |", "| The data | comes in again, from your files |", "| Access, and the schedule | you set them up there |",
                                "- There are seven pieces: the lakehouse, the bronze notebook, the silver notebook, the gold notebook, the model, the report and the pipeline."]}[lang]
    said = shop.do("deploy")
    assert production.totals() == tests.totals() == DAY_2 and sorted(other.items) == sorted(shop.there.items) and len(other.items) == 7
    assert "No piece of Production reads the data of Tests." in said and "Match: NO" not in said
    assert [f"{name}: {number} in Tests, {number} in Production. Match: yes" for name, number in zip(story["totals"], DAY_2)] == lines(said)[lines(said).index("THE TOTALS, as each report shows them now") + 1:][:3]
    assert [line[:3] for line in lines(said.partition("\nNEXT")[2])[1:]] == ["1. ", "2. ", "3. ", "4. ", "5. "] and "five steps of share" in said and STILL_SHARED not in said
    each_one_with_its_ids(shop.folder, shop.copy, shop.there, other)

    shop.tax()  # another total, in Tests
    assert tests.totals() == [*DAY_2, 20904.51] and production.totals() == DAY_2
    said = lines(shop.do("plan"))
    assert said[2:5] == {"es": ["- Cambian tres piezas: el cuaderno de gold, el modelo y el informe.", "- Las otras cuatro piezas se quedan como están.", "- Totales nuevos: Ventas con IVA."],
                         "en": ["- Three pieces change: the gold notebook, the model and the report.", "- The other four pieces stay as they are.", "- New totals: Sales with tax."]}[lang]
    assert f"{story['tax']}: only in Tests. It goes to Production with the next deploy" in shop.do("compare")
    other.orders.clear()
    said = shop.do("deploy")
    assert other.said("import") == [f"{story['piece']}_3_gold.Notebook", f"{story['piece']}_model.SemanticModel", f"{story['piece']}_report.Report"] and "\nNEXT" not in said and STILL_SHARED in said
    assert production.totals() == tests.totals() == [*DAY_2, 20904.51]
    each_one_with_its_ids(shop.folder, shop.copy, shop.there, other)

    shop.arrives(shop.copy, 3)  # the third day, only in Production
    assert production.totals() == [*DAY_3, 21001.31] and tests.totals() == [*DAY_2, 20904.51]
    said = shop.do("compare", folder=shop.copy)
    assert f"\nProduction has one file more: {story['day_3']}. The totals are not the same, and that is right. To compare them, load that file in Tests too\n" in said and "Match: NO" not in said
    assert {"es": "Producción ya está como Pruebas. No hay nada que llevar.", "en": "Production is already like Tests. There is nothing to take there."}[lang] in shop.do("plan")
    shop.arrives(shop.folder, 3)
    said = shop.do("compare")
    assert production.totals() == tests.totals() == [*DAY_3, 21001.31] and "one file more" not in said and said.count("Match: yes") == 6 + 4
    shop.load(shop.copy, "--full")  # everything again there, from the beginning
    assert production.totals() == [*DAY_3, 21001.31] and shop.do("compare").count("Match: yes") == 6 + 4


def test_a_change_that_goes_and_comes_back(tmp_path, monkeypatch, capsys):
    """If it goes wrong: Tests goes back to its version of before, it loads everything again, and it is taken again. Production ends as at the beginning."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    shop.arrives(shop.copy, 3)
    before, plan = shop.pieces(), (shop.folder / "plan.json").read_text(encoding="utf-8")
    shop.write(lambda plan: plan["gold"]["measures"][0].update(sum=f"{plan['gold']['measures'][0]['sum']} * 1.1"))  # the tax, inside of the sales
    shop.steps("gold", "model", "report")
    said, _ = shop.trip()
    assert "- Cambia una pieza: el cuaderno de gold." in said and "- Estos totales se calculan de otra manera: Ventas." in said
    assert shop.production.totals() == [21001.31, *DAY_3[1:]] and shop.pieces() != before
    (shop.folder / "plan.json").write_text(plan, encoding="utf-8")
    assert "FIX: Tests is not finished: its step gold is missing" in shop.do("plan", code=1)
    assert "nothing was changed" in shop.do("deploy", code="stops") and shop.production.totals() == [21001.31, *DAY_3[1:]]
    shop.steps("gold", "model", "report")
    shop.load(None, "--full")
    shop.trip()
    assert shop.pieces() == before and shop.production.totals() == DAY_3 and shop.tests.totals() == DAY_2
    assert "No hay nada que llevar" in shop.do("plan")


def test_a_project_with_only_its_first_steps(tmp_path, monkeypatch, capsys):
    """Without loading only what is new, the files are the ones of the person: Production loads them again when they are others."""
    mine = tmp_path / "my files"
    mine.mkdir()
    shop = Shop(tmp_path, monkeypatch, capsys, days=0, change=lambda plan: [spec.update({"from": str(shutil.copy(spec["from"], mine))}) for spec in plan["tables"].values()])
    plan, said = shop.to_production()
    assert "- Entran estos ficheros: ventas.csv y productos.csv." in plan and "A new version of a file comes with deploy: first it is loaded in Tests" in said
    assert shop.production.totals() == shop.tests.totals() == DAY_1 and "No hay nada que llevar" in shop.do("plan")

    with (mine / "ventas.csv").open("a", encoding="utf-8") as sales:  # another version of the file: four boxes more, at 10
        sales.write("366;01/12/2026;1;4;10\n")
    more = [18791.9, 8810, 365]
    shop.steps("bronze", "silver", "gold")
    plan, _ = shop.trip()
    assert "- Entran estos ficheros: ventas.csv y productos.csv." in plan and "NOTE: the files" not in plan and "Cambia" not in plan
    assert shop.production.totals() == shop.tests.totals() == more
    assert shop.do("compare").count("Match: yes") == 6 + 3 and "No hay nada que llevar" in shop.do("plan")

    with (mine / "ventas.csv").open("a", encoding="utf-8") as sales:  # and one that Tests has not loaded
        sales.write("367;01/12/2026;1;1;10\n")
    plan, said = shop.trip()
    assert "NOTE: the files that there are now on this computer are not the ones that Tests loaded. Production loads the ones of now." in plan
    assert shop.production.totals() == [18801.9, 8811, 366] and shop.tests.totals() == more and "NOTE: Tests has not loaded the files that there are now on this computer." in said and "Match: NO" not in said


def test_what_tests_learned_after_the_first_trip(tmp_path, monkeypatch, capsys):
    """Production was built with the usual steps, and then Tests begins to load only what is new. It travels, with the files that arrived there and with their load."""
    shop = Shop(tmp_path, monkeypatch, capsys, days=0)
    shop.to_production()
    incremental.draft(shop.folder, None, [])
    assert "NOTE: this is written in the plan of Tests, and nobody has said yes to it there, so it does not travel: loading only what is new (new-data)." in shop.do("plan") and "No hay nada que llevar" in shop.do("plan")
    incremental.apply(shop.folder)
    said = shop.do("plan", code=1)
    assert "FIX: Tests is in the middle of a load" in said, said
    shop.load()
    shop.arrives(shop.folder, 2)
    plan, said = shop.trip()
    assert "- Cambian cuatro piezas: el cuaderno de bronze, el cuaderno de silver, el cuaderno de gold y el pipeline." in plan and "- Entran estos ficheros: ventas.csv, ventas_dia_2.csv y productos.csv." in plan, plan
    assert shop.production.totals() == shop.tests.totals() == DAY_2 and "\nNEXT" not in said
    assert "No hay nada que llevar" in shop.do("plan")


def test_a_file_that_changed_after_tests_loaded_it(tmp_path, monkeypatch, capsys):
    """In a project that loads only what is new, the first file of Tests is the one that it loaded, which it keeps, and not the one that the person has there now."""
    mine = tmp_path / "my files"
    mine.mkdir()
    shop = Shop(tmp_path, monkeypatch, capsys, change=lambda plan: [spec.update({"from": str(shutil.copy(spec["from"], mine))}) for spec in plan["tables"].values()])
    with (mine / "ventas.csv").open("a", encoding="utf-8") as sales:
        sales.write("366;01/12/2026;1;4;10\n")
    plan, _ = shop.to_production()
    assert "- Entran estos ficheros: ventas.csv, ventas_dia_2.csv y productos.csv." in plan and shop.production.totals() == shop.tests.totals() == DAY_2
    assert "No hay nada que llevar" in shop.do("plan") and shop.do("compare").count("Match: yes") == 6 + 3
    (mine / "ventas.csv").unlink()
    assert "No hay nada que llevar" in shop.do("plan")


def test_another_way_of_loading_travels_with_a_whole_load(tmp_path, monkeypatch, capsys):
    """Tests changes how it loads what is new. Production gets the same, and it loads everything again: its own files, and not the ones of Tests."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    shop.arrives(shop.copy, 3)
    incremental.draft(shop.folder, "merge", [])
    incremental.apply(shop.folder)
    shop.load()
    plan, said = shop.trip()
    assert "- Allí se carga todo otra vez, porque ha cambiado la forma de cargar." in plan and "Entran" not in plan and "NOTE: Tests has loaded files" not in plan
    assert shop.production.totals() == DAY_3 and shop.tests.totals() == DAY_2 and "Production has one file more: ventas_dia_3.csv." in said


def cared(*areas):
    """What the notebook that looks after the tables says, in each workspace."""
    facts = {"files": 2, "small": 2, "bytes": 1000, "disk_files": 2, "disk_bytes": 1000, "vorder": 0, "marked": 0, "optimize": None, "vacuum": None}
    for area in areas:
        area.leaves["care"] = {name: {"before": facts, "after": facts, "rows_before": 4, "rows_after": 4, "did": ["vacuum"], "deleted": 0} for name in
                               ("bronze/ventas", "bronze/productos", "silver/ventas", "silver/productos", "gold/ventas_resumen", "bronze/ventas_directo", "silver/ventas_directo", "gold/ventas_directo_resumen")}


def test_the_care_of_the_tables_travels_and_the_schedules_do_not(tmp_path, monkeypatch, capsys):
    shop = Shop(tmp_path, monkeypatch, capsys)
    cared(shop.there, shop.other)
    care.draft(shop.folder, 7, False)
    care.apply(shop.folder)
    monkeypatch.setattr(care, "time_zone", lambda: "Romance Standard Time")
    for what in ("load --every day --at 02:00", "care --every week --at 04:00"):
        monkeypatch.setattr(sys, "argv", ["table_care.py", "schedule", str(shop.folder), "--what", *what.split()])
        care.main()
    plan, said = shop.to_production()
    assert "- Las piezas son ocho: " in plan and "el pipeline y el cuaderno que cuida las tablas." in plan
    assert "NOTE: this runs by itself in Tests: ventas_cafe_pipeline, every day at 02:00 (Romance Standard Time)" in plan and "; ventas_cafe_8_cuidado, every Sunday at 04:00" in plan and "by itself in Production" not in plan
    assert "WHAT CHANGED" in said and "And the one of Tests is taken away: ventas_cafe_pipeline, every day at 02:00" in said
    assert not any(item.get("schedules") for item in shop.other.items.values()) and shop.production.totals() == DAY_2
    assert "No hay nada que llevar" in shop.do("plan")
    care.draft(shop.folder, 14, False)
    care.apply(shop.folder)
    plan, _ = shop.trip()
    assert "- Cambia una pieza: el cuaderno que cuida las tablas." in plan and "- Las otras siete piezas se quedan como están." in plan and shop.state()["care"]["keep"] == 14
    monkeypatch.setattr(sys, "argv", ["table_care.py", "schedule", str(shop.copy), "--what", "load", "--every", "day", "--at", "03:00"])
    care.main()
    assert "by itself in Production" not in shop.do("plan") and "it runs by itself: ventas_cafe_pipeline, every day at 03:00" in shop.do("look")
    shop.tax()
    assert "NOTE: this runs by itself in Production: ventas_cafe_pipeline, every day at 03:00 (Romance Standard Time)" in shop.do("plan")


@pytest.mark.parametrize("lost, cut", [(True, False), (True, True), (False, False), (False, True)])
def test_a_schedule_of_production_that_goes_when_its_piece_is_written_again(tmp_path, monkeypatch, capsys, lost, cut):
    """Nobody says if Fabric keeps the schedules of a piece when its definition is another one. If it does not, Production does not load any more, and nobody would see it: deploy says it, also if it was cut in between."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    monkeypatch.setattr(care, "time_zone", lambda: "Romance Standard Time")
    monkeypatch.setattr(sys, "argv", ["table_care.py", "schedule", str(shop.copy), "--what", "load", "--every", "day", "--at", "03:00"])
    care.main()
    shop.there.items[PIPELINE]["text"] = shop.there.items[PIPELINE]["text"].replace('"properties": {', '"properties": {"description": "mine", ', 1)
    does, cuts = shop.other.does, [Cut] * cut

    def forgets(*words):
        answer = does(*words)
        if words[0] == "import" and PIPELINE in words[1]:
            if lost:
                shop.other.items[PIPELINE]["schedules"] = {}
            if cuts:
                raise cuts.pop()
        return answer
    monkeypatch.setattr(shop.other, "does", forgets)
    if cut:
        with pytest.raises(Cut):
            shop.do("deploy")
        monkeypatch.setattr(incremental, "alive", lambda process: False)
        if not lost:  # they choose another hour before they go on
            monkeypatch.setattr(sys, "argv", ["table_care.py", "schedule", str(shop.copy), "--what", "load", "--every", "day", "--at", "05:00"])
            care.main()
    said = shop.do("deploy")
    assert b'"mine"' in shop.other.items[PIPELINE]["sent"]["pipeline-content.json"]
    assert ("WARNING: this ran by itself in Production before this deploy, and it does not any more: ventas_cafe_pipeline, every day at 03:00 (Romance Standard Time)" in said) == lost
    assert "WARNING" not in shop.do("deploy") and "alone" not in shop.state()


def test_fabric_does_not_say_the_schedule_of_production(tmp_path, monkeypatch, capsys):
    """It is asked before anything is written, on this computer too: the next plan says the same as the one that they said yes to."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    shop.tax()
    shop.there.items[PIPELINE]["text"] = shop.there.items[PIPELINE]["text"].replace('"properties": {', '"properties": {"description": "mine", ', 1)
    plan = shop.do("plan")
    shop.there.reply(f"/items/{shop.other.items[PIPELINE]['id']}/jobs/Pipeline/schedules", status=429)
    assert "Fabric answered 429" in shop.do("deploy", code="stops")
    shop.there.replies.pop(0)
    assert "- Totales nuevos: Ventas con IVA." in plan and shop.do("plan") == plan


def test_the_live_data_stays_in_tests(tmp_path, monkeypatch, capsys):
    shop = Shop(tmp_path, monkeypatch, capsys)
    project = build.Project(shop.folder)
    origin = live.example_of(project)
    about = live.propose(project.plan, origin, live.sources.look(origin)) | {"via": "files"}
    about["join"] = live.join_of(project.plan, about)
    project.plan["live"] = project.state["live"] = about
    project.state["items"]["live_notebook"] = shop.there.make(f"{about['notebook']}.Notebook")
    definitions.write(shop.folder / "plan.json", project.plan)
    project.save()
    cared(shop.there, shop.other)
    care.draft(shop.folder, 7, False)
    care.apply(shop.folder)
    assert {f"{layer}/{name}" for layer, name in (("bronze", about["table"]), ("silver", about["table"]), ("gold", about["gold"]))} < set(shop.state(shop.folder)["care"]["tables"])
    plan, said = shop.to_production()
    assert "- Los datos en directo se quedan en Pruebas, de momento: sus piezas no viajan." in plan and "- Las piezas son ocho: " in plan
    assert "live" not in shop.state(name="plan") and "live_notebook" not in shop.state()["items"] and not [name for name in shop.state()["care"]["tables"] if about["table"] in name or about["gold"] in name]
    assert shop.production.totals() == DAY_2 and "No hay nada que llevar" in shop.do("plan")
    assert "- Los datos en directo se quedan en Pruebas" in shop.do("plan")


@pytest.mark.parametrize("to, kind, name", [("warehouse", "Warehouse", "ventas_cafe_warehouse"), ("sqldatabase", "SQLDatabase", "ventas_cafe_database")])
def test_the_result_goes_to_a_place_of_production(tmp_path, monkeypatch, capsys, to, kind, name):
    """The one that this guide made in Tests has its own in Production, with the same name."""
    shop = Shop(tmp_path, monkeypatch, capsys, to=to)
    plan, _ = shop.to_production()
    assert "- Las piezas son ocho: el lakehouse, " + {"warehouse": "el warehouse", "sqldatabase": "la base de datos SQL"}[to] in plan
    assert f"{name}.{kind}" in shop.other.items and shop.other.items[f"{name}.{kind}"]["id"] != shop.there.items[f"{name}.{kind}"]["id"]
    assert shop.production.totals() == shop.tests.totals() == DAY_2 and "No hay nada que llevar" in shop.do("plan")
    shop.tax()
    plan, _ = shop.trip()
    assert "- Cambian tres piezas: el cuaderno de gold, el modelo y el informe." in plan and shop.production.totals() == [*DAY_2, 20904.51]


def test_a_warehouse_that_was_already_there_is_not_for_the_two(tmp_path, monkeypatch, capsys):
    """Both workspaces would write to the same place. Nothing is built until they say where the one of Production goes."""
    shop = Shop(tmp_path, monkeypatch, capsys, to="DW.Warehouse", mine=["DW.Warehouse"])
    said = shop.do("draft", "--production", "Producción", code="stops")
    assert "in Tests, the result goes to DW, which was already there. Both workspaces would write to the same place. Nothing was changed. ASK where the one of Production goes" in said and not shop.copy.exists()
    assert "DW.Warehouse is not in Producción. Nothing was changed." in shop.do("draft", "--production", "Producción", "--to", "DW.Warehouse", code="stops") and not shop.copy.exists()
    plan, _ = shop.to_production("--to", "warehouse")
    assert "el warehouse" in plan and sorted(set(shop.other.items) - set(shop.there.items)) == ["ventas_cafe_warehouse.Warehouse"] and "DW.Warehouse" not in shop.other.items
    assert shop.production.totals() == shop.tests.totals() == DAY_2 and "No hay nada que llevar" in shop.do("plan")


@pytest.mark.parametrize("to", ["DW.Warehouse", "Mine.Lakehouse", "lakehouse"])
def test_the_place_that_they_say_for_production(tmp_path, monkeypatch, capsys, to):
    shop = Shop(tmp_path, monkeypatch, capsys, to="Theirs.Warehouse", mine=["Theirs.Warehouse"])
    if "." in to:
        shop.other.make(to)
    plan, _ = shop.to_production("--to", to)
    assert "- Las piezas son siete: el lakehouse, el cuaderno de bronze, " in plan and "warehouse" not in plan
    assert "Theirs.Warehouse" not in shop.other.items and shop.production.totals() == DAY_2 and "No hay nada que llevar" in shop.do("plan")
    shop.there.items[GOLD]["text"] += "\n# mine\n"
    said = shop.do("plan", code=0 if to == "Theirs.Warehouse" else 1)
    assert ("FIX: ventas_cafe_3_gold was changed by hand in Tests, and it only works with the place of the result that there is there" in said) == (to != "Theirs.Warehouse")


@pytest.mark.parametrize("days, change", [(0, None), (2, None), (2, "merge")])
def test_a_project_that_brings_its_data_with_a_copy(tmp_path, monkeypatch, capsys, days, change):
    """Without a notebook for bronze: the pipeline has the copy inside, with the number of its lakehouse."""
    shop = Shop(tmp_path, monkeypatch, capsys, way="copy", days=days)
    plan, _ = shop.to_production()
    assert "- Las piezas son seis: el lakehouse, el cuaderno de silver, el cuaderno de gold, el modelo, el informe y el pipeline." in plan
    assert shop.production.totals() == shop.tests.totals() == (DAY_2 if days else DAY_1) and "No hay nada que llevar" in shop.do("plan")
    shop.tax()
    plan, _ = shop.trip()
    assert "- Cambian tres piezas: el cuaderno de gold, el modelo y el informe." in plan and shop.production.totals() == shop.tests.totals()
    if change:
        incremental.draft(shop.folder, change, [])
        incremental.apply(shop.folder)
        shop.load()
        assert "- Allí se carga todo otra vez" in shop.trip()[0] and shop.production.totals() == shop.tests.totals() == [*DAY_2, 20904.51]


GOLD, MODEL, REPORT, PIPELINE, PAGE = "ventas_cafe_3_gold.Notebook", "ventas_cafe_model.SemanticModel", "ventas_cafe_report.Report", "ventas_cafe_pipeline.DataPipeline", "definition/pages/main/page.json"


def test_what_they_changed_by_hand_in_tests_travels(tmp_path, monkeypatch, capsys):
    """The notebook of gold and the report, as they left them in Fabric: the first time, later, and when they put them back as they were."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    gold, report = shop.there.items[GOLD], shop.there.items[REPORT]
    before = gold["text"]
    assert '["total_ventas", "(`unidades` * `precio`)"]' in before
    gold["text"] = before.replace('["total_ventas", "(`unidades` * `precio`)"]', '["total_ventas", "(`unidades` * `precio`) * 2"]') + "\n# mine\n"
    shop.tests.run(full=True)
    plan, _ = shop.to_production()
    assert "- También viaja lo que cambiaste a mano en Pruebas: el cuaderno de gold." in plan and "# mine" in shop.other.items[GOLD]["text"]
    assert shop.production.totals() == shop.tests.totals() == [38008.2, 8932, 370] and "No hay nada que llevar" in shop.do("plan")
    report["files"][PAGE] = json.dumps({"displayName": "Mi página"}).encode("utf-8")
    plan, said = shop.trip()
    assert "- Cambia una pieza: el informe." in plan and "- También viaja lo que cambiaste a mano en Pruebas: el informe." in plan and STILL_SHARED not in said  # the model is the same one
    assert json.loads(shop.other.items[REPORT]["sent"][PAGE]) == {"displayName": "Mi página"}
    gold["text"] = before
    shop.tests.run(full=True)
    plan, _ = shop.trip()
    assert "- Cambia una pieza: el cuaderno de gold." in plan and shop.production.totals() == shop.tests.totals() == DAY_2 and "# mine" not in shop.other.items[GOLD]["text"]
    assert "No hay nada que llevar" in shop.do("plan")


def test_a_total_that_they_work_out_in_another_way_by_hand(tmp_path, monkeypatch, capsys):
    """Production has one file more, as from its first day on. What its files add up to does not say if that total is right, and it is not a failure. The other ones are looked at as always."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    shop.arrives(shop.copy, 3)
    twice = lambda text: text.replace('["total_ventas", "(`unidades` * `precio`)"]', '["total_ventas", "(`unidades` * `precio`) * 2"]')
    there, before = shop.other.items[GOLD], shop.other.items[GOLD]["text"]
    for text, said, code in ((twice(before), "38184.2 in its report, 19092.1 in its own files, worked out here without Fabric. Match: NO, something is wrong", 1), (before, "19092.1 in its report, 19092.1 in its own files", 0)):
        there["text"] = text  # only in Production: Tests says what its files add up to, so that is a failure
        shop.production.run(full=True)
        assert f"Ventas, in Production: {said}" in shop.do("compare", code=code)
    shop.there.items[GOLD]["text"] = twice(shop.there.items[GOLD]["text"])
    shop.tests.run(full=True)
    assert shop.tests.totals() == [38008.2, 8932, 370] and "Ventas, in Production: 19092.1 in its report, 19092.1 in its own files" in shop.do("compare")  # it has not travelled yet
    _, said = shop.trip()
    assert shop.production.totals() == [38184.2, 8976, 374] and "Ventas: 38008.2 in Tests, 38184.2 in Production\n" in said
    assert "NOTE: Ventas: the report of Tests does not say what its own files add up to either. If somebody changed by hand how it is worked out, that is why" in said and "Unidades, in Production: 8976 in its report, 8976 in its own files" in said
    assert "No hay nada que llevar" in shop.do("plan") and "NOTE: Ventas: the report of Tests" in shop.do("compare")


def test_a_model_that_they_changed_by_hand_in_tests(tmp_path, monkeypatch, capsys):
    """Another measure, which is not in the plan, and the people of a role. The measure travels, and with it the model looks at Production. The people do not."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    files = shop.there.items[MODEL]["files"]
    table = next(path for path in files if path.startswith("definition/tables/"))
    files[table] = files[table].replace(b"\n\tmeasure Ventas = ", b"\n\tmeasure Ticket medio = DIVIDE([Ventas], [Unidades])\n\n\tmeasure Ventas = ", 1)
    files["definition/roles/barra.tmdl"] = b"role Barra\n\tmodelPermission: read\n\n\tmember 'ana@example.com' = user\n"
    assert b"Ticket medio" in files[table]
    plan, said = shop.trip()
    assert "- Cambia una pieza: el modelo." in plan and "- También viaja lo que cambiaste a mano en Pruebas: el modelo." in plan
    sent = b"".join(shop.other.items[MODEL]["sent"].values())
    assert b"Ticket medio" in sent and b"role Barra" in sent and b"ana@example.com" not in sent and shop.other.number.encode() in sent and shop.there.number.encode() not in sent
    assert "ventas_cafe_model: it reads the gold table of Production. It has nothing of Tests inside. Match: yes" in said and "ana@" not in plan + said and shop.production.totals() == DAY_2
    assert "No hay nada que llevar" in shop.do("plan")


@pytest.mark.parametrize("days", [0, 2])
def test_a_schedule_does_not_travel_inside_its_piece(tmp_path, monkeypatch, capsys, days):
    """Fabric keeps the schedules of a pipeline in a file of its definition, .schedules. What they changed by hand travels, but not with that file: Production would load by itself, and at the hour of Tests."""
    shop = Shop(tmp_path, monkeypatch, capsys, days=days)
    pipeline = shop.there.items[PIPELINE]
    pipeline["files"] = {"pipeline-content.json": pipeline["text"].replace('"properties": {', '"properties": {"description": "mine", ', 1).encode("utf-8"), ".schedules": b'{"schedules": [{"enabled": true, "jobType": "Execute"}]}'}
    plan, _ = shop.to_production()
    sent = shop.other.items[PIPELINE]["sent"]
    assert "- También viaja lo que cambiaste a mano en Pruebas: el pipeline." in plan and b'"mine"' in sent["pipeline-content.json"] and sorted(sent) == [".platform", "pipeline-content.json"]


@pytest.mark.parametrize("tests, text, what", [("Pruebas", "spark.read.load('abfss://Pruebas@onelake.dfs.fabric.microsoft.com/otro.Lakehouse/Tables/dbo/a')", "the name of its workspace"),
                                               ("Pruebas AÑO 1", "spark.read.load('abfss://Pruebas%20A%C3%91O%201@onelake.dfs.fabric.microsoft.com/otro.Lakehouse/Tables/dbo/a')", "the name of its workspace"),
                                               ("Pruebas", "spark.sql('SELECT * FROM Pruebas.ventas_cafe_data.gold.ventas_resumen LIMIT 1000')", "the name of its workspace"),
                                               ("Pruebas AÑO 1", "spark.table('`Pruebas AÑO 1`.`mio`.dbo.a')", "the name of its workspace"),
                                               ("Pruebas", "spark.sql('SELECT * FROM ventas_cafe_data.gold.ventas_resumen')", None),
                                               ("Pruebas", "spark.read.load('https://onelake.dfs.fabric.microsoft.com/{workspace}/{lakehouse}')", None), ("Pruebas", "notebookutils.notebook.run('{mine}')", "mine")])
def test_a_change_by_hand_that_looks_at_tests(tmp_path, monkeypatch, capsys, tests, text, what):
    """The ids of the project are changed on the way. Anything else of that workspace would have Production reading there, such as the name of a table with the one of its workspace, which is what
    Fabric writes in a cell when a table is dropped on it: nothing travels until they take it out."""
    shop = Shop(tmp_path, monkeypatch, capsys, days=0, mine=["mine.Notebook", "mio.Lakehouse"], tests=tests)
    ids = build.Project(shop.folder).ids()
    shop.there.items[GOLD]["text"] += "\n" + text.format(workspace=ids["workspace"], lakehouse=ids["lakehouse"], mine=shop.there.items["mine.Notebook"]["id"])
    if not what:
        shop.to_production()
        return
    shop.do("draft", "--production", "Producción")
    said = shop.do("plan", code=1)
    assert f"FIX: ventas_cafe_3_gold was changed by hand in Tests, and it looks at something of that workspace that does not travel: {what}. Production would read it from Tests." in said and "The plan is ready" not in said
    assert "nothing was changed" in shop.do("deploy", code="stops") and not shop.other.orders and "items" not in shop.state(name="plan")


def test_what_somebody_changed_in_production(tmp_path, monkeypatch, capsys):
    """It is never lost without saying it. What the trip does not write stays as they left it."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    shop.other.items[REPORT]["files"][PAGE] = json.dumps({"displayName": "La de ellos"}).encode("utf-8")
    said = shop.do("plan")
    assert "- No hay nada que llevar.\n" in said and "Producción ya está como Pruebas" not in said and "NOTE: ventas_cafe_report was changed in Production after the last deploy. This one does not write it, so it stays like that" in said
    said = shop.do("look")
    assert "Tests has no changes that Production has not" in said and "NOTE: ventas_cafe_report was changed in Production after the last deploy, so it is not like the one of Tests." in said and "Each piece of Production is like the one of Tests" not in said
    shop.tax()
    said = shop.do("plan")
    assert "ASK: ventas_cafe_report was changed in Production after the last deploy. This one writes it again." in said
    shop.other.orders.clear()
    said = shop.do("deploy", code="stops")
    assert "ventas_cafe_report was changed in Production, after deploy put it there. Nothing was changed now. ASK what they want." in said and not shop.other.orders
    assert "NOTE: ventas_cafe_report was changed in Production after the last deploy. It is written again, as in Tests. A copy of how it is now is saved first." in shop.do("plan", "--replace")
    shop.do("deploy", "--replace")
    kept = [content for path, content in everything(shop.copy).items() if path.startswith("copies/") and path.endswith(PAGE)]
    assert len(kept) == 1 and json.loads(kept[0]) == {"displayName": "La de ellos"} and shop.production.totals() == [*DAY_2, 20904.51]
    assert json.loads(shop.other.items[REPORT]["sent"][PAGE]) == json.loads(shop.there.items[REPORT]["sent"][PAGE]) and "No hay nada que llevar" in shop.do("plan")


def test_a_report_of_production_with_the_model_of_tests(tmp_path, monkeypatch, capsys):
    """The totals are the same, because the files are. Only what each piece has inside says it."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    ids = {area: item["id"].encode("utf-8") for area in (shop.there, shop.other) for name, item in area.items.items() if name.endswith(".SemanticModel")}
    files = shop.other.items[REPORT]["files"]
    files["definition.pbir"] = files["definition.pbir"].replace(ids[shop.other], ids[shop.there])
    said = shop.do("compare", code=1)
    assert "ventas_cafe_report: it has something of Tests inside: ventas_cafe_model. Match: NO, something is wrong" in said and "Do deploy again: it writes the pieces that are not right." in said and said.count("Match: yes") == 5 + 3
    plan, said = shop.trip()
    assert "- Cambia una pieza: el informe." in plan and "WARNING: ventas_cafe_report, in Production, has something of Tests inside: ventas_cafe_model. This deploy writes it again" in plan
    assert "No piece of Production reads the data of Tests." in said and "WARNING" not in shop.do("plan")


def test_a_shortcut_of_production_to_the_data_of_tests(tmp_path, monkeypatch, capsys):
    """Each piece looks at the lakehouse of Production, and what is in it are the data of Tests. No piece says it, and deploy does not touch it: they delete it. Another shortcut is not a failure."""
    shop = Shop(tmp_path, monkeypatch, capsys, days=0)
    shop.to_production()
    linked = lambda name, kind, **to: {"path": "Tables/gold", "name": name, "target": {"type": kind, kind[0].lower() + kind[1:]: to}}
    theirs = [linked("otra", "OneLake", workspaceId=str(uuid.uuid4()), itemId="i", path="Tables/otra"), linked("s3", "AmazonS3", location="https://a", subpath="b")]
    lakehouse = f"{shop.other.number}/items/{shop.state()['items']['lakehouse']}/shortcuts"
    shop.there.reply(lakehouse, {"value": theirs})
    assert "Tables/gold" not in shop.do("compare")
    shop.there.reply(lakehouse, {"value": [*theirs, linked("ventas_resumen", "OneLake", workspaceId=shop.there.number, itemId=shop.state(shop.folder)["items"]["lakehouse"], path="Tables/gold/ventas_resumen")]})
    said = shop.do("compare", code=1)
    assert "ventas_cafe_data: this is not in it, but in Tests, and Production reads it there through a shortcut: Tables/gold/ventas_resumen. Match: NO, something is wrong" in said
    assert "No piece of Production reads the data of Tests." not in said and "Do deploy again" not in said and "Tables/gold/otra" not in said and said.count("Match: yes") == 6 + 3
    assert "this guide cannot say yet that it is right" in shop.do("deploy", code="stops")
    shop.there.reply(lakehouse, status=403)
    said = shop.do("compare")
    assert "NOTE: Fabric did not say if the lakehouse of Production has shortcuts to the data of Tests." in said and "No piece of Production reads the data of Tests." in said


@pytest.mark.parametrize("piece, more, created, changed", [("report.Report", [], "el informe", None), ("model.SemanticModel", ["report.Report"], "el modelo", "el informe"), ("3_gold.Notebook", ["pipeline.DataPipeline"], "el cuaderno de gold", "el pipeline"),
                                                           ("1_bronze.Notebook", ["pipeline.DataPipeline"], "el cuaderno de bronze", "el pipeline"), ("pipeline.DataPipeline", [], "el pipeline", None)])
def test_a_piece_that_somebody_deleted_in_production(tmp_path, monkeypatch, capsys, piece, more, created, changed):
    """It is made again, with what it is in words, and so are the ones that had its number inside. Whoever saw the report does not see it any more: deploy says again how to share it."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.described(about := {kind: f"La pieza {kind}" for kind in ("bronze_notebook", "gold_notebook", "model", "report", "pipeline")})
    shop.to_production()
    shop.arrives(shop.copy, 3)
    del shop.other.items[f"ventas_cafe_{piece}"]
    assert "Do deploy again" in shop.do("compare", code=1)
    plan, said = shop.trip()
    assert ("NEXT, one thing at a time and in this order. Until the first one is done, nobody else sees the report of Production" in said) == (created in ("el informe", "el modelo")) and "\nNEXT" not in shop.do("deploy")
    assert f"- Se crea una pieza: {created}." in plan and (f"- Cambia una pieza: {changed}." in plan) == bool(changed) and "otra descripción" not in plan, plan
    assert ("NOTE: somebody deleted ventas_cafe_pipeline in Production. ASK them to look first in the recycle bin of the workspace Producción" in plan) == (created == "el pipeline"), plan
    assert ("WARNING: somebody had deleted ventas_cafe_pipeline in Production, and the one that is there now is new: it does not run by itself." in said) == (created == "el pipeline") and "anew" not in shop.state()
    assert shop.other.said("import").count(f"ventas_cafe_{piece}") == 1 and shop.production.totals() == DAY_3 and "No hay nada que llevar" in shop.do("plan")
    assert {kind: shop.other.items[f"{name}.{build.KINDS[kind]}"].get("description") for kind, name in shop.state()["names"].items() if kind in about} == about


@pytest.mark.parametrize("again", [False, True])
def test_a_deploy_cut_after_making_the_pipeline_again(tmp_path, monkeypatch, capsys, again):
    """Somebody deleted the pipeline of Production, and its schedule went with it: it does not load any more at night, and nobody would see it. It is said also if deploy was cut in between, and not if they have set it again."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    monkeypatch.setattr(care, "time_zone", lambda: "Romance Standard Time")
    del shop.other.items[PIPELINE]
    does = shop.other.does

    def cut(*words):
        answer = does(*words)
        if words[0] == "import" and PIPELINE in words[1]:
            monkeypatch.setattr(shop.other, "does", does)
            raise Cut
        return answer
    monkeypatch.setattr(shop.other, "does", cut)
    with pytest.raises(Cut):
        shop.do("deploy")
    monkeypatch.setattr(incremental, "alive", lambda process: False)
    assert shop.state()["anew"] == ["pipeline"]
    if again:
        shop.do("deploy")
        shop.copy.joinpath("state.json").write_text(json.dumps(shop.state() | {"anew": ["pipeline"]}), encoding="utf-8")  # as if this one had been cut too, at its very end
        monkeypatch.setattr(sys, "argv", ["table_care.py", "schedule", str(shop.copy), "--what", "load", "--every", "day", "--at", "03:00"])
        care.main()
    assert ("WARNING: somebody had deleted ventas_cafe_pipeline in Production" in shop.do("deploy")) == (not again)
    assert "anew" not in shop.state() and "WARNING" not in shop.do("deploy")


def test_the_description_of_a_piece_that_fabric_does_not_list_yet(tmp_path, monkeypatch, capsys):
    """Fabric can take a moment to say that a new piece is there. Its description goes to it just the same: if not, it would be written down as done, and nobody would see that it has none."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.described({"report": "Las ventas de cada día"})
    there = ship.govern.descriptions_there
    monkeypatch.setattr(ship.govern, "descriptions_there", lambda project: {kind: text for kind, text in there(project).items() if kind != "report"})
    shop.to_production()
    assert shop.other.items[REPORT].get("description") == "Las ventas de cada día"


def test_a_deploy_cut_before_the_description_of_a_piece(tmp_path, monkeypatch, capsys):
    """The report that somebody deleted is there again, and still without its description. The next deploy writes it, and says that it has to be shared again."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.described({"report": "Las ventas de cada día"})
    shop.to_production()
    del shop.other.items[REPORT]
    does = shop.other.does

    def cut(*words):
        answer = does(*words)
        if words[0] == "import" and REPORT in words[1]:
            monkeypatch.setattr(shop.other, "does", does)
            raise Cut
        return answer
    monkeypatch.setattr(shop.other, "does", cut)
    with pytest.raises(Cut):
        shop.do("deploy")
    monkeypatch.setattr(incremental, "alive", lambda process: False)
    assert "description" not in shop.other.items[REPORT] and "- Se crea una pieza: el informe." in shop.do("plan")
    assert "NEXT, one thing at a time and in this order." in shop.do("deploy")
    assert shop.other.items[REPORT]["description"] == "Las ventas de cada día" and "No hay nada que llevar" in shop.do("plan")


def test_production_without_tests(tmp_path, monkeypatch, capsys):
    """Tests is deleted with the guide once Production is there. Production goes on, and each order says what there is. With Tests built again, the trips go on too."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    monkeypatch.setattr(sys, "argv", ["remove.py", str(shop.folder), "--yes"])
    begin(monkeypatch)
    remove.main()
    assert not shop.there.items and len(shop.other.items) == 7
    for command, folder in ((command, folder) for command in ("plan", "compare", "deploy") for folder in (shop.folder, shop.copy)):
        said = shop.do(command, folder=folder, code="stops")
        assert "STOPPED: nothing of Tests is in Fabric any more. Nothing was changed, and Production stays as it is." in said
    said = shop.do("look", folder=shop.copy)
    assert "NOTE: nothing of Tests is in Fabric any more." in said and "Ventas: 19004.1" in said.partition("PRODUCTION: ")[2]
    shop.arrives(shop.copy, 3)
    assert shop.production.totals() == DAY_3
    shop.tests = Coffee(shop.folder, shop.there)
    shop.steps(*build.STEPS)
    said = shop.do("plan", code=1)
    assert "FIX: Production loads only what is new, and Tests does not yet. Do the same in Tests first, with the new-data guide" in said and "remove.py" not in said  # nobody has to delete Production for this
    incremental.apply(shop.folder)
    shop.load()
    assert "No hay nada que llevar" in shop.do("plan") and "Production has 2 files more: ventas_dia_2.csv, ventas_dia_3.csv." in shop.do("compare")


@pytest.mark.parametrize("day", [2, 3])
def test_without_its_lakehouse_production_begins_again(tmp_path, monkeypatch, capsys, day):
    """The files that arrived only there are kept first: deploy brings the ones of Tests, and remove.py deletes the copies of Production."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    if day == 3:
        shop.arrives(shop.copy, 3)
    keep = f"First, keep in another place a copy of {shop.copy / 'batches'}, because remove.py deletes it: ventas_dia_3.csv arrived only in Production, and has to be loaded there again after deploy, with the new-data guide"
    shop.write(lambda plan: plan["layers"].update(gold="oro"))
    said = shop.do("plan", code=1)
    assert "FIX: Production was built with other layers." in said and " To take the change there, delete Production with remove.py and its folder" in said and (keep in said) == (day == 3)
    shop.write(lambda plan: plan["layers"].update(gold="gold"))
    del shop.other.items["ventas_cafe_data.Lakehouse"]
    said = shop.do("plan", code=1)
    assert "FIX: ventas_cafe_data is not in Production any more: somebody deleted it. ASK them to look first in the recycle bin of the workspace Producción" in said and " Delete the rest of Production with remove.py" in said and (keep in said) == (day == 3)
    assert "nothing was changed" in shop.do("deploy", code="stops")
    deletes(shop.copy, monkeypatch, "--yes")
    assert not shop.other.items and not (shop.copy / "state.json").exists() and len(shop.there.items) == 7 and not (shop.copy / "batches").exists()
    shop.trip()
    assert shop.production.totals() == DAY_2


@pytest.mark.parametrize("piece, step", [("data.Lakehouse", "bronze"), ("3_gold.Notebook", "gold"), ("model.SemanticModel", "model")])
def test_a_piece_that_somebody_deleted_in_tests(tmp_path, monkeypatch, capsys, piece, step):
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    del shop.there.items[f"ventas_cafe_{piece}"]
    before, said = shop.pieces(), shop.do("plan", code=1)
    assert f"FIX: Tests is not finished: its step {step} is missing" in said and "No hay nada que llevar" not in said and "Fabric did not let this guide read" not in said
    assert "nothing was changed" in shop.do("deploy", code="stops") and shop.pieces() == before and not shop.other.orders[-1:] == ["import"]


def deploys(shop):
    """deploy, for the tests that cut it. From the folder of Production, because they leave others beside it. When they put Fabric back as it was, the numbers of Production go back with it."""
    before = copy.deepcopy({name: value for name, value in vars(shop.production).items() if name not in ("folder", "area")})

    def command():
        if not shop.other.orders:
            vars(shop.production).update(copy.deepcopy(before))
        begin(shop.monkeypatch)
        shop.monkeypatch.setattr(sys, "argv", ["deploy.py", "deploy", str(shop.copy)])
        ship.main("deploy")
    return command


def as_it_ends(shop):
    """What there is in Production, without the ids and the hours, which are others each time: its pieces, its files, its totals, and what state.json says that is done and loaded."""
    project = build.Project(shop.copy)
    state = project.state
    assert not {"deploying", "running", "creating", "creating_since", "writing", "loading", "first_load", "applying", "bringing", "caring", "old"} & {name for name in state if state[name] not in ([], {})}, state
    return ({name: ship.without_ids({path: content for path, content in files.items()}, project.ids()) for name, files in shop.pieces().items()}, sorted(shop.other.items), sorted(re.sub(r"__\d+T\d+_", " ", file) for file in shop.other.files),
            shop.production.totals(), state["done"], state["from_tests"], [[batch["sha"], batch["loaded"]] for batches in state.get("batches", {}).values() for batch in batches])


@pytest.mark.parametrize("trip", ["the first one", "the first one, of a project that loads everything each time", "another total"])
@pytest.mark.parametrize("how", ["before", "after", "late", "halfway", "without time"])
def test_deploy_cut_at_any_moment_goes_on(tmp_path, monkeypatch, capsys, trip, how):
    """The computer is switched off, there is no network, or the time of the command is over: the same order ends what there was to do, once."""
    shop = Shop(tmp_path, monkeypatch, capsys, days=0 if "everything" in trip else 2)
    shop.do("draft", "--production", "Producción")
    if trip == "another total":
        shop.trip()
        shop.tax()
    everything_else, command = {name: content for name, content in everything(tmp_path).items() if not name.startswith(shop.copy.name)}, deploys(shop)
    ends = every_end(shop.copy, shop.other, command, monkeypatch, capsys, jump=JUMP) if how == "without time" else ((None, *one) for one in every_cut(shop.copy, shop.other, how, command, monkeypatch, capsys, jump=JUMP))
    found = []
    for first, said, where in ends:
        found.append(as_it_ends(shop))
        assert found[-1] == found[0] and "NO, something is wrong" not in said and "No piece of Production reads the data of Tests." in said, where
        assert not first or "NEXT: do deploy again. It goes on from where it was, and does nothing twice." in first and "do this step again" not in first, where
        assert ("\nNEXT, one thing at a time and in this order." in said) == (trip != "another total"), where
        assert not shop.there.orders and not [file for file, content in everything_else.items() if (tmp_path / file).read_bytes() != content], where  # Tests stays as it was
    assert found[0][3] == {"another total": [*DAY_2, 20904.51], "the first one": DAY_2}.get(trip, DAY_1) and found[0][4] == build.STEPS


@pytest.mark.parametrize("order, what", [("import", "ventas_cafe_1_bronze.Notebook"), ("job", "ventas_cafe_1_bronze.Notebook"), ("import", "ventas_cafe_report.Report")])
def test_an_answer_that_is_lost(tmp_path, monkeypatch, capsys, order, what):
    """The order arrived, and nobody saw its answer. The plan does not take that piece for the one of somebody else, deploy keeps it, and what was running is only waited for."""
    shop, now = Shop(tmp_path, monkeypatch, capsys, days=0), fabric.run_now
    shop.do("draft", "--production", "Producción")

    def lost(*words):
        answer = now(*words)
        if words[0] == order and what in " ".join(words[1:3]):
            raise Cut
        return answer
    monkeypatch.setattr(fabric, "run_now", lost)
    with pytest.raises(Cut):
        shop.do("deploy")
    monkeypatch.setattr(fabric, "run_now", now)
    made, plan = shop.other.items[what]["id"], shop.do("plan")
    assert "NOTE: the last deploy did not finish. The same order goes on from where it was" in plan and "Se crean" in plan and "FIX" not in plan and "ASK" not in plan
    said = shop.do("deploy")
    assert shop.other.items[what]["id"] == made and shop.other.said(order).count(what) == {"import": 2, "job": 1}[order] and shop.production.totals() == DAY_1  # it is written again on the same one, and it is run once
    assert "NEXT, one thing at a time" in said and "NO, something is wrong" not in said and "Match: NO" not in said


def test_names_as_people_write_them(tmp_path, monkeypatch, capsys):
    """With accents, quotes, commas and spaces: the project, its folder, the two workspaces and a total."""
    shop = Shop(tmp_path, monkeypatch, capsys, project="Ventas d'Anna & Cía", folder="Ventas d'Anna & Cía - producción", tests="Pruebas (d'Anna)", production="Producción d'Anna, año 2")
    plan, _ = shop.to_production()
    assert "DE PRUEBAS A PRODUCCIÓN: Ventas d'Anna & Cía" in plan and "| Qué | En Producción d'Anna, año 2 |" in plan
    shop.tax("Ventas con 'IVA', al 10 %")
    plan, said = shop.trip()
    assert "- Totales nuevos: Ventas con 'IVA', al 10 %." in plan and "Ventas con 'IVA', al 10 %: 20904.51 in Tests, 20904.51 in Production. Match: yes" in said
    assert shop.production.totals() == shop.tests.totals() == [*DAY_2, 20904.51] and "No hay nada que llevar" in shop.do("plan")


@pytest.mark.parametrize("where", ["Tests", "Production"])
def test_two_windows(tmp_path, monkeypatch, capsys, where):
    """Another command of one of the two projects is running on this computer: nothing is touched, and it says what to do."""
    shop = Shop(tmp_path, monkeypatch, capsys, days=0)
    shop.to_production()
    shop.tax()
    lock, before = (shop.folder if where == "Tests" else shop.copy) / "loading.lock", shop.pieces()
    lock.write_text(f"{os.getpid()} load\n", encoding="utf-8")
    shop.other.orders.clear()
    said = shop.do("deploy", code="stops")
    assert "another load of this project started at" in said and "Nothing was done. Wait for it to end and look at its numbers." in said and not shop.other.orders and shop.pieces() == before
    assert [file for file in tmp_path.glob("*/loading.lock")] == [lock] and "deploying" not in shop.state()  # the one of the other window stays, and there is no other
    assert "Cambian tres piezas" in shop.do("plan")  # it only looks
    lock.unlink()
    shop.trip()
    assert not list(tmp_path.glob("*/loading.lock")) and shop.production.totals() == [*DAY_1, 20627.09]


def test_what_draft_does_not_take(tmp_path, monkeypatch, capsys):
    """Each one says what happens, that nothing was changed, and the only thing to do. The plan of Production is not written until the workspace is a good one."""
    shop = Shop(tmp_path, monkeypatch, capsys, days=0)

    def draft(*more, folder=None, code="stops"):
        said = shop.do("draft", "--production", *more, folder=folder, code=code)
        assert code != "stops" or "Nothing was changed" in said and not shop.copy.exists(), said
        return said
    empty = tmp_path / "another"
    definitions.write(empty / "plan.json", shop.state(shop.folder, "plan") | {"project": "another"})
    assert "nothing of this project is in Fabric yet" in draft("Producción", folder=empty)
    shutil.rmtree(empty)
    assert "Pruebas is the workspace of Tests" in draft("Pruebas") and "pruebas is the workspace of Tests" in draft("pruebas") and "is the workspace of Tests" in draft(f"https://app.fabric.microsoft.com/groups/{shop.there.number}/list")
    said = draft("Otra")
    assert "The workspace 'Otra' does not exist or you cannot open it" in said and "Production cannot go to Otra yet: the lines with MISSING say why." in said and "Workspaces, New workspace, its name and, in Advanced, the same capacity" in said
    shop.other.make("ventas_cafe_data.Lakehouse")
    shop.other.make("ventas_cafe_report.Report")
    assert "Producción already has pieces with the names of this project: ventas_cafe_data.Lakehouse, ventas_cafe_report.Report." in (said := draft("Producción")) and "put them side by side again, with the names that they had" in said
    shop.other.items.clear()
    shop.copy.mkdir()
    (shop.copy / "notas.txt").write_text("de otra cosa", encoding="utf-8")
    assert "already exists, and it has no plan.json that says that it is the copy of this project" in shop.do("draft", "--production", "Producción", code="stops") and [file.name for file in shop.copy.iterdir()] == ["notas.txt"]
    shutil.rmtree(shop.copy)
    shop.other.make("de otro.Report")
    said = draft(f"https://app.fabric.microsoft.com/groups/{shop.other.number}/list?experience=fabric", code=0)
    assert "NOTE: Producción is not empty: it has 1 piece(s) that are not of this project. Nobody touches them." in said and shop.state(name="plan")["workspace"] == "Producción"
    shop.trip()
    assert shop.other.items["de otro.Report"].get("sent") is None
    said = shop.do("draft", "--production", "Producción", code="stops")
    assert "already has its copy in Production" in said and "To take a change there: plan, and then deploy." in said


def test_another_workspace_when_nothing_could_be_made(tmp_path, monkeypatch, capsys):
    """The person cannot make anything in that one: draft again, with another name, and nothing is left of the first one."""
    shop = Shop(tmp_path, monkeypatch, capsys, days=0)
    now, good = fabric.run_now, shop.there.also("La buena")
    shop.do("draft", "--production", "Producción")
    monkeypatch.setattr(fabric, "run_now", lambda *words: (1, "[Forbidden] The caller does not have sufficient permissions") if words[0] == "mkdir" else now(*words))
    said = shop.do("deploy", code="stops")
    assert "could not create Producción.Workspace/ventas_cafe_data.Lakehouse" in said and "do deploy again" in said and not shop.other.items and shop.state()["workspace"] == "Producción"
    assert "NOTE: the last deploy did not finish. The same order goes on from where it was: if they already said yes to it, it needs no other one." in shop.do("plan")
    monkeypatch.setattr(fabric, "run_now", now)
    shop.do("draft", "--production", "La buena")
    assert not (shop.copy / "state.json").exists() and shop.state(name="plan")["workspace"] == "La buena"
    shop.other = good
    shop.production = Coffee(shop.copy, good)
    plan, _ = shop.trip()
    assert "| Qué | En La buena |" in plan and "did not finish" not in plan and shop.production.totals() == DAY_1


@pytest.mark.parametrize("status", [403, 429])
@pytest.mark.parametrize("where, method, what", [("{tests}/items/{gold}/getDefinition", None, "Fabric did not let this guide read ventas_cafe_3_gold"), ("{tests}/items", "GET", None), ("{production}/items/{report}/getDefinition", None, "Fabric did not let this guide read ventas_cafe_report"),
                                                 ("{tests}/datasets", "POST", "The model of Tests did not say its totals, so nobody knows if they are the same."), ("{production}/datasets", "POST", None)])
def test_fabric_says_no(tmp_path, monkeypatch, capsys, status, where, method, what):
    """There is no permission, or there are too many questions. The order says it, nothing is lost, and the same one goes on when Fabric answers."""
    shop = Shop(tmp_path, monkeypatch, capsys, days=0)
    shop.to_production()
    shop.tax()
    ids = {"tests": shop.there.number, "production": shop.other.number, "gold": shop.there.items[GOLD]["id"], "report": shop.other.items[REPORT]["id"]}
    before = shop.pieces()
    shop.there.reply(where.format(**ids), status=status, method=method)
    said = shop.do("deploy", code="stops")
    assert (what or f"Fabric answered {status}. " + {403: "Your account does not have permission for this", 429: "It is getting too many questions from this account. Wait a few minutes"}[status]) in said and "do deploy again" in said, said
    halfway = "datasets" in where  # the pieces are there, and only their totals are missing
    assert halfway or shop.pieces() == before and ("Nothing was changed" in said or not what)
    assert ("deploying" in shop.state()) == halfway == ("NOTE: the last deploy did not finish" in shop.do("plan", code=None))
    shop.there.replies.pop(0)  # only that no: what this Fabric always answers stays
    shop.do("deploy")
    assert shop.production.totals() == [*DAY_1, 20627.09] and "No hay nada que llevar" in shop.do("plan") and "deploying" not in shop.state()


def test_who_sees_what_and_what_each_thing_is(tmp_path, monkeypatch, capsys):
    """The roles go inside the model, and a change in them is said before the yes. The descriptions of the pieces go apart, and the ones that somebody wrote in Production stay: to write over one, they say yes, and a copy is saved."""
    kitchen, counter = {"name": "Cocina", "column": "categoria", "values": ["Comida"]}, {"name": "Barra", "column": "categoria", "values": ["Bebida"], "hide": ["Ventas"]}
    shop = Shop(tmp_path, monkeypatch, capsys, change=lambda plan: plan.update(rules={"roles": [kitchen]}))
    shop.described({"report": "Las ventas de cada día", "model": "Los totales del café"})
    plan, said = shop.to_production()
    model, note = shop.other.items["ventas_cafe_model.SemanticModel"], "NOTE: ventas_cafe_model has roles, and it was"
    assert "- Lo que deja ver cada rol viaja dentro del modelo: Cocina. Las personas de cada rol, no." in plan and "WARNING" not in plan and note not in said
    assert "definition/roles/cocina.tmdl" in model["sent"] and model["description"] == "Los totales del café" and shop.other.items[REPORT]["description"] == "Las ventas de cada día"
    assert "No hay nada que llevar" in shop.do("plan") and shop.state()["rules"] == shop.state(shop.folder)["rules"] == shop.state(name="plan")["rules"]
    shop.write(lambda plan: plan["rules"].update(roles=[kitchen | {"values": ["Comida", "Postre"]}, counter]))
    said = shop.do("plan")
    assert "NOTE: this is written in the plan of Tests, and nobody has said yes to it there, so it does not travel: who sees what, or what each thing is (data-rules)." in said and "No hay nada que llevar" in said
    put(shop.folder)
    plan, said = shop.trip()
    assert "WARNING: what the role Cocina lets people see changes in Production too. Before: only categoria = Comida. After: only categoria = Comida, Postre." in plan and "- Cambia una pieza: el modelo." in plan
    assert "WARNING: what the role Barra lets people see changes in Production too. Before: there was no such role. After: only categoria = Bebida, without Ventas." in plan and note in said
    shop.other.items[REPORT]["description"] = "La de ellos"
    shop.described({"report": "Las ventas, por día", "model": "Los totales del café"})
    plan, said = shop.trip()
    theirs = "NOTE: ventas_cafe_report has another description, which somebody wrote in Production. "
    assert "- Esta pieza tiene otra descripción: el informe." in plan and f"{theirs}It stays." in plan and f"{theirs}It stays." in said and not (shop.copy / "copies").exists()
    assert shop.other.items[REPORT]["description"] == "La de ellos" and "Tests has changes that Production has not: the report" in shop.do("look")
    assert f"{theirs}The one of Tests is written over it. A copy of how it is now is saved first." in shop.do("plan", "--replace")
    said, copy = shop.do("deploy", "--replace"), next((shop.copy / "copies").iterdir())
    assert copy.name.startswith(f"{REPORT} ") and {file.name: file.read_text(encoding="utf-8") for file in copy.iterdir()} == {"description.txt": "La de ellos"} and f"A copy of how it was is in {copy}\n" in said
    assert shop.other.items[REPORT]["description"] == "Las ventas, por día" and "No hay nada que llevar" in shop.do("plan")
    shop.other.items[REPORT]["description"] = ""  # somebody took it away: there is nothing to lose
    shop.described({"report": "Las ventas de hoy", "model": "Los totales del café"})
    assert theirs not in "".join(shop.trip()) and shop.other.items[REPORT]["description"] == "Las ventas de hoy"
    shop.described({"model": "Los totales del café"})
    shop.trip()
    assert shop.other.items[REPORT]["description"] == ""
    shop.write(lambda plan: plan["rules"].update(roles=[]))
    put(shop.folder)
    shop.described({"model": "Los totales del café", "report": "Las ventas"})
    plan, _ = shop.trip()
    assert "After: there are no roles, and whoever can open the report sees everything." in plan
    assert "- Cambia una pieza: el modelo.\n- Esta pieza tiene otra descripción: el informe.\n- Las otras cinco piezas se quedan como están.\n" in plan


def test_the_style_of_the_report_travels(tmp_path, monkeypatch, capsys):
    """The colors go inside the report, with the file of its theme. While they are only written in the plan of Tests, Tests is not finished. And without a style again, Production is without it too."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()

    def themes(area=None):
        return {path.rpartition("/")[2] for path in shop.pieces(area)[REPORT] if "RegisteredResources" in path}

    for change, there in ((lambda plan: plan.update(style="forest-green"), 1), (lambda plan: plan.update(style={"colors": ["#6B1F2A"], "mode": "dark"}), 1), (lambda plan: plan.pop("style"), 0)):
        before = themes()
        shop.write(change)
        assert "FIX: Tests is not finished: its step report is missing, or it was done before the last change." in shop.do("plan", code=1) and themes() == before
        shop.steps("report")
        plan, _ = shop.trip()
        assert "- Cambia una pieza: el informe.\n- Las otras seis piezas se quedan como están.\n" in plan
        assert len(themes()) == there and themes() == themes(shop.there) != before
        assert shop.state(name="plan").get("style") == shop.state(shop.folder, "plan").get("style") and "No hay nada que llevar" in shop.do("plan")
    assert shop.production.totals() == shop.tests.totals() == DAY_2


def test_a_total_with_nothing_in_it(tmp_path, monkeypatch, capsys):
    """Power BI leaves out of its answer a total that is empty. That is said, and it is not a failure of the program."""
    shop = Shop(tmp_path, monkeypatch, capsys, days=0)
    shop.to_production()
    full = shop.other.model
    shop.other.model = lambda query: {name: value for name, value in full(query).items() if name != "[m1]"}
    assert "  Ventas: 18751.9\n  Unidades: empty\n" in shop.do("look")
    assert re.search(r"Unidades: 8806 in Tests, \w+ in Production\. Match: NO, something is wrong\n", shop.do("compare", code=1))
    shop.tax()  # Tests has changed, so they do not have to be the same. But what is empty is not what its own files add up to either
    assert "Unidades: 8806 in Tests, empty in Production\n" in shop.do("compare", code=1)


class Tables(Coffee):
    """The same coffee, when its data are not in files of this computer: they are in tables of Fabric, or behind a connection. source: a file with what each table has now. of: the one of each workspace."""
    source, of = {}, {}

    def __init__(self, folder, area):
        super().__init__(folder, area)
        self.of[area] = self
        area.rows |= {f"dbo/{name}": rows_in({name: file}) for name, file in self.source.items()}

    def make_bronze(self, plan, state, new, full):
        found = {}
        for name, spec in plan["tables"].items():
            file = self.source.get(name, spec["from"])  # until its plan says that they come from Fabric, the file of the example
            before, self.files[name] = rows_in(self.files.get(name, {})), {file: file}
            rows = self.area.rows[f"{plan['layers']['bronze']}/{name}"] = rows_in(self.files[name])
            found[name] = {"mode": "overwrite", "new": "all", "rows_before": before, "rows_added": rows, "rows_after": rows} if new else {"rows": rows} | ({"in_the_source": rows} if plan["source"] == "connection" else {})
        return found


@pytest.mark.parametrize("source, load, days, ours", [("fabric", "notebook", 0, True), ("fabric", "notebook", 1, True), ("connection", "notebook", 0, False), ("connection", "notebook", 0, True), ("connection", "notebook", 1, False),
                                                      ("connection", "copyjob", 0, False)])
def test_data_that_do_not_come_from_files(tmp_path, monkeypatch, capsys, source, load, days, ours):
    """Production reads the same source. If it is a table that is in the workspace of Tests, also through a connection to its lakehouse, only what brings the data looks at it, and it is said."""
    def change(plan):
        plan["source"] = source
        door = f'Lakehouse.Contents([HierarchicalNavigation = true]){{[Id = "{fabric.run_now.__self__.number}"]}}[Data]{{[Id = "l"]}}[Data]' if ours else 'Sql.Database("s", "d")'
        for name, spec in plan["tables"].items():
            Tables.source[name] = spec["from"]
            spec |= {"from": f"Pruebas/origen/dbo/{name}"} if source == "fabric" else {"from": f"dbo.{name}", "query": f'let Source = {door} in Source{{[Schema="dbo",Item="{name}"]}}[Data]'}
        if source == "connection":
            plan["connection"] = {"id": str(uuid.uuid4()), "name": "Tienda"}
        if load == "copyjob":
            plan |= {"load": load, "second_connection": {"id": str(uuid.uuid4()), "name": "Copias"}}
            plan["names"]["copy_job"] = plan["names"].pop("bronze_notebook") + "_copia"
            for name, spec in plan["tables"].items():
                spec["opens"] = {"kind": "SqlServer", "database": "d", "schema": "dbo", "table": name}
    api, does, columns = FakeFabric.api, FakeFabric.does, ["id_venta", "fecha", "id_producto", "unidades", "precio", "producto", "categoria"]

    def runs_of(area, audience, path):
        """The runs of a Copy job are only seen in their list, and there they end."""
        answer = api(area, audience, path)
        if path.endswith("/instances") and [name for name, item in area.items.items() if name.endswith(".CopyJob") and item["id"] in path]:
            for one in answer["value"]:
                one["status"] = "Completed"
            Tables.of[area].catch_up()
        return answer
    monkeypatch.setattr(FakeFabric, "api", runs_of)
    monkeypatch.setattr(FakeFabric, "does", lambda area, *words: (0, json.dumps({"result": {"data": [{"name": one} for one in columns]}})) if words[:2] == ("table", "schema") else does(area, *words))
    monkeypatch.setitem(fake_fabric.FILES, "CopyJob", "copyjob-content.json")
    shop = Shop(tmp_path, monkeypatch, capsys, days=days, change=change, mine=["origen.Lakehouse"], coffee=Tables)
    plan, said = shop.to_production()
    assert {"fabric": "| Los datos | entran otra vez, de las mismas tablas de Fabric |", "connection": "| Los datos | entran otra vez, por la misma conexión |"}[source] in plan and "fichero" not in plan
    assert ("WARNING: Production reads the source from its beginning. ASK if the source still has all the old rows of: ventas, productos." in plan) == bool(days)
    assert ("NOTE: the data come from a table that is in the workspace of Tests." in said) == ours and "No piece of Production reads the data of Tests." in said
    assert "New data comes with its schedule, or with its pipeline: there is nothing to upload." in said and shop.production.totals() == shop.tests.totals() == DAY_1
    rows = pathlib.Path(Tables.source["ventas"]).read_text(encoding="utf-8-sig").splitlines()
    (tmp_path / "less.csv").write_text("\n".join(rows[:-50]), encoding="utf-8")
    Tables.source["ventas"] = str(tmp_path / "less.csv")  # the source does not keep all its rows any more, and only Production has loaded it again
    shop.production.run(full=True)
    said = shop.do("compare")
    assert "NOTE: each workspace reads the source when it loads. If something changed there between the two loads, the totals are not the same, and that is not a failure. To compare them, load both now" in said
    shop.write(lambda plan: plan["layers"].update(gold="oro"))
    assert ("First, ASK if the source still has all its old rows: the ones that it does not keep are lost with Production." in shop.do("plan", code=1)) == bool(days)
    shop.write(lambda plan: plan["layers"].update(gold="gold"))
    assert "Ventas: 18751.9 in Tests, " in said and "Ventas: 18751.9 in Tests, 18751.9" not in said and "NO, something is wrong" not in said and "No hay nada que llevar" in shop.do("plan")


def test_a_plan_that_somebody_wrote_by_hand(tmp_path, monkeypatch, capsys):
    """Something odd in one of the two plan.json: it says which one, and nothing is changed until it is right."""
    shop = Shop(tmp_path, monkeypatch, capsys, days=0)

    def wrong(change, *what, folder=None, text=None, stops=False):
        """What it says with this change. Then, the plan is as it was again."""
        file = (folder or shop.copy) / "plan.json"
        before, plan, pieces = file.read_bytes(), json.loads(file.read_text(encoding="utf-8")), shop.pieces()
        change(plan)
        file.write_text(text or json.dumps(plan), encoding="utf-8")
        for order in ("plan", "deploy"):
            said = shop.do(order, code="stops" if stops or order == "deploy" else 1)
            assert all(one in said for one in what) and "The plan is ready" not in said and shop.pieces() == pieces, said
        file.write_bytes(before)
    shop.do("draft", "--production", "Producción")
    wrong(lambda plan: plan.update(workspace="Pruebas"), "Production has the workspace of Tests in its plan.json, and it needs another one. Nothing was changed. ASK for its name.", stops=True)
    for _ in range(2):
        wrong(dict, "plan.json is not well written", text="{", stops=True, folder=shop.folder)
        wrong(lambda plan: plan.pop("names"), "plan.json is not a plan of this guide: it has no names", stops=True)
        wrong(lambda plan: plan["gold"].update(by=["cosa"]), "FIX: Tests is not finished: its step gold is missing, or it was done before the last change.", folder=shop.folder)
        wrong(lambda plan: plan.update(language="fr"), "FIX: Tests is not finished: its step gold is missing, or it was done before the last change.", "FIX: language has to be en or es.", folder=shop.folder)
        shop.trip()
    wrong(lambda plan: plan.update(workspace="Otra"), "FIX: Production is in the workspace Producción, and its plan.json says Otra. Write the first one back in")
    wrong(lambda plan: plan["destination"].update(type="Warehouse"), "FIX: Production was built with another place of the result. To take the change there, delete Production with remove.py and its folder")
    wrong(lambda plan: plan["layers"].update(gold="oro"), "FIX: Production was built with other layers. To take the change there, delete Production with remove.py and its folder", folder=shop.folder)
    changed = shop.state(name="plan")
    changed["gold"]["measures"].pop()
    definitions.write(shop.copy / "plan.json", changed)  # what Production is comes from Tests, and never from here
    plan, _ = shop.trip()
    assert "No hay nada que llevar" in plan and shop.production.totals() == DAY_1 and len(shop.state(name="plan")["gold"]["measures"]) == 3
    (shop.copy / "plan.json").write_text("{", encoding="utf-8")
    assert "there is no copy in Production of" in shop.do("plan", code="stops") and "If somebody wrote in its plan.json, undo that change by hand." in shop.do("draft", "--production", "Producción", code="stops")
    definitions.write(shop.copy / "plan.json", changed)
    shop.folder.rename(tmp_path / "Otro nombre")
    said = shop.do("plan", folder=shop.copy, code="stops")
    assert "is the copy in Production of a project that is not in" in said and "Put the two folders side by side again, with the names that they had." in said


def test_production_loads_by_itself(tmp_path, monkeypatch, capsys):
    """Its schedule loads what arrived, and this computer has not seen it. Nobody says that something is wrong, and nobody waits for the numbers of before."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    incremental.arrive(shop.copy, None, None, 3)
    shop.production.run()
    shop.other.checks |= {f"{layer}.json": json.dumps(facts) for layer, facts in shop.production.facts.items()}  # each notebook leaves its numbers in the lakehouse, whoever runs it
    said = shop.do("compare")
    assert "Ventas: 19004.1 in Tests, 19092.1 in Production" in said and "NO, something is wrong" not in said
    assert "NOTE: ventas_dia_3.csv arrived in Production, and this computer has not seen its load. If Production loads by itself, it can be in its totals already." in said
    shop.there.items[REPORT]["files"][PAGE] = json.dumps({"displayName": "Mi página"}).encode("utf-8")
    _, said = shop.trip()
    assert "Ventas: 19092.1 in the model, 19092.1 in gold. Match: yes" in said and "it does not have the new totals yet" not in said and "NO, something is wrong" not in said
    shop.load(shop.copy)
    said = shop.do("compare")
    assert "Production has one file more: ventas_dia_3.csv. The totals are not the same, and that is right." in said and "has not seen its load" not in said and "Ventas, in Production: 19092.1 in its report, 19092.1 in its own files" in said


def test_another_way_of_loading_and_another_total_at_once(tmp_path, monkeypatch, capsys):
    """The load of the new notebooks comes before the model has the new total: nobody asks it for one that it does not know yet."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    incremental.draft(shop.folder, "merge", [])
    incremental.apply(shop.folder)
    shop.load()
    shop.tax()
    plan, said = shop.trip()
    assert "- Allí se carga todo otra vez, porque ha cambiado la forma de cargar." in plan and "- Totales nuevos: Ventas con IVA." in plan
    assert shop.production.totals() == [*DAY_2, 20904.51] and "NO, something is wrong" not in said and "first_load" not in shop.state()


def test_tests_has_not_finished_going_back(tmp_path, monkeypatch, capsys):
    """Its pieces are half of one day and half of another. After it, its data are missing, until a whole load."""
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.to_production()
    state, before = shop.state(shop.folder), shop.pieces()
    definitions.write(shop.folder / "state.json", state | {"back": {"to": 1}})
    assert "FIX: Tests is going back to an earlier version, and that did not end. Do it again, with the save-versions guide" in shop.do("plan", code=1)
    assert "with the save-versions guide" in shop.do("deploy", code="stops") and shop.pieces() == before
    definitions.write(shop.folder / "state.json", state | {"first_load": {"full": True, "started": False}})
    said = shop.do("plan", code=1)
    assert "FIX: Tests is in the middle of a load. With the new-data guide (/fabric-starter:new-data) and the folder of Tests: " in said and "nothing has been loaded with them yet. Do run" in said
    shop.load(None, "--full")
    assert "No hay nada que llevar" in shop.do("plan")


def test_a_table_that_keeps_every_version_of_its_rows(tmp_path, monkeypatch, capsys):
    """In Production all of them arrive today, so what is seen by those dates is not the same. The plan says it before, and compare does not take it for a failure."""
    def keeps_them(folder):
        for name in ("plan", "state"):
            there = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
            there["incremental"]["tables"]["ventas"]["silver"] = "history"
            definitions.write(folder / f"{name}.json", there)
    shop = Shop(tmp_path, monkeypatch, capsys)
    shop.do("draft", "--production", shop.story["production"])
    assert "Production is not built yet, so there is nothing to compare. Nothing was changed." in shop.do("compare", code="stops")
    shop.trip()
    shop.arrives(shop.copy, 3)
    keeps_them(shop.folder)
    keeps_them(shop.copy)
    said = shop.do("compare")
    assert "NOTE: ventas keeps every version of its rows, with the date when each one arrived, and in Production those dates are others." in said and "NO, something is wrong" not in said
    shutil.rmtree(shop.copy)
    shop.other.items.clear()
    shop.do("draft", "--production", shop.story["production"])
    said = shop.do("plan", code=None)
    assert "WARNING: ventas keeps every version of its rows, with the date when each one arrived. In Production, all of them arrive today" in said and "productos keeps" not in said


# ---------------------------------------------------------------- what Claude reads

GUIDE, ORDERS = ROOT / "skills" / "to-production", {"production.py": ("look", "draft", "plan", "compare"), "deploy.py": ("deploy",)}


@pytest.mark.parametrize("launcher", ORDERS)
def test_each_launcher_only_knows_its_orders(tmp_path, monkeypatch, launcher):
    """Claude Code asks before it runs deploy.py, so nothing of it can be done with production.py."""
    given = []
    monkeypatch.setattr(ship, "main", lambda *orders: given.append(orders))
    monkeypatch.setattr(fabric, "speak", lambda: given.append("speak"))
    runpy.run_path(str(GUIDE / "scripts" / launcher), run_name="__main__")
    monkeypatch.undo()
    assert given == ["speak", ORDERS[launcher]] and len(ORDERS) == len(list((GUIDE / "scripts").glob("*.py")))
    for order in {*ORDERS["production.py"], *ORDERS["deploy.py"]} - {*ORDERS[launcher]}:
        monkeypatch.setattr(sys, "argv", [launcher, order, str(tmp_path)])
        with pytest.raises(SystemExit) as ending:
            ship.main(*ORDERS[launcher])
        assert ending.value.code == 2


def test_the_guide_says_what_there_is(monkeypatch, capsys):
    """Only what changes nothing in Fabric is allowed. Its orders, its options and the other guides exist, it waits for a slow order with the words of all the guides, and what it says is what the plan says."""
    text = (GUIDE / "SKILL.md").read_text(encoding="utf-8")
    assert re.search("^allowed-tools: (.*)$", text, re.M).group(1) == ", ".join(f'{tool}(python "${{CLAUDE_SKILL_DIR}}/scripts/production.py" *)' for tool in ("Bash", "PowerShell"))
    waits = r"Fabric is slow: always set the timeout.*?Never change the permission settings\."
    assert re.search(waits, text).group() == re.search(waits, (ROOT / "skills" / "table-care" / "SKILL.md").read_text(encoding="utf-8")).group() and len(re.search("^description: (.*)$", text, re.M).group(1)) <= 1024
    options = {}
    for order in [order for orders in ORDERS.values() for order in orders]:
        monkeypatch.setattr(sys, "argv", ["ship.py", order, "--help"])
        with pytest.raises(SystemExit):
            ship.main(order)
        options[order] = set(re.findall("--[a-z]+", capsys.readouterr().out)) - {"--help"}
    written = re.findall(r'`([a-z]+) "<project folder>"([^`]*)`', text)
    assert {order for order, _ in written} == {*options} and all(set(re.findall("--[a-z]+", more)) <= options[order] for order, more in written)
    assert set().union(*options.values()) <= set(re.findall("--[a-z]+", text)) and "--example" in text
    assert set(re.findall(r"/fabric-starter:([\w-]+)", text)) <= {"new-project", "new-data", "live-data", "table-care", "data-rules", "save-versions", "to-production"}
    assert all((GUIDE / other).resolve().is_file() for other in re.findall(r'\$\{CLAUDE_SKILL_DIR\}/(\S+?\.py)"', text))
    assert "This is the copy in Production. Change it in Tests, and bring it here" in text and "This is the copy in Production. Change it in Tests, and bring it here" in inspect.getsource(build.Project.stop_if_production)
