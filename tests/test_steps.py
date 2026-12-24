"""The steps of the first guide, with a Fabric that lives in memory: what each one says and does, and what the same command does if the one before was cut."""
import contextlib
import copy
import json
import shutil
import sys
import threading

import pytest

import build
import definitions
import fabric
import incremental
from conftest import begin
from fake_fabric import FakeFabric
from test_incremental import example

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
    """What nobody expects: the window is closed, or the computer goes off."""


class Cutter:
    """It cuts a command in one of the times that it asks Fabric something: before the question arrives, after its answer was lost, or before, with an
    order that arrives late, because the fab that carries it goes on without its command. From then on, nothing of that command arrives anywhere."""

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
            if self.how == "late" and words[0] in ("mkdir", "import", "job"):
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


def every_cut(folder, there, how, command, monkeypatch, capsys, story=("NotStarted", "InProgress", "Completed")):
    """A command cut in each one of its questions, and then the same command, whole. After each time, what the second one said, and where the first was cut."""
    monkeypatch.setattr(incremental, "alive", lambda process: False)
    monkeypatch.setattr(fabric, "alive", lambda process: False)
    fields = ("items", "runs", "checks", "there", "files", "way_in", "events", "sendings", "asked")
    before, on_disk, when = {field: copy.deepcopy(getattr(there, field)) for field in fields}, folder.parent / "at the start", 0
    shutil.copytree(folder, on_disk)
    while True:
        when += 1
        for field, value in before.items():
            setattr(there, field, copy.deepcopy(value))
        there.orders, there.story = [], list(story)
        shutil.rmtree(folder)
        shutil.copytree(on_disk, folder)
        shutil.rmtree(fabric.OPEN, ignore_errors=True)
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
    shutil.rmtree(on_disk)
    assert when > 3


@pytest.mark.parametrize("how", ["before", "after", "late"])
@pytest.mark.parametrize("name", build.STEPS)
def test_cut_at_any_moment_the_same_command_ends_the_work(tmp_path, monkeypatch, capsys, name, how):
    folder, there = built(tmp_path, monkeypatch, name)
    for said, where in every_cut(folder, there, how, lambda: step(folder, name, monkeypatch=monkeypatch), monkeypatch, capsys):
        state = state_of(folder)
        assert state["done"] == build.STEPS[:build.STEPS.index(name) + 1] and not {"running", "creating", "creating_since"} & set(state), where
        assert sum(map(len, there.runs.values())) == (name in RUNS), where  # one run, and not two
        assert {f"{state['names'][kind]}.{build.KINDS[kind]}": number for kind, number in state["items"].items()} == {item: facts["id"] for item, facts in there.items.items()}, where
        assert "NO, something is wrong" not in said and said.count("Match: yes") == {"bronze": 2, "gold": 2, "model": 2}.get(name, 0), where


