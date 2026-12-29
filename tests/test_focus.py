"""The approaches: which columns they find, which KPIs come out of them, and what each one is, worked out by hand. No Fabric, no Spark and no Power BI: the engine of Power BI was asked the same things, and what it
answered is what Numbers gives here."""
import copy
import datetime
import json
import pathlib
import re
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills/new-project/scripts"))
import definitions
import focus
import focus_drawing
import focus_page
import focus_plan
import pages
import sources
import style

DAY = datetime.date
SAFETY = {  # the accidents of a place that does not exist: day, place, what happened, days off and hours. Few, so that anybody can work them out by hand
    "en": ("With days off", "Without days off", "Near miss", "Kitchen", "Bar"), "es": ("Accidente con baja", "Accidente sin baja", "Casi accidente", "Cocina", "Barra")}
HEAD = {"en": ("Id", "Date", "Place", "What happened", "Days off", "Hours worked"), "es": ("Id", "Fecha", "Centro", "Qué pasó", "Días de baja", "Horas trabajadas")}


def project(columns, language="en", **gold):
    """A plan with one table: {header: type}."""
    return {"project": "Tried", "language": language, "workspace": "Tests", "source": "file", "load": "notebook", "destination": {"type": "Lakehouse", "existing": None}, "names": {}, "layers": {"bronze": "bronze", "silver": "silver", "gold": "gold"},
            "tables": {"t": {"from": "t.csv", "key": [], "required": [], "columns": {sources.safe_name(header): {"original": header, "type": kind} for header, kind in columns.items()}}},
            "gold": {"table": "t_summary", "main": "t", "joins": [], "by": [], "time": "month", "measures": [], **gold}}


def happened(language="en"):
    lost, light, near, kitchen, bar = SAFETY[language]
    return [(DAY(2025, 1, 7), kitchen, None, None, 800), (DAY(2025, 1, 15), kitchen, lost, 10, None), (DAY(2025, 2, 10), bar, None, None, 200), (DAY(2025, 6, 3), bar, near, None, None), (DAY(2025, 6, 3), bar, None, None, 1000),
                (DAY(2025, 12, 20), kitchen, lost, 5, None), (DAY(2026, 1, 8), kitchen, None, None, 900), (DAY(2026, 2, 3), kitchen, lost, 4, None), (DAY(2026, 2, 20), bar, None, None, 700), (DAY(2026, 2, 20), bar, light, None, None)]


def accidents(language="en"):
    plan = project(dict(zip(HEAD[language], ("integer", "date", "text", "text", "integer", "decimal"))), language)
    rows = [dict(zip(plan["tables"]["t"]["columns"], (number, *one))) for number, one in enumerate(happened(language), 1)]
    able = focus.possible(focus.ALL["safety"], plan, rows=rows)
    focus.add(plan, "safety", able, only=able["kpis"])
    return plan, focus.Numbers(plan, rows, today=DAY(2026, 3, 1)), {kpi["id"]: kpi for kpi in focus.kpis(plan)}


@pytest.mark.parametrize("language, frequency, severity, said", [("en", 125, 2500, "▼ Better than in 2025: 200.0"), ("es", 625, 2.5, "▼ Mejor que en 2025: 1.000,0")])
def test_the_kpis_of_safety_worked_out_by_hand(language, frequency, severity, said):
    """Until February 20, 2026: one accident with 4 days off in 1,600 hours. In the same part of 2025: one, with 10 days off, in 1,000 hours. Each country has its own way of saying it."""
    plan, numbers, kpis = accidents(language)
    assert not focus.wrong(plan)
    assert numbers.value(kpis["frequency"]) == pytest.approx(frequency) and numbers.value(kpis["severity"]) == pytest.approx(severity)
    assert numbers.change(kpis["frequency"]) == said and numbers.better(kpis["frequency"]) == 1
    assert numbers.value(kpis["since"]) == 17  # from February 3 to February 20
    assert numbers.change(kpis["since"]) == {"en": "The last one, on Feb 3, 2026", "es": "El último, el 3 feb 2026"}[language]
    kitchen, bar = SAFETY[language][3:]
    place = focus.column_of(plan, "place")
    assert numbers.value(kpis["since"], {place: bar}) == 410 and numbers.change(kpis["since"], {place: bar}) == {"en": "None in this data", "es": "Ninguno en estos datos"}[language]  # since the day before the first one that there is
    assert numbers.value(kpis["frequency"], {place: bar}) == 0  # nobody got hurt there in those 700 hours: that is a zero, and not a hole
    assert numbers.value(kpis["lost_cases"], {place: kitchen}) == 1 and numbers.value(kpis["length"], {place: kitchen}) == 4
    month = {"en": "month", "es": "mes"}[language]
    assert numbers.value(kpis["lost_cases"], {month: "2025-12"}) == 2  # in a month of before, what the year had until then
    assert numbers.change(kpis["lost_cases"], {month: "2025-12"}) is None  # there is no 2024 to compare it with


def choir(formula, rows, language="en", **more):
    """A KPI that nobody has, over a table with a day, a voice, and how many people and songs there were. Its numbers, and the KPI."""
    plan = project({"Day": "date", "Voice": "text", "People": "integer", "Songs": "integer"}, language, by=["day", "voice"], measures=[{"name": "People", "sum": "people"}, {"name": "Songs", "sum": "songs"}])
    words = {"name": "The one", "unit": "", "asks": "", "beware": ""}
    focus.ALL["choir"] = {"roles": {}, "totals": {}, "kpis": {"one": {"formula": formula, "en": words, "es": words, **more}}}
    plan["focus"] = {"id": "choir", "with": {}, "totals": {"people": "People", "songs": "Songs"}, "kpis": [{"id": "one"}]}
    return focus.Numbers(plan, [dict(zip(("day", "voice", "people", "songs"), row)) for row in rows], today=DAY(2026, 3, 20)), focus.kpis(plan)[0], plan


@pytest.fixture(autouse=True)
def no_choir_left():
    yield
    focus.ALL.pop("choir", None)


SUNG = [(DAY(2026, 2, 10), "High", 10, 2), (DAY(2026, 2, 10), "Low", 5, None), (DAY(2026, 3, 10), "High", 12, 3), (DAY(2026, 3, 18), "Low", 8, 1), (DAY(2026, 3, 25), "High", 20, 4)]


@pytest.mark.parametrize("formula, everybody, high, march, low", [
    ("last(people)", 20, 20, 20, None),  # on the last day, March 25, there were only high voices: the low ones were none, and not the 8 of March 18
    ("mean(people)", 55 / 4, 42 / 4, 40 / 3, 13 / 4),  # shared out among the days that there are, also the ones without that voice
    ("since(songs)", 0, 0, 0, 7),
    ("past(people)", 35, 22, 20, 13),  # today is March 20: what is written for the 25th has not happened yet
    ("people / songs", 5.5, 42 / 9, 5, 13),
    ("people - songs", 45, 33, 32, 12),
    ("1 - songs / people", 1 - 10 / 55, 1 - 9 / 42, 0.8, 1 - 1 / 13),
])
def test_what_a_formula_can_have(formula, everybody, high, march, low):
    numbers, kpi, _ = choir(formula, SUNG)
    found = [numbers.value(kpi, where) for where in ({}, {"voice": "High"}, {"month": "2026-03"}, {"voice": "Low"})]
    assert found == [None if one is None else pytest.approx(one) for one in (everybody, high, march, low)]


def test_with_too_few_it_gives_no_number():
    """The rate of a team of three says who it is."""
    numbers, kpi, plan = choir("songs / people", SUNG, few=["last(people)", 5])
    assert numbers.value(kpi) == pytest.approx(10 / 55) and numbers.value(kpi, {"voice": "Low"}) is None  # on the last day there was nobody with a low voice
    assert focus.needed_by(focus.ALL["choir"]["kpis"]["one"], "en") == ["songs", "people"]
    assert focus.Dax(plan).value(kpi).splitlines()[-1] == "RETURN IF(__2 >= 5, DIVIDE([Songs], [People]))" or "IF(__1 >= 5" in focus.Dax(plan).value(kpi)
    low = {"voice": "Low"}  # and the card says why there is no number, here and in the model
    assert numbers.value(kpi) is not None and numbers.change(kpi) != focus.SAID["en"]["few"] and numbers.value(kpi, low) is None and numbers.change(kpi, low) == "Too little data to give a number"
    assert focus.Dax(plan).change(kpi).count(f'RETURN IF(ISBLANK([{kpi["measure"]}]), "Too little data to give a number", ') == 1


def test_a_month_is_compared_with_the_same_days_of_the_one_before():
    numbers, kpi, _ = choir("people", [(DAY(2026, 2, 1), "High", 10, 1), (DAY(2026, 2, 27), "High", 90, 1), (DAY(2026, 3, 2), "High", 12, 1)], good="up", over=None, few=["people", 0])
    assert numbers.two(kpi) == (DAY(2026, 3, 2), 12, 10)  # and not with the 90 of February 27, which would make any month that begins look bad
    assert numbers.change(kpi) == "▲ Better: Feb 10 → Mar 12"
    late, kpi, _ = choir("people", [(DAY(2026, 2, 9), "High", 10, 1), (DAY(2026, 2, 12), "High", 10, 1), (DAY(2026, 3, 30), "High", 12, 1)], good="up", few=["people", 0])
    assert late.change(kpi) is None  # the data begins on February 9: it is not a whole month, and it is not compared
    end, kpi, _ = choir("people", [(DAY(2026, 2, 1), "High", 10, 1), (DAY(2026, 2, 28), "High", 5, 1), (DAY(2026, 3, 31), "High", 15, 1)], good="down", few=["people", 0])
    assert end.two(kpi)[1:] == (15, 15) and end.better(kpi) == 0 and end.change(kpi) == "= The same: Feb 15 → Mar 15"  # a whole month, with a whole month


def test_a_number_just_in_the_middle_can_be_written_in_two_ways():
    """Power BI adds up the rows in another order: a 12.5 of here can be 12.4999 there. Its sentence has a 12, and nothing is wrong."""
    numbers, kpi, _ = choir("people", [(DAY(2026, 2, 1), "High", 10.5, 1), (DAY(2026, 2, 28), "High", 0, 1), (DAY(2026, 3, 31), "High", 12.5, 1)], good="up", few=["people", 0])
    assert numbers.change(kpi) == "▲ Better: Feb 11 → Mar 13"
    assert numbers.changes(kpi) == {f"▲ Better: Feb {before} → Mar {now}" for before in (10, 11) for now in (12, 13)}
    whole, kpi, _ = choir("people", [(DAY(2026, 2, 1), "High", 10, 1), (DAY(2026, 2, 28), "High", 0, 1), (DAY(2026, 3, 31), "High", 12, 1)], good="up", few=["people", 0])
    assert whole.changes(kpi) == {whole.change(kpi)} == {"▲ Better: Feb 10 → Mar 12"}


def test_what_is_read_the_same_is_the_same():
    """From 33.31% to 33.33% there is no better or worse for whoever sees 33.3% twice. The model compares the two texts too."""
    almost = [(DAY(2026, 2, 1), "High", 10000, 3331), (DAY(2026, 2, 28), "High", 0, 0), (DAY(2026, 3, 31), "High", 10000, 3333)]
    numbers, kpi, plan = choir("songs / people", almost, good="up", percent=True)
    assert numbers.two(kpi)[1:] == (0.3333, 0.3331) and numbers.change(kpi) == "= The same: Feb 33.3% → Mar 33.3%" and numbers.better(kpi) == 0
    dax = focus.Dax(plan)
    assert "__is = __was, " in dax.change(kpi) and "IF(__is = __was, 0, " in dax.better(kpi) and dax.change(kpi).count('FORMAT(__new, "0.0%", "en-US")') == 1


@pytest.mark.parametrize("language, said", [("en", "Data up to Mar 25, 2026"), ("es", "Con datos hasta el 25 mar 2026")])
def test_a_number_that_is_not_compared_says_until_when(language, said):
    """How many are late today says nothing beside how many were late a month ago. Its card has a line too, or its number would be lower than the ones beside it."""
    numbers, kpi, plan = choir("past(people)", SUNG, language)
    assert kpi["compare"] == "none" and numbers.change(kpi) == numbers.change(kpi, {"month": "2026-02"}) == said and numbers.better(kpi) is None
    assert focus.Dax(plan).change(kpi).splitlines()[0] == "VAR __one = CALCULATE(MAX('t_summary'[Day]), REMOVEFILTERS('t_summary'))"


def test_what_part_of_the_past_ones_is_compared_until_yesterday():
    """What part of the orders that were due went out in time. The ones that are due from today on have not had their chance, so this month ends yesterday, and not on the last day of the file."""
    due = [(DAY(2026, 2, 1), "High", 10, 9), (DAY(2026, 2, 25), "High", 10, 1), (DAY(2026, 3, 2), "High", 10, 8), (DAY(2026, 3, 19), "High", 10, 9), (DAY(2026, 3, 20), "High", 50, 0), (DAY(2026, 4, 25), "High", 50, 0)]
    numbers, kpi, plan = choir("past(songs) / past(people)", due, good="up", percent=True, compare="month")
    assert numbers.two(kpi) == (DAY(2026, 3, 19), 0.85, 0.9) and numbers.change(kpi) == "▼ Worse: Feb 90.0% → Mar 85.0%" and numbers.better(kpi) == -1
    assert numbers.value(kpi, {"month": "2026-04"}) is numbers.change(kpi, {"month": "2026-04"}) is None  # nothing of April was due yet
    assert focus.Dax(plan).change(kpi).splitlines()[0].endswith("KEEPFILTERS('t_summary'[Day] < TODAY()))")
    assert choir("past(songs) / past(people)", due)[1]["compare"] == "none"  # nobody has said that it can be compared


def test_a_row_for_each_month_is_compared_too():
    """The first one is of January 31, and nothing is missing before it: that month has only one day. With another day in it, the first weeks of that year are not there."""
    ends = [(DAY(2025, 1, 31), "High", 10, 1), (DAY(2025, 2, 28), "High", 20, 1), (DAY(2025, 3, 31), "High", 90, 1), (DAY(2026, 1, 31), "High", 15, 1), (DAY(2026, 2, 28), "High", 30, 1)]
    numbers, kpi, _ = choir("people", ends, good="up", over="year")
    assert numbers.two(kpi)[1:] == (45, 30) and numbers.change(kpi) == "▲ Better than in 2025: 30"
    numbers, kpi, _ = choir("people", [(DAY(2025, 1, 30), "High", 1, 1), *ends], good="up", over="year")
    assert numbers.change(kpi) is None


def test_a_list_without_any_date():
    """What there is in a place today: a row for each thing. What there was on the last day is all of it, and there is nothing to compare it with. What needs days is still missing."""
    names = {language: {"name": "The one", "unit": "", "asks": "", "beware": ""} for language in ("en", "es")}
    roles = {"date": {"is": "date", "en": {"name": "day", "words": ["day"]}, "es": {"name": "día", "words": ["dia"]}}, "people": {"is": "number", "en": {"name": "people", "words": ["people"]}, "es": {"name": "personas", "words": ["personas"]}}}
    focus.ALL["choir"] = {"private": ["born"], "roles": roles, "totals": {"people": {"en": "People", "es": "Personas", "from": ["people"]}}, "kpis": {"now": {"formula": "last(people)", **names}, "each": {"formula": "mean(people)", **names}, "year": {"formula": "people", "over": "year", **names}}}
    plan = project({"Voice": "text", "People": "integer"}, by=["voice"], measures=[{"name": "People", "sum": "people"}])
    able = focus.possible(focus.ALL["choir"], plan)
    assert able["kpis"] == ["now"] and able["missing"] == {"each": ["date"], "year": ["date"]}
    plan["focus"] = {"id": "choir", "with": {}, "totals": {"people": "People"}, "kpis": [{"id": "now"}]}
    numbers, kpi = focus.Numbers(plan, [{"voice": "High", "people": 7}, {"voice": "Low", "people": 5}]), focus.kpis(plan)[0]
    assert numbers.value(kpi) == 12 and numbers.change(kpi) is None and focus.in_words(plan, kpi) == "People" and focus.Dax(plan).value(kpi) == "[People]"
    plan["tables"]["t"]["columns"]["seen_on"] = {"original": "Seen on", "type": "date"}
    roles["voice"] = {"is": "group", "en": {"name": "voice", "words": ["voice"]}, "es": {"name": "voz", "words": ["voz"]}}
    able = focus.possible(focus.ALL["choir"], plan)  # a date that no word names is the date, if there is no other one
    assert able["found"]["date"] == "seen_on" and able["kpis"] == ["now", "each", "year"]
    rows = [{"voice": one, "people": 5, "seen_on": DAY(2026, 11, day)} for day, one in enumerate(("High", "Middle", "Low", "Very low"), 1)]
    assert focus.possible(focus.ALL["choir"], plan, rows=rows)["missing"] == {"now": [focus.WHOLE]}  # each voice was seen on another day: the last one says nothing of the others
    able = focus.possible(focus.ALL["choir"], plan, {"date": None}, rows)  # unless they say that it is the list of today, and that date is another thing
    assert able["kpis"] == ["now"] and able["missing"] == {"each": ["date"], "year": ["date"]}


@pytest.mark.parametrize("formula, said", [
    ("last(people) / mean(songs)", "People on the last day ÷ (Songs ÷ days with data)"), ("people / (songs / 7)", "People ÷ (Songs ÷ 7)"), ("people / songs * 100", "People ÷ Songs × 100"), ("people - (songs - 2)", "People − (Songs − 2)"),
    ("(people - songs) / (people + songs)", "(People − Songs) ÷ (People + Songs)"), ("1 - songs / people", "1 − Songs ÷ People"), ("mean(people) * 1000 / songs", "People ÷ days with data × 1,000 ÷ Songs")])
def test_a_formula_in_words_gives_the_same_number(formula, said):
    """Whoever does it by hand, from left to right and first what is inside of the brackets, gets what the card says."""
    _, kpi, plan = choir(formula, SUNG)
    assert focus.in_words(plan, kpi) == said


def test_a_total_can_have_fewer_decimals():
    """In 419,097.53 of sales, the cents only make it harder to read. The total is the same: only the way it is written changes."""
    plan = project({"Day": "date", "Sales": "decimal", "Cost": "decimal"}, by=["day"], measures=[{"name": "Sales", "sum": "sales"}, {"name": "Cost", "sum": "cost"}])
    words = {"name": "Sales", "unit": "", "asks": "", "beware": ""}
    focus.ALL["choir"] = {"roles": {}, "totals": {"money": {"en": "Sales", "es": "Ventas", "from": ["sales"], "digits": 0}, "cost": {"en": "Cost", "es": "Coste", "from": ["cost"]}}, "kpis": {"money": {"formula": "money", "en": words, "es": words}}}
    plan["focus"] = {"id": "choir", "with": {}, "totals": {"money": "Sales", "cost": "Cost"}, "kpis": [{"id": "money"}]}
    formats = {one["name"]: definitions.number_format(plan, one) for one in plan["gold"]["measures"]}
    assert formats == {"Sales": "#,0", "Cost": "#,0.00"} and focus.kpis(plan)[0]["format"] == "#,0"


MONEY = [("2026-01-01", "Income", "Sales", 100, 90), ("2026-01-01", "Expense", "Rent", 60, 50), ("2026-02-01", "Income", "Sales", 80, 90), ("2026-02-01", "Expense", "Rent", 40, 50)]


def money(headers, rows):
    """What the approach of finance makes of a file: what it can say, its numbers, {id: KPI}, and the plan."""
    plan = project(headers)
    rows = [dict(zip(plan["tables"]["t"]["columns"], (DAY.fromisoformat(day), *rest))) for day, *rest in rows]
    able = focus.possible(focus.ALL["finance"], plan, rows=rows)
    focus.add(plan, "finance", able, only=able["kpis"])
    assert not focus.wrong(plan)
    return able, focus.Numbers(plan, rows, today=DAY(2026, 12, 1)), {kpi["id"]: kpi for kpi in focus.kpis(plan)}, plan


@pytest.mark.parametrize("sign", (1, -1))
def test_the_expenses_can_come_with_a_minus(sign):
    """Some programs write them with a minus, and others do not. The profit is the same one, and nobody has to know which program is theirs."""
    headers = {"Date": "date", "Type": "text", "Category": "text", "Amount": "integer", "Budget": "integer"}
    able, numbers, kpis, plan = money(headers, [(day, kind, line, *((amount, budget) if kind == "Income" else (sign * amount, sign * budget))) for day, kind, line, amount, budget in MONEY])
    assert (able["totals"]["expense"], able["totals"]["expense_budget"]) == (("amount if type == 'Expense' else 0", "budget if type == 'Expense' else 0") if sign > 0 else ("-(amount if type == 'Expense' else 0)", "-(budget if type == 'Expense' else 0)"))
    assert {name: numbers.value(kpis[name]) for name in ("result", "year_expense", "spend_vs_budget", "result_vs_budget")} == {"result": 80, "year_expense": 100, "spend_vs_budget": 1, "result_vs_budget": 0}
    assert numbers.total(plan["focus"]["totals"]["net"], {}) == 80


def test_the_page_of_a_bank():
    """There is only an amount: below zero, it goes out. If nothing is below zero, nobody knows what goes out, and it is said."""
    headers = {"Date": "date", "Concept": "text", "Amount": "integer"}
    rows = [(day, line, amount if kind == "Income" else -amount) for day, kind, line, amount, _ in MONEY]
    able, numbers, kpis, plan = money(headers, rows)
    assert able["totals"] == {"income": "amount if amount > 0 else 0", "expense": "-amount if amount < 0 else 0", "net": "amount"}
    assert [numbers.value(kpis[name]) for name in ("year_income", "year_expense", "result")] == [180, 100, 80]
    plan = project(headers)
    able = focus.possible(focus.ALL["finance"], plan, rows=[{"date": DAY(2026, 1, 1), "concept": "Sales", "amount": 100}])
    assert not able["kpis"] and able["missing"]["result"] == ["type"]
    with_type = project({**headers, "Type": "text"})
    able = focus.possible(focus.ALL["finance"], with_type, rows=[{"date": DAY(2026, 1, 1), "concept": "Rent", "amount": -60, "type": "Transfer"}, {"date": DAY(2026, 1, 1), "concept": "Sales", "amount": 100, "type": "Card"}])
    assert able["totals"]["net"] == "amount" and "result" in able["kpis"]  # the kind of a payment does not say if it comes in, and the minus does


def test_the_budget_of_the_whole_year():
    """The plan of December is already written, and nothing has happened in it. What was made is compared with the plan of the same months, and the page says until when."""
    headers = {"Date": "date", "Type": "text", "Category": "text", "Amount": "integer", "Budget": "integer"}
    later = [(f"2026-{month:02}-01", kind, line, None, 1000) for month in range(3, 13) for kind, line in (("Income", "Sales"), ("Expense", "Rent"))]
    _, numbers, kpis, plan = money(headers, MONEY + later)
    assert numbers.value(kpis["planned_result"]) == 80 and numbers.value(kpis["result_vs_budget"]) == 0 and numbers.last({}) == DAY(2026, 2, 1)
    dax = focus.Dax(plan)
    happened = "'t_summary'[total_revenue] <> 0 || 't_summary'[total_expenses] <> 0"
    assert dax.last == f"CALCULATE(MAX('t_summary'[Date]), ALLEXCEPT('t_summary', 't_summary'[Date], 't_summary'[Month], 't_summary'[Month and year]), {happened})"
    assert dax.last in dax.value(kpis["planned_result"]) and f"CALCULATE(MAX('t_summary'[Date]), {happened})" in dax.period("Seen")


def test_the_last_day_has_to_have_all_of_the_list():
    """Somebody who counts the shelves each night has all of them on the last day. A list with the day on which each thing was last sold does not: its last day has one, and what there is of it is not what there is."""
    plan = project({"Date": "date", "Product": "text", "Stock": "integer", "Reorder point": "integer"})
    names = [f"Coffee {number}" for number in range(8)]
    counted = [{"date": DAY(2026, 3, day), "product": name, "stock": 10, "reorder_point": 4} for day in (1, 2) for name in names]
    able = focus.possible(focus.ALL["stock"], plan, rows=counted)
    lasts = [name for name in able["kpis"] if "last" in focus.specials_in(focus.formula_of(focus.ALL["stock"]["kpis"][name], "en"))]
    assert lasts and not any(focus.WHOLE in lacks for lacks in able["missing"].values())
    sold = [{**row, "date": DAY(2026, 3, 1 + number)} for number, row in enumerate(counted[:8])]
    able = focus.possible(focus.ALL["stock"], plan, rows=sold)
    assert not set(lasts) & set(able["kpis"]) and all(able["missing"][name] == [focus.WHOLE] for name in lasts)
    assert lasts[0] in focus.possible(focus.ALL["stock"], plan)["kpis"]  # without the rows, nobody can say it


@pytest.mark.parametrize("formula, wrong", [("people /", "is not a calculation"), ("people ** 2", "can only have"), ("sum(people)", "can only have"), ("last(people + songs)", "can only have"), ("money / songs", "can only have"), ("__import__('os')", "can only have"), ("'a'", "can only have")])
def test_what_is_not_a_formula(formula, wrong):
    with pytest.raises(ValueError, match=wrong):
        focus.read(formula, ["people", "songs"])


@pytest.mark.parametrize("name, words", [("FechaBaja (médica)", ["fecha", "baja", "medica"]), ("LOST_TIME", ["lost", "time"]), ("Nº de clics", ["n", "de", "clics"]), ("OrderDate2", ["order", "date", "2"])])
def test_the_words_of_a_name(name, words):
    assert focus.words_of(name) == words


def test_a_name_is_understood_whole():
    """Half a word can say the opposite: without days off is not with days off, and a click is not a clickthrough."""
    for phrase, name, yes in (("click", "Clicks", True), ("click", "Clickthrough rate", False), ("with days off", "Without days off", False), ("con baja", "Accidente sin baja", False), ("con baja", "Accidente con baja", True), ("fecha", "Fecha del pedido", True), ("social", "Razón social", True)):
        assert bool(focus.match(phrase, focus.words_of(name))) == yes, (phrase, name)


def test_a_column_has_only_one_role():
    """The one that its name explains best: the days off are not the day."""
    plan = project({"Fecha": "date", "Días de baja": "integer", "Fecha de alta": "date", "Fecha de baja": "date", "Horas": "decimal"}, "es")
    found = focus.find(focus.ALL["safety"], plan)
    assert found["days_off"] == "dias_de_baja" and found["date"] == "fecha" and found["leave_to"] == "fecha_de_alta" and found["leave_from"] == "fecha_de_baja" and found["hours"] == "horas"
    assert len(set(found.values())) == len(found)
    assert focus.find(focus.ALL["safety"], plan, {"hours": None}).get("hours") is None  # the person says that it is not that


HEADERS = json.loads((pathlib.Path(__file__).parent / "headers.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("area, program", [(area, program) for area, programs in HEADERS.items() for program in programs])
def test_the_files_of_other_programs(area, program):
    """The names of the columns that each program writes, from its own help or from public data, and what each one of them is."""
    about = HEADERS[area][program]
    plan = project(about["columns"], about["lang"])
    columns = sources.all_columns(plan)
    assert {role: columns[column]["original"] for role, column in focus.find(focus.ALL[area], plan).items()} == about["roles"]


def test_a_date_that_no_name_explains():
    """It is the first one that is not another thing: not the deadline, not a birthday, and not the day on which the file was made, which is the same in every row."""
    plan = project({"Born on": "date", "Due date": "date", "Exported": "date", "Moment": "datetime", "Reason": "text"})
    rows = [{"born_on": DAY(1990, 1, day), "due_date": DAY(2026, 5, day), "exported": DAY(2026, 6, 1), "moment": datetime.datetime(2026, 4, day, 9), "reason": "Late"} for day in (1, 2, 3)]
    support = focus.ALL["support"]
    assert "date" not in focus.find(support, plan) and focus.private_in(support, sources.all_columns(plan)) == ["born_on"]
    assert focus.possible(support, plan, rows=rows)["found"]["date"] == "moment"
    assert focus.possible(support, plan)["found"]["date"] == "exported"  # without the rows, nobody knows it
    assert "date" not in focus.possible(support, plan, {"date": None}, rows)["found"]


def test_each_value_keeps_its_kind():
    """A 1 that is a number is compared with a number. What no word explains is asked, and what the person answers wins."""
    roles = {"loss": {"is": "group", "en": {"name": "loss", "words": ["loss"]}, "es": {"name": "baja", "words": ["baja"]}, "values": {"yes": ["yes", "1"], "no": ["no", "0"]}}}
    rows = [{"loss": one} for one in (1, 0, 1, None, 7)]
    known, others = focus.values_of({"roles": roles}, {"loss": "loss"}, rows, columns={"loss": {"type": "integer"}})
    assert known == {"loss": {"yes": [1], "no": [0]}} and others == {"loss": [7]}
    assert focus.filled("1 if loss == 'yes' else 0", {"loss": "loss"}, known) == "1 if loss == 1 else 0"
    known, others = focus.values_of({"roles": roles}, {"loss": "loss"}, [{"loss": str(row["loss"])} for row in rows if row["loss"] is not None], {"loss.yes": ["7"]}, {"loss": {"type": "text"}})
    assert known == {"loss": {"yes": ["1", "7"], "no": ["0"]}} and not others
    assert focus.values_of({"roles": roles}, {"loss": "loss"}, None, {"loss.no": ["2"]}, {"loss": {"type": "integer"}}) == ({"loss": {"yes": [], "no": [2]}}, {})  # the rows are not here: only what they say


def test_what_nobody_understood_is_told():
    plan = project({"Date": "date", "Place": "text", "What happened": "text", "Color of the wall": "text"})
    rows = [{"date": DAY(2026, 1, day), "place": "Bar", "what_happened": what, "color_of_the_wall": "White"} for day, what in enumerate(("With days off", "On the way to work", "Something strange"), 1)]
    able = focus.possible(focus.ALL["safety"], plan, rows=rows)
    assert able["others"] == {"kind": ["Something strange"]} and able["left"] == ["color_of_the_wall"]
    told = focus.possible(focus.ALL["safety"], plan, {"kind.lost": ["Something strange"]}, rows)
    assert not told["others"] and "Something strange" in told["totals"]["lost_time"] and "On the way to work" not in told["totals"]["lost_time"]


@pytest.mark.parametrize("name", list(focus.ALL))
def test_who_somebody_is_never_goes_in(name):
    """Any approach knows the usual ones, and adds its own: here there is one of each. No approach has a role for them either."""
    one = focus.ALL[name]
    columns = {sources.safe_name(header): {"original": header, "type": "text"} for header in ("Full name", "Email address", "Teléfono", "Fecha de nacimiento", "IBAN", "DNI", "Product", "Fecha")}
    assert focus.private_in(one, columns) == ["full_name", "email_address", "telefono", "fecha_de_nacimiento", "iban", "dni"]
    assert not set(one["private"]) & set(focus.PRIVATE)


def test_a_recipe_that_the_columns_do_not_allow_is_left():
    """There are no hours between two dates without their time: the next recipe counts the days."""
    for kind, wanted in (("datetime", "hours("), ("date", "days(")):
        plan = project({"Order date": kind, "Promised date": "date", "Delivered at": kind, "Station": "text"})
        assert wanted in focus.possible(focus.ALL["operations"], plan)["totals"]["wait"]


def test_a_name_that_is_a_column_and_a_total():
    """units is what a column has, and what is added up. With a column, it is the first one. With a calculation, the second one."""
    plan = project({"Date": "date", "Product": "text", "Amount": "decimal", "Pieces of it": "integer", "Tickets": "integer"})
    shop = focus.ALL["shop"]
    assert "units" in shop["roles"] and "units" in shop["totals"]
    assert focus.possible(shop, plan, {"units": "pieces_of_it"})["found"]["units"] == "pieces_of_it"
    able = focus.possible(shop, plan, {"units": "pieces_of_it * 2"})
    assert able["totals"]["units"] == "pieces_of_it * 2" and able["found"].get("units") != "pieces_of_it * 2"


def test_a_scale_that_only_the_person_knows():
    """A 4 is good from 1 to 5, and bad from 0 to 10. The ratings are counted, and they are not judged until the person says from which one they are good."""
    plan = project({"Created": "date", "Reason": "text", "Rating": "integer"})
    rows = lambda most: [{"created": DAY(2026, 1, day), "reason": "Late", "rating": one} for day, one in enumerate((1, 4, most), 1)]
    support = focus.ALL["support"]
    five, ten = (focus.possible(support, plan, rows=rows(most)) for most in (5, 10))
    assert not five["beyond"] and "satisfaction" in five["kpis"] and ten["beyond"] == {"rating": 10} and "satisfaction" in ten["missing"]
    assert "satisfaction" in focus.possible(support, plan, {"good_ratings": "1 if rating >= 8 else 0"}, rows(10))["kpis"]


def test_how_many_different_things_there_are():
    """With one row for each month, the day of the week says nothing. And in a date without its time, all the hours are the same one."""
    shop, found = focus.ALL["shop"], {"date": "day", "product": "product"}
    each = [{"day": datetime.datetime(2026, 3, 1 + number, 9 + number % 4), "product": "ABC"[number % 3]} for number in range(20)]
    assert {name: focus.counted(shop, found, each)[name] for name in ("weekday", "season", "hour", "product")} == {"weekday": 7, "season": 1, "hour": 4, "product": 3}
    monthly = [{"day": DAY(2026, month, 1), "product": "A"} for month in range(1, 9)]
    assert {name: focus.counted(shop, found, monthly)[name] for name in ("weekday", "season", "hour", "product")} == {"weekday": 0, "season": 8, "hour": 1, "product": 1}
    assert focus.counted(shop, found, []) == {} == focus.counted(shop, found, None)


SOLD = [("coffee", 1, 1.5, 0.4), ("coffee", 2, 1.5, 0.4), ("coffee", 4, 1.5, 0.4), ("cake", 1, 3, 1.1), ("cake", 3, 3, 1.1)]


@pytest.mark.parametrize("header, cost, price, reads, sales", [
    ("Cost", lambda units, one: one, lambda units, one: one, "cost * units", "price * units"), ("Cost", lambda units, one: round(units * one, 2), lambda units, one: one, "cost", "price * units"),
    ("Cost", lambda units, one: one, lambda units, one: units * one, "cost * units", "price"), ("Total cost", lambda units, one: one, lambda units, one: one, "total_cost", "price * units")])
def test_a_cost_can_be_of_one_or_of_all(header, cost, price, reads, sales):
    """What one costs stays the same when more are sold, and what all of them cost goes up. A name that already says it wins."""
    plan = project({"Date": "date", "Product": "text", "Units": "integer", "Price": "decimal", header: "decimal"})
    rows = [dict(zip(plan["tables"]["t"]["columns"], (DAY(2026, 1, number), thing, units, price(units, one), cost(units, bought)))) for number, (thing, units, one, bought) in enumerate(SOLD, 1)]
    able = focus.possible(focus.ALL["shop"], plan, rows=rows)
    assert able["totals"]["cost"] == reads and able["totals"]["sales"] == sales and not able["unsure"] and "gross_margin" in able["kpis"]


def test_a_cost_that_nobody_can_tell_is_asked():
    """With one unit in each row the two are the same number, and with a connection the rows are not here. The person says it, and then it is not asked again."""
    plan = project({"Date": "date", "Product": "text", "Units": "integer", "Price": "decimal", "Cost": "decimal"})
    rows = [dict(zip(plan["tables"]["t"]["columns"], (DAY(2026, 1, number), thing, 1, one, bought))) for number, (thing, _, one, bought) in enumerate(SOLD, 1)]
    for there in (rows, None):
        able = focus.possible(focus.ALL["shop"], plan, rows=there)
        assert able["unsure"] == {"cost": ("cost", "unit_cost")} and able["totals"]["cost"] == "cost"
        asked = [one for one in focus_plan.doubts(plan, "shop", able, there) if "'Cost'" in one]
        assert len(asked) == 1 and asked[0].startswith("'Cost': is it what each unit costs us, or what the things that were sold cost us?") and asked[0].endswith('--column "unit_cost=cost"')
        said = focus.possible(focus.ALL["shop"], plan, {"unit_cost": "cost"}, there)
        assert not said["unsure"] and said["totals"]["cost"] == "cost * units"
    plan["tables"]["products"] = {"from": "p.csv", "key": ["product"], "required": [], "columns": {"product": {"original": "Product", "type": "text"}, "cost": plan["tables"]["t"]["columns"].pop("cost")}}
    plan["gold"]["joins"] = [{"table": "products", "main_column": "product", "lookup_column": "product"}]
    able = focus.possible(focus.ALL["shop"], plan)
    assert able["unsure"] == {"cost": ("unit_cost", "cost")}, "in the table of the products, it is the one of each product. But it is asked"


def test_what_is_missing_is_said():
    """Without the hours there are no rates, and the person knows which column would give them."""
    plan = project({"Date": "date", "Place": "text", "What happened": "text", "Days off": "integer"})
    rows = [{"date": DAY(2026, 1, 1), "place": "Bar", "what_happened": "With days off", "days_off": 3}, {"date": DAY(2026, 1, 2), "place": "Bar", "what_happened": "Other", "days_off": None}]
    able = focus.possible(focus.ALL["safety"], plan, rows=rows)
    assert able["missing"]["frequency"] == ["hours"] and "lost_cases" in able["kpis"]
    assert able["values"]["kind"]["lost"] == ["With days off"] and able["values"]["kind"]["scare"] == []


def test_what_the_person_already_had_stays():
    """An approach adds what it needs. The totals of the person, their names and their groups are theirs."""
    plan = project({"Date": "date", "Place": "text", "Boss": "text", "Lost time accidents": "integer", "Hours worked": "decimal"}, by=["date", "boss"], measures=[{"name": "My hours", "sum": "hours_worked"}])
    before = copy.deepcopy(plan["gold"])
    focus.add(plan, "safety", focus.possible(focus.ALL["safety"], plan, rows=[]))
    assert plan["gold"]["measures"][0] == before["measures"][0] and plan["gold"]["by"][:2] == ["date", "boss"] and "place" in plan["gold"]["by"]
    assert plan["focus"]["totals"]["hours"] == "My hours" and [one["name"] for one in plan["gold"]["measures"]].count("Hours worked") == 0
    assert not focus.wrong(plan)
    assert plan["focus"]["added"]["by"] == ["place"] and "My hours" not in plan["focus"]["added"]["measures"]
    assert focus.take_out(plan)["gold"] == before and "focus" not in plan  # and without it, all is as it was
    alone = project({"Date": "date", "Place": "text", "Lost time accidents": "integer", "Hours worked": "decimal"})
    focus.add(alone, "safety", focus.possible(focus.ALL["safety"], alone, rows=[]))
    there = copy.deepcopy(alone["gold"])
    assert there["measures"] and focus.take_out(alone)["gold"] == there and "focus" not in alone  # its totals are the only ones there are: gold cannot be without any


@pytest.mark.parametrize("change, said", [
    (lambda plan: plan["focus"].update(id="cooking"), "focus.id has to be one of these"),
    (lambda plan: plan["gold"]["measures"].pop(0), "gold has no total with that name"),
    (lambda plan: plan["focus"]["kpis"].append({"id": "happiness"}), "is not one of this approach"),
    (lambda plan: plan["focus"]["kpis"].append({"id": "own", "name": "Mine", "formula": "hours_worked / nothing"}), "can only have totals"),
    (lambda plan: plan["focus"]["kpis"].append({"id": "own", "formula": "hours_worked"}), "needs a name"),
    (lambda plan: plan["focus"]["kpis"].append({"id": "own", "name": "hours Worked", "formula": "hours_worked * 2"}), "Two things of the model are called"),
    (lambda plan: plan["focus"]["kpis"][0].update(target="5%"), "has to be a number"),
    (lambda plan: plan["focus"]["with"].update(place="boss"), "which is not in gold.by"),
    (lambda plan: plan["focus"].update(kpis=[]), "at least one KPI"),
])
def test_what_is_wrong_is_said(change, said):
    plan, _, _ = accidents()
    assert not focus.wrong(plan)
    change(plan)
    assert any(said in problem for problem in focus.wrong(plan)), focus.wrong(plan)


def test_a_kpi_of_the_person():
    """With the names that they see, as the plan writes them: 'Hours worked' is hours_worked."""
    plan, numbers, _ = accidents()
    plan["focus"]["kpis"] = [{"id": "own", "name": "Hours for each accident", "formula": "hours_worked / lost_time_cases", "good": "up", "target": 2000}]
    kpi = focus.kpis(plan)[0]
    assert not focus.wrong(plan) and numbers.value(kpi) == pytest.approx(3600 / 3) and focus.in_words(plan, kpi) == "Hours worked ÷ Lost-time cases"


@pytest.mark.parametrize("value, form, en, es", [(2.5, "#,0", "3", "3"), (-0.001, "#,0.0", "0.0", "0,0"), (1234567.891, "#,0.00", "1,234,567.89", "1.234.567,89"), (0.0725, "0.0%", "7.3%", "7,3%"), (1.005, "#,0.00", "1.01", "1,01")])
def test_a_number_is_written_as_the_model_writes_it(value, form, en, es):
    assert (focus.written(value, form, "en"), focus.written(value, form, "es")) == (en, es)


@pytest.mark.parametrize("day, months, whole, before", [(DAY(2026, 3, 31), 1, False, DAY(2026, 2, 28)), (DAY(2026, 2, 28), 1, True, DAY(2026, 1, 31)), (DAY(2024, 2, 29), 12, False, DAY(2023, 2, 28)), (DAY(2026, 1, 15), 1, False, DAY(2025, 12, 15)), (DAY(2026, 12, 31), 12, True, DAY(2025, 12, 31))])
def test_some_months_before(day, months, whole, before):
    assert focus.back(day, months, whole) == before


# ---------------------------------------------------------------- the files of the approaches

ROOM = {"name": 24, "unit": 50, "asks": 110, "beware": 150}  # how many letters of each text there is room for in a card and in the page that says how it is read


def leaves(tree):
    return [tree] if "piece" in tree else [leaf for part in tree.get("either") or [part for _, part in tree.get("across") or tree["down"]] for leaf in leaves(part)]


def widths_of_cards(tree, width):
    """How wide the cards of a page are, in each place where it has them."""
    if "piece" in tree:
        return [(width - pages.GAP * (tree["wide"] - 1)) / tree["wide"]] if tree["piece"] == "cards" else []
    if "either" in tree:
        return [one for part in tree["either"] for one in widths_of_cards(part, width)]
    parts, across = tree.get("across") or tree["down"], "across" in tree
    rest, weights = width - pages.GAP * (len(parts) - 1), sum(weight for weight, _ in parts)
    return [one for weight, part in parts for one in widths_of_cards(part, rest * weight / weights if across else width)]


@pytest.mark.parametrize("name", list(focus.ALL))
def test_the_texts_of_a_card_take_one_line_each(name):
    """What a KPI is goes under its name, and over its number. With two lines there is less room for the number, and it would not be at the same height as the ones beside it."""
    font, narrow = style.make(focus.ALL[name]["style"])["font"], min(widths_of_cards(focus.ALL[name]["page"], pages.PAGE[0] - 2 * pages.EDGE))
    for number, kpi in focus.ALL[name]["kpis"].items():
        for language in ("en", "es"):
            assert focus_page.lines_of(kpi[language]["unit"], narrow, font) == 1, f"{number}: {kpi[language]['unit']}"
            assert style.wide(kpi[language]["name"], 16, font) <= narrow - 20, f"{number}: {kpi[language]['name']}"


def test_there_are_no_other_files():
    folder = pathlib.Path(focus.__file__).parent.parent / "approaches"
    assert {file.stem for file in folder.iterdir()} == set(focus.ALL) <= set(focus.AREAS)


@pytest.mark.parametrize("name", list(focus.ALL))
def test_an_approach_is_whole(name):
    """Each file has all that the guide needs, in the two languages, and nothing that nobody reads."""
    one = focus.ALL[name]
    assert set(one) - {"until", "pick", "each", "per"} == {"style", "own", "en", "es", "private", "roles", "totals", "kpis", "page"} and one["style"] in style.GALLERY and set(one["own"]) <= set(one["roles"]) and set(one.get("until", [])) <= set(one["totals"]) and set(one.get("pick", [])) <= set(one["roles"])
    assert "each" not in one or set(one["each"]) - {"total"} == {"words"} and one["each"].get("total", "none") in {**one["totals"], "none": None}
    for rule in one.get("per", []):
        assert {"one", "all", "by", "of"} <= set(rule) <= {"one", "all", "by", "of", "unless", "ask"} and {rule["one"], rule["all"], rule["by"], rule["of"], *rule.get("unless", [])} <= set(one["roles"])
    for language in ("en", "es"):
        assert set(one[language]) == {"name", "for", "by"} and len(one[language]["name"]) <= 26
        assert focus_plan.approach_called(one[language]["name"]) == name
    for role in one["roles"].values():
        assert role["is"] in ("date", "group", "number", "signed") and all(role[language]["name"] and bool(role[language]["words"]) == (role["is"] != "signed") for language in ("en", "es"))
        assert "most" not in role or role["is"] == "number"
        assert role["is"] != "signed" or {role["of"], *role["unless"]} <= set(one["roles"])
    before = {*one["roles"], "if", "else", "in", "is", "not", "and", "or", "days", "hours", "rows", "unless", "None"}
    for total, about in one["totals"].items():  # each one can be made of the ones before it
        assert set(re.findall(r"[A-Za-z_]+", re.sub(r"'[^']*'", "", " ".join(about["from"])))) <= before, total
        before.add(total)
    called = {"en": [], "es": []}
    for number, kpi in one["kpis"].items():
        assert "part" not in kpi or kpi["percent"]
        assert set(kpi) <= {"formula", "over", "digits", "percent", "part", "good", "sign", "compare", "needs", "few", "en", "es", "source"} and kpi.get("good") in ("up", "down", None)
        assert kpi["source"] and all(url.startswith("https://") for url in kpi["source"]), f"{number}: a KPI is not invented here. Where does it come from?"
        assert number not in one["totals"] or kpi["formula"] == number and "over" not in kpi, f"{number}: a KPI can only be called as a total if it is that total"
        for language in ("en", "es"):
            focus.read(focus.formula_of(kpi, language), set(one["totals"]))
            assert set(kpi[language]) == set(ROOM), number
            assert not [part for part, most in ROOM.items() if len(kpi[language][part]) > most], number
            called[language] += [] if number in one["totals"] else [kpi[language]["name"].lower()]
    for total in one["totals"].values():
        assert set(total) - {"short", "digits", "positive"} == {"en", "es", "from"}
        for language in ("en", "es"):
            assert len(total[language]) <= 24 and len(total.get("short", total)[language]) <= 24
            called[language].append(total[language].lower())
    assert all(len(set(names)) == len(names) for names in called.values()), "two things would have the same name in the model"


@pytest.mark.parametrize("name", list(focus.ALL))
def test_the_page_of_an_approach_only_asks_for_what_it_has(name):
    one = focus.ALL[name]
    numbers, roles = {*one["kpis"], *one["totals"]}, {*one["roles"], "month", "day", "weekday", "season", "hour"}
    for leaf in leaves(one["page"]):
        assert hasattr(focus_page.Report, leaf["piece"]) and hasattr(focus_drawing.Drawing, leaf["piece"])
        assert {number for part in ("all", *focus.NUMBERS, "without") for number in leaf.get(part, [])} <= numbers and {role for part in focus.GROUPS for role in leaf.get(part, [])} <= roles
        assert set(leaf) <= {"piece", "wide", "most", "without", "all", "least", *focus.NUMBERS, *focus.GROUPS, "between", "look", "color", "note", "en", "es"}
        if leaf["piece"] not in ("cards", "giant"):  # each chart asks a question, and the line under it answers
            titles = [text for language in ("en", "es") for text in ([leaf[language]] if isinstance(leaf[language], str) else leaf[language].values())]
            assert all(len(text) <= 60 and text.endswith("?") for text in titles), titles
