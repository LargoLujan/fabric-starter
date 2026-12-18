"""This file does not run on your computer: it runs in Fabric, in a notebook that is deleted at the end.

It opens a connection with Power Query and says what is behind it: the names of the tables or, for one table, its
columns, its types and its counts. Never a value of a row. It uses ask() and TIDY, from definitions.py, and sources.py.
"""
SAMPLE = 20_000
SYSTEM = {"sys", "INFORMATION_SCHEMA", "information_schema", "pg_catalog", "guest", "_rsc", "queryinsights", "db_owner", "db_accessadmin", "db_securityadmin", "db_ddladmin",
          "db_backupoperator", "db_datareader", "db_datawriter", "db_denydatareader", "db_denydatawriter"}  # what the databases keep for themselves
LIST = '''
let
    found = %s,
    names = if found is table then Table.ColumnNames(found) else {},
    inside = if List.Contains(names, "Data") and (try found{0}[Data] is table otherwise false) then "Data"
        else if List.Contains(names, "Content") and (try found{0}[Content] is binary otherwise false) then "Content" else "",
    keys = if inside = "" then {} else List.Distinct(List.Combine(List.Transform(Table.Keys(found), each [Columns]))),
    shown = List.Distinct(keys & List.Intersect({{"Schema", "Item", "workspaceName", "lakehouseName", "warehouseName", "databaseName", "displayName", "Name", "Title", "Id", "Folder Path"}, names})),
    rows = if inside = "" then {} else Table.ToRecords(Table.SelectColumns(Table.FirstN(found, 2000), shown))
in
    Text.FromBinary(Json.FromValue([kind = if found is table then "table" else if found is binary then "binary" else "other", inside = inside, keys = keys, rows = rows]))
'''


def text(expression, document=""):
    """The answer of an expression that gives only one text. An error inside a cell would arrive as an empty one: here it is said."""
    query = f"let outcome = try ({expression}) in #table(type table [answer = text, problem = text], {{{{if outcome[HasError] then null else outcome[Value], if outcome[HasError] then outcome[Error][Message] else null}}}})"
    answer, problem = ask(document + f" shared answer = {query};" if document else query).first()
    if problem:
        raise LookupError(problem)
    return answer


def name_of(row):
    """What people call this table or this file, and its address among the others."""
    if row.get("Folder Path"):
        return row["Name"], row["Folder Path"].rstrip("/") + "/" + row["Name"]
    name = next((row[field] for field in ("Item", "workspaceName", "lakehouseName", "warehouseName", "databaseName", "displayName", "Name", "Title", "Id") if row.get(field)), "")
    return name, f"{row['Schema']}.{name}" if row.get("Schema") and row["Schema"] != name else name


def open_file(steps, name):
    """The step that turns a file into a table, according to its extension or to how it starts."""
    kind, query = name.lower().rsplit(".", 1)[-1], sources.query(steps)
    if kind in ("xlsx", "xlsm", "xls"):
        return ["Excel.Workbook(", ", true)"]
    if kind == "parquet":
        return ["Parquet.Document(", ")"]
    first = text(f'Text.Start(List.First(Lines.FromBinary({query}), ""), 5000)') or ""
    if kind == "json" or first.lstrip("\ufeff \t")[:1] in ("[", "{"):
        lists = (text(f'let found = Json.Document({query}) in if found is list then "" else Text.Combine(List.Select(Record.FieldNames(found), each Record.Field(found, _) is list), "|")') or "").split("|")
        if text(f'let found = Json.Document({query}) in if found is record and List.MatchesAny(Record.FieldNames(found), each Text.Contains(Text.Lower(_), "next") and Record.Field(found, _) <> null and Record.Field(found, _) <> false) then "yes" else "no"') == "yes":
            notes.append("ASK: the source gives its data in pages, and this is only the first one. Ask it for all the rows in the address, or use a .pq file that joins the pages")
        field = "" if not lists[0] else "[" + sources.m_name("value" if "value" in lists else lists[0]) + "]"
        return ["(let found = Json.Document(", f"){field}, names = List.Union(List.Transform(List.FirstN(found, 1000), Record.FieldNames)) in Table.FromRecords(found, names, MissingField.UseNull))"]
    encoding = 1252 if text(f'if Text.Contains(Text.FromBinary({query}, 65001), Character.FromNumber(65533)) then "1252" else "65001"') == "1252" else 65001
    delimiter = {"\t": "#(tab)"}.get(best := max(",;\t|", key=first.count), best)
    return ["Table.PromoteHeaders(Csv.Document(", f', [Delimiter = "{delimiter}", Encoding = {encoding}, QuoteStyle = QuoteStyle.Csv]), [PromoteAllScalars = true])']


notes = []  # what the person has to know about a source, apart from its columns


def walk(steps, address, name):
    """From the door of the source to one table. If the address ends before, the names that come next."""
    for _ in range(12):
        here = json.loads(text(LIST % sources.query(steps)))
        if here["kind"] == "binary":
            steps = [*steps, open_file(steps, name)]
            continue
        if here["kind"] != "table":
            raise LookupError("this query does not give a table")
        if not here["inside"]:
            if address:
                raise LookupError(f"'{address}' is not there")
            return steps, name, None
        options = [(*name_of(row), row) for row in here["rows"] if row.get("Schema") not in SYSTEM]
        matches = [(label, short, row) for short, label, row in options if address == label or address.startswith(label + "/")]
        if not matches and here["inside"] == "Content":  # a file by the end of its address, if only one ends like that
            matches = [(label, short, row) for short, label, row in options if label.endswith("/" + address)]
            if len(matches) > 1:
                raise LookupError(f"there are {len(matches)} files that end in '{address}'. Write more of the address: {', '.join(label for label, _, _ in matches[:10])}")
        if not matches:  # the name without its schema, or no name at all, are enough if there is only one
            matches = [(short, short, row) for short, _, row in options if not address or address == short or address.startswith(short + "/")]
            matches = matches if len(matches) == 1 else []
        if not matches:
            if address:
                raise LookupError(f"'{address}' is not there. There are: {', '.join(label for _, label, _ in options[:60])}")
            return steps, name, [label for _, label, _ in options]
        label, name, row = max(matches, key=lambda match: len(match[0]))
        address = "" if here["inside"] == "Content" else address[len(label):].lstrip("/")
        key = ", ".join(f"{sources.m_name(field)} = {sources.m_value(row[field])}" for field in here["keys"] or row)
        steps = [*steps, ["", f"{{[{key}]}}[{here['inside']}]"]]
    raise LookupError("there are too many levels")


def as_text(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return str(value).lower()
    return format(decimal.Decimal(repr(value)), "f") if isinstance(value, float) else format(value, "f") if isinstance(value, decimal.Decimal) else str(value)


def facts(query):
    document = f"section Look; {TIDY} shared source = {query}; shared data = Tidy(source);"
    about = json.loads(text('Text.FromBinary(Json.FromValue([rows = Table.RowCount(source), columns = Table.ToRecords(Table.SelectColumns(Table.Schema(source), {"Name", "Kind"}))]))', document))
    sample = ask(document + f" shared answer = Table.FirstN(data, {SAMPLE});")
    kinds, spark_types = {column["Name"]: column["Kind"] for column in about["columns"]}, dict(sample.dtypes)
    names = [sources.safe_name(name) for name in sample.columns]
    if len(set(names)) < len(names):
        raise LookupError("it has two columns with the same name, or almost the same")
    has_types = any(kind in ("number", "date", "datetime", "datetimezone") for kind in kinds.values())  # then a text is a text, and not a number that came written
    typed = {}
    for name, original in zip(names, sample.columns):
        spark_type = spark_types[original]
        if spark_type in ("tinyint", "smallint", "int", "bigint"):
            typed[name] = "integer"
        elif spark_type in ("float", "double") or spark_type.startswith("decimal"):
            typed[name] = "decimal"
        elif spark_type.startswith(("date", "timestamp")):
            typed[name] = "date" if kinds[original] == "date" else "datetime"
        elif kinds[original] != "any" and (has_types or kinds[original] != "text"):
            typed[name] = "text"
    found = sources.facts(names, sample.columns, [[as_text(value) for value in row] for row in sample.collect()], typed=typed)
    if about["rows"] > found["rows"]:
        found |= {"sample": found["rows"], "repeated": None}
        if found["key"]:  # it does not repeat in the sample. Does it in the whole table?
            key = found["columns"][found["key"][0]]["original"]
            different = int(text(f"Text.From(Table.RowCount(Table.Distinct(Table.SelectColumns(source, {{{sources.m_value(key)}}}))))", document))
            found["key"] = found["key"] if different == about["rows"] else []
    return {**found, "rows": about["rows"], "left_out": [name for name in kinds if name not in sample.columns]}


def look(start, address, name):
    notes.clear()
    try:
        steps, name, options = walk(start, address, name)
        if options is not None:
            return {"inside": options[:300], "how_many": len(options)}
        query = sources.query(steps)
        return {"name": name.rsplit(".", 1)[0] if re.fullmatch(r".*\.\w{2,7}", name) else name, "query": query, "facts": {**facts(query), "notes": list(notes)}}
    except Exception as error:
        return {"error": str(error)[:1500]}
