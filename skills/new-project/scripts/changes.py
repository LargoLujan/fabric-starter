"""The notebooks and the pipeline of a project that loads only what is new: the code that runs in Fabric.

What each table does in each layer comes from plan["incremental"] (see incremental.py). The code of the notebooks is
the same for every project: only the first cell of each one, with the names and the choices, changes. Nothing here
talks to Fabric.
"""
import json

import definitions
from definitions import ASK, SQL, TIDY, TEXTS, m_text
from sources import all_columns, columns_in, named_cell, web_query


def py(value):
    """A value written as Python, for the code of a notebook: None and not null."""
    return "None" if value is None else json.dumps(value, ensure_ascii=False)

FLAGGED = ["1", "true", "yes", "y", "x", "d", "deleted", "removed", "canceled", "cancelled", "void", "voided",
           "s", "si", "sí", "verdadero", "borrado", "borrada", "eliminado", "eliminada", "anulado", "anulada", "cancelado", "cancelada"]  # what a column that marks deleted rows can say
TEXT = {
    "en": {"bronze": "Adds what is new, with its origin and the moment it was loaded.", "silver": "Keeps one row for each key with its latest version: it adds, updates and deletes only what changed.",
           "gold": "Adds up again only what changed in silver, or everything when it has to.", "append": "added at the end", "overwrite": "rewritten",
           "merge": "updated by its key (merge)", "history": "keeps every version by its key, with its dates (SCD type 2)", "first": "The first load is always complete. From then on, only what is new."},
    "es": {"bronze": "Añade lo nuevo, con su origen y el momento en que se cargó.", "silver": "Guarda una fila por clave con su última versión: añade, actualiza y borra solo lo que cambió.",
           "gold": "Vuelve a sumar solo lo que cambió en silver, o todo cuando hace falta.", "append": "se añade al final", "overwrite": "se reescribe",
           "merge": "se actualiza por su clave (merge)", "history": "guarda cada versión por su clave, con sus fechas (SCD tipo 2)", "first": "La primera carga siempre es completa. Desde entonces, solo lo nuevo."},
}

BRONZE = r'''
import datetime
import hashlib
import re
import urllib.request

from delta.tables import DeltaTable

WAITING, LOADED = f"{base}/Files/landing/new", f"{base}/Files/landing/loaded"


def where(name):
    return f"{base}/Tables/{SCHEMA}/{name}"


def now_in(name):
    """What bronze has now for this table, or None the first time."""
    return spark.read.format("delta").load(where(name)) if DeltaTable.isDeltaTable(spark, where(name)) else None


def count(data):
    return 0 if data is None else data.count()


def save(data, name, origin, mode):
    """The rows as they came, with their origin and the moment they were loaded: added at the end, or instead of what there was."""
    data = data.withColumn("_source", F.lit(origin)).withColumn("_loaded_at", F.current_timestamp())
    writer = data.write.format("delta").mode(mode)
    (writer.option("overwriteSchema", True) if mode == "overwrite" else writer).save(where(name))


def waiting(name):
    """The files of this table that arrived and are not loaded yet, the oldest first: their names say when they came."""
    if not notebookutils.fs.exists(WAITING):
        return []
    return sorted(file.name for file in notebookutils.fs.ls(WAITING) if re.fullmatch(re.escape(name) + r"__\d{8}T\d{6}_[0-9a-f]{12}\.csv", file.name))


def load_files(name, delimiter, header, names, mode, replace=False):
    """Each file that arrives is a batch. A file that bronze already has is not loaded again: that is what makes it safe to run twice."""
    old = now_in(name)
    loaded = set() if old is None else {row[0] for row in old.select("_source").distinct().collect()}
    files = waiting(name)
    fresh = [file for file in files if file not in loaded]
    skipped = fresh[:-1] if mode == "overwrite" else []  # rewriting, only the last version counts
    before, added = count(old), 0
    replaced = before if replace and fresh else 0  # the copy of the first guide goes: its rows are not counted as before
    before -= replaced
    for number, file in enumerate([file for file in fresh if file not in skipped]):
        data = read_csv(f"new/{file}", delimiter, header, names).cache()
        added += data.count()
        save(data, name, file, "overwrite" if replace and not number else mode)
        data.unpersist()
    for file in files:
        notebookutils.fs.mv(f"{WAITING}/{file}", f"{LOADED}/{file}", True, True)
    checks[name] = {"mode": mode, "new": "files", "files": [file for file in fresh if file not in skipped], "files_not_loaded": skipped, "replaced": replaced,
                    "files_already_in_bronze": [file for file in files if file in loaded], "rows_before": before, "rows_added": added, "rows_after": count(now_in(name)),
                    "in_bronze": sorted(row[0] for row in now_in(name).select("_source").distinct().collect())}  # a load that another one did is counted too


def first_guide(old, name):
    """A bronze that the first guide wrote whole: its rows do not come from batches with a name."""
    return old is not None and not old.filter(F.col("_source").rlike("^" + re.escape(name) + r"__\d{8}T\d{6}_[0-9a-f]{12}\.csv$")).limit(1).count()


def fetch(name, address, encoding):
    """Download the file. If it is the same as the last batch that bronze has, it is not a new one.
    True if bronze has to be replaced: the first time, it has the copy of the first guide, the same data with no batch."""
    request = urllib.request.Request(address, headers={"User-Agent": "fabric-starter"})
    with urllib.request.urlopen(request, timeout=60) as answer:
        text = answer.read().decode(encoding)
    mark = hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]
    old = now_in(name)
    replace = first_guide(old, name)
    last = None if old is None or replace else old.orderBy(F.col("_loaded_at").desc()).select("_source").first()
    if last and last[0].endswith(f"_{mark}.csv"):
        return False
    file = f"{name}__{datetime.datetime.utcnow():%Y%m%dT%H%M%S}_{mark}.csv"
    with open(f"/tmp/{file}", "w", encoding="utf-8", newline="") as out:
        out.write(text)
    notebookutils.fs.cp(f"file:/tmp/{file}", f"{WAITING}/{file}", True)
    return replace


def since(old, mark, kind=None, form=None):
    """The highest value of the watermark that bronze already has: what is above it is new. None reads everything.

    If it came as a text, as from an API, the highest is the highest number or moment, not the last one in alphabetical order.
    """
    if full or mark is None or old is None:
        return None
    column, text = F.col(mark), dict(old.dtypes).get(mark) == "string"
    if text and kind == "integer":
        column = column.cast("bigint")
    elif text and form:
        moment = F.try_to_timestamp(column, F.lit(form))
        last = old.where(moment.isNotNull()).orderBy(moment.desc()).select(mark).first()
        return None if last is None else last[0]
    return old.agg(F.max(column)).first()[0]


def keep(name, data, origin, mode, mark, last, extra=None):
    before = count(now_in(name))  # counted now: a table read is lazy, and after the write it would count the new rows too
    data = data.cache()
    added = data.count()
    mode = "overwrite" if full else mode
    if added or mode == "overwrite":  # with nothing new, nothing is written
        save(data, name, origin, mode)
    now = now_in(name)
    checks[name] = {"mode": mode, "new": "watermark" if mark else "all", "watermark": mark, "watermark_before": None if last is None else str(last),
                    "watermark_after": None if mark is None or now is None else str(now.agg(F.max(mark)).first()[0]),
                    "rows_before": before, "rows_added": added, "rows_after": count(now), **(extra or {})}
    data.unpersist()


def load_table(name, path, renames, origin, mode, mark=None):
    """A table in Fabric. With a watermark, only the rows above the last one that bronze has."""
    data = spark.read.format("delta").load(path).select(*[F.col(f"`{old}`").alias(new) for old, new in renames])
    last = since(now_in(name), mark)
    keep(name, data if last is None else data.filter(F.col(mark) > F.lit(last)), origin, mode, mark, last)
'''

CONNECTION = r'''

def m_literal(value):
    """A value as Power Query writes it, to ask the source only for what is above it."""
    if isinstance(value, datetime.datetime):
        return f"#datetime({value.year}, {value.month}, {value.day}, {value.hour}, {value.minute}, {value.second + value.microsecond / 1000000})"
    if isinstance(value, datetime.date):
        return f"#date({value.year}, {value.month}, {value.day})"
    if isinstance(value, str):
        return '"' + value.replace("#(", "#(#)(").replace('"', '""') + '"'
    return repr(value) if isinstance(value, float) else str(value)


SINCE = "\n    since = null,\n"  # the line of a web address that asks only for what is new


def load(name, query, columns, origin, mode, mark=None, field=None, kind=None, form=None):
    """Bring the rows of a query. With a watermark, the source itself filters them: only what is above the last one."""
    old = now_in(name)
    last = since(old, mark, kind, form)
    if last is not None:  # before Tidy, so that the source itself filters. A date with its zone is compared as one: bronze keeps it in UTC
        if SINCE in query:  # and the address of an API asks for it too, so that only that comes
            query = query.replace(SINCE, f"\n    since = {m_literal(last)},\n", 1)
        quoted = '"' + field.replace('"', '""') + '"'
        value = f"Number.From([#{quoted}])" if isinstance(last, int) and dict(old.dtypes).get(mark) == "string" else f"[#{quoted}]"
        query = (f"let rows = {query}, last = {m_literal(last)}, since = if Type.Is(Type.TableColumn(Value.Type(rows), {quoted}), type nullable datetimezone) "
                 f"then DateTime.AddZone(last, 0) else last in Table.SelectRows(rows, each [#{quoted}] <> null and {value} > since)")
    document = "section Load; " + TIDY + " source = " + query + "; data = Tidy(source); "
    rows = ask(document + "shared answer = data;")
    rows = rows.select(*[F.col(f"`{old}`").cast("timestamp" if kind == "timestamp_ntz" else kind).alias(columns[old]) for old, kind in rows.dtypes if old in columns])
    assert len(rows.columns) == len(columns), f"The columns of {origin} have changed: {rows.columns}"
    count_query = ask(document + "shared answer = #table(type table [rows = Int64.Type, wrong = Int64.Type], {{Table.RowCount(source), Table.RowCount(Table.SelectRowsWithErrors(data))}});").first()
    keep(name, rows, origin, mode, mark, last, {"in_the_source": count_query["rows"], "with_errors": count_query["wrong"]})
'''

READS = r'''def convert(name, was, type, decimal=".", format=None):
    """Turn a text into its type. What cannot be read stays empty, and it is counted below."""
    column = F.col(name)
    if was != "string":
        return column.cast({"integer": "bigint", "decimal": "double", "date": "date", "datetime": "timestamp", "text": "string"}[type])
    if type in ("integer", "decimal"):
        thousands = "," if decimal == "." else "."
        text = F.regexp_replace(column, r"[\s€$£%\u00a0\u202f]", "")
        decimals = rf"([{decimal}]\d+)?" if type == "decimal" else ""
        valid = text.rlike(rf"^-?(\d+|\d{{1,3}}([{thousands}]\d{{3}})+){decimals}$")
        return F.when(valid, F.translate(text, decimal + thousands, ".")).cast("bigint" if type == "integer" else "double")
    if type in ("date", "datetime"):
        moment = F.try_to_timestamp(column, F.lit(format))
        return moment.cast("date") if type == "date" else moment
    return column


def trimmed(column, was):
    if was != "string":
        return F.col(column)
    return F.expr(f"nullif(regexp_replace(`{column}`, '^[\\\\s\\\\u00a0\\\\u202f]+|[\\\\s\\\\u00a0\\\\u202f]+$', ''), '')").alias(column)


'''

SILVER = r'''
import json

from delta.tables import DeltaTable
from pyspark.sql.window import Window

PROGRESS = f"{base}/Files/checks/progress.json"


def progress():
    """Up to which batch of bronze each table of silver has read, and which version of silver each gold has added up."""
    try:
        return json.loads(notebookutils.fs.head(PROGRESS, 1000000) or "{}")
    except Exception:
        return {}


''' + READS + r'''def archive(name):
    """With a copy in the pipeline: the files that bronze already has go from landing/new to landing/loaded."""
    folder = f"{base}/Files/landing/new"
    copied = {row[0].replace("\\", "/").split("/")[-1] for row in spark.read.format("delta").load(f"{base}/Tables/{BRONZE}/{name}").select("_source").distinct().collect() if row[0]}
    moved = [file.name for file in notebookutils.fs.ls(folder) if file.name.startswith(f"{name}__") and file.name in copied] if notebookutils.fs.exists(folder) else []
    for file in moved:
        notebookutils.fs.mv(f"{folder}/{file}", f"{base}/Files/landing/loaded/{file}", True, True)
    return sorted(moved), sorted(file for file in copied if file.startswith(f"{name}__"))  # also what another run copied


def totals(frame, sums):
    return frame.agg(F.count(F.lit(1)).alias("rows"), *[F.sum(F.expr(expression)).alias(name) for name, expression in sums.items()]).first().asDict()


def update(name, key, required, columns, mode, deletes="none", flag=None, compare=None, copied=False):
    path = f"{base}/Tables/{SILVER}/{name}"
    files, in_bronze = archive(name) if copied else (None, None)
    bronze = spark.read.format("delta").load(f"{base}/Tables/{BRONZE}/{name}")
    was = dict(bronze.dtypes)
    current = spark.read.format("delta").load(path) if DeltaTable.isDeltaTable(spark, path) else None
    first = full or current is None or "_loaded_at" not in current.columns or "_current" in current.columns  # "_current": it kept a history before
    done = progress()
    since = None if first else done.get(f"silver/{SILVER}.{name}")
    if since is None and not first:  # the note of progress was lost: the last row that silver has says it
        since = current.agg(F.max(F.col("_loaded_at").cast("string"))).first()[0]
    batch = F.col("_loaded_at").cast("string")  # each batch has its own moment, the same in all its rows
    before = 0 if current is None else current.count()
    newest = bronze.agg(F.max(batch)).first()[0]
    fresh = newest is not None and (since is None or newest > since)
    if deletes == "full":  # each batch is the whole source: only the last one counts
        raw = bronze.filter(batch == F.lit(newest)) if fresh else bronze.limit(0)
    elif mode == "overwrite":  # all of bronze again, but only when something arrived
        raw = bronze if fresh else bronze.limit(0)
    else:  # what came to bronze after the last batch that silver read
        raw = bronze if since is None else bronze.filter(batch > F.lit(since))
    rewrite = first or (mode == "overwrite" and fresh)
    raw = raw.select(*columns, "_loaded_at", "_source").cache()
    until = raw.agg(F.max(batch)).first()[0] or since
    text = raw.select(*[trimmed(column, was[column]) for column in columns], "_loaded_at", "_source")
    written = text.dropna(how="all", subset=list(columns))
    order = Window.partitionBy(*(key or list(columns))).orderBy(F.col("_loaded_at").desc(), F.col("_source").desc(), *[F.col(column).desc_nulls_last() for column in columns])
    unique = written.withColumn("_n", F.row_number().over(order)).filter("_n = 1").drop("_n")
    gone = F.lit(False)  # the last version of a row that has to go: without a value it needs, or marked as deleted
    for column in [*key, *required]:  # without its key a row cannot be found again
        gone = gone | F.col(column).isNull()
    if flag:
        gone = gone | F.coalesce(F.lower(F.trim(F.col(flag).cast("string"))).isin(FLAGGED), F.lit(False))  # empty: not deleted
    typed = unique.select(*[convert(column, was[column], **spec).alias(column) for column, spec in columns.items()], "_loaded_at", gone.alias("_gone")).cache()
    valid = typed.filter(~F.col("_gone")).drop("_gone")
    read, with_data, kept, removed = raw.count(), written.count(), unique.count(), typed.filter("_gone").count()
    result = {"first": first, "rewritten": rewrite, "mode": "overwrite" if rewrite else mode, "rows_before": before, "rows_read": read, "repeated_removed": with_data - kept,
              "empty_removed": read - with_data, "gone": removed, **({"files_copied": files, "in_bronze": in_bronze} if copied else {})}
    if key:  # two versions of the same key in one batch: only one stays, and the person should know
        result["same_key_other_values_in_one_batch"] = written.distinct().groupBy(*key, "_loaded_at", "_source").count().filter("count > 1").count()
    filled = unique.filter(~gone).select(*[F.count(column).alias(column) for column in columns]).first().asDict()
    readable = valid.select(*[F.count(column).alias(column) for column in columns]).first().asDict()
    result["values_not_readable"] = {column: filled[column] - readable[column] for column in columns if filled[column] != readable[column]}
    if compare and not first:
        result["compare"] = {"before": totals(current, compare), "arrived": totals(valid, compare)}
    if deletes == "full" and read and not valid.limit(1).count():
        raise RuntimeError(f"The last batch of {name} has no valid rows. Nothing was deleted: look at the source")
    if rewrite:
        valid.write.format("delta").mode("overwrite").option("overwriteSchema", True).save(path)
        spark.sql(f"ALTER TABLE delta.`{path}` SET TBLPROPERTIES (delta.enableChangeDataFeed = true)")  # gold reads what changed here
        result |= {"inserted": valid.count(), "updated": 0, "deleted": before}
    elif mode == "append":
        result |= {"inserted": valid.count(), "updated": 0, "deleted": 0}
        if result["inserted"]:
            valid.write.format("delta").mode("append").save(path)
    elif not read:
        result |= {"inserted": 0, "updated": 0, "deleted": 0}
    else:
        names = [*columns, "_loaded_at"]
        differs = " OR ".join(f"NOT (t.`{column}` <=> s.`{column}`)" for column in columns)
        merge = (DeltaTable.forPath(spark, path).alias("t").merge(typed.alias("s"), " AND ".join(f"t.`{column}` <=> s.`{column}`" for column in key))
                 .whenMatchedDelete(condition="s._gone")
                 .whenMatchedUpdate(condition=f"NOT s._gone AND ({differs})", set={column: f"s.`{column}`" for column in names})
                 .whenNotMatchedInsert(condition="NOT s._gone", values={column: f"s.`{column}`" for column in names}))
        if deletes == "full":
            merge = merge.whenNotMatchedBySourceDelete()
        start = DeltaTable.forPath(spark, path).history(1).first()["version"]
        merge.execute()
        done_merge = DeltaTable.forPath(spark, path).history(10).filter(f"version > {start} AND operation = 'MERGE'").orderBy("version").first()
        metrics = done_merge["operationMetrics"] if done_merge else {}
        result |= {field: int(metrics.get(f"numTargetRows{field.capitalize()}", 0)) for field in ("inserted", "updated", "deleted")}
    saved = spark.read.format("delta").load(path)
    result["rows_after"] = saved.count()
    if "compare" in result:
        result["compare"]["after"] = totals(saved, compare)
    checks[name] = result
    done = progress()
    done[f"silver/{SILVER}.{name}"] = until
    notebookutils.fs.put(PROGRESS, json.dumps(done), True)
    raw.unpersist()
    typed.unpersist()
'''

HISTORY = r'''
from functools import reduce


def history(name, key, required, columns, deletes="none", flag=None, moment=None, copied=False):
    """Silver keeps every version of each row (SCD type 2). A change closes the version that was valid and opens a new one;
    a row deleted in the source closes its last version and opens none. Nothing is deleted.

    _valid_from and _valid_to say when each version was valid, and _current marks the ones valid now. The moment of a version
    is the one when its batch was loaded, in UTC or, with a watermark that is a date, its value. Loading everything again makes
    the same history again from bronze, if bronze still has every batch it came from. If not, the history stays, and only the
    last batch of bronze is compared with it."""
    path = f"{base}/Tables/{SILVER}/{name}"
    files, in_bronze = archive(name) if copied else (None, None)
    bronze = spark.read.format("delta").load(f"{base}/Tables/{BRONZE}/{name}")
    was = dict(bronze.dtypes)
    current = spark.read.format("delta").load(path) if DeltaTable.isDeltaTable(spark, path) else None
    batch = F.col("_loaded_at").cast("string")
    stored = current is not None and "_current" in current.columns
    again = full and stored and {row[0] for row in current.select(batch).distinct().collect()} <= {row[0] for row in bronze.select(batch).distinct().collect()}
    first = not stored or again
    since = None if first or full else progress().get(f"silver/{SILVER}.{name}") or current.agg(F.max(batch)).first()[0]
    before = 0 if current is None else current.count()
    if full and not first:  # the history stays: only the last batch of bronze is compared with it, never the older ones again
        raw = bronze.filter(batch == F.lit(bronze.agg(F.max(batch)).first()[0]))
    else:
        raw = bronze if since is None else bronze.filter(batch > F.lit(since))
    raw = raw.select(*columns, "_loaded_at", "_source").cache()
    until = raw.agg(F.max(batch)).first()[0] or since
    written = raw.select(*[trimmed(column, was[column]) for column in columns], "_loaded_at", "_source").dropna(how="all", subset=list(columns))
    order = Window.partitionBy(*key, "_loaded_at").orderBy(F.col("_source").desc(), *[F.col(column).desc_nulls_last() for column in columns])
    unique = written.withColumn("_n", F.row_number().over(order)).filter("_n = 1").drop("_n")  # one row for each key in each batch
    gone = F.lit(False)
    for column in [*key, *required]:  # without its key a row cannot be found again
        gone = gone | F.col(column).isNull()
    if flag:
        gone = gone | F.coalesce(F.lower(F.trim(F.col(flag).cast("string"))).isin(FLAGGED), F.lit(False))
    typed = unique.select(*[convert(column, was[column], **spec).alias(column) for column, spec in columns.items()], "_loaded_at", gone.alias("_gone"))
    start = F.col(moment).cast("timestamp") if moment else F.lit(None).cast("timestamp")
    events = typed.select(*columns, F.col("_loaded_at").alias("_b"), "_loaded_at", "_gone", F.coalesce(start, F.col("_loaded_at")).alias("_from"), F.lit(False).alias("_old"))
    if not first:  # the versions valid now are where each key starts
        valid = current.filter("_current")
        events = valid.select(*columns, F.lit("1900-01-01").cast("timestamp").alias("_b"), "_loaded_at", F.lit(False).alias("_gone"), F.col("_valid_from").alias("_from"), F.lit(True).alias("_old")).unionByName(events)
    if deletes == "full":  # a key that was in a batch and is not in the next one was deleted then: each batch is the whole source
        moments = events.select("_b").distinct().withColumn("_next", F.lead("_b").over(Window.orderBy("_b")))
        seen = events.select(*key, "_b").distinct().withColumn("_seen", F.lead("_b").over(Window.partitionBy(*key).orderBy("_b"))).join(moments, "_b")
        missing = seen.filter(F.col("_next").isNotNull() & (F.col("_seen").isNull() | (F.col("_seen") != F.col("_next"))))
        events = events.unionByName(missing.select(*[F.col(column) if column in key else F.lit(None).cast(events.schema[column].dataType).alias(column) for column in columns],
                                                   F.col("_next").alias("_b"), F.col("_next").alias("_loaded_at"), F.lit(True).alias("_gone"), F.col("_next").alias("_from"), F.lit(False).alias("_old")))
    line = Window.partitionBy(*key).orderBy("_b", F.col("_old").desc())
    same = reduce(lambda one, other: one & other, [F.col(column).eqNullSafe(F.lag(column).over(line)) for column in columns if column not in key], F.lit(True))
    repeated = F.when(F.col("_gone"), F.coalesce(F.lag("_gone").over(line), F.lit(True))).otherwise(~F.coalesce(F.lag("_gone").over(line), F.lit(True)) & same)
    kept_events = events.withColumn("_skip", repeated).filter(~F.col("_skip")).withColumn("_to", F.lead("_from").over(line)).cache()
    versions = kept_events.filter(~F.col("_gone") & ~F.col("_old")).select(*columns, "_loaded_at", F.col("_from").alias("_valid_from"), F.col("_to").alias("_valid_to"), F.col("_to").isNull().alias("_current"))
    closed = kept_events.filter(F.col("_old") & F.col("_to").isNotNull())
    ended = kept_events.filter("_gone").count()
    read = raw.count()
    result = {"first": first, "rewritten": first, "mode": "history", "history_kept": full and not first, "rows_before": before, "rows_read": read, "repeated_removed": written.count() - unique.count(),
              "empty_removed": read - written.count(), "gone": typed.filter("_gone").count(), "deleted_in_the_source": ended, "deleted": 0, **({"files_copied": files, "in_bronze": in_bronze} if copied else {})}
    result["same_key_other_values_in_one_batch"] = written.distinct().groupBy(*key, "_loaded_at", "_source").count().filter("count > 1").count()
    as_text = unique.filter(~gone).select(*[F.count(column).alias(column) for column in columns]).first().asDict()
    as_type = typed.filter(~F.col("_gone")).select(*[F.count(column).alias(column) for column in columns]).first().asDict()
    result["values_not_readable"] = {column: as_text[column] - as_type[column] for column in columns if as_text[column] != as_type[column]}
    if first:
        versions.write.format("delta").mode("overwrite").option("overwriteSchema", True).save(path)
        spark.sql(f"ALTER TABLE delta.`{path}` SET TBLPROPERTIES (delta.enableChangeDataFeed = true)")  # gold reads what changed here
        result |= {"inserted": versions.count(), "updated": 0, "deleted": before}
    elif not read:
        result |= {"inserted": 0, "updated": 0}
    else:
        staged = closed.select(*columns, "_loaded_at", F.col("_from").alias("_valid_from"), F.col("_to").alias("_valid_to"), F.lit(False).alias("_current"), F.lit(True).alias("_close")) \
            .unionByName(versions.withColumn("_close", F.lit(False)))
        names = [*columns, "_loaded_at", "_valid_from", "_valid_to", "_current"]
        merge = (DeltaTable.forPath(spark, path).alias("t").merge(staged.alias("s"), "s._close AND t._current AND " + " AND ".join(f"t.`{column}` <=> s.`{column}`" for column in key))
                 .whenMatchedUpdate(set={"_valid_to": "s._valid_to", "_current": "false"})
                 .whenNotMatchedInsert(condition="NOT s._close", values={column: f"s.`{column}`" for column in names}))
        start_version = DeltaTable.forPath(spark, path).history(1).first()["version"]
        merge.execute()
        done_merge = DeltaTable.forPath(spark, path).history(10).filter(f"version > {start_version} AND operation = 'MERGE'").orderBy("version").first()
        metrics = done_merge["operationMetrics"] if done_merge else {}
        result |= {"inserted": int(metrics.get("numTargetRowsInserted", 0)), "updated": int(metrics.get("numTargetRowsUpdated", 0))}
    saved = spark.read.format("delta").load(path)
    result |= {"rows_after": saved.count(), "current_after": saved.filter("_current").count()}
    checks[name] = result
    done = progress()
    done[f"silver/{SILVER}.{name}"] = until
    notebookutils.fs.put(PROGRESS, json.dumps(done), True)
    raw.unpersist()
    kept_events.unpersist()
'''

GOLD = r'''
from functools import reduce

from delta.tables import DeltaTable


def version(path):
    return DeltaTable.forPath(spark, path).history(1).first()["version"]


def changes(name, start, end):
    return spark.read.format("delta").option("readChangeFeed", "true").option("startingVersion", start).option("endingVersion", end).load(TABLES[name])


def summary(frame):
    return frame.groupBy(*[F.expr(expression).alias(name) for name, expression in GROUPS]).agg(*[F.sum(F.expr(expression)).alias(name) for name, expression in SUMS])


now = {name: version(path) for name, path in TABLES.items()}
try:
    progress = json.loads(notebookutils.fs.head(PROGRESS, 1000000) or "{}")
except Exception:
    progress = {}
done, touched, why = progress.get(PLACE), None, None
if full:
    why = "asked to load everything again"
elif not done or set(done) != set(now) or not there():
    why = "first load"
elif done == now:
    touched = []
else:
    try:  # a new version of silver with no row changed is not a change
        moved = [name for name in TABLES if now[name] != done[name] and changes(name, done[name] + 1, now[name]).limit(1).count()]
        lookups = [name for name in moved if name != MAIN]
        if not moved:
            touched = []
        elif MODE == "overwrite":
            why = f"{', '.join(moved)} changed"
        elif lookups:
            why = f"{', '.join(lookups)} changed: every day can be different"
        else:  # the days of the rows that changed, before and after the change: a sale that moves from one day to another touches both
            touched = sorted({row[0] for row in changes(MAIN, done[MAIN] + 1, now[MAIN]).select(F.to_date(F.col(DATE))).distinct().collect()}, key=lambda day: (day is None, str(day)))
            if len(touched) > 1000:
                touched, why = None, "too many days changed"
    except Exception as error:
        why = f"the changes of silver could not be read ({type(error).__name__})"
checks |= {"mode": MODE, "why_everything": why, "days_changed": None if touched is None else len(touched)}
'''

GOLD_DAYS = r'''
if why:
    table = summary(data)
    WRITE
elif touched:
    days = [day for day in touched if day is not None]
    fresh = summary(data.filter(F.to_date(F.col(DATE)).isin(days) | (F.col(DATE).isNull() if None in touched else F.lit(False)))).cache()
    old = before(days, None in touched).cache()
    pair = fresh.withColumn("_new", F.lit(True)).alias("s").join(old.withColumn("_old", F.lit(True)).alias("t"), [F.col(f"s.`{name}`").eqNullSafe(F.col(f"t.`{name}`")) for name in KEYS], "full_outer")
    close = lambda name: F.coalesce(F.abs(F.col(f"s.`{name}`") - F.col(f"t.`{name}`")) <= 1e-9 * F.greatest(F.abs(F.col(f"s.`{name}`")), F.abs(F.col(f"t.`{name}`")), F.lit(1.0)), F.lit(False))
    same = reduce(lambda one, other: one & other, [F.col(f"s.`{name}`").eqNullSafe(F.col(f"t.`{name}`")) | close(name) for name in VALUES])
    both = F.col("s._new").isNotNull() & F.col("t._old").isNotNull()
    counted = pair.agg(*[F.sum(F.when(condition, 1).otherwise(0)).alias(name) for name, condition in (("inserted", F.col("t._old").isNull()), ("changed", both & ~same), ("deleted", F.col("s._new").isNull()), ("same", both & same))]).first().asDict()
    checks["rows"] = {name: int(value or 0) for name, value in counted.items()}
    merge(fresh, days, None in touched)
    fresh.unpersist()
    old.unpersist()
'''

GOLD_LAKEHOUSE = r'''

def there():
    return DeltaTable.isDeltaTable(spark, f"{gold}/{TABLE}")


def scope(days, empty):
    inside = [f"DATE'{day.isoformat()}'" for day in days]
    return " OR ".join(([f"t.`{DATE}` IN ({', '.join(inside)})"] if inside else []) + ([f"t.`{DATE}` IS NULL"] if empty else [])) or "false"


def before(days, empty):
    return spark.read.format("delta").load(f"{gold}/{TABLE}").alias("t").filter(scope(days, empty)).select(*KEYS, *VALUES)


def merge(fresh, days, empty):
    """Update the groups of the days that changed, add the new ones, and delete the ones of those days that are not there any more."""
    (DeltaTable.forPath(spark, f"{gold}/{TABLE}").alias("t").merge(fresh.alias("s"), " AND ".join(f"t.`{name}` <=> s.`{name}`" for name in KEYS))
     .whenMatchedUpdate(condition=" OR ".join(f"NOT (t.`{name}` <=> s.`{name}`)" for name in VALUES), set={name: f"s.`{name}`" for name in VALUES})
     .whenNotMatchedInsertAll()
     .whenNotMatchedBySourceDelete(condition=scope(days, empty))
     .execute())
'''

GOLD_SQL = r'''

def there():
    return sql(f"SELECT OBJECT_ID('{TARGET}')") is not None


def scope(days, empty, prefix="t."):
    inside = [f"'{day.isoformat()}'" for day in days]
    return " OR ".join(([f"{prefix}[{DATE}] IN ({', '.join(inside)})"] if inside else []) + ([f"{prefix}[{DATE}] IS NULL"] if empty else [])) or "1 = 0"


def before(days, empty):
    return spark.read.format("jdbc").options(url=url, accessToken=sign_in(), driver=driver, query=f"SELECT * FROM {TARGET} WHERE {scope(days, empty, '')}").load().select(*KEYS, *VALUES)


def merge(fresh, days, empty):
    """The new groups go to a table of passage, and one MERGE puts them in their place. Then the table of passage goes away."""
    STAGE_WRITE
    match = " AND ".join(f"(t.[{name}] = s.[{name}] OR (t.[{name}] IS NULL AND s.[{name}] IS NULL))" for name in KEYS)
    differs = " OR ".join(f"(t.[{name}] <> s.[{name}] OR (t.[{name}] IS NULL AND s.[{name}] IS NOT NULL) OR (t.[{name}] IS NOT NULL AND s.[{name}] IS NULL))" for name in VALUES)
    names = ", ".join(f"[{name}]" for name in [*KEYS, *VALUES])
    sql(f"""MERGE {TARGET} AS t USING {STAGE} AS s ON {match}
WHEN MATCHED AND ({differs}) THEN UPDATE SET {", ".join(f"t.[{name}] = s.[{name}]" for name in VALUES)}
WHEN NOT MATCHED BY TARGET THEN INSERT ({names}) VALUES ({", ".join(f"s.[{name}]" for name in [*KEYS, *VALUES])})
WHEN NOT MATCHED BY SOURCE AND ({scope(days, empty)}) THEN DELETE;""")
    sql(f"DROP TABLE IF EXISTS {STAGE}")
'''


def text(plan, layer):
    """What the notebook does, said at its top, with what each table does in each layer."""
    words, inc = TEXT[plan["language"]], plan["incremental"]
    lines = [words[layer], words["first"], ""]
    if layer in ("bronze", "silver"):
        lines += [f"- {name}: {words[inc['tables'][name][layer]]}" for name in plan["tables"]]
    else:
        lines.append(f"- {plan['gold']['table']}: {words[inc['gold']]}")
    return "\n".join(lines)


# the rows of a load come out of the comparisons in many parts, and each part would be a file: hundreds of tiny ones for a few rows
FILES = '''# Before writing, the rows are put together in files of a good size: a few rows in one file, and many rows in files of about 128 MB.
# Without this, a small table ends up in hundreds of tiny files, and reading it is slow. In the Fabric documentation it is called optimize write
spark.conf.set("spark.databricks.delta.optimizeWrite.enabled", "true")'''


def notebook(plan, layer, cells, files=True):
    return definitions.notebook(plan, layer, [*([FILES] if files else []), *cells], text(plan, layer), "\nfull = False  # True: load everything again, as the first time")


def bronze_notebook(plan, sources):
    inc, schema = plan["incremental"]["tables"], plan["layers"]["bronze"]
    cells = [f"SCHEMA = {json.dumps(schema)}\n" + BRONZE]
    if plan["source"] in ("file", "web"):
        cells.append(f'''
def read_csv(file, delimiter, header, names):
    data = spark.read.option("header", True).option("sep", delimiter).option("multiLine", True).option("quote", '"').option("escape", '"').csv(f"{{base}}/Files/landing/{{file}}")
    found = [name.replace("\\ufeff", "").strip() for name in data.columns]
    assert found == header, f"The columns of {{file}} have changed: {{found}}"
    return data.toDF(*names)
''')
    if plan["source"] == "connection":
        cells += [f'# The connection {plan["connection"]["name"]}: Fabric keeps its address and its sign-in\nconnection = "{plan["connection"]["id"]}"\n\n\n{ASK}', f"TIDY = '''\n{TIDY}\n'''\n" + CONNECTION]
    for name, spec in plan["tables"].items():
        mode, mark = inc[name]["bronze"], inc[name].get("watermark") if inc[name]["new"] == "watermark" else None
        if plan["source"] == "connection":
            columns = {column["original"]: new for new, column in spec["columns"].items()}
            field, column = (spec["columns"][mark]["original"], spec["columns"][mark]) if mark else (None, {})
            query = web_query(spec["web"], inc[name]["since_in_address"]) if inc[name].get("since_in_address") else spec["query"]
            cells.append(f"query = {m_text(query)}\nload({py(name)}, query, {py(columns)}, {py(spec['from'])}, {py(mode)}, {py(mark)}, {py(field)}, {py(column.get('type'))}, {py(column.get('format'))})")
        elif plan["source"] == "fabric":
            renames = [[column["original"], new] for new, column in spec["columns"].items()]
            cells.append(f'load_table({py(name)}, {py(sources[name]["path"])}, {py(renames)}, {py(spec["from"])}, {py(mode)}, {py(mark)})')
        else:
            source = sources[name]
            header = json.dumps([column["original"] for column in spec["columns"].values()], ensure_ascii=False)
            fetch = f'replace = fetch({json.dumps(name)}, {json.dumps(spec["from"])}, "{source["encoding"]}")\n' if plan["source"] == "web" else ""
            cells.append(f'{fetch}load_files({json.dumps(name)}, {json.dumps(source["delimiter"])}, {header}, {json.dumps(list(spec["columns"]))}, {json.dumps(mode)}{", replace" if fetch else ""})')
    return notebook(plan, "bronze", cells)


def main_sums(plan):
    """The totals that can be worked out with the main table alone, to compare the three ways in silver."""
    columns, main = all_columns(plan), plan["tables"][plan["gold"]["main"]]["columns"]
    found = {}
    for measure in plan["gold"]["measures"]:
        if "count" in measure:
            continue
        if all(name in main for name in columns_in(measure["sum"], columns)):
            found[measure["name"]] = definitions.to_sql(definitions.parse(measure["sum"], columns))
    return found


def silver_notebook(plan):
    inc, layers = plan["incremental"]["tables"], plan["layers"]
    copied = plan["load"] == "copy" and plan["source"] == "file"
    cells = [f"BRONZE, SILVER, FLAGGED = {json.dumps(layers['bronze'])}, {json.dumps(layers['silver'])}, {json.dumps(FLAGGED, ensure_ascii=False)}\n" + SILVER]
    if any(choice["silver"] == "history" for choice in inc.values()):
        cells.append(HISTORY)
    for name, spec in plan["tables"].items():
        columns = ",\n".join(f'    "{column}": {json.dumps({field: value for field, value in details.items() if field in ("type", "decimal", "format")})}' for column, details in spec["columns"].items())
        choice = inc[name]
        if choice["silver"] == "history":
            mark = choice.get("watermark") if choice["new"] == "watermark" and spec["columns"].get(choice.get("watermark"), {}).get("type") in ("date", "datetime") else None
            extra = "".join([f", deletes={json.dumps(choice['deletes'])}" if choice["deletes"] != "none" else "", f", flag={json.dumps(choice['flag'])}" if choice["deletes"] == "flag" else "",
                             f", moment={json.dumps(mark)}" if mark else "", ", copied=True" if copied else ""])
            cells.append(f'history({json.dumps(name)}, key={json.dumps(spec["key"])}, required={json.dumps(spec["required"])}{extra}, columns={{\n{columns},\n}})')
            continue
        extra = "".join([f", deletes={json.dumps(choice['deletes'])}" if choice["deletes"] != "none" else "", f", flag={json.dumps(choice['flag'])}" if choice["deletes"] == "flag" else "",
                         f", compare={json.dumps(main_sums(plan), ensure_ascii=False)}" if name == plan["gold"]["main"] and choice["silver"] == "merge" else "", ", copied=True" if copied else ""])
        cells.append(f'update({json.dumps(name)}, key={json.dumps(spec["key"])}, required={json.dumps(spec["required"])}, mode={json.dumps(choice["silver"])}{extra}, columns={{\n{columns},\n}})')
    if cell := named_cell(plan):
        cells.insert(1, cell)
    return notebook(plan, "silver", cells)


def stage(plan):
    """The table of passage of a gold table in a warehouse or a SQL database."""
    return f"{plan['layers']['gold']}.{plan['gold']['table']}_stage"


def gold_notebook(plan, destination):
    start, save, saved = definitions.gold_place(plan, destination)
    cells, groups, sums = definitions.gold_parts(plan)
    gold, layers = plan["gold"], plan["layers"]
    date = next((name for name in gold["by"] if all_columns(plan)[name]["type"] in ("date", "datetime")), None)
    tables = {name: f"{{base}}/Tables/{layers['silver']}/{name}" for name in [gold["main"], *(join["table"] for join in gold["joins"])]}
    config = "\n".join([
        "import json\n",
        "TABLES = {" + ", ".join(f'"{name}": f"{path}"' for name, path in tables.items()) + "}",
        f'MAIN, DATE, MODE = "{gold["main"]}", {py(date)}, "{plan["incremental"]["gold"]}"',
        f'PROGRESS, PLACE = f"{{base}}/Files/checks/progress.json", "{destination["id"]}/{layers["gold"]}.{gold["table"]}"',
        f'TABLE, TARGET, STAGE = "{gold["table"]}", "{layers["gold"]}.{gold["table"]}", "{stage(plan)}"',
        "GROUPS = " + json.dumps(groups, ensure_ascii=False),
        "SUMS = " + json.dumps(sums, ensure_ascii=False),
        f"KEYS, VALUES = {json.dumps([name for name, _ in groups], ensure_ascii=False)}, {json.dumps([name for name, _ in sums], ensure_ascii=False)}",
    ])
    if destination["type"] == "Lakehouse":
        place = GOLD_LAKEHOUSE
    else:
        if destination["type"] == "Warehouse":
            write = f'fresh.write.mode("overwrite").synapsesql(f"{destination["name"]}.{{STAGE}}")'
        else:
            write = 'fresh.write.format("jdbc").options(url=url, accessToken=sign_in(), driver=driver, dbtable=STAGE).mode("overwrite").save()'
        place = GOLD_SQL.replace("STAGE_WRITE", write)
    days = GOLD_DAYS.replace("WRITE", save)
    before = ", ".join(f'F.sum({definitions.expr_of(expression)}).alias("{name}")' for name, expression in sums)
    after = ", ".join(f'F.sum("{name}").alias("{name}")' for name, _ in sums)
    cells = [start, config + "\n" + place, *cells, GOLD, days, f'''
saved = {saved}
checks["rows_added_by_the_joins"] = data.count() - rows
checks["rows_saved"] = saved.count()
checks["totals_in_silver"] = data.agg({before}).first().asDict()
checks["totals_in_gold"] = saved.agg({after}).first().asDict()
progress[PLACE] = now
notebookutils.fs.put(PROGRESS, json.dumps(progress), True)
''']
    return notebook(plan, "gold", cells, files=destination["type"] == "Lakehouse")  # a warehouse and a database look after their own files


def pipeline(plan, state, with_notebooks):
    """The usual pipeline, with two changes: the copies of files add the new ones, and everything can be loaded again with full."""
    content = definitions.pipeline(plan, state, with_notebooks)
    properties = content["properties"]
    properties["parameters"] = {"full": {"type": "bool", "defaultValue": False}}
    copies = [activity for activity in properties["activities"] if activity["type"] == "Copy"]
    for activity in properties["activities"]:
        if activity["type"] == "TridentNotebook":
            activity["typeProperties"]["parameters"] = {"full": {"value": {"value": "@pipeline().parameters.full", "type": "Expression"}, "type": "bool"}}
    for activity, name in zip(copies, plan["tables"]) if plan["source"] == "file" else ():
        source = activity["typeProperties"]["source"]
        source["storeSettings"] |= {"wildcardFolderPath": "landing/new", "wildcardFileName": f"{name}__*.csv"}
        source["datasetSettings"]["typeProperties"]["location"] = {"type": "LakehouseLocation"}
        source["additionalColumns"][0]["value"] = "$$FILEPATH"  # the file each row came from
        activity["typeProperties"]["sink"]["tableActionOption"] = "Append"  # with a copy, files are always added: see validate in incremental.py
    return content
