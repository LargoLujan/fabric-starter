"""A Spark of a few lines, to run here the notebook of the star with its own code. A table is a list of rows, and SQLite works out what is written in SQL.
It knows only what that notebook uses: anything else is an error. It says if the logic is right, and not if the real Spark accepts each word."""
import datetime
import hashlib
import json
import operator
import re
import sqlite3
import sys
import types

KINDS = {"integer": "bigint", "decimal": "double", "text": "string", "date": "date", "datetime": "timestamp"}  # the types of a plan, as Spark calls them
CASTS = {"bigint": int, "double": float, "string": str, "date": lambda value: value and day_of(value)}


def day_of(value):
    return datetime.date.fromisoformat(value[:10]) if isinstance(value, str) else value.date() if isinstance(value, datetime.datetime) else value


def kind_of(value):
    return "boolean" if isinstance(value, bool) else "bigint" if isinstance(value, int) else "double" if isinstance(value, float) else "date" if isinstance(value, datetime.date) else "string"


class Column:
    """What a column is in each row (work). Or, if whole, in all of them together."""

    def __init__(self, work, name="", kind=None, whole=False):
        self.work, self.name, self.kind, self.whole = work, name, kind, whole

    def alias(self, name):
        return Column(self.work, name, self.kind, self.whole)

    def cast(self, kind):
        return Column(lambda row: None if (value := self.work(row)) is None else CASTS[kind](value), self.name, kind, self.whole)

    def compared(self, other, how):
        other = other if isinstance(other, Column) else Column(lambda row: other)
        return Column(lambda row: None if (one := self.work(row)) is None or (two := other.work(row)) is None else how(one, two), self.name)

    def __eq__(self, other):
        return self.compared(other, operator.eq)

    def __ge__(self, other):
        return self.compared(other, operator.ge)

    def __lt__(self, other):
        return self.compared(other, operator.lt)

    __hash__ = object.__hash__

    def __and__(self, other):
        return Column(lambda row: False if False in (found := (self.work(row), other.work(row))) else None if None in found else True, self.name)

    def __or__(self, other):
        return Column(lambda row: True if True in (found := (self.work(row), other.work(row))) else None if None in found else False, self.name)

    def over(self, name):
        """This, in the rows of the table that have the same in that column. The table says which rows it has just before each work."""
        return Column(lambda row: self.work([one for one in self.functions.rows if one[name] == row[name]]), self.name)

    def isNull(self):
        return Column(lambda row: self.work(row) is None, self.name)

    def isNotNull(self):
        return Column(lambda row: self.work(row) is not None, self.name)

    def between(self, first, last):
        return Column(lambda row: (value := self.work(row)) is not None and first <= value <= last, self.name)

    def otherwise(self, other):
        return Column(lambda row: self.work(row) if self.condition(row) else other.work(row), self.name)

    def __sub__(self, number):
        return Column(lambda row: self.work(row) - number, self.name)

    def __getitem__(self, place):
        return Column(lambda row: self.work(row)[place.work(row)], self.name)


class Functions:
    """pyspark.sql.functions, only the ones of that notebook."""

    def __init__(self):
        self.base = sqlite3.connect(":memory:")
        self.base.create_function("to_date", 1, lambda text: text and text[:10])
        self.base.create_function("date_format", 2, lambda text, shape: text and {"yyyy-MM": text[:7]}[shape])

    def col(self, name):
        return Column(lambda row: row[name], name)

    def lit(self, value):
        return Column(lambda row: value)

    def expr(self, text):
        def work(row):
            names = ", ".join(f'? AS "{name}"' for name in row)
            values = [value.isoformat() if isinstance(value, datetime.date) else value for value in row.values()]
            [found] = self.base.execute(f"SELECT {text} FROM (SELECT {names})", values).fetchone()
            return datetime.date.fromisoformat(found) if isinstance(found, str) and re.fullmatch(r"\d{4}-\d\d-\d\d", found) else found
        return Column(work, text)

    def when(self, condition, value):
        found = Column(lambda row: value.work(row) if condition.work(row) else None)
        found.condition = condition.work
        return found

    def to_date(self, column):
        return (self.col(column) if isinstance(column, str) else column).cast("date")

    def coalesce(self, *columns):
        return Column(lambda row: next((value for column in columns if (value := column.work(row)) is not None), None))

    def struct(self, *columns):
        columns = [self.col(column) if isinstance(column, str) else column for column in columns]
        return Column(lambda row: {column.name: column.work(row) for column in columns})

    def to_json(self, column):
        return Column(lambda row: json.dumps({name: value for name, value in column.work(row).items() if value is not None}, default=str, ensure_ascii=False))  # what is empty is not said, as in Spark

    def xxhash64(self, column):
        return Column(lambda row: int.from_bytes(hashlib.sha256((column.work(row) or "").encode("utf-8")).digest()[:8], "big", signed=True))

    def array(self, *columns):
        return Column(lambda row: [column.work(row) for column in columns])

    def date_format(self, name, shape):
        return Column(lambda row: row[name].strftime({"yyyy-MM": "%Y-%m"}[shape]))

    def year(self, name):
        return Column(lambda row: row[name].year)

    def month(self, name):
        return Column(lambda row: row[name].month)

    def together(self, column, how):
        column = self.col(column) if isinstance(column, str) else column
        found = Column(lambda rows: how(found) if (found := [value for row in rows if (value := column.work(row)) is not None]) else None, whole=True)
        found.functions = self
        return found

    def sum(self, column):
        return self.together(column, sum)

    def min(self, column):
        return self.together(column, min)

    def max(self, column):
        return self.together(column, max)

    def countDistinct(self, column):
        return self.together(column, lambda found: len(set(found)))


class Row(tuple):
    names = ()

    def asDict(self):
        return dict(zip(self.names, self))


class Table:
    def __init__(self, spark, names, rows, kinds=None):
        self.spark, self.names, self.rows = spark, list(names), rows
        self.kinds = {name: (kinds or {}).get(name) or next((kind_of(row[name]) for row in rows if row[name] is not None), "string") for name in self.names}
        self.dtypes, self.write = list(self.kinds.items()), Writer(self)

    def cache(self):
        return self

    def count(self):
        return len(self.rows)

    def select(self, *columns):
        columns = [self.spark.F.col(column) if isinstance(column, str) else column for column in columns]
        names = [column.name for column in columns]
        assert len({name.lower() for name in names}) == len(names), f"two columns with the same name: {names}"
        self.spark.F.rows = self.rows
        if any(column.whole for column in columns):
            return Table(self.spark, names, [{column.name: column.work(self.rows) for column in columns}])
        return Table(self.spark, names, [{column.name: column.work(row) for column in columns} for row in self.rows], {column.name: column.kind or self.kinds.get(column.name) for column in columns})

    def agg(self, *columns):
        return self.select(*[column if column.name else column.alias(f"_{number}") for number, column in enumerate(columns)])

    def filter(self, condition):
        condition = self.spark.F.expr(condition) if isinstance(condition, str) else condition
        return Table(self.spark, self.names, [row for row in self.rows if condition.work(row)], self.kinds)

    def withColumn(self, name, column):
        return Table(self.spark, [*(one for one in self.names if one != name), name], [row | {name: column.work(row)} for row in self.rows], {**self.kinds, name: column.kind})

    def drop(self, *names):
        return Table(self.spark, [name for name in self.names if name not in names], [{name: value for name, value in row.items() if name not in names} for row in self.rows], self.kinds)

    def distinct(self):
        return Table(self.spark, self.names, list({tuple(row.values()): row for row in self.rows}.values()), self.kinds)

    def join(self, other, name, how):
        if isinstance(name, Column):  # by a condition, and not by a name
            assert how == "left" and not set(self.names) & set(other.names), f"two columns with the same name in {self.names} and {other.names}"
            nothing = [dict.fromkeys(other.names)]
            return Table(self.spark, self.names + other.names, [one | match for one in self.rows for match in ([two for two in other.rows if name.work(one | two)] or nothing)], other.kinds | self.kinds)
        if how in ("left_semi", "left_anti"):  # only the ones that are there, or only the ones that are not
            there = {row[name] for row in other.rows} - {None}
            return Table(self.spark, self.names, [row for row in self.rows if (row[name] in there) == (how == "left_semi")], self.kinds)
        assert how == "left" and not (set(self.names) & set(other.names)) - {name}, f"two columns with the same name in {self.names} and {other.names}"
        found = {}
        for row in other.rows:
            found.setdefault(row[name], []).append(row)
        nothing = [dict.fromkeys(other.names)]
        rows = [one | {column: value for column, value in match.items() if column != name} for one in self.rows for match in (found.get(one[name], nothing) if one[name] is not None else nothing)]  # an empty key is like no other
        return Table(self.spark, [*self.names, *(column for column in other.names if column != name)], rows, other.kinds | self.kinds)

    def unionByName(self, other):
        assert set(self.names) == set(other.names) and self.kinds == other.kinds, (self.kinds, other.kinds)
        return Table(self.spark, self.names, self.rows + [{name: row[name] for name in self.names} for row in other.rows], self.kinds)

    def collect(self):
        found = [Row(row[name] for name in self.names) for row in self.rows]
        for row in found:
            row.names = self.names
        return found

    def first(self):
        return next(iter(self.collect()), None)


class Writer:
    """How a table is written, and read: each word returns the same thing, and the last one does it."""

    def __init__(self, table):
        self.table, self.said = table, []

    def format(self, kind):
        assert kind == "delta"
        return self

    def mode(self, how):
        assert how == "overwrite"
        return self

    def option(self, name, value):
        assert (name, value) == ("overwriteSchema", True)
        return self

    def save(self, path):
        self.table.spark.tables[path] = Table(self.table.spark, self.table.names, [dict(row) for row in self.table.rows], self.table.kinds)
        self.table.spark.saved.append(path)

    def load(self, path):
        return self.table.spark.tables[path]


class Spark:
    """tables: what there is in each path. saved: the paths that were written, in their order. files: what the notebook left in the lakehouse."""

    def __init__(self):
        self.F, self.tables, self.saved, self.files = Functions(), {}, [], {}
        self.read = Writer(Table(self, [], []))

    def range(self, number):
        return Table(self, ["id"], [{"id": one} for one in range(number)])

    def sql(self, text):
        first, last, name = re.fullmatch(r"SELECT explode\(sequence\(DATE'([\d-]+)', DATE'([\d-]+)'\)\) AS (\w+)", text).groups()
        first, last = datetime.date.fromisoformat(first), datetime.date.fromisoformat(last)
        return Table(self, [name], [{name: first + datetime.timedelta(days=day)} for day in range((last - first).days + 1)])


def run(notebook, silver, base="abfss://w@onelake/cafe_data"):
    """Run a notebook as Fabric has it, and return its Spark. silver: {path of a table inside the lakehouse: (its columns with their kinds, its rows)}."""
    spark = Spark()
    for path, (kinds, rows) in silver.items():
        spark.tables[f"{base}/Tables/{path}"] = Table(spark, kinds, [{name: row.get(name) for name in kinds} for row in rows], kinds)
    pyspark, sql = types.ModuleType("pyspark"), types.ModuleType("pyspark.sql")
    sql.functions, pyspark.sql = spark.F, sql
    window = types.ModuleType("pyspark.sql.window")
    window.Window = types.SimpleNamespace(partitionBy=lambda name: name)
    tools = types.SimpleNamespace(lakehouse=types.SimpleNamespace(getWithProperties=lambda name: {"properties": {"abfsPath": base}}), fs=types.SimpleNamespace(put=lambda path, text, over: spark.files.update({path.removeprefix(f"{base}/Files/"): text})))
    code = "\n".join(line for line in notebook.splitlines() if not line.startswith("# "))
    before = {name: sys.modules.get(name) for name in ("pyspark", "pyspark.sql", "pyspark.sql.window")}
    sys.modules.update({"pyspark": pyspark, "pyspark.sql": sql, "pyspark.sql.window": window})
    try:
        exec(compile(code, "notebook", "exec"), {"spark": spark, "notebookutils": tools, "get_ipython": lambda: types.SimpleNamespace(set_custom_exc=lambda *words: None)})
    finally:
        for name, module in before.items():
            sys.modules.pop(name) if module is None else sys.modules.update({name: module})
    spark.checks = json.loads(spark.files["checks/star.json"]) if "checks/star.json" in spark.files else None
    return spark
