"""The notebook of the live data: the code that runs in Fabric. Its choices come from plan["live"] (see live.py).

Three queries of Spark Structured Streaming, each one with its own checkpoint: the files that arrive go to bronze, bronze
goes to silver and silver to gold. The same notebook catches up and stops, or stays on for some minutes. Nothing here talks to Fabric.
"""
import ast
import json

import changes
import door
import definitions
from sources import named_cell, parse, to_sql

SPARK_TYPES = {"integer": "bigint", "decimal": "double", "date": "date", "datetime": "timestamp", "text": "string"}

STREAMS = r'''
import datetime
import time

from delta.tables import DeltaTable
from pyspark.sql.types import StructType
from pyspark.sql.window import Window

spark.conf.set("spark.sql.shuffle.partitions", 4)  # little data in each batch: the 200 of always would be slower. The checkpoint keeps this number
spark.conf.set("spark.databricks.delta.autoCompact.enabled", True)  # a stream writes many small files: Delta joins them from time to time
LANDING, CHECKPOINTS, OFF = f"{base}/Files/landing/live", f"{base}/Files/checkpoints/live", f"{base}/Files/checks/live_off.txt"
ARRIVES = json.dumps({"type": "struct", "fields": [{"name": name, "type": "string", "nullable": True, "metadata": {}} for name in [*RENAMES, "_bad"]]})
MARKS = "_source string, _arrived_at timestamp"  # the file that each event came in, and when that file arrived


def table(path, columns):
    """The table, created empty the first time: the query that reads it needs it to be there."""
    if not DeltaTable.isDeltaTable(spark, path):
        spark.createDataFrame([], columns).write.format("delta").save(path)
    return path


def names(columns):
    return ", ".join(f"`{name}` {kind}" for name, kind in columns.items())


def arriving(reader):
    """The files that arrive: JSON, one event in each line, every value as text. A line that is not JSON does not stop anything: it is kept in _bad."""
    data = reader.schema(StructType.fromJson(json.loads(ARRIVES))).option("columnNameOfCorruptRecord", "_bad").json(LANDING)
    return data.select(*[F.col("`" + old.replace("`", "``") + "`").alias(new) for old, new in RENAMES.items()], "_bad",
                       F.col("_metadata.file_name").alias("_source"), F.col("_metadata.file_modification_time").alias("_arrived_at"))


def kept(data):
    """What bronze has. With an Eventstream the table is its own: it writes the text of each value, and the moment too."""
    if not BY_EVENTSTREAM:
        return data
    return data.select(*COLUMNS, F.lit(None).cast("string").alias("_bad"), F.coalesce("_source", F.lit("eventstream")).alias("_source"), F.col("_arrived_at").cast("timestamp").alias("_arrived_at"))


def read(data):
    """Each value with its type, and in _why the reason to set an event aside, if there is one. _text keeps what was written."""
    text = data.select(*[trimmed(name, "string") for name in COLUMNS], *MARK_NAMES, "_bad")
    typed = text.select(*[convert(name, "string", **spec).alias(name) for name, spec in COLUMNS.items()], *MARK_NAMES, "_bad", F.array(*[F.col(name) for name in COLUMNS]).alias("_text"))
    keyless = F.lit(False)
    for name in KEY:
        keyless = keyless | F.col(name).isNull()
    why = (F.when(F.col("_bad").isNotNull(), "not JSON").when(keyless, "without its key").when(F.col(TIME).isNull(), "without a time that can be read")
           .when(F.col(TIME) > F.col("_arrived_at") + F.expr("INTERVAL 1 DAY"), "from the future"))  # only one of these would close every window
    return typed.withColumn("_why", why).drop("_bad")


def add_events(batch, number):
    """The events that silver does not have yet. An event that comes twice, or a batch that is done again after a cut, does not enter twice."""
    order = Window.partitionBy(*KEY).orderBy("_arrived_at", "_source", "_text")
    new = batch.filter("_why IS NULL").withColumn("_n", F.row_number().over(order)).filter("_n = 1").select(*COLUMNS, *MARK_NAMES)
    same = " AND ".join(f"t.`{name}` = s.`{name}`" for name in KEY)
    DeltaTable.forPath(spark, SILVER_TABLE).alias("t").merge(new.alias("s"), same).whenNotMatchedInsertAll().execute()


def update_windows(batch, number):
    """Each window that changed comes with its whole total: it replaces the one that gold had."""
    same = " AND ".join(f"t.`{name}` <=> s.`{name}`" for name in GROUPS)
    DeltaTable.forPath(spark, GOLD_TABLE).alias("t").merge(batch.alias("s"), same).whenMatchedUpdateAll().whenNotMatchedInsertAll().execute()


def to_bronze(trigger):
    return (arriving(spark.readStream).writeStream.format("delta").outputMode("append")
            .option("checkpointLocation", f"{CHECKPOINTS}/bronze").trigger(**trigger).start(BRONZE_TABLE))


def to_silver(trigger):
    data = kept(spark.readStream.format("delta").load(BRONZE_TABLE)) if RAW else arriving(spark.readStream)
    return read(data).writeStream.foreachBatch(add_events).option("checkpointLocation", f"{CHECKPOINTS}/silver").trigger(**trigger).start()


def with_lookup(data):
    """The columns of the other table, as it is now. Each batch reads it again."""
    if LOOKUP is None:
        return data
    other = spark.read.format("delta").load(LOOKUP["path"])
    if "_current" in other.columns:  # silver keeps its history: only the versions valid now
        other = other.filter("_current")
    other = other.select(F.col(LOOKUP["lookup_column"]).alias(LOOKUP["main_column"]), *LOOKUP["columns"])
    return data.join(F.broadcast(other), LOOKUP["main_column"], "left")


def to_gold(trigger):
    """The totals of each window of time. The watermark is the newest event minus the time that a late one is waited for:
    a window that ended before it is closed, and what comes for it later is not added up."""
    data = with_lookup(spark.readStream.format("delta").load(SILVER_TABLE).withWatermark(TIME, f"{LATE} minutes"))
    totals = data.groupBy(F.window(TIME, f"{WINDOW} minutes").alias("_window"), *[F.expr(expression).alias(name) for name, expression in BY.items()]).agg(
        *[F.sum(F.expr(expression)).alias(name) for name, expression in SUMS.items()], F.count(F.lit(1)).alias("_events"))
    totals = totals.select(F.col("_window.start").alias(START), F.col("_window.end").alias(END), *BY, *SUMS, "_events")
    return totals.writeStream.outputMode("update").foreachBatch(update_windows).option("checkpointLocation", f"{CHECKPOINTS}/gold").trigger(**trigger).start()


QUERIES = [*([to_bronze] if RAW and not BY_EVENTSTREAM else []), to_silver, to_gold]
if BY_EVENTSTREAM:  # its table, and only it writes there: made here it would have other types, and it would lose what does not fit
    if not DeltaTable.isDeltaTable(spark, BRONZE_TABLE):
        raise RuntimeError("Nothing has come through the Eventstream yet: its table in bronze is made with the first event. Send one, and run this again")
    wrong = [name for name, kind in spark.read.format("delta").load(BRONZE_TABLE).dtypes if name in [*COLUMNS, "_source", "_arrived_at"] and kind != "string"]
    if wrong:
        raise RuntimeError(f"The Eventstream was changed: these columns of bronze are not text any more: {', '.join(wrong)}. What does not fit is lost without a word")
if full:  # a table and its checkpoint go together, and first the checkpoint: one without the other counts twice, or does not start
    for place in (f"{CHECKPOINTS}/gold", GOLD_TABLE, f"{CHECKPOINTS}/silver", SILVER_TABLE):
        if notebookutils.fs.exists(place):
            notebookutils.fs.rm(place, True)
if not BY_EVENTSTREAM and not notebookutils.fs.exists(LANDING):
    notebookutils.fs.mkdirs(LANDING)
if RAW and not BY_EVENTSTREAM:
    table(BRONZE_TABLE, ", ".join(f"`{name}` string" for name in COLUMNS) + ", _bad string, " + MARKS)
table(SILVER_TABLE, names(TYPES) + ", " + MARKS)
table(GOLD_TABLE, names(GOLD_TYPES))
'''

RUN = r'''
def stay_on():
    """The queries look for new files again and again. They stop by themselves: after the minutes asked, or when nothing has arrived for a while."""
    began = moved = time.time()
    seen, queries = {}, [start({"processingTime": f"{EVERY} seconds"}) for start in QUERIES]
    while True:
        time.sleep(3)
        for number, query in enumerate(queries):
            if not query.isActive:
                raise query.exception() or RuntimeError("One of the queries stopped by itself")
            last = query.lastProgress
            if last and last["numInputRows"] and seen.get(number) != last["batchId"]:
                seen[number], moved = last["batchId"], time.time()
                now = {"moment": f"{datetime.datetime.utcnow():%Y-%m-%d %H:%M:%S} UTC", "events_in_silver": spark.read.format("delta").load(SILVER_TABLE).count()}
                notebookutils.fs.put(f"{base}/Files/checks/live_now.json", json.dumps(now), True)
        if notebookutils.fs.exists(OFF):
            why = "somebody asked to turn it off"
        elif time.time() - began > minutes * 60:
            why = f"the {minutes} minutes ended"
        elif time.time() - moved > idle * 60:
            why = f"nothing arrived for {idle} minutes"
        else:
            continue
        for query in queries:
            query.stop()
        return {"why_off": why, "seconds_on": round(time.time() - began)}


rows = lambda path: spark.read.format("delta").load(path).count()
before = {"silver": rows(SILVER_TABLE), "gold": rows(GOLD_TABLE)}
try:
    if minutes:
        checks["on"] = stay_on()
    catching_up = datetime.datetime.utcnow()
    for start in QUERIES:  # one after the other, each one with all that there is, and it stops
        start({"availableNow": True}).awaitTermination()
finally:
    for query in spark.streams.active:
        query.stop()
    if notebookutils.fs.exists(OFF):
        notebookutils.fs.rm(OFF)
'''

COUNT = r'''
# The numbers, worked out again from the tables: the queries themselves only say what each batch did
counted = datetime.datetime.now(datetime.timezone.utc).isoformat()
arrived = read(kept(spark.read.format("delta").load(BRONZE_TABLE)) if RAW else arriving(spark.read)).cache()
silver = spark.read.format("delta").load(SILVER_TABLE)
in_silver = silver
if not RAW:  # a file that arrived after the last look waits for the next time
    limit = F.lit(catching_up.strftime("%Y-%m-%d %H:%M:%S.%f+00:00")).cast("timestamp")
    arrived, in_silver = arrived.filter(F.col("_arrived_at") <= limit), silver.filter(F.col("_arrived_at") <= limit)
valid = arrived.filter("_why IS NULL")
texts = {name: F.col("_text")[position] for position, name in enumerate(COLUMNS)}
unread = valid.agg(F.count(F.lit(1)), *[F.sum((text.isNotNull() & F.col(name).isNull()).cast("int")).alias(name) for name, text in texts.items()]).first().asDict()
events = in_silver.count()
checks["arrived"] = {"files": arrived.select("_source").distinct().count(), "events": arrived.count(),
                     "aside": {row["_why"]: row["count"] for row in arrived.filter("_why IS NOT NULL").groupBy("_why").count().collect()},
                     "repeated": valid.count() - valid.select(*KEY).distinct().count(),
                     "same_key_other_values": valid.select(*KEY, "_text").distinct().groupBy(*KEY).count().filter("count > 1").count(),
                     "not_readable": {name: unread[name] for name in COLUMNS if unread.get(name)}}
if BY_EVENTSTREAM:
    checks["arrived"]["sent"] = {row["_source"]: row["count"] for row in arrived.filter("_source <> 'eventstream'").groupBy("_source").count().collect()}
    checks["arrived"]["counted"] = counted
checks["silver"] = {"before": before["silver"], "now": events, "expected": valid.select(*KEY).distinct().count()}

gold = spark.read.format("delta").load(GOLD_TABLE)
newest = silver.agg(F.max(TIME)).first()[0]
clock = F.lit(None).cast("timestamp") if newest is None else F.lit(newest) - F.expr(f"INTERVAL {LATE} MINUTES")
one = with_lookup(silver).groupBy(F.window(TIME, f"{WINDOW} minutes").alias("_window")).agg(F.count(F.lit(1)).alias("_silver"), *[F.sum(F.expr(expression)).alias(f"s_{name}") for name, expression in SUMS.items()])
one = one.select(F.col("_window.start").alias(START), F.col("_window.end").alias(END), "_silver", *[f"s_{name}" for name in SUMS])
two = gold.groupBy(START, END).agg(F.sum("_events").alias("_gold"), *[F.sum(name).alias(f"g_{name}") for name in SUMS])
windows = one.join(two, [START, END], "full_outer").withColumn("_closed", F.col(END) <= clock).withColumn("_missing", F.coalesce("_silver", F.lit(0)) - F.coalesce("_gold", F.lit(0))).cache()
late = windows.filter("_closed AND _missing > 0")
same = windows.filter("_missing = 0")
checks["gold"] = {
    "rows_before": before["gold"], "rows": gold.count(), "windows": windows.count(), "open": windows.filter("NOT _closed").count(),
    "newest": str(newest), "clock": str(spark.range(1).select(clock).first()[0]),
    "late": late.agg(F.sum("_missing")).first()[0] or 0, "late_windows": [f"{row[0]:%Y-%m-%d %H:%M}" for row in late.orderBy(START).select(START).limit(20).collect()],
    "wrong_windows": windows.filter("_missing < 0 OR (_missing <> 0 AND NOT _closed)").count(),
    "without_match": 0 if LOOKUP is None else silver.join(spark.read.format("delta").load(LOOKUP["path"]).select(F.col(LOOKUP["lookup_column"]).alias(LOOKUP["main_column"])).distinct(), LOOKUP["main_column"], "left_anti").count(),
}
for place, data, letter in (("silver", windows, "s"), ("gold", windows, "g"), ("silver_same", same, "s"), ("gold_same", same, "g")):
    checks[f"totals_in_{place}"] = data.agg(*[F.sum(f"{letter}_{name}").alias(name) for name in SUMS]).first().asDict()
'''


def words(plan):
    """The columns of a window and the words of the notebook, in the language of the project."""
    return {"es": ("desde", "hasta"), "en": ("window_start", "window_end")}.get(plan["language"], ("window_start", "window_end"))


def gold_columns(plan):
    """The columns of gold that are not the window: how each group and each total is worked out."""
    live, none = plan["live"], definitions.TEXTS[plan["language"]]["none"]
    kinds = columns(plan)
    by = {name: f"coalesce(`{name}`, '{none}')" if kinds[name]["type"] == "text" else f"`{name}`" for name in live["by"]}
    sums = {definitions.measure_column(plan, measure): "1" if "count" in measure else to_sql(parse(measure["sum"], live["columns"])) for measure in live["measures"]}
    return by, sums


def columns(plan):
    """The columns that gold can be seen by: the ones of the events, and the ones of the table joined to them."""
    live = plan["live"]
    joined = plan["tables"][live["join"]["table"]]["columns"] if live["join"] else {}
    return {**joined, **live["columns"]}


def py(value):
    return repr(value) if value is None or isinstance(value, bool) else json.dumps(value, ensure_ascii=False)


def text(plan):
    live = plan["live"]
    if plan["language"] == "es":
        return "\n".join([
            f"{'Recoge de bronze lo que deja ahí el Eventstream ' + live['stream'] + ': ' if door.used(live) else 'Recoge los ficheros que llegan a Files/landing/live: ' + ('los guarda tal cual en bronze, ' if live['raw'] else '')}los limpia en silver y suma en gold tramos de {live['window']} minutos.", "",
            "- minutes = 0: se pone al día con lo que ha llegado y se apaga. Con un número, se queda encendido esos minutos y se apaga solo, o antes si no llega nada en los minutos de idle.",
            f"- Lo que llega con más de {live['late']} minutos de retraso puede encontrar su tramo cerrado: queda en silver y no se suma en gold.",
            "- full = True: hace otra vez silver y gold con todo lo que ha llegado.",
            "- Cada consulta apunta hasta dónde ha leído en su punto de control (checkpoint), en Files/checkpoints/live. No lo borres: volvería a leer todo."])
    return "\n".join([
        f"{'Takes from bronze what the Eventstream ' + live['stream'] + ' leaves there: ' if door.used(live) else 'Takes the files that arrive to Files/landing/live: ' + ('it keeps them as they came in bronze, ' if live['raw'] else '')}cleans them in silver and adds up windows of {live['window']} minutes in gold.", "",
        "- minutes = 0: it catches up with what has arrived and switches itself off. With a number, it stays on for that many minutes and then switches itself off, or sooner if nothing arrives in the minutes of idle.",
        f"- What arrives more than {live['late']} minutes late can find its window closed: it stays in silver and is not added up in gold.",
        "- full = True: makes silver and gold again with everything that has arrived.",
        "- Each query notes how far it has read in its checkpoint, in Files/checkpoints/live. Do not delete it: it would read everything again."])


def notebook(plan):
    live, layers = plan["live"], plan["layers"]
    by, sums = gold_columns(plan)
    kinds, (start, end) = columns(plan), words(plan)
    gold_types = {start: "timestamp", end: "timestamp", **{name: SPARK_TYPES[kinds[name]["type"]] for name in live["by"]},
                  **{definitions.measure_column(plan, measure): sum_type(live, measure) for measure in live["measures"]}, "_events": "bigint"}
    lookup = "None"
    if live["join"]:
        join = live["join"]
        lookup = f'{{"path": f"{{base}}/Tables/{layers["silver"]}/{join["table"]}", "main_column": {py(join["main_column"])}, "lookup_column": {py(join["lookup_column"])}, "columns": {py([name for name in live["by"] if name not in live["columns"]])}}}'
    specs = {name: {field: value for field, value in details.items() if field in ("type", "decimal", "format")} for name, details in live["columns"].items()}
    config = "\n".join([
        f"RAW = {live['raw']}  # True: what arrives is kept as it came in bronze before cleaning it",
        f"BY_EVENTSTREAM = {door.used(live)}  # True: an Eventstream writes bronze. False: this notebook does, from the files that arrive",
        f'BRONZE_TABLE, SILVER_TABLE, GOLD_TABLE = f"{{base}}/Tables/{layers["bronze"]}/{live["table"]}", f"{{base}}/Tables/{layers["silver"]}/{live["table"]}", f"{{base}}/Tables/{layers["gold"]}/{live["gold"]}"',
        f"KEY, TIME = {py(live['key'])}, {py(live['time'])}",
        f"WINDOW, LATE, EVERY = {live['window']}, {live['late']}, {live['every']}  # minutes of each window, minutes that a late event is waited for, seconds between one look and the next",
        "RENAMES = " + py({details["original"]: name for name, details in live["columns"].items()}),
        "COLUMNS = {\n" + "\n".join(f"    {py(name)}: {py(spec)}," for name, spec in specs.items()) + "\n}",
        "TYPES = " + py({name: SPARK_TYPES[details["type"]] for name, details in live["columns"].items()}),
        'MARK_NAMES = ["_source", "_arrived_at"]',
        f"START, END = {py(start)}, {py(end)}",
        "BY = " + py(by),
        "SUMS = " + py(sums),
        "GROUPS = [START, END, *BY]",
        "GOLD_TYPES = " + py(gold_types),
        f"LOOKUP = {lookup}",
    ])
    cells = [config, changes.READS, *([named_cell({"tables": {live["table"]: live}})] if named_cell({"tables": {live["table"]: live}}) else []), STREAMS, RUN, COUNT]
    return definitions.notebook(plan, "live", cells, text(plan), "\nminutes = 0  # 0: catch up and switch off. Above 0: stay on for that many minutes\nidle = 5  # and switch off sooner if nothing arrives in these minutes\nfull = False  # True: make silver and gold again with everything that has arrived")


def sum_type(live, measure):
    """The type that Spark gives to a total: whole numbers stay whole, unless something divides or has decimals."""
    if "count" in measure:
        return "bigint"
    tree = parse(measure["sum"], live["columns"])
    whole = all(live["columns"][node.id]["type"] == "integer" if isinstance(node, ast.Name) else isinstance(node.value, int) if isinstance(node, ast.Constant) else not isinstance(node, ast.Div)
                for node in ast.walk(tree) if isinstance(node, (ast.Name, ast.Constant, ast.Div)))
    return "bigint" if whole else "double"
