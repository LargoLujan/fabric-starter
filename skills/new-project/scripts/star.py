"""A second model beside the usual one, for what a table that is already added up cannot answer: have we sold more than last month? how much this year? what part is of each product?
It is a star: a table with each thing that happens, one for each thing it is looked at by, and one with the days, joined by their keys. The usual model, its report and its roles are not touched.

  star.py look FOLDER      which tables it would have, what the model of now answers and what it does not, and what prevents it, if something does (changes nothing)
  star.py draft FOLDER [--compare previous change year average share rank] [--by-choice] [--period] [--again]
                           write a proposal in plan.json, in its part "star". --by-choice: whoever looks chooses how a chart is split. --period: see any total as it was the month before
  star.py plan FOLDER      check that part and show what it will do (changes nothing)
  star.py apply FOLDER [--replace]
                           make its tables, its model and its report, and compare its totals with the ones of the usual model. --replace: also over what somebody changed in Fabric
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
from fabric import api, caught, in_time, moment, run_once, show, speak, stop, time_left, together, wait_for

COMPARE = ("previous", "change", "year", "average", "share", "rank")  # what each total can be compared with, in the order in which the plan says it
WEEK = 7  # a month whose data begins later than this day has only a part, and the one after it is not compared with it
MOST_OF_A_ROLE = 500  # the rows of a group that are asked as if it were a role: they come in the answer of a notebook
EXACT = 6  # the decimals that say who goes first. With all of them, 10.1 + 20.2 and 30.3 are two numbers, and two that sell the same would have two positions
MOST = 24  # the rows of a table that check shows. It compares all of them: a shop can have thousands of customers
PIECES = {"notebook": "star_notebook", "model": "star_model", "report": "star_report"}  # each name of plan["star"], and its item
WORDS = {
    "en": {"calendar": "Calendar", "choice": "See by", "period": "Period", "key": "key", "day": "Date", "year": "Year", "month": "Year and month", "month_name": "Month", "month_number": "Month number", "data": "With data",
           "in_gold": {"day": "date", "year": "year", "month": "year_month", "month_name": "month", "month_number": "month_number", "data": "with_data"}, "table": "calendar", "names": ("7_star", "star_model", "star_report"), "field": "field", "order": "order",
           "months": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
           "compare": {"previous": "{name}, previous month", "change": "{name}, change", "year": "{name}, in the year", "average": "{name}, 7-day average", "share": "{name}, share of the total", "rank": "{name}, position"},
           "about": {"previous": "The month before. If the last month is halfway, it counts only the same days", "change": "How much it went up or down since the month before", "year": "Since January 1", "average": "For each day, on average, in the last 7 days. The days without data do not count",
                     "share": "What part it is of everything that is being seen", "rank": "Its position, from the most to the least"},
           "items": {"now": "Now", "previous": "Previous month", "change": "Change"}},
    "es": {"calendar": "Calendario", "choice": "Ver por", "period": "Periodo", "key": "clave", "day": "Fecha", "year": "Año", "month": "Año y mes", "month_name": "Mes", "month_number": "Número de mes", "data": "Con datos",
           "in_gold": {"day": "fecha", "year": "anio", "month": "anio_mes", "month_name": "mes", "month_number": "mes_numero", "data": "con_datos"}, "table": "calendario", "names": ("7_estrella", "modelo_estrella", "informe_estrella"), "field": "campo", "order": "orden",
           "months": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
           "compare": {"previous": "{name}, mes anterior", "change": "{name}, cambio", "year": "{name}, en el año", "average": "{name}, media de 7 días", "share": "{name}, parte del total", "rank": "{name}, puesto"},
           "about": {"previous": "Lo del mes anterior. Si el último mes va a medias, cuenta solo los mismos días", "change": "Cuánto ha subido o bajado desde el mes anterior", "year": "Desde el 1 de enero", "average": "Al día, de media, en los últimos 7 días. Los días sin datos no cuentan",
                     "share": "Qué parte es de todo lo que se está viendo", "rank": "Su puesto, de más a menos"},
           "items": {"now": "Ahora", "previous": "Mes anterior", "change": "Cambio"}},
}
PLAN = {
    "en": {"title": "THE MODEL IN A STAR: {project}", "first": "A second model, beside your usual one. Your usual model, its report and its roles stay as they are.",
           "fact": "one row for each {row}", "dim": "one row for each {row}", "dim versions": "one row for each version of each {row}", "days": "one row for each day", "by": "by {column}",
           "tables": "| Table | What it has | In Fabric |\n|---|---|---|", "in fact": "One row for each {row}: its day and its totals", "and": ", and also {columns}", "in dim": "One row for each {row}: {columns}", "in dim versions": "One row for each version of each {row}: {columns}", "with": ". With the ones of {tables} inside", "in days": "One row for each day, in whole years: {columns}",
           "totals": "| New total | What it answers |\n|---|---|", "same": "And the same for {names}.",
           "previous": "How much was it the month before? If the last month is halfway, it counts only the same days", "change": "How much has it gone up or down since the month before, in %?", "year": "How much since January 1?",
           "average": "How much each day, on average, in the last 7 days? The days without data do not count", "share": "What part of the total is each {group}?", "rank": "In which position is each {group}, from the most to the least?",
           "pieces": "| New piece | What it does |\n|---|---|", "notebook": "Makes the tables, from {silver}. It runs once now", "model": "Joins the tables, and has the totals: the usual ones, and the new ones", "report": "The report of this model, with several pages",
           "versions": "{silver} keeps the history of {names}. Each {row} goes with what there was on its day, as in your usual model.",
           "compared": "At the end, its totals are compared with the ones of your usual model. They have to be the same.",
           "roles": "It comes with the same roles as your usual model: {roles}. What they do not see there, they do not see here either. Those roles come empty: you put the people in them again, in Fabric.",
           "pipeline": "From then on, the pipeline, {name}, makes these tables too, at the end of each load.", "no pipeline": "There is no pipeline yet. Until there is one, after each load say here “load the star again”, and I put the new data in these tables.",
           "last year": "Compared with last year, not yet: this guide does not work that out, and it would need the data of both years.", "choice": "In {name}, whoever looks chooses how a chart is split: {columns}.", "period": "In {name}, a total can be seen as it is now, as it was the month before, or how much it has changed. The share of the total, only as it is now.",
           "by hand": "The report comes without this: {names}. It is in the model, and you add it when you edit the report.",
           "people": "**The people.** {model} has the roles {roles}, and whoever is in none of them sees nothing. The ones that you put in your usual model are not here. Put each person in their own or, if you did it before, look that they are still there: in your workspace, the three dots of {model} > **Security**.",
           "to share": "**For others to see it.** Today only whoever has a key to the workspace sees it. The steps are the same as with your usual report, now with {model}. In step 2, the card also has to be able to read these tables: {tables}.",
           "questions": "| Question | Today | With the star |\n|---|---|---|", "yes": "yes", "no": "no", "sum": "How much is {total}, {ways}?", "ways": ("by day", "by month"), "ask last year": "How does it compare with the same month of last year?", "later": "not yet", "join": "and", "or": "or"},
    "es": {"title": "EL MODELO EN ESTRELLA: {project}", "first": "Un segundo modelo, al lado del de siempre. El de siempre, su informe y sus roles se quedan como están.",
           "fact": "una fila por cada {row}", "dim": "una fila por cada {row}", "dim versions": "una fila por cada versión de cada {row}", "days": "una fila por cada día", "by": "por {column}",
           "tables": "| Tabla | Qué tiene | En Fabric |\n|---|---|---|", "in fact": "Una fila por cada {row}: su día y sus totales", "and": ", y también {columns}", "in dim": "Una fila por cada {row}: {columns}", "in dim versions": "Una fila por cada versión de cada {row}: {columns}", "with": ". Con lo de {tables} dentro", "in days": "Una fila por cada día, en años enteros: {columns}",
           "totals": "| Total nuevo | Qué contesta |\n|---|---|", "same": "Y lo mismo para {names}.",
           "previous": "¿Cuánto fue el mes anterior? Si el último mes va a medias, cuenta solo los mismos días", "change": "¿Cuánto ha subido o bajado desde el mes anterior, en %?", "year": "¿Cuánto llevamos desde el 1 de enero?",
           "average": "¿Cuánto sale al día, de media, en los últimos 7 días? Los días sin datos no cuentan", "share": "¿Qué parte del total es de cada {group}?", "rank": "¿En qué puesto va cada {group}, de más a menos?",
           "pieces": "| Pieza nueva | Qué hace |\n|---|---|", "notebook": "Hace las tablas, a partir de {silver}. Se ejecuta una vez ahora", "model": "Une las tablas y tiene los totales: los de siempre y los nuevos", "report": "El informe de este modelo, con varias páginas",
           "versions": "En {silver} está el historial de {names}. Cada {row} va con lo que había ese día, como en tu modelo de siempre.",
           "compared": "Al acabar, sus totales se comparan con los del modelo de siempre. Tienen que ser iguales.",
           "roles": "Nace con los mismos roles que el modelo de siempre: {roles}. Lo que no ven allí, aquí tampoco lo ven. Esos roles nacen vacíos: a las personas las pones otra vez tú, en Fabric.",
           "pipeline": "Desde entonces, el pipeline, {name}, hace también estas tablas, al final de cada carga.", "no pipeline": "Todavía no hay pipeline. Hasta que lo haya, después de cada carga di aquí «actualiza la estrella», y yo meto en estas tablas los datos nuevos.",
           "last year": "Contra el año pasado, todavía no: esta guía no hace esa cuenta, y harían falta los datos de los dos años.", "choice": "En {name}, quien mira elige cómo se divide un gráfico: {columns}.", "period": "En {name}, un total se puede ver como está ahora, como estaba el mes anterior, o cuánto ha cambiado. La parte del total, solo como está ahora.",
           "by hand": "El informe nace sin esto: {names}. Está en el modelo, y se lo añades tú cuando edites el informe.",
           "people": "**Las personas.** {model} tiene los roles {roles}, y quien no esté en ninguno no ve nada. Las que pusiste en el modelo de siempre aquí no están. Pon a cada una en el suyo o, si ya lo hiciste, mira que siga ahí: en tu área de trabajo, los tres puntos de {model} > **Security**.",
           "to share": "**Para que lo vean otros.** Hoy solo lo ve quien tiene una llave del área de trabajo. Los pasos son los mismos que con el informe de siempre, ahora con {model}. En el paso 2, la tarjeta tiene que poder leer también estas tablas: {tables}.",
           "questions": "| Pregunta | Hoy | Con la estrella |\n|---|---|---|", "yes": "sí", "no": "no", "sum": "¿Cuánto suma {total}, {ways}?", "ways": ("por día", "por mes"), "ask last year": "¿Y contra el mismo mes del año pasado?", "later": "todavía no", "join": "y", "or": "o"},
}


# ---------------------------------------------------------------- the tables

def main_date(plan):
    """The date of gold that the calendar is for: the first one, as in the usual report."""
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
    Each one with its name in the model (name), the one in gold (table) and its columns: column, in gold; name, in the model; type; from, the column of the usual gold that it is; hidden."""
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
    places = {"day": "date", "year": "integer", "month": "text", "month_name": "text", "month_number": "integer", "data": "integer"}
    facts = [{"column": day, "name": definitions.label(plan, day), "type": "date", "from": day, "hidden": True}] if day else []
    facts += [{"column": dim["key"], "name": dim["key"], "type": "integer", "from": None, "hidden": True} for dim in dims] + [groups[one] for one in groups if of[one] == main]
    facts += [{"column": column, "name": column, "type": "integer" if "count" in measure else "decimal", "from": column, "hidden": True} for column, measure in definitions.totals_of(plan).items()]
    return {"fact": {"name": models[0], "table": named.get("fact") or f"fact_{main}", "from": main, "day": day, "columns": facts}, "dims": dims,
            "calendar": {"name": calendar, "table": named.get("calendar") or another(f"dim_{words['table']}", [dim["table"] for dim in dims], "_"),
                         "columns": [{"column": words["in_gold"][one], "name": words[one], "type": kind, "from": {"day": day, "month": definitions.TEXTS[plan["language"]]["month"]}.get(one), "hidden": one in ("month_number", "data"), "is": one} for one, kind in places.items()]}}


def places(plan):
    """Where each column of the usual gold is in the star: {column of gold: (table of the model, name of the column, type)}. The day and the month are in the calendar, and not in the facts."""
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
with_data = facts.filter("`DAY` is not null").select(F.col("DAY").alias("NEW_DAY"), F.lit(1).alias("NEW_DATA")).distinct()
days = spark.sql(f"SELECT explode(sequence(DATE'{first.year}-01-01', DATE'{last.year}-12-31')) AS NEW_DAY").join(with_data, "NEW_DAY", "left")
months = MONTHS
save(days.select(
    "NEW_DAY",
    F.year("NEW_DAY").cast("bigint").alias("NEW_YEAR"),
    F.date_format("NEW_DAY", "yyyy-MM").alias("NEW_MONTH"),
    F.array(*[F.lit(name) for name in months])[F.month("NEW_DAY") - 1].alias("NEW_NAME"),
    F.month("NEW_DAY").cast("bigint").alias("NEW_NUMBER"),
    F.coalesce(F.col("NEW_DATA"), F.lit(0)).cast("bigint").alias("NEW_DATA"),
), "TABLE")
checks["days"] = [str(first), str(last)]
'''


def as_gold(plan, state):
    """The plan, with the choices of new-data that silver has now, and not the ones that somebody wrote and nobody has applied yet."""
    return plan | {"incremental": state.get("incremental") or {}}


def with_history(state, dims):
    """The ones of these tables that are made of versions, because silver keeps the history of what they have: {name in silver: the tables with history that it is made with}."""
    kept = [name for name, choice in (state.get("incremental") or {}).get("tables", {}).items() if choice.get("silver") == "history"]
    return {dim["from"]: found for dim in dims if (found := [name for name in (dim["from"], *dim["inside"]) if name in kept])}


def dimension(plan, dim, sql, kept=()):
    """The cell that makes one of the tables that the facts are looked at by: its key, its columns and, if it has a chain, the columns of the tables that it leads to.
    kept: the tables whose history silver keeps. Then it has a row for each version, and each fact goes with the one that was valid on its day. Gold has already looked for it, so it is taken from there: the two cannot say different things."""
    gold, columns, owner = plan["gold"], sources.all_columns(plan), owners(plan)
    chain = [join for join in gold["joins"] if roots(plan)[join["table"]] == dim["from"] and join["table"] != dim["from"]]
    versions, now = any(name in kept for name in (dim["from"], *dim["inside"])), lambda name: '.filter("_current")' if name in kept else ""
    own, key_of = "_own" if versions else dim["key"], f'key("{dim["main_column"]}", "{columns[dim["main_column"]]["type"]}")'
    groups = [column["column"] for column in dim["columns"]]
    needed = lambda table: [name for name in plan["tables"][table]["columns"] if name in groups and owner.get(name) == table or any(join.get("from") == table and join["main_column"] == name for join in chain)]
    kind = plan["tables"][dim["from"]]["columns"][dim["lookup_column"]]["type"]
    lines = [f"# {dim['table']}: one row for each {'version of each ' * versions}one of {dim['from']}" + (f", with what {' and '.join(dim['inside'])} say of it" if dim["inside"] else ""),
             f'table = silver("{dim["from"]}"){now(dim["from"])}.select(key("{dim["lookup_column"]}", "{kind}").alias("{own}"), {", ".join(json.dumps(name) for name in needed(dim["from"]))})']
    for join in chain:
        if join["table"] not in dim["inside"] and not any(other.get("from") == join["table"] for other in chain):
            continue  # it brings nothing that is in this table
        lines.append(f'other = silver("{join["table"]}"){now(join["table"])}.select(F.col("{join["lookup_column"]}").alias("{join["main_column"]}"), {", ".join(json.dumps(name) for name in needed(join["table"]) if name != join["main_column"])})')
        lines.append(f'table = table.join(other, "{join["main_column"]}", "left")')
    said = ", ".join(f'F.expr("{sql[name]}").alias("{name}")' for name in groups)
    lines.append(f'table = table.select("{own}", {said})')
    lines.append(f'facts = facts.withColumn("{own}", {key_of})')
    if versions:
        lines += ["# the versions that the facts have found, each one on its day. And, as they are now, the ones that nobody has used yet",
                  f'used = facts.select("_own", {said}).distinct()',
                  f'known = silver("{dim["from"]}").select(key("{dim["lookup_column"]}", "{kind}").alias("_own")).distinct()',
                  'table = used.join(known, "_own", "left_semi").unionByName(table.join(used, "_own", "left_anti"))',
                  f'table = table.select(F.xxhash64(F.to_json(F.struct("_own", {", ".join(json.dumps(name) for name in groups)}))).alias("{dim["key"]}"), {", ".join(json.dumps(name) for name in groups)})',
                  f'facts = facts.withColumn("{dim["key"]}", F.xxhash64(F.to_json(F.struct("_own", {said})))).drop("_own")']
    lines.append(f'facts = look_at_by("{dim["table"]}", table, "{dim["key"]}", facts)')
    return "\n".join(lines)


def notebook(plan, state):
    """The notebook that makes the tables of the star, whole each time. Its rows are the ones that gold adds up, joined in the same way: that is why its totals have to be the same."""
    shape, words, schema = tables(plan), WORDS[plan["language"]], plan["layers"]
    kept = {name for found in with_history(state, shape["dims"]).values() for name in found}
    cells, groups, sums = definitions.gold_parts(as_gold(plan, state))
    sql, place, calendar = dict(groups), definitions.gold_place(plan, state["destination"])[0], shape["calendar"]
    start = "\n\n\n".join([f'{place}\nNONE = {json.dumps(definitions.TEXTS[plan["language"]]["none"], ensure_ascii=False)}  # what a row says when nobody knows it\nchecks["rows"] = {{}}', HELPERS.replace("SILVER", schema["silver"]).strip()])
    new = {column["is"]: column["column"] for column in calendar["columns"]}
    kinds = {column["column"]: column["type"] for column in shape["fact"]["columns"]}
    fact = [f'    F.expr("{sql[name]}").alias("{name}"),' for name in kinds if name in sql] + [f'    "{dim["key"]}",' for dim in shape["dims"]]
    fact += [f'    {definitions.expr_of(expression)}.cast("{"bigint" if kinds[name] == "integer" else "double"}").alias("{name}"),' for name, expression in sums]
    added = lambda what: ", ".join(what(name, expression) for name, expression in sums)
    made = CALENDAR
    for old, name in {"NEW_DAY": new["day"], "NEW_DATA": new["data"], "NEW_YEAR": new["year"], "NEW_MONTH": new["month"], "NEW_NAME": new["month_name"], "NEW_NUMBER": new["month_number"], "DAY": shape["fact"]["day"], "MONTHS": json.dumps(words["months"], ensure_ascii=False), '"TABLE"': f'"{calendar["table"]}"'}.items():
        made = made.replace(old, name)
    cells = [start, *cells, 'checks["rows_added_by_the_joins"] = data.count() - rows\nfacts, checks["without_match"] = data.cache(), {}', *[dimension(plan, dim, sql, kept) for dim in shape["dims"]],
             "\n".join([f"# {shape['fact']['table']}: one row for each one of {shape['fact']['from']}, with its keys and with its totals already worked out", "facts = facts.select(", *fact, ").cache()"]), made,
             f'''
save(facts, "{shape["fact"]["table"]}")  # the last one: what it points to is already there
saved = spark.read.format("delta").load(f"{{gold}}/{shape["fact"]["table"]}")
checks["without_date"] = saved.filter("`{shape["fact"]["day"]}` is null").count()
checks["totals_in_silver"] = data.agg({added(lambda name, expression: f'F.sum({definitions.expr_of(expression)}).alias("{name}")')}).first().asDict()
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
    """The pieces of DAX that the totals over time have in common: the day of the calendar, its month, its mark of the days with data, the last one of them (the calendar goes to the end of the year, and the data does not),
    and what the month before is, with when it can be compared: from a month whose data begins later than its first week, any other seems to go up a lot.
    The first and the last day come from the calendar, and not from the facts: a role takes facts away, REMOVEFILTERS does not give them back, and each role would have another last day, and another month before.
    What has no date comes with an empty day, and for DAX an empty one goes before any other: it is left out, or it would be asked for the month before nothing."""
    calendar = tables(plan)["calendar"]
    of = {column["is"]: dax(calendar["name"], column["name"]) for column in calendar["columns"]}
    day, edge = of["day"], lambda which: f"CALCULATE({which}({of['day']}), REMOVEFILTERS(), {of['data']} = 1)"
    last = f"VAR __last = {edge('MAX')}"
    before = [f"VAR __first = {edge('MIN')}", last, f"VAR __known = FILTER(VALUES({day}), NOT ISBLANK({day}) && {day} <= __last)", "VAR __before = DATEADD(__known, -1, MONTH)"]
    return day, of["month"], of["data"], last, before, f"HASONEVALUE({of['month']}) && __first <= MINX(__before, {day}) + {WEEK - 1}"


def compared(plan, one, name, names):
    """The lines of DAX of a new total. one: which one it is. name: the total that it compares. names: how the new ones of this total are called."""
    day, _, with_data, last, before, comparable = in_time_dax(plan)
    if one == "previous":
        return [*before, "RETURN", f"\tIF({comparable}, CALCULATE([{name}], __before))"]
    if one == "change":
        return [f"VAR __now = [{name}]", f"VAR __before = [{names['previous']}]", "RETURN", "\tIF(NOT ISBLANK(__now) && NOT ISBLANK(__before), DIVIDE(__now - __before, ABS(__before)))"]  # ABS: from -100 to 50 it goes up
    if one == "year":
        return [last, f"VAR __from = MIN({day})", "RETURN", f"\tIF(NOT ISBLANK(__from) && __from <= __last, TOTALYTD([{name}], {day}))"]
    if one == "average":  # by the days with data of everything: a cake that was sold on only one day of the seven is not sold at that rate each day
        open_days = f"CALCULATE(COUNTROWS({quote(tables(plan)['calendar']['name'])}), {with_data} = 1)"
        return [last, f"VAR __until = MAX({day})", "VAR __shown = MIN(__until, __last)", "RETURN", f"\tIF(NOT ISBLANK(__until) && NOT ISBLANK([{name}]), CALCULATE(DIVIDE([{name}], {open_days}), DATESINPERIOD({day}, __shown, -7, DAY)))"]
    if one == "share":
        return [f"DIVIDE([{name}], CALCULATE([{name}], ALLSELECTED()))"]  # of what the chart shows, whatever it goes by. It names no column, so a role that does not see one of them has no error here
    where = places(plan)
    cases = [f"\tISINSCOPE({group}), RANKX(FILTER(ALLSELECTED({group}), NOT ISBLANK([{name}])), ROUND([{name}], {EXACT}), , DESC, DENSE)" for group in (dax(*where[other][:2]) for other in groups_seen(plan))]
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
    """The table that turns a total into the one of the month before, or into its change. Power BI calls it a calculation group.
    A share is of what is being seen, and what is being seen is this month: with the one before it would be a false one, so it stays empty. And neither a position nor a share, nor a change, has a change in %.
    Those totals are here as texts, and not as totals: if one of them reads something that a role cannot see, that role would have an error with any other total too."""
    words, (*_, before, comparable) = WORDS[plan["language"]], in_time_dax(plan)
    not_with = lambda *ones: f"NOT SELECTEDMEASURENAME() IN {{{', '.join(found)}}} && " if (found := [json.dumps(names[one], ensure_ascii=False).replace(chr(92) + chr(34), chr(34) * 2) for names in fields(plan)["measures"] for one in ones if names[one]]) else ""
    order = f"{name} ({words['order']})"
    item = lambda one, lines: [f"\t\tcalculationItem {quote(words['items'][one])} =", *(f"\t\t\t\t{line}" for line in lines), ""]
    return "\n".join([f"table {quote(name)}", "", "\tcalculationGroup", "\t\tprecedence: 10", "", f"\t\tcalculationItem {quote(words['items']['now'])} = SELECTEDMEASURE()", "", *item("previous", [*before, "RETURN", f"\tIF({not_with('share')}{comparable}, CALCULATE(SELECTEDMEASURE(), __before))"]),
                      *item("change", [*before, "VAR __now = SELECTEDMEASURE()", f"VAR __then = IF({not_with('change', 'share', 'rank')}{comparable}, CALCULATE(SELECTEDMEASURE(), __before))", "RETURN", "\tIF(ISNUMERIC(__now) && NOT ISBLANK(__then), DIVIDE(__now - __then, ABS(__then)))"]), '\t\t\tformatStringDefinition = "0.0%"', "",
                      f"\tcolumn {quote(name)}", "\t\tdataType: string", "\t\tsummarizeBy: none", "\t\tsourceColumn: Name", f"\t\tsortByColumn: {quote(order)}", "",
                      f"\tcolumn {quote(order)}", "\t\tdataType: int64", "\t\tisHidden", "\t\tformatString: 0", "\t\tsummarizeBy: none", "\t\tsourceColumn: Ordinal", "", f"\tpartition {quote(name)} = calculationGroup", ""])


def role_file(plan, role):
    """A role of the usual model, in the star: the same rows and the same things hidden, each one in the table where it is now. A name is not a number, but it says something too: the other tables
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
        for dim in shape["dims"]:
            if dim["name"] == table:  # its key is not shown, and that is not to be closed: with it, somebody could still take out what each one of them has, with a number instead of a name. The tables stay joined
                hidden[table][dim["key"]] = hidden.setdefault(shape["fact"]["name"], {})[dim["key"]] = True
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
    """The model in a star: it reads its tables where they are, in gold, without another copy. With the same roles as the usual model, or with none if that one has none."""
    if problems := strange_rules(plan):
        stop("the model in a star was not made, because it would let people see more than the usual one. " + " ".join(problems))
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
    own = f"\tsourceQueryCulture: {culture}\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n"  # as in the usual model: without them, the page of the model says that there are changes to apply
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
    """What the roles of the usual model have that the star cannot have too. It would come without it, and people would see there what they cannot see here."""
    rules, day, found = plan.get("rules") or {}, main_date(plan), []
    if isinstance(rules, dict) and rules.get("by_person"):
        return ["Each person sees only their part, by a list of people, and this guide does not know how to take that list to the star yet. Without it, everybody would see everything there. The usual model and its report work the same: the star can wait."]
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
        return ["gold has no date, and what the star adds is to compare days and months. If the data have a date, add its column to gold.by in plan.json, and do gold, model and report again. If they have none, the usual model is the right one for them."]
    owner = owners(plan)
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
    print("\nWHICH TABLES IT WOULD HAVE\n\n" + drawing(project))
    there = [kind for kind in PIECES.values() if kind in project.state["items"]]
    if there:
        print("\nWHAT THERE IS ALREADY: " + ", ".join(project.name(kind) for kind in there))
    if old := changed_roles(project):
        print(old)
    if another := there and (another_gold(project) or another_history(project)):
        print(f"NOTE: {another}")
    if alone := there and out_of_the_pipeline(project):
        print(alone)
    show(next_step="apply again: the last one was cut before it ended, and it goes on from where it was" if project.state.get("star_left") else "plan, and with their yes apply again" if another else "check, to see each new total next to the same sum done apart. To change something: draft --again" if there
         else "draft, if they want one of the questions that say no today")


def changed_roles(project):
    """What to say if the roles of the usual model are not the ones that the star was made with."""
    state = project.state
    if "star_model" not in state["items"] or state.get("star_rules", {}) == definitions.rules_in_model(state) and not strange_rules(project.plan):
        return ""
    then = f"This guide cannot put it there. Until it can, nobody else should open it: look at who it is shared with, and take them out. In the workspace, More options (...) of that model, Manage permissions: {project.link('star_model')}" if strange_rules(project.plan) else "Remake the star: do apply again, of the better-model guide (/fabric-starter:better-model). Until then, somebody could see there what they do not see here"
    return f"WARNING: who sees what, or what each thing is, has changed in the usual model, and {project.name('star_model')} still has what there was before. {then}"


def another_gold(project):
    """What to say if the totals of gold, what they go by or what they are worked out from are others since the star was made. It goes on with the ones of before, and nobody would know it."""
    if "star_model" not in project.state["items"] or project.state.get("star_of") == build.made_of(project.plan, "gold"):
        return ""
    return f"plan.json has other totals or other columns since {project.name('star_model')} was made, and the star still has the ones of before."


def kept_in(project):
    """The tables with history that the star is made with."""
    return sorted({name for found in with_history(project.state, tables(project.plan)["dims"]).values() for name in found})


def another_history(project):
    """What to say if silver keeps now the history of other tables than when the star was made. Its notebook would take the versions of a product as if they were several products, or look for dates that are not there any more, and it would stop."""
    if "star_notebook" not in project.state["items"] or project.state.get("star_history", []) == kept_in(project):
        return ""
    return f"{project.plan['layers']['silver']} does not keep the history of the same tables as when {project.name('star_model')} was made, and the notebook of the star cannot read them as they are now."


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


def drawing(project):
    """How the tables are joined, drawn with letters."""
    plan = project.plan
    shape, words, lang, joins = tables(plan), PLAN[plan["language"]], plan["language"], plan["gold"]["joins"]
    versions = with_history(project.state, shape["dims"])
    row = lambda name: build.row_name(name, joins, lang).replace("_", " ")
    lines = [(dim["name"], words["dim versions" if dim["from"] in versions else "dim"].format(row=row(dim["from"])), definitions.label(plan, dim["main_column"])) for dim in shape["dims"]]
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
    print("\n" + words["title"].format(project=plan["project"]) + "\n\n" + words["first"] + "\n\n" + drawing(project) + "\n\n" + words["tables"])
    versions = with_history(project.state, shape["dims"])
    own = seen(shape["fact"])
    print(f"| {shape['fact']['name']} | {words['in fact'].format(row=row(shape['fact']['from']))}{words['and'].format(columns=own) if own else ''} | {schema}.{shape['fact']['table']} |")
    for dim in shape["dims"]:
        print(f"| {dim['name']} | {words['in dim versions' if dim['from'] in versions else 'in dim'].format(row=row(dim['from']), columns=seen(dim))}{words['with'].format(tables=joined_by(map(in_words, dim['inside']), words['join'])) if dim['inside'] else ''} | {schema}.{dim['table']} |")
    print(f"| {shape['calendar']['name']} | {words['in days'].format(columns=seen(shape['calendar']))} | {schema}.{shape['calendar']['table']} |")
    names, extra, groups = fields(plan), extra_names(plan), [definitions.label(plan, name) for name in groups_seen(plan)]
    first, *others = names["measures"]
    print("\n" + words["totals"])
    print("\n".join(f"| {cell(first[one])} | {cell(words[one].format(group=joined_by(groups, words['or'])))} |" for one in COMPARE if first[one]))
    if others:
        print("\n" + words["same"].format(names=joined_by([one["name"] for one in others], words["join"])))
    print("\n" + words["pieces"])
    print("\n".join(f"| {star[field]} | {words[field].format(silver=plan['layers']['silver'])} |" for field in PIECES))
    lines = [words["versions"].format(silver=plan["layers"]["silver"], names=joined_by([name for name in dict.fromkeys(one for found in versions.values() for one in found)], words["join"]), row=row(shape["fact"]["from"]))] if versions else []
    lines.append(words["compared"])
    if star["choice"]:
        lines.append(words["choice"].format(name=extra["choice"], columns=", ".join([*groups, texts["month"]])))
    if star["period"]:
        lines.append(words["period"].format(name=extra["period"]))
    if chosen := [extra[one] for one in ("choice", "period") if star[one]]:
        lines.append(words["by hand"].format(names=", ".join(chosen)))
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
    if facts["days"][1] > str(datetime.date.today()):
        print(f"NOTE: {facts['days'][1]} has not come yet. If it is a mistake in the source, it has to be corrected there: for the star, that is the last day, and each month is compared with it in mind")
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
    """Have a model look again at its tables. Without a first time, it answers that it cannot find them. Nothing changes in it. A table that has just been made takes some minutes to be seen."""
    state = project.state
    while True:
        answer = build.refresh(f"groups/{state['workspace_id']}/datasets/{state['items'][kind]}", lambda: time_left() <= 0)
        if answer["status"] == "Unknown":
            in_time(what="the model is still looking at its tables")
        if build.UNSEEN not in str(answer.get("serviceExceptionJson")) or time.time() - state.setdefault("unseen", time.time()) > build.COPY_TAKES:  # also the time of the commands before this one
            break
        project.save()
        print(build.NOT_YET, flush=True)
        in_time(30, "the model does not see its new tables yet")
        time.sleep(30)
    if state.pop("unseen", None):
        project.save()
    if answer["status"] != "Completed":
        stop(f"{project.name(kind)} could not read its tables: {answer.get('serviceExceptionJson', answer['status'])}\nThe tables are made. Do this again: it goes on from here. If it says the same, look at them in {project.state['destination']['name']}. The model is here: {project.link(kind)}")


def compare_models(project):
    """The totals of the star next to the ones of the usual model, asked at the same time. With the same data, they are the same."""
    plan = project.plan
    names, wide = [measure["name"] for measure in plan["gold"]["measures"]], "the usual model"
    query = "EVALUATE ROW(" + ", ".join(f'"m{number}", [{name}]' for number, name in enumerate(names)) + ")"
    print(f"Asking the two models for their totals. It takes less than a minute...", flush=True)
    look_at_its_tables(project, "star_model")

    def ask():
        answers = together(*[functools.partial(rows_of, project, kind, query) for kind in ("star_model", "model")])
        found = [{name: rows[0].get(f"[m{number}]") for number, name in enumerate(names)} for rows in answers]
        return found, [name for name in names if not build.equal(found[0][name], found[1][name])]

    (star, always), different = ask()
    if different:  # the usual model can be still with the table of before the last load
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
    """If somebody changed the roles of the usual model in Fabric, after the guide wrote them: the star is born with the ones of the plan. now: how that model is there, as look_at gives it."""
    if not now or not project.would_lose("model", now):
        return False
    written = lambda files: sorted(re.sub(rb"[\s']", b"", build.without_tags(name, content)).replace(b"metadataPermission:none", b"=none") for name, content in files.items() if name.startswith("definition/roles/"))  # Fabric writes them in its own way: without some quotes, and with a hidden column in one line
    with tempfile.TemporaryDirectory() as temporary:
        definitions.model(project.plan, project.state, pathlib.Path(temporary))
        return written(now[1]) != written(build.files_of(pathlib.Path(temporary)))


def look_first(project):
    """How its pieces are now in Fabric, before anything is written: what somebody changed in them is not lost, and neither are the roles of the usual model."""
    print("Looking at what there is in Fabric now, to not lose any change made there. It takes less than half a minute...", flush=True)
    kinds = list(PIECES.values())
    seen = project.look_at([*kinds, "model"])
    now, mine = seen.pop("model")
    if not mine:
        stop("the usual model is not in Fabric any more, and the totals of the star are compared with its own. Nothing was changed. Do first the step model of the new-project guide (/fabric-starter:new-project).")
    if not project.replace and other_roles(project, now):
        stop(f"somebody changed in Fabric the roles of {project.name('model')}, after this guide wrote them, and the star would come with the ones of the plan. Nothing was changed. ASK which ones are right. If they are the ones of Fabric, put them first in the plan with the data-rules guide "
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
        state |= {"star_rules": definitions.rules_in_model(plan), "star_of": build.made_of(plan, "gold"), "star_history": kept_in(project)}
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
    if another := another_gold(project) or another_history(project):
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

def month_by_month(days, dated):
    """What the new totals over time have to say, worked out here: {"2026-09": {"now", "previous", "change", "year", "average"}}. An empty one is None, and not a zero.
    days: {day: total}, only the days in which this total has something. dated: the days with data of everything."""
    one_day, found, begins, last = datetime.timedelta(days=1), {}, min(dated), max(dated)

    def add(first, until):
        inside = [total for day, total in days.items() if first <= day <= until]
        return sum(inside) if inside else None

    start = datetime.date(begins.year, 1, 1)
    while start <= last:
        after = (start + 31 * one_day).replace(day=1)
        end, before = after - one_day, start - one_day  # the last day of this month, and the one of the month before
        same = before if last >= end else before.replace(day=min(last.day, before.day))  # a month that is halfway is compared with the same days of the one before
        now, shown = add(start, end), min(end, last)
        previous = add(before.replace(day=1), same) if begins <= before.replace(day=WEEK) else None  # one that begins halfway is not compared
        week = [day for day in dated if shown - 6 * one_day <= day <= shown]
        found[f"{start:%Y-%m}"] = {"now": now, "previous": previous, "change": (now - previous) / abs(previous) if now is not None and previous else None,
                                   "year": add(start.replace(month=1), end), "average": add(shown - 6 * one_day, shown) / len(week) if now is not None and add(shown - 6 * one_day, shown) is not None else None}
        start = after
    return found


def shared_out(totals):
    """What part each group is of the total, and its position, from the most to the least. Two that are the same have the same position."""
    whole, order = sum(totals.values()), sorted({round(total, EXACT) for total in totals.values()}, reverse=True)
    return {group: {"now": total, "share": total / whole if whole else None, "rank": order.index(round(total, EXACT)) + 1} for group, total in totals.items()}


def same(one, other):
    return (one is None) == (other is None) and build.equal(one, other)


def said_as(value, one, language):
    """A number, as the person reads it in a table."""
    if value is None:
        return "—"
    return str(round(value)) if one == "rank" else govern.number(value * 100, language) + (" %" if language == "es" else "%") if one in ("change", "share") else govern.number(value, language)


ASK = '''
import json
import uuid

import sempy.fabric as semantic


def plain(value):
    """A value, as a text can carry it. What is empty is None, and pandas has more ways of saying it."""
    if value is None or type(value).__name__ in ("NAType", "NaTType") or value != value:
        return None
    value = value.item() if hasattr(value, "item") else value
    return round(value, 9) if isinstance(value, float) else value if isinstance(value, (bool, int, str)) else str(value)


def ask(role, query):
    """The rows that the model answers to somebody of this role, or why it does not answer."""
    try:
        return [[plain(value) for value in row] for row in semantic.evaluate_dax(uuid.UUID(MODEL), query, workspace=uuid.UUID(WORKSPACE), role=role).values.tolist()]
    except Exception as error:  # said in the answer: of a notebook that fails, Fabric only says that it failed
        return f"{type(error).__name__}: {str(error)[:1000]}"


notebookutils.notebook.exit(json.dumps([ask(*one) for one in json.loads(QUESTIONS)]))'''


def as_its_column(value, kind):
    """A value that a notebook brings, as its column has it: the library that asks there sends the numbers as texts."""
    how = {"integer": lambda text: int(float(text)), "decimal": float}.get(kind)
    return value if value is None or how is None else how(value)


def questions_of(plan, role=None, groups=None):
    """What check asks the two models: {"totals": [(place, its names)], "over_time" and "by_group": which new totals, "parts": [(what it goes by, the question for the usual model, the one for the star, the names of what each row of the star brings)]}.
    The first part goes by month, and in the usual model by day: it does not know what a month before is. The others, by each group. groups: only these ones.
    role: only what it can see. The usual model is asked with its condition, and the star with none: it is the star that has to put it."""
    names, language, gold = fields(plan), plan["language"], quote(plan["gold"]["table"])
    hidden = {definitions.to_hide(plan, name) for name in role["hide"]} if role else set()
    totals = [(place, names["measures"][place]) for place, measure in enumerate(plan["gold"]["measures"]) if definitions.measure_column(plan, measure) not in hidden]
    over_time, by_group = [[one for one in COMPARE if names["measures"][0][one] and (one in ("share", "rank")) == of_groups] for of_groups in (False, True)]
    only = (lambda dax: f"CALCULATE({dax}, KEEPFILTERS({definitions.dax_filter(plan, role['column'], role['values'])}))") if role and role["column"] else (lambda dax: dax)
    simple = ", ".join(f'"m{place}", {only("[" + measure["name"] + "]")}' for place, measure in totals)
    asked = lambda ones: [(f"m{place}_{one}", f"[{measure[one]}]") for place, measure in totals for one in ("name", *ones)]
    by_month = asked(over_time)
    if names["period"] and totals and totals[0][0] == 0:
        by_month += [(f"p_{one}", f"CALCULATE([{totals[0][1]['name']}], {dax(names['period']['table'], names['period']['column'])} = \"{WORDS[language]['items'][one]}\")") for one in ("previous", "change")]
    star = lambda column, ones: "EVALUATE SUMMARIZECOLUMNS(" + ", ".join([column, *(f'"{alias}", {what}' for alias, what in ones)]) + ")"
    parts = [(names["month"]["column"], f'EVALUATE SUMMARIZECOLUMNS({definitions.dax_column(plan, main_date(plan))}, "rows", {only(f"COUNTROWS({gold})")}, {simple})', star(dax(names["month"]["table"], names["month"]["column"]), by_month), [alias for alias, _ in by_month])]
    for group in names["groups"] if by_group else []:
        if group["from"] in groups_seen(plan) and (groups is None or group["from"] in groups):
            parts.append((group["column"], f"EVALUATE SUMMARIZECOLUMNS({definitions.dax_column(plan, group['from'])}, {simple})", star(dax(group["table"], group["column"]), asked(by_group)), [alias for alias, _ in asked(by_group)]))
    return {"totals": totals, "over_time": over_time, "by_group": by_group, "parts": parts}


def key_of(row):
    """What a row of an answer is of. An empty one does not come."""
    return next((value for name, value in row.items() if not name.startswith("[")), None)


def days_in(rows):
    """The days that the usual model has, each one with its row."""
    return {datetime.date.fromisoformat(key_of(row)[:10]): row for row in rows if key_of(row)}


def next_to_each_other(plan, asked, answers, dated):
    """What the star says and the same sum done here, with the totals of the usual model, which knows nothing of the star: [(what it goes by, [(place of the total, its name, which one it is, {row: here}, {row: in the star})])].
    What only one of them has is there too: somebody could see a name that is not for them. answers: in pairs, as they were asked. dated: the days with data of everything."""
    items, found = WORDS[plan["language"]]["items"], []
    for number, (title, *_, aliases) in enumerate(asked["parts"]):
        always, star = answers[number * 2], {key_of(row): row for row in answers[number * 2 + 1]}
        ones, lines = ("now", *(asked["by_group"] if number else asked["over_time"])), []
        for place, measure in asked["totals"]:
            if number:
                here = shared_out({key_of(row): row[f"[m{place}]"] for row in always if row.get(f"[m{place}]") is not None})
            else:
                here = month_by_month({day: row[f"[m{place}]"] for day, row in days_in(always).items() if row.get(f"[m{place}]") is not None}, dated)
                here |= {None: {"now": row[f"[m{place}]"]} for row in always if key_of(row) is None and row.get(f"[m{place}]") is not None}  # what has no date is in no month, and it is not lost
            wanted = [(measure["name"] if one == "now" else measure[one], one, f"m{place}_{'name' if one == 'now' else one}") for one in ones]
            wanted += [(f"{measure['name']}, {fields(plan)['period']['column']} = {items[one]}", one, f"p_{one}") for one in ("previous", "change") if place == 0 and f"p_{one}" in aliases]
            for name, one, alias in wanted:
                there = {row: value for row, value in ((row, star.get(row, {}).get(f"[{alias}]")) for row in [*here, *star]) if row in here or value is not None}
                lines.append((place, name, one, {row: here.get(row, {}).get(one) for row in there}, there))
        found.append((title, lines))
    return found


def check(folder):
    """What each new total says next to the same sum done here: by month, and then by each group. And if the star has roles, the same as if it were each one of them."""
    project = applied(folder)
    plan, language = project.plan | {"star": project.state["star"]}, project.plan["language"]  # what is in Fabric, and not what somebody is thinking of
    asked = questions_of(plan)
    print("Asking the two models. It takes less than a minute...", flush=True)
    answers = together(*[functools.partial(rows_of, project, kind, query) for _, always, star, _ in asked["parts"] for kind, query in (("model", always), ("star_model", star))])
    dated, wrong = days_in(answers[0]), 0
    if not dated:
        stop(f"{project.name('model')} has no day with data, so there is nothing to compare. Look at it here: {project.link('model')}")
    for number, (title, lines) in enumerate(next_to_each_other(plan, asked, answers, dated)):
        print(f"\nBY {title}" if number else "\nWHAT EACH NEW TOTAL SAYS, BY MONTH")
        (place, measure), ones = asked["totals"][0], asked["by_group"] if number else asked["over_time"]
        table = {row: {one: there.get(row) for of, _, one, _, there in reversed(lines) if of == place} for row in lines[0][3]}  # reversed: what the table of periods says comes after, and it is not in this one
        print_table(title, measure, ones, dict(sorted(table.items(), key=lambda one: -(one[1]["now"] or 0))) if number else table, language, last=not number)
        wrong += sum(not matches(name, one, here, there, language) for _, name, one, here, there in lines)
    unsure = 0 if wrong else check_roles(project, plan, dated, [part[0] for part, rows in zip(asked["parts"][1:], answers[2::2]) if len(rows) > MOST_OF_A_ROLE])
    for note in (changed_roles(project), out_of_the_pipeline(project)):
        if note:
            print(f"\n{note}")
    if wrong:
        print(f"\nWARNING: {wrong} of them do not say the same. If something has loaded after the star, do run and then check. If not, do not let anybody use those totals, and look at the model: {project.link('star_model')}")
    elif not unsure:
        print("\nEverything that the star says is what the sums done apart say.")
    return not wrong and not unsure


def check_roles(project, plan, dated, long):
    """Ask the star as if it were each one of its roles, in a temporary notebook, and compare with what the usual model has for that role: the same numbers, no name that is not for them, and what is hidden, hidden. How many are not right, or not known.
    long: the groups with too many rows for the answer of a notebook. They are not asked."""
    roles, state, language, where = project.state.get("star_rules", {}).get("roles", []), project.state, project.plan["language"], places(plan)
    if not roles:
        return 0
    groups = [group["from"] for group in fields(plan)["groups"] if group["column"] not in long]
    totals, wanted, closed_to, questions = definitions.totals_of(plan), {}, {}, {}
    kinds = {group["column"]: definitions.groups_of(plan)[group["from"]] for group in fields(plan)["groups"]}  # by what each part goes, as it is in the usual model. The months are a text
    called = lambda said: definitions.label(plan, said) if said in definitions.groups_of(plan) else said
    for role in roles:
        wanted[role["name"]] = questions_of(plan, role, groups)
        for number, (_, _, star, _) in enumerate(wanted[role["name"]]["parts"]):
            questions[role["name"], number] = star
        for name in role["hide"]:
            column = definitions.to_hide(plan, name)
            table, there, _ = where[column]
            asked = {name: (f"[{totals[column]['name']}] + 0", {there, totals[column]["name"]}) if column in totals else (f"COUNTROWS(DISTINCT({dax(table, there)})) + 0", {there})}
            asked |= {f"the key of {dim['name']}": (f"COUNTROWS(DISTINCT({dax(dim['name'], dim['key'])})) + 0", {dim["key"]}) for dim in tables(plan)["dims"] if dim["name"] == table}
            for said, (what, called_so) in asked.items():
                closed_to[role["name"], said] = called_so
                questions[role["name"], said] = questions[None, said] = f'EVALUATE ROW("hidden", {what})'  # also without a role: whoever has none has to see it
    print(f"\nAS IF IT WERE EACH ROLE. A temporary notebook asks {project.name('star_model')}, and it takes about two minutes...", flush=True)
    code = (f"# The star as it was written the last time: {project.sent('star_model')}\n"  # after another apply this is another question, and nobody takes the answer to the one of before
            f"MODEL, WORKSPACE = {json.dumps(state['items']['star_model'])}, {json.dumps(state['workspace_id'])}\nQUESTIONS = {json.dumps(json.dumps([[role, query] for (role, _), query in questions.items()]))}\n{ASK}")
    usual = [(role["name"], always) for role in roles for _, always, _, _ in wanted[role["name"]]["parts"]]
    always = together(*[functools.partial(rows_of, project, "model", query) for _, query in usual])
    answers, results = dict(zip(questions, run_once(state["workspace"], code))), []
    for role in roles:
        name, asked = role["name"], wanted[role["name"]]
        mine = [answers[name, number] for number in range(len(asked["parts"]))]
        if why := next((one for one in mine if isinstance(one, str)), None):
            print(f"{name}: it could not be asked ({govern.why(why)}). Match: not known")
            results.append("not known")
            continue
        pairs = [rows for (whose, _), rows in zip(usual, always) if whose == name]
        star = [[{"key": as_its_column(row[0], kinds.get(title))} | {f"[{alias}]": float(value) for alias, value in zip(aliases, row[1:]) if value is not None} for row in rows] for (title, *_, aliases), rows in zip(asked["parts"], mine)]
        of_days = role["column"] and where[role["column"]][0] == tables(plan)["calendar"]["name"]  # that role only has its days, also to compare with
        lines = [line for _, part in next_to_each_other(plan, asked, [one for pair in zip(pairs, star) for one in pair], (of_days and days_in(pairs[0])) or dated) for line in part]
        different = sorted([(what, one, row, here[row], there[row]) for _, what, one, here, there in lines for row in here if not same(here[row], there[row])], key=lambda one: one[3] is not None)  # first, what is not for them at all
        hidden = {said: govern.is_hidden(called_so, questions[None, said], answers[name, said], answers[None, said]) for (whose, said), called_so in closed_to.items() if whose == name}
        seen = [f"{sum(len(here) for _, _, _, here, _ in lines)} numbers, by {', by '.join(title for title, *_ in asked['parts'])}, " + (f"and {len(different)} of them are not what the usual model has for it" if different else "the same that the usual model has for it")]
        seen += [f"{', '.join(those)} {what}" for state_of, what in ((True, "hidden, as it has to be"), (False, "has to be hidden, and it is not")) if (those := [called(said) for said, one in hidden.items() if one is state_of])]
        seen += [f"it is not known if {called(said)} is hidden ({govern.why(one)})" for said, one in hidden.items() if isinstance(one, str)]
        results.append("NO, something is wrong" if different or False in hidden.values() else "yes" if all(one is True for one in hidden.values()) else "not known")
        print(f"{name}: {'; '.join(seen)}. Match: {results[-1]}")
        for what, one, row, here, there in different[:12]:
            print(f"    {what}, {'—' if row is None else row}: {said_as(there, one, language)} in the star, {said_as(here, one, language)} worked out here")
    if long:
        print(f"NOTE: not by {', '.join(long)}: too many rows to ask them as a role")
    if wrong := [one for one in results if one != "yes"]:
        print(f"\nWARNING: {'some role does not see in the star what it has to' if len(set(wrong)) > 1 or wrong[0] != 'not known' else 'nobody knows yet if each role sees in the star what it has to'}. Do not share {project.name('star_report')} yet. "
              f"Do check again, in case the data was loading at the same time. If it says the same, look at the roles, here: {project.link('star_model')}")
    return len(wrong)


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
    different = [row for row in here if not same(here[row], there[row])]
    print(f"  {name}: worked out apart, it is the same in {len(here) - len(different)} of {len(here)}. Match: {'NO, something is wrong' if different else 'yes'}")
    for row in different[:12]:
        print(f"    {'—' if row is None else row}: {said_as(there[row], one, language)} in the star, {said_as(here[row], one, language)} worked out here")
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
