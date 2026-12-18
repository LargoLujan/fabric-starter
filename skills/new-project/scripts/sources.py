"""Read the source files on this computer: columns, types, repeated rows, and the totals Fabric has to match.

Nothing here talks to Fabric, and nothing prints the content of a row: only names, types and counts.
"""
import ast
import csv
import datetime
import decimal
import io
import keyword
import operator
import pathlib
import re
import unicodedata
import urllib.request

MAX_BYTES = 100_000_000
SPACES = " \t\r\n\f\v\u00a0\u202f"  # the same ones that the silver notebook removes
csv.field_size_limit(MAX_BYTES)
DATE_FORMATS = {  # how Spark writes each format, and how Python does
    "yyyy-M-d": "%Y-%m-%d", "d/M/yyyy": "%d/%m/%Y", "M/d/yyyy": "%m/%d/%Y", "d-M-yyyy": "%d-%m-%Y", "yyyy/M/d": "%Y/%m/%d",
    "yyyy-M-d H:mm:ss": "%Y-%m-%d %H:%M:%S", "yyyy-M-d'T'H:mm:ss": "%Y-%m-%dT%H:%M:%S",
    "d/M/yyyy H:mm": "%d/%m/%Y %H:%M", "d/M/yyyy H:mm:ss": "%d/%m/%Y %H:%M:%S",
}
NUMBERS = {
    ".": re.compile(r"-?(\d+|\d{1,3}(,\d{3})+)(\.\d+)?"),
    ",": re.compile(r"-?(\d+|\d{1,3}(\.\d{3})+)(,\d+)?"),
}
OPERATORS = {ast.Add: (operator.add, "+"), ast.Sub: (operator.sub, "-"), ast.Mult: (operator.mul, "*"), ast.Div: (operator.truediv, "/")}


class SourceError(Exception):
    """Something the person can fix, said in plain words."""


def safe_name(text):
    """A column or table name that works everywhere in Fabric: 'Id Venta (nº)' -> id_venta_no."""
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", text.replace("﻿", "").replace("º", "o").replace("ª", "a"))
    text = unicodedata.normalize("NFD", text).encode("ascii", "ignore").decode().lower()
    text = re.sub(r"[^a-z0-9]+", "_", text).strip("_")
    return f"c_{text}" if not text or text[0].isdigit() else f"{text}_" if keyword.iskeyword(text) else text


def read(origin):
    """The raw content of a CSV file, an Excel file or a web address, every value as text."""
    if re.match(r"https?://", origin):
        with urllib.request.urlopen(urllib.request.Request(origin, headers={"User-Agent": "fabric-starter"}), timeout=60) as answer:
            content = answer.read(MAX_BYTES + 1)
    else:
        file, _, sheet = (origin, "", "") if pathlib.Path(origin).is_file() else origin.partition("#")
        file = pathlib.Path(file)
        if not file.is_file():
            raise SourceError(f"The file {file} does not exist.")
        content = excel_to_csv(file, sheet) if file.suffix.lower() in (".xlsx", ".xlsm") else file.read_bytes()[: MAX_BYTES + 1]
    if len(content) > MAX_BYTES:
        raise SourceError(f"{origin} is bigger than 100 MB. For a first project, start with a part of it.")
    if content[:4] == b"PK\x03\x04" or b"\x00" in content[:1000]:
        raise SourceError(f"{origin} is not a text file. Save it as CSV first.")
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            text = content.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise SourceError(f"{origin} has an unknown encoding. Save it as CSV UTF-8.")
    first = text.split("\n", 1)[0]
    delimiter = max(",;\t|", key=first.count)
    try:
        lines = [line for line in csv.reader(io.StringIO(text, newline=""), delimiter=delimiter) if len(line) > 1 or line and line[0].strip()]
    except csv.Error as error:
        raise SourceError(f"{origin} cannot be read as a table: {error}") from None
    if len(lines) < 2 or len(lines[0]) < 2:
        raise SourceError(f"{origin} does not look like a table: it needs a first row with the names of at least two columns, and data below.")
    header, rows = [name.strip(SPACES) for name in lines[0]], lines[1:]
    names = [safe_name(name) for name in header]
    if not all(header) or len(set(names)) < len(names):
        raise SourceError(f"{origin} has a column without a name, or two with the same one. Fix the first row.")
    if wrong := sum(len(row) != len(header) for row in rows):
        raise SourceError(f"{origin} has {wrong} rows with a different number of columns. Often it is a '{delimiter}' inside a text without quotes.")
    out = io.StringIO()
    csv.writer(out, delimiter=delimiter, lineterminator="\n").writerows([header, *rows])
    return {"header": header, "names": names, "rows": rows, "delimiter": delimiter, "encoding": encoding, "content": out.getvalue().encode("utf-8")}


def excel_to_csv(file, name):
    """One sheet of an Excel file. If there are several and nobody has chosen, say it instead of reading the first one."""
    try:
        import openpyxl
    except ImportError:
        raise SourceError("To read Excel files, run: pip install openpyxl") from None
    sheets = {sheet.title: sheet for sheet in openpyxl.load_workbook(file, read_only=True, data_only=True).worksheets}
    if name not in sheets and (name or len(sheets) > 1):
        raise SourceError(f"{file.name} has these sheets: {', '.join(sheets)}. Ask which one, and write it after the file: \"{file}#{next(iter(sheets))}\"")
    sheet = sheets[name] if name else next(iter(sheets.values()))

    def text(value):
        if isinstance(value, datetime.datetime):
            return value.strftime("%Y-%m-%d" if value.time() == datetime.time() else "%Y-%m-%d %H:%M:%S")
        return "" if value is None else format(decimal.Decimal(repr(value)), "f") if isinstance(value, float) else value

    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    for row in sheet.iter_rows(values_only=True):
        if any(value is not None for value in row):
            writer.writerow(map(text, row))
    return out.getvalue().encode("utf-8")


def number_text(value, decimal):
    """'1.234,50 €' -> '1234.50', or None if it is not a number. Must do the same as NUMBER_SQL in definitions.py."""
    value = re.sub(f"[{SPACES}€$£%]", "", value)
    if not NUMBERS[decimal].fullmatch(value):
        return None
    return value.replace(",", "") if decimal == "." else value.replace(".", "").replace(",", ".")


def convert(value, column):
    """A text turned into the type of its column, or None."""
    kind = column["type"]
    if value is None or kind == "text":
        return value
    if kind in ("integer", "decimal"):
        text = number_text(value, column.get("decimal", "."))
        if text is None or kind == "integer" and "." in text:
            return None
        return int(text) if kind == "integer" else float(text)
    try:
        return datetime.datetime.strptime(value, DATE_FORMATS[column["format"]])
    except ValueError:
        return None


def guess(values, delimiter):
    """The type that fits most of the values of a column, and what is not certain about it."""
    filled = [value for value in values if value]
    if not filled:
        return {"type": "text"}, []
    if any(re.fullmatch(r"0\d+", value) for value in filled):
        return {"type": "text"}, ["has codes that start with 0: kept as text"]
    fits = lambda column: sum(convert(value, column) is not None for value in filled) / len(filled)
    if fits({"type": "integer"}) >= 0.9 and not any("," in value or "." in value for value in filled):
        return {"type": "integer"}, []
    marks = [mark for mark in ((",", ".") if delimiter == ";" else (".", ",")) if fits({"type": "decimal", "decimal": mark}) >= 0.9]
    if marks:
        best = max(marks, key=lambda mark: fits({"type": "decimal", "decimal": mark}))
        doubt = len(marks) > 1 and fits({"type": "decimal", "decimal": marks[0]}) == fits({"type": "decimal", "decimal": marks[1]})
        return {"type": "decimal", "decimal": best}, [f"ASK: is '{best}' the decimal mark?"] if doubt else []
    dates = [form for form in DATE_FORMATS if fits({"type": "date", "format": form}) >= 0.9]
    if dates:
        best = max(dates, key=lambda form: fits({"type": "date", "format": form}))
        doubt = {"d/M/yyyy", "M/d/yyyy"} <= set(dates) and fits({"type": "date", "format": "d/M/yyyy"}) == fits({"type": "date", "format": "M/d/yyyy"})
        return {"type": "datetime" if "H" in best else "date", "format": best}, ["ASK: is the day or the month first?"] if doubt else []
    looks_like_a_date = sum(bool(re.match(r"\d{4}-\d\d-\d\d|\d\d?/\d\d?/\d\d", value)) for value in filled) / len(filled) >= 0.9
    return {"type": "text"}, ["looks like a date, but this guide cannot read its format: kept as text"] if looks_like_a_date else []


def tidy(row):
    return tuple(value.strip(SPACES) or None for value in row)


def look(origin):
    """What a file or a web address looks like, without showing any of its values."""
    table = read(origin)
    return {"origin": origin, **facts(table["names"], table["header"], table["rows"], table["delimiter"])}


def facts(names, header, data, delimiter=",", typed=None):
    """The rows, the repeated ones, the key and the columns of a table. typed: the types that the source already says."""
    rows = [tidy(row) for row in data]
    full = [row for row in rows if any(row)]
    unique = list(dict.fromkeys(full))
    columns = {}
    for position, name in enumerate(names):
        values = [row[position] for row in rows]
        known = (typed or {}).get(name)
        column, notes = ({"type": known}, []) if known else guess(values, delimiter)
        filled = [value for value in values if value]
        columns[name] = {**column, "original": header[position], "empty": len(values) - len(filled), "different": len(set(filled)),
                         "not_readable": 0 if known else sum(convert(value, column) is None for value in filled), "notes": notes}
    codes = [name for name, column in columns.items() if column["type"] in ("integer", "text") and not column["empty"]]
    key = next(([name] for name in codes if columns[name]["different"] == len(unique)), [])
    if not key and (almost := next((name for name in codes if columns[name]["different"] >= len(unique) * 0.95), None)):
        columns[almost]["notes"].append(f"ASK: is it the key? {len(unique) - columns[almost]['different']} rows have the same one with other values. If it is, put it in its key in plan.json and only one of them stays; if not, all of them stay")
    return {"rows": len(rows), "repeated": len(full) - len(unique), "blank": len(rows) - len(full), "key": key, "columns": columns}


def m_value(value):
    """A value as Power Query writes it."""
    if value is None or isinstance(value, bool):
        return {None: "null", True: "true", False: "false"}[value]
    return str(value) if isinstance(value, (int, float)) else '"' + str(value).replace("#(", "#(#)(").replace('"', '""') + '"'


def m_name(name):
    """The name of a field as Power Query writes it: with quotes if it has spaces or signs."""
    return name if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*( [A-Za-z0-9_]+)*", name) else "#" + m_value(name)


def query(steps):
    """A Power Query query with one line for each step. A step is what goes before and after the one above it."""
    if len(steps) == 1:
        return steps[0][0] + steps[0][1]
    names = ["Source", *(f"Step{number}" for number in range(1, len(steps)))]
    lines = [f"    {name} = {before}{names[position - 1] if position else ''}{after}" for position, (name, (before, after)) in enumerate(zip(names, steps))]
    return "let\n" + ",\n".join(lines) + f"\nin\n    {names[-1]}"


def clean(origin, spec):
    """The same cleaning as the silver notebook, done here."""
    table = read(origin)
    names = table["names"]
    best = {}
    for row in filter(any, map(tidy, table["rows"])):
        key = tuple(row[names.index(name)] for name in spec["key"] or names)
        rank = tuple((value is not None, value or "") for value in row)
        if key not in best or rank > best[key][0]:  # same key, different values: the last one in order, always the same
            best[key] = (rank, row)
    rows = [dict(zip(names, row)) for _, row in best.values()]
    rows = [row for row in rows if all(row[name] is not None for name in spec["required"])]
    return [{name: convert(row[name], spec["columns"][name]) for name in names} for row in rows]


def parse(expression, columns):
    """A calculation with columns, numbers and + - * /. Anything else is refused."""
    def visit(node):
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            return visit(node.left) and visit(node.right)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return visit(node.operand)
        if isinstance(node, ast.Name):
            if columns.get(node.id, {}).get("type") not in ("integer", "decimal"):
                raise SourceError(f"'{node.id}' in '{expression}' is not a column with numbers.")
            return True
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return True
        raise SourceError(f"'{expression}' can only have columns, numbers and + - * /.")
    try:
        tree = ast.parse(expression, mode="eval").body
    except SyntaxError:
        raise SourceError(f"'{expression}' is not a calculation.") from None
    visit(tree)
    return tree


def columns_in(expression, columns):
    return [node.id for node in ast.walk(parse(expression, columns)) if isinstance(node, ast.Name)]


def to_sql(node):
    if isinstance(node, ast.BinOp):
        return f"({to_sql(node.left)} {OPERATORS[type(node.op)][1]} {to_sql(node.right)})"
    if isinstance(node, ast.UnaryOp):
        return f"(-{to_sql(node.operand)})"
    return f"`{node.id}`" if isinstance(node, ast.Name) else repr(node.value)


def value_of(node, row):
    if isinstance(node, ast.Name):
        return row.get(node.id)
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.UnaryOp):
        value = value_of(node.operand, row)
        return None if value is None else -value
    left, right = value_of(node.left, row), value_of(node.right, row)
    if left is None or right is None or isinstance(node.op, ast.Div) and right == 0:
        return None
    return OPERATORS[type(node.op)][0](left, right)


def totals(plan):
    """The total of each measure, worked out here from the files. None when the source is not a file."""
    if plan["source"] in ("fabric", "connection"):
        return None
    tables = {name: clean(spec["from"], spec) for name, spec in plan["tables"].items()}
    gold = plan["gold"]
    rows = tables[gold["main"]]
    for join in gold["joins"]:
        found = {row[join["lookup_column"]]: row for row in tables[join["table"]]}
        rows = [{**found.get(row[join["main_column"]], {}), **row} for row in rows]
    columns = all_columns(plan)
    result = {}
    for measure in gold["measures"]:
        if "count" in measure:
            result[measure["name"]] = len(rows)
        else:
            tree = parse(measure["sum"], columns)
            result[measure["name"]] = sum(value for row in rows if (value := value_of(tree, row)) is not None)
    return result


def all_columns(plan):
    """The columns the gold table can use: those of the main table and those of the tables joined to it."""
    gold, columns = plan["gold"], {}
    for name in [gold["main"], *(join["table"] for join in gold["joins"])]:
        columns = {**plan["tables"][name]["columns"], **columns}
    return columns
