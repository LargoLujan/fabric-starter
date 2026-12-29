"""The page of an approach, without Fabric: each kind of piece, in the report and in the drawing that is seen before it. The data is of a choir that does not exist."""
import datetime
import json
import os
import pathlib
import re
import subprocess
import sys
import xml.etree.ElementTree

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/new-project/scripts"))
import definitions
import focus
import focus_drawing
import focus_page
import pages
import sources
import style
from test_pages import MODEL, fields_asked, inside, pages_of, said, touch, within

STUDY = pathlib.Path(os.environ.get("REPORT_SCHEMAS") or ROOT.parent / "informes/estudio")  # the public schemas of Microsoft are not in this repository
ROLES = {"cardVisual": {"Data"}, "lineChart": {"Category", "Y"}, "clusteredColumnChart": {"Category", "Y"}, "clusteredBarChart": {"Category", "Y"}, "pivotTable": {"Rows", "Values"}, "funnel": {"Y"}, "waterfallChart": {"Category", "Y", "Tooltips"},
         "scatterChart": {"Category", "X", "Y"}, "tableEx": {"Values"}, "slicer": {"Values"}}
MORE = {"lineChart": {"Rows"}, "pivotTable": {"Columns"}, "scatterChart": {"Size"}}  # what a piece can have, and does not need
BARE = {"shape", "textbox", "actionButton", "image"}
KPI = {"unit": "What it is", "asks": "What does it answer?", "beware": "It is only an invention."}


def text(name):
    return {"en": {"name": name, **KPI}, "es": {"name": name + " (es)", **KPI}, "source": ["https://example.com"]}


def role(kind, *words, **more):
    return {"is": kind, "en": {"name": words[0], "words": list(words)}, "es": {"name": words[0], "words": list(words)}, **more}


CHOIR = {
    "style": "violet", "own": ["songs"], "en": {"name": "The choir", "for": "Everything", "by": "The day of the concert"}, "es": {"name": "El coro", "for": "Todo", "by": "El día del concierto"}, "private": ["email"],
    "roles": {"date": role("date", "date", "day"), "place": role("group", "town"), "voice": role("group", "voice"), "entry": role("group", "entry"), "part": role("group", "part"),
              "songs": role("number", "songs"), "people": role("number", "people"), "seats": role("number", "seats"), "claps": role("number", "claps"), "money": role("number", "money")},
    "totals": {name: {"en": name.capitalize(), "es": name.capitalize() + " (es)", "from": [name]} for name in ("songs", "people", "seats", "claps", "money")} | {"concerts": {"en": "Concerts", "es": "Conciertos", "from": ["rows"]}},
    "kpis": {"full": {"formula": "people / seats", "percent": True, "good": "up", **text("How full it was")}, "money": {"formula": "money", "good": "up", "sign": True, **text("Money")}, "each": {"formula": "claps / songs", "digits": 1, "good": "down", **text("Claps for each song")},
             "year": {"formula": "people", "over": "year", **text("People this year")}, "since": {"formula": "since(songs)", "good": "up", **text("Days without a song")}, "mean": {"formula": "mean(people)", "digits": 1, "good": "up", **text("People each day")}}}
LEAVES = {
    "cards": {"piece": "cards", "wide": 3, "most": 6},
    "giant": {"piece": "giant", "of": ["money"]},
    "line": {"piece": "line", "of": ["full"], "en": "Is it going better?", "es": "¿Va a mejor?"},
    "line by hour": {"piece": "line", "all": ["people", "seats"], "over": ["hour"], "en": "At what time?", "es": "¿A qué hora?"},
    "months": {"piece": "months", "all": ["people", "seats"], "en": "Month by month?", "es": "¿Mes a mes?"},
    "months of the year": {"piece": "months", "of": ["people"], "over": ["season"], "en": "Which months?", "es": "¿En qué meses?", "note": {"en": "All the years together", "es": "Todos los años juntos"}},
    "multiples": {"piece": "multiples", "of": ["full"], "by": ["place"], "between": [2, 8], "en": "Does any town go another way?", "es": "¿Algún pueblo va por otro lado?"},
    "bars": {"piece": "bars", "of": ["people"], "by": ["place"], "en": "Where are they from?", "es": "¿De dónde son?"},
    "bars, the lowest first": {"piece": "bars", "of": ["full"], "by": ["place"], "look": "least", "en": "Where is it emptier?", "es": "¿Dónde está más vacío?"},
    "heat": {"piece": "heat", "of": ["people"], "rows": ["place"], "columns": ["voice"], "en": {"voice": "Who sings where?"}, "es": {"voice": "¿Quién canta dónde?"}},
    "heat of the week": {"piece": "heat", "of": ["mean"], "rows": ["weekday"], "columns": ["hour", "voice"], "en": {"hour": "When?", "voice": "Who, each day?"}, "es": {"hour": "¿Cuándo?", "voice": "¿Quién, cada día?"}},
    "funnel": {"piece": "funnel", "all": ["seats", "people", "claps"], "least": 3, "en": "Where do we lose them?", "es": "¿Dónde los perdemos?"},
    "pyramid": {"piece": "pyramid", "all": ["songs", "claps", "people"], "least": 3, "en": "Few or many?", "es": "¿Pocos o muchos?", "note": {"en": "It is only a pyramid", "es": "Es solo una pirámide"}},
    "path": {"piece": "path", "all": ["seats", "people", "claps"], "least": 3, "en": "How many get there?", "es": "¿Cuántos llegan?"},
    "waterfall": {"piece": "waterfall", "of": ["money"], "by": ["entry"], "en": "Where does the money go?", "es": "¿Adónde va el dinero?"},
    "statement": {"piece": "statement", "all": ["money", "people"], "rows": ["part"], "within": ["entry"], "en": "Line by line?", "es": "¿Línea a línea?"},
    "scatter": {"piece": "scatter", "x": ["seats"], "y": ["people"], "size": ["claps"], "by": ["place"], "between": [3, 60], "en": "Which town is worth it?", "es": "¿Qué pueblo compensa?"},
    "details": {"piece": "details", "all": ["people", "full", "money", "each"], "by": ["place"], "color": "full", "en": "Town by town?", "es": "¿Pueblo a pueblo?"},
    "details, the lowest first": {"piece": "details", "all": ["full", "people"], "by": ["place"], "look": "least", "en": "Where first?", "es": "¿Por dónde empezar?"},
}


def rows():
    """The concerts of a choir, from October 2025 to November 2026: always the same ones, and with holes, as there are in any data."""
    found, places, voices = [], ["Almería", "Bilbao", "Cádiz", "Lugo", "O'Hare"], ["High", "Low", None]
    accounts = [("Income", "Tickets", 900.5), ("Income", "Records", 120.25), ("Expenses", "Hall", -400), ("Expenses", "Travel", -310.1), ("Expenses", "Scores", None)]
    for number in range(150):
        day = datetime.datetime(2025, 10, 3, 18 + number % 3, 30) + datetime.timedelta(number * 2.8 // 1)
        part, entry, money = accounts[number % 5]
        found.append({"id": number, "date": day, "town": places[number * 7 % 5], "voice": voices[number % 3], "part": part, "entry": entry, "songs": number % 4, "people": 20 + number * 13 % 60, "seats": 80 + number % 3 * 10, "claps": number * 5 % 17, "money": money})
    return found


def plan_of(leaf, lang="en", look="violet", targets=None, only=None, more=None):
    """A project of the choir, with an approach whose page has some cards and one piece more. leaf: that piece, or a whole page."""
    kinds = {"id": "integer", "date": "datetime", "town": "text", "voice": "text", "part": "text", "entry": "text", "money": "decimal"}
    plan = {"project": "Our choir", "language": lang, "workspace": "Tests", "source": "file", "load": "notebook", "destination": {"type": "Lakehouse", "existing": None}, "names": {"model": "choir_model", "report": "choir_report"},
            "tables": {"choir": {"from": "choir.csv", "key": ["id"], "required": ["id"], "columns": {name: {"original": name.capitalize(), "type": kinds.get(name, "integer")} for name in rows()[0]}}},
            "gold": {"table": "choir_summary", "main": "choir", "joins": [], "by": ["date"], "time": "month", "measures": []}, "style": look, **(more or {})}
    page = leaf if leaf.get("piece", "cards") == "cards" else {"across": [[4, LEAVES["cards"] | {"wide": 1, "most": 2}], [8, leaf]]}
    focus.ALL["choir"] = {**CHOIR, "page": page}
    able = focus.possible(focus.ALL["choir"], plan, rows=rows())
    return focus.add(plan, "choir", able, targets, only)


@pytest.fixture(autouse=True)
def no_choir_left():
    yield
    focus.ALL.pop("choir", None)


def model_of(plan):
    """What the model has, by the names that people see."""
    table = plan["gold"]["table"]
    return {("Column", table, definitions.name_in_model(plan, name)) for name in definitions.gold_columns(plan)} | {("Measure", table, one["name"]) for one in [*plan["gold"]["measures"], *focus_page.measures(plan)]}


def write(plan, folder):
    focus_page.report(plan, {"items": {"model": MODEL}, "days": 400}, folder)
    definitions.platform(folder, "Report", "choir")
    return pages_of(folder)


def problems(there, known):
    """What is wrong in the pages of an approach, in words."""
    found = []
    for name, (page, pieces) in there.items():
        for file, piece in pieces.items():
            where, place, body = f"{name}/{file}", piece["position"], piece["visual"]
            kind, around = body["visualType"], body["visualContainerObjects"]
            if not within(place, {"x": 0, "y": 0, "width": page["width"], "height": page["height"]}):
                found.append(f"{where}: it goes out of the page")
            if any(value != round(value) for value in (place[one] for one in ("x", "y", "width", "height"))):
                found.append(f"{where}: its place is not in whole numbers")
            band = lambda one: pieces[one]["position"]["y"] < pages.BAND
            found += [f"{where}: it is over {other}, or too near it" for other in pieces if other > file and touch(place, pieces[other]["position"], 0 if band(file) or band(other) else 8)]
            if not 10 <= len(said(around["general"], "altText") or "") <= 250:
                found.append(f"{where}: it has no alternative text")
            if kind not in BARE:
                roles = set(body["query"]["queryState"])
                if not ROLES[kind] <= roles <= ROLES[kind] | MORE.get(kind, set()):
                    found.append(f"{where}: its data is not where a {kind} looks for it: {roles}")
                if kind != "slicer" and not said(around["title"], "text"):
                    found.append(f"{where}: it has no title")
            found += [f"{where}: the model has no {one[0].lower()} {one[2]}" for one in fields_asked(piece) if one not in known]
            found += [f"{where}: {one['Literal']['Value']} is not written as Power BI reads it" for one in inside(piece) if "Literal" in one and not re.fullmatch(r"true|false|null|-?\d+(\.\d+)?[DL]|'([^']|'')*'", str(one["Literal"]["Value"]))]
    return found


@pytest.mark.parametrize("lang, look", [("en", "violet"), ("es", "night"), ("es", "clean")])
@pytest.mark.parametrize("leaf", LEAVES)
def test_each_kind_of_piece(tmp_path, leaf, lang, look):
    """In the report and in the drawing: its fields are in the model, it stays in its place, and what it says of its data is the same in the two."""
    plan = plan_of(LEAVES[leaf], lang, look, {"full": 0.6, "each": 3})
    assert focus.wrong(plan) == []
    kinds = [one["kind"] for one in focus_page.pieces(plan)]
    assert LEAVES[leaf]["piece"] in kinds, "the piece is not in the page"
    there = write(plan, tmp_path / "choir.Report")
    assert problems(there, model_of(plan)) == []
    numbers = focus.Numbers(plan, rows())
    drawn = focus_drawing.drawing(plan, numbers, style.make(look))
    tree = xml.etree.ElementTree.fromstring(drawn)
    assert "nan" not in drawn and "None" not in drawn and "inf" not in drawn
    for one in tree.iter("rect"):
        assert float(one.get("x")) >= 0 and float(one.get("x")) + float(one.get("width")) <= pages.PAGE[0] + 1 and float(one.get("y")) + float(one.get("height")) <= pages.PAGE[1] + 1, one.attrib


def test_a_height_is_shared_out():
    """By weight, but nobody has less than it needs, nor more than it can fill. And all together they always take the whole of it."""
    shared, much = focus_page.shared, focus_page.PLENTY
    assert shared(300, [(1, 0, much), (2, 0, much)]) == [100, 200]
    assert shared(300, [(1, 150, much), (2, 0, much)]) == [150, 150]
    assert shared(300, [(1, 0, 50), (2, 0, much)]) == [50, 250]
    assert shared(576, [(10, 132, 150), (8, 260, 526), (5, 166, much)]) == [150, 260, 166]  # the page of a shop: its cards, its week and its months
    assert shared(100, [(1, 0, 20), (3, 0, 20)]) == [50, 50] and shared(100, [(1, 90, much), (1, 30, 30)]) == [70, 30]  # if it cannot be, what can change takes the difference
    for number in range(500):
        parts = [(1 + number * seed % 7, 20 + 20 * (number * seed % 9), 20 + 20 * (number * seed % 9) + 60 * (number // seed % 5)) for seed in (3, 5, 11, 13)[:2 + number % 3]]
        sizes = shared(700, parts)
        assert sum(sizes) == pytest.approx(700)
        if sum(least for _, least, _ in parts) <= 700 <= sum(most for _, _, most in parts):
            assert all(least - 1 <= size <= most + 1 for size, (_, least, most) in zip(sizes, parts)), (parts, sizes)


def test_a_page_says_each_thing_once():
    """If two places of a page would have the same answer, the second one gives another one or, without it, its room to the rest."""
    first, again = LEAVES["bars"], LEAVES["bars"] | {"en": "And from where?", "es": "¿Y de dónde?"}
    kinds = lambda page: [one["kind"] for one in focus_page.pieces(plan_of(page))]
    assert kinds({"down": [[1, first], [1, again]]}) == ["bars"]
    assert kinds({"down": [[1, first], [1, {"either": [again, LEAVES["months"]]}]]}) == ["bars", "months"]
    assert kinds({"down": [[1, LEAVES["line"]], [1, LEAVES["months"] | {"all": ["full"]}], [1, LEAVES["bars, the lowest first"]]]}) == ["line", "bars"]  # month by month it was already said, with another drawing


def test_a_giant_number_has_all_the_room(tmp_path):
    """How it was before is not under it, because Power BI would give that half of the box. The chart that asks how it is changing says it: it is its answer."""
    plan = plan_of({"down": [[1, LEAVES["giant"] | {"of": ["full"]}], [1, LEAVES["line"]]]})
    piece, chart = focus_page.pieces(plan)
    kpi, numbers = piece["kpis"][0], focus.Numbers(plan, rows())
    said = next(one for one in focus_page.measures(plan) if one["name"] == focus_page.named(plan, chart))
    assert said["hidden"] and said["formula"] == f'VAR __said = [{focus_page.helper(plan, kpi, "change")}]\nRETURN "How full it was, month by month" & IF(NOT ISBLANK(__said), ". " & __said)' and numbers.sentence(chart) == f"How full it was, month by month. {numbers.change(kpi)}"
    body = write(plan, tmp_path / "choir.Report")["main"][1][piece["name"]]["visual"]
    assert "referenceLabel" not in body["objects"] and body["visualContainerObjects"]["subTitle"][0]["properties"]["text"]["expr"]["Literal"]["Value"] == "'What it is'"
    cards = focus_page.pieces(plan_of(LEAVES["bars"]))[0]
    assert focus_page.size_of(plan, piece["kpis"], (0, 0, 320, 160), "Segoe UI", True) > 1.4 * focus_page.size_of(plan, cards["kpis"], (0, 0, 320, 160), "Segoe UI")


def test_a_waterfall_leaves_room_for_its_numbers(tmp_path):
    """Two hidden measures say where the chart begins and ends, because the bars change with what is chosen. By itself, Power BI ends it where the highest bar ends, and writes its number over the bar."""
    plan = plan_of(LEAVES["waterfall"])
    piece = focus_page.pieces(plan)[-1]
    kpi, there = piece["kpis"][0], {one["name"]: one for one in focus_page.measures(plan)}
    top, bottom = (focus_page.helper(plan, kpi, edge) for edge in ("top", "bottom"))
    assert there[top]["hidden"] and there[bottom]["hidden"] and f"MAX(0, [{kpi['measure']}])" in there[top]["formula"] and "__left < 0" in there[bottom]["formula"]
    axis = write(plan, tmp_path / "choir.Report")["main"][1][piece["name"]]["visual"]["objects"]["valueAxis"][0]["properties"]
    assert (axis["start"]["expr"]["Measure"]["Property"], axis["end"]["expr"]["Measure"]["Property"]) == (bottom, top)


def test_a_number_that_goes_well_has_the_color_of_its_style(tmp_path):
    """Power BI writes it in black if the rule only says what to do when it goes wrong."""
    plan = plan_of(LEAVES["bars"], targets={"money": 100})
    look, body = style.make(plan["style"]), write(plan, tmp_path / "choir.Report")["main"][1]
    colors = [one["visual"]["objects"]["value"][0]["properties"]["fontColor"]["solid"]["color"]["expr"]["Conditional"] for one in body.values() if "fontColor" in one["visual"].get("objects", {}).get("value", [{"properties": {}}])[0]["properties"]]
    assert colors and all(one["DefaultValue"]["Literal"]["Value"] == f"'{look['ink']}'" for one in colors)


@pytest.mark.parametrize("look, boxed", [("violet", False), ("clean", True)])
def test_every_piece_is_in_a_box(tmp_path, look, boxed):
    """The theme gives it to them. The clean style has no theme, so there each piece says it."""
    body = write(plan_of(LEAVES["bars"], look=look), tmp_path / "choir.Report")["main"][1]
    assert ("border" in next(one for name, one in body.items() if name.startswith("bars"))["visual"]["visualContainerObjects"]) == boxed


def test_the_little_charts_share_their_box_out(tmp_path):
    """Side by side if it is wide, and one over the other if it is high. In a phone, never more than two in each row."""
    assert [focus_page.panels(things, 1232, 190) for things in (2, 3, 6)] == [(1, 2), (1, 3), (1, 6)] and focus_page.panels(4, 300, 600) in ((4, 1), (3, 2), (2, 2)) and focus_page.panels(40, 900, 300) == (6, 6)
    assert all(rows * columns >= things and columns <= 6 for things in range(1, 37) for rows, columns in [focus_page.panels(things, 700, 250)])
    plan = plan_of(LEAVES["multiples"])
    write(plan, tmp_path / "choir.Report")
    file = next((tmp_path / "choir.Report/definition/pages/main/visuals").glob("multiples_*/mobile.json"))
    grid = json.loads(file.read_text(encoding="utf-8"))["objects"]["smallMultiplesLayout"][0]["properties"]
    assert (grid["rowCount"]["expr"]["Literal"]["Value"], grid["columnCount"]["expr"]["Literal"]["Value"]) == ("3L", "2L")  # five towns


def test_the_lists_on_top(tmp_path):
    """The month, and what the approach says or, if not, the first thing that its page shares the numbers out by. The drawing has the same ones as the report."""
    plan = plan_of(LEAVES["statement"], more={"gold": {"table": "choir_summary", "main": "choir", "joins": [], "by": ["date", "town"], "time": "month", "measures": []}})
    lists = lambda: [column for _, column in focus_page.picks(plan)]
    first = lists()
    assert first[0] == "month" and first[1] in ("part", "entry")
    focus.ALL["choir"]["pick"] = ["voice", "entry"]
    assert lists() == ["month", "entry"]  # there is no voice in this page
    there = write(plan, tmp_path / "choir.Report")
    assert {("Column", "choir_summary", "Month"), ("Column", "choir_summary", "Entry")} == {one for name in ("pick_month", "pick_group") for one in fields_asked(there["main"][1][name])}
    drawn = focus_drawing.drawing(plan, focus.Numbers(plan, rows()), style.make("violet"))
    assert ">Entry<" in drawn and ">Month<" in drawn


def test_every_card_has_a_line_under_its_number(tmp_path):
    """The ones that are compared, and the ones that are not. If one did not have it, its number would be lower than the ones beside it."""
    plan = plan_of(LEAVES["cards"])
    kpis = {kpi["id"]: kpi for kpi in focus.kpis(plan)}
    assert {kpi["compare"] for kpi in kpis.values()} == {"month", "year", "none"}
    known = {one["name"] for one in focus_page.measures(plan)}
    assert all(focus_page.helper(plan, kpi, "change") in known for kpi in kpis.values())
    assert focus_page.helper(plan, kpis["since"], "better") not in known  # there is no better or worse in it


def test_an_hour_is_written_as_an_hour():
    """10 is a number. 10:00 is an hour, in the line under the title, in the report and in the drawing."""
    leaf = {"piece": "heat", "of": ["people"], "rows": ["weekday"], "columns": ["hour"], "en": "When?", "es": "¿Cuándo?"}
    plan = plan_of(leaf)
    numbers, piece = focus.Numbers(plan, rows()), focus_page.pieces(plan)[-1]
    assert re.fullmatch(r"People\. Highest: \w+day, \d\d:00 \([\d,]+\)", numbers.sentence(piece)), numbers.sentence(piece)
    assert focus.Dax(plan).sentence(piece).count('& ":00"') == 1


def test_the_days_of_the_week_are_read_whole(tmp_path):
    """Power BI turns the names under the columns, and cuts them («Wed…»), as soon as one of them does not fit in its place. With little room, they are written smaller."""
    letters = {}
    for wide in (5, 12):
        day = {"piece": "months", "of": ["people"], "over": ["weekday"], "en": "Which days?", "es": "¿Qué días?"}
        plan = plan_of({"down": [[1, LEAVES["cards"]], [2, {"across": [[7, LEAVES["bars"]], [5, day]]} if wide == 5 else day]]})
        piece = focus_page.pieces(plan)[-1]
        letters[wide] = write(plan, tmp_path / str(wide) / "choir.Report")["main"][1][piece["name"]]["visual"]["objects"]["categoryAxis"][0]["properties"]["fontSize"]["expr"]["Literal"]["Value"]
    assert letters == {5: "8D", 12: "9D"}


def test_only_how_it_goes_with_time_says_how_it_is_now():
    """Beside the name of each town, the number of the last month. By hours there is none: the last hour of the day is not how it is now."""
    last = lambda over: re.findall(r'text-anchor="end"[^>]*>([\d,]+)<', focus_drawing.drawing(plan := plan_of({"piece": "multiples", "of": ["people"], "by": ["voice"], "over": [over], "en": "And each one?", "es": "¿Y cada una?"}), focus.Numbers(plan, rows()), style.make("violet")))
    assert len(last("month")) >= 2 and not last("hour")


@pytest.mark.parametrize("lang, whole, half", [("en", "People, month by month", ". The last one stops at day {}"), ("es", "People (es), mes a mes", ". El último llega solo hasta el día {}")])
def test_a_month_that_is_halfway_is_said(lang, whole, half):
    """Its column is lower, and it looks as if things went worse. In what is written once a month the day can be the first one, and then nothing is missing. And a rate is not lower because there are fewer days."""
    leaf = {"piece": "months", "of": ["people"], "en": "More than before?", "es": "¿Más que antes?"}
    plan, some = plan_of(leaf, lang), rows()
    piece = focus_page.pieces(plan)[-1]
    said = lambda *kept: focus.Numbers(plan, list(kept)).sentence(piece)
    until = lambda month, day: [row for row in some if row["date"] < datetime.datetime(2026, month, day)]
    assert said(*until(10, 13)) == whole + half.format(max(row["date"] for row in until(10, 13)).day)
    assert said(*until(10, 1)) == whole and said(*({**row, "date": row["date"].replace(day=1)} for row in some)) == whole
    asked = focus.Dax(plan).sentence(piece)
    assert f'"{whole}" & IF(' in asked and '"' + half.replace("{}", '" & DAY(__last)') in asked
    assert "look" not in focus_page.pieces(plan_of({**leaf, "of": ["full"]}, lang))[-1]["says"]


@pytest.mark.parametrize("look", ["violet", "clean"])
def test_the_schemas_of_microsoft_take_every_piece(tmp_path, look):
    """The public schemas say if each file has the shape that Power BI reads, and if each option of the format exists. All the reports at the same time: it takes a while to start."""
    checker = STUDY / "validate_pbir.py"
    if not checker.exists():
        pytest.skip("the public schemas are not here. Put them in a folder, with their checker, and say which one in REPORT_SCHEMAS")
    asked = {}
    for number, leaf in enumerate(LEAVES.values()):
        folder = tmp_path / f"{number}.Report"
        write(plan_of(leaf, "es", look, {"full": 0.6}), folder)
        asked[leaf["piece"], number] = subprocess.Popen([sys.executable, "-I", "-X", "utf8", str(checker), str(folder)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if len(asked) % 4 == 0:
            list(asked.values())[-4].wait(120)
    assert {name: one.communicate(timeout=120)[0].decode("utf-8")[-600:] for name, one in asked.items() if one.wait(120)} == {}


@pytest.mark.parametrize("lang", ("en", "es"))
@pytest.mark.parametrize("name", list(focus.ALL))
def test_the_notes_can_be_read(tmp_path, name, lang):
    """The page that says how each number is read, with all the KPIs that an approach has: the more there are, the more columns, and the letter never goes below 9 points."""
    approach = focus.ALL[name]
    plan = {"project": "All of them", "language": lang, "workspace": "Tests", "source": "file", "load": "notebook", "destination": {"type": "Lakehouse", "existing": None}, "names": {"model": "all_model", "report": "all_report"},
            "tables": {"t": {"from": "t.csv", "key": [], "required": [], "columns": {"day": {"original": "Day", "type": "date"}, "amount": {"original": "Amount", "type": "integer"}}}},
            "gold": {"table": "t_summary", "main": "t", "joins": [], "by": ["day"], "time": "month", "measures": [{"name": about[lang], "sum": "amount"} for about in approach["totals"].values()]},
            "focus": {"id": name, "with": {}, "totals": {one: about[lang] for one, about in approach["totals"].items()}, "kpis": [{"id": one} for one in approach["kpis"]]}}
    there = write(plan, tmp_path / "choir.Report")
    assert not problems(there, model_of(plan))
    notes = [piece["visual"]["objects"]["general"][0]["properties"]["paragraphs"] for file, piece in there["how"][1].items() if file.startswith("note")]
    sizes = [int(run["textStyle"]["fontSize"].removesuffix("pt")) for note in notes for line in note for run in line["textRuns"]]
    assert len(notes) == len(approach["kpis"]) and min(sizes) >= 9
