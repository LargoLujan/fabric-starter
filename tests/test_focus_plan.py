"""The approaches as a person meets them: which ones fit their data, their KPIs one by one, what goes in the plan, what has to be asked, and that the numbers of the model are the ones of their files.
There is no Fabric, no Spark and no Power BI here."""
import datetime
import json
import re
import sqlite3
import sys

import pytest

import build
import definitions
import focus
import focus_page
import focus_plan
import sources
from fake_fabric import FakeFabric
from test_focus import HEAD, happened, project
from test_steps import state_of, step
from test_sums import BASE, given_to_spark, with_sql

SHOP = """Fecha;Canal;Sesiones;Pedidos;Ventas netas;Correo electrónico
2026-01-05;Buscadores;200;4;120,00;
2026-01-06;Correo;100;5;150,00;a@example.com
2026-02-05;Buscadores;300;6;210,00;
2026-02-06;Correo;150;9;300,50;b@example.com
2026-03-05;Buscadores;250;5;130,00;
2026-03-20;Correo;90;6;180,00;
"""


def run(monkeypatch, *words):
    """A command of the guide, as the person runs it."""
    monkeypatch.setattr(sys, "argv", ["build.py", *map(str, words)])
    build.main()


def shop(tmp_path, text=SHOP):
    (tmp_path / "tienda.csv").write_text(text, encoding="utf-8")
    return tmp_path / "tienda.csv"


def drafted(tmp_path, monkeypatch, *more, name="online", text=SHOP):
    """The plan of that shop, with an approach."""
    run(monkeypatch, "draft", tmp_path / "p", "--again", "--project", "p", "--workspace", "w", "--lang", "es", "--from", shop(tmp_path, text), *(["--focus", name] if name else []), *more)
    return plan_in(tmp_path / "p")


def plan_in(folder):
    return json.loads((folder / "plan.json").read_text(encoding="utf-8"))


def changed(tmp_path, monkeypatch, *more):
    """The same plan, after the command plan with something to change."""
    with pytest.raises(SystemExit) as end:
        run(monkeypatch, "plan", tmp_path / "p", *more)
    assert end.value.code == 0
    return plan_in(tmp_path / "p")


def totals_of(plan):
    return {measure["name"]: measure.get("sum", "count") for measure in plan["gold"]["measures"]}


# ---------------------------------------------------------------- what there is to choose

def test_the_approaches_that_fit_are_said_side_by_side(tmp_path, monkeypatch, capsys):
    run(monkeypatch, "kpis", "--lang", "es", "--from", shop(tmp_path))
    said = capsys.readouterr().out
    [first, *others] = [line for line in said.splitlines() if line.startswith("| **")]
    assert first.startswith("| **Venta por internet** | Dónde se pierde la gente antes de comprar") and "| 5 de 8: Tasa de conversión, Ventas, Ventas por visita, Valor medio del pedido, Pedidos |" in first
    assert "**Carritos abandonados %**: los carritos con algo dentro" in first and "O ninguno: el informe de siempre" in said and "For --focus: online (Venta por internet)" in said
    assert not any("Riesgos" in line or "Alumnado" in line for line in others) and not list(tmp_path.glob("p*"))  # nothing is written


def test_no_approach_is_better_than_a_bad_one(tmp_path, monkeypatch, capsys):
    run(monkeypatch, "kpis", "--lang", "en", "--from", shop(tmp_path, "Planet;Moons\nMars;2\nJupiter;95\nSaturn;146\n"))
    said = capsys.readouterr().out
    assert "No approach fits these columns well." in said and "ASK which one" not in said


def test_the_kpis_of_one_are_said_one_by_one(tmp_path, monkeypatch, capsys):
    run(monkeypatch, "kpis", "--lang", "es", "--focus", "venta por internet", "--from", shop(tmp_path))
    said = capsys.readouterr().out
    assert "| **Tasa de conversión** | De cada 100 visitas, ¿cuántas acaban en pedido? | Pedidos ÷ Visitas |" in said and "| **Ventas** | ¿Cuánto hemos vendido por internet? | ventas_netas |" in said
    assert "- **Visitas** = sesiones" in said and "- **Canal** es de dónde viene la gente" in said and "- **Devoluciones %**: el dinero que se devolvió" in said
    assert "sessions=sesiones" in said and "The columns that nobody took: correo_electronico" in said
    assert "ASK: 'Correo electrónico': it can say who somebody is" in said and "Never propose a number for it" in said


@pytest.mark.parametrize("words, said", [
    ((), "say where the data is"),
    (("--focus", "tractors"), "there is no approach called 'tractors'. They are: shop (In-store sales, Ventas en tienda)"),
    (("--focus", "safety"), "no KPI of Riesgos laborales comes out of these columns. What it needs:"),
    (("--focus", "online", "--column", "visits=sesiones"), "visits=sesiones is not understood. The left part can be date, channel"),
    (("--focus", "online", "--column", "sessions=sessiones"), "'sessiones' in 'sessiones' is not a column with numbers. The columns are: fecha, canal, sesiones"),
    (("--focus", "online", "--column", "sessions=canal"), "'canal' is text in the plan, and sessions has to be a number."),
    (("--focus", "online", "--column", "status.pretty=No"), "status.pretty is not known. status can be: paid, back, lost, or none."),
    (("--focus", "online", "--column", "channel.lost=No"), "channel.lost is not known. What has values: status."),
    (("--focus", "online", "--column", "sessions"), 'write each --column as "name=value".'),
    (("--focus", "online", "--column", "sales=ventas_netas * tasa"), "'tasa'")])
def test_what_kpis_does_not_understand(tmp_path, monkeypatch, words, said):
    place = ["--from", str(shop(tmp_path))] if words else []
    with pytest.raises(SystemExit) as end:
        run(monkeypatch, "kpis", "--lang", "es", *words, *place)
    assert said in str(end.value)


# ---------------------------------------------------------------- in the plan

def test_an_approach_only_brings_what_it_needs(tmp_path, monkeypatch, capsys):
    """Without the totals and the groups that the guide proposes when nobody has said anything. And of the ones that it brings, only the ones that some KPI or some chart uses."""
    plan = drafted(tmp_path, monkeypatch, "--target", "conversion=3%", "Valor medio=30,5", "--kpi", "conversion_rate", "ventas", "valor medio")
    said = capsys.readouterr().out
    assert totals_of(plan) == {"Visitas": "sesiones", "Pedidos": "pedidos", "Ventas": "ventas_netas"} and plan["gold"]["by"][0] == "fecha" and plan["gold"]["time"] == "day"
    assert plan["focus"]["kpis"] == [{"id": "conversion_rate", "target": 0.03}, {"id": "sales"}, {"id": "avg_order_value", "target": 30.5}] and plan["style"] == "turquoise"
    assert "- **Enfoque del informe**: Venta por internet. Sus KPIs: Tasa de conversión, Ventas, Valor medio del pedido." in said and "Estilo: Turquesa" in said
    assert "- **Tasa de conversión** = Pedidos ÷ Visitas. Objetivo: 3,0%" in said and "- **Valor medio del pedido** = Ventas ÷ Pedidos. Objetivo: 30,50" in said
    assert "Una página con los KPIs y sus gráficos, y otra que explica cómo se lee cada número" in said and "The plan is not ready yet: the questions below" in said
    assert "ASK before anything else: 'Correo electrónico': it can say who somebody is" in said


def test_what_the_person_asked_for_stays(tmp_path, monkeypatch):
    plan = drafted(tmp_path, monkeypatch, "--total", "Facturado=ventas_netas * 1.21", "Días=count", "--by", "canal", "--time", "month")
    assert list(totals_of(plan))[:2] == ["Facturado", "Días"] and plan["gold"]["by"] == ["fecha", "canal"] and plan["gold"]["time"] == "month"
    assert "Facturado" not in plan["focus"]["added"]["measures"] and plan["focus"]["added"]["by"] == ["fecha"]


def test_a_gap_is_a_reason_to_lose_a_row_only_in_the_totals_of_the_person(tmp_path, monkeypatch):
    """A day without its sales still has its visits."""
    lines = [SHOP.splitlines()[0], *(f"2026-0{1 + number // 25}-{1 + number % 25:02};Buscadores;{100 + number};{number % 5};{'' if number == 7 else number};" for number in range(60))]
    text = "\n".join(lines)
    assert drafted(tmp_path, monkeypatch, text=text)["tables"]["tienda"]["required"] == []
    assert drafted(tmp_path, monkeypatch, "--total", "Dinero=ventas_netas", text=text)["tables"]["tienda"]["required"] == ["ventas_netas"]


def test_what_was_said_before_is_not_asked_again(tmp_path, monkeypatch, capsys):
    """With a new target, the KPIs, the other targets and what they said of the columns stay. With another approach, nothing of it does: the same word can be another thing there."""
    first = drafted(tmp_path, monkeypatch, "--kpi", "conversion_rate", "sales", "--target", "conversion=3%", "--column", "sales=ventas_netas / 1.21")
    assert first["focus"]["said"] == {"sales": "ventas_netas / 1.21"} and totals_of(first)["Ventas"] == "ventas_netas / 1.21"
    second = changed(tmp_path, monkeypatch, "--target", "Ventas=2000")
    assert second["focus"]["kpis"] == [{"id": "conversion_rate", "target": 0.03}, {"id": "sales", "target": 2000}] and totals_of(second) == totals_of(first) and second["gold"] == first["gold"]
    third = changed(tmp_path, monkeypatch, "--target", "conversion=")
    assert third["focus"]["kpis"] == [{"id": "conversion_rate"}, {"id": "sales", "target": 2000}]
    capsys.readouterr()
    other = changed(tmp_path, monkeypatch, "--focus", "shop")
    assert other["focus"]["id"] == "shop" and "said" not in other["focus"] and totals_of(other)["Ventas"] == "ventas_netas" and "Visitas" not in totals_of(other) and other["style"] == "earth"
    assert "Venta media por día" in capsys.readouterr().out


def test_without_an_approach_the_report_is_the_usual_one(tmp_path, monkeypatch, capsys):
    drafted(tmp_path, monkeypatch, "--total", "Pedidos hechos=pedidos")
    plan = changed(tmp_path, monkeypatch, "--focus", "none")
    assert "focus" not in plan and "style" not in plan and totals_of(plan) == {"Pedidos hechos": "pedidos"}
    drafted(tmp_path, monkeypatch)
    plan = changed(tmp_path, monkeypatch, "--focus", "none")
    assert "focus" not in plan and plan["gold"]["measures"] and plan["gold"]["by"]  # without any total there is no report, so the ones of the approach stay


def test_the_colors_of_the_person_stay(tmp_path, monkeypatch):
    drafted(tmp_path, monkeypatch)
    folder, plan = tmp_path / "p", plan_in(tmp_path / "p")
    definitions.write(folder / "plan.json", plan | {"style": "night"})
    assert changed(tmp_path, monkeypatch, "--focus", "shop")["style"] == "night" and changed(tmp_path, monkeypatch, "--focus", "none")["style"] == "night"
    drafted(tmp_path, monkeypatch)
    plan = plan_in(folder)
    del plan["style"]  # they took them out
    definitions.write(folder / "plan.json", plan)
    assert "style" not in changed(tmp_path, monkeypatch, "--target", "conversion=3%")


@pytest.mark.parametrize("words, said", [
    (("--kpi", "conversion", "beauty"), "there is no KPI called 'beauty' in Venta por internet. They are: conversion_rate"),
    (("--kpi", "cart_abandonment"), "Carritos abandonados % does not come out of this data. It needs: los carritos con algo dentro."),
    (("--kpi", "sales", "--target", "conversion=3%"), "there is a target for Tasa de conversión, and it is not one of the KPIs of the report, which are: sales."),
    (("--target", "beauty=3"), "there is no KPI called 'beauty'"),
    (("--target", "conversion=3"), "conversion is a percentage: write its target with the sign, 3%."),
    (("--target", "sales=3%"), "sales is not a percentage: write its target without the sign."),
    (("--target", "sales=mucho"), "the target of sales has to be a number, such as 65% or 2.5. It is 'mucho'.")])
def test_what_cannot_be_chosen(tmp_path, monkeypatch, words, said):
    with pytest.raises(SystemExit) as end:
        drafted(tmp_path, monkeypatch, *words)
    assert said in str(end.value) and not (tmp_path / "p" / "plan.json").exists()


def test_the_options_of_an_approach_need_one(tmp_path, monkeypatch):
    with pytest.raises(SystemExit, match="say which one with --focus"):
        drafted(tmp_path, monkeypatch, "--target", "sales=3", name=None)
    drafted(tmp_path, monkeypatch, name=None)
    with pytest.raises(SystemExit, match="this plan has none: say which one with --focus"):
        run(monkeypatch, "plan", tmp_path / "p", "--target", "sales=3")


@pytest.mark.parametrize("language, value, number", [("es", "30,5", 30.5), ("es", "30.5", 30.5), ("es", "2.500", 2500), ("es", "2.500,75", 2500.75), ("es", "1.250.000", 1250000), ("es", "-3", -3), ("es", "2500", 2500),
                                                     ("en", "30.5", 30.5), ("en", "2,500", 2500), ("en", "2,500.75", 2500.75), ("en", "2.500", 2.5), ("en", "30,5", 30.5)])
def test_a_target_is_written_as_in_each_country(language, value, number):
    assert focus_plan.targets_of({"language": language}, focus.ALL["online"], [f"sales={value}"]) == {"sales": number}


def test_a_plan_with_an_approach_that_somebody_broke_is_not_ready(tmp_path, monkeypatch, capsys):
    plan = drafted(tmp_path, monkeypatch)
    plan["focus"]["kpis"].append({"id": "own", "name": "Ventas por día", "formula": "Ventas / Lunas"})
    assert not build.print_plan(plan) and "FIX: The KPI 'Ventas por día'" in capsys.readouterr().out
    plan["focus"]["kpis"][-1] = {"id": "own", "name": "Sin comprar", "formula": "Visitas - Pedidos"}  # with the names that they see
    capsys.readouterr()
    assert build.print_plan(plan) and "- **Sin comprar** = Visitas − Pedidos" in capsys.readouterr().out
    plan["gold"]["measures"].append({"name": "Mes inicio", "count": True})  # gold makes one with that name
    assert [problem for problem in build.validate(plan) if "mes_inicio" in problem]


def test_a_kpi_without_room_is_said(tmp_path, monkeypatch, capsys):
    drafted(tmp_path, monkeypatch, "--kpi", "conversion_rate", "sales", "sales_per_visit", "avg_order_value", "orders")
    said = capsys.readouterr().out
    assert "NOTE: the page has no room for Valor medio del pedido." in said and said.count("NOTE: the page has no room") == 1


# ---------------------------------------------------------------- what has to be asked

def asked(headers, rows, name, language="en", **given):
    """The questions about some rows: {header: type}."""
    plan = {"language": language, "source": "file", "tables": {"t": {"from": "t.csv", "key": [], "required": [], "columns": {sources.safe_name(header): {"original": header, "type": kind} for header, kind in headers.items()}}},
            "gold": {"main": "t", "joins": [], "by": [], "measures": []}}
    rows = rows and [dict(zip(plan["tables"]["t"]["columns"], row)) for row in rows]
    return focus_plan.doubts(plan, name, focus.possible(focus.ALL[name], plan, given, rows), rows)


EVENTS = {"Date": "date", "What happened": "text", "Hours worked": "integer"}
DAY = datetime.date


def test_a_value_that_nobody_understood(tmp_path):
    rows = [(DAY(2026, month, 3), kind, None) for month in (1, 2, 3) for kind in ("Lost time", "Near miss", "Blue thing")] + [(DAY(2026, 1, 1), None, 100), (DAY(2026, 2, 1), None, 110)]
    [one] = asked(EVENTS, rows, "safety")
    assert "in 'What happened', what is 'Blue thing'?" in one and '--column "kind.<which one>=value|another value"' in one
    assert not asked(EVENTS, rows, "safety", **{"kind.none": ["Blue thing"]}) and not asked(EVENTS, rows, "safety", **{"kind.scare": ["Blue thing"]})


def test_the_hours_of_a_month_written_in_each_accident(tmp_path):
    """Three accidents in January, each one with the hours of all January beside it: added up, they are three times the ones that there were."""
    rows = [(DAY(2026, month, day), "Lost time", 1000 + month) for month in (1, 2, 3, 4) for day in (3, 8, 20)]
    assert any("'Hours worked' is the same number in all the rows of each month" in one for one in asked(EVENTS, rows, "safety"))
    assert not any("same number" in one for one in asked(EVENTS, [(day, kind, hours + day.day) for day, kind, hours in rows], "safety"))


def test_a_file_with_only_one_day():
    rows = [(DAY(2026, 3, 31), "Lost time", 1000 + number) for number in range(5)]
    assert any("'Date' is the same day in every row" in one for one in asked(EVENTS, rows, "safety"))


def test_two_columns_with_the_same_number():
    """Meta gives the conversions again as their value when nobody has said how much each one is worth."""
    headers = {"Date": "date", "Campaign": "text", "Spend": "decimal", "Conversions": "integer", "Conversion value": "decimal"}
    rows = [(DAY(2026, 1, number), "A", 10.0 + number, number, float(number)) for number in range(1, 9)]
    assert any("'Conversions' and 'Conversion value' have the same number in every row" in one for one in asked(headers, rows, "marketing"))
    assert not any("same number in every row" in one for one in asked(headers, [(*row[:4], row[4] * 30) for row in rows], "marketing"))


def test_two_currencies_in_one_column():
    headers = {"Date": "date", "Order ID": "text", "Currency": "text", "Net sales": "decimal"}
    rows = [(DAY(2026, 1, number), str(number), "EUR" if number % 2 else "USD", 10.0 + number) for number in range(1, 9)]
    assert any("'Currency' has more than one: EUR, USD" in one for one in asked(headers, rows, "shop"))
    assert not any("Currency" in one for one in asked(headers, [(day, number, "EUR", sales) for day, number, _, sales in rows], "shop"))


CASES = {"Case number": "integer", "Date": "date", "Channel": "text", "Status": "text"}


def test_the_same_case_in_several_rows():
    """One row for each message: 20 rows are only 5 cases. The number of the customer can be there many times, and it says nothing."""
    rows = [(case, DAY(2026, 1, case), "Email", "Open") for case in range(1, 6) for _ in range(4)]
    [one] = [one for one in asked(CASES, rows, "support") if "What is each row?" in one]
    assert "'Case number' has 5 different ones in 20 rows, and each row counts as one in Open cases" in one and "put 'case_number' in the key of its table in plan.json" in one
    assert not any("What is each row?" in one for one in asked(CASES, [(number, *row[1:]) for number, row in enumerate(rows)], "support"))
    assert not any("What is each row?" in one for one in asked({**dict(list(CASES.items())[1:]), "Customer number": "integer"}, [(*row[1:], row[0]) for row in rows], "support"))


def test_two_cases_that_look_the_same(tmp_path, monkeypatch, capsys):
    """Without a number for each case, two of the same day, channel and reason are the same row, and one of them would be lost."""
    file = tmp_path / "cases.csv"
    file.write_text("Date,Channel,Reason,Solved\n" + "2026-01-05,Phone,Order,Yes\n" * 5 + "2026-01-05,Email,Order,No\n" * 3 + "2026-01-06,Phone,Invoice,Yes\n", encoding="utf-8")
    run(monkeypatch, "kpis", "--lang", "en", "--focus", "support", "--from", file)
    assert "ASK: 6 rows are exactly the same as another one" in capsys.readouterr().out
    file.write_text("Case,Date,Channel,Reason,Solved\n" + "".join(f"{number},2026-01-05,Phone,Order,Yes\n" for number in range(9)), encoding="utf-8")
    run(monkeypatch, "kpis", "--lang", "en", "--focus", "support", "--from", file)
    assert "exactly the same" not in capsys.readouterr().out


def test_if_each_row_is_a_ticket():
    """It cannot be seen in the data, and three KPIs wait for the answer."""
    headers = {"Date": "date", "Product": "text", "Units": "integer", "Net sales": "decimal"}
    rows = [(DAY(2026, 1, number), "Coffee", 2, 10.0 + number) for number in range(1, 9)]
    [one] = [one for one in asked(headers, rows, "shop") if "does each row count as one in Transactions?" in one]
    assert '--column "tickets=count" brings Transactions, Average ticket, Units per transaction' in one
    assert not any("does each row" in one for one in asked(headers, rows, "shop", tickets=True))
    assert not any("does each row" in one for one in asked({**headers, "Receipt": "text"}, [(*row, f"R{number // 3}") for number, row in enumerate(rows)], "shop"))  # several rows have the same receipt: the answer is no


def test_a_number_and_a_date_that_nobody_took():
    headers = {"Date": "date", "Channel": "text", "Quantity": "integer", "Answer date": "date"}
    rows = [(DAY(2026, 1, number), "Email", 30 + number, DAY(2026, 1, number + 3)) for number in range(1, 9)]
    [one] = [one for one in asked(headers, rows, "support") if "no KPI uses" in one]
    assert "'Quantity'" in one and "'Answer date'" in one and '--column "came_in=<that one>"' in one


def test_a_file_without_a_day():
    """The month in words is a text, and without a date there is nothing by months: it is said, and how to write it."""
    headers, rows = {"Month": "text", "Campaign": "text", "Spend": "decimal", "Leads": "integer"}, [(month, "A", 100.0 + len(month), 20) for month in ("Jan-26", "Feb-26", "March-26")]
    assert any("no column was understood as the day" in one and "2026-01" in one for one in asked(headers, rows, "marketing"))
    assert not any("as the day" in one for one in asked(headers, rows, "marketing", date=None))  # there is none, and they have already said it


def test_the_total_and_its_parts_in_the_same_file():
    """Some programs give each campaign and, below, its ad sets: everything is there twice."""
    headers = {"Date": "date", "Campaign": "text", "Ad set": "text", "Spend": "decimal", "Conversions": "integer"}
    rows = [(DAY(2026, 1, day), campaign, part, spend, 3) for day in range(1, 6) for campaign, some in (("A", ((None, 100.0), ("a1", 60.0), ("a2", 40.0))), ("B", ((None, 50.0), ("b1", 50.0)))) for part, spend in some]
    assert any("the rows without 'Ad set' add up to the same as the ones with it, for each 'Campaign'" in one for one in asked(headers, rows, "marketing"))
    assert not any("counts twice" in one for one in asked(headers, [row for row in rows if row[2]] + [(DAY(2026, 1, 9), "A", None, 7.0, 1)], "marketing"))


def test_a_part_that_is_more_than_everything(tmp_path, monkeypatch, capsys):
    """12.001 impressions, read as twelve: seven clicks for each one cannot be."""
    file = tmp_path / "ads.csv"
    file.write_text("Day,Campaign,Impressions,Clicks,Cost\n" + "".join(f"2026-01-{day:02},A,{day + 1}.5,{80 + day},10.5\n" for day in range(1, 9)), encoding="utf-8")
    run(monkeypatch, "kpis", "--lang", "en", "--focus", "marketing", "--from", file)
    said = capsys.readouterr().out
    assert re.search(r"ASK: Click-through rate comes out as [\d,.]+%, and it cannot be more than 100%.*'Clicks', 'Impressions'", said)


def test_what_cannot_be_seen_from_here():
    """Behind a connection the rows are not on this computer: which values a column has, and if each day brings the whole list, has to be asked."""
    [kinds] = asked(EVENTS, None, "safety")
    assert "which values does 'What happened' have?" in kinds
    stock = asked({"Date": "date", "Product": "text", "Units in stock": "integer", "Minimum": "integer"}, None, "stock")
    assert any("does each day of the data bring the whole list" in one for one in stock)


# ---------------------------------------------------------------- the columns that gold makes from the date

@pytest.mark.parametrize("language", ["en", "es"])
def test_the_columns_of_the_date_are_what_the_formulas_think(language):
    """The SQL of gold and what is worked out here have to be the same thing: the name of a day, of a month, and the hour."""
    kinds = {"day": {"type": "datetime"}}
    for name, size, work in (("trunc", 2, lambda day, part: day[:8] + "01"), ("weekday", 1, lambda day: DAY.fromisoformat(day[:10]).weekday()), ("month", 1, lambda day: int(day[5:7])), ("hour", 1, lambda day: int(day[11:13])),
                             ("array", -1, lambda *some: json.dumps(some)), ("element_at", 2, lambda some, place: json.loads(some)[place - 1])):
        BASE.create_function(name, size, work)
    plan = project({"Day": "datetime"}, language, by=["day"]) | {"focus": {"id": "shop", "with": {"weekday": True, "season": True, "hour": True}, "totals": {}, "kpis": []}}
    numbers = focus.Numbers(plan, [], today=DAY(2026, 12, 31))
    for moment in (datetime.datetime(2026, 1, 5, 0, 30), datetime.datetime(2026, 12, 31, 23, 59), datetime.datetime(2028, 2, 29, 12, 0)):
        for name, (_, kind, sql, _) in focus.time_columns(plan).items():
            here = numbers.time(name, moment, moment.date())
            assert with_sql(sql, {"day": moment}, kinds) == (str(here) if kind == "date" else here), (name, moment)


# ---------------------------------------------------------------- a whole project

class Accidents:
    """A project with the approach of safety, with its plan written and nothing in Fabric yet. Its Fabric adds up what the gold notebook that was uploaded says, and its model gives, for each KPI, what this computer
    works out. So it is seen what the guide does with the answers, and not if the formulas are right: that is in test_focus.py."""

    def __init__(self, tmp_path, monkeypatch, language="es"):
        self.folder, self.file, self.monkeypatch, self.wrong = tmp_path / "p", tmp_path / "accidentes.csv", monkeypatch, {}
        self.file.write_text("\n".join([";".join(HEAD[language]), *(";".join("" if value is None else str(value) for value in (number, *row)) for number, row in enumerate(happened(language), 1))]), encoding="utf-8")
        run(monkeypatch, "draft", self.folder, "--project", "p", "--workspace", "w", "--lang", language, "--from", self.file, "--focus", "safety", "--target", "frequency=500")
        self.table = "accidentes"
        monkeypatch.setattr(build.shutil, "which", lambda name: name)
        self.there = FakeFabric(monkeypatch)
        self.there.leaves = {"bronze": lambda: {self.table: {"rows": len(self.rows())}}, "gold": self.gold, "silver": lambda: {self.table: {
            "rows_read": len(self.rows()), "rows_saved": len(self.rows()), "repeated_removed": 0, "empty_removed": 0, "of_them_same_key_but_different": 0, "values_not_readable": {}}}}
        self.there.model = self.answer

    @property
    def plan(self):
        return plan_in(self.folder)

    def rows(self):
        found = sources.clean(str(self.file), self.plan["tables"][self.table])
        self.there.rows[f"bronze/{self.table}"] = len(found)
        return found

    def gold(self):
        if "p_3_gold.Notebook" not in self.there.items:
            return {}
        rows, columns = self.rows(), self.plan["tables"][self.table]["columns"]
        found = {name: sum(with_sql(sql, row, columns) or 0 for row in rows) for name, sql in given_to_spark(self.there.items["p_3_gold.Notebook"]["text"], "checks['totals_in_silver'] = ").items()}
        return {"rows_read": len(rows), "rows_saved": len(rows), "without_match": {}, "rows_added_by_the_joins": 0, "totals_in_gold": found, "totals_in_silver": found}

    def answer(self, query):
        plan = self.plan
        numbers, totals, kpis = focus.Numbers(plan, self.rows(), today=datetime.datetime.now(datetime.timezone.utc).date()), sources.totals(plan), focus.kpis(plan)
        known = totals | {kpi["measure"]: numbers.value(kpi) for kpi in kpis} | {focus_page.helper(plan, kpi, "change"): numbers.change(kpi) for kpi in kpis} | self.wrong
        return {f"[{key}]": known[name] for key, name in re.findall(r'"(\w+)", \[([^\]]+)\]', query) if known[name] is not None} | {"[days]": 14}

    def step(self, name, *more):
        step(self.folder, name, *more, monkeypatch=self.monkeypatch)


def test_a_project_with_an_approach_from_the_plan_to_the_report(tmp_path, monkeypatch, capsys):
    project = Accidents(tmp_path, monkeypatch)
    said = capsys.readouterr().out
    assert "The plan is ready." in said and "FIX" not in said and "ASK" not in said
    for name in build.STEPS:
        project.step(name)
        said = capsys.readouterr().out
        assert "NO, something is wrong" not in said, said
        if name == "model":
            assert "LO QUE DICE CADA KPI" in said and "| Índice de frecuencia | 625,0 | ▼ Mejor que en 2025: 1.000,0 |" in said and "4 of 4 are the same" in said and "Match: yes" in said
        if name == "report":
            assert "a report with Índice de frecuencia, Índice de gravedad, Días sin accidentes, Casi accidentes del año, and a page that says how each number is read" in said and "room for four totals" not in said
    pages = [path for path in project.there.items["p_report.Report"]["sent"] if path.endswith("page.json")]
    assert len(pages) == 2


def test_a_kpi_that_the_model_works_out_in_another_way_is_seen(tmp_path, monkeypatch, capsys):
    project = Accidents(tmp_path, monkeypatch)
    project.wrong = {"Índice de gravedad": 7.0, "Días sin accidentes, comparado": "Otra cosa"}
    for name in ("bronze", "silver", "gold", "model"):
        project.step(name)
    assert "2 of 4 are the same, and so is what they are compared with. Match: NO, something is wrong: Índice de gravedad, Días sin accidentes" in capsys.readouterr().out
    monkeypatch.setattr(focus.Numbers, "changes", lambda self, kpi: {self.change(kpi), "Otra cosa"})  # one of the ways in which Power BI can write it
    project.step("model", "--replace")
    assert "3 of 4 are the same, and so is what they are compared with. Match: NO, something is wrong: Índice de gravedad\n" in capsys.readouterr().out


def test_only_what_changes_is_made_again(tmp_path, monkeypatch, capsys):
    """A new target is only in the report. Another meaning for a word is in the three."""
    project = Accidents(tmp_path, monkeypatch)
    for name in build.STEPS:
        project.step(name)
    capsys.readouterr()
    assert not build.Project(project.folder).out_of_date()
    changed(tmp_path, monkeypatch, "--target", "frequency=400")
    assert "these steps go again: report. The names, the places and the links stay the same" in capsys.readouterr().out
    assert build.Project(project.folder).out_of_date() == ["report"]
    changed(tmp_path, monkeypatch, "--column", "kind.scare=Casi accidente|Accidente sin baja")
    assert build.Project(project.folder).out_of_date() == ["gold", "model", "report"]
    capsys.readouterr()
    for name in ("gold", "model", "report"):
        project.step(name)
    assert "NO, something is wrong" not in capsys.readouterr().out and not build.Project(project.folder).out_of_date()


def test_expenses_with_a_minus_are_seen_when_gold_has_them(tmp_path, monkeypatch, capsys):
    """With the files here it was seen before the plan. Behind a connection, only gold says it."""
    plan = {"focus": {"id": "finance", "totals": {"expense": "Gastos"}}, "gold": {"measures": [{"name": "Gastos", "sum": "importe"}]}}
    project = type("Project", (), {"plan": plan, "state": {"totals": {"Gastos": -500.0}}, "folder": "p"})
    focus_plan.seen_in_gold(project)
    assert "ASK: Gastos is below zero." in (said := capsys.readouterr().out) and '--column "expense=-(importe)"' in said
    project.state["totals"]["Gastos"] = 500.0
    focus_plan.seen_in_gold(project)
    assert not capsys.readouterr().out
