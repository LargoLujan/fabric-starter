"""One rule for everybody and a list of people, on the coffee: from the file of the person to what each one sees. The notebooks are run here, the table keeps what they write, and the model answers with
the rule that it was uploaded with, for whoever asks. No account can be anywhere else: that is looked at after each command."""
import json
import math
import pathlib
import re
import subprocess
import sys
import types
import uuid

import pytest

import access
import build
import definitions
import fabric
import govern
import incremental
import remove
import saves
import sources
from coffee import Coffee
from fake_fabric import FakeFabric
from test_govern import QUOTED, Model, Text, changed, do, everything, refused, with_a_model
from test_incremental import example
from test_production import deploy, two
from test_rules import COFFEE, model_of
from test_same_as_before import whole
from test_sources import draft
from test_steps import every_cut, every_end, new_project, state_of, step

ME = "Yo.Misma@Ejemplo.com"  # the account that asks, as the company wrote it
PEOPLE = [("Cuenta", "Qué ve"), ("Persona@Ejemplo.com", "Comida"), (" ana.perez@ejemplo.com\u00a0", "comida "), ("ANA.PEREZ@ejemplo.com", "Bebida"), ("luis_otra.com#EXT#@ejemplo.onmicrosoft.com", "Bebida"), ("jefa\u200b@ejemplo.com", "*"), ("jefa@ejemplo.com", "Comida")]
ACCOUNTS = ["persona@ejemplo.com", "ana.perez@ejemplo.com", "luis_otra.com#ext#@ejemplo.onmicrosoft.com", "jefa@ejemplo.com"]
SECRET = re.compile("persona@|ana[.]perez|luis_otra|jefa|yo[.]misma|nueva@|@ejemplo", re.IGNORECASE)
TABLE, ROLE, PATH = "ventas_resumen_permisos", "Cada cual lo suyo", "w.Workspace/cafe_data.Lakehouse/Tables/gold/ventas_resumen_permisos"


class Frame:
    """Some rows of Spark, with what the notebooks do with them."""

    def __init__(self, place, rows, schema):
        self.place, self.rows, self.schema, self.write, self.how = place, rows, schema, self, None

    def format(self, kind):
        return self

    def mode(self, how):
        self.how = how
        return self

    def option(self, name, value):
        return self

    def options(self, dbtable, **more):
        self.table = dbtable
        return self

    def cache(self):
        return self

    def count(self):
        return len(self.rows)

    def save(self, path=None):
        self.place.keep(path or self.table, self)

    def synapsesql(self, name):
        self.place.keep(name.partition(".")[2], self)


class Spark:
    """What a notebook needs to write a table and to read it, wherever gold is. The tables are where the pretend Fabric has them. failing: what it says instead of writing."""

    def __init__(self, there):
        self.there, self.failing, self.read, self.schemas, driver = there, None, self, {}, types.SimpleNamespace(SQLServerDriver=lambda: types.SimpleNamespace(connect=lambda url, properties: self))
        self._jvm = types.SimpleNamespace(java=types.SimpleNamespace(util=types.SimpleNamespace(Properties=lambda: types.SimpleNamespace(setProperty=lambda name, value: None))),
                                          com=types.SimpleNamespace(microsoft=types.SimpleNamespace(sqlserver=types.SimpleNamespace(jdbc=driver))))

    def createDataFrame(self, rows, schema):
        fields = [one.split() for one in schema.split(", ")]
        assert all(len(row) == len(fields) and all(isinstance(cell, str) for cell in row) for row in rows)
        return Frame(self, [list(row) for row in rows], types.SimpleNamespace(fields=[types.SimpleNamespace(name=name, dataType=kind) for name, kind in fields]))

    def where(self, name):
        """The path of a table: a notebook writes it with its whole address, or by its name in a database."""
        if found := re.fullmatch(r"abfss://([^@]+)@onelake\.dfs\.fabric\.microsoft\.com/([^/]+)/Tables/(\w+)/(\w+)", name):
            area, lakehouse, schema, table = found.groups()
            item = next(item for item, about in self.there.items.items() if about["id"] == lakehouse)
            assert area == self.there.number
            return f"{self.there.workspace}.Workspace/{item}/Tables/{schema}/{table}"
        assert re.fullmatch(r"\w+\.\w+", name), name
        return f"sql {name}"

    def keep(self, name, frame):
        if self.failing:
            raise RuntimeError(self.failing.format(json.dumps(frame.rows)))
        path, rows = self.where(name), frame.rows
        assert frame.how in ("overwrite", "append")
        if frame.how == "append":
            assert self.schemas[path] == frame.schema  # a table with other columns does not take these rows
            rows = self.there.there[path] + rows
        self.there.there |= {path.rpartition("/")[0]: True, path: rows} if "/" in path else {path: rows}
        self.schemas[path] = frame.schema

    def format(self, kind):
        return self

    def options(self, dbtable, **more):
        self.table = dbtable
        return self

    def load(self, path=None):
        path = self.where(path or self.table)
        return Frame(self, self.there.there[path], self.schemas.get(path, types.SimpleNamespace(fields=[])))

    # ------------------------------------------------ the connection to a database

    def createStatement(self):
        return self

    def execute(self, statement):
        """What an instruction of SQL does here. If it answers with a value, it is in answer."""
        if found := re.fullmatch(r"SELECT (OBJECT|SCHEMA)_ID\('([\w.]+)'\)", statement):
            self.answer = "7" if found.group(1) == "SCHEMA" or f"sql {found.group(2)}" in self.there.there else None
            return True
        if found := re.fullmatch(r"(?:DROP TABLE IF EXISTS|DELETE FROM) ([\w.]+)", statement):
            if statement.startswith("DELETE"):
                self.there.there[f"sql {found.group(1)}"] = []
            else:
                self.there.there.pop(f"sql {found.group(1)}", None)
            return False
        assert statement.startswith("IF SCHEMA_ID("), statement
        return False

    def getResultSet(self):
        return types.SimpleNamespace(next=lambda: True, getString=lambda number: self.answer)

    def close(self):
        pass


class Listed(Model):
    """The model of a project that can have a list of people. It has the tables as they were the last time that it was refreshed: late, how many refreshes the copy of a warehouse is behind.
    members: who is in the role, in Fabric. keys: who has a key of the workspace, whom no role filters. nobody: what it says when it is asked in the name of somebody."""

    def __init__(self, coffee, monkeypatch):
        super().__init__(coffee, monkeypatch)
        self.framed, self.status, self.late, self.members, self.keys, self.nobody, self.spark = {}, "Completed", 0, set(), {ME.lower()}, None, Spark(self.there)
        self.usual, self.done = self.there.says, self.there.does
        self.there.says, self.there.does = self.says, self.does
        for name in ("com", "com.microsoft", "com.microsoft.spark", "com.microsoft.spark.fabric"):
            monkeypatch.setitem(sys.modules, name, types.ModuleType(name))

    def does(self, *words):
        code, text = self.done(*words)
        if words[0] == "rm" and "/Tables/" in words[1] and not code:
            self.there.there.pop(words[1], None)
        return code, text

    def says(self, method, audience, path, body):
        if path.endswith("/refreshes") and method == "POST":
            self.frame()
        if "/refreshes?" in path:
            return {"value": [{"status": self.status, "serviceExceptionJson": "Cannot find table"}]}
        return self.usual(method, audience, path, body)

    def lists(self):
        """The tables of the model that are not the one of gold: {name: its columns}."""
        return {re.match(f"table {QUOTED}\n\tisHidden\n", text).group(1): re.findall(r"^\tcolumn (\w+)\n\t\tdataType: string\n\t\tisHidden$", text, re.M) for path, text in self.files().items() if path.startswith("definition/tables/") and "\tmeasure " not in text}

    def frame(self):
        """It looks again at its tables. Without one of them, it cannot answer anything."""
        found = {}
        for name in self.lists():
            text, where = next(text for path, text in self.files().items() if path == f"definition/tables/{name}.tmdl"), self.coffee.written("state")["destination"]
            assert f"\t\t\tentityName: {name}\n" in text
            path = f"{where['path']}/Tables/gold/{name}" if where["type"] == "Lakehouse" else f"sql gold.{name}"
            found[name] = self.there.there.get(path)
        self.status = "Failed" if None in found.values() else "Completed"
        if self.late and self.status == "Completed":
            self.late -= 1
            found = {name: self.framed.get(name, []) for name in found}
        self.framed = found

    def files(self):
        return dict(sorted(super().files().items()))

    def only(self, rows, condition, closed=()):
        """With the rule of a list, the rows of whoever is asking. A rule that is not written like the one of the guide is not understood here."""
        if not condition.startswith("CONTAINS("):
            return super().only(rows, condition, closed)
        parts = re.findall(rf"CONTAINS\({QUOTED}, {QUOTED}\[(\w+)\], LOWER\(USERPRINCIPALNAME\(\)\), {QUOTED}\[(\w+)\], (.+?)\)(?= \|\| |$)", condition)
        assert len(parts) == 2 and condition.count(" || ") == 1, condition
        found = []
        for list_, one, account, two, sees, wanted in parts:
            assert list_ == one == two and [account, sees] == self.lists()[list_]
            mine = {what for who, what in self.framed[list_] if who == self.who.lower()}
            if wanted == '"*"':
                found += rows if "*" in mine else []
                continue
            text, number = re.fullmatch(rf"LOWER\({QUOTED}\[((?:[^\]]|\]\])+)\]\)", wanted), re.fullmatch(rf"{QUOTED}\[((?:[^\]]|\]\])+)\] & \"\"", wanted)
            name = self.column((text or number).group(2), closed)
            found += [row for row in rows if ("" if row[name] is None else str(row[name]).lower() if text else str(row[name])) in mine]
        return [row for row in rows if any(row is one for one in found)]

    def value(self, dax, rows, closed=()):
        if dax == "LOWER(USERPRINCIPALNAME())":
            return self.who.lower()
        if found := re.fullmatch(r"CALCULATE\((COUNTROWS\('.+?'\)|\[[^\]]+\])\)", dax):
            dax = found.group(1)
        return super().value(dax, rows, closed)

    def answers(self, query, role=None, who=ME):
        self.who = who
        if None in self.framed.values():
            raise ValueError("Cannot find table")
        if found := re.fullmatch(f"EVALUATE {QUOTED}", query):
            return [dict(zip([f"{found.group(1)}[{one}]" for one in self.lists()[found.group(1)]], row)) for row in self.framed[found.group(1)]]
        if found := re.fullmatch(rf'EVALUATE SELECTCOLUMNS\({QUOTED}, "who", {QUOTED}\[(\w+)\], "sees", {QUOTED}\[(\w+)\]\)', query):
            assert not role and self.lists()[found.group(1)] == [found.group(3), found.group(5)]
            return [{"[who]": account, "[sees]": sees} for account, sees in self.framed[found.group(1)]]
        if found := re.fullmatch(rf"EVALUATE ADDCOLUMNS\(DISTINCT\({QUOTED}\[((?:[^\]]|\]\])+)\]\), (.+)\)", query):
            rows, name = self.rows(), found.group(2).replace("]]", "]")
            parts = re.split(r'(?:^|, )"(\w+)", ', found.group(3))[1:]
            return [{f"{found.group(1)}[{name}]": one} | {f"[{part}]": self.value(dax, [row for row in rows if row[name] == one]) for part, dax in zip(parts[::2], parts[1::2])} for one in dict.fromkeys(row[name] for row in rows)]
        return super().answers(query, role)

    def evaluate_dax(self, dataset, dax_string, workspace=None, role=None, effective_user_name=None):
        """As the library does it: a role or a person, and not the two of them. What a person sees is what lets see the role that they are in, if they are in it."""
        assert not (role and effective_user_name) and (str(dataset), str(workspace)) == (self.there.items["cafe_model.SemanticModel"]["id"], self.there.number)
        if effective_user_name:
            if self.nobody:
                raise RuntimeError(self.nobody.format(effective_user_name))
            role = None if effective_user_name.lower() in self.keys else next(iter(self.roles()))
            if role and effective_user_name.lower() not in self.members:
                return self.framed_as([{"who": effective_user_name.lower()} | dict.fromkeys(re.findall(r'"(\w+)", (?:COUNT|\[)', dax_string), 0)])
        elif says := self.refused(role, dax_string):
            raise RuntimeError(says)
        found = self.answers(dax_string, role, effective_user_name or ME)
        return self.framed_as(found if isinstance(found, list) else [found])

    def framed_as(self, rows):
        lines = [[math.nan if value is None else value for value in row.values()] for row in rows]
        return types.SimpleNamespace(values=types.SimpleNamespace(tolist=lambda: lines), iloc=[types.SimpleNamespace(tolist=lambda: lines[0])])

    def as_role(self, code):
        """Any temporary notebook, run here as Fabric runs it."""
        left = []
        tools = types.SimpleNamespace(notebook=types.SimpleNamespace(exit=left.append), credentials=types.SimpleNamespace(getToken=lambda where: "a token"))
        exec(compile(code, "the notebook", "exec"), {"notebookutils": tools, "spark": self.spark})
        return json.loads(left[0])


def a_list(folder, rows=PEOPLE, name="permisos.csv", delimiter=";"):
    """The file of the person."""
    file = folder / name
    file.write_text("".join(f"{delimiter.join(row)}\n" for row in rows), encoding="utf-8")
    return str(file)


def coffee_with(tmp_path, monkeypatch, plan=lambda plan: None, **more):
    """The project of the first guide, whose model answers for whoever asks. plan: what changes in it before its first step."""
    folder, there = new_project(tmp_path, monkeypatch, **more)
    there.number, there.answer = str(uuid.uuid4()), lambda code: [None, None]
    wanted = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    plan(wanted)
    definitions.write(folder / "plan.json", wanted)
    coffee = Coffee(folder, there)
    for name in build.STEPS:
        step(folder, name, monkeypatch=monkeypatch)
    with_a_model(folder, there, coffee, monkeypatch)
    return folder, there, Listed(coffee, monkeypatch)


def clean(folder, there, *said, but=()):
    """No account is where it cannot be: in the folder of the project, in the notes of this computer, in what was said, nor in what stays in Fabric, but in the table of the list."""
    files = {file: file.read_bytes().decode("utf-8", "replace") for place in (folder, fabric.OPEN) if place.exists() for file in place.rglob("*") if file.is_file() and file.name not in but}
    kept = {name: json.dumps({part: content if part != "sent" and part != "files" else [one.decode("utf-8", "replace") for one in content.values()] for part, content in item.items()}, ensure_ascii=False) for name, item in there.items.items()}
    kept |= {"the files of the lakehouse": repr(there.files), "the checks": repr(there.checks), "the questions": repr([body for _, _, body in there.calls]), "the orders": repr(there.orders)}
    for where, text in {**files, **kept, **{f"what was said, {number}": one for number, one in enumerate(said)}}.items():
        assert not SECRET.search(text), f"{where}: {SECRET.search(text)}\n{text[-3000:]}"
    assert not [name for name in there.items if name.startswith("fabric_starter_look_")]


@pytest.fixture
def says(monkeypatch, capsys):
    """A command of data-rules, as Claude runs it, and all that it says, also why it stopped. After each one, no account is anywhere."""
    def run(folder, there, command, *more, but=()):
        capsys.readouterr()
        there.orders.clear(), there.calls.clear()
        try:
            do(folder, command, *more, monkeypatch=monkeypatch)
            ended = ""
        except SystemExit as ending:
            ended = str(ending)
        said = capsys.readouterr().out + ended
        clean(folder, there, said, but=but)
        return said
    return run


# ---------------------------------------------------------------- the coffee, from the list to what each one sees

def test_the_whole_story(tmp_path, monkeypatch, says):
    folder, there, model = coffee_with(tmp_path, monkeypatch)
    file, food, drinks, total = a_list(tmp_path), *(govern.number(model.coffee.total("Ventas", **only), "es") for only in ({"categoria": ["Comida"]}, {"categoria": ["Bebida"]}, {}))
    before = everything(folder)

    # a list, and nothing has changed
    said = says(folder, there, "draft", "--by-person", "Categoría", "--list", file)
    assert f"| Qué ve | Personas | Ventas |\n|---|---|---|\n| Categoría = Bebida | 2 | {drinks} |\n| Categoría = Comida | 2 | {food} |\n| Todo | 1 | {total} |\n| Quien no está en la lista | — | Nada |\n" in said
    assert "- 1 persona con más de una cosa" in said and "- Hay un solo rol, Cada cual lo suyo," in said and "La lista se guarda en una tabla, gold.ventas_resumen_permisos, en cafe_data." in said and "The plan is ready. Nothing has been changed yet." in said
    assert {name for name, content in everything(folder).items() if before.get(name) != content} == {"plan.json"} and changed(there) == ([], []) and not there.asked
    assert json.loads((folder / "plan.json").read_text(encoding="utf-8"))["rules"] == {"by_person": {"column": "categoria", "table": TABLE, "role": ROLE, "from": file}}
    before = everything(folder)
    assert says(folder, there, "plan") == said.partition("plan.json\n")[2] and everything(folder) == before

    # with their yes
    said = says(folder, there, "apply")
    assert there.there[PATH] == [["ana.perez@ejemplo.com", "bebida"], ["ana.perez@ejemplo.com", "comida"], ["jefa@ejemplo.com", "*"], ["luis_otra.com#ext#@ejemplo.onmicrosoft.com", "bebida"], ["persona@ejemplo.com", "comida"]]
    assert changed(there)[0] == ["cafe_model.SemanticModel"] and said.count("Match: yes") == 3 and f"The model has its roles: {ROLE}" in said and "The list of people is in gold.ventas_resumen_permisos: 4 people" in said and "next step: check" in said
    assert list(model.lists()) == [TABLE] and state_of(folder)["tables"] == ["gold.ventas_resumen", f"gold.{TABLE}"] and {name: count for name, count in state_of(folder)["people"][f"gold.{TABLE}"].items() if name not in ("sha", "written")} == {"people": 4, "rows": 5}
    files = model.files()
    assert files[next(name for name in files if name.startswith("definition/roles/"))].count("tablePermission") == 2 and f"\ttablePermission '{TABLE}' = FALSE()\n" in "".join(files.values())

    # what each one sees, as the model lets them
    for account, wanted in {"Persona@ejemplo.com": food, "ANA.perez@Ejemplo.com": total, "luis_otra.com#EXT#@ejemplo.onmicrosoft.com": drinks, "jefa@ejemplo.com": total, "nadie@ejemplo.org": "0"}.items():
        assert govern.number(model.answers('EVALUATE ROW("m", [Ventas] + 0)', ROLE, account)["[m]"], "es") == wanted, account

    # and the same again does nothing
    before = everything(folder)
    said = says(folder, there, "apply")
    assert changed(there) == ([], []) and not there.said("job") and everything(folder) == before and "The list of people is already in gold.ventas_resumen_permisos: 4 people" in said
    assert "It is already like this in Fabric: there is nothing to apply." in says(folder, there, "plan")
    project = build.Project(folder)
    assert not project.rules_wait() and not project.changed_by_hand("model", project.in_fabric("model"))


CARD = {"credentialType": "WorkspaceIdentity", "singleSignOnType": "None"}


def with_the_card(there, details=CARD):
    """The person has done the step 4 of share: the model reads with the identity of the workspace, or with another account."""
    there.reply("/connections", {"value": [{"connectivityType": "ShareableCloud", "id": "c1", "connectionDetails": {"type": "AzureDataLakeStorage", "path": "https://somewhere"}}]}, method="GET")
    there.reply("connections/c1", {"id": "c1", "credentialDetails": details}, method="GET")


def listed(tmp_path, monkeypatch, says, rows=PEOPLE, **more):
    """The coffee with its list already in Fabric."""
    folder, there, model = coffee_with(tmp_path, monkeypatch, **more)
    says(folder, there, "draft", "--by-person", "Categoría", "--list", a_list(tmp_path, rows))
    said = says(folder, there, "apply")
    assert "next step: check" in said and model.framed[f"{json.loads((folder / 'plan.json').read_text(encoding='utf-8'))['gold']['table']}_permisos"], said
    return folder, there, model


def test_what_each_person_sees_is_checked(tmp_path, monkeypatch, says):
    folder, there, model = listed(tmp_path, monkeypatch, says)
    food, total = (govern.number(model.coffee.total("Ventas", **only), "es") for only in ({"categoria": ["Comida"]}, {}))
    pieces, before = set(there.items), everything(folder)

    # the account of the guide is not in the list. With the account of whoever looks, nobody else can be asked for
    said = says(folder, there, "check")
    assert f"{ROLE}, asked with the account of this guide, which is not in the list, so it has to see nothing: Ventas 0, Unidades 0, Líneas de venta 0. Match: yes\n" in said and "This proves that whoever is not in the list sees nothing" in said
    assert "NOTE: the others were not asked for one by one: the model still reads the data with the account of whoever looks" in said and "People of the list asked" not in said and "next step: share" in said

    # with the card, one by one: in the role or not in it
    with_the_card(there)
    model.members = set(ACCOUNTS)
    said = says(folder, there, "check")
    assert "People of the list asked for one by one: 4 of 4. They see what the list says: 4\n" in said and "NOTE" not in said
    model.members = set(ACCOUNTS[:3])
    said = says(folder, there, "check")
    assert "They see what the list says: 3\nNOTE: 1 person of the list see less than it says. Most likely they are not in the role yet: step 3 of share" in said and "Match: yes" in said
    model.keys = {ME.lower(), ACCOUNTS[0]}
    said = says(folder, there, "check")
    assert "STOPPED: 1 person of the list see more than it says: they have a key of the workspace, or they are in another role. Do not share the report yet." in said
    model.keys, model.nobody = {ME.lower()}, "The user {} cannot be impersonated, and neither can persona@ejemplo.com"
    said = says(folder, there, "check")
    assert "NOTE: Fabric did not let this account ask as the people of the list (RuntimeError: the user (an account) cannot be impersonated, and neither can (an account)). So what each one sees is not proved: ask one person of each kind" in said
    assert "They see what the list says" not in said and "Match: yes" in said  # the filter was proved with the account of the guide, and only that

    # and with the account of the guide in the list: its part, and everything
    model.nobody = None
    for what, says_it, wanted in (("Comida", "which is in the list with its part", food), ("*", "which is in the list with everything", total)):
        assert "The list of people is in gold.ventas_resumen_permisos: 5 people" in says(folder, there, "people", "--list", a_list(tmp_path, [*PEOPLE, (ME, what)]), "--yes")
        said = says(folder, there, "check")
        assert f"{says_it}: Ventas {wanted}," in said and "Match: yes" in said and "This proves" not in said
    assert set(there.items) == pieces and set(everything(folder)) == set(before)

    # somebody opened the rule in Fabric: it is seen
    file = next(path for path in there.items["cafe_model.SemanticModel"]["sent"] if path.startswith("definition/roles/"))
    for files in ("sent", "files"):
        there.items["cafe_model.SemanticModel"][files][file] = re.sub(rb"= CONTAINS\(.+", b"= CONTAINS('x', 'x'[cuenta], LOWER(USERPRINCIPALNAME()), 'x'[ve], \"*\")".replace(b"x", TABLE.encode()) + b" || CONTAINS('x', 'x'[cuenta], LOWER(USERPRINCIPALNAME()), 'x'[ve], \"*\")".replace(b"x", TABLE.encode()), there.items["cafe_model.SemanticModel"][files][file])
    says(folder, there, "people", "--list", a_list(tmp_path, [*PEOPLE, (ME, "Comida")]), "--yes")
    said = says(folder, there, "check")
    assert f"Ventas 0, and it has to be {food}" in said and "STOPPED: the rule does not do what the list says" in said and "Somebody changed the model in Fabric, after this guide wrote it." in said


def test_when_nobody_can_be_asked(tmp_path, monkeypatch, says):
    folder, there, model = listed(tmp_path, monkeypatch, says)
    model.refused = lambda role, query: "Only an admin can use a role, and persona@ejemplo.com is not one" if role else None
    said = says(folder, there, "check")
    assert "STOPPED: the model could not be asked as somebody of the role, so nobody has checked the list yet. RuntimeError: only an admin can use a role, and (an account) is not one" in said and "Match" not in said


# ---------------------------------------------------------------- the rule, as Power BI writes it

def by_person(column="categoria", table=TABLE, role=ROLE, **more):
    return {"by_person": {"column": column, "table": table, "role": role, "from": "C:/lists/permisos.csv"} | more}


def test_the_rule_as_power_bi_writes_it(tmp_path, monkeypatch):
    plan = example(tmp_path, monkeypatch)
    monkeypatch.setattr(definitions, "model", lambda plan, state, folder, real=definitions.model: real(plan, state | {"tables": [f"gold.{TABLE}"]}, folder))
    without, files = model_of(plan, tmp_path / "without"), model_of(plan | {"rules": by_person()}, tmp_path)
    gold = "definition/tables/ventas_resumen.tmdl".removeprefix("definition/")
    assert {name for name in files if files[name] != without.get(name)} == {"model.tmdl", f"tables/{TABLE}.tmdl", "roles/cada_cual_lo_suyo.tmdl"} and files[gold] == without[gold]
    assert files["model.tmdl"] == without["model.tmdl"] + f"ref table '{TABLE}'\nref role '{ROLE}'\n"
    asks = f"CONTAINS('{TABLE}', '{TABLE}'[cuenta], LOWER(USERPRINCIPALNAME()), '{TABLE}'[ve], "
    assert files["roles/cada_cual_lo_suyo.tmdl"] == f"role '{ROLE}'\n\tmodelPermission: read\n\n\ttablePermission 'ventas_resumen' = {asks}LOWER('ventas_resumen'[Categoría])) || {asks}\"*\")\n\n\ttablePermission '{TABLE}' = FALSE()\n"
    column = "\tcolumn {0}\n\t\tdataType: string\n\t\tisHidden\n\t\tsummarizeBy: none\n\t\tsourceLineageTag: {0}\n\t\tsourceColumn: {0}\n\n"
    assert files[f"tables/{TABLE}.tmdl"] == (f"table '{TABLE}'\n\tisHidden\n\tsourceLineageTag: [gold].[{TABLE}]\n\n{column.format('cuenta')}{column.format('ve')}"
                                              f"\tpartition '{TABLE}' = entity\n\t\tmode: directLake\n\t\tsource\n\t\t\tentityName: {TABLE}\n\t\t\tschemaName: gold\n\t\t\texpressionSource: OneLake\n")


def test_the_part_of_the_model_is_the_same_in_the_plan_and_in_the_state(tmp_path, monkeypatch):
    """Where the file is does not go in it: it is of this computer, and with another one the model is the same."""
    plan = example(tmp_path, monkeypatch)
    there = definitions.rules_in_model({"rules": by_person() | {"export": "none"}})
    assert there == {"roles": [{"name": ROLE, "column": "categoria", "values": [], "hide": [], "list": TABLE}]} == definitions.rules_in_model({"rules": there}) and "C:/lists" not in json.dumps(there)
    marks = [build.made_of(plan | {"rules": rules}, "model") for rules in (by_person(), by_person(**{"from": "D:/another.xlsx"}), by_person(column="producto"), by_person(role="Todos"), {"roles": COFFEE["roles"]})]
    assert marks[0] == marks[1] and len(set(marks)) == 4
    assert "list" not in json.dumps(definitions.rules_in_model({"rules": COFFEE}))


@pytest.mark.parametrize("rules, problem", [
    (by_person(), None), (by_person() | {"export": "none"}, None), ({"export": "shown"}, None), ({"roles": COFFEE["roles"], "export": "all"}, None), (by_person() | {"roles": []}, None),
    ({"export": "never"}, "It can be: none, shown, all."), ({"by_person": ["ana"]}, "has to have four texts"), ({"by_person": {"column": "categoria"}}, "has to have four texts"), (by_person(role=" "), "has to have four texts"),
    (by_person(people=["persona@ejemplo.com"]), "No account goes in it"), (by_person() | {"roles": COFFEE["roles"]}, "it can only have one of the two"),
    (by_person(column="tienda"), "looks at 'tienda', which is not a column of gold with groups. It can be: producto, categoria, mes."), (by_person(column="fecha"), "cannot look at 'fecha', because it has dates. It can be: producto, categoria, mes."),
    (by_person(column="total_ventas"), "which is not a column of gold with groups"), (by_person(table="ventas_resumen"), "not be the one of gold"), (by_person(table="Ventas_Resumen"), "not be the one of gold"),
    (by_person(table="mis permisos"), "cannot be the name of the table with the list"), (by_person(role="Uno, dos"), "without commas"), (by_person(**{"from": "C:/persona@ejemplo.com/permisos.csv"}), "has an @"),
    (by_person(**{"from": "https://a.b/c.csv"}), "and not an address of the web"), ({"roles": [{"name": "A", "column": "categoria", "values": ["Comida"], "list": TABLE}]}, "Do it with draft --by-person")])
def test_what_the_rule_of_a_plan_can_have(tmp_path, monkeypatch, rules, problem):
    problems = build.validate(example(tmp_path, monkeypatch) | {"rules": rules})
    assert (len(problems) == 1 and problem in problems[0]) if problem else not problems, problems


# ---------------------------------------------------------------- the file of the person

@pytest.mark.parametrize("content, wanted", [
    ("Cuenta;Qué ve\nPersona@Ejemplo.com ; Comida\n", [["persona@ejemplo.com", "comida"]]),
    ("persona@ejemplo.com;Comida\npersona@ejemplo.com;Bebida\n", [["persona@ejemplo.com", "bebida"], ["persona@ejemplo.com", "comida"]]),  # without a row of names, and with two things
    ("Qué ve,Cuenta\nComida,\u00a0PERSONA@ejemplo.com\u200b\nComida,persona@ejemplo.com\n", [["persona@ejemplo.com", "comida"]]),  # the other way round, and twice
    ("a\tb\npersona@ejemplo.com\t*\npersona@ejemplo.com\tComida\n", [["persona@ejemplo.com", "*"]]),
    ("\ufeffCuenta;Ve;;\n\nluis_otra.com#EXT#@ejemplo.onmicrosoft.com;Pan \"de  masa\", d'hiver;;\n;;;\n", [["luis_otra.com#ext#@ejemplo.onmicrosoft.com", "pan \"de  masa\", d'hiver"]]),  # empty rows and columns, as an Excel leaves them
    ('Cuenta,Ve\npersona@ejemplo.com,"Postre, café"\n', [["persona@ejemplo.com", "postre, café"]]),
    ("Vende;Ve\nana@ejemplo.com;ana@ejemplo.com\nluis@ejemplo.com;*\n", [["ana@ejemplo.com", "ana@ejemplo.com"], ["luis@ejemplo.com", "*"]])])  # what they see can be an account too: the first column is who signs in
def test_the_list_as_people_write_it(tmp_path, content, wanted):
    for name, encoding in (("a.csv", "utf-8"), ("b.txt", "utf-8"), *([("c.csv", "cp1252")] if not re.search("[\ufeff\u200b]", content) else [])):
        (tmp_path / name).write_bytes(content.encode(encoding))
        assert access.read_list(str(tmp_path / name)) == (wanted, []), (name, encoding)


def test_a_list_in_an_excel(tmp_path):
    openpyxl = pytest.importorskip("openpyxl")
    book = openpyxl.Workbook()
    book.active.title = "Notas"
    sheet = book.create_sheet("Permisos")
    for row in (("Cuenta", "Tienda", None), ("Persona@Ejemplo.com", 12, None), (None, None, None), ("ana.perez@ejemplo.com", "*", None)):
        sheet.append(row)
    book.save(tmp_path / "permisos.xlsx")
    assert access.read_list(f"{tmp_path / 'permisos.xlsx'}#Permisos") == ([["ana.perez@ejemplo.com", "*"], ["persona@ejemplo.com", "12"]], [])
    with pytest.raises(sources.SourceError, match="has these sheets: Notas, Permisos"):
        access.read_list(str(tmp_path / "permisos.xlsx"))


@pytest.mark.parametrize("content, problem", [
    ("", "is empty"), ("Cuenta;Qué ve\n", "is empty"), ("\n;\n", "is empty"), ("Cuenta;Ve;Nombre\npersona@ejemplo.com;Comida;Persona\n", "has 3 columns, and it needs two"), ("persona@ejemplo.com\nana.perez@ejemplo.com\n", "has 1 column, and it needs two"),
    ("Nombre;Ve\nPersona;Comida\n", "has no accounts"), ("Cuenta;Ve\npersona@ejemplo.com;Comida\nana.perez;Bebida\nana.perez@ejemplo;Comida\n", "the rows 3, 4 cannot be used: what is there is not one account"),
    ("Cuenta;Ve\npersona@ejemplo.com, ana.perez@ejemplo.com;Comida\n", "the row 2 cannot be used: what is there is not one account"), ("Cuenta;Ve\npersona@ejemplo.com;\nana.perez@ejemplo.com;Comida\n", "the row 2 cannot be used: it does not say what that person sees"),
    ("ana.perez;Comida\npersona@ejemplo.com;Comida\n", "the row 1 cannot be used")])  # it is not a row of names: somebody would be left out without a word
def test_a_list_that_cannot_be_used(tmp_path, content, problem):
    (tmp_path / "a.csv").write_text(content, encoding="utf-8")
    rows, problems = access.read_list(str(tmp_path / "a.csv"))
    assert len(problems) == 1 and problem in problems[0] and not SECRET.search(problems[0]), problems


def test_a_file_that_is_not_a_list(tmp_path, monkeypatch, says):
    """The person hears it before the plan, in one sentence, and nothing is written."""
    folder, there, _ = coffee_with(tmp_path, monkeypatch)
    (tmp_path / "a.pdf").write_bytes(b"%PDF"), (tmp_path / "b.xlsx").write_bytes(b"not a book of persona@ejemplo.com"), (tmp_path / "c.csv").write_bytes(b"persona@ejemplo.com;\x00\n")
    before = everything(folder)
    for origin, problem in (("nowhere.csv", "The file .*nowhere.csv does not exist"), ("*.csv x", "No file matches")):
        assert re.search(problem, says(folder, there, "draft", "--by-person", "categoria", "--list", str(tmp_path / origin))) and everything(folder) == before
    for origin, problem in (("a.pdf", "has to be a CSV or an Excel, and a.pdf is not one"), ("b.xlsx", "b.xlsx could not be read"), ("c.csv", "c.csv is not a text file")):
        assert problem in says(folder, there, "draft", "--by-person", "categoria", "--list", str(tmp_path / origin)) and changed(there) == ([], []) and not there.asked
        assert f"STOPPED: the plan is not ready.\nFIX: " in (said := says(folder, there, "apply")) and problem in said and not there.asked and "tables" in state_of(folder) and len(state_of(folder)["tables"]) == 1
    for more, problem in ((("--by-person", "categoria"), "one rule for everybody needs two things"), (("--list", "a.csv"), "one rule for everybody needs two things"), (("--by-person", "categoria", "--list", a_list(tmp_path), "--hide", "Cocina: Ventas"), "--hide does not go with it")):
        assert problem in says(folder, there, "draft", *more)


def test_what_the_list_says_and_is_not_in_the_data(tmp_path, monkeypatch, says):
    folder, there, model = coffee_with(tmp_path, monkeypatch)
    said = says(folder, there, "draft", "--by-person", "categoria", "--list", a_list(tmp_path, [("persona@ejemplo.com", "Comida"), ("ana.perez@ejemplo.com", "Postres"), ("ana.perez@ejemplo.com", "Cafe")]))
    assert "- Esto está en la lista, y no en los datos: Categoría = cafe, Categoría = postres. ¿Está escrito igual?" in said and "- Nadie de la lista tiene esto, y solo lo ve quien lo ve todo: Bebida." in said and "| Todo |" not in said and "The plan is ready" in said
    assert "| Categoría = Comida | 1 |" in said and "postres |" not in said
    # the values can be people too: neither the ones of the data nor the ones of the list are said
    monkeypatch.setattr(govern, "personal", lambda table, column: column == "categoria")
    said = says(folder, there, "plan")
    assert "- En la lista hay 2 cosas que ver que no están en los datos. No se dicen aquí" in said and "| Lo suyo: 3 cosas distintas | 2 |  |" in said and not re.search("(?i)postres|cafe,|comida|bebida", said)


# ---------------------------------------------------------------- only the list changes

def test_the_list_changes_and_the_model_does_not(tmp_path, monkeypatch, says):
    folder, there, model = listed(tmp_path, monkeypatch, says)
    food, new = govern.number(model.coffee.total("Ventas", categoria=["Comida"]), "es"), [("Cuenta", "Ve"), ("nueva@ejemplo.com", "Comida"), ("persona@ejemplo.com", "Bebida"), ("ana.perez@ejemplo.com", "Comida"), ("ana.perez@ejemplo.com", "Bebida")]
    before, sent = everything(folder), there.items["cafe_model.SemanticModel"]["sent"]
    said = says(folder, there, "people")
    assert "It is already like this in Fabric: there is nothing to change." in said and "0 que entran, 0 que ya no están y 0 que ven otra cosa" in said
    file = a_list(tmp_path, new, "otra lista.csv")
    said = says(folder, there, "people", "--list", file)
    assert "- Desde la última vez: 1 que entran, 2 que ya no están y 1 que ven otra cosa." in said and f"| Categoría = Comida | 2 | {food} |" in said and "with --yes and the same --list" in said
    assert everything(folder) == before and changed(there) == ([], []) and not there.said("job") and model.answers('EVALUATE ROW("m", [Ventas] + 0)', ROLE, "nueva@ejemplo.com") == {"[m]": 0}
    said = says(folder, there, "people", "--list", file, "--yes")
    assert "The model was not changed." in said and changed(there) == ([], []) and there.items["cafe_model.SemanticModel"]["sent"] is sent and "next step: check" in said
    assert govern.number(model.answers('EVALUATE ROW("m", [Ventas] + 0)', ROLE, "nueva@ejemplo.com")["[m]"], "es") == food and model.answers('EVALUATE ROW("m", [Ventas] + 0)', ROLE, "jefa@ejemplo.com") == {"[m]": 0}
    assert json.loads((folder / "plan.json").read_text(encoding="utf-8"))["rules"]["by_person"]["from"] == file  # an apply does not bring back the list of before
    before = everything(folder)
    assert changed(there) == ([], []) and "already in gold.ventas_resumen_permisos: 3 people" in says(folder, there, "apply") and everything(folder) == before

    # the same file, with other people: look says it, and apply puts it too
    a_list(tmp_path, new[:2], "otra lista.csv")
    assert "NOTE: the list of people of this computer is not the one that Fabric has" in says(folder, there, "look") and f"- the role {ROLE}: Categoría = what the list of people says, in the table {TABLE}\n" in says(folder, there, "look")
    assert "1 person" in says(folder, there, "apply") and changed(there) == ([], []) and there.there[PATH] == [["nueva@ejemplo.com", "comida"]]

    # an empty list, or one that is not there: nothing changes
    before = everything(folder)
    assert "The list of people is empty" in says(folder, there, "people", "--list", a_list(tmp_path, [("Cuenta", "Ve")], "vacía.csv"), "--yes") and there.there[PATH] == [["nueva@ejemplo.com", "comida"]]
    pathlib.Path(file).unlink()
    assert "the file of the list is not on this computer any more. Say where it is, with --list. Nothing was changed." in says(folder, there, "people", "--yes")
    said = says(folder, there, "plan")
    assert "It is already like this in Fabric" in said and "- El fichero de la lista ya no está en este ordenador. La de Fabric se queda como está." in said
    assert "NOTE: The file of the list is not on this computer any more" in says(folder, there, "apply") and there.there[PATH] == [["nueva@ejemplo.com", "comida"]] and everything(folder) == before


def test_people_needs_a_list_in_the_model(tmp_path, monkeypatch, says):
    folder, there, _ = coffee_with(tmp_path, monkeypatch)
    assert "the model does not look at a list of people yet" in says(folder, there, "people", "--list", a_list(tmp_path), "--yes") and not there.asked
    says(folder, there, "draft", "--by-person", "categoria", "--list", a_list(tmp_path))
    assert "the model does not look at a list of people yet" in says(folder, there, "people", "--yes") and not there.asked
    says(folder, there, "apply")
    says(folder, there, "draft", "--by-person", "producto", "--list", a_list(tmp_path, [("persona@ejemplo.com", "Café")]))
    before = there.there[PATH]
    assert "are not the ones that the model has" in says(folder, there, "people", "--yes") and there.there[PATH] == before  # another column needs another rule: that is of apply


@pytest.mark.parametrize("wrong", ["{0}", "AnalysisException: {0}"])
def test_the_notebook_cannot_write(tmp_path, monkeypatch, says, wrong):
    """What a library says when it fails can have the row that it was writing."""
    folder, there, model = coffee_with(tmp_path, monkeypatch)
    says(folder, there, "draft", "--by-person", "categoria", "--list", a_list(tmp_path))
    model.spark.failing = wrong
    said = says(folder, there, "apply")
    assert "STOPPED: the list of people was not saved whole in gold.ventas_resumen_permisos (RuntimeError)." in said and changed(there) == ([], []) and "rules" not in state_of(folder)
    assert state_of(folder)["tables"] == ["gold.ventas_resumen", f"gold.{TABLE}"]  # it can be there half made: remove.py takes it away
    model.spark.failing = None
    assert "next step: check" in says(folder, there, "apply") and changed(there)[0] == ["cafe_model.SemanticModel"]


def test_the_notebook_fails(tmp_path, monkeypatch, says):
    folder, there, model = coffee_with(tmp_path, monkeypatch)
    says(folder, there, "draft", "--by-person", "categoria", "--list", a_list(tmp_path))
    there.story = ["Failed"]
    said = says(folder, there, "apply")
    assert "did not finish: Failed" in said and changed(there) == ([], []) and "rules" not in state_of(folder)


def test_a_table_of_somebody_else(tmp_path, monkeypatch, says):
    folder, there, model = coffee_with(tmp_path, monkeypatch)
    says(folder, there, "draft", "--by-person", "categoria", "--list", a_list(tmp_path))
    there.there |= {PATH.rpartition("/")[0]: True, PATH: [["theirs"]]}
    said = says(folder, there, "apply")
    assert "STOPPED: cafe_data already has gold.ventas_resumen_permisos, and this project did not create it. Nothing was changed." in said and there.there[PATH] == [["theirs"]] and state_of(folder)["tables"] == ["gold.ventas_resumen"] and not there.asked


# ---------------------------------------------------------------- when the list goes away, its table does too: it keeps accounts

PLACES = {"lakehouse": ("lakehouse", PATH), "mine.Lakehouse": ("destination", PATH.replace("cafe_data", "mine")), "warehouse": ("destination", f"sql gold.{TABLE}"), "mine.Warehouse": ("destination", f"sql gold.{TABLE}"), "sqldatabase": ("destination", f"sql gold.{TABLE}"),
          "mine.SQLDatabase": ("destination", f"sql gold.{TABLE}")}


def in_a_place(tmp_path, monkeypatch, says, to):
    """The coffee with its result in another place, which can be of somebody else, and with its list already in Fabric."""
    if to.startswith("mine."):
        monkeypatch.setattr(FakeFabric, "empty", lambda self, workspace, number, real=FakeFabric.empty: (real(self, workspace, number), self.make(to))[0])
    folder, there, model = listed(tmp_path, monkeypatch, says, to=to)
    assert there.there[PLACES[to][1]] and state_of(folder)["tables"] == ["gold.ventas_resumen", f"gold.{TABLE}"]
    there.there |= {PLACES[to][1].replace(TABLE, name): [["theirs"]] for name in ("ventas_resumen", "ventas_resumen_permisos_2")}  # the one of gold, and one of somebody else
    return folder, there, model


@pytest.mark.parametrize("to", PLACES)
@pytest.mark.parametrize("instead", [("--no-roles",), ("--role", "Cocina: Categoría = Comida", "Barra: Categoría = Bebida")])
def test_without_the_list_its_table_is_deleted(tmp_path, monkeypatch, says, to, instead):
    folder, there, model = in_a_place(tmp_path, monkeypatch, says, to)
    path = PLACES[to][1]
    said = says(folder, there, "draft", *instead)
    assert f"- Se borra también la lista de personas: la tabla gold.{TABLE}, en {state_of(folder)['destination']['name']}." in said and there.there[path] and changed(there) == ([], [])
    said = says(folder, there, "apply")
    assert f"Deleted: gold.{TABLE}, inside w.Workspace/" in said and "The list of people is not in Fabric any more" in said and path not in there.there
    assert there.there[path.replace(TABLE, "ventas_resumen")] and there.there[f"{path}_2"] == [["theirs"]]  # and no other one
    state = state_of(folder)
    assert state["tables"] == ["gold.ventas_resumen"] and "people" not in state and not model.lists() and TABLE not in json.dumps(state) and TABLE not in "".join(model.files().values())
    assert set(model.roles()) == ({"Cocina", "Barra"} if "--role" in instead else set())
    before = everything(folder)
    said = says(folder, there, "apply")
    assert changed(there) == ([], []) and not there.said("rm") and not there.said("job") and everything(folder) == before and "Deleted" not in said


def test_the_model_goes_before_the_table_and_the_table_before_the_model(tmp_path, monkeypatch, says):
    """A model that looks for a table that is not there gives an error to everybody: the pretend one too, and apply asks it for its totals."""
    folder, there, model = listed(tmp_path, monkeypatch, says)
    says(folder, there, "draft", "--no-roles")
    says(folder, there, "apply")
    order = [(kind, name) for kind, name, *_ in there.orders if kind in ("import", "rm") and "fabric_starter_look_" not in name]
    assert order == [("import", "cafe_model.SemanticModel"), ("rm", f"cafe_data.Lakehouse/Tables/gold/{TABLE}")]
    there.there.pop(PATH, None)
    model.frame()
    assert model.status == "Completed"


def test_the_model_that_somebody_changed_still_needs_its_table(tmp_path, monkeypatch, says):
    folder, there, model = listed(tmp_path, monkeypatch, says)
    file = folder / "fabric/cafe_model.SemanticModel/definition/tables/ventas_resumen.tmdl"
    file.write_text(file.read_text(encoding="utf-8").replace("#,0.00", "0.00"), encoding="utf-8")
    says(folder, there, "draft", "--no-roles")
    said = says(folder, there, "apply")
    assert "STOPPED: the files of cafe_model were changed by hand" in said and there.there[PATH] and "people" in state_of(folder)


@pytest.mark.parametrize("to", PLACES)
def test_removing_the_project_takes_the_list_away(tmp_path, monkeypatch, says, capsys, to):
    """In a place of the project, it goes with it. In one of somebody else, remove.py deletes the tables of the project, one by one, and the list is one of them."""
    folder, there, model = in_a_place(tmp_path, monkeypatch, says, to)
    path, whole_place = PLACES[to][1], state_of(folder)["destination"]["path"]
    monkeypatch.setattr(sys, "argv", ["remove.py", str(folder)])
    remove.main()
    said = capsys.readouterr().out
    assert (f"gold.ventas_resumen, gold.{TABLE}, inside w.Workspace/{to}. The rest of it is not touched" in said) == to.startswith("mine.") and there.there[path]
    monkeypatch.setattr(sys, "argv", ["remove.py", str(folder), "--yes"])
    remove.main()
    said = capsys.readouterr().out
    if to.startswith("mine."):
        assert path not in there.there and path.replace(TABLE, "ventas_resumen") not in there.there and there.there[f"{path}_2"] == [["theirs"]] and set(there.items) == {to}
    else:
        assert not there.items and f"Deleted: {whole_place}\n" in said  # the whole place, with what it had inside
    clean(folder, there, said)


def test_another_name_for_the_table(tmp_path, monkeypatch, says):
    folder, there, model = listed(tmp_path, monkeypatch, says)
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    plan["rules"]["by_person"]["table"] = "quien_ve"
    definitions.write(folder / "plan.json", plan)
    assert f"- Se borra también la lista de personas: la tabla gold.{TABLE}, en cafe_data." in says(folder, there, "plan")
    says(folder, there, "apply")
    assert PATH not in there.there and there.there[PATH.replace(TABLE, "quien_ve")] and state_of(folder)["tables"] == ["gold.ventas_resumen", "gold.quien_ve"] and list(state_of(folder)["people"]) == ["gold.quien_ve"] and list(model.lists()) == ["quien_ve"]


# ---------------------------------------------------------------- cut at any moment

def as_it_was_asked(folder, there, model, where, rows=5):
    state = state_of(folder)
    assert state["rules"] == {"roles": [{"name": ROLE, "column": "categoria", "values": [], "hide": [], "list": TABLE}]} and state["tables"] == ["gold.ventas_resumen", f"gold.{TABLE}"] and state["people"][f"gold.{TABLE}"]["rows"] == rows, where
    assert len(there.there[PATH]) == rows and model.status == "Completed" and model.framed[TABLE] == there.there[PATH] and list(model.roles()) == [ROLE] and not {"running", "creating", "writing"} & set(state), where
    clean(folder, there, where)


@pytest.mark.parametrize("how", ["before", "after", "late"])
def test_apply_cut_at_any_moment(tmp_path, monkeypatch, capsys, says, how):
    folder, there, model = coffee_with(tmp_path, monkeypatch)
    says(folder, there, "draft", "--by-person", "categoria", "--list", a_list(tmp_path))
    for said, where in every_cut(folder, there, how, lambda: do(folder, "apply", monkeypatch=monkeypatch), monkeypatch, capsys):
        as_it_was_asked(folder, there, model, where)
        there.orders.clear(), there.calls.clear()
        do(folder, "apply", monkeypatch=monkeypatch)
        assert changed(there) == ([], []) and not there.said("job"), where


@pytest.mark.parametrize("how", ["before", "after", "late"])
def test_going_back_to_roles_cut_at_any_moment(tmp_path, monkeypatch, capsys, says, how):
    """In the middle, whoever looks sees the old rule or the new one, and never a model without its table."""
    folder, there, model = listed(tmp_path, monkeypatch, says)
    says(folder, there, "draft", "--role", "Cocina: Categoría = Comida")
    for said, where in every_cut(folder, there, how, lambda: do(folder, "apply", monkeypatch=monkeypatch), monkeypatch, capsys):
        state = state_of(folder)
        assert PATH not in there.there and "people" not in state and state["tables"] == ["gold.ventas_resumen"] and list(model.roles()) == ["Cocina"] and model.status == "Completed" and not {"running", "creating", "writing"} & set(state), where
        clean(folder, there, where)


@pytest.mark.parametrize("how", ["before", "after", "late"])
def test_people_cut_at_any_moment(tmp_path, monkeypatch, capsys, says, how):
    folder, there, model = listed(tmp_path, monkeypatch, says)
    file = a_list(tmp_path, [("nueva@ejemplo.com", "Comida"), ("persona@ejemplo.com", "*")], "otra.csv")
    for said, where in every_cut(folder, there, how, lambda: do(folder, "people", "--list", file, "--yes", monkeypatch=monkeypatch), monkeypatch, capsys):
        as_it_was_asked(folder, there, model, where, rows=2)
        do(folder, "apply", monkeypatch=monkeypatch)  # and apply has nothing else to say about it
        as_it_was_asked(folder, there, model, where, rows=2)


def test_without_time_the_list_goes_on(tmp_path, monkeypatch, capsys, says):
    folder, there, model = coffee_with(tmp_path, monkeypatch)
    says(folder, there, "draft", "--by-person", "categoria", "--list", a_list(tmp_path))
    for first, said, where in every_end(folder, there, lambda: do(folder, "apply", monkeypatch=monkeypatch), monkeypatch, capsys):
        as_it_was_asked(folder, there, model, where)


def test_a_change_of_the_list_that_was_cut_does_not_stay_half_done(tmp_path, monkeypatch, says):
    """The notebook could write, and nobody saw it. If the person puts back the list of before, it has to be written again."""
    folder, there, model = listed(tmp_path, monkeypatch, says)
    before = there.there[PATH]
    monkeypatch.setattr(access, "run_once", lambda workspace, code: (model.as_role(code), sys.exit("STOPPED: cut"))[0])
    says(folder, there, "people", "--list", a_list(tmp_path, [("nueva@ejemplo.com", "*")], "otra.csv"), "--yes")
    assert there.there[PATH] == [["nueva@ejemplo.com", "*"]]
    monkeypatch.setattr(access, "run_once", fabric.run_once)
    says(folder, there, "people", "--list", a_list(tmp_path), "--yes")
    assert there.there[PATH] == before == model.framed[TABLE]


@pytest.mark.parametrize("to", ["warehouse", "sqldatabase"])
def test_the_copy_that_the_model_reads_is_late(tmp_path, monkeypatch, says, to):
    folder, there, model = in_a_place(tmp_path, monkeypatch, says, to)
    now, model.late = fabric.time.time, 3
    monkeypatch.setattr(fabric.time, "time", lambda: now() + there.clock)
    said = says(folder, there, "people", "--list", a_list(tmp_path, [("nueva@ejemplo.com", "*")]), "--yes")
    assert said.count("that the model reads is not ready yet. Waiting...") == 3 and "The model was not changed." in said and model.framed[TABLE] == [["nueva@ejemplo.com", "*"]]
    model.late, file = math.inf, a_list(tmp_path, [("persona@ejemplo.com", "*")])
    monkeypatch.setattr(fabric, "PATIENCE", 200)
    for said in (says(folder, there, "people", "--list", file, "--yes"), says(folder, there, "people", "--yes")):
        assert "NOT FINISHED YET, and nothing is wrong: the list is saved, and the copy that the model reads is not ready yet." in said and "The model was not changed" not in said
    said = says(folder, there, "people", "--yes")  # it does not begin to count again: if it did, it would never say how it ended
    assert "already in gold.ventas_resumen_permisos: 1 person" in said and "STOPPED: the list is saved, and the model does not have it yet. Until it does, it lets people see what the list of before said." in said and "And do the same again in a few minutes" in said
    model.late = 0
    assert "It has the list of now" in says(folder, there, "people", "--yes") and model.framed[TABLE] == [["persona@ejemplo.com", "*"]]


# ---------------------------------------------------------------- with the card

def test_the_card_has_to_read_the_list_first(tmp_path, monkeypatch, says):
    folder, there, model = coffee_with(tmp_path, monkeypatch)
    says(folder, there, "draft", "--role", "Cocina: Categoría = Comida", "Todo el bar: todo")
    says(folder, there, "apply")
    with_the_card(there)
    said = says(folder, there, "draft", "--by-person", "categoria", "--list", a_list(tmp_path))
    assert "- Se quita Cocina y Todo el bar: quien esté solo ahí dejará de ver datos." in said and "- El modelo ya lee los datos con la tarjeta, y la tarjeta todavía no puede leer esa tabla." in said and f"- {govern.WORDS['es']['again']}" in said
    said = says(folder, there, "apply")
    assert "WARNING: the model has not changed yet" in said and "the role LecturaInforme, and in Selected data, mark gold.ventas_resumen_permisos too." in said and "next step: apply again" in said
    assert changed(there) == ([], []) and there.there[PATH] and set(model.roles()) == {"Cocina", "Todo el bar"} and not model.lists() and len(state_of(folder)["rules"]["roles"]) == 2
    assert "nothing uses any more" not in says(folder, there, "look")
    said = says(folder, there, "apply")
    assert changed(there)[0] == ["cafe_model.SemanticModel"] and list(model.roles()) == [ROLE] and "next step: check" in said
    said = says(folder, there, "share")
    assert "solo la tabla gold.ventas_resumen, y la de la lista, gold.ventas_resumen_permisos." in said and "3. **Pon a todas las personas en el rol.**" in said and f"Elige el rol, {ROLE}," in said and not there.said("import")


def test_a_place_without_roles_of_onelake_does_not_stop(tmp_path, monkeypatch, says):
    """In a warehouse, the card reads everything that there is in it: nobody has to do anything."""
    folder, there, model = coffee_with(tmp_path, monkeypatch, to="warehouse")
    with_the_card(there)
    said = says(folder, there, "draft", "--by-person", "categoria", "--list", a_list(tmp_path))
    assert "la tarjeta todavía no puede leer esa tabla" not in said
    assert "next step: check" in says(folder, there, "apply") and list(model.roles()) == [ROLE]


# ---------------------------------------------------------------- Production, and the versions

def test_the_list_does_not_travel_to_production(tmp_path, monkeypatch, capsys):
    """Each workspace has its own one. The model of Production is not born looking for a table that is not there, and one that is there already stays as it was."""
    from test_ship import Shop
    shop = Shop(tmp_path, monkeypatch, capsys, days=0)
    model = Listed(shop.tests, monkeypatch)
    model.there.reply("/roleAssignments", {"value": []}, method="GET")
    file = a_list(tmp_path)

    def rules(command, *more):
        do(shop.folder, command, *more, monkeypatch=monkeypatch)
        return capsys.readouterr().out

    def stops(*orders):
        before, pieces = everything(shop.copy) if shop.copy.exists() else {}, json.dumps(sorted(shop.other.items))
        for command in orders:
            said = shop.do(command, code=1 if command == "plan" else "stops" if command == "deploy" else None)
            assert "In Tests, who sees what comes from a list of people, and that does not travel to Production yet" in said and said.count("FIX: ") == 1 and not SECRET.search(said), said
        assert everything(shop.copy) == before and json.dumps(sorted(shop.other.items)) == pieces and not shop.other.said("import")

    # it is the first time: nothing is made there
    monkeypatch.setattr(govern, "reads_with", lambda project: "who")
    rules("draft", "--by-person", "categoria", "--list", file)
    rules("apply")
    shop.do("draft", "--production", shop.story["production"])
    stops("plan", "deploy")
    assert not shop.other.items and not SECRET.search("".join(content.decode("utf-8", "replace") for content in everything(shop.copy).values()))

    # with roles, it travels. And then, a list in Tests again: Production stays with its roles
    rules("draft", "--role", "Cocina: Categoría = Comida")
    rules("apply")
    shop.trip()
    shop.other.orders.clear()
    rules("draft", "--by-person", "categoria", "--list", file)
    assert "it does not travel: who sees what" in shop.do("plan")  # it waits for their yes in Tests
    rules("apply")
    stops("plan", "deploy")
    assert [role["name"] for role in shop.state()["rules"]["roles"]] == ["Cocina"] and f"sql gold.{TABLE}" not in shop.other.there and not [name for name in shop.other.there if TABLE in name]


def test_the_copy_in_production_does_not_change_its_list(tmp_path, monkeypatch, says):
    folder, copy, there, other = two(tmp_path, monkeypatch)
    deploy(folder, copy)
    for command, *more in (("people", "--yes"), ("draft", "--by-person", "categoria", "--list", a_list(tmp_path)), ("apply",), ("draft", "--export", "none")):
        assert "This is the copy in Production. Change it in Tests" in says(copy, other, command, *more) and not other.said("import")


@pytest.fixture
def versions(git, monkeypatch, capsys):
    """A command of save-versions, and everything that its Git keeps."""
    def run(folder, command, *more):
        fabric.NOW["order"] = None
        monkeypatch.setattr(sys, "argv", ["versions.py", command, str(folder), *more])
        capsys.readouterr()
        try:
            saves.main("look", "save", "history", "show", "back")
            ended = ""
        except SystemExit as ending:
            ended = str(ending)
        said = capsys.readouterr().out + ended
        if (folder / ".git").exists():
            kept = subprocess.run(["git", "-C", str(folder), "log", "--all", "-p", "--stat", "--format=%H %an %ae %B"], capture_output=True, check=True).stdout.decode("utf-8", "replace")
            files = subprocess.run(["git", "-C", str(folder), "ls-tree", "-r", "--name-only", "HEAD"], capture_output=True, check=True).stdout.decode("utf-8", "replace")
            assert "plan.json" in files and "definition/model.tmdl" in kept and not SECRET.search(kept) and "permisos.csv" not in files and "state.json" not in files, files
        assert not SECRET.search(said), said
        return said
    return run


def test_no_account_in_the_versions(tmp_path, monkeypatch, says, versions):
    """The list of the person is in the folder of the project itself, which is where Git is. In what is saved there is the rule, and where the file is."""
    folder, there, model = coffee_with(tmp_path, monkeypatch)
    file = a_list(folder)
    assert "persona@ejemplo.com" in pathlib.Path(file).read_text(encoding="utf-8").lower()
    assert "Version 1, saved" in versions(folder, "save", "--message", "Sin roles")
    says(folder, there, "draft", "--by-person", "categoria", "--list", file, but=["permisos.csv"])
    says(folder, there, "apply", but=["permisos.csv"])
    assert "Version 2, saved" in versions(folder, "save", "--message", "Con la lista")
    says(folder, there, "people", "--list", a_list(folder, [*PEOPLE, ("nueva@ejemplo.com", "Comida")]), "--yes", but=["permisos.csv"])
    assert "Nothing has changed since version 2" in versions(folder, "look")  # the list is not of the code: another one is not another version
    versions(folder, "show", "2")

    # the model of before the list does not come back alone: who sees what has its own order
    before, held = everything(folder), there.there[PATH]
    said = versions(folder, "back", "--to", "1")
    assert "STOPPED: since version 1, more than the code has changed: who sees what, and what each thing is (/fabric-starter:data-rules)." in said and "They can go back to: 2." in said and everything(folder) == before and there.there[PATH] == held
    assert "It is already as in version 2: nothing was changed" in versions(folder, "back", "--to", "2")
    says(folder, there, "draft", "--no-roles", but=["permisos.csv"])
    says(folder, there, "apply", but=["permisos.csv"])
    assert PATH not in there.there and "STOPPED" in versions(folder, "back", "--to", "2") and list(model.roles()) == []  # and a model with a list does not come back without its table
    versions(folder, "back", "--to", "1")
    assert not model.lists() and "by_person" not in (folder / "plan.json").read_text(encoding="utf-8")


def test_a_place_with_an_account_in_it_is_not_written(tmp_path, monkeypatch, says):
    """plan.json goes in the versions, and there are folders with the account of the person in their name."""
    folder, there, model = coffee_with(tmp_path, monkeypatch)
    place = tmp_path / "persona@ejemplo.com"
    place.mkdir()
    before = (folder / "plan.json").read_bytes()
    said = says(folder, there, "draft", "--by-person", "categoria", "--list", a_list(place))
    assert "has an @" in said and "Nothing was changed" in said and (folder / "plan.json").read_bytes() == before
