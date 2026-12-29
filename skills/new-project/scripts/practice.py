"""Practice data for the approaches: almost two years of a small chain of cafés that does not exist, for whoever wants to see how a page looks before having data of their own.

  file(approach, language, folder)     writes the file of an approach, and says where it is

The rows are always the same ones, and the same in the two languages: they come from chance, but chance starts each time from the same number, and only random() is used, which gives the same in
every version of Python. Nobody has a name, and there is nothing in them that says who somebody is."""
import csv
import datetime
import io
import pathlib
import random

FIRST, LAST = datetime.date(2025, 1, 1), datetime.date(2026, 11, 30)  # until the last day of the café example, so that the two tell the same story


class Chance:
    """What happens by chance, always the same for the same name."""

    def __init__(self, name):
        self.next = random.Random(name).random

    def one(self, options):
        """One of {option: how many times more than the others}."""
        left = self.next() * sum(options.values())
        for option, weight in options.items():
            left -= weight
            if left < 0:
                return option
        return option

    def around(self, value, part=0.2):
        """A number near another one: with 0.2, from a 20% less to a 20% more."""
        return value * (1 - part + 2 * part * self.next())

    def times(self, average):
        """How many times something happens, when it happens so many on average."""
        found, left = 0, average
        while self.next() < left / (1 + left):
            found += 1
        return found


def days(first=FIRST, last=LAST):
    return [first + datetime.timedelta(number) for number in range((last - first).days + 1)]


def safety(chance, say):
    """One row for each time that something happened and, in the same file, one for each day, place and shift with the hours worked: in those ones nothing happened."""
    morning, evening, night = say("Morning", "Mañana"), say("Evening", "Tarde"), say("Night", "Noche")
    cut, burn, slip, strain, object_, traffic = say("Cuts", "Cortes"), say("Burns", "Quemaduras"), say("Slips and falls", "Resbalones y caídas"), say("Lifting", "Sobreesfuerzos"), say("Falling objects", "Caída de objetos"), say("Traffic", "Tráfico")
    cafe = {slip: 4, cut: 2, burn: 2}
    places = {  # who works there in each shift, how much more happens in each one, and why
        say("Bakery", "Obrador"): ({night: (14, 7), morning: (8, 2)}, {burn: 5, strain: 3, slip: 2, cut: 1}),
        say("Main kitchen", "Cocina central"): ({morning: (16, 4), evening: (12, 3)}, {cut: 5, burn: 3, slip: 3}),
        say("Warehouse", "Almacén"): ({morning: (9, 4), evening: (5, 1.5)}, {strain: 4, object_: 3, slip: 1}),
        say("Deliveries", "Reparto"): ({morning: (10, 2), evening: (6, 2)}, {traffic: 4, strain: 3}),
        say("Downtown café", "Café Centro"): ({morning: (9, 1), evening: (9, 1.5)}, cafe),
        say("North café", "Café Norte"): ({morning: (7, 0.7), evening: (6, 0.7)}, cafe),
        say("Beach café", "Café Playa"): ({morning: (6, 0.6), evening: (7, 1)}, cafe),
        say("Office", "Oficina"): ({morning: (11, 0.3)}, {slip: 1}),
    }
    where = {(place, shift): risk for place, (shifts, _) in places.items() for shift, (_, risk) in shifts.items()}
    lost, light, near = say("With days off", "Accidente con baja"), say("Without days off", "Accidente sin baja"), say("Near miss", "Casi accidente")
    yield say(["Date", "Place", "Shift", "What happened", "Cause", "Days off", "Hours worked"], ["Fecha", "Centro", "Turno", "Qué pasó", "Causa", "Días de baja", "Horas trabajadas"])
    for day in days():
        told = 1 if day < datetime.date(2026, 1, 15) else 2.6  # since that day, they are asked to tell the scares too
        for place, (shifts, _) in places.items():
            for shift, (people, _) in shifts.items():
                yield [day, place, shift, None, None, None, round(people * 8 * (0.6 if day.weekday() > 4 else 1) * (0.93 + 0.1 * chance.next()))]
        for kind, average in ((lost, 0.036 if day.year == 2025 else 0.018), (light, 0.09 if day.year == 2025 else 0.07), (near, 0.07 * told)):
            for _ in range(chance.times(average)):
                place, shift = chance.one(where)
                yield [day, place, shift, kind, chance.one(places[place][1]), int(2 + 26 * chance.next() ** 2) if kind == lost else None, None]


MADE = {  # who makes the rows, the name that chance starts from, and the one of the file in each language
    "safety": (safety, "accidents", ("safety", "seguridad")),
}


def written(value, language):
    """A value as a file of that language has it: in Spanish, the days go before the months, and the decimals after a comma."""
    if isinstance(value, datetime.datetime):
        return f"{value:%d/%m/%Y %H:%M}" if language == "es" else f"{value:%Y-%m-%d %H:%M}"
    if isinstance(value, datetime.date):
        return f"{value:%d/%m/%Y}" if language == "es" else f"{value:%Y-%m-%d}"
    if isinstance(value, float):
        return f"{value:.2f}".replace(".", ",") if language == "es" else f"{value:.2f}"
    return "" if value is None else str(value)


def file(approach, language, folder):
    """Write the practice data of an approach, each row with its number."""
    say = lambda english, spanish: spanish if language == "es" else english
    make, start, names = MADE[approach]
    header, *rows = make(Chance(start), say)
    text = io.StringIO()
    lines = csv.writer(text, delimiter=say(",", ";"), lineterminator="\n")
    lines.writerow(["Id", *header])
    lines.writerows([number, *(written(value, language) for value in row)] for number, row in enumerate(rows, 1))
    place = pathlib.Path(folder) / f"{say(*names)}.csv"
    place.parent.mkdir(parents=True, exist_ok=True)
    place.write_text(text.getvalue(), encoding="utf-8", newline="")
    return place
