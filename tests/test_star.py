"""The model in a star, without Fabric: its names, its tables, what prevents it, its notebook, its model with the roles of always, and the numbers that each new total has to say."""
import datetime
import json
import pathlib
import re
import sys

import pytest

import tiny_spark

import build
import definitions
import fabric
import incremental
import sources
import star
from conftest import begin
from fake_fabric import FakeFabric
from test_incremental import DAY_2, DESTINATIONS, compiles, example
from test_sources import chain, draft
from test_steps import built, state_of, step

COMPARED = {"previous": "{}, mes anterior", "change": "{}, cambio", "year": "{}, en el año", "average": "{}, media de 7 días", "share": "{}, parte del total", "rank": "{}, puesto"}
CONTRACT = {  # what whoever writes the report of several pages counts on, for the coffee shop in Spanish
    "fact": "Ventas", "date": {"table": "Calendario", "column": "Fecha"}, "month": {"table": "Calendario", "column": "Año y mes"}, "year": {"table": "Calendario", "column": "Año"},
    "groups": [{"table": "Productos", "column": "Producto", "from": "producto"}, {"table": "Productos", "column": "Categoría", "from": "categoria"}],
    "measures": [{"name": name, "table": "Ventas", "format": number, **{one: text.format(name) for one, text in COMPARED.items()}} for name, number in (("Ventas", "#,0.00"), ("Unidades", "#,0"), ("Líneas de venta", "#,0"))],
    "choice": None, "period": None}


def do(folder, name, *more, monkeypatch):
    """The command of this guide, as the person runs it. True if it ends well."""
    begin(monkeypatch, fabric.PATIENCE)
    monkeypatch.setattr(sys, "argv", ["star.py", name, str(folder), *more])
    try:
        star.main()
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
    """What the two models answer. The one of always, from the rows of silver, joined and added up here. The star, from the tables that its own notebook made, following its relationships.
    Each new total is worked out as DAX does it, day by day, and not as star.py does: if not, that one would only be compared with itself. wrong: a total for which the star says something else."""

    def __init__(self, plan, rows, spark):
        self.plan, self.rows, self.wrong, self.asked = plan, rows, None, []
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

    def joined(self, row):
        """A row of the main table, as the model of always has it: with what the other tables say of it, and its totals."""
        plan, found = self.plan, dict(row)
        for join in plan["gold"]["joins"]:
            other = next((one for one in self.rows[join["table"]] if found[join["main_column"]] is not None and one[join["lookup_column"]] == found[join["main_column"]]), {})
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
        in_time, last = group and group[0] == self.names["date"]["table"], max(row[self.fact["day"]] for row in self.star if row[self.fact["day"]])
        days = {day for day, about in self.calendar.items() if not in_time or about[group] == member}
        inside = [row for row in self.star if group is None or row.get(group) == member]
        now, of = self.add(name, inside), lambda days: self.add(name, [row for row in self.star if row[self.fact["day"]] in days])
        if in_time and member is None and one not in ("now", "share"):  # what has no date is in no month
            return None
        if one in ("previous", "change"):
            known = {day for day in days if day <= last}
            before = of(month_back(known)) if known and group == (self.names["month"]["table"], self.names["month"]["column"]) else None
            return before if one == "previous" else None if None in (now, before) or not before else (now - before) / before
        if one == "year":
            return of({day for day in self.calendar if day.year == max(days).year and day <= max(days)}) if min(days) <= last else None
        if one == "average":
            week = [total for back in range(7) if (total := of({min(max(days), last) - datetime.timedelta(days=back)})) is not None]
            return sum(week) / len(week) if now is not None else None
        if one == "share":
            return None if now is None else now / self.add(name, self.star)
        if one == "rank":
            return 1 + len({total for other in {row[group] for row in self.star} if (total := self.add(name, [row for row in self.star if row[group] == other])) is not None and total > now}) if group and not in_time else None
        return now

    def answer(self, star_asked, query):
        """The rows of a question: a total for everything, or some of them for each value of a column."""
        self.asked.append((star_asked, query))
        wanted = [(alias, name, None) for alias, name in re.findall(r'"(\w+)", \[([^\]]+)\]', query)]
        items = {"Mes anterior": "previous", "Cambio": "change", "Previous month": "previous", "Change": "change"}
        wanted += [(alias, name, items[item]) for alias, name, item in re.findall(r"\"(\w+)\", CALCULATE\(\[([^\]]+)\], '[^']+'\[[^\]]+\] = \"([^\"]+)\"\)", query)]
        if query.startswith("EVALUATE ROW("):
            found = [{f"[{alias}]": self.said(name, one) if star_asked else self.add(name, self.always) for alias, name, one in wanted}]
        else:
            table, column = (part.replace("''", "'") for part in re.match(r"EVALUATE SUMMARIZECOLUMNS\('((?:[^']|'')+)'\[([^\]]+)\]", query).groups())
            if star_asked:
                members = {about[table, column] for about in self.calendar.values()} | {None} if table == self.names["date"]["table"] else {row[table, column] for row in self.star}
                found = [{f"{table}[{column}]": member} | {f"[{alias}]": self.said(name, one, (table, column), member) for alias, name, one in wanted} for member in members]
            else:
                found = []
                for member in {row[column] for row in self.always}:
                    inside = [row for row in self.always if row[column] == member]
                    found.append({f"{table}[{column}]": member} | ({"[rows]": len(inside)} if '"rows", COUNTROWS(' in query else {}) | {f"[{alias}]": self.add(name, inside) for alias, name, _ in wanted})
            found = [row for row in found if any(value is not None for name, value in row.items() if name.startswith("["))]  # one with nothing in it does not come
        return [{name: value for name, value in row.items() if value is not None} for row in found]  # and what is empty neither

    def listen(self, there, monkeypatch):
        """From now on, the models of this Fabric answer this."""
        usual = there.says

        def says(method, audience, path, body):
            if not path.endswith("/executeQueries"):
                return usual(method, audience, path, body)
            name = next(name for name, item in there.items.items() if item["id"] == path.split("/")[3])
            return {"results": [{"tables": [{"rows": self.answer(name == f"{self.plan['star']['model']}.SemanticModel", body["queries"][0]["query"])}]}]}
        monkeypatch.setattr(there, "says", says)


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
    assert columns_of(shape["calendar"]) == {"fecha": ("Fecha", "date", False), "anio": ("Año", "integer", False), "anio_mes": ("Año y mes", "text", False), "mes": ("Mes", "text", False), "mes_numero": ("Número de mes", "integer", True)}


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
        "silver keeps the history of productos": lambda: project.state.update(incremental={"gold": "overwrite", "tables": {"ventas": {"silver": "merge"}, "productos": {"silver": "history"}}}),
        "the step 'model' of the new-project guide": lambda: project.state["done"].remove("model"),
        "the step 'gold' of the new-project guide (/fabric-starter:new-project) goes first, again": lambda: project.state.update(old=["gold"]),
        "the new-data guide (/fabric-starter:new-data) goes first: the last apply was cut": lambda: project.state.update(applying=True),
        "the data-rules guide (/fabric-starter:data-rules) goes first": lambda: project.plan.update(rules={"roles": [kitchen]}),
        "The role Cocina does not see Fecha": lambda: rules([kitchen | {"hide": ["fecha"]}]),
        "The role Cocina does not see Mes": lambda: rules([kitchen | {"hide": ["mes"]}]),
        "The rules of the plan have something that this guide does not know how to take to the star yet: by_person": lambda: rules([], by_person={"column": "categoria"}),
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
    assert [list(calendar[place].values()) for place in (0, 243, -1)] == [[datetime.date(2026, 1, 1), 2026, "2026-01", *(("enero", 1) if lang == "es" else ("January", 1))], [datetime.date(2026, 9, 1), 2026, "2026-09", *(("septiembre", 9) if lang == "es" else ("September", 9))],
                                                                          [datetime.date(2026, 12, 31), 2026, "2026-12", *(("diciembre", 12) if lang == "es" else ("December", 12))]]  # whole years: without them, a year has no beginning to count from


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

def star_of(tmp_path, monkeypatch, *options, day_2=True, **more):
    """A project with its star in the plan, whose silver already has the second file of the example, and what its two models answer."""
    folder, there = built(tmp_path, monkeypatch, more.pop("until", "report"), **more)
    assert do(folder, "draft", *options, monkeypatch=monkeypatch)
    project = build.Project(folder)
    rows = cleaned(project.plan, *([str(build.EXAMPLE / project.plan["language"] / DAY_2[project.plan["language"]])] if day_2 else []))
    spark = made(project.plan, rows, project.state)
    there.leaves["star"], models = spark.checks, Models(project.plan, rows, spark)
    models.listen(there, monkeypatch)
    there.orders.clear()
    return folder, there, models


MONTHS = {  # worked out by hand for the study of the model, with the two files of the example: the sales, the month before, the change, how much in the year, and the average of 7 days
    "2026-09": (5519.8, None, None, 5519.8, 191.26), "2026-10": (6384.7, 5519.8, 0.1567, 11904.5, 212.16), "2026-11": (6836.4, 6384.7, 0.0707, 18740.9, 236.83), "2026-12": (263.2, 244.3, 0.0774, 19004.1, 240.67)}


def test_the_numbers_of_each_month(tmp_path, monkeypatch):
    """December only has its first day: it is compared with November 1, and not with all November. If not, it would say that they sell 96 % less."""
    _, _, models = star_of(tmp_path, monkeypatch)
    days = {}
    for row in models.always:
        day = datetime.date.fromisoformat(row["Fecha"][:10])
        days[day] = days.get(day, 0) + row["total_ventas"]
    found = star.month_by_month(days, max(days))
    assert list(found)[0] == "2026-01" and all(value is None for month in list(found)[:8] for one, value in found[month].items())
    for month, numbers in MONTHS.items():
        for one, number in zip(("now", "previous", "change", "year", "average"), numbers):
            assert found[month][one] == (number and pytest.approx(number, abs=0.006)), (month, one)
            assert models.said("Ventas", one, ("Calendario", "Año y mes"), month) == (number and pytest.approx(number, abs=0.006)), (month, one)


def test_months_that_do_not_last_the_same():
    """What DATEADD does: the same days, and the whole month before a whole month."""
    ones = {datetime.date(2027, 12, 1) + datetime.timedelta(days=day): 1 for day in range(60 + 31)}  # until February 29, 2028
    found = star.month_by_month(ones, max(ones))
    assert [(month, one["now"], one["previous"], one["year"]) for month, one in found.items() if one["now"]] == [("2027-12", 31, None, 31), ("2028-01", 31, 31, 31), ("2028-02", 29, 31, 60)]  # January looks for December of the year before, and its year begins again
    halfway = {day: 1 for day in ones if day <= datetime.date(2028, 2, 28)}
    assert star.month_by_month(halfway, max(halfway))["2028-02"]["previous"] == 28  # the month has not ended: 28 days with 28
    for last in range(1, 32):  # any day of March, with a February of 29
        days = {datetime.date(2028, 2, 1) + datetime.timedelta(days=day): 1 for day in range(29 + last)}
        assert star.month_by_month(days, max(days))["2028-03"]["previous"] == len(month_back({day for day in days if day.month == 3})) == min(last, 29)


def test_the_position_and_the_part_of_each_one():
    found = star.shared_out({"a": 30, "b": 50, "c": 30, "d": -10})
    assert {name: (one["share"], one["rank"]) for name, one in found.items()} == {"a": (0.3, 2), "b": (0.5, 1), "c": (0.3, 2), "d": (-0.1, 3)}  # two that are the same are in the same position, and there is no hole after them
    assert star.shared_out({"a": 0})["a"]["share"] is None and star.shared_out({}) == {}


@pytest.mark.parametrize("lang, words", [
    ("es", ["| 2026-12 | 263,2 | 244,3 | 7,74 % | 19.004,1 | 240,67 |", "| 2026-09 | 5.519,8 | — | — | 5.519,8 | 191,26 |", "| Cruasán | 5.953,2 | 31,33 % | 1 |", "| Comida | 10.849,2 | 57,09 % | 1 |", "Ventas, media de 7 días: worked out apart, it is the same in 12 of 12. Match: yes"]),
    ("en", ["| 2026-12 | 263.2 | 244.3 | 7.74 % | 19,004.1 | 240.67 |", "| 2026-09 | 5,519.8 | — | — | 5,519.8 | 191.26 |", "| Croissant | 5,953.2 | 31.33 % | 1 |", "| Food | 10,849.2 | 57.09 % | 1 |", "Sales, 7-day average: worked out apart, it is the same in 12 of 12. Match: yes"])])
def test_check(tmp_path, monkeypatch, capsys, lang, words):
    folder, there, models = star_of(tmp_path, monkeypatch, lang=lang)
    assert do(folder, "apply", monkeypatch=monkeypatch)
    there.orders.clear()
    capsys.readouterr()
    fine = do(folder, "check", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    print(said)
    for sentence in words:
        assert sentence in said, sentence
    assert fine and "NO, something is wrong" not in said and said.count("Match: yes") == 3 * 5 + 2 * 3 * 2 and not there.orders
