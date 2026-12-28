"""The report to print: what is proposed for each project, its file, and what is seen in a file before it goes to Fabric. And its commands on the coffee, as the person asks for them: the model that
answers, and the paper that comes out, are made of the files that were uploaded, and the numbers are the ones of the coffee."""
import datetime
import itertools
import json
import re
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
    return ET.fromstring(text).findall("/".join(step if step in (".", "") else MAIN + step for step in path.split("/")))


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
    assert "ISBLANK('ventas_resumen'[Fecha]) && PaperFrom <= MIN('ventas_resumen'[Fecha]) && PaperTo >= MAX('ventas_resumen'[Fecha])" in rows, "with every date, also what has no date"
    assert "SUMMARIZECOLUMNS('ventas_resumen'[Categoría], 'ventas_resumen'[Producto], PaperDays, \"PaperTotal1\", [Ventas], \"PaperTotal2\", [Unidades], \"PaperTotal3\", [Líneas de venta])" in rows
    assert "IF('ventas_resumen'[Categoría] & \"\" = \"\", \"(sin dato)\", 'ventas_resumen'[Categoría] & \"\")" in rows, "an empty one has a name, or a list of values would leave it out"
    assert rows.endswith("ORDER BY\n\t[PaperPlace1], [PaperPlace2]") and "\"PaperPlace1\", 'ventas_resumen'[Categoría], \"PaperPlace2\", 'ventas_resumen'[Producto]" in rows, "a number goes in its order, and not as a text: 9 before 10"
    without = rdl.questions(plan, paper.propose(plan, {}, ask=[]))
    assert list(without) == ["Rows"] and "@" not in without["Rows"] and "FILTER" not in without["Rows"]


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
            days = [row[found[2]] for row in rows if row[found[2]]]
            return {"[PaperFirst]": min(days).isoformat(), "[PaperLast]": max(days).isoformat()}
        if found := re.fullmatch(r'EVALUATE\n\tSELECTCOLUMNS\(VALUES\((.+?)\), "PaperValue", (.+), "PaperPlace", \1\)\nORDER BY\n\t\[PaperPlace\]', query):
            name = re.fullmatch(COLUMN, found[1])[2]
            return [{"[PaperValue]": self.shown(found[2], {name: value})} for value in sorted({row[name] for row in rows}, key=lambda value: (value is not None, value))]
        given, what, result, order = re.fullmatch(r"DEFINE\n((?:\tVAR .+\n){3})?\tVAR PaperRows = SUMMARIZECOLUMNS\((.+)\)\nEVALUATE\n\tSELECTCOLUMNS\(PaperRows, (.+)\)\nORDER BY\n\t(.+)", query).groups()
        columns, days, totals = re.fullmatch(rf'((?:{COLUMN}, )+)(PaperDays, )?("PaperTotal1", .+)', what).group(1, 4, 5)
        columns, totals = [name for _, name in re.findall(COLUMN, columns)], re.findall(r'"(PaperTotal\d)", \[([^\]]+)\]', totals)
        assert bool(given) == bool(days)
        if given:
            rows = self.in_days(given, rows)
        parts, found = re.split(r'(?:^|, )"(Paper\w+)", ', result)[1:], []
        for key in {tuple(row[name] for name in columns) for row in rows}:
            of_them = [row for row in rows if tuple(row[name] for name in columns) == key]
            one = dict(zip(columns, key)) | {name: self.value(f"[{total}]", of_them) for name, total in totals}
            found.append({f"[{name}]": self.shown(dax, one) for name, dax in zip(parts[::2], parts[1::2])})
        return [{name: value.isoformat() if isinstance(value, datetime.datetime) else value for name, value in row.items() if value is not None} for row in sorted(found, key=lambda row: [row[name] for name in order.split(", ")])]

    def in_days(self, given, rows):
        """The rows that the dates let through, as the question says it."""
        day = r"DATE\(VALUE\(LEFT\((\S+), 4\)\), VALUE\(MID\(\3, 6, 2\)\), VALUE\(RIGHT\(\3, 2\)\)\)".replace(r"\3", "{}")
        first, last, name = re.fullmatch(rf"\tVAR PaperFrom = {day.format(*[chr(92) + '1'] * 2)}\n\tVAR PaperTo = {day.format(*[chr(92) + '2'] * 2)}\n\tVAR PaperDays = FILTER\(VALUES\((.+?)\), "
                                         r"\(\3 >= PaperFrom && \3 < PaperTo \+ 1\) \|\| \(ISBLANK\(\3\) && PaperFrom <= MIN\(\3\) && PaperTo >= MAX\(\3\)\)\)\n", given).groups()
        first, last, name = datetime.datetime.strptime(first, '"%Y-%m-%d"'), datetime.datetime.strptime(last, '"%Y-%m-%d"') + datetime.timedelta(1), re.fullmatch(COLUMN, name)[2]
        days = [row[name] for row in self.rows() if row[name]]
        return [row for row in rows if (first <= row[name] < last if row[name] else first <= min(days) and last > max(days))]

    def shown(self, dax, row):
        """A part of a row, as its DAX writes it."""
        if found := re.fullmatch(r'IF\((.+) = "", "([^"]+)", \1\)', dax):
            return self.shown(found[1], row) or found[2]
        if found := re.fullmatch(COLUMN + ' & ""', dax):
            return "" if row[found[2]] is None else str(row[found[2]])
        if found := re.fullmatch(rf'FORMAT\({COLUMN}, "yyyy-MM-dd"\)', dax):
            return f"{row[found[2]]:%Y-%m-%d}" if row[found[2]] else ""
        return row[(re.fullmatch(COLUMN, dax) or re.fullmatch(r"()\[(\w+)\]", dax))[2]]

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
            ET.SubElement(ET.SubElement(out, "ByRow_Collection"), "ByRow", {name: str(row[field]) for name, field in boxes.items()})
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
