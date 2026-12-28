"""A project that uses nothing of what came later is, byte by byte, the one that version 0.8.1 of the guide made. before.json has the mark of each piece of
that version, and what it said to the answers of the videos. Only the lines that the page of a model needs are apart (build.TAGS): the guide writes them since 0.9.0.

If a piece has to change, look first at what changed in it, and then write the marks again: WRITE_BEFORE=yes python -m pytest tests/test_same_as_before.py"""
import hashlib
import json
import os
import pathlib

import pytest

import build
import care
import definitions
import incremental
import live
import route
import streams
from test_steps import new_project, step

BEFORE = pathlib.Path(__file__).with_name("before.json")
VIDEOS = ["lang=es", "project=Ventas café", "workspace=Pruebas", "from=example", "fresh=day", "change=hist", "who=report", "code=yes"]  # the command that they show


def same(name, now):
    """What is made now is what was made before."""
    if os.environ.get("WRITE_BEFORE"):
        found = json.loads(BEFORE.read_text(encoding="utf-8")) if BEFORE.exists() else {}
        definitions.write(BEFORE, dict(sorted((found | {name: now}).items())))
    before = json.loads(BEFORE.read_text(encoding="utf-8"))[name]
    if isinstance(now, dict):
        assert not [piece for piece in {**before, **now} if before.get(piece) != now.get(piece)], f"{name}: these are not as they were"
    assert now == before


def marks(folder, there):
    """The mark of each piece, with the names of the items instead of their numbers, which are others each time. And the one of the plan that each step has inside."""
    found = {}
    for piece in sorted((folder / "fabric").iterdir()):
        text = json.dumps({file.relative_to(piece).as_posix(): build.without_tags(file.name, file.read_bytes()).decode("utf-8") for file in piece.rglob("*") if file.is_file()}, sort_keys=True)
        for name, item in there.items.items():
            text = text.replace(item["id"], f"<{name}>")
        found[piece.name] = hashlib.sha256(text.encode("utf-8")).hexdigest()[:20]
    plan = build.Project(folder).plan
    return found | {f"made of {name}": build.made_of(plan, name)[:20] for name in ("silver", "gold", "model", "report")}


def whole(tmp_path, monkeypatch, rules=None, number=None, **more):
    """The example, from the first step to the last one. number: the id of its workspace."""
    folder, there = new_project(tmp_path, monkeypatch, **more)
    there.number = number or there.number
    if rules is not None:
        definitions.write(folder / "plan.json", build.Project(folder).plan | {"rules": rules})
    for name in build.STEPS:
        step(folder, name, monkeypatch=monkeypatch)
    return folder, there


@pytest.mark.parametrize("load", ["notebook", "copy"])
@pytest.mark.parametrize("to", ["lakehouse", "warehouse", "sqldatabase"])
@pytest.mark.parametrize("lang", ["es", "en"])
def test_the_usual_steps(tmp_path, monkeypatch, lang, to, load):
    same(f"steps {lang} {to} {load}", marks(*whole(tmp_path, monkeypatch, lang=lang, to=to, load=load)))


@pytest.mark.parametrize("rules", [{}, {"roles": [], "describe": {}}, {"describe": {"items": {"lakehouse": "Los datos"}, "table": "", "columns": {"categoria": None}}}])
def test_rules_with_nothing_for_the_model(tmp_path, monkeypatch, rules):
    same("steps es lakehouse notebook", marks(*whole(tmp_path, monkeypatch, rules)))


@pytest.mark.parametrize("rules", [{"roles": [{"name": "Cocina", "column": "categoria", "values": ["Comida"]}]}, {"describe": {"measures": {"Ventas": "Unidades por precio"}}}])
def test_the_rules_only_change_the_model(tmp_path, monkeypatch, rules):
    now, before = marks(*whole(tmp_path, monkeypatch, rules)), json.loads(BEFORE.read_text(encoding="utf-8"))["steps es lakehouse notebook"]
    assert set(now) == set(before) and {piece for piece in now if now[piece] != before[piece]} == {"cafe_model.SemanticModel", "made of model"}


@pytest.mark.parametrize("lang, change", [("es", "hist"), ("en", "fix")])
def test_what_the_other_guides_add(tmp_path, monkeypatch, lang, change):
    """The pieces of new-data, the notebook of table-care and the one of live-data."""
    folder, there = whole(tmp_path, monkeypatch, lang=lang)
    definitions.write(folder / "plan.json", build.Project(folder).plan | {"needs": {"change": change}})
    incremental.draft(folder, "merge" if change == "fix" else None, [])
    incremental.apply(folder)
    found, project = marks(folder, there), build.Project(folder)
    project.plan["live"] = live.propose(project.plan, live.example_of(project), live.sources.look(live.example_of(project)))
    project.plan["live"]["join"] = live.join_of(project.plan, project.plan["live"])
    project.plan["care"] = care.propose(project, 7, False)
    for name, text in {"live notebook": streams.notebook(project.plan), "care notebook": care.notebook(project.plan)}.items():
        found[name] = hashlib.sha256(text.encode("utf-8")).hexdigest()[:20]
    same(f"guides {lang} {change}", found)


def test_the_command_of_the_videos(capsys):
    """Letter by letter: people see these words in the videos, and then on their screen."""
    answers, strange = route.heard(VIDEOS)
    needs = {name: answers[name] for name in route.QUESTIONS}
    route.print_start(answers, strange, "es")
    route.print_map(needs, "es")
    for name in dict.fromkeys(piece["id"] for piece in route.pieces(needs)):
        route.print_piece(needs, name, "es")
    same("videos", capsys.readouterr().out)
    for lang in ("es", "en"):
        route.print_questions(lang)
    same("questions", capsys.readouterr().out)
