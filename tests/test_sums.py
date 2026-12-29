"""Totals with a condition, and with the time between two dates: what a plan can say, who reads it, and that Spark and this computer give the same number, also when something is empty.

There is no Spark here: SQLite works out the SQL that Spark would get. What SQLite writes in another way is adapted in for_sqlite and in BASE, and only there:
- a text of Spark has \\\\ and \\' inside, and one of SQLite has two quotes in a row;
- the D of 0.21D says that a number is a double, and in SQLite 0.21 already is one;
- SQLite divides 7 / 2 without decimals, and Spark with them;
- datediff, unix_timestamp and to_date are functions of Spark. Here they work on texts such as 2026-03-01 23:30:00.000000, always in UTC, which is the time of a notebook in Fabric.
So it says if the calculation is right, and not if the real Spark accepts each word."""
import ast
import datetime
import itertools
import re
import sqlite3
import warnings

import pytest

import changes
import definitions
import sources
import star
from test_incremental import DESTINATIONS, compiles, example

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


BASE = sqlite3.connect(":memory:")
BASE.create_function("datediff", 2, known(lambda end, start: (end.date() - start.date()).days))
BASE.create_function("unix_timestamp", 1, known(lambda value: (value.replace(microsecond=0) - datetime.datetime(1970, 1, 1)) // datetime.timedelta(seconds=1)))
BASE.create_function("to_date", 1, known(lambda value: f"{value:%Y-%m-%d}"))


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
    if value is None or kind not in ("date", "datetime"):
        return value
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
