"""The coffee, from the day when it loads only what is new to the one when Production goes on by itself: what the orders of those days do with the common code. The numbers are the ones of the
guide, and here nobody writes them for the notebooks: they come out of the files."""
import json
import uuid

import pytest

import build
import definitions
import incremental
from coffee import Coffee
from test_apply_run import load
from test_live_steps import do, with_live
from test_production import another_total, deploy, each_one_with_its_ids
from test_steps import new_project, state_of, step

FOOD, DRINKS, TAX = {"es": "Comida", "en": "Food"}, {"es": "Bebida", "en": "Drinks"}, {"es": "Ventas con IVA", "en": "Sales with tax"}


def until_the_second_day(tmp_path, monkeypatch, **more):
    """The project as it is when who sees what, its versions and Production begin."""
    folder, there = new_project(tmp_path, monkeypatch, **more)
    there.number, coffee = str(uuid.uuid4()), Coffee(folder, there)
    for name in build.STEPS:
        step(folder, name, monkeypatch=monkeypatch)
    assert coffee.totals() == [18751.9, 8806, 364]
    incremental.draft(folder, None, [])
    incremental.apply(folder)
    load(folder, monkeypatch=monkeypatch)
    assert coffee.totals() == [18751.9, 8806, 364]
    incremental.arrive(folder, None, None, True)
    load(folder, monkeypatch=monkeypatch)
    assert coffee.totals() == [19004.1, 8932, 370]
    return folder, there, coffee


@pytest.mark.parametrize("lang, to", [("es", "lakehouse"), ("en", "lakehouse"), ("es", "warehouse"), ("en", "sqldatabase")])
def test_from_tests_to_production(tmp_path, monkeypatch, capsys, lang, to):
    folder, there, tests = until_the_second_day(tmp_path, monkeypatch, lang=lang, to=to)
    sales, units, lines = tests.known()
    column = next(name for name in definitions.groups_of(build.Project(folder).plan) if name.startswith("categor"))
    assert [[tests.total(name, **{column: [value]}) for name in (sales, units, lines)] for value in (FOOD[lang], DRINKS[lang])] == [[10849.2, 3794, 185], [8154.9, 5138, 185]]
    other, copy = there.also("p"), tmp_path / "cafe - p"
    definitions.write(copy / "plan.json", build.Project(folder).plan | {"workspace": "p", "copy_of": "../cafe"})
    production = Coffee(copy, other)

    def with_the_loads(project):
        """What deploy does the first time in a project that loads only what is new: its notebooks, the files that have arrived in Tests, and one load."""
        incremental.apply(copy)
        for name, batches in state_of(folder)["batches"].items():
            for batch in batches[1:]:
                incremental.arrive(copy, name, batch["local"], None)
        incremental.load(project, False)
    deploy(folder, copy, more=with_the_loads)
    assert production.totals() == tests.totals() == [19004.1, 8932, 370]
    each_one_with_its_ids(folder, copy, there, other)

    another_total(folder, name=TAX[lang])
    for name in ("gold", "model", "report"):
        step(folder, name, monkeypatch=monkeypatch)
    assert tests.totals() == [19004.1, 8932, 370, 20904.51] and production.totals() == [19004.1, 8932, 370]
    other.orders.clear()
    deploy(folder, copy)
    assert other.said("import") == ["cafe_3_gold.Notebook", "cafe_model.SemanticModel", "cafe_report.Report"] and production.totals() == tests.totals()
    each_one_with_its_ids(folder, copy, there, other)

    there.orders.clear()
    incremental.arrive(copy, None, None, 3)
    load(copy, monkeypatch=monkeypatch)
    assert production.totals() == [19092.1, 8976, 374, 21001.31] and tests.totals() == [19004.1, 8932, 370, 20904.51] and not there.orders
    assert "NO, something is wrong" not in capsys.readouterr().out and not build.Project(copy).out_of_date()


def test_back_to_the_version_that_was_right(tmp_path, monkeypatch, capsys):
    """Somebody puts the tax in the sales, in Fabric itself, and loads everything. The notebook goes back, and the data only with another load of everything."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    project = build.Project(folder)
    version = {kind: project.in_fabric(kind)[1] for kind in ("bronze_notebook", "silver_notebook", "gold_notebook", "pipeline", "model", "report")}
    gold, right = there.items["cafe_3_gold.Notebook"], '["total_ventas", "(`unidades` * `precio`)"]'
    assert gold["text"].count(right) == 1
    gold["text"] = gold["text"].replace(right, '["total_ventas", "(`unidades` * `precio` * 1.10)"]')
    coffee.run(full=True)
    assert coffee.totals() == [20904.51, 8932, 370]
    assert [kind for kind, (now, _) in project.look_at(version).items() if project.changed_by_hand(kind, now)] == ["gold_notebook"]
    with incremental.one_at_a_time(project, "back"):
        project.begin()
        assert project.upload_as_is(version) == 1
    assert right in gold["text"] and coffee.totals() == [20904.51, 8932, 370]  # the data do not go back
    capsys.readouterr()
    load(folder, monkeypatch=monkeypatch)
    assert "nothing changed in silver: gold was not touched" in capsys.readouterr().out and coffee.totals() == [20904.51, 8932, 370]  # nothing has arrived, so gold stays
    load(folder, "--full", monkeypatch=monkeypatch)
    assert coffee.totals() == [19004.1, 8932, 370] and "NO, something is wrong" not in capsys.readouterr().out


def test_a_project_with_live_data(tmp_path, monkeypatch):
    """The sales of today have their own notebook and their own numbers. Here the coffee comes when gold is already made."""
    folder, there = with_live(tmp_path, monkeypatch, "files", "apply")
    coffee = Coffee(folder, there)
    for name in build.STEPS[3:]:
        step(folder, name, monkeypatch=monkeypatch)
    before = coffee.totals()
    do(folder, "send", "--example", monkeypatch=monkeypatch)
    do(folder, "run", monkeypatch=monkeypatch)
    assert coffee.totals() == before == [18751.9, 8806, 364]


def test_the_numbers_are_the_ones_of_the_files(tmp_path, monkeypatch, capsys):
    """If it were not so, the tests that use this coffee would prove nothing: a file that is not there any more is seen, and a model does not know a total that it was not uploaded with."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    another_total(folder)
    step(folder, "gold", monkeypatch=monkeypatch)
    assert coffee.totals() == [19004.1, 8932, 370] and "Ventas con IVA" not in coffee.known()
    step(folder, "model", monkeypatch=monkeypatch)
    assert coffee.total("Ventas con IVA") == 20904.51
    incremental.arrive(folder, None, None, 3)
    path = next(path for path in there.files if "landing/new" in path and state_of(folder)["batches"]["ventas"][-1]["file"] in path)
    del there.files[path]
    load(folder, monkeypatch=monkeypatch)
    assert coffee.totals() == [19004.1, 8932, 370, 20904.51] and json.loads((folder / "state.json").read_text(encoding="utf-8"))["batches"]["ventas"][-1]["loaded"] is False
