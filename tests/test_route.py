"""What the person needs, and the pieces that come from it: every answer gives a whole map, and the guides and the web page say the same."""
import itertools
import json
import pathlib
import re
import shlex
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


def test_what_can_come_later_is_apart_from_the_pieces():
    grow = route.ROUTE["grow"]
    assert [(piece["id"], piece["guide"]) for piece in grow] == [("who-sees", "data-rules"), ("what-it-is", "data-rules"), ("versions", "save-versions"), ("production", "to-production"),
                                                              ("style", "report-style"), ("better-model", "better-model"), ("print", "print-report")]
    assert all(piece[lang][part] for piece in grow for lang in ("en", "es") for part in ("name", "need", "tech")) and not {piece["id"] for piece in grow} & {piece["id"] for piece in route.ROUTE["pieces"]}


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
    for load in ["notebook" if needs["code"] == "yes" else "copy"]:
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
    with pytest.raises(SystemExit, match="without code"):
        drafted(tmp_path, monkeypatch, "code=no", "--load", "notebook")
    assert drafted(tmp_path, monkeypatch, "code=no", "--load", "copy")["load"] == "copy"


def test_live_says_what_they_answered_before_any_file(tmp_path, monkeypatch, capsys):
    drafted(tmp_path, monkeypatch, "fresh=min")
    project = build.Project(tmp_path / "cafe")
    monkeypatch.setattr(incremental, "project_of", lambda folder: project)
    capsys.readouterr()
    live.look(tmp_path / "cafe", None)
    assert '"Unos minutos". Do not ask it again' in capsys.readouterr().out


@pytest.mark.parametrize("lang", ["en", "es"])
def test_the_web_page_writes_a_command_that_is_understood(lang):
    page = (ROOT / "site/public" / ("es/index.html" if lang == "es" else "index.html")).read_text(encoding="utf-8")
    guide = (ROOT / f"guide/{lang}.md").read_text(encoding="utf-8")
    for text in (re.search(r'id="command">/fabric-starter:new-project ([^<]+)<', page)[1], re.search(r"^/fabric-starter:new-project (lang=.+)$", guide, re.M)[1]):
        answers, strange = route.heard(shlex.split(text))
        assert not strange and answers["lang"] == lang and set(route.QUESTIONS) | {"from"} <= set(answers)
    for option in route.ORIGIN["options"]:
        assert f'name="from" value="{option["id"]}"' in page and all(option[lang].values())


@pytest.mark.parametrize("origin", [option["id"] for option in route.ORIGIN["options"]])
def test_only_what_is_left_is_asked(origin, capsys):
    words = ["lang=es", "project=Ventas café", "workspace=Pruebas", f"from={origin}", "fresh=day", "change=fix", "who=report", "code=no"]
    route.print_start(*route.heard(words), "es")
    done, left = capsys.readouterr().out.split("STILL TO ASK")
    assert "Ventas café" in done and "**Cada día o cada pocas horas** (Carga por lotes con horario)" in done and "(Lakehouse)" in done and "Qué quieres saber" in left
    assert "run route --lang" not in left and "El nombre del proyecto" not in left and "El área de trabajo:" not in left
    assert ("Una conexión más" in left) == (origin in ("db", "sharepoint", "api"))
    assert ("La conexión" in left) == (origin in ("db", "sharepoint", "api")) and ("no se repite" in left) == (origin != "example")


def test_the_way_without_code_is_said_or_asked():
    for needs in ALL:
        for origin in [option["id"] for option in route.ORIGIN["options"]]:
            answers = {**needs, "from": origin}
            asked = any(ask["id"] == "way" and route.fits(ask["when"], answers) for ask in route.ROUTE["asks"])
            assert (route.way(answers) is None) == (asked and origin != "web")
            assert (route.way(answers) == "notebook") == (needs["code"] == "yes" or origin == "web")
    assert route.way({**route.DEFAULT, "code": "no", "change": "fix", "from": "file"}) == "copy"


@pytest.mark.parametrize("word, name", [("workspace='24 Ventas", "'24 Ventas"), ("workspace=Manuel's tests | DEV", "Manuel's tests | DEV"), ('workspace="Pruebas"', "Pruebas"), ("workspace='Pruebas'", "Pruebas"), ("workspace=\u201cPruebas\u201d", "Pruebas")])
def test_the_name_of_a_workspace_is_the_one_that_they_have(word, name):
    assert route.heard([word])[0] == {"workspace": name}  # without the quotes of the command, and with the apostrophe that is part of it


def test_words_that_are_wrong_or_missing_are_asked(capsys):
    answers, strange = route.heard(["lang=xx", 'project="Mi café"', "workspace=", "from=file", "fresh=never", "change=B"])
    assert answers == {"project": "Mi café", "from": "file"} and strange == ["lang=xx", "workspace=", "fresh=never", "change=B"]
    route.print_start(answers, strange, "en")
    left = capsys.readouterr().out.split("STILL TO ASK")[1]
    assert "The language" in left and "run route --lang en" in left and "The workspace:" in left and "The name of the project" not in left


def test_the_map_knows_where_the_data_is():
    for needs in ALL:
        for origin in [option["id"] for option in route.ORIGIN["options"]]:
            pieces = route.pieces({**needs, "from": origin})
            assert [piece["id"] for piece in pieces[:6]] == build.STEPS
            assert pieces[0]["en"]["tech"].startswith("Notebook") == (needs["code"] == "yes" or origin == "web")
