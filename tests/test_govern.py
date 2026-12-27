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
from coffee import Coffee
from conftest import begin
from test_coffee import until_the_second_day
from test_rules import filter_of, table_of
from test_steps import every_cut, every_end, new_project, state_of, step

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
        if dax.endswith(" + 0"):
            return self.value(dax.removesuffix(" + 0"), rows, closed) or 0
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
        parts = re.split(r'(?:^|, )"(\w+)", ', re.fullmatch(r"EVALUATE ROW\((.+)\)", query).group(1))[1:]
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
    """A command of data-rules, as Claude runs it."""
    begin(monkeypatch, fabric.PATIENCE)
    monkeypatch.setattr(sys, "argv", ["rules.py", command, str(folder), *more])
    try:
        govern.main()
    except SystemExit as ended:
        if ended.code or command != "plan":  # plan always ends saying if there is something to correct
            raise


PRIVATE = [{"id": str(uuid.uuid4()), "role": role, "principal": {"id": str(uuid.uuid4()), "type": kind, "displayName": name, "userDetails": {"userPrincipalName": "somebody@company.com"}}}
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
    assert not re.search("Somebody|company.com|@", everything_said) and there.items.keys() == pieces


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
