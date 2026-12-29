"""The approaches as a person reads them: which ones fit their data, which KPIs come out of it and how each one is worked out, what they have to say before it goes in the plan, and, once it is in Fabric, if the
model says the same as their files. What the person reads goes in the language of the project. What is for Claude goes in English, with ASK, NOTE and Next.
"""
import copy
import datetime
import pathlib
import re

import definitions
import focus
import focus_page
import sources
import style
from fabric import api, stop

FEW = 20  # with more different values than these in a column that nobody understood, it is a text that somebody writes, and not a list to choose from
SHOWN = 8  # how many of them are said
NUMBER_OF = {"id", "cod", "code", "codigo", "ref", "reference", "referencia", "uuid", "guid", "n", "no", "nr", "num", "numero", "number", "of", "the", "de", "del", "la", "el"}  # what goes beside the name of a thing, in the column that says which one it is
FITS, ENOUGH = 4, 3  # the approaches that go in the table, and the KPIs that each one needs to be there. The rest, only with their name
ONE_KIND = ("currency", "currency code", "account currency", "moneda", "divisa", "codigo de moneda", "tipo de moneda", "moneda de la cuenta", "result indicator", "indicador de resultado", "result type", "tipo de resultado")  # if one of these columns has two different things, the amounts beside it cannot be added up together
WORDS = {
    "en": {"title": "APPROACHES THAT FIT THIS DATA", "head": "| Approach | What it is for | KPIs that come out of this data | What the others need |", "of": "{} of {}: {}", "all": "Nothing: they all come out", "also": "With fewer KPIs, also: {}.",
           "usual": "Or none of them: the usual report, with your own totals.", "nothing": "No approach fits these columns well. The usual report shows any total: tell me what you want to know.",
           "approach": "APPROACH: {}", "kpis": "| KPI | What it answers | How it is worked out | Keep in mind |", "asked": " (only if you ask for it)", "totals": "What is added up to get them:", "count": "number of rows",
           "columns": "What I have understood from your columns:", "is": "**{}** is {}", "unused": "**{}** is {}. I do not use it", "lacks": "What the other KPIs need:", "need": "**{}**: {}", "whole": "each day with its whole list, and not only what happened that day",
           "chosen": "**Approach of the report**: {}. Its KPIs: {}. {}. Style: {}", "kpi": "**{}** = {}", "target": ". Target: {}", "page": "A page with the KPIs and their charts, and another one that says how to read each number",
           "now": "WHAT EACH KPI SAYS", "said": "| KPI | Now | Beside before |"},
    "es": {"title": "ENFOQUES QUE ENCAJAN CON ESTOS DATOS", "head": "| Enfoque | Para qué sirve | KPIs que salen de tus datos | Lo que falta para los demás |", "of": "{} de {}: {}", "all": "Nada: salen todos", "also": "Con menos KPIs, también: {}.",
           "usual": "O ninguno: el informe de siempre, con tus propios totales.", "nothing": "Ningún enfoque encaja bien con estas columnas. El informe de siempre enseña cualquier total: dime qué quieres saber.",
           "approach": "ENFOQUE: {}", "kpis": "| KPI | Qué contesta | Cómo se calcula | Ten en cuenta |", "asked": " (solo si lo pides)", "totals": "Lo que se suma para sacarlos:", "count": "número de filas",
           "columns": "Lo que he entendido de tus columnas:", "is": "**{}** es {}", "unused": "**{}** es {}. No la uso", "lacks": "Lo que necesitan los demás KPIs:", "need": "**{}**: {}", "whole": "que cada día traiga la lista entera, y no solo lo que pasó ese día",
           "chosen": "**Enfoque del informe**: {}. Sus KPIs: {}. {}. Estilo: {}", "kpi": "**{}** = {}", "target": ". Objetivo: {}", "page": "Una página con los KPIs y sus gráficos, y otra que explica cómo se lee cada número",
           "now": "LO QUE DICE CADA KPI", "said": "| KPI | Ahora | Comparado con antes |"},
}


def words_in(plan):
    return WORDS[plan["language"] if plan["language"] in WORDS else "en"]


def name_of(plan, one):
    """The name of an approach, in the language of the project."""
    return focus.ALL[one][plan["language"]]["name"]


# ---------------------------------------------------------------- what there is to choose

def lacking(plan, approach, able):
    """What the KPIs that do not come out need, in words, the ones that need the same together: [("Margen bruto %, Devoluciones %", "el coste")]."""
    words, lang, together = words_in(plan), plan["language"], {}
    for kpi, roles in able["missing"].items():
        together.setdefault(tuple(roles), []).append(approach["kpis"][kpi][lang]["name"])
    named = lambda role: words["whole"] if role == focus.WHOLE else approach["roles"][role][lang]["name"]
    return [(", ".join(names), definitions.listed([*map(named, roles)], definitions.SAYS[lang]["and"])) for roles, names in together.items()]


def fitting(plan, rows):
    """The approaches that have something to say with this data, the best one first: (the ones to show, the others). Each one with what it gives."""
    fits = focus.ranking(plan, rows)
    first = [(name, able) for name, able in fits if len(able["kpis"]) >= ENOUGH][:FITS] or fits[:1]
    return first, [(name, able) for name, able in fits if name not in dict(first)]


def table(plan, rows, again="kpis"):
    """The approaches that fit, side by side: what each one is for, and how much of it this data gives. again: the command that shows one of them, with --focus."""
    words, lang, (first, rest) = words_in(plan), plan["language"], fitting(plan, rows)
    if not first:
        print(f"\n{words['nothing']}")
        return
    print(f"\n{words['title']}\n\n{words['head']}\n|---|---|---|---|")
    for name, able in first:
        approach = focus.ALL[name]
        lacks = "; ".join(words["need"].format(names, roles) for names, roles in lacking(plan, approach, able)) or words["all"]
        print(f"| **{name_of(plan, name)}** | {approach[lang]['for']} | {words['of'].format(len(able['kpis']), len(approach['kpis']), ', '.join(approach['kpis'][one][lang]['name'] for one in able['kpis']))} | {lacks} |")
    print()
    if rest:
        print(words["also"].format(", ".join(name_of(plan, name) for name, _ in rest)))
    print(words["usual"])
    print(f"\nASK which one they want, or none. The first one is the one that fits best: recommend it if it is about what they want to know. Then run {again} with --focus, to see its KPIs one by one. "
          f"For --focus: {', '.join(f'{name} ({name_of(plan, name)})' for name, _ in first + rest)}")


def worked_out(plan, name):
    """How a total of the plan is worked out, in words."""
    import build
    measure = next(one for one in plan["gold"]["measures"] if one["name"] == name)
    return build.calculation(plan, measure) if "sum" in measure else words_in(plan)["count"]


def details(plan, asked, said, rows):
    """The KPIs of an approach with this data, one by one, and what was understood of each column, so that the person can say what is wrong. The plan does not change."""
    whole, name = copy.deepcopy(plan), approach_called(asked)
    able, _ = able_to(whole, name, said, rows)
    words, lang, approach = words_in(plan), plan["language"], focus.ALL[name]
    if not able["kpis"]:
        stop(f"no KPI of {name_of(plan, name)} comes out of these columns. What it needs: {'; '.join(f'{names}: {roles}' for names, roles in lacking(plan, approach, able))}. "
             f"If one of their columns is one of those things, say it with --column \"role=column\". The roles are: {', '.join(approach['roles'])}. The columns that nobody took: {', '.join(able['left']) or 'none'}.")
    page = focus.shown(whole, approach, able)
    focus.add(whole, name, able, only=able["kpis"])
    print(f"\n{words['approach'].format(name_of(plan, name))}\n{approach[lang]['for']}. {approach[lang]['by']}.\n\n{words['kpis']}\n|---|---|---|---|")
    kpis = focus.kpis(whole)
    for kpi in sorted(kpis, key=lambda one: one["id"] not in page):
        print(f"| **{kpi['name']}**{'' if kpi['id'] in page else words['asked']} | {kpi['asks']} | {focus.in_words(whole, kpi) if kpi['made'] else worked_out(whole, kpi['measure'])} | {kpi['beware']} |")
    print("\n" + words["totals"] + "\n" + "\n".join("- " + words["kpi"].format(name, worked_out(whole, name)) for name in dict.fromkeys(whole["focus"]["totals"].values())))
    columns, used = sources.all_columns(plan), used_in(whole)
    print("\n" + words["columns"])
    for role, column in able["found"].items():
        print("- " + words["is" if column in used else "unused"].format(columns[column]["original"], approach["roles"][role][lang]["name"]))
    if able["missing"]:
        print("\n" + words["lacks"] + "\n" + "\n".join("- " + words["need"].format(names, roles) for names, roles in lacking(plan, approach, able)))
    print(f"\nFor --kpi: {', '.join(f'''{one} ({approach['kpis'][one][lang]['name']})''' for one in able['kpis'])}. Without it, the ones that the page has room for: {', '.join(page)}")
    print(f"For --column, if something was understood wrong: {', '.join(f'{role}={column}' for role, column in able['found'].items())}. The others: {', '.join(role for role in approach['roles'] if role not in able['found']) or 'none'}. "
          f"The columns that nobody took: {', '.join(able['left']) or 'none'}")
    for doubt in doubts(whole, name, able, rows):
        print(f"ASK: {doubt}")
    print("ASK if the KPIs are the ones that they want, if a column was understood wrong, and if they have a target for one of them. Never propose a number for it: a target is theirs")


def used_in(plan):
    """The columns that a plan uses: in its totals, in its groups, and the day."""
    every = sources.all_columns(plan)
    return {column for measure in plan["gold"]["measures"] if "sum" in measure for column in sources.columns_in(measure["sum"], every)} | {*plan["gold"]["by"]}


# ---------------------------------------------------------------- what the person has to say

def doubts(plan, name, able, rows):
    """What only the person knows, and changes the numbers: the values that no word explains, who is in the data, and what looks right and may not be."""
    approach, columns, lang = focus.ALL[name], sources.all_columns(plan), plan["language"]
    called = lambda column: f"'{columns[column]['original']}'"
    asks = []
    if private := [column for column in focus.private_in(approach, columns) if column not in able["found"].values()]:
        asks.append(f"{', '.join(map(called, private))}: it can say who somebody is, or something private, and no KPI needs it. It is better to take it out of the file before anything goes up to Fabric. Do they want to?")
    for role, some in able["others"].items():
        meanings = ", ".join(approach["roles"][role]["values"])
        if len(some) <= FEW:
            asks.append(f"in {called(able['found'][role])}, what is {', '.join(map(repr, some[:SHOWN]))}{' ...' if len(some) > SHOWN else ''}? Now it counts as none of these: {meanings}. If it is one, --column \"{role}.<which one>=value|another value\". If it is not, --column \"{role}.none=...\"")
        else:
            asks.append(f"{called(able['found'][role])} has {len(some)} different texts that are none of these: {meanings}. Is it another thing? Then --column \"{role}=\"")
    for role, top in able["beyond"].items():
        column = able["found"][role]
        judged = next((total for total, about in approach["totals"].items() if total not in able["totals"] and any(re.search(rf"\b{role}\b", recipe) for recipe in about["from"])), None)
        asks.append(f"{called(column)} goes up to {top:g}. From which one is it a good one?" + (f" If it is from 8, --column \"{judged}=1 if {column} >= 8 else 0\"" if judged else ""))
    for column, (now, other) in able["unsure"].items():
        asks.append(f"{called(column)}: is it {approach['roles'][other][lang]['name']}, or {approach['roles'][now][lang]['name']}? Now it counts as the second one. If it is the first one, --column \"{other}={column}\"")
    if rows is None:
        for role, column in able["found"].items():
            if "values" in approach["roles"][role] and not any(able["values"].get(role, {}).values()):
                asks.append(f"which values does {called(column)} have? The data is not on this computer, and they are not known here. What each one is: --column \"{role}.<one of {', '.join(approach['roles'][role]['values'])}>=value|another value\"")
        if some := [one for one in able["kpis"] if "last" in focus.specials_in(focus.formula_of(approach["kpis"][one], lang))]:
            asks.append(f"does each day of the data bring the whole list, as when somebody counts every shelf? {', '.join(approach['kpis'][one][lang]['name'] for one in some)} only looks at the last day. If each day only brings what happened that day, do not use {'it' if len(some) == 1 else 'them'}")
        return asks + not_taken(plan, approach, able)
    for column, about in columns.items():
        there = sorted({str(row.get(column)) for row in rows} - {"None"}) if any(focus.match(phrase, focus.words_of(about["original"])) >= 0.8 for phrase in ONE_KIND) else []
        if len(there) > 1:
            asks.append(f"{called(column)} has more than one: {', '.join(there[:SHOWN])}. What is of one and of another cannot be added up together. Which one do they want? The file has to come with only that one")
    summed = [column for column in columns if column in able["totals"].values()]  # the ones that are added up as they are
    if day := able["found"].get("date"):
        for column in summed:
            if once_a_month(rows, day, column):
                asks.append(f"{called(column)} is the same number in all the rows of each month. Is it the one of the whole month, written again in each row? Then it is added up several times: leave it in only one row of each month")
        if len({row.get(day) for row in rows} - {None}) == 1:
            asks.append(f"{called(day)} is the same day in every row. Is it the day on which the file was made? Then nothing can be seen month by month, nor compared with before")
    pairs = [(one, other) for place, one in enumerate(summed) for other in summed[place + 1:] if len({row.get(one) for row in rows}) > 2 and all(row.get(one) == row.get(other) for row in rows)]
    asks += [f"{called(one)} and {called(other)} have the same number in every row. Is one of them another thing? --column \"{role_of(able, other)}=\" leaves it out" for one, other in pairs]
    if zero := [approach["totals"][total][lang] for total, recipe in able["totals"].items() if isinstance(recipe, str) and sources.conditional(recipe) and not adds_up(plan, recipe, rows)]:
        asks.append(f"with these rows {', '.join(zero)} {'is' if len(zero) == 1 else 'are'} 0. Is it true, or does the file not bring them?")
    judged = [column for role, column in able["found"].items() if "values" in approach["roles"][role]]
    for whole, part in there_twice([name for name, about in columns.items() if about["type"] == "text" and name not in judged], rows, summed):
        asks.append(f"the rows without {called(part)} add up to the same as the ones with it, for each {called(whole)}. Are the total and its parts in the same file? Then everything counts twice: the file has to come with only one of the two")
    return asks + each_row(plan, approach, able, rows) + not_taken(plan, approach, able) + impossible(plan, approach, rows)


def each_row(plan, approach, able, rows):
    """If each row is one of what the approach counts, when it counts rows: one case, one order. The same case can be there several times, two that are equal were taken for one, and sometimes nobody says it."""
    if "each" not in approach:
        return []
    columns, lang, asks = sources.all_columns(plan), plan["language"], []
    counting = {total for total, recipe in able["totals"].items() if by_rows(recipe)}
    wrong = [approach["kpis"][kpi][lang]["name"] for kpi in in_the_report(plan, able) if counting & {*focus.needed_by(approach["kpis"][kpi], lang)}]
    several = False
    for column, about in columns.items():
        values = [row[column] for row in rows if row.get(column) is not None] if column not in able["found"].values() and says_which(approach, about["original"]) else []
        if len({*values}) < len(values) * 0.95:
            several = True
            if wrong:
                asks.append(f"'{about['original']}' has {len({*values})} different ones in {len(values)} rows, and each row counts as one in {', '.join(wrong)}. What is each row? If the same one is there several times, those KPIs are wrong: leave them out with --kpi or, if the last row of each one is enough, "
                            f"put '{column}' in the key of its table in plan.json, and only that one stays")
    if wrong and not several and (same := repeated(plan)):
        asks.append(f"{same} rows are exactly the same as another one, and nothing tells them apart, so each group of them counts as one in {', '.join(wrong)}. Are they different ones? Then the file needs a column with the number of each one")
    total = approach["each"].get("total")
    brings = [approach["kpis"][kpi][lang]["name"] for kpi in able["missing"] if {one for one in focus.needed_by(approach["kpis"][kpi], lang) if one not in able["totals"]} == {total}]
    if brings and not several and total not in able["said"]:
        asks.append(f"does each row count as one in {approach['totals'][total][lang]}? If it does, --column \"{total}=count\" brings {', '.join(brings)}. If one of them can have several rows, it does not")
    return asks


def by_rows(recipe):
    return recipe is True or recipe.startswith("1 if ")


def in_the_report(plan, able):
    """The KPIs of the approach that the report has or, before choosing, the ones that it can have."""
    return [kpi["id"] for kpi in plan["focus"]["kpis"] if kpi["id"] in able["kpis"]] if "focus" in plan else able["kpis"]


def says_which(approach, header):
    """If a column says which one a row is of, among what the approach counts: 'Case number', 'N.º de pedido', 'Ticket'. The number of a customer, who can come many times, is another thing."""
    words = [word for word in focus.words_of(header) if word not in NUMBER_OF]
    return words in [focus.words_of(phrase) for phrase in approach["each"]["words"]]


def repeated(plan):
    """How many rows of the main table were left out because another one is the same in everything, when there is no key and its files are here."""
    spec = plan["tables"][plan["gold"]["main"]]
    files = spec["from"] if isinstance(spec["from"], list) else [spec["from"]]
    if spec["key"] or not all(pathlib.Path(str(file).split("#")[0]).is_file() for file in files):
        return 0
    rows = [row for file in files for row in map(tuple, map(sources.tidy, sources.read(str(file))["rows"])) if any(row)]
    return len(rows) - len({*rows})


def not_taken(plan, approach, able):
    """That no column is the day, and the numbers and the dates that nobody took, when something that is missing could be one of them, or when each row counts as one and it may not be only one."""
    columns, asks, total = sources.all_columns(plan), [], approach.get("each", {}).get("total")
    if not {"date", "term"} & {*able["found"], *able["said"]}:
        asks.append("no column was understood as the day, so nothing can be seen month by month, nor compared with before. Is there one? If its months are in words, such as Jan-26, they have to be written as 2026-01 in the file")
    kinds = {approach["roles"][role]["is"] for roles in able["missing"].values() for role in roles if role in approach["roles"]}
    counts = total in able["totals"] and by_rows(able["totals"][total])
    keys = {*(column for spec in plan["tables"].values() for column in spec["key"]), *(join["main_column"] for join in plan["gold"]["joins"])}
    is_of = lambda about: "date" if about["type"] in ("date", "datetime") else "number" if about["type"] != "text" else "group"
    left = {column: is_of(columns[column]) for column in able["left"] if column not in (*keys, *focus.private_in(approach, columns), *plan["gold"]["by"]) and not focus.is_code(columns[column]["original"])
            and not ("each" in approach and says_which(approach, columns[column]["original"]))}
    some = [column for column, kind in left.items() if kind != "group" and (kind in kinds or counts and kind == "number")]
    if some:
        asks.append(f"no KPI uses {', '.join(repr(columns[column]['original']) for column in some[:SHOWN])}. What {'is it' if len(some) == 1 else 'are they'}? If it is one of the others that --column can take, say it"
                    + (f". And now each row counts as one: if one of them says how many there are in each row, --column \"{total}=<that one>\"" if counts and any(left[column] == "number" for column in some) else ""))
    return asks


def there_twice(texts, rows, summed):
    """Pairs of columns, such as the campaign and its ad set, where the rows without the second one add up to the same as the others: some programs give the total of each campaign and, below, its parts."""
    found = []
    for part in texts:
        parts = {row.get(part) for row in rows}
        if None not in parts or len(parts) < 3:
            continue
        for whole in texts:
            for number in summed if whole != part else ():
                sums = {}
                for row in rows:
                    if row.get(whole) is not None:
                        sums.setdefault(row[whole], [0, 0])[row.get(part) is None] += row.get(number) or 0
                both = [pair for pair in sums.values() if all(pair)]
                if both and all(abs(parts - total) <= 0.005 * abs(total) for parts, total in both):
                    found.append((whole, part))
                    break
    return found


def impossible(plan, approach, rows):
    """The KPIs that are a part of something and come out as more than all of it: a number was read wrong, or a column is not what it looks like."""
    some = [kpi for kpi in focus.kpis(plan) if approach["kpis"].get(kpi["id"], {}).get("part")] if "focus" in plan else []
    numbers, sums = some and focus.Numbers(plan, rows), {measure["name"]: measure.get("sum") for measure in plan["gold"]["measures"]}
    columns, asks = sources.all_columns(plan), []
    for kpi in some:
        value = numbers.value(kpi)
        if value is not None and not -0.00001 <= value <= 1.00001:
            used = dict.fromkeys(columns[column]["original"] for name in kpi["totals"].values() if sums.get(name) for column in sources.columns_in(sums[name], columns))
            asks.append(f"{kpi['name']} comes out as {focus.written(value, kpi['format'], plan['language'])}, and it cannot be more than 100%, nor less than 0%. Something was read wrong, or a column is another thing. Look at {', '.join(map(repr, used))} with them")
    return asks


def role_of(able, column):
    return next(role for role, one in able["found"].items() if one == column)


def adds_up(plan, expression, rows):
    tree = sources.parse(expression, sources.all_columns(plan))
    return sum(sources.value_of(tree, row) or 0 for row in rows)


def once_a_month(rows, day, column):
    """If a number is always the same one inside of each month, and changes from one month to another. Hours written in each accident of the month are added up as many times as accidents there were."""
    months = {}
    for row in rows:
        if row.get(day) is not None and row.get(column) is not None:
            months.setdefault((row[day].year, row[day].month), []).append(row[column])
    several = [some for some in months.values() if len(some) > 1]
    return len(several) >= 3 and all(len(set(some)) == 1 for some in several) and len({some[0] for some in several}) > 1


# ---------------------------------------------------------------- what the person says

def one_called(asked, texts):
    """The id of what the person says, by its id or by its name in any of the two languages: {id: {"en": name, "es": name}}. A part of the name is enough, if it is only of one. None if there is none."""
    said = focus.words_of(asked)
    whole = [one for one, names in texts.items() if said in [focus.words_of(name) for name in (one, *names.values())]]
    part = [one for one, names in texts.items() if said and any({*said} <= {*focus.words_of(name)} for name in (one, *names.values()))]
    return whole[0] if whole else part[0] if len(part) == 1 else None


def pairs_of(said, option):
    pairs = [[part.strip() for part in one.split("=", 1)] for one in said or []]
    if any(len(pair) != 2 for pair in pairs):
        stop(f'write each {option} as "name=value".')
    return pairs


def answers(plan, approach, said):
    """What --column says of the data: {role: column}, {role: None} if there is none, {total: calculation}, {total: True} if each row is one, and {"role.meaning": [values]}."""
    columns, given = sources.all_columns(plan), {}
    by_name = {about["original"].lower(): name for name, about in columns.items()} | {name: name for name in columns}
    for name, value in pairs_of(said, "--column"):
        role, _, meaning = name.partition(".")
        if meaning:
            known = approach["roles"].get(role, {}).get("values")
            if not known or meaning not in (*known, "none"):
                stop(f"{name} is not known. " + (f"{role} can be: {', '.join(known)}, or none." if known else f"What has values: {', '.join(one for one, about in approach['roles'].items() if 'values' in about) or 'nothing in this approach'}."))
            given[name] = [one.strip() for one in value.split("|") if one.strip()]
        elif name in approach["roles"] and (not value or value.lower() in by_name):
            given[name] = by_name[value.lower()] if value else None
            if value and not focus.can_be(approach["roles"][name], columns[given[name]]["type"]):
                stop(f"'{value}' is {columns[given[name]]['type']} in the plan, and {name} has to be a {approach['roles'][name]['is']}. Fix its type in tables.<table>.columns first.")
        elif name in approach["totals"]:
            given[name] = True if value == "count" else value
            try:
                value == "count" or sources.parse(value, columns)
            except sources.SourceError as error:
                stop(f"{error} The columns are: {', '.join(columns)}.")
        else:
            stop(f"{name}={value} is not understood. The left part can be {', '.join(dict.fromkeys([*approach['roles'], *approach['totals']]))}. The right part, a column: {', '.join(columns)}" + (", or a calculation with them" if name in approach["totals"] else "") + ".")
    return given


def targets_of(plan, approach, said):
    """The targets of the person: 65% is 0.65, and 2,5 is 2.5. With nothing after the =, that KPI has no target any more."""
    found = {}
    for name, value in pairs_of(said, "--target"):
        kpi = one_called(name, names_of(approach))
        if not kpi:
            stop(f"there is no KPI called '{name}'. They are: {', '.join(approach['kpis'])}.")
        if not value:
            found[kpi] = None
            continue
        text, percent = value.replace(" ", "").rstrip("%"), value.strip().endswith("%")
        point, comma = (".", ",") if plan["language"] != "es" or not re.search(r",|^-?\d{1,3}(\.\d{3})+$", text) else (",", ".")
        text = text.replace(comma, "") if re.fullmatch(rf"-?\d{{1,3}}({re.escape(comma)}\d{{3}})+({re.escape(point)}\d+)?", text) else text
        try:
            number = float(text.replace(",", "."))
        except ValueError:
            stop(f"the target of {name} has to be a number, such as 65% or 2.5. It is '{value}'.")
        of_part = bool(approach["kpis"][kpi].get("percent"))
        if of_part and not percent and abs(number) > 1:
            stop(f"{name} is a percentage: write its target with the sign, {value}%.")
        if percent and not of_part:
            stop(f"{name} is not a percentage: write its target without the sign.")
        found[kpi] = round(number / 100, 10) if percent else number
    return found


def names_of(approach):
    return {one: {language: about[language]["name"] for language in ("en", "es")} for one, about in approach["kpis"].items()}


def approach_called(name):
    one = one_called(name, {one: {language: about[language]["name"] for language in ("en", "es")} for one, about in focus.ALL.items()})
    if not one:
        stop(f"there is no approach called '{name}'. They are: {', '.join(f'''{one} ({about['en']['name']}, {about['es']['name']})''' for one, about in focus.ALL.items())}. Or none: the usual report.")
    return one


def able_to(plan, name, said, rows):
    """What a project can do with an approach, without the one that it has now: (what possible says, what the person has said of the columns, now and before)."""
    before = plan.get("focus") or {}
    focus.take_out(plan, every=True)
    given = (before.get("said", {}) if before.get("id") == name else {}) | answers(plan, focus.ALL[name], said)
    return focus.possible(focus.ALL[name], plan, given, rows), given


def choose(plan, name, kpis=(), targets=(), columns=(), rows=None):
    """Put in a plan the approach that the person chose, with their KPIs and targets. It stops, and says why, if it cannot be. It gives back what has to be asked.
    If the plan already had that approach, what they said before stays, but for what they say now."""
    one = approach_called(name)
    approach, lang, before = focus.ALL[one], plan["language"], plan.get("focus") or {}
    if before.get("id") != one:
        before = {}
    look = plan.get("style")
    able, given = able_to(plan, one, columns, rows)
    only = []
    for asked in kpis or before.get("chosen", []):
        kpi = one_called(asked, names_of(approach))
        if not kpi:
            stop(f"there is no KPI called '{asked}' in {name_of(plan, one)}. They are: {', '.join(approach['kpis'])}.")
        if kpi not in able["kpis"]:
            needs = [approach["roles"][role][lang]["name"] if role in approach["roles"] else "each day with its whole list" for role in able["missing"][kpi]]
            stop(f"{approach['kpis'][kpi][lang]['name']} does not come out of this data. It needs: {', '.join(needs)}. If one of their columns is that, say it with --column.")
        only.append(kpi)
    if not able["kpis"]:
        stop(f"no KPI of {name_of(plan, one)} comes out of this data. See what it needs with kpis --focus {one}.")
    now = targets_of(plan, approach, targets)
    wanted = {kpi["id"]: kpi["target"] for kpi in before.get("kpis", []) if "target" in kpi and kpi["id"] != focus.OWN} | now
    focus.add(plan, one, able, {kpi: target for kpi, target in wanted.items() if target is not None}, only or None, own=[kpi for kpi in before.get("kpis", []) if kpi["id"] == focus.OWN])
    there = [kpi["id"] for kpi in plan["focus"]["kpis"]]
    if lost := [approach["kpis"][kpi][lang]["name"] for kpi in now if kpi not in there]:
        stop(f"there is a target for {', '.join(lost)}, and it is not one of the KPIs of the report, which are: {', '.join(there)}. ASK which ones they want, and say them all with --kpi.")
    plan["focus"] |= {part: value for part, value in (("said", given), ("chosen", only)) if value}
    if "style" not in plan and (look is not None or not before):  # the one that goes well with it, but if they took it out. The guide of the style changes it
        plan["style"] = plan["focus"]["added"]["style"] = approach["style"]
    return doubts(plan, one, able, rows)


# ---------------------------------------------------------------- in the plan, and in Fabric

def in_plan(plan):
    """What the plan says of its approach, for the person: how each KPI is worked out, and its target."""
    approach, words, lang = focus.approach_of(plan), words_in(plan), plan["language"]
    kpis = focus.kpis(plan)
    lines = [words["chosen"].format(approach[lang]["name"], ", ".join(kpi["name"] for kpi in kpis), approach[lang]["by"], style.named(plan.get("style") or "clean", lang))]
    for kpi in kpis:
        if kpi["made"] or kpi["target"] is not None:  # the others are a total as it is, and it is above
            lines.append(words["kpi"].format(kpi["name"], focus.in_words(plan, kpi)) + (words["target"].format(focus.written(kpi["target"], kpi["format"], lang)) if kpi["target"] is not None else ""))
    return lines


def in_page(plan):
    """The KPIs that the page shows, by their name."""
    shown = {kpi["name"] for piece in focus_page.pieces(plan) for kpi in piece["kpis"]}
    return [kpi["name"] for kpi in focus.kpis(plan) if kpi["name"] in shown]


def out_of_page(plan):
    """The KPIs that they chose and the page has no room for."""
    return [kpi["name"] for kpi in focus.kpis(plan) if kpi["name"] not in in_page(plan)]


def seen_in_gold(project):
    """What only the numbers say, once gold has them. With files, it was seen before; from a connection, the expenses can come with a minus, and nobody has seen it yet."""
    plan, totals = project.plan, project.state.get("totals", {})
    for one, name in plan["focus"]["totals"].items():
        if focus.approach_of(plan)["totals"][one].get("positive") and (totals.get(name) or 0) < 0:
            measure = next(measure for measure in plan["gold"]["measures"] if measure["name"] == name)
            print(f"ASK: {name} is below zero. Is it written with a minus in their data? Then its KPIs are upside down: plan \"{project.folder}\" --column \"{one}=-({measure['sum']})\", and gold again")


def rows_there(project):
    """The rows that the gold table of a project adds up now, worked out from the files of this computer. None if they are not all here."""
    import incremental
    if project.plan["source"] != "file":
        return None
    if "incremental" not in project.state:
        return focus.rows_of(project.plan)
    tables = incremental.tables_here(project, used_in(project.plan))
    return tables and focus.rows_of(project.plan, tables)


def check(project):
    """The KPIs that the model gives, and what it says beside each one, next to the same ones worked out here with the files. The model was asked for its totals before."""
    import build
    plan, state, kpis = project.plan, project.state, focus.kpis(project.plan)
    lines = {kpi["id"] + kpi["name"]: focus_page.helper(plan, kpi, "change") for kpi in kpis} if focus.day_of(plan) else {}
    asked = [part for number, kpi in enumerate(kpis) for part in (f'"k{number}", [{kpi["measure"]}]', *([f'"c{number}", [{lines[kpi["id"] + kpi["name"]]}]'] if lines else []))]
    answer = api("powerbi", f"groups/{state['workspace_id']}/datasets/{state['items']['model']}/executeQueries", {"queries": [{"query": f"EVALUATE ROW({', '.join(asked)})"}]})
    row = answer["results"][0]["tables"][0]["rows"][0]
    rows, words = rows_there(project), words_in(plan)
    numbers = focus.Numbers(plan, rows, today=datetime.datetime.now(datetime.timezone.utc).date()) if rows else None  # TODAY() is the day of Greenwich in Fabric
    plan_names = {measure["name"] for measure in plan["gold"]["measures"]}
    others = [name for name, value in (state.get("totals") or {}).items() if numbers and name in plan_names and not build.equal(value, numbers.total(name, {}))]  # it was already said, with the totals
    print(f"\n{words['now']}\n{words['said']}\n|---|---|---|")
    same, apart = {}, []
    for number, kpi in enumerate(kpis):
        value, said = row.get(f"[k{number}]"), row.get(f"[c{number}]")
        print(f"| {kpi['name']} | {'—' if value is None else focus.written(value, kpi['format'], plan['language'])} | {said or '—'} |")
        if numbers and {*others} & {*kpi["totals"].values()}:
            apart.append(kpi["name"])
        elif numbers:
            same[kpi["name"]] = build.equal(value, numbers.value(kpi)) and (not lines or (said or None) in {one or None for one in numbers.changes(kpi)})
    if not numbers:
        return print("NOTE: these KPIs were not worked out apart, because not all of the data is in files on this computer. The totals that they are made of were compared, above.")
    if apart:
        print(f"  NOTE: gold does not say the same as the files in {', '.join(others)}, as it was said above, so what is made of it could not be worked out apart: {', '.join(apart)}")
    if same:
        print(f"  KPIs: worked out apart with the files, {sum(same.values())} of {len(same)} are the same, and so is what they are compared with. Match: " + ("yes" if all(same.values()) else
              "NO, something is wrong: " + ", ".join(name for name, one in same.items() if not one)))
