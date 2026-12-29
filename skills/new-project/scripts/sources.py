"""Read the source files on this computer: columns, types, repeated rows, and the totals Fabric has to match.

Nothing here talks to Fabric, and nothing prints the content of a row: only names, types and counts.
"""
import ast
import collections
import csv
import datetime
import decimal
import io
import json
import keyword
import operator
import pathlib
import re
import unicodedata
import urllib.request
import warnings

MAX_BYTES = 100_000_000
SPACES = " \t\r\n\f\v\u00a0\u202f"  # the same ones that the silver notebook removes
csv.field_size_limit(MAX_BYTES)
DATE_FORMATS = {  # how Spark writes each format, and how Python does
    "yyyy-M-d": "%Y-%m-%d", "d/M/yyyy": "%d/%m/%Y", "M/d/yyyy": "%m/%d/%Y", "d-M-yyyy": "%d-%m-%Y", "yyyy/M/d": "%Y/%m/%d",
    "yyyy-M-d H:mm:ss": "%Y-%m-%d %H:%M:%S", "yyyy-M-d'T'H:mm:ss": "%Y-%m-%dT%H:%M:%S",
    "d/M/yyyy H:mm": "%d/%m/%Y %H:%M", "d/M/yyyy H:mm:ss": "%d/%m/%Y %H:%M:%S",
    "yyyy-M-d H:mm": "%Y-%m-%d %H:%M", "d-M-yyyy H:mm": "%d-%m-%Y %H:%M", "d-M-yyyy H:mm:ss": "%d-%m-%Y %H:%M:%S", "yyyy/M/d H:mm": "%Y/%m/%d %H:%M", "yyyy/M/d H:mm:ss": "%Y/%m/%d %H:%M:%S",
    "M/d/yyyy H:mm": "%m/%d/%Y %H:%M", "M/d/yyyy H:mm:ss": "%m/%d/%Y %H:%M:%S", "M/d/yyyy h:mm a": "%m/%d/%Y %I:%M %p", "M/d/yyyy h:mm:ss a": "%m/%d/%Y %I:%M:%S %p",
    "d.M.yyyy": "%d.%m.%Y", "yyyyMMdd": "%Y%m%d", "yyyy-M": "%Y-%m",  # yyyy-M is the first day of that month
    "yyyy-M-d'T'H:mm:ss[.SSSSSS]XXX": ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S.%f%z"),  # as APIs write them: 2026-12-01T10:30:00Z, or with .123
    "d MMMM yyyy": None, "MMMM d yyyy": None,  # with the name of the month, in Spanish or in English: see NAMED
}
MONTHS = {  # the month becomes its number, and then the date is read as yyyy-M-d. Not with the language of the computer, which changes
    "enero": 1, "ene": 1, "january": 1, "jan": 1, "febrero": 2, "feb": 2, "february": 2, "marzo": 3, "mar": 3, "march": 3, "abril": 4, "abr": 4, "april": 4, "apr": 4,
    "mayo": 5, "may": 5, "junio": 6, "jun": 6, "june": 6, "julio": 7, "jul": 7, "july": 7, "agosto": 8, "ago": 8, "august": 8, "aug": 8,
    "septiembre": 9, "setiembre": 9, "sept": 9, "sep": 9, "set": 9, "september": 9, "octubre": 10, "oct": 10, "october": 10,
    "noviembre": 11, "nov": 11, "november": 11, "diciembre": 12, "dic": 12, "december": 12, "dec": 12,
}
NAMED = {  # the parts of a date with the name of the month, in lower case: the pattern, and the group of the day, of the month and of the year
    "d MMMM yyyy": (r"^(\d{1,2})[\s./-]+(?:de\s+)?([a-z]+)\.?[\s./,-]+(?:de\s+|del\s+)?(\d{4})$", 1, 2, 3),  # 21 dic 2026, 21-Dec-2026, 21 de diciembre de 2026
    "MMMM d yyyy": (r"^([a-z]+)\.?[\s./-]+(\d{1,2})(?:st|nd|rd|th)?,?[\s./-]+(\d{4})$", 2, 1, 3),  # Dec 21, 2026, December 21st 2026
}
SHAPES = {  # Python takes more than Spark does (2026113 as yyyyMMdd, two spaces before PM): what is read here has to be read in Fabric too
    "yyyyMMdd": r"\d{8}", "yyyy-M": r"(19|20)\d\d-\d\d?",  # and 1234-5 is a code, not a month
    "M/d/yyyy h:mm a": r"\S+ \S+ [AaPp][Mm]", "M/d/yyyy h:mm:ss a": r"\S+ \S+ [AaPp][Mm]",
}
TOTALS = re.compile(r"(grand total|totales|total)\b", re.IGNORECASE)
LEFT_OUT = {  # what read can leave out of a file, one or several
    "above": ("line above the names of the columns", "lines above the names of the columns"),
    "totals": ("row of totals at the end", "rows of totals at the end"),
    "columns": ("empty column without a name", "empty columns without a name"),
}
NAMED_CELL = '''
MONTHS = %s
NAMED = %s
plain = convert


def convert(name, was, type, decimal=".", format=None):
    """Dates with the name of the month, like 21 dic 2026: the month becomes its number, and the date is read as yyyy-M-d."""
    if format not in NAMED or was != "string":
        return plain(name, was, type, decimal, format)
    pattern, day, month, year = NAMED[format]
    low = F.lower(F.trim(F.col(name)))
    number = F.try_element_at(F.create_map(*[F.lit(part) for pair in MONTHS.items() for part in pair]), F.regexp_extract(low, pattern, month))
    moment = F.try_to_timestamp(F.concat_ws("-", F.regexp_extract(low, pattern, year), number.cast("string"), F.regexp_extract(low, pattern, day)), F.lit("yyyy-M-d"))
    return moment.cast("date") if type == "date" else moment
'''


def named_cell(plan):
    """The cell that reads dates with the name of the month in silver, only if a column has them."""
    if any(column.get("format") in NAMED for spec in plan["tables"].values() for column in spec["columns"].values()):
        return NAMED_CELL % (json.dumps(MONTHS), json.dumps(NAMED))
    return None


def named_date(value, form):
    pattern, day, month, year = NAMED[form]
    found = re.match(pattern, value.strip().lower())
    if not found or found.group(month) not in MONTHS:
        return None
    try:
        return datetime.datetime(int(found.group(year)), MONTHS[found.group(month)], int(found.group(day)))
    except ValueError:
        return None
NUMBERS = {
    ".": re.compile(r"-?(\d+|\d{1,3}(,\d{3})+)(\.\d+)?"),
    ",": re.compile(r"-?(\d+|\d{1,3}(\.\d{3})+)(,\d+)?"),
}
OPERATORS = {ast.Add: (operator.add, "+"), ast.Sub: (operator.sub, "-"), ast.Mult: (operator.mul, "*"), ast.Div: (operator.truediv, "/")}
COMPARES = {ast.Eq: (operator.eq, "="), ast.NotEq: (operator.ne, "!="), ast.Lt: (operator.lt, "<"), ast.LtE: (operator.le, "<="), ast.Gt: (operator.gt, ">"), ast.GtE: (operator.ge, ">=")}
ROOM = 2 ** 31  # what does not fit in 32 bits
NAMES = r"""'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*"|[A-Za-z_]\w*(?!\w|\s*\()"""  # the names of a calculation, and also its texts, whole, so that nobody looks for names inside. What goes before a parenthesis is a word of the language, such as days
SIDES = {"integer": "a number", "decimal": "a number", "text": "a text", "date": "a date", "datetime": "a date"}  # what a column is when it is compared


class SourceError(Exception):
    """Something the person can fix, said in plain words."""


def safe_name(text):
    """A column or table name that works everywhere in Fabric: 'Id Venta (nº)' -> id_venta_no."""
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", text.replace("﻿", "").replace("º", "o").replace("ª", "a"))
    text = unicodedata.normalize("NFD", text).encode("ascii", "ignore").decode().lower()
    text = re.sub(r"[^a-z0-9]+", "_", text).strip("_")
    return f"c_{text}" if not text or text[0].isdigit() else f"{text}_" if keyword.iskeyword(text) else text


def alike(name):
    """The same text for two names that a person takes as one, with accents and capitals or without them: safe_name, and then the letters that it leaves out, such as the ones of another alphabet."""
    letters = unicodedata.normalize("NFKD", name.casefold())
    return safe_name(name) + "".join(one for one in letters if not one.isascii() and not "\u0300" <= one <= "\u036f" and unicodedata.category(one)[0] in "LMN")


def files_of(origin):
    """The files of an origin: one, or all the ones that match a name with * (ventas_*.csv), in the order of their names."""
    path, _, sheet = (origin, "", "") if pathlib.Path(origin).is_file() else origin.partition("#")
    path = pathlib.Path(path)
    if any(sign in path.name for sign in "*?["):
        found = sorted(file for file in path.parent.glob(path.name) if file.is_file())
        if not found:
            raise SourceError(f"No file matches {path}.")
        return found, sheet
    if not path.is_file():
        raise SourceError(f"The file {path} does not exist.")
    return [path], sheet


def exists(origin):
    """Whether an origin on this computer is there: a file, or at least one file that matches its name with *."""
    try:
        return bool(files_of(origin)[0])
    except SourceError:
        return False


def read(origin):
    """The raw content of a CSV, Excel, JSON or Parquet file, of several files that are the same table, or of a web address, every value as text."""
    if re.match(r"https?://", origin):
        with urllib.request.urlopen(urllib.request.Request(origin, headers={"User-Agent": "fabric-starter"}), timeout=60) as answer:
            content = answer.read(MAX_BYTES + 1)
    else:
        found, sheet = files_of(origin)
        if len(found) > 1:
            return together(origin, [(file, read(str(file) + (f"#{sheet}" if sheet else ""))) for file in found])
        file = found[0]
        kind = file.suffix.lower()
        if kind in (".json", ".jsonl", ".ndjson", ".parquet") and file.stat().st_size > MAX_BYTES:
            raise SourceError(f"{origin} is bigger than 100 MB. For a first project, start with a part of it.")
        content = (excel_to_csv(file, sheet) if kind in (".xlsx", ".xlsm") else json_to_csv(file) if kind in (".json", ".jsonl", ".ndjson")
                   else parquet_to_csv(file) if kind == ".parquet" else file.read_bytes()[: MAX_BYTES + 1])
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
    # only a CSV or Excel file of this computer is put right: a web address is downloaded again by the notebook, as it is, and JSON and Parquet have no titles or totals
    local = not re.match(r"https?://", origin) and kind not in (".json", ".jsonl", ".ndjson", ".parquet")
    lines = lines_of(origin, text, delimiter)
    try:
        header, names, rows, cut = as_table(origin, lines, delimiter, local)
    except SourceError as error:
        found = under_titles(origin, text) if local else None
        if not found:
            if local and len(lines) > 2 and filled(lines[0]) * 2 <= usual_width(lines):
                raise SourceError(f"{error} If there are lines above the names of the columns, delete them.") from None
            raise
        header, names, rows, cut, delimiter = found
    out = io.StringIO()
    csv.writer(out, delimiter=delimiter, lineterminator="\n").writerows([header, *rows])
    return {"header": header, "names": names, "rows": rows, "delimiter": delimiter, "encoding": encoding, "content": out.getvalue().encode("utf-8"), **({"cut": cut} if cut else {})}


def lines_of(origin, text, delimiter):
    """The lines of a text that have something, each one in its cells."""
    try:
        return [line for line in csv.reader(io.StringIO(text, newline=""), delimiter=delimiter) if len(line) > 1 or line and line[0].strip()]
    except csv.Error as error:
        raise SourceError(f"{origin} cannot be read as a table: {error}") from None


def filled(line):
    return sum(bool(cell.strip(SPACES)) for cell in line)


def usual_width(lines):
    """How many cells with something most rows have."""
    widths = [filled(line) for line in lines[:100] if filled(line)]
    return max(widths, key=widths.count, default=0)


def as_table(origin, lines, delimiter, local):
    """The columns and the rows of lines whose first one has the names, and what was left out of them."""
    if len(lines) < 2 or len(lines[0]) < 2:
        raise SourceError(f"{origin} does not look like a table: it needs a first row with the names of at least two columns, and data below.")
    header, rows, cut = [name.strip(SPACES) for name in lines[0]], lines[1:], {}
    if local:
        rows, cut["totals"] = without_totals(rows, sum(map(bool, header)))
        header, rows, cut["columns"] = without_empty_columns(header, rows)
    names = [safe_name(name) for name in header]
    if not all(header) or len(set(names)) < len(names):
        raise SourceError(f"{origin} has a column without a name, or two with the same one. Fix the first row.")
    if wrong := sum(len(row) != len(header) for row in rows):
        raise SourceError(f"{origin} has {wrong} rows with a different number of columns. Often it is a '{delimiter}' inside a text without quotes.")
    return header, names, rows, {kind: number for kind, number in cut.items() if number}


def is_total(row, width):
    """A row of totals is not complete and starts with Total: a sale of Total protein has all its cells, or something before the name."""
    cells = [cell.strip(SPACES) for cell in row if cell.strip(SPACES)]
    return 0 < len(cells) < width and bool(TOTALS.match(cells[0]))


def without_totals(rows, width):
    """The rows without the ones of totals at the end, and how many they were. The blank ones among them stay, as anywhere else."""
    end = len(rows)
    while end and (not filled(rows[end - 1]) or is_total(rows[end - 1], width)):
        end -= 1
    kept = rows[:end] + [row for row in rows[end:] if not is_total(row, width)]
    return (kept, len(rows) - len(kept)) if any(map(filled, kept)) else (rows, 0)


def without_empty_columns(header, rows):
    """Excel leaves columns without a name and without any value where somebody gave a format to the cells."""
    if any(len(row) != len(header) for row in rows):
        return header, rows, 0
    places = [place for place, name in enumerate(header) if name or any(row[place].strip(SPACES) for row in rows)]
    if len(places) < 2:
        return header, rows, 0
    return [header[place] for place in places], [[row[place] for place in places] for row in rows], len(header) - len(places)


def is_data(value):
    """A number or a date, which the name of a column is not. A year can be one."""
    if re.fullmatch(r"(19|20)\d\d", value):
        return False
    return any(number_text(value, mark) is not None for mark in ".,") or any(convert(value, {"type": "date", "format": form}) for form in DATE_FORMATS)


def under_titles(origin, text):
    """The table that has lines of title above the names of its columns: its columns, rows, what was left out and its delimiter. None if there is no such table."""
    def repeated_cells(delimiter):  # the delimiter of the table is the one that many lines have the same number of times: a title can have commas
        counts = [len(line) - 1 for line in lines_of(origin, text, delimiter) if len(line) > 1]
        return max((count * counts.count(count) for count in set(counts)), default=0)

    try:
        delimiter = max(",;\t|", key=repeated_cells)
        lines = lines_of(origin, text, delimiter)
    except SourceError:
        return None
    width, above = usual_width(lines), 0
    # a title has at most half of the cells of a row. A table of two columns, with one name missing, also does: it has its delimiter, and a title of a CSV does not
    while above < min(len(lines), 21) and filled(lines[above]) * 2 <= width and (width - filled(lines[above]) > 1 or len(lines[above]) == 1):
        above += 1
    titles = sum(bool(filled(line)) for line in lines[:above])
    if not above or titles > 20 or above == len(lines) or any(is_data(cell.strip(SPACES)) for cell in lines[above]):  # a row of data is never taken for the names
        return None
    try:
        header, names, rows, cut = as_table(origin, lines[above:], delimiter, True)
    except SourceError:
        return None
    return header, names, rows, {**({"above": titles} if titles else {}), **cut}, delimiter


def left_out(table):
    """What read left out of a file, to tell it to the person, or None."""
    cut = table.get("cut") or {}
    if not cut:
        return None
    parts = [f"{number} {LEFT_OUT[kind][number > 1]}" for kind, number in cut.items()]
    said = parts[0] if len(parts) == 1 else f"{', '.join(parts[:-1])}, and {parts[-1]},"
    return f"NOTE: {said} {'was' if sum(cut.values()) == 1 else 'were'} left out. Say it to the person"


def together(origin, tables):
    """Several files with the same columns, one after the other, as if they were one: one file per month, for example."""
    (first, table), *others = tables
    for file, other in others:
        if other["names"] != table["names"]:
            raise SourceError(f"{file.name} does not have the same columns as {first.name}, and all the files of {origin} have to be the same table.")
    rows = [row for _, other in tables for row in other["rows"]]
    out = io.StringIO()
    csv.writer(out, delimiter=table["delimiter"], lineterminator="\n").writerows([table["header"], *rows])
    content = out.getvalue().encode("utf-8")
    if len(content) > MAX_BYTES:
        raise SourceError(f"{origin} is bigger than 100 MB. For a first project, start with a part of it.")
    cut = {kind: sum(one.get("cut", {}).get(kind, 0) for _, one in tables) for kind in LEFT_OUT}
    return {**table, "rows": rows, "content": content, "files": [file.name for file, _ in tables], "cut": {kind: number for kind, number in cut.items() if number}}


def cell(value):
    """A value of a JSON or Parquet file as text, as a CSV would have it."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float):
        return format(decimal.Decimal(repr(value)), "f")
    if isinstance(value, decimal.Decimal):
        return format(value, "f")
    if isinstance(value, datetime.datetime):
        if value.tzinfo:
            value = value.astimezone(datetime.timezone.utc).replace(tzinfo=None)
        return value.strftime("%Y-%m-%d" if value.time() == datetime.time() else "%Y-%m-%d %H:%M:%S")
    if isinstance(value, datetime.date):
        return value.isoformat()
    if isinstance(value, bytes):
        return ""
    if isinstance(value, (dict, list, tuple)):  # what is inside a row stays as JSON text, in its column
        return json.dumps(value, ensure_ascii=False, default=str)
    return str(value)


def rows_to_csv(records, file):
    if not records or not all(isinstance(record, dict) for record in records):
        raise SourceError(f"{file.name} does not look like a table: it needs a list of rows like {{\"id\": 1, \"name\": \"...\"}}.")
    names = list(dict.fromkeys(name for record in records for name in record))
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows([names, *([cell(record.get(name)) for name in names] for record in records)])
    return out.getvalue().encode("utf-8")


def json_to_csv(file):
    """A JSON file: a list of rows, an object with a list of rows inside (value, data, items...), or one row per line (JSON Lines)."""
    text = file.read_text(encoding="utf-8-sig")
    try:
        found = json.loads(text)
    except json.JSONDecodeError:
        try:
            found = [json.loads(line) for line in text.splitlines() if line.strip()]
        except json.JSONDecodeError as error:
            raise SourceError(f"{file.name} is not a JSON file that can be read: {error}") from None
    if isinstance(found, dict):
        lists = [name for name, value in found.items() if isinstance(value, list)]
        found = found["value" if "value" in lists else lists[0]] if lists else [found]
    return rows_to_csv(found, file)


def parquet_to_csv(file):
    try:
        import pyarrow.parquet
    except ImportError:
        raise SourceError("To read Parquet files, run: pip install pyarrow") from None
    table = pyarrow.parquet.read_table(file)
    # a time with a time zone, as the same moment in UTC, as cell() writes it: without this, Python on Windows needs the package tzdata to read it
    utc = pyarrow.schema([field.with_type(pyarrow.timestamp(field.type.unit)) if pyarrow.types.is_timestamp(field.type) and field.type.tz else field for field in table.schema])
    return rows_to_csv(table.cast(utc).to_pylist(), file)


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
    if column["format"] in NAMED:
        return named_date(value, column["format"])
    if column["format"] in SHAPES and not re.fullmatch(SHAPES[column["format"]], value):
        return None
    forms = DATE_FORMATS[column["format"]]
    for form in forms if isinstance(forms, tuple) else (forms,):
        try:
            return datetime.datetime.strptime(value, form)
        except ValueError:
            pass
    return None


def guess(values, delimiter):
    """The type that fits most of the values of a column, and what is not certain about it."""
    filled = [value for value in values if value]
    if not filled:
        return {"type": "text"}, []
    if any(re.fullmatch(r"0\d+", value) for value in filled):
        return {"type": "text"}, ["has codes that start with 0: kept as text"]
    if all(re.fullmatch(r"(19|20)\d{6}", value) and convert(value, {"type": "date", "format": "yyyyMMdd"}) for value in filled):  # before the numbers: it is also a whole number
        return {"type": "date", "format": "yyyyMMdd"}, []
    counts = collections.Counter(filled)  # the same day is in many rows: it is read only once

    def fits(column):
        """Which part of the values can be read like that, from 0 to 1. It gives up, with a 0, as soon as it cannot be nine of every ten: there are many ways of writing a date to try, and with less than that no one is good."""
        good = len(filled)
        for value, times in counts.items():
            if convert(value, column) is None:
                good -= times
                if good / len(filled) < 0.9:
                    return 0
        return good / len(filled)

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
        twin = re.sub(r"^(d/M|M/d)/", lambda start: "M/d/" if start[1] == "d/M" else "d/M/", best)  # the same format with the day and the month the other way round
        doubt = twin != best and twin in dates and fits({"type": "date", "format": best}) == fits({"type": "date", "format": twin})
        return {"type": "datetime" if "H" in best or "h" in best else "date", "format": best}, ["ASK: is the day or the month first?"] if doubt else []
    looks_like_a_date = sum(bool(re.match(r"\d{4}-\d\d-\d\d|\d\d?/\d\d?/\d\d", value)) for value in filled) / len(filled) >= 0.9
    return {"type": "text"}, ["looks like a date, but this guide cannot read its format: kept as text"] if looks_like_a_date else []


def tidy(row):
    return tuple(value.strip(SPACES) or None for value in row)


def look(origin):
    """What a file or a web address looks like, without showing any of its values."""
    table = read(origin)
    return {"origin": origin, **facts(table["names"], table["header"], table["rows"], table["delimiter"]), **{field: table[field] for field in ("files", "cut") if table.get(field)}}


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
    key = next(([name] for name in sorted(codes, key=lambda name: name != "id") if columns[name]["different"] == len(unique)), [])  # a title may not repeat today: an id never does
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


PAGES_AT_MOST = 1000
COUNTER = re.compile(r"\{(\d+)[+ ](\d+)\}")  # page={1+1}, offset={0+100}: where it starts and how much it grows. In an address, + can arrive as a space
CURSOR = re.compile(r"\{next(?::(.*))?\}")  # cursor={next}: the token that the answer gives for the next page. {next:*}: and * the first time
SINCE_LINE = "\n    since = null,\n"


def web_query(web, since=None):
    """The query of an address that answers with JSON: all its pages, as one table with the columns that it had when it was looked at.

    web: base (the address of the connection, as it is), relative and asked (the rest of the address), list (the field that has the rows,
    or "" if the answer is the list), columns, and pages, how it goes from page to page:
      {"by": "link", "field": [...]}   the answer has the address of the next page in that field (OData, "next", links.next)
      {"by": "counter", "name", "start", "step"}   a part of the address grows: page=1, 2, 3 or offset=0, 100, 200
      {"by": "cursor", "name", "field": [...], "start"}   that part of the address takes the token that the answer gives in that field
    or None: one page. A header Link (GitHub, GitLab) cannot be followed: Power Query in Fabric does not show that header. They count pages too. It stops when there is no next page or, with a counter or a cursor, when a page comes empty. A page that comes
    again, or too many pages, stop the load with an error: half a source is never loaded.
    since: a part of the address that asks only for what is new, like "updated_since={since}". The query starts then with since = null,
    which the bronze notebook replaces by the last value that bronze has. {since_date} is its first 10 letters, the date.
    """
    pages = web.get("pages") or {}
    by, lines = pages.get("by"), []
    asked = "[" + ", ".join(f"{m_name(name)} = {m_value(value)}" for name, value in web["asked"].items()) + "]"
    if since:
        name, _, value = since.partition("=")
        lines += ["since = null",
                  'since_text = if since = null then "" else if since is text then since else if since is datetime then DateTime.ToText(since, [Format = "yyyy-MM-ddTHH:mm:ss"]) '
                  'else if since is date then Date.ToText(since, [Format = "yyyy-MM-dd"]) else Text.From(since, "en-US")',
                  f'asked = {asked} & (if since = null then [] else [{m_name(name.strip())} = Text.Replace(Text.Replace({m_value(value)}, "{{since}}", since_text), "{{since_date}}", Text.Start(since_text, 10))])']
    else:
        lines.append(f"asked = {asked}")
    start = {"counter": lambda: f" & [{m_name(pages['name'])} = {m_value(str(pages['start']))}]", "cursor": lambda: f" & [{m_name(pages['name'])} = {m_value(pages['start'])}]" if pages.get("start") else ""}
    lines += [f"base = {m_value(web['base'])}",
              f"first = [relative = {m_value(web['relative'])}, query = asked{start[by]() if by in start else ''}]",
              'open = (at) => let response = Web.Contents(base, (if at[relative] = "" then [] else [RelativePath = at[relative]]) & (if Record.FieldCount(at[query]) = 0 then [] else [Query = at[query]])) '
              "in [body = Json.Document(response)]",
              "rows_of = (page) => " + (f"Record.Field(page[body], {m_value(web['list'])})" if web["list"] else "page[body]")]
    if not by:
        lines.append("pages = {rows_of(open(first))}")
    else:
        field = "page[body]"
        for name in pages.get("field") or []:
            field = f"Record.Field({field}, {m_value(name)})"
        if by == "link":
            lines += ['root = Text.TrimEnd(base, "/")',
                      'address = (at) => root & (if at[relative] = "" then "" else "/" & at[relative]) & (if Record.FieldCount(at[query]) = 0 then "" else "?" & Uri.BuildQueryString(at[query]))',
                      'go = (at, link) => let whole = if Text.StartsWith(link, "http://") or Text.StartsWith(link, "https://") then link else Uri.Combine(address(at), link), parts = Text.Split(Text.Range(whole, Text.Length(root)), "?"), asked = Text.Combine(List.Skip(parts, 1), "?") in\n'
                      '        if not (whole = root or Text.StartsWith(whole, root & "/") or Text.StartsWith(whole, root & "?")) then error ("The next page is outside the address of the connection: " & whole)\n'
                      '        else [relative = Text.Trim(parts{0}, "/"), query = if asked = "" then [] else Uri.Parts("http://localhost/?" & asked)[Query]]']
            lines.append(f'following = (page, at, number) => let link = try {field} otherwise null in if link is text and link <> "" then go(at, link) else null')
        elif by == "counter":
            lines.append(f"following = (page, at, number) => if List.IsEmpty(rows_of(page)) then null else [relative = at[relative], query = at[query] & [{m_name(pages['name'])}"
                         f" = Text.From({pages['start']} + {pages['step']} * number)]]")
        else:
            lines.append(f'following = (page, at, number) => let token = try {field} otherwise null in if List.IsEmpty(rows_of(page)) or token = null or token = "" then null '
                         f"else [relative = at[relative], query = at[query] & [{m_name(pages['name'])} = Text.From(token)]]")
        lines.append("pages = List.Generate(\n"
                     "        () => [at = first, number = 1, page = open(first)],\n"
                     "        each [page] <> null,\n"
                     "        each let target = following([page], [at], [number]) in\n"
                     "            if target = null then [page = null]\n"
                     f'            else if target = [at] or [number] >= {PAGES_AT_MOST} then error (if target = [at] then "The source gives the same page again" else "More than {PAGES_AT_MOST} pages. Ask for bigger pages in the address, or for fewer rows")\n'
                     "            else let page = open(target) in\n"
                     '            if not List.IsEmpty(rows_of(page)) and page[body] = [page][body] then error "The source gives the same page again: it does not change from page to page"\n'
                     "            else [at = target, number = [number] + 1, page = page],\n"
                     "        each rows_of([page]))")
    lines += ["names = {" + ", ".join(m_value(name) for name in web["columns"]) + "}",
              "found = List.Transform(List.Combine(pages), each Record.SelectFields(_, names, MissingField.UseNull))"]
    return "let\n" + ",\n".join("    " + line for line in lines) + "\nin\n    Table.FromRecords(found, names)"


def clean(origin, spec):
    """The same cleaning as the silver notebook, done here. Several files are batches that came one after the other:
    for each key, the version of the last batch wins, as when silver updates its rows."""
    best, names = {}, None

    def place(column):  # the plan can give a column another name: then it is found by the one it has in the file
        if column in names:
            return names.index(column)
        return table["header"].index(spec["columns"][column]["original"])

    for batch, file in enumerate([origin] if isinstance(origin, (str, pathlib.Path)) else origin):
        table = read(str(file))
        if names not in (None, table["names"]):
            raise SourceError(f"{file} does not have the same columns as the files before it.")
        names = table["names"]
        for row in filter(any, map(tidy, table["rows"])):
            key = tuple(row[place(name)] for name in spec["key"]) if spec["key"] else tuple(row)
            rank = (batch, tuple((value is not None, value or "") for value in row))
            if key not in best or rank > best[key][0]:  # same key, different values: the last batch and, inside it, the last one in order
                best[key] = (rank, row)
    rows = [row for _, row in best.values() if all(row[place(name)] is not None for name in [*spec["key"], *spec["required"]])]
    return [{name: convert(row[place(name)], details) for name, details in spec["columns"].items()} for row in rows]


def tree_of(expression):
    """A calculation in its parts, as Python reads them. Nothing of it is run."""
    try:
        with warnings.catch_warnings():  # Python complains aloud about some texts with a \, and here they are not code
            warnings.simplefilter("ignore")
            return ast.parse(expression, mode="eval").body
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        raise SourceError(f"'{expression}' is not a calculation. One is written like units * price, 1 if kind == 'Lost time' else 0, or days(opened, closed)."
                          + " Inside a text, a \\ is written twice." * ("\\" in expression)) from None


def conditional(expression):
    """If a total has more than columns, numbers and + - * /: a condition, or the time between two dates."""
    return any(isinstance(node, (ast.IfExp, ast.Call, ast.Compare, ast.BoolOp)) for node in ast.walk(tree_of(expression)))


def parts_of(tree, added=False):
    """A calculation and everything inside it, from the outside in, but for the names days and hours: they are words of this language, and not columns.
    added: only what is added up, without the conditions and without the dates."""
    found = [tree]
    for node in found:  # it grows while it is read
        if isinstance(node, ast.Call):
            found += [] if added else node.args
        elif isinstance(node, ast.IfExp) and added:
            found += [node.body, node.orelse]
        else:
            found += ast.iter_child_nodes(node)
    return found


def parse(expression, columns):
    """A calculation with columns, numbers and + - * /, with conditions, and with the time between two dates. Anything else is refused, and the reason says how it is written.
    What to_sql and value_of have to know stays in the kind of each part: a column has its type, and a comparison of dates says if it looks only at their days."""
    try:
        tree = tree_of(expression)
    except SourceError as error:
        if own := [word for word in re.findall(NAMES, expression) if keyword.iskeyword(word) and f"{word}_" in columns]:  # safe_name gave it another name
            raise SourceError(f"{error} The column {own[0]} is called {own[0]}_ here.") from None
        raise

    def said(node):
        return ast.get_source_segment(expression, node)

    def kind_of(node):
        node.kind = columns.get(node.id, {}).get("type")
        return node.kind

    def number(node):
        """What gives a number: what is added up, or one side of a comparison."""
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            number(node.left)
            number(node.right)
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            number(node.operand)
        elif isinstance(node, ast.IfExp):
            condition(node.test)
            number(node.body)
            number(node.orelse)
        elif isinstance(node, ast.Call):
            between(node)
        elif isinstance(node, ast.Name):
            if kind_of(node) not in ("integer", "decimal"):
                raise SourceError(f"'{node.id}' in '{expression}' is not a column with numbers.")
        elif isinstance(node, (ast.Compare, ast.BoolOp)):
            raise SourceError(f"'{said(node)}' is a condition, and a total adds up numbers. Write 1 if {said(node)} else 0.")
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            raise SourceError(f"{said(node)} in '{expression}' is a text, and a total adds up numbers.")
        elif not isinstance(node, ast.Constant) or type(node.value) not in (int, float):
            raise SourceError(f"'{expression}' can only have columns, numbers and + - * /, conditions such as 1 if kind == 'Lost time' else 0, days(opened, closed) and hours(opened, closed).")

    def between(node):
        """days(opened, closed) or hours(opened, closed)."""
        name = getattr(node.func, "id", None)
        if name not in ("days", "hours"):
            raise SourceError(f"'{said(node.func)}' in '{expression}' cannot be used in a total. Only these two can: days(opened, closed) and hours(opened, closed).")
        if node.keywords or len(node.args) != 2 or not all(isinstance(one, ast.Name) for one in node.args):
            raise SourceError(f"'{said(node)}' needs two columns with dates, first the one where it begins: {name}(opened, closed).")
        for one in node.args:
            if SIDES.get(kind_of(one)) != "a date":
                raise SourceError(f"'{one.id}' in '{expression}' is not a column with dates.")
        if short := [one.id for one in node.args if name == "hours" and one.kind == "date"]:
            raise SourceError(f"'{short[0]}' has only the day, and hours needs the time too. Write days({', '.join(one.id for one in node.args)}).")

    def side(node):
        """What there is at one side of a comparison."""
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return "a text"
        if not isinstance(node, ast.Name):
            number(node)
            return "a number"
        if not kind_of(node):
            raise SourceError(f"'{node.id}' in '{expression}' is not a column. If it is a text, it goes in quotes: '{node.id}'.")
        return SIDES.get(node.kind, "something else")

    def condition(node):
        """One comparison, or several of them with and / or."""
        if isinstance(node, ast.BoolOp):
            for one in node.values:
                condition(one)
            return
        if not isinstance(node, ast.Compare):
            name = said(node) if isinstance(node, (ast.Name, ast.BinOp, ast.Call)) else "units"
            raise SourceError(f"'{said(node)}' in '{expression}' does not compare anything. Write what it has to be, such as {name} {'is not None' if isinstance(node, ast.Name) and side(node) != 'a number' else '> 0'}.")
        sides = [node.left, *node.comparators]
        if len(sides) > 2:
            apart = " and ".join(ast.unparse(ast.Compare(one, [op], [two])) for one, op, two in zip(sides, node.ops, sides[1:]))
            raise SourceError(f"'{said(node)}' compares more than two things. Write it in parts: {apart}.")
        (left, right), op, listed = sides, node.ops[0], isinstance(node.ops[0], (ast.In, ast.NotIn))
        same = "!=" if isinstance(op, (ast.IsNot, ast.NotIn, ast.NotEq)) else "=="
        if isinstance(op, (ast.Is, ast.IsNot)):
            if not isinstance(right, ast.Constant) or right.value is not None:
                raise SourceError(f"After is there can only be None, which is a column with nothing in it. Write {said(left)} {same} {said(right)}, and not '{said(node)}'.")
            if not isinstance(left, ast.Name):
                raise SourceError(f"Only a column can be None, and '{said(left)}' is more than that. Ask for each of its columns.")
            side(left)
            return
        if gap := next((other for one, other in (sides, sides[::-1]) if isinstance(one, ast.Constant) and one.value is None), None):
            raise SourceError(f"Nothing is the same as None, not even an empty column. Write {said(gap)} is {'not ' * (same == '!=')}None, and not '{said(node)}'.")
        if listed:
            if not isinstance(right, (ast.List, ast.Tuple)) or not right.elts:
                raise SourceError(f"'{said(node)}' needs a list after in, with something in it, such as ('One', 'Two') or (1, 2)." + (f" For only one, write {said(left)} {same} {said(right)}." if isinstance(right, ast.Constant) else ""))
            sides = [left, *right.elts]
            if not all(isinstance(one.operand if isinstance(one, ast.UnaryOp) else one, ast.Constant) and getattr(one, "value", 0) is not None for one in right.elts):
                raise SourceError(f"The list of '{said(node)}' can only have texts in quotes, or numbers. If the column can also be empty, that is asked apart, with is None.")
        kinds = list(dict.fromkeys(map(side, sides)))
        if len(kinds) > 1:
            raise SourceError(f"'{said(node)}' compares {kinds[0]} with {kinds[1]}. " + ("A date can only be compared with another column with dates." if "a date" in kinds else "A text goes in quotes, and a number goes without them."))
        if kinds == ["a text"] and not listed and not isinstance(op, (ast.Eq, ast.NotEq)):
            raise SourceError(f"Two texts can only be compared with == or !=, and not as in '{said(node)}'.")
        if kinds == ["a text"] and not any(isinstance(one, ast.Name) for one in sides):
            raise SourceError(f"'{said(node)}' does not look at any column.")
        node.kind = None if kinds != ["a date"] else "days" if "date" in (left.kind, right.kind) else "moments"

    if any(isinstance(node, ast.Not) for node in ast.walk(tree)):
        raise SourceError(f"'{expression}' has a not, and here it is not used. Write != or not in, or the opposite comparison.")
    number(tree)
    more = conditional(expression)
    for node in parts_of(tree):
        if more and isinstance(node, ast.BinOp) and not isinstance(node.op, ast.Div):
            node.wide = most(node) is None and None not in (most(node.left), most(node.right))
        if not isinstance(node, ast.Constant) or node.value is None:
            continue
        if isinstance(node.value, str):
            if not 1 <= len(node.value) <= 200 or any(unicodedata.category(letter) in ("Cc", "Cs", "Zl", "Zp") for letter in node.value):
                raise SourceError(f"A text of '{expression}' has to have from 1 to 200 letters, in one line and without tabs. A column with nothing in it is asked with is None." + " A \\ is written twice." * ("\\" in expression))
            if "${" in node.value:
                raise SourceError(f"A text of '{expression}' has ${{ in it, and Fabric would put there the value of one of its settings. This guide cannot use it.")
        elif node.value == float("inf"):
            raise SourceError(f"'{expression}' has a number that is too big.")
        elif more and (type(node.value) is float or node.value >= 2 ** 63):
            node.kind = "decimal"
    return tree


def most(node):
    """The biggest number that a part can give when Spark works it out in 32 bits, as it does with the days and with the numbers that are written. None if it has more room than that."""
    if isinstance(node, ast.Constant):
        return node.value if type(node.value) is int and node.value < ROOM else None
    if isinstance(node, ast.UnaryOp):
        return most(node.operand)
    if isinstance(node, ast.Call):
        return 3_652_058 if node.func.id == "days" else None  # from the year 1 to the 9999
    if isinstance(node, ast.IfExp):
        sides, together = (most(node.body), most(node.orelse)), max
    elif isinstance(node, ast.BinOp) and not isinstance(node.op, ast.Div):
        sides, together = (most(node.left), most(node.right)), (lambda sides: sides[0] * sides[1]) if isinstance(node.op, ast.Mult) else sum
    else:
        return None
    return None if None in sides or together(sides) >= ROOM else together(sides)


def columns_in(expression, columns):
    """The columns that a calculation uses, also the ones of its conditions."""
    return [node.id for node in parts_of(parse(expression, columns)) if isinstance(node, ast.Name)]


def numbers_in(expression, columns):
    """The columns with the numbers that are added up. Not the ones of a condition, nor the dates of days and hours: a row without them is still good."""
    return [node.id for node in parts_of(parse(expression, columns), added=True) if isinstance(node, ast.Name)]


def whole(expression, columns):
    """If a total never has decimals. What a condition compares does not count, because it is not added up."""
    parts = parts_of(parse(expression, columns), added=True)
    if not conditional(expression):
        return "/" not in expression and all(columns[name]["type"] == "integer" for name in columns_in(expression, columns))
    return not any(isinstance(one, ast.Div) or isinstance(one, ast.Call) and one.func.id == "hours" or isinstance(one, (ast.Name, ast.Constant)) and one.kind == "decimal" for one in parts)


def renamed(expression, names):
    """The same calculation when its columns have other names, {old: new}. Its texts and the words of the language stay."""
    return re.sub(NAMES, lambda word: names.get(word.group(0), word.group(0)), expression)


def to_sql(node):
    """A calculation of parse, written for Spark. One with only columns, numbers and + - * / is always written in the same way: the notebooks that people already have depend on it."""
    if isinstance(node, ast.BinOp):
        left = to_sql(node.left)
        if getattr(node, "wide", False):  # over 32 bits Spark goes round without saying so: days(start, end) * 1440, with an end in the year 9999, would be a negative number
            left = f"CAST({left} AS BIGINT)"
        return f"({left} {OPERATORS[type(node.op)][1]} {to_sql(node.right)})"
    if isinstance(node, ast.UnaryOp):
        return f"(-{to_sql(node.operand)})"
    if isinstance(node, ast.IfExp):
        return f"CASE WHEN {to_sql(node.test)} THEN {to_sql(node.body)} ELSE {to_sql(node.orelse)} END"
    if isinstance(node, ast.BoolOp):
        return f"({(' AND ' if isinstance(node.op, ast.And) else ' OR ').join(map(to_sql, node.values))})"
    if isinstance(node, ast.Call):
        start, end = map(to_sql, node.args)  # Spark wants the end first
        return f"datediff({end}, {start})" if node.func.id == "days" else f"((unix_timestamp({end}) - unix_timestamp({start})) / 3600.0D)"
    if isinstance(node, ast.Compare):
        left, op, right = node.left, node.ops[0], node.comparators[0]
        if isinstance(op, (ast.Is, ast.IsNot)):
            return f"{to_sql(left)} IS {'NOT ' * isinstance(op, ast.IsNot)}NULL"
        if isinstance(op, (ast.In, ast.NotIn)):
            return f"{to_sql(left)} {'NOT ' * isinstance(op, ast.NotIn)}IN ({', '.join(map(to_sql, right.elts))})"
        left, right = (f"to_date({to_sql(one)})" if node.kind == "days" and one.kind == "datetime" else to_sql(one) for one in (left, right))
        return f"{left} {COMPARES[type(op)][1]} {right}"
    if isinstance(node, ast.Name):
        return f"`{node.id}`"
    if isinstance(node.value, str):  # with \\ and \': two quotes in a row are for Spark two texts, one after the other
        return "'" + node.value.replace("\\", "\\\\").replace("'", "\\'") + "'"
    return repr(node.value) + "D" * (node.kind == "decimal")  # without the D, 0.21 is for Spark an exact decimal: it rounds what it divides, and it comes to the notebook as something that JSON cannot write


def since_1970(value):
    """How long after the beginning of 1970 a date is, as Spark keeps it, in UTC: the dates of an API can say the hour of another place."""
    return value.replace(tzinfo=None) - datetime.datetime(1970, 1, 1) - (value.utcoffset() or datetime.timedelta())


def holds(node, row):
    """If a row meets a condition. With an empty value no comparison is true, not even !=: in SQL it is unknown, and then CASE goes to its ELSE. It is the same because nothing here turns an answer around: there is no not."""
    if isinstance(node, ast.BoolOp):
        return (all if isinstance(node.op, ast.And) else any)(holds(one, row) for one in node.values)
    left, op, right = value_of(node.left, row), node.ops[0], node.comparators[0]
    if isinstance(op, (ast.Is, ast.IsNot)):
        return (left is None) == isinstance(op, ast.Is)
    if isinstance(op, (ast.In, ast.NotIn)):
        return left is not None and (left in [value_of(one, row) for one in right.elts]) == isinstance(op, ast.In)
    right = value_of(right, row)
    if left is None or right is None:
        return False
    if node.kind:
        left, right = since_1970(left), since_1970(right)
    return COMPARES[type(op)][0](*(left.days, right.days) if node.kind == "days" else (left, right))


def value_of(node, row):
    """What a calculation of parse gives in a row, worked out here. It has to be the same as what Spark makes of to_sql, also when something is empty."""
    if isinstance(node, ast.Name):
        return row.get(node.id)
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.IfExp):
        return value_of(node.body if holds(node.test, row) else node.orelse, row)
    if isinstance(node, ast.UnaryOp):
        value = value_of(node.operand, row)
        return None if value is None else -value
    left, right = (value_of(one, row) for one in (node.args if isinstance(node, ast.Call) else (node.left, node.right)))
    if left is None or right is None:
        return None
    if isinstance(node, ast.Call):
        start, end = since_1970(left), since_1970(right)
        days = end.days - start.days
        return days if node.func.id == "days" else (days * 86400 + end.seconds - start.seconds) / 3600.0  # in whole seconds, as Spark counts them
    if isinstance(node.op, ast.Div) and right == 0:
        return None
    return OPERATORS[type(node.op)][0](left, right)


def totals(plan, tables=None):
    """The total of each measure, worked out here from the files, or from the clean rows of each table if they are given.
    None when the source is not a file."""
    if tables is None:
        if plan["source"] in ("fabric", "connection"):
            return None
        tables = {name: clean(spec["from"], spec) for name, spec in plan["tables"].items()}
    gold = plan["gold"]
    rows = tables[gold["main"]]
    for join in gold["joins"]:
        found = {row[join["lookup_column"]]: row for row in tables[join["table"]]}
        rows = [{**found.get(row.get(join["main_column"]), {}), **row} for row in rows]  # in a chain, the column comes from the table joined before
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
    """The columns the gold table can use: those of the main table and those of the tables joined to it, also in a chain.
    A column that is in two of them comes from the first one."""
    gold, columns = plan["gold"], {}
    for name in [gold["main"], *(join["table"] for join in gold["joins"])]:
        columns = {**plan["tables"][name]["columns"], **columns}
    return columns
