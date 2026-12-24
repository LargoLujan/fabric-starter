"""The steps of the first guide, with a Fabric that lives in memory: what each one says and does, and what the same command does if the one before was cut."""
import contextlib
import copy
import itertools
import json
import pathlib
import re
import shutil
import sys
import threading

import pytest

import build
import definitions
import fabric
import incremental
import remove
from conftest import begin
from fake_fabric import FakeFabric
from test_incremental import example

ROOT = pathlib.Path(__file__).resolve().parents[1]
RUNS = {"bronze": "cafe_1_bronze.Notebook", "silver": "cafe_2_silver.Notebook", "gold": "cafe_3_gold.Notebook", "pipeline": "cafe_pipeline.DataPipeline"}
MAKES = {**RUNS, "model": "cafe_model.SemanticModel", "report": "cafe_report.Report"}


def new_project(tmp_path, monkeypatch, **more):
    """The plan of the example, with nothing in Fabric yet, and that Fabric."""
    plan, there = example(tmp_path, monkeypatch, **more), FakeFabric(monkeypatch)
    del plan["incremental"]
    definitions.write(tmp_path / "cafe" / "plan.json", plan)
    monkeypatch.setattr(build.shutil, "which", lambda name: name)
    sums = {definitions.measure_column(plan, measure): value for measure, value in zip(plan["gold"]["measures"], (18751.9, 8806))}
    silver = {"of_them_same_key_but_different": 0, "values_not_readable": {}, "empty_removed": 0}
    sales, products = plan["tables"]  # ventas and productos, or their names in English
    there.leaves = {"bronze": {sales: {"rows": 371}, products: {"rows": 4}},
                    "silver": {sales: silver | {"rows_read": 371, "repeated_removed": 7, "rows_saved": 364}, products: silver | {"rows_read": 4, "repeated_removed": 0, "rows_saved": 4}},
                    "gold": {"rows_read": 364, "rows_saved": 364, "without_match": {products: 0}, "rows_added_by_the_joins": 0, "totals_in_silver": sums, "totals_in_gold": sums}}
    there.rows, there.model = {f"bronze/{sales}": 371, f"bronze/{products}": 4}, {"[m0]": 18751.9, "[m1]": 8806, "[days]": 90}
    return tmp_path / "cafe", there


def step(folder, name, *more, monkeypatch):
    """The command of the guide, as the person runs it."""
    begin(monkeypatch, fabric.PATIENCE)
    monkeypatch.setattr(sys, "argv", ["build.py", name, str(folder), *more])
    build.main()


def state_of(folder):
    return json.loads((folder / "state.json").read_text(encoding="utf-8"))


def built(tmp_path, monkeypatch, until, **more):
    """A project with the steps before one."""
    folder, there = new_project(tmp_path, monkeypatch, **more)
    for name in build.STEPS[:build.STEPS.index(until)]:
        step(folder, name, monkeypatch=monkeypatch)
    there.orders.clear()
    there.runs.clear()
    return folder, there


def test_the_whole_guide(tmp_path, monkeypatch, capsys):
    folder, there = new_project(tmp_path, monkeypatch)
    capsys.readouterr()
    for name in build.STEPS:
        step(folder, name, monkeypatch=monkeypatch)
        said = capsys.readouterr().out
        assert said.startswith(build.LOOKING) and "NO, something is wrong" not in said and "open it: https://" in said, said
        assert said.count("Match: yes") == {"bronze": 2, "gold": 2, "model": 2}.get(name, 0), said
        assert there.said("job") == [RUNS[done] for done in build.STEPS[:build.STEPS.index(name) + 1] if done in RUNS], name
    state = state_of(folder)
    assert state["done"] == build.STEPS and not {"running", "creating", "creating_since"} & set(state) and not (folder / "loading.lock").exists() and not (folder / "state.json.new").exists()
    assert {f"{state['names'][kind]}.{build.KINDS[kind]}": number for kind, number in state["items"].items()} == {name: item["id"] for name, item in there.items.items()}
    assert set(state["in_fabric"]) == {"bronze_notebook", "silver_notebook", "gold_notebook", "pipeline"} and there.files["landing/ventas.csv"].startswith(b"Id venta;Fecha")
    build.status(build.Project(folder))
    assert "next step: none, the project is built" in capsys.readouterr().out


class Cut(BaseException):
    """What nobody expects: the window is closed, or the computer is switched off."""


class Cutter:
    """It cuts a command in one of the times that it asks Fabric something: before the question arrives, after its answer was lost, or before, with an
    order that arrives late, because the fab that carries it goes on without its command. Or halfway: a file is there, and it is still empty.
    From then on, nothing of that command arrives anywhere."""

    def __init__(self, there, folder, when, how):
        self.there, self.folder, self.when, self.how, self.asked, self.cut, self.late, self.lock = there, folder, when, how, 0, False, None, threading.Lock()

    def __call__(self, *words):
        with self.lock:
            if self.cut:
                raise Cut
            self.asked += 1
            if self.asked < self.when:
                return self.there.run_now(*words)
            self.cut = True
            if self.how == "after":
                self.there.run_now(*words)
            if self.how == "halfway" and words[0] == "cp" and "/Files/" in words[2]:
                self.there.put(words[2].partition("/Files/")[2], b"")
            if self.how == "late" and words[0] in ("mkdir", "import", "job", "mv"):
                kept = shutil.copytree(words[words.index("-i") + 1], self.folder.parent / "on its way", dirs_exist_ok=True) if "-i" in words else None
                self.late = [str(kept) if kept and word == words[words.index("-i") + 1] else word for word in words] if kept else list(words)
            with contextlib.suppress(shutil.Error):  # what is on the disk when it is cut: nothing of what comes after is written. A file that is being written in this moment can be missing
                shutil.copytree(self.folder, self.folder.parent / "as it was")
            raise Cut

    def next_command(self, *words, wait=[0]):
        """The Fabric of the next command. An order that was on its way arrives while this one asks its first questions."""
        with self.lock:
            if self.late:
                self.asked += 1
                if self.asked > self.when + 2:
                    order, self.late = self.late, None
                    self.there.run_now(*order)
            return self.there.run_now(*words)


@contextlib.contextmanager
def as_it_is_now(folder, there, monkeypatch, story):
    """What puts Fabric and the disk back as they were at the beginning, to try the same thing again. The earlier commands are not running any more."""
    monkeypatch.setattr(incremental, "alive", lambda process: False)
    monkeypatch.setattr(fabric, "alive", lambda process: False)
    fields = ("items", "runs", "checks", "there", "files", "read", "way_in", "events", "sendings", "asked", "base")
    before, on_disk = {field: copy.deepcopy(getattr(there, field)) for field in fields}, folder.parent / "at the start"
    shutil.copytree(folder, on_disk)

    def back():
        for field, value in before.items():
            setattr(there, field, copy.deepcopy(value))
        there.orders, there.story = [], list(story)
        shutil.rmtree(folder)
        shutil.copytree(on_disk, folder)
        shutil.rmtree(fabric.OPEN, ignore_errors=True)
    yield back
    shutil.rmtree(on_disk)


def every_cut(folder, there, how, command, monkeypatch, capsys, story=("NotStarted", "InProgress", "Completed")):
    """A command cut in each one of its questions, and then the same command, whole. After each time, what the second one said, and where the first was cut."""
    with as_it_is_now(folder, there, monkeypatch, story) as back:
        for when in itertools.count(1):
            back()
            cutter = Cutter(there, folder, when, how)
            monkeypatch.setattr(fabric, "run_now", cutter)
            try:
                command()
                break  # it has asked fewer things than that: every moment has been tried
            except Cut:
                pass
            shutil.rmtree(folder)
            (folder.parent / "as it was").rename(folder)
            monkeypatch.setattr(fabric, "run_now", cutter.next_command)
            capsys.readouterr()
            command()
            assert not (folder / "loading.lock").exists()
            said = capsys.readouterr().out
            yield said, f"cut {how} its question {when}: {there.orders}\n{said}"
    assert when > 3


def every_end(folder, there, command, monkeypatch, capsys, story=("NotStarted", "InProgress", "Completed")):
    """A command whose time is over in each one of the moments when it looks at the clock, and then the same one, with time. What each of them said."""
    with as_it_is_now(folder, there, monkeypatch, story) as back:
        for when in itertools.count(1):
            back()
            looked = itertools.count(1)
            for script in (fabric, build):
                monkeypatch.setattr(script, "time_left", lambda: -1 if next(looked) >= when else 500)
            try:
                command()
                break
            except SystemExit as ending:
                first = capsys.readouterr().out
                assert ending.code == 0 and first.count("NOT FINISHED YET, and nothing is wrong") == 1, f"{ending} {first}"
            assert not (folder / "loading.lock").exists()
            for script in (fabric, build):
                monkeypatch.setattr(script, "time_left", lambda: 500)
            command()
            said = capsys.readouterr().out
            yield first, said, f"without time in its look {when}: {there.orders}\n{first}\n{said}"
    assert when > 1


@pytest.mark.parametrize("how", ["before", "after", "late"])
@pytest.mark.parametrize("name", build.STEPS)
def test_cut_at_any_moment_the_same_command_ends_the_work(tmp_path, monkeypatch, capsys, name, how):
    folder, there = built(tmp_path, monkeypatch, name)
    for said, where in every_cut(folder, there, how, lambda: step(folder, name, monkeypatch=monkeypatch), monkeypatch, capsys):
        as_it_ends(folder, there, name, said, where)


@pytest.mark.parametrize("name", build.STEPS)
def test_without_time_a_step_ends_by_itself_and_the_same_one_goes_on(tmp_path, monkeypatch, capsys, name):
    folder, there = built(tmp_path, monkeypatch, name)
    for first, said, where in every_end(folder, there, lambda: step(folder, name, monkeypatch=monkeypatch), monkeypatch, capsys):
        as_it_ends(folder, there, name, said, where)
        assert "NEXT: do the same again. It " in first, where


def as_it_ends(folder, there, name, said, where):
    """After a step that was left in the middle and done again: everything is there, once, and its numbers have been seen."""
    state = state_of(folder)
    assert state["done"] == build.STEPS[:build.STEPS.index(name) + 1] and not {"running", "creating", "creating_since", "writing"} & set(state), where
    assert sum(map(len, there.runs.values())) == (name in RUNS), where  # one run, and not two
    assert {f"{state['names'][kind]}.{build.KINDS[kind]}": number for kind, number in state["items"].items()} == {item: facts["id"] for item, facts in there.items.items()}, where
    assert "NO, something is wrong" not in said and said.count("Match: yes") == {"bronze": 2, "gold": 2, "model": 2}.get(name, 0), where


def left(folder, there, name, monkeypatch, capsys):
    """A step that had to end while its run goes on in Fabric. That run."""
    there.story = ["InProgress"]
    monkeypatch.setattr(fabric, "time_left", lambda: 0)
    with pytest.raises(SystemExit) as ending:
        step(folder, name, monkeypatch=monkeypatch)
    monkeypatch.setattr(fabric, "time_left", lambda: 500)
    assert ending.value.code == 0 and "It waits for this same run, without starting another one, and then shows its numbers." in capsys.readouterr().out
    there.story, there.orders = ["Completed"], []
    return there.runs[there.items[RUNS[name]]["id"]][0]


def ended(there, run, layer):
    """What Fabric leaves when a run ends and no command is waiting for it."""
    run["status"], there.checks[f"{layer}.json"] = "Completed", json.dumps(there.leaves[layer])


def test_a_run_that_ended_when_nobody_was_waiting(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, "gold")
    run = left(folder, there, "gold", monkeypatch, capsys)
    build.status(build.Project(folder))
    assert re.search(r"next step: gold\. It started at \d\d:\d\d, and its numbers have not been seen yet", capsys.readouterr().out)
    ended(there, run, "gold")
    step(folder, "gold", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert re.search(r"What this step started at \d\d:\d\d ended in Fabric when no command was waiting for it\. These are its numbers\.", said) and said.count("Match: yes") == 2
    assert not there.said("job") and not there.said("import") and state_of(folder)["done"][-1] == "gold"


@pytest.mark.parametrize("name, item", [("silver", "cafe_2_silver.Notebook"), ("silver", "cafe_data.Lakehouse"), ("report", "cafe_report.Report")])
def test_a_piece_that_somebody_gave_another_name_is_not_a_deleted_one(tmp_path, monkeypatch, capsys, name, item):
    folder, there = built(tmp_path, monkeypatch, name)
    if item.partition(".")[0] != "cafe_data":
        step(folder, name, monkeypatch=monkeypatch)
        there.orders.clear()
    before, number = state_of(folder), there.items[item]["id"]
    there.items[f"zz another.{item.split('.')[1]}"] = there.items.pop(item)
    with pytest.raises(SystemExit, match=f"{item.split('.')[0]} is still in Fabric, but it is called zz another now. Nothing was changed. Give it back its name in Fabric, and do this again"):
        step(folder, name, monkeypatch=monkeypatch)
    assert state_of(folder) == before and not {"import", "mkdir", "job", "rm"} & {order for order, *_ in there.orders}
    there.items[item] = there.items.pop(f"zz another.{item.split('.')[1]}")
    step(folder, name, monkeypatch=monkeypatch)
    assert there.items[item]["id"] == number


@pytest.mark.parametrize("item, name", [("cafe_data.Lakehouse", "bronze"), ("cafe_1_bronze.Notebook", "bronze"), ("cafe_2_silver.Notebook", "silver"), ("cafe_report.Report", "report")])
def test_the_piece_that_another_person_made_a_moment_before_is_theirs(tmp_path, monkeypatch, capsys, item, name):
    """A class that does the same example in one workspace: between the question and the order, somebody makes one with the same name."""
    folder, there = built(tmp_path, monkeypatch, name)
    kind, asked = {"cafe_data": "lakehouse", "cafe_1_bronze": "bronze_notebook", "cafe_2_silver": "silver_notebook", "cafe_report": "report"}[item.partition(".")[0]], []

    def in_between(*words):
        answer = there.run_now(*words)
        if words[0] == "exists" and words[1].endswith(item):
            asked.append(words)
            if len(asked) == 1:
                there.items[item] = {"id": "theirs", "text": "# the work of the other person"}
        return answer
    monkeypatch.setattr(fabric, "run_now", in_between)
    with pytest.raises(SystemExit, match=f"{item} already exists and this project did not create it. It was not touched"):
        step(folder, name, monkeypatch=monkeypatch)
    state = state_of(folder)
    assert there.items[item] == {"id": "theirs", "text": "# the work of the other person"} and kind not in state["items"] and "creating" not in state
    monkeypatch.setattr(fabric, "run_now", there.run_now)
    with pytest.raises(SystemExit, match="did not create it"):  # and the next command does not take it either
        step(folder, name, monkeypatch=monkeypatch)
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    plan["names"][kind] = "mine"
    definitions.write(folder / "plan.json", plan)
    step(folder, name, monkeypatch=monkeypatch)  # as it says
    assert state_of(folder)["done"][-1] == name and there.items[f"mine.{item.partition('.')[2]}"]["id"] == state_of(folder)["items"][kind] and there.items[item]["id"] == "theirs"
    plan["names"][kind] = "another"
    definitions.write(folder / "plan.json", plan)
    with pytest.raises(SystemExit, match="are not the ones of the items that already exist. Put them back"):
        step(folder, name, monkeypatch=monkeypatch)


def test_a_first_step_that_could_make_nothing_is_not_the_end(tmp_path, monkeypatch, capsys):
    """Without permission in that workspace: they choose another one, or delete the project and begin again."""
    folder, there = new_project(tmp_path, monkeypatch)
    monkeypatch.setattr(fabric, "run_now", lambda *words: (1, "[InsufficientPrivileges] You do not have permission") if words[0] == "mkdir" else there.run_now(*words))
    with pytest.raises(SystemExit, match="could not create w.Workspace/cafe_data.Lakehouse"):
        step(folder, "bronze", monkeypatch=monkeypatch)
    monkeypatch.setattr(fabric, "run_now", there.run_now)
    monkeypatch.setattr(sys, "argv", ["remove.py", str(folder), "--yes"])
    kept = (folder / "state.json").read_bytes()
    remove.main()
    assert "has nothing in Fabric" in capsys.readouterr().out and not (folder / "state.json").exists() and (folder / "plan.json").exists()
    (folder / "state.json").write_bytes(kept)
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    plan["workspace"], plan["names"]["lakehouse"], there.workspace = "another", "mine", "another"
    definitions.write(folder / "plan.json", plan)
    step(folder, "bronze", monkeypatch=monkeypatch)
    assert state_of(folder)["done"] == ["bronze"] and state_of(folder)["workspace"] == "another" and "mine.Lakehouse" in there.items


def test_after_an_hour_it_is_not_the_same_step_again(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, "gold")
    ended(there, left(folder, there, "gold", monkeypatch, capsys), "gold")
    state = state_of(folder)
    state["running"]["started"] -= 4000
    definitions.write(folder / "state.json", state)
    step(folder, "gold", monkeypatch=monkeypatch)
    assert there.said("job") == [RUNS["gold"]] and "when no command was waiting" not in capsys.readouterr().out


def test_a_plan_that_changes_while_its_step_is_running(tmp_path, monkeypatch, capsys):
    """The numbers of that run are of another plan: they are not the ones of this step."""
    folder, there = built(tmp_path, monkeypatch, "gold")
    run = left(folder, there, "gold", monkeypatch, capsys)
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    plan["gold"]["by"].remove("producto")
    definitions.write(folder / "plan.json", plan)
    with pytest.raises(SystemExit, match="the plan or its files have changed after it started. Nothing was changed"):
        step(folder, "gold", monkeypatch=monkeypatch)
    assert not there.said("job") and not there.said("import")
    ended(there, run, "gold")
    step(folder, "gold", monkeypatch=monkeypatch)
    assert there.said("job") == there.said("import") == [RUNS["gold"]] and "when no command was waiting" not in capsys.readouterr().out


def test_what_is_running_is_never_written_on(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    left(folder, there, "gold", monkeypatch, capsys)  # done once more, after a change of the totals
    with pytest.raises(SystemExit, match="the step gold started it, and its numbers have not been seen yet. Nothing was changed. Do first gold"):
        step(folder, "silver", monkeypatch=monkeypatch)
    folder, there = built(tmp_path / "other", monkeypatch, "pipeline")
    there.running(RUNS["silver"])
    for name in ("bronze", "silver", "gold", "pipeline"):
        with pytest.raises(SystemExit, match="this step did not start it: it can be its schedule, or somebody there. Nothing was changed"):
            step(folder, name, monkeypatch=monkeypatch)
    assert not there.said("import") and not there.said("job")
    step(folder, "report", monkeypatch=monkeypatch)  # it changes nothing of what is running


def test_a_step_that_was_left_goes_before_the_next_one(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, "silver")
    left(folder, there, "silver", monkeypatch, capsys)
    with pytest.raises(SystemExit, match="the step 'silver' goes first. It was started, and its numbers have not been seen yet"):
        step(folder, "gold", monkeypatch=monkeypatch)
    assert not there.orders


def test_nothing_is_made_if_a_file_is_not_there(tmp_path, monkeypatch):
    folder, there = new_project(tmp_path, monkeypatch)
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    plan["tables"]["ventas"]["from"] = str(tmp_path / "ventas.csv")
    definitions.write(folder / "plan.json", plan)
    with pytest.raises(SystemExit, match="ventas.csv"):
        step(folder, "bronze", monkeypatch=monkeypatch)
    assert not there.items and not there.orders and not (folder / "loading.lock").exists()


def test_a_model_is_not_written_twice_to_ask_it_again(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, "model")
    refresh = build.refresh
    monkeypatch.setattr(build, "refresh", lambda base, enough: fabric.leave("it goes on in Fabric"))
    with pytest.raises(SystemExit) as ending:
        step(folder, "model", monkeypatch=monkeypatch)
    assert ending.value.code == 0 and there.said("import") == [MAKES["model"]]
    monkeypatch.setattr(build, "refresh", refresh)
    step(folder, "model", monkeypatch=monkeypatch)
    assert there.said("import") == [MAKES["model"]] and "The model is already written. Asking it for its totals..." in capsys.readouterr().out
    step(folder, "model", monkeypatch=monkeypatch)  # and after its numbers, it is another time
    assert len(there.said("import")) == 2


@pytest.mark.parametrize("to, how, orders, asked", [
    ("warehouse", "ready at once", 1, 1), ("warehouse", "ready later", 1, 4), ("sqldatabase", "never the same", 2, 11), ("warehouse", "it fails", 2, 11), ("lakehouse", "never the same", 1, 1), ("lakehouse", "it fails", 1, 1)])
def test_the_model_always_ends_with_its_answer(tmp_path, monkeypatch, capsys, to, how, orders, asked):
    """The model reads a copy of the warehouse, and it can be late. But it is waited for only some minutes, whatever number of commands they take."""
    monkeypatch.setattr(build, "is_there", lambda project, table: (False, False))
    folder, there = built(tmp_path, monkeypatch, "model", to=to)
    capsys.readouterr()
    now, api, right, refreshes = fabric.time.time, there.api, there.model, []
    monkeypatch.setattr(fabric.time, "time", lambda: now() + there.clock)

    def slow(*words):
        there.clock += {"import": 60, "api": 3}.get(words[0], 0)
        return there.run_now(*words)

    def answers(audience, path):
        if path.endswith("/refreshes"):
            refreshes.append(path)
            there.model = right if how == "ready at once" or how == "ready later" and len(refreshes) > 3 else right | {"[m0]": 20000.0}
        if "$top=1" in path and how == "it fails":
            return {"value": [{"status": "Failed", "serviceExceptionJson": "ModelRefreshFailed"}]}
        return api(audience, path)
    monkeypatch.setattr(fabric, "run_now", slow)
    there.api, said = answers, ""
    for order in range(1, 6):
        began = fabric.time.time()
        try:
            step(folder, "model", monkeypatch=monkeypatch)
            ending = None
        except SystemExit as error:
            ending = error.code
        said = capsys.readouterr().out
        assert fabric.time.time() - began < 520
        if ending != 0:
            break
        assert "NOT FINISHED YET, and nothing is wrong: the copy that the model reads is not ready yet." in said
    assert order == orders and len(refreshes) <= asked and there.said("import") == [MAKES["model"]]
    if how == "it fails":
        assert "the model could not read the table: ModelRefreshFailed" in ending and "running" not in state_of(folder)
    else:
        assert not ending and said.count("Match: yes") == (1 if how == "never the same" else 2) and said.count("Match: NO, something is wrong") == (how == "never the same")
        assert state_of(folder)["done"][-1] == "model" and "running" not in state_of(folder)


def test_a_run_whose_answer_has_no_number(tmp_path, monkeypatch, capsys):
    """A Copy job and a dataflow are started with the API, and it does not say the number of the run: it is the one that was not there before."""
    folder, there = built(tmp_path, monkeypatch, "silver")
    project = build.Project(folder)
    project.state["names"]["copy_job"], project.state["items"]["copy_job"] = "cafe_copy", there.make("cafe_copy.CopyJob")
    old = there.running("cafe_copy.CopyJob", "Completed")
    project.before = {"copy_job": project.runs_there("copy_job")}
    going = project.launch("running", "copy_job", step="bronze", of="")
    runs = there.runs[project.state["items"]["copy_job"]]
    assert going["id"] == runs[0]["id"] != old and state_of(folder)["running"]["id"] == going["id"] and len(runs) == 2
    runs[0]["status"] = "Completed"
    project.finish()  # it is asked for in the list of all of them: the API has no other way
    monkeypatch.setattr(fabric, "run_now", lambda *words: (0, json.dumps({"status_code": 400, "text": {}})) if "post" in words else there.run_now(*words))
    project.forget()
    with pytest.raises(SystemExit, match="could not start"):
        project.launch("running", "copy_job", step="bronze", of="")
    assert "running" not in state_of(folder)


def test_the_state_is_whole_or_it_is_the_one_of_before(tmp_path, monkeypatch):
    folder, there = new_project(tmp_path, monkeypatch)
    step(folder, "bronze", monkeypatch=monkeypatch)
    project, before, replace, busy = build.Project(folder), (folder / "state.json").read_bytes(), pathlib.Path.replace, [True, True, False]
    project.state["done"] = ["half"]
    write = definitions.write

    def cut(path, content):
        path.write_text('{"items": {', encoding="utf-8")
        raise Cut
    monkeypatch.setattr(definitions, "write", cut)
    with pytest.raises(Cut):
        project.save()
    assert (folder / "state.json").read_bytes() == before and build.Project(folder).state["done"] == ["bronze"]
    monkeypatch.setattr(definitions, "write", write)

    def in_use(self, target):  # another program reads it in that moment
        if busy.pop(0):
            raise PermissionError
        return replace(self, target)
    monkeypatch.setattr(pathlib.Path, "replace", in_use)
    project.save()
    assert state_of(folder)["done"] == ["half"]
    busy[:] = [True] * 4
    with pytest.raises(SystemExit, match="another program of this computer has it open"):
        project.save()


def test_one_command_at_a_time_and_the_steps_that_one_does_inside(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, "gold")
    project, lock = build.Project(folder), folder / "loading.lock"
    with incremental.one_at_a_time(project, "apply"):
        with incremental.one_at_a_time(project, "load"):  # of the same command
            assert lock.read_text(encoding="utf-8").endswith(" apply\n")
        assert lock.exists()
    assert not lock.exists()
    lock.write_text("1 gold\n", encoding="utf-8")
    monkeypatch.setattr(incremental, "alive", lambda process: True)
    with pytest.raises(SystemExit, match="another gold of this project started at"):
        step(folder, "gold", monkeypatch=monkeypatch)
    assert not there.orders and lock.exists()


def test_what_a_quiet_command_says(monkeypatch):
    begin(monkeypatch, 510)
    now = fabric.BEGUN
    assert fabric.overdue(now + 49) == ("", False) and fabric.overdue(now + 50) == ("  it goes on: 50 s", False)
    fabric.NOW |= {"what": "waiting for Fabric to start it", "said": now + 100}
    assert fabric.overdue(now + 149) == ("", False) and fabric.overdue(now + 151) == ("  waiting for Fabric to start it: 2 min 31 s", False)
    words, over = fabric.overdue(now + 570)  # an order to Fabric is taking too long: it does not wait for it
    assert over and "NOT FINISHED YET, and nothing is wrong: Fabric is taking its time, and what is done is kept." in words and words.endswith(fabric.AGAIN)
    fabric.NOW["left"] = True  # it has said it already
    assert fabric.overdue(now + 570) == ("", True)


def test_the_four_guides_say_the_same_of_a_command_that_ends_by_itself():
    said = {re.search(r"Fabric is slow: always set the timeout.*?Never change the permission settings\.", (ROOT / "skills" / guide / "SKILL.md").read_text(encoding="utf-8")).group()
            for guide in ("new-project", "new-data", "live-data", "table-care")}
    assert len(said) == 1 and "NOT FINISHED YET" in said.pop()
