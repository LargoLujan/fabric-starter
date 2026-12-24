"""Another day, in a new conversation: what the script says of a project that was left half done, and that nothing is written over it."""
import json
import sys

import pytest

import build
from test_steps import built


def said(monkeypatch, capsys, *words):
    """What a command prints, run in the folder of the projects."""
    monkeypatch.setattr(sys, "argv", ["build.py", *words])
    capsys.readouterr()
    build.main()
    return capsys.readouterr().out


@pytest.fixture
def one_plan(tmp_path, monkeypatch, capsys):
    """A plan that was agreed yesterday, with nothing in Fabric yet."""
    monkeypatch.chdir(tmp_path)
    said(monkeypatch, capsys, "draft", "ventas-cafe", "--project", "Ventas café", "--workspace", "w", "--from", "example", "--lang", "es")
    (tmp_path / "notes").mkdir()
    (tmp_path / "notes" / "plan.json").write_text("not of this guide", encoding="utf-8")
    return tmp_path / "ventas-cafe" / "plan.json"


@pytest.mark.parametrize("name", ["Ventas café", "ventas cafe", "ventas-cafe"])
def test_the_command_of_the_web_page_pasted_again(one_plan, monkeypatch, capsys, name):
    before, checked = one_plan.read_bytes(), []
    monkeypatch.setattr(build, "check", checked.append)
    out = said(monkeypatch, capsys, "start", "lang=es", f"project={name}", "workspace=w", "from=file")
    assert out.startswith("ALREADY HERE: Ventas café, in the folder ventas-cafe.\nASK before anything else") and 'status "ventas-cafe"' in out and "STILL TO ASK" not in out
    assert "They can also keep this name, because nothing of that project is in Fabric" in out and not checked and one_plan.read_bytes() == before
    assert "STILL TO ASK" in said(monkeypatch, capsys, "start", "lang=es", f"project={name}", "workspace=w", "from=file", "--again") and checked.pop() == "w"
    assert "STILL TO ASK" in said(monkeypatch, capsys, "start", "lang=es", "project=Ventas de té", "workspace=w", "from=file") and checked == ["w"]
    monkeypatch.chdir(one_plan.parent)  # with the project itself open
    assert "ALREADY HERE: Ventas café, in the current folder" in said(monkeypatch, capsys, "start", f"project={name.replace('-', ' ')}")


def test_a_plan_is_never_written_over(one_plan, monkeypatch, capsys):
    before, again = one_plan.read_bytes(), ("draft", "ventas-cafe", "--project", "Ventas café", "--workspace", "other", "--from", "example", "--lang", "es")
    with pytest.raises(SystemExit, match="already has a plan, and nothing of it is in Fabric. Nothing was changed. .* If it is of another day, ask them first"):
        said(monkeypatch, capsys, *again)
    assert one_plan.read_bytes() == before
    said(monkeypatch, capsys, *again, "--again")  # only when it has to be made again
    assert json.loads(one_plan.read_text(encoding="utf-8"))["workspace"] == "other"
    (one_plan.parent / "state.json").write_text('{"items": {}, "done": [], "written": {}}', encoding="utf-8")
    with pytest.raises(SystemExit, match="already has a project"):
        said(monkeypatch, capsys, *again, "--again")
    assert "They can also keep this name" not in said(monkeypatch, capsys, "start", "lang=es", "project=Ventas café")


def test_status_says_how_to_go_on(one_plan, tmp_path, monkeypatch, capsys):
    out = said(monkeypatch, capsys, "status", "ventas-cafe")
    assert "project: Ventas café\nlanguage: es" in out and "next step: bronze. Nothing of it is in Fabric: show them the plan again" in out and "About" not in out
    with pytest.raises(SystemExit, match="The project with that name is in the folder ventas-cafe: do the same with it"):
        said(monkeypatch, capsys, "status", "Ventas café")
    with pytest.raises(SystemExit, match="Check the folder, or make the project first"):
        said(monkeypatch, capsys, "status", "Ventas de té")
    folder, there = built(tmp_path / "other", monkeypatch, "silver")
    out = said(monkeypatch, capsys, "status", str(folder))
    assert "steps done: bronze\nnext step: silver\nAbout " in out and "to tell the person before their yes" in out and not there.orders
