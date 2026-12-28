"""The report to print: what is proposed for each project, its file, and what is seen in a file before it goes to Fabric. And its commands, on the coffee, as the person asks for them."""
import copy
import itertools
import re
import xml.etree.ElementTree as ET

import pytest

import build
import definitions
import paper
import rdl
from test_live import example, without_fabric  # noqa: F401
from test_sources import draft

MODEL = "11111111-2222-3333-4444-555555555555"
MAIN = f"{{{rdl.MAIN}}}"


def coffee_plan(tmp_path, monkeypatch, lang="es"):
    return example(tmp_path, monkeypatch, lang).plan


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
    assert values(text, ".//Textbox/DataElementName") == ["categoria", "producto", "ventas", "unidades", "lineas_de_venta"], "the totals do not go in a CSV: there they would be more rows"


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
