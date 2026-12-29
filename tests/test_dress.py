"""The style of the report: what the report has inside with one, and the commands that choose it, with a pretend Fabric."""
import json
import re
import sys

import pytest

import build
import definitions
import dress
import saves
import style
from test_steps import CHART, REPORT, built, draws, step

LOOK = [name for name in style.GALLERY if name != "clean"]


def order(monkeypatch, *words):
    monkeypatch.setattr(sys, "argv", ["report_style.py", *map(str, words)])
    dress.main()


def plan_of(folder):
    return json.loads((folder / "plan.json").read_text(encoding="utf-8"))


def written(plan, folder, **state):
    definitions.report(plan, {"items": {"model": "m"}, "days": 91, **state}, folder)
    return {file.relative_to(folder).as_posix(): file.read_text(encoding="utf-8") for file in folder.rglob("*") if file.is_file()}


def in_page(files):
    return {name.split("/")[-2]: json.loads(content) for name, content in files.items() if name.endswith("visual.json")}


def color_of(value):
    return value["solid"]["color"]["expr"]["Literal"]["Value"].strip("'")


@pytest.fixture
def cafe(tmp_path, monkeypatch):
    folder, there = built(tmp_path, monkeypatch, "report")
    return folder, there, plan_of(folder)


def test_a_style_dresses_the_report_and_changes_no_field(cafe, tmp_path):
    folder, there, plan = cafe
    plain, dressed = written(plan, tmp_path / "plain"), written(plan | {"style": "forest-green"}, tmp_path / "dressed")
    look = style.make("forest-green")
    report = json.loads(dressed["definition/report.json"])
    file = report["themeCollection"]["customTheme"]["name"]
    assert re.fullmatch(r"forest-green-[0-9a-f]{8}\.json", file)
    package = next(one for one in report["resourcePackages"] if one["name"] == "RegisteredResources")
    assert package["items"] == [{"name": file, "path": file, "type": "CustomTheme"}]  # the same name in the four places: with another one, Power BI does not say anything and shows its own colors
    assert json.loads(dressed[f"StaticResources/RegisteredResources/{file}"]) == style.theme(look, "Verde bosque")
    before, after = in_page(plain), in_page(dressed)
    assert set(after) == set(before) | {"band", "band_line"}
    assert all(after[name]["visual"]["query"] == before[name]["visual"]["query"] and after[name]["visual"]["visualType"] == before[name]["visual"]["visualType"] for name in before)
    band = after["band"]["visual"]["objects"]
    assert band["text"][1]["properties"]["text"]["expr"]["Literal"]["Value"] == f"'{plan['project']}'" and color_of(band["fill"][1]["properties"]["fillColor"]) == look["brand"]
    assert color_of(json.loads(dressed["definition/pages/main/page.json"])["objects"]["background"][0]["properties"]["color"]) == look["page"]
    assert after["totals"]["visual"]["visualContainerObjects"]["general"][0]["properties"]["altText"]["expr"]["Literal"]["Value"] == "'Ventas, Unidades, Líneas de venta'"


@pytest.mark.parametrize("by", [["fecha", "producto", "categoria"], ["fecha", "producto"], ["fecha"], ["producto", "categoria"], ["producto"]])
def test_every_piece_has_its_place(cafe, tmp_path, by):
    folder, there, plan = cafe
    plan["gold"]["by"] = by
    for name in ("clean", "night"):
        placed = in_page(written(plan | {"style": name}, tmp_path / name))
        build.check_layout(tmp_path / name)  # nothing is out of the page, and nothing is on top of another thing
        boxes = [one["position"] for one in placed.values()]
        assert max(box["y"] + box["height"] for box in boxes) <= 720 and all(isinstance(box[side], int) for box in boxes for side in ("x", "y", "width", "height"))
        assert len(placed) == 3 + len(by)


def test_the_name_of_the_file_changes_with_the_colors(cafe, tmp_path):
    """Power BI keeps the theme by the name of its file: with the same one it could go on showing the colors of before."""
    folder, there, plan = cafe
    names = [next(name for name in written(plan | {"style": wanted}, tmp_path / str(number)) if "RegisteredResources" in name)
             for number, wanted in enumerate(({"colors": ["#E30613"]}, {"colors": ["#E30614"]}, {"colors": ["#E30613"]}))]
    assert names[0] == names[2] != names[1]


def test_power_bi_as_it_comes_has_no_theme(cafe, tmp_path):
    folder, there, plan = cafe
    files = written(plan | {"style": "clean"}, tmp_path / "clean")
    assert not any("RegisteredResources" in name for name in files) and "customTheme" not in files["definition/report.json"] and "objects" not in json.loads(files["definition/pages/main/page.json"])
    assert "band" in in_page(files)


def test_a_quote_in_the_name_of_the_project(cafe, tmp_path):
    folder, there, plan = cafe
    band = in_page(written(plan | {"style": "earth", "project": "L'Olla d'or"}, tmp_path / "quote"))["band"]
    assert band["visual"]["objects"]["text"][1]["properties"]["text"]["expr"]["Literal"]["Value"] == "'L''Olla d''or'"


def test_from_the_first_look_to_the_report_in_fabric(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    order(monkeypatch, "look", folder)
    said = capsys.readouterr().out
    assert "Verde bosque" in said and said.count("| forest-green |") == 1 and "none: as Power BI makes it" in said
    assert (folder / dress.PAGE).read_text(encoding="utf-8").count("<article>") == len(style.GALLERY)
    order(monkeypatch, "draft", folder, "--style", "Verde bosque")
    said = capsys.readouterr().out
    assert plan_of(folder)["style"] == "forest-green" and "La letra se lee" not in said and "Se lee bien" in said and "`cafe_report`" in said
    assert not there.orders  # nothing is asked of Fabric to choose
    assert not any("RegisteredResources" in name for name in there.items[REPORT]["files"])
    order(monkeypatch, "apply", folder)
    assert "the numbers are the same" in capsys.readouterr().out
    assert any("RegisteredResources/forest-green-" in name for name in there.items[REPORT]["files"])  # its file goes up with the report
    step(folder, "status", monkeypatch=monkeypatch)
    assert "report, " not in capsys.readouterr().out.split("next step:")[1].splitlines()[0]
    order(monkeypatch, "draft", folder, "--color", "1f5fa8", "--dark", "--font", "Georgia")
    assert plan_of(folder)["style"] == {"colors": ["#1F5FA8"], "mode": "dark", "font": "Georgia"}
    capsys.readouterr()
    step(folder, "status", monkeypatch=monkeypatch)
    assert "next step: report" in capsys.readouterr().out  # what is in Fabric is of the style of before


def test_the_charts_that_somebody_added_are_not_lost(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    draws(there)
    order(monkeypatch, "draft", folder, "--style", "graphite-orange")
    with pytest.raises(SystemExit) as stopped:
        order(monkeypatch, "apply", folder)
    assert "cafe_report was changed in Fabric" in str(stopped.value) and CHART in there.items[REPORT]["files"]
    order(monkeypatch, "apply", folder, "--replace")
    assert CHART not in there.items[REPORT]["files"] and list((folder / "copies").rglob("mine/visual.json"))  # with their yes, and with a copy of theirs


def test_to_open_the_report_is_not_to_change_it(tmp_path, monkeypatch, capsys):
    """The first time that somebody opens a report with its own colors, Fabric puts there the ones of Microsoft too: seen in Fabric. Nobody changed it, and what a person does change is still seen."""
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    order(monkeypatch, "draft", folder, "--style", "violet")
    order(monkeypatch, "apply", folder)
    files = there.items[REPORT]["files"]
    before = dict(files)
    files["StaticResources/SharedResources/BaseThemes/CY25SU12.json"] = b'{"name": "CY25SU12"}'
    project = build.Project(folder)
    assert project.would_lose("report", project.in_fabric("report")) is None
    assert saves.in_places("Report", before, files) == []
    order(monkeypatch, "draft", folder, "--style", "earth")
    order(monkeypatch, "apply", folder)
    assert "the numbers are the same" in capsys.readouterr().out
    draws(there)
    assert build.Project(folder).would_lose("report", project.in_fabric("report")) == "ask"


def test_without_a_style_again(tmp_path, monkeypatch, capsys):
    folder, there = built(tmp_path, monkeypatch, "pipeline")
    target = folder / "fabric" / "cafe_report.Report"
    first = {file.relative_to(target): file.read_bytes() for file in target.rglob("*") if file.is_file()}
    order(monkeypatch, "draft", folder, "--style", "violet")
    order(monkeypatch, "apply", folder)
    assert {file.relative_to(target): file.read_bytes() for file in target.rglob("*") if file.is_file()} != first
    order(monkeypatch, "draft", folder, "--none")
    assert "style" not in plan_of(folder) and "sin estilo" in capsys.readouterr().out
    order(monkeypatch, "apply", folder)
    assert {file.relative_to(target): file.read_bytes() for file in target.rglob("*") if file.is_file()} == first


@pytest.mark.parametrize("words, reason", [
    (["--style", "pink"], "There is no style called 'pink'"),
    (["--color", "rojo"], "rojo"),
    (["--style", "earth", "--color", "#FFFFFF"], "say one thing"),
    ([], "say one thing"),
    (["--none", "--dark"], "--none is a report without a style"),
    (["--logo", "there_is_no_logo.png"], "there is no file called there_is_no_logo.png"),
])
def test_what_cannot_be_a_style(cafe, monkeypatch, words, reason):
    folder, there, plan = cafe
    with pytest.raises(SystemExit) as stopped:
        order(monkeypatch, "draft", folder, *words)
    assert reason in str(stopped.value) and plan_of(folder) == plan


def test_a_style_written_by_hand_that_is_wrong(cafe, monkeypatch, capsys):
    folder, there, plan = cafe
    for wrong, reason in ((["#12345"], "style:"), ({"colors": ["#1F5FA8"], "font": "Comic Neue"}, "many computers do not have the font 'Comic Neue'"), ({"mode": "dark"}, "style:")):
        definitions.write(folder / "plan.json", plan | {"style": wrong})
        with pytest.raises(SystemExit):
            order(monkeypatch, "plan", folder)
        assert "FIX: " in (said := capsys.readouterr().out) and reason in said
        with pytest.raises(SystemExit) as stopped:
            order(monkeypatch, "apply", folder)
        assert "the plan is not ready" in str(stopped.value)
        with pytest.raises(SystemExit) as stopped:
            step(folder, "report", monkeypatch=monkeypatch)
        assert "the plan is not ready" in str(stopped.value) and reason in str(stopped.value)


def test_before_there_is_a_model(tmp_path, monkeypatch, capsys):
    """The style can be chosen from the beginning. The report is made with it when its turn comes."""
    folder, there = built(tmp_path, monkeypatch, "model")
    order(monkeypatch, "draft", folder, "--style", "navy-gold")
    assert "El informe todavía no está en Fabric" in capsys.readouterr().out
    with pytest.raises(SystemExit) as stopped:
        order(monkeypatch, "apply", folder)
    assert "the report comes after the step model" in str(stopped.value)
    step(folder, "model", monkeypatch=monkeypatch)
    step(folder, "report", monkeypatch=monkeypatch)
    assert any("navy-gold" in file.name for file in (folder / "fabric" / "cafe_report.Report").rglob("*.json"))


def test_the_copy_in_production_takes_its_style_from_tests(cafe, monkeypatch):
    folder, there, plan = cafe
    definitions.write(folder / "plan.json", plan | {"copy_of": "x"})
    monkeypatch.setattr(build, "tests_of", lambda folder: "the other one")
    for words in (["draft", folder, "--style", "earth"], ["apply", folder]):
        with pytest.raises(SystemExit) as stopped:
            order(monkeypatch, *words)
        assert "This is the copy in Production" in str(stopped.value)


def test_a_file_for_other_reports(cafe, monkeypatch, capsys):
    folder, there, plan = cafe
    with pytest.raises(SystemExit) as stopped:
        order(monkeypatch, "theme", folder)
    assert "no style yet" in str(stopped.value)
    order(monkeypatch, "draft", folder, "--style", "burgundy")
    order(monkeypatch, "theme", folder)
    assert json.loads((folder / "theme-burgundy.json").read_text(encoding="utf-8"))["name"] == "Burdeos" and "Importar tema" in capsys.readouterr().out
    order(monkeypatch, "draft", folder, "--style", "clean")
    with pytest.raises(SystemExit) as stopped:
        order(monkeypatch, "theme", folder)
    assert "there is no file to take" in str(stopped.value)


@pytest.mark.parametrize("export, mode", [("none", "None"), ("shown", "AllowSummarized"), ("all", "AllowSummarizedAndUnderlying")])
def test_what_can_be_taken_to_excel_is_a_setting_of_the_report(cafe, tmp_path, monkeypatch, export, mode):
    """The data-rules guide asks it. It is only in the report if they chose it, and it does not change the model. After choosing it, the step report is the one that is missing."""
    folder, there, plan = cafe
    before, chosen = json.loads(written(plan, tmp_path / "before")["definition/report.json"]), plan | {"rules": {"export": export}}
    after = json.loads(written(chosen, tmp_path / "after")["definition/report.json"])
    assert "exportDataMode" not in before["settings"] and after == before | {"settings": before["settings"] | {"exportDataMode": mode}}
    assert build.made_of(plan, "model") == build.made_of(chosen, "model") and build.made_of(plan, "report") != build.made_of(chosen, "report")
    step(folder, "report", monkeypatch=monkeypatch)
    definitions.write(folder / "plan.json", chosen)
    assert build.Project(folder).out_of_date() == ["report"]
    step(folder, "report", monkeypatch=monkeypatch)
    assert not build.Project(folder).out_of_date() and json.loads(there.items[REPORT]["sent"]["definition/report.json"])["settings"]["exportDataMode"] == mode


@pytest.mark.parametrize("lang, say, note", [("en", "earth", "#FFE600"), ("es", "Tierra", "#FFE600")])
def test_the_guide_shows_what_the_person_sees(tmp_path, monkeypatch, capsys, lang, say, note):
    """Stage 10: its list of styles, its plan and what it says of a yellow are copied from here, and nobody has to remember to change them."""
    folder, there = built(tmp_path, monkeypatch, "report", lang=lang)
    guide = (build.EXAMPLE.parents[2] / f"guide/{lang}.md").read_text(encoding="utf-8")
    capsys.readouterr()
    order(monkeypatch, "look", folder)
    styles = [line.rpartition(" | ")[0] + " |" for line in capsys.readouterr().out.splitlines() if line.startswith("| ")]
    order(monkeypatch, "draft", folder, "--style", say)
    plan = [line for line in capsys.readouterr().out.splitlines() if line.startswith("| ")]
    order(monkeypatch, "draft", folder, "--color", note)
    yellow = next(line for line in capsys.readouterr().out.splitlines() if line.startswith(f"- {note}")).removeprefix("- ")
    assert len(styles) == 13 and len(plan) == 6 and "\n".join(plan[1:]) in guide and yellow in guide
    assert "\n".join(styles[1:]) in guide
