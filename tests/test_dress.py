"""The style and the approach of the report: what the report has inside, and the commands that choose them, with a pretend Fabric."""
import json
import re
import sys

import pytest

import build
import definitions
import dress
import focus
import focus_plan
import saves
import style
from coffee import Coffee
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
    assert (folder / dress.PAGE).read_text(encoding="utf-8").count("<article>") == len(style.GALLERY) + 2  # above, the approach that fits and the usual report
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


@pytest.mark.parametrize("lang", ["en", "es"])
def test_the_guide_shows_what_the_person_sees(tmp_path, monkeypatch, capsys, lang, note="#FFE600"):
    """Stage 10: its approaches with their KPIs, its styles, its plan and what it says of a yellow are copied from here, and nobody has to remember to change them."""
    folder, there = built(tmp_path, monkeypatch, "report", lang=lang)
    guide = (build.EXAMPLE.parents[2] / f"guide/{lang}.md").read_text(encoding="utf-8")
    capsys.readouterr()
    order(monkeypatch, "look", folder)
    said = capsys.readouterr().out
    styles = [line.rpartition(" | ")[0] + " |" for line in said[said.index(f"\n| {dress.WORDS[lang]['name']} |"):].splitlines() if line.startswith("| ")]
    order(monkeypatch, "draft", folder, "--focus", "shop")
    plan = [line for line in capsys.readouterr().out.splitlines() if line.startswith("| ")]
    order(monkeypatch, "draft", folder, "--color", note)
    yellow = next(line for line in capsys.readouterr().out.splitlines() if line.startswith(f"- {note}")).removeprefix("- ")
    assert len(styles) == 13 and len(plan) == 8 and "\n".join(plan[1:]) in guide and yellow in guide
    assert "\n".join(styles[1:]) in guide
    assert "\n".join(f"| {one[lang]['name']} | {one[lang]['for']} |" for one in focus.ALL.values()) in guide
    for one in focus.ALL.values():
        assert all(f"\n> | [{kpi[lang]['name']}]({kpi['source'][0]}) | {kpi[lang]['asks']} | " in guide for kpi in one["kpis"].values()), one[lang]["name"]
    there, rows = build.only_files(["example"], lang)
    for names, needs in focus_plan.lacking(there, focus.ALL["shop"], focus.possible(focus.ALL["shop"], there, rows=rows)):
        assert f"\n| {names} | {needs[0].upper()}{needs[1:]} |\n" in guide


# ---------------------------------------------------------------- the approach

HELPED = {"es": ("Venta media por día", "LO QUE DICE CADA KPI"), "en": ("Average daily sales", "WHAT EACH KPI SAYS")}


@pytest.fixture
def coffee(tmp_path, monkeypatch, request):
    """The coffee with everything built, and a Fabric whose numbers come out of its files."""
    language = getattr(request, "param", "es")
    folder, there = built(tmp_path, monkeypatch, "pipeline", lang=language)
    made = Coffee(folder, there)
    step(folder, "pipeline", monkeypatch=monkeypatch)
    there.orders.clear()
    return folder, there, made


def uploaded(there):
    """The pieces that were written since the last time, in their order."""
    names = there.said("import")
    there.orders.clear()
    return names


GOLD, MODEL = "cafe_3_gold.Notebook", "cafe_model.SemanticModel"


@pytest.mark.parametrize("coffee", ["es", "en"], indirect=True)
def test_an_approach_changes_what_the_report_tells(coffee, monkeypatch, capsys):
    folder, there, made = coffee
    language = plan_of(folder)["language"]
    words, (average, said_now) = dress.WORDS[language], HELPED[language]
    before = made.totals()
    order(monkeypatch, "draft", folder, "--focus", "shop")
    said = capsys.readouterr().out
    assert 'If it does, --column "tickets=count" brings' in said and "The plan is ready" not in said  # what each row is, only the person knows
    order(monkeypatch, "draft", folder, "--column", "tickets=count")
    said = capsys.readouterr().out
    assert words["tells"].format(project="Cafe") in said and words["gold"] in said and words["same"] not in said and "The plan is ready" in said
    assert words["again"].format("`cafe_3_gold`, `cafe_model`, `cafe_report`") in said and f"**{average}** = " in said and words["new"].split(":")[0] not in said  # the coffee already had the totals that it needs
    assert plan_of(folder)["focus"]["id"] == "shop" and plan_of(folder)["style"] == "earth" and not there.orders  # nothing is asked of Fabric to choose
    order(monkeypatch, "look", folder)  # what they have said of their columns counts in the table and in the page: nobody says that a KPI is missing beside its number
    tickets = {"es": "Tickets, Ticket medio, Unidades por ticket", "en": "Transactions, Average ticket, Units per transaction"}[language]
    said, page = capsys.readouterr().out, (folder / dress.PAGE).read_text(encoding="utf-8")
    assert {"es": "5 de 7", "en": "5 of 7"}[language] in said and f"**{tickets}**" not in said and tickets not in page
    order(monkeypatch, "apply", folder)
    said = capsys.readouterr().out
    assert uploaded(there) == [GOLD, MODEL, REPORT] and "NO, something is wrong" not in said and said_now in said and f"| {average} | " in said and "Show them word for word the table" in said
    assert made.totals() == before and "next step" not in said and not build.Project(folder).out_of_date()
    head = {"es": "| KPI | Ahora |", "en": "| KPI | Now |"}[language]
    assert head in (build.EXAMPLE.parents[2] / f"guide/{language}.md").read_text(encoding="utf-8") and head in said
    order(monkeypatch, "apply", folder)
    assert not uploaded(there) and "the numbers are the same" in capsys.readouterr().out  # it is already like that


def test_each_change_writes_only_what_it_needs(coffee, monkeypatch, capsys):
    folder, there, _ = coffee
    order(monkeypatch, "draft", folder, "--focus", "shop")
    order(monkeypatch, "apply", folder)
    uploaded(there)
    capsys.readouterr()
    order(monkeypatch, "draft", folder, "--target", "Venta media por día=210")
    said = capsys.readouterr().out
    assert "Objetivo: 210" in said and "Se vuelve a escribir: `cafe_report`." in said and "solo cambia cómo se ven" in said
    order(monkeypatch, "apply", folder)
    assert uploaded(there) == [REPORT]  # the target is of the report: the model has the same measures
    capsys.readouterr()
    order(monkeypatch, "draft", folder, "--kpi", "Ventas")
    said = capsys.readouterr().out
    assert "Se vuelve a escribir: `cafe_model`, `cafe_report`." in said and "La tabla gold" not in said and "El informe tiene una página" in said
    order(monkeypatch, "apply", folder)
    assert uploaded(there) == [MODEL, REPORT] and "| Venta media por día |" not in capsys.readouterr().out
    for asked, wanted in ((["--dark"], {"name": "earth", "mode": "dark"}), (["--color", "#7A1F35"], {"colors": ["#7A1F35"]}), (["--font", "Georgia"], {"colors": ["#7A1F35"], "font": "Georgia"})):
        order(monkeypatch, "draft", folder, *asked)
        said = capsys.readouterr().out
        assert plan_of(folder)["style"] == wanted and "solo cambia cómo se ven" in said and "Se vuelve a escribir: `cafe_report`." in said and "| Enfoque | Ventas en tienda" in said
    order(monkeypatch, "apply", folder)
    assert uploaded(there) == [REPORT] and "the numbers are the same" in capsys.readouterr().out


def test_without_the_approach_it_is_as_it_was(coffee, monkeypatch, capsys):
    folder, there, _ = coffee
    first = {name: dict(there.items[name]["sent"]) for name in (GOLD, MODEL, REPORT)}
    order(monkeypatch, "draft", folder, "--focus", "shop")
    order(monkeypatch, "apply", folder)
    assert all(there.items[name]["sent"] != files for name, files in first.items())
    capsys.readouterr()
    order(monkeypatch, "draft", folder, "--focus", "none")
    said = capsys.readouterr().out
    assert "vuelve a la página de siempre" in said and "| Qué |" not in said and not {"focus", "style"} & {*plan_of(folder)}
    order(monkeypatch, "apply", folder)
    assert "the report is again the usual one" in capsys.readouterr().out and {name: dict(there.items[name]["sent"]) for name in first} == first


def test_new_totals_are_said_before_and_after(coffee, monkeypatch, capsys):
    """An approach that needs a total that is not there puts it, and says it. When another one comes, it goes with the first one, and that is said too."""
    folder, there, made = coffee
    plan = plan_of(folder)
    plan["gold"]["measures"] = plan["gold"]["measures"][1:]  # without the sales
    definitions.write(folder / "plan.json", plan)
    for name in ("gold", "model", "report"):
        step(folder, name, monkeypatch=monkeypatch)
    uploaded(there)
    capsys.readouterr()
    order(monkeypatch, "draft", folder, "--focus", "shop", "--column", "sales=unidades * precio")
    said = capsys.readouterr().out
    assert "- Totales nuevos, que hacen falta para los KPIs: **Ventas** = unidades * precio." in said and "- Los demás totales dan lo mismo que ahora: Unidades, Líneas de venta." in said
    order(monkeypatch, "apply", folder)
    assert "Ventas: 18751.9 in the model, 18751.9 in gold. Match: yes" in capsys.readouterr().out and made.totals() == [8806, 364, 18751.9]
    order(monkeypatch, "draft", folder, "--focus", "none")
    assert "- Estos totales se van, porque los había puesto el enfoque de antes: Ventas." in capsys.readouterr().out


def test_what_somebody_changed_stops_it_before_anything_is_written(coffee, monkeypatch, capsys):
    """The report is the last one that is written. If somebody added a chart to it, gold and the model have to stay as they were too."""
    folder, there, _ = coffee
    draws(there)
    order(monkeypatch, "draft", folder, "--focus", "shop")
    with pytest.raises(SystemExit) as stopped:
        order(monkeypatch, "apply", folder)
    assert "cafe_report was changed in Fabric" in str(stopped.value) and not uploaded(there)
    order(monkeypatch, "apply", folder, "--replace")
    assert uploaded(there) == [GOLD, MODEL, REPORT] and list((folder / "copies").rglob("mine/visual.json"))


def test_one_approach_kpi_by_kpi(cafe, monkeypatch, capsys):
    folder, there, plan = cafe
    order(monkeypatch, "look", folder, "--focus", "Ventas en tienda")
    said = capsys.readouterr().out
    assert "ENFOQUE: Ventas en tienda" in said and "| **Venta media por día** |" in said and "For --kpi: " in said and plan_of(folder) == plan and not (folder / dress.PAGE).exists()


def seen_in(folder):
    return re.sub(r"<[^>]+>", " ", (folder / dress.PAGE).read_text(encoding="utf-8"))


def test_the_page_to_choose_has_their_numbers(cafe, monkeypatch):
    folder, there, plan = cafe
    order(monkeypatch, "look", folder)
    page = seen_in(folder)
    assert page.index("1. Cómo contarlos") < page.index("Ventas en tienda") < page.index("El informe de siempre") < page.index("2. Con qué colores") < page.index("Azul corporativo")
    assert "18.752" in page and "18.751,90" in page and "Las cifras son las tuyas" in page and "inventadas" not in page and "Lo que falta para los demás: " in page
    order(monkeypatch, "draft", folder, "--focus", "shop")
    assert "Ventas en tienda (el que has elegido)" in (page := seen_in(folder)) and page.index("2. Con qué colores") < page.index("Tierra") < page.index("Azul corporativo")  # the one that comes with it goes first
    assert page.count("Venta media por día") >= len(style.GALLERY)  # and all of them show its page


def test_the_page_when_their_data_is_not_here(cafe, monkeypatch, capsys):
    """Behind a connection, or if the files went somewhere else: the page has the same pieces, and it says that its numbers are not theirs."""
    folder, there, plan = cafe
    for spec in plan["tables"].values():
        spec["from"] = spec["from"].replace("example", "nowhere")
    definitions.write(folder / "plan.json", plan)
    order(monkeypatch, "look", folder)
    page = seen_in(folder)
    assert "Tus datos no están en este ordenador" in page and "Ventas en tienda" in page and "18.75" not in page and page.count("Las cifras son inventadas") == 1


@pytest.mark.parametrize("words, reason", [
    (["--focus", "astronomy"], "there is no approach called 'astronomy'"),
    (["--focus", "shop", "--kpi", "Margen bruto %"], "It needs: lo que nos costó lo que se vendió"),
    (["--focus", "shop", "--style", "pink"], "There is no style called 'pink'"),
    (["--focus", "shop", "--target", "Ventas=x"], "has to be a number"),
    (["--target", "Ventas=3"], "say which one with --focus"),
    (["--dark"], "say one thing"),
])
def test_what_cannot_be_an_approach(cafe, monkeypatch, words, reason):
    """Whatever is wrong, the plan stays as it was: also the half of it that was right."""
    folder, there, plan = cafe
    with pytest.raises(SystemExit) as stopped:
        order(monkeypatch, "draft", folder, *words)
    assert reason in str(stopped.value) and plan_of(folder) == plan


def test_what_has_to_be_asked_goes_before_the_plan(tmp_path, monkeypatch, capsys):
    """A value that no word explains changes the numbers: the plan is not ready until the person says what it is, or that it is nothing."""
    file = tmp_path / "accidentes.csv"
    file.write_text("Fecha;Tipo;Centro\n" + "\n".join(f"{day:02d}/{month:02d}/2026;{kind};{place}" for month in range(1, 11) for day, kind, place in ((3, "Con baja", "Cocina"), (9, "Sin baja", "Sala"), (20, "Zarandaja", "Sala"))), encoding="utf-8")
    folder = tmp_path / "p"
    monkeypatch.setattr(sys, "argv", ["build.py", "draft", str(folder), "--project", "p", "--workspace", "w", "--lang", "es", "--from", str(file)])
    build.main()
    capsys.readouterr()
    order(monkeypatch, "draft", folder, "--focus", "safety")
    said = capsys.readouterr().out
    assert "The plan is not ready yet" in said and "ASK before anything else: in 'Tipo', what is 'Zarandaja'?" in said
    order(monkeypatch, "draft", folder, "--column", "kind.none=Zarandaja")
    assert "The plan is ready" in (said := capsys.readouterr().out) and "ASK" not in said
