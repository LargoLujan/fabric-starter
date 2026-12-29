"""The report of the model in a star, for who opens it to look and does not know Power BI: a summary that is understood in a few seconds, the detail, and the page of each thing (a product, a shop...) with its history.

  report(plan, state, folder)     writes the whole definition of the report in that folder

The names of the tables and of the totals come from star.fields, and the colors from the style that they chose. It asks Fabric nothing."""
import hashlib
import json
import re
import struct

import definitions
import style
from fabric import stop

PAGE, TIP, PHONE = (1280, 720), (320, 240), 324  # the page, what appears over a bar, and how wide a phone is, in the units of Power BI
BAND, EDGE, GAP = 72, 24, 16  # how high the band of the title is, and the air around the pieces and between them
CARD = 136  # how high the card of a total is: its name in two lines, its number, and the one of the month before
MANY_DAYS = 186  # with more than half a year, a line by day is only noise: it goes by month
SCHEMA = definitions.SCHEMA + "item/report/definition/"

WORDS = {
    "en": {"summary": "Summary", "detail": "Detail", "item": "{group} profile", "tip": "Over a bar", "project": "{project}: {page}",
           "day": "{total} by day", "month": "{total} by month", "group": "{total} by {group}", "matrix": "{total} by {group} and month", "others": "More numbers by {group}", "history": "Month by month", "all": "All the totals by month",
           "last": "{total}, latest month", "before": "One month before", "half": "The latest month may not be over yet.", "same": "An unfinished month is compared with the same days of the month before.", "above": "Above, an unfinished month is compared with the same days of the month before.",
           "point": "Point at a bar to see how it has changed.", "choose": "Choose one, and everything else follows it.", "months": "Month",
           "see": "See its profile", "first": ("Choose a bar to see its profile", "Choose a bar on the left to see its profile"), "back": "Back", "clear": "See everything again",
           "alt": {"strip": "Line of color under the title. It is only decoration.", "title": "Title of the page: {title}.", "logo": "Logo of {project}.",
                   "go": "Button that goes to the page {page}.", "here": "Button of the page {page}, which is this one.", "see": "Button that goes to the profile of one {group}. A bar has to be chosen first.", "back": "Button that goes back to the page before.", "clear": "Button that takes the filters of this page away.",
                   "total": "Card: {total} in the latest month, beside the same days of the month before, and how much it has changed.", "alone": "Card: {total} in the latest month.", "day": "Line: {total} on each day, from the first one to the last one.", "month": "Line: {total} in each month, from the first one to the last one.",
                   "group": "Bars: {total} by {group}, from the highest to the lowest.", "pick_month": "List to choose which months are seen.", "pick": "List to choose what is seen, by {group}.",
                   "matrix": "Table: {total} by {group}, with a column for each month, and the totals. The stronger the color behind a number, the higher it is.", "others": "Table: more numbers of each {group}, from the highest to the lowest.",
                   "all": "Table: all the totals, with a month in each row. The last one is at the top. The stronger the color behind a number, the higher it is.", "name": "Which {group} this page is about.",
                   "columns": "Columns: {total} in each month, from the first one to the last one.", "history": "Table: how each month went, with a month in each row. The last one is at the top."}},
    "es": {"summary": "Resumen", "detail": "Detalle", "item": "Ficha de {group}", "tip": "Al pasar por una barra", "project": "{project}: {page}",
           "day": "{total} por día", "month": "{total} por mes", "group": "{total} por {group}", "matrix": "{total} por {group} y mes", "others": "Más cifras por {group}", "history": "Mes a mes", "all": "Todos los totales por mes",
           "last": "{total}, último mes", "before": "Un mes antes", "half": "El último mes puede estar a medias.", "same": "Un mes a medias se compara con los mismos días del mes anterior.", "above": "Arriba, un mes a medias se compara con los mismos días del mes anterior.",
           "point": "Señala una barra y verás cómo ha cambiado.", "choose": "Elige una, y todo lo demás la sigue.", "months": "Mes",
           "see": "Ver su ficha", "first": ("Elige una barra para ver su ficha", "Elige una barra de la izquierda para ver su ficha"), "back": "Volver", "clear": "Volver a verlo todo",
           "alt": {"strip": "Raya de color debajo del título. Es solo un adorno.", "title": "Título de la página: {title}.", "logo": "Logotipo de {project}.",
                   "go": "Botón que va a la página {page}.", "here": "Botón de la página {page}, que es esta.", "see": "Botón que va a la ficha de {group}. Antes hay que elegir una barra.", "back": "Botón que vuelve a la página de antes.", "clear": "Botón que quita los filtros de esta página.",
                   "total": "Tarjeta: {total} en el último mes, al lado de los mismos días del mes anterior, y cuánto ha cambiado.", "alone": "Tarjeta: {total} en el último mes.", "day": "Línea: {total} de cada día, del primero al último.", "month": "Línea: {total} de cada mes, del primero al último.",
                   "group": "Barras: {total} por {group}, de más a menos.", "pick_month": "Lista para elegir qué meses se ven.", "pick": "Lista para elegir qué se ve, por {group}.",
                   "matrix": "Tabla: {total} por {group}, con una columna para cada mes, y los totales. Cuanto más fuerte es el color de detrás de un número, más alto es.", "others": "Tabla: más cifras por {group}, de más a menos.",
                   "all": "Tabla: todos los totales, con un mes en cada fila. El último está arriba. Cuanto más fuerte es el color de detrás de un número, más alto es.", "name": "De qué {group} es esta página.",
                   "columns": "Columnas: {total} de cada mes, del primero al último.", "history": "Tabla: cómo fue cada mes, con un mes en cada fila. El último está arriba."}},
}


# ---------------------------------------------------------------- how a report is written
# What each piece has inside, and how each thing is called, is as in the public schemas of Microsoft and in the examples of its skill powerbi-report-cli (github.com/microsoft/skills-for-fabric, MIT).

def literal(value):
    """A fixed value, as the files of a report write it: 12D is a number, and a text goes between single quotes."""
    text = str(value).lower() if isinstance(value, bool) else f"{value}D" if isinstance(value, (int, float)) else "'" + value.replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": text}}}


def color(code):
    return {"solid": {"color": literal(code)}}


TEXT = {"solid": {"color": {"expr": {"ThemeDataColor": {"ColorId": 1, "Percent": 0}}}}}  # the color of the texts of the theme, whichever it is: 0 would be the one of the background, and from 2 on, the ones of the charts


def card(state=None, **properties):
    """One entry of a card of the format. state: "default", "hover", "disabled"..., in the pieces that look different in each one."""
    entry = {"properties": {name: value if isinstance(value, dict) else literal(value) for name, value in properties.items()}}
    return entry | ({"selector": {"id": state}} if state else {})


def field(one):
    """A column or a measure, as the pieces ask for it."""
    kind = "Column" if "column" in one else "Measure"
    name = one["column" if "column" in one else "measure"]
    return {"field": {kind: {"Expression": {"SourceRef": {"Entity": one["table"]}}, "Property": name}}, "queryRef": f"{one['table']}.{name}", "nativeQueryRef": name, **({"active": True} if kind == "Column" else {})}


def total(measure, which="name"):
    """A measure of the model: the total, or another one that goes with it, such as "previous" or "change"."""
    return {"table": measure["table"], "measure": measure[which]}


def with_data(name, measure):
    """The filter of the list that is called like that: only what has something in that total. The calendar has whole years, and whoever chose a month without data would see an empty page. As Microsoft says to do it:
    https://learn.microsoft.com/power-bi/guidance/relationships-bidirectional-filtering#slicer-options-with-data"""
    inside = {"Measure": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": measure["name"]}}  # in the condition, a table goes by its short name
    empty = {"Comparison": {"ComparisonKind": 0, "Left": inside, "Right": {"Literal": {"Value": "null"}}}}
    return {"filters": [{"name": f"{name}_with_data", "field": field(total(measure))["field"], "type": "Advanced", "howCreated": "User", "isHiddenInViewMode": True,
                         "filter": {"Version": 2, "From": [{"Name": "t", "Entity": measure["table"], "Type": 0}], "Where": [{"Condition": {"Not": {"Expression": empty}}}]}}]}


def visual(name, kind, place, title, alt, roles=None, sort=None, objects=None, around=None, phone=None, **more):
    """One piece of a page. Its title and its alternative text have to be said always: the one that has no title says None. place: x, y, width and height. phone: the same, in a phone. Without it, it is not seen there."""
    body = {"visualType": kind}
    if roles:
        body["query"] = {"queryState": {role: {"projections": [one if "queryRef" in one else field(one) for one in fields]} for role, fields in roles.items()}}
        names = {}
        for one in [one for role in body["query"]["queryState"].values() for one in role["projections"]]:
            if kind == "tableEx":  # in a table, "active" would leave out the columns that do not have it: only the first one would be seen
                one.pop("active", None)
            names[one["nativeQueryRef"]] = names.get(one["nativeQueryRef"], 0) + 1
            if names[one["nativeQueryRef"]] > 1:  # two tables can have a column with the same name, and in one piece each name is only once
                one["nativeQueryRef"] += str(names[one["nativeQueryRef"]] - 1)
    if sort:
        body["query"]["sortDefinition"] = {"sort": [{"field": field(sort[0])["field"], "direction": sort[1]}]}
    body |= {"objects": objects or {}, "visualContainerObjects": {"title": [card(show=True, text=title, titleWrap=True) if title else card(show=False)], "general": [card(altText=alt[:250])], **(around or {})}, "drillFilterOtherVisuals": True}
    return {"name": name, "place": place, "phone": phone, "visual": body, **more}


def row(count, top, height, left=EDGE, right=PAGE[0] - EDGE):
    """That many places of the same width, one beside the other."""
    width = (right - left - GAP * (count - 1)) // count
    return [(left + number * (width + GAP), top, width, height) for number in range(count)]


# ---------------------------------------------------------------- the pages

class Pages:
    """The pages of one plan, with what all of them need: the names of the model, the words of its language and the colors of its style."""

    def __init__(self, plan, state, fields, look, logo=None):
        self.words, self.look, self.logo, self.project = WORDS[plan["language"]], look, logo, plan["project"]
        self.totals, self.groups, self.month, self.date = fields["measures"][:4], fields["groups"][:2], fields["month"], fields["date"]
        self.first, self.by_month, self.few_days = self.totals[0], plan["gold"].get("time") == "month" or (state.get("days") or 0) > MANY_DAYS, (state.get("days") or 1000) <= 31

    def say(self, what, measure=None, group=None, alt=False, **more):
        """A text in the language of the project."""
        return (self.words["alt"] if alt else self.words)[what].format(total=(measure or self.first)["name"], group=group["column"].lower() if group else "", **more)

    def all(self):
        """The ones that have something to say: without groups, there are no bars to choose or to point at."""
        return [self.summary(), self.detail(), *([self.item(), self.tip()] if self.groups else [])]

    def wide(self, text, size):
        """About how wide a text is, with some air. Power BI cuts the words of a button that do not fit, and says nothing."""
        return 1.1 * style.wide(text, size * 4 / 3, self.look["font"])

    def asked(self, measure, *names):
        """A total, and the ones that go with it. In star.fields there is None in the ones that they did not ask for."""
        return [total(measure, name) for name in names if measure[name]]

    def unfinished(self, line=False):
        """The line under a title that says how a month that is not over is looked at. Without it, the end of a line would look like a fall, and the month before of a card would not be the one of the table: it is only its same days.
        line: it goes in the one of the summary, which compares nothing. It is about the cards, and they are above it, in a phone too."""
        compared = any(self.asked(one, "previous", "change") for one in self.totals)
        text = ("above" if line else "same") if compared else "half" if self.by_month or not line else None
        return {"subTitle": [card(show=True, text=self.words[text], titleWrap=True)]} if text else {}

    # what is repeated in several pages

    def band(self, title, left, right, height):
        """The title of the page, over the color of the style. Its letter is smaller, and then it goes in two lines, if it is long."""
        room = right - left - EDGE - GAP
        size, lines = next(((size, 1) for size in (20, 18, 16, 14) if self.wide(title, size) <= room), (14, 2))
        while lines == 2 and self.wide(title, size) > room * 1.8:
            title = title.rstrip("…")[:-1].rstrip() + "…"
        text = {"value": title, "textStyle": {"fontFamily": self.look["font"], "fontSize": f"{size}pt", "fontWeight": "bold", "color": self.look["on_brand"]}}
        return visual("title", "textbox", (left, 0, right - left, height), None, self.say("title", alt=True, title=title), objects={"general": [{"properties": {"paragraphs": [{"textRuns": [text], "horizontalTextAlignment": "left"}]}}]},
                      around={"background": [card(show=True, color=color(self.look["brand"]), transparency=0)], "border": [card(show=False)], "padding": [card(top=round((BAND - 6 - lines * size * 1.85) / 2), bottom=0, left=EDGE, right=GAP)]})

    def button(self, name, left, width, words, alt, link, here=False, waiting=None, top=(BAND - 6 - 40) // 2):
        """A button. here: the one of the page that they are looking at. waiting: what it says while there is nothing chosen, and then it is only a text."""
        ink, fill = (self.look["page"], self.look["ink"]) if here else (self.look["ink"], self.look["page"])
        return visual(name, "actionButton", (left, top, width, 40), None, alt, objects={
            "text": [card(show=True), card("default", text=words, fontColor=color(ink), fontFamily=self.look["font"], fontSize=11, horizontalAlignment="center"), card("hover", text=words, fontColor=color(self.look["page"])),
                     *([card("disabled", text=waiting, fontColor=color(self.look["soft"]))] if waiting else [])],
            "icon": [card(show=False), card("default", placement="left")],
            "fill": [card(show=True), card("default", fillColor=color(fill), transparency=0), card("hover", fillColor=color(self.look["ink"]), transparency=0), *([card("disabled", fillColor=color(self.look["page"]), transparency=0)] if waiting else [])],
            "outline": [card(show=True), card("default", lineColor=color(self.look["ink"]), weight=1, transparency=0), *([card("disabled", lineColor=color(self.look["page"]), weight=1, transparency=100)] if waiting else [])],
            "shape": [card(tileShape="rectangleRounded", roundEdge={"expr": {"Literal": {"Value": "8L"}}}), card("default", tileShape="rectangleRounded")],
        }, around={"background": [card(show=False)], "border": [card(show=False)], "visualLink": [card(show=True, **link)]}, howCreated="InsertVisualButton")

    def header(self, here):
        """The top of a page: the logo, a band that says what it is, and the buttons to go to another one. They are one beside the other, and nothing is over the band: whoever clicked on it would put it over the buttons.
        The theme has no color for one text and not for the others: this is one of the few places where the colors go in the piece."""
        strip, found, left, right = 6 if self.look["theme"] else 1, [], 0, PAGE[0] - EDGE
        height, page = BAND - strip, self.say(here, group=(self.groups or [None])[0])
        if self.logo:  # over white: most of the logos are made for it
            left = EDGE + self.logo["width"] + GAP
            picture = {"imageUrl": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": self.logo["name"]}}}}
            white = {"background": [card(show=True, color=color("#FFFFFF"), transparency=0)], "border": [card(show=False)], "padding": [card(top=(BAND - 6 - 40) // 2, bottom=height - (BAND - 6 + 40) // 2, left=EDGE, right=GAP)]}
            found.append(visual("logo", "image", (0, 0, left, height), None, self.say("logo", alt=True, project=self.project), objects={"general": [{"properties": picture}], "imageScaling": [card(imageScalingType="Fit")]}, around=white))
        if here == "item":
            buttons = [("back", self.words["back"], None, self.say("back", alt=True), {"type": "Back"})]
        else:
            buttons = [(f"to_{name}", self.words[name], None, self.say("here" if name == here else "go", alt=True, page=self.words[name]), {"type": "PageNavigation", "navigationSection": name}) for name in ("summary", "detail")]
        if here == "summary" and self.groups:
            buttons.append(("to_item", self.words["see"], self.words["first"][len(self.groups) - 1], self.say("see", group=self.groups[0], alt=True), {"type": "Drillthrough", "drillthroughSection": "item"}))
        go = []
        for name, words, waiting, alt, link in reversed(buttons):  # from the right to the left: the band takes what is left
            width = round(max(self.wide(one, 11) for one in (words, waiting or ""))) + 32
            right -= width
            go.append(self.button(name, right, width, words, alt, link, here=name == f"to_{here}", waiting=waiting))
            right -= 8
        title = self.project if here == "summary" else self.say("project", project=self.project, page=page[:1].lower() + page[1:])
        line = visual("strip", "shape", (0, height, PAGE[0], strip), None, self.say("strip", alt=True), objects={"shape": [card(tileShape="rectangle")], "fill": [card(show=True), card("default", fillColor=color(self.look["accent" if self.look["theme"] else "line"]), transparency=0)], "outline": [card(show=False)]},
                      around={"background": [card(show=False)], "border": [card(show=False)], "padding": [card(top=0, bottom=0, left=0, right=0)]}, last=True)
        return [*found, self.band(title, left, right - 8, height), *reversed(go), line]

    def small(self, piece):
        """The same piece with its title in a small letter, for the little page that appears over a bar."""
        piece["visual"]["visualContainerObjects"]["title"][0]["properties"]["fontSize"] = literal(11)
        return piece

    def compared(self, name, measure, place, phone=None):
        """A total in the last month, beside the month before. It is a KPI because that one looks at the months one by one: the model leaves the month before empty when there are several, and in another card nothing would be seen.
        Its number has always the same color. Power BI would put it in green when it goes up, and the plan does not say if that is good: a cost that grows would look like good news."""
        title, before = self.say("last", measure), self.asked(measure, "previous")
        if self.wide(title, 14) > 1.7 * (place[2] - 24):  # in three lines, there would be no room for the number. The card has the month in it, too
            title = measure["name"]
        ink = color(self.look["ink"]) if self.look["theme"] else TEXT  # the color of the texts of a theme gets here in black, whatever the theme says: over a dark card nobody could read the number
        return visual(name, "kpi", place, title, self.say("total" if before else "alone", measure, alt=True), {"Indicator": [total(measure)], "TrendLine": [self.month], **({"Goal": before} if before else {})}, (self.month, "Ascending"), {
            "indicator": [card(indicatorDisplayUnits=1, fontSize=24, showIcon=False, horizontalAlignment="left", verticalAlignment="middle")], "trendline": [card(show=False)], "lastDate": [card(show=True)], "status": [card(goodColor=ink, neutralColor=ink, badColor=ink)],
            "goals": [card(showGoal=True, goalText=self.words["before"], showDistance=True, distanceLabel="Percent") if before else card(showGoal=False, showDistance=False)],
        }, phone=phone)

    def columns(self, name, place, title, numbers=True):
        """The first total, month by month."""
        return visual(name, "clusteredColumnChart", place, title, self.say("columns", alt=True), {"Category": [self.month], "Y": [total(self.first)]}, (self.month, "Ascending"),
                      {"categoryAxis": [card(showAxisTitle=False)], "valueAxis": [card(show=False, gridlineShow=False)], "labels": [card(show=numbers, labelDisplayUnits=1)]})

    def shades(self, measures):
        """The color behind each number of a table: the higher the number, the stronger the color. The totals have none: beside them, the others would all look low.
        The middle of the style that is Power BI as it comes is yellow, which is for other things: there, it goes straight from the lowest to the highest."""
        steps = {"min": "low", "mid": "middle", "max": "high"} if self.look["theme"] else {"min": "low", "max": "high"}
        found = []
        for name in [field(total(measure))["queryRef"] for measure in measures]:
            rule = {step: {"color": {"Literal": {"Value": f"'{self.look[part]}'"}}} for step, part in steps.items()} | {"nullColoringStrategy": {"strategy": {"Literal": {"Value": "'noColor'"}}}}
            back = {"solid": {"color": {"expr": {"FillRule": {"Input": {"SelectRef": {"ExpressionName": name}}, "FillRule": {f"linearGradient{len(steps)}": rule}}}}}}
            found.append({"properties": {"backColor": back}, "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": name}})
        return found

    # one by one

    def summary(self):
        """What is understood in a few seconds: how each total goes, since when, and where it comes from."""
        cards, top, low = row(len(self.totals), BAND + GAP, CARD), BAND + CARD + 2 * GAP, PAGE[1] - EDGE
        height = 200 if self.groups else low - top
        pieces = [self.compared(f"total_{number}", measure, place, (0, (number - 1) * (CARD + 8), PHONE, CARD)) for number, (measure, place) in enumerate(zip(self.totals, cards), 1)]
        way, below = "month" if self.by_month else "day", len(self.totals) * (CARD + 8)
        points = self.by_month or self.few_days  # with a few points, each one is seen. And an axis of dates would show hours between them
        pieces.append(visual("trend", "lineChart", (EDGE, top, PAGE[0] - 2 * EDGE, height), self.say(way), self.say(way, alt=True), {"Category": [self.month if self.by_month else self.date], "Y": [total(self.first)]}, (self.month if self.by_month else self.date, "Ascending"),
                             {"categoryAxis": [card(showAxisTitle=False, **({"axisType": "Categorical"} if points else {}))], "valueAxis": [card(showAxisTitle=False)], "lineStyles": [card(showMarker=points)]}, self.unfinished(line=True), (0, below, PHONE, 240)))
        hints = [self.words["point"] + " " + self.words["choose"]] if len(self.groups) == 1 else [self.words["point"], self.words["choose"]]
        for number, (group, hint, place) in enumerate(zip(self.groups, hints, row(max(len(self.groups), 1), top + height + GAP, low - top - height - GAP)), 1):
            pieces.append(visual(f"by_group_{number}", "clusteredBarChart", place, self.say("group", group=group), self.say("group", group=group, alt=True), {"Category": [group], "Y": [total(self.first)]}, (total(self.first), "Descending"),
                                 {"categoryAxis": [card(showAxisTitle=False)], "valueAxis": [card(show=False, gridlineShow=False)], "labels": [card(show=True, labelDisplayUnits=1)]},
                                 {"subTitle": [card(show=True, text=hint, titleWrap=True)], "visualTooltip": [card(show=True, type="Canvas", section="tip")]}, (0, below + 248 + (number - 1) * 268, PHONE, 260)))
        return self.page("summary", self.words["summary"], self.header("summary") + pieces)

    def detail(self):
        """Where who wants more asks for it: which months, which things, and the numbers one by one."""
        top, low, group = BAND + GAP, PAGE[1] - EDGE, self.groups[0] if self.groups else None
        other = self.groups[-1] if self.groups else None  # with two groups, one is chosen and the other one is seen: all of a category, product by product
        lists = [("pick_month", self.month, self.words["months"], self.say("pick_month", alt=True)), *([("pick", other, other["column"], self.say("pick", group=other, alt=True))] if other else [])]
        pieces = [visual(name, "slicer", (EDGE + number * (300 + GAP), top, 300, 80), None, alt, {"Values": [one]}, (one, "Ascending"), {"data": [card(mode="Dropdown")], "header": [card(show=True, text=header)]}, filterConfig=with_data(name, self.first)) for number, (name, one, header, alt) in enumerate(lists)]
        width = round(self.wide(self.words["clear"], 11)) + 32
        pieces.append(self.button("clear", EDGE + len(lists) * (300 + GAP), width, self.words["clear"], self.say("clear", alt=True), {"type": "ClearAllSlicers"}, top=top + 20))
        top += 80 + GAP
        months = self.columns("months", (EDGE, low - 168, PAGE[0] - 2 * EDGE, 168), self.say("month"))  # under the tables, and with the same lists: with a few products, half of the page would be empty
        low -= 168 + GAP
        fit = [card(autoSizeColumnWidth=True, columnAdjustment="growToFit")]
        if not group:
            shown = [one for measure in self.totals for one in self.asked(measure, "name", "change")]
            pieces.append(visual("by_month", "tableEx", (EDGE, top, PAGE[0] - 2 * EDGE, low - top), self.words["all"], self.say("all", alt=True), {"Values": [self.month, *shown]}, (self.month, "Descending"), {"columnHeaders": fit, "values": self.shades(self.totals)}, self.unfinished()))
            return self.page("detail", self.words["detail"], [*self.header("detail"), *pieces, months])
        others = [*self.asked(self.first, "share"), *[total(measure) for measure in self.totals[1:]]] if self.totals[1:] else []
        split = EDGE + (PAGE[0] - 2 * EDGE) * (5 if len(others) > 3 else 6) // 10 if others else PAGE[0] - EDGE
        pieces.append(visual("matrix", "pivotTable", (EDGE, top, split - EDGE, low - top), self.say("matrix", group=group), self.say("matrix", group=group, alt=True), {"Rows": [group], "Columns": [self.month], "Values": [total(self.first)]}, (total(self.first), "Descending"),
                             {"columnHeaders": fit, "subTotals": [card(rowSubtotals=True, columnSubtotals=True)], "values": self.shades([self.first])}))
        if others:
            pieces.append(visual("others", "tableEx", (split + GAP, top, PAGE[0] - EDGE - split - GAP, low - top), self.say("others", group=group), self.say("others", group=group, alt=True), {"Values": [group, *others]}, (others[0], "Descending"), {"columnHeaders": fit}))
        return self.page("detail", self.words["detail"], [*self.header("detail"), *pieces, months])

    def item(self):
        """One product, or one shop, and its history. It is reached from a bar, and there is nothing to choose in it."""
        group, top, low = self.groups[0], BAND + GAP, PAGE[1] - EDGE
        name = field(group)
        name = {"field": {"Aggregation": {"Expression": name["field"], "Function": 3}}, "queryRef": f"Min({name['queryRef']})", "nativeQueryRef": group["column"]}  # 3 is the first one: here there is only one
        pieces = [visual("name", "cardVisual", (EDGE, top, PAGE[0] - 2 * EDGE, 64), None, self.say("name", group=group, alt=True), {"Data": [name]}, objects={"value": [card("default", fontSize=20)], "label": [card("default", show=False)]})]
        pieces += [self.compared(f"total_{number}", measure, place) for number, (measure, place) in enumerate(zip(self.totals, row(len(self.totals), top + 64 + GAP, CARD)), 1)]
        top += 64 + CARD + 2 * GAP
        split = EDGE + (PAGE[0] - 2 * EDGE) * 4 // 10
        shown = [*self.asked(self.first, "name", "previous", "change"), *[total(measure) for measure in self.totals[1:]]]
        pieces += [self.columns("by_month", (EDGE, top, split - EDGE, low - top), self.say("month")), visual("history", "tableEx", (split + GAP, top, PAGE[0] - EDGE - split - GAP, low - top), self.words["history"], self.say("history", alt=True), {"Values": [self.month, *shown]}, (self.month, "Descending"), {"columnHeaders": [card(autoSizeColumnWidth=True, columnAdjustment="growToFit")]}, self.unfinished())]
        title = self.say("item", group=group)
        return self.page("item", title[:1].upper() + title[1:], self.header("item") + pieces, "Drillthrough", self.groups[:1])

    def tip(self):
        """What appears when the mouse is over a bar: how that one goes, without leaving the page. With so little room, of the months only the shape is seen: the number is in the card."""
        pieces = [self.compared("total", self.first, (8, 8, TIP[0] - 16, 120)), self.columns("by_month", (8, 136, TIP[0] - 16, 96), self.words["history"], numbers=False)]
        return self.page("tip", self.words["tip"], [self.small(piece) for piece in pieces], "Tooltip", self.groups, TIP)

    def page(self, name, title, pieces, kind=None, asked=(), size=PAGE):
        """A page with its pieces. kind: how it is reached, if it is not one of the buttons. asked: the columns that say what it is about."""
        about = {"$schema": SCHEMA + "page/2.0.0/schema.json", "name": name, "displayName": title, "displayOption": "ActualSize" if kind == "Tooltip" else "FitToPage", "width": size[0], "height": size[1]}
        if self.look["theme"]:  # the theme only gives its color to the pages that somebody adds later
            about["objects"] = {part: [card(color=color(self.look["page"]), transparency=0)] for part in ("background", "outspace")}
        if kind:
            columns = [field(one)["field"] for one in asked]
            about |= {"filterConfig": {"filters": [{"name": f"{name}_filter_{number}", "field": one, "type": "Categorical", "howCreated": "Drillthrough"} for number, one in enumerate(columns, 1)]},
                      "pageBinding": {"name": f"{name}_binding", "type": kind, "parameters": [{"name": f"{name}_parameter_{number}", "boundFilter": f"{name}_filter_{number}", "fieldExpr": one} for number, one in enumerate(columns, 1)]},
                      "type": kind, "visibility": "HiddenInViewMode"}
        return {"about": about, "pieces": pieces}


# ---------------------------------------------------------------- the files

def write_page(folder, page):
    """A page and its pieces. They are one over the other, and the keyboard goes through them, in the order in which they come. What is only decoration is the last thing that it finds."""
    place = folder / "definition/pages" / page["about"]["name"]
    definitions.write(place / "page.json", page["about"])
    for order, piece in enumerate(page["pieces"], 1):
        def position(where):
            return {**dict(zip(("x", "y", "width", "height"), where)), "z": order * 1000, "tabOrder": (order + 100 * bool(piece.get("last"))) * 1000}
        more = {part: piece[part] for part in ("filterConfig", "howCreated") if part in piece}
        definitions.write(place / "visuals" / piece["name"] / "visual.json", {"$schema": SCHEMA + "visualContainer/2.0.0/schema.json", "name": piece["name"], "position": position(piece["place"]), "visual": piece["visual"], **more})
        if piece["phone"]:
            other = {"objects": piece["in_phone"]} if "in_phone" in piece else {}  # what is different there
            definitions.write(place / "visuals" / piece["name"] / "mobile.json", {"$schema": SCHEMA + "visualContainerMobileState/2.2.0/schema.json", "position": position(piece["phone"]), **other})


def size_of(picture):
    """How wide and how high a picture is: a PNG says it at its beginning, and an SVG in its viewBox. If it does not say it, it is taken for a square."""
    if not picture.startswith(b"\x89PNG"):
        found = re.search(rb"viewBox\s*=\s*[\"']([-+.,\s\w]+)[\"']", picture)
        parts = found.group(1).replace(b",", b" ").split() if found else []
        return tuple(max(float(one), 1) for one in parts[2:]) if len(parts) == 4 else (1, 1)
    return tuple(max(one, 1) for one in struct.unpack(">II", picture[16:24]))


def logo_of(plan, folder):
    """The logo that the style asks for: {"name", "content", "width"}. None if there is none. In the plan there is only the name of a file that is in the folder of the project: a whole path would take there the name of who uses this computer."""
    asked = plan["style"].get("logo") if isinstance(plan.get("style"), dict) else None
    if not asked:
        return None
    asked = str(asked)
    file, how = folder.parents[1] / asked, "Copy the logo to the folder of the project, and write in style.logo of plan.json only the name of that file. Or take style.logo away: the report is the same without it."
    if re.search(r"[\\/]", asked) or not file.is_file():
        stop(f"the logo {asked!r} is not in the folder of the project. {how}")
    content = file.read_bytes()
    kind = "png" if content.startswith(b"\x89PNG\r\n\x1a\n") else "svg" if b"<svg" in content[:20000].lower() else None
    if not kind or len(content) > 1_000_000:
        stop(f"the logo {asked!r} has to be a PNG or an SVG of 1 MB at most: it is in every page, and it is loaded each time. Save it again as a smaller PNG. {how}")
    width, height = size_of(content)
    return {"name": f"logo-{hashlib.sha256(content).hexdigest()[:8]}.{kind}", "content": content, "width": min(200, max(40, round(40 * width / height)))}


def about_report(plan, look, logo, folder):
    """report.json: the theme, if the style has one, the logo, and who can take the numbers away in a file. The name of a file has 8 digits that come from its content: with the same name, a browser could go on showing the old one."""
    base, kept = {"name": "CY25SU12", "reportVersionAtImport": {"visual": "2.5.0", "report": "3.1.0", "page": "2.3.0"}, "type": "SharedResources"}, []
    about = {"$schema": SCHEMA + "report/3.1.0/schema.json", "themeCollection": {"baseTheme": base}, "objects": {"outspacePane": [card(expanded=False)]}, "settings": definitions.report_settings(plan)}
    if theme := style.theme(look, style.called_as(look, plan)):
        name = f"theme-{hashlib.sha256(json.dumps(theme, sort_keys=True).encode('utf-8')).hexdigest()[:8]}.json"
        about["themeCollection"]["customTheme"] = {"name": name, "reportVersionAtImport": base["reportVersionAtImport"], "type": "RegisteredResources"}
        kept.append((name, theme, "CustomTheme"))
    if logo:
        kept.append((logo["name"], logo["content"], "Image"))
    if kept:
        about["resourcePackages"] = [{"name": "SharedResources", "type": "SharedResources", "items": [{"name": base["name"], "path": f"BaseThemes/{base['name']}.json", "type": "BaseTheme"}]},
                                     {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": name, "path": name, "type": kind} for name, _, kind in kept]}]
    for name, content, _ in kept:
        definitions.write(folder / "StaticResources/RegisteredResources" / name, content)
    definitions.write(folder / "definition/report.json", about)


def names_in(part):
    """The columns and the totals that a part of a report asks for, each one with its table."""
    if isinstance(part, dict):
        found = {(part["Expression"]["SourceRef"].get("Entity"), part["Property"])} if "Property" in part else set()
        return found.union(*map(names_in, part.values()))
    return set().union(*map(names_in, part)) if isinstance(part, list) else set()


def errors_for(role, fields, found):
    """What gives an error to the people of a role: the pieces that ask for something that is hidden from them, by their titles. For them it is not empty: Power BI says that something went wrong."""
    hidden = {(one["table"], name) for one in fields["measures"] if one["name"] in role["hide"] for part, name in one.items() if part not in ("table", "format") and name}
    hidden |= {(one["table"], one["column"]) for one in fields["groups"] if one["from"] in role["hide"]}
    titles = []
    for page, piece in [(page, piece) for page in found for piece in page["pieces"] if names_in(piece) & hidden]:
        shown = piece["visual"]["visualContainerObjects"]["title"][0]["properties"].get("text") or piece["visual"]["objects"].get("header", [{"properties": {}}])[0]["properties"].get("text")
        titles.append(shown["expr"]["Literal"]["Value"][1:-1].replace("''", "'") if shown else page["about"]["displayName"])
    return list(dict.fromkeys(titles))


def notes(plan, fields, found):
    """What the report does not show, and what gives an error to the people of a role. star.py says it with its plan too: after the yes, it would be late."""
    lines = []
    if out := [one["name"] for one in fields["measures"][4:]] + [one["column"] for one in fields["groups"][2:]]:  # they are in the model, and match: without this line, nobody would know that the report does not show them
        lines.append(f"NOTE: the report has room for four totals and two groups, the first ones of gold in plan.json. Not in it: {', '.join(out)}. The model has them, for other reports. "
                     "Say it, and ASK which ones they want to see. To change them, put those first in gold.measures and in gold.by, and do gold, model, report and star.py apply again.")
    for role in definitions.rules_in_model(plan).get("roles", []):
        if titles := errors_for(role, fields, found):
            lines.append(f"NOTE: the role {role['name']} does not see {', '.join(role['hide'])}, so in this report its people would find an error in: {', '.join(titles)}. Say it before anybody shares it. The best thing for them is another report, without it: they make it in Fabric.")
    return lines


def before(plan, state):
    """The same, of a report that is not made yet. If its style is not well written, nothing: whoever makes the report says that better."""
    import star
    fields = star.fields(plan)
    try:
        return notes(plan, fields, Pages(plan, state, fields, style.make(plan.get("style") or "clean")).all())
    except ValueError:
        return []


def report(plan, state, folder):
    """The whole report. What it cannot do well, it says before writing anything."""
    import star  # it is star.py that asks for this file: at the top, each one would wait for the other
    model, fields, export = (state.get("items") or {}).get("star_model"), star.fields(plan), (plan.get("rules") or {}).get("export")
    if not model:
        stop("this report reads the model in a star, and this project does not have it in Fabric yet. Do star.py apply: it makes the model, and then this report.")
    if not fields.get("measures"):
        stop("the gold table has no total, so these pages would have nothing to show. Add one to gold.measures in plan.json, such as the sum of a column, and do the step gold again.")
    if not fields.get("month") or not fields.get("date"):
        stop("the gold table has no date. These pages compare each month with the one before, and without a date there are no months. Add the column of the date to gold.by in plan.json, or stay with the report that the project has, which does not need it.")
    if export and export not in definitions.EXPORT:
        stop(f"rules.export says {export!r} in plan.json, and it can only be: {', '.join(definitions.EXPORT)}.")
    try:
        look = style.make(plan.get("style") or "clean")
    except ValueError as problem:
        stop(f"the style of plan.json cannot be used. {problem}")
    logo = logo_of(plan, folder)
    found = Pages(plan, state, fields, look, logo).all()
    definitions.report_reads(model, folder)
    definitions.write(folder / "definition/version.json", {"$schema": SCHEMA + "versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    about_report(plan, look, logo, folder)
    definitions.write(folder / "definition/pages/pages.json", {"$schema": SCHEMA + "pagesMetadata/1.0.0/schema.json", "pageOrder": [page["about"]["name"] for page in found], "activePageName": "summary"})
    for page in found:
        write_page(folder, page)
    for line in notes(plan, fields, found):
        print(line)
