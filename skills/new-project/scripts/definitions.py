"""Write the files of each Fabric item from the plan: notebooks, pipeline, semantic model and report."""
import ast
import datetime
import decimal
import hashlib
import json
import re
import uuid

from sources import m_value

from sources import all_columns, columns_in, named_cell, parse, safe_name, to_sql, whole

SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/"
NO_ID = "00000000-0000-0000-0000-000000000000"
TEXTS = {
    "en": {"culture": "en-US", "by": "by", "month": "month", "from_date": "{} (date)", "from_file": "{} (file)", "none": "(none)", "total": "total", "summary": "summary", "rows": "Rows",
           "bronze": ("Bronze: the data as it came", "Copies the source into tables without changing anything."),
           "silver": ("Silver: the clean data", "Removes repeated and empty rows and gives each column its type."),
           "gold": ("Gold: the answer", "Joins the tables and adds up what the report needs."), "live": ("Live data", "Takes what arrives without stopping."),
           "care": ("Care of the tables", "Joins the small files of each table, gives gold the order that Power BI reads best, and deletes the files that no version of the last days uses. It does not change any row.")},
    "es": {"culture": "es-ES", "by": "por", "month": "mes", "from_date": "{} (fecha)", "from_file": "{} (fichero)", "none": "(sin dato)", "total": "total", "summary": "resumen", "rows": "Filas",
           "bronze": ("Bronze: los datos como llegaron", "Copia el origen en tablas sin cambiar nada."),
           "silver": ("Silver: los datos limpios", "Quita las filas repetidas y vacías y da a cada columna su tipo."),
           "gold": ("Gold: la respuesta", "Une las tablas y suma lo que necesita el informe."), "live": ("Datos en directo", "Recoge lo que llega sin parar."),
           "care": ("Cuidado de las tablas", "Junta los ficheros pequeños de cada tabla, da a gold el orden que mejor lee Power BI y borra los ficheros que ninguna versión de los últimos días usa. No cambia ninguna fila.")},
}
TYPES = {"integer": "int64", "decimal": "double", "date": "dateTime", "datetime": "dateTime", "text": "string"}
PEOPLE = {"en": ("account", "sees"), "es": ("cuenta", "ve")}  # the table with the list of people of a project: who signs in, and what they see. One row for each thing
EVERYTHING = "*"  # what the list says of whoever sees every row
EXPORT = {"none": "None", "shown": "AllowSummarized", "all": "AllowSummarizedAndUnderlying"}  # what can be taken out of the report, to Excel for example, and how its settings call it: exportDataMode
START = '''import json

from pyspark.sql import functions as F

base = notebookutils.lakehouse.getWithProperties(lakehouse)["properties"]["abfsPath"]
checks = {}


def keep_error(shell, kind, error, trace, tb_offset=None):
    """If something fails, leave the reason in a file, so that it can be read without opening this notebook."""
    notebookutils.fs.put(f"{base}/Files/checks/error_%s.txt", f"{kind.__name__}: {error}"[:3000], True)
    shell.showtraceback((kind, error, trace), tb_offset=tb_offset)


notebookutils.fs.put(f"{base}/Files/checks/error_%s.txt", "", True)
get_ipython().set_custom_exc((Exception,), keep_error)
'''
ASK = '''
def ask(query):
    """The rows of a Power Query query, with the sign-in that the connection keeps. Its errors come as one more row: look for them."""
    rows, errors = notebookutils.powerquery.executeQuery("answer", query, connections=[connection]), "PQ Arrow Metadata"
    if error := rows.filter(F.col(f"`{errors}`").isNotNull()).select(F.col(f"`{errors}`")).first():
        raise RuntimeError(json.loads(error[0]).get("Error", error[0]))
    return rows.drop(errors)
'''.strip()
# Power Query has types that a table of Fabric does not have. They become text, and the columns that keep other tables inside are left out
TIDY = '''
AsText = (value) =>
    if value = null or value is text then value
    else if value is number then (if Number.Round(value) = value then Text.From(value, "en-US") else Number.ToText(value, "0.###############", "en-US"))
    else if value is datetimezone then @AsText(DateTimeZone.RemoveZone(DateTimeZone.ToUtc(value)))
    else if value is datetime then DateTime.ToText(value, [Format = if Time.From(value) = #time(0, 0, 0) then "yyyy-MM-dd" else "yyyy-MM-ddTHH:mm:ss"])
    else if value is date then Date.ToText(value, [Format = "yyyy-MM-dd"])
    else if value is time then Time.ToText(value, [Format = "HH:mm:ss"])
    else if value is record or value is list then Text.FromBinary(Json.FromValue(value))
    else if value is table or value is binary or value is function or value is type then null
    else Text.From(value, "en-US");
Tidy = (source as table) as table =>
    let
        of = (kinds) => Table.SelectRows(Table.Schema(source), each List.Contains(kinds, [Kind]))[Name],
        flat = Table.RemoveColumns(source, of({"table", "record", "list", "binary", "function", "type"})),
        written = Table.TransformColumns(flat, List.Transform(of({"any", "none", "null", "time", "duration"}), each {_, AsText, type nullable text}))
    in
        Table.TransformColumns(written, List.Transform(of({"datetimezone"}), each {_, (value) => if value = null then null else DateTimeZone.RemoveZone(DateTimeZone.ToUtc(value)), type nullable datetime}));
'''.strip()
# The warehouse and the SQL database are written with their own language, and with the permissions of the person who runs the notebook
SQL = '''
driver = "com.microsoft.sqlserver.jdbc.SQLServerDriver"


def sign_in():
    return notebookutils.credentials.getToken("https://database.windows.net/")


def sql(statement):
    """Run an instruction in the destination. If it answers with a value, return it."""
    properties = spark._jvm.java.util.Properties()
    properties.setProperty("accessToken", sign_in())
    link = spark._jvm.com.microsoft.sqlserver.jdbc.SQLServerDriver().connect(url, properties)
    try:
        instruction = link.createStatement()
        if instruction.execute(statement):
            answer = instruction.getResultSet()
            answer.next()
            return answer.getString(1)
    finally:
        link.close()
'''.strip()
END = 'notebookutils.fs.put(f"{base}/Files/checks/%s.json", json.dumps(checks), True)\nprint(checks)'


def write(file, content):
    """Write a file, and its folder if it is not there: a text, something for a JSON, or the bytes of an image."""
    file.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        return file.write_bytes(content)
    file.write_text(content if isinstance(content, str) else json.dumps(content, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")


def report_reads(model, folder):
    """Which model a report reads, by its id."""
    write(folder / "definition.pbir", {"$schema": SCHEMA + "item/report/definitionProperties/2.0.0/schema.json", "version": "4.0", "datasetReference": {"byConnection": {"connectionString": f"semanticmodelid={model}"}}})


def platform(folder, kind, name):
    write(folder / ".platform", {"$schema": SCHEMA + "gitIntegration/platformProperties/2.0.0/schema.json", "metadata": {"type": kind, "displayName": name}, "config": {"version": "2.0", "logicalId": NO_ID}})


def quote(name):
    """A name in single quotes, as TMDL and DAX write it. The ones that it has inside go twice."""
    return "'" + name.replace("'", "''") + "'"


def name_in_model(plan, column):
    """The name that a column of gold has in the model. The one of a total is hidden, and people read its measure instead."""
    return column if column in totals_of(plan) else label(plan, column)


def dax_column(plan, column):
    """A column of gold, written for DAX with the name that it has in the model: 'ventas_resumen'[Categoría]."""
    return f"{quote(plan['gold']['table'])}[{name_in_model(plan, column).replace(']', ']]')}]"


def dax_value(kind, value):
    """A value, written for DAX. kind: the type of its column. A ValueError says why it cannot be one of them."""
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise ValueError(f"{json.dumps(value, ensure_ascii=False)} is not a value")
    text = str(value) if kind == "text" else str(value).strip()
    if kind == "date":
        try:
            day = datetime.datetime.strptime(text, "%Y-%m-%d")
        except ValueError:
            raise ValueError(f"'{text}' is not a date. Write it as YYYY-MM-DD") from None
        return f"DATE({day.year}, {day.month}, {day.day})"
    if kind in ("integer", "decimal"):
        try:
            number = decimal.Decimal(text)
        except decimal.InvalidOperation:
            number = decimal.Decimal("NaN")
        if not number.is_finite() or kind == "integer" and number % 1:
            raise ValueError(f"'{text}' is not a number{' without decimals' if kind == 'integer' else ', with a point for its decimals'}")
        return str(int(number)) if kind == "integer" else f"{number:f}"
    if not text.strip() or re.search(r"[\r\n\t]", text):
        raise ValueError(f"'{text}' is empty, or it is not in one line")
    return '"' + text.replace('"', '""') + '"'


def dax_filter(plan, column, values):
    """Only the rows with one of these values in a column of gold, written for DAX: 'ventas_resumen'[Categoría] = "Comida". It is what a role of the model sees."""
    written = [dax_value(gold_columns(plan)[column], value) for value in values]
    return f"{dax_column(plan, column)} = {written[0]}" if len(written) == 1 else f"{dax_column(plan, column)} IN {{{', '.join(written)}}}"


def list_filter(plan, role):
    """The rule of a list of people, written for DAX: a row is seen by whoever has, in the list, what that row is of, or *. Whoever is not in it sees nothing, and nobody sees a row without anything in
    that column but who has *: the list has no empty ones. Everything in small letters, in the list too: a company writes its accounts as it likes, and a person writes them in another way."""
    column, people, (account, sees) = dax_column(plan, role["column"]), quote(role["list"]), PEOPLE[plan["language"]]
    value = f"LOWER({column})" if gold_columns(plan)[role["column"]] == "text" else f'{column} & ""'  # a number, as a text
    return " || ".join(f"CONTAINS({people}, {people}[{account}], LOWER(USERPRINCIPALNAME()), {people}[{sees}], {one})" for one in (value, f'"{EVERYTHING}"'))


def day_column(plan):
    """The column of the model with the dates that the report draws day by day, written for DAX. None if it draws months or no dates."""
    kinds = gold_columns(plan)
    dates = [name for name in plan["gold"]["by"] if kinds[name] == "date"][:1]
    if not dates or plan["gold"].get("time") == "month":
        return None
    return dax_column(plan, dates[0])


def number_format(plan, measure):
    """Two decimals when the total can have them (a column with decimals, or a division), so that 3.34 is not shown as 3. An approach can want less: in a big amount of money, the cents only make it harder to read."""
    if "count" in measure:
        return "#,0"
    if plan.get("focus"):
        import focus
        digits = focus.digits_of(plan, measure["name"])
        if digits is not None:
            return "#,0" + ("." + "0" * digits if digits else "")
    return "#,0" if whole(measure["sum"], all_columns(plan)) else "#,0.00"


def times_of(plan):
    """The columns that gold takes out of the date because the approach of the plan asks for them, such as the day of the week: {column: (its name in the model, type, how it is worked out, the one that
    puts it in order)}. Without an approach there are none."""
    if not plan.get("focus"):
        return {}
    import focus  # here: it takes the names from this file
    return focus.time_columns(plan)


def label(plan, column):
    """The name people see in the model and the report: 'categoria' -> 'Categoría', 'product_id' -> 'Product id'."""
    if column in (times := times_of(plan)):
        return times[column][0]
    details = all_columns(plan).get(column, {})
    if "label" in details:
        return details["label"]
    original = details.get("original", column)
    return original if re.search(r"[^A-Za-z0-9_]", original) and safe_name(original) == column else column.replace("_", " ").capitalize()  # a column with another name in the plan keeps that one


SIGNS = {ast.Add: "+", ast.Sub: "−", ast.Mult: "×", ast.Div: "÷", ast.Eq: "=", ast.NotEq: "≠", ast.Lt: "<", ast.LtE: "≤", ast.Gt: ">", ast.GtE: "≥", ast.In: "=", ast.NotIn: "≠"}
SAYS = {  # how a total is said. A condition has two ways: of some rows, or with if. In each one: what is compared, a column that has something, and one that is empty
    "en": {"rows": "the rows {}", "only": "{}, only from {}", "if": "{}, {}; if not, {}", "days": "the days from {} to {}", "hours": "the hours from {} to {}", "and": "and", "or": "or", "nor": "nor", "text": "“{}”",
           "of rows": ("with {}", "with {}", "without {}"), "with if": ("if {}", "if there is {}", "if there is no {}")},
    "es": {"rows": "las filas {}", "only": "{}, solo de {}", "if": "{}, {}; si no, {}", "days": "los días de {} a {}", "hours": "las horas de {} a {}", "and": "y", "or": "o", "nor": "ni", "text": "«{}»",
           "of rows": ("con {}", "con {}", "sin {}"), "with if": ("si {}", "si hay {}", "si no hay {}")},
}


def counts_rows(node):
    """If a calculation is 1 if ... else 0: what it adds up is how many rows meet the condition."""
    return isinstance(node, ast.IfExp) and [getattr(one, "value", None) for one in (node.body, node.orelse)] == [1, 0]


def listed(names, word):
    """Several things one after another, with the word before the last one: a, b and c."""
    if word == "o" and re.match(r"«?(h?[oó]|8|11(?!\d))", names[-1], re.IGNORECASE):  # in Spanish, «Otros» or 8 cannot go after an o: it is u
        word = "u"
    return f"{', '.join(names[:-1])} {word} {names[-1]}" if len(names) > 1 else names[0]


def in_words(plan, expression):
    """The calculation of a total as a person says it, in the language of the project, with the names that they see and without code: the rows with Kind = “Lost time”.
    What does not fit in a usual way of saying it goes with if."""
    words = SAYS.get(plan["language"], SAYS["en"])

    def number(value, grouped=True):
        text = format(decimal.Decimal(repr(value)), ",f" if grouped else "f")
        return text.translate(str.maketrans(",.", ".,")) if plan["language"] == "es" else text

    def side(node):
        """One side of a comparison. Its numbers go without thousands: they can be a year, or a code."""
        if isinstance(node, ast.Constant):
            return words["text"].format(node.value) if isinstance(node.value, str) else number(node.value, grouped=False)
        if isinstance(node, ast.UnaryOp) and isinstance(node.operand, ast.Constant):
            return "−" + side(node.operand)
        return f"({value(node)})" if isinstance(node, (ast.IfExp, ast.Call)) else value(node)

    def condition(node, way):
        if isinstance(node, ast.BoolOp):
            return listed([f"({condition(one, way)})" if isinstance(one, ast.BoolOp) else condition(one, way) for one in node.values], words["and" if isinstance(node.op, ast.And) else "or"])
        (compared, there, empty), op, right = words[way], node.ops[0], node.comparators[0]
        if isinstance(op, (ast.Is, ast.IsNot)):
            return (empty if isinstance(op, ast.Is) else there).format(label(plan, node.left.id))
        other = listed([side(one) for one in right.elts], words["nor" if isinstance(op, ast.NotIn) else "or"]) if isinstance(op, (ast.In, ast.NotIn)) else side(right)
        return compared.format(f"{side(node.left)} {SIGNS[type(op)]} {other}")

    def strength(node):
        """How well a part holds together. What is looser than the sign beside it goes in parentheses."""
        return (2 if isinstance(node.op, (ast.Mult, ast.Div)) else 1) if isinstance(node, ast.BinOp) else 3 if isinstance(node, (ast.Name, ast.Constant)) else 0

    def value(node, together=False):
        """together: it is about all the rows at once, as when it is alone, or added to something. Inside a product, or of a condition, it is about each row, and then it cannot be said that it is some rows."""
        if isinstance(node, ast.BinOp):
            level, still = strength(node), together and strength(node) == 1
            sides = [value(one, still) if strength(one) > level or strength(one) == level and one is node.left else f"({value(one, still)})" for one in (node.left, node.right)]
            return f"{sides[0]} {SIGNS[type(node.op)]} {sides[1]}"
        if isinstance(node, ast.UnaryOp):
            return f"−{value(node.operand)}" if strength(node.operand) == 3 else f"−({value(node.operand, together)})"
        if isinstance(node, ast.Constant):
            return number(node.value)
        if isinstance(node, ast.Name):
            return label(plan, node.id)
        if isinstance(node, ast.Call):
            return words[node.func.id].format(*(label(plan, one.id) for one in node.args))
        rows = words["rows"].format(condition(node.test, "of rows"))
        if together and counts_rows(node):
            return rows
        if together and getattr(node.orelse, "value", None) == 0 and not isinstance(node.body, ast.Constant) and not any(isinstance(one, ast.IfExp) for one in ast.walk(node.body)):
            return words["only"].format(value(node.body), rows)
        return words["if"].format(condition(node.test, "with if"), f"({value(node.body)})" if isinstance(node.body, ast.IfExp) else value(node.body), value(node.orelse))

    return value(parse(expression, all_columns(plan)), together=True)


META = '# METADATA ********************\n\n# META {\n# META   "language": "python",\n# META   "language_group": "synapse_pyspark"\n# META }\n'


def notebook_file(cells, *before):
    """A notebook in the format Fabric keeps in Git. The empty line after each marker matters: without it the code is lost."""
    start = '# Fabric notebook source\n\n# METADATA ********************\n\n# META {\n# META   "kernel_info": {\n# META     "name": "synapse_pyspark"\n# META   },\n# META   "dependencies": {}\n# META }\n'
    return "\n".join([start, *before, *(f"# CELL ********************\n\n{cell.strip()}\n\n{META}" for cell in cells)])


def notebook(plan, layer, cells, text=None, parameters=""):
    title, usual = TEXTS[plan["language"]][layer]
    text = (text or usual).replace("\n", "\n# ")
    return notebook_file([START.replace("%s", layer), *cells, END % layer], f"# MARKDOWN ********************\n\n# # {title}\n# \n# {text}\n",
                         f'# PARAMETERS CELL ********************\n\nlakehouse = "{plan["names"]["lakehouse"]}"{parameters}\n\n{META}')


def m_text(query):
    """A Power Query query inside a notebook, with its lines, so that it can be read."""
    return json.dumps(query, ensure_ascii=False) if "'''" in query or "\\" in query or query.endswith("'") else f"'''\n{query}\n'''"


def bronze_notebook(plan, sources):
    schema = plan["layers"]["bronze"]
    cells, read = [f'''
def save(data, name, origin):
    """Save the rows as they came, with their origin and the moment they were loaded."""
    data.withColumn("_source", F.lit(origin)).withColumn("_loaded_at", F.current_timestamp()).write.format("delta").mode("overwrite").option("overwriteSchema", True).save(f"{{base}}/Tables/{schema}/{{name}}")
    checks[name] = {{"rows": spark.read.format("delta").load(f"{{base}}/Tables/{schema}/{{name}}").count()}}
'''], f'''
def read_csv(file, delimiter, header, names):
    data = spark.read.option("header", True).option("sep", delimiter).option("multiLine", True).option("quote", '"').option("escape", '"').csv(f"{{base}}/Files/landing/{{file}}")
    found = [name.replace("\\ufeff", "").strip() for name in data.columns]
    assert found == header, f"The columns of {{file}} have changed: {{found}}"
    return data.toDF(*names)
'''
    if plan["source"] in ("file", "web"):
        cells.append(read)
    if plan["source"] == "connection":
        cells += [f'''
# The connection {plan["connection"]["name"]}: Fabric keeps its address and its sign-in
connection = "{plan["connection"]["id"]}"


{ASK}
''', f'''
TIDY = \'\'\'
{TIDY}
\'\'\'


def load(name, query, columns, origin):
    """Bring the rows of a query, and ask the source how many there are and how many have something that cannot be read."""
    document = "section Load; " + TIDY + " source = " + query + "; data = Tidy(source); "
    rows = ask(document + "shared answer = data;")
    rows = rows.select(*[F.col(f"`{{old}}`").cast("timestamp" if kind == "timestamp_ntz" else kind).alias(columns[old]) for old, kind in rows.dtypes if old in columns])
    assert len(rows.columns) == len(columns), f"The columns of {{origin}} have changed: {{rows.columns}}"
    save(rows, name, origin)
    count = ask(document + "shared answer = #table(type table [rows = Int64.Type, wrong = Int64.Type], {{{{Table.RowCount(source), Table.RowCount(Table.SelectRowsWithErrors(data))}}}});").first()
    checks[name] |= {{"in_the_source": count["rows"], "with_errors": count["wrong"]}}
''']
    for name, spec in plan["tables"].items():
        if plan["source"] == "connection":
            columns = {column["original"]: new for new, column in spec["columns"].items()}
            cells.append(f"query = {m_text(spec['query'])}\nload(\"{name}\", query, {json.dumps(columns, ensure_ascii=False)}, {json.dumps(spec['from'], ensure_ascii=False)})")
            continue
        source, names = sources[name], json.dumps(list(spec["columns"]))
        if plan["source"] == "fabric":
            cells.append(f'''
data = spark.read.format("delta").load("{source["path"]}")
save(data.select(*[F.col(f"`{{old}}`").alias(new) for old, new in {json.dumps([[column["original"], new] for new, column in spec["columns"].items()], ensure_ascii=False)}]), "{name}", {json.dumps(spec["from"], ensure_ascii=False)})
''')
            continue
        if plan["source"] == "web":
            cells.append(f'''
import urllib.request

request = urllib.request.Request({json.dumps(spec["from"])}, headers={{"User-Agent": "fabric-starter"}})
with urllib.request.urlopen(request, timeout=60) as answer, open("/tmp/{source["file"]}", "w", encoding="utf-8", newline="") as file:
    file.write(answer.read().decode("{source["encoding"]}"))
notebookutils.fs.cp("file:/tmp/{source["file"]}", f"{{base}}/Files/landing/{source["file"]}")
''')
        header = json.dumps([column["original"] for column in spec["columns"].values()], ensure_ascii=False)
        cells.append(f'save(read_csv("{source["file"]}", {json.dumps(source["delimiter"])}, {header}, {names}), "{name}", {json.dumps(source["file"])})')
    return notebook(plan, "bronze", cells)


def silver_notebook(plan):
    layers = plan["layers"]
    cells = [f'''
from pyspark.sql.window import Window


def convert(name, was, type, decimal=".", format=None):
    """Turn a text into its type. What cannot be read stays empty, and it is counted below."""
    column = F.col(name)
    if was != "string":
        return column.cast({{"integer": "bigint", "decimal": "double", "date": "date", "datetime": "timestamp", "text": "string"}}[type])
    if type in ("integer", "decimal"):
        thousands = "," if decimal == "." else "."
        text = F.regexp_replace(column, r"[\\s€$£%\\u00a0\\u202f]", "")
        decimals = rf"([{{decimal}}]\\d+)?" if type == "decimal" else ""
        valid = text.rlike(rf"^-?(\\d+|\\d{{{{1,3}}}}([{{thousands}}]\\d{{{{3}}}})+){{decimals}}$")
        return F.when(valid, F.translate(text, decimal + thousands, ".")).cast("bigint" if type == "integer" else "double")
    if type in ("date", "datetime"):
        moment = F.try_to_timestamp(column, F.lit(format))
        return moment.cast("date") if type == "date" else moment
    return column


def clean(name, key, required, columns):
    raw = spark.read.format("delta").load(f"{{base}}/Tables/{layers["bronze"]}/{{name}}").select(*columns)
    was = dict(raw.dtypes)
    text = raw.select(*[F.col(column) if was[column] != "string" else F.expr(f"nullif(regexp_replace(`{{column}}`, '^[\\\\\\\\s\\\\\\\\u00a0\\\\\\\\u202f]+|[\\\\\\\\s\\\\\\\\u00a0\\\\\\\\u202f]+$', ''), '')").alias(column) for column in columns])
    written = text.dropna(how="all")
    order = Window.partitionBy(*(key or columns)).orderBy(*[F.col(column).desc_nulls_last() for column in columns])
    unique = written.withColumn("_n", F.row_number().over(order)).filter("_n = 1").drop("_n")
    needed = [*key, *required]  # without its key a row cannot be found again: it goes, as in the loads of only what is new
    full = unique.dropna(subset=needed) if needed else unique
    typed = full.select(*[convert(column, was[column], **spec).alias(column) for column, spec in columns.items()])
    typed.write.format("delta").mode("overwrite").option("overwriteSchema", True).save(f"{{base}}/Tables/{layers["silver"]}/{{name}}")
    saved = spark.read.format("delta").load(f"{{base}}/Tables/{layers["silver"]}/{{name}}")
    read, with_data, kept, rows = raw.count(), written.count(), unique.count(), saved.count()
    filled = full.select(*[F.count(column).alias(column) for column in columns]).first().asDict()
    readable = saved.select(*[F.count(column).alias(column) for column in columns]).first().asDict()
    checks[name] = {{
        "rows_read": read,
        "repeated_removed": with_data - kept,
        "of_them_same_key_but_different": written.distinct().count() - kept,
        "empty_removed": read - with_data + kept - rows,
        "rows_saved": rows,
        "values_not_readable": {{column: filled[column] - readable[column] for column in columns if filled[column] != readable[column]}},
    }}
''']
    for name, spec in plan["tables"].items():
        columns = ",\n".join(f'    "{column}": {json.dumps({field: value for field, value in details.items() if field in ("type", "decimal", "format")})}' for column, details in spec["columns"].items())
        cells.append(f'clean("{name}", key={json.dumps(spec["key"])}, required={json.dumps(spec["required"])}, columns={{\n{columns},\n}})')
    if cell := named_cell(plan):
        cells.insert(1, cell)
    return notebook(plan, "silver", cells)


def measure_column(plan, measure):
    return f"{TEXTS[plan['language']]['total']}_{safe_name(measure['name'])}"


def gold_columns(plan):
    """The columns of the gold table, in order: name -> type."""
    columns = all_columns(plan)
    result = {name: columns[name]["type"].replace("datetime", "date") for name in plan["gold"]["by"]}
    if any(kind == "date" for kind in result.values()):
        result[TEXTS[plan["language"]]["month"]] = "text"
        result |= {name: kind for name, (_, kind, _, _) in times_of(plan).items()}
    return result | {column: "integer" if "count" in measure else "decimal" for column, measure in totals_of(plan).items()}


def totals_of(plan):
    """The columns of gold with a total, and the total of each one."""
    return {measure_column(plan, measure): measure for measure in plan["gold"]["measures"]}


def groups_of(plan):
    """The columns of gold that are not a total, name -> type: the rows can be shared out by them. The ones that only put another one in order are not here, nor the month as a date: the month is already there."""
    times = times_of(plan)
    apart = {number for _, _, _, number in times.values()} | {name for name, (_, kind, _, _) in times.items() if kind == "date"}
    return {name: kind for name, kind in gold_columns(plan).items() if name not in totals_of(plan) and name not in apart}


def to_hide(plan, name):
    """The column of gold that has to be hidden for a role not to see something: a total, by its name, or a column. None if there is nothing with that name."""
    return next((column for column, measure in totals_of(plan).items() if measure["name"] == name), name if name in groups_of(plan) else None)


def rules_in_model(plan):
    """The part of the rules that goes inside the model: its roles, and what its table, its columns and its totals are. With only what there is, and nothing if there is none.
    The descriptions of the items are not in it. It is the same for what is wanted (the plan) and for what is there (state.json).
    A list of people (by_person) is one role, and "list" is the table that says what each one sees. Where its file is stays out: that is not of the model."""
    def kept(about, kind):
        return about if isinstance(about, kind) else kind()

    rules = kept(plan.get("rules"), dict)
    roles = [{"name": role.get("name"), "column": role.get("column"), "values": role.get("values") or [], "hide": role.get("hide") or [], **({"list": role["list"]} if role.get("list") else {})} for role in kept(rules.get("roles"), list) if isinstance(role, dict)]
    if one := kept(rules.get("by_person"), dict):
        roles.append({"name": one.get("role"), "column": one.get("column"), "values": [], "hide": [], "list": one.get("table")})
    texts = {part: {name: text for name, text in about.items() if text} if isinstance(about, dict) else about for part, about in kept(rules.get("describe"), dict).items() if part != "items"}
    found = {"roles": roles, "describe": {part: about for part, about in texts.items() if about}}
    return {part: about for part, about in found.items() if about}


def gold_place(plan, destination):
    """The lines that open the place of the gold table, the ones that write it and the one that reads it."""
    schema, name, inside = plan["layers"]["gold"], plan["gold"]["table"], destination["type"]
    if inside == "Lakehouse":
        root = f'f"{{base}}/Tables/{schema}"' if destination["ours"] else f'"abfss://{destination["workspace_id"]}@onelake.dfs.fabric.microsoft.com/{destination["id"]}/Tables/{schema}"'
        return (f'gold = {root}',
                f'table.write.format("delta").mode("overwrite").option("overwriteSchema", True).save(f"{{gold}}/{name}")', f'spark.read.format("delta").load(f"{{gold}}/{name}")')
    start = f"""url = "{destination["url"]}"\n{SQL}\n\n\nif sql("SELECT SCHEMA_ID('{schema}')") is None:\n    sql("CREATE SCHEMA {schema}")"""
    table = f'options(url=url, accessToken=sign_in(), driver=driver, dbtable="{schema}.{name}")'
    if inside == "Warehouse":
        start = "import com.microsoft.spark.fabric\n\n" + start
        return start, f'table.write.mode("overwrite").synapsesql("{destination["name"]}.{schema}.{name}")', f'spark.read.format("jdbc").{table}.load()'
    start += f'''


def save(table):
    """Empty the table and fill it again. A table deleted and created again leaves the report without it for some minutes:
    the copy that the report reads starts from the beginning. That is only done when the columns are not the same ones."""
    place = dict(url=url, accessToken=sign_in(), driver=driver, dbtable="{schema}.{name}")
    there = sql("SELECT OBJECT_ID('{schema}.{name}')") is not None
    columns = lambda frame: [(field.name, field.dataType) for field in frame.schema.fields]
    same = there and columns(spark.read.format("jdbc").options(**place).load()) == columns(table)
    if same:
        table = table.cache()
        table.count()  # worked out before emptying the old one
        sql("DELETE FROM {schema}.{name}")
    table.write.format("jdbc").options(**place).mode("append" if same else "overwrite").save()'''
    return start, "save(table)", f'spark.read.format("jdbc").{table}.load()'


def gold_parts(plan):
    """What every gold notebook has: the cells that read silver and join the tables into `data`, the groups and the totals."""
    gold, layers, texts, columns = plan["gold"], plan["layers"], TEXTS[plan["language"]], all_columns(plan)
    trees = {measure["name"]: parse(measure["sum"], columns) for measure in gold["measures"] if "sum" in measure}
    used = set(gold["by"]) | {name for measure in gold["measures"] if "sum" in measure for name in columns_in(measure["sum"], columns)}
    kept = {name for name, choice in plan.get("incremental", {}).get("tables", {}).items() if choice.get("silver") == "history"}  # silver keeps every version: see changes.py
    now = '.filter("_current")' if gold["main"] in kept else ""
    cells = [f'data = spark.read.format("delta").load(f"{{base}}/Tables/{layers["silver"]}/{gold["main"]}"){now}\nrows = data.count()\nchecks["rows_read"] = rows\nchecks["without_match"] = {{}}']
    main = plan["tables"][gold["main"]]["columns"]
    date = next((name for name in gold["by"] if columns[name]["type"] in ("date", "datetime") and name in main), None)
    have = set(main)  # the columns already in data: a column comes from the first table that has it
    for join in gold["joins"]:
        needed = used | {other["main_column"] for other in gold["joins"] if other.get("from") == join["table"]}  # and the column that leads to the next table
        wanted = [name for name in plan["tables"][join["table"]]["columns"] if name in needed and name not in have and name != join["lookup_column"]]
        have |= set(wanted)
        if join["table"] in kept and date:
            cells.append(f'''
from pyspark.sql.window import Window

# {join["table"]} keeps the history of its rows: each row of {gold["main"]} goes with the version that was valid on its {date}. The first version of each one, since always
other = spark.read.format("delta").load(f"{{base}}/Tables/{layers["silver"]}/{join["table"]}")
first = F.min("_valid_from").over(Window.partitionBy("{join["lookup_column"]}"))
other = other.select(F.col("{join["lookup_column"]}").alias("_key"), {"".join(f'"{name}", ' for name in wanted)}F.when(F.col("_valid_from") == first, F.lit(None).cast("date")).otherwise(F.to_date("_valid_from")).alias("_since"),
                     F.to_date("_valid_to").alias("_until"), F.lit(True).alias("_found"))
day = F.to_date(F.col("{date}"))
fits = F.when(day.isNull(), F.col("_until").isNull()).otherwise((F.col("_since").isNull() | (day >= F.col("_since"))) & (F.col("_until").isNull() | (day < F.col("_until"))))
data = data.join(other, (F.col("{join["main_column"]}") == F.col("_key")) & fits, "left").drop("_key", "_since", "_until")
checks["without_match"]["{join["table"]}"] = data.filter("_found is null").count()
data = data.drop("_found")
''')
            continue
        current = '.filter("_current")' if join["table"] in kept else ""
        cells.append(f'''
other = spark.read.format("delta").load(f"{{base}}/Tables/{layers["silver"]}/{join["table"]}"){current}
other = other.select(F.col("{join["lookup_column"]}").alias("{join["main_column"]}"), {"".join(f'"{name}", ' for name in wanted)}F.lit(True).alias("_found"))
data = data.join(other, "{join["main_column"]}", "left")
checks["without_match"]["{join["table"]}"] = data.filter("_found is null").count()
data = data.drop("_found")
''')
    def sql(name):
        kind = columns[name]["type"]
        if kind in ("date", "datetime"):
            return f"to_date(`{name}`)"
        return f"coalesce(`{name}`, '{texts['none']}')" if kind == "text" else f"`{name}`"
    groups = [(name, sql(name)) for name in gold["by"]]
    if date := next((name for name in gold["by"] if columns[name]["type"] in ("date", "datetime")), None):
        groups.append((texts["month"], f"date_format(`{date}`, 'yyyy-MM')"))
        groups += [(name, how) for name, (_, _, how, _) in times_of(plan).items()]
    sums = [(measure_column(plan, measure), to_sql(trees[measure["name"]]) if "sum" in measure else "1") for measure in gold["measures"]]
    return cells, groups, sums


def expr_of(sql):
    """How a notebook gives Spark a piece of SQL: as a text of Python, which can have quotes and \\ inside."""
    return f"F.expr({json.dumps(sql, ensure_ascii=False)})"


def gold_notebook(plan, destination):
    start, save, saved = gold_place(plan, destination)
    cells, groups, sums = gold_parts(plan)
    cells = [start, *cells]
    cells.append("\n".join([
        "table = data.groupBy(", *[f'    F.expr("{expression}").alias("{name}"),' for name, expression in groups], ").agg(",
        *[f'    F.sum({expr_of(expression)}).alias("{name}"),' for name, expression in sums], ")",
        save]))
    before = ", ".join(f'F.sum({expr_of(expression)}).alias("{name}")' for name, expression in sums)
    after = ", ".join(f'F.sum("{name}").alias("{name}")' for name, _ in sums)
    cells.append(f'''
saved = {saved}
checks["rows_added_by_the_joins"] = data.count() - rows
checks["rows_saved"] = saved.count()
checks["totals_in_silver"] = data.agg({before}).first().asDict()
checks["totals_in_gold"] = saved.agg({after}).first().asDict()
''')
    return notebook(plan, "gold", cells)


def worked_out(plan, text):
    """If a gold notebook works out each total as the plan says, {its column: (the one of silver, the one of gold)}. It has the formula twice: to check the table, and to make it, which in new-data is in SUMS."""
    found = {}
    for column, formula in gold_parts(plan)[2]:
        times = text.count(f'F.sum({expr_of(formula)}).alias("{column}")')
        found[column] = (times > 0, times > 1 or json.dumps([column, formula], ensure_ascii=False) in text)
    return found


COPIES = {  # how a copy calls each kind of source: the type of its table, and the one of its connection
    "SqlServer": ("SqlServerTable", "SqlServer"), "AzureSql": ("AzureSqlTable", "AzureSqlDatabase")}


def arrives_as(column):
    """The type that a column has in bronze when a copy brings it. A text with a number or a date written in it stays as it is: silver reads it."""
    kind = "text" if "decimal" in column or "format" in column else column["type"]
    return dict(zip(("type", "physicalType"), {"integer": ("Int64", "long"), "decimal": ("Double", "double"), "date": ("DateTime", "timestamp"), "datetime": ("DateTime", "timestamp")}.get(kind, ("String", "string"))))


def copy_job(plan, state):
    """A Copy job: one table after another, whole, from the connection to bronze."""
    first = next(iter(plan["tables"].values()))["opens"]
    table_type, connection_type = COPIES[first["kind"]]
    activities = [{"id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"{plan['project']}/{name}")), "properties": {
        "source": {"datasetSettings": {field: spec["opens"][field] for field in ("schema", "table")}},
        "destination": {"writeBehavior": "Overwrite", "datasetSettings": {"schema": plan["layers"]["bronze"], "table": name}},
        "translator": {"type": "TabularTranslator", "mappings": [{"source": {"name": column["original"]}, "destination": {"name": new, **arrives_as(column)}} for new, column in spec["columns"].items()]},
        "typeConversionSettings": {"typeConversion": {"allowDataTruncation": True, "treatBooleanAsNumber": False}}}} for name, spec in plan["tables"].items()]
    return {"properties": {"jobMode": "Batch",
                           "source": {"type": table_type, "connectionSettings": {"type": connection_type, "typeProperties": {"database": first["database"]}, "externalReferences": {"connection": plan["connection"]["id"]}}},
                           "destination": {"type": "LakehouseTable", "connectionSettings": {"type": "Lakehouse", "typeProperties": {"workspaceId": state["workspace_id"], "artifactId": state["items"]["lakehouse"], "rootFolder": "Tables"}}},
                           "policy": {"timeout": "0.12:00:00"}}, "activities": activities}


def dataflow(plan, state, clusters):
    """A Dataflow Gen2: for each table, the query that opens it and the steps that leave it as bronze keeps it, and where it is written.

    clusters: what Fabric calls the place of each connection. A dataflow asks for it together with the id of the connection.
    """
    schema, metadata, shared = plan["layers"]["bronze"], {}, []
    helpers = TIDY.split("\nTidy = ")
    shared += [f"shared {helpers[0]}", f"shared Tidy = {helpers[1]}"]
    metadata |= {"AsText": {"loadEnabled": False, "isHidden": True}, "Tidy": {"loadEnabled": False, "isHidden": True}}
    for name, spec in plan["tables"].items():  # its name goes with quotes: a table can be called "type", and that is a word of the language
        lines = spec["query"].strip().split("\n")
        steps, last = (lines[1:-2], lines[-1].strip()) if lines[0] == "let" and lines[-2] == "in" else (["    Source = " + spec["query"].strip()], "Source")
        old = ", ".join(m_value(column["original"]) for column in spec["columns"].values())
        new = ", ".join(f"{{{m_value(column['original'])}, {m_value(name_now)}}}" for name_now, column in spec["columns"].items() if column["original"] != name_now)
        steps = "\n".join(steps) + f""",
    Tidied = Tidy({last}),
    Chosen = Table.SelectColumns(Tidied, {{{old}}}),
    Renamed = Table.RenameColumns(Chosen, {{{new}}}),
    WithSource = Table.AddColumn(Renamed, "_source", each {m_value(spec["from"])}, type text),
    WithMoment = Table.AddColumn(WithSource, "_loaded_at", each DateTimeZone.RemoveZone(DateTimeZone.FixedUtcNow()), type datetime)"""
        shared.append(f"""[DataDestinations = {{[Definition = [Kind = "Reference", QueryName = "{name}_DataDestination", IsNewTarget = true], Settings = [Kind = "Automatic", TypeSettings = [Kind = "Table"]]]}}]
shared #{m_value(name)} = let
{steps}
in
    WithMoment;""")
        shared.append(f"""shared #{m_value(name + "_DataDestination")} = let
    Pattern = Lakehouse.Contents([HierarchicalNavigation = true, CreateNavigationProperties = false, EnableFolding = false]),
    Navigation_1 = Pattern{{[workspaceId = "{state["workspace_id"]}"]}}[Data],
    Navigation_2 = Navigation_1{{[lakehouseId = "{state["items"]["lakehouse"]}"]}}[Data],
    Navigation_3 = Navigation_2{{[Id = "{schema}", ItemKind = "Schema"]}}[Data],
    TableNavigation = Navigation_3{{[Id = "{name}", ItemKind = "Table"]}}?[Data]?
in
    TableNavigation;""")
        metadata |= {name: {"loadEnabled": True}, f"{name}_DataDestination": {"loadEnabled": False, "isHidden": True}}
    identity = lambda text: str(uuid.uuid5(uuid.NAMESPACE_URL, f"{plan['project']}/{text}"))
    connections = [(plan["connection"], plan["connection"]["type"], plan["connection"]["path"]), (plan["second_connection"], "Lakehouse", "Lakehouse")]
    about = {"formatVersion": "202502", "computeEngineSettings": {}, "name": plan["names"]["dataflow"], "queryGroups": [], "documentLocale": "en-US", **({"gatewayObjectId": plan["connection"]["gateway"]} if plan["connection"].get("gateway") else {}),
             "queriesMetadata": {name: {"queryId": identity(name), "queryName": name, **details} for name, details in metadata.items()},
             "connections": [{"path": path, "kind": kind, "connectionId": json.dumps({"ClusterId": clusters[one["id"]], "DatasourceId": one["id"]})} for one, kind, path in connections],
             "fastCombine": False, "allowNativeQueries": True}
    return about, "section Section1;\n" + "\n".join(shared) + "\n"


def pipeline(plan, state, with_notebooks):
    """The copies, if the plan uses them, and then the notebooks one after the other. The one of the star goes last, if there is a star: see star.py."""
    policy = {"timeout": "0.01:00:00", "retry": 1, "retryIntervalInSeconds": 30, "secureOutput": False, "secureInput": False}
    activities, before = [], []

    def lakehouse(workspace_id, lakehouse_id, root):
        return {"name": plan["names"]["lakehouse"], "properties": {"annotations": [], "type": "Lakehouse", "typeProperties": {"workspaceId": workspace_id, "artifactId": lakehouse_id, "rootFolder": root}}}

    if plan["load"] == "copyjob":
        activities.append({"name": "Copy job", "type": "InvokeCopyJob", "dependsOn": [], "policy": policy, "typeProperties": {"workspaceId": state["workspace_id"], "copyJobId": state["items"]["copy_job"]}, "externalReferences": {"connection": plan["second_connection"]["id"]}})
        before.append("Copy job")
    if plan["load"] == "dataflow":
        activities.append({"name": "Dataflow", "type": "RefreshDataflow", "dependsOn": [], "policy": policy, "typeProperties": {"workspaceId": state["workspace_id"], "dataflowId": state["items"]["dataflow"], "notifyOption": "NoNotification", "dataflowType": "DataflowFabric"}})
        before.append("Dataflow")
    if plan["load"] == "copy":
        for name, spec in plan["tables"].items():
            source = state["sources"].get(name)
            if plan["source"] == "connection":
                opens = spec["opens"]
                where = {field: opens[field] for field in ("database", "schema", "table")}
                data = {"type": opens["kind"] + "Source", "datasetSettings": {"annotations": [], "type": COPIES[opens["kind"]][0], "schema": [], "typeProperties": where, "externalReferences": {"connection": plan["connection"]["id"]}}}
            elif plan["source"] == "fabric":
                data = {"type": "LakehouseTableSource", "datasetSettings": {"annotations": [], "type": "LakehouseTable", "schema": [], "typeProperties": dict(zip(("table", "schema"), reversed(source["table"].split("/")))), "linkedService": lakehouse(source["workspace_id"], source["lakehouse_id"], "Tables")}}
            else:
                data = {"type": "DelimitedTextSource", "storeSettings": {"type": "LakehouseReadSettings", "recursive": False, "enablePartitionDiscovery": False}, "formatSettings": {"type": "DelimitedTextReadSettings"},
                        "datasetSettings": {"annotations": [], "type": "DelimitedText", "schema": [], "typeProperties": {"location": {"type": "LakehouseLocation", "fileName": source["file"], "folderPath": "landing"}, "columnDelimiter": source["delimiter"], "encodingName": "UTF-8", "quoteChar": "\"", "escapeChar": "\"", "firstRowAsHeader": True},
                                            "linkedService": lakehouse(state["workspace_id"], state["items"]["lakehouse"], "Files")}}
            data["additionalColumns"] = [{"name": "_source", "value": source["file"] if plan["source"] == "file" else spec["from"]}, {"name": "_loaded_at", "value": {"value": "@utcnow()", "type": "Expression"}}]
            mappings = [{"source": {"name": old, **({"type": "String"} if plan["source"] == "file" else {})}, "sink": {"name": new, **(arrives_as(spec["columns"][new]) if plan["source"] == "connection" and new in spec["columns"] else {"type": "String", "physicalType": "string"})}} for old, new in [*((column["original"], new) for new, column in spec["columns"].items()), ("_source", "_source"), ("_loaded_at", "_loaded_at")]]
            activities.append({"name": f"Copy {name}"[:55], "type": "Copy", "dependsOn": [], "policy": policy, "typeProperties": {
                "source": data, "enableStaging": False,
                "sink": {"type": "LakehouseTableSink", "tableActionOption": "Overwrite", "datasetSettings": {"annotations": [], "type": "LakehouseTable", "schema": [], "typeProperties": {"schema": plan["layers"]["bronze"], "table": name}, "linkedService": lakehouse(state["workspace_id"], state["items"]["lakehouse"], "Tables")}},
                "translator": {"type": "TabularTranslator", "mappings": mappings, "typeConversion": True, "typeConversionSettings": {"allowDataTruncation": True, "treatBooleanAsNumber": False}}}})
            before.append(activities[-1]["name"])
    for layer in ("bronze", "silver", "gold", "star") if with_notebooks else ():
        if f"{layer}_notebook" in state["items"]:
            activities.append({"name": layer.capitalize(), "type": "TridentNotebook", "dependsOn": [{"activity": name, "dependencyConditions": ["Succeeded"]} for name in before], "policy": policy, "typeProperties": {"notebookId": state["items"][f"{layer}_notebook"], "workspaceId": state["workspace_id"]}})
            before = [layer.capitalize()]
    return {"properties": {"activities": activities, "concurrency": 1}}  # pressed twice, the second run waits for the first


def model(plan, state, folder):
    """A Direct Lake model on the gold table: it reads the table where it is, without another copy. If the plan has rules, with its roles, and with what each thing is."""
    def about(what, tab=""):
        """What something is, for the people who use the model. It goes just above it."""
        return [f"{tab}/// {line}".rstrip() for line in (what or "").strip().splitlines()]

    name = plan["gold"]["table"]
    table = quote(name)  # always with quotes: it can be a reserved word, such as order
    rules, measures, times = rules_in_model(plan), totals_of(plan), times_of(plan)
    texts = {"table": "", "columns": {}, "measures": {}} | rules.get("describe", {})
    lines = [*about(texts["table"]), f"table {table}", f"\tsourceLineageTag: [{plan['layers']['gold']}].[{name}]", ""]  # with these tags, the page of the model knows that they are the table and the columns of gold
    for column, measure in measures.items():
        lines += [*about(texts["measures"].get(measure["name"]), "\t"), f"\tmeasure {quote(measure['name'])} = SUM({table}[{column}])", f"\t\tformatString: {number_format(plan, measure)}", ""]
    if plan.get("focus"):  # the KPIs of its approach, and the texts of its report that change with the data
        import focus_page
        for one in focus_page.measures(plan, state.get("days")):
            lines += [*about(one["about"], "\t"), f"\tmeasure {quote(one['name'])} =", *(f"\t\t\t{line}" for line in one["formula"].splitlines()), *([f"\t\tformatString: {one['format']}"] if one["format"] else []), *(["\t\tisHidden"] if one["hidden"] else []), f"\t\tdisplayFolder: {one['folder']}", ""]
    numbers = {number for _, _, _, number in times.values()}  # the ones that only put another column in order: nobody has to see them
    for column, kind in gold_columns(plan).items():
        hidden, sort = column in measures, times[column][3] if column in times else None
        lines += [*about(texts["columns"].get(column), "\t"), f"\tcolumn {column if hidden else quote(label(plan, column))}", f"\t\tdataType: {TYPES[kind]}", *(["\t\tisHidden"] if hidden or column in numbers else []), *([f"\t\tformatString: {'mmm yyyy' if column in times else 'Short Date'}"] if kind == "date" else []), "\t\tsummarizeBy: none", f"\t\tsourceLineageTag: {column}", f"\t\tsourceColumn: {column}", *([f"\t\tsortByColumn: {quote(label(plan, sort))}"] if sort else []), ""]
    lines += [f"\tpartition {table} = entity", "\t\tmode: directLake", "\t\tsource", f"\t\t\tentityName: {name}", f"\t\t\tschemaName: {plan['layers']['gold']}", "\t\t\texpressionSource: OneLake", ""]
    write(folder / "definition.pbism", {"version": "4.2", "settings": {}})
    write(folder / "definition/database.tmdl", "database\n\tcompatibilityLevel: 1604\n")
    culture = TEXTS[plan["language"]]["culture"]
    own = f"\tsourceQueryCulture: {culture}\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n"  # Power BI writes them in every model. Without them, the TMDL view of its page says that there are pending changes, and it applies nothing
    people = [role["list"] for role in rules.get("roles", []) if role.get("list")]
    if [one for one in people if f"{plan['layers']['gold']}.{one}" not in state.get("tables", [])]:  # a project that is built again: with a table that is not there, the model would give an error to everybody
        from fabric import stop
        stop("the rules of the plan look at a list of people, and its table is not in Fabric yet. Do apply, of the data-rules guide (/fabric-starter:data-rules): it saves the list, and makes the model with its rule. Then, go on with the step report.")
    write(folder / "definition/model.tmdl", f"model Model\n\tculture: {culture}\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n{own}\n" + "".join(f"ref table {quote(one)}\n" for one in (name, *people)) + "".join(f"ref role {quote(role['name'])}\n" for role in rules.get("roles", [])))
    write(folder / "definition/expressions.tmdl", f'expression OneLake =\n\t\tlet\n\t\t    Source = AzureStorage.DataLake("https://onelake.dfs.fabric.microsoft.com/{state["workspace_id"]}/{state["destination"]["id"]}", [HierarchicalNavigation=true])\n\t\tin\n\t\t    Source\n')
    write(folder / f"definition/tables/{name}.tmdl", "\n".join(lines))
    for one in people:
        write(folder / f"definition/tables/{one}.tmdl", list_file(plan, one))
    files = []
    for role in rules.get("roles", []):
        files.append(safe_name(role["name"]))
        again = f"__{len(files)}" if files.count(files[-1]) > 1 else ""  # two roles in another alphabet can have the same safe_name
        write(folder / f"definition/roles/{files[-1]}{again}.tmdl", role_file(plan, role))


def list_file(plan, name):
    """The table of the list of people, in the model: hidden, with nothing to add up. The role that uses it closes it too."""
    lines = [f"table {quote(name)}", "\tisHidden", f"\tsourceLineageTag: [{plan['layers']['gold']}].[{name}]", ""]
    for column in PEOPLE[plan["language"]]:
        lines += [f"\tcolumn {column}", "\t\tdataType: string", "\t\tisHidden", "\t\tsummarizeBy: none", f"\t\tsourceLineageTag: {column}", f"\t\tsourceColumn: {column}", ""]
    return "\n".join([*lines, f"\tpartition {quote(name)} = entity", "\t\tmode: directLake", "\t\tsource", f"\t\t\tentityName: {name}", f"\t\t\tschemaName: {plan['layers']['gold']}", "\t\t\texpressionSource: OneLake", ""])


def role_file(plan, role):
    """A role of the model: the rows that its people see, all of them if it has no column, and what is hidden from them as if it did not exist. Rows and columns go
    in the same role: from two different ones, Power BI gives an error. With a list of people, nobody sees the list: only the rule looks at it."""
    lines = [f"role {quote(role['name'])}", "\tmodelPermission: read", ""]
    if role.get("list"):
        return "\n".join([*lines, f"\ttablePermission {quote(plan['gold']['table'])} = {list_filter(plan, role)}", "", f"\ttablePermission {quote(role['list'])} = FALSE()", ""])
    hidden = dict.fromkeys(to_hide(plan, name) for name in role["hide"])
    if role["column"] or hidden:
        lines += [f"\ttablePermission {quote(plan['gold']['table'])}" + (f" = {dax_filter(plan, role['column'], role['values'])}" if role["column"] else ""), ""]
    for column in hidden:
        lines += [f"\t\tcolumnPermission {quote(name_in_model(plan, column))}", "\t\t\tmetadataPermission: none", ""]
    return "\n".join(lines)


def report_settings(plan):
    """The settings of a report of the project. What can be taken to Excel is in them only if they chose it, with the data-rules guide: it is not a lock, who can ask the model still can."""
    export = (plan.get("rules") or {}).get("export")
    return {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True, "useEnhancedTooltips": True, **({"exportDataMode": EXPORT[export]} if export else {})}


def report(plan, state, folder):
    """One page: the totals, a chart by day or by month and bars for the first two groups. Only what the plan has. With a style, the same page in its colors and its letter, with the name of the project in a band.
    With the approach of an area, the page is the one of that area: see focus_page.py."""
    import style  # here: it takes the groups and the totals from this file

    if plan.get("focus"):
        import focus_page
        return focus_page.report(plan, state, folder)

    look = style.make(plan["style"]) if plan.get("style") else None  # a plan that says nothing gives the usual page
    schema, table, by = SCHEMA + "item/report/", plan["gold"]["table"], TEXTS[plan["language"]]["by"]

    def literal(value):
        return {"expr": {"Literal": {"Value": value}}}

    def text(value):
        return literal("'" + value.replace("'", "''") + "'")

    def color(value):
        return {"solid": {"color": text(value)}}

    def field(kind, name):
        extra = {"active": True} if kind == "Column" else {}
        return {"field": {kind: {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}}, "queryRef": f"{table}.{name}", "nativeQueryRef": name, **extra}

    def put(name, box, body):
        x, y, width, height = box
        order = len(list((folder / "definition/pages/main/visuals").glob("*"))) + 1
        write(folder / f"definition/pages/main/visuals/{name}/visual.json", {"$schema": schema + "definition/visualContainer/2.0.0/schema.json", "name": name, "position": {"x": x, "y": y, "z": order * 1000, "width": width, "height": height, "tabOrder": order * 1000}, "visual": body})

    def visual(name, kind, box, roles, title=None, objects=None, sort=None, by_day=False):
        query = {"queryState": {role: {"projections": fields} for role, fields in roles.items()}}
        if sort:  # the months in their order, and in the groups the highest first
            role, direction = sort
            query["sortDefinition"] = {"sort": [{"field": roles[role][0]["field"], "direction": direction}]}
        body = {"visualType": kind, "query": query, "objects": objects or {axis: [{"properties": {"showAxisTitle": literal("false")}}] for axis in ("categoryAxis", "valueAxis")}, "drillFilterOtherVisuals": True}
        if by_day:  # one point for each day: with a few days, a continuous axis shows hours. With many, it is the better one
            body["objects"]["categoryAxis"][0]["properties"]["axisType"] = literal("'Categorical'")
        if title:
            body["visualContainerObjects"] = {"title": [{"properties": {"show": literal("true"), "text": text(title)}}]}
        elif look:  # who does not see the screen hears the title of each piece. The totals have none
            body["visualContainerObjects"] = {"general": [{"properties": {"altText": text(", ".join(one["nativeQueryRef"] for fields in roles.values() for one in fields))}}]}
        put(name, box, body)

    def strip(name, box, fill, said=None):
        """A rectangle of one color, with a text inside if there is one."""
        every = {"id": "default"}
        letter = {"text": text(said), "fontFamily": text(look["font"]), "fontSize": literal("22D"), "bold": literal("true"), "fontColor": color(look["on_brand"]), "horizontalAlignment": text("left"), "verticalAlignment": text("middle"), "leftMargin": literal(f"{style.EDGE}D")} if said else {}
        put(name, box, {"visualType": "shape", "objects": {
            "shape": [{"properties": {"tileShape": text("rectangle")}}], "outline": [{"properties": {"show": literal("false")}}],
            "fill": [{"properties": {"show": literal("true")}}, {"properties": {"fillColor": color(fill), "transparency": literal("0D")}, "selector": every}],
            **({"text": [{"properties": {"show": literal("true")}}, {"properties": letter, "selector": every}]} if said else {})},
            **({"visualContainerObjects": {"general": [{"properties": {"altText": text(said)}}]}} if said else {}), "drillFilterOtherVisuals": True})

    kinds = gold_columns(plan)
    measures = [measure["name"] for measure in plan["gold"]["measures"]]
    dates = [name for name in plan["gold"]["by"] if kinds[name] == "date"][:1]
    groups = [name for name in plan["gold"]["by"] if kinds[name] != "date"][:2]
    report_reads(state["items"]["model"], folder)
    write(folder / "definition/version.json", {"$schema": schema + "definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    made_with = {"reportVersionAtImport": {"visual": "2.5.0", "report": "3.1.0", "page": "2.3.0"}}
    themes, resources, page = {"baseTheme": {"name": "CY25SU12", **made_with, "type": "SharedResources"}}, {}, {}
    if theme := look and style.theme(look, style.called_as(look, plan)):  # the style that is Power BI as it comes has none
        file = f"{look['id']}-{hashlib.sha256(json.dumps(theme, sort_keys=True).encode('utf-8')).hexdigest()[:8]}.json"  # Power BI keeps each theme by the name of its file: with the same one, it would go on showing the colors of before
        write(folder / "StaticResources/RegisteredResources" / file, theme)
        themes["customTheme"] = {"name": file, **made_with, "type": "RegisteredResources"}
        resources = {"resourcePackages": [{"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY25SU12", "path": "BaseThemes/CY25SU12.json", "type": "BaseTheme"}]},
                                          {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": file, "path": file, "type": "CustomTheme"}]}]}
        page = {"objects": {part: [{"properties": {"color": color(look["page"]), "transparency": literal("0D")}}] for part in ("background", "outspace")}}  # a theme only gives its color to the pages that somebody adds later
    write(folder / "definition/report.json", {"$schema": schema + "definition/report/3.1.0/schema.json", "themeCollection": themes, **resources, "settings": report_settings(plan)})
    write(folder / "definition/pages/pages.json", {"$schema": schema + "definition/pagesMetadata/1.0.0/schema.json", "pageOrder": ["main"], "activePageName": "main"})
    if look:
        places = {}
        for kind, *box in style.places(1, bool(dates), len(groups)):  # all the totals are one piece, that gives each one its card
            places.setdefault(kind, []).append([round(side) for side in box])
        (x, y, width, height), line = places["band"][0], 6 if theme else 2
        strip("band", (x, y, width, height - line), look["brand"], plan["project"])
        strip("band_line", (x, y + height - line, width, line), look["accent"] if theme else look["line"])
    else:
        top = 452 if dates else 188
        places = {"total": [(24, 24, 1232, 140)], "dates": [(24, 188, 1232, 240)], "group": [(24 + 628 * position, top, 1232 if len(groups) == 1 else 604, 696 - top) for position in range(len(groups))]}
    # labelDisplayUnits 1 shows 18,751.90 and not "19K", so the person can compare it with the model
    visual("totals", "cardVisual", places["total"][0], {"Data": [field("Measure", name) for name in measures[:4]]}, objects={"value": [{"properties": {"labelDisplayUnits": literal("1D")}, "selector": {"id": "default"}}]})
    if dates:
        monthly = plan["gold"].get("time") == "month"
        axis = label(plan, TEXTS[plan["language"]]["month"] if monthly else dates[0])
        visual("by_date", "clusteredColumnChart" if monthly else "lineChart", places["dates"][0], {"Category": [field("Column", axis)], "Y": [field("Measure", measures[0])]}, f"{measures[0]} {by} {axis.lower()}", sort=("Category", "Ascending"), by_day=not monthly and (state.get("days") or 1000) <= 31)
    for name, box in zip(groups, places.get("group", [])):
        visual(f"by_{name}", "clusteredBarChart", box, {"Category": [field("Column", label(plan, name))], "Y": [field("Measure", measures[0])]}, f"{measures[0]} {by} {label(plan, name).lower()}", sort=("Y", "Descending"))
    write(folder / "definition/pages/main/page.json", {"$schema": schema + "definition/page/2.0.0/schema.json", "name": "main", "displayName": plan["project"], "displayOption": "FitToPage", "height": 720, "width": 1280, **page})
