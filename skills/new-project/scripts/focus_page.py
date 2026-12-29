"""The page of an approach: which pieces this project can have, where each one goes, and the question that each one answers. Each area has its own shape, and it comes from focus.json.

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

CARD = 150  # how high the card of a KPI is: its name, what it is in two lines, its number, and how it was before
FEW_DAYS = 62  # with less than two months, a line by month would have one or two points: it goes by day
WHOLE = {"expr": {"Literal": {"Value": "0L"}}}  # a 0 without decimals: some of the options of a card do not take the other one

WORDS = {
    "en": {"month": "Month", "how": "How to read it", "back": "Back to the report", "title": "How to read it: {name}",
           "target": "Target: {value}", "goal": "Target", "since": "{what}, adding up since January 1", "by_month": "{what}, month by month", "by_day": "{what}, day by day",
           "most": "{what}. Highest: {who} ({value})", "first": "{what}. First: {who}, {share} of the total", "loss": "Most are lost from {before} to {after}: {share}", "step": "{share} of the ones before",
           "worked": "How it is worked out: ", "beware": "Careful: ", "up": "It is good news when it goes up.", "down": "It is good news when it goes down.", "none": "Going up is not good or bad by itself.", "own": "A KPI of your own.",
           "alt": {"card": "Card: {name}. {unit}", "line": "Line: {name}, {by} by {by}.", "heat": "Table with colors: {name} by {rows} and {columns}. The stronger the color, the higher the number.", "pyramid": "Three steps, one over the other, with how many there are of each: {names}.",
                   "funnel": "Funnel, from the first step to the last one: {names}.", "bars": "Bars: {name} by {by}, from the highest to the lowest.", "how": "Button that goes to the page that says how each number is read.", "back": "Button that goes back to the report.",
                   "pick": "List to choose what is seen, by {by}.", "note": "How to read {name}."}},
    "es": {"month": "Mes", "how": "Cómo se lee", "back": "Volver al informe", "title": "Cómo se lee: {name}",
           "target": "Objetivo: {value}", "goal": "Objetivo", "since": "{what}, sumando desde el 1 de enero", "by_month": "{what}, mes a mes", "by_day": "{what}, día a día",
           "most": "{what}. Donde más: {who} ({value})", "first": "{what}. Lo primero: {who}, el {share} del total", "loss": "Donde más se pierden, de {before} a {after}: el {share}", "step": "el {share} de los de antes",
           "worked": "Cómo se calcula: ", "beware": "Cuidado: ", "up": "Es buena noticia que suba.", "down": "Es buena noticia que baje.", "none": "Que suba no es bueno ni malo por sí solo.", "own": "Un KPI tuyo.",
           "alt": {"card": "Tarjeta: {name}. {unit}", "line": "Línea: {name}, por {by}.", "heat": "Tabla con colores: {name} por {rows} y {columns}. Cuanto más fuerte es el color, más alto es el número.", "pyramid": "Tres escalones, uno encima de otro, con cuántos hay de cada: {names}.",
                   "funnel": "Embudo, del primer paso al último: {names}.", "bars": "Barras: {name} por {by}, de más a menos.", "how": "Botón que va a la página que explica cada número.", "back": "Botón que vuelve al informe.",
                   "pick": "Lista para elegir qué se ve, por {by}.", "note": "Cómo se lee {name}."}},
}


# ---------------------------------------------------------------- which pieces, and where

def first(names, there):
    """The first of these that this project has. None if it has none."""
    return next((there(name) for name in names if there(name)), None)


def resolved(plan, leaf, days=None):
    """A piece of focus.json with what this project has for it: its KPIs, its columns and its title. None if something that it needs is not there."""
    kind, language, numbers = leaf["piece"], plan["language"], focus.numbers(plan)
    if kind == "cards":
        kept = [numbers[one["id"]] if one["id"] != focus.OWN else own for one, own in zip(plan["focus"]["kpis"], focus.kpis(plan)) if one["id"] not in leaf.get("without", [])][:leaf["most"]]
        return {"kind": kind, "kpis": kept, "wide": min(leaf["wide"], len(kept))} if kept else None
    every = [numbers[one] for one in leaf.get("all", leaf.get("of", [])) if one in numbers]
    if len(every) < leaf.get("least", 1):
        return None
    found, roles = {"kind": kind, "kpis": every if "all" in leaf else every[:1]}, []
    if kind in ("line",):
        found["by"] = focus.column_of(plan, "day" if days and days <= FEW_DAYS else "month")
        if not found["by"]:
            return None
    for part in ("rows", "columns", "by"):
        if part in leaf:
            role = first(leaf[part], lambda name: name if name not in roles and focus.column_of(plan, name) else None)
            if not role:
                return None
            roles.append(role)
            found[part] = focus.column_of(plan, role)
    titles = leaf[language]
    found["title"] = titles if isinstance(titles, str) else titles.get(" ".join(roles)) or titles[roles[-1]]
    if "note" in leaf:
        found["note"] = leaf["note"][language]
    return found


def kept(plan, tree, days=None):
    """The tree of a page with only the pieces that this project has data for. None if there are none."""
    if "piece" in tree:
        return resolved(plan, tree, days)
    way = "across" if "across" in tree else "down"
    parts = [(weight, one) for weight, part in tree[way] if (one := kept(plan, part, days))]
    return {way: parts} if len(parts) > 1 else parts[0][1] if parts else None


def tall(tree):
    """How high a part of the page has to be, if that does not depend on the room: the cards are always the same, whatever there is beside them. None if it takes what is left."""
    if tree.get("kind") == "cards":
        lines = -(-len(tree["kpis"]) // tree["wide"])
        return lines * CARD + (lines - 1) * GAP
    return None


def places(tree, x, y, width, height):
    """The pieces of a tree, each one with its place: first the ones of the left, and from the top to the bottom."""
    if "kind" in tree:
        return [{**tree, "place": (x, y, width, height)}]
    way = "across" if "across" in tree else "down"
    parts, whole = tree[way], (width if way == "across" else height) - GAP * (len(tree[way]) - 1)
    fixed = [tall(one) if way == "down" else None for _, one in parts]
    if None not in fixed:  # only cards, one over the other: they share all of it
        fixed = [None] * len(parts)
    rest, weights = whole - sum(one or 0 for one in fixed), sum(weight for (weight, _), one in zip(parts, fixed) if one is None)
    found, place = [], x if way == "across" else y
    for (weight, one), size in zip(parts, fixed):
        size = size or round(rest * weight / weights)
        found += places(one, place, y, size, height) if way == "across" else places(one, x, place, width, size)
        place += size + GAP
    return found


def pieces(plan, days=None):
    """What the page of a plan shows, each piece with its name, its place, and what its title and the line under it say."""
    tree = kept(plan, focus.approach_of(plan)["page"], days)
    found = places(tree, EDGE, BAND + GAP, PAGE[0] - 2 * EDGE, PAGE[1] - BAND - GAP - EDGE)
    for number, one in enumerate(found, 1):
        one["name"] = f"{one['kind']}_{number}"
        one["says"] = said_of(plan, one)
    return found


def said_of(plan, one):
    """The line under the title of a piece: a text that is always the same, or what has to be looked for in the data to finish it."""
    words, what = WORDS[plan["language"]], one["kpis"][0]
    if one["kind"] == "cards":
        return None
    if "note" in one:
        return {"text": one["note"]}
    if one["kind"] == "line":
        return {"text": words["since" if what["over"] == "year" else "by_day" if one["by"] == focus.day_of(plan) else "by_month"].format(what=what["name"])}
    if one["kind"] == "heat":
        return {"text": words["most"], "look": "most", "by": [one["rows"], one["columns"]], "empty": what["name"]}
    if one["kind"] == "bars":  # a part of the total can only be said of what is added up, and not of a rate
        return {"text": words["most" if what["made"] else "first"], "look": "most", "by": [one["by"]], "empty": what["name"]}
    if one["kind"] == "funnel":
        return {"text": words["loss"], "look": "loss", "empty": ""}
    return None


def named(plan, one):
    """How the measure with the line under the title of a piece is called in the model."""
    return {"en": "Answer: {}", "es": "Respuesta: {}"}[plan["language"]].format(one["title"])


FOLDERS = {"en": ("KPIs", "Texts of the report"), "es": ("KPIs", "Textos del informe")}  # where the model keeps the measures of an approach: the ones for people, and the ones that only its report uses


def helper(plan, kpi, which):
    """How the two measures that go with a KPI are called: how it was before, and if that is better."""
    return {"en": {"change": "{}, compared", "better": "{}, better or worse"}, "es": {"change": "{}, comparado", "better": "{}, mejor o peor"}}[plan["language"]][which].format(kpi["name"])


# ---------------------------------------------------------------- the model

def measures(plan, days=None):
    """What the model needs besides the totals, in its order: [{"name", "formula", "format", "about", "hidden", "folder"}]. The texts are hidden: they are only for this report."""
    dax, found, (for_people, for_report) = focus.Dax(plan), [], FOLDERS[plan["language"]]
    for kpi in focus.kpis(plan):
        if kpi["made"]:
            found.append({"name": kpi["measure"], "formula": dax.value(kpi), "format": kpi["format"], "about": " ".join(filter(None, (kpi["asks"], kpi["unit"] and kpi["unit"] + "."))), "hidden": False, "folder": for_people})
        if kpi["compare"] != "none" or "since" in focus.specials_in(kpi["tree"]):
            found.append({"name": helper(plan, kpi, "change"), "formula": dax.change(kpi), "format": None, "about": "", "hidden": True, "folder": for_report})
        if kpi["compare"] != "none" and kpi["good"]:
            found.append({"name": helper(plan, kpi, "better"), "formula": dax.better(kpi), "format": "0", "about": "", "hidden": True, "folder": for_report})
    for one in pieces(plan, days):
        if one["says"] and "look" in one["says"]:
            found.append({"name": named(plan, one), "formula": dax.sentence(one), "format": None, "about": "", "hidden": True, "folder": for_report})
    return found


# ---------------------------------------------------------------- the report

def rule(table, measure, good, bad):
    """A color that a measure decides: 1 is good and -1 is bad. With 0, or with nothing, it is the one that the theme gives."""
    left = {"Measure": {"Expression": {"SourceRef": {"Entity": table}}, "Property": measure}}
    cases = [{"Condition": {"Comparison": {"ComparisonKind": 0, "Left": left, "Right": {"Literal": {"Value": f"{sign}D"}}}}, "Value": {"Literal": {"Value": f"'{code}'"}}} for sign, code in ((1, good), (-1, bad))]
    return {"solid": {"color": {"expr": {"Conditional": {"Cases": cases}}}}}


def past_target(table, kpi, bad):
    """The color of a number when it is on the wrong side of its target."""
    wrong = {"up": 3, "down": 1}[kpi["good"]]  # 3 is less than, and 1 is more than
    left = {"Measure": {"Expression": {"SourceRef": {"Entity": table}}, "Property": kpi["measure"]}}
    return {"solid": {"color": {"expr": {"Conditional": {"Cases": [{"Condition": {"Comparison": {"ComparisonKind": wrong, "Left": left, "Right": {"Literal": {"Value": f"{kpi['target']}D"}}}}, "Value": {"Literal": {"Value": f"'{bad}'"}}}]}}}}}


def above_zero(name, table, measure):
    """The filter of a piece that leaves out what has nothing: a bar of 0 is only a name without a bar."""
    inside = {"Measure": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": measure}}
    return {"filters": [{"name": f"{name}_above_zero", "field": field({"table": table, "measure": measure})["field"], "type": "Advanced", "howCreated": "User", "isHiddenInViewMode": True,
                         "filter": {"Version": 2, "From": [{"Name": "t", "Entity": table, "Type": 0}], "Where": [{"Condition": {"Comparison": {"ComparisonKind": 1, "Left": inside, "Right": {"Literal": {"Value": "0D"}}}}}]}}]}


QUIET = {"categoryAxis": [card(showAxisTitle=False)], "valueAxis": [card(show=False, gridlineShow=False)], "labels": [card(show=True, labelDisplayUnits=1)]}  # with its number in each bar, the lines behind are only noise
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
        text = {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": self.table}}, "Property": named(self.plan, one)}}} if "look" in says else says["text"]
        return {"subTitle": [card(show=True, text=text, titleWrap=True)]}

    # the pieces, one by one

    def cards(self, one):
        x, y, width, height = one["place"]
        lines = -(-len(one["kpis"]) // one["wide"])
        high, found = (height - GAP * (lines - 1)) / lines, []
        for line in range(lines):
            some = one["kpis"][line * one["wide"]:(line + 1) * one["wide"]]
            for kpi, (left, _, wide, _) in zip(some, pages.row(len(some), 0, 0, x, x + width)):  # the last line can have fewer, and then they are wider
                found.append(self.kpi(f"{one['name']}_{len(found) + 1}", kpi, (left, round(y + line * (high + GAP)), wide, round(high))))
        return found

    def kpi(self, name, kpi, place, size=26):
        """The card of a KPI: its name, what it is, its number, and how it was before in the color of good or bad."""
        shown, look, every = f"{self.table}.{kpi['measure']}", self.look, lambda **more: card("default", **more)
        about = ". ".join(filter(None, (kpi["unit"], kpi["target"] is not None and self.words["target"].format(value=focus.written(kpi["target"], kpi["format"], self.plan["language"])))))
        number = every(fontSize=size, horizontalAlignment="left", labelDisplayUnits=1)
        if kpi["target"] is not None and kpi["good"]:
            number["properties"]["fontColor"] = past_target(self.table, kpi, look["bad"])
        objects = {"value": [number], "label": [every(show=False)], "fillCustom": [every(show=False)], "outline": [every(show=False)], "accentBar": [every(show=False)], "divider": [every(show=False)],
                   "layout": [every(backgroundShow=False, paddingUniform=WHOLE, calloutSize=58)], "padding": [every(paddingUniform=WHOLE)]}
        if kpi["compare"] != "none" or "since" in focus.specials_in(kpi["tree"]):
            it, only = {"metadata": shown, "id": "before"}, kpi["compare"] != "none" and kpi["good"]
            before = {"value": {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": self.table}}, "Property": helper(self.plan, kpi, "change")}}}}
            objects |= {"referenceLabel": [{"properties": {**before, "backgroundShow": literal(False), "paddingUniform": WHOLE}, "selector": {"data": [{"dataViewWildcard": {"matchingOption": 0}}], "metadata": shown, "id": "before", "order": 0}}],
                        "referenceLabelTitle": [{"properties": {"show": literal(False)}, "selector": it}],
                        "referenceLabelValue": [{"properties": {"valueFontSize": literal(11), "textWrap": literal(True), "valueFontColor": rule(self.table, helper(self.plan, kpi, "better"), look["good"], look["bad"]) if only else color(look["soft"])}, "selector": it}]}
        boxed = {"background": [card(show=True, color=color(look["card"]), transparency=0)], "border": [card(show=True, color=color(look["line"]), radius=0 if look["contrast"] == "high" else 8, width=1)]}
        return visual(name, "cardVisual", place, kpi["name"], self.alt("card", name=kpi["name"], unit=kpi["unit"]), {"Data": [self.measure(kpi["measure"])]}, objects=objects,
                      around={**boxed, **({"subTitle": [card(show=True, text=about, titleWrap=True, fontSize=10)]} if about else {})}, phone=self.phone(CARD))

    def line(self, one):
        kpi, by = one["kpis"][0], self.column(one["by"])
        objects = {"categoryAxis": [card(showAxisTitle=False, axisType="Categorical")], "valueAxis": [card(showAxisTitle=False)], "lineStyles": [card(showMarker=True)]}
        if kpi["target"] is not None:
            objects["y1AxisReferenceLine"] = [{"properties": {part: value if isinstance(value, dict) else literal(value) for part, value in {
                "show": True, "displayName": self.words["goal"], "value": kpi["target"], "lineColor": color(self.look["ink"]), "style": "dashed", "transparency": 0, "width": 1,
                "dataLabelShow": True, "dataLabelText": "ValueAndName", "dataLabelColor": color(self.look["ink"]), "dataLabelHorizontalPosition": "right"}.items()}, "selector": {"id": "1"}}]
        return [visual(one["name"], "lineChart", one["place"], one["title"], self.alt("line", name=kpi["name"], by=by["column"].lower()), {"Category": [by], "Y": [self.measure(kpi["measure"])]}, (by, "Ascending"), objects, self.around(one), self.phone(240))]

    def heat(self, one):
        kpi, rows, columns = one["kpis"][0], self.column(one["rows"]), self.column(one["columns"])
        number = self.measure(kpi["measure"])
        middle = [{"properties": {"alignment": literal("Center")}, "selector": {"metadata": field(number)["queryRef"]}}]
        return [visual(one["name"], "pivotTable", one["place"], one["title"], self.alt("heat", name=kpi["name"], rows=rows["column"].lower(), columns=columns["column"].lower()), {"Rows": [rows], "Columns": [columns], "Values": [number]}, (number, "Descending"),
                       {"columnHeaders": [card(autoSizeColumnWidth=True, columnAdjustment="growToFit", alignment="Center")], "subTotals": [card(rowSubtotals=False, columnSubtotals=False)], "grid": [card(rowPadding=7)], "columnFormatting": middle,
                        "values": self.shades([{"table": self.table, "name": kpi["measure"]}])}, self.around(one), self.phone(320))]

    def pyramid(self, one):
        """From the few that are serious to the many that are only a warning. The piece of Power BI for it is the funnel, with the steps in the other order, and without its percentages: a scare does not turn into an accident."""
        return [visual(one["name"], "funnel", one["place"], one["title"], self.alt("pyramid", names=", ".join(kpi["name"] for kpi in one["kpis"])), {"Y": [self.measure(kpi["measure"]) for kpi in one["kpis"]]}, None,
                       {"labels": [card(show=True, labelDisplayUnits=1, funnelLabelStyle="Data")], "percentBarLabel": [card(show=False)]}, self.around(one), self.phone(240))]

    def funnel(self, one):
        return [visual(one["name"], "funnel", one["place"], one["title"], self.alt("funnel", names=", ".join(kpi["name"] for kpi in one["kpis"])), {"Y": [self.measure(kpi["measure"]) for kpi in one["kpis"]]}, None,
                       {"labels": [card(show=True, labelDisplayUnits=1, funnelLabelStyle="Data, percent of previous")], "percentBarLabel": [card(show=False)]}, self.around(one), self.phone(320))]

    def bars(self, one):
        kpi, by = one["kpis"][0], self.column(one["by"])
        number = self.measure(kpi["measure"])
        return [visual(one["name"], "clusteredBarChart", one["place"], one["title"], self.alt("bars", name=kpi["name"], by=by["column"].lower()), {"Category": [by], "Y": [number]}, (number, "Descending"), QUIET, self.around(one), self.phone(280),
                       filterConfig=above_zero(one["name"], self.table, kpi["measure"]))]

    # the top of a page, and the pages

    def top(self, title, under, picks, button):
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
        return [self.name(title, under, left, right - 8, height), *reversed(found), line]

    def name(self, title, under, left, right, height):
        """What the page is, over the color of the style, and under it, in a small letter, by which day everything goes."""
        room = right - left - EDGE - GAP
        size = next((size for size in (20, 18, 16, 14) if self.wide(title, size) <= room), 14)
        texts = [(style.cut(title, room / 1.1, size * 4 / 3, self.look["font"]), size, "bold"), (style.cut(under, room / 1.1, 10 * 4 / 3, self.look["font"]), 10, "normal")]
        lines = [{"textRuns": [{"value": text, "textStyle": {"fontFamily": self.look["font"], "fontSize": f"{size}pt", "fontWeight": weight, "color": self.look["on_brand"]}}], "horizontalTextAlignment": "left"} for text, size, weight in texts]
        return visual("title", "textbox", (left, 0, right - left, height), None, pages.WORDS[self.plan["language"]]["alt"]["title"].format(title=f"{title}. {under}"), objects={"general": [{"properties": {"paragraphs": lines}}]},
                      around={"background": [card(show=True, color=color(self.look["brand"]), transparency=0)], "border": [card(show=False)], "padding": [card(top=max(2, round((height - (size + 10) * 1.85) / 2)), bottom=0, left=EDGE, right=GAP)]})

    def picture(self, left, height):
        """The logo, over white: most of them are made for it."""
        inside = {"imageUrl": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": self.logo["name"]}}}}
        white = {"background": [card(show=True, color=color("#FFFFFF"), transparency=0)], "border": [card(show=False)], "padding": [card(top=(BAND - 6 - 40) // 2, bottom=height - (BAND - 6 + 40) // 2, left=EDGE, right=GAP)]}
        return visual("logo", "image", (0, 0, left, height), None, pages.WORDS[self.plan["language"]]["alt"]["logo"].format(project=self.project), objects={"general": [{"properties": inside}], "imageScaling": [card(imageScalingType="Fit")]}, around=white)

    def picks(self):
        """What can be chosen: the month, and the first thing that the page shares the numbers out by."""
        month, groups = focus.column_of(self.plan, "month"), [one for one in self.plan["focus"].get("with", {}).values() if one is not True]
        return [*([("pick_month", self.column(month))] if month else []), *([("pick_group", self.column(groups[0]))] if groups else [])]

    def main(self):
        found = [piece for one in self.pieces for piece in getattr(self, one["kind"])(one)]
        go = (self.words["how"], self.alt("how"), {"type": "PageNavigation", "navigationSection": "how"})
        return self.page("main", self.approach["name"], [*self.top(self.project, f"{self.approach['name']}. {self.approach['by']}", self.picks(), go), *found])

    def how(self):
        """The page that says how each number is read: what it answers, how it is worked out with their columns, and what to be careful with."""
        self.down, every, found = 0, focus.kpis(self.plan), []
        columns = 2 if len(every) > 2 else 1
        lines = -(-len(every) // columns)
        high = min(200, (PAGE[1] - BAND - GAP - EDGE - GAP * (lines - 1)) // lines)
        for number, kpi in enumerate(every):
            x, _, width, _ = pages.row(columns, 0, 0)[number % columns]
            found.append(self.note(f"note_{number + 1}", kpi, (x, BAND + GAP + number // columns * (high + GAP), width, high)))
        go = (self.words["back"], self.alt("back"), {"type": "PageNavigation", "navigationSection": "main"})
        return self.page("how", self.words["how"], [*self.top(self.words["title"].format(name=self.approach["name"]), self.approach["by"], [], go), *found])

    def note(self, name, kpi, place):
        words, look = self.words, self.look
        parts = [(kpi["name"], "", 13), ("", kpi["asks"] or words["own"], 10), (words["worked"], focus.in_words(self.plan, kpi) + ".", 10), ("", words[kpi["good"] or "none"], 10), *([(words["beware"], kpi["beware"], 10)] if kpi["beware"] else [])]
        size = self.fitted(parts, place)
        run = lambda text, points, bold, ink: {"value": text, "textStyle": {"fontFamily": look["font"], "fontSize": f"{points}pt", "color": ink, **({"fontWeight": "bold"} if bold else {})}}
        lines = [{"textRuns": [run(text, points - (10 - size) * (points == 10), bold, ink) for text, bold, ink in ((head, True, look["ink"] if points == 13 else look["text"]), (rest, False, look["text"])) if text]} for head, rest, points in parts]
        return visual(name, "textbox", place, None, self.alt("note", name=kpi["name"]), objects={"general": [{"properties": {"paragraphs": lines}}]}, phone=self.phone(self.needs(parts, PHONE, 10)),
                      around={"background": [card(show=True, color=color(look["card"]), transparency=0)], "border": [card(show=True, color=color(look["line"]), radius=0 if look["contrast"] == "high" else 8, width=1)], "padding": [card(top=8, bottom=6, left=12, right=12)]})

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
