"""This file does not run on your computer: it runs in Fabric, in a notebook that is deleted at the end.

It opens a connection with Power Query and says what is behind it: the names of the tables or, for one table, its
columns, its types and its counts. Never a value of a row. It uses ask() and TIDY, from definitions.py, and sources.py.
"""
import urllib.parse

SAMPLE = 20_000
SYSTEM = {"sys", "INFORMATION_SCHEMA", "information_schema", "pg_catalog", "guest", "_rsc", "queryinsights", "db_owner", "db_accessadmin", "db_securityadmin", "db_ddladmin",
          "db_backupoperator", "db_datareader", "db_datawriter", "db_denydatareader", "db_denydatawriter"}  # what the databases keep for themselves
LIST = '''
let
    all = %s,
    names = if all is table then Table.ColumnNames(all) else {},
    found = if List.Contains(names, "Kind") and List.Contains(names, "Data") then Table.SelectRows(all, each [Kind] <> "Function") else all,
    // A database and a site are known by their columns, and the rest by the first value: it may be a view or a list that cannot be read
    has = (columns) => List.ContainsAll(names, columns),
    inside = if has({"Data", "Schema", "Item", "Kind"}) or (has({"Data"}) and (try found{0}[Data] is table otherwise false)) then "Data"
        else if has({"Content"}) and (try found{0}[Content] is binary otherwise false) then "Content"
        else if has({"Items", "Id", "Title", "ItemKind"}) or (has({"Items"}) and (try found{0}[Items] is table otherwise false)) then "Items" else "",
    keys = if inside = "" then {} else List.Distinct(List.Combine(List.Transform(Table.Keys(all), each [Columns]))),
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


NEXT = '''
let
    found = Json.Document(%s),
    said = (name) => List.MatchesAny({"next", "cursor", "token", "continu"}, each Text.Contains(Text.Lower(name), _)),
    near = if found is record then List.Combine(List.Transform(Record.FieldNames(found), (name) => let value = Record.Field(found, name) in
        if said(name) then {[path = {name}, value = value]}
        else if value is record then List.Transform(List.Select(Record.FieldNames(value), said), (inner) => [path = {name, inner}, value = Record.Field(value, inner)])
        else {})) else {}
in
    Text.FromBinary(Json.FromValue(List.Transform(near, each [path = [path], value = if [value] is text or [value] is number or [value] is logical or [value] = null then [value] else "(more)"])))
'''


def inside_the_connection(web, link):
    """The whole address of the next page, which has to be under the address of the connection: its sign-in is only for that."""
    address = web["base"].rstrip("/") + ("/" + web["relative"] if web["relative"] else "") + ("?" + urllib.parse.urlencode(web["asked"]) if web["asked"] else "")
    whole = urllib.parse.urljoin(address, link)
    if not whole.startswith(web["base"].rstrip("/")):
        raise LookupError(f"the next page is at {whole}, outside the address of the connection, {web['base']}. Make the connection with a shorter address, the part that both have")


def how_pages_go(query, web):
    """How the answer goes from page to page: what the address says, a link to the next page in the answer, or nothing."""
    pages, near = web["pages"], json.loads(text(NEXT % query))
    if pages and pages["by"] == "counter":
        return pages
    if pages:  # a cursor: the token of the next page is in a field like next_cursor, nextPageToken or cursor
        found = next((place["path"] for place in near if isinstance(place["value"], (str, int)) and not isinstance(place["value"], bool) and place["value"] != ""), None)
        if not found:
            raise LookupError(f"{pages['name']}={{next}} takes the token of the next page from the answer, and the answer has no field like next, cursor or token with a value")
        return {**pages, "field": found}
    for place in near:
        value = place["value"]
        if isinstance(value, str) and (value.startswith(("http:", "https:", "/")) or "?" in value):
            inside_the_connection(web, value)
            return {"by": "link", "field": place["path"]}
    for place in near:
        if place["value"] not in (None, False, "", 0):
            notes.append(f"ASK: the source gives its data in pages ({'.'.join(place['path'])} = {place['value']}), and this is only the first one. Write in the address the part "
                         "that changes from page to page: cursor={next} if each answer gives the token of the next one, page={1+1}, or offset={0+100}")
            break
    return None


def open_file(steps, name):
    """The steps that turn a file into a table, according to its extension or to how it starts.

    The answer of a web address with JSON becomes a query of its own, which reads all its pages: see sources.web_query.
    """
    kind, query = name.lower().rsplit(".", 1)[-1], sources.query(steps)
    web = WEB if len(steps) == 1 else None
    if kind in ("xlsx", "xlsm", "xls"):
        return [*steps, ["Excel.Workbook(", ", true)"]]
    if kind == "parquet":
        return [*steps, ["Parquet.Document(", ")"]]
    first = text(f'Text.Start(List.First(Lines.FromBinary({query}), ""), 5000)') or ""
    if kind == "json" or first.lstrip("\ufeff \t")[:1] in ("[", "{"):
        lists = (text(f'let found = Json.Document({query}) in if found is list then "" else Text.Combine(List.Select(Record.FieldNames(found), each Record.Field(found, _) is list), "|")') or "").split("|")
        field = "" if not lists[0] else "value" if "value" in lists else lists[0]
        rows = f"Json.Document({query})" + (f"[{sources.m_name(field)}]" if field else "")
        if not web:
            return [*steps, ["(let found = Json.Document(", ")" + ("[" + sources.m_name(field) + "]" if field else "") + ", names = List.Union(List.Transform(List.FirstN(found, 1000), Record.FieldNames)) in Table.FromRecords(found, names, MissingField.UseNull))"]]
        names = json.loads(text(f"Text.FromBinary(Json.FromValue(List.Union(List.Transform(List.FirstN({rows}, 1000), Record.FieldNames))))"))
        found = {**web, "list": field, "columns": names, "pages": how_pages_go(query, web)}
        pages = found["pages"]
        if pages:
            notes.append({"link": lambda: f"Pages: the answer has the address of the next page in {'.'.join(pages['field'])}. All of them are read, one after another",
                          "counter": lambda: f"Pages: {pages['name']} = {pages['start']}, {pages['start'] + pages['step']}, {pages['start'] + 2 * pages['step']}... until a page comes empty",
                          "cursor": lambda: f"Pages: {pages['name']} takes the token that each answer gives in {'.'.join(pages['field'])}, until there is none or a page comes empty",
                          }[pages["by"]]())
        elif not notes:  # if the answer says that there are more, how_pages_go has already asked for them
            many = int(text(f"Text.From(List.Count({rows}))"))
            notes.append(f"Pages: only one, with {many} {'row' if many == 1 else 'rows'}. The answer says nothing of a next one: ask the person if there should be more")
            if many in ROUND or str(many) in web["asked"].values():  # an API that gives the next page only in a header Link (GitHub, GitLab) looks like this, and Power Query does not show that header
                notes.append(f"ASK: one page with exactly {many} rows: there can be more pages, given in a header that Power Query does not show. Ask if the API has more, and write in the address "
                             "the part that changes from page to page, such as page={1+1} or offset={0+100}")
        WEB_FOUND.update(found)
        return [[sources.web_query(found), ""]]
    if web and web["pages"]:
        raise LookupError(f"{web['pages']['name']} changes from page to page, and that is only for addresses that answer with JSON")
    encoding = 1252 if text(f'if Text.Contains(Text.FromBinary({query}, 65001), Character.FromNumber(65533)) then "1252" else "65001"') == "1252" else 65001
    delimiter = {"\t": "#(tab)"}.get(best := max(",;\t|", key=first.count), best)
    return [*steps, ["Table.PromoteHeaders(Csv.Document(", f', [Delimiter = "{delimiter}", Encoding = {encoding}, QuoteStyle = QuoteStyle.Csv]), [PromoteAllScalars = true])']]


notes = []  # what the person has to know about a source, apart from its columns
ROUND = {10, 20, 25, 30, 50, 100, 200, 250, 500, 1000}  # the usual sizes of a page
WEB, WEB_FOUND = None, {}  # the parts of a web address, and how its pages go once it has been looked at


def walk(steps, address, name):
    """From the door of the source to one table. If the address ends before, the names that come next."""
    for _ in range(12):
        here = json.loads(text(LIST % sources.query(steps)))
        if here["kind"] == "binary":
            steps = open_file(steps, name)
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


def look(start, address, name, web=None):
    global WEB
    notes.clear()
    WEB = web
    WEB_FOUND.clear()
    try:
        steps, name, options = walk(start, address, name)
        if options is not None:
            return {"inside": options[:300], "how_many": len(options)}
        query = sources.query(steps)
        return {"name": name.rsplit(".", 1)[0] if re.fullmatch(r".*\.\w{2,7}", name) else name, "query": query, "facts": {**facts(query), "notes": list(notes)},
                "web": dict(WEB_FOUND) or None}
    except Exception as error:
        return {"error": str(error)[:1500]}
