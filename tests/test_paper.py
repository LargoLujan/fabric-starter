"""The report to print: what is proposed for each project, its file, and what is seen in a file before it goes to Fabric. And its commands on the coffee, as the person asks for them: the model that
answers, and the paper that comes out, are made of the files that were uploaded, and the numbers are the ones of the coffee."""
import datetime
import itertools
import json
import re
import runpy
import sys
import types
import urllib.parse
import xml.etree.ElementTree as ET

import pytest

import build
import definitions
import fabric
import govern
import paper
import rdl
import remove
import test_govern
from conftest import begin
from fake_fabric import FakeFabric
from test_govern import everything
from test_incremental import example
from test_sources import draft
from test_steps import ROOT, every_cut, every_end, new_project, state_of, step

MODEL = "11111111-2222-3333-4444-555555555555"
MAIN = f"{{{rdl.MAIN}}}"


def coffee_plan(tmp_path, monkeypatch, lang="es"):
    return example(tmp_path, monkeypatch, lang)


def odd_plan(tmp_path, monkeypatch):
    """Another project: one table without any other, with quotes, brackets and accents in its names, two dates, a number to group by, and a total that begins with =."""
    file = tmp_path / "pedidos.csv"
    file.write_text('id;día d\'or;"L\'àrea ""nova"" [2]";año;enviado;importe\n1;01/02/2026;Pan;2026;03/02/2026;5\n2;02/02/2026;Café d\'hiver;2026;;7\n3;03/02/2026;;2025;04/02/2026;1,5\n', encoding="utf-8")
    plan = draft(tmp_path, monkeypatch, [str(file)], "--lang", "es", "--total", "Importe=importe", "Pedidos=count")
    columns = list(plan["tables"]["pedidos"]["columns"])
    plan["project"] = '=L\'obrador "nou" <1>'
    plan["gold"]["by"] = columns[1:5]
    plan["gold"]["measures"][0]["name"] = '=Lo "d\'arte" & más'
    assert [definitions.label(plan, column) for column in columns[1:5]] == ["día d'or", 'L\'àrea "nova" [2]', "año", "Enviado"]
    return plan


def file_of(plan, **chosen):
    return rdl.report(plan, MODEL, paper.propose(plan, {}, **chosen), paper.colors(plan))


def inside(text, path):
    return ET.fromstring(text).findall("/".join(name if name in (".", "") else MAIN + name for name in path.split("/")))


def values(text, path):
    return [one.text for one in inside(text, path)]


# ---------------------------------------------------------------- what is proposed

def test_what_is_proposed_for_the_coffee(tmp_path, monkeypatch):
    """The parts are the categories, which are few, and not the products: with the products, each part would have one row."""
    for lang, names, size in (("es", ("fecha", "producto", "categoria"), "a4"), ("en", ("date", "product", "category"), "letter")):
        plan = coffee_plan(tmp_path / lang, monkeypatch, lang)
        found = paper.propose(plan, {names[1]: 4, names[2]: 2})
        assert found == paper.propose(plan, {}), "the model did not answer, and the plan says it too"
        assert found == {"name": f"cafe_{'para_imprimir' if lang == 'es' else 'to_print'}", "group": names[2], "rows": names[1], "totals": [one["name"] for one in plan["gold"]["measures"]], "ask": [names[0], names[2]], "size": size, "landscape": False}


@pytest.mark.parametrize("by, count, group, rows, ask", [
    (["fecha", "producto"], {"producto": 4}, "producto", "mes", ["fecha", "producto"]),  # with only one column, the rows are the months
    (["fecha", "producto"], {"producto": 60}, None, "producto", ["fecha"]),  # sixty parts are too many
    (["fecha", "producto"], {"producto": 5000}, None, "mes", ["fecha"]),  # and nobody wants five thousand rows on paper
    (["fecha", "producto"], {"producto": 1}, None, "producto", ["fecha"]),  # only one part is none
    (["fecha", "producto", "categoria"], {"producto": 3, "categoria": 9}, "producto", "categoria", ["fecha", "producto"]),
    (["fecha", "producto", "categoria"], {"producto": 5000, "categoria": 2}, "categoria", "mes", ["fecha", "categoria"]),
    (["fecha"], {}, None, "mes", ["fecha"]),
    (["producto"], {"producto": 4}, None, "producto", []),  # without dates there are no months either
    (["categoria", "producto"], {"producto": 4, "categoria": 2}, "categoria", "producto", ["categoria"]),
])
def test_what_is_proposed_with_other_columns(tmp_path, monkeypatch, by, count, group, rows, ask):
    plan = coffee_plan(tmp_path, monkeypatch)
    plan["gold"]["by"] = by
    found = paper.propose(plan, count)
    assert (found["group"], found["rows"], found["ask"]) == (group, rows, ask)
    assert not rdl.wrong(rdl.report(plan, MODEL, found, paper.colors(plan)), MODEL)


def test_only_the_totals_that_fit_are_proposed(tmp_path, monkeypatch):
    plan = coffee_plan(tmp_path, monkeypatch)
    plan["gold"]["measures"] = [{"name": f"Total {number}", "sum": "unidades"} for number in range(1, 9)]
    for size, landscape, room in (("a4", False, 4), ("a4", True, 6), ("letter", False, 4), ("letter", True, 6)):
        found = paper.propose(plan, {}, size=size, landscape=landscape)
        assert len(found["totals"]) == room == rdl.most(found) and found["totals"][0] == "Total 1"


# ---------------------------------------------------------------- the file

SHAPES = [{}, {"group": None}, {"ask": []}, {"rows": "fecha"}, {"group": "mes", "rows": "producto"}, {"group": None, "rows": "mes", "ask": ["fecha"]}, {"ask": ["fecha", "categoria", "producto", "mes"], "rows": "fecha"}, {"group": None, "ask": ["categoria"]}]


@pytest.mark.parametrize("size, landscape", itertools.product(rdl.SIZES, (False, True)))
def test_the_file_is_right_in_every_shape(tmp_path, monkeypatch, size, landscape):
    """With parts and without them, by days and by months, with questions and without them: there is a cell for each column, the names go together, and nothing goes out of the sheet."""
    plan = coffee_plan(tmp_path, monkeypatch)
    for shape in SHAPES:
        text = file_of(plan, size=size, landscape=landscape, **shape)
        assert rdl.wrong(text, MODEL) == [], shape
        assert text == file_of(plan, size=size, landscape=landscape, **shape), "the same plan gives the same file: that is how a paper from before a change is known"
        page = [round(float(values(text, f"ReportSections/ReportSection/Page/{name}")[0].removesuffix("cm")) * 100) for name in ("PageWidth", "PageHeight", "LeftMargin", "RightMargin")]
        columns = [round(float(one.removesuffix("cm")) * 100) for one in values(text, ".//TablixColumn/Width")]
        assert tuple(sorted(page[:2])) == rdl.SIZES[size] and (page[0] > page[1]) == landscape
        assert sum(columns) == page[0] - page[2] - page[3] == round(float(values(text, "ReportSections/ReportSection/Width")[0].removesuffix("cm")) * 100), "one millimeter more is a blank page behind each one"


def test_names_that_nobody_expects(tmp_path, monkeypatch):
    """Quotes, brackets, accents, an = at the beginning: none of them breaks the file, and none is lost."""
    plan = odd_plan(tmp_path, monkeypatch)
    day, area, year, sent = plan["gold"]["by"]
    for shape in ({"group": area, "rows": day}, {"group": year, "rows": area, "ask": [sent, area, year]}, {"group": area, "rows": sent, "ask": [day, year]}):
        text = file_of(plan, **shape)
        assert rdl.wrong(text, MODEL) == []
        shown = values(text, ".//Value")
        assert '="=L\'obrador ""nou"" <1>"' in shown and '="=Lo ""d\'arte"" & más"' in shown, "a text that begins with = would be taken for a calculation"
        questions = rdl.questions(plan, paper.propose(plan, {}, **shape))
        assert "'pedidos_resumen'[L'àrea \"nova\" [2]]]" in questions["Rows"] and '[=Lo "d\'arte" & más]' in questions["Rows"]
        assert all(re.fullmatch(r"\[Paper\w+\]", one) for one in values(text, ".//DataField")), "what comes back has simple names"
        assert all(re.fullmatch(r"[A-Za-z]\w*", one.get("Name"), re.ASCII) for one in inside(text, ".//ReportParameter")), "they go in the links"


def test_what_the_paper_asks_the_model(tmp_path, monkeypatch):
    plan = coffee_plan(tmp_path, monkeypatch)
    found = rdl.questions(plan, paper.propose(plan, {}))
    assert list(found) == ["Dates", "Values1", "Rows"]
    assert found["Dates"] == "EVALUATE\n\tROW(\"PaperFirst\", MIN('ventas_resumen'[Fecha]), \"PaperLast\", MAX('ventas_resumen'[Fecha]))"
    rows = found["Rows"]
    assert "'ventas_resumen'[Fecha] < PaperTo + 1" in rows, "the last day goes whole, also if it had a time"
    assert "ISBLANK('ventas_resumen'[Fecha]) && PaperFrom <= MIN('ventas_resumen'[Fecha]) && MAX('ventas_resumen'[Fecha]) < PaperTo + 1" in rows, "with every date, also what has no date"
    assert "SUMMARIZECOLUMNS('ventas_resumen'[Categoría], 'ventas_resumen'[Producto], PaperDays, \"PaperTotal1\", [Ventas], \"PaperTotal2\", [Unidades], \"PaperTotal3\", [Líneas de venta])" in rows
    assert "IF('ventas_resumen'[Categoría] & \"\" = \"\", \"(sin dato)\", 'ventas_resumen'[Categoría] & \"\")" in rows, "an empty one has a name, or a list of values would leave it out"
    assert rows.endswith("ORDER BY\n\t[PaperPlace1], [PaperPlace2]") and "\"PaperPlace1\", 'ventas_resumen'[Categoría], \"PaperPlace2\", 'ventas_resumen'[Producto]" in rows, "a number goes in its order, and not as a text: 9 before 10"
    without = rdl.questions(plan, paper.propose(plan, {}, ask=[]))
    assert list(without) == ["Rows"] and "@" not in without["Rows"] and "FILTER" not in without["Rows"]


def test_an_at_in_a_name_is_not_something_that_is_asked():
    """Only @StartDate and @EndDate are given to the question. In the name of a total, of a table or of a column, or inside a text, an @ is one more letter."""
    assert rdl.needed("""EVALUATE ROW("it's @home", [Total @noche], 'l''àrea @nova'[Lloc @[2]]], "z", @EndDate, "a ""b"" @c", LEFT(@StartDate, 4))""") == {"StartDate", "EndDate"}


def test_what_is_asked_and_what_is_said_of_it(tmp_path, monkeypatch):
    """The dates begin with the first one and the last one, and the list with all its values: if nobody touches anything, everything comes out. A paper says what it has left out."""
    text = file_of(coffee_plan(tmp_path, monkeypatch))
    asked = {one.get("Name"): {part.tag.removeprefix(MAIN): part for part in one} for one in inside(text, "ReportParameters/ReportParameter")}
    assert list(asked) == ["StartDate", "EndDate", "categoria"] and [asked[name]["Prompt"].text for name in asked] == ["Desde", "Hasta", "Categoría"]
    assert [asked[name]["DataType"].text for name in asked] == ["DateTime", "DateTime", "String"] and "MultiValue" in asked["categoria"] and "MultiValue" not in asked["StartDate"]
    assert all("DefaultValue" in parts for parts in asked.values()) and not re.search("Nullable|AllowBlank", text)
    assert values(text, ".//Filter/Operator") == ["In"] and values(text, ".//Filter/FilterExpression") == ["=Fields!PaperSection.Value"]
    assert values(text, ".//QueryParameter/Value") == ['=Format(Parameters!StartDate.Value, "yyyy-MM-dd")', '=Format(Parameters!EndDate.Value, "yyyy-MM-dd")'], "in the language of nobody"
    assert "Join(Parameters!categoria.Value" in text and "=Parameters!StartDate.Value" in values(text, ".//PageHeader/ReportItems/Textbox/Paragraphs/Paragraph/TextRuns/TextRun/Value")


def test_each_page_has_its_titles_and_each_part_its_total(tmp_path, monkeypatch):
    text = file_of(coffee_plan(tmp_path, monkeypatch))
    members = inside(text, ".//TablixRowHierarchy/TablixMembers/TablixMember")
    shape = lambda one: (bool(one.findall(f"{MAIN}Group")), getattr(one.find(f"{MAIN}KeepWithGroup"), "text", None), getattr(one.find(f"{MAIN}RepeatOnNewPage"), "text", None))  # noqa: E731
    assert [shape(one) for one in members] == [(False, "After", "true"), (True, None, None), (False, "Before", None)]
    assert [shape(one) for one in members[1].findall(f"{MAIN}TablixMembers/{MAIN}TablixMember")] == [(False, "After", "true"), (True, None, None), (False, "Before", None)]
    assert values(text, ".//TextRun/Value").count("=Sum(Fields!PaperTotal1.Value)") == 3, "each row, each part and everything"
    assert values(text, ".//TextRun/Style/Format").count("#,0.00") == 3 and values(text, ".//TextRun/Style/Format").count("#,0") == 6
    assert values(text, "Language") == ["es-ES"] and values(text, "df:DefaultFontFamily".replace("df:", "")) == []
    assert values(text, ".//Textbox/DataElementName") == ["categoria", "producto", "total_ventas", "total_unidades", "total_lineas_de_venta"], "the totals do not go in a CSV: there they would be more rows"


def test_only_a_letter_that_a_pdf_has(tmp_path, monkeypatch):
    plan = coffee_plan(tmp_path, monkeypatch)
    for asked, found in (("Verdana", "Verdana"), ("Our Brand Sans", "Segoe UI")):
        text = rdl.report(plan, MODEL, paper.propose(plan, {}), paper.colors(plan) | {"font": asked})
        assert f"<df:DefaultFontFamily>{found}</df:DefaultFontFamily>" in text


# ---------------------------------------------------------------- what is seen before it goes to Fabric

def without(text, start, end):
    first = text.index(start)
    return text[:first] + text[text.index(end, first) + len(end):]


BREAKS = {
    "not well written": (lambda text: text.replace("</Report>", ""), "it is not well written"),
    "another year": (lambda text: text.replace("reporting/2016/01/reportdefinition", "reporting/2008/01/reportdefinition"), "it is not a paginated report of 2016"),
    "another model": (lambda text: text.replace(MODEL, MODEL.replace("1", "9")), "it does not read the semantic model of this project"),
    "a password": (lambda text: text.replace("Integrated Security=ClaimsToken", "Integrated Security=ClaimsToken;Password=x"), "a user or a password"),
    "wider than the sheet": (lambda text: text.replace("<PageWidth>21cm", "<PageWidth>20.9cm"), "a blank page would come out"),
    "a column that is too wide": (lambda text: text.replace("<Width>3.1cm</Width>", "<Width>3.2cm</Width>", 1), "are wider than the table"),
    "a title out of the sheet": (lambda text: text.replace("<Left>8.5cm</Left>", "<Left>8.6cm</Left>"), "PageNumber goes out of the sheet"),
    "a size with a comma": (lambda text: text.replace("<Width>3.1cm</Width>", "<Width>3,1cm</Width>", 1), "it is not a size, such as 4.5cm"),
    "a cell less": (lambda text: text.replace("<TablixCell />", "", 1), "does not have a cell for each column"),
    "a row that nobody says how it goes": (lambda text: without(text, "<TablixMember>\n                  <KeepWithGroup>Before", "</TablixMember>"), "how each one of its rows"),
    "a field that is not there": (lambda text: text.replace("=Sum(Fields!PaperTotal2.Value)", "=Sum(Fields!PaperTotal9.Value)", 1), "Table shows PaperTotal9"),
    "a field in the header": (lambda text: text.replace("=Parameters!StartDate.Value</Value>", "=Fields!PaperRow.Value</Value>"), "it can only go in the table"),
    "the page in the table": (lambda text: text.replace("=Fields!PaperRow.Value</Value>", "=Globals!PageNumber</Value>"), "the number of the page"),
    "a question without its date": (lambda text: without(text, '<QueryParameter Name="EndDate">', "</QueryParameter>"), "are not the same: EndDate"),
    "something that nobody asks": (lambda text: text.replace("=Parameters!EndDate.Value</Value>", "=Parameters!ToDate.Value</Value>"), "nothing called ToDate is asked"),
    "a place to ask less": (lambda text: without(text, "<CellDefinition>", "</CellDefinition>"), "the places where it is asked"),
    "a list taken for one value": (lambda text: text.replace("<Operator>In</Operator>", "<Operator>Equal</Operator>"), "Operator has to be In"),
    "a list that comes from nowhere": (lambda text: text.replace("<DataSetName>Values1</DataSetName>", "<DataSetName>Values2</DataSetName>", 1), "come from something that is not there"),
    "two boxes with one name": (lambda text: text.replace('Name="Title1"', 'Name="Title0"'), "Title0 is the name of 2 things"),
    "a table without data": (lambda text: text.replace("<DataSetName>Rows</DataSetName>", "<DataSetName>Sales</DataSetName>"), "shows something that is not asked"),
    "no table": (lambda text: without(text, '<ReportItems>\n          <Textbox Name="Chosen">', "</ReportItems>"), "it has nothing to show"),
}


@pytest.mark.parametrize("name", BREAKS)
def test_what_would_not_work_in_fabric_is_seen_before(tmp_path, monkeypatch, name):
    """Somebody can change the file by hand. Each one of these would come out as an error when the paper is opened, or as blank pages."""
    good = file_of(coffee_plan(tmp_path, monkeypatch), size="a4")
    broken, says = BREAKS[name][0](good), BREAKS[name][1]
    assert not rdl.wrong(good, MODEL) and broken != good
    assert any(says in problem for problem in rdl.wrong(broken, MODEL)), rdl.wrong(broken, MODEL)


# ---------------------------------------------------------------- the commands, on the coffee

COLUMN = test_govern.QUOTED + r"\[((?:[^\]]|\]\])+)\]"


def named(name):
    """The name of a column as it is, and not as DAX writes it."""
    return name.replace("]]", "]")


class Model(test_govern.Model):
    """The model that is in Fabric, which answers also what a paper asks. Each part of the question is read: one that is written in another way is an error here, as in the real one.
    It draws the paper too, as Power BI does: from the file that was uploaded, with what somebody chose, and as data for the notebook of check. refuses: what it answers instead of taking it out.
    spoils: what somebody did to the rows of the paper, and not to the ones of the model."""

    def __init__(self, coffee, monkeypatch):
        super().__init__(coffee, monkeypatch)
        self.refuses, self.spoils, self.exports, self.there.answer = None, lambda rows: rows, [], self.notebook
        monkeypatch.setitem(sys.modules, "requests", types.SimpleNamespace(post=self.post, get=self.get))

    def answers(self, query, role=None):
        if '"Paper' not in query:
            return super().answers(query, role)
        rows = self.rows()
        if found := re.fullmatch(rf'EVALUATE\n\tROW\("PaperFirst", MIN\({COLUMN}\), "PaperLast", MAX\({COLUMN}\)\)', query):
            days = [day for row in rows if (day := row[named(found[2])])]
            return {"[PaperFirst]": min(days).isoformat(), "[PaperLast]": max(days).isoformat()}
        if found := re.fullmatch(r'EVALUATE\n\tSELECTCOLUMNS\(VALUES\((.+?)\), "PaperValue", (.+), "PaperPlace", \1\)\nORDER BY\n\t\[PaperPlace\]', query):
            name = named(re.fullmatch(COLUMN, found[1])[2])
            return [{"[PaperValue]": self.shown(found[2], {name: value})} for value in sorted({row[name] for row in rows}, key=lambda value: (value is not None, value))]
        given, what, result, order = re.fullmatch(r"DEFINE\n((?:\tVAR .+\n){3})?\tVAR PaperRows = SUMMARIZECOLUMNS\((.+)\)\nEVALUATE\n\tSELECTCOLUMNS\(PaperRows, (.+)\)\nORDER BY\n\t(.+)", query).groups()
        columns, days, totals = re.fullmatch(rf'((?:{COLUMN}, )+)(PaperDays, )?("PaperTotal1", .+)', what).group(1, 4, 5)
        columns, totals = [named(name) for _, name in re.findall(COLUMN, columns)], re.findall(r'"(PaperTotal\d)", \[([^\]]+)\]', totals)
        assert bool(given) == bool(days)
        if given:
            rows = self.in_days(given, rows)
        parts, found = re.split(r'(?:^|, )"(Paper\w+)", ', result)[1:], []
        for key in {tuple(row[name] for name in columns) for row in rows}:
            of_them = [row for row in rows if tuple(row[name] for name in columns) == key]
            one = dict(zip(columns, key)) | {name: self.value(f"[{total}]", of_them) for name, total in totals}
            found.append({f"[{name}]": self.shown(dax, one) for name, dax in zip(parts[::2], parts[1::2])})
        found.sort(key=lambda row: [(row[name] is not None, row[name]) for name in order.split(", ")])  # what is empty goes first
        return [{name: value.isoformat() if isinstance(value, datetime.datetime) else value for name, value in row.items() if value is not None} for row in found]

    def in_days(self, given, rows):
        """The rows that the dates let through, as the question says it."""
        day = r"DATE\(VALUE\(LEFT\((\S+), 4\)\), VALUE\(MID\(\3, 6, 2\)\), VALUE\(RIGHT\(\3, 2\)\)\)".replace(r"\3", "{}")
        first, last, name = re.fullmatch(rf"\tVAR PaperFrom = {day.format(*[chr(92) + '1'] * 2)}\n\tVAR PaperTo = {day.format(*[chr(92) + '2'] * 2)}\n\tVAR PaperDays = FILTER\(VALUES\((.+?)\), "
                                         r"\(\3 >= PaperFrom && \3 < PaperTo \+ 1\) \|\| \(ISBLANK\(\3\) && PaperFrom <= MIN\(\3\) && MAX\(\3\) < PaperTo \+ 1\)\)\n", given).groups()
        first, last, name = datetime.datetime.strptime(first, '"%Y-%m-%d"'), datetime.datetime.strptime(last, '"%Y-%m-%d"') + datetime.timedelta(1), named(re.fullmatch(COLUMN, name)[2])
        days = [row[name] for row in self.rows() if row[name]]
        return [row for row in rows if (first <= row[name] < last if row[name] else first <= min(days) and last > max(days))]

    def shown(self, dax, row):
        """A part of a row, as its DAX writes it."""
        if found := re.fullmatch(r'IF\((.+) = "", "([^"]+)", \1\)', dax):
            return self.shown(found[1], row) or found[2]
        if found := re.fullmatch(COLUMN + ' & ""', dax):
            return "" if row[named(found[2])] is None else str(row[named(found[2])])
        if found := re.fullmatch(rf'FORMAT\({COLUMN}, "General Number", "es-ES"\)', dax):
            return "" if row[named(found[2])] is None else str(row[named(found[2])]).removesuffix(".0").replace(".", ",")
        if found := re.fullmatch(rf'FORMAT\({COLUMN}, "yyyy-MM-dd"\)', dax):
            return f"{row[named(found[2])]:%Y-%m-%d}" if row[named(found[2])] else ""
        return row[named((re.fullmatch(COLUMN, dax) or re.fullmatch(r"()\[(\w+)\]", dax))[2])]

    def file(self):
        """The paper that is in Fabric."""
        [item] = [item for name, item in self.there.items.items() if name.endswith(".PaginatedReport")]
        [(path, content)] = [(path, content) for path, content in item["sent"].items() if path != ".platform"]
        assert path == next(name for name in self.there.items if name.endswith(".PaginatedReport")).replace(".PaginatedReport", ".rdl"), "Fabric only takes the file with the name of the report"
        return content.decode("utf-8")

    def drawn(self, **chosen):
        """The rows of the paper, {field: value}. What nobody chose is what the file says."""
        whole, below = ET.fromstring(self.file()), lambda one, path: one.findall("/".join(MAIN + part for part in path.split("/")))
        sets, given = {one.get("Name"): one for one in below(whole, "DataSets/DataSet")}, {}

        def ask(name, question=None):
            answer = self.answers(question or below(sets[name], "Query/CommandText")[0].text)
            fields = {one.get("Name"): below(one, "DataField")[0].text for one in below(sets[name], "Fields/Field")}
            return [{name: row.get(field) for name, field in fields.items()} for row in (answer if isinstance(answer, list) else [answer])]
        for one in below(whole, "ReportParameters/ReportParameter"):
            name, column = (below(one, f"DefaultValue/DataSetReference/{part}")[0].text for part in ("DataSetName", "ValueField"))
            found = [row[column] for row in ask(name)]
            given[one.get("Name")] = found if below(one, "MultiValue") else found[0]
        assert set(chosen) <= set(given), "the link says something that the paper does not ask"
        given, question = given | chosen, below(sets["Rows"], "Query/CommandText")[0].text
        for one in below(sets["Rows"], "Query/QueryParameters/QueryParameter"):
            question = question.replace(f"@{one.get('Name')}", '"' + given[re.fullmatch(r'=Format\(Parameters!(\w+)\.Value, "yyyy-MM-dd"\)', below(one, "Value")[0].text)[1]][:10] + '"')
        rows = ask("Rows", question)
        for one in below(sets["Rows"], "Filters/Filter"):
            field, name = re.fullmatch(r"=Fields!(\w+)\.Value", below(one, "FilterExpression")[0].text)[1], re.fullmatch(r"=Parameters!(\w+)\.Value", below(one, "FilterValues/FilterValue")[0].text)[1]
            rows = [row for row in rows if row[field] in given[name]]
        return self.spoils(rows)

    def as_data(self):
        """The same, saved as XML: each box of the table that has a name for the data, with what it shows."""
        whole, boxes = ET.fromstring(self.file()), {}
        for box in whole.iter(f"{MAIN}Textbox"):
            if (name := box.findtext(f"{MAIN}DataElementName")) is not None:
                boxes[name] = re.search(r"Fields!(\w+)\.Value", next(box.iter(f"{MAIN}Value")).text)[1]
        out = ET.Element("Report", xmlns="cafe")
        for row in self.drawn():
            ET.SubElement(ET.SubElement(out, "ByRow_Collection"), "ByRow", {name: str(row[field]) for name, field in boxes.items() if row[field] is not None})  # what is empty is left out
        return ET.tostring(out)

    def notebook(self, code):
        """The temporary notebook of check, run here as Fabric runs it."""
        left = []
        exec(compile(code, "the notebook", "exec"), {"notebookutils": types.SimpleNamespace(notebook=types.SimpleNamespace(exit=left.append), credentials=types.SimpleNamespace(getToken=lambda what: f"the key of {what}"))})
        return json.loads(left[0])

    def address(self):
        return f"https://api.powerbi.com/v1.0/myorg/groups/{self.there.number}/reports/{next(item['id'] for name, item in self.there.items.items() if name.endswith('.PaginatedReport'))}"

    def post(self, address, headers, json, timeout):
        assert (address, headers, json) == (f"{self.address()}/ExportTo", {"Authorization": "Bearer the key of pbi"}, {"format": "XML"})
        self.exports.append(["Running", "Running", "Succeeded"])
        return reply(*self.refuses) if self.refuses else reply(202, {"id": "E1", "status": "NotStarted"})

    def get(self, address, headers, timeout):
        assert headers == {"Authorization": "Bearer the key of pbi"} and address in (f"{self.address()}/exports/E1", f"{self.address()}/exports/E1/file")
        if address.endswith("/file"):
            assert not self.exports[-1], "it is not ready yet"
            return types.SimpleNamespace(status_code=200, content=self.as_data())
        status = self.exports[-1].pop(0)
        return reply(200 if status == "Succeeded" else 202, {"status": status})


def reply(status, body):
    return types.SimpleNamespace(status_code=status, text=json.dumps(body), json=lambda: body)


def do(folder, command, *more, monkeypatch):
    """A command of print-report, as Claude runs it."""
    begin(monkeypatch, fabric.PATIENCE)
    monkeypatch.setattr(sys, "argv", ["print_report.py", command, str(folder), *more])
    try:
        paper.main()
    except SystemExit as ended:
        if ended.code or command != "plan":  # plan always ends saying if there is something to correct
            raise


def refused(folder, command, *more, monkeypatch, says):
    """A command that stops, what it says, and that it leaves the project as it was."""
    before = everything(folder)
    with pytest.raises(SystemExit) as ended:
        do(folder, command, *more, monkeypatch=monkeypatch)
    assert re.search(says, str(ended.value)) and "somebody@example.com" not in str(ended.value), ended.value
    if command != "draft":
        assert everything(folder) == before
    return str(ended.value)


def cafe(tmp_path, monkeypatch, **more):
    """The coffee, built until its pipeline, and the model that answers."""
    folder, there, model = test_govern.cafe(tmp_path, monkeypatch, **more)
    return folder, there, Model(model.coffee, monkeypatch)


def with_paper(tmp_path, monkeypatch, *chosen, **more):
    """The coffee, with its paper in Fabric already."""
    folder, there, model = cafe(tmp_path, monkeypatch, **more)
    do(folder, "draft", *chosen, monkeypatch=monkeypatch)
    do(folder, "apply", monkeypatch=monkeypatch)
    there.orders.clear()
    there.calls.clear()
    return folder, there, model


def written_in(there, name="cafe_para_imprimir"):
    """How many times the paper was written in Fabric."""
    return [order for order in there.orders if order[1].startswith(name)]


SAID = {"es": """
UN INFORME PARA IMPRIMIR: Cafe

| | |
|---|---|
| En cada hoja | El nombre del proyecto, las fechas que se eligieron, el día en que se hizo y el número de página |
| Una parte para cada | Categoría, con su total |
| Una fila para cada | Producto |
| Lo que se suma | Ventas, Unidades y Líneas de venta. Al final, el total de todo |
| Antes de abrirse, pregunta | Desde, Hasta y Categoría. Si nadie toca nada, sale todo |
| La hoja | A4, en vertical |

- El informe que ya tienes es para mirarlo en pantalla. Este es para el papel: una reunión, un correo, una carpeta. Su tabla sigue en la hoja siguiente con sus títulos, y su PDF sale igual cada vez.
- Quien lo abre lee con su propia cuenta, y ve en el papel lo mismo que le deja ver tu modelo.
- Con tu sí, se crea una pieza en w: cafe_para_imprimir. En Fabric es un informe paginado (paginated report). Nada de lo que tienes cambia.
""", "en": """
A REPORT TO PRINT: Cafe

| | |
|---|---|
| On each sheet | The name of the project, the dates that were chosen, the day when it was made and the page number |
| A part for each | Category, with its total |
| A row for each | Product |
| What is added up | Sales, Units and Sales lines. At the end, the total of everything |
| Before it opens, it asks | From, To and Category. If nobody touches anything, everything comes out |
| The sheet | Letter, the size of the United States, upright |

- The report that you have is for looking at on a screen. This one is for paper: a meeting, an email, a folder. Its table goes on in the next sheet with its titles, and its PDF comes out the same each time.
- Whoever opens it reads with their own account, and sees on paper the same that your model lets them see.
- With your yes, one piece is made in w: cafe_to_print. In Fabric, it is a paginated report. Nothing of what you have changes.
"""}


@pytest.mark.parametrize("lang", ["es", "en"])
def test_from_the_first_look_to_the_total_of_the_sheet(tmp_path, monkeypatch, capsys, lang):
    """What a person does: look, see the plan, say yes, check it, and open it. In Fabric one piece is made, and nothing else changes."""
    folder, there, model = cafe(tmp_path, monkeypatch, lang=lang)
    name = {"es": "cafe_para_imprimir", "en": "cafe_to_print"}[lang]
    before, sums = everything(folder), [(total, test_govern.shown(model.coffee.total(total), lang)) for total in model.coffee.known()]
    capsys.readouterr()
    do(folder, "look", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert all(f"- {total}: {number}\n" in said for total, number in sums) and "THE PAPER: there is none in Fabric yet.\nnext step: draft\n" in said
    assert "- Categoría (categoria): Bebida, Comida\n" in said if lang == "es" else "- Category (category): Drinks, Food\n" in said
    assert everything(folder) == before and not there.orders, "look changes nothing"
    do(folder, "draft", monkeypatch=monkeypatch)
    drafted = capsys.readouterr().out
    assert drafted.endswith(SAID[lang] + "\nThe plan is ready. Nothing has been changed yet.\nNext: copy to the person the table and the lines above word for word, and ask if it is right.\n"), drafted
    assert set(everything(folder)) == set(before) and {file for file, content in everything(folder).items() if content != before[file]} == {"plan.json"} and not there.orders
    do(folder, "plan", monkeypatch=monkeypatch)
    assert drafted.endswith(capsys.readouterr().out) and name not in str(there.items)
    pieces = {one: item["id"] for one, item in there.items.items()}
    do(folder, "apply", monkeypatch=monkeypatch)
    said, state = capsys.readouterr().out, state_of(folder)
    assert f"written: {name}, a report to print: " in said and f"open it: https://app.fabric.microsoft.com/groups/{there.number}/rdlreports/{state['items']['paper']}\n" in said
    assert {one: item["id"] for one, item in there.items.items() if one in pieces} == pieces and set(there.items) - set(pieces) == {f"{name}.PaginatedReport"} and there.orders == [("definition", f"{name}.PaginatedReport")]
    assert state["paper"] == json.loads((folder / "plan.json").read_text(encoding="utf-8"))["paper"] and state["paper"]["name"] == name and "somebody" not in json.dumps(state["paper"])
    assert rdl.wrong(model.file(), state["items"]["model"]) == []
    do(folder, "check", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert re.findall(r"^- (.+): (\S+) in the model, and (\S+) on the paper\. Match: yes$", said, re.M) == [(total, number, number) for total, number in sums], said
    assert not [one for one in there.items if "look" in one] and "api.powerbi.com" in there.asked[-1] and "example.com" not in there.asked[-1], "the notebook is not there any more"
    do(folder, "look", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert f"THE PAPER: {name}. {'Por Categoría y Producto' if lang == 'es' else 'By Category and Product'}\n" in said and "NOTE" not in said and "next step: none" in said


def test_what_comes_out_with_what_somebody_chooses(tmp_path, monkeypatch, capsys):
    """The link takes the dates and the values to the paper, and what comes out is what the coffee has of them: the last day too."""
    folder, there, model = with_paper(tmp_path, monkeypatch)
    capsys.readouterr()
    for more, given, only in [
        ((), {}, lambda row: True),
        (("--from", "2026-09-10", "--to", "2026-09-30"), {"StartDate": "2026-09-10", "EndDate": "2026-09-30"}, lambda row: "2026-09-10" <= f"{row['Fecha']:%Y-%m-%d}" <= "2026-09-30"),
        (("--only", "categoria=BEBIDA"), {"categoria": ["Bebida"]}, lambda row: row["Categoría"] == "Bebida"),
        (("--from", "2026-11-01", "--only", "Categoría = Comida / bebida", "--pdf"), {"StartDate": "2026-11-01", "categoria": ["Comida", "Bebida"]}, lambda row: f"{row['Fecha']:%Y-%m-%d}" >= "2026-11-01"),
    ]:
        do(folder, "open", *more, monkeypatch=monkeypatch)
        said = capsys.readouterr().out
        link = re.search(r"^open it: (https://app\.powerbi\.com/groups/(.+?)/rdlreports/([^?\n]+)(?:\?(.+))?)$", said, re.M)
        assert link and link[2] == there.number and link[3] == state_of(folder)["items"]["paper"] and " " not in link[1]
        asked = urllib.parse.parse_qs(link[4] or "")
        assert (asked.pop("rdl:format", None) == ["PDF"]) == ("--pdf" in more)
        chosen = {name.removeprefix("rp:"): values if name == "rp:categoria" else values[0] for name, values in asked.items()}
        assert chosen == given
        rows, expected = model.drawn(**chosen), [row for row in model.rows() if only(row)]
        assert rows and round(sum(row["PaperTotal1"] for row in rows), 2) == round(sum(row["total_ventas"] for row in expected), 2)
        assert [(row["PaperSection"], row["PaperRow"]) for row in rows] == sorted({(row["Categoría"], row["Producto"]) for row in expected})
    assert not there.orders and "The link gives no permission" in said


def test_the_last_day_goes_whole_and_the_months_go_in_their_order(tmp_path, monkeypatch, capsys):
    """Also if the dates had an hour: until the 30th is until its last sale."""
    folder, there, model = with_paper(tmp_path, monkeypatch, "--rows", "mes", "--group", "none", "--ask", "fecha")
    assert [row["PaperRow"] for row in model.drawn()] == ["2026-09", "2026-10", "2026-11"]
    whole = model.drawn(EndDate="2026-09-30")
    model.coffee.gold = [row | {"fecha": row["fecha"].replace(hour=23, minute=30)} for row in model.coffee.gold]
    assert model.drawn(EndDate="2026-09-30") == whole and [row["PaperRow"] for row in whole] == ["2026-09"]


def test_open_stops_before_giving_a_link_that_would_come_out_empty(tmp_path, monkeypatch, capsys):
    folder, there, model = with_paper(tmp_path, monkeypatch)
    for more, says in [
        (("--from", "10/09/2026"), "'10/09/2026' is not a date. Write it as YYYY-MM-DD"),
        (("--from", "2026-10-01", "--to", "2026-09-01"), "2026-10-01 comes after 2026-09-01"),
        (("--only", "Categoría = Postres / Bebida"), "Categoría has no Postres. It has: Bebida, Comida"),
        (("--only", "Categoría"), "does not say what to choose. Write it like this"),
        (("--only", "Producto = Café"), "the paper does not ask about 'Producto'. The paper asks: --from, --to, --only \"Categoría = ...\""),
    ]:
        refused(folder, "open", *more, monkeypatch=monkeypatch, says=re.escape(says) if "(" not in says else says)
    monkeypatch.setattr(paper, "LONGEST", 150)
    refused(folder, "open", "--from", "2026-09-01", "--to", "2026-09-30", monkeypatch=monkeypatch, says="the link has \\d+ letters, and the longest one that opens has 150")
    assert not there.orders


def test_a_link_says_nothing_about_people_without_a_warning(tmp_path, monkeypatch, capsys):
    """What is chosen is written in the link. And the names of people are not said here, even if one is not well written."""
    folder, there, model = with_paper(tmp_path, monkeypatch, "--ask", "producto")
    monkeypatch.setattr(govern, "personal", lambda table, column: column == "producto")
    capsys.readouterr()
    do(folder, "plan", monkeypatch=monkeypatch)
    assert "- Producto parece decir quién es alguien. Si eliges uno en un enlace, queda escrito en el enlace.\n" in capsys.readouterr().out
    do(folder, "open", "--only", "Producto = CRUASAN", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "WARNING: Producto seems to say who somebody is" in said and "?rp:producto=Cruas%C3%A1n\n" in said, "with its accent and its capital, as it is in the data"
    assert "Bocadillo" not in refused(folder, "open", "--only", "Producto = Pepe", monkeypatch=monkeypatch, says="Producto has no Pepe. Its values are not said here")


# ---------------------------------------------------------------- again, by hand, and cut in the middle

def test_the_same_apply_does_nothing_twice(tmp_path, monkeypatch, capsys):
    folder, there, model = with_paper(tmp_path, monkeypatch)
    capsys.readouterr()
    do(folder, "plan", monkeypatch=monkeypatch)
    assert "- cafe_para_imprimir ya está en Fabric, como lo ves aquí. No hay nada que cambiar.\n" in capsys.readouterr().out
    do(folder, "apply", monkeypatch=monkeypatch)
    assert "already in Fabric as the plan says: cafe_para_imprimir" in capsys.readouterr().out and not there.orders


@pytest.mark.parametrize("how", ["before", "after", "late"])
def test_an_apply_that_was_cut_goes_on_with_the_same_one(tmp_path, monkeypatch, capsys, how):
    """In every moment: before its order arrives, after it and before its answer, and with one that arrives late. There is one paper at the end, it is ours, and it is the one of the plan."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    do(folder, "draft", monkeypatch=monkeypatch)
    for said, where in every_cut(folder, there, how, lambda: do(folder, "apply", monkeypatch=monkeypatch), monkeypatch, capsys):
        state = state_of(folder)
        assert state["items"]["paper"] == there.items["cafe_para_imprimir.PaginatedReport"]["id"] and not {"creating", "creating_since", "writing"} & set(state), where
        assert len([name for name in there.items if name.endswith(".PaginatedReport")]) == 1 and model.file() == paper.written(build.Project(folder), state["paper"]), where
        assert not paper.waits(build.Project(folder)) and "changed by hand" not in said and "Using your changes" not in said, where


def test_an_apply_without_time_goes_on_later(tmp_path, monkeypatch, capsys):
    folder, there, model = cafe(tmp_path, monkeypatch)
    do(folder, "draft", monkeypatch=monkeypatch)
    there.reply("/items", {"message": "Rdl Report Workload failed to import the report"}, method="POST", status=400, times=1)
    replies = list(there.replies)
    for number, (first, said, where) in enumerate(every_end(folder, there, lambda: do(folder, "apply", monkeypatch=monkeypatch), monkeypatch, capsys), 1):
        assert model.file() == paper.written(build.Project(folder), state_of(folder)["paper"]), where
        there.replies[:] = [one | {"times": 1} if one["where"] == "/items" else one for one in replies]
    assert number


def test_a_name_that_changes_after_a_cut(tmp_path, monkeypatch, capsys):
    """The paper was made, and the command was cut before it knew. Its name cannot change any more."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    do(folder, "draft", monkeypatch=monkeypatch)
    state = state_of(folder)
    there.make("cafe_para_imprimir.PaginatedReport")
    definitions.write(folder / "state.json", state | {"paper": json.loads((folder / "plan.json").read_text(encoding="utf-8"))["paper"], "creating": "paper", "creating_since": 0})
    do(folder, "draft", "--name", "Hoja del café", monkeypatch=monkeypatch)
    with pytest.raises(SystemExit) as ended:
        do(folder, "apply", monkeypatch=monkeypatch)
    assert "FIX: paper.name cannot change once it is in Fabric: it is cafe_para_imprimir." in str(ended.value) and len([name for name in there.items if name.endswith(".PaginatedReport")]) == 1


def test_fabric_that_cannot_import_it_now(tmp_path, monkeypatch, capsys):
    """It happens the first time, and with the same file it works a moment later. If it goes on like that, it says so and does not try for ever."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    do(folder, "draft", monkeypatch=monkeypatch)
    there.reply("/items", {"message": "Rdl Report Workload failed to import the report"}, method="POST", status=400)
    with pytest.raises(SystemExit) as ended:
        do(folder, "apply", monkeypatch=monkeypatch)
    assert "failed to import the report" in str(ended.value) and capsys.readouterr().out.count("Once more...") == 2 and "paper" not in state_of(folder)["items"]
    there.replies[0]["times"] = 2
    do(folder, "apply", monkeypatch=monkeypatch)
    assert capsys.readouterr().out.count("Once more...") == 2 and rdl.wrong(model.file(), state_of(folder)["items"]["model"]) == []


# What the real ones answered, word for word but for the number of the question. Fabric, to a paper of an account with the free license, and to one with the format that its page gives. And Power BI, a part of what it says of that account
NO_REASON = {"requestId": "R", "errorCode": "UnknownError", "moreDetails": [], "message": "An unexpected error occurred while processing the request", "isRetriable": False}
NO_FORMAT = {"requestId": "R", "errorCode": "InvalidDefinitionFormat", "message": "Requested item definition format is invalid", "isRetriable": False}
FREE = {"features": [{"name": "embedTrial", "state": "Enabled", "extendedState": "Enabled", "additionalInfo": {"usage": 0}}, {"name": "automaticallyPushAppToEndUsers", "state": "Disabled", "extendedState": "UserNotLicensed"},
                     {"name": "publishAppToEntireOrganization", "state": "Disabled", "extendedState": "UserNotLicensed"}]}


def test_a_license_that_is_missing_is_said_before_the_plan(tmp_path, monkeypatch, capsys):
    """Power BI does not say it of a paper, but of publishing an app: so it is a note, and apply tries all the same. With any other answer, or with none, nobody knows, and nothing is said."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    before = everything(folder)

    def look(answer=None, status=200):
        there.replies.clear()
        there.calls.clear()
        there.reply("availableFeatures", answer, status=status)
        capsys.readouterr()
        do(folder, "look", monkeypatch=monkeypatch)
        return capsys.readouterr().out
    said = look(FREE)
    assert "\nTHE PAPER: there is none in Fabric yet.\nNOTE: Power BI says that this account has no paid license, and to put a report to print in a workspace, Microsoft asks for a paid one: Power BI Pro, or Premium Per User. " in said, said
    assert "Without it, Fabric will most likely not take the paper. Tell them before the plan, and ASK if they want to go on\nnext step: draft\n" in said
    for answer, status in (({"features": [one | {"state": "Disabled", "extendedState": "DisabledByAdmin"} for one in FREE["features"]]}, 200), ({"features": [FREE["features"][1] | {"name": "somethingElse"}]}, 200), ({"features": None}, 200),
                           ("<html>Sign in to this network</html>", 200), (None, 403)):
        assert "NOTE" not in look(answer, status), answer
    assert everything(folder) == before and not there.orders, "look changes nothing"
    there.reply("availableFeatures", FREE)
    for command in ("draft", "apply"):
        do(folder, command, monkeypatch=monkeypatch)
    assert "NOTE" not in look(FREE) and "availableFeatures" not in [path for _, path, _ in there.calls], "once there is one, nobody asks about it"


def test_fabric_that_does_not_say_why(tmp_path, monkeypatch, capsys):
    """The license is what is most likely, and not what Fabric says. Nothing is made, it is not asked twice, and the same apply works another day. An error with its reason goes as it is."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    do(folder, "draft", monkeypatch=monkeypatch)

    def stops(where, answer):
        there.replies.clear()
        there.calls.clear()
        there.reply(where, answer, method="POST", status=400)
        capsys.readouterr()
        with pytest.raises(SystemExit) as ended:
            do(folder, "apply", monkeypatch=monkeypatch)
        assert "Once more..." not in capsys.readouterr().out and len([path for method, path, _ in there.calls if method == "POST" and where in path]) == 1
        return str(ended.value)
    for answer, more in ((NO_REASON, f"\n{paper.NO_REASON}"), (NO_FORMAT, "")):
        assert stops("/items", answer) == f"STOPPED: could not create w.Workspace/cafe_para_imprimir.PaginatedReport.\nFabric answered 400.\n{json.dumps(answer)}{more}"
        state = state_of(folder)
        assert "paper" not in state["items"] and not {"creating", "creating_since", "writing"} & set(state) and not [name for name in there.items if name.endswith(".PaginatedReport")]
    assert "The most likely reason is the license" in paper.NO_REASON and "ASK them which one they have" in paper.NO_REASON and "If they have one, it is something else, and this guide does not know what" in paper.NO_REASON
    there.replies.clear()
    do(folder, "apply", monkeypatch=monkeypatch)
    assert model.file() == paper.written(build.Project(folder), state_of(folder)["paper"])
    do(folder, "draft", "--landscape", monkeypatch=monkeypatch)
    assert "UnknownError" in (said := stops("updateDefinition", NO_REASON)) and "license" not in said, "it let the paper be made: nobody knows what this one is"


def test_the_format_of_the_page_of_microsoft(tmp_path, monkeypatch):
    """Its page says to send the format of the definition with the files. The real one does not take a paper that has it, so the guide sends only the files."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    do(folder, "draft", monkeypatch=monkeypatch)
    there.calls.clear()
    do(folder, "apply", monkeypatch=monkeypatch)
    [(path, sent)] = [(path, body) for method, path, body in there.calls if method == "POST" and path.endswith("/items")]
    assert set(sent["definition"]) == {"parts"} and [part["path"] for part in sent["definition"]["parts"]] == ["cafe_para_imprimir.rdl"]
    with pytest.raises(SystemExit) as ended:
        fabric.ended(path, sent | {"displayName": "other", "definition": sent["definition"] | {"format": "PaginatedReportDefinition"}})
    assert "Fabric answered 400." in str(ended.value) and "InvalidDefinitionFormat" in str(ended.value) and "other.PaginatedReport" not in there.items


def test_what_somebody_changed_by_hand_is_what_goes(tmp_path, monkeypatch, capsys):
    folder, there, model = with_paper(tmp_path, monkeypatch)
    file = folder / "fabric" / "cafe_para_imprimir.PaginatedReport" / "cafe_para_imprimir.rdl"
    good = file.read_text(encoding="utf-8")
    file.write_text(good.replace("<Value>Cafe</Value>", "<Value>El café de la esquina</Value>"), encoding="utf-8")
    capsys.readouterr()
    do(folder, "look", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "NOTE: its file was changed by hand" in said and "NOTE: what was changed by hand in the file of the paper is not in Fabric yet. Do apply after their yes: it puts it there\n" in said
    do(folder, "apply", monkeypatch=monkeypatch)
    assert "Using your changes in" in capsys.readouterr().out and "El café de la esquina" in model.file()
    do(folder, "look", monkeypatch=monkeypatch)
    assert capsys.readouterr().out.count("NOTE") == 1
    do(folder, "plan", monkeypatch=monkeypatch)
    assert "- Alguien cambió cafe_para_imprimir a mano, y esos cambios se quedan. Lo que cambies aquí no le llega.\n" in capsys.readouterr().out
    do(folder, "check", monkeypatch=monkeypatch)
    assert capsys.readouterr().out.count("Match: yes") == 3
    file.write_text(good.replace("<PageWidth>21cm", "<PageWidth>20cm"), encoding="utf-8")
    refused(folder, "apply", monkeypatch=monkeypatch, says="the file of the paper is not right, and it was not uploaded: .*a blank page would come out behind each one")
    file.write_text(good + "\n", encoding="utf-8")
    other = file.with_name("otro.rdl")
    other.write_text(good, encoding="utf-8")
    refused(folder, "apply", monkeypatch=monkeypatch, says="there has to be only one file, cafe_para_imprimir.rdl, and there is: .*otro.rdl")
    other.unlink()
    do(folder, "draft", "--rows", "mes", monkeypatch=monkeypatch)
    refused(folder, "apply", monkeypatch=monkeypatch, says="was changed by hand, .* and what changed in the plan is not in it. Nothing was changed. ASK what they want")
    assert "El café de la esquina" in model.file(), "nothing of that has gone up"


def test_what_somebody_changed_in_fabric_is_not_lost(tmp_path, monkeypatch, capsys):
    folder, there, model = with_paper(tmp_path, monkeypatch)
    ours, sent = model.file(), there.items["cafe_para_imprimir.PaginatedReport"]["sent"]
    theirs = ours.replace("<Value>Cafe</Value>", "<Value>Changed in Fabric</Value>")
    sent["cafe_para_imprimir.rdl"] = theirs.encode("utf-8")
    capsys.readouterr()
    do(folder, "look", monkeypatch=monkeypatch)
    assert "NOTE: somebody changed it in Fabric, after this guide wrote it. That change stays, unless apply --replace writes it again\n" in capsys.readouterr().out
    refused(folder, "apply", monkeypatch=monkeypatch, says="cafe_para_imprimir was changed in Fabric, after this guide wrote it. Nothing was changed now")
    assert model.file() == theirs
    do(folder, "apply", "--replace", monkeypatch=monkeypatch)
    [copy] = (folder / "copies").rglob("*.rdl")
    assert model.file() == ours and copy.read_text(encoding="utf-8") == theirs


def test_a_paper_that_somebody_deleted(tmp_path, monkeypatch, capsys):
    folder, there, model = with_paper(tmp_path, monkeypatch)
    was = there.items.pop("cafe_para_imprimir.PaginatedReport")["id"]
    capsys.readouterr()
    do(folder, "look", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "NOTE: somebody deleted it in Fabric. If they want it again: plan, and apply after their yes\n" in said and "next step: plan" in said
    do(folder, "apply", monkeypatch=monkeypatch)
    assert state_of(folder)["items"]["paper"] == there.items["cafe_para_imprimir.PaginatedReport"]["id"] != was


def test_a_plan_that_changed_after_the_paper(tmp_path, monkeypatch, capsys):
    """The paper of before goes on working, and everything that looks at it says that it is the one of before. After another apply, nobody says it."""
    folder, there, model = with_paper(tmp_path, monkeypatch)
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    definitions.write(folder / "plan.json", plan | {"project": "Café Luna"})
    note = "NOTE: the paper in Fabric is from before the last changes of plan.json, or of this guide. Show it with plan, and write it again with apply after their yes"
    capsys.readouterr()
    for command in ("look", "open", "check"):
        do(folder, command, monkeypatch=monkeypatch)
        assert note in capsys.readouterr().out, command
    there.orders.clear()
    do(folder, "plan", monkeypatch=monkeypatch)
    assert "- Con tu sí, cafe_para_imprimir se vuelve a escribir. No cambia nada más.\n" in capsys.readouterr().out
    do(folder, "apply", monkeypatch=monkeypatch)
    assert "<Value>Café Luna</Value>" in model.file() and there.orders == [("definition", "cafe_para_imprimir.PaginatedReport")]
    capsys.readouterr()
    for command in ("look", "open", "check"):
        do(folder, command, monkeypatch=monkeypatch)
        assert "NOTE" not in capsys.readouterr().out, command
    definitions.write(folder / "plan.json", plan | {"gold": plan["gold"] | {"measures": plan["gold"]["measures"][1:]}})  # and one that does not go with the paper any more
    for command in ("open", "check"):
        refused(folder, command, monkeypatch=monkeypatch, says="the part paper of the plan does not go with them. Do plan: it says what to put right. Nothing was changed")
    capsys.readouterr()
    with pytest.raises(SystemExit) as ended:
        do(folder, "apply", monkeypatch=monkeypatch)
    assert "FIX: paper.totals has 'Ventas', which is not a total of the plan now. They are: Unidades, Líneas de venta." in str(ended.value)


def test_the_state_of_the_project_says_it_too(tmp_path, monkeypatch, capsys):
    """Status offers a paper to who has none, and says when the one that is there is from before."""
    folder, there, model = cafe(tmp_path, monkeypatch)

    def status():
        capsys.readouterr()
        step(folder, "status", monkeypatch=monkeypatch)
        return capsys.readouterr().out
    offer = "Un informe para imprimir. Hojas para una reunión, o un PDF igual cada vez (Un informe paginado), with /fabric-starter:print-report\n"
    assert f"from here, if they want it: {offer}" in status()
    do(folder, "draft", monkeypatch=monkeypatch)
    do(folder, "apply", monkeypatch=monkeypatch)
    said = status()
    assert f"from here, done: {offer}" in said and "cafe_para_imprimir (PaginatedReport): https://" in said and "the paper in Fabric" not in said
    definitions.write(folder / "plan.json", json.loads((folder / "plan.json").read_text(encoding="utf-8")) | {"project": "Café Luna"})
    assert "\nthe paper in Fabric is from before the last changes of plan.json, or of this guide. Show it with plan, and write it again with apply after their yes, with the print-report guide (/fabric-starter:print-report)\n" in status()
    state = state_of(folder)
    del state["items"]["model"]
    definitions.write(folder / "state.json", state)
    assert "the paper in Fabric" not in status(), "the model goes first, and status does not fail"


def test_colors_that_are_not_right_are_said(tmp_path, monkeypatch, capsys):
    """The paper has the colors of the plan. If somebody wrote them wrong there, plan says it, and no command ends in an error of Python."""
    folder, there, model = with_paper(tmp_path, monkeypatch)

    def nobody_knows_them(plan):
        raise ValueError("There is no style called 'nigth'.")
    monkeypatch.setattr(paper, "colors", nobody_knows_them)
    capsys.readouterr()
    with pytest.raises(SystemExit):
        do(folder, "plan", monkeypatch=monkeypatch)
    assert "FIX: style is not right in plan.json, and the paper has its colors. There is no style called 'nigth'.\n" in capsys.readouterr().out
    refused(folder, "apply", monkeypatch=monkeypatch, says="FIX: style is not right in plan.json")
    capsys.readouterr()
    for command in ("look", "open", "check"):
        do(folder, command, monkeypatch=monkeypatch)
        assert "does not go with them. Do plan: it says what to put right" in capsys.readouterr().out, command
    assert not written_in(there)


def test_a_change_that_did_not_arrive(tmp_path, monkeypatch, capsys):
    """Fabric did not take the new one, and it has the one of before. Nobody says that it is there already."""
    folder, there, model = with_paper(tmp_path, monkeypatch)
    before = model.file()
    do(folder, "draft", "--landscape", monkeypatch=monkeypatch)
    there.reply("updateDefinition", {"message": "Something went wrong"}, method="POST", status=500)
    with pytest.raises(SystemExit) as ended:
        do(folder, "apply", monkeypatch=monkeypatch)
    assert "could not write cafe_para_imprimir" in str(ended.value) and model.file() == before
    there.replies.clear()
    capsys.readouterr()
    do(folder, "look", monkeypatch=monkeypatch)
    assert "NOTE: the last apply did not finish, and the paper in Fabric is the one of before. Do apply again\n" in capsys.readouterr().out
    do(folder, "plan", monkeypatch=monkeypatch)
    assert "- Con tu sí, cafe_para_imprimir se vuelve a escribir." in capsys.readouterr().out
    do(folder, "apply", monkeypatch=monkeypatch)
    assert "<PageWidth>29.7cm</PageWidth>" in model.file() and not paper.waits(build.Project(folder))


# ---------------------------------------------------------------- if it adds up

def test_a_company_that_does_not_let_reports_out(tmp_path, monkeypatch, capsys):
    """A 403 is not a failure of the paper: it says what the paper has to say at the end, and it is the person who looks."""
    folder, there, model = with_paper(tmp_path, monkeypatch)
    model.refuses = 403, {"error": {"code": "PowerBINotAuthorizedException", "message": "somebody@example.com cannot do it"}}
    capsys.readouterr()
    do(folder, "check", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert said.count("in what the paper asks for. Match: yes") == 3 and "it answered 403: this account, or this company, cannot take reports out like this" in said and "example.com" not in said
    assert "ASK the person to open it, without choosing anything, and to look at its last line, Total. It has to say: Ventas 18.751,9, Unidades 8.806, Líneas de venta 364\n" in said and f"open it: {build.Project(folder).link('paper')}\n" in said


def test_a_notebook_that_fails_is_not_a_paper_that_fails(tmp_path, monkeypatch, capsys):
    folder, there, model = with_paper(tmp_path, monkeypatch)
    monkeypatch.setattr(paper, "run_once", lambda workspace, code: fabric.stop("the notebook that looks at the source could not start.\nsomebody@example.com has no capacity"))
    capsys.readouterr()
    do(folder, "check", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "Fabric did not let this guide take the paper out to add it up (the notebook that looks at the source could not start. (an email address) has no capacity)" in said and "It has to say: Ventas 18.751,9" in said


def test_a_paper_that_does_not_add_up_is_said(tmp_path, monkeypatch, capsys):
    """On the sheet, or already in what it asks for. A row without a total is one that nobody would see in the paper."""
    folder, there, model = with_paper(tmp_path, monkeypatch)
    model.spoils = lambda rows: rows[1:]
    capsys.readouterr()
    refused(folder, "check", monkeypatch=monkeypatch, says="the paper does not add up to the same as the model. Nobody should print it yet")
    said = capsys.readouterr().out
    assert "- Ventas: 18.751,9 in the model, and " in said and said.count("on the paper. Match: NO, something is wrong") == 3
    model.spoils = lambda rows: [*rows, {"PaperSection": "Bebida", "PaperRow": "Agua", "PaperTotal1": None, "PaperTotal2": 5, "PaperTotal3": 1}]
    refused(folder, "check", monkeypatch=monkeypatch, says="does not add up")
    said = capsys.readouterr().out
    assert "18.751,9 on the paper. Match: yes" in said and "8.811 on the paper. Match: NO" in said and "365 on the paper. Match: NO" in said, "a row counts also when its first total is empty"
    model.spoils = lambda rows: []
    do(folder, "check", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "in what came out there were no rows with those names" in said and "Match: NO" not in said, "it opened empty, or its names changed: a person has to look"
    file = folder / "fabric" / "cafe_para_imprimir.PaginatedReport" / "cafe_para_imprimir.rdl"
    text = file.read_text(encoding="utf-8")
    file.write_text(text.replace("[Ventas], ", "[Unidades], "), encoding="utf-8")
    model.refuses = 403, {}
    refused(folder, "check", monkeypatch=monkeypatch, says="does not add up")
    assert "- Ventas: 18.751,9 in the model, and 8.806 in what the paper asks for. Match: NO" in capsys.readouterr().out
    there.reply("executeQueries", status=429)
    refused(folder, "check", monkeypatch=monkeypatch, says="the model did not say its totals, so there is nothing to compare with")


# ---------------------------------------------------------------- what stops

EVERY = ("look", "draft", "plan", "apply", "open", "check")


def test_without_its_model_there_is_nothing_to_print(tmp_path, monkeypatch):
    """Somebody deleted the model, and the command that was making it again was cut. Each command says how to go on. And status, which also asks if the paper is from before, does not end in an error."""
    folder, there, model = with_paper(tmp_path, monkeypatch)
    state = state_of(folder)
    del state["items"]["model"]
    definitions.write(folder / "state.json", state)
    for command in EVERY:
        refused(folder, command, monkeypatch=monkeypatch, says="the model of this project is not there now: the last command was cut while it was making it again. Do status")
    assert paper.waits(build.Project(folder)) == ""


def test_the_paper_goes_away_with_the_project(tmp_path, monkeypatch, capsys):
    """With the command that the guide gives, which is the usual one. It goes before the model that it reads."""
    folder, there, model = with_paper(tmp_path, monkeypatch)
    capsys.readouterr()
    for more in ((), ("--yes",)):
        begin(monkeypatch, fabric.PATIENCE)
        monkeypatch.setattr(sys, "argv", ["remove.py", str(folder), *more])
        remove.main()
        said = capsys.readouterr().out
        assert 0 < said.index("cafe_para_imprimir.PaginatedReport") < said.index("cafe_model.SemanticModel") and ("Nothing was deleted" in said) != bool(more)
        assert ("cafe_para_imprimir.PaginatedReport" in there.items) != bool(more)
    assert not there.items


def test_without_a_model_there_is_no_paper(tmp_path, monkeypatch):
    folder, there = new_project(tmp_path, monkeypatch)
    for name in ("bronze", "silver", "gold"):
        step(folder, name, monkeypatch=monkeypatch)
    there.orders.clear()
    for command in EVERY:
        refused(folder, command, monkeypatch=monkeypatch, says="this project has no semantic model yet, and that is what the paper reads")
    assert not there.orders and "paper" not in build.Project(folder).plan


def test_without_a_paper_there_is_nothing_to_open(tmp_path, monkeypatch):
    folder, there, model = cafe(tmp_path, monkeypatch)
    for command in ("open", "check"):
        refused(folder, command, monkeypatch=monkeypatch, says="this project has no report to print in Fabric yet. Do draft and plan")
    refused(folder, "apply", monkeypatch=monkeypatch, says="FIX: plan.json has no part paper. Run draft first.")


def test_the_copy_in_production_does_not_have_its_own(tmp_path, monkeypatch, capsys):
    folder, there, model = cafe(tmp_path, monkeypatch)
    do(folder, "draft", monkeypatch=monkeypatch)
    definitions.write(folder / "plan.json", build.Project(folder).plan | {"copy_of": "../pruebas"})
    before = everything(folder)
    for command in ("draft", "apply"):
        refused(folder, command, monkeypatch=monkeypatch, says="This is the copy in Production. Change it in Tests")
    capsys.readouterr()
    do(folder, "look", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "THE PAPER: the copy in Production does not have one yet. It is made in Tests" in said and "next step" not in said
    assert everything(folder) == before and not there.orders


def test_the_step_that_is_missing_goes_first(tmp_path, monkeypatch):
    """The paper asks the model of Fabric, and not the one of the plan."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    do(folder, "draft", monkeypatch=monkeypatch)
    plan = build.Project(folder).plan
    changes = {"gold": plan | {"gold": plan["gold"] | {"measures": [*plan["gold"]["measures"], {"name": "Más unidades", "sum": "unidades"}]}}, "silver": plan | {"tables": plan["tables"] | {"ventas": plan["tables"]["ventas"] | {"key": ["id_venta", "fecha"]}}}}
    for first, changed in changes.items():
        definitions.write(folder / "plan.json", changed)
        refused(folder, "apply", monkeypatch=monkeypatch, says=f"the step '{first}' goes first, with the new-project guide")
    definitions.write(folder / "plan.json", plan)
    definitions.write(folder / "state.json", state_of(folder) | {"applying": True})
    refused(folder, "apply", monkeypatch=monkeypatch, says="the new-data guide \\(/fabric-starter:new-data\\) goes first")
    assert not there.orders


def test_a_name_that_is_taken(tmp_path, monkeypatch):
    """By another piece of the project, and by somebody else in the workspace."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    for name in ("cafe_report", "CAFE_MODEL", "hoja/1", " hoja", ""):
        do(folder, "draft", "--name", name, monkeypatch=monkeypatch)
        refused(folder, "apply", monkeypatch=monkeypatch, says="FIX: paper.name needs a name that the project does not have yet")
    do(folder, "draft", "--name", "Hoja de caja", monkeypatch=monkeypatch)
    there.make("Hoja de caja.PaginatedReport")
    refused(folder, "apply", monkeypatch=monkeypatch, says="Hoja de caja")
    assert not there.orders and "paper" not in state_of(folder)["items"]


@pytest.mark.parametrize("field, value, says", [
    ("group", "tienda", "paper.group has 'tienda', which is not a column of gold now. They are: fecha, producto, categoria, mes."), ("group", "fecha", "paper.group cannot be fecha: there would be a part for each day"),
    ("group", "producto", "paper.group and paper.rows are the same column"), ("rows", "tienda", "paper.rows has 'tienda'"), ("rows", "", "paper.rows needs a column"),
    ("totals", [], "paper.totals is empty"), ("totals", ["Ventas", "Ventas"], "paper.totals has the same total twice"), ("totals", ["Beneficio"], "paper.totals has 'Beneficio', which is not a total of the plan now"),
    ("ask", ["tienda"], "paper.ask has 'tienda'"), ("ask", ["categoria", "categoria"], "paper.ask has the same column twice"),
    ("size", "a3", "paper needs these parts, as draft writes them"), ("landscape", "yes", "paper needs these parts"), ("totals", "Ventas", "paper needs these parts"), ("other", 1, "paper needs these parts"), (None, "x", "plan.json has no part paper"),
])
def test_what_somebody_wrote_in_the_plan_is_looked_at(tmp_path, monkeypatch, capsys, field, value, says):
    plan = coffee_plan(tmp_path, monkeypatch)
    project = build.Project(tmp_path / "cafe")
    project.plan["paper"] = paper.propose(plan, {}) | {field: value} if field else value
    capsys.readouterr()
    assert not paper.print_plan(project)
    said = capsys.readouterr().out
    assert f"FIX: {says}" in said and "The plan is ready" not in said and "|---|" not in said


# ---------------------------------------------------------------- other projects

def test_a_paper_with_too_many_sheets_is_said_before(tmp_path, monkeypatch, capsys):
    """Nobody wants a hundred sheets without knowing it. It is said with the plan, and the person decides."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    there.model = lambda query: {"[c0]": 90, "[c1]": 5000, "[c2]": 2, "[c3]": 3}
    capsys.readouterr()
    do(folder, "draft", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "NOTE" not in said and "| Una fila para cada | Mes |" in said, "it does not propose it"
    do(folder, "draft", "--rows", "producto", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "NOTE: Producto has 5000 different values, and each one is a row: more than 119 sheets. ASK if they want it like that" in said and "The plan is ready." in said


def test_what_the_person_says_stays(tmp_path, monkeypatch, capsys):
    """Each draft changes only what it says. What was only proposed goes with the change, and what the person chose does not move."""
    folder, there, model = cafe(tmp_path, monkeypatch)

    def now(*more):
        do(folder, "draft", *more, monkeypatch=monkeypatch)
        found = build.Project(folder).plan["paper"]
        return found["group"], found["rows"], found["ask"], found["size"], found["landscape"], len(found["totals"])
    assert now() == ("categoria", "producto", ["fecha", "categoria"], "a4", False, 3)
    assert now("--landscape") == ("categoria", "producto", ["fecha", "categoria"], "a4", True, 3)
    assert now("--group", "none") == (None, "producto", ["fecha"], "a4", True, 3), "it asked for the parts, and there are none"
    assert now("--ask", "Categoría", "--size", "letter") == (None, "producto", ["categoria"], "letter", True, 3)
    assert now("--group", "MES", "--totals", "ventas") == ("mes", "producto", ["categoria"], "letter", True, 1), "what they asked for stays"
    assert now("--rows", "Mes", "--portrait") == ("categoria", "mes", ["categoria"], "letter", False, 1), "the same column cannot be the two things"
    assert now("--ask", "none") == ("categoria", "mes", [], "letter", False, 1)
    assert "| Antes de abrirse, pregunta | Nada: sale todo |" in capsys.readouterr().out
    assert now("--again") == ("categoria", "producto", ["fecha", "categoria"], "a4", False, 3)


def test_the_date_is_the_date_whatever_its_name_is(tmp_path, monkeypatch, capsys):
    """People ask for the date, and its column can have another name. With one that is called like that, it is that one."""
    folder, there, model = cafe(tmp_path, monkeypatch)
    plan = json.loads(json.dumps(build.Project(folder).plan).replace('"fecha"', '"dia_de_venta"'))
    definitions.write(folder / "plan.json", plan)
    there.model = lambda query: {}
    for asked in ("fecha", "Fechas", "date", "dia de venta"):
        do(folder, "draft", "--ask", asked, "producto", monkeypatch=monkeypatch)
        assert build.Project(folder).plan["paper"]["ask"] == ["dia_de_venta", "producto"], asked
    assert "| Antes de abrirse, pregunta | Desde, Hasta y Producto. Si nadie toca nada, sale todo |" in capsys.readouterr().out


@pytest.mark.parametrize("to", ["warehouse", "sqldatabase"])
def test_gold_in_another_place_gives_the_same_paper(tmp_path, monkeypatch, capsys, to):
    """The paper only reads the model."""
    folder, there, model = cafe(tmp_path, monkeypatch, to=to)
    do(folder, "draft", monkeypatch=monkeypatch)
    do(folder, "apply", monkeypatch=monkeypatch)
    capsys.readouterr()
    do(folder, "check", monkeypatch=monkeypatch)
    assert capsys.readouterr().out.count("on the paper. Match: yes") == 3


def test_a_role_that_does_not_see_what_the_paper_has(tmp_path, monkeypatch, capsys):
    """The paper reads with the account of whoever opens it. With a total that a role hides, they would get an error, and the plan says it before."""
    folder, there, model = test_govern.with_rules(tmp_path, monkeypatch)
    capsys.readouterr()
    do(folder, "draft", monkeypatch=monkeypatch)
    said, roles = capsys.readouterr().out, govern.roles_in(state_of(folder))
    hides = [role for role in roles if role["hide"]]
    assert hides and f"- Los roles de tu proyecto valen también aquí: {govern.in_words([role['name'] for role in roles], paper.WORDS['es'])}.\n" in said
    for role in hides:
        assert f"- Quien esté en {role['name']} no puede ver {govern.in_words(govern.hidden_by(build.Project(folder).plan, role), paper.WORDS['es'])}, y este papel lo lleva: le dará un error." in said
    hidden = {name for role in hides for name in govern.hidden_by(build.Project(folder).plan, role)}
    do(folder, "draft", "--totals", *[one["name"] for one in build.Project(folder).plan["gold"]["measures"] if one["name"] not in hidden], monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "le dará un error" not in said and f"- Se quedan fuera: {govern.in_words(sorted(hidden), paper.WORDS['es'])}." in said


def test_two_tables_joined_and_names_that_come_twice(tmp_path, monkeypatch, capsys):
    """Three tables, two of them with a column of the same name: each one is itself, in the question, on the sheet and in the link. And a total with an @ in its name is not taken for something that the paper asks."""
    files = {"ventas.csv": "id;producto;tienda;fecha;unidades\n" + "".join(f"{number};{number % 3 + 1};{number % 2 + 1};{number % 28 + 1:02}/{number % 2 + 1:02}/2026;{number}\n" for number in range(1, 41)),
             "productos.csv": "id_producto;nombre\n1;Pan\n2;Café\n3;Té\n", "tiendas.csv": "id_tienda;nombre\n1;Centro\n2;Puerto de l'Est\n"}
    for name, content in files.items():
        (tmp_path / name).write_text(content, encoding="utf-8")
    plan = draft(tmp_path, monkeypatch, [str(tmp_path / name) for name in files], "--lang", "es", "--total", "Unidades @hoy=unidades", "--by", "fecha", "nombre_producto", "nombre_tienda")
    assert len(plan["gold"]["joins"]) == 2 and list(definitions.groups_of(plan)) == ["fecha", "nombre_producto", "nombre_tienda", "mes"]
    folder, there = tmp_path / "p", FakeFabric(monkeypatch)
    there.number, coffee = "11111111-1111-4111-8111-111111111111", test_govern.Coffee(folder, there)
    monkeypatch.setattr(build.shutil, "which", lambda name: name)
    for name in build.STEPS:
        step(folder, name, monkeypatch=monkeypatch)
    model = Model(coffee, monkeypatch)
    capsys.readouterr()
    do(folder, "draft", monkeypatch=monkeypatch)
    do(folder, "apply", monkeypatch=monkeypatch)
    do(folder, "check", monkeypatch=monkeypatch)
    do(folder, "open", "--only", "nombre_tienda=puerto de l'est", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "- Unidades @hoy: 820 in the model, and 820 on the paper. Match: yes\n" in said and "?rp:nombre_tienda=Puerto%20de%20l%27Est\n" in said
    assert [(row["PaperSection"], row["PaperRow"], row["PaperTotal1"]) for row in model.drawn(nombre_tienda=["Puerto de l'Est"])] == [
        ("Puerto de l'Est", name, sum(number for number in range(1, 41) if number % 2 and number % 3 == place)) for place, name in ((1, "Café"), (0, "Pan"), (2, "Té"))]


@pytest.mark.parametrize("header, more, sections", [
    ("importe;L'àrea \"nova\" [2];Año d'inici", (), ["(sin dato)", "Forn d'en Pau", 'Lo "bo"']),  # a text without anything has already a name in gold, and a number that is empty gets one here
    ("importe;L'àrea \"nova\" [2];Año d'inici", ("--group", "ano_d_inici", "--rows", "l_area_nova_2"), ["(sin dato)", "9", "10", "2026"]),
    ("importe;L'àrea \"nova\" [2];Año d'inici", ("--group", "importe", "--rows", "l_area_nova_2"), ["1", "2", "4", "5", "7,5"]),  # a number with decimals, as they are written in Spanish
])
def test_another_project_from_the_plan_to_the_sheet(tmp_path, monkeypatch, capsys, header, more, sections):
    """Without dates, with one table, with quotes, brackets and accents, and with rows that have no area and no year. What the paper adds up to is what the model has, also with those."""
    file = tmp_path / "vendes.csv"
    quoted = ";".join('"' + one.replace('"', '""') + '"' for one in ("id", *header.split(";")))
    file.write_text(quoted + "\n" + "\n".join(['1;5;Forn d\'en Pau;2026', '2;7,5;"Lo ""bo""";9', '3;1;;10', '4;2;Forn d\'en Pau;', '5;4;"Lo ""bo""";2026']) + "\n", encoding="utf-8")
    plan = draft(tmp_path, monkeypatch, [str(file)], "--lang", "es", "--total", "Lo d'arte=importe", "Files=count")
    folder, there = tmp_path / "p", FakeFabric(monkeypatch)
    plan["gold"]["by"] = ["l_area_nova_2", "ano_d_inici", *(["importe"] if "importe" in more else [])]
    definitions.write(folder / "plan.json", plan)
    there.number, coffee = "11111111-1111-4111-8111-111111111111", test_govern.Coffee(folder, there)
    monkeypatch.setattr(build.shutil, "which", lambda name: name)
    capsys.readouterr()
    for name in build.STEPS:
        step(folder, name, monkeypatch=monkeypatch)
    model = Rows(coffee, monkeypatch)
    do(folder, "draft", *more, monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "FIX" not in said and "| Antes de abrirse, pregunta | L'àrea \"nova\" [2]. Si nadie toca nada, sale todo |" in said or more, said
    do(folder, "apply", monkeypatch=monkeypatch)
    do(folder, "check", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "- Lo d'arte: 19,5 in the model, and 19,5 on the paper. Match: yes\n- Files: 5 in the model, and 5 on the paper. Match: yes\n" in said, said
    assert list(dict.fromkeys(row["PaperSection"] for row in model.drawn())) == sections, "in their order: a year after another one, and 9 before 10"


class Rows(Model):
    """The same model, for rows where something is empty: a text has a name already in gold, and a number or a date does not."""

    def rows(self):
        self.coffee.catch_up()
        plan = self.coffee.written("plan")
        kinds, texts = definitions.groups_of(plan), definitions.TEXTS[plan["language"]]
        day = next((name for name, kind in kinds.items() if kind == "date"), None)
        found = [row | ({texts["month"]: row[day] and f"{row[day]:%Y-%m}"} if day else {}) for row in self.coffee.gold]
        return [{definitions.label(plan, name) if name in kinds else name: texts["none"] if value is None and kinds.get(name) == "text" and name != texts["month"] else value for name, value in row.items()} for row in found]


def test_rows_without_a_date(tmp_path, monkeypatch, capsys):
    """With every date, they are in the paper, and the total is the one of the model. With only some dates, they are not of those days. And they have their own name, also as months and as days."""
    folder, there, model = with_paper(tmp_path, monkeypatch)
    model.coffee.gold = [row | {"fecha": None} if 100 <= number < 105 else row for number, row in enumerate(model.coffee.gold)]
    model, whole = Rows(model.coffee, monkeypatch), model.coffee.total("Unidades")
    of_them = sum(row["total_unidades"] for row in model.coffee.gold[100:105])
    units = lambda **chosen: sum(row["PaperTotal2"] for row in model.drawn(**chosen))  # noqa: E731
    assert of_them and units() == whole and units(StartDate="2026-09-02") + units(EndDate="2026-09-01") == whole - of_them
    assert units(StartDate="2026-01-01", EndDate="2026-12-31") == whole, "a longer time has every date too"
    for rows in ("mes", "fecha"):
        do(folder, "draft", "--rows", rows, monkeypatch=monkeypatch)
        do(folder, "apply", monkeypatch=monkeypatch)
        capsys.readouterr()
        do(folder, "check", monkeypatch=monkeypatch)
        assert capsys.readouterr().out.count("on the paper. Match: yes") == 3
        assert {row["PaperRow"] for row in model.drawn() if row["PaperRow"] is None or "sin" in row["PaperRow"]} == ({"(sin dato)"} if rows == "mes" else {None})
    assert '=IIf(IsNothing(Fields!PaperRow.Value), "(sin dato)", Fields!PaperRow.Value)' in values(model.file(), ".//Value")


# ---------------------------------------------------------------- the guide that Claude reads

GUIDE = ROOT / "skills" / "print-report" / "SKILL.md"


def test_the_guide_says_the_same_of_the_time_as_the_others():
    waits = r"Run it exactly like that.*?Never change the permission settings\."
    assert re.search(waits, GUIDE.read_text(encoding="utf-8")).group() == re.search(waits, (GUIDE.parents[1] / "table-care" / "SKILL.md").read_text(encoding="utf-8")).group()


def test_the_guide_only_says_what_the_script_does(monkeypatch, capsys):
    """Each command and each option that it writes exists, and none is missing."""
    guide = GUIDE.read_text(encoding="utf-8")

    def helps(*words):
        monkeypatch.setattr(sys, "argv", ["print_report.py", *words, "--help"])
        with pytest.raises(SystemExit) as ended:
            paper.main()
        assert not ended.value.code
        return capsys.readouterr().out
    commands = set(re.search(r"\{([a-z,]+)\}", helps()).group(1).split(","))
    options = {command: set(re.findall(r"--[a-z-]+", helps(command))) - {"--help"} for command in commands}
    written = [(command, more) for command, more in re.findall(r'(?:`|report\.py )([a-z]+) "<project folder>"([^`\n]*)', guide)]
    assert {command for command, _ in written} == commands == set(EVERY)
    assert all(set(re.findall(r"--[a-z-]+", more)) <= options[command] for command, more in written)
    assert set(re.findall(r"--[a-z][a-z-]+", guide)) - {"--yes"} == set().union(*options.values())  # --yes is of remove.py
    about = re.search("^description: (.*)$", guide, re.M).group(1)
    assert len(about) <= 1024 and all(f'"{words}"' in about for words in ("Quiero imprimir el informe", "informe paginado", "print the report", "paginated report"))
    assert re.findall(r"^name: (.+)$", guide, re.M) == ["print-report"] and re.search(r"^allowed-tools: (.+)$", guide, re.M).group(1) == ", ".join(f'{tool}(python "${{CLAUDE_SKILL_DIR}}/scripts/print_report.py" *)' for tool in ("Bash", "PowerShell"))
    assert all((ROOT / "skills" / name).is_dir() for name in re.findall(r"/fabric-starter:([a-z-]+)", guide)) and all((GUIDE.parent / path).is_file() for path in re.findall(r'python "\$\{CLAUDE_SKILL_DIR\}/(\S+)"', guide))


def test_the_launcher_runs_the_commands_of_the_guide(monkeypatch):
    """The file that Claude runs has only what is needed to find the code of the project."""
    launcher, given = GUIDE.parent / "scripts" / "print_report.py", []
    monkeypatch.setattr(paper, "main", lambda: given.append("main"))
    monkeypatch.setattr(fabric, "speak", lambda: given.append("speak"))
    monkeypatch.setattr(sys, "path", list(sys.path))
    runpy.run_path(str(launcher), run_name="__main__")
    assert given == ["speak", "main"] and [file.name for file in launcher.parent.glob("*.py")] == ["print_report.py"]


def test_each_word_is_in_the_two_languages():
    """And each one of them has the same places to fill in."""
    places = lambda words: {name: set(re.findall(r"\{(\w+)\}", " ".join(text) if isinstance(text, tuple) else text)) for name, text in words.items()}  # noqa: E731
    for words in (paper.WORDS, rdl.WORDS):
        assert set(words) == set(definitions.TEXTS) and places(words["es"]) == places(words["en"])


@pytest.mark.parametrize("lang", ["es", "en"])
def test_the_guide_shows_what_the_person_sees(tmp_path, monkeypatch, capsys, lang):
    """Stage 12: the plan of the sheet, what it asks before opening and its numbers are copied from here, and nobody has to remember to change them."""
    folder, there, model = cafe(tmp_path, monkeypatch, lang=lang)
    text = (ROOT / f"guide/{lang}.md").read_text(encoding="utf-8")
    start = text.index("\n## 12. ") + 1
    guide = text[start:text.index("\n## ", start)]
    do(folder, "draft", monkeypatch=monkeypatch)
    capsys.readouterr()
    do(folder, "plan", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    table = re.search(r"(?:^\|.*\n)+", said, re.M)[0].strip()
    assert len(table.split("\n")) == 8 and table in guide, said
    do(folder, "apply", monkeypatch=monkeypatch)
    root = ET.fromstring(next(content for path, content in there.items["cafe_para_imprimir.PaginatedReport" if lang == "es" else "cafe_to_print.PaginatedReport"]["sent"].items() if path.endswith(".rdl")))
    prompts = [found.text for found in root.iter() if found.tag.endswith("}Prompt")]
    assert len(prompts) == 3 and all(f"**{one}**" in guide for one in prompts), prompts
