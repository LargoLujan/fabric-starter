"""How the guide talks to Fabric: too many questions, no permission, and one order that does the steps of others. And that the Fabric of these tests answers as it should."""
import json
import os
import pathlib
import re
import shutil
import subprocess

import pytest

import build
import definitions
import fabric
from conftest import begin
from fake_fabric import FakeFabric


ITEM = "workspaces/W/items/I"
ASKED = {"GET": (None, "post"), "POST": ({"a": 1}, "post"), "PATCH": ({"a": 1}, "patch"), "DELETE": (None, "delete")}


@pytest.mark.parametrize("headers, wait", [({"Retry-After": "7"}, 7), ({"retry-after": "55"}, 55), ({}, 30), ({"Retry-After": "Wed, 21 Oct 2026 07:28:00 GMT"}, 30)])
@pytest.mark.parametrize("method", ASKED)
def test_too_many_questions_are_asked_again_when_fabric_says(monkeypatch, capsys, method, headers, wait):
    """Whatever the method: Fabric has not looked at it yet, so an order is not done twice."""
    there, (body, how) = FakeFabric(monkeypatch), ASKED[method]
    there.reply(ITEM, {"well": True})
    there.reply(ITEM, status=429, headers=headers, times=3)
    assert fabric.api("fabric", ITEM, body, method=how) == {"well": True}
    assert there.calls == [(method, ITEM, body)] * 4 and there.clock == 3 * wait
    assert capsys.readouterr().out.count(f"asks to wait {fabric.lasted(wait)}, and then this goes on") == 3


def test_too_many_questions_for_too_long(monkeypatch, capsys):
    there = FakeFabric(monkeypatch)
    there.reply(ITEM, status=429)
    with pytest.raises(SystemExit, match="Fabric answered 429. It is getting too many questions from this account. Wait a few minutes, and do this same step again."):
        fabric.api("fabric", ITEM, {})
    assert len(there.calls) == 4 and there.clock == 90
    begin(monkeypatch, 20)  # seconds: it cannot wait for thirty
    with pytest.raises(SystemExit) as ended:
        fabric.api("fabric", ITEM, {})
    assert ended.value.code == 0 and "NOT FINISHED YET, and nothing is wrong: Fabric is getting too many questions, and it asks to wait 30 s." in capsys.readouterr().out and there.clock == 90


def test_who_does_not_use_api_waits_too(monkeypatch):
    """The scripts also ask some things without it, because an answer with an error is something else there."""
    there = FakeFabric(monkeypatch)
    there.make("cafe_2_silver.Notebook", "# Fabric notebook source")
    there.reply("/", status=429, times=1)
    assert build.workspace_name(f"https://app.fabric.microsoft.com/groups/{'0' * 8}-0000-0000-0000-{'0' * 12}/list") == "w"
    there.reply("getDefinition", status=429, headers={"Retry-After": "3"}, times=2)
    assert fabric.definition(f"workspaces/W/items/{there.items['cafe_2_silver.Notebook']['id']}") == {"notebook-content.py": b"# Fabric notebook source"} and there.clock == 36


def test_only_who_asks_for_the_headers_gets_them(monkeypatch):
    there = FakeFabric(monkeypatch)
    there.reply("operations", {"status": "Año"}, headers={"x-ms-operation-id": "O"})
    assert json.loads(fabric.run("api", "-A", "fabric", "operations/O")[1]) == {"status_code": 200, "text": {"status": "Año"}}
    assert json.loads(fabric.run("api", "-A", "fabric", "operations/O", "--show_headers")[1])["headers"] == {"x-ms-operation-id": "O"}


def test_without_permission_it_says_what_is_missing(monkeypatch):
    there = FakeFabric(monkeypatch)
    there.reply("workspaces/", status=403)
    with pytest.raises(SystemExit, match="Fabric answered 403. Your account does not have permission for this. It usually needs to be Contributor in the workspace, or more: whoever runs the workspace gives that role, in Manage access.\n.*InsufficientPrivileges"):
        fabric.api("fabric", ITEM)
    with pytest.raises(SystemExit, match="It usually needs to be Admin in the workspace: whoever"):
        fabric.api("fabric", "workspaces/W/roleAssignments", role="Admin")
    assert len(there.calls) == 2  # nobody asks again what is not allowed
    for code in ("Forbidden", "InsufficientPrivileges"):  # and the other orders of fab, which end badly
        monkeypatch.setattr(fabric, "run_now", lambda *words: (1, f"[{code}] Access is forbidden"))
        with pytest.raises(SystemExit, match=rf"fab import failed.\n\[{code}\] Access is forbidden\nYour account does not have permission for this. It usually needs to be Contributor"):
            fabric.fab("import", "w.Workspace/a.Notebook")


def test_the_order_to_do_again_is_the_one_that_the_person_asked_for(monkeypatch, capsys):
    """deploy does the steps of others. When its time ends, silver again would be only a part of what is missing."""
    FakeFabric(monkeypatch)
    with fabric.part_of("deploy"):
        fabric.show(open_it="https://a", next_step="gold")  # what comes next, deploy knows it
        with fabric.part_of("apply"):  # and it is the one of outside that counts
            with pytest.raises(SystemExit) as ended:
                fabric.leave("it goes on in Fabric", "NEXT: do run. It waits for this same care.")
        with pytest.raises(SystemExit, match="gold did not finish\nWhen it is solved, do deploy again, and not only this step: it goes on from where it was.$"):
            fabric.stop("gold did not finish")
        begin(monkeypatch)
    said = capsys.readouterr().out
    assert ended.value.code == 0 and said.startswith("open it: https://a\n\nNOT FINISHED YET") and "next step" not in said
    assert said.endswith("after ten minutes. NEXT: do deploy again. It goes on from where it was, and does nothing twice.\n") and "do run" not in said


def test_the_one_who_watches_says_it_too(monkeypatch):
    begin(monkeypatch, 0)
    now = fabric.time.time() + 100
    with fabric.part_of("deploy"):
        fabric.if_it_ends(later="NEXT: do run.", note=" Until then, the report has the numbers of before.")
        words, over = fabric.overdue(now)
    assert over and words.endswith("NEXT: do deploy again. It goes on from where it was, and does nothing twice. Until then, the report has the numbers of before.")
    assert fabric.overdue(now)[0].endswith("NEXT: do run. Until then, the report has the numbers of before.")  # and out of it, everything is as before


def test_a_wait_without_answers_inside_a_bigger_order(monkeypatch):
    there = FakeFabric(monkeypatch)
    now = fabric.time.time()
    monkeypatch.setattr(fabric.time, "time", lambda: now + there.clock)
    monkeypatch.setattr(there, "asks", lambda *words: (1, "[InternalServerError] no"))
    with pytest.raises(SystemExit) as stopped, fabric.part_of("deploy"):
        fabric.wait_for(ITEM, "R", now, "NEXT: do the same again now.")
    assert str(stopped.value).count("do deploy again") == 2 and "do the same again" not in str(stopped.value)  # in what stopped it, and at the end


def test_two_workspaces_are_not_mixed(tmp_path, monkeypatch):
    """What is made in one is not in the other, although it has the same name."""
    tests = FakeFabric(monkeypatch, "Tests")
    monkeypatch.setattr(build.shutil, "which", lambda name: name)
    alone = tests.make("cafe_3_gold.Notebook", "# tests")
    assert fabric.fab("get", "Tests.Workspace", "-q", "id") == "W"
    ours = tests.also("Production")
    assert fabric.run("exists", "Production.Workspace/cafe_3_gold.Notebook") == (0, "false") and fabric.run("exists", "Another.Workspace") == (0, "false")
    piece = tmp_path / "cafe_3_gold.Notebook"
    definitions.platform(piece, "Notebook", "cafe_3_gold")
    definitions.write(piece / "notebook-content.py", "# production")
    fabric.fab("import", "Production.Workspace/cafe_3_gold.Notebook", "-i", str(piece), "--format", ".py", "-f")
    number = fabric.fab("get", "Production.Workspace/cafe_3_gold.Notebook", "-q", "id")
    assert number != alone and tests.items["cafe_3_gold.Notebook"]["text"] == "# tests" and ours.items["cafe_3_gold.Notebook"]["sent"]["notebook-content.py"] == (piece / "notebook-content.py").read_bytes()
    assert ours.said("import") == ["cafe_3_gold.Notebook"] and not tests.orders
    place = fabric.fab("get", "Production.Workspace", "-q", "id")
    assert re.fullmatch(build.GUID, place) and fabric.api("fabric", f"workspaces/{place}")["displayName"] == "Production"
    assert [one["displayName"] for one in fabric.api("fabric", "workspaces")["value"]] == ["Tests", "Production"]
    assert fabric.api("fabric", f"workspaces/{place}/items/{number}") == {"id": number, "displayName": "cafe_3_gold", "type": "Notebook", "description": "", "workspaceId": place}
    for path in (f"workspaces/{place}/items/{alone}", f"workspaces/W/items/{number}", "workspaces/X/items"):  # each number is only in its own one
        with pytest.raises(SystemExit, match="Fabric answered 404"):
            fabric.api("fabric", path)
    with pytest.raises(SystemExit, match="The Workspace 'Another.Workspace' could not be found"):
        fabric.fab("rm", "Another.Workspace/cafe_3_gold.Notebook", "-f")
    fabric.fab("rm", "Production.Workspace/cafe_3_gold.Notebook", "-f")
    assert list(tests.items) == ["cafe_3_gold.Notebook"] and not ours.items


def test_what_the_pretend_fabric_changes_and_what_it_is_told_to_answer(monkeypatch):
    there = FakeFabric(monkeypatch)
    item = f"workspaces/W/items/{there.make('cafe_3_gold.Notebook')}"
    fabric.api("fabric", item, {"description": "Adds up the sales"}, method="patch")
    assert fabric.api("fabric", "workspaces/W/items")["value"][0]["description"] == "Adds up the sales" and there.calls[0] == ("PATCH", item, {"description": "Adds up the sales"})
    made = fabric.api("fabric", f"{item}/jobs/RunNotebook/schedules", {"enabled": True})
    fabric.api("fabric", f"{item}/jobs/RunNotebook/schedules/{made['id']}", {"enabled": False}, method="patch")
    assert fabric.api("fabric", f"{item}/jobs/RunNotebook/schedules") == {"value": [{"id": made["id"], "enabled": False}]}
    fabric.api("fabric", f"{item}/jobs/RunNotebook/schedules/{made['id']}", method="delete")
    assert fabric.api("fabric", f"{item}/jobs/RunNotebook/schedules") == {"value": []}
    there.model = lambda query: {"[Sales]": 10849.2 if "Food" in query else 19004.1}
    ask = lambda query: fabric.api("powerbi", "groups/W/datasets/D/executeQueries", {"queries": [{"query": query}]})["results"][0]["tables"][0]["rows"]  # noqa: E731
    assert ask("EVALUATE all") == [{"[Sales]": 19004.1}] and ask("EVALUATE Food") == [{"[Sales]": 10849.2}]
    there.reply("connections", lambda body: {"id": body["name"]}, method="POST")
    there.reply("connections", {"value": []}, method="GET")
    assert fabric.api("fabric", "connections", {"name": "a"}) == {"id": "a"} and fabric.api("fabric", "connections") == {"value": []}
    with pytest.raises(AssertionError, match="does not know what to answer to GET capacities: tell it with reply"):
        fabric.api("fabric", "capacities")


needs_git = pytest.mark.skipif(not shutil.which("git"), reason="there is no Git here")


@needs_git
def test_a_test_does_not_use_the_git_of_this_computer(tmp_path):
    for order in (["git", "--version"], [shutil.which("git"), "status"], "git status", f'"{shutil.which("git")}" status'):
        with pytest.raises(pytest.fail.Exception, match="uses the Git of this computer"):
            subprocess.run(order, cwd=tmp_path, capture_output=True)


@needs_git
def test_and_who_asks_for_it_has_one_only_for_its_folder(git, tmp_path):
    def ask(*words, **more):
        return subprocess.run([shutil.which("git"), *words], capture_output=True, text=True, **more)
    (git / "cafe").mkdir()
    assert ask("init", cwd=git / "cafe").returncode == 0 and ask("-C", "cafe", "status", cwd=git).returncode == 0
    assert not ask("config", "--get", "user.email", cwd=git / "cafe").stdout  # nobody has set it up
    (git / "other").mkdir()
    assert "not a git repository" in ask("status", cwd=git / "other").stderr
    for place in (pathlib.Path(__file__).parent, tmp_path.parent):
        with pytest.raises(pytest.fail.Exception, match="outside its own folder"):
            ask("status", cwd=place)
        with pytest.raises(pytest.fail.Exception, match="outside its own folder"):
            ask("-C", os.fspath(place), "status", cwd=git)
