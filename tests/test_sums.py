"""Totals with a condition, and with the time between two dates: what a plan can say, who reads it, and that Spark and this computer give the same number, also when something is empty.

There is no Spark here: SQLite works out the SQL that Spark would get. What SQLite writes in another way is adapted in for_sqlite and in BASE, and only there:
- a text of Spark has \\\\ and \\' inside, and one of SQLite has two quotes in a row;
- the D of 0.21D says that a number is a double, and in SQLite 0.21 already is one;
- SQLite divides 7 / 2 without decimals, and Spark with them;
- datediff, unix_timestamp, to_date and date_format are functions of Spark. Here they work on texts such as 2026-03-01 23:30:00.000000, always in UTC, which is the time of a notebook in Fabric.
So it says if the calculation is right, and not if the real Spark accepts each word."""
import ast
import datetime
import itertools
import re
import sqlite3
import sys
import types
import warnings

import pytest

import build
import changes
import coffee
import definitions
import govern
import house
import incremental
import live
import sources
import star
import streams
import test_live
import test_paper
import tiny_spark
from fake_fabric import FakeFabric
from test_incremental import DESTINATIONS, compiles, example
from test_ship import Shop
from test_sources import draft
from test_star import cleaned, clinic, made
from test_steps import state_of, step

COLUMNS = {name: {"type": kind} for name, kind in {
    "tipo": "text", "clase": "text", "importe": "decimal", "unidades": "integer", "existencias": "integer", "minimo": "integer", "nota": "decimal",
    "abierto": "datetime", "cerrado": "datetime", "alta": "date", "baja": "date"}.items()}
MOMENT = "%Y-%m-%d %H:%M:%S.%f"
ODD_TEXTS = ["it's", "''", "'", 'say "no"', "C:\\new\\table", "\\", "a\\'b", "N/A", "ñandú, ¿sí?", "100% {x} %s _", "`tipo`", "x'; DROP TABLE t --", "/* a */", "3.5D", "days(a, b)", "$x", "a" * 200]


def moment(text):
    return datetime.datetime.fromisoformat(text)


def known(function):
    """A function of Spark: with something empty, it is empty."""
    return lambda *values: None if None in values else function(*(datetime.datetime.strptime(value, MOMENT if " " in value else "%Y-%m-%d") for value in values))


BASE = sqlite3.connect(":memory:", check_same_thread=False)  # the guide asks the pretend Fabric from another thread
BASE.create_function("datediff", 2, known(lambda end, start: (end.date() - start.date()).days))
BASE.create_function("unix_timestamp", 1, known(lambda value: (value.replace(microsecond=0) - datetime.datetime(1970, 1, 1)) // datetime.timedelta(seconds=1)))
BASE.create_function("to_date", 1, known(lambda value: f"{value:%Y-%m-%d}"))
BASE.create_function("date_format", 2, lambda value, shape: value and {"yyyy-MM": value[:7]}[shape])


def as_spark_reads(text):
    """What there is in a text of Spark, given with its quotes."""
    assert text[0] == text[-1] == "'"
    return re.sub(r"\\(.)", r"\1", text[1:-1])


def for_sqlite(sql):
    def written(found):
        piece = found.group(0)
        if piece[0] == "'":
            return "'" + as_spark_reads(piece).replace("'", "''") + "'"
        return "* 1.0 /" if piece == "/" else piece[:-1]
    return re.sub(r"'(?:[^'\\]|\\.)*'|/|(?<![\w`])\d[\d.]*(?:e[+-]?\d+)?D\b", written, sql)


def in_silver(value, kind):
    """What silver keeps of a value: of a date, its day, and of a moment, its time in UTC."""
    if not isinstance(value, datetime.datetime):
        return str(value) if isinstance(value, datetime.date) else value
    value = value.astimezone(datetime.timezone.utc).replace(tzinfo=None) if value.tzinfo else value
    return value.strftime("%Y-%m-%d" if kind == "date" else MOMENT)


def with_sql(sql, row, columns=COLUMNS):
    """What the SQL of a total gives in a row of silver."""
    names = ", ".join(f'? AS "{name}"' for name in columns)
    return BASE.execute(f"SELECT {for_sqlite(sql)} FROM (SELECT {names})", [in_silver(row.get(name), column["type"]) for name, column in columns.items()]).fetchone()[0]


def both(expression, row, columns=COLUMNS):
    """What a total gives in a row, which has to be the same here and with its SQL."""
    tree = sources.parse(expression, columns)
    here, there = sources.value_of(tree, row), with_sql(sources.to_sql(tree), row, columns)
    assert (here is None) == (there is None) and (here is None or here == pytest.approx(there, rel=1e-12, abs=1e-12)), (expression, sources.to_sql(tree), row, here, there)
    return here


# ---------------------------------------------------------------- what can be written

@pytest.mark.parametrize("expression, sql", [
    ("1 if tipo == 'Con baja' else 0", "CASE WHEN `tipo` = 'Con baja' THEN 1 ELSE 0 END"),
    ("importe if tipo in ('Ingreso', 'Abono') else 0", "CASE WHEN `tipo` IN ('Ingreso', 'Abono') THEN `importe` ELSE 0 END"),
    ("importe if tipo not in ['Ingreso'] else 0", "CASE WHEN `tipo` NOT IN ('Ingreso') THEN `importe` ELSE 0 END"),
    ("1 if existencias < minimo else 0", "CASE WHEN `existencias` < `minimo` THEN 1 ELSE 0 END"),
    ("1 if cerrado <= abierto else 0", "CASE WHEN `cerrado` <= `abierto` THEN 1 ELSE 0 END"),
    ("1 if alta <= cerrado else 0", "CASE WHEN `alta` <= to_date(`cerrado`) THEN 1 ELSE 0 END"),  # one of them is only a day: both are compared by days
    ("1 if cerrado is None else 0", "CASE WHEN `cerrado` IS NULL THEN 1 ELSE 0 END"),
    ("1 if tipo is not None else 0", "CASE WHEN `tipo` IS NOT NULL THEN 1 ELSE 0 END"),
    ("days(abierto, cerrado)", "datediff(`cerrado`, `abierto`)"),
    ("hours(abierto, cerrado)", "((unix_timestamp(`cerrado`) - unix_timestamp(`abierto`)) / 3600.0D)"),
    ("100 / hours(abierto, cerrado)", "(100 / ((unix_timestamp(`cerrado`) - unix_timestamp(`abierto`)) / 3600.0D))"),
    ("importe * 0.21 if tipo == clase else -importe", "CASE WHEN `tipo` = `clase` THEN (`importe` * 0.21D) ELSE (-`importe`) END"),
    ("1 if nota >= 4.5 and (tipo == 'a' or 'b' != tipo) else 0", "CASE WHEN (`nota` >= 4.5D AND (`tipo` = 'a' OR 'b' != `tipo`)) THEN 1 ELSE 0 END"),
    ("1 if days(abierto, cerrado) > 30 else 0", "CASE WHEN datediff(`cerrado`, `abierto`) > 30 THEN 1 ELSE 0 END"),
    ("(1 if unidades in (1, -2) else 0) - (2 if tipo is None else 3)", "(CASE WHEN `unidades` IN (1, (-2)) THEN 1 ELSE 0 END - CASE WHEN `tipo` IS NULL THEN 2 ELSE 3 END)")])
def test_each_thing_that_can_be_written_and_its_sql(expression, sql):
    assert sources.conditional(expression) and sources.to_sql(sources.parse(expression, COLUMNS)) == sql


@pytest.mark.parametrize("expression, sql", [
    ("unidades * (importe - 1)", "(`unidades` * (`importe` - 1))"), ("importe * unidades * (1 - nota)", "((`importe` * `unidades`) * (1 - `nota`))"),
    ("-unidades / 2 + 0.21", "(((-`unidades`) / 2) + 0.21)"), ("100000 * 100000 * unidades", "((100000 * 100000) * `unidades`)")])
def test_what_could_already_be_written_has_the_same_sql(expression, sql):
    assert not sources.conditional(expression) and sources.to_sql(sources.parse(expression, COLUMNS)) == sql


EVERYTHING = [
    "1 if tipo == 'Con baja' else 0", "1 if tipo != 'Con baja' else 0", "1 if 'Con baja' == tipo else 0", "1 if tipo == clase else 0", "1 if tipo != clase else 0", "importe if tipo in ('Con baja', 'Abono') else 0",
    "importe if tipo not in ('Con baja', 'Abono') else 0", "1 if unidades in (0, -2) else 0", "1 if unidades not in (0, 3.5) else 0", "1 if tipo is None else 0", "1 if cerrado is not None else 0",
    *[f"1 if unidades {sign} importe else 0" for sign in ("==", "!=", "<", "<=", ">", ">=")], *[f"1 if {one} {sign} {other} else 0" for one, other in (("abierto", "cerrado"), ("alta", "baja"), ("alta", "cerrado"), ("abierto", "baja")) for sign in ("==", "!=", "<", "<=", ">", ">=")],
    "days(abierto, cerrado)", "days(alta, cerrado)", "days(baja, alta)", "hours(abierto, cerrado)", "days(abierto, cerrado) / 7", "importe / hours(abierto, cerrado)", "importe if unidades > 0 else 0",
    "unidades / 2 if tipo is not None else 1 / 3", "importe / unidades if importe / unidades > 4 else 0", "1 if days(abierto, cerrado) >= 1 else 0", "1 if hours(abierto, cerrado) < 24.5 or cerrado is None else 0",
    "1 if tipo == 'Con baja' and unidades > 0 else 0", "1 if tipo != 'Con baja' or unidades > 0 else 0", "1 if (tipo == 'Con baja' or tipo is None) and importe >= 1.5 else 0", "unidades * importe if tipo == 'Con baja' else -importe",
    "10 if importe > 5 else 5 if importe > 0 else 0", "(importe if tipo == 'Con baja' else 0) - (unidades if tipo == 'Abono' else 0)", "1 if (1 if unidades > 0 else 0) == 0 else 0", "unidades if alta < baja else importe"]


@pytest.mark.parametrize("expression", EVERYTHING)
def test_spark_and_this_computer_give_the_same(expression):
    """In each row that comes from mixing these values, some of them empty."""
    used = dict.fromkeys(sources.columns_in(expression, COLUMNS))
    days = [None, moment("2026-03-01 23:30:00"), moment("2026-03-02 00:15:20.900000"), moment("2026-03-02 01:00:00+02:00"), moment("2026-03-02 00:00:00")]  # the fourth one is still the day before in UTC
    values = {"tipo": [None, "Con baja", "Abono", "con baja"], "clase": [None, "Con baja", "Abono"], "importe": [None, 0.0, 3.0, 12.5, -1.5], "unidades": [None, 0, 3, -2]} | dict.fromkeys(("abierto", "cerrado", "alta", "baja"), days)
    found = [both(expression, dict(zip(used, row))) for row in itertools.product(*(values[name] for name in used))]
    assert len(set(found)) > 1  # if every row gave the same, this would not look at anything


def test_with_something_empty_no_comparison_is_true():
    row = {"importe": 5.0, "abierto": moment("2026-03-01 10:00:00")}  # the type, the units and the date of the end are empty
    for expression, expected in {"1 if tipo == 'x' else 0": 0, "1 if tipo != 'x' else 0": 0, "1 if tipo in ('x',) else 0": 0, "1 if tipo not in ('x',) else 0": 0, "1 if tipo != clase else 0": 0, "1 if unidades < importe else 0": 0, "1 if unidades >= 0 else 0": 0,
                                 "1 if unidades not in (1, 2) else 0": 0, "1 if abierto <= cerrado else 0": 0, "1 if abierto != cerrado else 0": 0, "1 if tipo is None else 0": 1, "1 if tipo is not None else 0": 0, "1 if cerrado is None and importe > 1 else 0": 1,
                                 "1 if tipo != 'x' or importe > 1 else 0": 1, "importe if tipo != 'x' else 7": 7, "days(abierto, cerrado)": None, "hours(abierto, cerrado)": None, "days(abierto, cerrado) * 0": None, "unidades if importe > 1 else 0": None}.items():
        assert both(expression, row) == expected, expression


def test_what_is_empty_is_not_added_up():
    plan = {"source": "file", "tables": {"casos": {"columns": COLUMNS}}, "gold": {"main": "casos", "joins": [], "measures": [{"name": "Días", "sum": "days(alta, baja)"}, {"name": "Sin baja", "sum": "1 if baja is None else 0"}, {"name": "Horas", "sum": "hours(abierto, cerrado)"}]}}
    rows = [{"alta": moment("2026-01-30"), "baja": moment("2026-02-02")}, {"alta": moment("2026-02-02")}, {"alta": moment("2026-02-02"), "baja": moment("2026-02-01")}]
    assert sources.totals(plan, {"casos": rows}) == {"Días": 3 - 1, "Sin baja": 1, "Horas": 0}


@pytest.mark.parametrize("text", ODD_TEXTS)
@pytest.mark.parametrize("quoted", [repr, lambda text: '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'])
def test_a_text_can_have_almost_anything_inside(text, quoted):
    expression = f"1 if tipo == {quoted(text)} else 0"
    sql = sources.to_sql(sources.parse(expression, COLUMNS))
    assert re.fullmatch(r"CASE WHEN `tipo` = ('(?:[^'\\]|\\.)*') THEN 1 ELSE 0 END", sql) and as_spark_reads(sql[len("CASE WHEN `tipo` = "):-len(" THEN 1 ELSE 0 END")]) == text
    assert [both(expression, {"tipo": tipo}) for tipo in (text, text + "s", text[1:], None)] == [1, 0, 0, 0]


@pytest.mark.parametrize("start, end, days, hours", [
    ("2026-03-01 23:30:00", "2026-03-02 00:15:00", 1, 0.75), ("2026-03-02 00:15:00", "2026-03-01 23:30:00", -1, -0.75), ("2026-02-27 08:00:00", "2026-03-01 20:00:00", 2, 60), ("2026-03-01 08:00:00", "2026-03-01 08:00:00", 0, 0),
    ("2026-03-01 23:30:00", "2026-03-02 01:00:00+02:00", 0, -0.5),  # in UTC it is still the first of March, at 23:00
    ("2026-03-01 10:00:00.900000", "2026-03-01 11:00:00.100000", 0, 1),  # each moment in whole seconds, as unix_timestamp gives them
    ("1969-12-31 23:59:59.500000", "1970-01-01 00:00:00", 1, 1 / 3600), ("2019-01-01 00:00:00", "9999-12-31 00:00:00", 2914999, 69959976), ("0001-01-01 00:00:00+14:00", "0001-01-02 00:00:00+14:00", 1, 24)])
def test_the_time_between_two_dates(start, end, days, hours):
    row = {"abierto": moment(start), "cerrado": moment(end), "alta": moment(start), "baja": moment(end)}
    check = both if row["abierto"].year > 1 else lambda expression, row: sources.value_of(sources.parse(expression, COLUMNS), row)  # in UTC that one is before the year 1. Spark has it, and SQLite here does not
    assert [check(expression, row) for expression in ("days(abierto, cerrado)", "days(alta, baja)", "days(alta, cerrado)")] == [days] * 3
    assert check("hours(abierto, cerrado)", row) == pytest.approx(hours)


def test_two_dates_are_compared_with_their_time_only_if_both_have_it():
    row = {"abierto": moment("2026-03-01 08:00:00"), "cerrado": moment("2026-03-01 20:00:00"), "alta": moment("2026-03-01 08:00:00"), "baja": moment("2026-03-01 20:00:00")}  # a column of days can come with a time in the file, and silver leaves only the day
    same = {expression: both(f"1 if {expression} else 0", row) for expression in ("abierto == cerrado", "abierto < cerrado", "alta == baja", "alta < baja", "alta == cerrado", "cerrado > alta", "abierto >= baja")}
    assert same == {"abierto == cerrado": 0, "abierto < cerrado": 1, "alta == baja": 1, "alta < baja": 0, "alta == cerrado": 1, "cerrado > alta": 0, "abierto >= baja": 1}


@pytest.mark.parametrize("expression, wide", [("days(alta, baja) * 1440", True), ("days(alta, baja) * 24", False), ("(60000 if tipo == 'x' else 0) * 60000", True), ("days(alta, baja) * days(alta, baja)", True), ("days(alta, baja) * unidades", False),
                                              ("days(alta, baja) * 1440.5", False), ("days(alta, baja) / 60000", False), ("2000000000 + 2000000000 if tipo == 'x' else 0", True), ("days(alta, baja) * 1440 * 1440", True), ("3000000000 * days(alta, baja)", False)])
def test_a_big_number_does_not_go_round(expression, wide):
    """Spark works out the days and the numbers that are written in 32 bits. Over 2,147 million it goes round to a negative number, and it does not say so: an end in the year 9999 is enough."""
    sql = sources.to_sql(sources.parse(expression, COLUMNS))
    assert sql.count(" AS BIGINT)") == wide
    both(expression, {"tipo": "x", "unidades": 3, "alta": moment("2019-01-01"), "baja": moment("9999-12-31")})


# ---------------------------------------------------------------- what cannot, and how it is written

@pytest.mark.parametrize("expression, phrase", [
    ("1 if not tipo == 'a' else 0", "has a not, and here it is not used. Write != or not in"), ("not tipo", "has a not"),
    ("1 if 1 < unidades < 5 else 0", "'1 < unidades < 5' compares more than two things. Write it in parts: 1 < unidades and unidades < 5."),
    ("1 if tipo else 0", "'tipo' in '1 if tipo else 0' does not compare anything. Write what it has to be, such as tipo is not None."), ("1 if unidades else 0", "such as unidades > 0."), ("1 if cerrado else 0", "such as cerrado is not None."), ("1 if unidades - 1 else 0", "such as unidades - 1 > 0."),
    ("1 if True else 0", "'True' in '1 if True else 0' does not compare anything"), ("1 if tipo == 'a' and unidades else 0", "such as unidades > 0."), ("1 if nada else 0", "'nada' in '1 if nada else 0' is not a column."),
    ("1 if cerrado == None else 0", "Write cerrado is None, and not 'cerrado == None'."), ("1 if cerrado != None else 0", "Write cerrado is not None, and not"), ("1 if None == cerrado else 0", "Write cerrado is None, and not"),
    ("1 if tipo is 'a' else 0", "After is there can only be None, which is a column with nothing in it. Write tipo == 'a', and not"), ("1 if tipo is not 'a' else 0", "Write tipo != 'a', and not"), ("1 if unidades + 1 is None else 0", "Only a column can be None, and 'unidades + 1' is more than that."),
    ("1 if nada is None else 0", "'nada' in '1 if nada is None else 0' is not a column."),
    ("1 if tipo in ('Ingreso') else 0", "needs a list after in, with something in it, such as ('One', 'Two') or (1, 2). For only one, write tipo == 'Ingreso'."), ("1 if tipo not in 'a' else 0", "For only one, write tipo != 'a'."), ("1 if tipo in () else 0", "needs a list after in, with something in it"),
    ("1 if tipo in {'a'} else 0", "needs a list after in"), ("1 if tipo in clase else 0", "needs a list after in"), ("1 if tipo in ('a', clase) else 0", "can only have texts in quotes, or numbers."), ("1 if tipo in ('a', None) else 0", "that is asked apart, with is None."), ("1 if tipo in ('a', 1) else 0", "compares a text with a number."),
    ("1 if unidades == '5' else 0", "'unidades == '5'' compares a number with a text. A text goes in quotes, and a number goes without them."), ("1 if tipo == 5 else 0", "compares a text with a number."), ("1 if tipo == unidades else 0", "compares a text with a number."),
    ("1 if tipo == abierto else 0", "compares a text with a date. A date can only be compared with another column with dates."), ("1 if abierto > '2026-01-01' else 0", "A date can only be compared with another column with dates."), ("1 if alta > 2026 else 0", "compares a date with a number."),
    ("1 if alta in ('2026-01-01',) else 0", "compares a date with a text."), ("1 if tipo < 'b' else 0", "Two texts can only be compared with == or !=, and not as in 'tipo < 'b''."), ("1 if tipo >= clase else 0", "Two texts can only be compared with == or !="), ("1 if 'a' == 'b' else 0", "does not look at any column."), ("1 if 'a' in ('a', 'b') else 0", "does not look at any column."),
    ("1 if tipo == Ingreso else 0", "'Ingreso' in '1 if tipo == Ingreso else 0' is not a column. If it is a text, it goes in quotes: 'Ingreso'."), ("importe if tipo == 'a' else nada", "'nada' in 'importe if tipo == 'a' else nada' is not a column with numbers."),
    ("tipo == 'a'", "'tipo == 'a'' is a condition, and a total adds up numbers. Write 1 if tipo == 'a' else 0."), ("importe * (tipo == 'a' or tipo == 'b')", "is a condition, and a total adds up numbers."), ("'a' if unidades > 0 else 'b'", "'a' in ''a' if unidades > 0 else 'b'' is a text, and a total adds up numbers."), ("tipo", "'tipo' in 'tipo' is not a column with numbers."),
    ("abierto", "'abierto' in 'abierto' is not a column with numbers."), ("cerrado - abierto", "is not a column with numbers."), ("importe if tipo == 'a' else None", "can only have columns, numbers and + - * /, conditions such as 1 if kind == 'Lost time' else 0, days(opened, closed) and hours(opened, closed)."),
    ("abs(importe)", "'abs' in 'abs(importe)' cannot be used in a total. Only these two can: days(opened, closed) and hours(opened, closed)."), ("importe.days(alta, baja)", "'importe.days' in"), ("days(abierto)", "'days(abierto)' needs two columns with dates, first the one where it begins: days(opened, closed)."),
    ("hours(abierto, cerrado, alta)", "first the one where it begins: hours(opened, closed)."), ("days(start=alta, end=baja)", "needs two columns with dates"), ("days(*alta)", "needs two columns with dates"), ("days(abierto, '2026-01-01')", "needs two columns with dates"), ("days(tipo, cerrado)", "'tipo' in 'days(tipo, cerrado)' is not a column with dates."),
    ("days(abierto, today)", "'today' in 'days(abierto, today)' is not a column with dates."), ("hours(alta, cerrado)", "'alta' has only the day, and hours needs the time too. Write days(alta, cerrado)."), ("hours(abierto, baja)", "'baja' has only the day"),
    ("1 if tipo == '' else 0", "has to have from 1 to 200 letters, in one line and without tabs. A column with nothing in it is asked with is None."), (f"1 if tipo == '{'a' * 201}' else 0", "from 1 to 200 letters"), ("1 if tipo == 'a\\tb' else 0", "without tabs. A column with nothing in it is asked with is None. A \\ is written twice."),
    ("1 if tipo == 'C:\\nuevo' else 0", "A \\ is written twice."), ("1 if tipo == 'a\u2028b' else 0", "in one line"), ("1 if tipo in ('a', 'b\\r') else 0", "in one line"), ("1 if tipo == '\\ud800' else 0", "from 1 to 200 letters"), ("1 if tipo == '${spark.app.name}' else 0", "has ${ in it, and Fabric would put there the value of one of its settings."),
    ("1 if tipo = 'a' else 0", "is not a calculation. One is written like units * price, 1 if kind == 'Lost time' else 0, or days(opened, closed)."), ("1 if tipo == 'a'", "is not a calculation."), ("1 if tipo == 'C:\\x' else 0", "is not a calculation."), ("importe\0", "is not a calculation."), ("(" * 5000, "is not a calculation."),
    ("importe ** 2", "can only have columns, numbers and + - * /"), ("importe // 2", "can only have columns"), ("importe % 2", "can only have columns"), ("1e999 * importe", "'1e999 * importe' has a number that is too big."), ("1j * importe", "can only have columns"), ("(x := importe)", "can only have columns"), ("importe[0]", "can only have columns"),
    ("lambda: importe", "can only have columns"), ("f'{importe}'", "can only have columns"), ("1 if tipo == b'a' else 0", "can only have columns")])
def test_what_cannot_be_written_says_how_it_is(expression, phrase):
    with pytest.raises(sources.SourceError, match=re.escape(phrase)):
        sources.parse(expression, COLUMNS)


@pytest.mark.parametrize("written, phrase", [
    ("days(from, to)", " The column from is called from_ here."), ("1 if class == 'A' else 0", " The column class is called class_ here."), ("hours(in, to)", " The column in is called in_ here."),
    ("1 if class_ = 'from' else 0", ""), ("1 if class_ in ('A', 'B' else 0", ""), ("days(import, to)", "")])
def test_a_column_named_like_a_word_of_python(written, phrase):
    """From, in, class: the guide writes a _ after them when it looks at the source, and whoever writes the total has to know it. Only what is not in quotes, and is a column, is said."""
    columns = {"from_": {"type": "datetime"}, "in_": {"type": "datetime"}, "to": {"type": "datetime"}, "class_": {"type": "text"}}
    assert list(columns) == [sources.safe_name(name) for name in ("From", "In", "To", "Class")]
    with pytest.raises(sources.SourceError) as refused:
        sources.parse(written, columns)
    assert str(refused.value).startswith(f"'{written}' is not a calculation.") and str(refused.value).endswith(f"or days(opened, closed).{phrase}")
    assert sources.to_sql(sources.parse("days(from_, to) if class_ == 'from' else 0", columns)) == "CASE WHEN `class_` = 'from' THEN datediff(`to`, `from_`) ELSE 0 END"


def test_python_does_not_complain_aloud():
    """A text with a \\ that means nothing to Python is a warning in the middle of what the person reads, and one day it will be an error."""
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert sources.to_sql(sources.parse("1 if tipo == 'C:\\datos' else 0", COLUMNS)) == "CASE WHEN `tipo` = 'C:\\\\datos' THEN 1 ELSE 0 END" and sources.conditional("1 if tipo == '\\d' else 0")


# ---------------------------------------------------------------- what each one uses

@pytest.mark.parametrize("expression, used, added", [
    ("importe * (1 - nota)", ["importe", "nota"], ["importe", "nota"]), ("unidades + unidades * importe", ["unidades", "unidades", "importe"], ["unidades", "unidades", "importe"]),
    ("1 if tipo == 'Con baja' else 0", ["tipo"], []), ("importe if tipo in ('a', 'b') else -unidades", ["importe", "tipo", "unidades"], ["importe", "unidades"]), ("days(abierto, cerrado)", ["abierto", "cerrado"], []), ("importe / hours(abierto, cerrado)", ["importe", "abierto", "cerrado"], ["importe"]),
    ("importe if existencias < minimo and cerrado is None else 0", ["importe", "existencias", "minimo", "cerrado"], ["importe"]), ("importe if (unidades if nota > 5 else existencias) > 3 else 0", ["importe", "unidades", "nota", "existencias"], ["importe"])])
def test_the_columns_that_it_uses_and_the_ones_that_it_adds_up(expression, used, added):
    assert sorted(sources.columns_in(expression, COLUMNS)) == sorted(used) and sorted(sources.numbers_in(expression, COLUMNS)) == sorted(added)
    if not sources.conditional(expression):  # the plan keeps the order of its columns: with another one, its notebooks would change
        assert sources.columns_in(expression, COLUMNS) == sources.numbers_in(expression, COLUMNS) == [node.id for node in ast.walk(ast.parse(expression)) if isinstance(node, ast.Name)]


def test_a_column_can_be_called_days():
    """They are words of the language only before a parenthesis."""
    columns = {"days": {"type": "integer"}, "hours": {"type": "decimal"}, "start": {"type": "date"}, "end": {"type": "date"}}
    assert sources.columns_in("days(start, end) - days", columns) == ["days", "start", "end"] and sources.numbers_in("days(start, end) - days", columns) == ["days"]
    assert sources.to_sql(sources.parse("days(start, end) - days if hours > 0 else 0", columns)) == "CASE WHEN `hours` > 0 THEN (datediff(`end`, `start`) - `days`) ELSE 0 END"
    assert sources.renamed("days(start, end) - days * hours", {"days": "days_off", "start": "since", "hours": "h"}) == "days(since, end) - days_off * h"


@pytest.mark.parametrize("expression, whole", [
    ("unidades", True), ("unidades * 2", True), ("unidades * importe", False), ("unidades / 2", False), ("unidades * 0.21", True),  # the last one, as it always was
    ("1 if tipo == 'N/A' else 0", True), ("unidades if tipo == 'a' else 0", True), ("importe if tipo == 'a' else 0", False), ("unidades / 2 if tipo == 'a' else 0", False), ("0.5 if tipo == 'a' else 0", False), ("unidades * 2.0 if tipo == 'a' else 0", False), ("1 if importe / 2 > 1.5 else 0", True),
    ("1 if hours(abierto, cerrado) > 24 else 0", True), ("days(abierto, cerrado)", True), ("days(abierto, cerrado) / 7", False), ("hours(abierto, cerrado)", False), ("importe * days(alta, baja)", False), ("unidades * days(alta, baja)", True)])
def test_a_total_that_never_has_decimals(expression, whole):
    assert sources.whole(expression, COLUMNS) == whole


def test_other_names_for_the_columns_do_not_touch_what_is_in_quotes():
    names = {"nombre": "nombre_producto", "tipo": "tipo_caso", "importe": "importe_total"}
    assert sources.renamed("importe * 2 - (importe)", names) == "importe_total * 2 - (importe_total)"
    assert sources.renamed("""importe if (tipo == 'el tipo de importe') or tipo in ("it's nombre", 'tipo \\' nombre') else (importe)""", names) == """importe_total if (tipo_caso == 'el tipo de importe') or tipo_caso in ("it's nombre", 'tipo \\' nombre') else (importe_total)"""


# ---------------------------------------------------------------- how it is said

def said(language, expression):
    """A total as a person reads it. Categoría is the name of that column in the data, and the other ones are said from the name that they have in the plan."""
    columns = COLUMNS | {"precio": {"type": "decimal"}, "categoria": {"type": "text", "original": "Categoría"}}
    return definitions.in_words({"language": language, "gold": {"main": "casos", "joins": []}, "tables": {"casos": {"columns": columns}}}, expression)


@pytest.mark.parametrize("expression, spanish, english", [
    ("unidades * precio", "Unidades × Precio", "Unidades × Precio"), ("importe * 1000000 / (unidades - 0.5)", "Importe × 1.000.000 ÷ (Unidades − 0,5)", "Importe × 1,000,000 ÷ (Unidades − 0.5)"), ("importe - (precio - nota)", "Importe − (Precio − Nota)", "Importe − (Precio − Nota)"),
    ("1 if tipo == 'Con baja' else 0", "las filas con Tipo = «Con baja»", "the rows with Tipo = “Con baja”"), ("1 if tipo != 'Con baja' else 0", "las filas con Tipo ≠ «Con baja»", "the rows with Tipo ≠ “Con baja”"),
    ("importe if tipo in ('Ingreso', 'Abono') else 0", "Importe, solo de las filas con Tipo = «Ingreso» o «Abono»", "Importe, only from the rows with Tipo = “Ingreso” or “Abono”"),
    ("importe * precio if categoria == 'Café' else 0", "Importe × Precio, solo de las filas con Categoría = «Café»", "Importe × Precio, only from the rows with Categoría = “Café”"),
    ("1 if tipo not in ('A', 'B', 'C') else 0", "las filas con Tipo ≠ «A», «B» ni «C»", "the rows with Tipo ≠ “A”, “B” nor “C”"), ("1 if tipo in ('Ropa', 'Otros') else 0", "las filas con Tipo = «Ropa» u «Otros»", "the rows with Tipo = “Ropa” or “Otros”"),
    ("1 if unidades in (7, 8) else 0", "las filas con Unidades = 7 u 8", "the rows with Unidades = 7 or 8"), ("1 if unidades in (7, -8) else 0", "las filas con Unidades = 7 o −8", "the rows with Unidades = 7 or −8"),
    ("1 if cerrado is None else 0", "las filas sin Cerrado", "the rows without Cerrado"), ("1 if cerrado is not None else 0", "las filas con Cerrado", "the rows with Cerrado"),
    ("1 if existencias < minimo else 0", "las filas con Existencias < Minimo", "the rows with Existencias < Minimo"), ("1 if unidades >= 2026 else 0", "las filas con Unidades ≥ 2026", "the rows with Unidades ≥ 2026"),  # a year, or a code: without thousands
    ("days(abierto, cerrado)", "los días de Abierto a Cerrado", "the days from Abierto to Cerrado"), ("hours(abierto, cerrado)", "las horas de Abierto a Cerrado", "the hours from Abierto to Cerrado"),
    ("1 if days(abierto, cerrado) > 30 else 0", "las filas con (los días de Abierto a Cerrado) > 30", "the rows with (the days from Abierto to Cerrado) > 30"), ("days(abierto, cerrado) * 8", "(los días de Abierto a Cerrado) × 8", "(the days from Abierto to Cerrado) × 8"),
    ("importe if tipo == 'a' and nota > 4.5 else 0", "Importe, solo de las filas con Tipo = «a» y con Nota > 4,5", "Importe, only from the rows with Tipo = “a” and with Nota > 4.5"),
    ("1 if (tipo == 'a' or cerrado is None) and nota > 5 else 0", "las filas (con Tipo = «a» o sin Cerrado) y con Nota > 5", "the rows (with Tipo = “a” or without Cerrado) and with Nota > 5"),
    ("2 if tipo == 'a' else 3", "si Tipo = «a», 2; si no, 3", "if Tipo = “a”, 2; if not, 3"), ("0 if cerrado is None else days(abierto, cerrado)", "si no hay Cerrado, 0; si no, los días de Abierto a Cerrado", "if there is no Cerrado, 0; if not, the days from Abierto to Cerrado"),
    ("importe if nota is not None else -importe", "si hay Nota, Importe; si no, −Importe", "if there is Nota, Importe; if not, −Importe"), ("10 if nota > 5 else 5 if nota > 2 else 0", "si Nota > 5, 10; si no, si Nota > 2, 5; si no, 0", "if Nota > 5, 10; if not, if Nota > 2, 5; if not, 0"),
    ("(importe if tipo == 'a' else 0) - (1 if tipo == 'b' else 0)", "(Importe, solo de las filas con Tipo = «a») − (las filas con Tipo = «b»)", "(Importe, only from the rows with Tipo = “a”) − (the rows with Tipo = “b”)"),
    ("(1 if tipo == 'a' else 0) * 8", "(si Tipo = «a», 1; si no, 0) × 8", "(if Tipo = “a”, 1; if not, 0) × 8")])
def test_a_total_in_words(expression, spanish, english):
    assert [said(language, expression) for language in ("es", "en")] == [spanish, english]


@pytest.mark.parametrize("expression", EVERYTHING)
def test_there_are_words_for_everything_and_no_code_in_them(expression):
    for language, name in (("es", "Unidades"), ("en", "Unidades")):
        words = said(language, expression)
        assert not re.search(r"==|!=|<=|>=|\*|\belse\b|\bNone\b|\bdays\(|[_'\[\]{}]", words) and words.count("(") == words.count(")"), words
        assert ("unidades" in expression) == (name in words), words


def test_a_text_is_said_as_it_is():
    for text in ODD_TEXTS:
        assert said("es", f"1 if tipo == {text!r} else 0") == f"las filas con Tipo = «{text}»" and said("en", f"importe if tipo == {text!r} else 0") == f"Importe, only from the rows with Tipo = “{text}”"


def test_only_a_total_with_decimals_shows_them():
    plan = {"gold": {"main": "casos", "joins": []}, "tables": {"casos": {"columns": COLUMNS}}}
    shown = {one: definitions.number_format(plan, {"sum": one}) for one in ("1 if tipo == 'N/A' else 0", "days(abierto, cerrado)", "unidades if importe > 0.5 else 0", "hours(abierto, cerrado)", "importe if tipo == 'N/A' else 0", "days(abierto, cerrado) / 7", "unidades * 2", "unidades / 2")}
    assert list(shown.values()) == ["#,0"] * 3 + ["#,0.00"] * 3 + ["#,0", "#,0.00"]


# ---------------------------------------------------------------- the notebooks that work them out

ODD = [{"name": f"Total {number}", "sum": f"unidades if categoria == {text!r} else 0"} for number, text in enumerate(ODD_TEXTS)] + [  # in the coffee shop, the category comes from the other table
    {"name": "Sin fecha", "sum": "1 if fecha is None else 0"}, {"name": "Doble", "sum": "unidades * 2 if precio > 1.5 else unidades"}, {"name": "Unidades", "sum": "unidades"}, {"name": "Filas", "count": True}]


def sql_of(plan):
    """The SQL of each total of a plan, by its column in gold."""
    return {definitions.measure_column(plan, one): sources.to_sql(sources.parse(one["sum"], sources.all_columns(plan))) if "sum" in one else "1" for one in plan["gold"]["measures"]}


def given_to_spark(notebook, place):
    """The SQL of each total that a notebook has in one place, {name: SQL}, as Python reads its texts: the ones of F.expr("...").alias("...") inside the line, or the cell, that begins like that."""
    cells = ast.parse("\n".join(line for line in compiles(notebook).splitlines() if not line.startswith("# "))).body
    [there] = [cell for cell in cells if ast.unparse(cell).startswith(place)]
    named = [node for node in ast.walk(there) if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "alias"]
    return {node.args[0].value: one.args[0].value for node in named for one in ast.walk(node.func.value) if isinstance(one, ast.Call) and getattr(one.func, "attr", "") == "expr"}


@pytest.mark.parametrize("to", list(DESTINATIONS))
def test_what_gets_to_spark_is_what_the_plan_says(tmp_path, monkeypatch, to):
    """Whatever there is inside the texts: a quote, two, or a \\. In the usual notebook, in the one of new-data, and in the one of the star."""
    plan = example(tmp_path, monkeypatch, to=to)
    plan["gold"]["measures"] = ODD
    asked, groups = sql_of(plan), {name for name, _ in definitions.gold_parts(plan)[1]}
    usual, new = definitions.gold_notebook(plan, DESTINATIONS[to]), changes.gold_notebook(plan, DESTINATIONS[to])
    table = given_to_spark(usual, "table = data.groupBy(")
    assert {name: sql for name, sql in table.items() if name not in groups} == asked and set(table) == {*asked, *groups}
    for notebook in (usual, new, star.notebook(plan, {"destination": DESTINATIONS[to]})):
        assert given_to_spark(notebook, "checks['totals_in_silver'] = ") == asked
    assert given_to_spark(star.notebook(plan, {"destination": DESTINATIONS[to]}), "facts = facts.select(").items() >= asked.items()
    [written] = [node.value for node in ast.parse(compiles(new)).body if ast.unparse(node).startswith("SUMS = ")]
    assert dict(ast.literal_eval(written)) == asked
    assert definitions.worked_out(plan, usual) == definitions.worked_out(plan, new) == dict.fromkeys(asked, (True, True))


@pytest.mark.parametrize("made, only_the_check", [(definitions.gold_notebook, (True, False)), (changes.gold_notebook, (False, True))])
def test_a_condition_that_somebody_changed_by_hand_is_seen(tmp_path, monkeypatch, made, only_the_check):
    """(the total of silver, the one of gold): if each one is worked out as the plan says. The usual notebook has the same line twice, and which one of them changed is not known."""
    plan = example(tmp_path, monkeypatch)
    plan["gold"]["measures"] = [{"name": "Cafés", "sum": "unidades if categoria == 'Café \"solo\"' else 0"}]
    notebook, ours, theirs = made(plan, DESTINATIONS["lakehouse"]), r"""= 'Café \"solo\"' THEN""", r"""= 'Café' THEN"""
    assert notebook.count(ours) == 2
    changed = notebook, notebook.replace(ours, theirs, 1), theirs.join(notebook.rsplit(ours, 1)), notebook.replace(ours, theirs)
    assert [definitions.worked_out(plan, text) for text in changed] == [{"total_cafes": found} for found in ((True, True), (True, False), only_the_check, (False, False))]


@pytest.mark.parametrize("mode", ["overwrite", "merge"])
def test_the_notebooks_of_silver_compare_only_what_the_main_table_has(tmp_path, monkeypatch, mode):
    """To compare the three ways of loading, silver adds up the totals of its own rows. A condition can look at a column of another table, and that is not there."""
    plan = example(tmp_path, monkeypatch)
    plan["incremental"]["gold"] = mode
    plan["gold"]["measures"] = ODD
    sums = changes.main_sums(plan)
    assert list(sums) == ["Sin fecha", "Doble", "Unidades"] and sums["Sin fecha"] == "CASE WHEN `fecha` IS NULL THEN 1 ELSE 0 END"
    [found] = [ast.literal_eval(word.value) for node in ast.walk(ast.parse(compiles(changes.silver_notebook(plan)))) if isinstance(node, ast.Call) for word in node.keywords if word.arg == "compare"]
    assert found == sums


# ---------------------------------------------------------------- a whole project

INCIDENTS = """Id;Tipo;Centro;Abierto;Cerrado;Coste;Previsto;Límite
1;Con baja;Norte;2026-03-01 08:00:00;2026-03-03 20:00:00;120,50;100;2026-03-03
2;Sin baja;Norte;2026-03-01 09:30:00;2026-03-01 21:30:00;30;50;2026-03-05
3;Con baja;Sur;2026-03-02 23:30:00;;500;400;2026-03-10
4;;Sur;2026-03-03 10:00:00;2026-03-04 09:00:00;10;20;2026-03-03
5;D'aviso;Norte;2026-03-04 00:00:00;2026-03-04 00:45:00;;5;2026-03-04
6;Con baja;;2026-03-05 23:50:00;2026-03-06 00:10:00;80;80;
7;Sin baja;Sur;2026-03-06 12:00:00;;;;
"""
ASKED = {  # each total of that project: how it is written, how the plan says it, and what it gives, worked out by hand
    "Casos": ("count", "número de filas", 7),
    "Con baja": ("1 if tipo == 'Con baja' else 0", "las filas con Tipo = «Con baja»", 3),
    "Otros tipos": ("1 if tipo != 'Con baja' else 0", "las filas con Tipo ≠ «Con baja»", 3),  # and not 4: of one of them, nobody knows its type
    "Coste grave": ("coste if tipo in ('Con baja', \"D'aviso\") else 0", "Coste, solo de las filas con Tipo = «Con baja» o «D'aviso»", 700.5),
    "Sin cerrar": ("1 if cerrado is None else 0", "las filas sin Cerrado", 2),
    "Días": ("days(abierto, cerrado)", "los días de Abierto a Cerrado", 4),  # from 23:50 to 00:10 there is one
    "Horas": ("hours(abierto, cerrado)", "las horas de Abierto a Cerrado", 60 + 12 + 23 + 0.75 + 1 / 3),
    "Fuera de plazo": ("1 if cerrado > limite else 0", "las filas con Cerrado > Límite", 1),  # the first one was closed on its last day, at 20:00
    "Se pasan": ("1 if coste > previsto else 0", "las filas con Coste > Previsto", 2),
    "Coste": ("coste", "coste", 740.5),
}


class Incidents:
    """That project, with its plan written and nothing in Fabric yet. Its Fabric works out what the gold notebook that was uploaded has inside, and its model adds up the columns that its file says. sql: the Spark of that Fabric."""

    def __init__(self, tmp_path, monkeypatch):
        self.file, self.folder, self.sql, self.monkeypatch = tmp_path / "incidencias.csv", tmp_path / "p", with_sql, monkeypatch
        self.file.write_text(INCIDENTS, encoding="utf-8")
        self.plan = draft(tmp_path, monkeypatch, [str(self.file)], "--lang", "es", "--by", "abierto", "centro", "--total", *[f"{name}={written}" for name, (written, _, _) in ASKED.items()])
        monkeypatch.setattr(build.shutil, "which", lambda name: name)
        self.there = FakeFabric(monkeypatch)
        self.there.leaves = {"bronze": lambda: {"incidencias": {"rows": len(self.rows())}}, "gold": self.gold, "silver": lambda: {"incidencias": {
            "rows_read": len(self.rows()), "rows_saved": len(self.rows()), "repeated_removed": 0, "empty_removed": 0, "of_them_same_key_but_different": 0, "values_not_readable": {}}}}
        self.there.model = self.answer

    def rows(self):
        found = sources.clean(str(self.file), self.plan["tables"]["incidencias"])
        self.there.rows["bronze/incidencias"] = len(found)
        return found

    def gold(self):
        if "p_3_gold.Notebook" not in self.there.items:  # it is asked in each run, also in the ones of bronze and silver
            return {}
        notebook, columns = self.there.items["p_3_gold.Notebook"]["text"], self.plan["tables"]["incidencias"]["columns"]
        table, check, groups, add = given_to_spark(notebook, "table = data.groupBy("), given_to_spark(notebook, "checks['totals_in_silver'] = "), {}, lambda found: sum(found) if (found := [one for one in found if one is not None]) else None
        assert set(table) - set(check) == {"abierto", "centro", "mes"}
        for row in self.rows():
            groups.setdefault(tuple(self.sql(table[name], row, columns) for name in ("abierto", "centro", "mes")), []).append(row)
        self.added = {name: add([add([self.sql(table[name], row, columns) for row in some]) for some in groups.values()]) for name in check}
        return {"rows_read": len(self.rows()), "rows_saved": len(groups), "without_match": {}, "rows_added_by_the_joins": 0, "totals_in_gold": self.added, "totals_in_silver": {name: add([self.sql(sql, row, columns) for row in self.rows()]) for name, sql in check.items()}}

    def model(self):
        """The totals of the model that was uploaded: {name: (its column in gold, how it is shown)}."""
        text = next(content for path, content in self.there.items["p_model.SemanticModel"]["sent"].items() if path.startswith("definition/tables/")).decode("utf-8")
        return {name: (column, shown) for name, column, shown in re.findall(r"^\tmeasure '?(.+?)'? = SUM\(.+?\[(.+)\]\)\n\t\tformatString: (.+)$", text, re.MULTILINE)}

    def answer(self, query):
        return {f"[{key}]": self.added[self.model()[name][0]] for key, name in re.findall(r'"(\w+)", \[([^\]]+)\]', query)} | {"[days]": 5}

    def step(self, name):
        step(self.folder, name, monkeypatch=self.monkeypatch)


def compared(name, *totals, last="yes"):
    """What a step says of a total, in silver, in gold and in the files."""
    places = "silver", "gold", "the files, worked out here without Fabric"
    return f"{name}: " + ", ".join(f"{build.shown(total)} in {place}" for total, place in zip(totals, places)) + f". Match: {last}"


def test_a_project_with_conditions_from_the_plan_to_the_model(tmp_path, monkeypatch, capsys):
    """Its totals are written once, in the plan. Spark works them out in gold, this computer from the file, and both have to give what they give by hand."""
    project = Incidents(tmp_path, monkeypatch)
    said = capsys.readouterr().out
    assert "The plan is ready. Nothing has been created yet." in said and "FIX" not in said
    assert [f"- **{name}** = {words}" for name, (_, words, _) in ASKED.items()] == [line for line in said.splitlines() if line.startswith("- **") and " = " in line]
    for name in build.STEPS:
        project.step(name)
        said = capsys.readouterr().out
        assert "NO, something is wrong" not in said and said.count("Match: yes") == {"bronze": 1, "gold": len(ASKED), "model": len(ASKED)}.get(name, 0), said
        if name == "gold":
            assert [compared(total, number, number, number) for total, (_, _, number) in ASKED.items()] == [line for line in said.splitlines() if "Match: " in line]
    assert state_of(project.folder)["totals"] == pytest.approx({name: number for name, (_, _, number) in ASKED.items()})
    assert {name: shown for name, (_, shown) in project.model().items()} == {name: "#,0.00" if name in ("Coste grave", "Horas", "Coste") else "#,0" for name in ASKED}


def test_a_spark_that_gives_something_else_is_seen(tmp_path, monkeypatch, capsys):
    """If the test above compared nothing, this one would not end well: a Spark that took the dates in the other order, and one that counted what is empty as something different."""
    project = Incidents(tmp_path, monkeypatch)
    project.sql = lambda sql, row, columns: with_sql(sql.replace("datediff(`cerrado`, `abierto`)", "datediff(`abierto`, `cerrado`)").replace("`tipo` != 'Con baja'", "`tipo` IS NOT 'Con baja'"), row, columns)
    for name in ("bronze", "silver", "gold"):
        project.step(name)
    said = [line for line in capsys.readouterr().out.splitlines() if "NO, something is wrong" in line]
    assert said == [compared(name, wrong, wrong, right, last="NO, something is wrong") for name, wrong, right in (("Otros tipos", 4, 3), ("Días", -4, 4))]


def test_a_total_with_nothing_to_add_up(tmp_path, monkeypatch, capsys):
    """When nobody has closed anything yet, the days are empty in each row. Spark says empty, and here it is a zero: it is the same, and not something wrong."""
    project = Incidents(tmp_path, monkeypatch)
    project.file.write_text("\n".join(line for number, line in enumerate(INCIDENTS.splitlines()) if number in (0, 3, 7)), encoding="utf-8")
    for name in ("bronze", "silver", "gold", "model"):
        project.step(name)
    said = capsys.readouterr().out
    assert compared("Días", None, None, 0) in said and compared("Horas", None, None, 0) in said and compared("Sin cerrar", 2, 2, 2) in said and "NO, something is wrong" not in said
    assert "Días: empty in the model, empty in gold. Match: yes" in said


# ---------------------------------------------------------------- the others who read them

def test_a_gap_in_a_condition_is_not_a_reason_to_lose_a_row(tmp_path, monkeypatch):
    """A row without the number to add up is of no use. One without its type, or that is not closed yet, counts in the other totals."""
    lines = [f"{one};{'' if one == 3 else 'Con baja'};2026-03-01 08:00:00;{'' if one == 5 else '2026-03-02 08:00:00'};{'' if one == 7 else one};{'' if one == 9 else one}" for one in range(1, 41)]
    (tmp_path / "casos.csv").write_text("\n".join(["Id;Tipo;Abierto;Cerrado;Coste;Previsto", *lines]), encoding="utf-8")
    totals = "Coste grave=coste if tipo == 'Con baja' and previsto > 0 else 0", "Días=days(abierto, cerrado)", "Sin cerrar=1 if cerrado is None else 0"
    plan = draft(tmp_path, monkeypatch, [str(tmp_path / "casos.csv")], "--total", *totals)
    assert plan["tables"]["casos"]["required"] == ["coste"] and [one["sum"] for one in plan["gold"]["measures"]] == [total.partition("=")[2] for total in totals]


def test_a_column_that_changes_its_name_changes_it_in_the_total_and_not_in_its_texts(tmp_path, monkeypatch):
    plan = clinic(tmp_path, monkeypatch, totals=("Raros=importe if nombre in ('nombre', \"l'importe\") or nombre is None else 0", "Visitas=count"))
    [name] = [name for name in plan["tables"]["visitas_del_dia"]["columns"] if name.startswith("nombre")]
    assert name != "nombre" and plan["gold"]["measures"][0]["sum"] == f"importe if {name} in ('nombre', \"l'importe\") or {name} is None else 0" and not build.validate(plan)


def test_a_total_that_is_wrong_is_said_with_how_it_is_written(tmp_path, monkeypatch, capsys):
    plan = example(tmp_path, monkeypatch)
    plan["gold"]["measures"] = [{"name": "Bien", "sum": "1 if categoria == 'Comida' else 0"}, {"name": "Mal", "sum": "1 if categoria == Comida else 0"}, {"name": "Peor", "sum": "1 if categoria = 'Comida' else 0"}]
    capsys.readouterr()
    assert not build.print_plan(plan)
    said = capsys.readouterr().out.splitlines()
    assert "- **Bien** = las filas con Categoría = «Comida»" in said and "- **Mal** = 1 if categoria == Comida else 0" in said and "- **Peor** = 1 if categoria = 'Comida' else 0" in said
    assert [line for line in said if line.startswith("FIX")] == ["FIX: 'Comida' in '1 if categoria == Comida else 0' is not a column. If it is a text, it goes in quotes: 'Comida'.",
                                                                "FIX: '1 if categoria = 'Comida' else 0' is not a calculation. One is written like units * price, 1 if kind == 'Lost time' else 0, or days(opened, closed)."]


def test_the_column_that_finds_a_row_does_not_get_to_gold(tmp_path, monkeypatch):
    """The two columns of a join have the same in each row, and gold only keeps one. With the other one, its notebook would not find it."""
    plan = example(tmp_path, monkeypatch)
    products = plan["tables"]["productos"]
    products["columns"], products["key"], plan["gold"]["joins"][0]["lookup_column"] = {"codigo": products["columns"].pop("id_producto"), **products["columns"]}, ["codigo"], "codigo"
    plan["gold"]["measures"] = [{"name": "Del tres", "sum": "unidades if codigo == 3 else 0"}]
    assert build.validate(plan) == ["'Del tres' uses 'codigo', which only finds each row of 'productos' and does not get to gold. Write 'id_producto', which has the same."]
    plan["gold"]["measures"][0]["sum"] = "unidades if id_producto == 3 else 0"
    assert not build.validate(plan)


def test_the_star_adds_up_the_same(tmp_path, monkeypatch):
    """Its small Spark knows only the SQL of the coffee shop: here it has the one of this file. What each total gives is worked out by hand, with the visits of the clinic. The conditions look at
    columns of the other two tables that nobody asked to see by, so they are there only if gold reads them for the totals."""
    asked = {"De huesos": ("1 if especialidad == 'Huesos' else 0", 2), "Planta baja": ("importe if planta == 'Baja' else 0", 18), "Sin especialidad": ("1 if especialidad is None else 0", 2), "No leves": ("1 if tipo_d_urgencia != 'Leve' else 0", 1), "Visitas": ("count", 5)}
    plan = clinic(tmp_path, monkeypatch, "fecha", "nombre_medico", totals=[f"{name}={written}" for name, (written, _) in asked.items()])
    columns = sources.all_columns(plan)

    def expr(self, sql):
        def work(row):
            found = with_sql(sql, row, {name: columns.get(name, {"type": None}) for name in row})
            return datetime.date.fromisoformat(found) if isinstance(found, str) and re.fullmatch(r"\d{4}-\d\d-\d\d", found) else found
        return tiny_spark.Column(work, sql)
    monkeypatch.setattr(tiny_spark.Functions, "expr", expr)
    rows = cleaned(plan)
    found, right = made(plan, rows).checks, {definitions.measure_column(plan, {"name": name}): number for name, (_, number) in asked.items()}
    assert found["totals"] == found["totals_in_silver"] == right and sources.totals(plan, rows) == {name: number for name, (_, number) in asked.items()}


def test_the_descriptions_say_them_in_words(tmp_path, monkeypatch):
    totals = [{"name": "A", "sum": "1 if categoria == 'Café' else 0"}, {"name": "B", "sum": "unidades if categoria in ('Café', 'Otros') else 0"}, {"name": "C", "sum": "2 if fecha is None else 3"}, {"name": "D", "sum": "unidades * precio"}, {"name": "E", "count": True}]
    said = {}
    for lang, table in (("es", "ventas"), ("en", "sales")):
        plan = example(tmp_path, monkeypatch, lang)
        names = {"categoria": "category", "unidades": "units", "precio": "price", "fecha": "date"} if lang == "en" else {}
        plan["gold"]["measures"] = [one | ({"sum": sources.renamed(one["sum"], names)} if "sum" in one else {}) for one in totals]
        assert not build.validate(plan)
        said[lang] = list(govern.first_words(types.SimpleNamespace(plan=plan, state={"items": {}}))["measures"].values())
    assert said["es"] == ["Las filas con Categoría = «Café», de ventas.", "La suma de Unidades, solo de las filas con Categoría = «Café» u «Otros», de ventas.", "La suma de (si no hay Fecha, 2; si no, 3), de ventas.",
                          "La suma de unidades * precio, de ventas.", "Cuántas filas hay en ventas."]
    assert said["en"] == ["The rows with Category = “Café”, from sales.", "Units, only from the rows with Category = “Café” or “Otros”, added up, from sales.", "(if there is no Date, 2; if not, 3), added up, from sales.",
                          "units * price, added up, from sales.", "How many rows there are in sales."]


@pytest.mark.parametrize("wrong", ["1 if categoria = 'Café' else 0", "days(fecha, nada)", "1 if categoria > 3 else 0", "unidades * nada"])
def test_the_descriptions_wait_for_a_total_that_is_wrong(wrong, tmp_path, monkeypatch):
    """The descriptions are written before anybody checks the plan. The total goes as it is there, and the plan says what is wrong in it."""
    plan = example(tmp_path, monkeypatch)
    plan["gold"]["measures"] = [{"name": "Mal", "sum": wrong}]
    assert govern.first_words(types.SimpleNamespace(plan=plan, state={"items": {}}))["measures"] == {"Mal": f"La suma de {wrong}, de ventas."}
    assert build.validate(plan)


def test_the_paper_shows_decimals_only_if_there_are(tmp_path, monkeypatch):
    plan = example(tmp_path, monkeypatch)
    plan["gold"]["measures"] = [{"name": "Sin categoría", "sum": "1 if categoria == 'N/A' else 0"}, {"name": "Precio de la comida", "sum": "precio if categoria == 'Comida' else 0"}]
    shown = test_paper.values(test_paper.file_of(plan), ".//TextRun/Style/Format")
    assert shown.count("#,0") == shown.count("#,0.00") == 3


@pytest.fixture
def conditions_in_the_coffee(monkeypatch):
    """The Fabric of the coffee knows only + - * /: here it works out the SQL of its notebooks with the one of this file. And the totals that the coffee shop has then."""
    monkeypatch.setattr(coffee, "worked_out", lambda rows, sums, columns: [{name: with_sql(sql, row, columns) or 0 for name, sql in sums.items()} for row in rows])
    return [{"name": "De comida", "sum": "unidades if categoria == 'Comida' else 0"}, {"name": "Grandes", "sum": "1 if unidades * precio > 100 else 0"}, {"name": "Días", "sum": "days(fecha, fecha)"}, {"name": "Líneas de venta", "count": True}]


def test_new_data_and_production_have_the_same_totals(tmp_path, monkeypatch, capsys, conditions_in_the_coffee):
    """The usual steps, the load of only what is new with the file of the second day, and the trip to Production. Each number is compared with the files, and a condition that changes is said before it travels."""
    shop = Shop(tmp_path, monkeypatch, capsys, change=lambda plan: plan["gold"].update(measures=conditions_in_the_coffee))
    said = capsys.readouterr().out
    assert "NO, something is wrong" not in said and said.count("De comida: ") >= 4 and said.count("Match: yes") > 12, said
    [food, big, days, lines], project = shop.tests.totals(), incremental.project_of(shop.folder)
    assert 0 < food < 8932 and 0 < big < lines == 370 and days == 0 and list(incremental.expected(project).values()) == [food, big, days, lines]
    shop.to_production()
    assert shop.production.totals() == [food, big, days, lines]
    shop.write(lambda plan: plan["gold"]["measures"][0].update(sum="unidades if categoria != 'Comida' else 0"))
    shop.steps("gold", "model", "report")
    plan, said = shop.trip()
    assert "- Estos totales se calculan de otra manera: De comida." in plan and "Match: NO" not in said and shop.production.totals() == shop.tests.totals() == [8932 - food, big, days, lines]


def test_a_condition_on_a_column_with_history_cannot_be_worked_out_here(tmp_path, monkeypatch):
    """Each sale goes with what its product was on its day, and the files alone do not say it."""
    plan = example(tmp_path, monkeypatch)
    state = {"batches": {name: [{"local": spec["from"], "loaded": True}] for name, spec in plan["tables"].items()}}
    plan["gold"]["measures"] = [{"name": "De comida", "sum": "unidades if categoria == 'Comida' else 0"}]
    project = types.SimpleNamespace(plan=plan, state=state)
    assert incremental.expected(project)["De comida"] > 0
    plan["incremental"]["tables"]["productos"]["silver"] = "history"
    assert incremental.expected(project) is None
    plan["gold"]["measures"] = [{"name": "Grandes", "sum": "1 if unidades > 10 else 0"}]
    assert incremental.expected(project)["Grandes"] > 0


# ---------------------------------------------------------------- the live data, which cannot have them yet

BOTH = [{"name": "De comida", "sum": "unidades if categoria == 'Comida' else 0"}, {"name": "Grandes", "sum": "1 if unidades > 10 else 0"}]


def live_order(folder, *words, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["live.py", words[0], str(folder), *words[1:]])
    live.main()


def test_the_live_data_leaves_them_out_and_says_so(tmp_path, monkeypatch, capsys):
    project = test_live.example(tmp_path, monkeypatch)
    usual = project.plan["gold"]["measures"]
    project.plan["gold"]["measures"] = [*BOTH, *usual]
    definitions.write(project.folder / "plan.json", project.plan)
    capsys.readouterr()
    live_order(project.folder, "draft", "--from", live.example_of(project), monkeypatch=monkeypatch)
    said, plan = capsys.readouterr().out, build.Project(project.folder).plan
    assert "NOTE: the live data cannot have these totals yet, because they have a condition, or the time between two dates: De comida, Grandes. They stay in the project, as they are. Say it to the person" in said and "FIX" not in said
    assert plan["live"]["measures"] == usual and plan["gold"]["measures"] == [*BOTH, *usual] and "CASE" not in streams.notebook(plan)
    live_order(project.folder, "draft", "--from", live.example_of(project), "--total", "Unidades=unidades", monkeypatch=monkeypatch)
    assert "NOTE: the live data cannot" not in capsys.readouterr().out  # they have said which ones they want


def test_a_project_with_only_conditions_proposes_the_numbers_of_the_events(tmp_path, monkeypatch):
    project = test_live.example(tmp_path, monkeypatch)
    project.plan["gold"]["measures"] = BOTH
    origin = live.example_of(project)
    assert [one.get("sum", "count") for one in live.propose(project.plan, origin, sources.look(origin))["measures"]] == ["unidades", "precio", "count"]


@pytest.mark.parametrize("via", ["files", "eventstream", "eventhouse"])
@pytest.mark.parametrize("written", ["1 if unidades > 10 else 0", "days(momento, momento)", "unidades > 10", "unidades * (1 if unidades > 10 else 0)"])
def test_one_written_by_hand_in_the_live_data_is_refused(tmp_path, monkeypatch, via, written):
    """Before anything goes to Fabric. So neither the notebook of the live data nor the KQL database ever has to work one out."""
    plan = test_live.example(tmp_path, monkeypatch, via=via, measures=[{"name": "Grandes", "sum": written}, {"name": "Unidades", "sum": "unidades"}]).plan
    assert live.validate(plan) == ["'Grandes' has more than columns, numbers and + - * /, and the live data cannot add that up yet: no conditions, and no days or hours between two dates. Take it out of live.measures."]
    plan["live"]["measures"] = plan["live"]["measures"][1:]
    assert not live.validate(plan) and list(house.sums(plan)) == ["Unidades"]
