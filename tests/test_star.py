"""The model in a star, without Fabric: its names, its tables, what prevents it, its notebook, its model with the roles of always, and the numbers that each new total has to say."""
import json
import pathlib
import sys

import pytest

import build
import definitions
import fabric
import incremental
import sources
import star
from conftest import begin
from fake_fabric import FakeFabric
from test_incremental import DESTINATIONS, example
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
