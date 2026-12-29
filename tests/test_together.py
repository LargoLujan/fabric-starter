"""The pieces that make a project better, all of them in the same one: its report, the model in a star with its own report, and the report to print. What changes for one of them reaches the others, or somebody is told."""
import json
import pathlib

import pytest

import access
import build
import definitions
import dress
import fabric
import paper
import remove
import star
import style
import test_access
import test_govern
import test_paper
import test_star
from conftest import begin
from test_access import a_list, says  # noqa: F401

THREE = ["cafe_report.Report", "cafe_informe_estrella.Report", "cafe_para_imprimir.PaginatedReport"]


def all_of_them(tmp_path, monkeypatch, **more):
    """The coffee with everything in Fabric."""
    folder, there, _ = test_star.star_of(tmp_path, monkeypatch, steps=build.STEPS, **more)
    test_star.do(folder, "apply", monkeypatch=monkeypatch)
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    definitions.write(folder / "plan.json", plan | {"paper": paper.propose(plan, {})})
    test_paper.do(folder, "apply", monkeypatch=monkeypatch)
    there.orders.clear()
    return folder, there


def wrote(there):
    """The reports that were written in Fabric, in order. The one to print goes by the API, and not with the other ones."""
    return [order[1] for order in there.orders if order[0] in ("import", "definition") and order[1] in THREE]


def dressed(folder, command, *more, monkeypatch):
    begin(monkeypatch, fabric.PATIENCE)
    monkeypatch.setattr("sys.argv", ["dress.py", command, str(folder), *more])
    try:
        dress.main()
    except SystemExit as ended:
        if ended.code or command != "plan":
            raise


def colors_of(there, name):
    """The colors that the file of a report has inside, whatever its kind."""
    return "".join(content.decode("utf-8", "ignore") for path, content in there.items[name]["sent"].items() if path.endswith((".json", ".rdl"))).upper()


def test_a_style_reaches_every_report(tmp_path, monkeypatch, capsys):
    """The one to print is always light: it goes on paper."""
    folder, there = all_of_them(tmp_path, monkeypatch)
    dressed(folder, "draft", "--style", "earth", "--dark", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert all(f"`{name.partition('.')[0]}`" in said for name in THREE) and not wrote(there)
    dressed(folder, "apply", monkeypatch=monkeypatch)
    assert wrote(there) == THREE and "the look is new, and the numbers are the same" in capsys.readouterr().out
    dark, light = (style.make({"name": "earth", "mode": mode}) for mode in ("dark", "light"))
    assert all(dark["page"].upper() in colors_of(there, name) for name in THREE[:2]) and light["ink"].upper() in colors_of(there, THREE[2]) and dark["page"].upper() not in colors_of(there, THREE[2])
    there.orders.clear()
    dressed(folder, "apply", monkeypatch=monkeypatch)
    assert not wrote(there) and not build.Project(folder).out_of_date() and not paper.waits(build.Project(folder))


def test_what_somebody_changed_in_one_of_them_stops_before_the_first(tmp_path, monkeypatch, capsys):
    folder, there = all_of_them(tmp_path, monkeypatch)
    page = next(path for path in there.items[THREE[1]]["files"] if path.endswith("page.json"))
    there.items[THREE[1]]["files"][page] = there.items[THREE[1]]["files"][page].replace(b"1280", b"1400")
    dressed(folder, "draft", "--style", "earth", monkeypatch=monkeypatch)
    with pytest.raises(SystemExit) as ended:
        dressed(folder, "apply", monkeypatch=monkeypatch)
    assert "cafe_informe_estrella was changed in Fabric, after this guide wrote it" in str(ended.value) and not wrote(there)
    dressed(folder, "apply", "--replace", monkeypatch=monkeypatch)
    assert wrote(there) == THREE


def test_the_one_that_cannot_be_written_now_is_said_and_the_others_go_on(tmp_path, monkeypatch, capsys):
    """The star was left in the middle, or its model is from before. And the file of the paper is of somebody who wrote in it."""
    folder, there = all_of_them(tmp_path, monkeypatch)
    state = json.loads((folder / "state.json").read_text(encoding="utf-8"))
    definitions.write(folder / "state.json", state | {"star_left": True})
    [file] = (folder / "fabric" / THREE[2]).glob("*.rdl")
    file.write_text(file.read_text(encoding="utf-8").replace("</Report>", "<!-- mine --></Report>"), encoding="utf-8")
    dressed(folder, "draft", "--style", "earth", monkeypatch=monkeypatch)
    dressed(folder, "apply", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert wrote(there) == THREE[:1] and "NOTE: cafe_informe_estrella was not written again: its model is from before the last change of the plan" in said and "NOTE: cafe_para_imprimir was changed by hand, so it stays as they have it: its colors too" in said
    # what they are thinking of for the star is not in Fabric yet, and its report is written for the model that there is
    definitions.write(folder / "state.json", {name: value for name, value in json.loads((folder / "state.json").read_text(encoding="utf-8")).items() if name != "star_left"})
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    definitions.write(folder / "plan.json", plan | {"star": plan["star"] | {"compare": ["previous", "change"]}})
    there.orders.clear()
    dressed(folder, "apply", monkeypatch=monkeypatch)
    assert wrote(there) == THREE[1:2] and "share" in json.loads((folder / "state.json").read_text(encoding="utf-8"))["star"]["compare"]


def test_a_star_from_before_a_change_of_gold(tmp_path, monkeypatch, capsys):
    """A total that is new in the plan, and that its model does not have yet: its report would ask for something that is not there."""
    folder, there = all_of_them(tmp_path, monkeypatch)
    project = build.Project(folder)
    project.plan["gold"]["measures"] = project.plan["gold"]["measures"][:2]
    star.dressed(project)
    assert not wrote(there) and "cafe_informe_estrella was not written again: its model is from before the last change of the plan" in capsys.readouterr().out


def test_what_can_be_taken_out_reaches_the_two_reports(tmp_path, monkeypatch, capsys):
    """And the question of whether it is closed looks at both of them, and says what a report to print is."""
    folder, there = all_of_them(tmp_path, monkeypatch)
    there.answer = lambda code: [None, None]
    project = lambda: build.Project(folder)  # noqa: E731
    assert access.most_exported(project())[0] == ""
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    definitions.write(folder / "plan.json", plan | {"rules": {"export": "none"}})
    assert access.print_export(project())
    access.carry_export(project())
    said = capsys.readouterr().out
    assert wrote(there) == THREE[:2] and all(f"What can be taken out of {name.partition('.')[0]} is in it now: none. It is not a lock" in said for name in THREE[:2])
    assert access.most_exported(project())[0] == "none" and not access.print_export(project())
    there.orders.clear()
    access.carry_export(project())
    assert not wrote(there) and capsys.readouterr().out.count("already has what can be taken out of it") == 2
    # somebody opens one of them again by hand: the answer is the one that lets more, and it says which one, or the person would look at the other one
    files = there.items[THREE[1]]["files"]
    files["definition/report.json"] = files["definition/report.json"].replace(b'"exportDataMode": "None"', b'"exportDataMode": "AllowSummarized"')
    assert access.most_exported(project()) == ("shown", "**cafe_informe_estrella**: ")
    there.reply("/roleAssignments", {"value": []}, method="GET")
    there.reply("/connections", {"value": []}, method="GET")
    there.reply("/reports", {"value": []}, method="GET")
    access.closed(folder)
    said = capsys.readouterr().out
    assert "| ¿Está cerrado llevarse los datos a Excel? | **No** | **cafe_informe_estrella**: El informe deja llevarse lo que se ve" in said and "El segundo modelo, cafe_modelo_estrella, tiene sus propias personas y su propia tarjeta" in said and "El informe para imprimir, cafe_para_imprimir, siempre se puede guardar en PDF o en Excel" in said


def test_a_list_of_people_does_not_reach_the_star_and_it_is_said(tmp_path, monkeypatch, says):  # noqa: F811
    """The star has the roles of before, and their people. Whoever leaves the list would go on seeing there what they saw."""
    folder, there, model = test_access.coffee_with(tmp_path, monkeypatch)
    state = json.loads((folder / "state.json").read_text(encoding="utf-8"))
    names = star.propose(json.loads((folder / "plan.json").read_text(encoding="utf-8")))
    definitions.write(folder / "state.json", state | {"items": state["items"] | {"star_model": "11111111-2222-4333-8444-555555555555"}, "star": names, "star_rules": {}})
    monkeypatch.setattr(access.remove, "made_by_hand", lambda *more: [])
    says(folder, there, "draft", "--by-person", "Categoría", "--list", a_list(tmp_path))
    said = says(folder, there, "apply")
    assert "WARNING: who sees what, or what each thing is, has changed in the usual model, and cafe_modelo_estrella still has what there was before. This guide cannot put it there. Until it can, nobody else should open it" in said
    assert "nobody else should open it" in says(folder, there, "closed")


def test_the_paper_has_the_style_and_it_is_always_light():
    plan = {"language": "es", "style": {"name": "night"}}
    for wanted in (None, "earth", "#1F5FA8", ["#1F5FA8", "#F2A900"], {"name": "night"}, {"name": "earth", "mode": "dark", "font": "Verdana"}, {"colors": ["#1F5FA8"], "mode": "dark"}):
        look = paper.colors(plan | {"style": wanted})
        assert look["mode"] == "light" and look["card"].upper() == "#FFFFFF" and all(style.contrast(look[one], other) >= 4.5 for one, other in (("ink", look["low"]), ("ink", "#FFFFFF"), ("text", look["low"]), ("soft", "#FFFFFF"))), wanted
    assert paper.colors(plan | {"style": {"name": "earth", "mode": "dark", "font": "Verdana"}})["font"] == "Verdana"


def deleted(folder, *more, monkeypatch):
    begin(monkeypatch, fabric.PATIENCE)
    monkeypatch.setattr("sys.argv", ["remove.py", str(folder), *more])
    remove.main()


@pytest.mark.parametrize("to", ["lakehouse", "mine.Lakehouse"])
def test_nothing_is_left_when_it_is_deleted(tmp_path, monkeypatch, capsys, to):
    """Every piece is said before, and every one goes: what reads a model goes before it. In a lakehouse of somebody else, only the tables of the project."""
    folder, there = all_of_them(tmp_path, monkeypatch, to=to)
    ours, tables = [name for name in there.items if name != "mine.Lakehouse"], json.loads((folder / "state.json").read_text(encoding="utf-8"))["tables"]
    assert len(ours) == 11 and len(tables) == (4 if to == "mine.Lakehouse" else len(tables)), (ours, tables)
    capsys.readouterr()
    deleted(folder, monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert all(f"w.Workspace/{name}\n" in said for name in ours) and "Nothing was deleted" in said and not there.orders and "WARNING" not in said, said
    if to == "mine.Lakehouse":
        assert all(table in said for table in tables) and "The rest of it is not touched" in said
    deleted(folder, "--yes", monkeypatch=monkeypatch)
    gone = [order[1] for order in there.orders if order[0] in ("rm", "delete") and "/Tables/" not in order[1]]  # the one to print goes by the API
    assert sorted(gone) == sorted(ours) and list(there.items) == (["mine.Lakehouse"] if to == "mine.Lakehouse" else []) and not (folder / "state.json").exists()
    at = {name: place for place, name in enumerate(gone)}
    assert at[THREE[2]] < at["cafe_model.SemanticModel"] and at[THREE[0]] < at["cafe_model.SemanticModel"] and at[THREE[1]] < at["cafe_modelo_estrella.SemanticModel"]
    if to == "mine.Lakehouse":
        assert sorted(name.rpartition("/Tables/")[2].replace("/", ".") for name in there.said("rm") if "/Tables/" in name) == sorted(tables)

