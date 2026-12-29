"""A second model beside the one of always, for what a table that is already added up cannot answer: have we sold more than last month? how much this year? what part is of each product?
It is a star: a table with each thing that happens, one for each thing it is looked at by, and one with the days, joined by their keys. The model of always, its report and its roles are not touched.

  star.py look FOLDER      which tables it would have, what the model of now answers and what it does not, and what prevents it, if something does (changes nothing)
  star.py draft FOLDER [--compare previous change year average share rank] [--by-choice] [--period] [--again]
                           write a proposal in plan.json, in its part "star". --by-choice: whoever looks chooses what a chart goes by. --period: see any total as it was the month before
  star.py plan FOLDER      check that part and show what it will do (changes nothing)
  star.py apply FOLDER [--replace]
                           make its tables, its model and its report, and compare its totals with the ones of the model of always. --replace: also over what somebody changed in Fabric
  star.py check FOLDER     what each new total says, month by month, next to the same sum done here, without that model (changes nothing)
  star.py run FOLDER       make its tables again after a load, when there is no pipeline that does it
"""
import argparse
import datetime
import functools
import hashlib
import itertools
import json
import pathlib
import re
import sys
import tempfile
import time

import build
import changes
import definitions
import govern
import incremental
import pages
import sources
from definitions import quote
from fabric import api, caught, in_time, moment, show, speak, stop, time_left, together, wait_for

COMPARE = ("previous", "change", "year", "average", "share", "rank")  # what each total can be compared with, in the order in which the plan says it
MOST = 24  # the rows of a table that check shows. It compares all of them: a shop can have thousands of customers
PIECES = {"notebook": "star_notebook", "model": "star_model", "report": "star_report"}  # each name of plan["star"], and its item
WORDS = {
    "en": {"calendar": "Calendar", "choice": "See by", "period": "Period", "key": "key", "day": "Date", "year": "Year", "month": "Year and month", "month_name": "Month", "month_number": "Month number",
           "in_gold": {"day": "date", "year": "year", "month": "year_month", "month_name": "month", "month_number": "month_number"}, "table": "calendar", "names": ("7_star", "star_model", "star_report"), "field": "field", "order": "order",
           "months": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
           "compare": {"previous": "{name}, previous month", "change": "{name}, change", "year": "{name}, in the year", "average": "{name}, 7-day average", "share": "{name}, share of the total", "rank": "{name}, position"},
           "about": {"previous": "The month before. If the last month is halfway, it counts only the same days", "change": "How much it went up or down since the month before", "year": "Since January 1", "average": "For each day, on average, in the last 7 days. The days without data do not count",
                     "share": "What part it is of everything that is being seen", "rank": "Its position, from the most to the least"},
           "items": {"now": "Now", "previous": "Previous month", "change": "Change"}},
    "es": {"calendar": "Calendario", "choice": "Ver por", "period": "Periodo", "key": "clave", "day": "Fecha", "year": "Año", "month": "Año y mes", "month_name": "Mes", "month_number": "Número de mes",
           "in_gold": {"day": "fecha", "year": "anio", "month": "anio_mes", "month_name": "mes", "month_number": "mes_numero"}, "table": "calendario", "names": ("7_estrella", "modelo_estrella", "informe_estrella"), "field": "campo", "order": "orden",
           "months": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
           "compare": {"previous": "{name}, mes anterior", "change": "{name}, cambio", "year": "{name}, en el año", "average": "{name}, media de 7 días", "share": "{name}, parte del total", "rank": "{name}, puesto"},
           "about": {"previous": "Lo del mes anterior. Si el último mes va a medias, cuenta solo los mismos días", "change": "Cuánto ha subido o bajado desde el mes anterior", "year": "Desde el 1 de enero", "average": "Al día, de media, en los últimos 7 días. Los días sin datos no cuentan",
                     "share": "Qué parte es de todo lo que se está viendo", "rank": "Su puesto, de más a menos"},
           "items": {"now": "Ahora", "previous": "Mes anterior", "change": "Cambio"}},
}
PLAN = {
    "en": {"title": "THE MODEL IN A STAR: {project}", "first": "A second model, beside the one of always. That one, its report and its roles stay as they are.",
           "fact": "one row for each {row}", "dim": "one row for each {row}", "days": "one row for each day", "by": "by {column}",
           "tables": "| Table | What it has | In Fabric |\n|---|---|---|", "in fact": "One row for each {row}: its day and its totals", "and": ", and also {columns}", "in dim": "One row for each {row}: {columns}", "with": ". With the ones of {tables} inside", "in days": "One row for each day, in whole years: {columns}",
           "totals": "| New total | What it answers |\n|---|---|", "same": "And the same for {names}.",
           "previous": "How much was it the month before? If the last month is halfway, it counts only the same days", "change": "How much has it gone up or down since the month before, in %?", "year": "How much since January 1?",
           "average": "How much each day, on average, in the last 7 days? The days without data do not count", "share": "What part of the total is each {group}?", "rank": "In which position is each {group}, from the most to the least?",
           "pieces": "| New piece | What it does |\n|---|---|", "notebook": "Makes the tables, from {silver}. It runs once now", "model": "Joins the tables, and has the totals: the ones of always, and the new ones", "report": "The report of this model, with several pages",
           "compared": "At the end, its totals are compared with the ones of the model of always. They have to be the same.",
           "roles": "It is born with the same roles as the model of always: {roles}. What they do not see there, they do not see here either. Those roles are born empty: you put the people in them again, in Fabric.",
           "pipeline": "From then on, the pipeline, {name}, makes these tables too, at the end of each load.", "no pipeline": "There is no pipeline yet. Until there is one, these tables are made again with an order after each load: say it here, and I do it.",
           "last year": "Compared with last year, not yet: this guide does not work that out, and it would need the data of both years.", "choice": "In {name}, whoever looks chooses what a chart goes by: {columns}.", "period": "In {name}, any total can be seen as it is now, as it was the month before, or how much it has changed.",
           "people": "**The people.** {model} has the roles {roles}, and whoever is in none of them sees nothing. The ones that you put in the model of always are not here. Put each person in their own or, if you did it before, look that they are still there: in your workspace, the three dots of {model} > **Security**.",
           "to share": "**For others to see it.** Today only whoever has a key to the workspace sees it. The steps are the same as with the report of always, now with {model}. In step 2, the card also has to be able to read these tables: {tables}.",
           "questions": "| Question | Today | With the star |\n|---|---|---|", "yes": "yes", "no": "no", "sum": "How much is {total}, {ways}?", "ways": ("by day", "by month"), "ask last year": "How does it compare with the same month of last year?", "later": "not yet", "join": "and", "or": "or"},
    "es": {"title": "EL MODELO EN ESTRELLA: {project}", "first": "Un segundo modelo, al lado del de siempre. El de siempre, su informe y sus roles se quedan como están.",
           "fact": "una fila por cada {row}", "dim": "una fila por cada {row}", "days": "una fila por cada día", "by": "por {column}",
           "tables": "| Tabla | Qué tiene | En Fabric |\n|---|---|---|", "in fact": "Una fila por cada {row}: su día y sus totales", "and": ", y también {columns}", "in dim": "Una fila por cada {row}: {columns}", "with": ". Con lo de {tables} dentro", "in days": "Una fila por cada día, en años enteros: {columns}",
           "totals": "| Total nuevo | Qué contesta |\n|---|---|", "same": "Y lo mismo para {names}.",
           "previous": "¿Cuánto fue el mes anterior? Si el último mes va a medias, cuenta solo los mismos días", "change": "¿Cuánto ha subido o bajado desde el mes anterior, en %?", "year": "¿Cuánto llevamos desde el 1 de enero?",
           "average": "¿Cuánto sale al día, de media, en los últimos 7 días? Los días sin datos no cuentan", "share": "¿Qué parte del total es de cada {group}?", "rank": "¿En qué puesto va cada {group}, de más a menos?",
           "pieces": "| Pieza nueva | Qué hace |\n|---|---|", "notebook": "Hace las tablas, a partir de {silver}. Se ejecuta una vez ahora", "model": "Une las tablas y tiene los totales: los de siempre y los nuevos", "report": "El informe de este modelo, con varias páginas",
           "compared": "Al acabar, sus totales se comparan con los del modelo de siempre. Tienen que ser iguales.",
           "roles": "Nace con los mismos roles que el modelo de siempre: {roles}. Lo que no ven allí, aquí tampoco lo ven. Esos roles nacen vacíos: a las personas las pones otra vez tú, en Fabric.",
           "pipeline": "Desde entonces, el pipeline, {name}, hace también estas tablas, al final de cada carga.", "no pipeline": "Todavía no hay pipeline. Hasta que lo haya, estas tablas se vuelven a hacer con una orden después de cada carga: dilo aquí, y lo hago yo.",
           "last year": "Contra el año pasado, todavía no: esta guía no hace esa cuenta, y harían falta los datos de los dos años.", "choice": "En {name}, quien mira elige por qué va un gráfico: {columns}.", "period": "En {name}, cualquier total se puede ver como está ahora, como estaba el mes anterior, o cuánto ha cambiado.",
           "people": "**Las personas.** {model} tiene los roles {roles}, y quien no esté en ninguno no ve nada. Las que pusiste en el modelo de siempre aquí no están. Pon a cada una en el suyo o, si ya lo hiciste, mira que siga ahí: en tu área de trabajo, los tres puntos de {model} > **Security**.",
           "to share": "**Para que lo vean otros.** Hoy solo lo ve quien tiene una llave del área de trabajo. Los pasos son los mismos que con el informe de siempre, ahora con {model}. En el paso 2, la tarjeta tiene que poder leer también estas tablas: {tables}.",
           "questions": "| Pregunta | Hoy | Con la estrella |\n|---|---|---|", "yes": "sí", "no": "no", "sum": "¿Cuánto suma {total}, {ways}?", "ways": ("por día", "por mes"), "ask last year": "¿Y contra el mismo mes del año pasado?", "later": "todavía no", "join": "y", "or": "o"},
}


# ---------------------------------------------------------------- the tables

def main_date(plan):
    """The date of gold that the calendar is for: the first one, as in the report of always."""
    columns = sources.all_columns(plan)
    return next((name for name in plan["gold"]["by"] if columns[name]["type"] in ("date", "datetime")), None)


def owners(plan):
    """The table that each column of the joined rows comes from: the first one that has it, as gold takes it."""
    gold = plan["gold"]
    found = dict.fromkeys(plan["tables"][gold["main"]]["columns"], gold["main"])
    for join in gold["joins"]:
        for name in plan["tables"][join["table"]]["columns"]:
            if name != join["lookup_column"]:
                found.setdefault(name, join["table"])
    return found


def roots(plan):
    """For each joined table, the one of its chain that is joined to the main table: with sales, products and categories, the one of categories is products."""
    main, found = plan["gold"]["main"], {}
    for join in plan["gold"]["joins"]:
        start = join.get("from", main)
        found[join["table"]] = join["table"] if start == main else found[start]
    return found


def another(name, taken, between=" "):
    """A name that is not taken yet. For a model, and for a table of Fabric, capitals do not make another name."""
    used, found, number = {one.casefold() for one in taken}, name, 1
    while found.casefold() in used:
        number += 1
        found = f"{name}{between}{number}"
    return found


def in_words(name):
    return name.replace("_", " ").strip().capitalize()


def joined_by(names, word):
    """A list as people say it: a, b and c."""
    names = list(names)
    return f"{', '.join(names[:-1])} {word} {names[-1]}" if len(names) > 1 else "".join(names)


def tables(plan):
    """The tables of the star, from what gold already uses: the facts, which are the rows of the main table with their totals, one table for each one joined to it, with its chain inside, and the days.
    Each one with its name in the model (name), the one in gold (table) and its columns: column, in gold; name, in the model; type; from, the column of the gold of always that it is; hidden."""
    gold, words, columns = plan["gold"], WORDS[plan["language"]], sources.all_columns(plan)
    main, day, owner, root = gold["main"], main_date(plan), owners(plan), roots(plan)
    named = (plan.get("star") or {}).get("tables") or {}
    groups = {name: {"column": name, "name": definitions.label(plan, name), "type": columns[name]["type"].replace("datetime", "date"), "from": name, "hidden": False} for name in gold["by"] if name != day}
    of = {name: root.get(owner.get(name), main) for name in groups}
    keys, dims, models = {*sources.all_columns(plan), *definitions.totals_of(plan)}, [], [in_words(main)]
    for join in gold["joins"]:
        name = join["table"]
        if name not in of.values():  # it brings a price, for example, and nothing to look at the facts by: what it brings is already in them
            continue
        key = another(f"{words['key']}_{name}", keys, "_")
        keys.add(key)
        models.append(another(in_words(name), models))
        dims.append({"name": models[-1], "table": (named.get("dims") or {}).get(name) or f"dim_{name}", "from": name, "key": key, "main_column": join["main_column"], "lookup_column": join["lookup_column"],
                     "inside": [other for other, start in root.items() if start == name and other != name and any(owner.get(one) == other for one in groups)], "columns": [groups[one] for one in groups if of[one] == name]})
    calendar = another(words["calendar"], models)
    places = {"day": "date", "year": "integer", "month": "text", "month_name": "text", "month_number": "integer"}
    facts = [{"column": day, "name": definitions.label(plan, day), "type": "date", "from": day, "hidden": True}] if day else []
    facts += [{"column": dim["key"], "name": dim["key"], "type": "integer", "from": None, "hidden": True} for dim in dims] + [groups[one] for one in groups if of[one] == main]
    facts += [{"column": column, "name": column, "type": "integer" if "count" in measure else "decimal", "from": column, "hidden": True} for column, measure in definitions.totals_of(plan).items()]
    return {"fact": {"name": models[0], "table": named.get("fact") or f"fact_{main}", "from": main, "day": day, "columns": facts}, "dims": dims,
            "calendar": {"name": calendar, "table": named.get("calendar") or another(f"dim_{words['table']}", [dim["table"] for dim in dims], "_"),
                         "columns": [{"column": words["in_gold"][one], "name": words[one], "type": kind, "from": {"day": day, "month": definitions.TEXTS[plan["language"]]["month"]}.get(one), "hidden": one == "month_number", "is": one} for one, kind in places.items()]}}


def places(plan):
    """Where each column of the gold of always is in the star: {column of gold: (table of the model, name of the column, type)}. The day and the month are in the calendar, and not in the facts."""
    shape = tables(plan)
    return {column["from"]: (table["name"], column["name"], column["type"]) for table in (shape["fact"], *shape["dims"], shape["calendar"]) for column in table["columns"] if column["from"]}


def named_in(plan):
    """The names of the tables of the star in gold: the ones that its notebook writes."""
    shape = tables(plan)
    return [table["table"] for table in (*shape["dims"], shape["calendar"], shape["fact"])]


def closed(plan):
    """The columns of gold that some role cannot see. A total that names one of them would be an error for the people of that role."""
    return {definitions.to_hide(plan, name) for role in definitions.rules_in_model(plan).get("roles", []) for name in role["hide"]}


def groups_seen(plan):
    """The groups that the new totals can name, in the order of a drill: the ones of a joined table before the ones that it brings from further away, because they say more, and the ones of the facts at the end."""
    where, shape, out = places(plan), tables(plan), closed(plan)
    owner, joined = owners(plan), [join["table"] for join in plan["gold"]["joins"]]
    far = lambda name: joined.index(owner[name]) if owner.get(name) in joined else len(joined)
    names = [name for name in plan["gold"]["by"] if name != shape["fact"]["day"] and where[name][2] != "date" and name not in out]
    return sorted(names, key=far)


def extra_names(plan):
    """How the table to choose what to see by, and the one of the periods, are called in the model. No other table has the same name."""
    shape, words = tables(plan), WORDS[plan["language"]]
    taken = [table["name"] for table in (shape["fact"], *shape["dims"], shape["calendar"])]
    choice = another(words["choice"], taken)
    return {"choice": choice, "period": another(words["period"], [*taken, choice])}


def fields(plan):
    """The names of the model in a star, for whoever writes a report on it. What the plan does not ask for is None. If the plan has no star yet, the names that it would have."""
    star, shape, words, where = plan.get("star") or propose(plan), tables(plan), WORDS[plan["language"]], places(plan)
    fact, calendar = shape["fact"]["name"], {column["is"]: {"table": shape["calendar"]["name"], "column": column["name"]} for column in shape["calendar"]["columns"]}
    seen, extra = groups_seen(plan), extra_names(plan)
    wanted = [one for one in COMPARE if one in star["compare"] and (seen or one not in ("share", "rank"))]
    return {"fact": fact, "date": calendar["day"], "month": calendar["month"], "year": calendar["year"],
            "groups": [{"table": where[name][0], "column": where[name][1], "from": name} for name in plan["gold"]["by"] if name != shape["fact"]["day"] and where[name][2] != "date"],
            "measures": [{"name": measure["name"], "table": fact, "format": definitions.number_format(plan, measure), **{one: words["compare"][one].format(name=measure["name"]) if one in wanted else None for one in COMPARE}} for measure in plan["gold"]["measures"]],
            **{one: {"table": extra[one], "column": extra[one]} if star.get(one) else None for one in ("choice", "period")}}


# ---------------------------------------------------------------- the notebook

HELPERS = '''
def silver(name):
    """A table of silver, as it is now."""
    return spark.read.format("delta").load(f"{base}/Tables/SILVER/{name}")


def save(table, name):
    """Write a table of the star, whole, and count its rows."""
    table.write.format("delta").mode("overwrite").option("overwriteSchema", True).save(f"{gold}/{name}")
    checks["rows"][name] = spark.read.format("delta").load(f"{gold}/{name}").count()


def key(column, kind):
    """The number that joins two tables. A whole number stays as it is. Any other key becomes a number: for Power BI, a1 and A1 are the same text, and here they are two."""
    column = F.col(column)
    return column.cast("bigint") if kind == "integer" else F.when(column.isNotNull(), F.xxhash64(column.cast("string")))


def look_at_by(name, table, own, facts):
    """Save a table that the facts are looked at by, with one row for each key, and return the facts with the key of theirs.
    The facts whose key is not in it go to one more row, NONE, which is only there if somebody needs it: no fact is lost, and the totals stay the same."""
    table = table.cache()
    count, different = table.count(), table.select(F.countDistinct(own)).first()[0]
    assert count == different, f"{name} would have {count - different} rows with an empty or a repeated key. In silver, each key has to be there only once"
    facts = facts.join(table.select(own, F.lit(True).alias("_found")), own, "left")
    lost = facts.filter("_found is null").count()
    checks["without_match"][name] = lost
    if lost:
        used = {row[0] for row in table.filter(F.col(own).between(-1000, -1)).select(own).collect()}
        none = next(number for number in range(-1, -1002, -1) if number not in used)
        table = table.unionByName(spark.range(1).select(*[F.lit(none if column == own else NONE if kind == "string" else None).cast(kind).alias(column) for column, kind in table.dtypes]))
        facts = facts.withColumn(own, F.when(F.col("_found"), F.col(own)).otherwise(F.lit(none).cast("bigint")))
    save(table, name)
    return facts.drop("_found")
'''
CALENDAR = '''
first, last = facts.agg(F.min("DAY"), F.max("DAY")).first()
assert first, "no row has a date, so there are no days to make the calendar with"
assert first.year >= 1900 and last.year - first.year < 100, f"the dates go from {first} to {last}. One of them is wrong in the source: correct it there, and load again"
days = spark.sql(f"SELECT explode(sequence(DATE'{first.year}-01-01', DATE'{last.year}-12-31')) AS NEW_DAY")
months = MONTHS
save(days.select(
    "NEW_DAY",
    F.year("NEW_DAY").cast("bigint").alias("NEW_YEAR"),
    F.date_format("NEW_DAY", "yyyy-MM").alias("NEW_MONTH"),
    F.array(*[F.lit(name) for name in months])[F.month("NEW_DAY") - 1].alias("NEW_NAME"),
    F.month("NEW_DAY").cast("bigint").alias("NEW_NUMBER"),
), "TABLE")
checks["days"] = [str(first), str(last)]
'''


def as_gold(plan, state):
    """The plan, with the choices of new-data that silver has now, and not the ones that somebody wrote and nobody has applied yet."""
    return plan | {"incremental": state.get("incremental") or {}}


def dimension(plan, dim, sql):
    """The cell that makes one of the tables that the facts are looked at by: its key, its columns and, if it has a chain, the columns of the tables that it leads to."""
    gold, columns, owner = plan["gold"], sources.all_columns(plan), owners(plan)
    chain = [join for join in gold["joins"] if roots(plan)[join["table"]] == dim["from"] and join["table"] != dim["from"]]
    groups = [column["column"] for column in dim["columns"]]
    needed = lambda table: [name for name in plan["tables"][table]["columns"] if name in groups and owner.get(name) == table or any(join.get("from") == table and join["main_column"] == name for join in chain)]
    kind = plan["tables"][dim["from"]]["columns"][dim["lookup_column"]]["type"]
    lines = [f"# {dim['table']}: one row for each one of {dim['from']}" + (f", with what {' and '.join(dim['inside'])} say of it" if dim["inside"] else ""),
             f'table = silver("{dim["from"]}").select(key("{dim["lookup_column"]}", "{kind}").alias("{dim["key"]}"), {", ".join(json.dumps(name) for name in needed(dim["from"]))})']
    for join in chain:
        if join["table"] not in dim["inside"] and not any(other.get("from") == join["table"] for other in chain):
            continue  # it brings nothing that is in this table
        lines.append(f'other = silver("{join["table"]}").select(F.col("{join["lookup_column"]}").alias("{join["main_column"]}"), {", ".join(json.dumps(name) for name in needed(join["table"]) if name != join["main_column"])})')
        lines.append(f'table = table.join(other, "{join["main_column"]}", "left")')
    lines.append(f'table = table.select("{dim["key"]}", ' + ", ".join(f'F.expr("{sql[name]}").alias("{name}")' for name in groups) + ")")
    lines.append(f'facts = facts.withColumn("{dim["key"]}", key("{dim["main_column"]}", "{columns[dim["main_column"]]["type"]}"))')
    lines.append(f'facts = look_at_by("{dim["table"]}", table, "{dim["key"]}", facts)')
    return "\n".join(lines)


def notebook(plan, state):
    """The notebook that makes the tables of the star, whole each time. Its rows are the ones that gold adds up, joined in the same way: that is why its totals have to be the same."""
    shape, words, schema = tables(plan), WORDS[plan["language"]], plan["layers"]
    cells, groups, sums = definitions.gold_parts(as_gold(plan, state))
    sql, place, calendar = dict(groups), definitions.gold_place(plan, state["destination"])[0], shape["calendar"]
    start = "\n\n\n".join([f'{place}\nNONE = {json.dumps(definitions.TEXTS[plan["language"]]["none"], ensure_ascii=False)}  # what a row says when nobody knows it\nchecks["rows"] = {{}}', HELPERS.replace("SILVER", schema["silver"]).strip()])
    new = {column["is"]: column["column"] for column in calendar["columns"]}
    kinds = {column["column"]: column["type"] for column in shape["fact"]["columns"]}
    fact = [f'    F.expr("{sql[name]}").alias("{name}"),' for name in kinds if name in sql] + [f'    "{dim["key"]}",' for dim in shape["dims"]]
    fact += [f'    F.expr("{expression}").cast("{"bigint" if kinds[name] == "integer" else "double"}").alias("{name}"),' for name, expression in sums]
    added = lambda what: ", ".join(what(name, expression) for name, expression in sums)
    made = CALENDAR
    for old, name in {"NEW_DAY": new["day"], "NEW_YEAR": new["year"], "NEW_MONTH": new["month"], "NEW_NAME": new["month_name"], "NEW_NUMBER": new["month_number"], "DAY": shape["fact"]["day"], "MONTHS": json.dumps(words["months"], ensure_ascii=False), '"TABLE"': f'"{calendar["table"]}"'}.items():
        made = made.replace(old, name)
    cells = [start, *cells, 'checks["rows_added_by_the_joins"] = data.count() - rows\nfacts, checks["without_match"] = data.cache(), {}', *[dimension(plan, dim, sql) for dim in shape["dims"]],
             "\n".join([f"# {shape['fact']['table']}: one row for each one of {shape['fact']['from']}, with its keys and with its totals already worked out", "facts = facts.select(", *fact, ").cache()"]), made,
             f'''
save(facts, "{shape["fact"]["table"]}")  # the last one: what it points to is already there
saved = spark.read.format("delta").load(f"{{gold}}/{shape["fact"]["table"]}")
checks["without_date"] = saved.filter("`{shape["fact"]["day"]}` is null").count()
checks["totals_in_silver"] = data.agg({added(lambda name, expression: f'F.sum(F.expr("{expression}")).alias("{name}")')}).first().asDict()
checks["totals"] = saved.agg({added(lambda name, expression: f'F.sum("{name}").alias("{name}")')}).first().asDict()
''']
    title, text = ABOUT[plan["language"]]
    return definitions.notebook_file([definitions.START.replace("%s", "star"), *cells, definitions.END % "star"], f"# MARKDOWN ********************\n\n# # {title}\n# \n# {text}\n",
                                     f'# PARAMETERS CELL ********************\n\nlakehouse = "{plan["names"]["lakehouse"]}"\n\n{definitions.META}')


ABOUT = {"en": ("Star: a table for each thing", "Makes the table with each row of what happened, the ones that it is looked at by, and the one with the days. The model in a star joins them."),
         "es": ("Estrella: una tabla para cada cosa", "Hace la tabla con cada fila de lo que pasó, las tablas por las que se mira y la de los días. El modelo en estrella las une.")}


# ---------------------------------------------------------------- the model

def dax(table, column):
    """A column of the model, written for DAX: 'Productos'[Categoría]."""
    return f"{quote(table)}[{column.replace(']', ']]')}]"


def in_time_dax(plan):
    """The pieces of DAX that the totals over time have in common: the day of the calendar, its month, the last day with data, and the days until it.
    What has no date comes with an empty day, and for DAX an empty one goes before any other: it is left out, or it would be asked for the month before nothing."""
    shape = tables(plan)
    calendar = {column["is"]: dax(shape["calendar"]["name"], column["name"]) for column in shape["calendar"]["columns"]}
    day, month = calendar["day"], calendar["month"]
    fact = dax(shape["fact"]["name"], next(column["name"] for column in shape["fact"]["columns"] if column["from"] == shape["fact"]["day"]))
    last = f"VAR __last = CALCULATE(MAX({fact}), REMOVEFILTERS())"  # the calendar goes to the end of the year, and the data does not
    known = f"VAR __known = FILTER(VALUES({day}), NOT ISBLANK({day}) && {day} <= __last)"
    return day, month, last, known


def compared(plan, one, name, names):
    """The lines of DAX of a new total. one: which one it is. name: the total that it compares. names: how the new ones of this total are called."""
    day, month, last, known = in_time_dax(plan)
    if one == "previous":
        return [last, known, "RETURN", f"\tIF(HASONEVALUE({month}), CALCULATE([{name}], DATEADD(__known, -1, MONTH)))"]
    if one == "change":
        return [f"VAR __now = [{name}]", f"VAR __before = [{names['previous']}]", "RETURN", "\tIF(NOT ISBLANK(__now) && NOT ISBLANK(__before), DIVIDE(__now - __before, __before))"]
    if one == "year":
        return [last, f"VAR __first = MIN({day})", "RETURN", f"\tIF(NOT ISBLANK(__first) && __first <= __last, TOTALYTD([{name}], {day}))"]
    if one == "average":
        return [last, f"VAR __until = MAX({day})", f"VAR __shown = MIN(__until, __last)", "RETURN", f"\tIF(NOT ISBLANK(__until) && NOT ISBLANK([{name}]), CALCULATE(AVERAGEX(VALUES({day}), [{name}]), DATESINPERIOD({day}, __shown, -7, DAY)))"]
    if one == "share":
        return [f"DIVIDE([{name}], CALCULATE([{name}], ALLSELECTED()))"]  # of what the chart shows, whatever it goes by. It names no column, so a role that does not see one of them has no error here
    where = places(plan)
    cases = [f"\tISINSCOPE({group}), RANKX(FILTER(ALLSELECTED({group}), NOT ISBLANK([{name}])), [{name}], , DESC, DENSE)" for group in (dax(*where[other][:2]) for other in groups_seen(plan))]
    return ["IF(", f"\tNOT ISBLANK([{name}]),", "\tSWITCH(", "\t\tTRUE(),", *[f"\t{line}{',' * (line is not cases[-1])}" for line in cases], "\t)", ")"]


def totals_in(plan):
    """Every total of the model, in its order: {"name", "dax", "format", "about", "folder"}. The new ones go in a folder for each total, or nobody would find anything."""
    words, texts, found = WORDS[plan["language"]], definitions.rules_in_model(plan).get("describe", {}).get("measures", {}), []
    fact = tables(plan)["fact"]["name"]
    for measure, names in zip(plan["gold"]["measures"], fields(plan)["measures"]):
        found.append({"name": measure["name"], "dax": [f"SUM({dax(fact, definitions.measure_column(plan, measure))})"], "format": names["format"], "about": texts.get(measure["name"], ""), "folder": ""})
        formats = {"previous": names["format"], "change": "+0.0%;-0.0%;0.0%", "year": names["format"], "average": "#,0.0" if names["format"] == "#,0" else names["format"], "share": "0.0%", "rank": "#,0"}
        found += [{"name": names[one], "dax": compared(plan, one, measure["name"], names), "format": formats[one], "about": words["about"][one], "folder": measure["name"].replace("\\", "/")} for one in COMPARE if names[one]]
    return found


def about(text, tab=""):
    """What something is, for whoever uses the model. It goes just above it."""
    return [f"{tab}/// {line}".rstrip() for line in (text or "").strip().splitlines()]


def column_lines(column, text="", is_key=False, sort=None):
    kind = column["type"]
    return [*about(text, "\t"), f"\tcolumn {quote(column['name'])}", f"\t\tdataType: {definitions.TYPES[kind]}", *(["\t\tisHidden"] if column["hidden"] else []), *(["\t\tisKey"] if is_key else []),
            *(["\t\tformatString: Short Date"] if kind == "date" else ["\t\tformatString: 0"] if kind == "integer" else []), "\t\tsummarizeBy: none", f"\t\tsourceLineageTag: {column['column']}", f"\t\tsourceColumn: {column['column']}",
            *([f"\t\tsortByColumn: {quote(sort)}"] if sort else []), ""]


def table_file(plan, table, text="", totals=(), key=None):
    """A table of the model, which reads the one of gold where it is. key: the column that says which row it is."""
    texts, words = definitions.rules_in_model(plan).get("describe", {}).get("columns", {}), WORDS[plan["language"]]
    is_calendar = any(column.get("is") for column in table["columns"])
    lines = [*about(text), f"table {quote(table['name'])}", f"\tsourceLineageTag: [{plan['layers']['gold']}].[{table['table']}]", *(["\tdataCategory: Time"] if is_calendar else []), ""]
    for total in totals:
        body = [f" {total['dax'][0]}"] if len(total["dax"]) == 1 else ["", *(f"\t\t\t{line}" for line in total["dax"])]
        lines += [*about(total["about"], "\t"), f"\tmeasure {quote(total['name'])} =" + "\n".join(body), f"\t\tformatString: {total['format']}", *([f"\t\tdisplayFolder: {total['folder']}"] if total["folder"] else []), ""]
    for column in table["columns"]:
        lines += column_lines(column, texts.get(column["from"], ""), column["column"] == key, words["month_number"] if column.get("is") == "month_name" else None)
    lines += [f"\tpartition {quote(table['name'])} = entity", "\t\tmode: directLake", "\t\tsource", f"\t\t\tentityName: {table['table']}", f"\t\t\tschemaName: {plan['layers']['gold']}", "\t\t\texpressionSource: OneLake", ""]
    return "\n".join(lines)


def choice_file(plan, name):
    """The table that lets whoever looks choose what a chart goes by. Power BI calls it a field parameter: what makes it one is the hidden column with the name of each field."""
    where, words = places(plan), WORDS[plan["language"]]
    calendar = {column["is"]: column["name"] for column in tables(plan)["calendar"]["columns"]}
    options = [where[one][:2] for one in groups_seen(plan)] + [(tables(plan)["calendar"]["name"], calendar["month"])]
    field, order = f"{name} ({words['field']})", f"{name} ({words['order']})"
    rows = [f'\t\t\t\t    ("{column.replace(chr(34), chr(34) * 2)}", NAMEOF({dax(table, column)}), {place}){"," * (place < len(options) - 1)}' for place, (table, column) in enumerate(options)]
    return "\n".join([f"table {quote(name)}", "", f"\tcolumn {quote(name)}", "\t\tdataType: string", "\t\tsummarizeBy: none", "\t\tsourceColumn: [Value1]", f"\t\tsortByColumn: {quote(order)}", "", "\t\trelatedColumnDetails", f"\t\t\tgroupByColumn: {quote(field)}", "",
                      f"\tcolumn {quote(field)}", "\t\tdataType: string", "\t\tisHidden", "\t\tsummarizeBy: none", "\t\tsourceColumn: [Value2]", f"\t\tsortByColumn: {quote(order)}", "", "\t\textendedProperty ParameterMetadata =", "\t\t\t\t{", '\t\t\t\t  "version": 3,', '\t\t\t\t  "kind": 2', "\t\t\t\t}", "",
                      f"\tcolumn {quote(order)}", "\t\tdataType: int64", "\t\tisHidden", "\t\tformatString: 0", "\t\tsummarizeBy: none", "\t\tsourceColumn: [Value3]", "",
                      f"\tpartition {quote(name)} = calculated", "\t\tmode: import", "\t\tsource =", "\t\t\t\t{", *rows, "\t\t\t\t}", ""])


def period_file(plan, name):
    """The table that turns any total into the one of the month before, or into its change. Power BI calls it a calculation group."""
    words, (_, month, last, known) = WORDS[plan["language"]], in_time_dax(plan)
    before = f"IF(HASONEVALUE({month}), CALCULATE(SELECTEDMEASURE(), DATEADD(__known, -1, MONTH)))"
    order = f"{name} ({words['order']})"
    item = lambda one, lines: [f"\t\tcalculationItem {quote(words['items'][one])} =", *(f"\t\t\t\t{line}" for line in lines), ""]
    return "\n".join([f"table {quote(name)}", "", "\tcalculationGroup", "\t\tprecedence: 10", "", f"\t\tcalculationItem {quote(words['items']['now'])} = SELECTEDMEASURE()", "", *item("previous", [last, known, "RETURN", f"\t{before}"]),
                      *item("change", [last, known, "VAR __now = SELECTEDMEASURE()", f"VAR __before = {before}", "RETURN", "\tIF(ISNUMERIC(__now) && NOT ISBLANK(__before), DIVIDE(__now - __before, __before))"]), '\t\t\tformatStringDefinition = "0.0%"', "",
                      f"\tcolumn {quote(name)}", "\t\tdataType: string", "\t\tsummarizeBy: none", "\t\tsourceColumn: Name", f"\t\tsortByColumn: {quote(order)}", "",
                      f"\tcolumn {quote(order)}", "\t\tdataType: int64", "\t\tisHidden", "\t\tformatString: 0", "\t\tsummarizeBy: none", "\t\tsourceColumn: Ordinal", "", f"\tpartition {quote(name)} = calculationGroup", ""])


def role_file(plan, role):
    """A role of the model of always, in the star: the same rows and the same things hidden, each one in the table where it is now. A name is not a number, but it says something too: the other tables
    that the facts are looked at by show only what these people have facts of, as a single table did. What cannot be put anywhere stops everything: nobody can see more here than there."""
    where, shape, filters, hidden = places(plan), tables(plan), {}, {}
    if role["column"]:
        table, column, kind = where[role["column"]]
        written = [definitions.dax_value(kind, value) for value in role["values"]]
        condition = f"{dax(table, column)} = {written[0]}" if len(written) == 1 else f"{dax(table, column)} IN {{{', '.join(written)}}}"
        filters = {dim["name"]: f"NOT ISEMPTY(CALCULATETABLE({quote(shape['fact']['name'])}, {condition}))" for dim in shape["dims"]} | {table: condition}
    for name in role["hide"]:
        table, column, _ = where[definitions.to_hide(plan, name)]
        hidden.setdefault(table, {})[column] = True
    lines = [f"role {quote(role['name'])}", "\tmodelPermission: read", ""]
    for table in dict.fromkeys([*filters, *hidden]):
        lines += [f"\ttablePermission {quote(table)}" + (f" = {filters[table]}" if table in filters else ""), ""]
        for column in hidden.get(table, {}):
            lines += [f"\t\tcolumnPermission {quote(column)}", "\t\t\tmetadataPermission: none", ""]
    return "\n".join(lines)


def role_files(plan):
    """The files of the roles, {name of the file: content}. Two roles in another alphabet can have the same safe name."""
    found = {}
    for role in definitions.rules_in_model(plan).get("roles", []):
        name = another(sources.safe_name(role["name"]), found, "__")
        found[name] = role_file(plan, role)
    return found


def model(plan, state, folder):
    """The model in a star: it reads its tables where they are, in gold, without another copy. With the same roles as the model of always, or with none if that one has none."""
    if problems := strange_rules(plan):
        stop("the model in a star was not made, because it would let people see more than the one of always. " + " ".join(problems))
    shape, words, rules, extra = tables(plan), WORDS[plan["language"]], definitions.rules_in_model(plan), fields(plan)
    fact, calendar, culture = shape["fact"], shape["calendar"], definitions.TEXTS[plan["language"]]["culture"]
    files = {fact["name"]: table_file(plan, fact, rules.get("describe", {}).get("table", ""), totals_in(plan)), **{dim["name"]: table_file(plan, dim | {"columns": [{"column": dim["key"], "name": dim["key"], "type": "integer", "from": None, "hidden": True}, *dim["columns"]]}, key=dim["key"]) for dim in shape["dims"]},
             calendar["name"]: table_file(plan, calendar, key=words["in_gold"]["day"])}
    if extra["choice"]:
        files[extra["choice"]["table"]] = choice_file(plan, extra["choice"]["table"])
    if extra["period"]:
        files[extra["period"]["table"]] = period_file(plan, extra["period"]["table"])
    definitions.write(folder / "definition.pbism", {"version": "4.2", "settings": {}})
    definitions.write(folder / "definition/database.tmdl", "database\n\tcompatibilityLevel: 1604\n")
    own = f"\tsourceQueryCulture: {culture}\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n"  # as in the model of always: without them, the page of the model says that there are changes to apply
    definitions.write(folder / "definition/model.tmdl", f"model Model\n\tculture: {culture}\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n" + "\tdiscourageImplicitMeasures\n" * bool(extra["period"]) + own + "\n"  # a table of periods asks for that line
                      + "".join(f"ref table {quote(name)}\n" for name in files) + "".join(f"ref role {quote(role['name'])}\n" for role in rules.get("roles", [])))
    definitions.write(folder / "definition/expressions.tmdl", f'expression OneLake =\n\t\tlet\n\t\t    Source = AzureStorage.DataLake("https://onelake.dfs.fabric.microsoft.com/{state["workspace_id"]}/{state["destination"]["id"]}", [HierarchicalNavigation=true])\n\t\tin\n\t\t    Source\n')
    day = next(column["name"] for column in fact["columns"] if column["from"] == fact["day"])
    joins = [(fact["table"] + "_" + dim["table"], dim["key"], dim["name"], dim["key"]) for dim in shape["dims"]] + [(fact["table"] + "_" + calendar["table"], day, calendar["name"], words["day"])]
    definitions.write(folder / "definition/relationships.tmdl", "\n".join(f"relationship {name}\n\tfromColumn: {quote(fact['name'])}.{quote(own_column)}\n\ttoColumn: {quote(table)}.{quote(column)}\n" for name, own_column, table, column in joins))
    for name, content in files.items():
        definitions.write(folder / f"definition/tables/{name}.tmdl", content)
    for name, content in role_files(plan).items():
        definitions.write(folder / f"definition/roles/{name}.tmdl", content)


# ---------------------------------------------------------------- the plan

def propose(plan, compare=None, choice=False, period=False):
    """A choice for everything, so that the person corrects instead of starting from nothing. compare: what they asked for; without it, everything that the plan allows."""
    words, prefix = WORDS[plan["language"]], sources.safe_name(plan["project"])
    shape = tables({**plan, "star": None})
    wanted = {*(compare or (COMPARE if groups_seen(plan) else COMPARE[:4]))}
    if "change" in wanted:  # it is worked out from the month before
        wanted.add("previous")
    return {**{field: f"{prefix}_{name}" for field, name in zip(PIECES, words["names"])}, "tables": {"fact": shape["fact"]["table"], "dims": {dim["from"]: dim["table"] for dim in shape["dims"]}, "calendar": shape["calendar"]["table"]},
            "compare": [one for one in COMPARE if one in wanted], "choice": choice, "period": period}


def strange_rules(plan):
    """What the roles of the model of always have that the star cannot have too. It would be born without it, and people would see there what they cannot see here."""
    rules, day, found = plan.get("rules") or {}, main_date(plan), []
    if isinstance(rules, dict) and rules.get("by_person"):
        return ["Each person sees only their part, by a list of people, and this guide does not know how to take that list to the star yet. Without it, everybody would see everything there. The model of always and its report work the same: the star can wait."]
    if not isinstance(rules, dict) or (other := set(rules) - {"roles", "describe", "export", "by_person"}):  # export says if the data can be taken out of a report: that is not of the model
        return [f"The rules of the plan have something that this guide does not know how to take to the star yet: {', '.join(sorted(other)) if isinstance(rules, dict) else 'they are not as the guide writes them'}."]
    where, month = places(plan), definitions.TEXTS[plan["language"]]["month"]
    for role in rules.get("roles") or []:
        if other := set(role) - {"name", "column", "values", "hide"}:
            found.append(f"The role {role['name']} has something that this guide does not know how to take to the star yet: {', '.join(sorted(other))}.")
        for name in role.get("hide") or []:
            column = definitions.to_hide(plan, name)
            if column in (day, month):
                found.append(f"The role {role['name']} does not see {definitions.label(plan, column)}, and the star compares days and months: without them, those people would see errors. Leave that role out of the days with another report, or do without the star.")
            elif column not in where:
                found.append(f"The role {role['name']} hides {name}, and it is not in the star.")
        if role.get("column") and role["column"] not in where:
            found.append(f"The role {role['name']} looks at {role['column']}, and it is not in the star.")
    return found


def obstacles(project):
    """What does not let this project have a star, or not yet, in plain words and with what to do. Nothing if it can have one. The plan has to be right already."""
    plan, state, gold = project.plan, project.state, project.plan["gold"]
    if plan["destination"]["type"] != "Lakehouse":
        kind = {"Warehouse": "a warehouse", "SQLDatabase": "a SQL database"}[plan["destination"]["type"]]
        return [f"gold is in {kind}, {state['destination']['name']}, and this guide makes the star only in a lakehouse. What they have works, and stays as it is. To have the star too, the way is another project, with the same data and its result in the lakehouse."]
    if not main_date(plan):
        return ["gold has no date, and what the star adds is to compare days and months. If the data have a date, add its column to gold.by in plan.json, and do gold, model and report again. If they have none, the model of always is the right one for them."]
    owner, choices, used = owners(plan), (state.get("incremental") or {}).get("tables", {}), [gold["main"], *(join["table"] for join in gold["joins"])]
    if kept := [name for name in used if choices.get(name, {}).get("silver") == "history"]:
        return [f"silver keeps the history of {', '.join(kept)}: several versions of the same row, each one with its dates. A star needs each one only once, and this guide does not know yet how to choose its version. The model of always already takes the right one, so it stays."]
    if lost := [name for name in gold["by"] if name not in owner]:
        return [f"gold.by has {', '.join(lost)}, which is the key of a joined table. Use the column of {gold['main']} that points to it."]
    if strange := strange_rules(plan):
        return strange
    if left := build.unfinished(state):
        return [f"the new-data guide (/fabric-starter:new-data) goes first: {left}."]
    if waiting := project.rules_wait():
        return [f"the data-rules guide (/fabric-starter:data-rules) goes first: {waiting}."]
    done, old = state["done"], project.out_of_date()
    if any(step not in done or step in old for step in ("bronze", "silver", "gold", "model")):
        step, why = project.following()
        return [f"the step '{step}' of the new-project guide (/fabric-starter:new-project) goes first" + (f", {why}." if why else ".")]
    return []


def validate(project):
    """What has to be corrected before showing the plan: what the project lacks, and what somebody wrote wrong in its part star."""
    plan, star = project.plan, project.plan.get("star")
    if problems := build.validate(plan) or obstacles(project):
        return problems
    if not isinstance(star, dict):
        return ["plan.json has no part star. Run draft first."]
    problems, now = [], propose(plan)

    def need(condition, problem):
        if not condition:
            problems.append(problem)
        return condition

    if not need(set(star) == set(now) and isinstance(star["tables"], dict) and set(star["tables"]) == set(now["tables"]) and isinstance(star["tables"]["dims"], dict) and isinstance(star["compare"], list), f"star needs exactly these parts: {', '.join(now)}; and star.tables: {', '.join(now['tables'])}. The easiest is draft --again."):
        return problems
    need(set(star["tables"]["dims"]) == set(now["tables"]["dims"]), f"star.tables.dims has {', '.join(star['tables']['dims']) or 'nothing'}, and with what gold has now it has to be {', '.join(now['tables']['dims']) or 'empty'}. Run draft --again: the names of what is made already stay.")
    state, live = project.state, project.state.get("live") or {}
    others = {str(name).lower() for name in [*plan["names"].values(), *(live.get(field) for field in ("notebook", "stream", "house", "queries")), (state.get("care") or {}).get("notebook")] if name}
    for field, kind in PIECES.items():
        name = star[field]
        need(isinstance(name, str) and re.fullmatch(r"\w[\w -]{0,99}", name) and name.lower() not in others and [star[one] for one in PIECES].count(name) == 1, f"star.{field} needs a name that the project does not have yet, with letters, numbers, spaces and _.")
        if kind in state["items"]:
            need(state["star"][field] == name, f"star.{field} cannot change once it is in Fabric. It is called {state['star'][field]}.")
    names = [star["tables"]["fact"], *star["tables"]["dims"].values(), star["tables"]["calendar"]]
    if need(all(isinstance(name, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,99}", name) for name in names), "The names in star.tables can have letters without accents, numbers and _."):
        need(len({name.lower() for name in [*names, plan["gold"]["table"], str(live.get("gold"))]}) == len(names) + 2, "Two of the tables of gold would have the same name. Change it in star.tables.")
    need(star["compare"] and set(star["compare"]) <= set(COMPARE), f"star.compare has to have at least one of: {', '.join(COMPARE)}.")
    need("change" not in star["compare"] or "previous" in star["compare"], "In star.compare, change needs previous: it is worked out from it.")
    need(groups_seen(plan) or not {"share", "rank"} & set(star["compare"]), "In star.compare, share and rank need something to share out, and gold has only dates" + (", or what everybody can see" if closed(plan) else "") + ". Take them out.")
    need(all(isinstance(star[one], bool) for one in ("choice", "period")), "star.choice and star.period have to be true or false.")
    if not problems:
        found = [total["name"].casefold() for total in totals_in(plan)]
        inside = [column["name"].casefold() for column in tables(plan)["fact"]["columns"]]
        need(len({*found, *inside}) == len(found) + len(inside), "Two totals of the star, or a total and a column, would have the same name. Give another name to that total in gold.measures, and do gold, model and report again.")
    return problems


def project_of(folder):
    """The project, built at least until its model: the totals of the star are compared with the ones of that model, and the roles are the ones that it has."""
    project = incremental.project_of(folder)
    project.stop_if_production()
    if "model" not in project.state["done"] or "model" not in project.state["items"]:
        stop("this project has no semantic model yet, and the star is a second one beside it. Build it first, with the new-project guide (/fabric-starter:new-project), until its step model. Nothing was changed.")
    return project


def look(folder):
    """What there would be, and what for. It asks Fabric nothing."""
    project = project_of(folder)
    plan = project.plan
    words, gold = PLAN[plan["language"]], plan["gold"]
    print(f"Project {plan['project']}, in the workspace {project.state['workspace']}. Language: {plan['language']}")
    problems = build.validate(plan) or obstacles(project)
    if problems:
        print("\nWHAT PREVENTS THE STAR\n" + "\n".join(f"- {problem}" for problem in problems))
        if old := changed_roles(project):  # there is one already, and what prevents it can be the rule that it does not have
            print(f"\n{old}")
        print("\nNothing was changed. Say it in their words, with what to do.")
        return
    total, seen = gold["measures"][0]["name"], [definitions.label(plan, name) for name in groups_seen(plan)]
    print("\nWHAT ITS MODEL ANSWERS, for the person, word for word\n\n" + words["questions"])
    asked = [(words["sum"].format(total=total, ways=joined_by([*words["ways"], *(words["by"].format(column=name) for name in seen)], words["or"])), words["yes"], words["yes"])]
    asked += [(words[one].format(group=joined_by(seen, words["or"])), words["no"], words["yes"]) for one in COMPARE if seen or one not in ("share", "rank")]
    asked.append((words["ask last year"], words["no"], words["later"]))
    print("\n".join(f"| {cell(question)} | {today} | {then} |" for question, today, then in asked))
    print("\nWHICH TABLES IT WOULD HAVE\n\n" + drawing(plan))
    there = [kind for kind in PIECES.values() if kind in project.state["items"]]
    if there:
        print("\nWHAT THERE IS ALREADY: " + ", ".join(project.name(kind) for kind in there))
    if old := changed_roles(project):
        print(old)
    if another := there and another_gold(project):
        print(f"NOTE: {another}")
    if alone := there and out_of_the_pipeline(project):
        print(alone)
    show(next_step="apply again: the last one was cut before it ended, and it goes on from where it was" if project.state.get("star_left") else "plan, and with their yes apply again" if another else "check, to see each new total next to the same sum done apart. To change something: draft --again" if there
         else "draft, if they want one of the questions that say no today")


def changed_roles(project):
    """What to say if the roles of the model of always are not the ones that the star was made with."""
    state = project.state
    if "star_model" not in state["items"] or state.get("star_rules", {}) == definitions.rules_in_model(state) and not strange_rules(project.plan):
        return ""
    then = f"This guide cannot put it there. Until it can, nobody else should open it: look at who it is shared with, and take them out. In the workspace, More options (...) of that model, Manage permissions: {project.link('star_model')}" if strange_rules(project.plan) else "Do apply again, of the better-model guide (/fabric-starter:better-model): until then, somebody could see there what they do not see here"
    return f"WARNING: who sees what, or what each thing is, has changed in the model of always, and {project.name('star_model')} still has what there was before. {then}"


def another_gold(project):
    """What to say if the totals of gold, what they go by or what they are worked out from are others since the star was made. It goes on with the ones of before, and nobody would know it."""
    if "star_model" not in project.state["items"] or project.state.get("star_of") == build.made_of(project.plan, "gold"):
        return ""
    return f"plan.json has other totals or other columns since {project.name('star_model')} was made, and the star still has the ones of before."


def in_its_pipeline(project):
    """If the pipeline makes the tables of the star, as this computer knows it. Without its file here, nobody knows, and then nothing is said."""
    file = project.files("pipeline") / "pipeline-content.json"
    return not file.exists() or project.state["items"]["star_notebook"] in file.read_text(encoding="utf-8")


def out_of_the_pipeline(project):
    """What to say if there is a pipeline, and the star is not in it any more: the numbers would be right today, and the ones of before after the next load."""
    if "pipeline" not in project.state["done"] or "star_notebook" not in project.state["items"] or project.state.get("star_left") or in_its_pipeline(project):
        return ""
    return (f"NOTE: the last time that this guide wrote or read {project.name('pipeline')}, it did not make the tables of the star: somebody changed it by hand, or an earlier version of it was put back. "
            "apply puts the star at its end again, or says how to do it by hand. If they have already done it there, all is well. If not: run, after each load")


def cell(text):
    return " ".join(str(text).split()).replace("|", "\\|")


def drawing(plan):
    """How the tables are joined, drawn with letters."""
    shape, words, lang, joins = tables(plan), PLAN[plan["language"]], plan["language"], plan["gold"]["joins"]
    row = lambda name: build.row_name(name, joins, lang).replace("_", " ")
    lines = [(dim["name"], words["dim"].format(row=row(dim["from"])), definitions.label(plan, dim["main_column"])) for dim in shape["dims"]]
    lines.append((shape["calendar"]["name"], words["days"], definitions.label(plan, shape["fact"]["day"])))
    wide = max(len(name) for name, _, _ in lines)
    drawn = [f"{shape['fact']['name']}: {words['fact'].format(row=row(shape['fact']['from']))}", "  |"]
    drawn += [f"  +-- {name:{wide}}  {words['by'].format(column=column)}: {what}" for name, what, column in lines]
    return "```\n" + "\n".join(drawn) + "\n```"


def print_plan(project):
    """What apply will do, for the person to read it before their yes."""
    problems = validate(project)
    if problems:
        print("\n" + "\n".join(f"FIX: {problem}" for problem in problems))
        return False
    plan, star = project.plan, project.plan["star"]
    words, texts, shape, schema = PLAN[plan["language"]], WORDS[plan["language"]], tables(plan), plan["layers"]["gold"]
    row = lambda name: build.row_name(name, plan["gold"]["joins"], plan["language"]).replace("_", " ")
    seen = lambda table: ", ".join(column["name"] for column in table["columns"] if not column["hidden"])  # without "and": a column can be called Year and month
    print("\n" + words["title"].format(project=plan["project"]) + "\n\n" + words["first"] + "\n\n" + drawing(plan) + "\n\n" + words["tables"])
    own = seen(shape["fact"])
    print(f"| {shape['fact']['name']} | {words['in fact'].format(row=row(shape['fact']['from']))}{words['and'].format(columns=own) if own else ''} | {schema}.{shape['fact']['table']} |")
    for dim in shape["dims"]:
        print(f"| {dim['name']} | {words['in dim'].format(row=row(dim['from']), columns=seen(dim))}{words['with'].format(tables=joined_by(map(in_words, dim['inside']), words['join'])) if dim['inside'] else ''} | {schema}.{dim['table']} |")
    print(f"| {shape['calendar']['name']} | {words['in days'].format(columns=seen(shape['calendar']))} | {schema}.{shape['calendar']['table']} |")
    names, extra, groups = fields(plan), extra_names(plan), [definitions.label(plan, name) for name in groups_seen(plan)]
    first, *others = names["measures"]
    print("\n" + words["totals"])
    print("\n".join(f"| {cell(first[one])} | {cell(words[one].format(group=joined_by(groups, words['or'])))} |" for one in COMPARE if first[one]))
    if others:
        print("\n" + words["same"].format(names=joined_by([one["name"] for one in others], words["join"])))
    print("\n" + words["pieces"])
    print("\n".join(f"| {star[field]} | {words[field].format(silver=plan['layers']['silver'])} |" for field in PIECES))
    lines = [words["compared"]]
    if star["choice"]:
        lines.append(words["choice"].format(name=extra["choice"], columns=", ".join([*groups, texts["month"]])))
    if star["period"]:
        lines.append(words["period"].format(name=extra["period"]))
    if roles := definitions.rules_in_model(plan).get("roles"):
        lines.append(words["roles"].format(roles=joined_by([role["name"] for role in roles], words["join"])))
    lines += [words["pipeline"].format(name=project.name("pipeline")) if "pipeline" in project.state["items"] else words["no pipeline"], words["last year"]]
    print("\n" + "\n".join(f"- {line}" for line in lines))
    if left := left_behind(project):
        print(f"\nNOTE: {', '.join(left)} was made before, and the star does not use it any more. It stays there until the project is deleted")
    for line in pages.before(plan, project.state):
        print("\n" + line)
    print("\nThe plan is ready. Nothing has been changed yet.\nNext: copy to the person the drawing, the tables and the lines above word for word, and ask if it is right.")
    return True


def left_behind(project):
    """The tables of an earlier star that this one does not write."""
    if "star" not in project.state:
        return []
    schema, before = project.plan["layers"]["gold"], project.state["star"]["tables"]
    return [f"{schema}.{name}" for name in (before["fact"], *before["dims"].values(), before["calendar"]) if name not in named_in(project.plan) and f"{schema}.{name}" in project.state.get("tables", [])]


def draft(folder, compare=None, choice=False, period=False, again=False):
    project = project_of(folder)
    plan, state = project.plan, project.state
    if problems := build.validate(plan) or obstacles(project):
        stop("this project cannot have a model in a star" + " now. " + " ".join(problems) + " Nothing was changed.")
    if plan.get("star") and not again:
        stop("plan.json already has its part star. See it with plan, change there what they want, or write it again with draft --again. Nothing was changed.")
    plan["star"] = propose(plan, compare, choice, period)
    if "star" in state:  # what is made already keeps its name
        plan["star"] |= {field: state["star"][field] for field, kind in PIECES.items() if kind in state["items"]}
        before, tables_now = state["star"]["tables"], plan["star"]["tables"]
        tables_now |= {"fact": before["fact"], "calendar": before["calendar"], "dims": {name: before["dims"].get(name, table) for name, table in tables_now["dims"].items()}}
    definitions.write(project.folder / "plan.json", plan)
    show(plan_written_in=project.folder / "plan.json")
    return print_plan(project)


# ---------------------------------------------------------------- in Fabric

def seal(project):
    """What the numbers of a run depend on: the code of the notebook, and the last load. With others, they are not the ones of now."""
    loads = {kind: found[0]["id"] for kind, found in project.before.items() if found and kind != "star_notebook"}
    return hashlib.sha256(json.dumps([notebook(project.plan, project.state), loads], sort_keys=True).encode("utf-8")).hexdigest()


def going(project):
    """The run of its notebook that an earlier command left without seeing its end, or without using what it made. None if the tables have to be made now.
    While something loads, it stops: silver changes under it, and each table would be of a different moment."""
    kind = "star_notebook"
    if active := incremental.busy(project):
        stop(f"{project.name(active)} is running now in Fabric, and it changes the tables that the star is made from. Nothing was changed. Wait for it to end, some minutes, and do this again. It is here: {project.link(active)}")
    project.before[kind] = runs = project.runs_there(kind)
    mine = project.state.get("star_run")
    one = mine and project.find(mine, runs)
    if active := one and one["status"] in build.WAITING or any(run["status"] in build.WAITING for run in runs[:5]):
        if not one or mine["of"] != seal(project):
            stop(f"{project.name(kind)} is running now in Fabric, " + ("with what there was before the last change" if one else "and this guide did not start it: it can be somebody there") + f". Nothing was changed. Wait for it to end, some minutes, and do this again. It is here: {project.link(kind)}")
        return mine
    return mine if one and one["status"] == "Completed" and mine["of"] == seal(project) and time.time() - mine["started"] < 3600 else None


def make(project, mine):
    """Make its tables with its notebook, and return what it counted. mine: the run that an earlier command left, if there is one: it is not made again."""
    kind, later = "star_notebook", "NEXT: do the same again. It waits for this same run, without starting another one, and goes on from there."
    if mine:
        print(f"Its tables were already being made, since {moment(mine['started'])}. This command goes on from there, without starting again.", flush=True)
    else:
        in_time()
        print(f"Making its tables. {build.ONE_NOTEBOOK}", flush=True)
        project.clear_checks(kind)
        mine = project.launch("star_run", kind, of=seal(project))
    with project.reading(kind):  # how Fabric has kept the notebook: a change that somebody makes there later is seen against it
        one = wait_for(project.item(kind), mine["id"], mine["started"], later)
    if one["status"] != "Completed":
        project.forget("star_run")
        stop(f"{project.name(kind)} did not finish well.\n{project.reason(kind) or (one.get('failureReason') or {}).get('message') or one['status']}\nIt is here: {project.link(kind)}")
    facts = caught(functools.partial(project.numbers, "star"))
    if isinstance(facts, SystemExit):
        if "without leaving its numbers" in str(facts):  # there is nothing to wait for: the next command makes them again. With any other problem, it only reads them again
            project.forget("star_run")
        raise facts
    print_facts(project, facts)
    return facts


def whole(value):
    """A number without decimals, as a whole one: Spark and DAX say 8932.0 on one side and 8932 on the other, and it is the same."""
    return int(value) if isinstance(value, float) and value.is_integer() else value


def print_facts(project, facts):
    """What the notebook counted, and if each total is the same after going through the star."""
    plan, shape = project.plan, tables(project.plan)
    schema = plan["layers"]
    for name, rows in facts["rows"].items():
        print(f"rows in {schema['gold']}.{name}: {rows}")
    print(f"the days with data go from {' to '.join(facts['days'])}")
    for name, missing in facts["without_match"].items():
        if missing:
            dim = next((dim["from"] for dim in shape["dims"] if dim["table"] == name), name)
            print(f"NOTE: {missing} of {shape['fact']['from']} have no match in {dim}. They are not lost: in {schema['gold']}.{name} there is one more row for them, {definitions.TEXTS[plan['language']]['none']}")
    if facts["without_date"]:
        print(f"NOTE: {facts['without_date']} of {shape['fact']['from']} have no date. They count in the totals, and in no day, month or year")
    if facts["rows_added_by_the_joins"]:
        project.forget("star_run")
        stop(f"the joins repeated {facts['rows_added_by_the_joins']} rows, and the totals would be wrong. In {schema['silver']}, each key has to be there only once. The model was not touched. Look at the key of each table in plan.json, and do silver, gold and this again.")
    different = []
    for measure in plan["gold"]["measures"]:
        column = definitions.measure_column(plan, measure)
        before, after = facts["totals_in_silver"][column], facts["totals"][column]
        build.compare(measure["name"], {schema["silver"]: whole(before), "the star": whole(after)})
        different += [] if build.equal(before, after) else [measure["name"]]
    if different:
        project.forget("star_run")
        stop(f"the tables of the star do not add up to what {schema['silver']} has. The model was not touched. Look at the notebook: {project.link('star_notebook')}")


def rows_of(project, kind, query):
    """What a model answers. It is asked with the account of the person, and the roles do not filter whoever can write in the workspace."""
    base = f"groups/{project.state['workspace_id']}/datasets/{project.state['items'][kind]}"
    return api("powerbi", f"{base}/executeQueries", {"queries": [{"query": query}]})["results"][0]["tables"][0]["rows"]


def look_at_its_tables(project, kind):
    """Have a model look again at its tables. Without a first time, it answers that it cannot find them. Nothing changes in it."""
    answer = build.refresh(f"groups/{project.state['workspace_id']}/datasets/{project.state['items'][kind]}", lambda: time_left() <= 0)
    if answer["status"] == "Unknown":
        in_time(what="the model is still looking at its tables")
    if answer["status"] != "Completed":
        stop(f"{project.name(kind)} could not read its tables: {answer.get('serviceExceptionJson', answer['status'])}\nThe tables are made. Do this again: it goes on from here. If it says the same, look at them in {project.state['destination']['name']}. The model is here: {project.link(kind)}")


def compare_models(project):
    """The totals of the star next to the ones of the model of always, asked at the same time. With the same data, they are the same."""
    plan = project.plan
    names, wide = [measure["name"] for measure in plan["gold"]["measures"]], "the model of always"
    query = "EVALUATE ROW(" + ", ".join(f'"m{number}", [{name}]' for number, name in enumerate(names)) + ")"
    print(f"Asking the two models for their totals. It takes less than a minute...", flush=True)
    look_at_its_tables(project, "star_model")

    def ask():
        answers = together(*[functools.partial(rows_of, project, kind, query) for kind in ("star_model", "model")])
        found = [{name: rows[0].get(f"[m{number}]") for number, name in enumerate(names)} for rows in answers]
        return found, [name for name in names if not build.equal(found[0][name], found[1][name])]

    (star, always), different = ask()
    if different:  # the model of always can be still with the table of before the last load
        look_at_its_tables(project, "model")
        (star, always), different = ask()
    for name in names:
        build.compare(name, {"the star": whole(star[name]), wide: whole(always[name])})
    if different:
        stop(f"the two models do not say the same. The usual reason: {plan['layers']['silver']} has data that {plan['layers']['gold']}.{plan['gold']['table']} does not have yet. Do gold again, with its guide or with the pipeline, and then this again. "
             "The report and the pipeline were not touched. Until they say the same, nobody should look at the star.")


def reserve(project):
    """Write down its tables before they exist, so that remove.py finds them. And ask first: a table that this project did not make is never written over."""
    state, schema = project.state, project.plan["layers"]["gold"]
    known = state.setdefault("tables", [])
    new = [name for name in (f"{schema}.{one}" for one in named_in(project.plan)) if name not in known]
    there = together(*[functools.partial(build.is_there, project, name) for name in new])
    if theirs := [name for name, (found, _) in zip(new, there) if found]:
        stop(f"{state['destination']['name']} already has {', '.join(theirs)}, and this project did not make {'them' if len(theirs) > 1 else 'it'}. Nothing was changed. Choose another name in star.tables, in plan.json.")
    known += new
    project.save()


def other_roles(project, now):
    """If somebody changed the roles of the model of always in Fabric, after the guide wrote them: the star is born with the ones of the plan. now: how that model is there, as look_at gives it."""
    if not now or not project.would_lose("model", now):
        return False
    written = lambda files: sorted(re.sub(rb"[\s']", b"", build.without_tags(name, content)).replace(b"metadataPermission:none", b"=none") for name, content in files.items() if name.startswith("definition/roles/"))  # Fabric writes them in its own way: without some quotes, and with a hidden column in one line
    with tempfile.TemporaryDirectory() as temporary:
        definitions.model(project.plan, project.state, pathlib.Path(temporary))
        return written(now[1]) != written(build.files_of(pathlib.Path(temporary)))


def look_first(project):
    """How its pieces are now in Fabric, before anything is written: what somebody changed in them is not lost, and neither are the roles of the model of always."""
    print("Looking at what there is in Fabric now, to not lose any change made there. It takes less than half a minute...", flush=True)
    kinds = list(PIECES.values())
    seen = project.look_at([*kinds, "model"])
    now, mine = seen.pop("model")
    if not mine:
        stop("the model of always is not in Fabric any more, and the totals of the star are compared with its own. Nothing was changed. Do first the step model of the new-project guide (/fabric-starter:new-project).")
    if not project.replace and other_roles(project, now):
        stop(f"somebody changed in Fabric the roles of {project.name('model')}, after this guide wrote them, and the star would be born with the ones of the plan. Nothing was changed. ASK which ones are right. If they are the ones of Fabric, put them first in the plan with the data-rules guide "
             f"(/fabric-starter:data-rules). If they are the ones of the plan: do this again with --replace. The model is here: {project.link('model')}")
    project.ask_first(seen)
    if changed := [str(project.files(kind)) for kind in kinds if project.touched(kind)] if project.replace else incremental.by_hand(project, kinds, seen):
        stop(f"the files of the star were changed by hand, and this has to write them again: {', '.join(changed)}. Nothing was changed in Fabric. Keep a copy of those changes somewhere else and delete that folder, or leave the star as it is.")
    return seen


def apply(folder, replace=False):
    """Everything, in order: its tables, its model, the comparison and its report, and at the end the pipeline. If it is cut, the same order goes on from where it was."""
    project = project_of(folder)
    project.replace = replace
    with incremental.one_at_a_time(project, "apply"):
        plan, state = project.plan, project.state
        if problems := validate(project):
            stop("the plan is not ready.\n" + "\n".join(f"FIX: {problem}" for problem in problems))
        project.begin()
        state["star"] = plan["star"]  # the names of its pieces are read from here
        project.save()
        seen = look_first(project)
        mine = going(project)
        reserve(project)
        state["star_left"] = True
        project.save()
        if not mine:
            print(f"Writing its notebook, {project.name('star_notebook')}. It takes about half a minute...", flush=True)
            project.publish("star_notebook", lambda target: definitions.write(target / "notebook-content.py", notebook(plan, state)), seen["star_notebook"], read=False)
        make(project, mine)
        in_time()
        print(f"Writing its model, {project.name('star_model')}. It takes about half a minute...", flush=True)
        project.publish("star_model", lambda target: model(plan, state, target), seen["star_model"])
        state |= {"star_rules": definitions.rules_in_model(plan), "star_of": build.made_of(plan, "gold")}
        project.save()
        compare_models(project)
        in_time()
        print(f"Writing its report, {project.name('star_report')}. It takes about half a minute...", flush=True)
        project.publish("star_report", functools.partial(report, project), seen["star_report"])
        in_time()
        in_the_pipeline(project)
        for mark in ("star_run", "star_left"):
            state.pop(mark, None)
        project.save()
        print_end(project)


def report(project, target):
    """The files of its report, with several pages. Fabric takes one chart on top of another without a word, so it is looked at before."""
    pages.report(project.plan | {"star": project.state["star"]}, project.state, target)  # the star that is in Fabric, and not the one that somebody is thinking of
    build.check_layout(target)


def dressed(project):
    """Its report again, with the look and the settings that the plan has now. Its tables and its model stay as they are, so this only goes if they are the ones of the plan: if not, an apply is missing, and it writes the report too."""
    if old := changed_roles(project):
        return print(old)
    with tempfile.TemporaryDirectory() as empty:
        model(project.plan | {"star": project.state["star"]}, project.state, pathlib.Path(empty))
        now = build.files_of(pathlib.Path(empty))
    if project.state.get("star_left") or not project.touched("star_model") and now != {name: content for name, content in build.files_of(project.files("star_model")).items() if name != ".platform"}:
        return print(f"NOTE: {project.name('star_report')} was not written again: its model is from before the last change of the plan. With the better-model guide (/fabric-starter:better-model): plan, and apply after their yes. It writes that report too")
    print(f"Writing {project.name('star_report')}. It takes about half a minute...", flush=True)
    project.publish("star_report", functools.partial(report, project))


def in_the_pipeline(project):
    """Write the pipeline again with the notebook of the star at the end, so that its tables have each load. The pipeline that somebody changed by hand stays as it is, and then it is said."""
    state, kind = project.state, "pipeline"
    if kind not in state["done"]:
        return print("There is no pipeline yet. When it is made, it will have the star at the end. Until then, after each load: run")
    print(f"Writing the pipeline again, {project.name(kind)}, with the star at the end. It takes about half a minute...", flush=True)
    write = changes.pipeline if "incremental" in state else definitions.pipeline
    project.publish(kind, lambda target: definitions.write(target / "pipeline-content.json", write(project.plan, state, True)))
    if not in_its_pipeline(project):
        print(f"NOTE: {project.name(kind)} was changed by hand, and it was left as they have it: it does not make the tables of the star. To add them, in Fabric: open it, add a Notebook activity after the last one, with {project.name('star_notebook')}, and save. "
              f"Until then, after each load: run. It is here: {project.link(kind)}")


def print_end(project):
    """What only the person can do, in their language, and where everything is."""
    plan, words = project.plan, PLAN[project.plan["language"]]
    roles, facts = [role["name"] for role in definitions.rules_in_model(plan).get("roles", [])], {"model": project.name("star_model"), "tables": ", ".join(f"{plan['layers']['gold']}.{name}" for name in named_in(plan))}
    print("\nWHO SEES IT, for the person, word for word\n")
    if roles:
        print("- " + words["people"].format(roles=joined_by(roles, words["join"]), **facts))
    print("- " + words["to share"].format(**facts) + "\n")
    show(model=project.link("star_model"), **({"report": project.link("star_report")} if "star_report" in project.state["items"] else {}),
         next_step="say in one sentence what they can ask now, and give them the link. To see each new total next to the same sum done apart: check")


def applied(folder):
    """The project, with its star in Fabric."""
    project = project_of(folder)
    if "star_model" not in project.state["items"] or project.state.get("star_left"):
        stop("the star is not in Fabric yet" + (": the last apply was cut before it ended. Do apply again: it goes on from where it was." if project.state.get("star_left") else ". Do draft, plan and apply first.") + " Nothing was done.")
    if another := another_gold(project):
        stop(f"{another} Nothing was done. " + (f"Before doing plan and apply again: {first[0]}" if (first := obstacles(project)) else "Do plan and, with their yes, apply again."))
    return project


def run(folder):
    """Its tables again, with what silver has now."""
    project = applied(folder)
    with incremental.one_at_a_time(project, "run"):
        make(project, going(project))
        compare_models(project)
        project.forget("star_run")
        if old := changed_roles(project):
            print(old)
        if project.state["star"] != project.plan.get("star"):
            print("NOTE: plan.json has other choices for the star, and they are not in Fabric yet. See them with plan, and put them with apply")
        if alone := out_of_the_pipeline(project):
            print(alone)


# ---------------------------------------------------------------- the same sums, done here

def month_by_month(days, last):
    """What the new totals over time have to say, worked out here: {"2026-09": {"now", "previous", "change", "year", "average"}}. An empty one is None, and not a zero.
    days: {day: total}, only the days with data. last: the last day with data of everything."""
    one_day, found = datetime.timedelta(days=1), {}

    def add(first, until):
        inside = [total for day, total in days.items() if first <= day <= until]
        return sum(inside) if inside else None

    start = datetime.date(min(days, default=last).year, 1, 1)
    while start <= last:
        after = (start + 31 * one_day).replace(day=1)
        end, before = after - one_day, start - one_day  # the last day of this month, and the one of the month before
        same = before if last >= end else before.replace(day=min(last.day, before.day))  # a month that is halfway is compared with the same days of the one before
        now, previous, shown = add(start, end), add(before.replace(day=1), same), min(end, last)
        week = [total for day, total in days.items() if shown - 6 * one_day <= day <= shown]
        found[f"{start:%Y-%m}"] = {"now": now, "previous": previous, "change": (now - previous) / previous if now is not None and previous else None,
                                   "year": add(start.replace(month=1), end), "average": sum(week) / len(week) if now is not None and week else None}
        start = after
    return found


def shared_out(totals):
    """What part each group is of the total, and its position, from the most to the least. Two that are the same have the same position."""
    whole, order = sum(totals.values()), sorted(set(totals.values()), reverse=True)
    return {group: {"now": total, "share": total / whole if whole else None, "rank": order.index(total) + 1} for group, total in totals.items()}


def same(one, other):
    return (one is None) == (other is None) and build.equal(one, other)


def said_as(value, one, language):
    """A number, as the person reads it in a table."""
    if value is None:
        return "—"
    return str(round(value)) if one == "rank" else f"{govern.number(value * 100, language)} %" if one in ("change", "share") else govern.number(value, language)


def check(folder):
    """What each new total says next to the same sum done here, with the totals of the model of always, which knows nothing of the star: by month, and then by each group."""
    project = applied(folder)
    plan, state = project.plan | {"star": project.state["star"]}, project.state  # what is in Fabric, and not what somebody is thinking of
    names, language, gold = fields(plan), plan["language"], quote(plan["gold"]["table"])
    texts, month = WORDS[language], names["month"]
    over_time, by_group = [[one for one in COMPARE if names["measures"][0][one] and (one in ("share", "rank")) == of_groups] for of_groups in (False, True)]
    asked = lambda ones: "".join(f', "m{place}_{one}", [{measure[one] or measure["name"]}]' for place, measure in enumerate(names["measures"]) for one in ("name", *ones))
    simple = ", ".join(f'"m{place}", [{measure["name"]}]' for place, measure in enumerate(names["measures"]))
    print("Asking the two models. It takes less than a minute...", flush=True)
    day, first = definitions.dax_column(plan, main_date(plan)), names["measures"][0]
    period = names["period"] and dax(names["period"]["table"], names["period"]["column"])
    with_period = "".join(f', "p_{one}", CALCULATE([{first["name"]}], {period} = "{texts["items"][one]}")' for one in ("previous", "change")) if period else ""
    groups = names["groups"] if by_group else []
    seen = [group for group in groups if group["from"] in groups_seen(plan)]
    questions = [("model", f'EVALUATE SUMMARIZECOLUMNS({day}, "rows", COUNTROWS({gold}), {simple})'), ("star_model", f"EVALUATE SUMMARIZECOLUMNS({dax(month['table'], month['column'])}{asked(over_time)}{with_period})")]
    for group in seen:
        questions += [("model", f"EVALUATE SUMMARIZECOLUMNS({definitions.dax_column(plan, group['from'])}, {simple})"), ("star_model", f"EVALUATE SUMMARIZECOLUMNS({dax(group['table'], group['column'])}{asked(by_group)})")]
    by_day, by_month, *others = together(*[functools.partial(rows_of, project, kind, query) for kind, query in questions])
    key = lambda row: next((value for name, value in row.items() if not name.startswith("[")), None)  # noqa: E731  what a row is of. An empty one does not come
    dated = {datetime.date.fromisoformat(key(row)[:10]): row for row in by_day if key(row)}
    if not dated:
        stop(f"{project.name('model')} has no day with data, so there is nothing to compare. Look at it here: {project.link('model')}")
    star, wrong = {key(row): row for row in by_month}, 0
    print("\nWHAT EACH NEW TOTAL SAYS, BY MONTH")
    for place, measure in enumerate(names["measures"]):
        here = month_by_month({day: row[f"[m{place}]"] for day, row in dated.items() if row.get(f"[m{place}]") is not None}, max(dated))
        there = {name: {"now": star.get(name, {}).get(f"[m{place}_name]"), **{one: star.get(name, {}).get(f"[m{place}_{one}]") for one in over_time}} for name in here}
        if place == 0:
            print_table(month["column"], measure, over_time, there, language, last=True)
        wrong += sum(not matches(measure["name"] if one == "now" else measure[one], one, here, there, language) for one in ("now", *over_time))
        if place == 0 and period:
            there = {name: {one: star.get(name, {}).get(f"[p_{one}]") for one in ("previous", "change")} for name in here}
            wrong += sum(not matches(f"{measure['name']}, {names['period']['column']} = {texts['items'][one]}", one, here, there, language) for one in ("previous", "change"))
    for group, always, now in zip(seen, others[::2], others[1::2]):
        print(f"\nBY {group['column']}")
        star = {key(row): row for row in now}
        for place, measure in enumerate(names["measures"]):
            here = shared_out({key(row): row[f"[m{place}]"] for row in always if row.get(f"[m{place}]") is not None})
            there = {name: {"now": star.get(name, {}).get(f"[m{place}_name]"), **{one: star.get(name, {}).get(f"[m{place}_{one}]") for one in by_group}} for name in here}
            if place == 0:
                print_table(group["column"], measure, by_group, dict(sorted(there.items(), key=lambda one: -(one[1]["now"] or 0))), language)
            wrong += sum(not matches(measure[one], one, here, there, language) for one in by_group)
    for note in (changed_roles(project), out_of_the_pipeline(project)):
        if note:
            print(f"\n{note}")
    print("\nEverything that the star says is what the sums done apart say." if not wrong else f"\nWARNING: {wrong} of them do not say the same. If something has loaded after the star, do run and then check. If not, do not let anybody use those totals, and look at the model: {project.link('star_model')}")
    return not wrong


def print_table(title, measure, ones, found, language, last=False):
    """The numbers of the star, for the person: one row for each month, or for each group. It begins at the first one that has a number: the calendar has whole years, and the months before the first sale are empty.
    last: of a long one, its last rows, and not the first ones."""
    head = [title, measure["name"], *(measure[one].removeprefix(f"{measure['name']}, ") for one in ones)]
    print(f"| {' | '.join(map(cell, head))} |\n|{'---|' * len(head)}")
    rows = list(itertools.dropwhile(lambda one: all(value is None for value in one[1].values()), found.items()))
    for name, row in rows[-MOST:] if last else rows[:MOST]:
        print(f"| {cell('—' if name is None else name)} | {' | '.join(said_as(row[one], one, language) for one in ('now', *ones))} |")
    if len(rows) > MOST:
        print(f"({len(rows) - MOST} rows more. They are not shown, and they are compared all the same)")


def matches(name, one, here, there, language):
    """Say if a total of the star is what comes out here, in all of its rows. If it is not, in which ones, with the two numbers."""
    different = [row for row in here if not same(here[row][one], there[row][one])]
    print(f"  {name}: worked out apart, it is the same in {len(here) - len(different)} of {len(here)}. Match: {'NO, something is wrong' if different else 'yes'}")
    for row in different[:12]:
        print(f"    {row}: {said_as(there[row][one], one, language)} in the star, {said_as(here[row][one], one, language)} worked out here")
    return not different


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("look", "draft", "plan", "apply", "check", "run"):
        commands.add_parser(name).add_argument("folder")
    commands.choices["draft"].add_argument("--compare", nargs="+", choices=COMPARE)
    commands.choices["draft"].add_argument("--by-choice", action="store_true")
    commands.choices["draft"].add_argument("--period", action="store_true")
    commands.choices["draft"].add_argument("--again", action="store_true")
    commands.choices["apply"].add_argument("--replace", action="store_true")
    args = parser.parse_args()
    if args.command == "look":
        look(args.folder)
    elif args.command == "draft":
        sys.exit(not draft(args.folder, args.compare, args.by_choice, args.period, args.again))
    elif args.command == "plan":
        sys.exit(not print_plan(project_of(args.folder)))
    elif args.command == "apply":
        apply(args.folder, args.replace)
    elif args.command == "check":
        sys.exit(not check(args.folder))
    else:
        run(args.folder)


if __name__ == "__main__":
    speak()
    main()
