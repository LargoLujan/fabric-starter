"""The approaches: what the people of an area (marketing, finance, safety at work...) need to know first, with its KPIs and a page that has its own shape.

focus.json has them. Each one says which columns it looks for, which totals and KPIs come out of them, and how its page is arranged. This file finds those columns in a project, says which KPIs
its data can give and what is missing for the others, adds to the plan what the approach needs, and works out every KPI twice: in DAX, for the model, and here, to check the model and to draw
the page before it exists.

A KPI is a formula with totals, such as "lost_time * 1000000 / hours". It can also have:

  last(x)    x on the last day that is seen: the people who work here, the stock. Its days are not added up
  mean(x)    x shared out among the days that have data
  since(x)   how many days have gone by since the last one that had x
  past(x)    x, only of the days that are over: what was for tomorrow is not late yet

It asks Fabric nothing, and it never prints the content of a row.
"""
import ast
import datetime
import decimal
import json
import pathlib
import re
import unicodedata

import definitions
import sources

ALL = json.loads((pathlib.Path(__file__).parent.parent / "focus.json").read_text(encoding="utf-8"))
SPECIAL = ("last", "mean", "since", "past")
A_WEEK = 7  # a month, or a year, is only compared with the one before if the data reaches its first week
OWN = "own"  # the id of a KPI that the person wrote
TIMES = {  # the columns that gold makes from the date, when an approach asks for them: how they are called there and in the model
    "en": {"weekday": ("weekday", "Day of the week"), "weekday_number": ("weekday_number", "Day of the week (number)"), "hour": ("hour_of_day", "Hour")},
    "es": {"weekday": ("dia_semana", "Día de la semana"), "weekday_number": ("dia_semana_numero", "Día de la semana (número)"), "hour": ("hora_del_dia", "Hora")},
}
MONTHS = {"en": "JanFebMarAprMayJunJulAugSepOctNovDec", "es": "enefebmarabrmayjunjulagosepoctnovdic"}  # written here, and not asked to FORMAT: some computers put a dot after the month, and others do not
DAYS = {"en": ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"), "es": ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")}
SAID = {  # how a formula is read
    "en": {"last": "{0} on the last day", "mean": "{0} ÷ days with data", "since": "days since the last one of {0}", "past": "{0} of the days that are over", "year": "since January 1",
           "up": "▲ {word} than in {year}: {old}", "down": "▼ {word} than in {year}: {old}", "same": "= The same as in {year}: {old}", "up month": "▲ {word}: {before} {old} → {month} {new}", "down month": "▼ {word}: {before} {old} → {month} {new}", "same month": "= The same: {before} {old} → {month} {new}",
           "good": "Better", "bad": "Worse", "more": "More", "less": "Less", "one": "The last one, on {month} {day}, {year}", "never": "None in this data"},
    "es": {"last": "{0} del último día", "mean": "{0} ÷ días con datos", "since": "días desde el último de {0}", "past": "{0} de los días que ya han pasado", "year": "desde el 1 de enero",
           "up": "▲ {word} que en {year}: {old}", "down": "▼ {word} que en {year}: {old}", "same": "= Igual que en {year}: {old}", "up month": "▲ {word}: {before} {old} → {month} {new}", "down month": "▼ {word}: {before} {old} → {month} {new}", "same month": "= Igual: {before} {old} → {month} {new}",
           "good": "Mejor", "bad": "Peor", "more": "Más", "less": "Menos", "one": "El último, el {day} {month} {year}", "never": "Ninguno en estos datos"},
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
    return kind in {"number": ("integer", "decimal"), "date": ("date", "datetime"), "group": ("text", "integer")}[role["is"]]


def find(approach, plan, given=None):
    """The column of each role: {"place": "centro"}. given: what the person says of one of them, which wins. A column has only one role, the one that its name explains best."""
    columns, given = sources.all_columns(plan), given or {}
    options = []
    for order, (name, role) in enumerate(approach["roles"].items()):
        for column, about in columns.items():
            if name in given or not can_be(role, about["type"]):
                continue
            score = max(match(phrase, words_of(one)) for phrase in named(role) for one in {column, about.get("original", column)})
            if score >= 0.4:
                options.append((-score, order, name, column))
    found = {name: column for name, column in given.items() if column}
    for _, _, name, column in sorted(options):
        if name not in found and column not in found.values():
            found[name] = column
    if "date" in approach["roles"] and "date" not in given:  # the project already said which date its report goes by
        if day := next((name for name in plan["gold"]["by"] if columns.get(name, {}).get("type") in ("date", "datetime")), None):
            found = {name: column for name, column in found.items() if column != day} | {"date": day}
    return found


def rows_of(plan):
    """The rows that gold adds up, joined and clean, if the data is in files on this computer. None if it is not. It is only for counting, and for the names of the groups."""
    if plan["source"] in ("fabric", "connection"):
        return None
    tables = {name: sources.clean(spec["from"], spec) for name, spec in plan["tables"].items()}
    rows = tables[plan["gold"]["main"]]
    for join in plan["gold"]["joins"]:
        found = {row[join["lookup_column"]]: row for row in tables[join["table"]]}
        rows = [{**found.get(row.get(join["main_column"]), {}), **row} for row in rows]
    return rows


def values_of(approach, found, rows):
    """What each value of a column means, for the roles that need it: {"kind": {"lost": ["Con baja"]}}. A value with none of the words is left out, and is said."""
    known = {}
    for name, column in found.items():
        meanings = approach["roles"].get(name, {}).get("values")
        if not meanings or rows is None:
            continue
        known[name] = {meaning: [] for meaning in meanings}
        for value in sorted({str(row[column]) for row in rows if row.get(column) is not None})[:200]:
            best = max(((match(phrase, words_of(value)), meaning) for meaning, phrases in meanings.items() for phrase in phrases), default=(0, None))
            if best[0] >= 0.4:
                known[name][best[1]].append(value)
    return known


def filled(recipe, found, values):
    """A recipe of a total with the columns of the project: "1 if kind == 'lost' else 0" -> "1 if tipo == 'Con baja' else 0". None if something that it needs is not there. "rows" counts them, and
    "rows unless hours" too, but only if there is no column of hours: with one, there are rows in which nothing happened."""
    if recipe.startswith("rows"):
        return None if recipe.partition(" unless ")[2] in found else True
    tree, missing = ast.parse(recipe, mode="eval"), []

    class Fill(ast.NodeTransformer):
        def visit_Compare(self, node):
            meanings = values.get(node.left.id) if isinstance(node.left, ast.Name) else None
            asked = [one.value for one in ast.walk(node.comparators[0]) if isinstance(one, ast.Constant) and isinstance(one.value, str)]
            if not asked:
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
            if node.id not in found:
                missing.append(node.id)
                return node
            return ast.Name(found[node.id], ast.Load())

        def visit_Call(self, node):  # days(a, b): its name is not a column
            node.args = [self.visit(one) for one in node.args]
            return node

    filled_in = Fill().visit(tree)
    return None if missing else ast.unparse(filled_in)


def recipe_of(approach, total, found, values):
    """The first recipe of a total that the project can do, already with its columns."""
    return next((done for one in approach["totals"][total]["from"] if (done := filled(one, found, values))), None)


def missing_for(approach, total, found):
    """The roles that the simplest recipe of a total still needs, to say it to the person."""
    asked = [[one.id for one in ast.walk(ast.parse(recipe, mode="eval")) if isinstance(one, ast.Name) and one.id in approach["roles"]] for recipe in approach["totals"][total]["from"] if not recipe.startswith("rows")]
    return min(([one for one in dict.fromkeys(roles) if one not in found] or roles[-1:] for roles in asked), key=len, default=[])


def possible(approach, plan, given=None, rows=None):
    """What this project can answer with an approach: the columns, the totals and the KPIs that come out of them, and what each of the other ones needs."""
    language = plan["language"]
    found = find(approach, plan, {name: value for name, value in (given or {}).items() if name in approach["roles"]})
    values = values_of(approach, found, rows)
    sums = {name: recipe_of(approach, name, found, values) for name in approach["totals"]} | {name: value for name, value in (given or {}).items() if name in approach["totals"]}
    done, missing = [], {}
    for name, one in approach["kpis"].items():
        needed = [*totals_in(formula_of(one, language)), *one.get("needs", [])]
        lacks = [role for total in needed if not sums[total] for role in missing_for(approach, total, found)]
        lacks += ["date"] if asks_for_days(one, language) and "date" not in found else []
        if lacks or any(not sums[total] for total in needed):
            missing[name] = list(dict.fromkeys(lacks))
        else:
            done.append(name)
    return {"found": found, "values": values, "totals": {name: one for name, one in sums.items() if one}, "kpis": done, "missing": missing}


def ranking(plan, rows=None):
    """The approaches that this project can have, the one that fits best first: [(id, what it can do)]. The first KPIs of an approach weigh more, because they are the ones that it is for."""
    found = []
    for name, approach in ALL.items():
        able, order = possible(approach, plan, rows=rows), list(approach["kpis"])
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


def totals_in(formula):
    """The totals that a formula needs, in its order and each one once."""
    inside = lambda node: [node.id] if isinstance(node, ast.Name) else inside(node.args[0]) if isinstance(node, ast.Call) else inside(node.left) + inside(node.right) if isinstance(node, ast.BinOp) else []
    return list(dict.fromkeys(inside(read(formula))))


def specials_in(formula):
    """Which of last, mean, since and past a formula has. It can be already understood."""
    return [node.func.id for node in ast.walk(read(formula) if isinstance(formula, str) else formula) if isinstance(node, ast.Call)]


def asks_for_days(kpi, language):
    return bool(specials_in(formula_of(kpi, language))) or kpi.get("over") == "year"


def in_words(plan, kpi):
    """A formula as a person reads it, with the names of their totals: Accidentes con baja × 1.000.000 ÷ Horas trabajadas."""
    said, thousands = SAID[plan["language"]], {"en": ",", "es": "."}[plan["language"]]

    def write(node, inside=False):
        if isinstance(node, ast.Name):
            return kpi["totals"][node.id]
        if isinstance(node, ast.Constant):
            return f"{node.value:,}".replace(",", thousands) if isinstance(node.value, int) else str(node.value).replace(".", {"en": ".", "es": ","}[plan["language"]])
        if isinstance(node, ast.Call):
            return said[node.func.id].format(write(node.args[0]))
        sign = {ast.Add: "+", ast.Sub: "−", ast.Mult: "×", ast.Div: "÷"}[type(node.op)]
        weak = isinstance(node.op, (ast.Add, ast.Sub))
        text = f"{write(node.left, not weak)} {sign} {write(node.right, not weak or isinstance(node.op, ast.Sub))}"
        return f"({text})" if inside and weak else text
    text = write(kpi["tree"])
    return f"{text}, {said['year']}" if kpi["over"] == "year" else text


# ---------------------------------------------------------------- what the plan says

def approach_of(plan):
    """The approach of a plan. None if it has none: then its report is the usual one."""
    return ALL.get((plan.get("focus") or {}).get("id"))


def called(name):
    """The id of an approach, by its id or by its name in any of the two languages. None if there is no one with that name."""
    asked = " ".join(words_of(name))
    return next((one for one, about in ALL.items() if asked in (" ".join(words_of(one)), *(" ".join(words_of(about[language]["name"])) for language in ("en", "es")))), None)


def format_of(kpi, language):
    """How the number of a KPI is written: as a percentage, or with the decimals that it says, which can be others in each language."""
    digits = kpi.get("digits", 0)
    digits = digits[language] if isinstance(digits, dict) else digits
    return "0.0%" if kpi.get("percent") else "#,0" + ("." + "0" * digits if digits else "")


def written(value, form, language):
    """A number as the model writes it, with the marks of the language: 18.751,90. It rounds as FORMAT does in DAX, where 2.5 is 3."""
    digits = len(form.rstrip("%").partition(".")[2])
    number = decimal.Decimal(f"{value * (100 if form.endswith('%') else 1):.15g}").quantize(decimal.Decimal(1).scaleb(-digits), decimal.ROUND_HALF_UP)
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
        one = asked if own else approach["kpis"][asked["id"]]
        texts = {"name": asked.get("name"), "unit": "", "asks": "", "beware": ""} | ({} if own else one[language])
        formula = formula_of(one, language)
        names = own_names(plan) if own else focus["totals"]
        tree = read(formula, names)
        total = names[tree.id] if isinstance(tree, ast.Name) and one.get("over") != "year" else None  # a KPI that is a total as it is has no measure of its own
        kpi = {"id": asked["id"], "tree": tree, "totals": {name: names[name] for name in totals_in(formula)}, "over": one.get("over"), "good": one.get("good"), "compare": one.get("compare", one.get("over") or "month"),
               "target": asked.get("target"), "source": one.get("source", []), "made": not total, **texts}
        kpi["name"] = texts["name"] or total
        kpi["measure"] = total or kpi["name"]
        kpi["format"] = definitions.number_format(plan, measures[total]) if total else format_of(one, language)
        if set(specials_in(formula)) & {"since", "past"} or not day_of(plan):
            kpi["compare"] = "none"
        found.append(kpi)
    return found


def numbers(plan):
    """All that a page can show, {id: KPI}: the KPIs of the plan and, as if they were one, the totals that the approach knows."""
    measures, found = {measure["name"]: measure for measure in plan["gold"]["measures"]}, {kpi["id"]: kpi for kpi in kpis(plan) if kpi["id"] != OWN}
    for one, name in plan["focus"].get("totals", {}).items():
        if name in measures and one not in found:
            found[one] = {"id": one, "tree": read(one), "totals": {one: name}, "over": None, "good": None, "compare": "month", "target": None, "source": [], "made": False, "name": name, "unit": "", "asks": "", "beware": "", "measure": name,
                          "format": definitions.number_format(plan, measures[name])}
    return found


def own_names(plan):
    """How the totals of the project are called in a formula that the person writes: 'Líneas de venta' is lineas_de_venta."""
    return {sources.safe_name(measure["name"]): measure["name"] for measure in plan["gold"]["measures"]}


def day_of(plan):
    """The column of gold with the date. None if there is none."""
    kinds = sources.all_columns(plan)
    return next((name for name in plan["gold"]["by"] if kinds.get(name, {}).get("type") in ("date", "datetime")), None)


def time_columns(plan):
    """The columns that gold makes from the date for an approach: {column: (its name in the model, type, how Spark works it out, the one that gives its order)}. Nothing without an approach."""
    focus, day, language = plan.get("focus") or {}, day_of(plan), plan["language"]
    if not day:
        return {}
    names, found = TIMES[language], {}
    if focus.get("with", {}).get("weekday"):
        week, number = names["weekday"], names["weekday_number"]
        found[week[0]] = (week[1], "text", f"element_at(array({', '.join(repr(one) for one in DAYS[language])}), weekday(to_date(`{day}`)) + 1)", number[0])
        found[number[0]] = (number[1], "integer", f"weekday(to_date(`{day}`)) + 1", None)
    if focus.get("with", {}).get("hour") is True:
        found[names["hour"][0]] = (names["hour"][1], "integer", f"hour(`{day}`)", None)
    return found


def column_of(plan, role):
    """The column of gold of something that a page asks for: "place", "month", "day", "weekday" or "hour". None if this project does not have it."""
    asked, names = plan["focus"].get("with", {}).get(role), TIMES[plan["language"]]
    if role in ("day", "month"):
        return day_of(plan) and (day_of(plan) if role == "day" else definitions.TEXTS[plan["language"]]["month"])
    if asked is True:
        return names[role][0] if day_of(plan) else None
    return asked if asked in plan["gold"]["by"] else None


def groups_in(tree):
    """The roles that a page shares the numbers out by, and the times that gold has to make for it."""
    if "piece" in tree:
        return [role for part in ("by", "rows", "columns", "series") for role in tree.get(part, [])]
    return [role for _, one in tree.get("across") or tree.get("down") for role in groups_in(one)]


def shown(approach, able):
    """The KPIs that the page of an approach has room for, from the ones that a project can have: the first ones in its cards, and the ones that the other pieces show."""
    def inside(tree):
        if "piece" not in tree:
            return [one for _, part in tree.get("across") or tree.get("down") for one in inside(part)]
        if tree["piece"] == "cards":
            return [one for one in able["kpis"] if one not in tree.get("without", [])][:tree["most"]]
        return [one for one in tree.get("all", tree.get("of", [])) if one in able["kpis"]][:None if "all" in tree else 1]
    found = inside(approach["page"])
    return [one for one in able["kpis"] if one in found]


def add(plan, name, able, targets=None, only=None, own=None, most=3):
    """Put an approach in a plan: its groups, the totals that it needs and are not there, and its KPIs, which are the ones that its page has room for if nobody chose them. What the person already had
    stays, with its name. able: what possible() said."""
    approach, language, gold = ALL[name], plan["language"], plan["gold"]
    chosen = [one for one in able["kpis"] if one in only] if only else shown(approach, able)
    needed = [one for one in approach["totals"] if one in able["totals"] and (any(one in totals_in(formula_of(approach["kpis"][kpi], language)) for kpi in chosen) or one in totals_of_page(approach["page"]))]
    names, taken = {}, {measure["name"]: measure for measure in gold["measures"]}
    for one in needed:
        what = {"count": True} if able["totals"][one] is True else {"sum": able["totals"][one]}
        same = next((measure["name"] for measure in gold["measures"] if {key: value for key, value in measure.items() if key != "name"} == what), None)
        if not same and approach["totals"][one][language] not in taken:
            gold["measures"].append({"name": approach["totals"][one][language], **what})
            taken[approach["totals"][one][language]] = gold["measures"][-1]
        names[one] = same or approach["totals"][one][language]
    columns, asked = sources.all_columns(plan), list(dict.fromkeys(groups_in(approach["page"])))
    where, groups = {}, 0
    if "date" in able["found"] and able["found"]["date"] not in gold["by"]:
        gold["by"].insert(0, able["found"]["date"])
    for role in asked:
        if role == "weekday" or role == "hour" and "hour" not in able["found"]:
            if day_of(plan) and (role == "weekday" or columns[day_of(plan)]["type"] == "datetime"):
                where[role] = True
        elif role in able["found"] and (able["found"][role] in gold["by"] or groups < most):
            where[role] = able["found"][role]
            if where[role] not in gold["by"]:
                gold["by"].append(where[role])
                groups += 1
    plan["focus"] = {"id": name, "with": where, "totals": names, "kpis": [{"id": one, **({"target": targets[one]} if one in (targets or {}) else {})} for one in chosen] + (own or [])}
    return plan


def totals_of_page(tree):
    """The totals that the pieces of a page show by themselves: the steps of a funnel, the income and the expenses."""
    if "piece" in tree:
        return [one for part in ("of", "all", "size") for one in tree.get(part, [])]
    return [one for _, part in tree.get("across") or tree.get("down") for one in totals_of_page(part)]


def wrong(plan):
    """What is wrong with the approach of a plan, in one line each. The rest of the plan has to be right already."""
    focus = plan["focus"]
    if not isinstance(focus, dict) or focus.get("id") not in ALL:
        return [f"focus.id has to be one of these: {', '.join(ALL)}."]
    approach, names, problems = ALL[focus["id"]], [measure["name"] for measure in plan["gold"]["measures"]], []
    problems += [f"focus.totals says that {total!r} is '{name}', and gold has no total with that name." for total, name in focus.get("totals", {}).items() if name not in names]
    problems += [f"focus.with says that {role!r} is '{column}', which is not in gold.by." for role, column in focus.get("with", {}).items() if column is not True and column not in plan["gold"]["by"]]
    for asked in focus.get("kpis") or []:
        if asked.get("id") not in (OWN, *approach["kpis"]):
            problems.append(f"The KPI {asked.get('id')!r} is not one of this approach: {', '.join(approach['kpis'])}. One of their own has the id \"{OWN}\", a name and a formula.")
            continue
        try:
            read(asked.get("formula", "") if asked["id"] == OWN else formula_of(approach["kpis"][asked["id"]], plan["language"]), own_names(plan) if asked["id"] == OWN else focus.get("totals", {}))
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
            month, week = definitions.TEXTS[plan["language"]]["month"], [name for name in time_columns(plan) if name != TIMES[plan["language"]]["hour"][0]]
            self.dates = f"{self.day}, {definitions.dax_column(plan, month)}"  # what says which days are seen
            self.times = ", ".join([self.dates, *(definitions.dax_column(plan, name) for name in week)])
            self.last = f"CALCULATE(MAX({self.day}), ALLEXCEPT({self.table}, {self.times}))"  # the last day that is seen, the same one for every group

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
        text = "\n".join([*(f"VAR __{number} = {one}" for number, one in enumerate(before, 1)), f"RETURN {text}"]) if before else text
        if kpi["over"] == "year" and self.day:
            inside = text if not before else "(\n" + "\n".join("    " + line for line in text.splitlines()) + "\n)"
            text = f"VAR __until = {self.last}\nRETURN CALCULATE({inside}, REMOVEFILTERS({self.dates}), {self.day} >= DATE(YEAR(__until), 1, 1) && {self.day} <= __until)"
        return text

    def special(self, name, total, one, kpi):
        """What looks at the days one by one."""
        if not self.day:
            return total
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
        return [f"VAR __last = {self.last}", f"VAR __from = {start}",
                f"VAR __until = IF(__last = EOMONTH(__last, 0), EOMONTH(__last, -{months}), EDATE(__last, -{months}))",
                f"VAR __new = {inside('__from', '__last')}",
                f"VAR __old = IF(CALCULATE(MIN({self.day}), ALL({self.table})) <= EDATE(__from, -{months}) + {A_WEEK - 1}, {inside(f'EDATE(__from, -{months})', '__until')})"]

    def written(self, value, form):
        return f'FORMAT({value}, "{form}", {self.culture})'

    def month(self, day):
        return f'MID("{MONTHS[self.plan["language"]]}", 3 * MONTH({day}) - 2, 3)'

    def change(self, kpi):
        """The line under the number of a card: ▼ Better than in 2025: 15.3. It is empty if there is nothing to compare with. For the days since something, the day of the last one."""
        said, year = SAID[self.plan["language"]], kpi["compare"] == "year"
        if kpi["compare"] == "none":
            one = next(node.args[0].id for node in ast.walk(kpi["tree"]) if isinstance(node, ast.Call) and node.func.id == "since")
            day = joined(said["one"], {"day": "DAY(__one)", "month": self.month("__one"), "year": "YEAR(__one)"})
            return "\n".join([*self.latest(kpi, one), f'RETURN IF(ISBLANK(__one), "{said["never"]}", {day})'])
        words = {"up": ("good", "bad"), "down": ("bad", "good"), None: ("more", "less")}[kpi["good"]]  # for each way it can go
        parts = {"year": "YEAR(__from) - 1", "old": self.written("__old", kpi["format"]), "new": self.written("__new", kpi["format"]), "month": self.month("__last"), "before": self.month("EDATE(__last, -1)")}
        lines = [joined(said[way if year else f"{way} month"].replace("{word}", said.get(word, "")), parts) for way, word in (("up", words[0]), ("down", words[1]), ("same", None))]
        return "\n".join([*self.two(kpi), f"RETURN IF(NOT ISBLANK(__new) && NOT ISBLANK(__old), SWITCH(SIGN(ROUND(__new - __old, 6)), 1, {lines[0]}, -1, {lines[1]}, {lines[2]}))"])

    def better(self, kpi):
        """1 if it is better than before, -1 if it is worse, and 0 if it is the same: it gives its color to that line."""
        sign = "" if kpi["good"] == "up" else "-"
        return "\n".join([*self.two(kpi), f"RETURN IF(NOT ISBLANK(__new) && NOT ISBLANK(__old), {sign}SIGN(ROUND(__new - __old, 6)))"])

    def sentence(self, one):
        """The line under the title of a piece, with what has to be looked for in the data: where there is most, or in which step most are lost. If there is nothing, only what the piece shows."""
        says, kpis = one["says"], one["kpis"]
        text, empty = says["text"].replace("{what}", kpis[0]["name"]), definitions.dax_value("text", says["empty"])
        if says["look"] == "loss":
            steps = [f"VAR __{number} = [{kpi['measure']}]" for number, kpi in enumerate(kpis, 1)]
            lost = [f"VAR __lost{number} = IF(__{number} > 0, 1 - DIVIDE(__{number + 1}, __{number}))" for number in range(1, len(kpis))]
            most = f"VAR __most = MAXX({{{', '.join(f'__lost{number}' for number in range(1, len(kpis)))}}}, [Value])"
            named = lambda first: "SWITCH(__most, " + ", ".join(f"__lost{number}, {definitions.dax_value('text', kpis[number - 1 if first else number]['name'])}" for number in range(1, len(kpis))) + ")"
            return "\n".join([*steps, *lost, most, f"RETURN IF(__most > 0, {joined(text, {'before': named(True), 'after': named(False), 'share': self.written('__most', '0%')})}, {empty})"])
        columns = [definitions.dax_column(self.plan, name) for name in one["says"]["by"]]
        who = ' & ", " & '.join(f"MAXX(__top, {column})" for column in columns)
        parts = {"who": who, "value": self.written("MAXX(__top, [@n])", kpis[0]["format"]), "share": self.written(f"DIVIDE(MAXX(__top, [@n]), [{kpis[0]['measure']}])", "0%")}
        return "\n".join([f'VAR __all = ADDCOLUMNS(SUMMARIZE({self.table}, {", ".join(columns)}), "@n", [{kpis[0]["measure"]}])',
                          f"VAR __top = TOPN(1, FILTER(__all, [@n] > 0), [@n], DESC, {', '.join(f'{column}, ASC' for column in columns)})",
                          f"RETURN IF(ISEMPTY(__top), {empty}, {joined(text, parts)})"])


def joined(text, parts):
    """A text with places to fill, as DAX puts it together: "The last one, on " & DAY(__one)."""
    return " & ".join(parts[one] if number % 2 else '"' + one.replace('"', '""') + '"' for number, one in enumerate(re.split(r"\{(\w+)\}", text)) if one)


# ---------------------------------------------------------------- the same KPIs, worked out here

class Numbers:
    """The KPIs of a plan worked out on this computer, with the rows of its files, in the same way as the model: an empty one is not a zero."""

    def __init__(self, plan, rows, today=None):
        self.plan, self.today, gold = plan, today or datetime.date.today(), plan["gold"]
        columns, self.day, language = sources.all_columns(plan), day_of(plan), plan["language"]
        texts = definitions.TEXTS[language]
        trees = {measure["name"]: sources.parse(measure["sum"], columns) for measure in gold["measures"] if "sum" in measure}
        times, hour = time_columns(plan), TIMES[language]["hour"][0]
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
                for name, (_, _, _, order) in times.items():
                    one[name] = None if day is None else row[self.day].hour if name == hour else DAYS[language][day.weekday()] if order else day.weekday() + 1
            totals = added.setdefault(tuple(one.values()), {**one, "totals": dict.fromkeys(measure["name"] for measure in gold["measures"])})["totals"]
            for measure in gold["measures"]:
                value = 1 if "count" in measure else sources.value_of(trees[measure["name"]], row)
                if value is not None:
                    totals[measure["name"]] = (totals[measure["name"]] or 0) + value
        self.rows, self.by_day = list(added.values()), {}
        for row in self.rows if self.day else []:
            self.by_day.setdefault(row[self.day], []).append(row)
        self.dates = [name for name in (self.day, texts["month"]) if self.day]  # what says which days are seen
        self.times = self.dates + [name for name in time_columns(plan) if name != TIMES[language]["hour"][0]] if self.day else []

    def seen(self, where, without=()):
        """The rows that are seen: where says a value, or a condition, for some columns."""
        asked, rows = {name: value for name, value in where.items() if name not in without}, self.rows
        if self.day in asked:  # only the days have conditions, and it is faster to look at each day once than at each row
            value = asked.pop(self.day)
            rows = [row for day, some in self.by_day.items() if (value(day) if callable(value) else day == value) for row in some]
        for name, value in asked.items():
            rows = [row for row in rows if row[name] == value]
        return rows

    def total(self, name, where):
        values = [value for row in self.seen(where) if (value := row["totals"][name]) is not None]
        return sum(values) if values else None

    def last(self, where):
        """The last day that is seen, the same one for every group."""
        groups = [name for name in where if name not in self.times]
        return max((row[self.day] for row in self.seen(where, groups) if row[self.day]), default=None)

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

    def two(self, kpi, where=None):
        """A KPI now and before, as the line under its card compares them: (the last day, now, before). None if it is not compared."""
        where = dict(where or {})
        last = self.last(where) if self.day and kpi["compare"] != "none" else None
        if last is None:
            return None
        months, rest = 12 if kpi["compare"] == "year" else 1, {name: value for name, value in where.items() if name not in self.dates}
        start = datetime.date(last.year, 1 if months == 12 else last.month, 1)
        whole = (last + datetime.timedelta(1)).day == 1
        until, before = back(last, months, whole), back(start, months)
        inside = lambda first, end: rest | {self.day: lambda day: day is not None and first <= day <= end}
        first = min(row[self.day] for row in self.rows if row[self.day])
        old = self.value(kpi, inside(before, until)) if first <= before + datetime.timedelta(A_WEEK - 1) else None
        return last, self.value(kpi, inside(start, last)), old

    def change(self, kpi, where=None):
        """The line under the number of a card, as the model writes it. Empty if there is nothing to compare with."""
        language, where = self.plan["language"], dict(where or {})
        said, year = SAID[language], kpi["compare"] == "year"
        if kpi["compare"] == "none":
            one = next(node.args[0].id for node in ast.walk(kpi["tree"]) if isinstance(node, ast.Call) and node.func.id == "since")
            days = self.special("since", kpi["totals"][one], where)
            if days is None:
                return None
            day = self.last({name: value for name, value in where.items() if name in self.dates}) - datetime.timedelta(days)
            return said["one"].format(day=day.day, month=month_of(day, language), year=day.year) if day >= min(row[self.day] for row in self.rows if row[self.day]) else said["never"]
        found = self.two(kpi, where)
        if not found or None in found:
            return None
        last, new, old = found
        change = round(new - old, 6)
        way = "up" if change > 0 else "down" if change < 0 else "same"
        word = {"up": ("good", "bad"), "down": ("bad", "good"), None: ("more", "less")}[kpi["good"]][way == "down"]
        return said[way if year else f"{way} month"].format(word=said[word], year=last.year - 1, old=written(old, kpi["format"], language), new=written(new, kpi["format"], language), month=month_of(last, language), before=month_of(back(last, 1), language))

    def better(self, kpi, where=None):
        """1 if a KPI is better than before, -1 if it is worse, 0 if it is the same. None if there is nothing to compare with."""
        found = self.two(kpi, where)
        if not kpi["good"] or not found or None in found:
            return None
        change = round(found[1] - found[2], 6)
        return (change > 0) - (change < 0) if kpi["good"] == "up" else (change < 0) - (change > 0)

    def sentence(self, one, where=None):
        """The line under the title of a piece, as the model writes it."""
        says, kpis, language = one["says"], one["kpis"], self.plan["language"]
        text = says["text"].replace("{what}", kpis[0]["name"])
        if "look" not in says:
            return text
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
        found = {group: value for group, value in found.items() if value and value > 0}
        if not found:
            return says["empty"]
        first = min(found, key=lambda group: (-found[group], [str(one).lower() for one in group]))
        total = self.value(kpis[0], where)
        return text.format(who=", ".join(map(str, first)), value=written(found[first], kpis[0]["format"], language), share=written(found[first] / total, "0%", language) if total else "")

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
