"""Who sees what, and what each thing is, as the person asks for it: the commands of data-rules on the coffee. The numbers are the ones of its files, and the model that answers is the one that was
uploaded, with the names of its columns, its totals and its roles: a role that looks for a column that is not there is seen here, as in the real one."""
import contextlib
import functools
import json
import re
import sys
import types
import uuid

import pytest

import build
import care
import definitions
import fabric
import govern
import test_steps
from coffee import Coffee
from conftest import begin
from fake_fabric import FakeFabric
from test_coffee import until_the_second_day
from test_incremental import example
from test_live_steps import with_live
from test_production import another_total, deploy
from test_sources import draft
from test_steps import ROOT, every_cut, every_end, new_project, state_of, step

QUOTED = r"'((?:[^']|'')+)'"


class Text(str):
    """A text of the model: DAX does not look at the capitals."""
    __eq__, __hash__ = lambda self, other: self.casefold() == str(other).casefold(), lambda self: hash(self.casefold())


class Model:
    """The model that is in Fabric now, and answers what DAX asks. coffee: the rows of gold. as_role: the notebook that asks as if it were each role, which is run here.
    refused: what it says instead of answering one question of a role, or of whoever has none. Without it, what somebody cannot see gives the errors that Microsoft writes."""

    def __init__(self, coffee, monkeypatch):
        self.coffee, self.there, self.refused = coffee, coffee.area, lambda role, query: None
        self.there.model, self.there.answer = self.answers, self.as_role
        for name, parts in {"sempy": {}, "sempy.fabric": {"evaluate_dax": self.evaluate_dax}}.items():
            monkeypatch.setitem(sys.modules, name, types.SimpleNamespace(**parts))
        sys.modules["sempy"].fabric = sys.modules["sempy.fabric"]

    def files(self):
        found = {name.rpartition(".")[2]: item for name, item in self.there.items.items()}["SemanticModel"]  # without it, a KeyError: this Fabric answers a 404
        return {path: content.decode("utf-8") for path, content in found["sent"].items()}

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
        if dax.endswith(" + 0"):
            return self.value(dax.removesuffix(" + 0"), rows, closed) or 0
        if found := re.fullmatch(r"CALCULATE\((COUNTROWS\('.+?'\)|\[[^\]]+\]), (.+)\)", dax):
            return self.value(found.group(1), self.only(rows, found.group(2), closed), closed)
        if found := re.fullmatch(r"\[([^\]]+)\]", dax):
            if found.group(1) not in self.coffee.known() and rows == self.rows():  # a KPI of an approach. The guide only asks for them without a role
                return self.coffee.kpis(self.coffee.written("plan"))[found.group(1)]
            column = self.coffee.known()[found.group(1)]
            if column in closed:
                raise ValueError(f"The value for '{found.group(1)}' cannot be determined. Either the column doesn't exist, or there is no current row for this column. somebody@example.com")
            return round(sum(row[column] for row in rows), 2) if rows else None
        if found := re.fullmatch(rf"(?:DISTINCTCOUNT|COUNTROWS\(DISTINCT)\({QUOTED}\[((?:[^\]]|\]\])+)\]\)+", dax):
            return len({one[self.column(found.group(2), closed)] for one in rows})
        assert re.fullmatch(rf"COUNTROWS\({QUOTED}\)", dax), dax
        return len({tuple(value for name, value in row.items() if name not in self.coffee.known().values()) for row in rows}) or None

    def column(self, name, closed):
        if name.replace("]]", "]") in closed:
            raise ValueError(f"Column '{name}' in table 'x' cannot be found or may not be used in this expression.")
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
        parts = re.split(r'(?:^|, )"(\w+)", ', re.fullmatch(r"EVALUATE ROW\((.+)\)", query).group(1))[1:]
        found = {f"[{name}]": self.value(dax, rows, closed) for name, dax in zip(parts[::2], parts[1::2])}
        return found if role else {name: value for name, value in found.items() if value is not None}  # an empty one does not come in the answer of the API

    def evaluate_dax(self, dataset, dax_string, workspace=None, role=None):
        assert (str(dataset), str(workspace)) == (next(item["id"] for name, item in self.there.items.items() if name.endswith(".SemanticModel")), self.there.number)
        if says := self.refused(role, dax_string):
            raise RuntimeError(says)
        if role and role not in self.roles():
            raise ValueError(f"The role '{role}' does not exist, or somebody@example.com cannot use it")
        values = [value if value is None else str(value) for value in self.answers(dax_string, role).values()]  # each number is a text: that library sends them so
        return types.SimpleNamespace(iloc=[types.SimpleNamespace(tolist=lambda: values)])

    def as_role(self, code):
        """The temporary notebook, run here as Fabric runs it."""
        left = []
        exec(compile(code, "the notebook", "exec"), {"notebookutils": types.SimpleNamespace(notebook=types.SimpleNamespace(exit=left.append))})
        return json.loads(left[0])


def do(folder, command, *more, monkeypatch):
    """A command of data-rules, as Claude runs it."""
    begin(monkeypatch, fabric.PATIENCE)
    monkeypatch.setattr(sys, "argv", ["rules.py", command, str(folder), *more])
    try:
        govern.main()
    except SystemExit as ended:
        if ended.code or command != "plan":  # plan always ends saying if there is something to correct
            raise


PRIVATE = [{"id": str(uuid.uuid4()), "role": role, "principal": {"id": str(uuid.uuid4()), "type": kind, "displayName": name, "userDetails": {"userPrincipalName": "somebody@example.com"}}}
           for role, kind, name in (("Admin", "User", "Somebody Real"), ("Viewer", "User", "Another Person"), ("Viewer", "User", "One More"), ("Viewer", "Group", "The Kitchen Team"), ("Contributor", "ServicePrincipal", "An App"))]


def with_a_model(folder, there, coffee, monkeypatch):
    """The model that answers, and what Fabric says of who is in the workspace: the person, and nobody else."""
    there.reply("/roleAssignments", {"value": PRIVATE[:1]}, method="GET")
    there.reply("/connections", {"value": [{"connectivityType": "Automatic", "connectionDetails": {"type": "AzureDataLakeStorage", "path": "https://somewhere"}}]}, method="GET")
    there.orders.clear()
    return folder, there, Model(coffee, monkeypatch)


def cafe(tmp_path, monkeypatch, **more):
    """The project of who only did the first guide: its data is all loaded each time."""
    folder, there = new_project(tmp_path, monkeypatch, **more)
    there.number, coffee = str(uuid.uuid4()), Coffee(folder, there)
    for name in build.STEPS:
        step(folder, name, monkeypatch=monkeypatch)
    return with_a_model(folder, there, coffee, monkeypatch)


def everything(folder):
    """What there is in the folder of the project, byte by byte."""
    return {file.relative_to(folder).as_posix(): file.read_bytes() for file in folder.rglob("*") if file.is_file()}


def changed(there, wrote=("PATCH",)):
    """What was written in Fabric: the pieces that were uploaded, and the ones whose description was changed. The temporary notebooks are not of the project."""
    names = {item["id"]: name.rpartition(".")[0] for name, item in there.items.items()}
    return [name for kind, name, *_ in there.orders if kind in ("import", "rm") and "fabric_starter_look_" not in name], [names.get(path.split("/")[3]) for method, path, _ in there.calls if method in wrote]


def shown(value, lang):
    """A number as the report shows it."""
    text = f"{value:,.1f}".removesuffix(".0")
    return text.translate(str.maketrans(",.", ".,")) if lang == "es" else text


ADDS_UP, SAYS = "WHAT IT ADDS UP TO", "- {}: {} in gold, and {} in the report. Match: {}"  # the part of look with the totals, as the guide calls it, and each one of its lines
KITCHEN, COUNTER, ACCOUNTING = {"es": "Cocina", "en": "Kitchen"}, {"es": "Barra", "en": "Counter"}, {"es": "Gestoría", "en": "Accounting"}
ROLES = {"es": ("Cocina: Categoría = Comida", "Barra: Categoría = Bebida", "Gestoría: todo"), "en": ("Kitchen: Category = Food", "Counter: Category = Drinks", "Accounting: all")}


@pytest.mark.parametrize("lang", ["es", "en"])
def test_the_whole_story(tmp_path, monkeypatch, capsys, lang):
    """What the videos show, from the first question to the way back. No number is written here: each one is the one of the files of the coffee."""
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch, lang=lang)
    folder, there, model = with_a_model(folder, there, coffee, monkeypatch)
    column, category = {"es": ("categoria", "Categoría"), "en": ("category", "Category")}[lang]
    food, drinks = {"es": ("Comida", "Bebida"), "en": ("Food", "Drinks")}[lang]
    sales, units, lines = coffee.known()
    seen = {who: [shown(coffee.total(name, **only), lang) for name in (sales, units, lines)] for who, only in {KITCHEN[lang]: {column: [food]}, COUNTER[lang]: {column: [drinks]}, ACCOUNTING[lang]: {}}.items()}
    everything_said = ""

    def says(command, *more):
        nonlocal everything_said
        capsys.readouterr()
        there.orders.clear()
        there.calls.clear()
        do(folder, command, *more, monkeypatch=monkeypatch)
        everything_said += (said := capsys.readouterr().out)
        return said

    # it looks, and it asks
    before = everything(folder)
    said = says("look")
    assert "- Admin: 1 person\nnobody else is in it\n" in said and "- it has no roles: whoever sees its data sees every row\nhow the model reads the data: with the account of whoever looks" in said
    assert f"- by {category}: {', '.join(sorted((food, drinks)))}\n" in said and said.rstrip().endswith("ASK: who is going to look at the report, and what does each one have to see?")
    assert "COLUMNS THAT LOOK PERSONAL, only by their names: none\n" in said and f"the totals {sales}, {units}, {lines}; the table" in said
    adds_up = f"\n\n{ADDS_UP}, read in Fabric now\n" + "\n".join(SAYS.format(name, value, value, "yes") for name, value in zip((sales, units, lines), seen[ACCOUNTING[lang]])) + "\n\nWITHOUT A DESCRIPTION: "
    assert adds_up in said

    # who sees what, and nothing has changed
    said, words = says("draft", "--role", *ROLES[lang]), govern.WORDS[lang]
    table = [f"| {KITCHEN[lang]} | {category} = {food} | {seen[KITCHEN[lang]][0]} |", f"| {COUNTER[lang]} | {category} = {drinks} | {seen[COUNTER[lang]][0]} |", f"| {ACCOUNTING[lang]} | {words['all']} | {seen[ACCOUNTING[lang]][0]} |", words["none"]]
    assert "\n".join([words["head"].format(total=sales), "|---|---|---|", *table]) in said and "The plan is ready. Nothing has been changed yet." in said
    assert "- " + words["whole"].format(roles=f"{KITCHEN[lang]} {words['and']} {COUNTER[lang]}") in said and f"- {words['nobody']}\n- {words['keys']}\n" in said
    assert {name for name, content in everything(folder).items() if before.get(name) != content} == {"plan.json"} and changed(there) == ([], [])
    before = everything(folder)
    assert says("plan") == said.partition("plan.json\n")[2] and everything(folder) == before

    # with their yes, inside the model
    said = says("apply")
    assert changed(there) == (["cafe_model.SemanticModel"], []) and said.count("Match: yes") == 3 and "NOTE" not in said and "next step: check" in said
    assert {name: condition for name, (condition, closed) in model.roles().items()} == {KITCHEN[lang]: f"'{coffee.written('plan')['gold']['table']}'[{category}] = \"{food}\"", COUNTER[lang]: f"'{coffee.written('plan')['gold']['table']}'[{category}] = \"{drinks}\"", ACCOUNTING[lang]: None}
    pieces = set(there.items)

    # and the model is asked as if it were each role
    said = says("check")
    for role, numbers in seen.items():
        assert f"{role}: {sales} {numbers[0]}, {units} {numbers[1]}, {lines} {numbers[2]}. Match: yes\n" in said
    assert f"{KITCHEN[lang]} and {COUNTER[lang]} add up to the total: nothing is left out." in said and "next step: share" in said and set(there.items) == pieces and changed(there) == ([], [])

    # what only the person can do, in its order
    before = everything(folder)
    said = says("share")
    steps = re.findall(r"^(\d)\. \*\*(.+?)\*\*", said, re.M)
    assert [number for number, _ in steps] == list("12345") and [("rol" in name.lower(), "tarjeta" in name or "card" in name) for _, name in steps] == [(False, True), (False, False), (True, False), (False, True), (False, False)]
    assert all(re.search(rf"^{number}\. .+{words}", said, re.M) for number, words in ((2, "lakehouses/"), (3, "Security"), (4, "Gateway and cloud connections"), (5, "reports/")))
    assert f"{', '.join(seen)}." in said and everything(folder) == before and not there.calls and not there.orders

    # somebody does not have to see a total
    said = says("draft", "--hide", f"{COUNTER[lang]}: {sales.lower()}")
    assert f"| {COUNTER[lang]} | {category} = {drinks}, {words['without']} {sales} | {words['hidden']} |" in said and f"- {words['again']}\n" in said
    broken = next(line for line in said.splitlines() if line.startswith(f"- {words['breaks'].format(role=COUNTER[lang], hidden=sales, charts='#').partition('#')[0]}"))
    assert words["card"] in broken and broken.count(f"{sales} ") >= 3
    assert "NOTE: cafe_model has roles, and it was written again. Look in Fabric that the people are still in theirs" in says("apply")
    assert f"{COUNTER[lang]}: {units} {seen[COUNTER[lang]][1]}, {lines} {seen[COUNTER[lang]][2]}, {sales} hidden, as it has to be. Match: yes" in says("check")

    # what each thing is: Claude makes the first words better, and the person changes one
    said = says("draft", "--describe")
    assert "These are only first words" in said and "Nothing has been changed in Fabric" in said and changed(there) == ([], [])
    plan = coffee.written("plan")
    describe = plan["rules"]["describe"]
    assert set(describe["items"]) == set(state_of(folder)["items"]) and set(describe["columns"]) == set(definitions.groups_of(plan)) and list(describe["measures"]) == [sales, units, lines] and describe["table"]
    describe["measures"][sales] = {"es": "Lo vendido, sin IVA", "en": "What was sold, before tax"}[lang]
    definitions.write(folder / "plan.json", plan)
    said = says("plan")
    assert f"| {words['total'].format(name=sales)} | {describe['measures'][sales]} |\n" in said and f"- {words['public']}\n- {words['stay'].format(roles=govern.in_words(seen, words))}\n- {words['again']}\n" in said and changed(there) == ([], [])
    said = says("apply")
    uploaded, described = changed(there)
    assert uploaded == ["cafe_model.SemanticModel"] and sorted(described) == sorted(name.rpartition(".")[0] for name in there.items) and f"{len(described)} descriptions written in Fabric" in said
    assert {name: item["description"] for name, item in there.items.items()} == {f"{state_of(folder)['names'][kind]}.{build.KINDS[kind]}": about for kind, about in describe["items"].items()}
    assert f"\n\t/// {describe['measures'][sales]}\n\tmeasure '{sales}' = " in next(text for path, text in model.files().items() if path.startswith("definition/tables/"))
    assert state_of(folder)["rules"] == {**definitions.rules_in_model(plan), "describe": describe} and len(model.roles()) == 3
    said = says("look")
    assert f"- the role {COUNTER[lang]}: {category} = {drinks}, without {sales}\n" in said and "WITHOUT A DESCRIPTION: none, everything has one" in said and "ASK" not in said
    assert adds_up in said  # whoever has a key also sees the total that is hidden from a role
    assert "It is already like this in Fabric: there is nothing to apply." in says("plan")

    # once more: there is nothing left to do
    before = everything(folder)
    said = says("apply")
    assert said == "cafe_model already has its part of the plan\nThe pieces already have their descriptions\n" and changed(there) == ([], []) and everything(folder) == before
    build.status(build.Project(folder))
    said = capsys.readouterr().out
    assert "next step: none, the project is built" in said

    # and without roles again: first the card, then the report, and only then this
    said = says("draft", "--no-roles")
    assert [said.index(word) for word in ("Maps to", "Refresh now", "Direct access", "Links", "WARNING: without roles", "ASK: have they done the first two steps")] == sorted(said.index(word) for word in ("Maps to", "Refresh now", "Direct access", "Links", "WARNING: without roles", "ASK: have they done the first two steps"))
    assert words["card is out"].strip() in said and changed(there) == ([], [])
    said = says("apply")
    assert "WARNING: the model has no roles now" in said and not model.roles() and "roles" not in state_of(folder)["rules"] and state_of(folder)["rules"]["describe"] == describe and changed(there) == (["cafe_model.SemanticModel"], [])
    with pytest.raises(SystemExit, match="the model has no roles, so there is nothing to check"):
        do(folder, "check", monkeypatch=monkeypatch)
    assert re.search(rf"^3\. .+{'No hay roles' if lang == 'es' else 'There are no roles'}", says("share"), re.M)
    assert not re.search("Somebody|example.com|@", everything_said) and there.items.keys() == pieces


# ---------------------------------------------------------------- what goes wrong

DESCRIBED = {"items": {"lakehouse": "Las tablas del café", "model": "Los totales", "report": "El informe"}, "table": "Lo que se vende cada día", "columns": {}, "measures": {"Ventas": "Lo vendido"}}
WANTED = {"roles": [{"name": "Cocina", "column": "categoria", "values": ["Comida"], "hide": []}, {"name": "Barra", "column": "categoria", "values": ["Bebida"], "hide": ["Ventas"]}, {"name": "Gestoría", "column": None, "values": [], "hide": []}],
          "describe": DESCRIBED}


def write_rules(folder, rules):
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8")) | {"rules": rules}
    definitions.write(folder / "plan.json", {part: about for part, about in plan.items() if about is not None})


def as_it_was_asked(folder, there, model, rules=WANTED):
    """Everything of the plan is in Fabric, and written down."""
    state = state_of(folder)
    assert state["rules"] == {**definitions.rules_in_model({"rules": rules}), "describe": {part: about for part, about in rules["describe"].items() if about}}
    assert set(model.roles()) == {role["name"] for role in rules["roles"]} and not {"running", "creating", "writing"} & set(state) and not (folder / "loading.lock").exists()
    assert {name: item["description"] for name, item in there.items.items() if item.get("description")} == {"cafe_data.Lakehouse": "Las tablas del café", "cafe_model.SemanticModel": "Los totales", "cafe_report.Report": "El informe"}


@pytest.mark.parametrize("how", ["before", "after", "late"])
def test_cut_at_any_moment_the_same_apply_ends_the_work(tmp_path, monkeypatch, capsys, how):
    folder, there, model = cafe(tmp_path, monkeypatch)
    write_rules(folder, WANTED)
    for said, where in every_cut(folder, there, how, lambda: do(folder, "apply", monkeypatch=monkeypatch), monkeypatch, capsys):
        as_it_was_asked(folder, there, model)
        there.orders.clear(), there.calls.clear()
        do(folder, "apply", monkeypatch=monkeypatch)
        assert changed(there) == ([], []), where  # there was nothing left to do


def test_without_time_apply_ends_by_itself_and_the_same_one_goes_on(tmp_path, monkeypatch, capsys):
    folder, there, model = cafe(tmp_path, monkeypatch)
    write_rules(folder, WANTED)
    for first, said, where in every_end(folder, there, lambda: do(folder, "apply", monkeypatch=monkeypatch), monkeypatch, capsys):
        as_it_was_asked(folder, there, model)
        assert "NEXT: do apply again. It goes on from where it was, and does nothing twice." in first or "NEXT: do the same again. It " in first, where


def test_with_time_for_one_description_each_time(tmp_path, monkeypatch, capsys):
    """A project can have many pieces, and each one is a question to Fabric: it does not wait for the last one to look at the clock."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    write_rules(folder, {"describe": {"items": DESCRIBED["items"]}})
    monkeypatch.setattr(fabric, "time_left", lambda: -1 if changed(there)[1] else 500)
    done = []
    for left in range(len(DESCRIBED["items"]), 0, -1):
        there.calls.clear(), capsys.readouterr()
        with contextlib.suppress(SystemExit) if left > 1 else contextlib.nullcontext():
            do(folder, "apply", monkeypatch=monkeypatch)
        done += changed(there)[1]
        assert len(changed(there)[1]) == 1 and ("NOT FINISHED YET" in capsys.readouterr().out) == (left > 1)
    assert sorted(done) == ["cafe_data", "cafe_model", "cafe_report"] and state_of(folder)["rules"]["describe"]["items"] == DESCRIBED["items"]


@pytest.mark.parametrize("how", ["before", "after", "late"])
def test_a_check_that_is_cut_leaves_nothing_behind(tmp_path, monkeypatch, capsys, how):
    folder, there, model = cafe(tmp_path, monkeypatch)
    write_rules(folder, WANTED)
    do(folder, "apply", monkeypatch=monkeypatch)
    pieces = set(there.items)
    for said, where in every_cut(folder, there, how, lambda: do(folder, "check", monkeypatch=monkeypatch), monkeypatch, capsys):
        assert said.count("Match: yes") == 3 and "Match: NO" not in said, where
        late = {f"w.Workspace/{name}" for name in set(there.items) - pieces}  # a temporary notebook whose order arrived after everything: it is written down, and the next command deletes it
        assert late <= {fabric.read_note(note)[0] for note in fabric.OPEN.glob("*.txt")} and (how == "late" or not late), where


def refused(folder, command, *more, monkeypatch, says):
    """A command that stops, and what it says. Nothing private is in it."""
    with pytest.raises(SystemExit) as ended:
        do(folder, command, *more, monkeypatch=monkeypatch)
    assert re.search(says, str(ended.value)) and "example.com" not in str(ended.value), ended.value
    return str(ended.value)


def with_rules(tmp_path, monkeypatch, rules=WANTED, **more):
    """The coffee with its rules already in Fabric."""
    folder, there, model = cafe(tmp_path, monkeypatch, **more)
    write_rules(folder, rules)
    do(folder, "apply", monkeypatch=monkeypatch)
    there.orders.clear(), there.calls.clear()
    return folder, there, model


@pytest.mark.parametrize("rules", ["all of them", "only of the pieces"])
def test_two_windows_at_once(tmp_path, monkeypatch, rules):
    folder, there, model = cafe(tmp_path, monkeypatch)
    write_rules(folder, WANTED if rules == "all of them" else {"describe": {"items": {"report": "Las ventas"}}})  # with the second, the model is not written
    (folder / "loading.lock").write_text(f"{build.os.getpid()} apply\n", encoding="utf-8")
    before = everything(folder)
    refused(folder, "apply", monkeypatch=monkeypatch, says="another apply of this project started at .+ and has not finished. Nothing was done")
    assert everything(folder) == before and changed(there) == ([], [])


def in_fabric_now(there, path, old, new):
    """Somebody changes a file of the model in Fabric."""
    item = next(item for name, item in there.items.items() if name.endswith(".SemanticModel"))
    for files in ("sent", "files"):  # the same model: what it answers, and how Fabric gives it
        before = item[files].get(path, b"").decode("utf-8")
        after = before.replace(old, new) if old else new
        assert after != before
        item[files] = {**item[files], path: after.encode("utf-8")}


def test_a_model_that_somebody_changed_in_fabric(tmp_path, monkeypatch, capsys):
    folder, there, model = with_rules(tmp_path, monkeypatch)
    in_fabric_now(there, "definition/roles/cocina.tmdl", '"Comida"', '"Bebida"')
    before = everything(folder)
    capsys.readouterr()
    do(folder, "look", monkeypatch=monkeypatch)
    assert "WARNING: somebody changed the model in Fabric after this guide wrote it" in capsys.readouterr().out
    do(folder, "plan", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "WARNING: somebody changed the model in Fabric" in said and "ASK: can that change go?" in said and "already like this" not in said
    said = refused(folder, "check", monkeypatch=monkeypatch, says="some role does not see what it has to. Do not share the report yet. Somebody changed the model in Fabric")
    assert re.search(r"Cocina: Ventas [\d.,]+, and it has to be [\d.,]+, .+ Match: NO, something is wrong", capsys.readouterr().out)
    do(folder, "apply", monkeypatch=monkeypatch)  # the same plan: the change of that person stays, and it is said
    assert "WARNING: somebody changed cafe_model in Fabric" in capsys.readouterr().out and everything(folder) == before and changed(there) == ([], [])
    write_rules(folder, {**WANTED, "roles": WANTED["roles"][:2]})  # another plan: it is not lost without a yes either
    refused(folder, "apply", monkeypatch=monkeypatch, says="cafe_model was changed in Fabric, after this guide wrote it. Nothing was changed now")
    assert changed(there) == ([], []) and model.roles()["Cocina"][0].endswith('"Bebida"')
    write_rules(folder, WANTED)
    do(folder, "apply", "--replace", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "A copy of how it was is in" in said and "next step: check" in said and changed(there) == (["cafe_model.SemanticModel"], []) and list((folder / "copies").iterdir())
    as_it_was_asked(folder, there, model)
    do(folder, "check", monkeypatch=monkeypatch)
    assert capsys.readouterr().out.count("Match: yes") == 3
    there.orders.clear()
    do(folder, "apply", "--replace", monkeypatch=monkeypatch)  # there is nothing to write over
    assert changed(there) == ([], []) and "next step" not in capsys.readouterr().out
    there.items["cafe_report.Report"]["description"] = "El de siempre"  # with a change in the model and another one here, --replace writes over the two
    in_fabric_now(there, "definition/roles/cocina.tmdl", '"Comida"', '"Bebida"')
    do(folder, "plan", monkeypatch=monkeypatch)
    assert "saves first a copy of how it was. It also writes over the description of cafe_report: say it\n" in capsys.readouterr().out


def test_a_role_that_somebody_took_away_or_made_in_fabric(tmp_path, monkeypatch, capsys):
    folder, there, model = with_rules(tmp_path, monkeypatch)
    item = there.items["cafe_model.SemanticModel"]
    in_fabric_now(there, "definition/roles/d'arte.tmdl", None, "role 'D''arte y más'\n\tmodelPermission: read\n\n\tmember 'somebody@example.com' = auto\n")
    for files in ("sent", "files"):
        del item[files]["definition/roles/barra.tmdl"]
    capsys.readouterr()
    do(folder, "look", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "- the role D'arte y más: somebody made it in Fabric, and not this guide\n" in said and "WARNING: Barra: this guide put it, and it is not in the model any more" in said and "the role Barra" not in said and "example.com" not in said
    refused(folder, "check", monkeypatch=monkeypatch, says="nobody knows yet if each role sees what it has to. Do not share the report yet. Somebody changed the model in Fabric")
    said = capsys.readouterr().out
    assert "Barra: it could not be asked (" in said and "example.com" not in said and "(an email address) cannot use it" in said and said.count("Match: yes") == 2


def test_a_description_that_somebody_wrote_in_fabric(tmp_path, monkeypatch, capsys):
    folder, there, model = cafe(tmp_path, monkeypatch)
    there.items["cafe_report.Report"]["description"] = "El de siempre"
    write_rules(folder, WANTED)
    capsys.readouterr()
    do(folder, "plan", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "- Ya tienen otra descripción, escrita en Fabric: cafe_report. Esa se queda. Si prefieres la nueva, dilo." in said and "| cafe_report |" not in said
    there.calls.clear()
    do(folder, "apply", monkeypatch=monkeypatch)
    assert "NOTE: not touched, because somebody wrote another description in Fabric: cafe_report." in capsys.readouterr().out
    assert changed(there)[1] == ["cafe_data", "cafe_model"] and there.items["cafe_report.Report"]["description"] == "El de siempre" and "report" not in state_of(folder)["rules"]["describe"]["items"]
    there.orders.clear(), there.calls.clear()
    do(folder, "apply", "--replace", monkeypatch=monkeypatch)
    assert changed(there) == ([], ["cafe_report"])  # the model is as it was left: it is not written again for this
    copy = next((folder / "copies").iterdir())
    assert copy.name.startswith("cafe_report.Report ") and {file.name: file.read_text(encoding="utf-8") for file in copy.iterdir()} == {"description.txt": "El de siempre"}
    assert f"cafe_report had another description in Fabric. A copy of how it was is in {copy}\n" in capsys.readouterr().out
    as_it_was_asked(folder, there, model)
    there.items["cafe_data.Lakehouse"]["description"] = "Otra cosa"  # and one that this guide had written
    write_rules(folder, {**WANTED, "describe": {**DESCRIBED, "items": {"model": "Los totales del café"}}})
    there.calls.clear(), capsys.readouterr()
    do(folder, "plan", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "- Se quedan sin descripción: cafe_report." in said and "| cafe_model | Los totales del café |" in said and "cafe_data" not in said
    do(folder, "apply", monkeypatch=monkeypatch)
    assert {name: item.get("description") for name, item in there.items.items() if item.get("description")} == {"cafe_data.Lakehouse": "Otra cosa", "cafe_model.SemanticModel": "Los totales del café"}
    assert state_of(folder)["rules"]["describe"]["items"] == {"model": "Los totales del café"}
    write_rules(folder, None)
    capsys.readouterr()
    do(folder, "apply", monkeypatch=monkeypatch)
    assert "  cafe_model: without a description\n" in (said := capsys.readouterr().out) and "written in Fabric" not in said and "rules" not in state_of(folder)


def test_a_piece_that_somebody_deleted(tmp_path, monkeypatch, capsys):
    folder, there, model = cafe(tmp_path, monkeypatch)
    write_rules(folder, WANTED)
    del there.items["cafe_data.Lakehouse"]
    capsys.readouterr()
    govern.describe(build.Project(folder))
    said = capsys.readouterr().out
    assert "WARNING: not in Fabric any more, because somebody deleted it: cafe_data." in said and changed(there)[1] == ["cafe_model", "cafe_report"] and set(state_of(folder)["rules"]["describe"]["items"]) == {"model", "report"}
    write_rules(folder, None)
    there.calls.clear()
    govern.describe(build.Project(folder))  # and nobody wants its description any more
    assert "WARNING" not in capsys.readouterr().out and sorted(changed(there)[1]) == ["cafe_model", "cafe_report"] and "rules" not in state_of(folder)


def test_a_model_that_somebody_deleted(tmp_path, monkeypatch, capsys):
    folder, there, model = with_rules(tmp_path, monkeypatch)
    del there.items["cafe_model.SemanticModel"]
    refused(folder, "look", monkeypatch=monkeypatch, says="the model is not in Fabric any more: somebody deleted it. Do the steps model and report of the new-project guide again")
    capsys.readouterr()
    do(folder, "plan", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "NOTE: the model is not in Fabric any more" in said and "already like this" not in said and "| Cocina | Categoría = Comida | ? |" in said
    refused(folder, "check", monkeypatch=monkeypatch, says="the model did not say its numbers.+Nothing was changed. Fabric answered 404")
    do(folder, "apply", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "The report still looks for the old one: do the step report of the new-project guide again" in said and "next step: check" in said and changed(there) == (["cafe_model.SemanticModel"], ["cafe_model"])
    as_it_was_asked(folder, there, model)
    step(folder, "report", monkeypatch=monkeypatch)
    do(folder, "check", monkeypatch=monkeypatch)
    assert capsys.readouterr().out.count("Match: yes") == 3


def test_check_in_the_middle_of_a_change(tmp_path, monkeypatch, capsys):
    """Another total came to the plan. Until its steps are done, the model does not know it, and only Fabric said so, with its own words."""
    folder, there, model = with_rules(tmp_path, monkeypatch)
    another_total(folder)
    there.reply("executeQueries", {"error": {"message": "Failed to resolve name 'Ventas con IVA'."}}, status=400)
    for name in ("gold", "model"):
        refused(folder, "check", monkeypatch=monkeypatch, says=f"^STOPPED: the model did not say its numbers, so there is nothing to compare with. Nothing was changed. This project is in the middle of a change: its step {name} is missing. Finish it, and do this again.$")
        if name == "model":
            there.replies.pop(0)
        step(folder, name, monkeypatch=monkeypatch)
    there.reply("executeQueries", status=403)  # this has nothing to do with the step report, which is still missing
    refused(folder, "check", monkeypatch=monkeypatch, says="the model did not say its numbers, so there is nothing to compare with. Nothing was changed. Fabric answered 403")


@pytest.mark.parametrize("how", ["before", "after", "late"])
def test_a_model_that_somebody_deleted_and_an_apply_that_is_cut(tmp_path, monkeypatch, capsys, how):
    """The most delicate moment: there is no model, and state.json has to say that it is being made."""
    folder, there, model = with_rules(tmp_path, monkeypatch, {"roles": WANTED["roles"], "describe": {"items": {"model": "Los totales"}}})
    del there.items["cafe_model.SemanticModel"]
    for said, where in every_cut(folder, there, how, lambda: do(folder, "apply", monkeypatch=monkeypatch), monkeypatch, capsys):
        assert set(model.roles()) == {"Cocina", "Barra", "Gestoría"} and there.items["cafe_model.SemanticModel"]["description"] == "Los totales" and state_of(folder)["items"]["model"] == there.items["cafe_model.SemanticModel"]["id"], where


def test_without_permission_the_others_are_written(tmp_path, monkeypatch, capsys):
    folder, there, model = cafe(tmp_path, monkeypatch)
    write_rules(folder, WANTED)
    there.reply(there.items["cafe_model.SemanticModel"]["id"], {"errorCode": "InsufficientPrivileges", "message": "somebody@example.com cannot do it"}, method="PATCH", status=403, times=1)
    said = refused(folder, "apply", monkeypatch=monkeypatch, says="could not write the description of cafe_model. Fabric answered 403. Your account does not have permission for this")
    assert "The other ones are written. Do apply again" in said and state_of(folder)["rules"]["describe"]["items"] == {"lakehouse": "Las tablas del café", "report": "El informe"}
    there.orders.clear(), there.calls.clear()
    do(folder, "apply", monkeypatch=monkeypatch)
    assert changed(there) == ([], ["cafe_model"])  # only the one that was missing
    as_it_was_asked(folder, there, model)


def test_too_many_questions(tmp_path, monkeypatch, capsys):
    folder, there, model = cafe(tmp_path, monkeypatch)
    write_rules(folder, WANTED)
    there.reply(there.items["cafe_data.Lakehouse"]["id"], method="PATCH", status=429, headers={"Retry-After": "7"}, times=2)
    do(folder, "apply", monkeypatch=monkeypatch)
    assert capsys.readouterr().out.count("Fabric is getting too many questions. It asks to wait 7 s, and then this goes on") == 2
    as_it_was_asked(folder, there, model)


def test_a_description_that_fabric_does_not_keep(tmp_path, monkeypatch):
    folder, there, model = cafe(tmp_path, monkeypatch)
    write_rules(folder, WANTED)
    there.reply(there.items["cafe_report.Report"]["id"], {"id": "x", "displayName": "cafe_report"}, method="PATCH")
    refused(folder, "apply", monkeypatch=monkeypatch, says="could not write the description of cafe_report. Fabric did not keep it")
    assert "report" not in state_of(folder)["rules"]["describe"]["items"]


# ---------------------------------------------------------------- every kind of project

def of_kind(kind, tmp_path, monkeypatch):
    """A project of each guide, with everything of it in Fabric."""
    if kind.startswith("live"):
        monkeypatch.setattr(test_steps, "FakeFabric", functools.partial(FakeFabric, number=str(uuid.uuid4())))
        folder, there = with_live(tmp_path, monkeypatch, kind.partition(" ")[2], "apply")
        coffee = Coffee(folder, there)
        for name in ("model", "report"):
            step(folder, name, monkeypatch=monkeypatch)
        return with_a_model(folder, there, coffee, monkeypatch)
    if kind == "with new loads":
        return with_a_model(*until_the_second_day(tmp_path, monkeypatch), monkeypatch)
    if kind.startswith("an existing"):
        place = f"De otros.{kind.rpartition(' ')[2].capitalize()}"
        plan, there = example(tmp_path, monkeypatch, to=place), FakeFabric(monkeypatch)
        del plan["incremental"]
        definitions.write(tmp_path / "cafe" / "plan.json", plan)
        there.make(place)
        folder, there.number, there.answer = tmp_path / "cafe", str(uuid.uuid4()), lambda code: [None, None]  # it has no table with that name
        coffee = Coffee(folder, there)
        monkeypatch.setattr(build.shutil, "which", lambda name: name)
        for name in build.STEPS:
            step(folder, name, monkeypatch=monkeypatch)
        return with_a_model(folder, there, coffee, monkeypatch)
    folder, there, model = cafe(tmp_path, monkeypatch, to={"a warehouse": "warehouse", "a database": "sqldatabase"}.get(kind, "lakehouse"))
    if kind == "with care and a schedule":
        care.draft(folder, 7, False)
        facts = {"files": 2, "small": 2, "bytes": 1000, "disk_files": 2, "disk_bytes": 1000, "vorder": 0, "marked": 0, "optimize": None, "vacuum": None}
        there.leaves["care"] = {name: {"before": facts, "after": facts, "rows_before": 4, "rows_after": 4, "did": [], "deleted": 0} for name in build.Project(folder).plan["care"]["tables"]}
        care.apply(folder)
        monkeypatch.setattr(sys, "argv", ["care.py", "schedule", str(folder), "--what", "load", "--every", "day", "--at", "03:30", "--zone", "Romance Standard Time"])
        care.main()
    return folder, there, model


EVERY_KIND = ["the first guide", "with new loads", "with care and a schedule", "a warehouse", "a database", "an existing warehouse", "an existing lakehouse", "live files", "live eventstream", "live eventhouse"]


@pytest.mark.parametrize("kind", EVERY_KIND)
def test_only_the_pieces_of_the_project_and_all_of_them(tmp_path, monkeypatch, capsys, kind):
    folder, there, model = of_kind(kind, tmp_path, monkeypatch)
    there.make("De otra persona.Notebook")  # in the same workspace
    ours = {name for name, item in there.items.items() if item["id"] in state_of(folder)["items"].values()}
    there.calls.clear(), there.orders.clear(), capsys.readouterr()
    do(folder, "draft", "--describe", monkeypatch=monkeypatch)
    assert ("the load has a schedule" in capsys.readouterr().out) == (kind == "with care and a schedule")
    do(folder, "draft", "--role", *ROLES["es"], monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    shown_there = set(re.findall(r"^\| ([^|]+?) \| [^|]+ \|$", said.partition("| Pieza | Descripción |")[2], re.M)) - {"---"}
    assert sorted(f"{name} ({kind})" if kind in ("Eventhouse", "KQLDatabase") else name for name, _, kind in (name.rpartition(".") for name in ours)) == sorted(name for name in shown_there if ", " not in name)
    do(folder, "apply", monkeypatch=monkeypatch)
    uploaded, described = changed(there)
    assert uploaded == ["cafe_model.SemanticModel"] and sorted(described) == sorted(name.rpartition(".")[0] for name in ours)
    assert {name for name, item in there.items.items() if item.get("description")} == ours and all(0 < len(there.items[name]["description"]) <= 256 for name in ours)
    capsys.readouterr()
    do(folder, "check", monkeypatch=monkeypatch)
    assert capsys.readouterr().out.count("Match: yes") == 3
    do(folder, "share", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    place = state_of(folder)["destination"]
    if place["type"] != "Lakehouse":
        assert "no es un lakehouse, y ahí no hay roles de OneLake" in said and f"está en {place['name']}, " in said and place["id"] in said and "Contributor" in said and "Manage OneLake security" not in said
    else:
        assert f"en el lakehouse, {place['name']}: https://app.fabric.microsoft.com/groups/{there.number}/lakehouses/{place['id']}\n" in said and "Contributor" not in said and "solo la tabla gold.ventas_resumen." in said


def test_every_piece_has_its_first_words(tmp_path, monkeypatch):
    for lang in ("es", "en"):
        folder, there, model = cafe(tmp_path / lang, monkeypatch, lang=lang)
        project = build.Project(folder)
        project.plan["project"] = "Un nombre muy largo " * 5
        project.state["items"] = dict.fromkeys(build.KINDS, "x")
        found = govern.first_words(project)["items"]
        assert set(found) == set(build.KINDS) and all(20 < len(text) <= 256 and "{" not in text for text in found.values())
    assert set(govern.WORDS["es"]) == set(govern.WORDS["en"]) and set(govern.SHARE["es"]) == set(govern.SHARE["en"])


HEADERS = ('Tienda "norte"', "Año 'nuevo' [día] º", "D'arte")


@pytest.mark.parametrize("header", HEADERS)
def test_names_with_quotes_accents_and_spaces(tmp_path, monkeypatch, capsys, header):
    """The name of a column is the one of the file of the person, and so are its values, with whatever they have."""
    file = tmp_path / "ventas.csv"
    quoted = header.replace('"', '""')
    file.write_text(f'id;fecha;"{quoted}";importe\n1;01/02/2026;Pan de "ayer";5\n2;02/02/2026;Café d\'hiver;7\n3;03/02/2026;Pan de "ayer";1,5\n'.replace('Pan de "ayer"', '"Pan de ""ayer"""'), encoding="utf-8")
    plan, there = draft(tmp_path, monkeypatch, [str(file)], "--lang", "es", "--total", "Lo d'arte=importe"), FakeFabric(monkeypatch)
    folder, there.number = tmp_path / "p", str(uuid.uuid4())
    coffee = Coffee(folder, there)
    monkeypatch.setattr(build.shutil, "which", lambda name: name)
    for name in build.STEPS:
        step(folder, name, monkeypatch=monkeypatch)
    folder, there, model = with_a_model(folder, there, coffee, monkeypatch)
    label = next(definitions.label(plan, column) for column in plan["gold"]["by"] if column != "fecha")
    capsys.readouterr()
    do(folder, "look", monkeypatch=monkeypatch)
    assert f"- by {label}: Café d'hiver, Pan de \"ayer\"\n" in capsys.readouterr().out
    do(folder, "draft", "--role", f"L'équipe del pan: {label.upper()} = Pan de \"ayer\"", f"Los del café: {label} = Café d'hiver / Té", "Dirección: todo", "--hide", "los del cafe: lo d'arte", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "FIX" not in said and f"- Ninguna fila tiene {label} = Té. ¿Está escrito como en los datos?\n" in said and "| L'équipe del pan |" in said and "| 6,5 |" in said and "| oculto |" in said and "| 13,5 |" in said
    do(folder, "apply", monkeypatch=monkeypatch)
    assert set(model.roles()) == {"L'équipe del pan", "Los del café", "Dirección"} and "The model has its roles: L'équipe del pan, Los del café, Dirección" in capsys.readouterr().out
    do(folder, "check", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert said.count("Match: yes") == 3 and "Lo d'arte hidden, as it has to be" in said and "L'équipe del pan and Los del café add up to the total" in said
    piece = there.items["p_model.SemanticModel"]
    piece["files"] = dict(piece["sent"])  # this Fabric forgets the quotes, and the real one writes them when a name needs them
    do(folder, "look", monkeypatch=monkeypatch)
    assert f"- the role L'équipe del pan: {label} = Pan de \"ayer\"\n" in capsys.readouterr().out


# ---------------------------------------------------------------- what somebody writes

STRANGE = [
    ("Cocina", "rules has to be"), (7, "rules has to be"), ({"roles": 7}, "rules has to be"), ({"roles": ["Cocina"]}, "Each role needs a name"), ({"roles": [{"column": "categoria", "values": ["Comida"]}]}, "Each role needs a name"),
    ({"roles": [{"name": 7}]}, "Each role needs a name"), ({"roles": [{"name": "Cocina", "column": "categoria", "values": "Comida"}]}, "in a list"), ({"roles": [{"name": "Cocina", "column": "categoría", "values": ["Comida"]}]}, "which is not a column of gold"),
    ({"roles": [{"name": "Cocina", "column": "categoria", "values": ["Comida"], "hide": ["Beneficio"]}]}, "hides 'Beneficio'"), ({"describe": ["a"]}, "rules has to be"), ({"describe": {"items": {"lakehouse": ["a"]}}}, "has to be a text"),
    ({"describe": {"items": {"lakehouse": "a" * 257}}}, "257 letters"), ({"describe": {"items": {"dataflow": "a"}}}, "rules.describe.items has 'dataflow', and this project has no such piece in Fabric"), ({}, "plan.json has no rules"), (None, "plan.json has no rules")]


def test_a_plan_with_something_strange(tmp_path, monkeypatch, capsys):
    """Whatever somebody writes by hand: it says what is wrong, and nothing is changed."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    for rules, says in STRANGE:
        strange(folder, there, rules, says, monkeypatch, capsys)


def strange(folder, there, rules, says, monkeypatch, capsys):
    """All the commands with a plan like this one."""
    write_rules(folder, rules)
    before = everything(folder)
    there.calls.clear(), capsys.readouterr()
    with pytest.raises(SystemExit) as ended:
        monkeypatch.setattr(sys, "argv", ["rules.py", "plan", str(folder)])
        govern.main()
    assert ended.value.code == 1 and re.search(f"FIX: .*{re.escape(says)}", capsys.readouterr().out), rules
    refused(folder, "apply", monkeypatch=monkeypatch, says=f"(?s)the plan is not ready.\nFIX: .*{re.escape(says)}")
    do(folder, "look", monkeypatch=monkeypatch)
    refused(folder, "check", monkeypatch=monkeypatch, says="the model has no roles")
    refused(folder, "draft", "--hide", "Nadie: Ventas", monkeypatch=monkeypatch, says="does not say what to hide, and from which role")
    with contextlib.suppress(SystemExit):  # it can have the steps, or say that the roles of the plan are not in the model yet
        do(folder, "share", monkeypatch=monkeypatch)
    assert everything(folder) == before and changed(there) == ([], []), rules
    do(folder, "draft", "--describe", monkeypatch=monkeypatch)  # what was well written stays
    assert set(json.loads((folder / "plan.json").read_text(encoding="utf-8"))["rules"]["describe"]) == {"items", "table", "columns", "measures"}
    write_rules(folder, rules)
    do(folder, "draft", "--role", *ROLES["es"], monkeypatch=monkeypatch)  # and it can be written again on top of that
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    assert [role["name"] for role in plan["rules"]["roles"]] == ["Cocina", "Barra", "Gestoría"]


NOT_UNDERSTOOD = [
    ([], "draft needs to know what to write"), (["--role", "Cocina"], "'Cocina' does not say what a role sees"), (["--role", "Cocina: Comida"], "'Cocina: Comida' does not say what a role sees"), (["--role", ": Categoría = Comida"], "does not say what a role sees"),
    (["--role", "Cocina: Categoría ="], "does not say what a role sees"), (["--role", "Cocina: = Comida"], "does not say what a role sees"), (["--hide", "Barra: Ventas"], "does not say what to hide, and from which role.+ The roles: none yet"),
    (["--role", "Cocina: todo", "--hide", "Barra: Ventas"], "The roles: Cocina\\."), (["--role", "Cocina: todo", "--hide", "Cocina"], "does not say what to hide")]


def test_what_draft_does_not_understand(tmp_path, monkeypatch):
    folder, there, model = cafe(tmp_path, monkeypatch)
    before = everything(folder)
    for words, says in NOT_UNDERSTOOD:
        refused(folder, "draft", *words, monkeypatch=monkeypatch, says=says + ".*Nothing was changed")
        assert everything(folder) == before, words


def test_how_a_role_can_be_written(tmp_path, monkeypatch, capsys):
    folder, there, model = cafe(tmp_path, monkeypatch)

    def roles():
        return json.loads((folder / "plan.json").read_text(encoding="utf-8"))["rules"]["roles"]
    do(folder, "draft", "--role", "Barra:CATEGORIA=bebida", "Dos productos: producto = Té / Café", "Mes: mes = 2026-11", "Día: Fecha = 2026-11-30", "Jefa: Everything", "--hide", "BARRA: lineas de venta / Producto", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert roles() == [{"name": "Barra", "column": "categoria", "values": ["bebida"], "hide": ["Líneas de venta", "producto"]}, {"name": "Dos productos", "column": "producto", "values": ["Té", "Café"], "hide": []},
                       {"name": "Mes", "column": "mes", "values": ["2026-11"], "hide": []}, {"name": "Día", "column": "fecha", "values": ["2026-11-30"], "hide": []}, {"name": "Jefa", "column": None, "values": [], "hide": []}]
    coffee = model.coffee
    assert f"| Barra | Categoría = bebida, sin Líneas de venta y Producto | {shown(coffee.total('Ventas', categoria=['Bebida']), 'es')} |" in said  # the capitals of a value do not matter
    assert f"| Dos productos | Producto = Té / Café | {shown(coffee.total('Ventas', producto=['Té', 'Café']), 'es')} |" in said and "- Hay filas que están en más de un rol. Si es lo que quieres, está bien." in said and "Ventas por producto" in said
    do(folder, "draft", "--role", "Barra: Categoría = Bebida", "Jefa: todo", monkeypatch=monkeypatch)  # the same role again: what it does not see is not opened without saying it
    said = capsys.readouterr().out
    rest = coffee.total("Ventas") - coffee.total("Ventas", categoria=["Bebida"])
    assert roles()[0]["hide"] == ["Líneas de venta", "producto"] and re.search(rf"- Se queda algo fuera: ningún rol con filtro ve {re.escape(shown(rest, 'es'))} de Ventas, en \d+ filas de la tabla\.", said)
    do(folder, "draft", "--hide", "Barra: none", monkeypatch=monkeypatch)
    assert roles()[0]["hide"] == [] and len(roles()) == 2
    do(folder, "draft", "--no-roles", monkeypatch=monkeypatch)
    assert "There are no roles and no descriptions now, in the plan or in Fabric." in capsys.readouterr().out and "rules" not in json.loads((folder / "plan.json").read_text(encoding="utf-8"))


def test_a_first_description_does_not_write_over_the_ones_of_the_person(tmp_path, monkeypatch):
    folder, there, model = cafe(tmp_path, monkeypatch)
    write_rules(folder, WANTED)
    do(folder, "draft", "--describe", monkeypatch=monkeypatch)
    rules = json.loads((folder / "plan.json").read_text(encoding="utf-8"))["rules"]
    assert rules["roles"] == WANTED["roles"] and rules["describe"]["table"] == DESCRIBED["table"] and rules["describe"]["measures"]["Ventas"] == "Lo vendido" and rules["describe"]["measures"]["Unidades"] == "La suma de unidades, de ventas."
    assert {kind: rules["describe"]["items"][kind] for kind in DESCRIBED["items"]} == DESCRIBED["items"] and set(rules["describe"]["items"]) == set(state_of(folder)["items"])


# ---------------------------------------------------------------- what it looks at

def looked(folder, monkeypatch, capsys):
    capsys.readouterr()
    do(folder, "look", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert not re.search("Somebody|Another Person|One More|Kitchen Team|An App|@", said)
    return said


def test_who_is_in_the_workspace_is_only_counted(tmp_path, monkeypatch, capsys):
    folder, there, model = cafe(tmp_path, monkeypatch)
    there.reply("/roleAssignments", {"value": PRIVATE}, method="GET")
    said = looked(folder, monkeypatch, capsys)
    assert "- Admin: 1 person\n- Contributor: 1 app\n- Viewer: 2 people, 1 group\nWARNING: a Viewer can read every table through SQL" in said and "nobody else" not in said
    there.reply("/roleAssignments", {"value": PRIVATE[-1:]}, method="GET")
    said = looked(folder, monkeypatch, capsys)
    assert "- Contributor: 1 app\n" in said and "WARNING" not in said and "nobody else" not in said
    there.reply("/roleAssignments", method="GET", status=403)
    assert "WHO IS IN THE WORKSPACE\nnot known: only a Member or an Admin of the workspace can see it\n" in looked(folder, monkeypatch, capsys)


SHARED = {"connectivityType": "ShareableCloud", "id": "c1", "displayName": "somebody@example.com", "connectionDetails": {"type": "AzureDataLakeStorage", "path": "https://somewhere"}}


CONNECTIONS = [
    ([{"connectivityType": "Automatic"}], None, "with the account of whoever looks"),
    ([SHARED], {"credentialType": "OAuth2", "singleSignOnType": "MicrosoftEntraID"}, "with the account of whoever looks"),
    ([SHARED], {"credentialType": "WorkspaceIdentity", "singleSignOnType": "None"}, "with the identity of the workspace, whoever looks"),
    ([SHARED], {"credentialType": "OAuth2", "singleSignOnType": "None"}, "with one fixed account, whoever looks"),
    ([SHARED], 403, "Fabric does not say it"), ([{"connectivityType": "None"}], None, "Fabric does not say it"), ([], None, "Fabric does not say it"), (403, None, "Fabric does not say it"), ([{"connectivityType": "Automatic"}, SHARED], 403, "Fabric does not say it")]


def test_whose_account_reads_the_data(tmp_path, monkeypatch, capsys):
    folder, there, model = cafe(tmp_path, monkeypatch)
    for there_are, details, says in CONNECTIONS:
        there.reply("/connections", *([None] if there_are == 403 else [{"value": there_are}]), method="GET", status=there_are if there_are == 403 else 200)
        there.reply("connections/c1", None if details == 403 else {"id": "c1", "credentialDetails": details}, method="GET", status=403 if details == 403 else 200)
        said = looked(folder, monkeypatch, capsys)
        assert f"how the model reads the data: {says}" in said and ("WARNING: whoever has the report sees every row" in said) == ("only the roles keep people apart" in said), (there_are, details)


def test_the_values_that_are_not_shown(tmp_path, monkeypatch, capsys):
    """A column whose name says that it is of people, and one with too many values."""
    file = tmp_path / "ventas.csv"
    file.write_text("id;fecha;Vendedor;Calle;importe\n" + "".join(f"{number};{1 + number % 28:02}/02/2026;Persona {number % 3};Calle {number % 14};5\n" for number in range(40)), encoding="utf-8")
    plan, there = draft(tmp_path, monkeypatch, [str(file)], "--lang", "es", "--total", "Total=importe", "--by", "fecha", "vendedor", "calle"), FakeFabric(monkeypatch)
    folder, there.number = tmp_path / "p", str(uuid.uuid4())
    coffee = Coffee(folder, there)
    monkeypatch.setattr(build.shutil, "which", lambda name: name)
    for name in build.STEPS:
        step(folder, name, monkeypatch=monkeypatch)
    folder, there, model = with_a_model(folder, there, coffee, monkeypatch)
    said = looked(folder, monkeypatch, capsys)
    assert "- by Vendedor: its values are not shown, because by its name it looks personal\n- by Calle: it has more than 12 values\n" in said and "Persona 1" not in said
    assert "COLUMNS THAT LOOK PERSONAL, only by their names: ventas.vendedor. In gold, and so in the report: vendedor" in said
    there.reply("/executeQueries", {"results": [{"tables": [{"rows": [{"[x]": "Una calle"}, {"[x]": "somebody@example.com"}]}]}]})
    assert "- by Calle: its values are not shown, because there are email addresses in them\n" in looked(folder, monkeypatch, capsys)
    there.reply("/executeQueries", {"errorCode": "x", "message": "it is asleep"}, status=400)
    assert "- by Calle: its values are not known now. Fabric answered 400." in looked(folder, monkeypatch, capsys)


COFFEE = {"Ventas": "18.751,9", "Unidades": "8.806", "Líneas de venta": "364"}  # what the files of the first day add up to
AS_GOLD = [SAYS.format(name, value, value, "yes") for name, value in COFFEE.items()]


def totals_of_look(folder, monkeypatch, capsys):
    """The lines of look that say if the report is as gold. To know it, nothing is written on this computer: state.json neither."""
    before = everything(folder)
    said = looked(folder, monkeypatch, capsys)
    assert everything(folder) == before
    return said.partition(f"\n{ADDS_UP}, read in Fabric now\n")[2].partition("\n\nWITHOUT A DESCRIPTION: ")[0].splitlines()


def gold_adds_up_to(there, **totals):
    """The last load left other numbers in Fabric. A total that is None is not in them."""
    facts = json.loads(there.checks["gold.json"])
    facts["totals_in_gold"] = {name: value for name, value in (facts["totals_in_gold"] | totals).items() if value is not None}
    there.checks["gold.json"] = json.dumps(facts)


@pytest.mark.parametrize("kind", EVERY_KIND)
def test_the_report_says_the_same_as_gold(tmp_path, monkeypatch, capsys, kind):
    """The numbers of gold are in the lakehouse of the project wherever its table is, and they are the ones of the files of the coffee."""
    folder, there, model = of_kind(kind, tmp_path, monkeypatch)
    values = {name: shown(model.coffee.total(name), "es") for name in COFFEE}
    assert totals_of_look(folder, monkeypatch, capsys) == [SAYS.format(name, value, value, "yes") for name, value in values.items()] and (values == COFFEE) == (kind != "with new loads")


def test_a_report_that_is_behind_gold(tmp_path, monkeypatch, capsys):
    """A load is running, or nobody has refreshed the model. It says it once, with what to do."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    gold_adds_up_to(there, total_ventas=20000.5, total_unidades=9000)
    assert totals_of_look(folder, monkeypatch, capsys) == [
        SAYS.format("Ventas", "20.000,5", "18.751,9", "NO"), SAYS.format("Unidades", "9.000", "8.806", "NO"), AS_GOLD[2],
        "WARNING: the report does not say the same as gold. If a load is running, wait for it to end, some minutes. If not, refresh the model, cafe_model, in its three dots: Refresh now. Then do look again. "
        f"It is here: https://app.fabric.microsoft.com/groups/{there.number}/list"]


def test_a_model_that_does_not_say_its_totals(tmp_path, monkeypatch, capsys):
    """What gold adds up to is still said and, once, why the rest is not known."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    there.reply("/executeQueries", {"errorCode": "x", "message": "somebody@example.com is asleep"}, status=400)
    *said, reason = totals_of_look(folder, monkeypatch, capsys)
    assert said == [SAYS.format(name, value, "not known", "not known") for name, value in COFFEE.items()]
    assert reason.startswith("NOTE: the model did not answer now, and that is why its numbers are missing. Fabric answered 400. ") and "is asleep" in reason


@pytest.mark.parametrize("left", [None, '{"rows_saved": 4, "totals_in_go'], ids=["nothing", "half of it"])
def test_a_load_that_has_not_left_the_numbers_of_gold(tmp_path, monkeypatch, capsys, left):
    """Each load takes away the ones of the last one when it begins, and its notebook writes them at the end."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    del there.checks["gold.json"]
    if left:
        there.checks["gold.json"] = left
    *said, reason = totals_of_look(folder, monkeypatch, capsys)
    assert said == [SAYS.format(name, "not known", value, "not known") for name, value in COFFEE.items()]
    assert reason.startswith("NOTE: the last load has not left the numbers of gold. If it is running, wait for it to end, some minutes, and do look again. If not, ") and "/fabric-starter:table-care" in reason


def test_a_total_that_gold_or_the_model_do_not_have_yet(tmp_path, monkeypatch, capsys):
    """The person added one to the plan. The others are still compared, and it says which step goes now."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    there.model = model.coffee.answers  # with the totals that the model has: the plan has one more
    another_total(folder)
    tax, goes = functools.partial(SAYS.format, "Ventas con IVA"), "What goes now is the step {}, of the new-project guide (/fabric-starter:new-project)"
    assert totals_of_look(folder, monkeypatch, capsys) == [*AS_GOLD, tax("not known", "not known", "not known"), "NOTE: gold is not as plan.json says: it does not have Ventas con IVA. " + goes.format("gold")]
    before = state_of(folder)
    step(folder, "gold", monkeypatch=monkeypatch)
    assert totals_of_look(folder, monkeypatch, capsys) == [  # with one that it does not know in the question, the model answers none
        *(SAYS.format(name, value, "not known", "not known") for name, value in COFFEE.items()), tax("20.627,09", "not known", "not known"),
        "NOTE: the model did not answer now, and that is why its numbers are missing. This project is in the middle of a change. " + goes.format("model")]
    now = state_of(folder)
    definitions.write(folder / "state.json", now | {"totals": before["totals"]})  # the step was cut when its notebook had ended, and this computer has not seen its numbers
    assert totals_of_look(folder, monkeypatch, capsys) == [*AS_GOLD, tax("20.627,09", "not known", "not known"), "NOTE: the model is not as plan.json says: it does not have Ventas con IVA. " + goes.format("gold")]
    definitions.write(folder / "state.json", now)
    step(folder, "model", monkeypatch=monkeypatch)
    assert totals_of_look(folder, monkeypatch, capsys) == [*AS_GOLD, tax("20.627,09", "20.627,09", "yes")]


def test_what_the_report_of_production_adds_up_to(tmp_path, monkeypatch, capsys):
    """Its own gold and its own model, with the same words. But what is missing there only comes with deploy."""
    folder, there, model = with_rules(tmp_path, monkeypatch)
    other, copy = there.also("p"), tmp_path / "cafe - p"
    definitions.write(copy / "plan.json", build.Project(folder).plan | {"workspace": "p", "copy_of": "../cafe"})
    Model(Coffee(copy, other), monkeypatch)
    deploy(folder, copy, more=govern.describe)
    there.reply("/roleAssignments", {"value": PRIVATE[:1]}, method="GET")
    gold_adds_up_to(there, total_ventas=1)  # the one of Tests is another one
    assert totals_of_look(copy, monkeypatch, capsys) == AS_GOLD
    gold_adds_up_to(other, total_ventas=1, total_unidades=None)
    *said, warning, reason = totals_of_look(copy, monkeypatch, capsys)
    assert said == [SAYS.format("Ventas", "1", "18.751,9", "NO"), SAYS.format("Unidades", "not known", "8.806", "not known"), AS_GOLD[2]]
    assert "refresh the model, cafe_model, in its three dots: Refresh now. " in warning and warning.endswith(f"/groups/{other.number}/list")
    assert reason == "NOTE: gold is not as plan.json says: it does not have Unidades. What goes now is deploy, with the to-production guide (/fabric-starter:to-production)"


PEOPLE = """email e_mail correo_cliente telefono telefonos nombre apellidos first_name customer_id vendedor vendedores fecha_nacimiento dni birthdate employee nombre_responsable teacher username firstname email_address clientes
            salesman buyer repartidor operaria asesores propietario titular gerente directora coordinador cocineros created_by atendido_por vendida_por
            persona camarero camareras barista waiters waitresses cashier vendedora empleadas doctores jefe_de_zona staff products.manager_name
            courses.teacher_name courses.course_teacher_name tiendas.nombre_encargado productos.nombre_proveedor stores.department_head_name customers.name clientes.nombre course_teachers.name customer_products.name datos.nombre"""
THINGS = """producto categoria fecha mes id_venta unidades precio tienda nombramiento mailing product category status region zona_comercial medio_de_pago caja mesa turno nombre_producto nombre_de_la_tienda store_name city_name company_name
            asesoria titulo vendidos directo operacion precio_por_unidad products.name productos.nombre dim_product.name tiendas.nombre categories.name companies.name"""


@pytest.mark.parametrize("name, personal", [(name, True) for name in PEOPLE.split()] + [(name, False) for name in THINGS.split()])
def test_a_name_that_looks_personal(name, personal):
    """The name of a product is not the one of a person. In doubt, it is of a person, and its values are not shown."""
    table, _, column = name.rpartition(".")
    assert govern.personal(table or "ventas", column) == personal


# ---------------------------------------------------------------- each role, asked

def test_a_check_that_nobody_could_do(tmp_path, monkeypatch, capsys):
    folder, there, model = with_rules(tmp_path, monkeypatch)
    model.refused, pieces = lambda role, query: "XMLA endpoint is disabled for somebody@example.com", set(there.items)
    capsys.readouterr()
    said = refused(folder, "check", monkeypatch=monkeypatch, says="nobody has checked the filter yet. RuntimeError: XMLA endpoint is disabled for \\(an email address\\)")
    assert "Test as role. It is here: https://app.fabric.microsoft.com/groups/" in said and set(there.items) == pieces and "Match: yes" not in capsys.readouterr().out


@pytest.mark.parametrize("change, says", [
    (lambda answers: [answers[0], answers[1][:-1], *answers[2:]], "Barra: .+ Match: NO, something is wrong"),  # fewer numbers than it was asked for
    (lambda answers: [*answers[:2], [5.0], *answers[3:]], "Barra: .+ Ventas has to be hidden, and it is not. Match: NO, something is wrong"),
    (lambda answers: [[answers[0][0] + 1, *answers[0][1:]], *answers[1:]], "Cocina: .+ Match: NO, something is wrong")])  # the same totals, with another row
def test_a_role_that_does_not_see_what_it_has_to(tmp_path, monkeypatch, capsys, change, says):
    folder, there, model = with_rules(tmp_path, monkeypatch)
    there.answer = lambda code: change(model.as_role(code))
    capsys.readouterr()
    refused(folder, "check", monkeypatch=monkeypatch, says="some role does not see what it has to. Do not share the report yet. Do check again, in case the data was loading at the same time")
    said = capsys.readouterr().out
    assert re.search(says, said) and said.count("Match: yes") == 2 and "next step" not in said and "add up to the total" not in said


def test_a_role_that_could_not_be_asked(tmp_path, monkeypatch, capsys):
    """The other ones could: it is not that nobody can ask, and it is not that the role is wrong either."""
    folder, there, model = with_rules(tmp_path, monkeypatch)
    model.refused = lambda role, query: "too long" if role == "Cocina" else None
    capsys.readouterr()
    said = refused(folder, "check", monkeypatch=monkeypatch, says="nobody knows yet if each role sees what it has to. Do not share the report yet. Do check again")
    assert "Test as role. It is here: https://app.fabric.microsoft.com/groups/" in said
    said = capsys.readouterr().out
    assert "Cocina: it could not be asked (RuntimeError: too long). Match: not known\n" in said and said.count("Match: yes") == 2 and "next step" not in said and "add up to the total" not in said


OTHER_ERRORS = ("XML for Analysis: the request of somebody@example.com timed out before it was completed", "You do not have permission to do this", "It took too long: EVALUATE ROW(\"hidden\", [Ventas] + 0)",
                "Calculation error in measure 'ventas_resumen'[Ventas]: The operation has timed out", "The operation was cancelled.\r\n\r\nTechnical Details:\r\nVentas\r\nDate (UTC): 12/28/2026 9:00:00 AM")


def test_an_error_of_another_thing_is_not_something_hidden(tmp_path, monkeypatch, capsys):
    """Without time or without a permission there is an error too. Then nobody knows if the role sees it, and that is what it says."""
    folder, there, model = with_rules(tmp_path, monkeypatch)
    for error in OTHER_ERRORS:
        model.refused = lambda role, query: error if role == "Barra" and '"hidden"' in query else None
        capsys.readouterr()
        refused(folder, "check", monkeypatch=monkeypatch, says="nobody knows yet if each role sees what it has to. Do not share the report yet. Do check again")
        said = capsys.readouterr().out
        assert re.search(r"^Barra: Unidades [\d.]+, Líneas de venta \d+, it is not known if Ventas is hidden \(RuntimeError: .+\)\. Match: not known$", said, re.M), said
        assert said.count("Match: yes") == 2 and "example.com" not in said and "add up to the total" not in said and "next step" not in said


def test_a_name_that_the_model_does_not_know_is_not_something_hidden(tmp_path, monkeypatch, capsys):
    """Somebody gave the column another name in Fabric: the question about it fails for everybody, so it says nothing of the role."""
    folder, there, model = with_rules(tmp_path, monkeypatch, {"roles": [WANTED["roles"][0] | {"hide": ["producto"]}, *WANTED["roles"][1:]]})
    model.refused = lambda role, query: "Column 'Producto' in table 'ventas_resumen' cannot be found or may not be used in this expression." if "Producto" in query else None
    capsys.readouterr()
    refused(folder, "check", monkeypatch=monkeypatch, says="nobody knows yet if each role sees what it has to")
    said = capsys.readouterr().out
    assert re.search(r"^Cocina: Ventas .+, it is not known if Producto is hidden \(.+\)\. Match: not known$", said, re.M) and "Ventas hidden, as it has to be. Match: yes" in said, said


@pytest.mark.parametrize("says, hidden", [
    ("Query (1, 24) The value for 'Ventas' cannot be determined. Either the column doesn't exist, or there is no current row for this column.", True),
    ("Column 'ventas' in table 'ventas_resumen' cannot be found or may not be used in this expression.", True), ("Failed to resolve name 'VENTAS'. It is not a valid table, variable, or function name.", True),
    ("No se puede determinar el valor de 'Ventas'. La columna no existe, o no hay una fila actual para ella.", True), ("Calculation error in measure 'ventas_resumen'[Ventas]: it is not there", True), ("Can't find table", True),
    ("Calculation error in measure 'ventas_resumen'[Ventas]: The operation has timed out.", False), ("Error in 'Ventas': it was canceled because there wasn't enough memory to finish running it", False),
    ("You do not have permission to read 'Ventas'", False), ("No tienes permiso para leer 'Ventas'", False), ("The Ventas server is busy", False), ("It took too long: EVALUATE ROW(\"hidden\", [Ventas] + 0)", False), ("", False)])
def test_what_a_model_says_of_something_hidden(says, hidden):
    """The texts of the documentation, and the same thing in another language: they name what is not there."""
    names, query = {"Ventas", "ventas"}, 'EVALUATE ROW("hidden", [Ventas] + 0)'
    assert govern.is_hidden(names, query, f"RuntimeError: {says}", [5.0]) == (True if hidden else f"RuntimeError: {says}")
    assert govern.is_hidden(names, query, f"RuntimeError: {says}", "it is not there for anybody") == "it is not there for anybody" and govern.is_hidden(names, query, [0.0], [5.0]) is False


def test_a_value_that_is_not_there_yet(tmp_path, monkeypatch, capsys):
    """Tomorrow it can come: it is said, and it is not a failure. What the model answers of no rows is empty, and that is a zero."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    do(folder, "draft", "--role", "Postres: Categoría = Postre", "Todo: all", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "- Ninguna fila tiene Categoría = Postre. ¿Está escrito como en los datos?" in said and "| Postres | Categoría = Postre | 0 |" in said and "FIX" not in said
    do(folder, "apply", monkeypatch=monkeypatch)
    do(folder, "check", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "Postres: Ventas 0, Unidades 0, Líneas de venta 0. Match: yes" in said


def test_a_plan_that_changed_after_the_roles_were_put(tmp_path, monkeypatch, capsys):
    """The report is going to have other columns or other totals, and the model is still the one of before: check says it, instead of failing."""
    folder, there, model = with_rules(tmp_path, monkeypatch)
    plan = model.coffee.written("plan")
    for gold, says in (({"by": ["fecha", "producto"]}, "The role 'Cocina' looks at 'categoria', which is not a column of gold"),
                       ({"measures": [one | {"name": one["name"].replace("Ventas", "Importe")} for one in plan["gold"]["measures"]]}, "The role 'Barra' hides 'Ventas', which is not a total or a column of gold")):
        definitions.write(folder / "plan.json", {**plan, "gold": plan["gold"] | gold})
        before = everything(folder)
        capsys.readouterr()
        said = refused(folder, "check", monkeypatch=monkeypatch, says=f"plan.json has changed since these roles were put in the model, so there is nothing to compare with. {says}")
        assert "Nothing was changed" in said and everything(folder) == before and "Match" not in capsys.readouterr().out


def test_another_apply_is_another_question(tmp_path, monkeypatch, capsys):
    """A check that ended before its notebook, a change of the roles, and the same check: the answer to the first one is about the model of before."""
    folder, there, model = with_rules(tmp_path, monkeypatch)
    there.story = ["InProgress"]
    monkeypatch.setattr(fabric, "time_left", lambda: 0)
    with pytest.raises(SystemExit) as ended:
        do(folder, "check", monkeypatch=monkeypatch)
    assert ended.value.code == 0 and len(there.asked) == 1 and "NOT FINISHED YET" in capsys.readouterr().out
    monkeypatch.setattr(fabric, "time_left", lambda: 500)
    monkeypatch.setattr(fabric, "alive", lambda process: False)
    there.story = ["Completed"]
    write_rules(folder, {**WANTED, "roles": [WANTED["roles"][0] | {"values": ["Bebida"]}, *WANTED["roles"][1:]]})
    do(folder, "apply", monkeypatch=monkeypatch)
    do(folder, "check", monkeypatch=monkeypatch)
    assert len(there.asked) == 2 and capsys.readouterr().out.count("Match: yes") >= 3
    assert there.asked[0] != there.asked[1]


# ---------------------------------------------------------------- Production

def test_in_production_it_looks_checks_and_says_the_steps(tmp_path, monkeypatch, capsys):
    folder, there, model = with_rules(tmp_path, monkeypatch)
    other, copy = there.also("p"), tmp_path / "cafe - p"
    definitions.write(copy / "plan.json", build.Project(folder).plan | {"workspace": "p", "copy_of": "../cafe"})
    production = Coffee(copy, other)
    in_production = Model(production, monkeypatch)
    deploy(folder, copy, more=govern.describe)
    assert set(in_production.roles()) == {"Cocina", "Barra", "Gestoría"} and state_of(copy)["rules"] == state_of(folder)["rules"]
    assert {name for name, item in other.items.items() if item.get("description")} == {"cafe_data.Lakehouse", "cafe_model.SemanticModel", "cafe_report.Report"}
    before = everything(copy)
    there.calls.clear(), other.orders.clear()
    for command, more in (("draft", ["--no-roles"]), ("draft", ["--describe"]), ("plan", []), ("apply", []), ("apply", ["--replace"])):
        refused(copy, command, *more, monkeypatch=monkeypatch, says="This is the copy in Production. Change it in Tests, and bring it here with deploy")
    with pytest.raises(SystemExit, match="This is the copy in Production"):
        govern.describe(build.Project(copy))
    assert everything(copy) == before and not other.orders and changed(there) == ([], [])
    monkeypatch.setattr(fabric, "OPEN", tmp_path / "open there")
    there.reply("/roleAssignments", {"value": PRIVATE[:1]}, method="GET")
    said = looked(copy, monkeypatch, capsys)
    assert "in the workspace p. Language: es. This is the copy in Production: its roles change in Tests, and come with deploy" in said and "- the role Barra: Categoría = Bebida, without Ventas" in said and other.number in said and "ASK" not in said
    do(copy, "check", monkeypatch=monkeypatch)
    assert capsys.readouterr().out.count("Match: yes") == 3
    do(copy, "share", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "Sale p, con ese mismo número: elígela" in said and other.number in said and there.number not in said
    for files in ("sent", "files"):  # what somebody changes there is only put right by deploy, and that is what it says
        del other.items["cafe_model.SemanticModel"][files]["definition/roles/barra.tmdl"]
    again = "deploy, with the to-production guide (/fabric-starter:to-production), with --replace"
    assert f"Barra: this guide put it, and it is not in the model any more. To put it back: {again}\n" in looked(copy, monkeypatch, capsys)
    refused(copy, "check", monkeypatch=monkeypatch, says=f"ASK if that change can go. Only then: {re.escape(again)}, and check")
    del other.items["cafe_model.SemanticModel"]
    refused(copy, "look", monkeypatch=monkeypatch, says=re.escape("somebody deleted it. Do deploy, of the to-production guide (/fabric-starter:to-production), again. Its roles come back empty"))


def test_the_links_wait_for_what_is_missing(tmp_path, monkeypatch):
    folder, there, model = cafe(tmp_path, monkeypatch)
    write_rules(folder, WANTED)
    refused(folder, "share", monkeypatch=monkeypatch, says="the roles of the plan are not in the model yet. Show them with plan, and put them with apply after their yes. Nothing was changed")
    write_rules(folder, None)
    state = state_of(folder)
    definitions.write(folder / "state.json", state | {"items": {kind: number for kind, number in state["items"].items() if kind != "report"}})
    refused(folder, "share", monkeypatch=monkeypatch, says="this project has no report in Fabric yet")
    definitions.write(folder / "state.json", state | {"done": [name for name in state["done"] if name not in ("model", "report")]})
    for command, *more in (["look"], ["draft", "--describe"], ["plan"], ["apply"], ["check"], ["share"]):
        refused(folder, command, *more, monkeypatch=monkeypatch, says="this project has no semantic model yet, and that is where the roles go")


# ---------------------------------------------------------------- the guide that Claude reads

GUIDE = ROOT / "skills" / "data-rules" / "SKILL.md"


def test_the_guide_says_the_same_of_the_time_as_the_others():
    """The four guides say it with the same words (test_steps.py looks at them), and this one too."""
    def of(guide):
        return next(line for line in guide.read_text(encoding="utf-8").splitlines() if line.startswith("Run it exactly like that"))
    assert of(GUIDE) == of(GUIDE.parents[1] / "table-care" / "SKILL.md")


def test_the_guide_only_says_what_the_script_does(tmp_path, monkeypatch, capsys):
    """Each command and each option that it writes exists, and none is missing."""
    guide = GUIDE.read_text(encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["rules.py", "--help"])
    with pytest.raises(SystemExit):
        govern.main()
    commands = set(re.search(r"\{([a-z,]+)\}", capsys.readouterr().out).group(1).split(","))
    options = {}
    for command in commands:
        monkeypatch.setattr(sys, "argv", ["rules.py", command, "--help"])
        with pytest.raises(SystemExit):
            govern.main()
        options[command] = set(re.findall(r"--[a-z-]+", capsys.readouterr().out)) - {"--help"}
    written = re.findall(r'(?:`|rules\.py )([a-z]+) "<project folder>"([^`\n]*)', guide)
    assert {command for command, _ in written} == commands
    assert all(set(re.findall(r"--[a-z-]+", more)) <= options[command] for command, more in written)
    assert set().union(*options.values()) <= set(re.findall(r"--[a-z-]+", guide)) and f"with the lines of {ADDS_UP}: " in guide
    launcher = GUIDE.parent / "scripts" / "rules.py"
    assert launcher.is_file() and re.findall(r"^name: (.+)$", guide, re.M) == ["data-rules"]
    assert re.search(r"^allowed-tools: (.+)$", guide, re.M).group(1) == ", ".join(f'{tool}(python "${{CLAUDE_SKILL_DIR}}/scripts/rules.py" *)' for tool in ("Bash", "PowerShell"))


@pytest.mark.parametrize("guide, words", [("to-production", ("borra Producción", "delete Production")), ("new-project", ("borra mi proyecto", "delete my project")),
                                          ("data-rules", ("¿cuánto suma mi tabla gold?", "does my report match my gold table"))])
def test_a_guide_opens_with_the_words_that_people_say(guide, words):
    """Claude chooses a guide only by its description, of 1024 letters at most. Without these words it opened none: it offered to delete the whole workspace, and it said what gold adds up to with the files of this computer."""
    about = re.search("^description: (.*)$", (ROOT / "skills" / guide / "SKILL.md").read_text(encoding="utf-8"), re.M).group(1)
    assert all(f'"{one}"' in about for one in words) and len(about) <= 1024


@pytest.mark.parametrize("lang", ["es", "en"])
def test_the_examples_of_the_guide_work(tmp_path, monkeypatch, capsys, lang):
    """What it writes as an example is what the coffee has: whoever copies it gets a plan that is ready."""
    folder, there, model = cafe(tmp_path, monkeypatch, lang="en")
    line = next(line for line in GUIDE.read_text(encoding="utf-8").splitlines() if line.startswith("rules.py draft") and "--role" in line)
    role, hide = (re.findall(r'"([^"]+)"', part) for part in line.partition("--role")[2].split("[--hide"))
    do(folder, "draft", "--role", *role, *(["--hide", *hide] if lang == "es" else []), monkeypatch=monkeypatch)
    assert "The plan is ready." in capsys.readouterr().out and list(build.Project(folder).plan["rules"]["roles"][1]["hide"]) == (["Sales"] if lang == "es" else [])


def test_status_knows_what_the_project_has(tmp_path, monkeypatch, capsys):
    """The usual guide says what can come next: who sees what, and what each thing is, are said as done when Fabric has them, and not before."""
    folder, there, model = cafe(tmp_path, monkeypatch)

    def done():
        capsys.readouterr()
        step(folder, "status", monkeypatch=monkeypatch)
        return re.findall(r"^from here, done: ([^.]+)\.", capsys.readouterr().out, re.M)
    assert done() == []
    for rules, there_are in (({"roles": WANTED["roles"]}, ["Quién ve qué"]), (WANTED, ["Quién ve qué", "Orden y confianza"]), ({"describe": {"items": {"model": "Los totales"}}}, ["Orden y confianza"]), (None, [])):
        write_rules(folder, rules)
        do(folder, "apply", monkeypatch=monkeypatch)
        assert done() == there_are and ("rules" in state_of(folder)) == bool(rules)
