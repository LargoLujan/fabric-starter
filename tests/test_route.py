"""What the person needs, and the pieces that come from it: every answer gives a whole map, and the guides and the web page say the same."""
import itertools
import json
import pathlib
import re
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/new-project/scripts"))
import build
import care
import incremental
import live
import route
from test_incremental import example, tables_in_fabric
from test_live import without_fabric  # noqa: F401

ALL = [dict(zip(route.QUESTIONS, answers)) for answers in itertools.product(*([option["id"] for option in question["options"]] for question in route.QUESTIONS.values()))]


def test_every_answer_gives_one_piece_of_each_kind():
    for needs in ALL:
        names = [piece["id"] for piece in route.pieces(needs)]
        assert names[:6] == build.STEPS and len(set(names)) == len(names)
        assert ("new-data" in names) == (needs["change"] != "all") and ("live" in names) == (needs["fresh"] in ("min", "live"))
        assert ("schedule" in names) == (needs["fresh"] in ("day", "min"))


def test_every_text_is_in_the_two_languages():
    for question in route.QUESTIONS.values():
        assert len(question["en"]["short"]) <= 12 and len(question["es"]["short"]) <= 12 and 2 <= len(question["options"]) <= 4  # what a card of Claude Code admits
        assert all(option[lang][part] for option in question["options"] for lang in ("en", "es") for part in ("label", "like", "tech"))
    assert all(piece[lang][part] for piece in route.ROUTE["pieces"] for lang in ("en", "es") for part in ("name", "need", "tech", "why", "how", "result"))
    assert all((ROOT / "skills" / piece["guide"] / "SKILL.md").exists() for piece in route.ROUTE["pieces"] if "guide" in piece)


@pytest.mark.parametrize("lang", ["en", "es"])
def test_the_guide_and_the_page_say_the_same(lang):
    guide = (ROOT / f"guide/{lang}.md").read_text(encoding="utf-8")
    for question in route.QUESTIONS.values():
        assert question[lang]["ask"] in guide
        assert all(f"| {option[lang]['label']} | {option[lang]['like']}. *{option[lang]['tech']}* |" in guide for option in question["options"])


def test_a_wrong_answer_says_the_right_ones():
    with pytest.raises(ValueError, match="fresh=ask|day|min|live"):
        route.read(["fresh=now"])
    assert route.read(["fresh=day"]) == {**route.DEFAULT, "fresh": "day"}


def drafted(tmp_path, monkeypatch, *needs):
    monkeypatch.setattr(sys, "argv", ["build.py", "draft", str(tmp_path / "cafe"), "--project", "Cafe", "--workspace", "w", "--from", "example", "--lang", "es", "--needs", *needs])
    build.main()
    return build.Project(tmp_path / "cafe").plan


def test_the_answers_choose_and_the_plan_shows_what_comes_later(tmp_path, monkeypatch, capsys):
    plan = drafted(tmp_path, monkeypatch, "fresh=day", "change=hist", "who=sql")
    out = capsys.readouterr().out
    assert plan["destination"]["type"] == "Warehouse" and plan["needs"]["change"] == "hist" and not build.validate(plan)
    assert "| 7. Solo lo nuevo, con histórico |" in out and "| 8. Horario |" in out and "| 9. Cuidado de las tablas |" in out
    plan["needs"]["change"] = "nothing"
    assert any("needs.change" in problem for problem in build.validate(plan))


@pytest.mark.parametrize("change, main, joined", [("all", "merge", "merge"), ("new", "append", "merge"), ("fix", "merge", "merge"), ("hist", "merge", "history")])
def test_the_new_data_starts_from_what_they_said(tmp_path, monkeypatch, change, main, joined):
    plan = drafted(tmp_path, monkeypatch, f"change={change}")
    plan["incremental"] = incremental.propose(plan)
    tables = plan["incremental"]["tables"]
    assert (tables["ventas"]["silver"], tables["productos"]["silver"]) == (main, joined) and not incremental.validate(plan)


def test_a_project_of_before_goes_on_as_it_was(tmp_path, monkeypatch, capsys):
    plan = example(tmp_path, monkeypatch)
    plan.pop("needs", None)
    capsys.readouterr()
    assert build.print_plan(plan) and "| 7." not in capsys.readouterr().out


def test_every_step_tells_its_story(capsys):
    for name in build.STEPS:
        route.print_piece(route.DEFAULT, name, "es")
    assert len(re.findall(r"^About .*Qué necesitas.*Por qué esta.*Cómo funciona.*Qué te queda", capsys.readouterr().out, re.M)) == 6


def test_the_minutes_of_a_schedule_in_words():
    config = {"type": "Cron", "interval": 15, "localTimeZoneId": "UTC", "endDateTime": "2027-01-01T00:00:00"}
    assert care.said({"configuration": config, "enabled": True}).startswith("every 15 minutes")
    assert care.said({"configuration": {**config, "interval": 120}, "enabled": True}).startswith("every 2 hour")


def test_the_letters_that_the_person_says_are_understood():
    assert route.read(["fresh=C", "change=d", "who=A", "code=B"]) == {"fresh": "min", "change": "hist", "who": "report", "code": "no"}
    with pytest.raises(ValueError):
        route.read(["code=D"])


@pytest.mark.parametrize("kind, joined", [("integer", "cliente"), ("text", None)])
def test_a_column_with_only_the_name_of_the_table_points_to_it(kind, joined):
    orders = {"key": ["pedido"], "columns": {"pedido": {"type": "integer"}, "cliente": {"type": kind}}}
    assert build.pointer(orders, "clientes", {"key": ["id"], "columns": {"id": {"type": kind}}}) == joined


@pytest.mark.parametrize("needs", ALL, ids=lambda needs: "-".join(needs.values()))
def test_no_answer_promises_what_the_guides_refuse(tmp_path, monkeypatch, needs):
    """Each answer, in each way of bringing files that fits it, goes through the plan of every piece of its map."""
    for load in ["notebook"] if needs["code"] == "yes" else ["copy", "notebook"]:
        monkeypatch.setattr(sys, "argv", ["build.py", "draft", str(tmp_path / load), "--project", "Cafe", "--workspace", "w", "--from", "example", "--load", load, "--needs", *(f"{name}={value}" for name, value in needs.items())])
        build.main()
        project = build.Project(tmp_path / load)
        plan = project.plan
        assert build.validate(plan) == []
        names = [piece["id"] for piece in route.later(needs)]
        if "new-data" in names:
            plan["incremental"] = incremental.propose(plan)
            assert incremental.validate(plan) == []
        if "live" in names:
            origin = live.example_of(project)
            plan["live"] = live.propose(plan, origin, live.sources.look(origin)) | {"via": "eventhouse" if needs["fresh"] == "live" else "files"}
            plan["live"]["join"] = live.join_of(plan, plan["live"])
            assert live.validate(plan, project.state) == []
            project.state["live"] = plan["live"]
        if "care" in names:
            plan["care"] = care.propose(project, 7, False)
            assert care.validate(project) == []


@pytest.mark.parametrize("change", ["new", "fix", "hist"])
@pytest.mark.parametrize("load", ["notebook", "copy", "dataflow", "copyjob"])
def test_the_tables_of_a_connection_too(change, load):
    plan = tables_in_fabric() | {"source": "connection", "connection": {"id": "C", "name": "Shop"}, "load": load, "needs": {**route.DEFAULT, "change": change}}
    plan["incremental"] = incremental.propose(plan)
    refused = load == "copyjob"
    assert bool(incremental.validate(plan)) == refused
    assert any("Copy job this guide cannot" in problem for problem in build.validate(plan)) == refused


def test_what_is_left_is_said_until_it_is_done(tmp_path, monkeypatch, capsys):
    drafted(tmp_path, monkeypatch, "fresh=day", "change=fix")
    project = build.Project(tmp_path / "cafe")
    capsys.readouterr()
    build.print_later(project)
    assert capsys.readouterr().out.count("not done yet") == 3
    project.state |= {"schedules": {"live_notebook": "S"}}  # that of another piece does not count
    build.print_later(project)
    assert capsys.readouterr().out.count("not done yet") == 3
    project.state |= {"incremental": {}, "schedules": {"pipeline": "S"}, "items": {"care_notebook": "C"}}
    build.print_later(project)
    assert "not done yet" not in capsys.readouterr().out


def test_what_was_not_asked_is_not_put_in_their_mouth(tmp_path, monkeypatch):
    assert "needs" not in example(tmp_path, monkeypatch, to="warehouse")
    assert build.needs_in({"destination": {"type": "Warehouse"}, "load": "copyjob"}) == {**route.DEFAULT, "who": "sql", "code": "no"}


def test_without_code_the_way_is_never_a_notebook_in_silence(tmp_path, monkeypatch):
    with pytest.raises(SystemExit, match="without code"):
        drafted(tmp_path, monkeypatch, "code=no")


def test_live_says_what_they_answered_before_any_file(tmp_path, monkeypatch, capsys):
    drafted(tmp_path, monkeypatch, "fresh=min")
    project = build.Project(tmp_path / "cafe")
    monkeypatch.setattr(incremental, "project_of", lambda folder: project)
    capsys.readouterr()
    live.look(tmp_path / "cafe", None)
    assert '"Unos minutos". Do not ask it again' in capsys.readouterr().out
