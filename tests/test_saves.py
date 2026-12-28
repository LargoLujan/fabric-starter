"""Versions of a project: save one, see what changed, go back to it, and upload them. The Git is the real one, in the folder of each test, and Fabric lives in memory. The data are the ones of
the coffee, whose numbers come out of its files: a piece that did not go back, or a load that nobody did, is seen in them."""
import copy
import functools
import itertools
import json
import pathlib
import re
import runpy
import shutil
import subprocess
import sys

import pytest

import build
import care
import definitions
import dress
import fabric
import fake_fabric
import incremental
import live
import saves
from coffee import LAYERS, Coffee
from conftest import begin
from fake_fabric import FakeFabric
from test_apply_run import load
from test_coffee import until_the_second_day
from test_live_steps import do, with_live
from test_production import COPY, another_total, deploy, everything, two
from test_rules import COFFEE as RULES
from test_rules import put, with_rules
from test_same_as_before import whole
from test_steps import Cut, Cutter, as_it_is_now, deletes, new_project, state_of, step

ROOT = pathlib.Path(__file__).resolve().parents[1]
ORDERS = {"versions.py": ("look", "save", "history", "show"), "restore.py": ("back",), "upload.py": ("upload",)}
SAID = {"es": ("Todo funciona: 19.004,1", "Como estaba antes de volver a la versión 1", "Vuelve a la versión 1"),  # the names that the versions have in the video
        "en": ("Everything works: 19,004.1", "How it was before going back to version 1", "Back to version 1")}
TAX = {"es": ('["total_ventas", "(`unidades` * `precio`)"]', '["total_ventas", "(`unidades` * `precio` * 1.10)"]'),  # the change of the video: somebody puts it in gold, in Fabric itself
       "en": ('["total_sales", "(`units` * `price`)"]', '["total_sales", "(`units` * `price` * 1.10)"]')}
ADDRESS = "https://github.com/tu-usuario/ventas-cafe"
IS_PUBLIC = saves.is_public  # the tests that upload do not ask: the folder that plays the part of GitHub can be read by anybody
SIX = ["cafe_1_bronze", "cafe_2_silver", "cafe_3_gold", "cafe_model", "cafe_report", "cafe_pipeline"]


@pytest.fixture
def say(git, monkeypatch, capsys):
    """A command of the guide, as the person runs it, and all that it says, also why it stopped."""
    def run(folder, command, *more):
        begin(monkeypatch)
        monkeypatch.setattr(sys, "argv", ["versions.py", command, str(folder), *more])
        capsys.readouterr()
        try:
            saves.main(*[order for orders in ORDERS.values() for order in orders])
        except SystemExit as ending:
            return capsys.readouterr().out + str(ending)
        return capsys.readouterr().out
    return run


READY = {}


def ready(tmp_path, monkeypatch, **more):
    """The coffee on its second day, as until_the_second_day leaves it. It is made once, and each test has its own copy: its folder, what there is in its Fabric, and its numbers."""
    if not (made := READY.get(key := str(more))):
        made = READY[key] = until_the_second_day(tmp_path / "ready", monkeypatch, **more)
    before, there, coffee, folder = made[1], FakeFabric(monkeypatch), object.__new__(Coffee), shutil.copytree(made[0], tmp_path / "cafe")
    text = (folder / "state.json").read_text(encoding="utf-8")
    (folder / "state.json").write_text(text.replace(json.dumps(str(made[0]))[1:-1], json.dumps(str(folder))[1:-1]), encoding="utf-8")  # the copies of the files that arrived
    vars(there).update(copy.deepcopy({name: value for name, value in vars(before).items() if name not in ("areas", "wait", "leaves", "model")}))
    vars(coffee).update({name: value if name == "area" else copy.deepcopy(value) for name, value in vars(made[2]).items()} | {"folder": folder, "area": there})
    there.leaves, there.model = {layer: functools.partial(coffee.left, layer) for layer in LAYERS}, coffee.answers
    there.orders.clear()
    return folder, there, coffee


def gitted(folder, *words):
    """What the Git of the person says in a folder: the one of VS Code, for example."""
    return subprocess.run([shutil.which("git"), "-C", str(folder), *words], capture_output=True, check=True).stdout.decode("utf-8")


def changed(there, lang="es", first=False):
    """Somebody puts the tax in the sales, in Fabric itself, or takes it out again. first: in a project of the first guide, whose gold is written in another way."""
    right, wrong = [f'F.sum(F.expr({json.dumps(json.loads(one)[1])})).alias("{json.loads(one)[0]}")' for one in TAX[lang]] if first else TAX[lang]
    gold, right, wrong = there.items["cafe_3_gold.Notebook"], *[f"    {one},\n" if first else one for one in (right, wrong)]
    right, wrong = (right, wrong) if right in gold["text"] else (wrong, right)
    assert gold["text"].count(right) == 1
    gold["text"] = gold["text"].replace(right, wrong)


def names(folder):
    return [one["message"] for one in saves.versions(folder)]


# ---------------------------------------------------------------- the coffee, as in the video

@pytest.mark.parametrize("lang, to", [("es", "lakehouse"), ("en", "lakehouse"), ("es", "warehouse"), ("en", "sqldatabase")])
def test_the_story_of_the_coffee(say, tmp_path, monkeypatch, capsys, lang, to):
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch, lang=lang, to=to)
    friday, before = coffee.totals(), everything(folder)
    sales = f"{friday[0]:,.1f}" if lang == "en" else f"{friday[0]:,.1f}".translate(str.maketrans(",.", ".,"))
    assert SAID[lang][0].endswith(f": {sales}")  # the number of the video is the one of the files
    there.orders.clear()

    said = say(folder, "look")
    assert said.startswith("This project has no versions yet. The first one would have the code of its 6 pieces, as Fabric has it now, and the plan") and "ASK: what name do they want for it?" in said
    assert "Nothing changes in Fabric. Not in it: the data, the permissions, the people of each role and the schedules." in said and all(name in said for name in SIX)
    assert not (folder / ".git").exists() and everything(folder) == before and not there.orders

    said = say(folder, "save", "--message", SAID[lang][0])
    assert f'Version 1, saved: 6 pieces and the plan. "{SAID[lang][0]}"' in said and f"It is in {folder}, which is now a repository of Git. Nothing has changed in Fabric." in said
    assert "It is signed by fabric-starter, fabric-starter@localhost, which is nobody" in said and "Not in it: the data" in said and not there.orders
    assert {name: content for name, content in everything(folder).items() if not name.startswith(".git")} == before  # it only adds its own files
    assert "Nothing has changed since version 1" in say(folder, "look")

    changed(there, lang)  # on Monday
    coffee.run(full=True)
    monday = coffee.totals()
    assert monday == [20904.51, *friday[1:]]
    before, said = everything(folder), say(folder, "look")
    assert everything(folder) == before
    assert re.search(rf'SINCE version 1, "{re.escape(SAID[lang][0])}", of \d{{4}}-\d\d-\d\d \d\d:\d\d: 1 piece of 6 is different', said)
    assert re.search(r"cafe_3_gold \(Notebook\): it was changed in Fabric itself, by hand\. 1 line\n  cell \d+, line \d+\n    before: SUMS = (.*)\n    now:    SUMS = (.*)\n", said).groups() == tuple(
        re.search(r"^SUMS = (.*)$", there.items["cafe_3_gold.Notebook"]["text"].replace(TAX[lang][1], one), re.MULTILINE).group(1) for one in TAX[lang])
    assert f"The same as in version 1: {', '.join(name for name in ['cafe_1_bronze', 'cafe_2_silver', 'cafe_pipeline', 'cafe_model', 'cafe_report'])}" in said
    assert f"Who did it is not known here. Fabric says it, in the notebook itself, in the button History. cafe_3_gold: https://app.fabric.microsoft.com/groups/{there.number}/synapsenotebooks/" in said
    assert "ASK: do they want to save it as a new version (save), or to go back to version 1 (back)?" in said and not there.orders and len(names(folder)) == 1

    said = say(folder, "back", "--to", "1")
    assert "Version 2, saved: how it is now, before going back." in said and "Version 3, saved: back to version 1." in said
    assert "DONE: in Fabric, as in version 1, and read again there: cafe_3_gold. No piece was deleted.\nHow it was a moment ago is not lost: it is version 2.\nThe data has not changed" in said
    assert "NEXT: ASK if they want to do it now: a full load: run --full, of the new-data guide (/fabric-starter:new-data). A normal load looks for new rows and, if there are none, it leaves gold as it is." in said
    assert "WARNING" not in said and there.said("import") == ["cafe_3_gold.Notebook"] and [order[0] for order in there.orders] == ["import"]
    coffee.run()  # the one of the night: there is nothing new, and gold stays
    assert coffee.totals() == monday
    build.status(build.Project(folder))
    assert "next step: with the new-data guide (/fabric-starter:new-data): a full load is missing. The notebooks have changed" in capsys.readouterr().out
    said = say(folder, "look")  # another day, in a new conversation: the report says the other number, and no piece has changed
    assert "Nothing has changed since version 3" in said and "NOTE: the data was not made with this code yet, so the report can show other numbers. ASK if they want to do it now, with the new-data guide (/fabric-starter:new-data): a full load is missing" in said

    load(folder, "--full", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert coffee.totals() == friday and said.count("Match: yes") == 6 and "NO, something is wrong" not in said
    build.status(build.Project(folder))
    assert "next step: none, the project is built" in capsys.readouterr().out

    said = say(folder, "history")
    assert re.fullmatch(r"THE VERSIONS OF Cafe\n1 · [\d: -]{16} · (.*)\n    the first one: 6 pieces and the plan\n2 · [\d: -]{16} · (.*)\n    changed: cafe_3_gold\n3 · [\d: -]{16} · (.*)\n    changed: cafe_3_gold\n\n"
                        r"If something has changed in Fabric since the last one, look says it\. Not in any of them: the data, .*\n", said).groups() == SAID[lang]
    said = say(folder, "show", "--version", "2")  # the change of the tax is not lost
    assert SAID[lang][1] in said and TAX[lang][0] in said and TAX[lang][1] in said and re.search(r"\nIn Git: [0-9a-f]{40}\n", said)
    assert "Nothing has changed since version 3" in (said := say(folder, "look")) and "NOTE" not in said and coffee.totals() == friday


def test_what_there_is_in_a_version(say, tmp_path, monkeypatch, capsys):
    """The page of GitHub, as in the video: each thing with the name of the version that changed it for the last time."""
    folder, there, coffee = ready(tmp_path, monkeypatch)
    say(folder, "save", "--message", SAID["es"][0])
    changed(there)
    say(folder, "back", "--to", "1")
    assert [gitted(folder, "log", "-1", "--format=%s", "--", place).strip() for place in ("fabric", "plan.json")] == [SAID["es"][2], SAID["es"][0]]
    files = gitted(folder, "ls-tree", "-r", "--name-only", "HEAD").split("\n")[:-1]
    assert [name for name in files if not name.startswith("fabric/")] == [".gitattributes", ".gitignore", "plan.json"]
    assert {name.split("/")[1] for name in files if name.startswith("fabric/")} == {"pieces.json", *there.items} - {"cafe_data.Lakehouse"}
    assert gitted(folder, "show", "HEAD~2:fabric/cafe_3_gold.Notebook/notebook-content.py") == there.items["cafe_3_gold.Notebook"]["text"]  # as Fabric has it
    assert not gitted(folder, "status", "--porcelain") and gitted(folder, "branch", "--show-current").strip() == "main"  # in VS Code there is nothing left to do
    assert set(gitted(folder, "log", "--format=%an|%ae|%cn|%ce").split()) == {"fabric-starter|fabric-starter@localhost|fabric-starter|fabric-starter@localhost"}


# ---------------------------------------------------------------- in the middle, twice, and with somebody else

def test_the_same_order_again_does_nothing_twice(say, tmp_path, monkeypatch):
    folder, there, _ = ready(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    assert 'Version 1 is already saved: "One". Nothing has changed since then.' in say(folder, "save", "--message", "One")
    assert re.search(r'Nothing has changed since version 1, "One", of .*, so there is nothing to save\.', say(folder, "save", "--message", "Another name"))
    assert "It is already as in version 1: nothing was changed, and nothing was saved." in say(folder, "back", "--to", "1") and names(folder) == ["One"]
    changed(there)
    say(folder, "back", "--to", "1")
    there.orders.clear()
    before = everything(folder)
    assert "It is already as in version 1" in say(folder, "back", "--to", "1") and everything(folder) == before and not there.orders and len(names(folder)) == 3


def rmtree(place, *more, real=shutil.rmtree, **others):
    """What Git writes can only be read, and Windows does not delete it like that."""
    for file in pathlib.Path(place).glob(".git/objects/**/*"):
        file.chmod(0o700)
    real(place, *more, **others)


@pytest.mark.parametrize("how", ["before", "after", "late"])
def test_cut_at_any_moment_the_same_back_goes_on(say, tmp_path, monkeypatch, how):
    """The computer is switched off, or the network goes: before Fabric gets a question, after its answer was lost, and with an order that arrives late."""
    folder, there, _ = ready(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    right, asked = there.items["cafe_3_gold.Notebook"]["text"], []
    changed(there)
    monkeypatch.setattr(shutil, "rmtree", rmtree)
    with as_it_is_now(folder, there, monkeypatch, ["Completed"]) as again:
        monkeypatch.setattr(fabric, "run_now", lambda *words: asked.append(words[0]) or there.run_now(*words))
        say(folder, "back", "--to", "1")
        for when in (1, *range(asked.index("import"), len(asked) + 1)):  # until then it only looks: a cut there leaves nothing
            again()
            cutter = Cutter(there, folder, when, how)
            monkeypatch.setattr(fabric, "run_now", cutter)
            with pytest.raises(Cut):
                say(folder, "back", "--to", "1")
            shutil.rmtree(folder)
            (tmp_path / "as it was").rename(folder)
            monkeypatch.setattr(fabric, "run_now", cutter.next_command)
            said, state = say(folder, "back", "--to", "1"), state_of(folder)
            where = f"cut {how} its question {when} of {len(asked)}: {said}"
            assert names(folder) == ["One", *SAID["es"][1:]] and "Version 3, saved: back to version 1." in said and "STOPPED" not in said and not (folder / "loading.lock").exists(), where
            assert there.items["cafe_3_gold.Notebook"]["text"] == right and state["first_load"] == {"full": True, "started": False} and set(there.said("import")) == {"cafe_3_gold.Notebook"}, where
            assert build.Project(folder).out_of_date() == [] and not {"back", "writing", "creating"} & set(state) and not (folder / "copies").exists(), where


@pytest.mark.parametrize("order, count", [(("save", "--message", "One"), 1), (("back", "--to", "1"), 3)])
def test_cut_between_two_orders_of_git(say, tmp_path, monkeypatch, order, count):
    """A version is there whole, or it is not there. And the same order, again, does not save it twice."""
    folder, there, _ = ready(tmp_path, monkeypatch)
    if count == 3:
        say(folder, "save", "--message", "One")
        changed(there)
    monkeypatch.setattr(shutil, "rmtree", rmtree)
    real, asked, twice = saves.git, [], 0
    with as_it_is_now(folder, there, monkeypatch, ["Completed"]) as again:
        monkeypatch.setattr(saves, "git", lambda *words, **more: asked.append(words[1]) or real(*words, **more))
        say(folder, *order)
        for when in [when for when, what in enumerate(asked) if what in ("init", "symbolic-ref", "config", "fast-import", "read-tree", "update-index")]:  # just before each one of the orders that write something
            again()
            left = iter(range(when))

            def cut(*words, **more):
                if next(left, None) is None:
                    raise Cut
                return real(*words, **more)
            monkeypatch.setattr(saves, "git", cut)
            with pytest.raises(Cut):
                say(folder, *order)
            monkeypatch.setattr(saves, "git", real)
            said = say(folder, *order)
            assert len(names(folder)) == count and "STOPPED" not in said and not gitted(folder, "status", "--porcelain"), f"cut before {asked[when:when + 1]}: {said}"
            twice += "already" in said.replace("already as it has to be", "")
    assert twice  # in some of them, the version was already there


def test_what_waits_for_a_back_that_was_cut(say, tmp_path, monkeypatch, capsys):
    folder, there, _ = ready(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    changed(there)
    say(folder, "save", "--message", "Two")
    monkeypatch.setattr(build.Project, "upload_as_is", lambda *words: (_ for _ in ()).throw(Cut()))
    with pytest.raises(Cut):
        say(folder, "back", "--to", "1")
    (folder / "loading.lock").unlink(missing_ok=True)
    goes = "back --to 1, with the save-versions guide (/fabric-starter:save-versions): it goes on from where it was"
    for order in (lambda: step(folder, "gold", monkeypatch=monkeypatch), lambda: load(folder, monkeypatch=monkeypatch), lambda: incremental.arrive(folder, None, None, 3), lambda: incremental.apply(folder)):
        with pytest.raises(SystemExit, match=re.escape(f"STOPPED: going back to version 1 was cut before it ended. Nothing was done now. Do first {goes}")):
            order()
    assert f"Do first {goes}" in say(folder, "save", "--message", "Three") and "Do first back --to 1: it goes on from where it was. Then, back --to 2." in say(folder, "back", "--to", "2")
    assert f"NEXT: {goes}. It needs no new yes" in say(folder, "look")
    build.status(build.Project(folder))
    said = capsys.readouterr().out
    assert f"next step: going back to version 1 did not finish: some pieces are as that day, and others are not. Do {goes}\n" in said and "What can come" not in said


def test_what_somebody_did_after_the_cut_is_not_lost(say, tmp_path, monkeypatch):
    """Between the cut and the same order again there can be days, and people. No version has what they did: there is a copy of it before anything is written over it. And what would go in the last version is looked at too."""
    folder, there, _ = ready(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    of_the_care(folder, there)
    changed(there)
    with monkeypatch.context() as cutting:
        cutting.setattr(build.Project, "upload_as_is", lambda *words: (_ for _ in ()).throw(Cut()))
        with pytest.raises(Cut):
            say(folder, "back", "--to", "1")
    (folder / "loading.lock").unlink(missing_ok=True)
    there.orders.clear()
    notebook = there.items[next(name for name in there.items if name.startswith("cafe_") and name.split(".")[0] not in SIX and name.endswith(".Notebook"))]
    good, notebook["text"] = notebook["text"], notebook["text"] + '\nclave_api = "Caf3-Solo-1"\n'
    said = say(folder, "back", "--to", "1")
    assert "STOPPED: nothing was saved, and nothing was changed." in said and "Caf3" not in said and not there.said("import") and len(names(folder)) == 2, said
    notebook["text"] = good
    theirs = {name: there.items[name]["text"].replace(old, new, 1) for name, old, new in (("cafe_2_silver.Notebook", "\nimport json", "\nimport json, time"), ("cafe_3_gold.Notebook", "1.10", "1.21"))}
    for name, now in theirs.items():
        assert there.items[name]["text"] != now
        there.items[name]["text"] = now
    said = say(folder, "back", "--to", "1")
    copies = {place.parent.name.split(" ")[0]: place.read_text(encoding="utf-8") for place in (folder / "copies").glob("*/notebook-content.py")}
    assert copies == theirs and "Version 3, saved: back to version 1." in said and names(folder) == ["One", *SAID["es"][1:]] and set(there.said("import")) == set(theirs), said
    assert all(f"NOTE: {name.split('.')[0]} is not as it was when this was cut." in said for name in theirs), said


def test_another_program_has_the_plan_open(say, tmp_path, monkeypatch):
    """OneDrive, or an antivirus: for a moment, or until somebody closes it. Nothing is lost, and the same order goes on."""
    folder, there, _ = ready(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    changed(there)
    waits, real, left = [], pathlib.Path.replace, [PermissionError(13, "in use")] * 5

    def replace(self, target):
        if pathlib.Path(target).name == "plan.json" and left:
            raise left.pop()
        return real(self, target)
    monkeypatch.setattr(pathlib.Path, "replace", replace)
    monkeypatch.setattr(saves.time, "sleep", waits.append)
    assert "STOPPED: plan.json could not be written: another program of this computer has it open. Close it, and do this again" in say(folder, "back", "--to", "1") and len(waits) == 3
    assert "Version 3, saved: back to version 1." in say(folder, "back", "--to", "1") and not left and names(folder) == ["One", *SAID["es"][1:]]


def test_two_windows(say, tmp_path, monkeypatch):
    folder, there, _ = ready(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    changed(there)
    monkeypatch.setattr(incremental, "alive", lambda process: True)
    before = everything(folder)
    for other in ("save", "back", "load", "apply"):
        (folder / "loading.lock").write_text(f"1 {other}\n", encoding="utf-8")
        for order in (("save", "--message", "Two"), ("back", "--to", "1"), ("upload", "--to", ADDRESS)):
            assert f"STOPPED: another {other} of this project started at" in say(folder, *order)
        (folder / "loading.lock").unlink()
    assert everything(folder) == before and len(names(folder)) == 1


# ---------------------------------------------------------------- going back in other projects

@pytest.mark.parametrize("gone, again", [("cafe_3_gold.Notebook", ["cafe_3_gold.Notebook", "cafe_pipeline.DataPipeline"]), ("cafe_model.SemanticModel", ["cafe_model.SemanticModel", "cafe_report.Report"]), ("cafe_pipeline.DataPipeline", ["cafe_pipeline.DataPipeline"])])
def test_a_piece_that_somebody_deleted(say, tmp_path, monkeypatch, gone, again):
    """It is made again, with another id, and so are the pieces that have it inside. What did not come back with it is said, also if the order is cut before it ends."""
    monkeypatch.setattr(fake_fabric, "kept", lambda name, files, workspace: files)
    folder, there, _ = until_the_second_day(tmp_path, monkeypatch)  # not the copy: its model is as the other kept leaves it, and the coffee cannot read that one when it is uploaded
    definitions.write(folder / "state.json", state_of(folder) | {"schedules": {"pipeline": "S"}})
    say(folder, "save", "--message", "One")
    there.orders.clear()
    old = there.items.pop(gone)["id"]
    said, name = say(folder, "look"), gone.split(".")[0]
    assert "1 piece of 6 is different" in said and f"{name} ({gone.split('.')[1]}): it is not in Fabric any more: somebody deleted it" in said
    there.failing[again[-1]], again = "[Forbidden] The caller is not authenticated to access this resource", [*again, again[-1]]
    assert "STOPPED" in say(folder, "back", "--to", "1")
    with monkeypatch.context() as patch:
        patch.setattr(saves, "finish", lambda *words: (_ for _ in ()).throw(Cut()))
        with pytest.raises(Cut):
            say(folder, "back", "--to", "1")
    (folder / "loading.lock").unlink(missing_ok=True)
    said = say(folder, "back", "--to", "1")
    assert ("pipeline" in state_of(folder)["schedules"]) == (gone != "cafe_pipeline.DataPipeline")
    assert there.said("import") == again and f"NOTE: somebody had deleted this in Fabric, and it is made again. This is not back: its permissions and, if it had them, its description and its schedule: {name} (" in said, said
    new = there.items[gone]["id"]
    assert new != old and not [name for name, item in there.items.items() if old in json.dumps({path: content.decode("utf-8") for path, content in item.get("sent", {}).items()})] and all(new in str(there.items[name]["sent"]).replace("\\", "") for name in {*again} - {gone})
    assert "Nothing has changed since version 3" in say(folder, "look") and "It is already as in version 1" in say(folder, "back", "--to", "1") and names(folder) == ["One", *SAID["es"][1:]]
    assert build.Project(folder).out_of_date() == [] and there.said("import") == again and not (folder / "copies").exists()


def test_when_fabric_does_not_let_read_or_write(say, tmp_path, monkeypatch):
    folder, there, _ = ready(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    changed(there)
    before, good = everything(folder), there.items["cafe_3_gold.Notebook"]["text"]
    there.reply(f"{there.items['cafe_2_silver.Notebook']['id']}/getDefinition", status=403)
    for order in (("look",), ("save", "--message", "Two"), ("back", "--to", "1")):
        assert "STOPPED: Fabric did not let this guide read cafe_2_silver now, and without it a version is not complete. Nothing was saved, and nothing was changed. Do this again in a minute." in say(folder, *order)
    assert everything(folder) == before and not there.said("import")
    there.replies.clear()
    there.reply("/getDefinition", status=429, headers={"Retry-After": "1"}, times=3)  # too many questions: it waits, and asks again
    there.failing["cafe_3_gold.Notebook"] = "[Forbidden] The caller is not authenticated to access this resource"
    said = say(folder, "back", "--to", "1")
    assert "STOPPED: " in said and "[Forbidden]" in said and "Version 3" not in said and there.items["cafe_3_gold.Notebook"]["text"] == good
    assert "NOT FINISHED YET: going back to version 1 was cut before it ended." in say(folder, "look")
    assert "Version 3, saved: back to version 1." in say(folder, "back", "--to", "1") and names(folder) == ["One", *SAID["es"][1:]] and "back" not in state_of(folder)


@pytest.mark.parametrize("name", ["Así quedó: «el café» de Ana, 100 %", 'With "quotes", $HOME, %PATH%, `ls` and \\', "In two\nlines\r\n and \t tabs", "-m --amend #1 ☕", "x" * 400])
def test_any_name_and_any_folder(say, tmp_path, monkeypatch, name):
    folder, there, _ = ready(tmp_path, monkeypatch)
    folder = folder.rename(tmp_path / "Año 2026 - café d'Ana & Cía (2)")
    seen = " ".join(name.split())
    assert f'Version 1, saved: 6 pieces and the plan. "{seen}"' in say(folder, "save", "--message", name) and names(folder) == [seen]
    changed(there)
    assert "Version 3, saved: back to version 1." in say(folder, "back", "--to", "1") and seen in say(folder, "history") and gitted(folder, "log", "--format=%B%x01", "--reverse").split("\x01")[0].strip() == seen
    assert not gitted(folder, "status", "--porcelain")


def test_a_project_of_the_first_guide(say, tmp_path, monkeypatch, capsys):
    """It loads everything each time: after going back, the step of the pipeline does it."""
    folder, there = whole(tmp_path, monkeypatch)
    coffee = Coffee(folder, there)
    assert coffee.totals() == [18751.9, 8806, 364]
    say(folder, "save", "--message", "One")
    changed(there, first=True)
    coffee.run()
    assert coffee.totals() == [20627.09, 8806, 364] and "cafe_3_gold (Notebook): it was changed in Fabric itself, by hand. 1 line" in say(folder, "look")
    said = say(folder, "back", "--to", "1")
    assert "NEXT: ASK if they want to do it now: everything again: the step pipeline, of the new-project guide (/fabric-starter:new-project)." in said and "WARNING" not in said and coffee.totals() == [20627.09, 8806, 364]
    build.status(build.Project(folder))
    assert "next step: pipeline, again: it makes silver and gold with what bronze has now" in capsys.readouterr().out
    assert "with the new-project guide (/fabric-starter:new-project): the step pipeline, again: it makes silver and gold with what bronze has now" in say(folder, "look")
    step(folder, "pipeline", monkeypatch=monkeypatch)
    assert coffee.totals() == [18751.9, 8806, 364] and "NO, something is wrong" not in capsys.readouterr().out and build.Project(folder).out_of_date() == []


def test_only_some_steps(say, tmp_path, monkeypatch):
    """A version can be saved from the first piece. And a piece that came after a version stays: going back never deletes one."""
    folder, there = new_project(tmp_path, monkeypatch)
    said = say(folder, "look")
    assert "STOPPED: nothing of this project is in Fabric yet, so there is nothing to save. Build it first, with the new-project guide (/fabric-starter:new-project)." in said and not (folder / ".git").exists()
    for name in ("bronze", "silver"):
        step(folder, name, monkeypatch=monkeypatch)
    assert "Version 1, saved: 2 pieces and the plan." in say(folder, "save", "--message", "One")
    for name in ("gold", "model"):
        step(folder, name, monkeypatch=monkeypatch)
    said = say(folder, "look")
    assert "2 pieces of 4 are different" in said and "cafe_3_gold (Notebook): new: it was not there before" in said and "cafe_model (SemanticModel): new: it was not there before" in said
    right = there.items["cafe_2_silver.Notebook"]["text"]
    there.items["cafe_2_silver.Notebook"]["text"] = right.replace("\nimport json", "\nimport json, time", 1)
    there.orders.clear()
    said = say(folder, "back", "--to", "1")
    assert there.said("import") == ["cafe_2_silver.Notebook"] and there.items["cafe_2_silver.Notebook"]["text"] == right and re.search(r"NOTE: newer than version 1, and still there as it was: cafe_3_gold \(\S+\), cafe_model \(\S+\)\n", said)
    assert "everything again: the step silver, of the new-project guide" in said and "cafe_3_gold.Notebook" in there.items and len(saves.opened(folder, saves.versions(folder)[-1])[0]["pieces"]) == 4


def another_way(folder, there, part):
    """What each guide leaves, in the plan and in the state, after it has changed something: here only what tells one way from the other."""
    plan, state = json.loads((folder / "plan.json").read_text(encoding="utf-8")), state_of(folder)
    sales = next(iter(plan["tables"]))
    if part == "incremental":
        for one in (plan, state):
            one["incremental"]["tables"][sales]["silver"] = "append"
    elif part == "live":
        plan["live"] = state["live"] = {"table": "ventas_directo"}
    elif part == "care":
        plan["care"] = state["care"] = {"keep": 7}
    elif part == "rules":
        plan["rules"] = state["rules"] = RULES
    elif part == "names":
        plan["names"]["gold_notebook"] = state["names"]["gold_notebook"] = "cafe_3_oro"
        there.items["cafe_3_oro.Notebook"] = there.items.pop("cafe_3_gold.Notebook")
    elif part == "destination":
        plan["destination"], state["goes_to"] = "warehouse", "warehouse"
    else:
        plan["load"] = "copy"
    definitions.write(folder / "plan.json", plan)
    definitions.write(folder / "state.json", state)


@pytest.mark.parametrize("part, says, first", [
    ("incremental", "how only what is new is loaded (/fabric-starter:new-data)", False), ("rules", "who sees what, and what each thing is (/fabric-starter:data-rules)", False), ("live", "the live data (/fabric-starter:live-data)", True),
    ("care", "the care of the tables (/fabric-starter:table-care)", True), ("names", "the names of the pieces", False), ("destination", "where gold is", False), ("load", "how the data is brought", False)])
def test_going_back_does_not_undo_what_has_its_own_order(say, tmp_path, monkeypatch, part, says, first):
    """first: a version of when it was there in another way. If it was not there yet, it stays, and going back is not a problem."""
    folder, there, _ = ready(tmp_path, monkeypatch)
    if first:
        another_way(folder, there, part)
    monkeypatch.setattr(build, "validate", lambda plan: [])  # what is written by hand here is not a whole plan
    say(folder, "save", "--message", "One")
    if first:
        plan, state = json.loads((folder / "plan.json").read_text(encoding="utf-8")), state_of(folder)
        plan[part] = state[part] = {"another": "one"}
        definitions.write(folder / "plan.json", plan)
        definitions.write(folder / "state.json", state)
    else:
        another_way(folder, there, part)
    say(folder, "save", "--message", "Two")
    changed(there) if part != "names" else None
    before = everything(folder)
    said = say(folder, "back", "--to", "1")
    assert f"STOPPED: since version 1, more than the code has changed: {says}. Going back does not change that: each thing has its own order. Nothing was changed. They can go back to: 2." in said, said
    assert everything(folder) == before and not there.said("import")


def test_a_plan_with_something_odd(say, tmp_path, monkeypatch):
    """Written by hand, here or in a version."""
    folder, there, _ = ready(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    good = (folder / "plan.json").read_bytes()
    for content, why in ((good[:-40], "STOPPED: "), (good.replace(b'"sum"', b'"suma"', 1), "STOPPED: the plan is not ready, so nothing was saved.\nFIX: ")):
        (folder / "plan.json").write_bytes(content)
        before = everything(folder)
        assert why in say(folder, "save", "--message", "Two") and everything(folder) == before and names(folder) == ["One"]
    gitted(folder, "commit", "--quiet", "-am", "With VS Code")
    (folder / "plan.json").write_bytes(b"{")
    gitted(folder, "commit", "--quiet", "-am", "With VS Code too")
    (folder / "plan.json").write_bytes(good)
    assert "Version 4, saved" in say(folder, "save", "--message", "Four") and "3 · " in say(folder, "history") and "The plan is different too: " in say(folder, "show", "--version", "3")
    before = everything(folder)
    assert "STOPPED: the plan of version 2 is not a good one, so nothing was changed.\nFIX: " in say(folder, "back", "--to", "2") and "STOPPED: version 3 is not a whole one: another program saved it" in say(folder, "back", "--to", "3")
    assert everything(folder) == before and not there.said("import")


def test_what_the_other_guides_had_not_put_yet(say, tmp_path, monkeypatch):
    """The plan can have something that waits for their yes. A version of then is not one of after: its model has no roles, and going back to it would let everybody see everything."""
    monkeypatch.setattr(fake_fabric, "kept", lambda name, files, workspace: files)
    folder, there = whole(tmp_path, monkeypatch)
    with_rules(folder, RULES)
    assert "NOTE: the plan has something that is not in Fabric yet (model)." in say(folder, "save", "--message", "The rules wait")
    changed(there, first=True)
    assert "Version 3, saved: back to version 1." in say(folder, "back", "--to", "1") and "rules" not in state_of(folder)
    step(folder, "pipeline", monkeypatch=monkeypatch)
    assert build.Project(folder).rules_wait() and build.Project(folder).out_of_date() == ["model"]
    put(folder)
    assert not build.Project(folder).rules_wait() and "Version 4, saved" in say(folder, "save", "--message", "With the rules")
    changed(there, first=True)
    there.orders.clear()
    for number in (1, 3):
        assert f"STOPPED: since version {number}, more than the code has changed: who sees what, and what each thing is (/fabric-starter:data-rules)." in (said := say(folder, "back", "--to", str(number))) and "They can go back to: 4." in said
    assert not there.said("import") and "saved: back to version 4." in say(folder, "back", "--to", "4") and there.said("import") == ["cafe_3_gold.Notebook"] and state_of(folder)["rules"]


def test_the_style_of_the_report_goes_back_too(say, tmp_path, monkeypatch):
    """The theme is a file of the report: the version has it, and the page to choose stays out. To go back takes it away or brings it back, and the plan says the same."""
    folder, there, coffee = ready(tmp_path, monkeypatch)
    say(folder, "save", "--message", "Sin estilo")

    def themes():
        return [path.rpartition("/")[2] for path in there.items["cafe_report.Report"]["sent"] if "RegisteredResources" in path]

    definitions.write(folder / "plan.json", json.loads((folder / "plan.json").read_text(encoding="utf-8")) | {"style": "forest-green"})
    dress.page(build.Project(folder), "forest-green")
    step(folder, "report", monkeypatch=monkeypatch)
    said, (green,) = say(folder, "look"), themes()
    assert "1 piece of 6 and the plan are different" in said and f"cafe_report (Report): this guide wrote it again\n  its colors, {green.removesuffix('.json')}: new\n" in said and "The plan is different too: the colors of the report" in said
    say(folder, "save", "--message", "Verde bosque")
    kept = gitted(folder, "ls-tree", "-r", "--name-only", "HEAD").splitlines()
    assert [name for name in kept if name.endswith(green)] and not [name for name in kept if "styles" in name] and (folder / "styles.html").exists()
    for number, there_are, wanted in (("1", [], None), ("2", [green], "forest-green")):
        assert f"Back to version {number}" in say(folder, "back", "--to", number) or names(folder)[-1] == f"Vuelve a la versión {number}"
        assert themes() == there_are and json.loads((folder / "plan.json").read_text(encoding="utf-8")).get("style") == wanted
        assert not build.Project(folder).out_of_date()
    assert coffee.totals() == [19004.1, 8932, 370]


def test_the_plan_goes_back_too(say, tmp_path, monkeypatch):
    """A total that was in the plan and not yet in Fabric: it is in the version like that, and it is missing again after going back to it."""
    folder, there, _ = ready(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    first = (folder / "plan.json").read_bytes()
    another_total(folder)
    second = (folder / "plan.json").read_bytes()
    assert build.Project(folder).out_of_date() == ["gold", "model", "report"]
    said = say(folder, "save", "--message", "Two")
    assert "Version 2, saved: 6 pieces and the plan." in said and "What it changes: the plan" in said and "NOTE: the plan has something that is not in Fabric yet (gold, model, report). The version has both as they are now." in said
    said = say(folder, "back", "--to", "1")
    assert "How it is now is already saved: it is version 2." in said and "DONE: the plan. No piece was different. No piece was deleted." in said and "NEXT: nothing has to be loaded again" in said
    assert (folder / "plan.json").read_bytes() == first and build.Project(folder).out_of_date() == [] and names(folder) == ["One", "Two", "Vuelve a la versión 1"] and not there.said("import")
    say(folder, "back", "--to", "2")
    assert (folder / "plan.json").read_bytes() == second and build.Project(folder).out_of_date() == ["gold", "model", "report"] and not there.said("import")


def of_the_care(folder, there):
    """The notebook of the care, which came after the first version, and the schedule of the night."""
    care.draft(folder, 7, False)
    facts = {"files": 2, "small": 2, "bytes": 1000, "disk_files": 2, "disk_bytes": 1000, "vorder": 0, "marked": 0, "optimize": None, "vacuum": None}
    there.leaves = there.leaves | {"care": {name: {"before": facts, "after": facts, "rows_before": 4, "rows_after": 4, "did": ["vacuum"], "deleted": 0} for name in build.Project(folder).plan["care"]["tables"]}}
    care.apply(folder)
    there.items["cafe_pipeline.DataPipeline"]["schedules"] = {"S": {"id": "S", "enabled": True}}


def test_the_care_of_the_tables_came_later(say, tmp_path, monkeypatch, capsys):
    """It stays, with its plan and its schedule: going back is about the code of that day."""
    folder, there, _ = ready(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    first = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    of_the_care(folder, there)
    notebook = next(name for name in there.items if name.startswith("cafe_") and name.split(".")[0] not in SIX and name.endswith(".Notebook"))
    changed(there)
    there.orders.clear()
    there.running("cafe_pipeline.DataPipeline")
    before = everything(folder)
    assert "STOPPED: cafe_pipeline is running now in Fabric, and a piece cannot change in the middle of it. Nothing was changed. Wait for it to end" in say(folder, "back", "--to", "1") and everything(folder) == before
    there.runs[there.items["cafe_pipeline.DataPipeline"]["id"]][0]["status"] = "Completed"
    there.running(notebook)  # nothing of this waits for the care
    said = say(folder, "back", "--to", "1")
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    assert "Version 3, saved: back to version 1." in said and there.said("import") == ["cafe_3_gold.Notebook"] and there.items["cafe_pipeline.DataPipeline"]["schedules"], said
    assert plan == first | {"care": state_of(folder)["care"]} and re.search(rf"NOTE: newer than version 1, and still there as it was: {notebook.split('.')[0]} \(https", said)
    assert not care.validate(build.Project(folder)) and "Nothing has changed since version 3" in say(folder, "look")
    there.items[notebook]["text"] = there.items[notebook]["text"].replace("# META {", "# META  {", 1).replace("\nimport ", "\nimport time, ", 1)
    there.orders.clear()
    before = everything(folder)
    said = say(folder, "back", "--to", "3")  # now it is the one that changes, and it is running
    assert f"STOPPED: {notebook.split('.')[0]} is running now in Fabric" in said and everything(folder) == before and not there.said("import"), said


@pytest.mark.parametrize("via", ["files", "eventstream", "eventhouse"])
def test_the_live_data_came_later(say, tmp_path, monkeypatch, via):
    folder, there = with_live(tmp_path, monkeypatch, via)
    plan = (folder / "plan.json").read_bytes()
    definitions.write(folder / "plan.json", {part: content for part, content in json.loads(plan).items() if part != "live"})
    say(folder, "save", "--message", "One")
    (folder / "plan.json").write_bytes(plan)
    do(folder, "apply", monkeypatch=monkeypatch)
    said = say(folder, "save", "--message", "Two")
    assert "Version 2, saved" in said and ("NOTE: Fabric does not give these to be read, so they go as this guide wrote them: " in said) == (via != "files"), said
    right = {name: item["id"] for name, item in there.items.items()}
    for number in (1, 2):
        changed(there, first=True)
        there.orders.clear()
        said = say(folder, "back", "--to", str(number))
        assert f"saved: back to version {number}." in said and there.said("import") == ["cafe_3_gold.Notebook"] and "WARNING" not in said and "NOTE: this was not touched" not in said, said
        assert ("NOTE: newer than version 1, and still there as it was" in said) == (number == 1) and (folder / "plan.json").read_bytes() == plan and {name: item["id"] for name, item in there.items.items()} == right
        assert "live" in state_of(folder) and "Nothing has changed since version" in say(folder, "look")
    do(folder, "run", monkeypatch=monkeypatch)
    before = everything(folder)
    if via != "eventhouse":  # its own notebook, while it is on
        notebook = "cafe_4_directo.Notebook"
        there.items[notebook]["text"] = there.items[notebook]["text"].replace("\nimport json", "\nimport json, time", 1)
        there.running(notebook)
        assert "STOPPED: cafe_4_directo is running now in Fabric" in say(folder, "back", "--to", "2") and everything(folder) == before
        there.runs[there.items[notebook]["id"]][0]["status"] = "Cancelled"
        assert "NOTE: the live data that has already come stays as the other code left it." in say(folder, "back", "--to", "2")


@pytest.mark.parametrize("own", [False, True])
def test_only_the_model_goes_back(say, tmp_path, monkeypatch, own):
    """No data has to be loaded: its numbers are looked at. And the people of its roles, which no version has. own: Fabric gives it back in its own way, and not as it was sent."""
    if not own:
        monkeypatch.setattr(fake_fabric, "kept", lambda name, files, workspace: files)
    folder, there = whole(tmp_path, monkeypatch, RULES)
    say(folder, "save", "--message", "One")
    model = there.items["cafe_model.SemanticModel"]["files"]
    table = next(path for path in model if path.startswith("definition/tables/"))
    right = model[table]
    model[table] = right.replace(b"#,0.00", b"#,0", 1)
    assert model[table] != right and re.search(r"cafe_model \(SemanticModel\): it was changed in Fabric itself, by hand\. 1 line\n  definition/tables/\S+, line \d+\n    before: .*#,0\.00\n    now: .*#,0\n", say(folder, "look"))
    there.orders.clear()
    said = say(folder, "back", "--to", "1")
    assert there.said("import") == ["cafe_model.SemanticModel"] and there.items["cafe_model.SemanticModel"]["files"][table] == right, said
    assert "NEXT: nothing has to be loaded again: what makes the data has not changed. Open the report, and look at it: https://" in said and "Match: yes" in said and "WARNING" not in said and "people" in said, said
    assert not job_of(there) and "Nothing has changed since version 3" in say(folder, "look")


def in_its_page(model):
    """What Fabric writes by itself in a model when somebody edits it in its own page, as a real one came back: a tag in each table, total and column, notes for that page, and a newer level."""
    number = itertools.count(1)
    for path, content in model.items():
        text = content.decode("utf-8")
        if path == "definition/database.tmdl":
            text = text.replace("compatibilityLevel: 1604", "compatibilityLevel: 1606")
        elif path == "definition/model.tmdl":
            text = text.replace("\n\nref ", '\n\nannotation PBI_ProTooling = ["DirectLakeOnOneLakeInWeb","WebModelingEdit"]\n\nref ', 1)
        elif path == "definition/expressions.tmdl":
            text = text.rstrip("\n") + f"\n\tlineageTag: {next(number):036x}\n" + "\n" * (len(text) - len(text.rstrip("\n")) - 1)
        elif path.startswith("definition/roles/"):
            text = text.rstrip("\n") + f"\n\n\tannotation PBI_Id = {next(number):032x}\n"
        elif path.startswith("definition/tables/"):
            text = re.sub(r"(?m)^((?:///.*\n)*table .*\n)", lambda one: f"{one[1]}\tlineageTag: {next(number):036x}\n", text, count=1)
            text = re.sub(r"(?m)^(\t\t(?:formatString: #|dataType: ).*\n)", lambda one: f"{one[1]}\t\tlineageTag: {next(number):036x}\n", text)
            text = re.sub(r"(?m)^(\t\tformatString: #.*\n\t\tlineageTag: .*\n)", '\\1\n\t\tchangedProperty = FormatString\n\n\t\tannotation PBI_FormatHint = {"isDecimal":true}\n', text, count=1)
        model[path] = text.encode("utf-8")
    return next(number) - 1


def test_a_model_that_somebody_edited_in_its_page(say, tmp_path, monkeypatch):
    """Only what the person changed is a change, and not the twenty lines that Fabric writes with it. And the level of the model never goes down again: that is not a piece that did not go back."""
    folder, there = whole(tmp_path, monkeypatch, RULES)
    say(folder, "save", "--message", "One")
    model, own = there.items["cafe_model.SemanticModel"]["files"], fake_fabric.kept
    its_own = {line.split(":")[0].strip() for content in model.values() for line in content.decode("utf-8").splitlines() if re.match(build.TAGS, line)}
    assert its_own == {"sourceLineageTag", "sourceQueryCulture", "dataAccessOptions", "legacyRedirects", "returnErrorValuesAsNull"}  # of those lines, the guide only writes the ones that its page needs
    right = dict(model)
    assert in_its_page(model) > 8 and model != right
    assert "Nothing has changed since version 1" in say(folder, "look")
    say(folder, "save", "--message", "Two")
    assert names(folder) == ["One"]

    table = next(path for path in model if path.startswith("definition/tables/"))
    model[table] = model[table].replace(b"#,0.00", b"#,0", 1)
    said = say(folder, "look")
    assert re.search(r"cafe_model \(SemanticModel\): it was changed in Fabric itself, by hand\. 1 line\n  definition/tables/\S+, line \d+\n    before: .*#,0\.00\n    now: .*#,0\n", said) and "Tag" not in said and "PBI_" not in said, said
    monkeypatch.setattr(fake_fabric, "kept", lambda name, files, workspace: own(name, files, workspace) | (
        {path: files[path].replace(b"1604", b"1606") for path in ["definition/database.tmdl"]} if name.endswith(".SemanticModel") else {}))
    said = say(folder, "back", "--to", "1")
    assert "DONE: in Fabric, as in version 1, and read again there: cafe_model. No piece was deleted." in said and "WARNING" not in said, said
    assert b"1606" in there.items["cafe_model.SemanticModel"]["files"]["definition/database.tmdl"] and "Nothing has changed since version 3" in say(folder, "look")


def test_the_mark_of_a_model_that_an_earlier_version_wrote(tmp_path, monkeypatch):
    """Before 0.9.0, that mark had also the lines that Fabric writes by itself. A model that was edited in its page keeps some of them, even after the guide writes it again: seen in Fabric. Nobody changed it."""
    folder, there = whole(tmp_path, monkeypatch, RULES)
    model, state = there.items["cafe_model.SemanticModel"]["files"], json.loads((folder / "state.json").read_text(encoding="utf-8"))
    in_its_page(model)
    before = build.meaning(build.without_people(dict(model)), "SemanticModel", whole=True)
    assert before != state["in_fabric"]["model"]
    state["in_fabric"]["model"] = before
    definitions.write(folder / "state.json", state)
    project = build.Project(folder)
    assert project.in_fabric("model")[0] == before and project.would_lose("model", project.in_fabric("model")) is None
    table = next(path for path in model if path.startswith("definition/tables/"))
    model[table] = model[table].replace(b"#,0.00", b"#,0", 1)
    assert project.would_lose("model", project.in_fabric("model")) == "ask"  # and what a person changes is still a change


def test_the_model_is_back_and_nobody_can_ask_it(say, tmp_path, monkeypatch):
    """The question is only to see its numbers: without an answer, going back has ended all the same, and no other guide waits for it."""
    folder, there = whole(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    model = there.items["cafe_model.SemanticModel"]["files"]
    table = next(path for path in model if path.startswith("definition/tables/"))
    model[table] = model[table].replace(b"#,0.00", b"#,0", 1)
    there.reply("executeQueries", status=403)
    said = say(folder, "back", "--to", "1")
    assert "Version 3, saved: back to version 1." in said and "NOTE: nobody could ask the model for its totals now, so they were not checked. Fabric answered 403." in said and "NEXT: nothing has to be loaded again" in said and "STOPPED" not in said, said
    assert "back" not in state_of(folder) and "Nothing has changed since version 3" in say(folder, "look")
    with incremental.one_at_a_time(build.Project(folder), "run"):  # what any other order does first
        assert not (folder / "state.json").read_text(encoding="utf-8").count('"back"')


def test_the_model_is_back_and_there_is_no_time_to_ask_it(say, tmp_path, monkeypatch):
    """This project loads everything each time, so it has no run: the person only has to look at the report."""
    folder, there = whole(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    model = there.items["cafe_model.SemanticModel"]["files"]
    table = next(path for path in model if path.startswith("definition/tables/"))
    model[table] = model[table].replace(b"#,0.00", b"#,0", 1)
    monkeypatch.setattr(incremental, "time_left", lambda: 0)
    said = say(folder, "back", "--to", "1")
    assert "NOTE: there was no time to wait for the model in this command. Look at the report in a few minutes\nNEXT: nothing has to be loaded again: what makes the data has not changed." in said and "Do run" not in said, said


def test_what_a_person_had_changed_that_day(say, tmp_path, monkeypatch):
    """It is back with that change, and it is said, but only of what is written now. And if Fabric keeps a piece in its own way, it is not the same as that day: that is said too."""
    folder, there, _ = ready(tmp_path, monkeypatch)

    def by_hand(old, new):
        there.items["cafe_2_silver.Notebook"]["text"] = there.items["cafe_2_silver.Notebook"]["text"].replace(old, new, 1)

    by_hand("\nimport json", "\nimport json, time")
    say(folder, "save", "--message", "One")
    by_hand("\nimport json, time", "\nimport json, math")
    said = say(folder, "back", "--to", "1")
    assert "\nimport json, time" in there.items["cafe_2_silver.Notebook"]["text"] and "read again there: cafe_2_silver. No piece was deleted.\nNOTE: in version 1, a person had changed this by hand, and it is back with that change: cafe_2_silver (https://" in said, said

    report, own = there.items["cafe_report.Report"]["files"], fake_fabric.kept
    page = next(path for path in report if path.endswith("/page.json"))
    report[page] = report[page].replace(b'"displayName": "', b'"displayName": "New ', 1)
    monkeypatch.setattr(fake_fabric, "kept", lambda name, files, workspace: own(name, files, workspace) | ({page: files[page].replace(b'"displayName": "', b'"displayName": "Its ', 1)} if name.endswith(".Report") else {}))
    said = say(folder, "back", "--to", "1")
    assert "DONE: the code of version 1 is written in Fabric. No piece was deleted.\nWARNING: Fabric does not give this back as it was sent, so it is not the same as that day. Look at it there: cafe_report (https://" in said, said
    assert "it is back with that change" not in said and "back" not in state_of(folder)


def job_of(there):
    return [order for order in there.orders if order[0] == "job"]


@pytest.mark.parametrize("source", ["web", "connection", "fabric"])
@pytest.mark.parametrize("new", [True, False])
@pytest.mark.parametrize("piece", ["silver", "gold"])
def test_where_the_old_rows_can_be_lost(say, tmp_path, monkeypatch, capsys, source, new, piece):
    """A database, an API or a list does not keep everything for ever: before loading everything again, that is asked."""
    if new:
        folder, there, coffee = ready(tmp_path, monkeypatch)
    else:
        folder, there = whole(tmp_path, monkeypatch)
        coffee = Coffee(folder, there)
    definitions.write(folder / "plan.json", json.loads((folder / "plan.json").read_text(encoding="utf-8")) | {"source": source, "connection": {"id": "C", "name": "Tienda"}})
    for guide in (build, incremental):
        monkeypatch.setattr(guide, "validate", lambda plan: [])  # the rest of the plan is of files
    say(folder, "save", "--message", "One")
    right, before = coffee.totals(), state_of(folder)
    name = f"cafe_{'23'[piece == 'gold']}_{piece}.Notebook"
    if piece == "gold":
        changed(there, first=not new)
        coffee.run(full=new)
    else:
        there.items[name]["text"] = there.items[name]["text"].replace("\nimport json", "\nimport json, time", 1)
    there.orders.clear()
    said, state = say(folder, "back", "--to", "1"), state_of(folder)
    assert there.said("import") == [name] and f"WARNING: ventas, productos: they come from {dict(web='a web address, or an API', connection='the connection Tienda', fabric='another table of Fabric')[source]}. Loading everything again only brings what is still there today" in said, said
    if piece == "gold":
        assert "It is not needed: only gold is back" in said and "NEXT: ASK if they want to do it now: the step gold, of the new-project guide" in said and state["old"] == ["gold"] and "first_load" not in state
        build.status(build.Project(folder))
        assert "next step: gold, again: " in capsys.readouterr().out
        step(folder, "gold", monkeypatch=monkeypatch)
        assert coffee.totals() == right and "NO, something is wrong" not in capsys.readouterr().out and build.Project(folder).out_of_date() == []
    elif new:
        assert "NEXT: ASK if that place keeps all its old rows. If it does: a full load: run --full" in said and "If it does not, or they do not know it, no full load" in said and state == before | {name: state[name] for name in ("in_fabric", "uploaded", "written", "made")}
    else:
        assert "NEXT: ASK if they want to do it now: everything again: the step pipeline" in said and state["old"] == ["silver", "gold"]


def test_the_copy_in_production(say, tmp_path, monkeypatch):
    """Its versions can be saved. To go back, it is done in Tests, and deploy brings it."""
    folder, copy, there, other = two(tmp_path, monkeypatch)
    deploy(folder, copy)
    assert "Version 1, saved: 6 pieces and the plan." in say(copy, "save", "--message", "One")
    changed(other, first=True)
    said = say(copy, "look")
    assert "1 piece of 6 is different" in said and "ASK: do they want to save it as a new version (save)? This is the copy in Production: to go back, they do it in Tests, and deploy brings it here." in said
    before = everything(copy)
    other.orders.clear()
    assert COPY in say(copy, "back", "--to", "1") and everything(copy) == before and not other.orders


def test_the_data_came_from_another_file(say, tmp_path, monkeypatch):
    """The plan of that day says which file it was, and the next bronze would bring that one: they are told."""
    folder, there = whole(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    sales = plan["tables"]["ventas"]["from"]
    plan["tables"]["ventas"]["from"] = str(shutil.copy(sales, tmp_path / "febrero.csv"))
    definitions.write(folder / "plan.json", plan)
    assert "The plan is different too: its tables: where they come from, their columns and their keys" in say(folder, "look")
    said = say(folder, "back", "--to", "1")
    assert "NOTE: the plan of version 1 takes the data of ventas from another place than a moment ago, such as an older file." in said and build.Project(folder).plan["tables"]["ventas"]["from"] == sales and "febrero" not in said


def test_the_data_is_the_one_of_today(say, tmp_path, monkeypatch, capsys):
    """Another file arrived after the version. Going back is only for the code: the sales of that file are still there after the full load."""
    folder, there, coffee = ready(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    friday = coffee.totals()
    incremental.arrive(folder, None, None, 3)
    load(folder, monkeypatch=monkeypatch)
    right = coffee.totals()
    changed(there)
    coffee.run(full=True)
    assert right[0] > friday[0] and coffee.totals()[0] == round(right[0] * 1.1, 2)
    assert "Version 3, saved: back to version 1." in say(folder, "back", "--to", "1")
    load(folder, monkeypatch=monkeypatch)  # also if somebody forgets --full: it is written down that this one has to be complete
    assert coffee.totals() == right and "This load brings everything again, because the notebooks have changed" in (said := capsys.readouterr().out) and "NO, something is wrong" not in said
    build.status(build.Project(folder))
    assert "next step: none, the project is built" in capsys.readouterr().out


@pytest.mark.parametrize("lang, to, load", [("en", "lakehouse", "copy"), ("es", "warehouse", "copy"), ("en", "sqldatabase", "notebook")])
def test_pieces_with_other_names(say, tmp_path, monkeypatch, lang, to, load):
    """With accents, spaces and parts of a sentence. And nothing of what the guide writes, in any way of bringing the data, looks like a password."""
    folder, there = new_project(tmp_path, monkeypatch, lang=lang, to=to, load=load)
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    plan["names"] |= {"silver_notebook": "Año 2026 - limpieza de Ana", "gold_notebook": "cafe_3_oro_señor"}
    definitions.write(folder / "plan.json", plan)
    for name in build.STEPS[:4]:
        step(folder, name, monkeypatch=monkeypatch)
    assert "Version 1, saved" in say(folder, "save", "--message", "One")
    right = there.items["Año 2026 - limpieza de Ana.Notebook"]["text"]
    there.items["Año 2026 - limpieza de Ana.Notebook"]["text"] = right.replace("\nimport json", "\nimport json, time", 1)
    assert "Año 2026 - limpieza de Ana (Notebook): it was changed in Fabric itself, by hand. 1 line" in say(folder, "look")
    assert "read again there: Año 2026 - limpieza de Ana. No piece was deleted." in say(folder, "back", "--to", "1") and there.items["Año 2026 - limpieza de Ana.Notebook"]["text"] == right
    assert "fabric/Año 2026 - limpieza de Ana.Notebook/notebook-content.py" in gitted(folder, "-c", "core.quotePath=false", "ls-files")


# ---------------------------------------------------------------- the Git of the person

def test_a_repository_of_the_person_is_not_touched(say, tmp_path, monkeypatch):
    folder, there, _ = ready(tmp_path, monkeypatch)
    gitted(folder, "init", "--quiet", "--initial-branch=main")
    (folder / "notes.txt").write_text("mine", encoding="utf-8")
    gitted(folder, "add", "notes.txt")
    gitted(folder, "-c", "user.name=Ana", "-c", "user.email=ana@example.com", "commit", "--quiet", "-m", "Mine")
    before = everything(folder)
    for order in (("look",), ("save", "--message", "One"), ("history",), ("show", "--version", "1"), ("back", "--to", "1"), ("upload", "--to", ADDRESS)):
        said = say(folder, *order)
        assert "already has a repository of Git, and this guide did not make it. It was not touched." in said and "ana@" not in said
    assert everything(folder) == before


def test_a_repository_above_is_not_touched(say, tmp_path, monkeypatch):
    """The folder with all their things can be a repository."""
    folder, there, _ = ready(tmp_path, monkeypatch)
    above = tmp_path / "things"
    above.mkdir()
    gitted(above, "init", "--quiet", "--initial-branch=main")
    folder, before = folder.rename(above / "cafe"), everything(above / ".git")
    say(folder, "save", "--message", "One")
    assert "Version 1 is already saved" in say(folder, "save", "--message", "One") and names(folder) == ["One"] and everything(above / ".git") == before


def test_the_git_of_this_computer_has_other_customs(say, git, tmp_path, monkeypatch):
    """The name and the email of the person, a signature, hooks, other ends of line, another first branch: nothing of it is for these versions."""
    folder, there, _ = ready(tmp_path, monkeypatch)
    hooks = git / "hooks"
    hooks.mkdir()
    for name in ("pre-commit", "commit-msg", "post-commit", "reference-transaction", "post-index-change", "pre-push"):
        (hooks / name).write_text("#!/bin/sh\necho ran >> ran.txt\nexit 1\n", encoding="utf-8", newline="\n")
    template = git / "template"
    (template / "hooks").mkdir(parents=True)
    (git / "git settings").write_text(f'[user]\n\tname = Ana Café\n\temail = ana@example.com\n[commit]\n\tgpgSign = true\n[gpg]\n\tprogram = false\n[core]\n\thooksPath = "{hooks.as_posix()}"\n\tautocrlf = true\n\teol = crlf\n\tpager = false\n'
                                      f'[init]\n\tdefaultBranch = trunk\n\ttemplateDir = "{template.as_posix()}"\n[log]\n\tshowSignature = true\n\tdate = relative\n[color]\n\tui = always\n[i18n]\n\tcommitEncoding = ISO-8859-1\n\tlogOutputEncoding = ISO-8859-1\n', encoding="utf-8")
    assert "Version 1, saved" in say(folder, "save", "--message", "Así, con ñ y €")
    changed(there)
    assert "Version 3, saved" in say(folder, "back", "--to", "1") and names(folder)[0] == "Así, con ñ y €" and "Así, con ñ y €" in say(folder, "history")
    said = subprocess.run([shutil.which("git"), "-C", str(folder), "cat-file", "-p", "HEAD~2"], capture_output=True, check=True).stdout.decode("utf-8")
    assert "Ana" not in said and "gpgsig" not in said and said.count("fabric-starter <fabric-starter@localhost>") == 2 and said.endswith("\n\nAsí, con ñ y €")
    assert subprocess.run([shutil.which("git"), "-C", str(folder), "cat-file", "blob", "HEAD:plan.json"], capture_output=True, check=True).stdout == (folder / "plan.json").read_bytes()
    assert not list(git.rglob("ran.txt")) and not (folder / ".git" / "hooks").exists()


def test_a_mistake_in_the_settings_of_git(say, git, tmp_path, monkeypatch):
    """Git does nothing then. That is not the same as a project without versions."""
    folder, there, _ = ready(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    before = everything(folder)
    (git / "git settings").write_text("[user\n", encoding="utf-8")
    for order in (("look",), ("save", "--message", "Two"), ("history",), ("show", "--version", "1"), ("back", "--to", "1"), ("upload", "--to", ADDRESS)):
        said = say(folder, *order)
        assert "STOPPED: Git cannot read the versions of this project" in said and "bad config line 1" in said and "no versions yet" not in said, said
    assert everything(folder) == before
    (git / "git settings").write_text("", encoding="utf-8")
    (folder / ".git" / "HEAD").unlink()  # OneDrive has not brought everything yet
    assert "STOPPED: Git cannot read the versions of this project" in say(folder, "look")
    (folder / ".git").rename(tmp_path / "before")
    (folder / ".git").mkdir()  # the first version was cut just when Git began
    assert "Version 1, saved" in say(folder, "save", "--message", "One")


def test_the_next_git_makes_repositories_in_another_way(say, cloud, tmp_path, monkeypatch):
    """Git 3.0 changes how it calls the versions, and how it writes down where each branch is. The empty repository of the person is as until now, and VS Code finds nothing to save."""
    monkeypatch.setenv("GIT_DEFAULT_HASH", "sha256")
    monkeypatch.setenv("GIT_DEFAULT_REF_FORMAT", "reftable")
    folder, *_ = saved(tmp_path, monkeypatch, say)
    assert not gitted(folder, "status", "--porcelain")
    assert "Match: yes" in say(folder, "upload", "--to", ADDRESS)


def test_the_folder_is_of_another_user(git, monkeypatch):
    """An external disk, or a folder that an administrator made. Git does nothing there by itself, and this guide tells it which repository it is."""
    folder = git / "cafe"
    folder.mkdir()
    monkeypatch.setenv("GIT_TEST_ASSUME_DIFFERENT_OWNER", "1")
    saves.commit(folder, {"ids": {}, "pending": [], "applied": {}, "pieces": {}, "plan": b"{}"}, "One", True)
    assert names(folder) == ["One"] and (folder / ".git" / "index").exists()
    with pytest.raises(subprocess.CalledProcessError):
        gitted(folder, "status")


def test_without_git_on_this_computer(say, tmp_path, monkeypatch):
    folder, there, _ = ready(tmp_path, monkeypatch)
    before = everything(folder)
    monkeypatch.setattr(saves.shutil, "which", lambda name: None if name == "git" else name)
    for order in (("look",), ("save", "--message", "One")):
        assert "STOPPED: Git is not on this computer, or this window does not know it yet. Nothing was done. In the terminal of VS Code, run: winget install Git.Git (on a Mac: xcode-select --install). Then close VS Code, open it again, and do this again." in say(folder, *order)
    assert "STOPPED: this project has no versions yet." in say(folder, "history") and everything(folder) == before and not there.orders


def test_they_work_in_another_branch(say, tmp_path, monkeypatch):
    """The versions go on in theirs, and what the person has there is not touched."""
    folder, there, _ = ready(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    gitted(folder, "switch", "--quiet", "--create", "mine")
    (folder / "plan.json").write_bytes((folder / "plan.json").read_bytes() + b"\n")
    gitted(folder, "add", "plan.json")
    changed(there)
    assert "Version 2, saved" in say(folder, "save", "--message", "Two")
    assert names(folder) == ["One", "Two"] and gitted(folder, "status", "--porcelain") == "M  plan.json\n" and gitted(folder, "log", "--format=%s", "mine").split() == ["One"]


def test_after_the_project_is_removed(say, cloud, tmp_path, monkeypatch):
    """What was in Fabric is not there any more, and its versions still are: they can be seen, and uploaded."""
    folder, there, _ = ready(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    changed(there)
    say(folder, "save", "--message", "Two")
    deletes(folder, monkeypatch, "--yes")
    assert not there.items and not (folder / "state.json").exists() and not (folder / "fabric").exists()
    gone = "STOPPED: nothing of this project is in Fabric: it was removed, or this folder is only a copy of its versions, without the list of what is in Fabric (state.json)."
    for order in (("look",), ("save", "--message", "Three"), ("back", "--to", "1")):
        assert gone in (said := say(folder, *order)) and "Its versions are here: history and show go on." in said
    assert "2 · " in say(folder, "history") and TAX["es"][1] in say(folder, "show", "--version", "2") and "Uploaded: 2 versions." in say(folder, "upload", "--to", ADDRESS) and names(folder) == ["One", "Two"]


def test_a_workspace_that_is_joined_to_git_in_fabric(say, tmp_path, monkeypatch):
    folder, there, _ = ready(tmp_path, monkeypatch)
    place = {"organizationName": "org", "projectName": "Datos", "gitProviderType": "AzureDevOps", "repositoryName": "cafe-fabric", "branchName": "main", "directoryName": "/"}
    note = "NOTE: this workspace is joined to Git in Fabric itself too: AzureDevOps, repository cafe-fabric, branch main."
    for answer, seen in (({"gitConnectionState": "ConnectedAndInitialized", "gitProviderDetails": place}, True), ({"gitConnectionState": "Connected", "gitProviderDetails": place}, True), ({"gitConnectionState": "NotConnected", "gitProviderDetails": None}, False)):
        there.reply("/git/connection", answer)
        assert (note in say(folder, "look")) == seen
    there.reply("/git/connection", status=403)
    assert "STOPPED" not in (said := say(folder, "look")) and note not in said
    say(folder, "save", "--message", "One")
    there.reply("/git/connection", {"gitConnectionState": "ConnectedAndInitialized", "gitProviderDetails": place})
    assert note in say(folder, "look")


# ---------------------------------------------------------------- a copy in the cloud

@pytest.fixture
def cloud(git, monkeypatch):
    """The repository that the person makes in GitHub: here, a folder with no files. Nobody can see it without an account."""
    there = git / "github" / "ventas-cafe.git"
    subprocess.run([shutil.which("git"), "-C", str(git), "init", "--quiet", "--bare", "--initial-branch=main", str(there)], check=True)
    (git / "git settings").write_text(f'[url "{there.as_uri()}"]\n\tinsteadOf = {ADDRESS}\n', encoding="utf-8")
    monkeypatch.setattr(saves, "is_public", lambda folder, address: False)
    return there


def saved(tmp_path, monkeypatch, say):
    """The coffee with one version."""
    folder, there, coffee = ready(tmp_path, monkeypatch)
    assert "Version 1, saved" in say(folder, "save", "--message", SAID["es"][0])
    return folder, there, coffee


def test_the_versions_go_to_the_cloud(say, cloud, tmp_path, monkeypatch):
    folder, there, _ = saved(tmp_path, monkeypatch, say)
    before = everything(folder)
    said = say(folder, "upload")  # without an address, it says what the person does first
    assert "1 version of this project is only on this computer" in said and "4. Private. This matters" in said and "they ask first where its code can be kept" in said
    assert "Each version is signed by fabric-starter, fabric-starter@localhost, which is nobody: their name and their email are not in it." in said and said.rstrip().endswith("ASK: what is the address of the repository?")
    assert everything(folder) == before
    changed(there)
    say(folder, "back", "--to", "1")
    there.calls.clear()
    said = say(folder, "upload", "--to", f"{ADDRESS}")
    assert said.index("Each version is signed by fabric-starter") < said.index("Uploaded: 3 versions.") and 'The last one there is version 3, "Vuelve a la versión 1", the same as on this computer. Match: yes' in said
    assert "It is not a full backup" in said and "its whole folder is needed" in said and not there.calls  # Fabric has nothing to do with it
    assert gitted(cloud, "log", "--reverse", "--format=%s", "main").splitlines() == list(SAID["es"]) and gitted(cloud, "ls-tree", "--name-only", "main").splitlines() == [".gitattributes", ".gitignore", "fabric", "plan.json"]
    assert gitted(folder, "status", "--short", "--branch").strip() == "## main...origin/main"  # and VS Code knows it too
    assert "All the versions were already there. The last one there is version 3" in say(folder, "upload") and "ASK" not in say(folder, "history")  # from now on, without the address

    changed(there)
    said = say(folder, "save", "--message", "Con el IVA")
    assert "Version 4, saved" in said and said.rstrip().endswith(f"ASK: 1 version is not in their repository yet, {ADDRESS}. Do they want to upload it now?")
    assert "ASK: 1 version is not in their repository yet" in say(folder, "history")
    assert "Uploaded: 1 version." in say(folder, "upload") and gitted(cloud, "log", "--format=%s", "-1", "main").strip() == "Con el IVA" and "ASK" not in say(folder, "history")


@pytest.mark.parametrize("given, address", [
    (ADDRESS, ADDRESS), (f" <{ADDRESS}/> ", ADDRESS), (f"{ADDRESS}.git", ADDRESS), (f"{ADDRESS}/tree/main/fabric?tab=readme#top", ADDRESS), ("github.com/tu-usuario/ventas-cafe", ADDRESS), ("git@github.com:tu-usuario/ventas-cafe.git", ADDRESS),
    ("https://www.github.com/tu-usuario/ventas-cafe", ADDRESS), ("https://org@dev.azure.com/org/Mi%20proyecto/_git/cafe", "https://dev.azure.com/org/Mi%20proyecto/_git/cafe"), ("https://gitlab.example.com/a/b/c.git", "https://gitlab.example.com/a/b/c.git")])
def test_the_address_that_they_copy(given, address):
    assert saves.address_of(given) == address


@pytest.mark.parametrize("given, why", [
    ("https://ana:S3creta@github.com/ana/cafe", "has a user, a password or a key inside"), ("https://ghp_abcdefghijklmnopqrstuvwxyz0123456789@github.com/ana/cafe", "has a user, a password or a key inside"),
    ("https://github.com/ana/cafe?token=abcdef123456", "has a user, a password or a key inside"), ("https://github.com/ana", "the address of a person"), ("http://github.com/ana/cafe", "it begins with https://"),
    ("mi repositorio", "it begins with https://"), ("file:///c:/cafe", "it begins with https://"), ("C:\\cafe", "it begins with https://"), ("", "it begins with https://")])
def test_what_is_not_the_address_of_a_repository(say, cloud, tmp_path, monkeypatch, given, why):
    with pytest.raises(SystemExit, match=re.escape(why)) as ending:
        saves.address_of(given)
    assert not re.search("S3creta|ghp_|abcdef", str(ending.value))


def test_a_public_repository_is_not_for_this(say, cloud, tmp_path, monkeypatch):
    """Here anybody can read the folder that plays its part, as with a public one: the question is the real one."""
    folder, *_ = saved(tmp_path, monkeypatch, say)
    monkeypatch.setattr(saves, "is_public", IS_PUBLIC)
    assert f"STOPPED: {ADDRESS} is public: anybody can read it. Nothing was uploaded. They make it private: in its page, Settings > General > Danger Zone" in say(folder, "upload", "--to", ADDRESS)
    assert not gitted(cloud, "for-each-ref") and not saves.home(folder)


def test_a_private_repository_that_their_own_key_opens(say, cloud, tmp_path, monkeypatch):
    """Many people tell their Git to go to GitHub in another way, with a key of theirs. In that way a private repository answers too, and that does not make it public: the question goes to its
    address, and without the key that some of them send in a header."""
    folder, *_ = saved(tmp_path, monkeypatch, say)
    (tmp_path / "git settings").write_text(f'[url "{cloud.parent.as_uri()}/"]\n\tinsteadOf = https://github.com/tu-usuario/\n[http "https://github.com/"]\n\textraHeader = "AUTHORIZATION: basic eA=="\n', encoding="utf-8")
    real, asked = saves.git, []
    monkeypatch.setattr(saves, "is_public", IS_PUBLIC)
    monkeypatch.setattr(saves, "git", lambda *words, **more: asked.append(words[1:]) or real(*words, **more))
    said = say(folder, "upload", "--to", ADDRESS)
    assert "is public" not in said and "transport 'https' not allowed" in said  # the tests cannot go out: it was going to the address itself
    question = next(words for words in asked if "ls-remote" in words)
    assert not gitted(folder, *question[:question.index("ls-remote")], "config", "--get-urlmatch", "http.extraHeader", ADDRESS).strip()


@pytest.mark.parametrize("wrong, public, said", [
    ("fatal: could not read Username for 'https://github.com': terminal prompts disabled", False, "STOPPED: nobody has signed in: the window was closed"),
    ("remote: Repository not found.\nfatal: repository 'https://github.com/tu-usuario/ventas-cafe/' not found", False, "STOPPED: that repository does not exist, or the account that signed in cannot use it."),
    ("fatal: unable to access 'https://ana:S3creta@github.com/tu-usuario/ventas-cafe/': The requested URL returned error: 403", False, "STOPPED: that repository does not exist, or the account that signed in cannot use it."),
    ("fatal: unable to access 'https://ana:S3creta@github.com/tu-usuario/ventas-cafe/': Could not resolve host: github.com", None, "STOPPED: nobody could tell if the repository is private, so nothing was uploaded."),
    ("fatal: unable to access 'https://ana:S3creta@github.com/tu-usuario/ventas-cafe/': SSL certificate problem: self-signed certificate in certificate chain", None, "STOPPED: nobody could tell if the repository is private")])
def test_when_the_repository_does_not_answer(say, git, tmp_path, monkeypatch, wrong, public, said):
    folder, *_ = saved(tmp_path, monkeypatch, say)
    monkeypatch.delenv("GCM_INTERACTIVE", raising=False)  # Claude Code can have it, also when it runs these tests
    real, asked = saves.git, []

    def answers(where, *order, **more):
        if not more.get("outside"):
            return real(where, *order, **more)
        asked.append(order[-2:])
        return 128, b"", wrong
    monkeypatch.setattr(saves, "git", answers)
    before = everything(folder)
    found = say(folder, "upload", "--to", ADDRESS)
    assert said in found and not re.search("S3creta|ana:|@", found) and len(asked) == (1 if public is None else 2) and everything(folder) == before
    assert ("git credential-manager github login" in found) == ("does not exist" in said)  # with one account already in this computer, no window opens


def test_the_window_that_claude_cannot_open(say, cloud, tmp_path, monkeypatch):
    """On Windows, the PowerShell of Claude Code tells the program that signs in to GitHub not to open its window. That stays as it is: the first time, the person opens it from the terminal."""
    folder, *_ = saved(tmp_path, monkeypatch, say)
    monkeypatch.setenv("GCM_INTERACTIVE", "never")
    real, told, signed_in = saves.git, [], []

    def answers(where, *order, **more):
        if not more.get("outside"):
            return real(where, *order, **more)
        told.append("GCM_INTERACTIVE" in more)
        return (128, b"", "fatal: could not read Username for 'https://github.com': terminal prompts disabled") if not signed_in else real(where, *order, **more)
    monkeypatch.setattr(saves, "is_public", lambda *_: False)
    monkeypatch.setattr(saves, "git", answers)
    before = everything(folder)
    said = say(folder, "upload", "--to", ADDRESS)
    assert "Not uploaded yet, and nothing is wrong" in said and "ASK them" in said and "STOPPED" not in said and "\ngit credential-manager github login\n" in said and "never in the chat" in said and everything(folder) == before
    assert "\ngit ls-remote https://dev.azure.com/" in say(folder, "upload", "--to", "https://dev.azure.com/tu-empresa/cafe/_git/ventas-cafe")
    signed_in.append(True)
    assert "Match: yes" in say(folder, "upload", "--to", ADDRESS) and not any(told)  # nobody takes that setting away


def test_nobody_signs_in(say, cloud, tmp_path, monkeypatch):
    """The window waits for the person, and this command has to end before that: it is not an error, and nothing is lost."""
    folder, *_ = saved(tmp_path, monkeypatch, say)
    real = subprocess.Popen

    class Waits:
        def __init__(self, args, **more):
            self.real = None if "ls-remote" in args or "push" in args else real(args, **more)

        def __getattr__(self, name):
            return getattr(self.real, name)

        def communicate(self, given, timeout=None):
            if self.real:
                return self.real.communicate(given, timeout)
            assert timeout > 400
            raise subprocess.TimeoutExpired("git", timeout)
    before = everything(folder)
    monkeypatch.setattr(saves.subprocess, "Popen", Waits)
    said = say(folder, "upload", "--to", ADDRESS)
    assert "NOT FINISHED YET" in said and "NEXT: when they have signed in, do the same again." in said and "STOPPED" not in said and said.endswith("0") and everything(folder) == before
    monkeypatch.setattr(saves.subprocess, "Popen", real)
    assert "Uploaded: 1 version." in say(folder, "upload", "--to", ADDRESS)


def test_a_repository_that_has_something(say, cloud, tmp_path, monkeypatch):
    """A README, or another project. It is not mixed, and it is never written over."""
    folder, *_ = saved(tmp_path, monkeypatch, say)
    other = tmp_path / "other"
    other.mkdir()
    gitted(other, "init", "--quiet", "--initial-branch=main")
    (other / "README.md").write_text("# ventas-cafe", encoding="utf-8")
    gitted(other, "add", ".")
    gitted(other, "-c", "user.name=Ana", "-c", "user.email=ana@example.com", "commit", "--quiet", "-m", "Initial commit")
    for branch in ("main", "another"):
        gitted(other, "push", "--quiet", cloud.as_uri(), f"HEAD:refs/heads/{branch}")
        there = gitted(cloud, "for-each-ref")
        said = say(folder, "upload", "--to", ADDRESS)
        assert f"STOPPED: {ADDRESS} is not empty, and it has something that is not in these versions" in said and "They make another repository, empty, without README" in said and "ana" not in said
        assert gitted(cloud, "for-each-ref") == there and not saves.home(folder)
        gitted(cloud, "update-ref", "-d", f"refs/heads/{branch}")
    assert "Uploaded: 1 version." in say(folder, "upload", "--to", ADDRESS)
    clone = tmp_path / "clone"
    gitted(tmp_path, "clone", "--quiet", cloud.as_uri(), str(clone))
    (clone / "README.md").write_text("# ventas-cafe", encoding="utf-8")
    gitted(clone, "add", "-f", "README.md")
    gitted(clone, "-c", "user.name=Ana", "-c", "user.email=ana@example.com", "commit", "--quiet", "-m", "Written in the page of GitHub")
    gitted(clone, "push", "--quiet")
    there = gitted(cloud, "for-each-ref")
    assert "is not empty, and it has something that is not in these versions" in say(folder, "upload") and gitted(cloud, "for-each-ref") == there


@pytest.mark.parametrize("what, says", [
    (("-c", "user.name=Ana", "-c", "user.email=ana@example.com", "commit", "--quiet", "-m", "Mine"), "FIX: some version was saved with another program, and it is signed with the name and the email address of a person"),
    (("commit", "--quiet", "-m", "La clave: password=Caf3-Solo-1"), "FIX: the name of a version has a password or a key"),
    (("commit", "--quiet", "-m", "Mine"), "FIX: plan.json, line 2: it looks like a password or a key\nFIX: some version has files that this guide does not save: notas de ana.txt")])
def test_what_another_program_saved_does_not_go_to_the_cloud(say, cloud, tmp_path, monkeypatch, what, says):
    folder, *_ = saved(tmp_path, monkeypatch, say)
    good = (folder / "plan.json").read_bytes()
    if "FIX: plan" in says:
        (folder / "plan.json").write_bytes(good.replace(b"{\n", b'{\n  "password": "Caf3-Solo-1",\n', 1))
        (folder / "notas de ana.txt").write_text("hola", encoding="utf-8")
        gitted(folder, "add", "-f", "plan.json", "notas de ana.txt")
    else:
        (folder / "plan.json").write_bytes(good + b"\n")
        gitted(folder, "add", "plan.json")
    gitted(folder, *what)
    (folder / "plan.json").write_bytes(good)
    say(folder, "save", "--message", "The last one is clean")
    said = say(folder, "upload", "--to", ADDRESS)
    assert "STOPPED: nothing was uploaded: there is something that cannot go to the cloud. It is not shown here.\n" in said and all(line in said for line in says.split("\n")) and not re.search("Caf3|ana@|Ana", said), said
    assert "To begin again, they take the folder .git out of the folder of the project, keep it in another place, and save a new first version." in said and not gitted(cloud, "for-each-ref") and not saves.home(folder)


def test_the_name_that_another_program_gave_is_looked_at_too(say, cloud, tmp_path, monkeypatch):
    """The one of a version, in what is shown here, and the one of a file, which would be seen in the cloud."""
    folder, there, _ = saved(tmp_path, monkeypatch, say)
    gitted(folder, "commit", "--quiet", "--allow-empty", "-m", "Lo que pide ana@example.com")
    for order in (("history",), ("show", "--version", "2"), ("look",), ("save", "--message", "Three")):
        said = say(folder, *order)
        assert "(not shown: it looks like it has a password, a key or an email address)" in said and "ana@" not in said, said
    (folder / "fabric" / "ana@example.com.txt").write_text("hola", encoding="utf-8")
    (folder / "ventas de ana@example.com.csv").write_text("1", encoding="utf-8")
    gitted(folder, "add", "-f", "fabric/ana@example.com.txt", "ventas de ana@example.com.csv")
    gitted(folder, "commit", "--quiet", "-m", "Mine")
    said = say(folder, "upload", "--to", ADDRESS)
    assert "FIX: the name of a file has an email address" in said and "ana@" not in said and not gitted(cloud, "for-each-ref"), said


def test_an_upload_that_was_cut(say, cloud, tmp_path, monkeypatch):
    folder, there, _ = saved(tmp_path, monkeypatch, say)
    real, asked = saves.git, []
    say(folder, "upload", "--to", ADDRESS)
    monkeypatch.setattr(saves, "git", lambda *words, **more: asked.append(words[1:]) or real(*words, **more))
    changed(there)
    say(folder, "save", "--message", "Two")
    asked.clear()
    say(folder, "upload")
    for when in range([order[0] for order in asked].index("push"), len(asked)):  # until then, nothing is written there
        monkeypatch.setattr(saves, "git", real)
        changed(there)
        say(folder, "save", "--message", f"Another, {when}")
        left = iter(range(when))

        def cut(*words, **more):
            if next(left, None) is None:
                raise Cut
            return real(*words, **more)
        monkeypatch.setattr(saves, "git", cut)
        with pytest.raises(Cut):
            say(folder, "upload")
        monkeypatch.setattr(saves, "git", real)
        assert "Match: yes" in say(folder, "upload") and gitted(cloud, "rev-parse", "main") == gitted(folder, "rev-parse", "main") and "ASK" not in say(folder, "history")


def test_another_repository(say, cloud, tmp_path, monkeypatch):
    folder, *_ = saved(tmp_path, monkeypatch, say)
    say(folder, "upload", "--to", ADDRESS)
    second = cloud.with_name("second.git")
    gitted(tmp_path, "init", "--quiet", "--bare", "--initial-branch=main", str(second))
    with (tmp_path / "git settings").open("a", encoding="utf-8") as settings:
        settings.write(f'[url "{second.as_uri()}"]\n\tinsteadOf = {ADDRESS}-2\n')
    real = saves.git
    for wrong, says in (("remote: Permission to tu-usuario/ventas-cafe-2.git denied to ana-cafe.\nfatal: unable to access 'https://github.com/': The requested URL returned error: 403", "the account that signed in can see that repository, and it cannot write in it. Nothing was uploaded."),
                        ("fatal: the remote end hung up unexpectedly", "the versions could not be uploaded. The ones of this computer are as they were. Do this again.")):
        monkeypatch.setattr(saves, "git", lambda *words, **more: (1, b"", wrong) if "push" in words else real(*words, **more))
        assert f"STOPPED: {says}" in (said := say(folder, "upload", "--to", f"{ADDRESS}-2")) and "ana-cafe" not in said
    monkeypatch.setattr(saves, "git", real)
    assert f"ASK: 1 version is not in their repository yet, {ADDRESS}-2." in say(folder, "history")
    assert "Uploaded: 1 version." in say(folder, "upload") and gitted(second, "log", "--format=%s", "main").strip() == SAID["es"][0] and "ASK" not in say(folder, "history")


def test_a_repository_with_the_other_algorithm(say, cloud, tmp_path, monkeypatch):
    """GitHub lets them choose it, and it cannot be changed later: the same order, again, would never end well."""
    folder, *_ = saved(tmp_path, monkeypatch, say)
    cloud.rename(cloud.with_name("before.git"))
    gitted(tmp_path, "init", "--quiet", "--bare", "--initial-branch=main", "--object-format=sha256", str(cloud))
    said = say(folder, "upload", "--to", ADDRESS)
    assert "STOPPED: " in said and "They make another repository" in said and "SHA-1" in said and "Uploaded" not in said and not gitted(cloud, "for-each-ref")


@pytest.mark.parametrize("launcher", ORDERS)
def test_each_launcher_only_knows_its_orders(tmp_path, monkeypatch, launcher):
    """Claude Code asks before it runs restore.py and upload.py, so nothing of theirs can be done with versions.py."""
    given = []
    monkeypatch.setattr(saves, "main", lambda *allowed: given.append(allowed))
    monkeypatch.setattr(fabric, "speak", lambda: given.append("speak"))
    runpy.run_path(str(ROOT / "skills" / "save-versions" / "scripts" / launcher), run_name="__main__")
    monkeypatch.undo()
    assert given == ["speak", ORDERS[launcher]]
    for order in [order for orders in ORDERS.values() for order in orders if order not in ORDERS[launcher]]:
        monkeypatch.setattr(sys, "argv", [launcher, order, str(tmp_path)])
        with pytest.raises(SystemExit) as ending:
            saves.main(*ORDERS[launcher])
        assert ending.value.code == 2


# ---------------------------------------------------------------- what cannot be in a version

LEAKED = ['password = "Caf3-Solo!"', 'df.option("password", "Caf3-Solo!")', '{"password": "Caf3-Solo!"}', "contraseña = 'Caf3-Solo!'", 'clave = "Caf3Solo2026"', 'api_key="Caf3-Solo!"', 'url = "Server=s;Database=d;User Id=u;Password=Caf3-Solo!;"',
          'dbutils.fs.mount("x", extra_configs={"fs.azure.account.key.x": "' + "Caf3" * 21 + 'So=="})', 'link = "https://cuenta.blob.core.windows.net/c?sv=2024&sig=Caf3Solo%2B"', 'headers = {"Authorization": "Bearer Caf3Solo.Caf3Solo.Caf3"}',
          'token = "ghp_Caf3SoloCaf3SoloCaf3SoloCaf3SoloCaf3"', 'x = "AKIACAF3SOLOCAF3SOLO"', 'address = "https://ana:Caf3-Solo!@example.com/cafe"', "-----BEGIN RSA PRIVATE KEY-----", 'secret_id = "Caf8Q~Caf3SoloCaf3SoloCaf3SoloCaf3Solo_"',
          "# usuario ana, contraseña: Caf3-Solo!", "PWD=Caf3-Solo!;", 'to = "ana.cafe@example.com"', "# preguntar a ana@example.co.uk", 'client_secret="Caf3-Solo!"', 'w = "https://api.example.com/v1?api_key=Caf3Solo99"',
          r'"body": "{\"client_secret\": \"Caf3-Solo!\"}"', '"from": "https://api.example.com/v1/orders?user=ana%40example.com"', '"api_key": {"type": "string", "defaultValue": "Caf3-Solo!"}']
CLEAN = ["password = config.password2", "password = get_password2()", "password = password", 'password = notebookutils.credentials.getSecret("https://cafe.vault.azure.net/", "sql-password")', 'key = "id_producto"', 'clave = "id_producto"', '"key": ["id_venta"],', 'token = notebookutils.credentials.getToken("pbi")', 'df.option("accessToken", token)',
         'abfss://11111111-2222-3333-4444-555555555555@onelake.dfs.fabric.microsoft.com/a', 'base = f"abfss://{workspace}@onelake.dfs.fabric.microsoft.com/{lakehouse}"', '"password": ""', 'Password={password};', '@pytest.fixture', 'F.col("a") @ b', "tokens = 3", "SELECT 'a@b'",
         '{"name": "pageToken", "field": ["nextPageToken"], "start": "*"}', "Contraseña: la escribe la persona en Fabric", '"value": {"value": "@utcnow()", "type": "Expression"}', "\\tformatString: #,0.00", '"clave_api": {"value": "@pipeline().parameters.clave_api", "type": "Expression"}']


@pytest.mark.parametrize("line", LEAKED)
def test_what_is_never_saved(line):
    assert saves.leaks(line) and saves.short(line) == "(not shown: it looks like it has a password, a key or an email address)"


@pytest.mark.parametrize("line", CLEAN)
def test_what_is_not_a_password(line):
    assert not saves.leaks(line)


def test_it_stops_before_saving_a_password(say, tmp_path, monkeypatch):
    folder, there, _ = ready(tmp_path, monkeypatch)
    before, gold = everything(folder), there.items["cafe_3_gold.Notebook"]
    good = gold["text"]
    gold["text"] = good.replace("\nSUMS = ", '\nclave_api = "Caf3-Solo-1"\n# ana@example.com\nSUMS = ')
    said = say(folder, "save", "--message", "One")
    assert "STOPPED: nothing was saved, and nothing was changed." in said and re.search(r"FIX: cafe_3_gold, cell 6, line \d+: it looks like a password or a key\nFIX: cafe_3_gold, cell 6, line \d+: it looks like an email address\n", said)
    assert not re.search("Caf3|ana|example", said) and f"cafe_3_gold is here: https://app.fabric.microsoft.com/groups/{there.number}/synapsenotebooks/" in said and everything(folder) == before
    gold["text"] = good
    assert "STOPPED" in (said := say(folder, "save", "--message", "la clave es password=Caf3-Solo-1 y ya")) and "FIX: the name of the version: it has" in said and "Caf3" not in said and not (folder / ".git").exists()
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    definitions.write(folder / "plan.json", plan | {"notes": "ana@example.com"})  # by hand
    said = say(folder, "save", "--message", "One")
    assert re.search(r"FIX: plan\.json, line \d+: it looks like an email address", said) and "ana" not in said and not (folder / ".git").exists()
    definitions.write(folder / "plan.json", plan)
    say(folder, "save", "--message", "One")
    gold["text"] = good.replace("\nSUMS = ", '\nclave_api = "Caf3-Solo-1"\nSUMS = ')
    said = say(folder, "look")  # and it does not show it either
    assert "now:    (not shown: it looks like it has a password, a key or an email address)" in said and "Caf3" not in said
    assert "nothing was saved, and nothing was changed" in (said := say(folder, "back", "--to", "1")) and "Caf3" not in said and names(folder) == ["One"] and not there.said("import")


def test_the_value_of_a_step_is_below_its_name(say, tmp_path, monkeypatch):
    """Fabric writes a pipeline with each thing in its own line. What a step takes from another place is not a password."""
    folder, there, _ = ready(tmp_path, monkeypatch)
    pipeline = there.items["cafe_pipeline.DataPipeline"]
    found = json.loads(pipeline["text"])
    given = found["properties"]["activities"][0]["typeProperties"]["parameters"] = {"api_key": {"value": "Caf3-Solo-1", "type": "string"}}
    pipeline["text"] = json.dumps(found, indent=2)
    said = say(folder, "save", "--message", "One")
    assert re.search(r"FIX: cafe_pipeline, pipeline-content\.json, line \d+: it looks like a password or a key\n", said) and "Caf3" not in said and not (folder / ".git").exists(), said
    given["api_key"] = {"value": "@pipeline().parameters.api_key", "type": "Expression"}
    pipeline["text"] = json.dumps(found, indent=2)
    assert "Version 1, saved" in say(folder, "save", "--message", "One")


def test_the_people_of_a_role_are_not_saved(say, tmp_path, monkeypatch):
    """They are put in Fabric, and they are not a change of the model."""
    folder, there = whole(tmp_path, monkeypatch, RULES)
    say(folder, "save", "--message", "One")
    role = next(path for path in there.items["cafe_model.SemanticModel"]["files"] if path.startswith("definition/roles/"))
    there.items["cafe_model.SemanticModel"]["files"][role] += b"\n\tmember ana@example.com\n\n\tmember '11111111-2222-3333-4444-555555555555'\n\t\tidentityProvider: AzureAD\n"
    assert "Nothing has changed since version 1" in say(folder, "look")
    changed(there, first=True)
    assert "Version 2, saved" in say(folder, "save", "--message", "Two")
    assert "ana" not in gitted(folder, "log", "-p", "--format=%an").replace("fabric-starter", "") and "member" not in gitted(folder, "show", f"HEAD:fabric/cafe_model.SemanticModel/{role}")


def test_a_schedule_is_not_in_a_version(say, tmp_path, monkeypatch):
    """Fabric can give it with the pipeline, in a file of its own. If it went back with the code, the load would run again at the hours of that day."""
    folder, there, _ = ready(tmp_path, monkeypatch)
    pipeline = there.items["cafe_pipeline.DataPipeline"]
    good = pipeline["text"]

    def now(text, hour):
        pipeline["files"] = {".platform": b"{}\n", "pipeline-content.json": text.encode("utf-8"), ".schedules": json.dumps({"schedules": [{"enabled": True, "jobType": "Execute", "configuration": {"type": "Daily", "times": [hour]}}]}).encode("utf-8")}
    now(good, "06:00")
    say(folder, "save", "--message", "One")
    now(good.replace('"concurrency": 1', '"concurrency": 2'), "21:00")
    assert "cafe_pipeline, written" in say(folder, "back", "--to", "1")
    assert sorted(pipeline["sent"]) == [".platform", "pipeline-content.json"] and "schedules" not in gitted(folder, "log", "--name-only", "--format=%s")


# ---------------------------------------------------------------- what Claude reads

def skill(name="save-versions"):
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


def test_the_skill_only_allows_what_changes_nothing_in_fabric():
    """And it says how to wait for a slow command with the same words as the other guides."""
    allowed = re.search(r"^allowed-tools: (.*)$", skill(), re.MULTILINE).group(1)
    assert allowed == ", ".join(f'{tool}(python "${{CLAUDE_SKILL_DIR}}/scripts/versions.py" *)' for tool in ("Bash", "PowerShell"))
    waiting = r"Fabric is slow: always set the timeout.*?Never change the permission settings\."
    assert {re.search(waiting, skill(name)).group(0) for name in ("save-versions", "table-care", "new-data", "live-data")} == {re.search(waiting, skill()).group(0)}
    assert len(re.search(r"^description: (.*)$", skill(), re.MULTILINE).group(1)) <= 1024


def test_each_command_of_the_skill_exists(capsys):
    """The ones of these scripts, with their options, and the ones of the other guides that repeat the load."""
    text = skill()
    for launcher, orders in ORDERS.items():
        assert (ROOT / "skills" / "save-versions" / "scripts" / launcher).exists() and f"/scripts/{launcher}" in text and all(f"`{order} " in text or f"|{order}" in text or f"{order}|" in text for order in orders)
    for other in re.findall(r'\$\{CLAUDE_SKILL_DIR\}/\.\./(\S+?\.py)"', text):
        assert (ROOT / "skills" / other).exists()
    assert {what for what in re.findall(r"/fabric-starter:([\w-]+)", text)} <= {"new-project", "new-data", "live-data", "table-care", "data-rules", "to-production", "save-versions"}
