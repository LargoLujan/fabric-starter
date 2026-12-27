"""Who sees what, and what each thing is, as the person asks for it: the commands of data-rules on the coffee. The numbers are the ones of its files, and the model that answers is the one that was
uploaded, with the names of its columns, its totals and its roles: a role that looks for a column that is not there is seen here, as in the real one."""
import json
import re
import sys
import types
import uuid

import pytest

import build
import definitions
import fabric
import govern
import incremental
from conftest import begin
from test_coffee import until_the_second_day
from test_steps import state_of

QUOTED = r"'((?:[^']|'')+)'"


class Text(str):
    """A text of the model: DAX does not look at the capitals."""
    __eq__, __hash__ = lambda self, other: self.casefold() == str(other).casefold(), lambda self: hash(self.casefold())


class Model:
    """The model that is in Fabric now, and answers what DAX asks. coffee: the rows of gold. as_role: the notebook that asks as if it were each role, which is run here."""

    def __init__(self, coffee, monkeypatch):
        self.coffee, self.there, self.refused = coffee, coffee.area, None
        self.there.model, self.there.answer = self.answers, self.as_role
        for name, parts in {"sempy": {}, "sempy.fabric": {"evaluate_dax": self.evaluate_dax}}.items():
            monkeypatch.setitem(sys.modules, name, types.SimpleNamespace(**parts))
        sys.modules["sempy"].fabric = sys.modules["sempy.fabric"]

    def files(self):
        return {path: content.decode("utf-8") for path, content in next(item["sent"] for name, item in self.there.items.items() if name.endswith(".SemanticModel")).items()}

    def roles(self):
        """{name: (its filter, the columns that it cannot see)}."""
        found = {}
        for path, text in self.files().items():
            if path.startswith("definition/roles/"):
                condition = re.search(rf"^\ttablePermission {QUOTED} = (.+)$", text, re.M)
                found[re.match(f"role {QUOTED}\n", text).group(1).replace("''", "'")] = condition and condition.group(2), [one.replace("''", "'") for one in re.findall(rf"^\t\tcolumnPermission {QUOTED}\n\t\t\tmetadataPermission: none$", text, re.M)]
        return found

    def rows(self):
        """The rows of gold with the names that its columns have in the model."""
        self.coffee.catch_up()
        table = next(text for path, text in self.files().items() if path.startswith("definition/tables/"))
        names = {source: (quoted.replace("''", "'") or plain) for quoted, plain, source in re.findall(rf"^\tcolumn (?:{QUOTED}|(\w+))\n(?:\t\t.+\n)*?\t\tsourceColumn: (\w+)$", table, re.M)}
        plan = self.coffee.written("plan")
        month, day = definitions.TEXTS[plan["language"]]["month"], next(name for name, kind in definitions.gold_columns(plan).items() if kind == "date")
        assert list(names) == list(definitions.gold_columns(plan))
        return [{names[name]: Text(value) if isinstance(value, str) else value for name, value in {**row, month: f"{row[day]:%Y-%m}"}.items()} for row in self.coffee.gold]

    def value(self, dax, rows, closed=()):
        """What a part of a question is worth, on some rows. closed: the columns that whoever asks cannot see."""
        if found := re.fullmatch(r"CALCULATE\((COUNTROWS\('.+?'\)|\[[^\]]+\]), (.+)\)", dax):
            return self.value(found.group(1), self.only(rows, found.group(2), closed), closed)
        if found := re.fullmatch(r"\[([^\]]+)\]", dax):
            column = self.coffee.known()[found.group(1)]
            if column in closed:
                raise ValueError(f"The value for '{found.group(1)}' cannot be determined. somebody@company.com cannot see it")
            return round(sum(row[column] for row in rows), 2) if rows else None
        if found := re.fullmatch(rf"(?:DISTINCTCOUNT|COUNTROWS\(DISTINCT)\({QUOTED}\[((?:[^\]]|\]\])+)\]\)+", dax):
            return len({one[self.column(found.group(2), closed)] for one in rows})
        assert re.fullmatch(rf"COUNTROWS\({QUOTED}\)", dax), dax
        return len({tuple(value for name, value in row.items() if name not in self.coffee.known().values()) for row in rows}) or None

    def column(self, name, closed):
        if name.replace("]]", "]") in closed:
            raise ValueError(f"Column '{name}' cannot be found")
        return name.replace("]]", "]")

    def only(self, rows, condition, closed=()):
        """The rows that a condition lets see."""
        def python(found):
            text, _, column, other = found.group(1), found.group(2), found.group(3), found.group(4)
            return repr(text[1:-1].replace('""', '"')) if text else f"row[{self.column(column, closed)!r}]" if column else {"||": " or ", "=": "==", "IN": "in", "{": "(", "}": ",)", "NOT": "not", "DATE": "date"}[other]
        said = re.sub(rf'("(?:[^"]|"")*")|{QUOTED}\[((?:[^\]]|\]\])+)\]|(\|\||=|\bIN\b|\{{|\}}|\bNOT\b|\bDATE\b)', python, condition)
        return [row for row in rows if eval(said, {"date": __import__("datetime").datetime}, {"row": row})]

    def answers(self, query, role=None):
        condition, closed = self.roles()[role] if role else (None, [])
        rows = self.only(self.rows(), condition, []) if condition else self.rows()
        if found := re.fullmatch(rf"EVALUATE TOPN\((\d+), DISTINCT\({QUOTED}\[(.+?)\]\), {QUOTED}\[\3\], ASC\)", query):
            name = self.column(found.group(3), closed)
            return [{f"{found.group(2)}[{name}]": value} for value in sorted({row[name] for row in rows})[:int(found.group(1))]]
        parts = re.split(r'(?:^|, )"(c\d+|m\d+|days|rows|hidden)", ', re.fullmatch(r"EVALUATE ROW\((.+)\)", query).group(1))[1:]
        found = {f"[{name}]": self.value(dax, rows, closed) for name, dax in zip(parts[::2], parts[1::2])}
        return found if role else {name: value for name, value in found.items() if value is not None}  # an empty one does not come in the answer of the API

    def evaluate_dax(self, dataset, dax_string, workspace=None, role=None):
        assert (str(dataset), str(workspace)) == (next(item["id"] for name, item in self.there.items.items() if name.endswith(".SemanticModel")), self.there.number)
        if self.refused:
            raise RuntimeError(self.refused)
        if role not in self.roles():
            raise ValueError(f"The role '{role}' does not exist, or somebody@company.com cannot use it")
        values = list(self.answers(dax_string, role).values())
        return types.SimpleNamespace(iloc=[types.SimpleNamespace(tolist=lambda: values)])

    def as_role(self, code):
        """The temporary notebook, run here as Fabric runs it."""
        left = []
        exec(compile(code, "the notebook", "exec"), {"notebookutils": types.SimpleNamespace(notebook=types.SimpleNamespace(exit=left.append))})
        return json.loads(left[0])


def do(folder, command, *more, monkeypatch):
    """A command of data-rules, as Claude runs it. What it says that it went well with."""
    begin(monkeypatch, fabric.PATIENCE)
    monkeypatch.setattr(sys, "argv", ["rules.py", command, str(folder), *more])
    try:
        govern.main()
    except SystemExit as ended:
        if ended.code:
            raise
