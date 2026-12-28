"""Who sees what, and what each thing is: the part "rules" of a plan, and what the model has of it."""
import json
import re

import pytest

import build
import definitions
from test_incremental import example
from test_same_as_before import whole
from test_sources import draft
from test_steps import every_cut, every_end, state_of, step

COFFEE = {"roles": [{"name": "Cocina", "column": "categoria", "values": ["Comida"], "hide": []}, {"name": "Barra", "column": "categoria", "values": ["Bebida"], "hide": ["Ventas"]},
                    {"name": "Gestoría", "column": None, "values": [], "hide": []}],
          "describe": {"items": {"lakehouse": "Los datos del café"}, "table": "Lo que se vende cada día", "columns": {"categoria": "Comida o bebida"}, "measures": {"Ventas": "Unidades por precio"}}}
KITCHEN = {"name": "Cocina", "column": "categoria", "values": ["Comida"], "hide": []}


def model_of(plan, tmp_path):
    """The files of the model of a plan: what is inside each one."""
    folder = tmp_path / "model"
    definitions.model(plan, {"workspace_id": "w", "destination": {"id": "d"}}, folder)
    return {file.relative_to(folder / "definition").as_posix(): file.read_text(encoding="utf-8") for file in folder.rglob("*.tmdl")}


def table_of(files):
    """The name of the table of a model and the ones of its columns, read as Power BI reads them: a quote inside a name is written twice."""
    text = next(text for name, text in files.items() if name.startswith("tables/"))
    table, columns = ([quoted.replace("''", "'") or plain for quoted, plain in re.findall(rf"^\t?{kind} (?:'((?:[^']|'')+)'|(\w+))$", text, re.M)] for kind in ("table", "column"))
    return table[0], columns


def filter_of(role):
    """The table, the column and the values of the filter of a role, read as DAX reads them: a quote and a ] inside a name are written twice, and so are the double quotes of a value."""
    whose, table, column, value, values = re.search(r"^\ttablePermission '((?:[^']|'')+)' = '((?:[^']|'')+)'\[((?:[^\]]|\]\])+)\] (?:= (.+)|IN \{(.+)\})$", role, re.M).groups()
    assert whose == table
    found = [number or text.replace('""', '"') for text, number in re.findall(r'"((?:[^"]|"")*)"|(DATE\([^)]+\)|[^", ]+)', value or values)]
    return table.replace("''", "'"), column.replace("]]", "]"), found


# ---------------------------------------------------------------- what the model has inside

def test_the_roles_as_power_bi_writes_them(tmp_path, monkeypatch):
    plan = example(tmp_path, monkeypatch) | {"rules": COFFEE}
    files = model_of(plan, tmp_path)
    assert files["model.tmdl"].endswith("\nref table 'ventas_resumen'\nref role 'Cocina'\nref role 'Barra'\nref role 'Gestoría'\n")
    assert {name: text for name, text in files.items() if name.startswith("roles/")} == {
        "roles/cocina.tmdl": "role 'Cocina'\n\tmodelPermission: read\n\n\ttablePermission 'ventas_resumen' = 'ventas_resumen'[Categoría] = \"Comida\"\n",
        "roles/barra.tmdl": "role 'Barra'\n\tmodelPermission: read\n\n\ttablePermission 'ventas_resumen' = 'ventas_resumen'[Categoría] = \"Bebida\"\n\n\t\tcolumnPermission 'total_ventas'\n\t\t\tmetadataPermission: none\n",
        "roles/gestoria.tmdl": "role 'Gestoría'\n\tmodelPermission: read\n"}  # nothing else: it sees everything
    text = files["tables/ventas_resumen.tmdl"]
    assert text.startswith("/// Lo que se vende cada día\ntable 'ventas_resumen'\n") and "\n\t/// Unidades por precio\n\tmeasure 'Ventas' = " in text and "\n\t/// Comida o bebida\n\tcolumn 'Categoría'\n" in text
    assert text.count("///") == 3 and "Los datos del café" not in "".join(files.values())  # what an item is goes to Fabric, and not in the model
    without = model_of(example(tmp_path, monkeypatch), tmp_path / "without")
    assert re.sub(r"\t?/// .+\n", "", text) == without["tables/ventas_resumen.tmdl"] and not [name for name in without if "role" in name or "role" in without[name]]


@pytest.mark.parametrize("schema, culture", [("gold", "es-ES"), ("oro", "en-US")])
def test_the_page_of_the_model_can_change_it(tmp_path, monkeypatch, schema, culture):
    """Seen in Fabric: without these lines, the TMDL view says that there are pending changes, and it applies nothing. Without the tags, the page does not know that the table is the one of gold."""
    plan = example(tmp_path, monkeypatch)
    plan |= {"layers": plan["layers"] | {"gold": schema}, "language": culture[:2]}
    files = model_of(plan, tmp_path)
    assert f"\tculture: {culture}\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: {culture}\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\nref table " in files["model.tmdl"]
    table = files["tables/ventas_resumen.tmdl"]
    assert f"table 'ventas_resumen'\n\tsourceLineageTag: [{schema}].[ventas_resumen]\n\n" in table
    assert re.findall(r"\t\tsourceLineageTag: (.+)\n\t\tsourceColumn: (.+)\n", table) == [(column, column) for column in definitions.gold_columns(plan)]
    assert not re.search(r"(?m)^\s*(?:sourceLineageTag|sourceQueryCulture|dataAccessOptions|legacyRedirects|returnErrorValuesAsNull)", "".join(build.without_tags(name, text.encode("utf-8")).decode("utf-8") for name, text in files.items()))  # and nobody sees them as a change


@pytest.mark.parametrize("lang, column, name", [("es", "categoria", "Categoría"), ("es", "fecha", "Fecha"), ("es", "mes", "Mes"), ("en", "category", "Category"), ("en", "month", "Month")])
def test_a_role_looks_at_the_column_with_its_name_in_the_model(tmp_path, monkeypatch, lang, column, name):
    plan = example(tmp_path, monkeypatch, lang=lang)
    plan["rules"] = {"roles": [{"name": "Role", "column": column, "values": ["2026-11-30" if column == "fecha" else "Comida"]}]}
    assert not build.validate(plan)
    files = model_of(plan, tmp_path)
    table, columns = table_of(files)
    assert filter_of(files["roles/role.tmdl"])[:2] == (table, name) and name in columns and table == plan["gold"]["table"]


@pytest.mark.parametrize("header", ["L'atelier", "Où ça ?", "Tienda [nº]", "Año 'nuevo' [día] º", 'Zona "norte"', "Peso (kg)", "zona", "Straße"])
@pytest.mark.parametrize("value", ["Comida", 'Pan "de masa"', "Café d'hiver", "a, b {c} [d]", '"', "Tapas & más"])
def test_names_and_values_with_quotes_brackets_and_accents(tmp_path, monkeypatch, header, value):
    """The name of a column is the one of the file of the person, with whatever it has."""
    file = tmp_path / "ventas.csv"
    file.write_text('id;fecha;"{}";importe\n'.format(header.replace('"', '""')) + "1;01/02/2026;a;5\n2;02/02/2026;b;7\n3;03/02/2026;a;1\n", encoding="utf-8")
    plan = draft(tmp_path, monkeypatch, [str(file)], "--lang", "es", "--total", "Total=importe")
    column = next(name for name in plan["gold"]["by"] if name != "fecha")
    plan["rules"] = {"roles": [{"name": "D'arte & \"más\"", "column": column, "values": [value], "hide": []}, {"name": "Dos", "column": column, "values": [value, "b"], "hide": ["Total"]},
                               {"name": "Sin eso", "column": None, "values": [], "hide": [column]}]}
    assert not build.validate(plan)
    files = model_of(plan, tmp_path)
    table, columns = table_of(files)
    one, two, three = (files[f"roles/{name}.tmdl"] for name in ("d_arte_mas", "dos", "sin_eso"))
    assert filter_of(one) == (table, definitions.label(plan, column), [value]) and filter_of(two) == (table, definitions.label(plan, column), [value, "b"])
    assert definitions.label(plan, column) in columns and "total_total" in columns
    assert one.startswith("role 'D''arte & \"más\"'\n") and "ref role 'D''arte & \"más\"'\n" in files["model.tmdl"]
    hidden = [re.search(r"\n\t\tcolumnPermission '((?:[^']|'')+)'\n\t\t\tmetadataPermission: none\n$", text).group(1).replace("''", "'") for text in (two, three)]
    assert hidden == ["total_total", definitions.label(plan, column)]
    assert f"\n\ttablePermission '{table}'\n" in three  # it sees every row


@pytest.mark.parametrize("kind, value, written", [
    ("text", "Comida", '"Comida"'), ("text", ' con "comillas" ', '" con ""comillas"" "'), ("text", 7, '"7"'), ("integer", "7", "7"), ("integer", 7.0, "7"), ("integer", "-3", "-3"),
    ("decimal", "1.50", "1.50"), ("decimal", 1e3, "1000.0"), ("decimal", " 2 ", "2"), ("date", "2026-12-01", "DATE(2026, 12, 1)")])
def test_a_value_as_dax_writes_it(kind, value, written):
    assert definitions.dax_value(kind, value) == written


@pytest.mark.parametrize("kind, value, problem", [
    ("integer", "7.5", "is not a number without decimals"), ("integer", "siete", "is not a number"), ("decimal", "1,5", "with a point for its decimals"), ("decimal", "NaN", "is not a number"), ("decimal", "Infinity", "is not a number"),
    ("date", "01/12/2026", "Write it as YYYY-MM-DD"), ("date", "20261201", "is not a date"), ("date", "2026-02-30", "is not a date"), ("text", "", "is empty"), ("text", "a\nb", "not in one line"), ("text", None, "is not a value"),
    ("text", True, "is not a value"), ("text", ["a"], "is not a value")])
def test_a_value_that_cannot_be_one(kind, value, problem):
    with pytest.raises(ValueError, match=problem):
        definitions.dax_value(kind, value)


def test_what_something_is_can_have_several_lines(tmp_path, monkeypatch):
    plan = example(tmp_path, monkeypatch) | {"rules": {"describe": {"table": "Una línea\n\n  y otra  ", "columns": {"categoria": ""}, "measures": {"Unidades": "Las 'cosas' = \"vendidas\""}}}}
    text = model_of(plan, tmp_path)["tables/ventas_resumen.tmdl"]
    assert text.startswith("/// Una línea\n///\n///   y otra\ntable 'ventas_resumen'\n") and "\n\t/// Las 'cosas' = \"vendidas\"\n\tmeasure 'Unidades'" in text and text.count("///") == 4


# ---------------------------------------------------------------- the plan

@pytest.mark.parametrize("rules, problem", [
    ([], None), ({}, None), ({"roles": []}, None), ({"roles": None, "describe": None}, None), (COFFEE, None),
    ("Cocina", "rules has to be"), ({"roles": {"Cocina": "Comida"}}, "rules has to be"), ({"describe": []}, None), ({"describe": ["a"]}, "rules has to be"),
    ({"roles": ["Cocina"]}, "Each role needs a name"), ({"roles": [KITCHEN | {"name": " "}]}, "Each role needs a name"), ({"roles": [KITCHEN | {"name": 7}]}, "Each role needs a name"),
    ({"roles": [KITCHEN | {"name": "Cocina, Barra"}]}, "without commas"), ({"roles": [KITCHEN | {"name": "Cocina "}]}, "space at its ends"), ({"roles": [KITCHEN | {"name": "a" * 101}]}, "100 letters at most"),
    ({"roles": [KITCHEN, KITCHEN]}, "Two roles have the same name"), ({"roles": [KITCHEN, KITCHEN | {"name": "COCINA"}]}, "'Cocina' and 'COCINA'"),
    ({"roles": [KITCHEN | {"column": "tienda"}]}, "It can be: fecha, producto, categoria, mes."), ({"roles": [KITCHEN | {"column": "precio"}]}, "which is not a column of gold"),  # it is in silver, and not in gold
    ({"roles": [KITCHEN | {"column": "total_ventas"}]}, "which is not a column of gold with groups"), ({"roles": [KITCHEN | {"column": ["categoria"]}]}, "which is not a column of gold with groups"),
    ({"roles": [KITCHEN | {"values": []}]}, "needs at least one value of 'categoria'"), ({"roles": [KITCHEN | {"column": None}]}, "has values, and not the column"), ({"roles": [KITCHEN | {"values": "Comida"}]}, "in a list"),
    ({"roles": [KITCHEN | {"values": [""]}]}, "cannot look for that in 'categoria': '' is empty"), ({"roles": [KITCHEN | {"column": "fecha"}]}, "'Comida' is not a date"),
    ({"roles": [KITCHEN | {"hide": ["Beneficio"]}]}, "hides 'Beneficio', which is not a total or a column of gold. It can be: Ventas, Unidades, Líneas de venta, fecha, producto, categoria, mes."),
    ({"roles": [KITCHEN | {"hide": ["categoria"]}]}, "it needs it to know which rows it sees"), ({"roles": [KITCHEN | {"hide": ["producto", "Ventas"]}]}, None),
    ({"describe": {"columnas": {}}}, "rules.describe can have: table, items, columns, measures."), ({"describe": {"table": ["a"]}}, "table has to be a text"), ({"describe": {"columns": "a"}}, "has to have each name with its text"),
    ({"describe": {"columns": {"tienda": "a"}}}, "has 'tienda', and there is none"), ({"describe": {"measures": {"total_ventas": "a"}}}, "It can be: Ventas, Unidades, Líneas de venta."), ({"describe": {"measures": {"Ventas": 3}}}, "has to be a text"),
    ({"describe": {"items": {"lakehouse": "a" * 256}}}, None), ({"describe": {"items": {"lakehouse": "a" * 257}}}, "257 letters, and Fabric takes 256 at most"), ({"describe": {"items": {"cocina": "a"}}}, "and there is none")])
def test_what_the_rules_of_a_plan_can_have(tmp_path, monkeypatch, rules, problem):
    plan = example(tmp_path, monkeypatch) | {"rules": rules}
    problems = build.validate(plan)
    assert problems == build.wrong_rules(plan) and (problem in " ".join(problems) and len(problems) == 1 if problem else not problems), problems
    definitions.rules_in_model(plan), build.made_of(plan, "model")  # status looks at them too, however they are


def test_the_rules_are_checked_when_the_rest_is_right(tmp_path, monkeypatch):
    plan = example(tmp_path, monkeypatch) | {"rules": {"roles": [KITCHEN | {"values": []}]}}
    plan["gold"]["by"] = ["nada"]
    assert len(build.validate(plan)) == 1 and "gold.by has 'nada'" in build.validate(plan)[0]


def test_only_the_model_is_made_of_the_rules(tmp_path, monkeypatch):
    plan = example(tmp_path, monkeypatch)
    before = {step: build.made_of(plan, step) for step in ("silver", "gold", "model", "report")}
    for rules, changed in (({}, set()), ({"roles": [], "describe": {"items": {"lakehouse": "a"}, "columns": {"categoria": ""}}}, set()), ({"roles": [KITCHEN]}, {"model"}), ({"describe": {"table": "a"}}, {"model"})):
        assert {step for step in before if build.made_of(plan | {"rules": rules}, step) != before[step]} == changed, rules
    same = {key: value for key, value in KITCHEN.items() if key != "hide"}
    assert build.made_of(plan | {"rules": {"roles": [same]}}, "model") == build.made_of(plan | {"rules": {"roles": [KITCHEN]}}, "model")


# ---------------------------------------------------------------- the steps

def with_rules(folder, rules):
    """The plan of a project, with these rules, as data-rules leaves it when it drafts them."""
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8")) | {"rules": rules}
    definitions.write(folder / "plan.json", {part: about for part, about in plan.items() if about is not None})


def put(folder):
    """What data-rules does with the model, after their yes."""
    project = build.Project(folder)
    build.step(project, "model")
    return project


def test_a_new_project_with_its_rules(tmp_path, monkeypatch, capsys):
    folder, there = whole(tmp_path, monkeypatch, COFFEE)
    state, sent = state_of(folder), there.items["cafe_model.SemanticModel"]["sent"]
    assert state["rules"] == definitions.rules_in_model({"rules": COFFEE}) and "items" not in state["rules"]["describe"]  # nobody has written those in Fabric yet
    assert {"definition/roles/cocina.tmdl", "definition/roles/barra.tmdl", "definition/roles/gestoria.tmdl"} < set(sent) and "NOTE" not in capsys.readouterr().out
    build.status(build.Project(folder))
    assert "next step: none, the project is built" in capsys.readouterr().out


def test_the_rules_wait_for_a_yes(tmp_path, monkeypatch, capsys):
    folder, there = whole(tmp_path, monkeypatch)
    assert "rules" not in state_of(folder)
    with_rules(folder, COFFEE)
    before, wait = (folder / "state.json").read_bytes(), "with the data-rules guide (/fabric-starter:data-rules): the rules of the plan"
    there.orders.clear()
    build.status(build.Project(folder))
    assert f"next step: {wait}" in capsys.readouterr().out
    for name in ("model", "report"):
        with pytest.raises(SystemExit, match=r"the data-rules guide \(/fabric-starter:data-rules\) goes first: the rules of the plan"):
            step(folder, name, monkeypatch=monkeypatch)
    assert (folder / "state.json").read_bytes() == before and not there.orders
    step(folder, "pipeline", monkeypatch=monkeypatch)  # the data have nothing to do with the rules
    put(folder)
    said = capsys.readouterr().out
    assert "next step: none, the project is built" in said and "NOTE" not in said  # it had no roles: nobody can have lost theirs
    assert state_of(folder)["rules"] == definitions.rules_in_model({"rules": COFFEE}) and "definition/roles/cocina.tmdl" in there.items["cafe_model.SemanticModel"]["sent"]
    build.status(build.Project(folder))
    assert "next step: none, the project is built" in capsys.readouterr().out


def test_a_project_of_before_with_new_rules(tmp_path, monkeypatch, capsys):
    """Its state.json does not say what the model was made of."""
    folder, there = whole(tmp_path, monkeypatch)
    state = state_of(folder)
    del state["made"]
    definitions.write(folder / "state.json", state)
    with_rules(folder, COFFEE)
    build.status(build.Project(folder))
    assert "next step: with the data-rules guide" in capsys.readouterr().out


def test_a_model_with_roles_that_is_written_again(tmp_path, monkeypatch, capsys):
    """Nobody has written if the people stay in their roles, so it is said each time."""
    folder, there = whole(tmp_path, monkeypatch, COFFEE)
    look = "NOTE: cafe_model has roles, and it was written again. Look in Fabric that the people are still in theirs"
    capsys.readouterr()
    step(folder, "model", monkeypatch=monkeypatch)
    assert look not in capsys.readouterr().out  # it is as it has to be: it was not written again
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    plan["gold"]["measures"][1]["name"] = "Cantidad"
    definitions.write(folder / "plan.json", plan)
    for totals in ("totals_in_silver", "totals_in_gold"):
        there.leaves["gold"][totals]["total_cantidad"] = 8806
    step(folder, "gold", monkeypatch=monkeypatch)
    assert look not in capsys.readouterr().out
    step(folder, "model", monkeypatch=monkeypatch)
    assert capsys.readouterr().out.count(look) == 1
    with_rules(folder, {"roles": [KITCHEN]})  # another change of the rules
    put(folder)
    assert capsys.readouterr().out.count(look) == 1 and [name for name in there.items["cafe_model.SemanticModel"]["sent"] if "roles/" in name] == ["definition/roles/cocina.tmdl"]
    with_rules(folder, None)  # and without them
    put(folder)
    assert look not in capsys.readouterr().out and "rules" not in state_of(folder) and not [name for name in there.items["cafe_model.SemanticModel"]["sent"] if "roles/" in name]


def test_the_people_of_the_roles_are_not_a_change_and_are_not_kept(tmp_path, monkeypatch, capsys):
    """Nobody has written if Fabric gives them with the model. If it does, putting somebody in a role is not changing the model, and no file of here has their addresses."""
    folder, there = whole(tmp_path, monkeypatch, COFFEE)
    files, there.orders = there.items["cafe_model.SemanticModel"]["files"], []
    files["definition/roles/cocina.tmdl"] += b"\tmember 'someone@example.com' = auto\n\n\tmember 'The kitchen' = group\n\t\tannotation of = kitchen\n"
    project = build.Project(folder)
    now = project.in_fabric("model")
    assert now[0] == state_of(folder)["in_fabric"]["model"] and not project.changed_by_hand("model", now) and not [word for word in (b"member", b"example.com", b"kitchen") if word in b"".join(now[1].values())]
    assert now[1]["definition/roles/cocina.tmdl"].startswith(b"role Cocina\n\tmodelPermission: read\n\n\ttablePermission ventas_resumen = ")
    step(folder, "model", monkeypatch=monkeypatch)
    assert not there.said("import")
    files["definition/model.tmdl"] += b"\n/// mine\n"
    capsys.readouterr()
    step(folder, "model", "--replace", monkeypatch=monkeypatch)
    kept = b"".join(file.read_bytes() for file in (folder / "copies").rglob("*") if file.is_file())
    assert there.said("import") == ["cafe_model.SemanticModel"] and b"/// mine" in kept and b"role Cocina" in kept and b"example.com" not in kept and "example.com" not in capsys.readouterr().out


def test_what_the_items_are_stays_as_it_was(tmp_path, monkeypatch):
    """data-rules writes it in Fabric, one by one, and in state.json: the model does not touch it."""
    folder, _ = whole(tmp_path, monkeypatch, {"describe": {"items": {"lakehouse": "Los datos"}}})
    assert "rules" not in state_of(folder)
    definitions.write(folder / "state.json", state_of(folder) | {"rules": {"describe": {"items": {"lakehouse": "Los datos"}}}})
    build.status(build.Project(folder))
    with_rules(folder, COFFEE)
    put(folder)
    kept = state_of(folder)["rules"]
    assert kept["describe"]["items"] == {"lakehouse": "Los datos"} and kept["describe"]["table"] == COFFEE["describe"]["table"] and len(kept["roles"]) == 3
    with_rules(folder, None)
    put(folder)
    assert state_of(folder)["rules"] == {"describe": {"items": {"lakehouse": "Los datos"}}}


def test_the_rules_do_not_stay_out_of_a_model_changed_by_hand(tmp_path, monkeypatch, capsys):
    folder, there = whole(tmp_path, monkeypatch)
    file = folder / "fabric/cafe_model.SemanticModel/definition/tables/ventas_resumen.tmdl"
    file.write_text(file.read_text(encoding="utf-8").replace("#,0.00", "0.00"), encoding="utf-8")
    with_rules(folder, COFFEE)
    there.orders.clear()
    with pytest.raises(SystemExit, match="were changed by hand, in .+, and the rules of the plan are not in them. Nothing was changed"):
        put(folder)
    assert not there.said("import") and "rules" not in state_of(folder)
    build.shutil.rmtree(folder / "fabric/cafe_model.SemanticModel")
    put(folder)
    assert "definition/roles/cocina.tmdl" in there.items["cafe_model.SemanticModel"]["sent"] and len(state_of(folder)["rules"]["roles"]) == 3
    file.write_text(file.read_text(encoding="utf-8").replace("#,0.00", "0.00"), encoding="utf-8")  # with the same rules, a change by hand is respected, as always
    step(folder, "model", monkeypatch=monkeypatch)
    assert "Using your changes" in capsys.readouterr().out and b"formatString: 0.00" in there.items["cafe_model.SemanticModel"]["sent"]["definition/tables/ventas_resumen.tmdl"]


@pytest.mark.parametrize("how", ["before", "after", "late"])
def test_the_rules_that_are_cut_at_any_moment(tmp_path, monkeypatch, capsys, how):
    folder, there = whole(tmp_path, monkeypatch, {"roles": [KITCHEN]})
    with_rules(folder, COFFEE)
    for said, where in every_cut(folder, there, how, lambda: put(folder), monkeypatch, capsys):
        assert state_of(folder)["rules"] == definitions.rules_in_model({"rules": COFFEE}) and "definition/roles/barra.tmdl" in there.items["cafe_model.SemanticModel"]["sent"], where


def test_without_time_the_rules_go_on(tmp_path, monkeypatch, capsys):
    folder, there = whole(tmp_path, monkeypatch, {"roles": [KITCHEN]})
    with_rules(folder, COFFEE)
    for first, said, where in every_end(folder, there, lambda: put(folder), monkeypatch, capsys):
        assert state_of(folder)["rules"] == definitions.rules_in_model({"rules": COFFEE}), where
        assert (first + said).count("NOTE: cafe_model has roles") == 1, where
