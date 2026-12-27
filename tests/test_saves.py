"""Versions of a project: save one, see what changed, go back to it, and upload them. The Git is the real one, in the folder of each test, and Fabric lives in memory. The data are the ones of
the coffee, whose numbers come out of its files: a piece that did not go back, or a load that nobody did, is seen in them."""
import json
import pathlib
import re
import shutil
import subprocess
import sys

import pytest

import build
import care
import definitions
import fabric
import incremental
import live
import saves
from conftest import begin
from test_apply_run import load
from test_care import with_care  # noqa: F401
from test_coffee import until_the_second_day
from test_live_steps import with_live
from test_production import deploy, everything
from test_steps import Cut, deletes, every_cut, state_of, step

ROOT = pathlib.Path(__file__).resolve().parents[1]
ORDERS = {"versions.py": ("look", "save", "history", "show"), "restore.py": ("back",), "upload.py": ("upload",)}
SAID = {"es": ("Todo funciona: 19.004,1", "Como estaba antes de volver a la versión 1", "Vuelve a la versión 1"),  # the names that the versions have in the video
        "en": ("Everything works: 19,004.1", "How it was before going back to version 1", "Back to version 1")}
TAX = {"es": ('["total_ventas", "(`unidades` * `precio`)"]', '["total_ventas", "(`unidades` * `precio` * 1.10)"]'),  # the change of the video: somebody puts it in gold, in Fabric itself
       "en": ('["total_sales", "(`units` * `price`)"]', '["total_sales", "(`units` * `price` * 1.10)"]')}
ADDRESS = "https://github.com/tu-usuario/ventas-cafe"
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


def gitted(folder, *words):
    """What the Git of the person says in a folder: the one of VS Code, for example."""
    return subprocess.run([shutil.which("git"), "-C", str(folder), *words], capture_output=True, check=True).stdout.decode("utf-8")


def changed(there, lang="es", name="cafe_3_gold.Notebook"):
    """Somebody puts the tax in the sales, in Fabric itself."""
    right, wrong = TAX[lang]
    assert there.items[name]["text"].count(right) == 1
    there.items[name]["text"] = there.items[name]["text"].replace(right, wrong)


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
    said = say(folder, "look")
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
    assert "next step: with the new-data guide (/fabric-starter:new-data): the first load is missing. The notebooks are ready" in capsys.readouterr().out

    load(folder, "--full", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert coffee.totals() == friday and said.count("Match: yes") == 6 and "NO, something is wrong" not in said
    build.status(build.Project(folder))
    assert "next step: none, the project is built" in capsys.readouterr().out

    said = say(folder, "history")
    assert re.fullmatch(r"THE VERSIONS OF Cafe\n1 · [\d: -]{16} · (.*)\n    the first one: 6 pieces and the plan\n2 · [\d: -]{16} · (.*)\n    changed: cafe_3_gold\n3 · [\d: -]{16} · (.*)\n    changed: cafe_3_gold\n\n"
                        r"The one of now is the last one\. Not in any of them: the data, .*\n", said).groups() == SAID[lang]
    said = say(folder, "show", "--version", "2")  # the change of the tax is not lost
    assert SAID[lang][1] in said and TAX[lang][0] in said and TAX[lang][1] in said and re.search(r"\nIn Git: [0-9a-f]{40}\n", said)
    assert "Nothing has changed since version 3" in say(folder, "look") and coffee.totals() == friday


def test_what_there_is_in_a_version(say, tmp_path, monkeypatch, capsys):
    """The page of GitHub, as in the video: each thing with the name of the version that changed it for the last time."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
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
    folder, there, _ = until_the_second_day(tmp_path, monkeypatch)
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
def test_cut_at_any_moment_the_same_back_goes_on(say, tmp_path, monkeypatch, capsys, how):
    folder, there, _ = until_the_second_day(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    right = there.items["cafe_3_gold.Notebook"]["text"]
    changed(there)
    monkeypatch.setattr(shutil, "rmtree", rmtree)

    def back():
        begin(monkeypatch)
        monkeypatch.setattr(sys, "argv", ["restore.py", "back", str(folder), "--to", "1"])
        saves.main("back")
    for said, where in every_cut(folder, there, how, back, monkeypatch, capsys):
        state = state_of(folder)
        assert names(folder) == ["One", *SAID["es"][1:]] and "Version 3, saved: back to version 1." in said and "back" not in state, where
        assert there.items["cafe_3_gold.Notebook"]["text"] == right and state["first_load"] == {"full": True, "started": False} and set(there.said("import")) <= {"cafe_3_gold.Notebook"}, where
        assert build.Project(folder).out_of_date() == [] and not {"writing", "creating"} & set(state), where


def test_cut_between_two_orders_of_git(say, tmp_path, monkeypatch, capsys):
    """The computer is switched off while it writes the version: it is there whole, or there is nothing, and the same order ends the work."""
    folder, there, _ = until_the_second_day(tmp_path, monkeypatch)
    monkeypatch.setattr(shutil, "rmtree", rmtree)
    real, at_the_start, twice = saves.git, tmp_path / "at the start", 0
    for command, count in (("save", 1), ("back", 3)):
        if command == "back":
            changed(there)
        wrong = there.items["cafe_3_gold.Notebook"]["text"]
        shutil.copytree(folder, at_the_start)
        for when in range(1, 200):
            asked = []

            def cut(*words, **more):
                asked.append(words)
                if len(asked) >= when:
                    raise Cut
                return real(*words, **more)
            monkeypatch.setattr(saves, "git", cut)
            order = ("save", "--message", "One") if command == "save" else ("back", "--to", "1")
            try:
                say(folder, *order)
                break
            except Cut:
                pass
            monkeypatch.setattr(saves, "git", real)
            (folder / "loading.lock").unlink(missing_ok=True)  # the process is not there any more
            said = say(folder, *order)
            assert len(names(folder)) == count and "STOPPED" not in said and not gitted(folder, "status", "--porcelain"), f"cut at its order {when}, {asked[-1]}: {said}"
            twice += "already" in said
            shutil.rmtree(folder)
            shutil.copytree(at_the_start, folder)
            there.items["cafe_3_gold.Notebook"]["text"] = wrong
        assert when > 5
        monkeypatch.setattr(saves, "git", real)
        shutil.rmtree(at_the_start)
    assert twice  # in some of them, the version was already there


def test_what_waits_for_a_back_that_was_cut(say, tmp_path, monkeypatch, capsys):
    folder, there, _ = until_the_second_day(tmp_path, monkeypatch)
    say(folder, "save", "--message", "One")
    changed(there)
    say(folder, "save", "--message", "Two")
    changed(there, name="cafe_3_gold.Notebook") if False else None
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
    monkeypatch.undo()


def test_two_windows(say, tmp_path, monkeypatch):
    folder, there, _ = until_the_second_day(tmp_path, monkeypatch)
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
