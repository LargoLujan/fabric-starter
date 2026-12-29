"""The approaches: what the people of an area (marketing, finance, safety at work...) need to know first, with its KPIs and a page that has its own shape.

approaches/ has a file for each one. It says which columns it looks for, which totals and KPIs come out of them, and how its page is arranged. This file finds those columns in a project, says which KPIs
its data can give and what is missing for the others, adds to the plan what the approach needs, and works out every KPI twice: in DAX, for the model, and here, to check the model and to draw
the page before it exists.

A KPI is a formula with totals, such as "lost_time * 1000000 / hours". It can also have:

  last(x)    x on the last day that is seen: the people who work here, the stock. Its days are not added up
  mean(x)    x shared out among the days that have data
  since(x)   how many days have gone by since the last one that had x
  past(x)    x, only of the days that are over: what was for tomorrow is not late yet

And "few": ["last(people)", 5]: where there are fewer than five, it says nothing. A rate of three people is not a rate: it is what happens to somebody.

Two things in those files are only for asking the person: "each", in the approaches that count rows, has the words for what each row is, and the total that counts them; and "part": true, in a KPI,
says that it cannot be more than 100%.

It asks Fabric nothing, and it never prints the content of a row.
"""
import ast
import datetime
import decimal
import functools
import itertools
import json
import pathlib
import re
import unicodedata

import definitions
import sources

AREAS = ("shop", "online", "marketing", "finance", "people", "safety", "students", "operations", "support", "stock")
ALL = {name: json.loads(file.read_text(encoding="utf-8")) for name in AREAS if (file := pathlib.Path(__file__).parent.parent / "approaches" / f"{name}.json").exists()}
SPECIAL = ("last", "mean", "since", "past")
PRIVATE = ("first name", "last name", "surname", "full name", "customer name", "client name", "contact name", "email", "email address", "phone", "phone number", "mobile phone", "address", "birth date", "date of birth", "born on", "birthday",
           "passport", "id card", "national id", "social security number", "ssn", "iban", "bank account", "credit card", "card number", "signature", "photo", "ip address",
           "nombre y apellidos", "nombre completo", "apellido", "apellidos", "nombre del cliente", "nombre cliente", "persona de contacto", "correo", "correo electronico", "telefono", "telefono movil", "direccion", "domicilio", "fecha de nacimiento",
           "nacimiento", "dni", "nie", "nif", "pasaporte", "documento de identidad", "numero de la seguridad social", "cuenta bancaria", "tarjeta de credito", "numero de tarjeta", "firma", "foto", "direccion ip")  # who somebody is, in any approach. Each one adds its own
A_WEEK = 7  # a month, or a year, is only compared with the one before if the data reaches its first week, or its first month when there is only one day in each month: then that day is the whole month
OWN = "own"  # the id of a KPI that the person wrote
WHOLE = "whole"  # what is missing, instead of a column, when the last day does not have all of the list
TIMES = {  # the columns that gold makes from the date, when an approach asks for them: how they are called there and in the model
    "en": {"start": ("month_start", "Month and year"), "weekday": ("weekday", "Day of the week"), "weekday_number": ("weekday_number", "Day of the week (number)"), "season": ("month_name", "Month of the year"), "season_number": ("month_number", "Month of the year (number)"), "hour": ("hour_of_day", "Hour")},
    "es": {"start": ("mes_inicio", "Mes y año"), "weekday": ("dia_semana", "Día de la semana"), "weekday_number": ("dia_semana_numero", "Día de la semana (número)"), "season": ("mes_nombre", "Mes del año"), "season_number": ("mes_numero", "Mes del año (número)"), "hour": ("hora_del_dia", "Hora")},
}
MONTHS = {"en": "JanFebMarAprMayJunJulAugSepOctNovDec", "es": "enefebmarabrmayjunjulagosepoctnovdic"}  # written here, and not asked to FORMAT: some computers put a dot after the month, and others do not
DAYS = {"en": ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"), "es": ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")}
MONTH_END = 3  # how many days can be missing at the end of a month that is over: February has 28, and a shop can close for the weekend. It is counted from the last day of any month that the data has, because in what is written once a month that day can be the first one
SAID = {  # how a formula is read
    "en": {"last": "{0} on the last day", "mean": "{0} ÷ days with data", "since": "days since the last one of {0}", "past": "{0} of the days that are over", "year": "since January 1",
           "up": "▲ {word} than in {year}: {old}", "down": "▼ {word} than in {year}: {old}", "same": "= The same as in {year}: {old}", "up month": "▲ {word}: {before} {old} → {month} {new}", "down month": "▼ {word}: {before} {old} → {month} {new}", "same month": "= The same: {before} {old} → {month} {new}",
           "good": "Better", "bad": "Worse", "more": "More", "less": "Less", "one": "The last one, on {month} {day}, {year}", "until": "Data up to {month} {day}, {year}", "never": "None in this data", "few": "Too little data to give a number",
           "step": "{share} of the step before", "period": ", from {month1} {day1}, {year1} to {month2} {day2}, {year2}"},
    "es": {"last": "{0} del último día", "mean": "{0} ÷ días con datos", "since": "días desde el último de {0}", "past": "{0} de los días que ya han pasado", "year": "desde el 1 de enero",
           "up": "▲ {word} que en {year}: {old}", "down": "▼ {word} que en {year}: {old}", "same": "= Igual que en {year}: {old}", "up month": "▲ {word}: {before} {old} → {month} {new}", "down month": "▼ {word}: {before} {old} → {month} {new}", "same month": "= Igual: {before} {old} → {month} {new}",
           "good": "Mejor", "bad": "Peor", "more": "Más", "less": "Menos", "one": "El último, el {day} {month} {year}", "until": "Con datos hasta el {day} {month} {year}", "never": "Ninguno en estos datos", "few": "Muy pocos datos para dar un número",
           "step": "El {share} del paso anterior", "period": ", del {day1} {month1} {year1} al {day2} {month2} {year2}"},
}


# ---------------------------------------------------------------- which columns they have

def words_of(name):
    """The words of a name, without accents or capitals: 'FechaBaja (médica)' -> fecha, baja, medica."""
    text = re.sub(r"([a-z0-9áéíóúñ])([A-ZÁÉÍÓÚÑ])", r"\1 \2", name)
    text = unicodedata.normalize("NFD", text).encode("ascii", "ignore").decode().lower()
    return re.findall(r"[a-z]+|\d+", text)


def match(phrase, words):
    """How much of a name a phrase explains, from 0 to 1. A word of the name can be in plural: 'clic' finds 'clics'. And only that: 'with days off' is not 'without days off'."""
    asked = words_of(phrase)
    same = lambda one, other: other in (one, one + "s", one + "es")
    for start in range(len(words) - len(asked) + 1):
        if all(map(same, asked, words[start:])):
            return sum(map(len, words[start:start + len(asked)])) / sum(map(len, words))
    return 0


def named(role):
    """The words of a role in the two languages: a project in Spanish can have its columns in English."""
    return [*role["en"]["words"], *role["es"]["words"]]


def can_be(role, kind):
    return kind in {"number": ("integer", "decimal"), "date": ("date", "datetime"), "group": ("text", "integer"), "signed": ()}[role["is"]]


def is_code(name):
    """If a column says which one a row is, and not how much of something: the id of a sale is a number too, and adding it up means nothing. 'Number of sales' is a number, and 'Sale ID' is not."""
    words = words_of(name)
    return bool({"id", "cod", "code", "codigo", "ref", "uuid", "guid"} & {words[0], words[-1]}) if words else False


def find(approach, plan, given=None):
    """The column of each role: {"place": "centro"}. given: what the person says of one of them, which wins. A column has only one role, the one that its name explains best. The date is the one that
    the project goes by, if it already has one, whatever its name is."""
    columns, given = sources.all_columns(plan), given or {}
    options = []
    for order, (name, role) in enumerate(approach["roles"].items()):
        for column, about in columns.items():
            if name in given or not can_be(role, about["type"]) or role["is"] == "number" and is_code(about.get("original", column)):
                continue
            score = max(match(phrase, words_of(one)) for phrase in named(role) for one in {column, about.get("original", column)})
            if score >= 0.4:
                options.append((-score, order, name, column))
    found = {name: column for name, column in given.items() if column}
    for _, _, name, column in sorted(options):
        if name not in found and column not in found.values():
            found[name] = column
    if "date" in approach["roles"] and "date" not in given:
        if day := next((name for name in plan["gold"]["by"] if columns.get(name, {}).get("type") in ("date", "datetime")), None):
            found = {name: column for name, column in found.items() if column != day} | {"date": day}
    return found


def private_in(approach, columns):
    """The columns that say who somebody is, or something that only they should know. An approach never needs them, and they are better out of the file before it goes up to Fabric."""
    return [name for name, about in columns.items() if any(match(phrase, words_of(about["original"])) >= 0.4 for phrase in (*PRIVATE, *approach["private"]))]


def rows_of(plan, tables=None):
    """The rows that gold adds up, joined and clean, if the data is in files on this computer. None if it is not. It is only for counting, and for the names of the groups.
    tables: their rows, if they are already here, as in a project that has loaded several files."""
    if not tables and plan["source"] in ("fabric", "connection"):
        return None
    tables = tables or {name: sources.clean(spec["from"], spec) for name, spec in plan["tables"].items()}
    rows = tables[plan["gold"]["main"]]
    for join in plan["gold"]["joins"]:
        found = {row[join["lookup_column"]]: row for row in tables[join["table"]]}
        rows = [{**found.get(row.get(join["main_column"]), {}), **row} for row in rows]
    return rows


def signed_in(approach, found, values, rows):
    """The roles of an amount that says by itself if it comes in or goes out, as in the page of a bank: below zero, it goes out. Only if no other column says it, and if there is something below zero."""
    says = lambda role: role in found and all(values.get(role, {"": True}).values())
    return {name: found[role["of"]] for name, role in approach["roles"].items()
            if role["is"] == "signed" and name not in found and role["of"] in found and not any(map(says, role["unless"])) and any((row.get(found[role["of"]]) or 0) < 0 for row in rows or [])}


def one_or_all(approach, plan, found, given, rows):
    """A cost can be of each unit, or of all the ones of its row, and both are called the same. The data says it: what one costs stays the same when there are more of them, and what all of them cost
    goes up with them. It gives what is found, corrected, and the columns that nobody can tell: {column: (what it counts as, what it could be)}. When the name already says it, such as «Coste unitario», there is nothing to look at."""
    columns, home, unsure = sources.all_columns(plan), {column: name for name, spec in plan["tables"].items() for column in spec["columns"]}, {}
    for rule in approach.get("per", []):
        one, whole, there = rule["one"], rule["all"], [role for role in (rule["one"], rule["all"]) if role in found]
        if len(there) != 1 or rule["by"] not in found or {one, whole} & {*(given or {})} or {*rule.get("unless", [])} & {*found}:
            continue
        role, column, many, thing = there[0], found[there[0]], found[rule["by"]], found.get(rule["of"])
        if any(" " in phrase and match(phrase, words_of(columns[column]["original"])) >= 0.9 for phrase in named(approach["roles"][role])):
            continue
        apart, each = set(), set()
        for row in rows or []:
            if row.get(column) is not None and row.get(many):
                apart.add((row.get(thing), row[column]))
                each.add((row.get(thing), f"{abs(float(row[column]) / float(row[many])):.3g}"))
        now = one if len(apart) < len(each) or rows is None and home.get(column) != home.get(many) else whole if len(each) < len(apart) else role
        found = {now if name == role else name: other for name, other in found.items()}
        if len(apart) == len(each) and rule.get("ask"):
            unsure[column] = (now, whole if now == one else one)
    return found, unsure


def is_whole(approach, found, rows):
    """If the last day has all of the list, as when somebody counts every shelf at the end of each day. In a list with the day of each thing, such as when it was last sold, the last day has only
    a few of them, and what there was that day says nothing. It looks at what there is the most of, in the last days that have data."""
    groups = [column for role, column in found.items() if approach["roles"][role]["is"] == "group"]
    if not rows or "date" not in found or not groups:
        return True
    moment = lambda row: (value.date() if isinstance(value := row.get(found["date"]), datetime.datetime) else value)
    days = sorted({moment(row) for row in rows} - {None})[-31:]
    lately = [row for row in rows if moment(row) in set(days)]
    things = lambda column, some: len({row.get(column) for row in some} - {None})
    widest = max(groups, key=lambda column: things(column, lately))
    return not days or things(widest, [row for row in lately if moment(row) == days[-1]]) * 2 >= things(widest, lately)


def values_of(approach, found, rows, given=None, columns=None):
    """What each value of a column means, for the roles that need it, and the ones that no word explains: ({"kind": {"lost": ["Con baja"]}}, {"kind": ["In itinere"]}). Each value goes as it is in
    the data, and a 1 is not a "1". given: what the person says of some of them, {"kind.lost": ["In itinere"]}, or {"kind.none": [...]} if they are nothing of that. When the rows are not at hand, that
    is all that is known."""
    known, others = {}, {}
    for name, column in found.items():
        meanings = approach["roles"].get(name, {}).get("values")
        asked, none = ({text: meaning for meaning in some for text in (given or {}).get(f"{name}.{meaning}") or []} for some in (meanings or {}, ["none"]))
        if not meanings or rows is None and not asked:
            continue
        kind = (columns or {}).get(column, {}).get("type")
        there = sorted({row[column] for row in rows if row.get(column) is not None}, key=str) if rows is not None else [int(text) if kind == "integer" else text for text in asked]
        known[name] = {meaning: [] for meaning in meanings}
        for value in [one for one in there if str(one) not in none][:200]:
            best = (1, asked[str(value)]) if str(value) in asked else max(((match(phrase, words_of(str(value))), meaning) for meaning, phrases in meanings.items() for phrase in phrases), default=(0, None))
            if best[0] >= 0.4:
                known[name][best[1]].append(value)
            else:
                others.setdefault(name, []).append(value)
    return known, others


def beyond(approach, found, rows):
    """The roles whose numbers go beyond the scale that the approach knows, and up to where: {"rating": 10}. From 1 to 5, a 4 is good. From 0 to 10, only the person knows from which one it is."""
    asked = {name: column for name, column in found.items() if "most" in approach["roles"][name]}
    tops = {name: max((row[column] for row in rows or [] if row.get(column) is not None), default=0) for name, column in asked.items()}
    return {name: top for name, top in tops.items() if top > approach["roles"][name]["most"]}


def filled(recipe, found, values, sums=None, scales=()):
    """A recipe of a total with the columns of the project: "1 if kind == 'lost' else 0" -> "1 if tipo == 'Con baja' else 0". None if something that it needs is not there. "rows" counts them, and
    "rows unless hours" too, but only if there is no column of hours: with one, there are rows in which nothing happened. sums: the totals before this one, which it can name too: "income - expense".
    scales: the roles that go beyond the scale of the approach. They can be added up, and not judged."""
    if recipe.startswith("rows"):
        return None if recipe.partition(" unless ")[2] in found else True
    tree, missing = ast.parse(recipe, mode="eval"), []

    class Fill(ast.NodeTransformer):
        def visit_Compare(self, node):
            meanings = values.get(node.left.id) if isinstance(node.left, ast.Name) else None
            asked = [one.value for one in ast.walk(node.comparators[0]) if isinstance(one, ast.Constant) and isinstance(one.value, str)]
            if not asked:
                if isinstance(node.left, ast.Name) and node.left.id in scales and isinstance(limit := node.comparators[0], ast.Constant) and isinstance(limit.value, (int, float)) and limit.value > 1:  # from 1, it only says that there is a number
                    missing.append(node.left.id)
                return self.generic_visit(node)
            real = [value for one in asked for value in (meanings or {}).get(one, [])]
            if not real or node.left.id not in found:
                missing.append(node.left.id)
                return node
            yes, column = isinstance(node.ops[0], (ast.Eq, ast.In)), ast.Name(found[node.left.id], ast.Load())
            if len(real) == 1:
                return ast.Compare(column, [ast.Eq() if yes else ast.NotEq()], [ast.Constant(real[0])])
            return ast.Compare(column, [ast.In() if yes else ast.NotIn()], [ast.Tuple([ast.Constant(value) for value in real], ast.Load())])

        def visit_Name(self, node):
            if node.id in found:
                return ast.Name(found[node.id], ast.Load())
            if isinstance((sums or {}).get(node.id), str):
                return ast.parse(sums[node.id], mode="eval").body
            missing.append(node.id)
            return node

        def visit_Call(self, node):  # days(a, b): its name is not a column
            node.args = [self.visit(one) for one in node.args]
            return node

    filled_in = Fill().visit(tree)
    return None if missing else ast.unparse(filled_in)


def recipe_of(approach, total, found, values, sums=None, scales=(), columns=None, rows=None):
    """The first recipe of a total that the project can do, already with its columns. columns: with them, one that they do not allow is left, such as the hours between two dates without their time.
    rows: with them, what has to be more than zero, such as the expenses, is turned round if it is less, because some programs write them with a minus."""
    about = approach["totals"][total]
    for one in about["from"]:
        done = filled(one, found, values, sums, scales)
        if done is True or done and columns is None:
            return done
        try:
            tree = done and sources.parse(done, columns)
        except sources.SourceError:
            continue
        if done:
            return f"-({done})" if about.get("positive") and rows and sum(sources.value_of(tree, row) or 0 for row in rows) < 0 else done
    return None


def missing_for(approach, total, found):
    """The roles that the simplest recipe of a total still needs, to say it to the person."""
    asked = [[one.id for one in ast.walk(ast.parse(recipe, mode="eval")) if isinstance(one, ast.Name) and one.id in approach["roles"]] for recipe in approach["totals"][total]["from"] if not recipe.startswith("rows")]
    return min(([one for one in dict.fromkeys(roles) if one not in found] or roles[-1:] for roles in asked), key=len, default=[])


def counted(approach, found, rows):
    """How many different things there are of each group, and of what comes out of the date. With one row for each month, the days of the week are the ones on which the months begin, and in a date without
    its time all the hours are the same one: they say nothing, and it is as if there were none."""
    if not rows:
        return {}
    counts = {role: len({row.get(column) for row in rows} - {None}) for role, column in found.items() if approach["roles"][role]["is"] == "group"}
    if "date" in found:
        moments = {row.get(found["date"]) for row in rows} - {None}
        days = {moment.date() if isinstance(moment, datetime.datetime) else moment for moment in moments}
        monthly = len({(day.year, day.month) for day in days}) == len(days)
        counts = {"weekday": 0 if monthly else len({day.weekday() for day in days}), "season": len({day.month for day in days}), "hour": len({getattr(moment, "hour", 0) for moment in moments})} | counts
    return counts


def nameless(approach, found, rows):
    """The groups that some row does not say: in the report they are all together in one more, and it takes its room as the others do."""
    return [role for role, column in found.items() if approach["roles"][role]["is"] == "group" and any(row.get(column) is None for row in rows or [])]


def possible(approach, plan, given=None, rows=None):
    """What this project can answer with an approach: the columns, the totals and the KPIs that come out of them, what each of the other ones needs, and what nobody understood. given: what the person
    says, {role: column}, {role: None} if there is none, {total: calculation} and {"role.meaning": [values]}. A total and a role can have the same name: with a column, it is the role."""
    language, columns = plan["language"], sources.all_columns(plan)
    mine = {name: one for name, one in (given or {}).items() if name in approach["roles"] and (not one or one in columns)}
    theirs = {name: one for name, one in (given or {}).items() if name in approach["totals"] and name not in mine}
    found = find(approach, plan, mine)
    if "date" in approach["roles"] and "date" not in {**mine, **found}:  # no name says which one it is: the first date that there is, if it is not another thing, such as a deadline or a birthday, nor the same day in every row
        moves = lambda name: not rows or len({row.get(name) for row in rows} - {None}) > 1
        found |= {"date": day for day in [name for name, about in columns.items() if about["type"] in ("date", "datetime") and name not in (*found.values(), *private_in(approach, columns)) and moves(name)][:1]}
    found, unsure = one_or_all(approach, plan, found, given, rows)
    values, others = values_of(approach, found, rows, given, columns)
    found |= signed_in(approach, found, values, rows)
    sums, whole, scales = {}, is_whole(approach, found, rows), beyond(approach, found, rows)
    for name in approach["totals"]:  # one by one: a total can be made of the ones before it
        sums[name] = theirs[name] if name in theirs else recipe_of(approach, name, found, values, sums, scales, columns, rows)
    done, missing = [], {}
    for name, one in approach["kpis"].items():
        needed = [*needed_by(one, language), *one.get("needs", [])]
        lacks = [role for total in needed if not sums[total] for role in missing_for(approach, total, found)]
        lacks += ["date"] if asks_for_days(one, language) and "date" not in found else [] if whole or "last" not in specials_in(formula_of(one, language)) else [WHOLE]
        if lacks or any(not sums[total] for total in needed):
            missing[name] = list(dict.fromkeys(lacks))
        else:
            done.append(name)
    return {"found": found, "values": values, "others": others, "beyond": scales, "unsure": unsure, "left": [name for name in columns if name not in found.values()], "counts": counted(approach, found, rows), "empty": nameless(approach, found, rows),
            "totals": {name: one for name, one in sums.items() if one}, "kpis": done, "missing": missing, "said": given or {}}


def ranking(plan, rows=None):
    """The approaches that this project can have, the one that fits best first: [(id, what it can do)]. The first KPIs of an approach weigh more, because they are the ones that it is for.
    What the person has said of their columns counts for the approach that they have chosen."""
    found, now = [], plan.get("focus") or {}
    for name, approach in ALL.items():
        able, order = possible(approach, plan, now.get("said") if name == now.get("id") else None, rows), list(approach["kpis"])
        weight = {one: 1 / (order.index(one) + 1) for one in order}
        fit = sum(weight[one] for one in able["kpis"]) / sum(weight.values())
        own = sum(role in able["found"] for role in approach.get("own", [])) / max(len(approach.get("own", [])), 1)  # the columns that only this area has: clicks are of marketing, and a date is of everybody
        found.append((fit * own, name, able))
    return [(name, able) for fit, name, able in sorted(found, key=lambda one: -one[0]) if fit > 0 and able["kpis"]]


# ---------------------------------------------------------------- the formulas

def formula_of(kpi, language):
    """The formula of a KPI. It can be another one in each language: Spain counts accidents for each million hours, and the United States for each 200,000."""
    return kpi["formula"][language] if isinstance(kpi["formula"], dict) else kpi["formula"]


def read(formula, names=None):
    """A formula, already understood. names: the totals that it can have. A ValueError says what is wrong."""
    try:
        tree = ast.parse(formula, mode="eval").body
    except SyntaxError:
        raise ValueError(f"'{formula}' is not a calculation") from None

    def check(node):
        if isinstance(node, ast.BinOp) and type(node.op) in sources.OPERATORS:
            return check(node.left), check(node.right)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return None
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in SPECIAL and len(node.args) == 1 and isinstance(node.args[0], ast.Name) and not node.keywords:
            return check(node.args[0])
        if isinstance(node, ast.Name) and (names is None or node.id in names):
            return None
        raise ValueError(f"'{formula}' can only have totals ({', '.join(names or [])}), numbers, + - * / and {', '.join(SPECIAL)}")
    check(tree)
    return tree


def needed_by(kpi, language):
    """The totals that a KPI needs: the ones of its formula, and the ones that say if there are too few to say anything."""
    return list(dict.fromkeys([*totals_in(formula_of(kpi, language)), *(totals_in(kpi["few"][0]) if kpi.get("few") else [])]))


def totals_in(formula):
    """The totals that a formula needs, in its order and each one once."""
    inside = lambda node: [node.id] if isinstance(node, ast.Name) else inside(node.args[0]) if isinstance(node, ast.Call) else inside(node.left) + inside(node.right) if isinstance(node, ast.BinOp) else []
    return list(dict.fromkeys(inside(read(formula))))


def specials_in(formula):
    """Which of last, mean, since and past a formula has. It can be already understood."""
    return [node.func.id for node in ast.walk(read(formula) if isinstance(formula, str) else formula) if isinstance(node, ast.Call)]


def since_what(kpi):
    """In a KPI of days since something, the total that it looks for. None in the others."""
    return next((node.args[0].id for node in ast.walk(kpi["tree"]) if isinstance(node, ast.Call) and node.func.id == "since"), None)


def has_passed(kpi):
    """If a KPI only looks at the days before today, such as the orders that were due: the ones for next week are not late, and not on time either."""
    return any(isinstance(node, ast.Call) and node.func.id == "past" for node in ast.walk(kpi["tree"]))


def asks_for_days(kpi, language):
    """If a KPI needs a date. What there was on the last day does not: in a file without any, a list of what is in the warehouse, with a row for each thing, is all of it of today."""
    return bool(set(specials_in(formula_of(kpi, language))) - {"last"}) or kpi.get("over") == "year"


def in_words(plan, kpi):
    """A formula as a person reads it, with the names of their totals: Accidentes con baja × 1.000.000 ÷ Horas trabajadas."""
    said, thousands = SAID[plan["language"]], {"en": ",", "es": "."}[plan["language"]]

    def write(node, sign=None):
        """sign: the one before it, if this goes at the right of one. In a ÷ (b ÷ c) the brackets matter, and a mean is a division too."""
        if isinstance(node, ast.Name):
            return kpi["totals"][node.id]
        if isinstance(node, ast.Constant):
            return f"{node.value:,}".replace(",", thousands) if isinstance(node.value, int) else str(node.value).replace(".", {"en": ".", "es": ","}[plan["language"]])
        if isinstance(node, ast.Call):
            text = write(node.args[0]) if node.func.id == "last" and not day_of(plan) else said[node.func.id].format(write(node.args[0]))
            return f"({text})" if sign == "÷" and node.func.id == "mean" else text
        mine = {ast.Add: "+", ast.Sub: "−", ast.Mult: "×", ast.Div: "÷"}[type(node.op)]
        weak = mine in "+−"
        text = f"{write(node.left, None if weak else '×')} {mine} {write(node.right, mine)}"
        return f"({text})" if sign == "÷" or weak and sign in ("×", "−") else text
    text = write(kpi["tree"])
    return f"{text}, {said['year']}" if kpi["over"] == "year" else text


# ---------------------------------------------------------------- what the plan says

def approach_of(plan):
    """The approach of a plan. None if it has none: then its report is the usual one."""
    return ALL.get((plan.get("focus") or {}).get("id"))


def digits_of(plan, name):
    """How many decimals the approach of a plan wants in one of its totals. None if it does not say it."""
    known = approach_of(plan)["totals"] if approach_of(plan) else {}
    return next((known[one].get("digits") for one, total in plan["focus"].get("totals", {}).items() if total == name and one in known), None)


def format_of(kpi, language):
    """How the number of a KPI is written: as a percentage, or with the decimals that it says, which can be others in each language."""
    digits = kpi.get("digits", 0)
    digits = digits[language] if isinstance(digits, dict) else digits
    return "0.0%" if kpi.get("percent") else "#,0" + ("." + "0" * digits if digits else "")


def written(value, form, language, middle=decimal.ROUND_HALF_UP):
    """A number as the model writes it, with the marks of the language: 18.751,90. It rounds as FORMAT does in DAX, where 2.5 is 3. middle: what is done with a number that is just in the middle."""
    digits = len(form.rstrip("%").partition(".")[2])
    number = decimal.Decimal(f"{value * (100 if form.endswith('%') else 1):.15g}").quantize(decimal.Decimal(1).scaleb(-digits), middle)
    text = f"{abs(number) if not number else number:,f}" + ("%" if form.endswith("%") else "")
    return text.translate(str.maketrans(",.", ".,")) if language == "es" else text


def month_of(day, language):
    return MONTHS[language][3 * day.month - 3:3 * day.month]


def kpis(plan):
    """The KPIs of a plan, in its order, with all that has to be known of each one: its name, its formula with their totals, how it is written, if it is good that it goes up, and the target of the person."""
    focus, approach, language = plan["focus"], approach_of(plan), plan["language"]
    measures, found = {measure["name"]: measure for measure in plan["gold"]["measures"]}, []
    for asked in focus["kpis"]:
        own = asked["id"] == OWN
        one = {**asked, "formula": own_formula(plan, asked["formula"])} if own else approach["kpis"][asked["id"]]
        texts = {"name": asked.get("name"), "unit": "", "asks": "", "beware": ""} | ({} if own else one[language])
        formula = formula_of(one, language)
        names = own_names(plan) if own else focus["totals"]
        tree = read(formula, names)
        total = names[tree.id] if isinstance(tree, ast.Name) and one.get("over") != "year" and not one.get("few") else None  # a KPI that is a total as it is has no measure of its own
        kpi = {"id": asked["id"], "tree": tree, "totals": {name: names[name] for name in needed_by(one, language)}, "few": (read(one["few"][0], names), one["few"][1]) if one.get("few") else None, "over": one.get("over"), "good": one.get("good"), "compare": one.get("compare", one.get("over") or "month"),
               "target": asked.get("target"), "sign": one.get("sign", False), "source": one.get("source", []), "made": not total, **texts}
        kpi["name"] = texts["name"] or total
        kpi["measure"] = total or kpi["name"]
        kpi["short"] = short_of(plan, asked["id"], kpi["name"])
        kpi["format"] = definitions.number_format(plan, measures[total]) if total else format_of(one, language)
        if "since" in specials_in(formula) or has_passed(kpi) and "compare" not in one or not day_of(plan):  # how many are late today says nothing of how many were late a month ago. What part went out in time does
            kpi["compare"] = "none"
        found.append(kpi)
    return found


def numbers(plan):
    """All that a page can show, {id: KPI}: the KPIs of the plan and, as if they were one, the totals that the approach knows."""
    measures, found = {measure["name"]: measure for measure in plan["gold"]["measures"]}, {kpi["id"]: kpi for kpi in kpis(plan) if kpi["id"] != OWN}
    for one, name in plan["focus"].get("totals", {}).items():
        if name in measures and one not in found:
            found[one] = {"id": one, "tree": read(one), "totals": {one: name}, "few": None, "over": None, "good": None, "compare": "month" if day_of(plan) else "none", "target": None, "sign": False, "source": [], "made": False, "name": name, "short": short_of(plan, one, name), "unit": "", "asks": "", "beware": "", "measure": name,
                          "format": definitions.number_format(plan, measures[name])}
    return found


def short_of(plan, number, name):
    """How a total is called in the steps of a chart, where there is little room and the title already says what it is about: "With days off", and not "Lost-time cases". The whole name, if its approach has no other one."""
    return approach_of(plan)["totals"].get(number, {}).get("short", {}).get(plan["language"], name)


def own_names(plan):
    """How the totals of the project are called inside of a formula of the person: 'Líneas de venta' is lineas_de_venta."""
    return {sources.safe_name(measure["name"]): measure["name"] for measure in plan["gold"]["measures"]}


def own_formula(plan, text):
    """A formula of the person, with its totals as they can be read: they write 'Ventas / Líneas de venta', with the names that they see. The longest name goes first: 'Ventas netas' is not 'Ventas'."""
    for name, shown in sorted(own_names(plan).items(), key=lambda one: -len(one[1])):
        text = re.sub(rf"(?<!\w){re.escape(shown)}(?!\w)", name, text, flags=re.IGNORECASE)
    return text


def known_by(plan):
    """The totals that say until which day there is data. In a file with the budget of the whole year, December has a row, and nothing has happened in it yet."""
    totals = plan.get("focus", {}).get("totals", {})
    return [totals[one] for one in approach_of(plan).get("until", []) if one in totals] if totals else []


def day_of(plan):
    """The column of gold with the date. None if there is none."""
    kinds = sources.all_columns(plan)
    return next((name for name in plan["gold"]["by"] if kinds.get(name, {}).get("type") in ("date", "datetime")), None)


def time_columns(plan):
    """The columns that gold makes from the date for an approach: {column: (its name in the model, type, how Spark works it out, the one that gives its order)}. Nothing without an approach."""
    focus, day, language = plan.get("focus") or {}, day_of(plan), plan["language"]
    if not day:
        return {}
    names = TIMES[language]
    found = {names["start"][0]: (names["start"][1], "date", f"trunc(to_date(`{day}`), 'MM')", None)}  # the month as a date: in a chart, a text has a bar to move along as soon as there are two years, and a date fits by itself
    months = [MONTHS[language][3 * number:3 * number + 3] for number in range(12)]
    for role, said, number in (("weekday", DAYS[language], f"weekday(to_date(`{day}`)) + 1"), ("season", months, f"month(`{day}`)")):
        if focus.get("with", {}).get(role) is True:
            name, order = names[role], names[f"{role}_number"]
            found[name[0]] = (name[1], "text", f"element_at(array({', '.join(map(repr, said))}), {number})", order[0])
            found[order[0]] = (order[1], "integer", number, None)
    if focus.get("with", {}).get("hour") is True:
        found[names["hour"][0]] = (names["hour"][1], "integer", f"hour(`{day}`)", None)
    return found


def times_in(plan):
    """The columns of gold that say which days are seen (the day, and its month), and those ones with the rest of what comes out of a date, but for the hour: a day has all of them."""
    if not day_of(plan):
        return [], []
    dates = [column_of(plan, role) for role in ("day", "month", "start")]
    return dates, dates + [name for name in time_columns(plan) if name not in (*dates, TIMES[plan["language"]]["hour"][0])]


def hours_in(plan):
    """The columns of gold that are an hour of the day, as a number: 10 is written 10:00, or nobody would know what it is."""
    column = column_of(plan, "hour")
    return {column} if column and sources.all_columns(plan).get(column, {"type": "integer"})["type"] == "integer" else set()


def column_of(plan, role):
    """The column of gold of something that a page asks for: "place", "month" (to choose one), "start" (the same month as a date, for the charts), "day", "weekday", "season" (the month without its year) or "hour". None if this project does not have it."""
    asked, names = (plan.get("focus") or {}).get("with", {}).get(role), TIMES[plan["language"]]
    if role in ("day", "month", "start"):
        return day_of(plan) and {"day": day_of(plan), "month": definitions.TEXTS[plan["language"]]["month"], "start": names["start"][0]}[role]
    if asked is True:
        return names[role][0] if day_of(plan) else None
    return asked if asked in plan["gold"]["by"] else None


NUMBERS, GROUPS = ("of", "x", "y", "size"), ("by", "rows", "columns", "within", "over")  # what a piece says of itself: which number it shows, and what it shares it out by. Of each one, the first that there is
BY_DATE = ("line", "months", "multiples")  # what goes by month if its approach does not say another thing
OPTIONAL = ("size", "over")  # nobody misses the size of the points of a cloud, and what says nothing of its time goes by month


def leaves(tree, fits):
    """The pieces of a page that fit, from the left to the right and from the top to the bottom. Where there is something to choose, "either", only the first one that fits."""
    if "piece" in tree:
        return [tree] if fits(tree) else []
    if "either" in tree:
        return next((found for one in tree["either"] if (found := leaves(one, fits))), [])
    return [leaf for _, one in tree.get("across") or tree["down"] for leaf in leaves(one, fits)]


def uses(leaf, numbers, roles, counts):
    """What a piece takes from what there is: {"of": "frequency", "by": "place"}, and in "all", several numbers: the first ones, if it says how many at most. None if something that it needs is not there, or if there are too few or too many
    things to share the numbers out by: a cloud with three points says nothing, and nobody reads twenty little charts. counts: how many there are of each one, if it is known."""
    found = {}
    if "all" in leaf:
        found["all"] = [one for one in leaf["all"] if one in numbers][:leaf.get("most")]
        if len(found["all"]) < leaf.get("least", 1):
            return None
    for part, there in [*((part, numbers) for part in NUMBERS), *((part, roles) for part in GROUPS)]:
        if part in leaf:
            one = next((name for name in leaf[part] if name in there and name not in found.values()), None)
            if one:
                found[part] = one
            elif part not in OPTIONAL:
                return None
    low, high = leaf.get("between", (0, 10 ** 9))
    things = next((found[part] for part in GROUPS if part in found), None)
    return found if low <= counts.get(things, low) <= high else None


def shows(leaf, used):
    """What a piece tells: its numbers, and what they are shared out by. In a page, two pieces with the same answer would say the same thing twice."""
    by_month = ["month"] if leaf["piece"] in BY_DATE and "over" not in used else []
    return (*used.get("all", []), *(used[part] for part in NUMBERS if part in used)), (*(used[part] for part in GROUPS if part in used), *by_month)


def page_for(plan, approach, able, numbers):
    """The pieces that a project can have with an approach, before it is in its plan: [(piece, what it uses)]. numbers: the KPIs that they chose, and the totals."""
    day = able["found"].get("date") or day_of(plan)
    roles = {*able["found"]} | ({"day", "month", "weekday", "season"} | ({"hour"} if sources.all_columns(plan)[day]["type"] == "datetime" else set()) if day else set())
    roles = {role for role in roles if able["counts"].get(role, 2) > 1}  # with only one thing, there is nothing to share out
    used, told = lambda leaf: {} if leaf["piece"] == "cards" else uses(leaf, numbers, roles, able["counts"]), set()

    def fits(leaf):
        found = used(leaf)
        if found is None or found and shows(leaf, found) in told:
            return False
        told.add(shows(leaf, found))
        return True
    return [(leaf, used(leaf)) for leaf in leaves(approach["page"], fits)]


def shown(plan, approach, able):
    """The KPIs that the page of an approach has room for, from the ones that a project can have: the first ones in its cards, and the ones that the other pieces show."""
    found = []
    for leaf, used in page_for(plan, approach, able, {*able["kpis"], *able["totals"]}):
        if leaf["piece"] == "cards":
            found += [one for one in able["kpis"] if one not in leaf.get("without", [])][:leaf["most"]]
        found += [*used.get("all", []), *(used[part] for part in NUMBERS if part in used)]
    return [one for one in able["kpis"] if one in found]


def add(plan, name, able, targets=None, only=None, own=None, most=3):
    """Put an approach in a plan: its groups, the totals that it needs and are not there, and its KPIs, which are the ones that its page has room for if nobody chose them. What the person already had
    stays, with its name. able: what possible() said."""
    approach, language, gold = ALL[name], plan["language"], plan["gold"]
    chosen = [one for one in able["kpis"] if one in only] if only else shown(plan, approach, able)
    used = [used for _, used in page_for(plan, approach, able, {*chosen, *able["totals"]})]
    on_page = [one for each in used for one in [*each.get("all", []), *(each[part] for part in NUMBERS if part in each)]]
    needed = [one for one in approach["totals"] if one in able["totals"] and (one in on_page or any(one in needed_by(approach["kpis"][kpi], language) for kpi in chosen))]
    names, taken = {}, {measure["name"]: measure for measure in gold["measures"]}
    before = {*taken}, {*gold["by"]}
    for one in needed:
        what = {"count": True} if able["totals"][one] is True else {"sum": able["totals"][one]}
        same = next((measure["name"] for measure in gold["measures"] if {key: value for key, value in measure.items() if key != "name"} == what), None)
        if not same and approach["totals"][one][language] not in taken:
            gold["measures"].append({"name": approach["totals"][one][language], **what})
            taken[approach["totals"][one][language]] = gold["measures"][-1]
        names[one] = same or approach["totals"][one][language]
    columns, asked = sources.all_columns(plan), list(dict.fromkeys(each[part] for each in used for part in GROUPS if part in each))
    where, groups = {}, 0
    if "date" in able["found"] and able["found"]["date"] not in gold["by"]:
        gold["by"].insert(0, able["found"]["date"])
    for role in asked:
        if role in ("weekday", "season") or role == "hour" and "hour" not in able["found"]:
            if day_of(plan) and (role != "hour" or columns[day_of(plan)]["type"] == "datetime"):
                where[role] = True
        elif role in able["found"] and (able["found"][role] in gold["by"] or groups < most):
            where[role] = able["found"][role]
            if where[role] not in gold["by"]:
                gold["by"].append(where[role])
                groups += 1
    counts, empty = {role: able["counts"][role] for role in where if role in able["counts"]}, [role for role in where if role in able.get("empty", [])]
    added = {"measures": [measure["name"] for measure in gold["measures"] if measure["name"] not in before[0]], "by": [column for column in gold["by"] if column not in before[1]]}
    plan["focus"] = {"id": name, "with": where, **({"counts": counts} if counts else {}), **({"empty": empty} if empty else {}), "totals": names, "kpis": [{"id": one, **({"target": targets[one]} if one in (targets or {}) else {})} for one in chosen] + (own or []),
                     "added": {part: some for part, some in added.items() if some}}
    return plan


def take_out(plan, every=False):
    """A plan without its approach, and without what the approach put in it: the totals and the groups that the person did not have, and the colors, if they are still its own. If no total would be left,
    or no group, they stay: a report needs one of each. every: they go too, because another approach comes now."""
    added, gold = plan.pop("focus", {}).get("added", {}), plan["gold"]
    for part, name_of in (("measures", lambda measure: measure["name"]), ("by", str)):
        left = [one for one in gold[part] if name_of(one) not in added.get(part, [])]
        if left or every:
            gold[part] = left
    if "style" in added and plan.get("style") == added["style"]:
        del plan["style"]
    return plan


def wrong(plan):
    """What is wrong with the approach of a plan, in one line each. The rest of the plan has to be right already."""
    focus = plan["focus"]
    if not isinstance(focus, dict) or focus.get("id") not in ALL:
        return [f"focus.id has to be one of these: {', '.join(ALL)}."]
    approach, names, problems = ALL[focus["id"]], [measure["name"] for measure in plan["gold"]["measures"]], []
    problems += [f"focus.totals says that {total!r} is '{name}', and gold has no total with that name." for total, name in focus.get("totals", {}).items() if name not in names]
    problems += [f"focus.with says that {role!r} is '{column}', which is not in gold.by. With plan and --focus {focus['id']}, the approach looks at the data again." for role, column in focus.get("with", {}).items() if column is not True and column not in plan["gold"]["by"]]
    for asked in focus.get("kpis") or []:
        if asked.get("id") not in (OWN, *approach["kpis"]):
            problems.append(f"The KPI {asked.get('id')!r} is not one of this approach: {', '.join(approach['kpis'])}. One of their own has the id \"{OWN}\", a name and a formula.")
            continue
        try:
            read(own_formula(plan, asked.get("formula") or "") if asked["id"] == OWN else formula_of(approach["kpis"][asked["id"]], plan["language"]), own_names(plan) if asked["id"] == OWN else focus.get("totals", {}))
        except ValueError as error:
            problems.append(f"The KPI {asked.get('name') or asked['id']!r}: {error}.")
        if asked["id"] == OWN and not re.fullmatch(r"[^\r\n\t\[\]]{1,100}", asked.get("name") or ""):
            problems.append("A KPI of their own needs a name, up to 100 characters and without [ or ].")
        if not isinstance(asked.get("target", 0), (int, float)):
            problems.append(f"The target of {asked['id']} has to be a number: 0.05 is 5%.")
    if not problems:
        if not focus.get("kpis"):
            problems.append("The approach needs at least one KPI.")
        shown = [one["measure"] for one in kpis(plan) if one["made"]] + names + [definitions.name_in_model(plan, column) for column in definitions.gold_columns(plan)]
        twice = {one for one in shown if [other.lower() for other in shown].count(one.lower()) > 1}
        problems += [f"Two things of the model are called '{one}': a KPI, a total or a column. Give one of them another name." for one in sorted(twice)]
    return problems


# ---------------------------------------------------------------- the KPIs in the model

class Dax:
    """The measures of the approach of a plan, written for the model."""

    def __init__(self, plan):
        self.plan, self.table = plan, definitions.quote(plan["gold"]["table"])
        self.culture = f'"{definitions.TEXTS[plan["language"]]["culture"]}"'
        day = day_of(plan)
        self.day = definitions.dax_column(plan, day) if day else None
        if day:
            written = lambda names: ", ".join(definitions.dax_column(plan, name) for name in names)
            self.dates, self.times = map(written, times_in(plan))
            self.start = written([column_of(plan, "start")])
            self.known = " || ".join(f"{self.table}[{definitions.measure_column(plan, {'name': name})}] <> 0" for name in known_by(plan))
            self.last = f"CALCULATE(MAX({self.day}), {', '.join(filter(None, (f'ALLEXCEPT({self.table}, {self.times})', self.known)))})"  # the last day that is seen, the same one for every group

    def value(self, kpi):
        """The formula of a KPI. What it divides, and what looks at the days, goes first, each thing with a name."""
        before = []

        def keep(text):
            before.append(text)
            return f"__{len(before)}"

        def write(node, inside=False):
            if isinstance(node, ast.Name):
                return f"[{kpi['totals'][node.id]}]"
            if isinstance(node, ast.Constant):
                return repr(node.value)
            if isinstance(node, ast.Call):
                if not self.day:  # the last day of a file without dates is all of it
                    return write(node.args[0])
                return keep(self.special(node.func.id, f"[{kpi['totals'][node.args[0].id]}]", node.args[0].id, kpi))
            if isinstance(node.op, ast.Div):
                divided = f"DIVIDE({write(node.left)}, {write(node.right)})"
                return keep(divided) if inside else divided
            weak = isinstance(node.op, (ast.Add, ast.Sub))
            text = f"{write(node.left, True)} {sources.OPERATORS[type(node.op)][1]} {write(node.right, True)}"
            return f"({text})" if inside and not isinstance(node.op, ast.Mult) or inside and weak else text

        text = write(kpi["tree"])
        divided = [f"__{number}" for number, one in enumerate(before, 1) if one.startswith("DIVIDE")]
        if divided and text not in divided:  # without this, 1 minus nothing would be 1, and an empty month would look perfect
            text = f"IF({' && '.join(f'NOT ISBLANK({one})' for one in divided)}, {text})"
        if kpi["few"]:
            text = f"IF({write(kpi['few'][0])} >= {kpi['few'][1]}, {text})"
        text = "\n".join([*(f"VAR __{number} = {one}" for number, one in enumerate(before, 1)), f"RETURN {text}"]) if before else text
        if kpi["over"] == "year" and self.day:
            inside = text if not before else "(\n" + "\n".join("    " + line for line in text.splitlines()) + "\n)"
            text = f"VAR __until = {self.last}\nRETURN CALCULATE({inside}, REMOVEFILTERS({self.dates}), {self.day} >= DATE(YEAR(__until), 1, 1) && {self.day} <= __until)"
        return text

    def special(self, name, total, one, kpi):
        """What looks at the days one by one."""
        if name == "last":
            return f"(VAR __last = {self.last} RETURN CALCULATE({total}, KEEPFILTERS({self.day} = __last)))"
        if name == "mean":
            return f"DIVIDE({total}, CALCULATE(COUNTROWS(VALUES({self.day})), ALLEXCEPT({self.table}, {self.times}), KEEPFILTERS(NOT ISBLANK({self.day}))))"
        if name == "past":
            return f"CALCULATE({total}, KEEPFILTERS({self.day} < TODAY()))"
        return f"({' '.join(self.latest(kpi, one))} RETURN INT(__last - IF(ISBLANK(__one), CALCULATE(MIN({self.day}), ALL({self.table})) - 1, __one)))"

    def latest(self, kpi, one):
        """The last day that is seen, and the one of the last time that a total had something, even if it was before what is seen."""
        column = f"{self.table}[{definitions.measure_column(self.plan, {'name': kpi['totals'][one]})}]"
        return [f"VAR __last = CALCULATE(MAX({self.day}), ALLEXCEPT({self.table}, {self.dates}))", f"VAR __one = CALCULATE(MAX({self.day}), REMOVEFILTERS({self.times}), {self.day} <= __last, {column} > 0)"]

    def two(self, kpi):
        """A KPI now and before: the last month that is seen beside the same days of the one before, or the year so far beside the same part of the last one."""
        total, months = f"[{kpi['measure']}]", 12 if kpi["compare"] == "year" else 1
        start = "DATE(YEAR(__last), 1, 1)" if months == 12 else "DATE(YEAR(__last), MONTH(__last), 1)"
        inside = lambda first, last: f"CALCULATE({total}, REMOVEFILTERS({self.dates}), {self.day} >= {first} && {self.day} <= {last})"
        last = f"{self.last[:-1]}, KEEPFILTERS({self.day} < TODAY()))" if has_passed(kpi) else self.last
        return [f"VAR __last = {last}", f"VAR __from = {start}", f"VAR __since = EDATE(__from, -{months})",
                f"VAR __until = IF(__last = EOMONTH(__last, 0), EOMONTH(__last, -{months}), EDATE(__last, -{months}))",
                f"VAR __new = {inside('__from', '__last')}",
                f"VAR __reach = IF(COUNTROWS(ALL({self.day})) = COUNTROWS(ALL({self.start})), EOMONTH(__since, 0), __since + {A_WEEK - 1})",
                f"VAR __old = IF(CALCULATE(MIN({self.day}), ALL({self.table})) <= __reach, {inside('__since', '__until')})"]

    def written(self, value, form):
        return f'FORMAT({value}, "{form}", {self.culture})'

    def month(self, day):
        return f'MID("{MONTHS[self.plan["language"]]}", 3 * MONTH({day}) - 2, 3)'

    def change(self, kpi):
        """The line under the number of a card: ▼ Better than in 2025: 15.3. It is empty if there is nothing to compare with. For the days since something, the day of the last one. And for what is not
        compared, the last day that there is data of. Where there are too few to give the number, it says so: a card with nothing in it looks broken."""
        if kpi["few"]:
            before, _, last = self.change({**kpi, "few": None}).rpartition("RETURN ")
            return f'{before}RETURN IF(ISBLANK([{kpi["measure"]}]), "{SAID[self.plan["language"]]["few"]}", {last})'
        said, year = SAID[self.plan["language"]], kpi["compare"] == "year"
        if kpi["compare"] == "none":
            one = since_what(kpi)
            day = joined(said["one" if one else "until"], {"day": "DAY(__one)", "month": self.month("__one"), "year": "YEAR(__one)"})
            if not one:
                return f"VAR __one = CALCULATE(MAX({self.day}), REMOVEFILTERS({self.table}))\nRETURN {day}"
            return "\n".join([*self.latest(kpi, one), f'RETURN IF(ISBLANK(__one), "{said["never"]}", {day})'])
        words = {"up": ("good", "bad"), "down": ("bad", "good"), None: ("more", "less")}[kpi["good"]]  # for each way it can go
        parts = {"year": "YEAR(__from) - 1", "old": "__was", "new": "__is", "month": self.month("__last"), "before": self.month("EDATE(__last, -1)")}
        lines = [joined(said[way if year else f"{way} month"].replace("{word}", said.get(word, "")), parts) for way, word in (("up", words[0]), ("down", words[1]), ("same", None))]
        return "\n".join([*self.two(kpi), *self.both(kpi), f"RETURN IF(NOT ISBLANK(__new) && NOT ISBLANK(__old), SWITCH(TRUE(), __is = __was, {lines[2]}, __new > __old, {lines[0]}, {lines[1]}))"])

    def both(self, kpi):
        """A KPI now and before, as they are read: from 26.3% to 26.3% is not worse, whatever there is behind."""
        return [f"VAR __is = {self.written('__new', kpi['format'])}", f"VAR __was = {self.written('__old', kpi['format'])}"]

    def better(self, kpi):
        """1 if it is better than before, -1 if it is worse, and 0 if it is the same: it gives its color to that line."""
        sign = "" if kpi["good"] == "up" else "-"
        return "\n".join([*self.two(kpi), *self.both(kpi), f"RETURN IF(NOT ISBLANK(__new) && NOT ISBLANK(__old), IF(__is = __was, 0, {sign}SIGN(__new - __old)))"])

    def sentence(self, one):
        """The line under the title of a piece, with what has to be looked for in the data: where there is most, or in which step most are lost. If there is nothing, only what the piece shows."""
        says, kpis = one["says"], one["kpis"]
        if says["look"] == "change":  # with nothing to compare with, only what the piece shows
            return f'VAR __said = [{says["measure"]}]\nRETURN {definitions.dax_value("text", says["text"])} & IF(NOT ISBLANK(__said), ". " & __said)' if says["text"] else f"[{says['measure']}]"
        if says["look"] == "half":
            days = f"MAXX(ALL({self.day}), DAY({self.day}))"
            return "\n".join([f"VAR __last = {self.last}", f"RETURN {definitions.dax_value('text', says['text'])} & IF({days} - DAY(__last) > {MONTH_END}, {joined(says['half'], {'day': 'DAY(__last)'})})"])
        text, empty = says["text"].replace("{what}", kpis[0]["name"]), definitions.dax_value("text", says["empty"]) if says["empty"] else '""'
        if says["look"] == "loss":
            steps = [f"VAR __{number} = [{kpi['measure']}]" for number, kpi in enumerate(kpis, 1)]
            lost = [f"VAR __lost{number} = IF(__{number} > 0, 1 - DIVIDE(__{number + 1}, __{number}))" for number in range(1, len(kpis))]
            most = f"VAR __most = MAXX({{{', '.join(f'__lost{number}' for number in range(1, len(kpis)))}}}, [Value])"
            named = lambda first: "SWITCH(__most, " + ", ".join(f"__lost{number}, {definitions.dax_value('text', kpis[number - 1 if first else number]['name'])}" for number in range(1, len(kpis))) + ")"
            return "\n".join([*steps, *lost, most, f"RETURN IF(__most > 0, {joined(text, {'before': named(True), 'after': named(False), 'share': self.written('__most', '0%')})}, {empty})"])
        columns, total = [definitions.dax_column(self.plan, name) for name in says["by"]], f"[{kpis[0]['measure']}]"
        first = lambda which, way: f"TOPN(1, FILTER(__all, {which}), [@n], {way}, {', '.join(f'{column}, ASC' for column in columns)})"
        hour = [' & ":00"' if name in hours_in(self.plan) else "" for name in says["by"]]
        who = lambda table: ' & ", " & '.join(f"MAXX({table}, {column}){one}" for column, one in zip(columns, hour))
        value = lambda table: self.written(f"MAXX({table}, [@n])", kpis[0]["format"])
        lines = [f'VAR __all = ADDCOLUMNS(SUMMARIZE({self.table}, {", ".join(columns)}), "@n", {total})']
        if says["look"] == "ends":
            parts = {"up": who("__top"), "plus": value("__top"), "down": who("__end"), "minus": value("__end")}
            return "\n".join([*lines, f"VAR __top = {first('[@n] > 0', 'DESC')}", f"VAR __end = {first('[@n] < 0', 'ASC')}", f"RETURN IF(ISEMPTY(__top) || ISEMPTY(__end), {empty}, {joined(text, parts)})"])
        top = first("NOT ISBLANK([@n])", "ASC") if says["look"] == "least" else first("[@n] > 0", "DESC")
        parts = {"who": who("__top"), "value": value("__top"), "share": self.written(f"DIVIDE(MAXX(__top, [@n]), {total})", "0%")}
        return "\n".join([*lines, f"VAR __top = {top}", f"RETURN IF(ISEMPTY(__top), {empty}, {joined(text, parts)})"])

    def step(self, before, after):
        """In a card of a path: how many are left of the ones of the step before."""
        said = SAID[self.plan["language"]]["step"]
        return f"VAR __share = DIVIDE([{after['measure']}], [{before['measure']}])\nRETURN IF(NOT ISBLANK(__share), {joined(said, {'share': self.written('__share', '0%')})})"

    def period(self, words):
        """Which days are seen, for the top of the page: from January 1, 2025 to November 30, 2026."""
        said, parts = SAID[self.plan["language"]]["period"], {f"{part}{number}": how for number, day in ((1, "__first"), (2, "__last")) for part, how in (("day", f"DAY({day})"), ("month", self.month(day)), ("year", f"YEAR({day})"))}
        return "\n".join([f"VAR __first = MIN({self.day})", f"VAR __last = {f'CALCULATE(MAX({self.day}), {self.known})' if self.known else f'MAX({self.day})'}", f"RETURN {definitions.dax_value('text', words)} & IF(NOT ISBLANK(__last), {joined(said, parts)})"])

    def order(self, kpi):
        """What puts the bars of a waterfall in order: first what adds up, from more to less, and then what takes away, from more to less too."""
        return f"IF([{kpi['measure']}] > 0, 1E15) + ABS([{kpi['measure']}])"

    def edge(self, kpi, by, top):
        """From where to where a waterfall goes. By itself, Power BI ends the chart where the highest bar ends, and the number of that bar is written over it."""
        whole = [f"VAR __up = SUMX(VALUES({definitions.dax_column(self.plan, by)}), MAX(0, [{kpi['measure']}]))", f"VAR __left = MIN(0, [{kpi['measure']}])"]
        return "\n".join([*whole, "RETURN __up + (__up - __left) / 9" if top else "RETURN IF(__left < 0, __left - (__up - __left) / 9, 0)"])


def joined(text, parts):
    """A text with places to fill, as DAX puts it together: "The last one, on " & DAY(__one)."""
    return " & ".join(parts[one] if number % 2 else '"' + one.replace('"', '""') + '"' for number, one in enumerate(re.split(r"\{(\w+)\}", text)) if one)


# ---------------------------------------------------------------- the same KPIs, worked out here

def only_once(work):
    """For what Numbers says of a KPI: the same question about the same rows is worked out once. A page asks the same thing in several places, and it is drawn in twelve styles."""
    @functools.wraps(work)
    def answer(self, kpi, where=None):
        where = where or {}
        if any(map(callable, where.values())):
            return work(self, kpi, where)
        key = work.__name__, kpi["measure"], kpi["over"], kpi["compare"], kpi["few"] is None, frozenset(where.items())
        if key not in self.answers:
            self.answers[key] = work(self, kpi, where)
        return self.answers[key]
    return answer


class Numbers:
    """The KPIs of a plan worked out on this computer, with the rows of its files, in the same way as the model: an empty one is not a zero."""

    def __init__(self, plan, rows, today=None):
        self.plan, self.today, gold = plan, today or datetime.date.today(), plan["gold"]
        columns, self.day, language = sources.all_columns(plan), day_of(plan), plan["language"]
        texts = definitions.TEXTS[language]
        trees = {measure["name"]: sources.parse(measure["sum"], columns) for measure in gold["measures"] if "sum" in measure}
        times = time_columns(plan)
        added = {}  # the gold table: one row for each day and group, already added up
        for row in rows:
            one = {}
            for name in gold["by"]:
                value = row.get(name)
                if columns[name]["type"] in ("date", "datetime"):
                    value = value.date() if isinstance(value, datetime.datetime) else value
                one[name] = texts["none"] if value is None and columns[name]["type"] == "text" else value
            if self.day:
                day = one[self.day]
                one[texts["month"]] = f"{day:%Y-%m}" if day else None
                for name in times:
                    one[name] = None if day is None else self.time(name, row[self.day], day)
            totals = added.setdefault(tuple(one.values()), {**one, "totals": dict.fromkeys(measure["name"] for measure in gold["measures"])})["totals"]
            for measure in gold["measures"]:
                value = 1 if "count" in measure else sources.value_of(trees[measure["name"]], row)
                if value is not None:
                    totals[measure["name"]] = (totals[measure["name"]] or 0) + value
        self.rows, self.lists, self.answers = list(added.values()), {}, {}
        self.dates, self.times = times_in(plan)
        known = known_by(plan)
        self.known = lambda row: row[self.day] and (not known or any(row["totals"][name] for name in known))

    def time(self, name, moment, day):
        """What gold takes out of a date, for one of its columns."""
        names, language = TIMES[self.plan["language"]], self.plan["language"]
        role = next(role for role, (column, _) in names.items() if column == name)
        return {"start": day.replace(day=1), "weekday": DAYS[language][day.weekday()], "weekday_number": day.weekday() + 1, "season": month_of(day, language), "season_number": day.month, "hour": getattr(moment, "hour", 0)}[role]

    def having(self, column):
        """The rows of each value of a column: {value: [rows]}. With it, nobody has to look at all the rows each time."""
        if column not in self.lists:
            found = self.lists[column] = {}
            for row in self.rows:
                found.setdefault(row[column], []).append(row)
        return self.lists[column]

    def seen(self, where, without=()):
        """The rows that are seen: where says a value, or a condition, for some columns."""
        asked, rows, first = {name: value for name, value in where.items() if name not in without}, self.rows, None
        for name, value in asked.items():  # first, the column that leaves the fewest rows
            some = [row for day, inside in self.having(name).items() if value(day) for row in inside] if callable(value) else self.having(name).get(value, [])
            if first is None or len(some) < len(rows):
                rows, first = some, name
        for name, value in asked.items():
            if name != first:
                rows = [row for row in rows if (value(row[name]) if callable(value) else row[name] == value)]
        return rows

    def total(self, name, where):
        values = [value for row in self.seen(where) if (value := row["totals"][name]) is not None]
        return sum(values) if values else None

    def last(self, where, passed=False):
        """The last day that is seen, the same one for every group. passed: the last one before today."""
        groups = [name for name in where if name not in self.times]
        return max((row[self.day] for row in self.seen(where, groups) if self.known(row) and (not passed or row[self.day] < self.today)), default=None)

    @only_once
    def value(self, kpi, where=None):
        """What a KPI is for the rows that are seen: {"centro": "Cocina"}."""
        where = dict(where or {})
        if kpi["over"] == "year" and self.day:
            until = self.last(where)
            if until is None:
                return None
            where = {name: value for name, value in where.items() if name not in self.dates} | {self.day: lambda day: day is not None and datetime.date(until.year, 1, 1) <= day <= until}

        def work(node):
            if isinstance(node, ast.Name):
                return self.total(kpi["totals"][node.id], where)
            if isinstance(node, ast.Constant):
                return node.value
            if isinstance(node, ast.Call):
                return self.special(node.func.id, kpi["totals"][node.args[0].id], where)
            left, right = work(node.left), work(node.right)
            if isinstance(node.op, (ast.Add, ast.Sub)):
                if any(has_division(side) and value is None for side, value in ((node.left, left), (node.right, right))) or left is right is None:
                    return None
                return (left or 0) + (right or 0) * (1 if isinstance(node.op, ast.Add) else -1)
            if left is None or right is None or isinstance(node.op, ast.Div) and right == 0:
                return None
            return left / right if isinstance(node.op, ast.Div) else left * right
        if kpi["few"] and (work(kpi["few"][0]) or 0) < kpi["few"][1]:
            return None
        return work(kpi["tree"])

    def special(self, name, total, where):
        if not self.day:
            return self.total(total, where)
        if name == "last":
            last = self.last(where)
            return self.total(total, where | {self.day: lambda day, seen=where.get(self.day): day == last and (seen is None or (seen(day) if callable(seen) else seen == day))})
        if name == "mean":
            groups = [one for one in where if one not in self.times]
            days = len({row[self.day] for row in self.seen(where, groups) if row[self.day]})
            value = self.total(total, where)
            return value / days if value is not None and days else None
        if name == "past":
            return self.total(total, where | {self.day: lambda day, seen=where.get(self.day): day is not None and day < self.today and (seen is None or (seen(day) if callable(seen) else seen == day))})
        last, days = self.last({name: value for name, value in where.items() if name in self.dates}), [row[self.day] for row in self.rows if row[self.day]]
        if last is None:
            return None
        found = [row[self.day] for row in self.seen(where, self.times) if row[self.day] and row[self.day] <= last and (row["totals"][total] or 0) > 0]
        return (last - max(found, default=min(days) - datetime.timedelta(1))).days

    @only_once
    def two(self, kpi, where=None):
        """A KPI now and before, as the line under its card compares them: (the last day, now, before). None if it is not compared."""
        where = dict(where or {})
        last = self.last(where, has_passed(kpi)) if self.day and kpi["compare"] != "none" else None
        if last is None:
            return None
        months, rest = 12 if kpi["compare"] == "year" else 1, {name: value for name, value in where.items() if name not in self.dates}
        start = datetime.date(last.year, 1 if months == 12 else last.month, 1)
        whole = (last + datetime.timedelta(1)).day == 1
        until, before = back(last, months, whole), back(start, months)
        inside = lambda first, end: rest | {self.day: lambda day: day is not None and first <= day <= end}
        days = [day for day in self.having(self.day) if day]
        monthly = len(days) == len({(day.year, day.month) for day in days})
        old = self.value(kpi, inside(before, until)) if min(days) <= (back(before, 0, True) if monthly else before + datetime.timedelta(A_WEEK - 1)) else None
        return last, self.value(kpi, inside(start, last)), old

    def changes(self, kpi):
        """All the ways in which the model can write that line. It adds up its rows in another order, so 10393.5 can be 10393.4999 there, and be written with one less."""
        return {self.change(kpi, middle=both) for both in itertools.product((decimal.ROUND_HALF_UP, decimal.ROUND_HALF_DOWN), repeat=2)}

    def change(self, kpi, where=None, middle=(decimal.ROUND_HALF_UP,) * 2):
        """The line under the number of a card, as the model writes it. Empty if there is nothing to compare with."""
        language, where = self.plan["language"], dict(where or {})
        if kpi["few"] and self.value(kpi, where) is None:
            return SAID[language]["few"]
        said, year = SAID[language], kpi["compare"] == "year"
        if kpi["compare"] == "none":
            one = since_what(kpi)
            if not one and self.day:
                day = max(row[self.day] for row in self.rows if row[self.day])
                return said["until"].format(day=day.day, month=month_of(day, language), year=day.year)
            days = self.special("since", kpi["totals"][one], where) if one and self.day else None
            if days is None:
                return None
            day = self.last({name: value for name, value in where.items() if name in self.dates}) - datetime.timedelta(days)
            return said["one"].format(day=day.day, month=month_of(day, language), year=day.year) if day >= min(row[self.day] for row in self.rows if row[self.day]) else said["never"]
        found = self.two(kpi, where)
        if not found or None in found:
            return None
        last, new, old = found
        before, now = written(old, kpi["format"], language, middle[0]), written(new, kpi["format"], language, middle[1])
        way = "same" if before == now else "up" if new > old else "down"
        word = {"up": ("good", "bad"), "down": ("bad", "good"), None: ("more", "less")}[kpi["good"]][way == "down"]
        return said[way if year else f"{way} month"].format(word=said[word], year=last.year - 1, old=before, new=now, month=month_of(last, language), before=month_of(back(last, 1), language))

    def better(self, kpi, where=None):
        """1 if a KPI is better than before, -1 if it is worse, 0 if it is the same. None if there is nothing to compare with."""
        found = self.two(kpi, where)
        if not kpi["good"] or not found or None in found:
            return None
        _, new, old = found
        if written(new, kpi["format"], "en") == written(old, kpi["format"], "en"):  # as they are read
            return 0
        return 1 if (new > old) == (kpi["good"] == "up") else -1

    def sentence(self, one, where=None):
        """The line under the title of a piece, as the model writes it."""
        says, kpis, language = one["says"], one["kpis"], self.plan["language"]
        text = says["text"].replace("{what}", kpis[0]["name"])
        if "look" not in says:
            return text
        if says["look"] == "change":
            return ". ".join(filter(None, (text, self.change(kpis[0], where))))
        if says["look"] == "half":
            last, days = self.last(where or {}), max((row[self.day].day for row in self.rows if row[self.day]), default=0)
            return text + (says["half"].format(day=last.day) if last and days - last.day > MONTH_END else "")
        if says["look"] == "loss":
            steps = [self.value(kpi, where) or 0 for kpi in kpis]
            lost = [1 - after / before if before > 0 else None for before, after in zip(steps, steps[1:])]
            most = max((one for one in lost if one is not None), default=0)
            return text.format(before=kpis[lost.index(most)]["name"], after=kpis[lost.index(most) + 1]["name"], share=written(most, "0%", language)) if most > 0 else says["empty"]
        found = {}
        for row in self.seen(where or {}):
            found.setdefault(tuple(row[name] for name in says["by"]))
        for group in found:
            found[group] = self.value(kpis[0], {**(where or {}), **dict(zip(says["by"], group))})
        hours = hours_in(self.plan)
        name, number = lambda group: ", ".join(f"{one}:00" if column in hours else str(one) for column, one in zip(says["by"], group)), lambda value: written(value, kpis[0]["format"], language)
        first = lambda some, sign: min(some, key=lambda group: (sign * some[group], [str(one).lower() for one in group]), default=None)
        up, down = ({group: value for group, value in found.items() if value and value * sign > 0} for sign in (1, -1))
        if says["look"] == "ends":
            top, end = first(up, -1), first(down, 1)
            return text.format(up=name(top), plus=number(up[top]), down=name(end), minus=number(down[end])) if top and end else says["empty"]
        top = first({group: value for group, value in found.items() if value is not None}, 1) if says["look"] == "least" else first(up, -1)
        total = self.value(kpis[0], where)
        return text.format(who=name(top), value=number(found[top]), share=written(found[top] / total, "0%", language) if total else "") if top else says["empty"]

    def step(self, before, after, where=None):
        """How many are left of the ones of the step before, as the card of a path says it."""
        some, left = self.value(before, where), self.value(after, where)
        return SAID[self.plan["language"]]["step"].format(share=written(left / some, "0%", self.plan["language"])) if some and left is not None else None

    def period(self, words, where=None):
        """Which days are seen, as the top of the page says it."""
        days, language = [row[self.day] for row in self.seen(where or {}) if self.known(row)], self.plan["language"]
        parts = {f"{part}{number}": value for number, day in ((1, min(days)), (2, max(days))) for part, value in (("day", day.day), ("month", month_of(day, language)), ("year", day.year))} if days else {}
        return words + (SAID[language]["period"].format(**parts) if days else "")

    def shared(self, kpi, column, where=None):
        """A KPI for each value of a column, {value: number}. The ones that have nothing are not there."""
        found = {value: self.value(kpi, {**(where or {}), column: value}) for value in dict.fromkeys(row[column] for row in self.seen(where or {}))}
        return {value: number for value, number in found.items() if number is not None}


def has_division(tree):
    return any(isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div) for node in ast.walk(tree)) or any(isinstance(node, ast.Call) and node.func.id == "mean" for node in ast.walk(tree))


def back(day, months, whole=False):
    """The same day some months before, as EDATE does it: the 31st of March goes to the last one of February. whole: the last day of that month."""
    year, month = divmod(day.year * 12 + day.month - 1 - months, 12)
    after = datetime.date(year + (month == 11), (month + 1) % 12 + 1, 1)
    end = (after - datetime.timedelta(1)).day
    return datetime.date(year, month + 1, end if whole else min(day.day, end))
