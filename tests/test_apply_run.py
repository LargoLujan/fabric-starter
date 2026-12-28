"""Apply and run from the beginning to the end, with a Fabric that lives in memory: what each one does, and what the next one does if it is cut."""
import json
import os
import pathlib
import re
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills/new-project/scripts"))
import build
import care
import definitions
import fabric
import incremental
from fake_fabric import FakeFabric
from test_incremental import DAY_2, DESTINATIONS, example
from test_steps import Cut, every_cut, step

PIECES = ("bronze_notebook", "silver_notebook", "gold_notebook", "pipeline")


def leaves(plan):
    """What the notebooks that load only what is new count in the first load of the example, layer by layer: what FakeFabric has to leave."""
    sums = {definitions.measure_column(plan, measure): value for measure, value in zip(plan["gold"]["measures"], (18751.9, 8806, 364))}
    bronze = {"new": "files", "files_not_loaded": [], "files_already_in_bronze": [], "rows_before": 0}
    silver = {"first": True, "mode": "overwrite", "rows_before": 0, "empty_removed": 0, "gone": 0, "same_key_other_values_in_one_batch": 0, "values_not_readable": {}, "updated": 0, "deleted": 0}
    sales, products = plan["tables"]  # ventas and productos, or their names in English
    return {
        "bronze": {sales: bronze | {"mode": "append", "files": [f"{sales}.csv"], "rows_added": 371, "rows_after": 371}, products: bronze | {"mode": "overwrite", "files": [f"{products}.csv"], "rows_added": 4, "rows_after": 4}},
        "silver": {sales: silver | {"rows_read": 371, "repeated_removed": 7, "rows_after": 364, "inserted": 364}, products: silver | {"rows_read": 4, "repeated_removed": 0, "rows_after": 4, "inserted": 4}},
        "gold": {"why_everything": "the first load", "rows_saved": 364, "rows_added_by_the_joins": 0, "totals_in_silver": sums, "totals_in_gold": sums}}


def built(tmp_path, monkeypatch, pipeline=True):
    """The example, as the first guide leaves it, and its Fabric."""
    plan, there = example(tmp_path, monkeypatch) | {"needs": {"change": "fix"}}, FakeFabric(monkeypatch)
    definitions.write(tmp_path / "cafe" / "plan.json", plan)
    project, kinds = build.Project(tmp_path / "cafe"), [kind for kind in PIECES if pipeline or kind != "pipeline"]
    project.state |= {"done": [step for step in build.STEPS if pipeline or step != "pipeline"], "workspace": "w", "workspace_id": "W", "names": plan["names"], "layers": plan["layers"], "goes_to": plan["destination"], "in_fabric": {},
                      "sources": {name: {"file": f"{name}.csv", "delimiter": ";", "encoding": "utf-8"} for name in plan["tables"]}, "tables": ["gold.ventas_resumen"]}
    for kind in ("lakehouse", "model", *kinds):
        project.state["items"][kind] = there.make(f"{plan['names'][kind]}.{build.KINDS[kind]}")
    project.publish_all({kind: lambda target, kind=kind: definitions.write(target / ("pipeline-content.json" if kind == "pipeline" else "notebook-content.py"), {"of": kind} if kind == "pipeline" else f"# {kind}") for kind in kinds})
    project.save()
    there.orders.clear()
    there.leaves, there.model = leaves(plan), {"[m0]": 18751.9, "[m1]": 8806, "[m2]": 364}
    return tmp_path / "cafe", there


def load(folder, *more, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["load.py", "run", str(folder), *more])
    incremental.main()


def other_choices(folder):
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    plan["incremental"]["gold"] = "merge"
    definitions.write(folder / "plan.json", plan)


def both_status(folder, capsys):
    """What the two guides say of how the project is: the one that built it, and the one that loads only what is new."""
    said = []
    for status in (lambda: build.status(build.Project(folder)), lambda: incremental.status(folder)):
        status()
        said.append(capsys.readouterr().out)
    assert "\nnext step: with the new-data guide (/fabric-starter:new-data): the " in said[0] and "\nNEXT: the " in said[1]
    return said


def state_of(folder):
    return json.loads((folder / "state.json").read_text(encoding="utf-8"))


def test_apply_writes_and_run_loads(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    said = capsys.readouterr().out
    assert sorted(there.said("import")) == sorted(f"cafe_{name}" for name in ("1_bronze.Notebook", "2_silver.Notebook", "3_gold.Notebook", "pipeline.DataPipeline")) and not there.said("job")
    assert "4 of 4" in said and "Nothing has been loaded with them yet" in said and "next step: run. It makes the first load, which is complete: it is the starting point" in said
    assert state_of(folder)["first_load"] == {"full": False, "started": False}
    incremental.status(folder)
    said = capsys.readouterr().out
    assert "NEXT: the first load is missing" in said and "it makes the first load, which is complete" in said

    load(folder, monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert there.said("job") == ["cafe_pipeline.DataPipeline"] and "-P" not in there.orders[-1]
    for piece in ("This first load is complete: it is the starting point.", "  Silver: done, 1 min 1 s", "ventas: first load, complete: 371 rows read from bronze - 7 repeated", "MODEL (what the report shows)", "open it: https://"):
        assert piece in said, piece
    assert "Match: yes" in said and "Match: NO" not in said and "the files, worked out here without Fabric" in said
    assert not {"first_load", "loading", "applying"} & set(state_of(folder)) and not (folder / "loading.lock").exists()
    incremental.status(folder)
    assert "first load is missing" not in capsys.readouterr().out

    load(folder, monkeypatch=monkeypatch)
    assert "This first load" not in capsys.readouterr().out  # the next ones are not the first


def test_a_load_speaks_before_it_asks_fabric(tmp_path, monkeypatch, capsys):
    """The first answers can take more than a minute: without a line before them, it looks as if it had stopped."""
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    capsys.readouterr()
    said = []
    monkeypatch.setattr(incremental, "busy", lambda project: said.append(capsys.readouterr().out))
    load(folder, monkeypatch=monkeypatch)
    assert said[0].startswith("Looking at what is running in Fabric now. ") and len(said[0].splitlines()) == 1


def test_apply_again(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    there.orders.clear()
    incremental.apply(folder)  # before any load, the first one is still the first, and nothing is uploaded again
    assert not there.said("import") and "next step: run. It makes the first load" in capsys.readouterr().out and state_of(folder)["first_load"] == {"full": False, "started": False}
    load(folder, monkeypatch=monkeypatch)
    incremental.apply(folder)  # with the same choices there is nothing to write, and nothing to load again
    said = capsys.readouterr().out
    assert not there.said("import") and "The notebooks were already like this" in said and "To load everything again: run --full" in said and "first_load" not in state_of(folder)


def test_apply_with_other_choices_after_a_load_brings_everything_again(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    load(folder, monkeypatch=monkeypatch)
    other_choices(folder)
    there.orders.clear()
    incremental.apply(folder)
    assert there.said("import") == ["cafe_3_gold.Notebook"] and "It loads everything again, because the notebooks have changed" in capsys.readouterr().out
    assert state_of(folder)["first_load"] == {"full": True, "started": False}
    incremental.status(folder)
    assert "NEXT: a full load is missing. The notebooks have changed, and nothing has been loaded with them yet. Do run: it loads everything again" in capsys.readouterr().out  # it is not the first one
    load(folder, monkeypatch=monkeypatch)
    assert ("job", "cafe_pipeline.DataPipeline", "-P", "full:bool=true") in there.orders
    assert "it is the new starting point" in capsys.readouterr().out and "first_load" not in state_of(folder)


def test_a_new_total_that_goes_with_apply_is_not_asked_for_again(tmp_path, monkeypatch, capsys):
    """Gold has it after the first load, and not before. The model and the report do not, and status names them."""
    folder, there = built(tmp_path, monkeypatch)
    plan, state = json.loads((folder / "plan.json").read_text(encoding="utf-8")), state_of(folder)
    definitions.write(folder / "state.json", state | {"made": {step: build.made_of(plan, step) for step in ("silver", "gold", "model", "report")}})
    plan["gold"]["measures"][0]["name"] = "Ventas netas"
    definitions.write(folder / "plan.json", plan)
    there.leaves["gold"]["totals_in_gold"] = there.leaves["gold"]["totals_in_silver"] = {definitions.measure_column(plan, measure): value for measure, value in zip(plan["gold"]["measures"], (18751.9, 8806, 364))}
    incremental.apply(folder)
    for name in ("model", "report"):  # they would be written with a total that the table does not have
        with pytest.raises(SystemExit, match="goes first: the first load is missing.*Do run.*Nothing was changed"):
            build.step(build.Project(folder), name)
    load(folder, monkeypatch=monkeypatch)
    capsys.readouterr()
    build.status(build.Project(folder))
    assert "\nnext step: model, again: it was done before the last change" in capsys.readouterr().out


def test_an_apply_cut_after_its_last_piece_still_needs_its_load(tmp_path, monkeypatch):
    """Everything is written, but nobody wrote down that a load is missing: the next apply finds nothing to write, and it is missing all the same."""
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    load(folder, monkeypatch=monkeypatch)
    other_choices(folder)
    monkeypatch.setattr(incremental, "publish", lambda *given, publish=incremental.publish: publish(*given) and sys.exit("cut"))
    with pytest.raises(SystemExit, match="cut"):
        incremental.apply(folder)
    monkeypatch.undo()
    FakeFabric(monkeypatch).__dict__.update(there.__dict__)
    there.orders.clear()
    incremental.apply(folder)
    assert not there.said("import") and state_of(folder)["first_load"]["full"] and "applying" not in state_of(folder)


def test_the_gold_of_the_first_guide_does_not_look_for_a_history_that_is_only_in_the_plan(tmp_path, monkeypatch):
    folder, _ = built(tmp_path, monkeypatch)
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    plan["incremental"]["tables"]["productos"]["silver"] = "history"  # new-data showed its plan, and nobody said yes
    definitions.write(folder / "plan.json", plan)
    written, sums = [], {definitions.measure_column(plan, measure): 1 for measure in plan["gold"]["measures"]}
    facts = {"rows_read": 364, "rows_saved": 364, "without_match": {}, "rows_added_by_the_joins": 0, "totals_in_silver": sums, "totals_in_gold": sums}
    monkeypatch.setattr(build.Project, "notebook", lambda project, layer, content: written.append(content) or facts)
    build.gold(build.Project(folder))
    assert "spark.read" in written[0] and "_valid_from" not in written[0] and "_current" not in written[0]


def test_after_a_load_that_failed_apply_brings_everything(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    there.story = ["Failed"]
    with pytest.raises(SystemExit, match="cafe_pipeline did not finish well"):
        load(folder, monkeypatch=monkeypatch)
    state = state_of(folder)
    assert "loading" not in state and state["first_load"] == {"full": False, "started": True}  # part of it can be written
    capsys.readouterr()
    said = both_status(folder, capsys)
    assert all("the first load did not finish, and the tables can be half done. Do run: it goes on with what is missing, and then the first load is complete" in one and "not done yet: Solo lo nuevo" in one for one in said)
    there.story = ["Completed"]
    load(folder, monkeypatch=monkeypatch)  # without another apply, it goes on with the tables that the one that failed did not write
    said = capsys.readouterr().out
    assert "The first load did not finish. This one goes on with what is missing" in said and "This first load is complete" not in said and not any("full:bool=true" in order for order in there.orders)
    there.story = ["Failed"]
    other_choices(folder)
    incremental.apply(folder)
    with pytest.raises(SystemExit):
        load(folder, monkeypatch=monkeypatch)
    capsys.readouterr()
    assert all("the first load did not finish, and the tables can be half done. Do run: it loads everything again" in one for one in both_status(folder, capsys))
    incremental.apply(folder)  # nothing to write, but what is missing is still missing
    assert state_of(folder)["first_load"] == {"full": True, "started": False}


def test_an_apply_cut_in_the_middle(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch)
    there.failing = {"cafe_3_gold.Notebook": "[SomethingWrong] the network went away"}
    with pytest.raises(SystemExit, match=r"could not write cafe_3_gold: (.|\n)*the network went away(.|\n)*The other pieces are written"):
        incremental.apply(folder)
    assert not (folder / "loading.lock").exists()
    with pytest.raises(SystemExit, match="the last apply was cut before it ended"):
        load(folder, monkeypatch=monkeypatch)
    capsys.readouterr()
    for said in both_status(folder, capsys):
        assert "the last apply was cut before it ended: some pieces are written and others are not. Run apply again" in said and "After it, run makes the first load" in said and "not done yet: Solo lo nuevo" in said
    there.orders.clear()
    incremental.apply(folder)
    said = capsys.readouterr().out
    assert there.said("import") == ["cafe_3_gold.Notebook"] and said.count("already as it has to be") == 3 and "3_gold, written" in said
    assert "applying" not in state_of(folder)


def test_a_change_made_in_fabric_stops_apply(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch)
    there.items["cafe_2_silver.Notebook"]["text"] = "# changed by hand"
    with pytest.raises(SystemExit, match="these pieces were changed by hand.*2_silver"):
        incremental.apply(folder)
    assert not there.said("import") and "was changed in Fabric itself" in capsys.readouterr().out
    assert (folder / "fabric/cafe_2_silver.Notebook/notebook-content.py").read_text(encoding="utf-8") == "# changed by hand"


def test_apply_does_not_change_the_notebooks_in_the_middle_of_a_load(tmp_path, monkeypatch):
    folder, there = built(tmp_path, monkeypatch)
    there.running("cafe_pipeline.DataPipeline")
    with pytest.raises(SystemExit, match="cafe_pipeline is running now in Fabric.*Nothing was changed"):
        incremental.apply(folder)
    assert not there.said("import") and "applying" not in state_of(folder)


def test_a_new_piece_goes_alone_and_first(tmp_path, monkeypatch):
    """The silver notebook was deleted in Fabric: the pipeline has to have the id of the new one, not of the old one."""
    folder, there = built(tmp_path, monkeypatch)
    there.items.pop("cafe_2_silver.Notebook")
    incremental.apply(folder)
    state = state_of(folder)
    assert there.said("import")[0] == "cafe_2_silver.Notebook" and state["items"]["silver_notebook"] == there.items["cafe_2_silver.Notebook"]["id"]
    assert state["items"]["silver_notebook"] in there.items["cafe_pipeline.DataPipeline"]["text"] and "creating" not in state


def test_a_load_longer_than_a_command_goes_on_with_the_next_one(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    there.story = ["InProgress"]
    monkeypatch.setattr(fabric, "PATIENCE", 0)
    with pytest.raises(SystemExit) as ending:
        load(folder, monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert ending.value.code == 0 and "NOT FINISHED YET, and nothing is wrong" in said and "NEXT: do the same again" in said
    assert state_of(folder)["loading"]["kind"] == "pipeline" and not (folder / "loading.lock").exists()
    incremental.status(folder)
    assert "its numbers have not been seen yet" in capsys.readouterr().out

    monkeypatch.setattr(fabric, "PATIENCE", 510)
    there.story, there.orders = ["InProgress", "Completed"], []
    load(folder, monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "goes on in Fabric. This command waits for it, without starting another one" in said and not there.said("job")
    assert "ventas: first load, complete" in said and not {"loading", "first_load"} & set(state_of(folder))


def test_a_load_that_ended_while_nobody_waited_shows_its_numbers(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    there.story = ["InProgress"]
    monkeypatch.setattr(fabric, "PATIENCE", 0)
    with pytest.raises(SystemExit):
        load(folder, monkeypatch=monkeypatch)
    there.runs[state_of(folder)["items"]["pipeline"]][0]["status"] = "Completed"
    there.checks = {f"{layer}.json": json.dumps(facts) for layer, facts in there.leaves.items()}
    monkeypatch.setattr(fabric, "PATIENCE", 510)
    there.story, there.orders = ["Completed"], []
    capsys.readouterr()
    load(folder, monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "The load that started at " in said and "ended in Fabric when no command was waiting for it" in said and not there.said("job") and "ventas: first load, complete" in said and not {"loading", "first_load"} & set(state_of(folder))


def left_in_fabric(folder, there, monkeypatch, capsys, status="Completed", ago=0, story="Completed"):
    """A load that a command started, and that ended there when nobody was waiting. ago: seconds since it started."""
    there.story = ["InProgress"]
    monkeypatch.setattr(fabric, "PATIENCE", 0)
    with pytest.raises(SystemExit):
        load(folder, monkeypatch=monkeypatch)
    state = state_of(folder)
    state["loading"]["started"] -= ago
    definitions.write(folder / "state.json", state)
    there.runs[state["items"]["pipeline"]][0]["status"] = status
    there.checks = {f"{layer}.json": json.dumps(facts) for layer, facts in there.leaves.items()}
    monkeypatch.setattr(fabric, "PATIENCE", 510)
    there.story, there.orders = [story], []
    capsys.readouterr()


@pytest.mark.parametrize("why", ["a file arrived later", "an hour has passed", "it asks for more"])
def test_a_load_that_ended_and_is_not_the_one_asked_for_now(tmp_path, monkeypatch, capsys, why):
    """Its numbers do not have what came later: the command loads, and does not only show them."""
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    left_in_fabric(folder, there, monkeypatch, capsys, ago=3700 if why == "an hour has passed" else 10)
    definitions.write(folder / "state.json", state_of(folder) | {"old": ["silver", "gold"]})  # bronze was repeated before that load
    if why == "a file arrived later":
        incremental.arrive(folder, None, None, True)
    load(folder, *(["--full"] if why == "it asks for more" else []), monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert there.said("job") == ["cafe_pipeline.DataPipeline"] and "when no command was waiting" not in said and "did not finish" not in said  # the first load is done
    assert (("-P", "full:bool=true") in [order[2:] for order in there.orders]) == (why == "it asks for more") and not {"loading", "first_load", "old"} & set(state_of(folder))


def test_a_file_that_arrives_while_a_load_goes_on(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    left_in_fabric(folder, there, monkeypatch, capsys, status="InProgress", ago=86400)
    incremental.arrive(folder, None, None, True)
    name = state_of(folder)["batches"]["ventas"][-1]["file"]
    capsys.readouterr()
    load(folder, monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert re.search(r"The load that started at \d\d:\d\d on \d{4}-\d\d-\d\d goes on in Fabric", said) and not there.said("job")
    assert f"NOTE: {name} arrived after that load started, and it did not take it. Do run, once more." in said


def arrived(folder, there):
    """The files that the next load takes. None of them was there at any moment with less than what it has."""
    batches = [batch for batch in state_of(folder)["batches"]["ventas"] if not batch["loaded"]]
    waiting = {path: content for path, content in there.files.items() if path.startswith("landing/new/ventas__")}
    assert waiting == {f"landing/new/{batch['file']}": pathlib.Path(batch["local"]).read_bytes() for batch in batches} == there.read and all(waiting.values())
    assert not [batch for batch in batches if {"left", "hidden"} & set(batch)]
    return len(batches)


@pytest.mark.parametrize("how", ["before", "after", "late", "halfway"])
def test_an_arrive_that_was_cut(tmp_path, monkeypatch, capsys, how):
    """The same one again ends the work, and a load that looks at any moment finds the file whole or does not find it."""
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    finished = 0
    for said, where in every_cut(folder, there, how, lambda: incremental.arrive(folder, None, None, True), monkeypatch, capsys):
        assert arrived(folder, there) == 1 and "with 7 rows, to Files/landing/new of" in said and "It was not uploaded again" not in said, where
        finished += "was not uploaded whole. This finishes it.\n" in said
    assert finished


def test_what_comes_after_an_arrive_that_was_cut(tmp_path, monkeypatch, capsys):
    """A load does not take it, and says so. Another file finishes it first."""
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    monkeypatch.setattr(incremental, "alive", lambda process: False)
    capsys.readouterr()

    def cut(*words):
        if words[0] == "cp" and "/landing/new/" in words[2]:
            there.put(words[2].partition("/Files/")[2], b"")
            raise Cut
        return there.run_now(*words)
    monkeypatch.setattr(fabric, "run_now", cut)
    with pytest.raises(Cut):
        incremental.arrive(folder, None, None, True)
    monkeypatch.setattr(fabric, "run_now", there.run_now)
    half, day_2 = state_of(folder)["batches"]["ventas"][-1], str(build.EXAMPLE / "es" / DAY_2["es"])
    incremental.status(folder)
    said = capsys.readouterr().out
    assert f"{half['file']} (not uploaded whole)" in said and f"WARNING: {half['from']} was not uploaded whole" in said and not there.read
    load(folder, monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert f"NOTE: {half['from']} was not uploaded whole, because that arrive was cut. Do an arrive again, of that file or of another one: it finishes it first." in said and "arrived after that load started" not in said
    other = tmp_path / "otro.csv"
    other.write_text(pathlib.Path(day_2).read_text(encoding="utf-8").splitlines()[0] + "\n372;02/12/2026;1;10;1,5\n", encoding="utf-8")
    incremental.arrive(folder, "ventas", str(other), False)
    said = capsys.readouterr().out
    assert f"The last time, {half['from']} was not uploaded whole. This finishes it, and then uploads {other}." in said and arrived(folder, there) == 2


def test_a_load_that_is_not_in_fabric_any_more(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    project = build.Project(folder)
    project.state["loading"] = {"kind": "pipeline", "id": "gone", "full": False, "then": [], "started": 0}
    project.save()
    load(folder, monkeypatch=monkeypatch)
    assert there.said("job") == ["cafe_pipeline.DataPipeline"] and "loading" not in state_of(folder)


def test_the_pipeline_is_made_and_not_only_said(tmp_path, monkeypatch, capsys):
    """A load of the notebooks alone was left in the middle: its numbers go first, and then the pipeline."""
    folder, there = built(tmp_path, monkeypatch, pipeline=False)
    incremental.apply(folder)
    there.story = ["Completed", "InProgress"]
    monkeypatch.setattr(fabric, "PATIENCE", 0)
    with pytest.raises(SystemExit):
        load(folder, monkeypatch=monkeypatch)
    monkeypatch.setattr(fabric, "PATIENCE", 510)
    there.story = ["Completed"]
    with pytest.raises(SystemExit, match="The pipeline was not made. Do first run, with the new-data guide"):
        step(folder, "pipeline", monkeypatch=monkeypatch)
    assert "pipeline" not in state_of(folder)["done"] and "loading" in state_of(folder)
    load(folder, monkeypatch=monkeypatch)
    step(folder, "pipeline", monkeypatch=monkeypatch)
    assert there.said("job")[-1] == "cafe_pipeline.DataPipeline" and there.items["cafe_pipeline.DataPipeline"]["id"] == state_of(folder)["items"]["pipeline"] and state_of(folder)["done"] == build.STEPS


@pytest.mark.parametrize("how", ["before", "after", "late"])
def test_the_step_of_the_pipeline_that_was_cut(tmp_path, monkeypatch, capsys, how):
    folder, there = built(tmp_path, monkeypatch, pipeline=False)
    incremental.apply(folder)
    load(folder, monkeypatch=monkeypatch)
    there.runs.clear()
    for said, where in every_cut(folder, there, how, lambda: step(folder, "pipeline", monkeypatch=monkeypatch), monkeypatch, capsys):
        state = state_of(folder)
        assert state["done"] == build.STEPS and there.items["cafe_pipeline.DataPipeline"]["id"] == state["items"]["pipeline"] and "loading" not in state and "NO, something is wrong" not in said, where
        runs, alone = (there.runs.get(there.items[f"cafe_{name}"]["id"], []) for name in ("pipeline.DataPipeline", "1_bronze.Notebook"))
        assert 1 <= len(runs) <= 2 and {run["status"] for run in runs} == {"Completed"} and not alone, where  # two, only if the first one had ended, with its numbers, and it was cut after that


def test_without_a_pipeline_each_notebook_goes_after_the_other(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, pipeline=False)
    incremental.apply(folder)
    there.story = ["Completed", "InProgress"]
    monkeypatch.setattr(fabric, "PATIENCE", 0)
    with pytest.raises(SystemExit):  # bronze ends, and silver goes on
        load(folder, monkeypatch=monkeypatch)
    assert there.said("job") == ["cafe_1_bronze.Notebook", "cafe_2_silver.Notebook"] and state_of(folder)["loading"]["then"] == ["gold"]
    monkeypatch.setattr(fabric, "PATIENCE", 510)
    there.story, there.orders = ["Completed"], []
    load(folder, monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert there.said("job") == ["cafe_3_gold.Notebook"] and "ventas: first load, complete" in said


def test_another_load_is_said_in_words(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch)
    (folder / "loading.lock").write_text(f"{os.getpid()} apply\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="another apply of this project started at .* Nothing was done"):
        incremental.apply(folder)
    assert (folder / "loading.lock").exists()


@pytest.mark.parametrize("command", ["load apply", "load arrive --example", "load run", "care apply", "care run", "care schedule --what load --every day --at 02:00", "care unschedule --what load"])
def test_two_windows_do_not_write_at_the_same_time(tmp_path, monkeypatch, command):
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    project = build.Project(folder)
    project.plan["care"] = project.state["care"] = care.propose(project, 7, False)
    project.state["items"]["care_notebook"] = there.make(f"{project.plan['care']['notebook']}.Notebook")
    definitions.write(folder / "plan.json", project.plan)
    project.save()
    (folder / "loading.lock").write_text(f"{os.getpid()} apply\n", encoding="utf-8")
    before, there.orders = (folder / "state.json").read_bytes(), []
    guide, order, *more = command.split()
    monkeypatch.setattr(sys, "argv", [f"{guide}.py", order, str(folder), *more])
    with pytest.raises(SystemExit, match="another apply of this project started at .* Nothing was done"):
        (incremental if guide == "load" else care).main()
    assert (folder / "loading.lock").exists() and (folder / "state.json").read_bytes() == before and not there.orders


def test_what_another_window_wrote_before_the_lock_is_not_lost(tmp_path, monkeypatch):
    folder, there = built(tmp_path, monkeypatch)
    project, other = build.Project(folder), build.Project(folder)
    state, other.state["schedules"] = project.state, {"pipeline": "S"}
    other.save()
    with incremental.one_at_a_time(project, "apply"):
        project.save()
    assert state is project.state and state_of(folder)["schedules"] == {"pipeline": "S"}


def test_the_model_is_asked_only_if_there_is_time(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    there.model = {"[m0]": 1, "[m1]": 1, "[m2]": 1}
    load(folder, monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert said.count("it does not have the new totals yet") == 3 and "WARNING: the model did not show the new totals yet" in said
    monkeypatch.setattr(fabric, "PATIENCE", 30)
    load(folder, monkeypatch=monkeypatch)
    assert "there was no time to wait for the model" in capsys.readouterr().out


def test_an_apply_that_was_cut_is_not_a_load_that_was_cut(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    for what, said in (("apply", False), ("load", True)):
        monkeypatch.setattr(incremental, "alive", lambda process: False)
        (folder / "loading.lock").write_text(f"1 {what}\n", encoding="utf-8")
        load(folder, monkeypatch=monkeypatch)
        assert ("The last load was cut on this computer" in capsys.readouterr().out) == said


def test_the_wait_says_it_when_fabric_does_not_answer(monkeypatch):
    there, now = FakeFabric(monkeypatch), fabric.time.time()
    monkeypatch.setattr(fabric.time, "time", lambda: now + there.clock)
    monkeypatch.setattr(fabric, "api", lambda *_: fabric.stop("fab does not find the network"))
    with pytest.raises(SystemExit, match=r"STOPPED: Fabric has not answered for more than a minute(.|\n)*goes on there.\nfab does not find the network\nlater"):
        fabric.wait_for("workspaces/W/items/I", "R", 0, "later")
    assert there.clock == 70


@pytest.mark.parametrize("moment", ["job", "wait", "numbers"])
def test_a_load_that_loses_the_network(tmp_path, monkeypatch, capsys, moment):
    """Wherever it goes away, status says what is missing, and the same command again ends the load that was started."""
    folder, there = built(tmp_path, monkeypatch)
    incremental.apply(folder)
    fabric_answers, now = there.run_now, fabric.time.time()
    monkeypatch.setattr(fabric.time, "time", lambda: now + there.clock)

    def cut(*words):
        started = bool(there.said("job"))
        if moment == "job" and words[0] == "job" or moment == "wait" and started or moment == "numbers" and started and words[0] == "cp":
            return 1, "[UnexpectedError] HTTPSConnectionPool(host='login.microsoftonline.com', port=443): Read timed out."
        return fabric_answers(*words)
    monkeypatch.setattr(fabric, "run_now", cut)
    with pytest.raises(SystemExit, match="there is no connection with Fabric: login.microsoftonline.com does not answer"):
        load(folder, monkeypatch=monkeypatch)
    monkeypatch.setattr(fabric, "run_now", fabric_answers)
    capsys.readouterr()
    for said in both_status(folder, capsys):
        assert ("the first load did not finish" if moment == "job" else "the first load started at") in said and "Do run" in said
    load(folder, monkeypatch=monkeypatch)
    assert len(there.said("job")) == 1 and "ventas: first load, complete" in capsys.readouterr().out and "first_load" not in state_of(folder)
    build.status(build.Project(folder))
    assert "done: Solo lo nuevo" in capsys.readouterr().out


def test_an_apply_without_a_network_says_it_once(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch)
    away = "[UnexpectedError] HTTPSConnectionPool(host='login.microsoftonline.com', port=443): Read timed out."
    there.failing = {name: away for name in ("cafe_2_silver.Notebook", "cafe_3_gold.Notebook")}
    with pytest.raises(SystemExit) as cut:
        incremental.apply(folder)
    assert str(cut.value).count("there is no connection with Fabric") == 1 and "cafe_2_silver" in str(cut.value) and "cafe_3_gold" in str(cut.value) and "The other pieces are written. Do this step again" in str(cut.value)
    there.orders.clear()
    incremental.apply(folder)
    assert sorted(there.said("import")) == ["cafe_2_silver.Notebook", "cafe_3_gold.Notebook"]


def test_what_the_wait_says(tmp_path, monkeypatch, capsys):
    there = FakeFabric(monkeypatch)
    number = there.running(there.make("cafe_pipeline.DataPipeline") and "cafe_pipeline.DataPipeline", "NotStarted")
    there.story, item = ["NotStarted"] * 7 + ["InProgress"] * 8 + ["Failed"], f"workspaces/W/items/{there.items['cafe_pipeline.DataPipeline']['id']}"
    now = fabric.time.time()
    monkeypatch.setattr(fabric.time, "time", lambda: now + there.clock)
    steps = [[]] * 7 + [["Bronze: done, 40 s"]] + [["Bronze: done, 40 s", "Silver: done, 50 s"]] * 20
    assert fabric.wait_for(item, number, now, "later", lambda: steps.pop(0))["status"] == "Failed"
    said = capsys.readouterr().out.splitlines()
    assert said == ["  waiting for Fabric to start it: 1 min 0 s", "  Bronze: done, 40 s", "  Silver: done, 50 s", "  it goes on: 2 min 20 s"]


def test_a_temporary_notebook_can_be_waited_for_again(tmp_path, monkeypatch, capsys):
    there = FakeFabric(monkeypatch)
    monkeypatch.setattr(fabric, "api", lambda audience, path, *_: {"properties": {"exitValue": '{"files": 3}'}} if "/jobs/execute/" in path else there.api(audience, path))
    there.story = ["InProgress"]
    monkeypatch.setattr(fabric, "PATIENCE", 0)
    with pytest.raises(SystemExit) as ending:
        fabric.run_once("w", "print(1)")
    assert ending.value.code == 0 and "NEXT: do the same again now" in capsys.readouterr().out and len(there.items) == 1 and len(list((tmp_path / "open").iterdir())) == 1
    with pytest.raises(SystemExit):  # another question starts another notebook
        fabric.run_once("w", "print(2)")
    assert len(there.items) == 2

    monkeypatch.setattr(fabric, "PATIENCE", 510)
    there.story, there.orders = ["InProgress"], []
    assert not fabric.left_running("w", fabric.hashlib.sha256(b"print(1)").hexdigest())  # another window still waits for it, and will delete it
    monkeypatch.setattr(fabric, "alive", lambda process: False)
    there.story = ["InProgress", "Completed"]
    assert fabric.run_once("w", "print(1)") == {"files": 3} and not there.said("import") and "goes on in Fabric. This command waits for it" in capsys.readouterr().out
    assert len(there.items) == 1 and len(list((tmp_path / "open").iterdir())) == 1  # this one was deleted, and the other one goes on

    there.story = ["Failed"]
    with pytest.raises(SystemExit, match="did not finish"):
        fabric.run_once("w", "print(3)")
    assert len(there.items) == 1  # one that fails is deleted too

    there.runs[there.items[next(iter(there.items))]["id"]][0]["status"], there.story, there.orders = "Completed", ["Completed"], []
    assert fabric.run_once("w", "print(2)", old=1200) == {"files": 3} and not there.said("import") and not there.items  # it ended when nobody was waiting, a moment ago
    assert "ended in Fabric when no command was waiting for it. This is its answer." in capsys.readouterr().out


def test_the_care_of_the_tables_goes_on_with_the_next_command(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch)
    project = build.Project(folder)
    project.plan["care"] = care.propose(project, 7, False)
    definitions.write(folder / "plan.json", project.plan)
    facts = {"files": 2, "small": 2, "bytes": 1000, "disk_files": 2, "disk_bytes": 1000, "vorder": 0, "marked": 0, "optimize": None, "vacuum": None}
    there.leaves = {"care": {name: {"before": facts, "after": facts, "rows_before": 4, "rows_after": 4, "did": ["vacuum"], "deleted": 0} for name in project.plan["care"]["tables"]}}
    there.story = ["InProgress"]
    monkeypatch.setattr(fabric, "PATIENCE", 0)
    with pytest.raises(SystemExit) as ending:
        care.apply(folder)
    assert ending.value.code == 0 and "NEXT: do run. It waits for this same care" in capsys.readouterr().out and state_of(folder)["caring"]
    monkeypatch.setattr(fabric, "PATIENCE", 510)
    there.story, there.orders = ["Completed"], []
    care.apply(folder)  # the same command again: the notebook is not written again in the middle of its run
    said = capsys.readouterr().out
    assert not there.said("import") and not there.said("job") and "WHAT CHANGED" in said and "caring" not in state_of(folder)


def test_files_of_a_good_size(tmp_path, monkeypatch):
    """The rows of a load come in many parts: without this line, a table of 364 rows ended up in 171 files."""
    line = 'spark.conf.set("spark.databricks.delta.optimizeWrite.enabled", "true")'
    plan = example(tmp_path, monkeypatch)
    project = build.Project(tmp_path / "cafe")
    project.plan, project.state["done"], project.state["destination"] = plan, ["pipeline"], DESTINATIONS["lakehouse"]
    project.state["sources"] = {name: {"file": f"{name}.csv", "delimiter": ";", "encoding": "utf-8"} for name in plan["tables"]}
    for kind, writer in incremental.writers(project).items():
        target = tmp_path / kind
        if kind != "pipeline":
            writer(target)
            content = (target / "notebook-content.py").read_text(encoding="utf-8")
            assert content.index(line) < content.index(".write") if ".write" in content else line in content, kind
    assert line not in incremental.changes.gold_notebook(plan, DESTINATIONS["warehouse"])  # a warehouse looks after its own files
