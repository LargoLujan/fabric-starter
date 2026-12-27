"""From Tests to Production, without Fabric: the story of the coffee as the guide and the video tell it, and everything that can go wrong on the way. The numbers come out of the files."""
import json
import re
import sys
import uuid

import pytest

import build
import definitions
import incremental
import ship
from coffee import Coffee
from conftest import begin
from fake_fabric import FakeFabric
from test_apply_run import load
from test_production import each_one_with_its_ids, everything
from test_steps import state_of, step

STORY = {
    "es": {"project": "Ventas café", "tests": "Pruebas", "production": "Producción", "folder": "Ventas café - producción", "piece": "ventas_cafe", "tax": "Ventas con IVA", "totals": ("Ventas", "Unidades", "Líneas de venta"), "days": ("ventas_dia_2.csv", "ventas_dia_3.csv")},
    "en": {"project": "Coffee sales", "tests": "Tests", "production": "Production", "folder": "Coffee sales - production", "piece": "coffee_sales", "tax": "Sales with tax", "totals": ("Sales", "Units", "Sales lines"), "days": ("sales_day_2.csv", "sales_day_3.csv")},
}


def in_tests(tmp_path, monkeypatch, lang="es", to="lakehouse", way="notebook", days=2, change=lambda plan: None):
    """The project of the story in Tests. days: 0, only the steps of always. 1, it loads only what is new. 2, the file of the second day has arrived too. change: what the person wants in another way."""
    story = STORY[lang]
    folder, there = tmp_path / story["project"], FakeFabric(monkeypatch, story["tests"], str(uuid.uuid4()))
    monkeypatch.setattr(build.shutil, "which", lambda name: name)
    monkeypatch.setattr(sys, "argv", ["build.py", "draft", str(folder), "--project", story["project"], "--workspace", story["tests"], "--from", "example", "--lang", lang, "--to", to, "--load", way])
    build.main()
    plan = build.Project(folder).plan
    change(plan)
    definitions.write(folder / "plan.json", plan)
    coffee = Coffee(folder, there)
    for name in build.STEPS:
        step(folder, name, monkeypatch=monkeypatch)
    if days:
        incremental.draft(folder, None, [])
        incremental.apply(folder)
        load(folder, monkeypatch=monkeypatch)
    if days == 2:
        incremental.arrive(folder, None, None, True)
        load(folder, monkeypatch=monkeypatch)
    return folder, there, coffee


def do(command, folder, *more, monkeypatch, capsys, code=0):
    """An order of the guide as Claude writes it, with all its time. What it prints and, if it stops, what it says."""
    capsys.readouterr()
    begin(monkeypatch)
    monkeypatch.setattr(sys, "argv", ["production.py", command, str(folder), *more])
    try:
        ship.main("look", "draft", "plan", "compare", "deploy")
        ended = 0
    except SystemExit as ending:
        ended = ending.code
    said = capsys.readouterr().out
    if isinstance(ended, str):
        assert code == "stops", f"{said}\n{ended}"
        return said + ended
    assert code != "stops" and int(ended or 0) == code, said
    return said


def lines(said):
    return [line.strip() for line in said.splitlines() if line.strip()]


@pytest.mark.parametrize("lang", ["es", "en"])
def test_the_story_of_the_coffee(tmp_path, monkeypatch, capsys, lang):
    """Step by step, as the guide and the video tell it, with its words and its numbers."""
    story, about = STORY[lang], {"monkeypatch": monkeypatch, "capsys": capsys}
    folder, there, tests = in_tests(tmp_path, monkeypatch, lang)
    other, copy = there.also(story["production"]), tmp_path / story["folder"]
    said = do("look", folder, **about)
    assert "PRODUCTION: there is none yet. ASK which workspace it goes to." in said and "19004.1" in said
    do("draft", folder, "--production", story["production"], **about)
    said = lines(do("plan", folder, **about))
    assert said[2:6] == {"es": ["| Qué | En Producción |", "|---|---|", "| Las piezas | se crean, con el mismo nombre |", "| Los datos | entran otra vez, de tus ficheros |"],
                         "en": ["| What | In Production |", "|---|---|", "| The pieces | are created, with the same names |", "| The data | comes in again, from your files |"]}[lang]
    assert said[6:8] == {"es": ["| Quién lo ve, y el horario | los pones tú, allí |", "- Las piezas son siete: el lakehouse, el cuaderno de bronze, el cuaderno de silver, el cuaderno de gold, el modelo, el informe y el pipeline."],
                         "en": ["| Access, and the schedule | you set them up there |", "- There are seven pieces: the lakehouse, the bronze notebook, the silver notebook, the gold notebook, the model, the report and the pipeline."]}[lang]
    production = Coffee(copy, other)
    said = do("deploy", folder, **about)
    assert production.totals() == tests.totals() == [19004.1, 8932, 370]
    assert "No piece of Production reads the data of Tests." in said and "Match: NO" not in said
    assert [f"{name}: {number} in Tests, {number} in Production. Match: yes" for name, number in zip(story["totals"], (19004.1, 8932, 370))] == lines(said)[lines(said).index("THE TOTALS, as each report shows them now") + 1:][:3]
    each_one_with_its_ids(folder, copy, there, other)

    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))  # another total, in Tests
    plan["gold"]["measures"].append({"name": story["tax"], "sum": f"{plan['gold']['measures'][0]['sum']} * 1.1"})
    definitions.write(folder / "plan.json", plan)
    for name in ("gold", "model", "report"):
        step(folder, name, monkeypatch=monkeypatch)
    assert tests.totals() == [19004.1, 8932, 370, 20904.51] and production.totals() == [19004.1, 8932, 370]
    said = lines(do("plan", folder, **about))
    assert said[2:4] == {"es": ["- Cambian tres piezas: el cuaderno de gold, el modelo y el informe.", "- Las otras cuatro piezas se quedan como están."],
                         "en": ["- Three pieces change: the gold notebook, the model and the report.", "- The other four pieces stay as they are."]}[lang]
    other.orders.clear()
    do("deploy", folder, **about)
    assert other.said("import") == [f"{story['piece']}_3_gold.Notebook", f"{story['piece']}_model.SemanticModel", f"{story['piece']}_report.Report"]
    assert production.totals() == tests.totals() == [19004.1, 8932, 370, 20904.51]
    each_one_with_its_ids(folder, copy, there, other)

    incremental.arrive(copy, None, None, 3)  # the third day, only in Production
    load(copy, monkeypatch=monkeypatch)
    assert production.totals() == [19092.1, 8976, 374, 21001.31] and tests.totals() == [19004.1, 8932, 370, 20904.51]
    said = do("compare", copy, **about)
    assert f"Production has one file more: {story['days'][1]}. The totals are not the same, and that is right. To compare them, load that file in Tests too" in said and "Match: NO" not in said
    incremental.arrive(folder, None, None, 3)
    load(folder, monkeypatch=monkeypatch)
    said = do("compare", folder, **about)
    assert production.totals() == tests.totals() == [19092.1, 8976, 374, 21001.31] and "one file more" not in said and said.count("Match: yes") == 6 + 4
