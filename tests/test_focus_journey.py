"""An approach in the days of a project: the first guide, a new load, its versions, who sees what and Production. Each of those guides was made for the usual report: here it is seen that they take the approach
with them, and that the KPIs are right after each one."""
import json
import re
import sys

import pytest

import build
import definitions
import dress
import focus
import govern
import incremental
import saves
from coffee import Coffee
from conftest import begin
from test_apply_run import load
from test_coffee import until_the_second_day
from test_production import deploy, each_one_with_its_ids
from test_saves import say  # noqa: F401: it is a fixture
from test_steps import state_of

SHOP = {"es": {"now": "LO QUE DICE CADA KPI", "average": "Venta media por día", "role": "Solo la comida: categoria = Comida", "hide": "Solo la comida: ventas", "breaks": "En el informe, esto le dará un error: "},
        "en": {"now": "WHAT EACH KPI SAYS", "average": "Average daily sales", "role": "Only food: category = Food", "hide": "Only food: sales", "breaks": "In the report, this will give them an error: "}}
PIECES = ["cafe_3_gold.Notebook", "cafe_model.SemanticModel", "cafe_report.Report"]


def run(main, monkeypatch, *words):
    begin(monkeypatch)
    monkeypatch.setattr(sys, "argv", ["guide.py", *map(str, words)])
    main()


def said_now(capsys, words, kpi, value):
    """What the guide said since the last time: the KPIs are there, with the number that they have to have, and nothing is wrong."""
    said = capsys.readouterr().out
    assert words["now"] in said and re.search(rf"^\| {re.escape(kpi)} \| {re.escape(value)} \| ", said, re.M) and "2 of 2 are the same" in said and "NO, something is wrong" not in said, said
    return said


def sent(there):
    """The pieces as they are in Fabric. It writes the names of a model without quotes when they do not need them, and an empty line at the end: that says nothing."""
    return {name: {path: content.strip().replace(b"'", b"") for path, content in there.items[name]["sent"].items()} for name in PIECES}


@pytest.mark.parametrize("lang, days", [("es", ("206", "207", "205")), ("en", ("206", "207", "205"))])
def test_from_the_first_guide_to_production(say, tmp_path, monkeypatch, capsys, lang, days):  # noqa: F811
    words = SHOP[lang]
    folder, there, tests = until_the_second_day(tmp_path, monkeypatch, lang=lang)
    say(folder, "save", "--message", "The usual one")
    usual, plan = sent(there), json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    capsys.readouterr()

    run(dress.main, monkeypatch, "draft", folder, "--focus", "shop")
    run(dress.main, monkeypatch, "apply", folder)
    said_now(capsys, words, words["average"], days[1])
    assert not build.Project(folder).out_of_date() and tests.totals() == [19004.1, 8932, 370]

    # a new load: what it brings is in the KPIs, worked out apart with the files that have arrived
    incremental.arrive(folder, None, None, 3)
    load(folder, monkeypatch=monkeypatch)
    said_now(capsys, words, words["average"], days[2])
    assert tests.totals() == [19092.1, 8976, 374]

    # its versions: the approach goes out with the version of before, and it comes back
    said = say(folder, "look")
    assert "3 pieces of 6 and the plan are different" in said and "what the report tells, with its KPIs" in said
    say(folder, "save", "--message", "In-store sales")
    chosen = sent(there)
    assert "back to version 1" in say(folder, "back", "--to", "1") and sent(there) == usual
    now = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    assert now["gold"] == plan["gold"] and not {"focus", "style"} & {*now}
    assert "back to version 2" in say(folder, "back", "--to", "2") and sent(there) == chosen and build.Project(folder).plan["focus"]["id"] == "shop"
    load(folder, "--full", monkeypatch=monkeypatch)
    said_now(capsys, words, words["average"], days[2])

    # Production: the same page, over its own data
    other, copy = there.also("p"), tmp_path / "cafe - p"
    definitions.write(copy / "plan.json", build.Project(folder).plan | {"workspace": "p", "copy_of": "../cafe"})
    production = Coffee(copy, other)

    def with_the_loads(project):
        incremental.apply(copy)
        for name, batches in state_of(folder)["batches"].items():
            for batch in batches[1:]:
                incremental.arrive(copy, name, batch["local"], None)
        incremental.load(project, False)
    deploy(folder, copy, more=with_the_loads)
    assert production.totals() == tests.totals()
    said_now(capsys, words, words["average"], days[2])
    each_one_with_its_ids(folder, copy, there, other)


@pytest.mark.parametrize("lang", ["es", "en"])
def test_a_total_that_somebody_does_not_see(tmp_path, monkeypatch, capsys, lang):
    """The report has KPIs, and not that total by its name. They are made of it, so they stop too, and the person has to know it before their yes."""
    words = SHOP[lang]
    folder, there, _ = until_the_second_day(tmp_path, monkeypatch, lang=lang)
    run(dress.main, monkeypatch, "draft", folder, "--focus", "shop")
    run(dress.main, monkeypatch, "apply", folder)
    capsys.readouterr()
    run(govern.main, monkeypatch, "draft", folder, "--role", words["role"], "--hide", words["hide"])
    broken = next(line for line in capsys.readouterr().out.splitlines() if words["breaks"] in line).partition(words["breaks"])[2]
    kpis = [kpi["name"] for kpi in focus.kpis(build.Project(folder).plan)]
    assert all(name in broken for name in kpis) and broken.count("?") >= 2 and not re.search("sin título|without a title|los totales de arriba|the totals at the top", broken), broken


def test_a_total_that_somebody_changed_in_gold(tmp_path, monkeypatch, capsys):
    """The numbers of the files are no good for it, nor for the KPIs that are made of it. It is said, and it is not called an error."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    run(dress.main, monkeypatch, "draft", folder, "--focus", "shop")
    run(dress.main, monkeypatch, "apply", folder)
    gold = there.items["cafe_3_gold.Notebook"]
    gold["text"] = gold["text"].replace("`unidades` * `precio`", "`unidades` * `precio` * 1.1").replace("unidades * precio", "unidades * precio * 1.1")
    capsys.readouterr()
    load(folder, "--full", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "was changed by hand" in said and "NO, something is wrong" not in said and "gold does not say the same as the files in Ventas" in said and "could not be worked out apart: Ventas, Venta media por día" in said, said
