"""The steps of the first guide, with a Fabric that lives in memory: what each one says and does, and what the same command does if the one before was cut."""
import base64
import contextlib
import copy
import hashlib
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
    sums = {definitions.measure_column(plan, measure): value for measure, value in zip(plan["gold"]["measures"], (18751.9, 8806, 364))}
    silver = {"of_them_same_key_but_different": 0, "values_not_readable": {}, "empty_removed": 0}
    sales, products = plan["tables"]  # ventas and productos, or their names in English
    there.leaves = {"bronze": {sales: {"rows": 371}, products: {"rows": 4}},
                    "silver": {sales: silver | {"rows_read": 371, "repeated_removed": 7, "rows_saved": 364}, products: silver | {"rows_read": 4, "repeated_removed": 0, "rows_saved": 4}},
                    "gold": {"rows_read": 364, "rows_saved": 364, "without_match": {products: 0}, "rows_added_by_the_joins": 0, "totals_in_silver": sums, "totals_in_gold": sums}}
    there.rows, there.model = {f"bronze/{sales}": 371, f"bronze/{products}": 4}, {"[m0]": 18751.9, "[m1]": 8806, "[m2]": 364, "[days]": 90}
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
    questions = []
    monkeypatch.setattr(fabric, "run_now", lambda *words: questions.append(words) or there.run_now(*words))
    capsys.readouterr()
    for name in build.STEPS:
        questions.clear()
        step(folder, name, monkeypatch=monkeypatch)
        said = capsys.readouterr().out
        assert said.startswith(build.LOOKING) and "NO, something is wrong" not in said and "open it: https://" in said, said
        assert sorted(words[1] for words in questions if words[0] == "exists") == sorted(["w.Workspace/cafe_data.Lakehouse", *[f"w.Workspace/{MAKES[name]}"] * (1 + (name == "bronze"))])  # each question takes some seconds: the same one is not asked twice in a row. Bronze makes the lakehouse in between
        assert said.count("Match: yes") == {"bronze": 2, "gold": 3, "model": 3}.get(name, 0), said
        assert there.said("job") == [RUNS[done] for done in build.STEPS[:build.STEPS.index(name) + 1] if done in RUNS], name
    state = state_of(folder)
    assert state["done"] == build.STEPS and not {"running", "creating", "creating_since"} & set(state) and not (folder / "loading.lock").exists() and not (folder / "state.json.new").exists()
    assert {f"{state['names'][kind]}.{build.KINDS[kind]}": number for kind, number in state["items"].items()} == {name: item["id"] for name, item in there.items.items()}
    assert set(state["in_fabric"]) == set(state["uploaded"]) == {"bronze_notebook", "silver_notebook", "gold_notebook", "pipeline", "model", "report"} and there.files["landing/ventas.csv"].startswith(b"Id venta;Fecha")
    build.status(build.Project(folder))
    assert "next step: none, the project is built" in capsys.readouterr().out
    assert sorted(there.given) == sorted(item for name, item in MAKES.items() if name != "report")  # each piece is read once, while its step waits for something else. The report would be half a minute more
    there.orders.clear()
    for name in build.STEPS:
        step(folder, name, monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert not there.said("import") and "changed in Fabric" not in said and "Using your changes" not in said and not (folder / "copies").exists(), said  # everything is as it has to be: it only runs again


def keep_as_it_is(folder, place):
    """A copy of a folder in one moment. If something else of the same command is writing in it meanwhile, it is made again: half of before and half of after is what no cut leaves."""
    def inside(where):
        return {file.relative_to(where): file.read_bytes() for file in where.rglob("*") if file.is_file()}
    while True:
        shutil.rmtree(place, ignore_errors=True)
        with contextlib.suppress(OSError):  # a file that is being written in this moment
            shutil.copytree(folder, place)
            if inside(place) == inside(folder):
                return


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
                kept = shutil.copytree(words[words.index("-i") + 1], self.folder.parent / "on its way" / str(self.when), dirs_exist_ok=True) if "-i" in words else None
                self.late = [str(kept) if kept and word == words[words.index("-i") + 1] else word for word in words] if kept else list(words)
            keep_as_it_is(self.folder, self.folder.parent / "as it was")  # what is on the disk when it is cut: nothing of what comes after is written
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
    """What puts Fabric, with all its workspaces, and the disk back as they were at the beginning, to try the same thing again. The earlier commands are not running any more."""
    monkeypatch.setattr(incremental, "alive", lambda process: False)
    monkeypatch.setattr(fabric, "alive", lambda process: False)
    fields = ("items", "runs", "checks", "there", "files", "read", "way_in", "events", "sendings", "asked", "base")
    before, on_disk = [{field: copy.deepcopy(getattr(area, field)) for field in fields} for area in there.areas], folder.parent / "at the start"
    shutil.copytree(folder, on_disk)

    def back():
        for area, fields_then in zip(there.areas, before):
            for field, value in fields_then.items():
                setattr(area, field, copy.deepcopy(value))
            area.orders, area.story = [], list(story)
        shutil.rmtree(folder)
        shutil.copytree(on_disk, folder)
        assert folder.parent in fabric.OPEN.parents  # without conftest.py, it would be the one of this computer, with the notebooks that are really left to delete
        shutil.rmtree(fabric.OPEN, ignore_errors=True)
    yield back
    shutil.rmtree(on_disk)


def every_cut(folder, there, how, command, monkeypatch, capsys, story=("NotStarted", "InProgress", "Completed"), jump=1):
    """A command cut in each one of its questions, and then the same command, whole. After each time, what the second one said, and where the first was cut.
    jump: only one of so many questions, for a command that asks a lot of them."""
    with as_it_is_now(folder, there, monkeypatch, story) as back:
        for when in itertools.count(1, jump):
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


def every_end(folder, there, command, monkeypatch, capsys, story=("NotStarted", "InProgress", "Completed"), jump=1):
    """A command whose time is over in each one of the moments when it looks at the clock, and then the same one, with time. What each of them said."""
    with as_it_is_now(folder, there, monkeypatch, story) as back:
        for when in itertools.count(1, jump):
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
    assert "NO, something is wrong" not in said and said.count("Match: yes") == {"bronze": 2, "gold": 3, "model": 3}.get(name, 0), where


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
    assert re.search(r"What this step started at \d\d:\d\d ended in Fabric when no command was waiting for it\. These are its numbers\.", said) and said.count("Match: yes") == 3
    assert not there.said("job") and not there.said("import") and state_of(folder)["done"][-1] == "gold"


@pytest.mark.parametrize("name, item", [("silver", "cafe_2_silver.Notebook"), ("silver", "cafe_data.Lakehouse"), ("report", "cafe_report.Report")])
def test_a_piece_that_somebody_gave_another_name_is_not_a_deleted_one(tmp_path, monkeypatch, capsys, name, item):
    folder, there = built(tmp_path, monkeypatch, name)
    if item.partition(".")[0] != "cafe_data":
        step(folder, name, monkeypatch=monkeypatch)
        there.orders.clear()
    before, number = state_of(folder), there.items[item]["id"]
    there.items[f"zz another.{item.split('.')[1]}"] = there.items.pop(item)
    with pytest.raises(SystemExit, match=f"{item.split('.')[0]} is still in Fabric, but it is called zz another now. It was not touched. Give it back its name in Fabric, and do this again"):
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
    if name != "bronze":  # as if something slow went between the two. Bronze has it: it makes the lakehouse
        monkeypatch.setattr(build, "RECENT", -1)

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


def deletes(folder, monkeypatch, *more):
    begin(monkeypatch, fabric.PATIENCE)
    monkeypatch.setattr(sys, "argv", ["remove.py", str(folder), *more])
    remove.main()


def test_what_is_running_is_cancelled_before_it_is_deleted(tmp_path, monkeypatch, capsys):
    """A notebook that goes on writes its table again, after it was deleted: in a lakehouse that is not of the project, nobody deletes it later."""
    folder, there = new_project(tmp_path, monkeypatch, to="mine.Lakehouse")
    there.make("mine.Lakehouse")
    for name in ("bronze", "silver"):
        step(folder, name, monkeypatch=monkeypatch)
    left(folder, there, "gold", monkeypatch, capsys)
    there.running(RUNS["bronze"])  # and one that somebody started there
    there.running(RUNS["silver"], "Completed")
    there.orders.clear()
    deletes(folder, monkeypatch)
    assert not there.orders and "Cancelling" not in capsys.readouterr().out  # it only lists
    deletes(folder, monkeypatch, "--yes")
    done, said = [order[:2] for order in there.orders if order[0] in ("cancel", "rm")], capsys.readouterr().out
    assert done[:3] == [("cancel", RUNS["bronze"]), ("cancel", RUNS["gold"]), ("rm", "mine.Lakehouse/Tables/gold/ventas_resumen")] and "cafe_3_gold is running now in Fabric. Cancelling it, and waiting for it to end..." in said
    assert not there.said("rm too soon") and not [name for name in there.items if name.startswith("cafe_")] and "mine.Lakehouse" in there.items and not (folder / "state.json").exists()


def test_what_ends_while_it_is_being_cancelled(tmp_path, monkeypatch):
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    there.running(RUNS["gold"])

    def too_late(*words):
        if words[0] == "api" and words[3].endswith("/cancel"):
            return 0, json.dumps({"status_code": 400, "text": {"errorCode": "it has already ended"}})
        return there.run_now(*words)
    monkeypatch.setattr(fabric, "run_now", too_late)
    deletes(folder, monkeypatch, "--yes")
    assert not there.items and not there.said("rm too soon") and not (folder / "state.json").exists()


@pytest.mark.parametrize("item", ["cafe_report.Report", "cafe_2_silver.Notebook", "cafe_data.Lakehouse"])
def test_a_piece_with_another_name_is_not_left_behind(tmp_path, monkeypatch, item):
    """It would stay in Fabric, and nobody would know any more that it is of this project."""
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    number, another = there.items[item]["id"], f"zz another.{item.partition('.')[2]}"
    there.items[another] = there.items.pop(item)
    with pytest.raises(SystemExit, match="is still in Fabric, but it is called zz another now. It was not touched. Give it back its name in Fabric, and do this again"):
        deletes(folder, monkeypatch, "--yes")
    assert there.items[another]["id"] == number in state_of(folder)["items"].values()
    there.items[item] = there.items.pop(another)
    deletes(folder, monkeypatch, "--yes")
    assert not there.items and not (folder / "state.json").exists()


def test_nothing_is_deleted_while_another_command_works(tmp_path, monkeypatch):
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    with incremental.one_at_a_time(build.Project(folder), "gold"):
        monkeypatch.setattr(incremental, "TAKEN", {})  # it is of another window
        for more in ((), ("--yes",)):
            with pytest.raises(SystemExit, match="another gold of this project started at .* and has not finished. Nothing was done"):
                deletes(folder, monkeypatch, *more)
        monkeypatch.undo()
    assert there.items[RUNS["gold"]] and not there.orders


def test_the_changes_made_by_hand_are_named_before_they_go(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, "model")
    deletes(folder, monkeypatch)
    said = capsys.readouterr().out
    assert f"And, on this computer, the folder {folder / 'fabric'}, with the files of each piece\nNothing was deleted" in said
    file = folder / "fabric" / SILVER / "notebook-content.py"
    file.write_text(file.read_text(encoding="utf-8") + "# mine\n", encoding="utf-8")
    deletes(folder, monkeypatch)
    assert f"These were changed by hand, and the changes would go too: {SILVER}. To keep them, copy that folder somewhere else first" in capsys.readouterr().out
    (folder / "copies" / "one").mkdir(parents=True)
    deletes(folder, monkeypatch, "--yes")
    assert not (folder / "fabric").exists() and (folder / "copies" / "one").exists() and f"And {folder / 'copies'}, with what somebody changed in Fabric" in capsys.readouterr().out


@pytest.mark.parametrize("to, whole", [("lakehouse", ["cafe_data.Lakehouse"]), ("warehouse", ["cafe_warehouse.Warehouse", "cafe_data.Lakehouse"]), ("mine.Lakehouse", ["cafe_data.Lakehouse"])])
def test_what_goes_with_everything_inside_is_said_before_it_goes(tmp_path, monkeypatch, capsys, to, whole):
    """A table that the person made in the lakehouse of the project goes with it. In a lakehouse that was already there, only the tables of the project go."""
    folder, there = new_project(tmp_path, monkeypatch, to=to)
    if to == "mine.Lakehouse":
        there.make(to)
    for name in ("bronze", "silver", "gold"):
        step(folder, name, monkeypatch=monkeypatch)
    deletes(folder, monkeypatch)
    said = capsys.readouterr().out
    assert f"These go whole, with everything inside, also what somebody put there by hand: {', '.join(f'w.Workspace/{name}' for name in whole)}\n" in said
    assert ("gold.ventas_resumen, inside w.Workspace/mine.Lakehouse. The rest of it is not touched" in said) == (to == "mine.Lakehouse") and "Nothing was deleted" in said


def test_the_reports_that_somebody_made_with_the_model_are_named_before_they_go(tmp_path, monkeypatch, capsys):
    """Fabric deletes them with the model, and they are not in the recycle bin. Another report of the workspace, of another model, is not touched."""
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    deletes(folder, monkeypatch)
    assert "did not make" not in capsys.readouterr().out  # the one of the project is not news
    model = there.items["cafe_model.SemanticModel"]["id"]
    for name, uses in (("La  barra.Report", model), ("Another.Report", "another")):
        there.make(name)
        there.items[name]["model"] = uses
    deletes(folder, monkeypatch)
    said = capsys.readouterr().out
    assert "WARNING: this project did not make this report, but Fabric deletes it with the model, and it does not come back: La barra. Say its name, and ask if somebody still needs it\n" in said and "Another" not in said and "La  barra.Report" in there.items
    there.make("El turno.Report")
    there.items["El turno.Report"]["model"] = model
    deletes(folder, monkeypatch)
    assert "did not make these reports, but Fabric deletes them with the model, and they do not come back: El turno, La barra. Say their names" in capsys.readouterr().out
    deletes(folder, monkeypatch, "--yes")
    said = capsys.readouterr().out
    assert "Deleted: w.Workspace/cafe_model.SemanticModel\nDeleted with it, because Fabric takes them with their model: El turno, La barra\n" in said and "Done. Nothing else was deleted" in said
    assert list(there.items) == ["Another.Report"] and not (folder / "state.json").exists()


def test_if_the_reports_cannot_be_asked_for_it_says_so(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    there.reply("/reports", status=403)
    deletes(folder, monkeypatch)
    assert "It could not be checked if somebody made another report with this model. Fabric would delete it too, and it would not come back. ASK them" in capsys.readouterr().out
    deletes(folder, monkeypatch, "--yes")
    assert not there.items and "Deleted with it" not in capsys.readouterr().out


SILVER, REPORT = "cafe_2_silver.Notebook", "cafe_report.Report"
CHART = "definition/pages/main/visuals/mine/visual.json"


def draws(there, name="mine"):
    """The person adds a chart to the report, in Fabric. Its page is made taller for it."""
    files = there.items[REPORT]["files"]
    page, box = json.loads(files["definition/pages/main/page.json"]), {"x": 24, "y": 730, "width": 600, "height": 200, "z": 1, "tabOrder": 1}
    files["definition/pages/main/page.json"] = json.dumps(page | {"height": 960}).encode()
    files[CHART.replace("mine", name)] = json.dumps({"name": name, "position": box, "visual": {"visualType": "pieChart"}}).encode()


def test_every_change_made_in_fabric_stays_and_not_only_the_first_one(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, "gold")
    for change in ("# one, in Fabric", "# two, in Fabric"):
        there.items[SILVER]["text"] += f"\n{change}\n"
        step(folder, "silver", monkeypatch=monkeypatch)
        assert change in there.items[SILVER]["text"] and "was changed in Fabric itself. The change is kept" in capsys.readouterr().out
    assert "# one" in there.items[SILVER]["text"] and "# two" in (folder / "fabric" / SILVER / "notebook-content.py").read_text(encoding="utf-8") and not there.said("import")
    step(folder, "silver", monkeypatch=monkeypatch)
    assert "was changed in Fabric itself" not in capsys.readouterr().out


@pytest.mark.parametrize("stays", ["the one of Fabric", "the one of here"])
def test_a_notebook_that_was_changed_in_both_places(tmp_path, monkeypatch, capsys, stays):
    folder, there = built(tmp_path, monkeypatch, "gold")
    here, before = folder / "fabric" / SILVER / "notebook-content.py", state_of(folder)
    here.write_text(here.read_text(encoding="utf-8") + "\n# here\n", encoding="utf-8")
    there.items[SILVER]["text"] += "\n# in Fabric\n"
    with pytest.raises(SystemExit, match="cafe_2_silver was changed in Fabric, after this guide wrote it. Nothing was changed now. Its files here were changed too, in .* ASK which one"):
        step(folder, "silver", monkeypatch=monkeypatch)
    assert state_of(folder) == before and not there.said("import") and not there.said("job")
    if stays == "the one of Fabric":
        shutil.rmtree(folder / "fabric" / SILVER)
        step(folder, "silver", monkeypatch=monkeypatch)
        assert "# in Fabric" in here.read_text(encoding="utf-8") and not (folder / "copies").exists()
    else:
        step(folder, "silver", "--replace", monkeypatch=monkeypatch)
        copy_, = (folder / "copies").glob(f"{SILVER} */notebook-content.py")
        assert "# in Fabric" in copy_.read_text(encoding="utf-8") and str(copy_.parent) in capsys.readouterr().out
    assert ("# in Fabric" if stays == "the one of Fabric" else "# here") in there.items[SILVER]["text"] and there.said("job") == [SILVER]


@pytest.mark.parametrize("states, found", [([], True), (["Succeeded"], True), (["NotStarted", "Running", "Succeeded"], True), (["Failed"], False), (["Running"] * 99, False)])
def test_the_files_of_a_piece_as_fabric_gives_them(monkeypatch, states, found):
    """At once, or after preparing them. Nobody waits for a time that Fabric does not need, and nobody waits for ever."""
    asked, slept, given = [], [], {"definition": {"parts": [{"path": "definition/a.json", "payload": base64.b64encode(b"{}").decode("ascii")}]}}

    def run_now(*words):
        asked.append(words[3])
        if words[3].endswith("/getDefinition"):
            return 0, json.dumps({"status_code": 202, "headers": {"X-MS-Operation-Id": "O"}, "text": "(Empty)"} if states else {"status_code": 200, "headers": {}, "text": given})
        if words[3].endswith("/result"):
            return 0, json.dumps({"status_code": 200, "text": given} if states[:1] == ["Succeeded"] else {"status_code": 400, "text": {"errorCode": "OperationHasNoResult"}})
        return 0, json.dumps({"status_code": 200, "text": {"status": states[0] if len(states) == 1 else states.pop(0)}})
    monkeypatch.setattr(fabric, "run_now", run_now)
    monkeypatch.setattr(fabric.time, "sleep", slept.append)
    monkeypatch.setattr(fabric.time, "time", lambda: 1000 + sum(slept))
    assert fabric.definition("workspaces/W/items/I") == ({"definition/a.json": b"{}"} if found else None)
    assert asked[0] == "workspaces/W/items/I/getDefinition" and set(asked[1:]) <= {"operations/O", "operations/O/result"} and sum(slept) <= 60
    monkeypatch.setattr(fabric, "run_now", lambda *words: (0, json.dumps({"status_code": 403, "text": {"errorCode": "ItemIsProtected"}})))
    assert fabric.definition("workspaces/W/items/I") is None


@pytest.mark.parametrize("name, item", [("silver", SILVER), ("report", REPORT)])
def test_what_fabric_does_not_give_back_is_not_written_over(tmp_path, monkeypatch, capsys, name, item):
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    there.items[item]["text"] += "\n# in Fabric\n"
    if item == REPORT:
        draws(there)
    fails, before = [1, 1], state_of(folder)

    def refused(*words):
        return (1, "[InternalServerError] it could not") if words[0] == "api" and words[3].endswith("/getDefinition") and fails and fails.pop() else there.run_now(*words)
    monkeypatch.setattr(fabric, "run_now", refused)
    with pytest.raises(SystemExit, match="did not let this guide read .*, so nobody knows if somebody changed it there, and writing on it could lose that. Nothing was changed"):
        step(folder, name, monkeypatch=monkeypatch)
    assert state_of(folder) == before and not there.said("import") and not there.said("job")
    fails[:] = [1]
    if name == "silver":  # the second time that it asks, it can
        step(folder, name, monkeypatch=monkeypatch)
        assert "# in Fabric" in there.items[item]["text"] and "The change is kept" in capsys.readouterr().out
    else:
        with pytest.raises(SystemExit, match="cafe_report was changed in Fabric"):
            step(folder, name, monkeypatch=monkeypatch)
        fails[:] = [1] * 9
        step(folder, name, "--replace", monkeypatch=monkeypatch)
        assert CHART not in there.items[REPORT]["files"]


@pytest.mark.parametrize("item, name", [(REPORT, "report"), ("cafe_model.SemanticModel", "model")])
def test_what_somebody_did_in_the_report_or_the_model_is_not_lost(tmp_path, monkeypatch, capsys, item, name):
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    plan, files = json.loads((folder / "plan.json").read_text(encoding="utf-8")), there.items[item]["files"]
    table = "definition/tables/ventas_resumen.tmdl"
    if name == "report":
        draws(there)
    else:
        files[table] += b"\tmeasure mine = 1\n"
    plan["gold"]["measures"][0]["name"] = "Ventas netas"  # and then, another total
    definitions.write(folder / "plan.json", plan)
    there.leaves["gold"]["totals_in_gold"] = there.leaves["gold"]["totals_in_silver"] = {definitions.measure_column(plan, measure): value for measure, value in zip(plan["gold"]["measures"], (18751.9, 8806, 364))}
    for step_ in ("gold", "model", "report"):
        if step_ == name:
            break
        step(folder, step_, monkeypatch=monkeypatch)
    before, now = state_of(folder), copy.deepcopy(files)
    with pytest.raises(SystemExit, match="was changed in Fabric, after this guide wrote it. Nothing was changed now. This step writes it whole, so what they did there would go. ASK what they want"):
        step(folder, name, monkeypatch=monkeypatch)
    assert state_of(folder) == before and there.items[item]["files"] == now
    capsys.readouterr()
    step(folder, name, "--replace", monkeypatch=monkeypatch)
    saved, = (folder / "copies").glob(f"{item} *")
    assert f"A copy of how it was is in {saved}" in capsys.readouterr().out and {path: build.files_of(saved)[path] for path in now} == now
    assert b"Ventas netas" in b"".join(there.items[item]["files"].values()) and (CHART if name == "report" else table) in now
    step(folder, name, monkeypatch=monkeypatch)  # it is as the guide left it: it does not ask any more
    if name == "report":  # and their chart can go back
        page = "definition/pages/main/page.json"
        for path in (CHART, page):
            (folder / "fabric" / item / path).parent.mkdir(exist_ok=True)
            shutil.copy(saved / path, folder / "fabric" / item / path)
        step(folder, name, monkeypatch=monkeypatch)
        assert CHART in there.items[item]["files"] and b"Ventas netas" in b"".join(there.items[item]["files"].values()) and "Using your changes" in capsys.readouterr().out


@pytest.mark.parametrize("more", [0, 1, 2])
def test_a_report_says_the_totals_that_it_does_not_show(tmp_path, monkeypatch, capsys, more):
    """It shows four. The fifth was in gold and in the model, everything matched, and nobody saw it."""
    folder, there = built(tmp_path, monkeypatch, "report")
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    plan["gold"]["measures"] += [{"name": name, "sum": "precio"} for name in ("Con IVA", "Precio medio", "Otro")[:1 + more]]
    definitions.write(folder / "plan.json", plan)
    there.leaves["gold"]["totals_in_gold"] = there.leaves["gold"]["totals_in_silver"] = {definitions.measure_column(plan, measure): 7 for measure in plan["gold"]["measures"]}
    there.model = {f"[m{number}]": 7 for number in range(len(plan["gold"]["measures"]))} | {"[days]": 90}
    for name in ("gold", "model"):
        step(folder, name, monkeypatch=monkeypatch)
    capsys.readouterr()
    step(folder, "report", monkeypatch=monkeypatch)
    said, page = capsys.readouterr().out, b"".join(there.items[REPORT]["files"].values()).decode("utf-8")
    assert "a report with Ventas, Unidades, Líneas de venta, Con IVA" in said
    assert ("Not in it: " + ", ".join(("Precio medio", "Otro")[:more]) + ". The model has them" in said) == bool(more) and ("NOTE: the report has room for four" in said) == bool(more)
    assert "Con IVA" in page and "Precio medio" not in page and "Otro" not in page
    if more == 1:  # and what it says to do, does it
        plan["gold"]["measures"].insert(0, plan["gold"]["measures"].pop())
        definitions.write(folder / "plan.json", plan)
        for name in ("gold", "model", "report"):
            step(folder, name, monkeypatch=monkeypatch)
        said, page = capsys.readouterr().out, b"".join(there.items[REPORT]["files"].values()).decode("utf-8")
        assert "a report with Precio medio, Ventas, Unidades, Líneas de venta\n" in said and "Not in it: Con IVA. " in said and "Precio medio" in page and "Con IVA" not in page


def test_a_report_that_fabric_gives_in_its_own_way_is_asked_about_only_once(tmp_path, monkeypatch):
    """Today it gives them as they were sent. If that changes some day, one --replace is enough."""
    folder, there = built(tmp_path, monkeypatch, "pipeline")

    def in_its_way(item):
        files = fabric.definition(item)
        return files | {"definition/new.json": b"{}"} if "definition/pages/main/page.json" in files else files
    monkeypatch.setattr(build, "definition", in_its_way)
    with pytest.raises(SystemExit, match="cafe_report was changed in Fabric"):
        step(folder, "report", monkeypatch=monkeypatch)
    step(folder, "report", "--replace", monkeypatch=monkeypatch)
    there.orders.clear()
    step(folder, "report", monkeypatch=monkeypatch)
    assert not there.said("import")
    draws(there)
    with pytest.raises(SystemExit, match="cafe_report was changed in Fabric"):
        step(folder, "report", monkeypatch=monkeypatch)


def test_a_project_of_a_version_that_did_not_look_at_the_report(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    state = state_of(folder)
    del state["uploaded"], state["in_fabric"]["report"], state["in_fabric"]["model"]
    definitions.write(folder / "state.json", state)
    step(folder, "report", monkeypatch=monkeypatch)  # it is as it was sent: there is nothing to say
    assert not (folder / "copies").exists() and state_of(folder)["in_fabric"]["report"]
    definitions.write(folder / "state.json", state)
    draws(there)
    capsys.readouterr()
    for name in ("model", "report"):  # a model never comes back as it was sent
        step(folder, name, monkeypatch=monkeypatch)
        assert "This guide does not know if somebody changed" in capsys.readouterr().out
    assert (next((folder / "copies").glob(f"{REPORT} *")) / CHART).exists() and state_of(folder)["done"] == state["done"]


def test_a_cut_after_writing_a_notebook_and_before_its_mark(tmp_path, monkeypatch, capsys):
    """What Fabric has is what is here, although Fabric gives it with other line endings: there is nothing to ask, and nothing to keep a copy of."""
    folder, there = built(tmp_path, monkeypatch, "gold")
    state = state_of(folder)
    del state["in_fabric"]["silver_notebook"]
    definitions.write(folder / "state.json", state)
    capsys.readouterr()
    step(folder, "silver", monkeypatch=monkeypatch)
    assert "does not know" not in capsys.readouterr().out and not (folder / "copies").exists() and state_of(folder)["in_fabric"]["silver_notebook"]


def test_what_the_computer_leaves_in_a_folder_is_not_a_change(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, "gold")
    here = folder / "fabric" / SILVER
    (here / "desktop.ini").write_bytes(b"[.ShellClassInfo]")
    (here / ".DS_Store").write_bytes(b"\0\0\0\1Bud1")
    notebook = here / "notebook-content.py"
    notebook.write_bytes(notebook.read_bytes().replace(b"\n", b"\r\n"))
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    plan["tables"]["ventas"]["key"] = []
    definitions.write(folder / "plan.json", plan)
    before = there.items[SILVER]["text"]
    step(folder, "silver", monkeypatch=monkeypatch)
    assert "Using your changes" not in capsys.readouterr().out and there.items[SILVER]["text"] != before and not (here / "desktop.ini").exists()
    (here / "desktop.ini").write_bytes(b"[.ShellClassInfo]")
    notebook.write_bytes(notebook.read_bytes() + b"# mine\n")
    step(folder, "silver", monkeypatch=monkeypatch)
    assert "Using your changes" in capsys.readouterr().out and "# mine" in there.items[SILVER]["text"] and not (here / "desktop.ini").exists()  # fab would upload it too


def test_the_mark_of_an_earlier_version_is_the_same(tmp_path):
    """If not, every piece of the projects that are already there would look as if somebody had changed it."""
    for name, content in {"definition/b.json": b'{"a": 1}\n', "definition/a.tmdl": "año\n".encode(), "logo.png": b"\x89PNG\r\n\x1a\n", ".platform": b"{}\n"}.items():
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_bytes(content)
    before = hashlib.sha256(b"".join(file.read_bytes() for file in sorted(tmp_path.rglob("*")) if file.is_file())).hexdigest()
    assert build.mark(tmp_path) == before


@pytest.mark.parametrize("name", ["silver", "pipeline"])
def test_the_reason_of_the_last_time_does_not_hide_the_one_of_this_time(tmp_path, monkeypatch, capsys, name):
    folder, there = built(tmp_path, monkeypatch, name)
    there.checks["error_silver.txt"], there.story = "SparkDateTimeException: '31/02/2026' in the column fecha", ["Failed"]
    api = there.api

    def refused(audience, path):
        found = api(audience, path)
        return found | {"failureReason": {"message": "You have hit a spark compute limit"}} if found.get("status") == "Failed" else found
    there.api = refused
    with pytest.raises(SystemExit) as ending:  # the data is right now, but the capacity is full: the notebook does not reach its first cell
        step(folder, name, monkeypatch=monkeypatch)
    assert "did not finish well.\nYou have hit a spark compute limit" in ending.value.code and "31/02/2026" not in ending.value.code
    there.leaves = {"silver": {}}

    def fails(audience, path):
        there.checks["error_silver.txt"] = "KeyError: 'fecha'"  # and this one is its own
        return refused(audience, path)
    there.api = fails
    with pytest.raises(SystemExit, match="did not finish well.\nReason in silver: KeyError: 'fecha'"):
        step(folder, name, monkeypatch=monkeypatch)
    assert state_of(folder)["done"] == build.STEPS[:build.STEPS.index(name)] and "running" not in state_of(folder)


def change(folder, **more):
    """The plan, with something changed by hand: a function for each part."""
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    for part, how in more.items():
        how(plan[part])
    definitions.write(folder / "plan.json", plan)
    return plan


def says(folder, capsys):
    """What status says that goes now."""
    capsys.readouterr()
    build.status(build.Project(folder))
    return re.search(r"next step: (.*)", capsys.readouterr().out).group(1)


OLD = "again: it was done before the last change, and what it has is from then"


def test_what_was_done_before_a_change_is_done_again(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    step(folder, "pipeline", monkeypatch=monkeypatch)
    built_ = "none, the project is built"
    assert says(folder, capsys) == built_

    # the key was wrong
    change(folder, tables=lambda tables: tables["ventas"].update(key=["id_venta", "fecha"]))
    assert says(folder, capsys) == f"silver, {OLD}"
    with pytest.raises(SystemExit, match="the step 'silver' goes first: it was done before the last change, and what it has is from then. Nothing was changed"):
        step(folder, "pipeline", monkeypatch=monkeypatch)  # it would use the notebook that there is, with the other key
    step(folder, "silver", monkeypatch=monkeypatch)
    assert f"next step: gold, {OLD}. Show this result" in capsys.readouterr().out and says(folder, capsys) == f"gold, {OLD}" and state_of(folder)["done"] == build.STEPS
    for name in ("model", "report"):
        with pytest.raises(SystemExit, match="the step 'gold' goes first: it was done before the last change"):
            step(folder, name, monkeypatch=monkeypatch)
    step(folder, "gold", monkeypatch=monkeypatch)
    assert says(folder, capsys) == built_  # the model reads the table where it is, and it has the same columns

    # a new file
    there.orders.clear()
    step(folder, "bronze", monkeypatch=monkeypatch)
    assert "next step: pipeline, again: it makes silver and gold with what bronze has now. Show this result" in capsys.readouterr().out
    with pytest.raises(SystemExit, match="the step 'silver' goes first"):
        step(folder, "gold", monkeypatch=monkeypatch)
    there.leaves["gold"] = copy.deepcopy(there.leaves["gold"])
    there.leaves["gold"]["totals_in_gold"]["total_ventas"] = there.leaves["gold"]["totals_in_silver"]["total_ventas"] = there.model["[m0]"] = 20000.0
    step(folder, "pipeline", monkeypatch=monkeypatch)
    assert says(folder, capsys) == built_ and state_of(folder)["totals"]["Ventas"] == 20000.0 and there.said("job") == [RUNS["bronze"], RUNS["pipeline"]]
    step(folder, "model", monkeypatch=monkeypatch)
    assert "Ventas: 20000.0 in the model, 20000.0 in gold. Match: yes" in capsys.readouterr().out

    # another total
    plan = change(folder, gold=lambda gold: gold["measures"].append({"name": "Pedidos", "count": True}))
    sums = {definitions.measure_column(plan, measure): value for measure, value in zip(plan["gold"]["measures"], (18751.9, 8806, 364, 364))}
    there.leaves["gold"], there.model = there.leaves["gold"] | {"totals_in_silver": sums, "totals_in_gold": sums}, {"[m0]": 18751.9, "[m1]": 8806, "[m2]": 364, "[m3]": 364, "[days]": 90}
    for name in ("gold", "model", "report"):
        assert says(folder, capsys) == f"{name}, {OLD}"
        step(folder, name, monkeypatch=monkeypatch)
    assert says(folder, capsys) == built_


@pytest.mark.parametrize("name", ["bronze", "silver", "gold"])
def test_the_numbers_of_the_last_time_are_not_the_ones_of_a_run_that_was_cancelled(tmp_path, monkeypatch, capsys, name):
    """Fabric says that a notebook was completed also when somebody cancelled it there while it was starting."""
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    leaves, there.leaves = there.leaves, {}
    capsys.readouterr()
    with pytest.raises(SystemExit, match=f"{RUNS[name].partition('.')[0]} ended without leaving its numbers. Usually, somebody cancelled it in Fabric: do this step again"):
        step(folder, name, monkeypatch=monkeypatch)
    assert "Match" not in capsys.readouterr().out and says(folder, capsys) == f"{name}, {OLD}"
    there.leaves = leaves
    step(folder, name, monkeypatch=monkeypatch)
    assert there.said("job") == [RUNS[name]] * 2 and state_of(folder).get("old", []) == {"bronze": ["silver", "gold"], "silver": ["gold"]}.get(name, [])


@pytest.mark.parametrize("name, then", [("bronze", "pipeline, again: it makes silver and gold with what bronze has now"), ("silver", f"gold, {OLD}"), ("gold", "none, the project is built")])
def test_a_step_that_fails_when_it_is_done_again(tmp_path, monkeypatch, capsys, name, then):
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    step(folder, "pipeline", monkeypatch=monkeypatch)
    there.story = ["Failed"]
    with pytest.raises(SystemExit, match="did not finish well"):
        step(folder, name, monkeypatch=monkeypatch)
    assert says(folder, capsys) == (f"{name}, {OLD}" if name != "silver" else "pipeline, again: it makes silver and gold with what bronze has now")
    there.story = ["Completed"]
    step(folder, name, monkeypatch=monkeypatch)
    assert says(folder, capsys) == then and state_of(folder)["done"] == build.STEPS


def test_a_project_of_an_earlier_version_is_not_out_of_date(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    state = state_of(folder)
    del state["old"], state["made"]
    definitions.write(folder / "state.json", state)
    change(folder, gold=lambda gold: gold["measures"].pop())
    assert says(folder, capsys) == "pipeline"
    step(folder, "gold", monkeypatch=monkeypatch)
    assert says(folder, capsys) == "pipeline"  # nobody knows how the other two were made


def test_without_its_lakehouse_nothing_is_done(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    old = state_of(folder)["items"]["lakehouse"]
    del there.items["cafe_data.Lakehouse"]
    for name in ("silver", "gold", "model", "report", "pipeline"):
        with pytest.raises(SystemExit, match="the lakehouse of this project is not there any more. Remove the project and build it again"):
            step(folder, name, monkeypatch=monkeypatch)
    assert not there.said("import") and not there.said("job")
    step(folder, "bronze", monkeypatch=monkeypatch)
    assert state_of(folder)["done"] == ["bronze"] and says(folder, capsys) == "silver" and state_of(folder)["items"]["lakehouse"] != old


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


def test_a_file_that_changes_while_bronze_is_running(tmp_path, monkeypatch, capsys):
    """The person corrects the file, with the same name and the same plan: the numbers of that run are the ones of the old file."""
    folder, there = new_project(tmp_path, monkeypatch)
    file = tmp_path / "ventas.csv"
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    shutil.copy(plan["tables"]["ventas"]["from"], file)
    plan["tables"]["ventas"]["from"] = str(file)
    definitions.write(folder / "plan.json", plan)
    run = left(folder, there, "bronze", monkeypatch, capsys)
    file.write_bytes(file.read_bytes().rstrip().rpartition(b"\n")[0] + b"\n")  # one sale less
    with pytest.raises(SystemExit, match="the plan or its files have changed after it started. Nothing was changed"):
        step(folder, "bronze", monkeypatch=monkeypatch)
    ended(there, run, "bronze")
    there.rows["bronze/ventas"] = 370
    step(folder, "bronze", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert there.said("job") == [RUNS["bronze"]] and "when no command was waiting" not in said and "ventas: 370 rows in the source, 370 in bronze. Match: yes" in said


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
    assert "Writing the model, cafe_model" in capsys.readouterr().out


@pytest.mark.parametrize("to, how, orders, asked", [
    ("warehouse", "ready at once", 1, 1), ("warehouse", "ready later", 1, 4), ("sqldatabase", "never the same", 2, 11), ("warehouse", "it fails", 2, 11), ("lakehouse", "never the same", 1, 1), ("lakehouse", "it fails", 1, 1), ("lakehouse", "seen later", 1, 4), ("lakehouse", "never seen", 2, 11)])
def test_the_model_always_ends_with_its_answer(tmp_path, monkeypatch, capsys, to, how, orders, asked):
    """The model reads a copy of the warehouse, and it can be late. In a lakehouse, a table that has just been made takes some minutes to be seen. But both are waited for only some minutes, whatever number of commands they take."""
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
            there.model = right if how in ("ready at once", "seen later") or how == "ready later" and len(refreshes) > 3 else right | {"[m0]": 20000.0}
        if "$top=1" in path and (how == "never seen" or how == "seen later" and len(refreshes) < 4):
            return {"value": [{"status": "Failed", "serviceExceptionJson": json.dumps({"errorDescription": "We cannot refresh this semantic model because one or multiple source tables either do not exist or access was denied."})}]}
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
        assert f"NOT FINISHED YET, and nothing is wrong: {'the model does not see its new table yet' if how == 'never seen' else 'the copy that the model reads is not ready yet'}." in said
    assert order == orders and len(refreshes) <= asked and there.said("import") == [MAKES["model"]]
    if how in ("it fails", "never seen"):
        assert f"the model could not read the table: {'ModelRefreshFailed' if how == 'it fails' else ''}" in ending and "running" not in state_of(folder)
    else:
        assert not ending and said.count("Match: yes") == (2 if how == "never the same" else 3) and said.count("Match: NO, something is wrong") == (how == "never the same")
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
    lists = iter([[], runs[1:]])  # and for a moment it can be missing there
    monkeypatch.setattr(project, "runs", lambda kind: next(lists, runs))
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
    busy[:], taken, project.state["done"] = [False], [True, True, False], ["whole"]

    def also_in_use(path, content):  # the same, with the new one that is written first
        if taken.pop(0):
            raise PermissionError
        return write(path, content)
    monkeypatch.setattr(definitions, "write", also_in_use)
    project.save()
    assert state_of(folder)["done"] == ["whole"]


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
