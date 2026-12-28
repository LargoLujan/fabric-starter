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
        self.place, self.rows, self.schema, self.write = place, rows, schema, self

    def format(self, kind):
        return self

    def mode(self, how):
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
        self.place.keep(path or self.table, self.rows)

    def synapsesql(self, name):
        self.place.keep(name.partition(".")[2], self.rows)


class Spark:
    """What a notebook needs to write a table and to read it, wherever gold is. The tables are where the pretend Fabric has them. failing: what it says instead of writing."""

    def __init__(self, there):
        self.there, self.failing, self.read, driver = there, None, self, types.SimpleNamespace(SQLServerDriver=lambda: types.SimpleNamespace(connect=lambda url, properties: self))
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

    def keep(self, name, rows):
        if self.failing:
            raise RuntimeError(self.failing.format(json.dumps(rows)))
        path = self.where(name)
        self.there.there |= {path.rpartition("/")[0]: True, path: rows} if "/" in path else {path: rows}

    def format(self, kind):
        return self

    def options(self, dbtable, **more):
        self.table = dbtable
        return self

    def load(self, path=None):
        rows = self.there.there[self.where(path or self.table)]
        return Frame(self, rows, None)

    # ------------------------------------------------ the connection to a database

    def createStatement(self):
        return self

    def execute(self, statement):
        """What an instruction of SQL does here. If it answers with a value, it is in answer."""
        if found := re.fullmatch(r"SELECT (OBJECT|SCHEMA)_ID\('([\w.]+)'\)", statement):
            self.answer = "7" if found.group(1) == "SCHEMA" or f"sql {found.group(2)}" in self.there.there else None
            return True
        if found := re.fullmatch(r"(?:DROP TABLE IF EXISTS|DELETE FROM) ([\w.]+)", statement):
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
    assert list(model.lists()) == [TABLE] and state_of(folder)["tables"] == ["gold.ventas_resumen", f"gold.{TABLE}"] and state_of(folder)["people"] == {f"gold.{TABLE}": {"sha": state_of(folder)["people"][f"gold.{TABLE}"]["sha"], "people": 4, "rows": 5}}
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
