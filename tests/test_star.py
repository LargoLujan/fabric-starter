"""The model in a star, without Fabric: its names, its tables, what prevents it, its notebook, its model with the usual roles, and the numbers that each new total has to say."""
import copy
import datetime
import json
import pathlib
import re
import shutil
import subprocess
import sys
import types
import uuid

import pytest

import tiny_spark

import build
import definitions
import fabric
import incremental
import pages
import remove
import sources
import star
from conftest import begin
from fake_fabric import FakeFabric
from test_incremental import DAY_2, DESTINATIONS, compiles, example
from test_saves import say  # noqa: F401  what the guide of the versions says: a fixture
from test_sources import chain, draft
from test_steps import built, deletes, every_cut, every_end, new_project, state_of, step

COMPARED = {"previous": "{}, mes anterior", "change": "{}, cambio", "year": "{}, en el año", "average": "{}, media de 7 días", "share": "{}, parte del total", "rank": "{}, puesto"}
CONTRACT = {  # what whoever writes the report of several pages counts on, for the coffee shop in Spanish
    "fact": "Ventas", "date": {"table": "Calendario", "column": "Fecha"}, "month": {"table": "Calendario", "column": "Año y mes"}, "year": {"table": "Calendario", "column": "Año"},
    "groups": [{"table": "Productos", "column": "Producto", "from": "producto"}, {"table": "Productos", "column": "Categoría", "from": "categoria"}],
    "measures": [{"name": name, "table": "Ventas", "format": number, **{one: text.format(name) for one, text in COMPARED.items()}} for name, number in (("Ventas", "#,0.00"), ("Unidades", "#,0"), ("Líneas de venta", "#,0"))],
    "choice": None, "period": None}


def order(folder, name, *more, monkeypatch):
    """The command of this guide, as the person runs it."""
    begin(monkeypatch, fabric.PATIENCE)
    monkeypatch.setattr(sys, "argv", ["star.py", name, str(folder), *more])
    star.main()


def do(folder, name, *more, monkeypatch):
    """The same. True if it ends well, and False if it ends saying that something has to be corrected."""
    try:
        order(folder, name, *more, monkeypatch=monkeypatch)
    except SystemExit as error:
        if isinstance(error.code, str):
            raise
        return not error.code
    return True


def the_plan(tmp_path, monkeypatch, **more):
    """The plan of the coffee shop, without anything of the other guides."""
    plan = example(tmp_path, monkeypatch, **more)
    del plan["incremental"]
    return plan


def clinic(tmp_path, monkeypatch, *by, totals=("Cobrado=importe * 1.1", "Visitas=count")):
    """Another example, with what the coffee shop does not have: two tables joined to the main one, something to look by that is in the main one, the same name in two tables, spaces, accents and a quote."""
    texts = {"visitas del día": "Id;Fecha;Id médico;Id sala;Tipo d'urgencia;Nombre;Importe\n1;30/12/2025;7;A1;Leve;Ada;10\n2;31/12/2025;7;a1;Grave;Bo;20,5\n3;02/01/2026;8;A1;Leve;Ada;5\n4;02/01/2026;;B2;;Cy;1\n5;03/01/2026;9;B2;Leve;Bo;2\n",
             "médicos": "Id médico;Nombre;Especialidad\n7;Eva;Huesos\n8;Iris;Piel\n", "salas": "Id sala;Planta\nA1;Baja\na1;Primera\nB2;Baja\n"}
    for name, text in texts.items():
        (tmp_path / f"{name}.csv").write_text(text, encoding="utf-8")
    return draft(tmp_path, monkeypatch, [str(tmp_path / f"{name}.csv") for name in texts], "--lang", "es", "--by", *(by or ("fecha", "nombre_medico", "especialidad", "planta", "tipo_d_urgencia")), "--total", *totals)


def cleaned(plan, *more):
    """The rows of silver, worked out here. more: other files of the main table, that arrived later."""
    main = plan["gold"]["main"]
    return {name: sources.clean([spec["from"], *more] if name == main else spec["from"], spec) for name, spec in plan["tables"].items()}


def made(plan, rows, state=None):
    """The notebook of the star, run here with these rows of silver."""
    kinds = {name: {column: tiny_spark.KINDS[about["type"]] for column, about in spec["columns"].items()} for name, spec in plan["tables"].items()}
    notebook = compiles(star.notebook(plan, state or {"destination": DESTINATIONS["lakehouse"]}))
    return tiny_spark.run(notebook, {f"{plan['layers']['silver']}/{name}": (kinds[name], found) for name, found in rows.items()})


def in_gold(spark, name):
    return next(table for path, table in spark.tables.items() if path.endswith(f"/Tables/gold/{name}")).rows


def month_back(days):
    """The days that DATEADD gives, one month before these. Each one goes to the same day, or to the last one if that month is shorter. And with the two last days of a month, all of the month before."""
    found = set()
    for day in days:
        last = day.replace(day=1) - datetime.timedelta(days=1)
        found.add(last.replace(day=min(day.day, last.day)))
        if (day + datetime.timedelta(days=1)).day == 1 and day - datetime.timedelta(days=1) in days:
            found |= {last.replace(day=number) for number in range(day.day - 1, last.day + 1)}
    return found


class Models:
    """What the two models answer. The usual one, from the rows of silver, joined and added up here. The star, from the tables that its own notebook made, following its relationships.
    Each new total is worked out as DAX does it, day by day, and not as star.py does: if not, that one would only be compared with itself. wrong: a total for which the star says something else."""

    def __init__(self, plan, rows, spark):
        self.plan, self.rows, self.wrong, self.asked, self.refused = plan, rows, None, [], lambda role, query: None
        shape, self.names = star.tables(plan), star.fields(plan)
        fact, days = shape["fact"], shape["calendar"]
        self.columns = {measure["name"]: definitions.measure_column(plan, measure) for measure in plan["gold"]["measures"]}
        self.new = {measure[one]: (measure["name"], one) for measure in self.names["measures"] for one in COMPARED if measure[one]} | {name: (name, "now") for name in self.columns}
        self.always, self.star, self.fact = [self.joined(row) for row in rows[plan["gold"]["main"]]], [], fact
        around = []
        for table, own, key in [(dim, dim["key"], dim["key"]) for dim in shape["dims"]] + [(days, fact["day"], days["columns"][0]["column"])]:
            there = {row[key]: {(table["name"], column["name"]): row[column["column"]] for column in table["columns"]} for row in in_gold(spark, table["table"])}
            assert len(there) == len(in_gold(spark, table["table"])) and None not in there, f"{table['table']} has a repeated or an empty key: a relationship would fail"
            around.append((own, there))
        self.calendar = around[-1][1]
        for row in in_gold(spark, fact["table"]):
            found = {column["column"] if column["hidden"] else (fact["name"], column["name"]): row[column["column"]] for column in fact["columns"]}
            for own, there in around:
                assert row[own] is None and own == fact["day"] or row[own] in there, f"{row[own]} is not in the table that {own} goes to"
                found |= there.get(row[own], {})
            self.star.append(found)
        self.open_days = {row[fact["day"]] for row in self.star if row[fact["day"]]}

    def joined(self, row):
        """A row of the main table, as the usual model has it: with what the other tables say of it, and its totals."""
        plan, found = self.plan, dict(row)
        when = tiny_spark.day_of(row[star.main_date(plan)])
        for join in plan["gold"]["joins"]:
            there = lambda one: "_valid_from" not in one or one["_valid_from"] <= when and (one["_valid_to"] is None or when < one["_valid_to"])  # with history, the version of that day
            other = next((one for one in self.rows[join["table"]] if found[join["main_column"]] is not None and one[join["lookup_column"]] == found[join["main_column"]] and there(one)), {})
            found = {name: other.get(name) for name in plan["tables"][join["table"]]["columns"] if name != join["lookup_column"]} | found
        columns = sources.all_columns(plan)
        totals = {definitions.measure_column(plan, measure): sources.value_of(sources.parse(measure["sum"], columns), found) if "sum" in measure else 1 for measure in plan["gold"]["measures"]}
        day = next(name for name in plan["gold"]["by"] if columns[name]["type"] == "date")
        groups = {definitions.label(plan, name): (definitions.TEXTS[plan["language"]]["none"] if found[name] is None and columns[name]["type"] == "text" else found[name]) for name in plan["gold"]["by"]}
        return groups | totals | {definitions.label(plan, day): found[day] and f"{found[day]:%Y-%m-%d}T00:00:00"}

    def add(self, name, rows):
        found = [value for row in rows if (value := row[self.columns[name]]) is not None]
        return sum(found) if found else None

    def said(self, name, one, group=None, member=None):
        """What the star says of a total, for one value of a column, or for everything."""
        if name == self.wrong:
            return 7
        name, one = self.new[name] if one is None else (name, one)
        in_time, open_days = group and group[0] == self.names["date"]["table"], self.open_days
        first, last = min(open_days), max(open_days)
        days = {day for day, about in self.calendar.items() if not in_time or about[group] == member}
        inside = [row for row in self.star if group is None or row.get(group) == member]
        now, of = self.add(name, inside), lambda days: self.add(name, [row for row in self.star if row[self.fact["day"]] in days])
        if in_time and member is None and one not in ("now", "share"):  # what has no date is in no month
            return None
        if one in ("previous", "change"):
            known = {day for day in days if day <= last}
            there = {day for day in month_back(known) if day in self.calendar}
            before = of(there) if there and group == (self.names["month"]["table"], self.names["month"]["column"]) and (first - min(there)).days <= 6 else None
            return before if one == "previous" else None if None in (now, before) or not before else (now - before) / abs(before)
        if one == "year":
            return of({day for day in self.calendar if day.year == max(days).year and day <= max(days)}) if min(days) <= last else None
        if one == "average":
            week = {min(max(days), last) - datetime.timedelta(days=back) for back in range(7)}
            return of(week) / len(week & open_days) if now is not None and of(week) is not None else None
        if one == "share":
            return None if now is None else now / self.add(name, self.star)
        if one == "rank":
            return 1 + len({total for other in {row[group] for row in self.star} if (total := self.add(name, [row for row in self.star if row[group] == other])) is not None and total > now}) if group and not in_time else None
        return now

    def answer(self, star_asked, query):
        """The rows of a question: a total for everything, or some of them for each value of a column."""
        self.asked.append((star_asked, query))
        query, condition = re.sub(r"CALCULATE\((\[[^\]]+\]|COUNTROWS\('[^']+'\)), KEEPFILTERS\((.+?)\)\)(?=[,)])", r"\1", query), re.search(r", KEEPFILTERS\((.+?)\)\)(?=[,)])", query)
        seen = [row for row in self.always if self.lets(condition[1], row)] if condition else self.always  # what a role would see there
        wanted = [(alias, name, None) for alias, name in re.findall(r'"(\w+)", \[([^\]]+)\]', query)]
        items = {"Mes anterior": "previous", "Cambio": "change", "Previous month": "previous", "Change": "change"}
        wanted += [(alias, name, items[item]) for alias, name, item in re.findall(r"\"(\w+)\", CALCULATE\(\[([^\]]+)\], '[^']+'\[[^\]]+\] = \"([^\"]+)\"\)", query)]
        if query.startswith("EVALUATE ROW("):
            found = [{f"[{alias}]": self.said(name, one) if star_asked else self.add(name, seen) for alias, name, one in wanted}]
        else:
            table, column = (part.replace("''", "'") for part in re.match(r"EVALUATE SUMMARIZECOLUMNS\('((?:[^']|'')+)'\[([^\]]+)\]", query).groups())
            if star_asked:
                members = {about[table, column] for about in self.calendar.values()} | {None} if table == self.names["date"]["table"] else {row[table, column] for row in self.star}
                found = [{f"{table}[{column}]": member} | {f"[{alias}]": self.said(name, one, (table, column), member) for alias, name, one in wanted} for member in members]
            else:
                found = []
                for member in {row[column] for row in seen}:
                    inside = [row for row in seen if row[column] == member]
                    found.append({f"{table}[{column}]": member} | ({"[rows]": len(inside)} if '"rows", COUNTROWS(' in query else {}) | {f"[{alias}]": self.add(name, inside) for alias, name, _ in wanted})
            found = [row for row in found if any(value is not None for name, value in row.items() if name.startswith("["))]  # one with nothing in it does not come
        return [{name: value for name, value in row.items() if value is not None} for row in found]  # and what is empty neither

    @staticmethod
    def lets(condition, row):
        """If a condition of DAX about one column, such as 'ventas_resumen'[Categoría] = "Comida", lets a row be seen."""
        [column], values = re.findall(r"'[^']+'\[([^\]]+)\]", condition), re.findall(r'"([^"]*)"', condition)
        value = row[column] if column in row else row[next(name for name in row if name.startswith("Fecha") or name.startswith("Date"))][:7]  # the month of the usual model
        return value in values

    def as_somebody(self, role):
        """The star, for somebody of one of its roles: only its rows. The days with data are the ones of everything, but for whoever only sees some days."""
        where, other = star.places(self.plan), copy.copy(self)
        if role["column"]:
            place = where[role["column"]][:2]
            other.star = [row for row in self.star if row.get(place) in role["values"]]
            if place[0] == self.names["date"]["table"]:
                other.calendar = {day: about for day, about in self.calendar.items() if about[place] in role["values"]}
                other.open_days = self.open_days & set(other.calendar)
        return other

    def seen_by(self, role, query):
        """The rows that the star gives to somebody of a role or, with None, to whoever has none."""
        return (self.as_somebody(role) if role else self).answer(True, query)

    def evaluate_dax(self, dataset, query, workspace=None, role=None):
        """What Fabric answers in a notebook to somebody of a role: rows, with each number as a text, which is how that library sends them. With what it cannot see, the error that Microsoft writes."""
        if says := self.refused(role, query):
            raise RuntimeError(says)
        one = next((one for one in self.plan["rules"]["roles"] if one["name"] == role), None)
        assert one or role is None, role
        if found := re.fullmatch(r"""EVALUATE ROW\("hidden", (?:COUNTROWS\(DISTINCT\('[^']+')?\[([^\]]+)\]\)* \+ 0\)""", query):
            if role and found[1] in self.hides(one):
                raise ValueError(f"The value for '{found[1]}' cannot be determined. Either the column doesn't exist, or there is no current row for this column. somebody@example.com")
            rows = [["1"]]
        else:
            aliases = re.findall(r'"(\w+)", ', query)
            as_text = lambda value: str(value) if isinstance(value, (int, float)) else value
            rows = [[as_text(next((value for name, value in row.items() if not name.startswith("[")), None)), *(as_text(row.get(f"[{alias}]")) for alias in aliases)] for row in self.seen_by(one, query)]
        return types.SimpleNamespace(values=types.SimpleNamespace(tolist=lambda: rows))

    def hides(self, role):
        """What a role cannot see, with its name in the star: the totals, the columns and, with a column, the key of its table."""
        columns, where = [definitions.to_hide(self.plan, name) for name in role["hide"]], star.places(self.plan)
        return {*(where[column][1] for column in columns), *(name for name, column in self.columns.items() if column in columns), *(dim["key"] for dim in star.tables(self.plan)["dims"] if dim["name"] in {where[column][0] for column in columns})}

    def in_a_notebook(self, code):
        """The temporary notebook that asks as if it were each role, run here as Fabric runs it."""
        left = []
        code = code.replace('"W"', f'"{uuid.uuid4()}"')  # the workspace of these tests has a shorter name than the ones of Fabric
        exec(compile(code, "the notebook", "exec"), {"notebookutils": types.SimpleNamespace(notebook=types.SimpleNamespace(exit=left.append))})
        return json.loads(left[0])

    def listen(self, there, monkeypatch):
        """From now on, the models of this Fabric answer this."""
        usual = there.says

        def says(method, audience, path, body):
            if not path.endswith("/executeQueries"):
                return usual(method, audience, path, body)
            name = next(name for name, item in there.items.items() if item["id"] == path.split("/")[3])
            return {"results": [{"tables": [{"rows": self.answer(name == f"{self.plan['star']['model']}.SemanticModel", body["queries"][0]["query"])}]}]}
        monkeypatch.setattr(there, "says", says)
        there.answer = self.in_a_notebook
        for name, parts in {"sempy": {}, "sempy.fabric": {"evaluate_dax": lambda *what, **who: self.evaluate_dax(*what, **who)}}.items():
            monkeypatch.setitem(sys.modules, name, types.SimpleNamespace(**parts))
        sys.modules["sempy"].fabric = sys.modules["sempy.fabric"]


# ---------------------------------------------------------------- the names and the tables

def test_the_names_that_the_report_counts_on(tmp_path, monkeypatch):
    plan = the_plan(tmp_path, monkeypatch)
    assert star.fields(plan) == CONTRACT  # also before there is a star in the plan
    plan["star"] = star.propose(plan)
    assert star.fields(plan) == CONTRACT and list(star.fields(plan)) == list(CONTRACT) and json.dumps(plan["star"])
    assert plan["star"] == {"notebook": "cafe_7_estrella", "model": "cafe_modelo_estrella", "report": "cafe_informe_estrella", "tables": {"fact": "fact_ventas", "dims": {"productos": "dim_productos"}, "calendar": "dim_calendario"},
                            "compare": ["previous", "change", "year", "average", "share", "rank"], "choice": False, "period": False}


def test_the_names_in_english(tmp_path, monkeypatch):
    names = star.fields(the_plan(tmp_path, monkeypatch, lang="en"))
    assert (names["fact"], names["date"], names["month"], names["year"]) == ("Sales", {"table": "Calendar", "column": "Date"}, {"table": "Calendar", "column": "Year and month"}, {"table": "Calendar", "column": "Year"})
    assert names["groups"] == [{"table": "Products", "column": "Product", "from": "product"}, {"table": "Products", "column": "Category", "from": "category"}]
    assert names["measures"][2] == {"name": "Sales lines", "table": "Sales", "format": "#,0", "previous": "Sales lines, previous month", "change": "Sales lines, change", "year": "Sales lines, in the year",
                                    "average": "Sales lines, 7-day average", "share": "Sales lines, share of the total", "rank": "Sales lines, position"}


def test_only_what_they_ask_for(tmp_path, monkeypatch):
    plan = the_plan(tmp_path, monkeypatch)
    plan["star"] = star.propose(plan, ["year", "change"], choice=True, period=True)
    assert plan["star"]["compare"] == ["previous", "change", "year"]  # the change is worked out from the month before
    names = star.fields(plan)
    assert {one for one, name in names["measures"][0].items() if name is None} == {"average", "share", "rank"}
    assert names["choice"] == {"table": "Ver por", "column": "Ver por"} and names["period"] == {"table": "Periodo", "column": "Periodo"}
    assert [total["name"] for total in star.totals_in(plan)][:5] == ["Ventas", "Ventas, mes anterior", "Ventas, cambio", "Ventas, en el año", "Unidades"]


def columns_of(table):
    return {column["column"]: (column["name"], column["type"], column["hidden"]) for column in table["columns"]}


def test_the_tables_of_the_coffee_shop(tmp_path, monkeypatch):
    shape = star.tables(the_plan(tmp_path, monkeypatch))
    assert (shape["fact"]["name"], shape["fact"]["table"], shape["fact"]["from"], shape["fact"]["day"]) == ("Ventas", "fact_ventas", "ventas", "fecha")
    assert columns_of(shape["fact"]) == {"fecha": ("Fecha", "date", True), "clave_productos": ("clave_productos", "integer", True), "total_ventas": ("total_ventas", "decimal", True),
                                         "total_unidades": ("total_unidades", "decimal", True), "total_lineas_de_venta": ("total_lineas_de_venta", "integer", True)}  # and not the price: added up, it says nothing
    [products] = shape["dims"]
    assert (products["name"], products["table"], products["key"], products["inside"]) == ("Productos", "dim_productos", "clave_productos", []) and columns_of(products) == {"producto": ("Producto", "text", False), "categoria": ("Categoría", "text", False)}
    assert columns_of(shape["calendar"]) == {"fecha": ("Fecha", "date", False), "anio": ("Año", "integer", False), "anio_mes": ("Año y mes", "text", False), "mes": ("Mes", "text", False), "mes_numero": ("Número de mes", "integer", True), "con_datos": ("Con datos", "integer", True)}


def test_a_table_that_is_joined_through_another_goes_inside_it(tmp_path, monkeypatch):
    plan = draft(tmp_path, monkeypatch, chain(tmp_path), "--lang", "en", "--by", "date", "category_name", "product_name", "--total", "Sales=units * price", "Lines=count")
    [products] = star.tables(plan)["dims"]
    assert products["from"] == "products" and products["inside"] == ["categories"] and list(columns_of(products)) == ["category_name", "product_name"]
    assert star.groups_seen(plan) == ["product_name", "category_name"]  # a position is the one of what says more: the product, before its category
    plan["gold"]["by"] = ["date", "category_name"]
    [products] = star.tables(plan)["dims"]
    assert list(columns_of(products)) == ["category_name"] and products["inside"] == ["categories"]  # the table of products is needed all the same, to reach its categories
    plan["gold"]["by"] = ["date", "product_name"]
    assert star.tables(plan)["dims"][0]["inside"] == []


def test_two_tables_and_something_of_the_main_one(tmp_path, monkeypatch):
    plan = clinic(tmp_path, monkeypatch)
    shape, names = star.tables(plan), star.fields(plan)
    assert not build.validate(plan) and [(dim["name"], dim["table"], list(columns_of(dim))) for dim in shape["dims"]] == [("Medicos", "dim_medicos", ["nombre_medico", "especialidad"]), ("Salas", "dim_salas", ["planta"])]
    assert columns_of(shape["fact"])["tipo_d_urgencia"] == ("Tipo d'urgencia", "text", False)
    assert names["groups"][-1] == {"table": "Visitas del dia", "column": "Tipo d'urgencia", "from": "tipo_d_urgencia"} and [measure["format"] for measure in names["measures"]] == ["#,0.00", "#,0"]
    plan["gold"]["by"].remove("planta")
    assert [dim["name"] for dim in star.tables(plan)["dims"]] == ["Medicos"]  # a table that nobody looks at anything by is not in the star


def test_without_joined_tables(tmp_path, monkeypatch):
    file = tmp_path / "pedidos.csv"
    file.write_text("id,date,city,amount\n1,2026-01-01,Madrid,10\n2,2026-01-02,Lugo,5\n", encoding="utf-8")
    plan = draft(tmp_path, monkeypatch, [str(file)], "--lang", "en", "--by", "date", "city")
    assert star.tables(plan)["dims"] == [] and star.fields(plan)["groups"] == [{"table": "Pedidos", "column": "City", "from": "city"}]
    plan["gold"]["by"] = ["date"]
    assert star.propose(plan)["compare"] == ["previous", "change", "year", "average"]  # there is nothing to share out
    names = star.fields(plan)
    assert names["groups"] == [] and names["measures"][0]["share"] is None is names["measures"][0]["rank"] and names["measures"][0]["year"] == "Amount, in the year"


def test_a_table_with_the_name_of_the_calendar(tmp_path, monkeypatch):
    for name, text in {"ventas": "id;fecha;dia;importe\n1;01/02/2026;1;5\n2;02/02/2026;2;7\n3;13/02/2026;2;7\n", "calendario": "dia;turno\n1;Noche\n2;Tarde\n"}.items():
        (tmp_path / f"{name}.csv").write_text(text, encoding="utf-8")
    plan = draft(tmp_path, monkeypatch, [str(tmp_path / "ventas.csv"), str(tmp_path / "calendario.csv")], "--lang", "es", "--by", "fecha", "turno")
    shape = star.tables(plan)
    assert [dim["name"] for dim in shape["dims"]] == ["Calendario"] and (shape["calendar"]["name"], shape["calendar"]["table"]) == ("Calendario 2", "dim_calendario_2") and star.fields(plan)["date"]["table"] == "Calendario 2"


# ---------------------------------------------------------------- what prevents it

def ready(tmp_path, monkeypatch, **more):
    """A project with its model in Fabric, read from its folder."""
    folder, there = built(tmp_path, monkeypatch, "report", **more)
    return build.Project(folder), there


def test_what_prevents_a_star(tmp_path, monkeypatch, capsys):
    """One sentence for each thing, with what to do, and nothing is written."""
    project, there = ready(tmp_path, monkeypatch)
    plan, state = json.dumps(project.plan), json.dumps(project.state)
    kitchen = {"name": "Cocina", "column": "categoria", "values": ["Comida"], "hide": []}

    def another(**gold):  # a project that has been like this since it was built
        project.plan["gold"].update(gold)
        project.state["made"].update({step: build.made_of(project.plan, step) for step in ("gold", "model")})

    def rules(roles, **more):
        project.plan["rules"] = {"roles": roles, **more}
        project.state["rules"] = json.loads(json.dumps(project.plan["rules"]))

    cases = {
        "gold has no date": lambda: another(by=["producto"]),
        "gold.by has": lambda: another(by=["fecha", "id"], joins=[{"table": "productos", "main_column": "id_producto", "lookup_column": "id"}]),
        "gold is in a warehouse, cafe_data": lambda: (project.plan["destination"].update(type="Warehouse")),
        "gold is in a SQL database, cafe_data": lambda: (project.plan["destination"].update(type="SQLDatabase")),
        "the step 'model' of the new-project guide": lambda: project.state["done"].remove("model"),
        "the step 'gold' of the new-project guide (/fabric-starter:new-project) goes first, again": lambda: project.state.update(old=["gold"]),
        "the new-data guide (/fabric-starter:new-data) goes first: the last apply was cut": lambda: project.state.update(applying=True),
        "the data-rules guide (/fabric-starter:data-rules) goes first": lambda: project.plan.update(rules={"roles": [kitchen]}),
        "The role Cocina does not see Fecha": lambda: rules([kitchen | {"hide": ["fecha"]}]),
        "The role Cocina does not see Mes": lambda: rules([kitchen | {"hide": ["mes"]}]),
        "Each person sees only their part, by a list of people, and this guide does not know how to take that list to the star yet": lambda: rules([], by_person={"column": "categoria"}),
        "The rules of the plan have something that this guide does not know how to take to the star yet: only_mornings": lambda: rules([kitchen], only_mornings=True),
        "The role Cocina has something that this guide does not know how to take to the star yet: only_mornings": lambda: rules([kitchen | {"only_mornings": True}]),
    }
    seen = {}
    for problem, change in cases.items():
        project.plan, project.state = json.loads(plan), json.loads(state)
        change()
        found = star.obstacles(project)
        assert len(found) == 1 and found[0].startswith(problem), (problem, found)
        seen[problem] = found[0]
    project.plan, project.state = json.loads(plan), json.loads(state)
    assert star.obstacles(project) == [] and len(set(seen.values())) == len(cases) and not there.orders
    rules([kitchen], export="none")  # if the data can be taken out of the report: the model has nothing to do with it
    project.state["made"]["model"] = build.made_of(project.plan, "model")
    assert star.obstacles(project) == []


@pytest.mark.parametrize("name", ["look", "draft", "plan"])
def test_a_project_that_cannot_have_a_star_yet(tmp_path, monkeypatch, capsys, name):
    folder, there = built(tmp_path, monkeypatch, "model")
    with pytest.raises(SystemExit, match="this project has no semantic model yet"):
        do(folder, name, monkeypatch=monkeypatch)
    assert "star" not in json.loads((folder / "plan.json").read_text(encoding="utf-8")) and not there.orders


@pytest.mark.parametrize("name", ["draft", "plan", "apply", "run", "check"])
def test_the_copy_in_production(tmp_path, monkeypatch, name):
    folder, there = built(tmp_path, monkeypatch, "report")
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    definitions.write(folder / "plan.json", plan | {"copy_of": "Pruebas"})
    monkeypatch.setattr(build, "tests_of", lambda folder: "the other folder")
    with pytest.raises(SystemExit, match="This is the copy in Production"):
        do(folder, name, monkeypatch=monkeypatch)
    assert not there.orders


def test_a_project_without_a_date(tmp_path, monkeypatch, capsys):
    """look says it, and draft stops: what it has now is the right model for it."""
    folder, there = built(tmp_path, monkeypatch, "report")
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    plan["gold"]["by"] = ["producto", "categoria"]
    definitions.write(folder / "plan.json", plan)
    capsys.readouterr()
    assert do(folder, "look", monkeypatch=monkeypatch)
    assert "WHAT PREVENTS THE STAR\n- gold has no date" in (said := capsys.readouterr().out) and "WHICH TABLES" not in said
    with pytest.raises(SystemExit, match="cannot have a model in a star now. gold has no date"):
        do(folder, "draft", monkeypatch=monkeypatch)
    assert "star" not in json.loads((folder / "plan.json").read_text(encoding="utf-8")) and not there.orders


# ---------------------------------------------------------------- the plan

@pytest.mark.parametrize("lang, sentences", [
    ("es", ["EL MODELO EN ESTRELLA: Cafe", "Ventas: una fila por cada venta\n  |\n  +-- Productos   por Id producto: una fila por cada producto\n  +-- Calendario  por Fecha: una fila por cada día\n", "| Productos | Una fila por cada producto: Producto, Categoría | gold.dim_productos |",
            "| Ventas, parte del total | ¿Qué parte del total es de cada Producto o Categoría? |", "Y lo mismo para Unidades y Líneas de venta.", "| cafe_7_estrella | Hace las tablas, a partir de silver. Se ejecuta una vez ahora |", "Todavía no hay pipeline"]),
    ("en", ["THE MODEL IN A STAR: Cafe", "Sales: one row for each sale\n  |\n  +-- Products  by Product id: one row for each product\n  +-- Calendar  by Date: one row for each day\n", "| Products | One row for each product: Product, Category | gold.dim_products |",
            "| Sales, share of the total | What part of the total is each Product or Category? |", "And the same for Units and Sales lines.", "| cafe_7_star | Makes the tables, from silver. It runs once now |", "There is no pipeline yet"])])
def test_the_plan_is_in_their_language(tmp_path, monkeypatch, capsys, lang, sentences):
    folder, there = built(tmp_path, monkeypatch, "report", lang=lang)
    capsys.readouterr()
    assert do(folder, "look", monkeypatch=monkeypatch)
    assert sentences[1] in capsys.readouterr().out and "star" not in json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    assert do(folder, "draft", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    for sentence in sentences:
        assert sentence in said, sentence
    assert "FIX" not in said and "The plan is ready. Nothing has been changed yet." in said and not there.orders and "star" not in state_of(folder)
    assert do(folder, "plan", monkeypatch=monkeypatch) and capsys.readouterr().out.strip() == said.partition("\n")[2].strip()  # the same, without writing it again
    with pytest.raises(SystemExit, match="already has its part star"):
        do(folder, "draft", monkeypatch=monkeypatch)
    assert do(folder, "draft", "--again", "--compare", "year", monkeypatch=monkeypatch)
    assert json.loads((folder / "plan.json").read_text(encoding="utf-8"))["star"]["compare"] == ["year"]


def test_what_somebody_writes_by_hand_in_the_plan(tmp_path, monkeypatch):
    project, _ = ready(tmp_path, monkeypatch)
    good = star.propose(project.plan)
    project.plan["star"] = good
    assert star.validate(project) == []
    cases = {
        "plan.json has no part star": None, "star needs exactly these parts": {"compare": 7}, "star.notebook needs a name": {"notebook": "cafe_3_gold"}, "star.model needs a name": {"model": "Cafe_Model"},
        "star.report needs a name": {"report": "a/b"}, "The names in star.tables can have": {"tables": good["tables"] | {"fact": "hechos día"}}, "Two of the tables of gold would have the same name": {"tables": good["tables"] | {"fact": "Ventas_resumen"}},
        "star.compare has to have at least one": {"compare": []}, "In star.compare, change needs previous": {"compare": ["change"]}, "star.choice and star.period": {"choice": "yes"}, "star.tables.dims has nothing": {"tables": good["tables"] | {"dims": {}}}}
    for problem, change in cases.items():
        project.plan["star"] = change and good | change
        found = star.validate(project)
        assert found and found[0].startswith(problem), (problem, found)
    project.plan["star"] = good | {"notebook": "igual", "report": "igual"}
    assert [problem[:13] for problem in star.validate(project)] == ["star.notebook", "star.report n"]
    project.plan["star"], project.state["star"], project.state["items"]["star_model"] = good | {"model": "otro"}, good, "M"
    assert star.validate(project) == ["star.model cannot change once it is in Fabric. It is called cafe_modelo_estrella."]


def test_two_totals_with_the_same_name(tmp_path, monkeypatch):
    """Somebody already has a total with the name that a new one would have."""
    project, _ = ready(tmp_path, monkeypatch)
    project.plan["gold"]["measures"][1]["name"] = "Ventas, Cambio"
    project.state["gold"] = json.loads(json.dumps(project.plan["gold"]))
    project.plan["star"] = star.propose(project.plan)
    monkeypatch.setattr(star, "obstacles", lambda project: [])
    assert star.validate(project)[0].startswith("Two totals of the star, or a total and a column, would have the same name")


# ---------------------------------------------------------------- the notebook, run here

@pytest.mark.parametrize("lang", ["es", "en"])
def test_the_notebook_makes_the_tables(tmp_path, monkeypatch, lang):
    plan = the_plan(tmp_path, monkeypatch, lang=lang)
    spark = made(plan, cleaned(plan))
    fact, products, days = star.named_in(plan)[-1], star.named_in(plan)[0], star.named_in(plan)[1]
    assert [path.rpartition("/")[2] for path in spark.saved] == [products, days, fact]  # the facts at the end: what they point to is already there
    assert spark.checks["rows"] == {products: 4, days: 365, fact: 364} and spark.checks["without_match"] == {products: 0} and spark.checks["rows_added_by_the_joins"] == 0 == spark.checks["without_date"]
    assert spark.checks["days"] == ["2026-09-01", "2026-11-30"]
    outside = sources.totals(plan)
    for measure in plan["gold"]["measures"]:
        column = definitions.measure_column(plan, measure)
        assert build.equal(outside[measure["name"]], spark.checks["totals"][column], spark.checks["totals_in_silver"][column], sum(row[column] for row in in_gold(spark, fact)))
    [key] = [name for name in in_gold(spark, products)[0] if name.startswith(("clave", "key"))]
    assert {row[key] for row in in_gold(spark, fact)} == {row[key] for row in in_gold(spark, products)} == {1, 2, 3, 4}
    calendar = in_gold(spark, days)
    assert [list(calendar[place].values()) for place in (0, 243, -1)] == [[datetime.date(2026, 1, 1), 2026, "2026-01", *(("enero", 1, 0) if lang == "es" else ("January", 1, 0))], [datetime.date(2026, 9, 1), 2026, "2026-09", *(("septiembre", 9, 1) if lang == "es" else ("September", 9, 1))],
                                                                          [datetime.date(2026, 12, 31), 2026, "2026-12", *(("diciembre", 12, 0) if lang == "es" else ("December", 12, 0))]]  # whole years: without them, a year has no beginning to count from
    assert {row[next(name for name in row if name in ("fecha", "date"))] for row in calendar if list(row.values())[-1]} == {row["fecha" if lang == "es" else "date"] for row in in_gold(spark, fact)}  # and which of its days have data


def test_the_columns_of_the_tables_are_the_ones_of_the_model(tmp_path, monkeypatch):
    """The model asks for each column by its name in the table and with a type: with another one, it does not open."""
    (tmp_path / "chain").mkdir()
    plans = [the_plan(tmp_path, monkeypatch), clinic(tmp_path, monkeypatch), draft(tmp_path / "chain", monkeypatch, chain(tmp_path / "chain"), "--lang", "en", "--by", "date", "category_name", "product_name", "--total", "Sales=units * price", "Lines=count")]
    for number, plan in enumerate(plans):
        spark, folder = made(plan, cleaned(plan)), tmp_path / f"model{number}"
        star.model(plan, {"workspace_id": "W", "destination": DESTINATIONS["lakehouse"]}, folder)
        seen = set()
        for file in (folder / "definition/tables").glob("*.tmdl"):
            text = file.read_text(encoding="utf-8")
            table = re.search(r"entityName: (\w+)", text).group(1)
            wanted = {column: kind for kind, column in re.findall(r"dataType: (\w+)(?:\n\t\t(?!sourceColumn).*)*\n\t\tsourceColumn: (\w+)", text)}
            there = next(found for path, found in spark.tables.items() if path.endswith(f"/gold/{table}"))
            assert wanted == {name: {"bigint": "int64", "double": "double", "string": "string", "date": "dateTime"}[kind] for name, kind in there.kinds.items()}, table
            assert f"sourceLineageTag: [gold].[{table}]" in text
            seen.add(table)
        assert seen == set(star.named_in(plan))


def test_nothing_is_lost_in_the_star(tmp_path, monkeypatch):
    """A sale of a product that is not in its table, or without product, goes to a row that says that nobody knows it. Two keys that are the same for Power BI, a1 and A1, are two."""
    plan = clinic(tmp_path, monkeypatch)
    spark = made(plan, cleaned(plan))
    doctors, rooms, visits = in_gold(spark, "dim_medicos"), in_gold(spark, "dim_salas"), in_gold(spark, "fact_visitas_del_dia")
    assert doctors[-1] == {"clave_medicos": -1, "nombre_medico": "(sin dato)", "especialidad": "(sin dato)"} and [row["clave_medicos"] for row in visits] == [7, 7, 8, -1, -1] and spark.checks["without_match"] == {"dim_medicos": 2, "dim_salas": 0}
    assert len(rooms) == 3 and len({row["clave_salas"] for row in rooms}) == 3 and visits[0]["clave_salas"] != visits[1]["clave_salas"] and all(isinstance(row["clave_salas"], int) for row in rooms)
    assert [row["tipo_d_urgencia"] for row in visits] == ["Leve", "Grave", "Leve", "(sin dato)", "Leve"] and build.equal(sum(row["total_cobrado"] for row in visits), 42.35) and {row["fecha"].year for row in in_gold(spark, "dim_calendario")} == {2025, 2026}
    rows = cleaned(plan)
    rows["medicos"][0]["id_medico"] = -1  # somebody uses that number already
    spark = made(plan, rows)
    assert {row["clave_medicos"]: row["nombre_medico"] for row in in_gold(spark, "dim_medicos")} == {-1: "Eva", 8: "Iris", -2: "(sin dato)"} and [row["clave_medicos"] for row in in_gold(spark, "fact_visitas_del_dia")] == [-2, -2, 8, -2, -2]


def test_a_chain_is_flattened(tmp_path, monkeypatch):
    plan = draft(tmp_path, monkeypatch, chain(tmp_path), "--lang", "en", "--by", "date", "category_name", "product_name", "--total", "Sales=units * price", "Lines=count")
    assert [tuple(row.values()) for row in in_gold(made(plan, cleaned(plan)), "dim_products")] == [(1, "Drinks", "Coffee"), (2, "Food", "Cake"), (3, "Drinks", "Tea"), (-1, "(none)", "(none)")]
    plan["gold"]["by"] = ["date", "category_name"]
    assert [tuple(row.values()) for row in in_gold(made(plan, cleaned(plan)), "dim_products")] == [(1, "Drinks"), (2, "Food"), (3, "Drinks"), (-1, "(none)")]


def with_versions(plan, rows, table, key, changes):
    """The rows of silver with the history of a table, as new-data leaves them, and the state that says it. changes: {key: [(from which day, what is different)]}."""
    kept, long_ago = [], datetime.date(2020, 1, 1)
    for row in rows[table]:
        versions = [(long_ago, {}), *changes.get(row[key], [])]
        for number, (since, different) in enumerate(versions):
            until = versions[number + 1][0] if number + 1 < len(versions) else None
            kept.append(row | different | {"_valid_from": since, "_valid_to": until, "_current": until is None})
    return rows | {table: kept}, {"destination": DESTINATIONS["lakehouse"], "incremental": {"gold": "overwrite", "tables": {table: {"silver": "history"}}}}


def made_with_versions(plan, rows, state):
    kinds = {name: {column: tiny_spark.KINDS[about["type"]] for column, about in spec["columns"].items()} | ({"_valid_from": "date", "_valid_to": "date", "_current": "boolean"} if "_current" in rows[name][0] else {}) for name, spec in plan["tables"].items()}
    return tiny_spark.run(compiles(star.notebook(plan, state)), {f"{plan['layers']['silver']}/{name}": (kinds[name], found) for name, found in rows.items()})


def test_a_table_that_keeps_its_history(tmp_path, monkeypatch):
    """The tea is a drink until October, and food from then on: each sale counts in what it was on its day, as in gold. One row for each version, and each one with its own key. What nobody has sold is there too, as it is now."""
    plan = the_plan(tmp_path, monkeypatch)
    rows = cleaned(plan)
    rows["productos"].append({"id_producto": 9, "producto": "Zumo", "categoria": "Bebida"})  # nobody has bought it
    tea = next(row["id_producto"] for row in rows["productos"] if row["producto"] == "Té")
    before = sum(row["unidades"] * row["precio"] for row in rows["ventas"] if row["id_producto"] == tea and f"{row['fecha']:%Y-%m-%d}" < "2026-10-01")
    plain = made(plan, rows)
    history, state = with_versions(plan, rows, "productos", "id_producto", {tea: [(datetime.date(2026, 10, 1), {"categoria": "Comida"})]})
    spark = made_with_versions(plan, history, state)
    products, sales = in_gold(spark, "dim_productos"), in_gold(spark, "fact_ventas")
    assert sorted((row["producto"], row["categoria"]) for row in products) == [("Bocadillo", "Comida"), ("Café", "Bebida"), ("Cruasán", "Comida"), ("Té", "Bebida"), ("Té", "Comida"), ("Zumo", "Bebida")]
    assert len({row["clave_productos"] for row in products}) == 6 and spark.checks["without_match"] == {"dim_productos": 0} and spark.checks["totals"] == pytest.approx(plain.checks["totals"])
    named = {row["clave_productos"]: (row["producto"], row["categoria"]) for row in products}
    sold = lambda name: sum(row["total_ventas"] for row in sales if named[row["clave_productos"]] == name)
    assert 0 < sold(("Té", "Bebida")) == pytest.approx(before) and sold(("Té", "Comida")) > 0
    assert all((named[row["clave_productos"]][1] == "Bebida") == (row["fecha"] < datetime.date(2026, 10, 1)) for row in sales if named[row["clave_productos"]][0] == "Té")
    [text] = [part for part in star.notebook(plan, state).split("# CELL") if "# dim_productos:" in part]
    assert "one row for each version of each one of productos" in text and '.filter("_current")' in text


def test_a_history_in_which_nothing_has_changed(tmp_path, monkeypatch):
    """What the coffee shop has after the fourth stage of the guide: the same tables as without history, only with other keys."""
    plan = the_plan(tmp_path, monkeypatch)
    rows = cleaned(plan)
    plain, spark = made(plan, rows), made_with_versions(plan, *with_versions(plan, rows, "productos", "id_producto", {}))
    said = lambda one: sorted((row["producto"], row["categoria"]) for row in in_gold(one, "dim_productos"))
    assert said(spark) == said(plain) and spark.checks["totals"] == plain.checks["totals"] and spark.checks["rows"] == plain.checks["rows"]


HISTORY = {"gold": "overwrite", "tables": {"ventas": {"silver": "merge"}, "productos": {"silver": "history"}}}


@pytest.mark.parametrize("lang, words", [("es", ["una fila por cada versión de cada producto", "| Productos | Una fila por cada versión de cada producto: Producto, Categoría | gold.dim_productos |",
                                                 "- En silver está el historial de productos. Cada venta va con lo que había ese día, como en tu modelo de siempre."]),
                                         ("en", ["one row for each version of each product", "| Products | One row for each version of each product: Product, Category | gold.dim_products |",
                                                 "- silver keeps the history of products. Each sale goes with what there was on its day, as in your usual model."])])
def test_the_plan_says_that_there_is_a_history(tmp_path, monkeypatch, capsys, lang, words):
    project, _ = ready(tmp_path, monkeypatch, lang=lang)
    project.plan["star"] = star.propose(project.plan, choice=True, period=True)
    capsys.readouterr()
    assert star.print_plan(project)
    said = capsys.readouterr().out
    assert not any(sentence in said for sentence in words)
    one = {"es": "productos", "en": "products"}[lang]
    project.state["incremental"] = HISTORY | {"tables": {one: {"silver": "history"}}}
    assert star.obstacles(project) == [] and star.kept_in(project) == [one] and star.print_plan(project)
    said = capsys.readouterr().out
    assert all(sentence in said for sentence in words), said
    assert {"es": "- El informe nace sin esto: Ver por, Periodo. ", "en": "- The report comes without this: See by, Period. "}[lang] in said  # what they chose, and the report of several pages does not have


def test_the_history_changes_after_the_star(tmp_path, monkeypatch, capsys):
    """Its notebook would take two versions of the tea as two teas: it has to be written again, and somebody has to say it."""
    folder, there, models = star_of(tmp_path, monkeypatch)
    assert do(folder, "apply", monkeypatch=monkeypatch) and written(folder, "state")["star_history"] == []
    definitions.write(folder / "state.json", written(folder, "state") | {"incremental": HISTORY})
    there.orders.clear()
    for name in ("check", "run"):
        with pytest.raises(SystemExit, match="silver does not keep the history of the same tables as when cafe_modelo_estrella was made(.|\n)*Nothing was done. Do plan and, with their yes, apply again."):
            do(folder, name, monkeypatch=monkeypatch)
    capsys.readouterr()
    assert do(folder, "look", monkeypatch=monkeypatch) and "NOTE: silver does not keep the history of the same tables" in capsys.readouterr().out and not there.orders
    assert do(folder, "apply", monkeypatch=monkeypatch) and written(folder, "state")["star_history"] == ["productos"]
    assert b"one row for each version of each one of productos" in next(content for path, content in there.items[pieces(folder)[0]]["sent"].items() if path.endswith("notebook-content.py"))


def test_a_sale_of_something_that_nobody_knows_with_history(tmp_path, monkeypatch):
    plan = clinic(tmp_path, monkeypatch)
    spark = made_with_versions(plan, *with_versions(plan, cleaned(plan), "medicos", "id_medico", {7: [(datetime.date(2025, 12, 31), {"especialidad": "Corazón"})]}))
    doctors, visits = in_gold(spark, "dim_medicos"), in_gold(spark, "fact_visitas_del_dia")
    named = {row["clave_medicos"]: (row["nombre_medico"], row["especialidad"]) for row in doctors}
    assert [named[row["clave_medicos"]] for row in visits] == [("Eva", "Huesos"), ("Eva", "Corazón"), ("Iris", "Piel"), ("(sin dato)", "(sin dato)"), ("(sin dato)", "(sin dato)")] and spark.checks["without_match"] == {"dim_medicos": 2, "dim_salas": 0} and named[-1] == ("(sin dato)", "(sin dato)")


def test_a_repeated_key_stops_the_notebook(tmp_path, monkeypatch):
    """With it, the relationship fails each time that somebody looks, and the totals would not be the same."""
    plan = the_plan(tmp_path, monkeypatch)
    rows = cleaned(plan)
    rows["productos"].append(rows["productos"][0] | {"producto": "Café solo"})
    with pytest.raises(AssertionError, match="dim_productos would have 1 rows with an empty or a repeated key. In silver, each key has to be there only once"):
        made(plan, rows)


def test_dates_that_are_not_there_or_cannot_be(tmp_path, monkeypatch):
    plan = the_plan(tmp_path, monkeypatch)
    rows = cleaned(plan)
    rows["ventas"][0]["fecha"] = None
    spark = made(plan, rows)
    assert spark.checks["without_date"] == 1 and spark.checks["totals"]["total_ventas"] == pytest.approx(18751.9) and len(in_gold(spark, "fact_ventas")) == 364  # it counts in the total, and in no day
    rows["ventas"][0]["fecha"] = datetime.datetime(1026, 9, 1)
    with pytest.raises(AssertionError, match="the dates go from 1026-09-01 to 2026-11-30. One of them is wrong in the source"):
        made(plan, rows)
    for row in rows["ventas"]:
        row["fecha"] = None
    with pytest.raises(AssertionError, match="no row has a date"):
        made(plan, rows)


# ---------------------------------------------------------------- the numbers of the new totals

def star_of(tmp_path, monkeypatch, *options, day_2=True, rules=None, steps=("bronze", "silver", "gold", "model"), **more):
    """A project with its star in the plan, whose silver already has the second file of the example, and what its two models answer. rules: who sees what. steps: what is done of the first guide."""
    folder, there = new_project(tmp_path, monkeypatch, **more)
    if more.get("to", "").endswith(".Lakehouse"):  # one that was there before the project
        there.make(more["to"])
    if rules:
        definitions.write(folder / "plan.json", written(folder, "plan") | {"rules": rules})
    for name in steps:
        step(folder, name, monkeypatch=monkeypatch)
    return with_star(folder, there, monkeypatch, options, [str(build.EXAMPLE / (lang := more.get("lang", "es")) / DAY_2[lang])] if day_2 else [])


def clinic_star(tmp_path, monkeypatch, *options):
    """The same with the clinic, built with the first guide."""
    plan, there = clinic(tmp_path, monkeypatch), FakeFabric(monkeypatch)
    monkeypatch.setattr(build.shutil, "which", lambda name: name)
    rows, totals = {name: len(found) for name, found in cleaned(plan).items()}, sources.totals(plan)
    sums = {definitions.measure_column(plan, measure): totals[measure["name"]] for measure in plan["gold"]["measures"]}
    there.leaves = {"bronze": {name: {"rows": number} for name, number in rows.items()},
                    "silver": {name: {"rows_read": number, "rows_saved": number, "repeated_removed": 0, "empty_removed": 0, "of_them_same_key_but_different": 0, "values_not_readable": {}} for name, number in rows.items()},
                    "gold": {"rows_read": 5, "rows_saved": 5, "without_match": {"medicos": 2, "salas": 0}, "rows_added_by_the_joins": 0, "totals_in_silver": sums, "totals_in_gold": sums}}
    there.rows, there.model = {f"bronze/{name}": number for name, number in rows.items()}, {"[days]": 4} | {f"[m{number}]": total for number, total in enumerate(totals.values())}
    for name in ("bronze", "silver", "gold", "model"):
        step(tmp_path / "p", name, monkeypatch=monkeypatch)
    return with_star(tmp_path / "p", there, monkeypatch, options)


def with_star(folder, there, monkeypatch, options=(), files=()):
    """Its star in the plan, and what the two models answer when its notebook has run. files: the ones that arrived later."""
    assert do(folder, "draft", *options, monkeypatch=monkeypatch)
    project = build.Project(folder)
    rows = cleaned(project.plan, *files)
    spark = made(project.plan, rows, project.state)
    there.leaves["star"], models = spark.checks, Models(project.plan, rows, spark)
    models.listen(there, monkeypatch)
    there.orders.clear()
    there.runs.clear()
    return folder, there, models


def written(folder, name):
    """What plan.json or state.json have now."""
    return json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))


def pieces(folder):
    """The three pieces of the star, with the names that they have in Fabric."""
    names = written(folder, "plan")["star"]
    return f"{names['notebook']}.Notebook", f"{names['model']}.SemanticModel", f"{names['report']}.Report"


MONTHS = {  # worked out by hand for the study of the model, with the two files of the example: the sales, the month before, the change, how much in the year, and the average of 7 days
    "2026-09": (5519.8, None, None, 5519.8, 191.26), "2026-10": (6384.7, 5519.8, 0.1567, 11904.5, 212.16), "2026-11": (6836.4, 6384.7, 0.0707, 18740.9, 236.83), "2026-12": (263.2, 244.3, 0.0774, 19004.1, 240.67)}


def test_the_numbers_of_each_month(tmp_path, monkeypatch):
    """December only has its first day: it is compared with November 1, and not with all November. If not, it would say that they sell 96 % less."""
    _, _, models = star_of(tmp_path, monkeypatch)
    days = {}
    for row in models.always:
        day = datetime.date.fromisoformat(row["Fecha"][:10])
        days[day] = days.get(day, 0) + row["total_ventas"]
    found = star.month_by_month(days, set(days))
    assert list(found)[0] == "2026-01" and all(value is None for month in list(found)[:8] for one, value in found[month].items())
    for month, numbers in MONTHS.items():
        for one, number in zip(("now", "previous", "change", "year", "average"), numbers):
            assert found[month][one] == (number and pytest.approx(number, abs=0.006)), (month, one)
            assert models.said("Ventas", one, ("Calendario", "Año y mes"), month) == (number and pytest.approx(number, abs=0.006)), (month, one)


def test_months_that_do_not_last_the_same():
    """What DATEADD does: the same days, and the whole month before a whole month."""
    ones = {datetime.date(2027, 12, 1) + datetime.timedelta(days=day): 1 for day in range(60 + 31)}  # until February 29, 2028
    found = star.month_by_month(ones, set(ones))
    assert [(month, one["now"], one["previous"], one["year"]) for month, one in found.items() if one["now"]] == [("2027-12", 31, None, 31), ("2028-01", 31, 31, 31), ("2028-02", 29, 31, 60)]  # January looks for December of the year before, and its year begins again
    halfway = {day: 1 for day in ones if day <= datetime.date(2028, 2, 28)}
    assert star.month_by_month(halfway, set(halfway))["2028-02"]["previous"] == 28  # the month has not ended: 28 days with 28
    for last in range(1, 32):  # any day of March, with a February of 29
        days = {datetime.date(2028, 2, 1) + datetime.timedelta(days=day): 1 for day in range(29 + last)}
        assert star.month_by_month(days, set(days))["2028-03"]["previous"] == len(month_back({day for day in days if day.month == 3})) == min(last, 29)


def test_a_first_month_that_begins_halfway():
    """With 11 days in September, October would go up by 182 %. It is not compared. And one that begins on its first Monday, because the shop was closed until then, is."""
    october = {datetime.date(2026, 10, day): 100 for day in range(1, 32)}
    for begins, previous in ((20, None), (8, None), (7, 2400), (1, 3000)):
        days = {datetime.date(2026, 9, day): 100 for day in range(begins, 31)} | october
        found = star.month_by_month(days, set(days))
        assert found["2026-10"]["previous"] == previous and (found["2026-10"]["change"] is None) == (previous is None) and found["2026-09"]["now"] == 100 * (31 - begins), begins


def test_a_product_that_is_not_sold_every_day():
    """The average of a cake that was sold on one day of the seven is of the seven days: if not, the averages of the products add up to more than the one of the shop. And from less than nothing to something, it goes up."""
    week = {datetime.date(2026, 9, day) for day in range(1, 8)}
    assert star.month_by_month({datetime.date(2026, 9, 3): 70}, week)["2026-09"]["average"] == 10
    returned = {datetime.date(2026, 9, 1): -100, datetime.date(2026, 10, 1): 50}
    assert star.month_by_month(returned, set(returned))["2026-10"]["change"] == 1.5


def test_the_position_and_the_part_of_each_one():
    found = star.shared_out({"a": 30, "b": 50, "c": 30, "d": -10})
    assert {name: (one["share"], one["rank"]) for name, one in found.items()} == {"a": (0.3, 2), "b": (0.5, 1), "c": (0.3, 2), "d": (-0.1, 3)}  # two that are the same are in the same position, and there is no hole after them
    assert [one["rank"] for one in star.shared_out({"a": 10.1 + 20.2, "b": 30.3}).values()] == [1, 1] and 10.1 + 20.2 != 30.3  # for a person, they are the same
    assert star.shared_out({"a": 0})["a"]["share"] is None and star.shared_out({}) == {}


@pytest.mark.parametrize("lang, words", [
    ("es", ["| 2026-12 | 263,2 | 244,3 | 7,74 % | 19.004,1 | 240,67 |", "| 2026-09 | 5.519,8 | — | — | 5.519,8 | 191,26 |", "| Cruasán | 5.953,2 | 31,33 % | 1 |", "| Comida | 10.849,2 | 57,09 % | 1 |", "Ventas, media de 7 días: worked out apart, it is the same in 12 of 12. Match: yes"]),
    ("en", ["| 2026-12 | 263.2 | 244.3 | 7.74% | 19,004.1 | 240.67 |", "| 2026-09 | 5,519.8 | — | — | 5,519.8 | 191.26 |", "| Croissant | 5,953.2 | 31.33% | 1 |", "| Food | 10,849.2 | 57.09% | 1 |", "Sales, 7-day average: worked out apart, it is the same in 12 of 12. Match: yes"])])
def test_check(tmp_path, monkeypatch, capsys, lang, words):
    folder, there, models = star_of(tmp_path, monkeypatch, lang=lang)
    assert do(folder, "apply", monkeypatch=monkeypatch)
    there.orders.clear()
    capsys.readouterr()
    fine = do(folder, "check", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    for sentence in words:
        assert sentence in said, sentence
    assert fine and "NO, something is wrong" not in said and said.count("Match: yes") == 3 * 5 + 2 * 3 * 3 and not there.orders
    assert re.findall(r"^\| (\d{4}-\d\d) \|", said, re.M) == ["2026-09", "2026-10", "2026-11", "2026-12"]  # the months before the first sale are compared too, and the person does not have to read them


def test_check_says_which_number_is_wrong(tmp_path, monkeypatch, capsys):
    folder, there, models = star_of(tmp_path, monkeypatch)
    assert do(folder, "apply", monkeypatch=monkeypatch)
    models.wrong = "Ventas, mes anterior"
    capsys.readouterr()
    assert not do(folder, "check", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "Ventas, mes anterior: worked out apart, it is the same in 0 of 13. Match: NO, something is wrong" in said and "    2026-10: 7 in the star, 5.519,8 worked out here" in said and "    2026-01: 7 in the star, — worked out here" in said
    assert said.count("NO, something is wrong") == 1 and "WARNING: 1 of them do not say the same" in said


KITCHEN = {"name": "Cocina", "column": "categoria", "values": ["Comida"], "hide": ["Unidades"]}
BAR = {"name": "Barra", "column": None, "values": [], "hide": ["Ventas", "producto"]}
DECEMBER = {"name": "Diciembre", "column": "mes", "values": ["2026-12"], "hide": []}


def with_roles(tmp_path, monkeypatch, capsys, *roles, options=()):
    """The star of the coffee shop, with these roles, in Fabric."""
    folder, there, models = star_of(tmp_path, monkeypatch, *options, steps=build.STEPS, rules={"roles": list(roles)})
    assert do(folder, "apply", monkeypatch=monkeypatch)
    capsys.readouterr()
    return folder, there, models


def test_check_as_if_it_were_each_role(tmp_path, monkeypatch, capsys):
    """Each one with the same numbers that the usual model has for it: also what is compared with the month before, though the kitchen has less days than the shop. And what is hidden, hidden, with the key that would tell the products apart."""
    folder, there, models = with_roles(tmp_path, monkeypatch, capsys, KITCHEN, BAR, DECEMBER, options=("--period",))
    there.orders.clear()
    assert do(folder, "check", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    lines = {line.partition(":")[0]: line for line in said.splitlines() if "the same that the usual model has for it" in line}
    # Cocina: two totals by month, with 12 months and 5 numbers, and the two of the table of periods. And by category, 1 row with 3 numbers. By product, nobody: a total cannot name what one of the roles does not see
    assert lines == {"Cocina": f"Cocina: {2 * 5 * 12 + 2 * 12 + 2 * 3} numbers, by Año y mes, by Categoría, the same that the usual model has for it; Unidades hidden, as it has to be. Match: yes",
                     "Barra": f"Barra: {2 * 5 * 12 + 2 * 3 * 2} numbers, by Año y mes, by Categoría, the same that the usual model has for it; Ventas, Producto, the key of Productos hidden, as it has to be. Match: yes",
                     "Diciembre": f"Diciembre: {3 * 5 * 12 + 2 * 12 + 3 * 3 * 2} numbers, by Año y mes, by Categoría, the same that the usual model has for it. Match: yes"}
    assert "Everything that the star says is what the sums done apart say." in said and "NO, something" not in said and "@" not in said
    assert not [name for name in there.items if "fabric_starter_look" in name]  # the temporary notebook is not there any more


def test_check_sees_a_role_that_sees_too_much(tmp_path, monkeypatch, capsys):
    folder, there, models = with_roles(tmp_path, monkeypatch, capsys, KITCHEN)
    kitchen, usual, hides = models.as_somebody, Models.as_somebody, models.hides
    models.as_somebody = lambda role: usual(models, role | {"values": ["Comida", "Bebida"]})  # as if its filter was not there
    assert not do(folder, "check", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "are not what the usual model has for it; Unidades hidden, as it has to be. Match: NO, something is wrong" in said and "WARNING: some role does not see in the star what it has to. Do not share cafe_informe_estrella yet" in said
    assert "Everything that the star says" not in said and "    Ventas, Café: 5.467,5 in the star, — worked out here" in said  # first, the name that is not for them
    models.as_somebody = lambda role: usual(models, role)
    models.hides = lambda role: hides(role) - {"Unidades", "total_unidades"}  # what has to be hidden is not
    assert not do(folder, "check", monkeypatch=monkeypatch)
    assert "Unidades has to be hidden, and it is not. Match: NO, something is wrong" in capsys.readouterr().out
    models.hides = hides
    models.as_somebody = lambda role: (one := usual(models, role), setattr(one, "star", one.star + [row for row in models.star if row["Productos", "Producto"] == "Té"][:1]))[0]  # one drink, and only one
    assert not do(folder, "check", monkeypatch=monkeypatch)
    assert "    Ventas, Bebida: " in capsys.readouterr().out  # a name that is not for them


def test_check_when_nobody_can_ask_as_a_role(tmp_path, monkeypatch, capsys):
    """It is not known, and it is not a yes."""
    folder, there, models = with_roles(tmp_path, monkeypatch, capsys, KITCHEN)
    models.refused = lambda role, query: role and "The user 'somebody@example.com' is not an administrator of the workspace"
    assert not do(folder, "check", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "Cocina: it could not be asked (RuntimeError: The user '(an email address)' is not an administrator of the workspace). Match: not known" in said and "WARNING: nobody knows yet if each role sees in the star what it has to. Do not share cafe_informe_estrella yet" in said and "Everything that the star says" not in said and "somebody@example.com" not in said
    models.refused = lambda role, query: role and "hidden" in query and "Timed out"
    assert not do(folder, "check", monkeypatch=monkeypatch)
    assert "it is not known if Unidades is hidden (RuntimeError: Timed out). Match: not known" in capsys.readouterr().out
    monkeypatch.setattr(star, "MOST_OF_A_ROLE", 3)
    models.refused = lambda role, query: None
    assert do(folder, "check", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "NOTE: not by Producto: too many rows to ask them as a role" in said and "numbers, by Año y mes, by Categoría, the same" in said


def test_check_does_not_fill_the_screen(capsys):
    """A shop can have thousands of customers, and years of data. All of them are compared, and the person sees the first customers and the last months."""
    measure = {"name": "Ventas", "share": "Ventas, parte del total", "year": "Ventas, en el año"}
    months = {f"{2020 + number // 12}-{number % 12 + 1:02}": {"now": number if number > 5 else None, "year": None} for number in range(60)}
    star.print_table("Año y mes", measure, ["year"], months, "es", last=True)
    head, _, *rows, more = capsys.readouterr().out.splitlines()
    assert head == "| Año y mes | Ventas | en el año |" and [row.split(" | ")[0] for row in rows] == [f"| {name}" for name in list(months)[-star.MOST:]] and more == f"({54 - star.MOST} rows more. They are not shown, and they are compared all the same)"
    star.print_table("Cliente", measure, ["share"], {f"C{number}": {"now": 5000 - number, "share": 0} for number in range(5000)}, "es")
    _, _, *rows, more = capsys.readouterr().out.splitlines()
    assert [row.split(" | ")[0] for row in rows] == [f"| C{number}" for number in range(star.MOST)] and more.startswith(f"({5000 - star.MOST} rows more.")
    star.print_table("Cliente", measure, ["share"], {f"C{number}": {"now": 1, "share": 0} for number in range(star.MOST)}, "es")
    assert len(capsys.readouterr().out.splitlines()) == star.MOST + 2


def test_check_with_the_totals_that_they_chose(tmp_path, monkeypatch, capsys):
    """Only what was asked for, and the table of periods too, in the clinic, which has two years, facts without a match and one more table to look by."""
    folder, there, models = star_of(tmp_path, monkeypatch, "--compare", "change", "--period")
    assert do(folder, "apply", monkeypatch=monkeypatch)
    capsys.readouterr()
    assert do(folder, "check", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "| Año y mes | Ventas | mes anterior | cambio |" in said and "\nBY " not in said and "Ventas, Periodo = Mes anterior: worked out apart, it is the same in 12 of 12. Match: yes" in said and said.count("Match: yes") == 3 * 3 + 2
    plan = clinic(tmp_path, monkeypatch)
    rows = cleaned(plan)
    spark = made(plan, rows)
    two_years, days = Models(plan, rows, spark), {}
    for row in two_years.always:
        day = datetime.date.fromisoformat(row["Fecha"][:10])
        days[day] = days.get(day, 0) + row["total_cobrado"]
    found = star.month_by_month(days, set(days))
    assert {month: tuple(value and round(value, 4) for value in one.values()) for month, one in found.items() if one["now"]} == {"2025-12": (33.55, None, None, 33.55, 16.775), "2026-01": (8.8, None, None, 8.8, 10.5875)}  # the year begins again. January goes until day 3, and December 1, 2 and 3 have nothing
    assert all(two_years.said("Cobrado", one, ("Calendario", "Año y mes"), month) == (value and pytest.approx(value)) for month, numbers in found.items() for one, value in numbers.items())


# ---------------------------------------------------------------- in Fabric

@pytest.mark.parametrize("lang, others, ask", [("es", "**Para que lo vean otros.** Hoy solo lo ve quien tiene una llave", "gold.dim_productos, gold.dim_calendario, gold.fact_ventas"),
                                                ("en", "**For others to see it.** Today only whoever has a key", "gold.dim_products, gold.dim_calendar, gold.fact_sales")])
def test_apply(tmp_path, monkeypatch, capsys, lang, others, ask):
    """Three new pieces beside the ones that there are, which stay as they were. And its totals next to the ones of the usual model."""
    folder, there, _ = star_of(tmp_path, monkeypatch, lang=lang)
    notebook, model, report = pieces(folder)
    before = {name: dict(item) for name, item in there.items.items()}
    capsys.readouterr()
    assert do(folder, "apply", monkeypatch=monkeypatch)
    said, state, plan = capsys.readouterr().out, written(folder, "state"), written(folder, "plan")
    assert there.said("import") == [notebook, model, report] and there.said("job") == [notebook] and all("/Files/checks/" in name for name in there.said("rm"))
    assert {name: item for name, item in there.items.items() if name in before} == before and set(there.items) == {*before, notebook, model, report}
    units = "Unidades" if lang == "es" else "Units"
    assert f"{units}: 8932 in silver, 8932 in the star. Match: yes" in said and f"{units}: 8932 in the star, 8932 in the usual model. Match: yes" in said
    assert said.count("Match: yes") == 6 and "NO, something is wrong" not in said and others in said and ask in said and "**Las personas.**" not in said and "**The people.**" not in said
    assert state["star"] == plan["star"] and set(ask.split(", ")) <= set(state["tables"]) and state["star_rules"] == {} and not {"star_run", "star_left", "running", "creating", "writing"} & set(state)
    sent = {path: content.decode("utf-8") for path, content in there.items[model]["sent"].items()}
    assert f"/{there.number}/{there.items['cafe_data.Lakehouse']['id']}" in sent["definition/expressions.tmdl"] and not any(path.startswith("definition/roles/") for path in sent) and "There is no pipeline yet" in said
    there.orders.clear()
    assert do(folder, "look", monkeypatch=monkeypatch) and not there.orders
    said = capsys.readouterr().out
    assert f"WHAT THERE IS ALREADY: {notebook.rpartition('.')[0]}, {model.rpartition('.')[0]}, {report.rpartition('.')[0]}" in said and "next step: check" in said and "WARNING" not in said
    assert do(folder, "apply", monkeypatch=monkeypatch) and there.said("job") == [notebook] and not there.said("import")  # nothing has changed: its tables are made again, and nothing is uploaded


@pytest.mark.parametrize("new_data", [False, True])
def test_the_pipeline_ends_with_the_star(tmp_path, monkeypatch, capsys, new_data):
    """After gold, and only if gold went well. If the project loads only what is new, its pipeline is the one of that guide, and the star goes at the end too."""
    folder, there, _ = star_of(tmp_path, monkeypatch, steps=build.STEPS)
    notebook, model, report = pieces(folder)
    if new_data:
        choices = incremental.propose(written(folder, "plan"))
        for name in ("plan", "state"):
            definitions.write(folder / f"{name}.json", written(folder, name) | {"incremental": choices})
    steps = lambda: json.loads(there.items["cafe_pipeline.DataPipeline"]["text"])["properties"]  # noqa: E731
    before = steps()["activities"]
    assert do(folder, "apply", monkeypatch=monkeypatch)
    after, state = steps(), written(folder, "state")
    assert there.said("import") == [notebook, model, report, "cafe_pipeline.DataPipeline"] and there.said("job") == [notebook]  # the pipeline, the last one: only if everything went well
    *others, last = after["activities"]
    assert [one["name"] for one in others] == [one["name"] for one in before] and last["dependsOn"] == [{"activity": others[-1]["name"], "dependencyConditions": ["Succeeded"]}] and last["typeProperties"]["notebookId"] == state["items"]["star_notebook"] and others[-1]["typeProperties"]["notebookId"] == state["items"]["gold_notebook"]
    assert (after.get("parameters") == {"full": {"type": "bool", "defaultValue": False}}) == new_data
    assert "There is no pipeline yet" not in capsys.readouterr().out


def test_the_star_goes_away_with_its_project(tmp_path, monkeypatch, capsys):
    """Fabric does not delete a notebook while a pipeline starts it: the pipeline goes before the notebook of the star, as it goes before the others."""
    folder, there, _ = star_of(tmp_path, monkeypatch, steps=build.STEPS)
    assert do(folder, "apply", monkeypatch=monkeypatch)
    capsys.readouterr()
    begin(monkeypatch, fabric.PATIENCE)
    monkeypatch.setattr(sys, "argv", ["remove.py", str(folder), "--yes"])
    remove.main()
    said = capsys.readouterr().out
    assert not there.items and said.index("cafe_pipeline.DataPipeline") < said.index(pieces(folder)[0]) < said.index("cafe_data.Lakehouse")


def test_a_pipeline_that_somebody_changed_stays_as_it_is(tmp_path, monkeypatch, capsys):
    folder, there, _ = star_of(tmp_path, monkeypatch, steps=build.STEPS)
    theirs = json.loads(there.items["cafe_pipeline.DataPipeline"]["text"])
    theirs["properties"]["description"] = "mine"
    there.items["cafe_pipeline.DataPipeline"]["text"] = json.dumps(theirs)
    assert do(folder, "apply", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert json.loads(there.items["cafe_pipeline.DataPipeline"]["text"]) == theirs and "NOTE: cafe_pipeline was changed by hand, and it was left as they have it: it does not make the tables of the star" in said


def test_going_back_to_a_version_from_before_the_star(say, tmp_path, monkeypatch, capsys):
    """The pipeline of that day does not make its tables. Today its numbers are still right, and after the next load they are the ones of before: it has to be said before that."""
    folder, there, _ = star_of(tmp_path, monkeypatch, steps=build.STEPS)
    pipeline, note = there.items["cafe_pipeline.DataPipeline"], "NOTE: the last time that this guide wrote or read cafe_pipeline, it did not make the tables of the star"
    assert "Version 1, saved" in say(folder, "save", "--message", "Before")
    assert do(folder, "apply", monkeypatch=monkeypatch)
    number = there.items[pieces(folder)[0]]["id"]
    for name in ("look", "check", "run"):
        capsys.readouterr()
        assert do(folder, name, monkeypatch=monkeypatch) and note not in capsys.readouterr().out
    assert number in pipeline["text"] and "saved: back to version 1" in say(folder, "back", "--to", "1") and number not in pipeline["text"]
    for name in ("look", "check", "run"):
        assert do(folder, name, monkeypatch=monkeypatch) and note in capsys.readouterr().out, name
    assert do(folder, "apply", monkeypatch=monkeypatch) and number in pipeline["text"]
    capsys.readouterr()
    assert do(folder, "look", monkeypatch=monkeypatch) and note not in capsys.readouterr().out


def test_without_the_files_of_the_pipeline_here(tmp_path, monkeypatch, capsys):
    """Somebody cleaned the folder fabric of this computer. The star is in Fabric, and its orders go on."""
    folder, there, _ = star_of(tmp_path, monkeypatch, steps=build.STEPS)
    assert do(folder, "apply", monkeypatch=monkeypatch)
    shutil.rmtree(folder / "fabric" / "cafe_pipeline.DataPipeline")
    for name in ("look", "check", "run", "apply"):
        capsys.readouterr()
        assert do(folder, name, monkeypatch=monkeypatch) and "it did not make the tables of the star" not in capsys.readouterr().out, name


def ends_well(folder, there, said, where):
    """After an apply that was left in the middle and done again: everything is there, once, and its numbers have been seen."""
    state = written(folder, "state")
    notebook, model, report = pieces(folder)
    assert not {"star_run", "star_left", "running", "creating", "creating_since", "writing"} & set(state), where
    assert set(there.items) == {f"{name}.{build.KINDS[kind]}" for kind, name in {**state["names"], "star_notebook": state["star"]["notebook"], "star_model": state["star"]["model"], "star_report": state["star"]["report"]}.items() if kind in state["items"]} and {notebook, model, report} <= set(there.items), where
    assert {kind: number for kind, number in state["items"].items()} == {kind: there.items[f"{state['names'].get(kind) or state['star'][kind.removeprefix('star_')]}.{build.KINDS[kind]}"]["id"] for kind in state["items"]}, where
    assert len(there.runs[there.items[notebook]["id"]]) == 1 == sum(map(len, there.runs.values())), where  # one run, and not two
    assert there.items[notebook]["id"] in there.items["cafe_pipeline.DataPipeline"]["text"] and set(star.named_in(written(folder, "plan"))) <= {name.partition(".")[2] for name in state["tables"]}, where
    assert "NO, something is wrong" not in said and said.count("Match: yes") == 6, where


@pytest.mark.parametrize("how", ["before", "after", "late"])
def test_apply_cut_at_any_moment(tmp_path, monkeypatch, capsys, how):
    folder, there, _ = star_of(tmp_path, monkeypatch, steps=build.STEPS)
    for said, where in every_cut(folder, there, how, lambda: do(folder, "apply", monkeypatch=monkeypatch), monkeypatch, capsys):
        ends_well(folder, there, said, where)


def test_apply_without_time(tmp_path, monkeypatch, capsys):
    folder, there, _ = star_of(tmp_path, monkeypatch, steps=build.STEPS)
    monkeypatch.setattr(star, "time_left", lambda: build.time_left())
    for first, said, where in every_end(folder, there, lambda: order(folder, "apply", monkeypatch=monkeypatch), monkeypatch, capsys):
        ends_well(folder, there, said, where)


def stopped(folder, name, *more, monkeypatch):
    """Why an order did not go on."""
    with pytest.raises(SystemExit) as ending:
        order(folder, name, *more, monkeypatch=monkeypatch)
    return str(ending.value.code)


def test_the_two_models_have_to_say_the_same(tmp_path, monkeypatch, capsys):
    """If not, the pipeline is not touched, and nobody is told that it is finished. When they do, it goes on from there, without making the tables again."""
    folder, there, models = star_of(tmp_path, monkeypatch, steps=build.STEPS)
    notebook, model, report = pieces(folder)
    models.wrong = "Unidades"
    why = stopped(folder, "apply", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "the two models do not say the same" in why and "NO, something is wrong" in said and "WHO SEES IT" not in said and there.said("import") == [notebook, model]
    for name in ("run", "check"):
        assert "the last apply was cut before it ended. Do apply again" in stopped(folder, name, monkeypatch=monkeypatch)
    assert do(folder, "look", monkeypatch=monkeypatch) and "next step: apply again" in capsys.readouterr().out
    models.wrong = None
    assert do(folder, "apply", monkeypatch=monkeypatch) and there.said("import") == [notebook, model, report, "cafe_pipeline.DataPipeline"] and there.said("job") == [notebook]


@pytest.mark.parametrize("change, said", [({"totals": {"total_ventas": 1, "total_unidades": 8932, "total_lineas_de_venta": 370}}, "the tables of the star do not add up to what silver has. The model was not touched"),
                                          ({"rows_added_by_the_joins": 3}, "the joins repeated 3 rows, and the totals would be wrong")])
def test_tables_that_do_not_add_up_stop_before_the_model(tmp_path, monkeypatch, capsys, change, said):
    folder, there, _ = star_of(tmp_path, monkeypatch)
    right, notebook = there.leaves["star"], pieces(folder)[0]
    there.leaves["star"] = right | change
    assert said in stopped(folder, "apply", monkeypatch=monkeypatch) and there.said("import") == [notebook]
    there.leaves["star"] = right
    assert do(folder, "apply", monkeypatch=monkeypatch) and there.said("job") == [notebook] * 2  # the numbers of that run are not good for anything: it is made again


@pytest.mark.parametrize("late", [3, 0])
def test_the_tables_that_have_just_been_made_take_some_minutes(tmp_path, monkeypatch, capsys, late):
    """In a lakehouse, a model does not see a new table at once. late: how many times it answers that, and 0 is always."""
    folder, there, _ = star_of(tmp_path, monkeypatch)
    now, api, answers = fabric.time.time, there.api, []
    monkeypatch.setattr(fabric.time, "time", lambda: now() + there.clock)

    def answer(audience, path):
        if "$top=1" in path and (not late or len(answers) < late):
            answers.append(there.clock)
            return {"value": [{"status": "Failed", "serviceExceptionJson": json.dumps({"errorDescription": "one or multiple source tables either do not exist or access was denied."})}]}
        return api(audience, path)
    monkeypatch.setattr(there, "api", answer)
    if late:
        assert do(folder, "apply", monkeypatch=monkeypatch) and capsys.readouterr().out.count(build.NOT_YET) == late
        assert "unseen" not in json.loads((folder / "state.json").read_text(encoding="utf-8"))
        return
    for _ in range(8):
        said = stopped(folder, "apply", monkeypatch=monkeypatch)
        if "could not read its tables" in said:
            break
    assert "could not read its tables" in said and "The tables are made. Do this again" in said and answers[-1] - answers[0] >= build.COPY_TAKES - 60
    monkeypatch.setattr(there, "api", api)
    assert do(folder, "apply", monkeypatch=monkeypatch)


def test_a_notebook_that_fails(tmp_path, monkeypatch, capsys):
    folder, there, _ = star_of(tmp_path, monkeypatch)
    notebook, model, report = pieces(folder)
    there.story = ["InProgress", "Failed"]

    def fails(audience, path, api=there.api):
        there.checks["error_star.txt"] = "AssertionError: dim_productos would have 1 rows with an empty or a repeated key"  # what the notebook leaves written
        return api(audience, path)
    with monkeypatch.context() as now:
        now.setattr(there, "api", fails)
        assert f"{notebook.rpartition('.')[0]} did not finish well.\nReason in star: AssertionError: dim_productos would have 1 rows" in stopped(folder, "apply", monkeypatch=monkeypatch) and there.said("import") == [notebook]
    there.story, right = ["Completed"], there.leaves.pop("star")  # it ends, and it does not say what it counted
    assert "ended without leaving its numbers" in stopped(folder, "apply", monkeypatch=monkeypatch) and there.said("import") == [notebook]
    there.leaves["star"] = right
    assert do(folder, "apply", monkeypatch=monkeypatch) and there.said("import") == [notebook, model, report] and there.said("job") == [notebook] * 3


def test_nothing_is_made_while_something_loads(tmp_path, monkeypatch, capsys):
    """Silver changes under it. And a run of its own notebook that this guide did not start can be of somebody there."""
    folder, there, _ = star_of(tmp_path, monkeypatch, steps=build.STEPS)
    number = there.running("cafe_pipeline.DataPipeline")
    assert "cafe_pipeline is running now in Fabric, and it changes the tables that the star is made from. Nothing was changed" in stopped(folder, "apply", monkeypatch=monkeypatch) and not there.orders and "star_left" not in written(folder, "state")
    there.runs.clear()
    assert do(folder, "apply", monkeypatch=monkeypatch) and number
    there.runs.clear()
    there.orders.clear()
    notebook = pieces(folder)[0]
    there.running(notebook)
    assert "is running now in Fabric, and this guide did not start it" in stopped(folder, "run", monkeypatch=monkeypatch) and not there.orders


def test_run(tmp_path, monkeypatch, capsys):
    """After a load, when there is no pipeline: only its tables."""
    folder, there, _ = star_of(tmp_path, monkeypatch)
    assert "the star is not in Fabric yet. Do draft, plan and apply first" in stopped(folder, "run", monkeypatch=monkeypatch)
    assert do(folder, "apply", monkeypatch=monkeypatch)
    there.orders.clear()
    capsys.readouterr()
    assert do(folder, "run", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert there.said("job") == [pieces(folder)[0]] and not there.said("import") and said.count("Match: yes") == 6 and "NOTE" not in said and "star_run" not in written(folder, "state")
    plan = written(folder, "plan")
    plan["star"]["compare"] = ["previous"]
    definitions.write(folder / "plan.json", plan)
    assert do(folder, "run", monkeypatch=monkeypatch) and "NOTE: plan.json has other choices for the star, and they are not in Fabric yet" in capsys.readouterr().out


def test_gold_changes_after_the_star(tmp_path, monkeypatch, capsys):
    """They take a total away, or work one out in another way. The star still has the ones of before: its orders say it, instead of asking the model for what it does not have, or saying that everything is the same."""
    folder, there, _ = star_of(tmp_path, monkeypatch, steps=build.STEPS)
    assert do(folder, "apply", monkeypatch=monkeypatch)
    notebook, model, report = pieces(folder)
    old = "plan.json has other totals or other columns since cafe_modelo_estrella was made, and the star still has the ones of before."
    capsys.readouterr()
    assert do(folder, "look", monkeypatch=monkeypatch) and old not in (said := capsys.readouterr().out) and "check, to see each new total" in said
    plan, state = written(folder, "plan"), written(folder, "state")
    assert plan["gold"]["measures"].pop(1)["name"] == "Unidades" and b"measure 'Unidades'" in there.items[model]["sent"]["definition/tables/Ventas.tmdl"]
    definitions.write(folder / "plan.json", plan)
    there.orders.clear()
    for name in ("run", "check"):  # it is only in the plan
        assert f"{old} Nothing was done. Before doing plan and apply again: the step 'gold' of the new-project guide (/fabric-starter:new-project) goes first, again" in stopped(folder, name, monkeypatch=monkeypatch)
    definitions.write(folder / "state.json", state | {"made": {step: build.made_of(plan, step) for step in state["made"]}})  # and now they have done gold, the model and the report
    for name in ("run", "check"):
        assert f"{old} Nothing was done. Do plan and, with their yes, apply again." in stopped(folder, name, monkeypatch=monkeypatch)
    capsys.readouterr()
    assert do(folder, "look", monkeypatch=monkeypatch) and f"NOTE: {old}" in (said := capsys.readouterr().out) and "next step: plan, and with their yes apply again" in said and not there.orders
    assert do(folder, "plan", monkeypatch=monkeypatch) and do(folder, "apply", monkeypatch=monkeypatch)
    assert there.said("import") == [notebook, model, report] and "total_unidades" not in there.items[notebook]["text"] and b"Unidades" not in there.items[model]["sent"]["definition/tables/Ventas.tmdl"]
    assert do(folder, "run", monkeypatch=monkeypatch) and do(folder, "check", monkeypatch=monkeypatch)


# ---------------------------------------------------------------- who sees what

RULES = {"roles": [{"name": "Cocina", "column": "categoria", "values": ["Comida"], "hide": ["Ventas"]}, {"name": "Dirección", "column": None, "values": [], "hide": []}], "describe": {"table": "Las ventas de cada día", "columns": {"categoria": "Comida o bebida"}, "measures": {"Ventas": "Lo que se cobra"}}}


def roles_in(there, model):
    """The roles that a model was uploaded with, without its spaces: {name of the role: its text}."""
    return {re.match("role '(.+)'", text := content.decode("utf-8")).group(1): " ".join(text.split()) for path, content in there.items[model]["sent"].items() if path.startswith("definition/roles/")}


def test_the_roles_are_born_with_the_star(tmp_path, monkeypatch, capsys):
    """The kitchen sees only the food, and no sales, as in the usual model. Its column is in another table now, and so is what it cannot see."""
    folder, there, _ = star_of(tmp_path, monkeypatch, rules=RULES)
    said = capsys.readouterr().out
    assert "Nace con los mismos roles que el modelo de siempre: Cocina y Dirección" in said and not there.orders
    assert "NOTE: the role Cocina does not see Ventas, so in this report its people would find an error in: Ventas, último mes, " in said.rpartition("The plan is ready")[0]  # before their yes: after it, it is already made
    assert do(folder, "apply", monkeypatch=monkeypatch)
    model, said = pieces(folder)[1], capsys.readouterr().out
    assert roles_in(there, model) == {"Dirección": "role 'Dirección' modelPermission: read",
                                      "Cocina": "role 'Cocina' modelPermission: read tablePermission 'Productos' = 'Productos'[Categoría] = \"Comida\" tablePermission 'Ventas' columnPermission 'total_ventas' metadataPermission: none"}
    assert "**Las personas.** cafe_modelo_estrella tiene los roles Cocina y Dirección, y quien no esté en ninguno no ve nada" in said and written(folder, "state")["star_rules"] == {"roles": RULES["roles"], "describe": RULES["describe"]}
    text = there.items[model]["sent"]["definition/tables/Ventas.tmdl"].decode("utf-8")
    assert text.startswith("/// Las ventas de cada día\ntable 'Ventas'") and "\t/// Lo que se cobra\n\tmeasure 'Ventas' = SUM('Ventas'[total_ventas])" in text and "\t/// Comida o bebida\n\tcolumn 'Categoría'" in there.items[model]["sent"]["definition/tables/Productos.tmdl"].decode("utf-8")
    for name in ("plan", "state"):  # what the data-rules guide leaves when somebody changes who sees what
        about = written(folder, name)
        about["rules"]["roles"][0]["values"] = ["Bebida"]
        if name == "state":
            about["made"]["model"] = build.made_of(written(folder, "plan"), "model")
        definitions.write(folder / f"{name}.json", about)
    for name in ("look", "check", "run"):
        assert do(folder, name, monkeypatch=monkeypatch) and "WARNING: who sees what, or what each thing is, has changed in the usual model, and cafe_modelo_estrella still has what there was before. Remake the star: do apply again" in capsys.readouterr().out, name
    assert do(folder, "apply", monkeypatch=monkeypatch) and "[Categoría] = \"Bebida\"" in roles_in(there, model)["Cocina"]
    capsys.readouterr()
    assert do(folder, "look", monkeypatch=monkeypatch) and "WARNING" not in capsys.readouterr().out


@pytest.mark.parametrize("role", [{"hide": ["mes"]}, {"hide": ["fecha"]}, {"column": "familia", "values": ["x"]}])
def test_a_role_that_cannot_go_leaves_no_star(tmp_path, monkeypatch, capsys, role):
    """It would come without it, and somebody would see there what they cannot see here. Also if nothing before had seen it: the model itself is not written."""
    folder, there, _ = star_of(tmp_path, monkeypatch)
    for name in ("plan", "state"):
        definitions.write(folder / f"{name}.json", written(folder, name) | {"rules": {"roles": [{"name": "Cocina", "column": None, "values": [], "hide": []} | role]}})
    why = stopped(folder, "apply", monkeypatch=monkeypatch)
    assert "the plan is not ready" in why and re.search("FIX: The role '?Cocina'? ", why) and not there.orders
    monkeypatch.setattr(star, "obstacles", lambda project: [])
    monkeypatch.setattr(build, "validate", lambda plan: [])
    assert "the model in a star was not made, because it would let people see more than the usual one. The role Cocina" in stopped(folder, "apply", monkeypatch=monkeypatch) and there.said("import") == [pieces(folder)[0]]


def test_the_roles_that_somebody_changed_in_fabric(tmp_path, monkeypatch, capsys):
    """The star is born with the ones of the plan, so it asks first which ones are right. Another change in that model has nothing to do with it, although Fabric writes the roles in its own way."""
    folder, there, _ = star_of(tmp_path, monkeypatch, rules={"roles": RULES["roles"][:1]})
    files = there.items["cafe_model.SemanticModel"]["files"]
    [role] = [path for path in files if path.startswith("definition/roles/")]
    [table] = [path for path in files if path.startswith("definition/tables/")]
    files[table] += "\n\tmeasure Media = 1\n".encode("utf-8")
    files[role] = "role Cocina\n\tmodelPermission: read\n\n\ttablePermission ventas_resumen = 'ventas_resumen'[Categoría] = \"Comida\"\n\n\t\tcolumnPermission total_ventas = none\n\n\tmember somebody@example.com\n\n".encode("utf-8")  # as the library of Microsoft writes the same role
    assert do(folder, "apply", monkeypatch=monkeypatch)
    files[role] = files[role].replace(b"Comida", b"Bebida")
    there.orders.clear()
    why = stopped(folder, "apply", monkeypatch=monkeypatch)
    assert "somebody changed in Fabric the roles of cafe_model, after this guide wrote them, and the star would come with the ones of the plan. Nothing was changed. ASK which ones are right" in why and not there.orders
    assert do(folder, "apply", "--replace", monkeypatch=monkeypatch) and "[Categoría] = \"Comida\"" in roles_in(there, pieces(folder)[1])["Cocina"] and "somebody@example.com" not in "".join(file.read_text(encoding="utf-8") for file in folder.rglob("*") if file.is_file())


def test_a_list_of_people_that_came_after_the_star(tmp_path, monkeypatch, capsys):
    """Another guide puts it in the usual model. The star cannot have it, and it goes on showing everything: that is what has to be said, and not only that there is no star."""
    folder, there, _ = star_of(tmp_path, monkeypatch)
    assert do(folder, "apply", monkeypatch=monkeypatch)
    for name in ("plan", "state"):
        definitions.write(folder / f"{name}.json", written(folder, name) | {"rules": {"by_person": {"column": "categoria", "table": "quien_ve_que", "role": "Personas"}}})
    monkeypatch.setattr(build, "validate", lambda plan: [])
    there.orders.clear()
    capsys.readouterr()
    assert do(folder, "look", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "- Each person sees only their part, by a list of people" in said and "cafe_modelo_estrella still has what there was before. This guide cannot put it there. Until it can, nobody else should open it" in said and "Do apply again" not in said
    assert "Each person sees only their part" in stopped(folder, "apply", monkeypatch=monkeypatch) and not there.orders


# ---------------------------------------------------------------- what is of somebody else, and the pieces of the other guides

def test_what_somebody_changed_in_its_pieces_is_not_lost(tmp_path, monkeypatch, capsys):
    folder, there, _ = star_of(tmp_path, monkeypatch)
    assert do(folder, "apply", monkeypatch=monkeypatch)
    notebook, model, _ = pieces(folder)
    there.orders.clear()
    there.items[model]["files"]["definition/tables/Ventas.tmdl"] += b"\n\tmeasure Mine = 1\n"
    assert "cafe_modelo_estrella was changed in Fabric, after this guide wrote it. Nothing was changed now" in stopped(folder, "apply", monkeypatch=monkeypatch) and not there.orders
    capsys.readouterr()
    assert do(folder, "apply", "--replace", monkeypatch=monkeypatch) and there.said("import") == [model]
    [copy] = (folder / "copies").iterdir()
    assert f"A copy of how it was is in {copy}" in capsys.readouterr().out and "measure Mine = 1" in (copy / "definition/tables/Ventas.tmdl").read_text(encoding="utf-8")
    there.orders.clear()
    there.items[notebook]["text"] += "# mine\n"
    for more in ([], ["--replace"]):  # a notebook that they changed in Fabric comes to this computer, and here it is theirs
        assert f"the files of the star were changed by hand, and this has to write them again: {folder / 'fabric' / notebook}. Nothing was changed in Fabric" in stopped(folder, "apply", *more, monkeypatch=monkeypatch) and not there.orders
    assert (folder / "fabric" / notebook / "notebook-content.py").read_text(encoding="utf-8").endswith("# mine\n")
    assert do(folder, "run", monkeypatch=monkeypatch) and there.said("job") == [notebook] and not there.said("import")  # and with their change, it runs
    shutil.rmtree(folder / "fabric" / notebook)
    assert do(folder, "apply", monkeypatch=monkeypatch) and there.said("import") == [notebook] and "# mine" not in there.items[notebook]["text"]


def test_in_a_lakehouse_that_was_there_before(tmp_path, monkeypatch, capsys):
    """A table with the same name, which the project did not make, is not touched. The ones of the star are written down before they are made: they go away with the project, and nothing else does."""
    folder, there, _ = star_of(tmp_path, monkeypatch, to="mine.Lakehouse")
    place, before = "w.Workspace/mine.Lakehouse/Tables/gold", written(folder, "state")["tables"]
    there.there |= {place: True, f"{place}/fact_ventas": True}
    assert "mine already has gold.fact_ventas, and this project did not make it. Nothing was changed. Choose another name in star.tables, in plan.json." in stopped(folder, "apply", monkeypatch=monkeypatch)
    assert not there.orders and written(folder, "state")["tables"] == before == ["gold.ventas_resumen"]
    plan = written(folder, "plan")
    plan["star"]["tables"]["fact"] = "fact_ventas_cafe"
    definitions.write(folder / "plan.json", plan)
    assert do(folder, "apply", monkeypatch=monkeypatch)
    ours = ["ventas_resumen", "dim_productos", "dim_calendario", "fact_ventas_cafe"]
    assert written(folder, "state")["tables"] == [f"gold.{name}" for name in ours] and "entityName: fact_ventas_cafe" in there.items[pieces(folder)[1]]["sent"]["definition/tables/Ventas.tmdl"].decode("utf-8")
    there.there |= {f"{place}/{name}": True for name in ours}
    there.orders.clear()
    capsys.readouterr()
    deletes(folder, monkeypatch)
    said = capsys.readouterr().out
    assert all(f"w.Workspace/{name}" in said for name in pieces(folder)[:2]) and "gold.dim_calendario, gold.fact_ventas_cafe, inside w.Workspace/mine.Lakehouse. The rest of it is not touched" in said and not there.orders
    deletes(folder, monkeypatch, "--yes")
    assert [name for name in there.said("rm") if "/Tables/" in name] == [f"mine.Lakehouse/Tables/gold/{name}" for name in ours] and list(there.items) == ["mine.Lakehouse"]


def test_the_report_of_several_pages(tmp_path, monkeypatch, capsys):
    """It comes after the numbers of the model are right, and it reads that model."""
    folder, there, models = star_of(tmp_path, monkeypatch, steps=build.STEPS)
    assert do(folder, "plan", monkeypatch=monkeypatch) and "| cafe_informe_estrella | El informe de este modelo, con varias páginas |" in capsys.readouterr().out
    notebook, model, report = pieces(folder)
    models.wrong = "Ventas"
    assert "The report and the pipeline were not touched" in stopped(folder, "apply", monkeypatch=monkeypatch) and there.said("import") == [notebook, model]
    models.wrong = None
    assert do(folder, "apply", monkeypatch=monkeypatch) and there.said("import") == [notebook, model, report, "cafe_pipeline.DataPipeline"]
    assert there.items[model]["id"] in there.items[report]["sent"]["definition.pbir"].decode("utf-8") and f"reports/{there.items[report]['id']}" in capsys.readouterr().out


def test_the_whole_guide_with_another_example(tmp_path, monkeypatch, capsys):
    """The clinic, with everything that the coffee shop does not have, and with the two things that have to be asked for."""
    folder, there, _ = clinic_star(tmp_path, monkeypatch, "--by-choice", "--period")
    capsys.readouterr()
    assert do(folder, "apply", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "NOTE: 2 of visitas_del_dia have no match in medicos. They are not lost: in gold.dim_medicos there is one more row for them, (sin dato)" in said and said.count("Match: yes") == 4 and "NO, something is wrong" not in said
    assert do(folder, "check", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert said.count("Match: yes") == 2 * 5 + 2 + 4 * 2 * 3 and "NO, something is wrong" not in said
    assert [line for line in said.splitlines() if line.startswith("BY ")] == ["BY Nombre medico", "BY Especialidad", "BY Planta", "BY Tipo d'urgencia"] and "| (sin dato) | 3,3 | 7,79 % | 3 |" in said


# ---------------------------------------------------------------- what is written in the model, word for word

LAST = "VAR __last = CALCULATE(MAX('Calendario'[Fecha]), REMOVEFILTERS(), 'Calendario'[Con datos] = 1)\n"
FIRST = "VAR __first = CALCULATE(MIN('Calendario'[Fecha]), REMOVEFILTERS(), 'Calendario'[Con datos] = 1)\n"
BEFORE = FIRST + LAST + "VAR __known = FILTER(VALUES('Calendario'[Fecha]), NOT ISBLANK('Calendario'[Fecha]) && 'Calendario'[Fecha] <= __last)\nVAR __before = DATEADD(__known, -1, MONTH)\n"
COMPARABLE = "HASONEVALUE('Calendario'[Año y mes]) && __first <= MINX(__before, 'Calendario'[Fecha]) + 6"
DAX = {"Ventas": "SUM('Ventas'[total_ventas])",
       "Ventas, mes anterior": f"{BEFORE}RETURN\n\tIF({COMPARABLE}, CALCULATE([Ventas], __before))",
       "Ventas, cambio": "VAR __now = [Ventas]\nVAR __before = [Ventas, mes anterior]\nRETURN\n\tIF(NOT ISBLANK(__now) && NOT ISBLANK(__before), DIVIDE(__now - __before, ABS(__before)))",
       "Ventas, en el año": LAST + "VAR __from = MIN('Calendario'[Fecha])\nRETURN\n\tIF(NOT ISBLANK(__from) && __from <= __last, TOTALYTD([Ventas], 'Calendario'[Fecha]))",
       "Ventas, media de 7 días": LAST + "VAR __until = MAX('Calendario'[Fecha])\nVAR __shown = MIN(__until, __last)\nRETURN\n\tIF(NOT ISBLANK(__until) && NOT ISBLANK([Ventas]), CALCULATE(DIVIDE([Ventas], CALCULATE(COUNTROWS('Calendario'), 'Calendario'[Con datos] = 1)), DATESINPERIOD('Calendario'[Fecha], __shown, -7, DAY)))",
       "Ventas, parte del total": "DIVIDE([Ventas], CALCULATE([Ventas], ALLSELECTED()))",
       "Ventas, puesto": "IF(\n\tNOT ISBLANK([Ventas]),\n\tSWITCH(\n\t\tTRUE(),\n\t\tISINSCOPE('Productos'[Producto]), RANKX(FILTER(ALLSELECTED('Productos'[Producto]), NOT ISBLANK([Ventas])), ROUND([Ventas], 6), , DESC, DENSE),\n"
                         "\t\tISINSCOPE('Productos'[Categoría]), RANKX(FILTER(ALLSELECTED('Productos'[Categoría]), NOT ISBLANK([Ventas])), ROUND([Ventas], 6), , DESC, DENSE)\n\t)\n)"}


def test_the_dax_of_each_total(tmp_path, monkeypatch):
    """Nothing here can run DAX. These are the formulas that somebody read one by one, with what Microsoft says of each function: if one changes, it has to be read again, and tried in Fabric."""
    plan = the_plan(tmp_path, monkeypatch)
    found = star.totals_in(plan)
    assert {one["name"]: "\n".join(one["dax"]) for one in found[:7]} == DAX
    assert [one["format"] for one in found[:14]] == ["#,0.00", "#,0.00", "+0.0%;-0.0%;0.0%", "#,0.00", "#,0.00", "0.0%", "#,0", "#,0", "#,0", "+0.0%;-0.0%;0.0%", "#,0", "#,0.0", "0.0%", "#,0"]
    assert [one["folder"] for one in found[:8]] == ["", *["Ventas"] * 6, ""]
    for one in found[7:]:  # and the other totals, the same with their name
        name = one["folder"] or one["name"]
        assert "\n".join(one["dax"]) == DAX[one["name"].replace(name, "Ventas", 1)].replace("[Ventas", f"[{name}").replace("total_ventas", {"Unidades": "total_unidades", "Líneas de venta": "total_lineas_de_venta"}[name]), one["name"]


def test_a_role_reads_no_name_of_what_it_cannot_see(tmp_path, monkeypatch):
    """What it sees is in one table, and the names are in others: with only its own filter, whoever sees the light cases would read there the name of every doctor. In the usual model it was one table, and they did not."""
    plan = clinic(tmp_path, monkeypatch) | {"rules": {"roles": [{"name": "Leves", "column": "tipo_d_urgencia", "values": ["Leve"], "hide": ["Cobrado", "planta"]}, {"name": "Enero", "column": "mes", "values": ["2026-01"], "hide": []},
                                                                {"name": "Todo", "column": None, "values": [], "hide": ["especialidad"]}]}}
    lines = {name: [line.strip() for line in text.splitlines() if line.strip()] for name, text in star.role_files(plan).items()}
    closed_key = lambda name: [f"columnPermission '{name}'", "metadataPermission: none"]
    light, january = "'Visitas del dia'[Tipo d'urgencia] = \"Leve\"", "'Calendario'[Año y mes] = \"2026-01\""
    assert lines == {"leves": ["role 'Leves'", "modelPermission: read", f"tablePermission 'Medicos' = NOT ISEMPTY(CALCULATETABLE('Visitas del dia', {light}))", f"tablePermission 'Salas' = NOT ISEMPTY(CALCULATETABLE('Visitas del dia', {light}))", "columnPermission 'Planta'", "metadataPermission: none", *closed_key("clave_salas"),
                               f"tablePermission 'Visitas del dia' = {light}", "columnPermission 'total_cobrado'", "metadataPermission: none", *closed_key("clave_salas")],
                     "enero": ["role 'Enero'", "modelPermission: read", *(f"tablePermission '{table}' = NOT ISEMPTY(CALCULATETABLE('Visitas del dia', {january}))" for table in ("Medicos", "Salas")), f"tablePermission 'Calendario' = {january}"],
                     "todo": ["role 'Todo'", "modelPermission: read", "tablePermission 'Medicos'", "columnPermission 'Especialidad'", "metadataPermission: none", *closed_key("clave_medicos"), "tablePermission 'Visitas del dia'", *closed_key("clave_medicos")]}  # with its key, whoever writes questions could still tell them apart
    assert [group["column"] for group in star.fields(plan)["groups"]] == ["Nombre medico", "Especialidad", "Planta", "Tipo d'urgencia"]  # they are in the model
    asked = "\n".join(line for total in star.totals_in(plan) for line in total["dax"])
    assert "[Nombre medico]" in asked and "[Especialidad]" not in asked and "[Planta]" not in asked  # and no total names a column that somebody cannot see: for them, it would be an error


def test_what_a_person_finds_in_the_model(tmp_path, monkeypatch):
    """No key and no number to add up by hand: only what a chart goes by, and the totals. The months in their order, and a calendar that Power BI takes as one."""
    plan = the_plan(tmp_path, monkeypatch) | {"rules": RULES}
    plan["star"] = star.propose(plan, choice=True, period=True)
    star.model(plan, {"workspace_id": "W", "destination": DESTINATIONS["lakehouse"]}, tmp_path / "model")
    texts = {path.stem: path.read_text(encoding="utf-8") for path in (tmp_path / "model/definition/tables").glob("*.tmdl")}
    columns = {name: re.findall(r"^\tcolumn '(.+)'\n((?:\t\t.*\n|\n(?=\t\t))*)", text, re.M) for name, text in texts.items()}
    assert {name: [column for column, about in found if "isHidden" not in about] for name, found in columns.items()} == {"Ventas": [], "Productos": ["Producto", "Categoría"], "Calendario": ["Fecha", "Año", "Año y mes", "Mes"], "Ver por": ["Ver por"], "Periodo": ["Periodo"]}
    assert "\tdataCategory: Time\n" in texts["Calendario"] and all("dataCategory" not in text for name, text in texts.items() if name != "Calendario")
    assert {name: [column for column, about in found if "\t\tisKey\n" in about] for name, found in columns.items() if name in ("Ventas", "Productos", "Calendario")} == {"Ventas": [], "Productos": ["clave_productos"], "Calendario": ["Fecha"]}
    assert "sortByColumn: 'Número de mes'" in dict(columns["Calendario"])["Mes"] and texts["Calendario"].count("sortByColumn") == 1 and all("summarizeBy: none" in about for found in columns.values() for _, about in found)
    period, words = texts["Periodo"], (tmp_path / "model/definition/model.tmdl").read_text(encoding="utf-8")
    assert re.findall(r"calculationItem '(.+)' =", period) == ["Ahora", "Mes anterior", "Cambio"] and period.count("DATEADD(__known, -1, MONTH)") == 2 and period.count('formatStringDefinition = "0.0%"') == 1 and "\tdiscourageImplicitMeasures\n" in words
    assert '("Producto", NAMEOF(\'Productos\'[Producto]), 0),' in texts["Ver por"] and '("Año y mes", NAMEOF(\'Calendario\'[Año y mes]), 2)' in texts["Ver por"] and '"kind": 2' in texts["Ver por"]


# ---------------------------------------------------------------- the names inside the DAX, and the guide that Claude reads

def test_every_name_in_the_dax_is_in_the_model(tmp_path, monkeypatch):
    """The library of Microsoft reads the files of a model, and it does not look inside the DAX: a column with another name is only seen when somebody opens the report."""
    (tmp_path / "chain").mkdir()
    rules = {"roles": [{"name": "L'équipe", "column": "tipo_d_urgencia", "values": ["Leve"], "hide": []}, {"name": "Huesos", "column": "especialidad", "values": ["Huesos", "Piel"], "hide": ["planta", "Cobrado"]}]}
    plans = [the_plan(tmp_path, monkeypatch) | {"rules": RULES}, clinic(tmp_path, monkeypatch) | {"rules": rules}, draft(tmp_path / "chain", monkeypatch, chain(tmp_path / "chain"), "--lang", "en", "--by", "date", "category_name", "product_name", "--total", "Sales=units * price", "Lines=count")]
    for number, plan in enumerate(plans):
        plan["star"] = star.propose(plan, choice=True, period=True)
        assert build.validate(plan) == [], build.validate(plan)
        folder = tmp_path / f"model{number}"
        star.model(plan, {"workspace_id": "W", "destination": DESTINATIONS["lakehouse"]}, folder)
        there, totals = {}, set()
        for path in (folder / "definition/tables").glob("*.tmdl"):
            text = path.read_text(encoding="utf-8")
            there[re.search("^table '(.+)'$", text, re.M).group(1).replace("''", "'")] = {name.replace("''", "'") for name in re.findall("^\tcolumn '(.+)'$", text, re.M)}
            totals |= {name.replace("''", "'") for name in re.findall("^\tmeasure '(.+)' =", text, re.M)}
        names, written_ones = star.fields(plan), star.totals_in(plan)
        assert {one["name"] for one in written_ones} == totals == {value for measure in names["measures"] for one, value in measure.items() if one in ("name", *COMPARED)} - {None}
        dax = ["\n".join(one["dax"]) for one in written_ones] + [star.period_file(plan, names["period"]["table"]).partition("\tcolumn ")[0], star.choice_file(plan, names["choice"]["table"]).partition("source =")[2], *star.role_files(plan).values()]
        for piece in dax:
            for table, column in re.findall(r"'((?:[^']|'')+)'\[((?:[^\]]|\]\])+)\]", piece):
                assert column.replace("]]", "]") in there[table.replace("''", "'")], (table, column)
            assert set(re.findall(r"(?<!')\[([^\]]+)\]", piece)) <= totals, piece  # without a table before it, it is a total
            assert set(re.findall(r"\b__\w+", piece)) == set(re.findall(r"VAR (__\w+) =", piece)), piece  # and no name is used without giving it, or given for nothing
            plain = re.sub(r'"[^"]*"', "", piece)
            assert plain.count("(") == plain.count(")") and plain.count("{") == plain.count("}"), piece
        hidden = {column for role in plan.get("rules", {}).get("roles", []) for column in role["hide"]}
        joined = (folder / "definition/relationships.tmdl").read_text(encoding="utf-8")
        assert all(column in there[table] for table, column in re.findall(r"Column: '([^']+)'\.'([^']+)'", joined)) and joined.count("relationship ") == len(star.tables(plan)["dims"]) + 1
        assert hidden or not list(folder.glob("definition/roles/*"))


GUIDE = pathlib.Path(__file__).resolve().parents[1] / "skills" / "better-model"


def test_the_guide_only_says_what_the_script_does(monkeypatch, capsys):
    """Each order and each option that it writes exists, and none is missing. It waits for a slow order with the words of all the guides, and only what this script does is allowed without asking."""
    guide, care = ((folder / "SKILL.md").read_text(encoding="utf-8") for folder in (GUIDE, GUIDE.parent / "table-care"))
    waits = lambda text: next(line for line in text.splitlines() if line.startswith("Run it exactly like that"))  # noqa: E731
    assert waits(guide) == waits(care) and len(re.search("^description: (.*)$", guide, re.M).group(1)) <= 1024 and re.findall("^name: (.+)$", guide, re.M) == ["better-model"]
    assert re.search("^allowed-tools: (.+)$", guide, re.M).group(1) == ", ".join(f'{tool}(python "${{CLAUDE_SKILL_DIR}}/scripts/better_model.py" *)' for tool in ("Bash", "PowerShell"))
    options = {}
    for name in ("look", "draft", "plan", "apply", "check", "run"):
        monkeypatch.setattr(sys, "argv", ["star.py", name, "--help"])
        with pytest.raises(SystemExit):
            star.main()
        options[name] = set(re.findall(r"--[a-z-]+", capsys.readouterr().out)) - {"--help"}
    said = re.findall(r'(?:`|better_model\.py )([a-z]+) "<project folder>"([^`\n]*)', guide)
    assert {name for name, _ in said} == set(options) and all(set(re.findall(r"--[a-z-]+", more)) <= options[name] for name, more in said) and set().union(*options.values()) <= set(re.findall(r"--[a-z-]+", guide))
    assert f"[--compare {' '.join(star.COMPARE)}]" in guide and all((GUIDE / other).resolve().is_file() for other in re.findall(r'\$\{CLAUDE_SKILL_DIR\}/(\S+?\.py)"', guide)) and set(re.findall(r"/fabric-starter:([\w-]+)", guide)) <= {folder.name for folder in GUIDE.parent.iterdir()}


def test_the_launcher_opens_the_script():
    """As a program of its own, as Claude runs it."""
    done = subprocess.run([sys.executable, "-X", "utf8", str(GUIDE / "scripts" / "better_model.py"), "--help"], capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0 and "star.py apply FOLDER" in done.stdout and not done.stderr


def stage(lang, number):
    """A stage of the guide, from its title to the next one."""
    text = (build.EXAMPLE.parents[2] / f"guide/{lang}.md").read_text(encoding="utf-8")
    start = text.index(f"\n## {number}. ") + 1
    return text[start:text.index("\n## ", start)]


def tables_in(said):
    """The tables that a command prints, each one whole."""
    return [found[0].strip() for found in re.finditer(r"(?:^\|.*\n)+", said, re.M)]


@pytest.mark.parametrize("lang", ["es", "en"])
def test_the_guide_shows_what_the_person_sees(tmp_path, monkeypatch, capsys, lang):
    """Stage 11: its questions, its new totals, its months and the total that it reads in DAX are copied from here, and nobody has to remember to change them."""
    folder, there, _ = star_of(tmp_path, monkeypatch, lang=lang, steps=build.STEPS)
    capsys.readouterr()
    for name in ("look", "plan", "apply", "check"):
        do(folder, name, monkeypatch=monkeypatch)
    said, guide, plan = capsys.readouterr().out, stage(lang, 11), written(folder, "plan")
    shown, names = [table for table in tables_in(said) if table in guide], star.fields(plan)
    assert [table.split("\n")[0] for table in shown] == {"es": ["| Pregunta | Hoy | Con la estrella |", "| Total nuevo | Qué contesta |", "| Año y mes | Ventas | mes anterior | cambio | en el año | media de 7 días |"],
                                                         "en": ["| Question | Today | With the star |", "| New total | What it answers |", "| Year and month | Sales | previous month | change | in the year | 7-day average |"]}[lang], tables_in(said)
    before = next(one for one in star.totals_in(plan) if one["name"] == names["measures"][0]["previous"])
    plain = lambda text: re.sub(r"\s", "", text)  # noqa: E731  the guide has more line breaks, to be read
    assert before["name"] in guide and plain("".join(before["dax"])) in plain(guide)
    words = pages.WORDS[lang]
    assert all(f"**{words[button]}**" in guide for button in ("see", "back", "detail"))
    project = {"es": "ventas_cafe", "en": "coffee_sales"}[lang]  # the name that the guide gives to the project of the example
    assert all(f"`{plan['star'][piece].replace(sources.safe_name(plan['project']).lower(), project, 1)}`" in guide for piece in ("model", "report"))
