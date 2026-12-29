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


def shop(chance, say):
    """One row for each ticket of the till, which is always of only one product. When something is given back, there is another row with the same amount, and its type says so."""
    hot, cold, sweet, savory = say("Hot drinks", "Bebidas calientes"), say("Cold drinks", "Bebidas frías"), say("Pastries", "Dulces"), say("Savory", "Salados")
    products = (  # its price before tax in each year, what it costs, and how much it is asked for in the morning, at midday and in the afternoon
        (say("Latte", "Café con leche"), hot, (1.73, 1.82), 0.47, (10, 5, 8)),
        (say("Espresso", "Café solo"), hot, (1.36, 1.45), 0.29, (5, 6, 3)),
        (say("Herbal tea", "Infusión"), hot, (1.91, 2.00), 0.14, (0.5, 0.7, 1.3)),
        (say("Orange juice", "Zumo de naranja"), cold, (3.09, 3.27), 1.38, (3, 1.5, 0.8)),
        (say("Croissant", "Cruasán"), sweet, (1.73, 1.82), 0.72, (5, 1, 2.5)),
        (say("Homemade cake", "Tarta casera"), sweet, (4.09, 4.36), 1.55, (0.7, 2.2, 5)),
        (say("Tomato toast", "Tostada con tomate"), savory, (2.64, 2.82), 0.84, (7, 1, 0.5)),
        (say("Omelet sandwich", "Bocadillo de tortilla"), savory, (4.73, 5.00), 1.96, (1.5, 7, 1.2)),
    )
    asked = [{number: product[4][part] for number, product in enumerate(products)} for part in range(3)]
    weekday = (0.5, 1.2, 1.5, 1.1, 0.8, 0.6, 0.9, 0.9, 0.5, 0.7, 0.9, 0.8, 0.4, 0.2)  # how many tickets there are in each hour, from 7 to 20
    saturday = (0.2, 0.8, 2.0, 3.1, 2.8, 1.8, 1.1, 0.8, 0.6, 0.8, 1.1, 0.9, 0.5, 0.3)
    sunday = (0.1, 0.4, 1.0, 1.6, 1.6, 1.1, 0.7, 0.5, 0.3, 0.4, 0.6, 0.4, 0.2, 0.1)
    season = {1: 0.92, 2: 0.95, 7: 0.92, 8: 0.8, 11: 1.14, 12: 1.2}  # in the city. By the sea, the good months are the ones of summer
    beach = {1: 0.7, 2: 0.75, 3: 0.85, 6: 1.2, 7: 1.5, 8: 1.6, 9: 1.15, 11: 0.8, 12: 0.85}
    stores = ((say("Downtown café", "Café Centro"), 1.1, season), (say("North café", "Café Norte"), 1.0, season), (say("Beach café", "Café Playa"), 0.98, beach))
    dearer = datetime.date(2026, 2, 2)  # since that day, the new prices
    works = datetime.date(2026, 1, 12), datetime.date(2026, 1, 25)  # the café by the sea is closed: they are painting it
    sale, refund = say("Sale", "Venta"), say("Refund", "Devolución")
    yield say(["Date and time", "Store", "Product", "Category", "Units", "Amount before tax", "Cost", "Receipt type"], ["Fecha y hora", "Tienda", "Producto", "Categoría", "Unidades", "Importe sin IVA", "Coste", "Tipo de ticket"])
    for day in days():
        tickets = []
        if (day.month, day.day) == (12, 25):
            continue
        for number, (store, size, months) in enumerate(stores):
            if number == 2 and works[0] <= day <= works[1]:
                continue
            for place, average in enumerate(saturday if day.weekday() == 5 else sunday if day.weekday() == 6 else weekday):
                hour = 7 + place
                quiet = 0.22 if number == 1 and hour > 14 else 1  # the offices around it are empty in the afternoon
                for _ in range(chance.times(average * size * months.get(day.month, 1) * quiet)):
                    name, category, prices, cost, _ = products[chance.one(asked[0 if hour < 12 else 1 if hour < 16 else 2])]
                    units = chance.one({1: 52, 2: 32, 3: 10, 4: 6} if day.weekday() < 5 else {1: 38, 2: 36, 3: 15, 4: 11})
                    moment = datetime.datetime(day.year, day.month, day.day, hour, int(60 * chance.next()))
                    amount = round(units * prices[day >= dearer] * (0.9 if chance.next() < 0.07 else 1), 2)  # some have the discount of the regulars
                    paid = round(units * cost * (1.09 if day >= datetime.date(2025, 10, 1) else 1) * chance.around(1, 0.05), 2)  # that autumn, coffee and milk went up
                    tickets.append((moment, [store, name, category, units, amount, None if chance.next() < 0.004 else paid, sale]))
                    if chance.next() < 0.013:
                        tickets.append((moment.replace(minute=min(59, moment.minute + 2 + int(9 * chance.next()))), [store, name, category, units, amount, None, refund]))
        for moment, ticket in sorted(tickets, key=lambda one: one[0]):
            yield [say(f"{moment:%Y-%m-%d %H:%M:%S}", moment), *ticket]  # in English it goes with its seconds: without them, sources.py takes it for a text


def online(chance, say):
    """One row for each day, channel and device: how many visits there were, how many of them filled a cart, started to pay and bought, and the money. What comes back is in the row of the day in which it comes back."""
    phone, computer, tablet = say("Phone", "Móvil"), say("Computer", "Ordenador"), say("Tablet", "Tableta")
    channels = (  # how many visits a day, how many of them fill a cart, and how many come from each device
        (say("Search engines", "Buscadores"), 130, 0.08, {phone: 0.58, computer: 0.36, tablet: 0.06}),
        (say("Social media", "Redes sociales"), 190, 0.022, {phone: 0.88, computer: 0.08, tablet: 0.04}),
        (say("Email", "Correo"), 38, 0.15, {phone: 0.5, computer: 0.44, tablet: 0.06}),
        (say("Direct", "Directo"), 75, 0.1, {phone: 0.52, computer: 0.42, tablet: 0.06}),
        (say("Ads", "Anuncios"), 85, 0.055, {phone: 0.72, computer: 0.23, tablet: 0.05}),
    )
    fixed = datetime.date(2026, 3, 16)  # until that day, in many phones the button to pay did not work
    start, finish = {phone: 0.56, computer: 0.62, tablet: 0.58}, {phone: 0.34, computer: 0.74, tablet: 0.66}  # from the cart to the payment, and from there to the order
    year = (0.95, 1, 1, 0.97, 0.98, 0.9, 0.82, 0.7, 0.95, 1.05, 1.42, 1.6)
    week = (1.05, 1, 1, 0.98, 0.9, 0.95, 1.12)
    blind = datetime.date(2025, 8, 19), datetime.date(2025, 8, 20)  # the website changed, and for two days nobody counted the carts
    down = datetime.date(2026, 6, 9)  # the website did not work until the evening
    go_on = lambda many, part: sum(chance.next() < part for _ in range(many))
    yield say(["Date", "Channel", "Device", "Sessions", "Carts", "Checkouts started", "Orders", "Gross sales", "Returns", "Net sales"],
              ["Fecha", "Canal", "Dispositivo", "Sesiones", "Carritos", "Pagos empezados", "Pedidos", "Ventas brutas", "Devoluciones", "Ventas netas"])
    returns = {}
    for day in days():
        gifts = day.month > 10
        crowd = year[day.month - 1] * week[day.weekday()] * (1.12 if day.year == 2026 else 1) * (0.1 if day == down else 1)
        things = {13.18: 62, 32.73: 34 if gifts else 14, 10.82: 20}  # what a bag of coffee beans, a gift box and a mug cost before tax, and how many of each one are sold
        for number, (channel, visits, fill, devices) in enumerate(channels):
            for device, part in devices.items():
                came = int(chance.around(visits * part * crowd, 0.3) + chance.next())
                carts = go_on(came, fill * (1.15 if gifts else 1) * (1.15 if device == computer else 0.95))
                paying = go_on(carts, start[device])
                orders = go_on(paying, 0.7 if device == phone and day >= fixed else finish[device])
                sold = 0
                for _ in range(orders):
                    order = sum(chance.one(things) for _ in range(1 + chance.times(0.85)))
                    sold += order
                    if chance.next() < 0.045:
                        back = day + datetime.timedelta(9 + int(12 * chance.next())), number, device
                        returns[back] = returns.get(back, 0) + order
                back = returns.get((day, number, device))
                seen = (None, None) if blind[0] <= day <= blind[1] else (carts, paying)
                yield [day, channel, device, came, *seen, orders, round(float(sold), 2), back and round(back, 2), round(sold - (back or 0), 2) + 0.0]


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


def students(chance, say):
    """One row for each group that had an exam: a course, in the morning, in the evening or online, with how many started it and how many got to each step. Nobody is in it, and no group is small."""
    yield say(["Exam date", "Course", "Mode", "Enrolled", "Active", "Withdrawn", "Took the exam", "Passed", "Average grade", "Classes attended", "Possible classes"],
              ["Fecha del examen", "Curso", "Modalidad", "Matriculados", "Activos", "Bajas", "Presentados", "Aprobados", "Nota media", "Asistencias", "Asistencias posibles"])
    courses = [  # how many want it, how many of the ones who take the exam pass, before and after March 2026, how many classes it has, and how much of that is left online
        (say("Basic barista", "Barista inicial"), 1.25, 0.90, 0.91, 12, 0.94),
        (say("Advanced barista", "Barista avanzado"), 0.95, 0.80, 0.79, 16, 0.90),
        (say("Latte art", "Arte latte"), 1.05, 0.84, 0.85, 10, 0.82),
        (say("Baking", "Panadería"), 1.0, 0.59, 0.92, 14, 0.92),  # since then, half of its classes are with the hands in the dough
        (say("Coffee tasting", "Cata de café"), 0.9, 0.56, 0.54, 8, 0.88),
        (say("Food safety", "Higiene alimentaria"), 1.15, 0.94, 0.95, 6, 1.0),
    ]
    ways = [  # how many people there are in a group, how many leave it, how many of the rest do not take the exam, and how many of the classes they go to
        (say("Morning", "Mañana"), 15, 0.05, 0.03, 0.93),
        (say("Evening", "Tarde"), 17, 0.09, 0.05, 0.88),
        (say("Online", "Por internet"), 22, 0.23, 0.10, 0.71),
    ]
    some = lambda people, part: sum(chance.next() < part for _ in range(people))  # how many of them, one by one
    for first in days():
        if first.day > 1 or first.month == 8:  # an exam each month, and none in August: the school is closed
            continue
        season = {1: 1.15, 2: 1.1, 6: 0.9, 7: 0.75, 9: 1.25, 10: 1.3, 12: 0.85}.get(first.month, 1)
        for order, (course, wanted, before, after, classes, far) in enumerate(courses):
            for number, (way, people, leave, miss, come) in enumerate(ways):
                online = number == 2
                if chance.next() < (0.12 if first.month == 7 else 0.03):  # too few people wanted it, and it did not open
                    continue
                enrolled = max(12, round(chance.around(people * wanted * season * (1.15 if online and first.year == 2026 else 1), 0.18)))
                withdrawn = some(enrolled, leave)
                active = enrolled - withdrawn
                examined = active - some(active, miss)
                passed = some(examined, (before if first < datetime.date(2026, 3, 1) else after) * (far if online else 1))
                possible = active * classes + withdrawn * round(classes * 0.35)
                attended = round(possible * min(0.99, chance.around(come, 0.05)))
                lost = chance.next() < 0.03  # a list that nobody handed in
                exam = first + datetime.timedelta(6 + 3 * order + number)
                yield [exam + datetime.timedelta(exam.weekday() == 6), course, way, enrolled, active, withdrawn, examined, passed,
                       round(3.2 + 4.8 * passed / examined + 0.7 * (chance.next() - 0.5), 2) if chance.next() > 0.02 else None, None if lost else attended, None if lost else possible]


def operations(chance, say):
    """One row for each order, by the day it was promised for: where it was made, when it went out, why it was late, how many units it had and how much time it took. Nobody is in it."""
    yield say(["Promised date", "Order date", "Delivered at", "Station", "Delay reason", "Units", "Units redone", "Hours worked", "Prep minutes", "Planned minutes", "Minutes stopped", "Minutes per unit"],
              ["Fecha prometida", "Fecha de pedido", "Fecha de entrega", "Puesto", "Causa del retraso", "Unidades", "Unidades repetidas", "Horas trabajadas", "Minutos de preparación", "Minutos previstos", "Minutos parados", "Minutos por unidad"])
    stations = [  # its part of the orders, how many are late before and after March 2026, how many units an order has, the minutes of each one, and how many people work there
        (say("Oven", "Horno"), 28, 0.33, 0.10, 58, 0.8, 2),
        (say("Pastry", "Pastelería"), 18, 0.14, 0.09, 17, 2.4, 2),
        (say("Grill", "Plancha"), 21, 0.12, 0.08, 31, 1.5, 2),
        (say("Salads", "Ensaladas"), 19, 0.08, 0.06, 36, 1.1, 1),
        (say("Packing", "Envasado"), 14, 0.06, 0.04, 85, 0.4, 1),
    ]
    missing, full, broken, changed, short, road = 0, 1, 2, 3, 4, 5
    reasons = [say("Missing ingredient", "Sin ingredientes"), say("Oven was full", "El horno no daba abasto"), say("Breakdown", "Avería"), say("Order changed", "Cambió el pedido"), say("Short of hands", "Faltaban manos"), say("Traffic", "Tráfico")]
    second = datetime.date(2026, 3, 2)  # the day of the second oven
    season = {1: 0.88, 2: 0.94, 7: 0.93, 8: 0.76, 11: 1.06, 12: 1.27}
    week = [1.08, 0.96, 0.97, 1.02, 1.17, 1.12, 0.7]
    for day in days():
        for _ in range(round(chance.around(14.8 * season.get(day.month, 1) * week[day.weekday()] * (1.06 if day.year == 2026 else 1), 0.22))):
            number = chance.one({place: one[1] for place, one in enumerate(stations)})
            station, _, before, after, size, ideal, people = stations[number]
            monday, asked = day.weekday() == 0, day - datetime.timedelta(1 + int(6 * chance.next() ** 2) + (7 if chance.next() < 0.06 else 0))
            risk = (before if day < second else (before + 2 * after) / 3 if day < datetime.date(2026, 4, 1) else after) * (1.9 if monday else 0.9) * {8: 1.15, 12: 1.4}.get(day.month, 1)
            late = chance.next() < risk
            why = chance.one({missing: 9 if monday else 2.2, full: (6.5 if day < second else 0.4) if number == 0 else 0, broken: 1.2, changed: 0.8, short: 3.6 if day.month in (8, 12) else 1.4, road: 0.5}) if late else None
            out = day + datetime.timedelta((1 + (chance.next() < 0.24) + (chance.next() < 0.07) * 2) if late else -(chance.next() < 0.12))
            out = datetime.datetime(max(out, asked).year, max(out, asked).month, max(out, asked).day, 6 + int(8 * chance.next()), int(60 * chance.next()))
            units, each = max(4, round(chance.around(size, 0.55))), round(ideal * chance.one({0.9: 1, 1.0: 2, 1.15: 1}), 2)
            planned = round(units * each * 1.16 + 9)
            stopped = int(28 + 55 * chance.next()) if why == broken else int(12 + 25 * chance.next()) if why in (missing, full) else int(3 + 16 * chance.next()) if chance.next() < 0.22 else 0
            took = round(units * each * chance.around(1.08, 0.12) + 7 + stopped)
            redone = max(1, round(units * 0.14 * chance.next())) if chance.next() < (0.42 if number == 0 and day < second else 0.24) else 0
            told = chance.next() > 0.07  # sometimes nobody writes why
            hours = round(took * people / 60, 2) if chance.next() > 0.02 else None
            stuck = (LAST - day).days < 12 and chance.next() < 0.05
            if stuck or out.date() > LAST:  # on the last day of the file, it has not gone out yet. In English the hour goes with its seconds: without them, the guide takes it for a text
                yield [day, asked, None, station, None, units, None, None, None, planned, None, each]
            else:
                yield [day, asked, say(f"{out:%Y-%m-%d %H:%M}:00", out), station, reasons[why] if late and told else None, units, redone, hours, took, planned, stopped, each]


def support(chance, say):
    """One row for each case: somebody who calls or writes because something went wrong, or only to ask. What had not happened yet when the file was made is empty: the reply, the solution, the rating."""
    phone, mail, chat, form, social = say("Phone", "Teléfono"), say("Email", "Correo"), "Chat", say("Web form", "Formulario web"), say("Social media", "Redes sociales")
    late, wrong, money, food = say("Late delivery", "Retraso en la entrega"), say("Wrong order", "Pedido equivocado"), say("Charges and invoices", "Cobros y facturas"), say("Food in bad condition", "Producto en mal estado")
    place, app, party, ask = say("Service at the café", "Trato en el café"), say("App and points", "Aplicación y puntos"), say("Orders and bookings", "Encargos y reservas"), say("Hours and allergens", "Horarios y alérgenos")
    why = {  # for each reason: how many a day, the days that it takes, the ones that are promised, how many are solved with one reply, and how many end well
        late: (0.8, 3.2, 4, 0.42, 0.52), wrong: (1.8, 2.4, 3, 0.55, 0.74), money: (1, 7.5, 10, 0.25, 0.68), food: (0.9, 3.4, 5, 0.48, 0.66),
        place: (0.9, 6, 9, 0.4, 0.6), app: (0.9, 5, 7, 0.45, 0.7), party: (1, 1.2, 2, 0.7, 0.88), ask: (1.9, 0.5, None, 0.9, 0.9)}
    ways = {phone: (26, 0.05, 0.12), mail: (27, 6.5, 0.24), chat: (21, 0.14, 0.4), form: (16, 20, 0.2), social: (10, 3, 0.14)}  # how many come through it, the hours until the first reply, and how many of them say how it went
    week, year = (1.55, 1.1, 1, 0.95, 1.1, 0.8, 0.5), (0.92, 0.94, 0.98, 1, 1, 1.02, 1.05, 0.95, 0.98, 1, 1.04, 1.2)
    another, afternoons = datetime.date(2025, 9, 15), datetime.date(2026, 3, 2)  # since the first day, another company takes the orders home. Since the second one, there is somebody at the mailbox in the afternoons too
    until, hour = datetime.datetime.combine(LAST, datetime.time(21)), datetime.timedelta(hours=1)  # when the file was made
    moment = lambda one: one and say(f"{one:%Y-%m-%d %H:%M}:00", one)  # in English, with its seconds: without them the guide does not know that it is a date

    def at_work(one):
        """That moment or, if there is nobody then, a while after somebody gets to the office: from Monday to Saturday, from 8 to 20."""
        if one.weekday() < 6 and 8 <= one.hour < 20:
            return one
        one = datetime.datetime.combine(one + 4 * hour, datetime.time(8)) + datetime.timedelta(minutes=int(100 * chance.next()))
        return one + 24 * hour if one.weekday() == 6 else one

    yield say(["Created at", "Channel", "Reason", "Status", "First reply", "Due date", "Solved at", "Replies", "Reopens", "Rating"],
              ["Fecha de apertura", "Canal", "Motivo", "Estado", "Primera respuesta", "Fecha límite", "Fecha de resolución", "Respuestas", "Reaperturas", "Valoración"])
    for day in days():
        many = {reason: one[0] for reason, one in why.items()}
        many[late] *= 1 if day < another else 6.6 if day.year == 2025 else 5.4
        many[party] *= 2.6 if day.month == 12 else 1
        some = int(chance.around(sum(many.values()) * week[day.weekday()] * year[day.month - 1], 0.4) + chance.next())
        for minute in sorted(int(60 * (chance.one({8: 5, 11: 8, 14: 5, 17: 7, 20: 3}) + 3 * chance.next())) for _ in range(some)):
            opened, reason, way = datetime.datetime.combine(day, datetime.time()) + datetime.timedelta(minutes=minute), chance.one(many), chance.one({way: one[0] for way, one in ways.items()})
            (_, long, promised, at_once, well), (_, wait, tells) = why[reason], ways[way]
            wait *= 0.6 if day >= afternoons and wait > 1 else 1
            wait *= 50 if way == phone and chance.next() < 0.2 else 1  # nobody could pick up the phone, and they call back
            replied, due = at_work(opened + chance.around(wait, 0.7) * hour), promised and day + datetime.timedelta(promised)
            replies = 1 if chance.next() < at_once else 2 + chance.times(0.8)
            long *= (0.2 + 2.2 * chance.next() ** 2) * (0.85 if day >= afternoons else 1) * (1.5 if day.month > 10 else 1) * (6 if chance.next() < 0.02 else 1)  # before Christmas everything takes longer
            solved, again = replied + chance.next() / 2 * hour if replies == 1 else at_work(replied + long * 24 * hour), 0
            if solved < until and chance.next() < (0.09 if reason in (late, money) else 0.045):  # they write again: it was not solved
                solved, again, replies = at_work(solved + chance.around(60, 0.7) * hour), 1 + (chance.next() < 0.12), replies + 1 + chance.times(0.6)
            canceled, forgotten, waiting = chance.next() < 0.02, chance.next() < 0.006, chance.next() < 0.35
            replied, solved = replied if replied < until else None, solved if solved < until and not canceled and not forgotten else None
            well -= 0.14 * (due is not None and solved is not None and solved.date() > due) + 0.25 * (again > 0)
            rating = None if not solved or solved > until - 24 * hour or chance.next() >= tells else chance.one({5: 6, 4: 4}) if chance.next() < well else chance.one({1: 5, 2: 3, 3: 4})
            status = (say("Canceled", "Cancelado") if canceled else say("New", "Nuevo") if not replied else say("On hold", "En espera") if not solved and waiting else say("Open", "Abierto") if not solved
                      else say("Closed", "Cerrado") if solved < until - 120 * hour else say("Solved", "Resuelto"))  # what is solved closes by itself after five days
            yield [moment(opened), way, reason if chance.next() > 0.012 else None, status, moment(replied) if way != phone or chance.next() > 0.03 else None, due, moment(solved), replies if replied else 0, again, rating]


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
    "shop": (shop, "tickets", ("shop_sales", "ventas_tienda")),
    "online": (online, "visits", ("online_store", "tienda_online")),
    "marketing": (marketing, "adverts", ("ad_campaigns", "campanas_de_anuncios")),
    "finance": (finance, "money", ("finance", "finanzas")),
    "people": (people, "team", ("people", "personas")),
    "safety": (safety, "accidents", ("safety", "seguridad")),
    "students": (students, "exams", ("course_results", "resultados_cursos")),
    "operations": (operations, "orders", ("kitchen_orders", "pedidos_cocina")),
    "support": (support, "cases", ("support_cases", "casos_clientes")),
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
