"""The page of an approach drawn in SVG with the numbers of the person, to see it before anything is made in Fabric. Its pieces, their places and their texts are the ones of focus_page, and its
numbers, the ones of focus.Numbers: what changes in the report changes here too.

  drawing(plan, numbers, look)     the page, as one text of SVG. It needs no program, and it is seen well at any size

It asks Fabric nothing."""
import html

import definitions
import focus
import focus_page
import style
from pages import BAND, EDGE, PAGE, PHONE

TITLE, NAME, SUB, SMALL, TINY, INSIDE = 18.7, 16, 14.7, 13.3, 12, 12  # the letters of 14, 12, 11, 10 and 9 points, in the units of the page, and the air inside of a box
ALL = {"en": "All", "es": "Todas"}  # what a list says when nothing has been chosen


def steps_for(low, high):
    """The marks of an axis: round numbers, four or less, from under the lowest one to over the highest one."""
    low = min(low, 0) if low < 0.6 * high else low  # a line that goes from 95 to 98 is not seen in an axis that starts at 0
    room = (high - low) or abs(high) or 1
    step = next(size * 10 ** power for power in range(-6, 15) for size in (1, 2, 2.5, 5) if room / (size * 10 ** power) <= 4)
    first, last = int(low // step), -int(-high // step)
    return [step * number for number in range(first, max(last, first + 1) + 1)]


def lines_in(room, high):
    """How many rows of that height fit. They are often made to fit exactly, and then a rounding cannot take the last one away."""
    return int(room / high + 1e-6)


class Drawing:
    """One page, with the colors and the letter of a style."""

    def __init__(self, plan, numbers, look, days=None):
        self.plan, self.numbers, self.language = plan, numbers, plan["language"]
        self.words, self.pieces = focus_page.WORDS[self.language], focus_page.pieces(plan, days)
        self.wear(look)

    def wear(self, look):
        self.look, self.corner = look, 0 if look["contrast"] == "high" else 8

    def dressed(self, look):
        """The same page in another style."""
        self.wear(look)
        return self.page()

    # the pens

    def text(self, x, y, said, size, color, room, weight=400, anchor="start"):
        said = style.cut(str(said), room / (1 if weight == 400 else 1.08), size, self.look["font"])
        return f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{html.escape(said)}</text>'

    def box(self, x, y, width, height, color, corner=0, line=None):
        edge = f' stroke="{line}"' if line else ""
        return f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(width, 0):.1f}" height="{max(height, 0):.1f}" rx="{corner}" fill="{color}"{edge}/>'

    def rule(self, x, y, to_x, to_y, color, dashed=False, thick=1):
        return f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{to_x:.1f}" y2="{to_y:.1f}" stroke="{color}" stroke-width="{thick}"{" stroke-dasharray=" + chr(34) + "5 4" + chr(34) if dashed else ""}/>'

    def lines(self, said, room, size, most):
        """A text in the lines that it needs, and no more than most: the last one ends in three dots."""
        words, found = said.split(), [""]
        while words:
            longer = f"{found[-1]} {words[0]}".strip()
            if style.wide(longer, size, self.look["font"]) <= room or not found[-1]:
                found[-1] = longer
                words.pop(0)
            elif len(found) == most:
                found[-1] = " ".join([found[-1], *words])
                break
            else:
                found.append("")
        return found

    def panel(self, one):
        """The box of a piece, with its title and the line under it: (what is drawn, the room that is left)."""
        x, y, width, height = one["place"]
        found, top = self.box(x, y, width, height, self.look["card"], self.corner, self.look["line"]), y + 8
        for line in self.lines(one["title"], width - 2 * INSIDE, TITLE, 2):
            top += 20
            found += self.text(x + INSIDE, top, line, TITLE, self.look["text"], width - 2 * INSIDE, 600)
        said = self.numbers.sentence(one) if one["says"] else ""
        for line in self.lines(said, width - 2 * INSIDE, SUB, 2) if said else []:
            top += 19
            found += self.text(x + INSIDE, top, line, SUB, self.look["soft"], width - 2 * INSIDE)
        return found, (x + INSIDE, top + 10, width - 2 * INSIDE, y + height - top - 18)

    # what they show

    def written(self, value, kpi):
        return "" if value is None else focus.written(value, kpi["format"], self.language)

    def mark(self, value, kpi, step):
        """A number of an axis: with the decimals that its steps need, and no more."""
        share = kpi["format"].endswith("%")
        digits = next(digits for digits in range(4) if digits == 3 or abs(round(step * (100 if share else 1), digits) - step * (100 if share else 1)) < 1e-9)
        return focus.written(value, "#,0" + ("." + "0" * digits if digits else "") + ("%" if share else ""), self.language)

    def when(self, column, date):
        """How a chart says a date under its line: "Jan 2025" for a month, and "13 Oct" for a day."""
        if column == focus.column_of(self.plan, "start"):
            return f"{focus.month_of(date, self.language)} {date.year}"
        return f"{date.day} {focus.month_of(date, self.language)}" if column == focus.day_of(self.plan) else str(date)

    def order(self, column):
        """What puts the things of a column in order: the days of the week and the months of the year go by their number, and the rest by its name."""
        number = focus.time_columns(self.plan).get(column, (None,) * 4)[3]
        place = {row[column]: row[number] for row in self.numbers.rows} if number else {}
        return lambda thing: (thing is None, place.get(thing) or 0, "" if thing is None else thing)

    def among(self, kpi, column, where=None):
        """A KPI for each thing of a column: [(name, number)], in the order of the column."""
        order = self.order(column)
        return sorted(self.numbers.shared(kpi, column, where).items(), key=lambda one: order(one[0]))

    def wrong(self, kpi, value):
        """If a number is on the wrong side of its target, or of the zero when its sign says if it goes well."""
        border = kpi["target"] if kpi["target"] is not None else 0
        return value is not None and focus_page.has_border(kpi) and (value < border if kpi["good"] == "up" else value > border)

    def shade(self, value, low, high):
        """The color behind a number of a table, as Power BI gives it: from the one of the lowest to the one of the highest."""
        steps = [self.look["low"], *([self.look["middle"]] if self.look["theme"] else []), self.look["high"]]
        far = (value - low) / (high - low) * (len(steps) - 1) if high > low else 0
        number = min(int(far), len(steps) - 2)
        one, other = ([int(code[at:at + 2], 16) for at in (1, 3, 5)] for code in steps[number:number + 2])
        return "#" + "".join(f"{round(a + (b - a) * (far - number)):02X}" for a, b in zip(one, other))

    # the pieces, one by one

    def cards(self, one):
        x, y, width, height = one["place"]
        lines, found, row = -(-len(one["kpis"]) // one["wide"]), "", focus_page.pages.row
        high = (height - focus_page.GAP * (lines - 1)) / lines
        points = focus_page.size_of(self.plan, one["kpis"], (0, 0, row(one["wide"], 0, 0, x, x + width)[0][2], round(high)), self.look["font"])
        for line in range(lines):
            some = one["kpis"][line * one["wide"]:(line + 1) * one["wide"]]
            for kpi, (left, _, wide, _) in zip(some, row(len(some), 0, 0, x, x + width)):
                found += self.card(kpi, (left, y + line * (high + focus_page.GAP), wide, high), points)
        return found

    def giant(self, one):
        x, y, width, height = one["place"]
        return self.card(one["kpis"][0], one["place"], focus_page.size_of(self.plan, one["kpis"], (x, y, min(width, PHONE), height), self.look["font"], True), True)

    def card(self, kpi, place, points, alone=False):
        """The texts of a card go from its top, one under the other. What is left is for the number, or half and half for it and for how it was before."""
        x, y, width, height = place
        room, value, line, size, x = width - 20, self.numbers.value(kpi), style.high(4 / 3, self.look["font"]), points * 4 / 3, x + 10
        top = y + 4 + 12 * line
        found = self.box(x - 10, y, width, height, self.look["card"], self.corner, self.look["line"]) + self.text(x, top - 2.5 * line, kpi["name"], NAME, self.look["text"], room, 600)
        said = focus_page.about(self.plan, kpi)
        for part in self.lines(said, room, SMALL, 2) if said else []:
            top += 10 * line
            found += self.text(x, top - 2 * line, part, SMALL, self.look["soft"], room)
        top, change = top + 5, None if alone else self.numbers.change(kpi)
        left = y + height - 2 - top
        found += self.text(x, top + left / (4 if focus.day_of(self.plan) and not alone else 2) + size * 0.36, self.written(value, kpi), round(size, 1), self.look["bad" if self.wrong(kpi, value) else "ink"], room, 600)
        return found + (self.text(x, top + left * 3 / 4 + 5, change, SUB, self.look[{1: "good", -1: "bad"}.get(self.numbers.better(kpi), "soft")], room) if change else "")

    def axis(self, one, room, series, bars=False):
        """What a chart by dates has around: (what is drawn, where each date goes, how high each number goes, the room of each date)."""
        x, y, width, height = room
        kpi, dates = one["kpis"][0], sorted({date for points in series for date, _ in points if date is not None}, key=self.order(one["over"]))
        values = [value for points in series for _, value in points] + ([kpi["target"]] if kpi["target"] is not None and not bars else [])
        marks = steps_for(min(0, *values) if bars else min(values), max(values) if len(set(values)) > 1 or not bars else max(*values, 0)) if values else [0, 1]
        said = [self.mark(mark, kpi, marks[1] - marks[0]) for mark in marks]
        left, bottom = x + max(style.wide(one, TINY, self.look["font"]) for one in said) + 8, y + height - 20
        level = lambda value: bottom - (bottom - y - 8) * (value - marks[0]) / (marks[-1] - marks[0])
        found = "".join(self.rule(left, level(mark), x + width, level(mark), self.look["line"]) + self.text(left - 8, level(mark) + 4, text, TINY, self.look["soft"], 90, anchor="end") for mark, text in zip(marks, said))
        each = (x + width - left) / max(len(dates), 1)
        where = {date: left + each * (number + 0.5) for number, date in enumerate(dates)}
        said = {date: self.when(one["over"], date) for date in dates}
        jump = max(1, -(-round(max((style.wide(text, TINY, self.look["font"]) for text in said.values()), default=1) + 8) // max(round(each), 1)))
        found += "".join(self.text(where[date], y + height - 3, said[date], TINY, self.look["soft"], 100, anchor="middle") for date in dates[::jump])
        return found, where, level, each

    def key(self, one, room):
        """With two things or more, which color is which: (what is drawn, the room that is left)."""
        x, y, width, height = room
        if len(one["kpis"]) < 2:
            return "", room
        found, left = "", x
        for number, kpi in enumerate(one["kpis"]):
            found += f'<circle cx="{left + 5:.0f}" cy="{y + 7:.0f}" r="5" fill="{self.look["data"][number]}"/>' + self.text(left + 15, y + 11, kpi["name"], TINY, self.look["text"], width / len(one["kpis"]) - 25)
            left += min(style.wide(kpi["name"], TINY, self.look["font"]) + 34, width / len(one["kpis"]))
        return found, (x, y + 22, width, height - 22)

    def line(self, one, room=None, found=""):
        if room is None:
            found, room = self.panel(one)
        more, room = self.key(one, room)
        series = [self.among(kpi, one["over"]) for kpi in one["kpis"]]
        around, where, level, each = self.axis(one, room, series)
        found += more + around
        for number, points in enumerate(series):
            color, places = self.look["data"][number], [(where[date], level(value)) for date, value in points if date is not None]
            found += f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in places)}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round"/>'
            found += "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{color}"/>' for x, y in places)
        kpi, (x, _, width, _) = one["kpis"][0], room
        if kpi["target"] is not None:
            high, said = level(kpi["target"]), f'{self.words["goal"]}: {self.written(kpi["target"], kpi)}'
            found += self.rule(min(where.values()) - each / 2, high, x + width, high, self.look["ink"], True) + self.text(x + width, high - 6, said, TINY, self.look["ink"], 200, anchor="end")
        return found

    def months(self, one):
        found, room = self.panel(one)
        more, room = self.key(one, room)
        series = [self.among(kpi, one["over"]) for kpi in one["kpis"]]
        around, where, level, each = self.axis(one, room, series, True)
        found, thick = found + more + around, each * 0.7 / len(series)
        for number, points in enumerate(series):
            for date, value in points:
                left = where[date] - each * 0.35 + thick * number
                found += self.box(left, min(level(value), level(0)), thick - 1, abs(level(value) - level(0)), self.look["data"][number], min(self.corner, 2))
        return found

    def multiples(self, one):
        found, (x, y, width, height) = self.panel(one)
        names = [name for name, _ in self.among(one["kpis"][0], one["by"])]
        lines, columns = focus_page.panels(len(names), *one["place"][2:])
        wide, high = (width - 14 * (columns - 1)) / columns, (height - 10 * (lines - 1)) / lines
        every = [(name, [(date, value) for date, value in self.among(one["kpis"][0], one["over"], {one["by"]: name})]) for name in names[:lines * columns]]
        values = [value for _, points in every for _, value in points]
        marks = steps_for(min(values), max(values)) if values else [0, 1]
        for number, (name, points) in enumerate(every):
            left, top = x + number % columns * (wide + 14), y + number // columns * (high + 10)
            level = lambda value: top + high - 6 - (high - 34) * (value - marks[0]) / (marks[-1] - marks[0])
            now = self.written(points[-1][1], one["kpis"][0]) if points and one["over"] in focus.times_in(self.plan)[0] else ""  # how it is now. The last hour of the day, or Sunday, is not how it is now
            found += self.text(left, top + 14, name, TINY, self.look["text"], wide - style.wide(now + "  ", TINY, self.look["font"]), 600) + "".join(self.rule(left, level(mark), left + wide, level(mark), self.look["line"]) for mark in (marks[0], marks[-1]))
            places = [(left + wide * (place + 0.5) / len(points), level(value)) for place, (_, value) in enumerate(points)]
            found += f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in places)}" fill="none" stroke="{self.look["data"][0]}" stroke-width="2.5" stroke-linejoin="round"/>'
            found += self.text(left + wide, top + 14, now, TINY, self.look["soft"], wide, anchor="end") if now else ""
        return found

    def bars(self, one):
        found, (x, y, width, height) = self.panel(one)
        kpi, least = one["kpis"][0], one.get("look") == "least"
        every = sorted(((str(name), value) for name, value in self.among(kpi, one["by"]) if least or value > 0), key=lambda bar: (bar[1] if least else -bar[1], bar[0]))[:max(1, int(height // 20))]
        if not every:
            return found
        names = min(width * 0.48, max(style.wide(name, SUB, self.look["font"]) for name, _ in every) + 4)
        said = max(style.wide(self.written(value, kpi), SUB, self.look["font"]) for _, value in every) + 10
        left, each, most = x + names + 8, min(height / len(every), 54), max(abs(value) for _, value in every) or 1
        for number, (name, value) in enumerate(every):
            middle, long = y + each * (number + 0.5), (x + width - said - left) * abs(value) / most
            found += self.text(left - 8, middle + 5, name, SUB, self.look["soft"], names, anchor="end") + self.box(left, middle - each * 0.33, long, each * 0.66, self.look["data"][0], min(self.corner, 3))
            found += self.text(left + long + 6, middle + 5, self.written(value, kpi), SUB, self.look["text"], said)
        return found

    def heat(self, one):
        found, (x, y, width, height) = self.panel(one)
        kpi, times = one["kpis"][0], focus.time_columns(self.plan)
        rows, columns = self.among(kpi, one["rows"]), [name for name, _ in self.among(kpi, one["columns"])]
        rows = rows if one["rows"] in times else sorted(rows, key=lambda row: -row[1])
        cells = {(row, column): self.numbers.value(kpi, {one["rows"]: row, one["columns"]: column}) for row, _ in rows for column in columns}
        values = [value for value in cells.values() if value is not None]
        names = min(width * 0.36, max(style.wide(str(name), SUB, self.look["font"]) for name in [*(name for name, _ in rows), definitions.name_in_model(self.plan, one["rows"]) + "    "]) + 16)
        wide, high = (width - names) / len(columns), min(60, max(22, (height - 28) / len(rows)))
        found += self.box(x, y, width, 28, self.look["low"]) + self.text(x + 6, y + 19, definitions.name_in_model(self.plan, one["rows"]), SUB, self.look["ink"], names, 600)
        size = next((size for size in (SUB, SMALL, INSIDE) if all(style.wide(str(name), size, self.look["font"]) * 1.1 <= wide - 4 for name in columns)), INSIDE)
        found += "".join(self.text(x + names + wide * (number + 0.5), y + 19, name, size, self.look["ink"], wide - 2, 600, "middle") for number, name in enumerate(columns))
        for line, (row, _) in enumerate(rows[:lines_in(height - 28, high)]):
            top = y + 28 + line * high
            found += self.text(x + 6, top + high / 2 + 5, row, SUB, self.look["text"], names - 8)
            for number, column in enumerate(columns):
                if (value := cells[row, column]) is not None:
                    left = x + names + wide * number
                    found += self.box(left + 1, top + 1, wide - 2, high - 2, self.shade(value, min(values), max(values))) + self.text(left + wide / 2, top + high / 2 + 5, self.written(value, kpi), SUB, self.look["text"], wide, anchor="middle")
        return found

    def steps(self, one, shares):
        found, (x, y, width, height) = self.panel(one)
        values = [self.numbers.value(kpi) or 0 for kpi in one["kpis"]]
        names = min(width * 0.5, max(style.wide(kpi["short"], SUB, self.look["font"]) for kpi in one["kpis"]) + 12)
        middle, each, most = x + names + (width - names) / 2, min(59, height / len(values)), max(values) or 1  # Power BI does not make them higher: they stay in the middle
        for number, (kpi, value) in enumerate(zip(one["kpis"], values)):
            long, top = max((width - names) * value / most, 2), y + (height - each * len(values)) / 2 + each * number
            said = self.written(value, kpi) + (f" ({focus.written(value / values[number - 1], '0.0%', self.language)})" if shares and number and values[number - 1] else "")
            fits = style.wide(said, SUB, self.look["font"]) + 8 < long
            found += self.text(x + names - 8, top + each / 2 + 5, kpi["short"], SUB, self.look["soft"], names - 8, anchor="end") + self.box(middle - long / 2, top + 3, long, each - 6, self.look["data"][0], min(self.corner, 3))
            ink = max("#FFFFFF", "#000000", key=lambda one: style.contrast(one, self.look["data"][0])) if fits else self.look["text"]
            found += self.text(middle if fits else middle + long / 2 + 6, top + each / 2 + 5, said, SUB, ink, width, anchor="middle" if fits else "start")
        return found

    def funnel(self, one):
        return self.steps(one, True)

    def pyramid(self, one):
        return self.steps(one, False)

    def path(self, one):
        found, (x, y, width, height) = self.panel(one)
        many, wide = len(one["kpis"]), (width - 6 * (len(one["kpis"]) - 1)) / len(one["kpis"])
        for number, kpi in enumerate(one["kpis"]):
            left, tip = x + number * (wide + 6), 22
            found += f'<path d="M{left:.1f} {y:.1f}h{wide - tip:.1f}l{tip} {height / 2:.1f}l-{tip} {height / 2:.1f}h-{wide - tip:.1f}z" fill="{self.look["low"]}"/>'
            found += self.text(left + 12, y + 20, kpi["short"], SMALL, self.look["text"], wide - tip - 16) + self.text(left + 12, y + height / 2 + 10, self.written(self.numbers.value(kpi), kpi), 24, self.look["ink"], wide - tip - 16, 600)
            if number and (said := self.numbers.step(one["kpis"][number - 1], kpi)):
                found += self.text(left + 12, y + height - 10, said, SUB, self.look["soft"], wide - tip - 16)
        return found if many else ""

    def waterfall(self, one):
        found, (x, y, width, height) = self.panel(one)
        kpi = one["kpis"][0]
        every = sorted(((str(name), value) for name, value in self.among(kpi, one["by"])), key=lambda bar: (bar[1] <= 0, -abs(bar[1])))
        levels, total = [], 0
        for _, value in every:
            levels.append((total, total + value))
            total += value
        marks = steps_for(min(0, *(min(pair) for pair in levels)), max(0, *(max(pair) for pair in levels)))
        bars = [*((name, *pair, self.look["good" if pair[1] >= pair[0] else "bad"], value) for (name, value), pair in zip(every, levels)), (self.words["total"], 0, total, self.look["ink"], total)]
        bottom, each = y + height - 24, width / len(bars)
        level = lambda value: bottom - (bottom - y - 18) * (value - marks[0]) / (marks[-1] - marks[0])
        found += self.rule(x, level(0), x + width, level(0), self.look["line"])
        for number, (name, first, last, color, value) in enumerate(bars):
            left, (top, low) = x + each * number + each * 0.14, sorted((level(first), level(last)))
            found += self.box(left, top, each * 0.72, max(low - top, 1), color) + self.text(x + each * (number + 0.5), low + 13 if value < 0 else top - 5, self.written(value, kpi), SMALL, self.look["text"], each + 14, anchor="middle")
            found += self.text(x + each * (number + 0.5), y + height - 6, name, SMALL, self.look["soft"], each - 4, anchor="middle")
            if number < len(bars) - 1:
                found += self.rule(left + each * 0.72, level(last), left + each, level(last), self.look["soft"])
        return found

    def grid(self, found, room, head, rows, paint=None):
        """A table: its heads, and its rows, each one as (its letter, its cells). A column is as wide as what it has inside asks for, as Power BI makes it. paint: what is behind and in the letter of a cell."""
        x, y, width, height = room
        text = [max(style.wide(str(cells[number]), SUB, self.look["font"]) * (1.08 if weight > 400 and number else 1) for weight, cells in [(600, head), *rows]) for number in range(len(head))]
        first, air, high = min(width * 0.42, text[0] * 1.1 + 24), 10, min(34, max(19, (height - 28) / max(len(rows), 1)))
        if paint and first + sum(text[1:]) + air * len(text[1:]) > width:  # a tight table: the air between the columns gives way, and their names are still whole
            first = text[0] * 1.1 + 12
            air = max(0, (width - first - sum(text[1:])) / len(text[1:]))
        asked = [0, *(one + air for one in text[1:])]
        wide = [(width - first) * one / (sum(asked) or 1) for one in asked]
        place = lambda number: x + first + sum(wide[:number + 1]) - 8
        found += self.box(x, y, width, 28, self.look["low"]) + self.text(x + 6, y + 19, head[0], SUB, self.look["ink"], first - 10, 600)
        found += "".join(self.text(place(number), y + 19, said, SUB, self.look["ink"], wide[number] - min(8, air * 0.9), 600, "end") for number, said in enumerate(head[1:], 1))
        for line, (weight, cells) in enumerate(rows[:max(1, lines_in(height - 28, high))]):
            top = y + 28 + line * high
            found += self.rule(x, top + high, x + width, top + high, self.look["line"]) + self.text(x + (6 if weight > 400 or paint else 22), top + high / 2 + 5, cells[0], SUB, self.look["text"], first - (10 if paint else 24), weight)
            for number, said in enumerate(cells[1:], 1):
                behind, ink = paint(line, number) if paint else (None, None)
                found += (self.box(place(number) - wide[number] + 9, top + 1, wide[number] - 2, high - 2, behind) if behind else "") + self.text(place(number), top + high / 2 + 5, said, SUB, ink or self.look["text"], wide[number] - min(8, air * 0.9), weight, "end")
        return found

    def details(self, one):
        found, room = self.panel(one)
        kpis, least = one["kpis"], one.get("look") == "least"
        every = sorted(self.among(kpis[0], one["by"]), key=lambda row: row[1] if least else -row[1])
        values = [[self.numbers.value(kpi, {one["by"]: name}) for kpi in kpis] for name, _ in every]
        painted = next((number for number, kpi in enumerate(kpis) if kpi is focus_page.painted(one)), None)
        some = [row[painted] for row in values if row[painted] is not None] if painted is not None else []

        def paint(line, number):
            value, kpi = values[line][number - 1], kpis[number - 1]
            return self.shade(value, min(some), max(some)) if number - 1 == painted and value is not None else None, self.look["bad"] if self.wrong(kpi, value) else None
        return self.grid(found, room, [definitions.name_in_model(self.plan, one["by"]), *(kpi["name"] for kpi in kpis)], [(400, [name, *map(self.written, row, kpis)]) for (name, _), row in zip(every, values)], paint)

    def statement(self, one):
        found, room = self.panel(one)
        kpis, rows, values = one["kpis"], [], []
        for name, _ in sorted(self.among(kpis[0], one["rows"]), key=lambda row: -row[1]):
            inside = [(name, None), *((name, part) for part, _ in sorted(self.among(kpis[0], one["within"], {one["rows"]: name}), key=lambda row: -row[1]))]
            for group, part in inside:
                numbers = [self.numbers.value(kpi, {one["rows"]: group, **({one["within"]: part} if part is not None else {})}) for kpi in kpis]
                values.append(numbers)
                rows.append((600 if part is None else 400, [group if part is None else part, *map(self.written, numbers, kpis)]))
        rows.append((600, ["Total", *(self.written(self.numbers.value(kpi), kpi) for kpi in kpis)]))
        found = self.grid(found, room, [definitions.name_in_model(self.plan, one["rows"]), *(kpi["name"] for kpi in kpis)], rows)
        return found

    def scatter(self, one):
        found, (x, y, width, height) = self.panel(one)
        across, up, *size = one["kpis"]
        points = [(str(name), value, self.numbers.value(up, {one["by"]: name}), self.numbers.value(size[0], {one["by"]: name}) if size else 1) for name, value in self.among(across, one["by"])]
        points = [point for point in points if point[2] is not None]
        if not points:
            return found
        marks, ups = steps_for(0, max(point[1] for point in points) * 1.08), steps_for(0, max(point[2] for point in points) * 1.08)
        said = [self.mark(mark, up, ups[1] - ups[0]) for mark in ups]
        left, bottom = x + max(style.wide(one, SUB, self.look["font"]) for one in said) + 10, y + height - 40
        place, level = lambda value: left + (x + width - 20 - left) * value / marks[-1], lambda value: bottom - (bottom - y - 22) * value / ups[-1]
        found += self.text(x, y + 12, up["name"], SMALL, self.look["soft"], width / 2) + self.text(x + width, y + height - 2, across["name"], SMALL, self.look["soft"], width / 2, anchor="end")
        found += "".join(self.rule(left, level(mark), x + width - 20, level(mark), self.look["line"]) + self.text(left - 8, level(mark) + 5, text, SUB, self.look["soft"], 90, anchor="end") for mark, text in zip(ups, said))
        found += "".join(self.text(place(mark), bottom + 18, self.mark(mark, across, marks[1] - marks[0]), SUB, self.look["soft"], 90, anchor="middle") for mark in marks)
        ratio = (self.numbers.value(up) or 0) / (self.numbers.value(across) or 1)
        end = min(marks[-1], ups[-1] / ratio if ratio else marks[-1])
        found += self.rule(left, bottom, place(end), level(end * ratio), self.look["ink"], True) + self.text(place(end) - 4, level(end * ratio) - 6, self.words["ratio"], SMALL, self.look["ink"], 140, anchor="end")
        most = max(point[3] or 0 for point in points) or 1
        dots = [(name, place(value), level(high), 4 + 10 * ((big or 0) / most) ** 0.5 if size else 6) for name, value, high, big in points]
        found += "".join(f'<circle cx="{across_:.1f}" cy="{down:.1f}" r="{around:.1f}" fill="{self.look["data"][0]}" fill-opacity="0.85"/>' for _, across_, down, around in dots)
        return found + self.beside(dots, (left, y, x + width, bottom))

    def beside(self, dots, room):
        """The name of each point of a cloud: over it, at one side or under it, in the first place where it is not over another name, nor over another point."""
        taken, found = [(across - around, down - around, across + around, down + around) for _, across, down, around in dots], ""
        clear = lambda box: box[0] >= room[0] and box[2] <= room[2] and box[1] >= room[1] and not any(box[0] < other[2] and box[2] > other[0] and box[1] < other[3] and box[3] > other[1] for other in taken)
        for name, across, down, around in dots:
            wide, far = style.wide(name, SMALL, self.look["font"]), around + 4
            ways = [(across, down - far, "middle", across - wide / 2), (across + far, down + 4, "start", across + far), (across - far, down + 4, "end", across - far - wide), (across, down + far + 9, "middle", across - wide / 2)]
            boxes = [(start, line - 10, start + wide, line + 3) for _, line, _, start in ways]
            number = next((number for number, box in enumerate(boxes) if clear(box)), 0)
            taken.append(boxes[number])
            found += self.text(ways[number][0], ways[number][1], name, SMALL, self.look["text"], 170, anchor=ways[number][2])
        return found

    # the whole page

    def top(self):
        """The band: the name of the project, the days that are seen, the lists to choose, and the button."""
        look, strip = self.look, 6 if self.look["theme"] else 1
        right, found = PAGE[0] - EDGE, self.box(0, 0, PAGE[0], BAND - strip, look["brand"]) + self.box(0, BAND - strip, PAGE[0], strip, look["accent" if look["theme"] else "line"])
        wide = 1.1 * style.wide(self.words["how"], SUB, look["font"]) + 32
        found += self.box(right - wide, 13, wide, 40, look["page"], 8, look["ink"]) + self.text(right - wide / 2, 38, self.words["how"], SUB, look["ink"], wide, anchor="middle")
        right -= wide
        for _, column in reversed(focus_page.picks(self.plan)):
            right -= 8 + 164
            found += self.box(right, 4, 164, 58, look["card"], self.corner) + self.text(right + 10, 23, definitions.name_in_model(self.plan, column), SMALL, look["text"], 140, 600) + self.text(right + 10, 48, ALL[self.language], SUB, look["text"], 120)
            found += f'<path d="M{right + 144:.0f} 41l5 6l5-6" fill="none" stroke="{look["soft"]}" stroke-width="1.6"/>'
        found += self.text(EDGE, 30, self.plan["project"], 26.7, look["on_brand"], right - EDGE - 20, 600)
        if focus.day_of(self.plan):
            found += self.text(EDGE, 54, self.numbers.period(focus.approach_of(self.plan)[self.language]["name"]), SMALL, look["on_brand"], right - EDGE - 20)
        return found

    def page(self):
        drawn = [self.box(0, 0, *PAGE, self.look["page"]), self.top(), *(getattr(self, one["kind"])(one) for one in self.pieces)]
        about = html.escape(f'{self.plan["project"]}: {focus.approach_of(self.plan)[self.language]["name"]}')
        return f'<svg viewBox="0 0 {PAGE[0]} {PAGE[1]}" role="img" aria-label="{about}" font-family="{html.escape(self.look["font"])}, sans-serif">{"".join(drawn)}</svg>'


def drawing(plan, numbers, look, days=None):
    return Drawing(plan, numbers, look, days).page()
