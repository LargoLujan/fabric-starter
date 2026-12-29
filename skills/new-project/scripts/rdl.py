"""The report to print: its RDL, which is the file of a paginated report, and what looks if it is right before it goes to Fabric.

Everything comes from the plan, and nothing is asked here. The same plan gives always the same file, byte by byte: that is how paper.py knows if the one in Fabric is from before a change.
The names of its parts, and what each one has inside, are the ones that the web editor of Microsoft writes (the sample of a paginated report in fabric-cicd, MIT).
"""
import collections
import math
import re
import xml.etree.ElementTree as ET

from definitions import TEXTS, dax_column, groups_of, label, number_format, totals_of
from sources import safe_name

MAIN = "http://schemas.microsoft.com/sqlserver/reporting/2016/01/reportdefinition"
NAMES = {"MustUnderstand": "df", "xmlns": MAIN, "xmlns:rd": "http://schemas.microsoft.com/SQLServer/reporting/reportdesigner", "xmlns:df": f"{MAIN}/defaultfontfamily"}
READS = 'Data Source=pbiazure://api.powerbi.com/;Identity Provider="https://login.microsoftonline.com/common, https://analysis.windows.net/powerbi/api, f0b72488-7082-488a-a7e8-eada97bd842d";Initial Catalog=sobe_wowvirtualserver-{};Integrated Security=ClaimsToken'
SIZES = {"a4": (2100, 2970), "letter": (2159, 2794)}  # each sheet, in hundredths of a centimeter: they are whole numbers, so the widths of a table add up exactly
SIDE, ENDS = 200, 150  # its margins: at each side, where the holes of a folder go, and above and below
HEAD, FOOT, TITLES, ROW = 180, 90, 70, 55  # the height of what goes on each sheet, of the titles of the table, and of each row
LABEL, TOTAL = 430, 310  # the least width for the names of the rows, and the one of each total: a number of thirteen figures with its decimals
LETTERS = ("Segoe UI", "Arial", "Calibri", "Cambria", "Candara", "Consolas", "Constantia", "Corbel", "Courier New", "Franklin Gothic Medium", "Georgia", "Palatino Linotype", "Tahoma", "Times New Roman", "Trebuchet MS", "Verdana")  # the ones that Windows 11 has are the ones that come out right in a PDF
DATES = {"StartDate": "PaperFirst", "EndDate": "PaperLast"}  # what is asked about the dates, and the column of the first and of the last one
SAID = 12  # how many values that somebody chose are said one by one
WORDS = {
    "en": {"StartDate": "From", "EndDate": "To", "period": ("From ", " to "), "by": "By {columns}", "and": "and", "all": "everything", "of": " of ", "total": "Total", "made": "Made on ", "page": "Page ",
           "nothing": "There is nothing with what was chosen. Choose other dates or other values.", "what": "{totals}, by {columns}"},
    "es": {"StartDate": "Desde", "EndDate": "Hasta", "period": ("Del ", " al "), "by": "Por {columns}", "and": "y", "all": "todo", "of": " de ", "total": "Total", "made": "Hecho el ", "page": "Página ",
           "nothing": "No hay nada con lo que se ha elegido. Elige otras fechas u otros valores.", "what": "{totals}, por {columns}"},
}


# ---------------------------------------------------------------- what the paper has

def room(paper):
    """The width for the table: the sheet without its margins. One millimeter more, and a blank page would come out behind each one."""
    return (max if paper["landscape"] else min)(SIZES[paper["size"]]) - 2 * SIDE


def most(paper):
    """How many totals fit side by side."""
    return (room(paper) - LABEL) // TOTAL


def lines(paper):
    """How many rows go on a sheet."""
    return ((min if paper["landscape"] else max)(SIZES[paper["size"]]) - 2 * ENDS - HEAD - FOOT - TITLES) // ROW


def day_of(plan, paper):
    """The column of dates that is asked before the paper opens. None if no dates are asked."""
    return next((column for column in paper["ask"] if groups_of(plan)[column] == "date"), None)


def lists_of(plan, paper):
    """The columns that are asked with a list of their values, and the name of the question that brings each list."""
    return {column: f"Values{number}" for number, column in enumerate([column for column in paper["ask"] if column != day_of(plan, paper)], 1)}


def parameter(column):
    """The name of what is asked about a column. It goes in the links, so it has no accents and no spaces."""
    name = safe_name(column)
    return f"by_{name}" if name in ("startdate", "enddate") else name


def fields_of(plan, paper):
    """The columns that the paper reads, and the simple name of each one inside it: the one of the sections, the one of the rows, and the ones that are only asked."""
    found = ({paper["group"]: "PaperSection"} if paper["group"] else {}) | {paper["rows"]: "PaperRow"}
    return found | {column: f"PaperAsk{number}" for number, column in enumerate([column for column in lists_of(plan, paper) if column not in found], 1)}


def as_text(plan, column):
    """A column as a text, written for DAX. What is empty has a name too: a list of values has no place for something empty, and those rows would be missing from the total."""
    name, kind = dax_column(plan, column), groups_of(plan)[column]
    text = f'FORMAT({name}, "yyyy-MM-dd")' if kind == "date" else f'FORMAT({name}, "General Number", "{TEXTS[plan["language"]]["culture"]}")' if kind == "decimal" else f'{name} & ""'  # 7,5 is always written in the same way, whoever asks
    return f'IF({text} = "", "{TEXTS[plan["language"]]["none"]}", {text})'


def saved_as(plan):
    """How each total is called when the paper is saved as data, {total: name}: as its column of gold. Two totals can have names that only an accent or a sign makes different, and their columns never do."""
    return {measure["name"]: column for column, measure in totals_of(plan).items()}


def questions(plan, paper):
    """What the paper asks the model, in DAX: {name: question}. In them, @StartDate and @EndDate are the dates that somebody chose, written as 2026-01-31.
    What comes back has simple names: no accent, quote or bracket of the plan gets into the rest of the file."""
    found, day, given = {}, day_of(plan, paper), ""
    if day:
        date = dax_column(plan, day)
        found["Dates"] = f'EVALUATE\n\tROW("PaperFirst", MIN({date}), "PaperLast", MAX({date}))'
        first, last = (f"DATE(VALUE(LEFT(@{name}, 4)), VALUE(MID(@{name}, 6, 2)), VALUE(RIGHT(@{name}, 2)))" for name in DATES)
        # the last day goes whole, also if the dates had a time. And a row without a date only comes when every date is asked for: like that, the total is the one of the model
        given = (f"\tVAR PaperFrom = {first}\n\tVAR PaperTo = {last}\n"
                 f"\tVAR PaperDays = FILTER(VALUES({date}), ({date} >= PaperFrom && {date} < PaperTo + 1) || (ISBLANK({date}) && PaperFrom <= MIN({date}) && MAX({date}) < PaperTo + 1))\n")
    for column, name in lists_of(plan, paper).items():
        found[name] = f'EVALUATE\n\tSELECTCOLUMNS(VALUES({dax_column(plan, column)}), "PaperValue", {as_text(plan, column)}, "PaperPlace", {dax_column(plan, column)})\nORDER BY\n\t[PaperPlace]'
    columns = fields_of(plan, paper)
    totals = {f"PaperTotal{number}": f"[{name}]" for number, name in enumerate(paper["totals"], 1)}
    groups = [dax_column(plan, column) for column in columns]
    shown = {name: dax_column(plan, column) if name == "PaperRow" and groups_of(plan)[column] == "date" else as_text(plan, column) for column, name in columns.items()}
    order = {f"PaperPlace{number}": name for number, name in enumerate(groups[:2 if paper["group"] else 1], 1)}
    result = {**shown, **{name: f"[{name}]" for name in totals}, **order}
    found["Rows"] = (f"DEFINE\n{given}\tVAR PaperRows = SUMMARIZECOLUMNS({', '.join([*groups, *(['PaperDays'] if day else []), *[f'{chr(34)}{name}{chr(34)}, {total}' for name, total in totals.items()]])})\n"
                     f"EVALUATE\n\tSELECTCOLUMNS(PaperRows, {', '.join(f'{chr(34)}{name}{chr(34)}, {value}' for name, value in result.items())})\nORDER BY\n\t{', '.join(f'[{name}]' for name in order)}")
    return found


# ---------------------------------------------------------------- the file

def part(name, *inside, **attributes):
    """A piece of the file with what goes in it: other pieces, or a text. The library writes the quotes, the accents and the & as they have to be."""
    one = ET.Element(name, attributes)
    for thing in inside:
        if isinstance(thing, str):
            one.text = thing
        elif thing is not None:
            one.append(thing)
    return one


def cm(size):
    return f"{size / 100:g}cm"


def plain(text):
    """A text of the plan, as it is. One that begins with = would be taken for a calculation, and there any kind of double quote ends a text, also the curved ones."""
    return '="' + re.sub('(["“”])', r"\1\1", text) + '"' if text.startswith("=") else text


def run(value, color, size=9, bold=False, form=None):
    """Some text of a box. form: how its number or its date is written."""
    return part("TextRun", part("Value", value), part("Style", part("FontSize", f"{size}pt"), part("FontWeight", "Bold") if bold else None, part("Format", form) if form else None, part("Color", color)))


def box(name, runs, align="Left", back=None, line=None, saved=None, place=None):
    """A box with a text. line: the color of the line under it. saved: the name of its column when the report is saved as data. Without it, it is left out: a total would be one more row there.
    place: where it goes, if it is not in the table: from above, from the left, its height and its width."""
    under = [part("BottomBorder", part("Color", line), part("Style", "Solid"), part("Width", "0.5pt"))] if line else []
    return part("Textbox", part("CanGrow", "true"), part("KeepTogether", "true"), part("DataElementName", saved) if saved else part("DataElementOutput", "NoOutput"),
                part("Paragraphs", part("Paragraph", part("TextRuns", *runs), part("Style", part("TextAlign", align)))),
                *[part(where, cm(size)) for where, size in zip(("Top", "Left", "Height", "Width"), place or ())],
                part("Style", part("Border", part("Style", "None")), *under, part("BackgroundColor", back) if back else None, part("VerticalAlign", "Middle"),
                     *[part(f"Padding{side}", size) for side, size in (("Left", "3pt"), ("Right", "3pt"), ("Top", "2pt"), ("Bottom", "2pt"))]), Name=name)


def row(height, *boxes, whole=False):
    """A row of the table. whole: its only box takes the place of all the others, and each one of them has to be there, empty."""
    cells = [part("TablixCell", part("CellContents", one, part("ColSpan", str(whole)) if whole else None)) for one in boxes] + [part("TablixCell") for _ in range(whole - 1 if whole else 0)]
    return part("TablixRow", part("Height", cm(height)), part("TablixCells", *cells))


def table(plan, paper, colors, top):
    """The table: the titles of its columns, which come again on each page, a section for each group with its total, and the total of everything."""
    words, names, width = WORDS[plan["language"]], paper["totals"], room(paper)
    measures = {measure["name"]: measure for measure in plan["gold"]["measures"]}
    form = {name: number_format(plan, measures[name]) for name in names}
    is_day, count, columns = groups_of(plan)[paper["rows"]] == "date", len(names) + 1, saved_as(plan)

    def numbers(prefix, bold=False, saved=False, **look):
        return [box(f"{prefix}{number}", [run(f"=Sum(Fields!PaperTotal{number}.Value)", colors["text"], bold=bold, form=form[name])], "Right", saved=columns[name] if saved else None, **look) for number, name in enumerate(names, 1)]
    again, closes = (part("TablixMember", part("KeepWithGroup", "After"), part("RepeatOnNewPage", "true")) for _ in range(2)), (part("TablixMember", part("KeepWithGroup", "Before")) for _ in range(2))
    name = f'=IIf(IsNothing(Fields!PaperRow.Value), "{TEXTS[plan["language"]]["none"]}", Fields!PaperRow.Value)' if is_day else "=Fields!PaperRow.Value"
    titles = row(TITLES, *[box(f"Title{number}", [run(plain(title), colors["ink"], bold=True)], "Right" if number else "Left", back=colors["low"]) for number, title in enumerate([label(plan, paper["rows"]), *names])])
    data = row(ROW, box("RowName", [run(name, colors["text"], form="d" if is_day else None)], line=colors["line"], saved=paper["rows"]), *numbers("Row", saved=True, line=colors["line"]))
    each = part("TablixMember", part("Group", part("GroupExpressions", part("GroupExpression", "=Fields!PaperRow.Value")), Name="ByRow"))
    rows, members = [titles, data], [next(again), each]
    if paper["group"]:
        head = row(80, box("SectionName", [run("=Fields!PaperSection.Value", colors["ink"], 11, True)], line=colors["accent"], saved=paper["group"]), whole=count)
        foot = row(60, box("SectionTotal", [run(f'="{words["total"]} " & Fields!PaperSection.Value', colors["text"], bold=True)]), *numbers("Section", bold=True))
        rows = [titles, head, data, foot]
        members[1] = part("TablixMember", part("Group", part("GroupExpressions", part("GroupExpression", "=Fields!PaperSection.Value")), Name="BySection"), part("TablixMembers", next(again), each, next(closes)))
    rows.append(row(70, box("WholeTotal", [run(words["total"], colors["ink"], 10, True)], back=colors["low"]), *numbers("Whole", bold=True, back=colors["low"])))
    members.append(next(closes))
    high = sum(round(float(one.find("Height").text[:-2]) * 100) for one in rows)
    return high, part(
        "Tablix", part("TablixBody", part("TablixColumns", *[part("TablixColumn", part("Width", cm(size))) for size in [width - TOTAL * len(names), *[TOTAL] * len(names)]]), part("TablixRows", *rows)),
        part("TablixColumnHierarchy", part("TablixMembers", *[part("TablixMember") for _ in range(count)])), part("TablixRowHierarchy", part("TablixMembers", *members)),
        part("DataSetName", "Rows"), part("NoRowsMessage", words["nothing"]), part("ToolTip", plain(said(plan, paper, "what"))),
        *[part(where, cm(size)) for where, size in (("Top", top), ("Left", 0), ("Height", high), ("Width", width))], part("Style", part("Border", part("Style", "None"))), Name="Table")


def said(plan, paper, what):
    """What the paper has, in one line: Por Categoría y Producto."""
    words = WORDS[plan["language"]]

    def several(names):
        return f" {words['and']} ".join([", ".join(names[:-1]), names[-1]] if names[1:] else names)
    return words[what].format(totals=several(paper["totals"]), columns=several([label(plan, column) for column in (paper["group"], paper["rows"]) if column]))


def head(plan, paper, colors):
    """What goes at the top of each page: the name of the project, what the paper has and, if they are asked, its dates."""
    words, title, width = WORDS[plan["language"]], plan["project"], room(paper)
    period = [text for before, name in zip(words["period"], DATES) for text in (run(before, colors["soft"]), run(f"=Parameters!{name}.Value", colors["soft"], form="d"))]
    what = [run(plain(said(plan, paper, "by")), colors["soft"]), *([run(". ", colors["soft"]), *period] if day_of(plan, paper) else [])]
    size = 18 if len(title) * 32 <= width else 11  # a title of two lines would not fit in the height of the header
    return [box("ReportTitle", [run(plain(title), colors["ink"], size, True)], place=(0, 0, 90, width)), box("ReportWhat", what, line=colors["accent"], place=(90, 0, 60, width))]


def foot(plan, paper, colors):
    """What goes at the bottom: the day when it was made, and the page. Each number goes alone in its place, because Word only counts the pages of the ones that are like that."""
    words, half = WORDS[plan["language"]], room(paper) // 2
    pages = [run(text, colors["soft"], 8) for text in (words["page"], "=Globals!PageNumber", words["of"], "=Globals!TotalPages")]
    return [box("MadeOn", [run(words["made"], colors["soft"], 8), run("=Globals!ExecutionTime", colors["soft"], 8, form="d")], place=(30, 0, 50, half)), box("PageNumber", pages, "Right", place=(30, half, 50, room(paper) - half))]


def chosen(plan, paper, colors):
    """What somebody chose of each list, above the table: a paper has to say what it has left out. None if there are no lists."""
    words, runs = WORDS[plan["language"]], []
    for column, name in lists_of(plan, paper).items():
        given, all_of_them = f"Parameters!{parameter(column)}", f'CountRows("{name}")'
        runs += [run(plain(f"{'    ' if runs else ''}{label(plan, column)}: "), colors["soft"]),
                 run(f'=IIf({given}.Count = {all_of_them}, "{words["all"]}", IIf({given}.Count > {SAID}, {given}.Count & "{words["of"]}" & {all_of_them}, Join({given}.Value, ", ")))', colors["text"])]
    return box("Chosen", runs, place=(0, 0, 60, room(paper))) if runs else None


def asks(plan, paper):
    """What is asked before the paper opens. If nobody touches anything, everything comes out."""
    def from_question(name, column):
        return part("DataSetReference", part("DataSetName", name), part("ValueField", column))
    dates = [part("ReportParameter", part("DataType", "DateTime"), part("DefaultValue", from_question("Dates", column)), part("Prompt", WORDS[plan["language"]][name]), Name=name) for name, column in DATES.items()] if day_of(plan, paper) else []
    lists = [part("ReportParameter", part("DataType", "String"), part("DefaultValue", from_question(name, "PaperValue")), part("Prompt", plain(label(plan, column))),
                  part("ValidValues", part("DataSetReference", part("DataSetName", name), part("ValueField", "PaperValue"), part("LabelField", "PaperValue"))), part("MultiValue", "true"), Name=parameter(column))
             for column, name in lists_of(plan, paper).items()]
    return dates + lists


def report(plan, model, paper, colors):
    """The whole file. model: the id of the semantic model that it reads. colors: ink, text, soft, line, low and accent, and the font."""
    asked, day, width, above = asks(plan, paper), day_of(plan, paper), room(paper), chosen(plan, paper, colors)
    sets = []
    for name, question in questions(plan, paper).items():
        given = [part("QueryParameter", part("Value", f'=Format(Parameters!{date}.Value, "yyyy-MM-dd")'), Name=date) for date in DATES] if name == "Rows" and day else []
        fields = [*fields_of(plan, paper).values(), *[f"PaperTotal{number}" for number in range(1, len(paper["totals"]) + 1)]] if name == "Rows" else [*DATES.values()] if name == "Dates" else ["PaperValue"]
        only = [part("Filter", part("FilterExpression", f"=Fields!{fields_of(plan, paper)[column]}.Value"), part("Operator", "In"), part("FilterValues", part("FilterValue", f"=Parameters!{parameter(column)}.Value"))) for column in lists_of(plan, paper)] if name == "Rows" else []
        sets.append(part("DataSet", part("Query", part("DataSourceName", "SemanticModel"), part("QueryParameters", *given) if given else None, part("CommandText", question)),
                         part("Fields", *[part("Field", part("DataField", f"[{field}]"), Name=field) for field in fields]), part("Filters", *only) if only else None, Name=name))
    top = 70 if above is not None else 0
    high, rows = table(plan, paper, colors, top)
    across = min(4, max(1, len(asked)))
    places = [part("CellDefinition", part("ColumnIndex", str(number % across)), part("RowIndex", str(number // across)), part("ParameterName", one.get("Name"))) for number, one in enumerate(asked)]
    none = ("Border", part("Style", "None"))
    high_page, wide_page = (sorted(SIZES[paper["size"]], reverse=not paper["landscape"]))
    whole = part(
        "Report", part("df:DefaultFontFamily", colors["font"] if colors["font"] in LETTERS else LETTERS[0]), part("Description", plain(said(plan, paper, "what"))), part("AutoRefresh", "0"),
        part("Language", TEXTS[plan["language"]]["culture"]), part("ConsumeContainerWhitespace", "true"),
        part("DataSources", part("DataSource", part("ConnectionProperties", part("DataProvider", "PBIDATASET"), part("ConnectString", READS.format(model))), part("rd:SecurityType", "None"), Name="SemanticModel")),
        part("DataSets", *sets), part("ReportParameters", *asked) if asked else None,
        part("ReportParametersLayout", part("GridLayoutDefinition", part("NumberOfColumns", str(across)), part("NumberOfRows", str(math.ceil(len(asked) / across))), part("CellDefinitions", *places))) if asked else None,
        part("ReportSections", part(
            "ReportSection", part("Body", part("ReportItems", above, rows), part("Height", cm(top + high)), part("Style")), part("Width", cm(width)),
            part("Page", *[part(name, part("Height", cm(size)), part("PrintOnFirstPage", "true"), part("PrintOnLastPage", "true"), part("ReportItems", *items), part("Style", part(*none)))
                           for name, size, items in (("PageHeader", HEAD, head(plan, paper, colors)), ("PageFooter", FOOT, foot(plan, paper, colors)))],
                 *[part(name, cm(size)) for name, size in (("PageHeight", high_page), ("PageWidth", wide_page), ("LeftMargin", SIDE), ("RightMargin", SIDE), ("TopMargin", ENDS), ("BottomMargin", ENDS))], part("Style")))), **NAMES)
    ET.indent(whole)
    return '<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(whole, encoding="unicode") + "\n"


def needed(question):
    """What a question has to be given: its @names. An @ inside quotes or brackets is part of the name of something."""
    return set(re.findall(r"@(\w+)", re.sub(r"""\[(?:[^\]]|\]\])*\]|'(?:[^']|'')*'|"(?:[^"]|"")*\"""", "", question)))


def asked_in(text, name="Rows"):
    """A question of a file, as it is there: somebody can have changed it by hand. None if there is none with that name."""
    return next((one.findtext(f"{{{MAIN}}}Query/{{{MAIN}}}CommandText") for one in ET.fromstring(text).iter(f"{{{MAIN}}}DataSet") if one.get("Name") == name), None)


# ---------------------------------------------------------------- if it is right

def wrong(text, model):
    """What is not right in a file, before it goes to Fabric. There it would come out as an error when somebody opens it, or as blank pages. model: the id of the model that it has to read."""
    try:
        whole = ET.fromstring(text)
    except ET.ParseError as error:
        return [f"it is not well written: {error}"]
    if whole.tag != f"{{{MAIN}}}Report":
        return ["it is not a paginated report of 2016, which is what this guide writes"]
    problems, find = [], lambda one, path: one.findall("/".join(step if step in (".", "..", "*") or not step else f"{{{MAIN}}}{step}" for step in path.split("/")))

    def need(condition, problem):
        if not condition and problem not in problems:
            problems.append(problem)

    def value(one, name):
        return next((found.text or "" for found in find(one, name)), "")

    def size(one, name):
        found = re.fullmatch(r"(\d+(?:\.\d+)?)(cm|mm|in|pt)", value(one, name))
        need(found, f"{one.get('Name') or one.tag.rpartition('}')[2]} has no {name}, or it is not a size, such as 4.5cm")
        return float(found[1]) * {"cm": 1, "mm": 0.1, "in": 2.54, "pt": 2.54 / 72}[found[2]] if found else 0

    def texts(one):
        return [inside.text for inside in one.iter() if inside.text and inside.text.startswith("=")]

    def ends(members):
        return sum(ends(inside) if (inside := find(one, "TablixMembers/TablixMember")) else 1 for one in members)
    for source in find(whole, "DataSources/DataSource/ConnectionProperties"):
        need(value(source, "DataProvider") == "PBIDATASET" and f"-{model};" in value(source, "ConnectString"), "it does not read the semantic model of this project")
        need(not re.search(r"password|pwd|user id|uid", value(source, "ConnectString"), re.IGNORECASE), "it has a user or a password inside")
    need(find(whole, "DataSources/DataSource"), "it reads no semantic model")
    sets = {one.get("Name"): {field.get("Name") for field in find(one, "Fields/Field")} for one in find(whole, "DataSets/DataSet")}
    asked = {one.get("Name"): one for one in find(whole, "ReportParameters/ReportParameter")}
    sources = {one.get("Name") for one in find(whole, "DataSources/DataSource")}
    named = [one.get("Name") for kind in ("Textbox", "Tablix", "Image", "Line", "Rectangle", "Chart") for one in find(whole, f".//{kind}")]
    scopes = [*sets, *[one.get("Name") for kind in ("Tablix", "Group") for one in find(whole, f".//{kind}")]]
    for name, times in [*collections.Counter(named).items(), *collections.Counter(scopes).items(), *collections.Counter(name.lower() for name in asked).items()]:
        need(times == 1, f"{name} is the name of {times} things, and each one needs its own")
    for one in find(whole, "DataSets/DataSet"):
        name, given, written = one.get("Name"), {inside.get("Name") for inside in find(one, "Query/QueryParameters/QueryParameter")}, needed(value(one, "Query/CommandText"))
        need(value(one, "Query/DataSourceName") in sources, f"{name} asks something that is not there")
        need(given == written, f"in {name}, what the question needs and what it is given are not the same: {', '.join(sorted(given ^ written))}")
        for wanted in set(re.findall(r"Fields!(\w+)", " ".join(texts(one)))) - sets[name]:
            need(False, f"{name} has no field {wanted}")
    for name, one in asked.items():
        for inside in find(one, ".//DataSetReference"):
            need({value(inside, "ValueField"), *([value(inside, "LabelField")] if find(inside, "LabelField") else [])} <= sets.get(value(inside, "DataSetName"), set()), f"the values of {name} come from something that is not there")
    need(sorted(value(one, "ParameterName") for one in find(whole, "ReportParametersLayout/GridLayoutDefinition/CellDefinitions/CellDefinition")) == sorted(asked), "what is asked, and the places where it is asked, are not the same")
    for wanted in set(re.findall(r"Parameters!(\w+)", " ".join(texts(whole)))) - {*asked}:
        need(False, f"nothing called {wanted} is asked, and it is used")
    for inside in find(whole, "DataSets/DataSet/Filters/Filter"):
        several = any(value(asked[name], "MultiValue") == "true" for name in re.findall(r"Parameters!(\w+)", " ".join(texts(inside))) if name in asked)
        need(not several or value(inside, "Operator") == "In", "a list of values is compared as if it were only one: its Operator has to be In")
    for one in find(whole, ".//Tablix"):
        name, columns, rows = one.get("Name"), find(one, "TablixBody/TablixColumns/TablixColumn"), find(one, "TablixBody/TablixRows/TablixRow")
        fields = sets.get(value(one, "DataSetName"), set())
        need(value(one, "DataSetName") in sets, f"{name} shows something that is not asked")
        for wanted in set(re.findall(r"Fields!(\w+)", " ".join(texts(one)))) - fields:
            need(False, f"{name} shows {wanted}, which is not in {value(one, 'DataSetName')}")
        need(ends(find(one, "TablixColumnHierarchy/TablixMembers/TablixMember")) == len(columns) and ends(find(one, "TablixRowHierarchy/TablixMembers/TablixMember")) == len(rows), f"{name} does not say how each one of its rows and its columns goes")
        for number, line in enumerate(rows, 1):
            cells = find(line, "TablixCells/TablixCell")
            spans = [int(value(cell, "CellContents/ColSpan") or 1) if len(cell) else 0 for cell in cells]
            need(len(cells) == len(columns) and sum(spans) == len(columns), f"in {name}, the row {number} does not have a cell for each column")
        need(sum(size(column, "Width") for column in columns) <= size(one, "Width") + 0.001, f"the columns of {name} are wider than the table")
    for section in find(whole, "ReportSections/ReportSection"):
        width, page = size(section, "Width"), next(iter(find(section, "Page")), ET.Element("Page"))
        need(width <= size(page, "PageWidth") - size(page, "LeftMargin") - size(page, "RightMargin") + 0.001, "it is wider than the sheet without its margins: a blank page would come out behind each one")
        for where, places in (("Body", section), ("PageHeader", page), ("PageFooter", page)):
            for inside in find(places, f"{where}/ReportItems/*"):
                left = size(inside, "Left") if find(inside, "Left") else 0
                need(left + size(inside, "Width") <= width + 0.001, f"{inside.get('Name')} goes out of the sheet")
                if where == "Body":
                    need(not re.search(r"Globals!(PageNumber|TotalPages)", " ".join(texts(inside))), f"{inside.get('Name')} has the number of the page, and it can only go at the top or at the bottom of the sheet")
                if not inside.tag.endswith("Tablix"):
                    need(not re.search(r"Fields!", " ".join(texts(inside))), f"{inside.get('Name')} has a field, and it can only go in the table")
    need(find(whole, "ReportSections/ReportSection/Body/ReportItems/*"), "it has nothing to show")
    return problems
