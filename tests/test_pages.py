"""The report of the model in a star, without Fabric: its files are read again as Power BI would read them, and each thing that nobody would say is wrong is looked for.
What this cannot say is how it looks in Power BI: that is seen there."""
import copy
import itertools
import json
import os
import pathlib
import re
import struct
import subprocess
import sys
import types
import zlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/new-project/scripts"))
import build
import pages
import style
import test_star
from test_saves import say  # noqa: F401
from test_together import all_of_them

STUDY = pathlib.Path(os.environ.get("REPORT_SCHEMAS") or ROOT.parent / "informes/estudio")  # the public schemas of Microsoft are not in this repository: they are big, and they are not ours
MODEL = "00000000-0000-0000-0000-000000000001"
LOOKS = {"clean": None, "with a theme": "corporate-blue", "in dark": "night", "their colors": {"colors": ["#8A1538", "#C8963E"], "mode": "light"}}
ROLES = {"kpi": {"Indicator", "TrendLine", "Goal"}, "lineChart": {"Category", "Y"}, "clusteredBarChart": {"Category", "Y"}, "clusteredColumnChart": {"Category", "Y"}, "pivotTable": {"Rows", "Columns", "Values"}, "tableEx": {"Values"}, "slicer": {"Values"}, "cardVisual": {"Data"}}
BARE = {"shape", "textbox", "actionButton", "image"}  # they have no data
TOP = {"logo", "title", "strip"}  # the band of each page: they go to the edge, and there is no air between them


def measure(name, table, form, words):
    return {"name": name, "table": table, "format": form, **{key: f"{name}, {word}" for key, word in zip(("previous", "change", "year", "average", "share", "rank"), words)}}


SPANISH, ENGLISH = ("mes anterior", "cambio", "en el año", "media de 7 días", "parte del total", "puesto"), ("previous month", "change", "in the year", "average of 7 days", "share of the total", "rank")
COFFEE = {  # what star.fields gives with the café in Spanish: the contract between the two files
    "fact": "Ventas", "date": {"table": "Calendario", "column": "Fecha"}, "month": {"table": "Calendario", "column": "Año y mes"}, "year": {"table": "Calendario", "column": "Año"},
    "groups": [{"table": "Productos", "column": "Producto", "from": "producto"}, {"table": "Productos", "column": "Categoría", "from": "categoria"}],
    "measures": [measure("Ventas", "Ventas", "#,0.00", SPANISH), measure("Unidades", "Ventas", "#,0", SPANISH), measure("Líneas de venta", "Ventas", "#,0", SPANISH)],
    "choice": None, "period": None}
SHOPS = {  # another one, that has nothing to do with the café: long names, an apostrophe, and the same name in two tables
    "fact": "Sales lines", "date": {"table": "Calendar", "column": "Date"}, "month": {"table": "Calendar", "column": "Year and month"}, "year": {"table": "Calendar", "column": "Year"},
    "groups": [{"table": "Shops", "column": "Name", "from": "shop"}, {"table": "Salespeople's teams", "column": "Name", "from": "team"}],
    "measures": [measure(name, "Sales lines", "#,0.00", ENGLISH) for name in ("Total amount of the sales with taxes included", "Units", "Cost of what was sold in the shops", "Customers' orders")],
    "choice": None, "period": None}


def write(folder, monkeypatch, fields=COFFEE, totals=4, groups=2, lang="es", project="Ventas café", state=None, **plan):
    """The files of a report, and what star.py would say of its model. star.py is another file: here it only answers with the names."""
    found = {**copy.deepcopy(fields), "measures": copy.deepcopy(fields["measures"][:totals]), "groups": copy.deepcopy(fields["groups"][:groups])}
    monkeypatch.setitem(sys.modules, "star", types.SimpleNamespace(fields=lambda plan: found))
    pages.report({"language": lang, "project": project, "gold": {"time": "day"}, **{name: value for name, value in plan.items() if value is not None}}, {"items": {"star_model": MODEL}, "days": 91, **(state or {})}, folder)
    return found


# ---------------------------------------------------------------- the one that looks

def read(file):
    return json.loads(file.read_text(encoding="utf-8"))


def inside(value):
    """Every object that there is in a JSON, at any depth."""
    if isinstance(value, dict):
        yield value
    for one in value.values() if isinstance(value, dict) else value if isinstance(value, list) else ():
        yield from inside(one)


def fields_asked(piece):
    """The columns and the totals that a piece names, wherever it does: (what it is, its table, its name). In the condition of a filter, the table goes by a short name."""
    short = {one["Name"]: one["Entity"] for one in inside(piece) if {"Name", "Entity"} <= set(one)}
    for one in inside(piece):
        for kind in ("Column", "Measure"):
            if isinstance(one.get(kind), dict):
                table = one[kind]["Expression"]["SourceRef"]
                yield kind, table.get("Entity") or short.get(table.get("Source")), one[kind]["Property"]


def said(entries, name, state=None):
    """What a property says, out of the entries of its card. state: the one of a button."""
    for one in entries or []:
        if (one.get("selector") or {}).get("id") == state and name in one["properties"]:
            text = one["properties"][name]["expr"]["Literal"]["Value"]
            return text[1:-1].replace("''", "'") if text.startswith("'") else text


def touch(one, other, air=0):
    """If two places are one over the other, or nearer than that air."""
    return one["x"] < other["x"] + other["width"] + air and other["x"] < one["x"] + one["width"] + air and one["y"] < other["y"] + other["height"] + air and other["y"] < one["y"] + one["height"] + air


def within(one, other):
    return other["x"] <= one["x"] and other["y"] <= one["y"] and one["x"] + one["width"] <= other["x"] + other["width"] and one["y"] + one["height"] <= other["y"] + other["height"]


def pages_of(folder):
    """The pages of a report with their pieces, as they are in its files."""
    return {file.parent.name: (read(file), {piece.parent.name: read(piece) for piece in sorted(file.parent.glob("visuals/*/visual.json"))}) for file in sorted(folder.glob("definition/pages/*/page.json"))}


def problems(folder, fields):
    """Everything that is wrong in a report, in words. Power BI says nothing of most of it: the piece comes out empty, or it does not come out."""
    found, there, order = [], pages_of(folder), read(folder / "definition/pages/pages.json")
    if sorted(order["pageOrder"]) != sorted(there) or order["activePageName"] not in there:
        found.append("pages.json does not say the pages that there are")
    if read(folder / "definition.pbir")["datasetReference"]["byConnection"]["connectionString"].split("=")[-1] != MODEL:
        found.append("it reads another model")
    known = {("Column", one["table"], one["column"]) for one in (fields["date"], fields["month"], fields["year"], *fields["groups"])}
    known |= {("Measure", one["table"], one[name]) for one in fields["measures"] for name in ("name", "previous", "change", "year", "average", "share", "rank") if one[name]}
    roles = {**ROLES, "kpi": ROLES["kpi"] if any(one["previous"] for one in fields["measures"]) else {"Indicator", "TrendLine"}}
    for name, (page, pieces) in there.items():
        paper = {"x": 0, "y": 0, "width": page["width"], "height": page["height"]}
        edge = 24 if page["width"] == 1280 else 8
        middle = {"x": edge, "y": edge, "width": page["width"] - 2 * edge, "height": page["height"] - 2 * edge}
        if page["name"] != name or not re.fullmatch(r"[\w-]{1,50}", name):
            found.append(f"{name}: its folder and its name are not the same")
        for file, piece in pieces.items():
            where, place, body = f"{name}/{file}", piece["position"], piece["visual"]
            around, objects, kind = body["visualContainerObjects"], body["objects"], body["visualType"]
            if piece["name"] != file or not re.fullmatch(r"[\w-]{1,50}", file):
                found.append(f"{where}: its folder and its name are not the same")
            if not within(place, paper):
                found.append(f"{where}: it goes out of the page")
            elif file not in TOP and not within(place, {**middle, "y": 0, "height": pages.BAND} if place["y"] < pages.BAND and edge == 24 else middle):
                found.append(f"{where}: it goes into the margin")
            for other in pieces:
                if other > file and touch(place, pieces[other]["position"], 0 if TOP & {file, other} else 8):
                    found.append(f"{where}: it is over {other}, or too near it")
            if not 10 <= len(said(around["general"], "altText") or "") <= 250:
                found.append(f"{where}: it has no alternative text")
            if kind not in BARE and kind not in ("slicer", "cardVisual") and not said(around["title"], "text"):
                found.append(f"{where}: it has no title")
            if any(said(around.get(part), "text") and said(around[part], "titleWrap") != "true" for part in ("title", "subTitle")):
                found.append(f"{where}: its title is cut if it does not fit in one line")
            if kind not in BARE and set(body["query"]["queryState"]) != roles[kind]:
                found.append(f"{where}: its data is not where a {kind} looks for it")
            asked = [one for role in body.get("query", {}).get("queryState", {}).values() for one in role["projections"]]
            if len({one["nativeQueryRef"] for one in asked}) != len(asked) or len({one["queryRef"] for one in asked}) != len(asked):
                found.append(f"{where}: the same thing is asked for twice")
            names = {one["queryRef"] for one in asked}
            found += [f"{where}: the model has no {one[0].lower()} {one[2]}" for one in fields_asked(piece) if one not in known]
            if (kind == "slicer") != ("filterConfig" in piece):
                found.append(f"{where}: only the lists have a filter, to leave out what has no data")
            for one in inside(piece):
                if one.get("ExpressionName", next(iter(names), "")) not in names | {""} or one.get("metadata", next(iter(names), "")) not in names | {""}:
                    found.append(f"{where}: its colors look at something that it does not have")
                if "Literal" in one and not re.fullmatch(r"true|false|null|-?\d+(\.\d+)?[DL]|'([^']|'')*'", one["Literal"]["Value"]):
                    found.append(f"{where}: {one['Literal']['Value']} is not written as Power BI reads it")
            if kind == "actionButton":
                link, front, back = around["visualLink"], objects["text"], objects["fill"]
                way, to = said(link, "type"), said(link, "navigationSection") or said(link, "drillthroughSection")
                if said(link, "show") != "true" or way not in ("PageNavigation", "Drillthrough", "Back", "ClearAllSlicers"):
                    found.append(f"{where}: the button does nothing")
                if way in ("PageNavigation", "Drillthrough") and (to not in there or (there[to][0].get("pageBinding") or {}).get("type") != ("Drillthrough" if way == "Drillthrough" else None)):
                    found.append(f"{where}: the button goes to a page that is not there: {to}")
                if way == "Drillthrough":
                    needed = [json.dumps(one["field"]) for one in there.get(to, ({}, 0))[0].get("filterConfig", {}).get("filters", [])]
                    if not any(json.dumps(one["field"]) in needed for other in pieces.values() for one in other["visual"].get("query", {}).get("queryState", {}).get("Category", {}).get("projections", [])):
                        found.append(f"{where}: nothing in the page can switch the button on")
                for state in ("default", "disabled") if way == "Drillthrough" else ("default",):
                    if not said(front, "text", state) or style.wide(said(front, "text", state), 11 * 4 / 3, "Segoe UI") > place["width"] - 24 or said(front, "show") != "true" or said(back, "show") != "true":
                        found.append(f"{where}: the words of the button do not fit")
            if tip := around.get("visualTooltip"):
                if (there.get(said(tip, "section"), ({}, 0))[0].get("pageBinding") or {}).get("type") != "Tooltip":
                    found.append(f"{where}: what it shows when the mouse is over it is not there")
        phone = {file.parent.name: read(file)["position"] for file in folder.glob(f"definition/pages/{name}/visuals/*/mobile.json")}
        for one, other in itertools.combinations(sorted(phone), 2):
            if touch(phone[one], phone[other]):
                found.append(f"{name}/{one}: in a phone, it is over {other}")
        found += [f"{name}/{one}: it goes out of the phone" for one, place in phone.items() if place["x"] < 0 or place["x"] + place["width"] > 324]
        if (name == "summary") != bool(phone):
            found.append(f"{name}: the phone has the summary, and nothing else")
    names = [one["name"] for page, pieces in there.values() for whole in (page, *pieces.values()) for part in (whole.get("filterConfig", {}).get("filters", []), whole.get("pageBinding", {}).get("parameters", [])) for one in part]
    found += [f"{name}: two filters have this name, and in a whole report there can only be one" for name in sorted(set(names)) if names.count(name) > 1]
    about = read(folder / "definition/report.json")
    listed = [one for group in about.get("resourcePackages", []) if group["type"] == "RegisteredResources" for one in group["items"]]
    if sorted(one["path"] for one in listed) != sorted(file.name for file in folder.glob("StaticResources/RegisteredResources/*")):
        found.append("report.json does not say the files that there are")
    pictures = {one["ResourcePackageItem"]["ItemName"] for _, pieces in there.values() for piece in pieces.values() for one in inside(piece) if "ResourcePackageItem" in one}
    if pictures != {one["name"] for one in listed if one["type"] == "Image"}:
        found.append("a picture is not in the files of the report, or nobody uses it")
    if [one["name"] for one in listed if one["type"] == "CustomTheme"] != [one["name"] for one in [about["themeCollection"].get("customTheme")] if one]:
        found.append("the theme is not the one that report.json says")
    return found


# ---------------------------------------------------------------- the pages

@pytest.mark.parametrize("lang, look, some", [("es", "with a theme", 12), ("en", "with a theme", 12), ("es", "clean", 1), ("en", "clean", 1), ("es", "in dark", 1), ("en", "their colors", 1)])
def test_each_piece_is_right(tmp_path, monkeypatch, lang, look, some):
    """From one total to four, from no group to two, in the two languages, with and without a theme, in light and in dark. some: how many of them. Where the pieces go does not change with the look."""
    for (fields, totals), groups in list(itertools.product(((SHOPS, 4), (COFFEE, 3), (COFFEE, 2), (COFFEE, 1)), (2, 1, 0)))[:some]:
        folder = tmp_path / f"{totals} {groups}"
        model = write(folder, monkeypatch, fields, totals, groups, lang, "The cat's shop & sons: ventas del café “Ñandú”", style=LOOKS[look])
        assert problems(folder, model) == []
        build.check_layout(folder)  # star.py does it too, before uploading: it stops if one piece is over another
        there = pages_of(folder)
        assert list(read(folder / "definition/pages/pages.json")["pageOrder"]) == ["summary", "detail", *(["item", "tip"] if groups else [])]
        assert [len([one for one in there["summary"][1].values() if one["visual"]["visualType"] == kind]) for kind in ("kpi", "lineChart", "clusteredBarChart")] == [len(model["measures"]), 1, groups]


def broken(folder, page, piece, change):
    file = folder / f"definition/pages/{page}/visuals/{piece}/visual.json"
    now = read(file)
    change(now)
    pages.definitions.write(file, now)


@pytest.mark.parametrize("page, piece, change, words", [
    ("summary", "total_2", lambda one: one["position"].update(x=30), "it is over"),
    ("summary", "title", lambda one: one["position"].update(width=1280), "it is over"),
    ("summary", "by_group_2", lambda one: one["position"].update(height=300), "out of the page"),
    ("detail", "matrix", lambda one: one["position"].update(x=4), "into the margin"),
    ("summary", "total_1", lambda one: one["visual"]["query"]["queryState"]["Goal"]["projections"][0]["field"]["Measure"].update(Property="Ventas del mes pasado"), "the model has no measure"),
    ("item", "by_month", lambda one: one["visual"]["query"]["queryState"].update(Values=one["visual"]["query"]["queryState"].pop("Y")), "its data is not where"),
    ("summary", "to_detail", lambda one: one["visual"]["visualContainerObjects"]["visualLink"][0]["properties"].update(navigationSection=pages.literal("details")), "goes to a page that is not there"),
    ("summary", "to_item", lambda one: one["visual"]["visualContainerObjects"]["visualLink"][0]["properties"].update(drillthroughSection=pages.literal("detail")), "goes to a page that is not there"),
    ("summary", "to_item", lambda one: one["visual"]["objects"]["text"][3]["properties"].update(text=pages.literal("Elige una de las barras del gráfico de la izquierda, y entonces")), "do not fit"),
    ("detail", "to_summary", lambda one: one["visual"]["visualContainerObjects"]["visualLink"][0]["properties"].pop("show"), "does nothing"),
    ("summary", "trend", lambda one: one["visual"]["visualContainerObjects"].update(general=[]), "no alternative text"),
    ("summary", "by_group_1", lambda one: one["visual"]["visualContainerObjects"]["subTitle"][0]["properties"].pop("titleWrap"), "is cut if it does not fit"),
    ("summary", "by_group_1", lambda one: one["visual"]["visualContainerObjects"]["visualTooltip"][0]["properties"].update(section=pages.literal("item")), "when the mouse is over"),
    ("detail", "matrix", lambda one: one["visual"]["objects"]["values"][0]["selector"].update(metadata="Ventas.Importe"), "something that it does not have"),
    ("detail", "pick", lambda one: one["filterConfig"]["filters"][0]["filter"]["From"][0].update(Entity="Compras"), "the model has no measure"),
    ("detail", "pick_month", lambda one: one.pop("filterConfig"), "what has no data"),
    ("detail", "pick_month", lambda one: one["filterConfig"]["filters"][0].update(name="item_filter_1"), "two filters have this name"),
    ("tip", "total", lambda one: one["visual"]["visualContainerObjects"]["title"][0]["properties"].update(text={"expr": {"Literal": {"Value": "'L'Hospitalet'"}}}), "not written as"),
])
def test_the_one_that_looks_sees_what_is_wrong(tmp_path, monkeypatch, page, piece, change, words):
    """If it did not, the test before would say yes to anything."""
    model = write(tmp_path, monkeypatch, style="corporate-blue")
    assert problems(tmp_path, model) == []
    broken(tmp_path, page, piece, change)
    assert any(words in one for one in problems(tmp_path, model)), problems(tmp_path, model)


def fields_in(piece, role):
    return [one["nativeQueryRef"] for one in piece["visual"]["query"]["queryState"][role]["projections"]]


def test_the_pages_of_the_coffee(tmp_path, monkeypatch):
    """What each one answers, with the names of the model and in the order in which it is read."""
    write(tmp_path, monkeypatch, style="corporate-blue")
    there = pages_of(tmp_path)
    summary, detail, item, tip = (there[name][1] for name in ("summary", "detail", "item", "tip"))
    assert [fields_in(summary["total_1"], role) for role in ("Indicator", "TrendLine", "Goal")] == [["Ventas"], ["Año y mes"], ["Ventas, mes anterior"]]
    assert said(summary["total_1"]["visual"]["visualContainerObjects"]["title"], "text") == "Ventas, último mes"
    assert summary["total_1"]["position"] | {"z": 0, "tabOrder": 0} == {"x": 24, "y": 88, "width": 400, "height": 136, "z": 0, "tabOrder": 0}  # the first total, at the top on the left
    assert fields_in(summary["trend"], "Category") == ["Fecha"] and fields_in(summary["by_group_2"], "Category") == ["Categoría"]
    assert [fields_in(detail["matrix"], role) for role in ("Rows", "Columns", "Values")] == [["Producto"], ["Año y mes"], ["Ventas"]]
    condition = detail["pick_month"]["filterConfig"]["filters"][0]["filter"]["Where"][0]["Condition"]["Not"]["Expression"]["Comparison"]
    assert condition["Left"]["Measure"]["Property"] == "Ventas" and condition["Right"] == {"Literal": {"Value": "null"}}  # the calendar has whole years, and the months without sales are not in the list
    assert fields_in(detail["pick_month"], "Values") == ["Año y mes"] and fields_in(detail["pick"], "Values") == ["Categoría"]  # one group is chosen, and the other one is seen
    assert [fields_in(detail["months"], role) for role in ("Category", "Y")] == [["Año y mes"], ["Ventas"]]
    assert fields_in(detail["others"], "Values") == ["Producto", "Ventas, parte del total", "Unidades", "Líneas de venta"]
    assert fields_in(item["history"], "Values") == ["Año y mes", "Ventas", "Ventas, mes anterior", "Ventas, cambio", "Unidades", "Líneas de venta"]
    assert fields_in(tip["total"], "Goal") == ["Ventas, mes anterior"]
    assert not {"parte del total", "puesto"} & {name.split(", ")[-1] for page in (item, tip) for piece in page.values() for role in piece["visual"].get("query", {}).get("queryState", {}) for name in fields_in(piece, role)}  # with only one product, they always say 100% and the first one
    assert there["item"][0]["visibility"] == there["tip"][0]["visibility"] == "HiddenInViewMode" and "visibility" not in there["detail"][0] and there["tip"][0]["type"] == "Tooltip"
    for pieces in (summary, detail, item):
        order = sorted((name for name in pieces), key=lambda name: pieces[name]["position"]["tabOrder"])
        assert order[0] == "title" and order[-1] == "strip"  # what is only decoration is the last thing that the keyboard finds


@pytest.mark.parametrize("time, days, by, shown", [("day", 91, "Fecha", "false"), ("day", 20, "Fecha", "true"), ("day", 400, "Año y mes", "true"), ("day", None, "Fecha", "false"), ("month", 91, "Año y mes", "true")])
def test_the_line_goes_by_day_or_by_month(tmp_path, monkeypatch, time, days, by, shown):
    write(tmp_path, monkeypatch, gold={"time": time}, state={"days": days})
    line = pages_of(tmp_path)["summary"][1]["trend"]
    assert fields_in(line, "Category") == [by] and said(line["visual"]["objects"]["lineStyles"], "showMarker") == shown
    assert said(line["visual"]["visualContainerObjects"]["title"], "text") == ("Ventas por día" if by == "Fecha" else "Ventas por mes")


def test_the_colors_come_from_the_theme(tmp_path, monkeypatch):
    """What has its color written inside wins over the theme: whoever changed the style later would see it as it was. Only what the theme cannot give has it."""
    write(tmp_path, monkeypatch, style="night")
    look = style.make("night")
    with_color = {f"{name}/{file}" for name, (_, pieces) in pages_of(tmp_path).items() for file, piece in pieces.items() if re.search(r"#[0-9A-Fa-f]{6}", json.dumps(piece)) and piece["visual"]["visualType"] != "kpi"}  # the number of a KPI: see the next test
    assert with_color == {f"{page}/{piece}" for page in ("summary", "detail", "item") for piece in ("strip", "title")} | {"summary/to_summary", "summary/to_detail", "summary/to_item", "detail/to_summary", "detail/to_detail", "detail/clear", "item/back", "detail/matrix"}
    for name, (page, _) in pages_of(tmp_path).items():
        assert [page["objects"][part][0]["properties"]["color"]["solid"]["color"]["expr"]["Literal"]["Value"] for part in ("background", "outspace")] == [f"'{look['page']}'"] * 2, name
    rule = json.dumps(pages_of(tmp_path)["detail"][1]["matrix"]["visual"]["objects"]["values"])
    assert "linearGradient3" in rule and all(look[part] in rule for part in ("low", "middle", "high"))
    write(tmp_path / "clean", monkeypatch)
    rule = json.dumps(pages_of(tmp_path / "clean")["detail"][1]["matrix"]["visual"]["objects"]["values"])
    assert "linearGradient2" in rule and style.make("clean")["middle"] not in rule and "objects" not in pages_of(tmp_path / "clean")["summary"][0]


def test_no_card_says_if_it_is_good_to_go_up(tmp_path, monkeypatch):
    """Nobody has said it in the plan. With the colors that Power BI puts by itself, a cost that grows would be in green. And the number is read over a dark card too: the color of the theme gets there in black."""
    for name, ink in (("corporate-blue", None), ("night", None), ("clean", pages.TEXT)):
        folder = tmp_path / name
        write(folder, monkeypatch, style=name)
        cards = [piece["visual"]["objects"]["status"] for _, pieces in pages_of(folder).values() for piece in pieces.values() if piece["visual"]["visualType"] == "kpi"]
        assert len(cards) == 7 and all(card == [{"properties": {name: ink or pages.color(style.make(folder.name)["ink"]) for name in ("goodColor", "neutralColor", "badColor")}}] for card in cards)


def test_the_theme_has_its_own_name(tmp_path, monkeypatch):
    names, called = {}, {"corporate-blue": style.GALLERY["corporate-blue"]["es"]["name"], "night": style.GALLERY["night"]["es"]["name"], "#8A1538": "Ventas café"}
    for look in ("corporate-blue", "night", "corporate-blue", None, "#8A1538"):
        folder, wanted = tmp_path / str(len(names)) / str(look), {"colors": [look]} if look == "#8A1538" else look
        write(folder, monkeypatch, style=wanted, project="Ventas café")
        about = read(folder / "definition/report.json")
        if look:
            name = about["themeCollection"]["customTheme"]["name"]
            assert re.fullmatch(r"theme-[0-9a-f]{8}\.json", name) and read(folder / "StaticResources/RegisteredResources" / name) == json.loads(json.dumps(style.theme(style.make(wanted), called[look])))
            assert names.setdefault(look, name) == name  # the same content has always the same name
        else:
            assert "customTheme" not in about["themeCollection"] and "resourcePackages" not in about and not (folder / "StaticResources").exists()
    assert len(set(names.values())) == 3


def picture(width, height):
    """A PNG of one color."""
    piece = lambda name, content: struct.pack(">I", len(content)) + name + content + struct.pack(">I", zlib.crc32(name + content))
    return b"\x89PNG\r\n\x1a\n" + piece(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)) + piece(b"IDAT", zlib.compress(b"".join(b"\0" + b"\x8a\x15\x38" * width for _ in range(height)))) + piece(b"IEND", b"")


@pytest.mark.parametrize("name, content, width", [
    ("logo.png", picture(120, 60), 80), ("ñandú 1.png", picture(10, 40), 40), ("wide.png", picture(900, 30), 200),
    ("logo.svg", b'<?xml version="1.0"?><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 20"><rect width="30" height="20"/></svg>', 60), ("none.svg", b"<svg><circle/></svg>", 40),
], ids=["twice as wide", "a high one", "a very wide one", "a drawing", "a drawing without its size"])
@pytest.mark.parametrize("look", [{"name": "night"}, {"name": "clean"}], ids=["with a theme", "clean"])
def test_the_logo(tmp_path, monkeypatch, look, name, content, width):
    """It is a file of the folder of the project, and it goes inside the report, in the three pages with a band."""
    (tmp_path / name).write_bytes(content)
    folder = tmp_path / "fabric/coffee.Report"
    model = write(folder, monkeypatch, style={**look, "logo": name})
    assert problems(folder, model) == []
    kept = [file for file in (folder / "StaticResources/RegisteredResources").iterdir() if file.name.startswith("logo-")]
    assert len(kept) == 1 and re.fullmatch(r"logo-[0-9a-f]{8}\.(png|svg)", kept[0].name) and kept[0].suffix == pathlib.Path(name).suffix and kept[0].read_bytes() == content
    for page in ("summary", "detail", "item"):
        pieces = pages_of(folder)[page][1]
        logo, title = pieces["logo"]["position"], pieces["title"]["position"]
        assert logo["width"] == pages.EDGE + width + pages.GAP == title["x"], page
    assert not any(name in json.dumps(read(file), ensure_ascii=False) for file in folder.rglob("*.json"))  # its name can say something of a person, and nobody needs it


@pytest.mark.parametrize("logo, content", [("logo.png", None), ("C:\\Users\\somebody\\logo.png", None), ("../logo.png", picture(9, 9)), ("logo.jpg", b"\xff\xd8\xff\xe0"), ("logo.png", picture(1, 1) + bytes(1_000_000)), (7, None)],
                         ids=["it is not there", "a whole path", "another folder", "a JPG", "too big", "not a text"])
def test_a_logo_that_cannot_be_is_said(tmp_path, monkeypatch, logo, content):
    folder = tmp_path / "project/fabric/coffee.Report"
    folder.parent.mkdir(parents=True)
    if content:
        (tmp_path / "project" / logo).write_bytes(content)
    with pytest.raises(SystemExit) as stopped:
        write(folder, monkeypatch, style={"name": "night", "logo": logo})
    assert "the logo" in str(stopped.value) and "style.logo" in str(stopped.value) and not folder.exists()


@pytest.mark.parametrize("wanted", ["a style that is not there", {"logo": "logo.png"}, {"colors": ["blue sky"]}])
def test_a_style_that_does_not_exist_is_said(tmp_path, monkeypatch, wanted):
    with pytest.raises(SystemExit) as stopped:
        write(tmp_path, monkeypatch, style=wanted)
    assert "the style of plan.json" in str(stopped.value) and not bytes_of(tmp_path)


@pytest.mark.parametrize("rules, wanted", [(None, None), ({}, None), ({"export": "none"}, "None"), ({"export": "shown"}, "AllowSummarized"), ({"export": "all"}, "AllowSummarizedAndUnderlying")])
def test_who_can_take_the_numbers_away(tmp_path, monkeypatch, rules, wanted):
    write(tmp_path, monkeypatch, rules=rules)
    assert read(tmp_path / "definition/report.json")["settings"].get("exportDataMode") == wanted


@pytest.mark.parametrize("asked", [(), ("previous",), ("previous", "change"), ("share",), ("year", "average", "rank")])
@pytest.mark.parametrize("groups", [2, 0])
def test_what_they_did_not_ask_to_compare(tmp_path, monkeypatch, asked, groups):
    """In the plan of the star they choose what each total is compared with. What is not in the model is not asked for, and no text promises it."""
    fields = {**COFFEE, "measures": [{key: value if key in ("name", "table", "format", *asked) else None for key, value in one.items()} for one in COFFEE["measures"]]}
    model = write(tmp_path, monkeypatch, fields, groups=groups)
    assert problems(tmp_path, model) == []
    there, compared = pages_of(tmp_path), "previous" in asked  # a change without the month before is not possible here, and neither is in star.py
    line, table = (piece["visual"]["visualContainerObjects"].get("subTitle") for piece in (there["summary"][1]["trend"], there["item"][1]["history"] if groups else there["detail"][1]["by_month"]))
    assert said(line, "text") == ("Arriba, un mes a medias se compara con los mismos días del mes anterior." if compared else None)  # by day, there is no month to be explained
    assert said(table, "text") == ("Un mes a medias se compara con los mismos días del mes anterior." if compared else "El último mes puede estar a medias.")
    first = there["summary"][1]["total_1"]["visual"]
    assert ("Goal" in first["query"]["queryState"]) == ("previous" in asked) == ("mes anterior" in said(first["visualContainerObjects"]["general"], "altText"))
    assert said(first["objects"]["goals"], "showGoal") == str("previous" in asked).lower()


@pytest.mark.parametrize("totals, groups, out", [(4, 2, None), (5, 2, "Descuentos"), (6, 3, "Descuentos, Portes, Turno")])
def test_what_has_no_room_is_said(tmp_path, monkeypatch, capsys, totals, groups, out):
    """The report has four totals and two groups. The others are in the model, and nobody would miss them until they looked for them."""
    fields = {**COFFEE, "measures": [*COFFEE["measures"], *(measure(name, "Ventas", "#,0", SPANISH) for name in ("Tiques", "Descuentos", "Portes"))][:totals], "groups": [*COFFEE["groups"], {"table": "Ventas", "column": "Turno", "from": "turno"}][:groups]}
    found = copy.deepcopy(fields)
    monkeypatch.setitem(sys.modules, "star", types.SimpleNamespace(fields=lambda plan: found))
    pages.report({"language": "es", "project": "Ventas café", "gold": {}}, {"items": {"star_model": MODEL}}, tmp_path)
    assert problems(tmp_path, fields) == []
    said_now = capsys.readouterr().out
    assert (f"Not in it: {out}. " in said_now and said_now.startswith("NOTE: ")) if out else not said_now


@pytest.mark.parametrize("hide, titles", [
    ([], None), (["Unidades"], "Unidades, último mes, Más cifras por producto, Mes a mes"), (["categoria"], "Ventas por categoría, Categoría"), (["turno"], None),
    (["producto"], "Ventas por producto, Ventas por producto y mes, Más cifras por producto, Ficha de producto"),
    (["Ventas"], "Ventas, último mes, Ventas por día, Ventas por producto, Ventas por categoría, Mes, Categoría, Ventas por producto y mes, Más cifras por producto, Ventas por mes, Mes a mes"),
])
def test_what_is_an_error_for_a_role_is_said(tmp_path, monkeypatch, capsys, hide, titles):
    """Who cannot see a total, or a column, does not find a gap in its place: they find an error. The plan of the rules says it of the usual report, and this one is another report."""
    write(tmp_path, monkeypatch, rules={"roles": [{"name": "Cocina", "column": "categoria", "values": ["Comida"], "hide": []}, {"name": "Barra", "column": "categoria", "values": ["Bebida"], "hide": hide}]})
    said_now = capsys.readouterr().out
    assert said_now.startswith(f"NOTE: the role Barra does not see {hide[0]}, so in this report its people would find an error in: {titles}. ") and said_now.count("NOTE") == 1 if titles else not said_now


def test_long_names_do_not_break_it(tmp_path, monkeypatch):
    project = "Ventas de todas las tiendas del norte y del sur de la compañía, con sus impuestos, sus devoluciones, sus descuentos y sus gastos de envío"
    model = write(tmp_path, monkeypatch, SHOPS, project=project, style="high-contrast")
    assert problems(tmp_path, model) == []
    pieces = pages_of(tmp_path)["summary"][1]
    run = pieces["title"]["visual"]["objects"]["general"][0]["properties"]["paragraphs"][0]["textRuns"][0]
    assert run["textStyle"]["fontSize"] == "14pt" and run["value"].endswith("…") and project.startswith(run["value"][:-1])
    assert said(pieces["total_1"]["visual"]["visualContainerObjects"]["title"], "text") == "Total amount of the sales with taxes included"  # in three lines, its number would not fit
    assert said(pieces["total_2"]["visual"]["visualContainerObjects"]["title"], "text") == "Units, último mes"
    assert [one["nativeQueryRef"] for one in pages_of(tmp_path)["detail"][1]["others"]["visual"]["query"]["queryState"]["Values"]["projections"]][0] == "Name"


def test_two_columns_with_the_same_name(monkeypatch):
    piece = pages.visual("both", "tableEx", (0, 0, 1, 1), "Both", "Both of them", {"Values": [{"table": "Shops", "column": "Name"}, {"table": "Teams", "column": "Name"}, {"table": "Teams", "measure": "Sales"}]})
    assert [(one["queryRef"], one["nativeQueryRef"]) for one in piece["visual"]["query"]["queryState"]["Values"]["projections"]] == [("Shops.Name", "Name"), ("Teams.Name", "Name1"), ("Teams.Sales", "Sales")]


@pytest.mark.parametrize("groups, tables", [(0, 1), (2, 2)])
def test_a_table_shows_all_its_columns(tmp_path, monkeypatch, groups, tables):
    """Seen in Power BI Desktop: if one column of a table is "active" and the rest are not, it asks only for that one, and nobody sees the totals. In a chart it is right: it says which level is open."""
    write(tmp_path, monkeypatch, groups=groups)
    asked = [(piece["visual"]["visualType"], role["projections"]) for _, pieces in pages_of(tmp_path).values() for piece in pieces.values() for role in piece["visual"].get("query", {"queryState": {}})["queryState"].values()]
    found = [fields for kind, fields in asked if kind == "tableEx"]
    assert len(found) == tables and all(len(fields) > 1 and not any("active" in one for one in fields) for fields in found)
    assert any(one.get("active") for kind, fields in asked if kind != "tableEx" for one in fields)


def bytes_of(folder):
    return {file.relative_to(folder).as_posix(): file.read_bytes() for file in folder.rglob("*") if file.is_file()}


def test_it_is_always_the_same_report(tmp_path, monkeypatch):
    """If it changed by itself, it would go up again each time, and it would look as if somebody had changed it. And what the model has and these pages do not use yet changes nothing."""
    write(tmp_path / "once", monkeypatch, style="night")
    write(tmp_path / "twice", monkeypatch, style="night")
    write(tmp_path / "twice", monkeypatch, style="night")
    more = {**COFFEE, "choice": {"table": "Qué mirar", "column": "Qué mirar"}, "period": {"table": "Periodo", "column": "Periodo"}}
    write(tmp_path / "more", monkeypatch, more, style="night")
    assert bytes_of(tmp_path / "once") == bytes_of(tmp_path / "twice") == bytes_of(tmp_path / "more")


@pytest.mark.parametrize("change, state, words", [
    ({}, {"items": {}}, "star.py apply"), ({"measures": []}, None, "has no total"), ({"month": None}, None, "has no date"), ({"date": None}, None, "has no date"),
])
def test_what_it_cannot_show_is_said(tmp_path, monkeypatch, change, state, words):
    with pytest.raises(SystemExit) as stopped:
        write(tmp_path, monkeypatch, COFFEE | change, state=state)
    assert str(stopped.value).startswith("STOPPED: ") and words in str(stopped.value) and not bytes_of(tmp_path)  # and nothing is left half written


def test_a_way_to_export_that_does_not_exist_is_said(tmp_path, monkeypatch):
    with pytest.raises(SystemExit) as stopped:
        write(tmp_path, monkeypatch, rules={"export": "nobody"})
    assert "rules.export" in str(stopped.value) and "none, shown, all" in str(stopped.value) and not bytes_of(tmp_path)


def test_the_two_languages_say_the_same_things():
    """The same texts, with the same gaps to fill."""
    def shape(words):
        return {name: shape(value) if isinstance(value, dict) else sorted(set(re.findall(r"\{\w+\}", "".join(value)))) for name, value in words.items()}
    assert shape(pages.WORDS["en"]) == shape(pages.WORDS["es"])


# ---------------------------------------------------------------- with star.py, which writes the model

def in_the_model(folder):
    """The columns and the totals of a model, out of its files, as the pieces of a report ask for them."""
    found = set()
    for file in folder.glob("definition/tables/*.tmdl"):
        for line in file.read_text(encoding="utf-8").splitlines():
            if one := re.match(r"(table|\tcolumn|\tmeasure) ('(?:[^']|'')+'|[^\s=]+)", line):
                kind, name = one.group(1).strip(), one.group(2)
                name = name[1:-1].replace("''", "'") if name.startswith("'") else name
                table = name if kind == "table" else table
                found.add((kind.capitalize(), table, name))
    return found


@pytest.mark.parametrize("lang, compare", [("es", None), ("en", None), ("es", ["change"]), ("en", ["share"]), ("es", ["year"])])
def test_the_model_has_everything_that_the_report_asks_for(tmp_path, monkeypatch, lang, compare):
    """The two pieces, made by the two files from the same plan: the one of the café, as the guide proposes it."""
    star = pytest.importorskip("star", reason="star.py is not beside this file: what the real model has is not looked at")
    monkeypatch.setattr(sys, "argv", ["build.py", "draft", str(tmp_path / "coffee"), "--project", "Coffee", "--workspace", "w", "--from", "example", "--lang", lang])
    build.main()
    plan = build.Project(tmp_path / "coffee").plan
    plan["star"] = star.propose(plan, compare)
    state = {"items": {"star_model": MODEL}, "workspace_id": MODEL, "destination": {"type": "Lakehouse", "id": MODEL, "name": "coffee"}, "days": 91}
    report, model = tmp_path / "coffee/fabric/a.Report", tmp_path / "coffee/fabric/a.SemanticModel"
    pages.report(plan, state, report)
    star.model(plan, state, model)
    assert problems(report, star.fields(plan)) == []
    build.check_layout(report)
    asked = {one for _, pieces in pages_of(report).values() for piece in pieces.values() for one in fields_asked(piece)}
    assert len(asked) > 5 and asked <= in_the_model(model)


# ---------------------------------------------------------------- with what is not in this repository

def test_the_contract_is_still_the_same():
    file = STUDY.parent / "contrato_fields_es.json"
    if not file.exists():
        pytest.skip(f"the contract with star.py is not here ({file.name}). What this file believes about it is not looked at")
    assert read(file) == COFFEE


@pytest.mark.parametrize("look", LOOKS)
def test_the_schemas_of_microsoft_take_it(tmp_path, monkeypatch, look):
    """The public schemas say if each file has the shape that Power BI reads, and if each card of the format exists."""
    checker = STUDY / "validate_pbir.py"
    if not checker.exists():
        pytest.skip("the public schemas are not here. Put them in a folder, with their checker, and say which one in REPORT_SCHEMAS")
    for fields, totals, groups in ((COFFEE, 3, 2), (SHOPS, 4, 1), (COFFEE, 1, 0)):
        folder = tmp_path / f"{totals}{groups}.Report"
        write(folder, monkeypatch, fields, totals, groups, style=LOOKS[look], rules={"export": "shown"})
        pages.definitions.platform(folder, "Report", "coffee")
        found = subprocess.run([sys.executable, "-I", "-X", "utf8", str(checker), str(folder)], capture_output=True, text=True, encoding="utf-8", timeout=120)
        assert found.returncode == 0, found.stdout + found.stderr


# ---------------------------------------------------------------- the model that each report reads

@pytest.mark.parametrize("gone", ["", "cafe_modelo_estrella.SemanticModel", "cafe_model.SemanticModel"], ids=["its page was changed", "the model of the star was deleted", "the usual model was deleted"])
def test_going_back_leaves_each_report_with_its_model(say, tmp_path, monkeypatch, gone):  # noqa: F811
    """The report of the star asks for totals that the usual model does not have: connected to that one, all of its pages would say that something went wrong. A model that is made again has another id."""
    folder, there = all_of_them(tmp_path, monkeypatch)
    assert "Version 1, saved" in say(folder, "save", "--message", "One")
    if gone:
        there.items.pop(gone)
    else:
        files = there.items["cafe_informe_estrella.Report"]["files"]
        page = next(path for path in files if path.endswith("page.json"))
        files[page] = files[page].replace(b"1280", b"1400")
    assert "STOPPED" not in say(folder, "back", "--to", "1")
    for report, model in (("cafe_report.Report", "cafe_model.SemanticModel"), ("cafe_informe_estrella.Report", "cafe_modelo_estrella.SemanticModel")):
        assert there.items[model]["id"] in there.items[report]["files"]["definition.pbir"].decode("utf-8"), report


def test_somebody_connected_it_to_another_model(tmp_path, monkeypatch):
    """It stops, as with the usual report: if not, nobody would know."""
    folder, there = all_of_them(tmp_path, monkeypatch)
    files = there.items["cafe_informe_estrella.Report"]["files"]
    files["definition.pbir"] = re.sub(rb"semanticmodelid=[0-9a-f-]+", b"semanticmodelid=55555555-5555-5555-5555-555555555555", files["definition.pbir"])
    assert "cafe_informe_estrella was connected to another model in Fabric, after this guide wrote it" in test_star.stopped(folder, "apply", monkeypatch=monkeypatch) and not there.orders
    test_star.do(folder, "apply", "--replace", monkeypatch=monkeypatch)
    assert there.items["cafe_modelo_estrella.SemanticModel"]["id"] in there.items["cafe_informe_estrella.Report"]["files"]["definition.pbir"].decode("utf-8")
