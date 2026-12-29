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


def marketing(chance, say):
    """One row for each day and campaign: how many times its ad was shown, how many people clicked, what it cost, and what those people bought."""
    years = {  # how the year goes for each kind of campaign, from January to December
        "beans": (1.10, 1.07, 1.02, 0.97, 0.94, 0.87, 0.80, 0.78, 0.95, 1.05, 1.14, 1.20),
        "ice": (0.15, 0.15, 0.3, 0.6, 1.2, 2.2, 2.9, 2.8, 1.4, 0.4, 0.15, 0.15),
        "even": (1,) * 12,
    }
    holidays = ((1, 1, 1, 5, 3.6), (2, 1, 2, 14, 2.8), (4, 20, 5, 3, 2.9), (11, 9, 12, 23, 5.6), (12, 24, 12, 31, 3.6))  # from a day to another one, and how much more is spent on gift boxes: Christmas, February 14, and Mother's Day
    no_count = datetime.date(2026, 3, 10), datetime.date(2026, 3, 18)  # between these days, social media did not count what people bought
    search, social, video = say("Search", "Buscador"), say("Social media", "Redes sociales"), say("Video", "Vídeo")
    campaigns = (  # its name, its platform, what it spends in a day, what a thousand times on the screen cost, how many click and how many of those buy, for how much, how much of that is the product, and its year
        (say("Coffee beans", "Café en grano"), search, 41.5, 34, 0.053, 0.062, 33, 0.42, "beans"),
        (say("Subscription", "Suscripción"), search, 7.2, 36, 0.075, 0.083, 41, 0.44, "even"),
        (say("Order ahead", "Pide y recoge"), search, 34.5, 22, 0.062, 0.086, 9.4, 0.33, "even"),
        (say("Capsules", "Cápsulas"), social, 78.5, 6.6, 0.0192, 0.0138, 26, 0.51, "even"),
        (say("Iced coffee", "Café helado"), social, 15.5, 5.1, 0.0175, 0.061, 8.6, 0.3, "ice"),
        (say("Gift boxes", "Cajas regalo"), social, 11.2, 7.2, 0.0152, 0.0445, 47, 0.48, "even"),
        (say("Barista course", "Curso de barista"), video, 57, 5.6, 0.0166, 0.0232, 42, 0.36, "even"),
        (say("Brunch", "Brunch"), video, 29.6, 5.2, 0.0118, 0.028, 27, 0.38, "even"),
    )
    yield say(["Date", "Platform", "Campaign", "Impressions", "Clicks", "Amount spent", "Conversions", "Conversion value", "Cost of goods sold"],
              ["Fecha", "Plataforma", "Campaña", "Impresiones", "Clics", "Importe gastado", "Conversiones", "Valor de conversión", "Coste de los bienes vendidos"])
    for day in days():
        weekend, crowded = day.weekday() > 4, 1.17 if day.month > 10 else 0.9 if day.month in (1, 8) else 1  # before Christmas everybody pays more to be seen
        gifts = next((more for month, first, until, last, more in holidays if (month, first) <= (day.month, day.day) <= (until, last)), 1)
        tired = 1 - 0.8 * (day - FIRST).days / (LAST - FIRST).days  # the video of the course is always the same one, and each month fewer people click on it
        for number, (name, platform, budget, thousand, click, buy, worth, product, year) in enumerate(campaigns):
            if number == 7 and day.month == 8:  # in August there is no brunch
                continue
            season = years[year][day.month - 1]
            spent = chance.around(budget * (gifts if number == 5 else season if year == "ice" else 1), 0.13)
            shown = int(spent / chance.around(thousand * crowded, 0.12) * 1000)
            clicks = int(shown * chance.around(click * (tired if number == 6 else 1), 0.16) + chance.next())
            wanted = buy * (season if year == "beans" else 1.35 if number in (2, 7) and weekend else 0.93 if weekend else 1)
            bought = int(clicks * chance.around(wanted, 0.3) + chance.next())
            sold = round(bought * chance.around(worth, 0.14), 2)
            cost = round(sold * chance.around(product, 0.07), 2)
            lost = platform == social and no_count[0] <= day <= no_count[1]
            yield [day, platform, name, shown, clicks, round(spent, 2), *((None, None, None) if lost else (bought, sold, cost))]


def finance(chance, say):
    """One row for each month (its last day), line and place: how much it was, and how much was planned."""
    downtown, north, beach = say("Downtown café", "Café Centro"), say("North café", "Café Norte"), say("Beach café", "Café Playa")
    bakery, kitchen, warehouse, deliveries, office = say("Bakery", "Obrador"), say("Main kitchen", "Cocina central"), say("Warehouse", "Almacén"), say("Deliveries", "Reparto"), say("Office", "Oficina")
    income, expense, fixed, variable = say("Income", "Ingreso"), say("Expense", "Gasto"), say("Fixed", "Fijo"), say("Variable", "Variable")
    cafes, web, catering = say("Cafés", "Cafés"), say("Online shop", "Tienda web"), say("Catering", "Catering")
    payroll, purchases, rent, energy, other = say("Payroll", "Personal"), say("Purchases", "Compras"), say("Rent", "Alquiler"), say("Energy", "Energía"), say("Other costs", "Otros gastos")
    city = (0.97, 0.96, 0.99, 1.00, 1.02, 1.01, 0.98, 0.94, 1.01, 1.03, 1.02, 1.06)  # how each month of the year goes in the city, at the beach and in the web
    shore = (0.87, 0.87, 0.92, 1.00, 1.03, 1.11, 1.20, 1.22, 1.06, 0.95, 0.89, 0.91)
    parcels = (0.86, 0.84, 0.90, 0.92, 0.95, 0.90, 0.84, 0.80, 0.95, 1.05, 1.30, 1.60)
    sales = {downtown: (274000, city), north: (188000, city), beach: (169000, shore)}
    staff = {bakery: 47600, kitchen: 56900, warehouse: 29100, deliveries: 32700, downtown: 36900, north: 26800, beach: 24400, office: 32600}
    rents = {downtown: 17400, north: 9650, beach: 11300, bakery: 5380, kitchen: 6920, warehouse: 4750, office: 3150}
    power = {bakery: 8300, kitchen: 6200, downtown: 3150, north: 2300, beach: 2650, warehouse: 1350, office: 600}
    others = {downtown: 9700, north: 6400, beach: 6700, bakery: 4500, kitchen: 5500, warehouse: 3800, deliveries: 7900, office: 6600}
    shock = {1: 1.55, 2: 2.25, 3: 2.10, 4: 1.55}  # what electricity cost in the first months of 2026, beside what it usually does
    ends = [day for day in days(FIRST, LAST) if (day + datetime.timedelta(1)).day == 1]
    yield say(["Date", "Location", "Type", "Line item", "Fixed or variable", "Amount", "Budget"], ["Fecha", "Centro", "Tipo", "Partida", "Fijo o variable", "Importe", "Presupuesto"])
    for number, day in enumerate(ends):
        season, second = day.month - 1, day.year == 2026
        came, planned = 0, 0  # what is sold in the month decides what has to be bought
        for place, (usual, months) in sales.items():
            plan = usual * months[season] * (1.035 if second else 1)
            sold = chance.around(plan * (0.993 if second else 1.004), 0.025)
            came, planned = came + sold, planned + plan
            yield [day, place, income, cafes, None, round(sold, 2), round(plan / 100) * 100.0]
        plan = 45000 * parcels[season] * (1.08 if second else 1)
        sold = chance.around(plan, 0.07)
        came, planned = came + sold, planned + plan
        yield [day, warehouse, income, web, None, round(sold, 2), round(plan / 100) * 100.0]
        if number >= 8:  # catering begins in September 2025, when nobody had planned it, and it grows every month
            sold, plan = chance.around(5200 + 3300 * (number - 8), 0.08), 17000 + 1500 * (number - 12) if second else None
            came, planned = came + sold, planned + (plan or 0)
            yield [day, kitchen, income, catering, None, round(sold, 2), plan and float(plan)]
        for place, usual in staff.items():
            yield [day, place, expense, payroll, fixed, round(chance.around(usual * 1.0072 ** number, 0.015), 2), round(usual * 1.0064 ** number / 100) * 100.0]
        for place, part in {bakery: 0.123, kitchen: 0.116, warehouse: 0.056}.items():
            yield [day, place, expense, purchases, variable, round(chance.around(came * part, 0.04), 2), round(planned * part / 100) * 100.0]
        for place, usual in rents.items():
            yield [day, place, expense, rent, fixed, round(usual * (1.028 if second else 1), 2), float(round(usual * (1.02 if second else 1)))]
        for place, usual in power.items():
            paid = chance.around(usual * (1.12 if day.month in (1, 2, 7, 8, 12) else 0.96) * (shock.get(day.month, 1.06) if second else 1), 0.06)
            late = day == LAST and place == beach  # its bill has not come yet
            yield [day, place, expense, energy, fixed, None if late else round(paid, 2), round(usual * (1.03 if second else 1) / 10) * 10.0]
        for place, usual in others.items():
            broken = 27400 if place == kitchen and (day.year, day.month) == (2026, 2) else 0  # an oven that broke
            yield [day, place, expense, other, fixed, round(chance.around(usual, 0.22) + broken, 2), float(usual)]


def people(chance, say):
    """One row for each month (its last day), department and kind of contract, with five people or more in every one: what a smaller group did would be what somebody did."""
    bakery, kitchen, warehouse, deliveries = say("Bakery", "Obrador"), say("Main kitchen", "Cocina central"), say("Warehouse", "Almacén"), say("Deliveries", "Reparto")
    downtown, north, beach, office = say("Downtown café", "Café Centro"), say("North café", "Café Norte"), say("Beach café", "Café Playa"), say("Office", "Oficina")
    staff, helpers = say("Permanent", "Indefinido"), say("Temporary", "Temporal")
    groups = [  # people at the start and at the end, how many of each 100 leave in a normal month, and what one of them costs in a month
        (bakery, staff, 16, 18, 1.1, 2215), (bakery, helpers, 6, 7, 5.5, 1865), (kitchen, staff, 17, 20, 1.3, 2205), (kitchen, helpers, 8, 9, 5.5, 1850), (warehouse, staff, 13, 15, 1.2, 2130),
        (deliveries, staff, 9, 11, 1.8, 2065), (deliveries, helpers, 6, 7, 6.5, 1780), (downtown, staff, 13, 14, 1.3, 2090), (downtown, helpers, 6, 7, 6.0, 1760), (north, staff, 12, 14, 1.4, 2060),
        (beach, staff, 7, 8, 1.4, 2045), (beach, helpers, 6, 7, 6.0, 1745), (office, staff, 11, 13, 0.6, 2760)]
    lost = {bakery: 0.047, kitchen: 0.060, warehouse: 0.054, deliveries: 0.073, downtown: 0.045, north: 0.043, beach: 0.041, office: 0.023}  # the part of the hours that is lost in a normal month
    winter = (1.62, 1.55, 1.12, 0.90, 0.84, 0.79, 0.76, 0.82, 0.88, 0.98, 1.14, 1.50)
    extra = {bakery: 0.019, kitchen: 0.018, warehouse: 0.013, deliveries: 0.021, downtown: 0.012, north: 0.010, beach: 0.011}  # nobody writes down the extra hours of the office
    month_hours = (0.97, 0.94, 1.03, 0.97, 1.01, 1.02, 0.97, 0.84, 1.01, 1.06, 1.02, 0.94)  # without vacation or holidays
    ends = [day for day in days(FIRST, LAST) if (day + datetime.timedelta(1)).day == 1]
    team = [first for _, _, first, *_ in groups]
    yield say(["Date", "Department", "Contract type", "Headcount", "Hires", "Separations", "Scheduled hours", "Absence hours", "Overtime hours", "Labor cost"],
              ["Fecha", "Departamento", "Tipo de contrato", "Plantilla", "Altas", "Salidas", "Horas previstas", "Horas de ausencia", "Horas extra", "Coste empresa"])
    for number, day in enumerate(ends):
        month, second = day.month, day.year == 2026
        for one, (place, contract, first, final, rate, pay) in enumerate(groups):
            before, wanted = team[one], round(first + (final - first) * min((number + one % 5) / (len(ends) - 1), 1))
            summer = place == kitchen and month in (7, 8)  # the hotels of the beach pay more, and nobody can be found for the kitchen until the fall
            gone = min(chance.times(before * rate / 100), 3) + (2 if second else 1) * summer
            soon = 0 if summer else 0.25 if month == 8 else 0.7  # how easy it is to find somebody in the same month
            came = max(sum(chance.next() < soon for _ in range(wanted - before + gone)), 5 - before + gone)
            team[one] = now = before - gone + came
            hours = now * chance.around((139 if contract == staff else 117) * month_hours[month - 1], 0.02)
            away = hours * chance.around(lost[place] * winter[month - 1], 0.17)
            more = extra.get(place, 0) * (2.1 if month == 12 and place in (bakery, warehouse, deliveries) else 2.6 if month in (7, 8) and place == beach else (3.2 if second else 2.1) if month in (7, 8, 9) and place == kitchen else 1)
            over = hours * chance.around(more, 0.25)
            cost = now * chance.around(pay * (1.031 if second else 1), 0.012) + over * 15.4
            unknown = place == north and (day.year, month) == (2025, 5)  # that month nobody wrote down who was away
            yield [day, place, contract, now, came, gone, round(hours * 4) / 4, None if unknown else round(away * 4) / 4, round(over * 4) / 4 if place in extra else None, round(cost, 2)]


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


def stock(chance, say):
    """One row for each day and product: how many are left, how many came in and went out, how many the cafés asked for, and how many of them got there on time."""
    years = {  # how the year goes for each kind of product, from January to December
        "hot": (1.10, 1.07, 1.03, 0.98, 0.94, 0.87, 0.82, 0.78, 0.95, 1.04, 1.09, 1.13),
        "cold": (0.72, 0.76, 0.86, 0.98, 1.14, 1.33, 1.48, 1.44, 1.16, 0.92, 0.77, 0.74),
        "winter": (1.55, 1.42, 1.12, 0.80, 0.58, 0.40, 0.31, 0.30, 0.62, 1.08, 1.46, 1.76),
        "even": (1,) * 12,
    }
    shut = datetime.date(2025, 12, 25), datetime.date(2026, 1, 1)  # with the cafés shut, nobody looks at the warehouse
    same_price = datetime.date(2026, 3, 1)  # since this day, the oat milk costs in the cafés the same as the other one, and twice as many people ask for it
    reader = datetime.date(2026, 2, 1)  # since this day, they count with a bar code reader, and not on a sheet of paper
    one_zero_more = datetime.date(2026, 9, 1)  # the first order of decaf after this day was of 360, and they only wanted 36
    coffee, drinks, pantry, to_go = say("Coffee", "Café"), say("Milk and juice", "Leche y zumos"), say("Pantry", "Despensa"), say("To go", "Para llevar")
    products = (  # its name, its family, how many the cafés ask for in a day, what one costs, its minimum, how many are ordered each time, the days that they take to come, and its year
        (say("Coffee beans", "Café en grano"), coffee, 14, 13.5, 135, 240, 6, "hot"),
        (say("Decaf coffee", "Descafeinado"), coffee, 1.6, 14.8, 18, 36, 6, "even"),
        (say("Capsules", "Cápsulas"), coffee, 21, 1.95, 240, 480, 8, "hot"),
        (say("Whole milk", "Leche entera"), drinks, 74, 0.92, 290, 520, 2, "even"),
        (say("Oat milk", "Leche de avena"), drinks, 11, 1.48, 70, 130, 5.5, "even"),
        (say("Orange juice", "Zumo"), drinks, 17, 1.35, 90, 190, 3, "cold"),
        (say("Sugar", "Azúcar"), pantry, 6, 0.98, 60, 110, 5, "even"),
        (say("Cocoa powder", "Cacao"), pantry, 2.2, 8.2, 32, 45, 7, "winter"),
        (say("Flour", "Harina"), pantry, 34, 0.62, 180, 400, 3, "even"),
        (say("Paper cups", "Vasos de papel"), to_go, 11, 3.1, 135, 260, 14, "hot"),  # their supplier is slow, and never takes the same time
        (say("Lids", "Tapas"), to_go, 7, 3.6, 80, 180, 8, "hot"),
        (say("Napkins", "Servilletas"), to_go, 5, 1.25, None, 140, 5, "even"),  # nobody wrote down a minimum for these
    )
    left, coming = [round((product[4] or 40) * 1.6) for product in products], [[] for _ in products]
    yield say(["Date", "Product", "Category", "Units on hand", "Minimum stock", "Units in", "Units out", "Unit cost", "Units ordered", "Shipped on time", "Counted stock"],
              ["Fecha", "Producto", "Familia", "Existencias", "Stock mínimo", "Entradas", "Salidas", "Coste unitario", "Unidades pedidas", "Servidas a tiempo", "Stock contado"])
    for day in days():
        if day in shut:
            continue
        for number, (name, family, daily, price, minimum, order, wait, year) in enumerate(products):
            came = sum(many for when, many in coming[number] if when <= day)
            coming[number] = [(when, many) for when, many in coming[number] if when > day]
            asked = daily * years[year][day.month - 1] * (1.22 if day.weekday() > 4 else 0.92) * (2.1 if number == 4 and day >= same_price else 1)
            asked = int(chance.around(asked, 0.3) + chance.next())
            went = min(asked, left[number] + came)
            left[number] += came - went
            on_time = went if chance.next() > 0.06 else int(went * (0.3 + 0.6 * chance.next()))  # some days, the van is late
            if left[number] + sum(many for _, many in coming[number]) < (minimum or 25):
                when = day + datetime.timedelta(max(1, round(chance.around(wait, 0.7 if number == 9 else 0.25))))
                when += datetime.timedelta(max(0, 7 - when.weekday()) if when.weekday() > 4 else 0)  # nobody brings anything on a weekend
                wrong = number == 1 and day >= one_zero_more
                coming[number].append((when, order * 10 if wrong else order))
            counted = None
            if (day + datetime.timedelta(1)).day == 1:  # on the last day of the month, somebody counts all of it by hand
                right = chance.next() < (0.93 if day >= reader else 0.76)
                counted = left[number] if right else max(0, left[number] + chance.one({-7: 1, -3: 3, -2: 4, -1: 6, 1: 4, 2: 2, 6: 1}))
            yield [day, name, family, left[number], minimum, came, went, price, asked, on_time, counted]
            left[number] = left[number] if counted is None else counted


MADE = {  # who makes the rows, the name that chance starts from, and the one of the file in each language
    "marketing": (marketing, "adverts", ("ad_campaigns", "campanas_de_anuncios")),
    "finance": (finance, "money", ("finance", "finanzas")),
    "people": (people, "team", ("people", "personas")),
    "safety": (safety, "accidents", ("safety", "seguridad")),
    "stock": (stock, "shelves", ("daily_stock", "existencias_diarias")),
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
