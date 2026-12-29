"""The page of an approach: which pieces this project can have, where each one goes, and the question that each one answers. Each area has its own shape, and it comes from its file in approaches/.

  pieces(plan, days)              what the page shows, each thing with its place. The report and the drawing come from here, so they always say the same
  measures(plan)                  the KPIs, and the texts that change with the data, for the model
  report(plan, state, folder)     the files of the report: that page, and another one that says how each number is read

A piece without its data goes away, and the ones beside it take its place. It asks Fabric nothing."""
import definitions
import focus
import pages
import style
from fabric import stop
from pages import BAND, EDGE, GAP, PAGE, PHONE, card, color, field, literal, visual

CARD = (132, 150)  # how high the card of a KPI can be: its name, what it is, its number, and how it was before. With less, the number would be small, and with more, there would be a hole
FEW_DAYS = 62  # with less than two months, a line by month would have one or two points: it goes by day
PATH = 176  # how high the steps of a path are, with the question over them
HEAD, NAMES_ROW, BARS = 66, 31, 25  # what the title of a piece and the line under it take, with the air around them; what the names of the columns of a table take, and what is left over the first bar and under the last one
PLENTY = 10 ** 4  # as high as there is room for
LONG = 14  # with more rows than these, a list is not seen whole anyway

WORDS = {
    "en": {"month": "Month", "how": "How to read it", "back": "Back to the report", "title": "How to read it: {name}",
           "target": "Target: {value}", "goal": "Target", "since": "{what}, adding up since January 1", "by_month": "{what}, month by month", "half": ". The last one stops at day {day}", "by_day": "{what}, day by day", "by_other": "{what}, by {by}",
           "most": "{what}. Highest: {who} ({value})", "least": "{what}. Lowest: {who} ({value})", "first": "{what}. First: {who}, {share} of the total", "loss": "Most are lost from {before} to {after}: {share}",
           "ends": "What adds the most: {up} ({plus}). What takes the most: {down} ({minus})", "total": "Total",
           "ratio": "All together", "worked": "How it is worked out: ", "beware": "Careful: ", "up": "It is good news when it goes up.", "down": "It is good news when it goes down.", "none": "Going up is not good or bad by itself.", "few": "With fewer than {number}, it says nothing: nobody has to be recognized.", "own": "A KPI of your own.",
           "alt": {"card": "Card: {name}. {unit}", "line": "Line: {name}, {by} by {by}.", "heat": "Table with colors: {name} by {rows} and {columns}. The stronger the color, the higher the number.", "pyramid": "Three steps, one over the other, with how many there are of each: {names}.",
                   "funnel": "Funnel, from the first step to the last one: {names}.", "path": "Arrows, one for each step, with how many get there: {names}.", "bars": "Bars: {name} by {by}, in order.",
                   "months": "Columns: {names}, by {by}.", "multiples": "A little line for each {by}: {name}.", "waterfall": "Waterfall: {name} by {by}. What adds goes up, what takes away goes down, and the last bar is what is left.",
                   "statement": "Table that opens in two levels, {rows} and {within}: {names}.", "scatter": "Cloud of points, one for each {by}: {names}.", "details": "Table by {by}: {names}.", "how": "Button that goes to the page that says how each number is read.", "back": "Button that goes back to the report.",
                   "pick": "List to choose what is seen, by {by}.", "note": "How to read {name}."}},
    "es": {"month": "Mes", "how": "Cómo se lee", "back": "Volver al informe", "title": "Cómo se lee: {name}",
           "target": "Objetivo: {value}", "goal": "Objetivo", "since": "{what}, sumando desde el 1 de enero", "by_month": "{what}, mes a mes", "half": ". El último llega solo hasta el día {day}", "by_day": "{what}, día a día", "by_other": "{what}, por {by}",
           "most": "{what}. Donde más: {who} ({value})", "least": "{what}. Donde menos: {who} ({value})", "first": "{what}. Lo primero: {who}, el {share} del total", "loss": "Donde más se pierden, de {before} a {after}: el {share}",
           "ends": "Lo que más suma: {up} ({plus}). Lo que más resta: {down} ({minus})", "total": "Total",
           "ratio": "Todo junto", "worked": "Cómo se calcula: ", "beware": "Cuidado: ", "up": "Es buena noticia que suba.", "down": "Es buena noticia que baje.", "none": "Que suba no es bueno ni malo por sí solo.", "few": "Con menos de {number} no dice nada: así no se reconoce a nadie.", "own": "Un KPI tuyo.",
           "alt": {"card": "Tarjeta: {name}. {unit}", "line": "Línea: {name}, por {by}.", "heat": "Tabla con colores: {name} por {rows} y {columns}. Cuanto más fuerte es el color, más alto es el número.", "pyramid": "Tres escalones, uno encima de otro, con cuántos hay de cada: {names}.",
                   "funnel": "Embudo, del primer paso al último: {names}.", "path": "Flechas, una por cada paso, con cuántos llegan: {names}.", "bars": "Barras: {name} por {by}, en orden.",
                   "months": "Columnas: {names}, por {by}.", "multiples": "Una línea pequeña por cada {by}: {name}.", "waterfall": "Cascada: {name} por {by}. Lo que suma sube, lo que resta baja, y la última barra es lo que queda.",
                   "statement": "Tabla en dos niveles, {rows} y {within}: {names}.", "scatter": "Nube de puntos, uno por cada {by}: {names}.", "details": "Tabla por {by}: {names}.", "how": "Botón que va a la página que explica cada número.", "back": "Botón que vuelve al informe.",
                   "pick": "Lista para elegir qué se ve, por {by}.", "note": "Cómo se lee {name}."}},
}


# ---------------------------------------------------------------- which pieces, and where

def resolved(plan, leaf, days=None):
    """A piece of an approach with what this project has for it: its KPIs, its columns and its title. None if something that it needs is not there."""
    language, numbers, chosen = plan["language"], focus.numbers(plan), plan["focus"]["kpis"]
    if leaf["piece"] == "cards":
        some = [(one["id"] == focus.OWN, kpi) for one, kpi in zip(chosen, focus.kpis(plan)) if one["id"] not in leaf.get("without", [])]
        while len(some) > leaf["most"]:  # with more than the ones that fit, the KPIs that the person wrote stay
            some.remove(next((one for one in reversed(some) if not one[0]), some[-1]))
        return {"kind": "cards", "kpis": [kpi for _, kpi in some], "wide": min(leaf["wide"], len(some))} if some else None
    roles = {role for part in focus.GROUPS for role in leaf.get(part, []) if focus.column_of(plan, role)}
    used = focus.uses(leaf, numbers, roles, plan["focus"].get("counts", {}))
    if used is None:
        return None
    found = {"kind": leaf["piece"], "kpis": [numbers[one] for one in [*used.get("all", []), *(used[part] for part in focus.NUMBERS if part in used)]], "roles": [used[part] for part in focus.GROUPS if part in used]}
    found |= {part: focus.column_of(plan, used[part]) for part in focus.GROUPS if part in used}
    if leaf["piece"] in focus.BY_DATE and found.get("over", focus.column_of(plan, "month")) == focus.column_of(plan, "month"):
        found["over"] = focus.column_of(plan, "day" if days and days <= FEW_DAYS else "start")
        if not found["over"]:
            return None
    titles = leaf.get(language, found["kpis"][0]["name"])
    found["title"] = titles if isinstance(titles, str) else titles.get(" ".join(found["roles"])) or titles[found["roles"][-1]]
    if "note" in leaf:
        found["note"] = leaf["note"][language]
    return found | {"shows": focus.shows(leaf, used)} | {part: leaf[part] for part in ("look", "color") if part in leaf}


def kept(plan, tree, days, told):
    """The tree of a page with only the pieces that this project has data for, and that do not repeat what another one says already. None if there are none. told: what the ones before say."""
    if "piece" in tree:
        found = resolved(plan, tree, days)
        if not found or found.get("shows") in told:
            return None
        told |= {found["shows"]} if "shows" in found else set()
        return found
    if "either" in tree:
        return next((found for one in tree["either"] if (found := kept(plan, one, days, told))), None)
    way = "across" if "across" in tree else "down"
    parts = [(weight, one) for weight, part in tree[way] if (one := kept(plan, part, days, told))]
    return {way: parts} if len(parts) > 1 else parts[0][1] if parts else None


def many(plan, one, number=0):
    """How many things a piece has: its rows, its bars or its little charts, and one more for what does not say it. If nobody has counted them, what is usual."""
    role = one["roles"][number]
    return (plan["focus"].get("counts", {}).get(role) or {"weekday": 7, "season": 12, "month": 12}.get(role, 6)) + (role in plan["focus"].get("empty", []))


def panels(things, width, height):
    """How a box shares its room out between little charts, all of the same size: (rows, columns). The best way is the one that leaves them wide and high enough at the same time. Power BI takes six in each row."""
    ways = [(rows, -(-things // rows)) for rows in range(1, 7) if -(-things // rows) <= 6] or [(6, 6)]
    return max(ways, key=lambda way: min(width / way[1] / 2, (height - HEAD - 20) / way[0] - 24))


def span(plan, tree, width, whole=True):
    """How high a part of the page can be: (the least with which it is read, the most that it fills). The data of each one counts: a table with three rows needs less room than one with thirty. whole: a list is
    seen from its first row to its last one, if they are not too many. Without it, the first ones are enough, and the rest are found by going down."""
    if "kind" not in tree:
        way = "across" if "across" in tree else "down"
        rest, weights = width - GAP * (len(tree[way]) - 1), sum(weight for weight, _ in tree[way])
        every, air = [span(plan, one, rest * weight / weights if way == "across" else width, whole) for weight, one in tree[way]], GAP * (len(tree[way]) - 1)
        return tuple(max(some) if way == "across" else sum(some) + air for some in zip(*every))
    kind, steps = tree["kind"], len(tree["kpis"])
    if kind == "cards":
        lines = -(-steps // tree["wide"])
        return tuple(lines * high + (lines - 1) * GAP for high in CARD)
    if kind == "multiples":
        lines = -(-many(plan, tree) // max(1, min(6, int((width - 40) // 100))))
        return HEAD + 20 + 80 * lines, PLENTY
    if kind in ("funnel", "pyramid"):  # Power BI does not make a step higher than that: with more room, it stays in the middle of the box
        return HEAD + 34 * steps, HEAD + 8 + 59 * steps
    if kind in ("heat", "details", "statement", "bars"):
        rows = many(plan, tree) + (many(plan, tree, 1) + 1 if kind == "statement" else 0)  # a statement has its two levels, and the total
        least, most, seen = {"heat": (22, 60, 7), "details": (22, 36, 5), "statement": (22, 36, 9), "bars": (21, 64, 6)}[kind]
        above = HEAD + (BARS if kind == "bars" else NAMES_ROW)
        return above + least * (rows if whole and rows <= LONG else min(rows, seen)), above + most * rows
    return {"path": (PATH, PATH), "giant": (CARD[1], 230), "waterfall": (200, PLENTY), "scatter": (240, PLENTY)}.get(kind, (160, PLENTY))


def shared(whole, parts):
    """A height shared out by weight, so that nobody has less than it needs, nor more than it can fill: parts is [(weight, least, most)]. If that cannot be, the ones that can change take the difference."""
    sizes = {}
    while len(sizes) < len(parts):
        free, room = {number: part for number, part in enumerate(parts) if number not in sizes}, whole - sum(sizes.values())
        wanted = {number: room * weight / sum(one[0] for one in free.values()) for number, (weight, _, _) in free.items()}
        held = {number: min(max(wanted[number], least), most) for number, (_, least, most) in free.items()}
        off = sum(held.values()) - room
        sizes |= {number: size for number, size in held.items() if abs(off) < 0.5 or (size > wanted[number] if off > 0 else size < wanted[number])}
    loose = [number for number, (_, least, most) in enumerate(parts) if least < most] or [*sizes]
    off, every = whole - sum(sizes.values()), sum(sizes[number] for number in loose)
    return [sizes[number] * (1 + off / every if number in loose else 1) for number in range(len(parts))]


def spans(plan, parts, width, high):
    """What some parts that go one under the other need: with all of their rows or, if there is not so much room, with the first ones."""
    every = [(weight, *span(plan, one, width)) for weight, one in parts]
    return every if sum(least for _, least, _ in every) <= high else [(weight, *span(plan, one, width, False)) for weight, one in parts]


def places(plan, tree, x, y, width, height):
    """The pieces of a tree, each one with its place: first the ones of the left, and from the top to the bottom."""
    if "kind" in tree:
        return [{**tree, "place": (x, y, width, height)}]
    way = "across" if "across" in tree else "down"
    parts, whole = tree[way], (width if way == "across" else height) - GAP * (len(tree[way]) - 1)
    sizes = [whole * weight / sum(one[0] for one in parts) for weight, _ in parts] if way == "across" else shared(whole, spans(plan, parts, width, whole))
    found, place = [], x if way == "across" else y
    for (_, one), size in zip(parts, sizes):
        first, last = round(place), round(place + size)
        found += places(plan, one, first, y, last - first, height) if way == "across" else places(plan, one, x, first, width, last - first)
        place += size + GAP
    return found


def pieces(plan, days=None):
    """What the page of a plan shows, each piece with its name, its place, and what its title and the line under it say."""
    tree = kept(plan, focus.approach_of(plan)["page"], days, set())
    found = places(plan, tree, EDGE, BAND + GAP, PAGE[0] - 2 * EDGE, PAGE[1] - BAND - GAP - EDGE)
    big = next((one["kpis"][0] for one in found if one["kind"] == "giant"), None)
    for number, one in enumerate(found, 1):
        one["name"] = f"{one['kind']}_{number}"
        one["says"] = said_of(plan, one)
        if big and one["kind"] in focus.BY_DATE and [kpi["id"] for kpi in one["kpis"]] == [big["id"]] and set(one["says"]) == {"text"}:  # a giant number has no room for how it was before. The chart that asks how it is changing says it: it is its answer
            one["says"] |= {"look": "change", "measure": helper(plan, big, "change")}
    return found


def about(plan, kpi):
    """The line under the name of a KPI: what it is and, if they gave it, its target."""
    target = kpi["target"] is not None and WORDS[plan["language"]]["target"].format(value=focus.written(kpi["target"], kpi["format"], plan["language"]))
    return ". ".join(filter(None, (kpi["unit"], target)))


def said_of(plan, one):
    """The line under the title of a piece: a text that is always the same, or what has to be looked for in the data to finish it."""
    words, what, kind = WORDS[plan["language"]], one["kpis"][0], one["kind"]
    if kind == "cards":
        return None
    if kind == "giant":
        return {"text": about(plan, what)}
    if "note" in one:
        return {"text": one["note"]}
    if kind in focus.BY_DATE:
        way = {focus.day_of(plan): "by_day", focus.column_of(plan, "start"): "by_month"}.get(one["over"], "by_other")
        text = words["since" if what["over"] == "year" and way != "by_other" else way]
        if len(one["kpis"]) > 1:  # each one has its name over the chart
            text = text.partition(", ")[2][:1].upper() + text.partition(", ")[2][1:]
        text = text.format(what=what["name"], by=definitions.name_in_model(plan, one["over"]).lower())
        if way == "by_month" and not any(kpi["made"] for kpi in one["kpis"]):  # of what is added up there is less in a month that is halfway, and it looks as if things went worse. A rate does not have that problem
            return {"text": text, "look": "half", "half": words["half"]}
        return {"text": text}
    if kind in ("funnel", "path"):
        return {"text": words["loss"], "look": "loss", "empty": ""}
    if kind == "waterfall":
        return {"text": words["ends"], "look": "ends", "by": [one["by"]], "empty": what["name"]}
    if kind in ("heat", "bars", "details"):
        least = one.get("look") == "least"  # a part of the total can only be said of what is added up, and not of a rate
        return {"text": words["least" if least else "most" if what["made"] or kind == "heat" else "first"], "look": "least" if least else "most", "by": [one[part] for part in ("rows", "columns", "by") if part in one], "empty": what["name"]}
    return None


def named(plan, one):
    """How the measure with the line under the title of a piece is called in the model."""
    return {"en": "Answer: {}", "es": "Respuesta: {}"}[plan["language"]].format(one["title"])


def picks(plan):
    """What can be chosen in the lists on top, with the name of each list: the month, and the thing that its approach says or, if not, the first one that the page shares the numbers out by."""
    there = {role: one for role, one in plan["focus"].get("with", {}).items() if one is not True}
    groups = [there[role] for role in [*focus.approach_of(plan).get("pick", []), *there] if role in there]
    return [(name, column) for name, column in (("pick_month", focus.column_of(plan, "month")), ("pick_group", next(iter(groups), None))) if column]


SEEN = {"en": "Days that are seen", "es": "Días que se ven"}  # the measure of the line under the name of the project
FOLDERS = {"en": ("KPIs", "Texts of the report"), "es": ("KPIs", "Textos del informe")}  # where the model keeps the measures of an approach: the ones for people, and the ones that only its report uses


def helper(plan, kpi, which):
    """How the measures that go with a KPI are called: how it was before, if that is better, how much is left of the step before, and what puts its bars in order."""
    return {"en": {"change": "{}, compared", "better": "{}, better or worse", "step": "{}, beside the step before", "order": "{}, order of its bars", "top": "{}, top of its chart", "bottom": "{}, bottom of its chart"},
            "es": {"change": "{}, comparado", "better": "{}, mejor o peor", "step": "{}, al lado del paso anterior", "order": "{}, orden de sus barras", "top": "{}, tope de su gráfico", "bottom": "{}, base de su gráfico"}}[plan["language"]][which].format(kpi["name"])


# ---------------------------------------------------------------- the model

def measures(plan, days=None):
    """What the model needs besides the totals, in its order: [{"name", "formula", "format", "about", "hidden", "folder"}]. The texts are hidden: they are only for this report."""
    dax, found, (for_people, for_report) = focus.Dax(plan), [], FOLDERS[plan["language"]]
    for kpi in focus.kpis(plan):
        if kpi["made"]:
            found.append({"name": kpi["measure"], "formula": dax.value(kpi), "format": kpi["format"], "about": " ".join(filter(None, (kpi["asks"], kpi["unit"] and kpi["unit"] + "."))), "hidden": False, "folder": for_people})
        if focus.day_of(plan):
            found.append({"name": helper(plan, kpi, "change"), "formula": dax.change(kpi), "format": None, "about": "", "hidden": True, "folder": for_report})
        if kpi["compare"] != "none" and kpi["good"]:
            found.append({"name": helper(plan, kpi, "better"), "formula": dax.better(kpi), "format": "0", "about": "", "hidden": True, "folder": for_report})
    text = lambda name, formula, form=None: {"name": name, "formula": formula, "format": form, "about": "", "hidden": True, "folder": for_report}
    for one in pieces(plan, days):
        if one["says"] and "look" in one["says"]:
            found.append(text(named(plan, one), dax.sentence(one)))
        if one["kind"] == "path":
            found += [text(helper(plan, after, "step"), dax.step(before, after)) for before, after in zip(one["kpis"], one["kpis"][1:])]
        if one["kind"] == "waterfall":  # its format is empty: it is seen when the mouse is over a bar, and it says nothing to anybody
            found.append(text(helper(plan, one["kpis"][0], "order"), dax.order(one["kpis"][0]), ";;;"))
            found += [text(helper(plan, one["kpis"][0], edge), dax.edge(one["kpis"][0], one["by"], edge == "top"), "0") for edge in ("top", "bottom")]
    if focus.day_of(plan):
        found.append(text(SEEN[plan["language"]], dax.period(focus.approach_of(plan)[plan["language"]]["name"])))
    return found


# ---------------------------------------------------------------- the report

def whole(number):
    """A number without decimals: some of the options of a piece do not take the other one."""
    return {"expr": {"Literal": {"Value": f"{number}L"}}}


def rule(table, measure, good, bad, other):
    """A color that a measure decides: 1 is good and -1 is bad. other: with 0, or with nothing."""
    left = {"Measure": {"Expression": {"SourceRef": {"Entity": table}}, "Property": measure}}
    cases = [{"Condition": {"Comparison": {"ComparisonKind": 0, "Left": left, "Right": {"Literal": {"Value": f"{sign}D"}}}}, "Value": {"Literal": {"Value": f"'{code}'"}}} for sign, code in ((1, good), (-1, bad))]
    return {"solid": {"color": {"expr": {"Conditional": {"Cases": cases, "DefaultValue": {"Literal": {"Value": f"'{other}'"}}}}}}}


def past_target(table, kpi, bad, other=None):
    """The color of a number when it is on the wrong side of its target. The ones whose sign says if it goes well, such as what is left at the end of the month, have the zero for that. other: the color when it goes
    well. In a table it is the one of its text. In a card it has to be said, or it is black, whatever the theme says."""
    wrong = {"up": 3, "down": 1}[kpi["good"]]  # 3 is less than, and 1 is more than
    left = {"Measure": {"Expression": {"SourceRef": {"Entity": table}}, "Property": kpi["measure"]}}
    return {"solid": {"color": {"expr": {"Conditional": {"Cases": [{"Condition": {"Comparison": {"ComparisonKind": wrong, "Left": left, "Right": {"Literal": {"Value": f"{kpi['target'] or 0}D"}}}}, "Value": {"Literal": {"Value": f"'{bad}'"}}}], **({"DefaultValue": {"Literal": {"Value": f"'{other}'"}}} if other else {})}}}}}


def has_border(kpi):
    """If a KPI has a number from which it goes wrong: the target that they gave, or the zero."""
    return bool(kpi["good"]) and (kpi["target"] is not None or kpi["sign"])


def painted(one):
    """The KPI of a table that has a color behind, stronger where it is higher. None if it has a target: then its number is red where it is wrong, and red over a strong color is not read."""
    kpi = next((kpi for kpi in one["kpis"] if kpi["id"] == one.get("color")), one["kpis"][0])
    return None if has_border(kpi) else kpi


def above_zero(name, table, measure):
    """The filter of a piece that leaves out what has nothing: a bar of 0 is only a name without a bar."""
    inside = {"Measure": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": measure}}
    return {"filters": [{"name": f"{name}_above_zero", "field": field({"table": table, "measure": measure})["field"], "type": "Advanced", "howCreated": "User", "isHiddenInViewMode": True,
                         "filter": {"Version": 2, "From": [{"Name": "t", "Entity": table, "Type": 0}], "Where": [{"Condition": {"Comparison": {"ComparisonKind": 1, "Left": inside, "Right": {"Literal": {"Value": "0D"}}}}}]}}]}


def lines_of(text, width, font):
    """In how many lines the text under the name of a KPI is read, in a card of that width."""
    return -(-style.wide(text, 40 / 3, font) // (width - 20)) if text else 0


def size_of(plan, kpis, place, font, alone=False):
    """The biggest letter with which the numbers of some cards are seen whole, the same one for all of them. Under the texts of a card, Power BI gives half of what is left to the number and the other half to how
    it was before, and it cuts what does not fit without a word. Without that last part (alone), the number has all of it. This was measured in Fabric, one letter after another."""
    line, sizes = style.high(1, font), []
    for kpi in kpis:
        room = place[3] - 11 - 4 / 3 * line * (12 + 10 * lines_of(about(plan, kpi), place[2], font))
        widest = "100.0 %" if kpi["format"].endswith("%") else "888,888" if alone else "88,888,888"  # a number that is not whole is another number
        sizes += [((room if alone else room / 2) + 7) / (4 / 3 * line), (place[2] - 20) / style.wide(widest, 4 / 3, font) / 1.1]
    return int(min(*sizes, 60 if alone else 32))


NEAR = [card(top=4, bottom=2, left=8, right=8)]  # the air around what is inside of a card. The one that Power BI leaves takes the room of the number
QUIET = {"categoryAxis": [card(showAxisTitle=False)], "valueAxis": [card(show=False, showAxisTitle=False, gridlineShow=False)], "labels": [card(show=True, labelDisplayUnits=1)]}  # with its number in each bar, the lines behind are only noise
NAMES = {"categoryAxis": [card(showAxisTitle=False, maxMarginFactor=45)]}  # in the bars, the names can take almost half of the room. By themselves they take a quarter, and "Slips and falls" is read "Slips and..."
FIT = [card(autoSizeColumnWidth=True, columnAdjustment="growToFit")]


class Report(pages.Pages):
    """The two pages of the approach of a plan, in the style that it has."""

    def __init__(self, plan, state, look, logo=None):
        self.plan, self.look, self.logo, self.project, self.table = plan, look, logo, plan["project"], plan["gold"]["table"]
        self.words, self.approach, self.pieces = WORDS[plan["language"]], focus.approach_of(plan)[plan["language"]], pieces(plan, state.get("days"))
        self.down = 0  # how far down a phone is already full

    def column(self, name):
        return {"table": self.table, "column": definitions.name_in_model(self.plan, name)}

    def measure(self, name):
        return {"table": self.table, "measure": name}

    def alt(self, what, **more):
        return self.words["alt"][what].format(**more)

    def phone(self, height):
        """The next place in a phone: there, everything goes one under the other."""
        place = (0, self.down, PHONE, height)
        self.down += height + 8
        return place

    def around(self, one):
        """The line under the title of a piece."""
        says = one["says"]
        if not says:
            return {}
        text = self.text(named(self.plan, one)) if "look" in says else says["text"]
        return {"subTitle": [card(show=True, text=text, titleWrap=True)]}

    # the pieces, one by one

    def cards(self, one):
        x, y, width, height = one["place"]
        lines = -(-len(one["kpis"]) // one["wide"])
        high, some = (height - GAP * (lines - 1)) / lines, [one["kpis"][line * one["wide"]:(line + 1) * one["wide"]] for line in range(lines)]
        found, size = [], size_of(self.plan, one["kpis"], (0, 0, pages.row(one["wide"], 0, 0, x, x + width)[0][2], round(high)), self.look["font"])
        for line, kpis in enumerate(some):
            for kpi, (left, _, wide, _) in zip(kpis, pages.row(len(kpis), 0, 0, x, x + width)):  # the last line can have fewer, and then they are wider
                found.append(self.kpi(f"{one['name']}_{len(found) + 1}", kpi, (left, round(y + line * (high + GAP)), wide, round(high)), size))
        return found

    def giant(self, one):
        """One number, so big that it is the first thing that anybody sees."""
        x, y, width, height = one["place"]
        return [self.kpi(one["name"], one["kpis"][0], one["place"], size_of(self.plan, one["kpis"], (x, y, min(width, PHONE), height), self.look["font"], True), True)]

    def kpi(self, name, kpi, place, size, alone=False):
        """The card of a KPI: its name, what it is, its number, and how it was before in the color of good or bad. alone: without that last part. Power BI would give it half of the box, and the number would not be big."""
        shown, look, every = f"{self.table}.{kpi['measure']}", self.look, lambda **more: card("default", **more)
        number = every(fontSize=size, horizontalAlignment="left", labelDisplayUnits=1, **({"fontColor": past_target(self.table, kpi, look["bad"], look["ink"])} if has_border(kpi) else {}))
        objects = {"value": [number], **{part: [every(show=False)] for part in ("label", "fillCustom", "outline", "accentBar", "divider")}, "layout": [every(backgroundShow=False, paddingUniform=whole(0))], "padding": [every(paddingUniform=whole(0))]}
        if focus.day_of(self.plan) and not alone:  # all of them have it, or the numbers of a row of cards would not be at the same height
            self.beside(objects, shown, self.text(helper(self.plan, kpi, "change")), rule(self.table, helper(self.plan, kpi, "better"), look["good"], look["bad"], look["soft"]) if kpi["compare"] != "none" and kpi["good"] else color(look["soft"]))
        said = about(self.plan, kpi)
        return visual(name, "cardVisual", place, kpi["name"], self.alt("card", name=kpi["name"], unit=kpi["unit"]), {"Data": [self.measure(kpi["measure"])]}, objects=objects,
                      around={**self.boxed(), "padding": NEAR, "title": [card(show=True, text=kpi["name"], titleWrap=True, fontSize=12)], **({"subTitle": [card(show=True, text=said, titleWrap=True, fontSize=10)]} if said else {})}, phone=self.phone(max(place[3], CARD[0])))

    def boxed(self):
        """The box of a card: the theme does not give it to the ones that Power BI calls new."""
        look = self.look
        return {"background": [card(show=True, color=color(look["card"]), transparency=0)], "border": [card(show=True, color=color(look["line"]), radius=0 if look["contrast"] == "high" else 8, width=1)]}

    def drawn(self, one, kind, roles, sort=None, objects=None, high=280, **more):
        """A piece with its title, and the line under it. Without a theme, its box has to be said."""
        said = {"name": one["kpis"][0]["name"], "names": ", ".join(kpi["name"] for kpi in one["kpis"]), **{part: self.column(one[part])["column"].lower() for part in focus.GROUPS if part in one}}
        return [visual(one["name"], kind, one["place"], one["title"], self.alt(one["kind"], **{"by": said.get("over"), **said}), roles, sort, objects or {}, {**({} if self.look["theme"] else self.boxed()), **self.around(one)}, self.phone(high), **more)]

    def values(self, one):
        return [self.measure(kpi["measure"]) for kpi in one["kpis"]]

    def in_steps(self, one):
        """The same, each one with its short name: the steps of a chart have little room for them, and Power BI cuts the ones that do not fit."""
        return [{**field(self.measure(kpi["measure"])), "displayName": kpi["short"]} for kpi in one["kpis"]]

    def goal(self, kpi):
        """The target of a KPI, as a line that goes from one side to the other."""
        if kpi["target"] is None:
            return {}
        ink = color(self.look["ink"])
        return {"y1AxisReferenceLine": [{**card(show=True, displayName=self.words["goal"], value=kpi["target"], lineColor=ink, style="dashed", transparency=0, width=1, dataLabelShow=True, dataLabelText="ValueAndName", dataLabelColor=ink, dataLabelHorizontalPosition="right"), "selector": {"id": "1"}}]}

    def under(self, one):
        """What a chart that goes along the time has around. The days, the months and the hours are numbers in a row, and Power BI writes as many of them as fit. The days of the week are names, and all of them are
        written. By itself, it takes the axis and the names away from the charts that it thinks small: not here. And with two things or more, which one is which goes over the chart."""
        row = one["over"] in (focus.day_of(self.plan), focus.column_of(self.plan, "start"), focus.column_of(self.plan, "hour"))
        names = focus.DAYS[self.plan["language"]] if one["over"] == focus.column_of(self.plan, "weekday") else ()
        tight = names and max(style.wide(name, 12, self.look["font"]) for name in names) > 0.8 * (one["place"][2] - 70) / len(names)  # Power BI puts them askew and cuts them if one does not fit: «Wed…»
        return {"general": [card(responsive=False)], "categoryAxis": [card(showAxisTitle=False, fontSize=8 if tight else 9, axisType="Scalar" if row else "Categorical")], "valueAxis": [card(showAxisTitle=False, fontSize=9)],
                "legend": [card(show=len(one["kpis"]) > 1, position="Top", fontSize=9)]}

    def line(self, one):
        over = self.column(one["over"])
        return self.drawn(one, "lineChart", {"Category": [over], "Y": self.values(one)}, (over, "Ascending"), {**self.under(one), "lineStyles": [card(showMarker=True)], **self.goal(one["kpis"][0])}, 240)

    def months(self, one):
        over = self.column(one["over"])
        return self.drawn(one, "clusteredColumnChart", {"Category": [over], "Y": self.values(one)}, (over, "Ascending"), self.under(one), 240)

    def multiples(self, one):
        """The same line for each thing, all of them with the same axis: one that does not go like the others is seen at once. In a phone there are fewer in each row."""
        over, things = self.column(one["over"]), many(self.plan, one)
        grid = lambda rows, columns: {"smallMultiplesLayout": [card(layoutType="custom", rowCount=whole(rows), columnCount=whole(columns), gridLineShow=False)]}
        rows = -(-things // 2)
        found = self.drawn(one, "lineChart", {"Category": [over], "Rows": [self.column(one["by"])], "Y": self.values(one)}, (over, "Ascending"),
                           {**grid(*panels(things, *one["place"][2:])), **self.under(one), "subheader": [card(fontSize=9)]}, HEAD + 20 + 100 * min(rows, 6))
        return [{**found[0], "in_phone": grid(min(rows, 6), min(things, 2))}]

    def heat(self, one):
        rows, columns, number = self.column(one["rows"]), self.column(one["columns"]), self.values(one)[0]
        middle = [{"properties": {"alignment": literal("Center")}, "selector": {"metadata": field(number)["queryRef"]}}]
        order = (rows, "Ascending") if one["rows"] in focus.time_columns(self.plan) else (number, "Descending")  # the days of the week go in their order, and the rest, from more to less
        return self.drawn(one, "pivotTable", {"Rows": [rows], "Columns": [columns], "Values": [number]}, order,
                          {"columnHeaders": [card(autoSizeColumnWidth=True, columnAdjustment="growToFit", alignment="Center")], "subTotals": [card(rowSubtotals=False, columnSubtotals=False)], "grid": [card(rowPadding=self.air(one))], "columnFormatting": middle,
                           "values": self.shades([{"table": self.table, "name": one["kpis"][0]["measure"]}])}, 320)

    def air(self, one):
        """The room over and under each row, so that all of them are seen without going down, and there is no hole under them: with 2 rows they are wide, and with 12 they are close to each other. The names of the
        columns are one row more, 9 higher than the rest. What the title, the line under it and a row take was measured in Fabric, with three fonts."""
        line, rows = style.high(1, self.look["font"]), 1 + many(self.plan, one) + (many(self.plan, one, 1) + 1 if one["kind"] == "statement" else 0)
        each = (one["place"][3] - 100 / 3 * line - 23 - 9) / rows
        return max(0, min(20 if one["kind"] == "heat" else 8, int((each - 40 / 3 * line - 3) / 2)))

    def steps(self, one, label, high):
        """Several numbers, one under the other, each one as wide as it is big."""
        return self.drawn(one, "funnel", {"Y": self.in_steps(one)}, None, {"labels": [card(show=True, labelDisplayUnits=1, funnelLabelStyle=label)], "percentBarLabel": [card(show=False)], "categoryAxis": [card(fontSize=9)]}, high)

    def funnel(self, one):
        return self.steps(one, "Data, percent of previous", 320)

    def pyramid(self, one):
        """From the few that are serious to the many that are only a warning. It has no percentages: a scare does not turn into an accident."""
        return self.steps(one, "Data", 240)

    def path(self, one):
        """The steps of something, from the left to the right, each one in an arrow: how many get there, and how many are left of the ones of the step before."""
        every, look = lambda **more: card("default", **more), self.look
        objects = {"layout": [every(orientation=whole(0), columnCount=whole(len(one["kpis"])), rowCount=whole(1), cellPadding=whole(6), backgroundShow=False)], "shapeCustomRectangle": [every(tileShape="arrowPentagon")],
                   "fillCustom": [every(show=True, fillColor=color(look["low"]), transparency=0)], "outline": [every(show=False)], "accentBar": [every(show=False)], "divider": [every(show=False)],
                   "label": [every(show=True, position="aboveValue", fontSize=10, fontColor=color(look["text"]))], "value": [every(fontSize=18, horizontalAlignment="left", labelDisplayUnits=1)]}
        for kpi in one["kpis"][1:]:
            self.beside(objects, f"{self.table}.{kpi['measure']}", self.text(helper(self.plan, kpi, "step")), color(look["soft"]))
        found = self.drawn(one, "cardVisual", {"Data": self.in_steps(one)}, None, objects, 420)
        found[0]["visual"]["visualContainerObjects"] |= {**self.boxed(), "padding": NEAR}
        return found

    def beside(self, objects, shown, text, ink):
        """The line under the number of a card: a text of the model, without its name, and without the grey box and the margins that Power BI puts around it. Those two go for all the lines at once: said for one of them, they are not looked at."""
        it = {"metadata": shown, "id": "before"}
        objects.setdefault("referenceLabel", [card("default", backgroundShow=False, paddingIndividual=False, paddingUniform=whole(0))])
        objects.setdefault("cardCalloutArea", [card("default", show=False, paddingUniform=whole(0))])
        for part, one in {"referenceLabel": {"properties": {"value": text}, "selector": {"data": [{"dataViewWildcard": {"matchingOption": 0}}], "metadata": shown, "id": "before", "order": 0}},
                          "referenceLabelTitle": {"properties": {"show": literal(False)}, "selector": it},
                          "referenceLabelValue": {"properties": {"valueFontSize": literal(11), "valueFontFamily": literal(self.look["font"]), "textWrap": literal(True), "valueFontColor": ink}, "selector": it}}.items():
            objects.setdefault(part, []).append(one)

    def bars(self, one):
        kpi, by, number = one["kpis"][0], self.column(one["by"]), self.values(one)[0]
        least = one.get("look") == "least"
        return self.drawn(one, "clusteredBarChart", {"Category": [by], "Y": [number]}, (number, "Ascending" if least else "Descending"), {**QUIET, **NAMES}, **({} if least else {"filterConfig": above_zero(one["name"], self.table, kpi["measure"])}))

    def waterfall(self, one):
        """From nothing to the result: what adds goes up, what takes away goes down, and the last bar is what is left."""
        order, edges = self.measure(helper(self.plan, one["kpis"][0], "order")), {part: self.text(helper(self.plan, one["kpis"][0], edge)) for part, edge in (("start", "bottom"), ("end", "top"))}
        return self.drawn(one, "waterfallChart", {"Category": [self.column(one["by"])], "Y": self.values(one), "Tooltips": [order]}, (order, "Descending"),
                          {**QUIET, "valueAxis": [card(show=False, showAxisTitle=False, gridlineShow=False, **edges)], "labels": [card(show=True, labelDisplayUnits=1, labelPosition="OutsideEnd")], "legend": [card(show=False)], "sentimentColors": [card(increaseFill=color(self.look["good"]), decreaseFill=color(self.look["bad"]), totalFill=color(self.look["ink"]))]}, 360)

    def statement(self, one):
        """The numbers of an area as they are always read: each part, with what is inside of it."""
        rows = [self.column(one["rows"]), self.column(one["within"])]
        names = [f"{self.table}.{row['column']}" for row in rows]
        opened = [{"queryRefs": [names[0]], "isCollapsed": False, "identityKeys": [{"Column": {"Expression": {"SourceRef": {"Entity": self.table}}, "Property": rows[0]["column"]}}], "isPinned": True}, {"queryRefs": [names[1]], "isCollapsed": True, "isPinned": True}]
        found = self.drawn(one, "pivotTable", {"Rows": rows, "Values": self.values(one)}, (self.values(one)[0], "Descending"),
                           {"columnHeaders": [card(autoSizeColumnWidth=True, columnAdjustment="growToFit")], "rowHeaders": [card(showExpandCollapseButtons=False, stepped=True)], "grid": [card(rowPadding=self.air(one))], "values": self.red(one["kpis"][1:])}, 420)
        found[0]["visual"]["expansionStates"] = [{"roles": ["Rows"], "levels": opened, "root": {}}]
        return found

    def scatter(self, one):
        """A point for each thing, and a line with what comes back for each unit that is spent, all together: the ones over it do better than the rest."""
        across, up, *size = one["kpis"]
        axis = lambda kpi: [card(showAxisTitle=True, titleText=kpi["name"], titleFontSize=10)]
        return self.drawn(one, "scatterChart", {"Category": [self.column(one["by"])], "X": [self.measure(across["measure"])], "Y": [self.measure(up["measure"])], **({"Size": [self.measure(size[0]["measure"])]} if size else {})}, None,
                          {"categoryLabels": [card(show=True, fontSize=10)], "categoryAxis": axis(across), "valueAxis": axis(up), "legend": [card(show=False)], "bubbles": [card(bubbleSize=-10, preventOverflow=True)],
                           "ratioLine": [card(show=True, displayName=self.words["ratio"], lineColor=color(self.look["ink"]), style="dashed", transparency=0, width=1)]}, 320)  # with a selector, as the other lines have, it is not drawn

    def details(self, one):
        """A row for each thing, with several numbers, and a color behind the one that matters most."""
        by, numbers = self.column(one["by"]), self.values(one)
        colored = painted(one)
        return self.drawn(one, "tableEx", {"Values": [by, *numbers]}, (numbers[0], "Ascending" if one.get("look") == "least" else "Descending"),
                          {"columnHeaders": [card(autoSizeColumnWidth=True, columnAdjustment="growToFit")], "grid": [card(rowPadding=self.air(one))], "values": [*(self.shades([{"table": self.table, "name": colored["measure"]}]) if colored else []), *self.red(one["kpis"])], "total": [card(totals=False)]}, 320)

    def red(self, kpis):
        """In a table, the numbers that are on the wrong side of their target, or under zero where that is bad."""
        rows = {"dataViewWildcard": {"matchingOption": 1}}
        return [{"properties": {"fontColor": past_target(self.table, kpi, self.look["bad"])}, "selector": {"data": [rows], "metadata": f"{self.table}.{kpi['measure']}"}}
                for kpi in kpis if has_border(kpi)]

    # the top of a page, and the pages

    def top(self, title, seen, picks, button):
        """The band with what the page is, and at its right the lists to choose what is seen, and the button that goes to the other page."""
        strip, found, right, words, alt, link = 6 if self.look["theme"] else 1, [], PAGE[0] - EDGE, *button
        height, width = BAND - strip, round(self.wide(words, 11)) + 32
        right -= width
        found.append(self.button("go", right, width, words, alt, link))
        for name, one in reversed(picks):
            right -= 8 + 164
            header = {"data": [card(mode="Dropdown")], "header": [card(show=True, text=one["column"], textSize=10)]}
            found.append(visual(name, "slicer", (right, (height - 58) // 2, 164, 58), None, self.alt("pick", by=one["column"].lower()), {"Values": [one]}, (one, "Ascending"), header, {"padding": [card(top=2, bottom=2, left=8, right=8)]}))
        left = 0
        if self.logo:
            left = EDGE + self.logo["width"] + GAP
            found.append(self.picture(left, height))
        line = visual("strip", "shape", (0, height, PAGE[0], strip), None, pages.WORDS[self.plan["language"]]["alt"]["strip"], objects={"shape": [card(tileShape="rectangle")], "fill": [card(show=True), card("default", fillColor=color(self.look["accent" if self.look["theme"] else "line"]), transparency=0)], "outline": [card(show=False)]},
                      around={"background": [card(show=False)], "border": [card(show=False)], "padding": [card(top=0, bottom=0, left=0, right=0)]}, last=True)
        return [*self.name(title, seen, left, right - 8, height), *reversed(found), line]

    def name(self, title, seen, left, right, height):
        """What the page is, over the color of the style, and under it, in a small letter, which days are seen: a measure of the model. It is a shape of which only the title and the subtitle are used: a subtitle can be a measure. A card would put a white box behind it, and a text box, a bar to go down."""
        look, wide = self.look, right - left
        size = next((size for size in (20, 18, 16, 14) if self.wide(title, size) <= wide - EDGE - GAP), 14)
        letter = {"show": True, "fontColor": color(look["on_brand"]), "titleWrap": False}
        high = 4 / 3 * style.high(size + (10 if seen else 0), look["font"]) + (6 if seen else 0)  # what the two lines take, and the air between them
        around = {"border": [card(show=False)], "background": [card(show=True, color=color(look["brand"]), transparency=0)], "padding": [card(top=max(2, round((height - high) / 2)), bottom=0, left=EDGE, right=GAP)],
                  "title": [card(text=style.cut(title, (wide - EDGE - GAP) / 1.1, size * 4 / 3, look["font"]), fontSize=size, bold=True, **letter)], **({"subTitle": [card(text=self.text(seen), fontSize=10, **letter)]} if seen else {})}
        return [visual("title", "shape", (left, 0, wide, height), title, pages.WORDS[self.plan["language"]]["alt"]["title"].format(title=title), objects={"shape": [card(tileShape="rectangle")], "fill": [card(show=False)], "outline": [card(show=False)]}, around=around)]

    def text(self, name):
        """A text that is a measure of the model, for a title or for what goes under a number."""
        return {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": self.table}}, "Property": name}}}

    def picture(self, left, height):
        """The logo, over white: most of them are made for it."""
        inside = {"imageUrl": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": self.logo["name"]}}}}
        white = {"background": [card(show=True, color=color("#FFFFFF"), transparency=0)], "border": [card(show=False)], "padding": [card(top=(BAND - 6 - 40) // 2, bottom=height - (BAND - 6 + 40) // 2, left=EDGE, right=GAP)]}
        return visual("logo", "image", (0, 0, left, height), None, pages.WORDS[self.plan["language"]]["alt"]["logo"].format(project=self.project), objects={"general": [{"properties": inside}], "imageScaling": [card(imageScalingType="Fit")]}, around=white)

    def picks(self):
        return [(name, self.column(column)) for name, column in picks(self.plan)]

    def main(self):
        found = [piece for one in self.pieces for piece in getattr(self, one["kind"])(one)]
        go = (self.words["how"], self.alt("how"), {"type": "PageNavigation", "navigationSection": "how"})
        seen = SEEN[self.plan["language"]] if focus.day_of(self.plan) else None
        return self.page("main", self.approach["name"], [*self.top(self.project, seen, self.picks(), go), *found])

    def how(self):
        """The page that says how each number is read: what it answers, how it is worked out with their columns, and what to be careful with."""
        self.down, every = 0, focus.kpis(self.plan)
        some = [self.spread(len(every), columns) for columns in ((1,) if len(every) < 3 else (2, 3, 4))]
        letter = lambda spread: min(self.fitted(self.says(kpi), place) for kpi, place in zip(every, spread))  # with many KPIs, more of them in each line, if that way the letter is bigger
        best = max(some, key=letter)
        found = [self.note(f"note_{number}", kpi, place) for number, (kpi, place) in enumerate(zip(every, best), 1)]
        go = (self.words["back"], self.alt("back"), {"type": "PageNavigation", "navigationSection": "main"})
        return self.page("how", self.words["how"], [*self.top(self.words["title"].format(name=self.approach["name"]), None, [], go), *found])

    def spread(self, many, columns):
        """The places of the notes, with so many in each line."""
        lines = -(-many // columns)
        high = min(200, (PAGE[1] - BAND - GAP - EDGE - GAP * (lines - 1)) // lines)
        across = [(x, width) for x, _, width, _ in pages.row(columns, 0, 0)]
        return [(across[number % columns][0], BAND + GAP + number // columns * (high + GAP), across[number % columns][1], high) for number in range(many)]

    def says(self, kpi):
        """What the note of a KPI says, line by line: [(in bold, the rest, how big)]."""
        words = self.words
        return [(kpi["name"], "", 13), ("", kpi["asks"] or words["own"], 10), (words["worked"], focus.in_words(self.plan, kpi) + ".", 10), ("", words[kpi["good"] or "none"] + (" " + words["few"].format(number=kpi["few"][1]) if kpi["few"] else ""), 10), *([(words["beware"], kpi["beware"], 10)] if kpi["beware"] else [])]

    def note(self, name, kpi, place):
        look, parts = self.look, self.says(kpi)
        size = self.fitted(parts, place)
        run = lambda text, points, bold, ink: {"value": text, "textStyle": {"fontFamily": look["font"], "fontSize": f"{points}pt", "color": ink, **({"fontWeight": "bold"} if bold else {})}}
        lines = [{"textRuns": [run(text, points - (10 - size) * (points == 10), bold, ink) for text, bold, ink in ((head, True, look["ink"] if points == 13 else look["text"]), (rest, False, look["text"])) if text]} for head, rest, points in parts]
        return visual(name, "textbox", place, None, self.alt("note", name=kpi["name"]), objects={"general": [{"properties": {"paragraphs": lines}}]}, phone=self.phone(self.needs(parts, PHONE, 10)),
                      around={**self.boxed(), "padding": [card(top=8, bottom=6, left=12, right=12)]})

    def needs(self, parts, width, size):
        """About how high these lines are in that width, with their letter in that size."""
        high = 0
        for head, rest, points in parts:
            points = size if points == 10 else points
            high += -(-self.wide(head + rest, points) // (width - 28)) * points * 1.85
        return round(high) + 18

    def fitted(self, parts, place):
        """The biggest letter with which a note fits in its place."""
        return next((size for size in (10, 9) if self.needs(parts, place[2], size) <= place[3]), 8)


def report(plan, state, folder):
    """The whole report of a project with an approach."""
    look, schema = style.make(plan.get("style") or "clean"), pages.SCHEMA
    made = Report(plan, state, look, pages.logo_of(plan, folder))
    if not made.pieces:
        stop("this approach has nothing to show with the plan that there is. Choose its KPIs again, with report-style.")
    found = [made.main(), made.how()]
    definitions.report_reads(state["items"]["model"], folder)
    definitions.write(folder / "definition/version.json", {"$schema": schema + "versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    pages.about_report(plan, look, made.logo, folder)
    definitions.write(folder / "definition/pages/pages.json", {"$schema": schema + "pagesMetadata/1.0.0/schema.json", "pageOrder": ["main", "how"], "activePageName": "main"})
    for page in found:
        pages.write_page(folder, page)
