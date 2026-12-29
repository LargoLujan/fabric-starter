"""Build a small data project in Microsoft Fabric from a plan, one layer at a time.

  build.py check [--workspace "My workspace"]          what is missing on this computer, and what could be the destination (changes nothing)
  build.py look "sales.csv" "products.xlsx"            what the data looks like (changes nothing)
  build.py connections --search "sales" "sql"          the connections you can use that have these words (changes nothing)
  build.py connection-types --search "sql"             what each type of connection asks for (changes nothing)
  build.py connect FOLDER --name "Shop" --type Web --fields "url=https://..." [--sign-in Anonymous|Basic|OAuth2|...]
                                                       create a connection, or say how the person creates it in Fabric
  build.py look --connection "Shop" --workspace "My workspace" ["dbo.sales" ...]
                                                       what there is behind a connection (a temporary notebook looks at it)
  build.py route [--lang en|es] [--needs fresh=day change=fix who=report code=yes]
                                                       the questions about what they need or, with their answers, the map of the project (changes nothing)
  build.py draft FOLDER --project "Coffee" --workspace "My workspace" --from "sales.csv" "products.csv"
                 [--connection "Shop"] [--to lakehouse|warehouse|sqldatabase|Name.Lakehouse|Name.Warehouse|Name.SQLDatabase]
                 [--load notebook|copy] [--lang en|es] [--total "Sales=units * price" "Orders=count"]
                 [--needs fresh=day change=fix ...]
                 [--by date product] [--time day|month]   write a proposal in FOLDER/plan.json (local only)
                 [--focus online] [--kpi sales conversion] [--target "conversion=3%"] [--column "visits=sessions"]
                                                       the same, with the approach of an area: its KPIs, and a page made for them
  build.py kpis --from "sales.csv" [--lang en|es] [--focus online] [--column "visits=sessions"]
  build.py kpis FOLDER [--focus online] [--column ...]  the approaches that fit this data or, with --focus, the KPIs of one (changes nothing)
  build.py plan FOLDER                                  check plan.json and show it (changes nothing)
  build.py plan FOLDER --focus online|none [--kpi ...] [--target ...] [--column ...]
                                                       put an approach in plan.json, or take it out, and show it (local only)
  build.py bronze|silver|gold|model|report|pipeline FOLDER [--replace]
                                                       the steps, in this order. --replace: also over what somebody changed in Fabric. It saves a copy first
  build.py status FOLDER                                what exists and where (changes nothing)

--from accepts CSV, Excel, JSON and Parquet files (several that are the same table with a *: "sales_*.csv"), web addresses of a CSV, tables in Fabric written as
"workspace/lakehouse/schema/table", or the word example. With --connection, the names that look gives,
or a file that ends in .pq with a Power Query query. To delete everything there is remove.py.
Needs the Fabric CLI (fab), already signed in.
"""
import argparse
import base64
import contextlib
import datetime
import functools
import hashlib
import itertools
import json
import locale
import math
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import connections
import definitions
import route
import sources
from fabric import BUSY, api, caught, count_rows, definition, ended, fab, goes_on, in_time, is_a_part, moment, or_else, part_of, run, run_once, several, show, speak, start, stop, time_left, together, wait_for
from sources import SourceError, alike, safe_name

EXAMPLE = pathlib.Path(__file__).resolve().parents[1] / "example"
EXAMPLES = {
    "en": {"files": ["sales.csv", "products.csv"], "by": ["date", "product", "category"], "measures": [{"name": "Sales", "sum": "units * price"}, {"name": "Units", "sum": "units"}, {"name": "Sales lines", "count": True}]},
    "es": {"files": ["ventas.csv", "productos.csv"], "by": ["fecha", "producto", "categoria"], "measures": [{"name": "Ventas", "sum": "unidades * precio"}, {"name": "Unidades", "sum": "unidades"}, {"name": "Líneas de venta", "count": True}]},
}
STEPS = ["bronze", "silver", "gold", "model", "report", "pipeline"]
KINDS = {"lakehouse": "Lakehouse", "destination": None, "bronze_notebook": "Notebook", "copy_job": "CopyJob", "dataflow": "Dataflow", "silver_notebook": "Notebook", "gold_notebook": "Notebook", "pipeline": "DataPipeline", "model": "SemanticModel", "report": "Report", "care_notebook": "Notebook", "live_notebook": "Notebook", "live_stream": "Eventstream", "live_house": "Eventhouse", "live_base": "KQLDatabase", "live_queries": "KQLQueryset",
         "star_notebook": "Notebook", "star_model": "SemanticModel", "star_report": "Report", "paper": "PaginatedReport"}
LIVE = {"live_notebook": "notebook", "live_stream": "stream", "live_house": "house", "live_base": "house", "live_queries": "queries"}  # the items of the live data, and the part of state["live"] with the name of each one
MORE = {"star_notebook": ("star", "notebook"), "star_model": ("star", "model"), "star_report": ("star", "report"), "paper": ("paper", "name")}  # the items of the model in a star and of the report to print, and where state.json has the name of each one
READS = {"report": "model", "star_report": "star_model"}  # the model that each report reads
BY_API = ("PaginatedReport",)  # fab does not know how to make, read or delete these items: it is done with the API
LINKS = {"Lakehouse": "lakehouses/{}", "Warehouse": "warehouses/{}", "SQLDatabase": "sqldatabases/{}", "Notebook": "synapsenotebooks/{}", "DataPipeline": "pipelines/{}", "CopyJob": "copyjobs/{}", "Dataflow": "dataflows-gen2/{}", "SemanticModel": "datasets/{}/details", "Report": "reports/{}", "Eventstream": "eventstreams/{}", "Eventhouse": "eventhouses/{}", "KQLDatabase": "databases/{}", "KQLQueryset": "queryworkbenches/{}", "PaginatedReport": "rdlreports/{}"}
DESTINATIONS = {"lakehouse": "Lakehouse", "warehouse": "Warehouse", "sqldatabase": "SQLDatabase"}
LOADS = {"notebook": "bronze_notebook", "copy": None, "copyjob": "copy_job", "dataflow": "dataflow"}  # the ways of bringing the data, and the item that each one needs. A copy is part of the pipeline
FILES = {"Notebook": ["notebook-content.py"], "DataPipeline": ["pipeline-content.json"], "CopyJob": ["copyjob-content.json"], "Dataflow": ["mashup.pq", "queryMetadata.json"], "SemanticModel": [], "Report": [], "PaginatedReport": []}  # what is read again from Fabric, to see what somebody changed there. Empty: every file
FABRICS = (".platform", "definition.pbir", "diagramLayout.json", "semanticModelDiagramLayout.json")  # of those, the ones that Fabric writes in its own way, or by itself: they say nothing of what a person did
BASE_THEME = "StaticResources/SharedResources/BaseThemes/"  # and the colors of Microsoft, which it adds to a report that has other ones the first time that somebody opens it
TAGS = r"[ \t]*(?:(?:sourceL|l)ineageTag:|changedProperty\b|annotation (?:(?:__)?PBI_|SummarizationSetBy\b)|sourceQueryCulture:|dataAccessOptions\b|legacyRedirects\b|returnErrorValuesAsNull\b)"  # and in the files of a model, the lines that it writes by itself, or that this guide writes for its page: they say nothing of what a person did either
LITTER = ("desktop.ini", "Thumbs.db", ".DS_Store")  # what Windows and macOS leave in a folder that somebody opens
JOBS = {"CopyJob": "Execute", "Dataflow": "Refresh"}  # the items that the Fabric CLI does not know how to run, and the name that their run has in the API
WAITING = ("NotStarted", "InProgress")
SECOND = {"copyjob": "CopyJob", "dataflow": "Lakehouse"}  # the type of the other connection that they need, and it has the sign-in of the person
RECENT = 5  # seconds: the oldest answer that says if a name is free, just before making an item with it
NOT_YET = "Fabric does not let the model see its new table yet. It can take some minutes. Waiting..."
COPY_TAKES = 480  # seconds since the model is written: the longest that it waits for the copy of a warehouse or a database, which is what a model reads
UNSEEN = "tables either do not exist or access was denied"  # what Fabric says of a table that has just been made, until it lets a model see it. Seen: up to four minutes
ONE_NOTEBOOK = "It takes between one and two minutes, and longer if Fabric is busy..."  # measured: between 23 and 76 seconds of its own, and between 78 and 95 until its numbers are here
CODES = re.compile(r"(id|cod|code|codigo|number|numero|no)_.*|.*_(id|cod|code|codigo|number|numero|no)|id|code|codigo")  # columns that say which row it is, and are not something to add up
DELTA_TYPES = {"byte": "integer", "short": "integer", "integer": "integer", "long": "integer", "float": "decimal", "double": "decimal", "date": "date", "timestamp": "datetime", "timestamp_ntz": "datetime"}


# ---------------------------------------------------------------- the plan

GUID = r"[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}"


def from_fabric(path, what):
    """One thing that the Fabric API knows, or a clear stop if it is not there."""
    code, text = run("api", "-A", "fabric", path)
    try:
        answer = json.loads(text)
    except ValueError:
        answer = {}
    if code or answer.get("status_code", 500) >= 400:
        stop(f"there is no {what}, or you cannot open it.")
    return answer["text"]


def workspace_name(text):
    """The name of a workspace, also from its id or from the address of one of its pages: what people copy from the browser."""
    text = (text or "").strip()
    found = re.search(rf"/groups/({GUID})", text) or re.fullmatch(f"({GUID})", text)
    return from_fabric(f"workspaces/{found.group(1)}", f"workspace with the id {found.group(1)}")["displayName"] if found else text


def inside(path):
    """What there is in a folder of Fabric, one name for each line. Nothing if it cannot be read."""
    code, text = run("ls", path)
    return [line.strip() for line in text.split("\n") if line.strip()] if not code else []


def fabric_table(address):
    parts = [part.strip() for part in address.split("/")]
    if len(parts) not in (3, 4) or not all(parts):
        raise SourceError(f"'{address}' is not a file. For a table in Fabric write: workspace/lakehouse/schema/table, or workspace/lakehouse/table if it has no schemas. Names or ids, both work")
    workspace = workspace_name(parts[0])
    code, workspace_id = run("get", f"{workspace}.Workspace", "-q", "id")
    if code:
        stop(f"there is no workspace called '{workspace}', or you cannot open it. Write its name as Fabric shows it, or its id: the code after /groups/ in the address of any of its pages.")
    lakehouse = parts[1]
    if re.fullmatch(GUID, lakehouse):
        item = from_fabric(f"workspaces/{workspace_id}/items/{lakehouse}", f"item with the id {lakehouse} in {workspace}")
        if item["type"] != "Lakehouse":
            stop(f"{item['displayName']} is a {item['type']}, not a lakehouse. Here the data can come from a table of a lakehouse.")
        lakehouse = item["displayName"]
    code, lakehouse_id = run("get", f"{workspace}.Workspace/{lakehouse}.Lakehouse", "-q", "id")
    if code:
        there = [item.rsplit(".", 1)[0] for item in inside(f"{workspace}.Workspace") if item.endswith(".Lakehouse")]
        stop(f"there is no lakehouse called '{lakehouse}' in {workspace}. The lakehouses there: {', '.join(there[:40]) or 'none'}")
    table = "/".join(parts[2:])
    return {"lakehouse": f"{workspace}.Workspace/{lakehouse}.Lakehouse", "workspace_id": workspace_id, "lakehouse_id": lakehouse_id, "table": table,
            "address": f"{workspace}/{lakehouse}/{table}", "path": f"abfss://{workspace_id}@onelake.dfs.fabric.microsoft.com/{lakehouse_id}/Tables/{table}"}


def where_is(source):
    """The table is not there: where there is one with that name, or else what there is."""
    name = source["table"].split("/")[-1]
    found = inside(f"{source['lakehouse']}/Tables")
    places = [entry for entry in found if entry.lower() == name.lower()]  # a lakehouse without schemas
    if not places:  # with schemas: the table could be in another one
        places = [f"{folder}/{table}" for folder in found[:20] for table in inside(f"{source['lakehouse']}/Tables/{folder}") if table.lower() == name.lower()]
    where = source["address"].rsplit("/", len(source["table"].split("/")))[0]
    if places:
        stop(f"there is no table {source['table']} in {where}, but there is one called {name} in: {', '.join(places)}. Write it like that, after the lakehouse.")
    schema = source["table"].split("/")[0] if "/" in source["table"] else None
    tables = inside(f"{source['lakehouse']}/Tables/{schema}") if schema in found else []
    stop(f"there is no table {source['table']} in {where}. In its Tables there is: {', '.join(found[:40]) or 'nothing'}" + (f". In {schema}: {', '.join(tables[:40])}" if tables else ""))


def pointer(main, name, other):
    """The column of the main table that says which row of the other table goes with each row: the same name as the key of the
    other table, or a name made of both, like product_id or id_producto for the key id of products,
    or only the name of the table, like cliente for the key id of clientes, when both are whole numbers. Never the key of the main table."""
    key, kind = other["key"][0], other["columns"][other["key"][0]]["type"]
    stems = {name, name[:-1] if name.endswith("s") else name, name[:-2] if name.endswith("es") else name, name[:-3] + "y" if name.endswith("ies") else name}
    names = [key, *(f"{stem}_{key}" for stem in sorted(stems)), *(f"{key}_{stem}" for stem in sorted(stems)), *(sorted(stems) if kind == "integer" else [])]
    return next((column for column in names if column in main["columns"] and column not in main["key"] and main["columns"][column]["type"] == kind), None)


def singular(word, lang):
    """The name of one row of a table, with simple rules: categorias -> categoria, ciudades -> ciudad, categories -> category.
    If one is wrong, the person sees it in the plan and changes it."""
    if word.endswith(("is", "us", "ss")):  # pais, status, address: already one
        return word
    if lang == "es":
        if word.endswith("es") and len(word) > 4 and word[-3] in "dlnrjsz":
            return word[:-2]
        return word[:-1] if word.endswith("s") and len(word) > 3 else word
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith(("sses", "shes", "ches", "xes", "zes")):
        return word[:-2]
    return word[:-1] if word.endswith("s") and len(word) > 3 else word


def row_name(table, joins, lang):
    """The singular of a table: the one that its join already uses, if it does (categoria_id for categorias), or the rules."""
    for join in joins:
        if join["table"] == table:
            column, key = join["main_column"], join["lookup_column"]
            for stem in (column[:-len(key) - 1] if column.endswith("_" + key) else "", column[len(key) + 1:] if column.startswith(key + "_") else ""):
                if stem and table.startswith(stem):
                    return stem
    return singular(table, lang)


def repeated(tables, facts, main, joins, lang):
    """A column with the same name in several of the joined tables (name in products and in categories) gets in each one the
    name of its table: nombre_producto and nombre_categoria in Spanish, product_name and category_name in English. So all can be
    used, and none is taken for another. Keys and the columns that join two tables keep their name.
    It gives back the new names, and what each old name means now: the column of the first table that had it."""
    order = [main, *(join["table"] for join in joins)]
    lookup = {join["table"]: join["lookup_column"] for join in joins}
    fixed = {name: {*tables[name]["key"], *(join["main_column"] for join in joins if join.get("from", main) == name)} for name in order}
    present = {name: [column for column in tables[name]["columns"] if column != lookup.get(name)] for name in order}  # the key of a joined table is not in the joined rows
    taken = {column for table in tables.values() for column in table["columns"]}
    renamed, owner = {}, {}
    for name in order:
        for column in present[name]:
            owner.setdefault(column, name)
            if column in fixed[name] or sum(column in present[other] for other in order) < 2:
                continue
            row = row_name(name, joins, lang)
            new = f"{column}_{row}" if lang == "es" else f"{row}_{column}"
            if new not in taken:
                renamed[(name, column)] = new
                taken.add(new)
    for name in order:
        names = {column: renamed.get((name, column), column) for column in tables[name]["columns"]}
        tables[name]["columns"] = {names[column]: details for column, details in tables[name]["columns"].items()}
        facts[name]["columns"] = {names.get(column, column): details for column, details in facts[name]["columns"].items()}
    return renamed, {column: renamed[(name, column)] for column, name in owner.items() if (name, column) in renamed}


def month_apart(tables, facts, main, joins, first, lang):
    """A column of a file called like the one that gold makes for the month of its dates (Mes, Month) gets another name in the plan, mes_1, and keeps its own as original.
    Its label says which one it is, so that the report does not show two that are called the same. It adds to first what the old name means now, and gives back what it did."""
    texts, done = definitions.TEXTS[lang], []
    if not any(column["type"] in ("date", "datetime") for table in tables.values() for column in table["columns"].values()):
        return done  # without dates, gold makes no month
    word, taken = texts["month"], {column for table in tables.values() for column in table["columns"]}
    for name in dict.fromkeys([main, *(join["table"] for join in joins), *tables]):
        if word not in tables[name]["columns"]:
            continue
        new = next(f"{word}_{number}" for number in itertools.count(1) if f"{word}_{number}" not in taken)
        taken.add(new)
        other = lambda column: new if column == word else column
        for table in (tables[name], facts[name]):
            table["columns"] = {other(column): details for column, details in table["columns"].items()}
            table["key"] = [other(column) for column in table["key"]]
        for join in joins:
            if join.get("from", main) == name:
                join["main_column"] = other(join["main_column"])
            if join["table"] == name:
                join["lookup_column"] = other(join["lookup_column"])
        details = tables[name]["columns"][new]
        details["label"] = texts["from_date" if details["type"] in ("date", "datetime") else "from_file"].format(details["original"])
        first.setdefault(word, new)
        done.append((name, new))
    return done


def file_name(path):
    """The name of a table that comes from a file or from several: ventas_*.csv is ventas; *.csv, the name of its folder."""
    parts = (path.split("?")[0] if re.match(r"https?://", path) else path).replace("\\", "/").rstrip("/").split("/")
    return re.sub(r"[*?\[\]]", "", parts[-1].rsplit(".", 1)[0]).strip("_- ") or (parts[-2] if len(parts) > 1 else "data")


def kind_of(origin):
    if re.match(r"https?://", origin):
        return "web"
    return "file" if pathlib.Path(origin).suffix or pathlib.Path(origin).exists() else "fabric"


def destination(text):
    """'warehouse' is a new one. 'Sales.Warehouse' is one that already exists."""
    name, _, kind = text.rpartition(".")
    if kind.lower() not in DESTINATIONS:
        stop("write the destination as lakehouse, warehouse or sqldatabase. For one that already exists, its name and its type: Name.Lakehouse, Name.Warehouse or Name.SQLDatabase.")
    return {"type": DESTINATIONS[kind.lower()], "existing": name or None}


def look(origin):
    """The same facts for a file, a web address and a table in Fabric."""
    if kind_of(origin) != "fabric":
        return sources.look(origin)
    source = fabric_table(origin)
    code, answer = run("table", "schema", f"{source['lakehouse']}/Tables/{source['table']}", "--output_format", "json")
    if code or "{" not in answer:
        where_is(source) if "NotFound" in answer or "could not be found" in answer else stop(f"fab table failed.\n{answer[-1200:]}")
    fields = json.loads(answer[answer.index("{"):])["result"]["data"]
    columns = {}
    for field in fields:
        kind = field["type"] if isinstance(field["type"], str) else "complex"
        kind = "decimal" if kind.startswith("decimal") else DELTA_TYPES.get(kind, "text")
        columns[safe_name(field["name"])] = {"type": kind, "original": field["name"], "notes": []}
    return {"origin": source["address"], "rows": count_rows(source["lakehouse"], source["table"]), "repeated": None, "key": [], "columns": columns}


def look_behind(workspace, name, addresses):
    """The same facts for tables behind a connection. Where there is still something to choose, the list of what there is."""
    connection = connections.find(name)
    print("Connection:", connections.describe(connection))
    found = connections.look(workspace, connection, addresses or [""])
    for address, answer in found.items():
        if "inside" in answer:
            print(f"\n{address or connection['displayName']}: {answer['how_many']} to choose from. Look again with the ones you want" + (f", with '{address.rstrip('/')}/' before" if address else "") + (". These are the first 300: ask for the name of theirs" if answer["how_many"] > 300 else ""))
            print("\n".join(f"  {label}" for label in answer["inside"][:300]))
        else:
            print_look({"origin": address or answer["name"], **answer["facts"]})
            opens = connections.table_of(connection, answer["query"])
            print("  Ways to bring it: a notebook" + (", a Dataflow Gen2, a Copy job, a copy in a pipeline" if isinstance(opens, dict) else f", a Dataflow Gen2. Not with a Copy job or a copy: {opens}"))
    return connection, found


def print_look(facts):
    repeated = "" if facts["repeated"] is None else f", {facts['repeated']} repeated" + (f", {facts['blank']} blank" if facts["blank"] else "")
    rows = "rows not counted yet" if facts["rows"] is None else several(facts["rows"], "row")  # a table in Fabric with a long log is not counted from here
    print(f"\n{facts['origin']}: {rows}{repeated}. Key: {', '.join(facts['key']) or 'ASK: which column identifies each row?'}")
    if facts.get("files"):
        print(f"  {len(facts['files'])} files with the same columns, read one after the other as one table: {', '.join(facts['files'][:20])}{' ...' if len(facts['files']) > 20 else ''}")
    if said := sources.left_out(facts):
        print("  " + said)
    for name, column in facts["columns"].items():
        notes = [f"{column[field]} {field.replace('_', ' ')}" for field in ("different", "empty", "not_readable") if column.get(field)] + column["notes"]
        print(f"  {name} ({column['original']}): {column['type']}{', ' if notes else ''}{', '.join(notes)}")
    if facts.get("sample"):
        print(f"  The counts of each column are from the first {facts['sample']} rows")
    for note in facts.get("notes", []):
        print("  " + note)
    if facts.get("left_out"):
        print(f"  Left out, because they keep other tables or files inside: {', '.join(facts['left_out'])}")


def is_new(plan):
    """Whether the gold table goes to a warehouse or a database that this project creates."""
    return plan["destination"]["type"] != "Lakehouse" and not plan["destination"]["existing"]


def needs_of(answers):
    try:
        return route.read(answers)
    except ValueError as error:
        stop(str(error))


def draft(args):
    """A whole plan with a proposal for everything, so that the person corrects instead of starting from nothing."""
    folder = pathlib.Path(args.folder)
    if (folder / "state.json").exists():
        stop(f"{folder} already has a project. Use another folder, or see it with status.")
    if tests_of(folder):
        stop(f"{folder} has the plan of a copy in Production, which is the one of its project in Tests. Nothing was changed. For another project, use another folder.")
    if (folder / "plan.json").exists() and not args.again:
        stop(f"{folder} already has a plan, and nothing of it is in Fabric. Nothing was changed. If it is the plan of this same conversation, and it "
             "has to be made again, do the same with --again. If it is of another day, ask them first: to go on with it, see it with plan. For a new project, use another folder.")
    needs = needs_of(args.needs)
    if needs["code"] == "no" and args.load in (None, "notebook") and not any(kind_of(origin) == "web" for origin in args.origin if origin != "example"):
        stop("they said without code, and a notebook is code. Say the way with --load: copy (from files and tables in Fabric), copyjob or dataflow. 'How to bring it' says which ones fit the source. Only if they have changed their mind, after you told them why, write code=yes.")
    if args.focus == "none":
        args.focus = None
    if not args.focus and (args.kpi or args.target or args.column):
        stop("--kpi, --target and --column are of an approach: say which one with --focus.")
    plan, facts, renamed, apart = proposed(args, needs, totals=not args.focus)  # an approach knows which totals and groups it needs. Beside them, the ones that nobody asked for would only be in the way
    doubts = []
    if args.focus:
        import focus
        import focus_plan
        doubts = focus_plan.choose(plan, args.focus, args.kpi, args.target, args.column, focus.rows_of(plan))
        if not args.time and (day := focus.day_of(plan)):
            plan["gold"]["time"] = "month" if next(found["columns"][day].get("different", 1000) for found in facts.values() if day in found["columns"]) > 100 else "day"
        if not plan["gold"]["by"]:
            stop("this data has no date and no groups to see the numbers by. Say at least one column with --by.")
    definitions.write(folder / "plan.json", plan)
    print()
    show(plan_written_in=folder / "plan.json")
    asks = []
    for name, found in facts.items():
        asks += [f"in {name}, {note[5:]}" for note in found.get("notes", []) if note.startswith("ASK")]  # the other notes were said when the source was looked at
        if not found["key"] and not any("is it the key" in note for column in found["columns"].values() for note in column["notes"]):
            asks.append(f"in {name}, which column cannot repeat? Put it in its key in plan.json, or leave it empty if only identical rows are repeated")
        asks += [f"in {name}, column {column}: {note[5:]}" for column, details in found["columns"].items() for note in details["notes"] if note.startswith("ASK")]
    asks += doubts
    print_plan(plan, bool(asks))
    for column in dict.fromkeys(column for _, column in renamed):
        print(f"NOTE: {column} is in more than one table, so it has the name of its table: "
              + ", ".join(f"{new_name} in {name}" for (name, old), new_name in renamed.items() if old == column) + ". Say it to the person")
    for name, new in apart:
        details = plan["tables"][name]["columns"][new]
        print(f"NOTE: {name} has a column called {details['original']}, and gold makes its own with that name for the month of the date. In the plan it is {new}, and in the report {details['label']}. Say it to the person")
    for ask in asks:
        print(f"ASK before anything else: {ask}")


def proposed(args, needs, say=True, totals=True):
    """What there is in the data, and a plan with a proposal for everything: (plan, what was seen in each table, the columns that changed their name, the ones that are called as one that gold makes).
    say: it also prints what each table looks like. totals: it also proposes some, and groups to see them by."""
    args.to, args.load = args.to or route.DESTINATION[needs["who"]], args.load or "notebook"
    example = EXAMPLES[args.lang] if args.origin == ["example"] else None
    origins = [str(EXAMPLE / args.lang / file) for file in example["files"]] if example else args.origin
    behind = {}
    if args.connection:
        connection, behind = look_behind(args.workspace, args.connection, origins)
        if pending := [address for address, answer in behind.items() if "inside" in answer]:
            stop(f"choose a table inside {', '.join(pending)}.")
    kinds = {"connection" if behind else kind_of(origin) for origin in origins}
    if len(kinds) > 1:
        stop("all the data has to come from the same kind of place: files, web addresses or tables in Fabric.")
    source = kinds.pop()
    tables, facts = {}, {}
    for origin in origins:
        path, _, sheet = origin.partition("#")
        found = behind[origin]["facts"] if behind else look(origin)
        name = safe_name(behind[origin]["name"] if behind else sheet or file_name(path))
        if name in tables:
            stop(f"two of the origins are called '{name}'. Rename one.")
        facts[name] = found
        tables[name] = {"from": str(pathlib.Path(origin).resolve()) if source == "file" else found["origin"] if source == "fabric" else origin, "key": found["key"], "required": [],
                        "columns": {column: {field: details[field] for field in ("original", "type", "decimal", "format") if field in details} for column, details in found["columns"].items()}}
        if behind:
            tables[name]["query"] = behind[origin]["query"]
            if args.load in ("copy", "copyjob"):
                tables[name]["opens"] = connections.table_of(connection, behind[origin]["query"])
            if behind[origin].get("web"):  # the parts of the address: the guide for new data asks with them only for what is new
                tables[name]["web"] = behind[origin]["web"]
        elif say:
            print_look(found)
    main = max(tables, key=lambda name: facts[name]["rows"] or 0)
    columns, joins, reached = tables[main]["columns"], [], [main]
    for start in reached:  # it grows while it is read: a table joined to the main one can point to another one, like sales → products → categories
        for name, table in tables.items():
            if name not in reached and len(table["key"]) == 1 and (column := pointer(tables[start], name, table)):
                joins.append({"table": name, **({} if start == main else {"from": start}), "main_column": column, "lookup_column": table["key"][0]})
                reached.append(name)
    renamed, first = repeated(tables, facts, main, joins, args.lang)
    apart = month_apart(tables, facts, main, joins, first, args.lang)
    columns = tables[main]["columns"]
    if args.by:  # an old name is the column of the first table that had it, as before
        args.by = [first.get(name, name) for name in args.by]
    prefix = safe_name(args.project)
    plan = {
        "project": args.project, "language": args.lang, "workspace": args.workspace, "source": source, "load": args.load, "destination": destination(args.to), **({"needs": needs} if args.needs else {}),
        "names": {"lakehouse": f"{prefix}_data", "bronze_notebook": f"{prefix}_1_bronze", "silver_notebook": f"{prefix}_2_silver", "gold_notebook": f"{prefix}_3_gold", "model": f"{prefix}_model", "report": f"{prefix}_report", "pipeline": f"{prefix}_pipeline"},
        "layers": {"bronze": "bronze", "silver": "silver", "gold": "gold"}, "tables": tables,
        "gold": {"table": f"{main}_{definitions.TEXTS[args.lang]['summary']}", "main": main, "joins": joins, "by": [], "time": "day", "measures": []},
    }
    if behind:
        plan["connection"] = {"id": connection["id"], "name": connection["displayName"], "type": connection["connectionDetails"]["type"], "path": connection["connectionDetails"].get("path") or "", **({"gateway": connection["gatewayId"]} if "Gateway" in connection.get("connectivityType", "") else {})}  # the ones in the cloud have a gatewayId too, and it is not a gateway of theirs
    if args.load != "notebook":
        plan["names"] = {kind: name for kind, name in plan["names"].items() if kind != "bronze_notebook"}
    if args.load in SECOND:
        plan["names"][LOADS[args.load]] = f"{prefix}_1_{args.load}"
        plan["second_connection"] = second_connection(args.second, args.load) if args.second else None
    if is_new(plan):
        plan["names"]["destination"] = f"{prefix}_{'warehouse' if plan['destination']['type'] == 'Warehouse' else 'database'}"
    if example:
        plan["gold"] |= {"by": [*example["by"]], "measures": [*example["measures"]]}
    elif totals:
        linked = {join["main_column"] for join in joins} | {join["lookup_column"] for join in joins} | set(tables[main]["key"])
        every = {name: facts[table]["columns"][name] for table in [main, *(join["table"] for join in joins)] for name in tables[table]["columns"]}
        dates = [name for name, column in every.items() if column["type"] in ("date", "datetime")][:1]
        groups = [name for name, column in every.items() if column["type"] == "text" and name not in linked and 1 < column.get("different", 2) <= 50 and column.get("empty", 0) <= (facts[main]["rows"] or 0) * 0.2][:2]
        numbers = [name for name, column in columns.items() if column["type"] in ("integer", "decimal") and name not in linked and (main, name) not in apart and not CODES.fullmatch(name)][:2]
        days = every[dates[0]].get("different", 1000) if dates else 0
        plan["gold"] |= {"by": dates + groups, "time": "month" if days > 100 else "day", "measures": [{"name": definitions.label(plan, name), "sum": name} for name in numbers] + [{"name": definitions.TEXTS[args.lang]["rows"], "count": True}]}
    if args.total:
        totals = [[part.strip() for part in total.split("=", 1)] for total in args.total]
        if any(len(total) != 2 for total in totals):
            stop('write each total as "Name=calculation", for example "Sales=units * price" or "Orders=count".')
        totals = [[name, sum_ if sum_ == "count" else sources.renamed(sum_, first)] for name, sum_ in totals]
        plan["gold"]["measures"] = [{"name": name, "count": True} if sum_ == "count" else {"name": name, "sum": sum_} for name, sum_ in totals]
    plan["gold"] |= {field: value for field, value in (("by", args.by), ("time", args.time)) if value}
    for measure in plan["gold"]["measures"]:  # a row without the number to add up is of no use. A gap in any other column is not a reason to lose a row
        if "sum" in measure:
            for column in sources.numbers_in(measure["sum"], sources.all_columns(plan)):
                if column in columns and column not in tables[main]["required"] and 0 < facts[main]["columns"][column].get("empty", 0) <= (facts[main]["rows"] or 0) * 0.05:
                    tables[main]["required"].append(column)
    return plan, facts, renamed, apart


def validate(plan):
    """Everything that can be wrong in a plan, said before anything is created."""
    problems, names, gold = [], plan["names"], plan["gold"]
    simple = re.compile(r"[A-Za-z][A-Za-z0-9_]{0,99}")

    def need(condition, problem):
        if not condition:
            problems.append(problem)
        return condition

    need(plan["source"] in ("file", "web", "fabric", "connection"), "source has to be file, web, fabric or connection.")
    for name, value in plan.get("needs", {}).items():
        need(name in route.QUESTIONS and value in [option["id"] for option in route.QUESTIONS[name]["options"]], f"needs.{name} cannot be '{value}'. Run route to see the answers.")
    need(plan["load"] in LOADS, f"load has to be one of: {', '.join(LOADS)}.")
    need(plan["language"] in definitions.TEXTS, "language has to be en or es.")
    need(plan["load"] == "notebook" or plan["source"] != "web", "From a web address, load has to be notebook.")
    need(plan["load"] != "copyjob" or needs_in(plan)["change"] == "all", "They want to load only what is new, and with a Copy job this guide cannot do it. Tell them, and ask: load = notebook (or copy, or dataflow, which read the whole table each time and still keep the good rows), or needs.change = all, and the Copy job as it is.")
    if need(plan["load"] not in SECOND or plan["source"] == "connection", "In this guide, a Copy job and a Dataflow Gen2 are for tables behind a connection. For files and for tables in Fabric, load has to be notebook or copy."):
        need(plan["load"] != "dataflow" or plan.get("second_connection"), "A Dataflow Gen2 needs a connection of type Lakehouse to write in the lakehouse: it says with whose permission. See if they have one with: connections --search Lakehouse. "
             "To create it: connect \"<project folder>\" --name \"<name>\" --type Lakehouse --sign-in OAuth2. Then: plan \"<project folder>\" --second \"<name>\".")
    if plan["load"] in ("copy", "copyjob") and plan["source"] == "connection":
        for name, table in plan["tables"].items():
            need(isinstance(table.get("opens"), dict), f"'{name}' cannot come with a copy: {table.get('opens') or 'write the plan again with draft and --again'}. It is a limit of this guide or of the copies, and a notebook can bring it: load = notebook.")
    need(plan["destination"]["type"] in DESTINATIONS.values(), f"destination.type has to be one of: {', '.join(DESTINATIONS.values())}.")
    expected = set(KINDS) - {*LIVE, "care_notebook", *MORE} - ({item for item in LOADS.values() if item} - {LOADS.get(plan["load"])}) - (set() if is_new(plan) else {"destination"})
    need(set(names) == expected, f"names has to have exactly: {', '.join(sorted(expected))}.")
    for kind, name in names.items():
        need(simple.fullmatch(name) if kind in ("lakehouse", "destination") else re.fullmatch(r"\w[\w -]{0,99}", name), f"'{name}' is not a valid name for the {kind}. Use letters, numbers and _.")
    notebooks = [name.lower() for kind, name in names.items() if kind.endswith("_notebook")]
    need(len(set(notebooks)) == len(notebooks), "The notebooks need different names.")
    layers = list(plan["layers"].values())
    need(len({layer.lower() for layer in layers}) == 3, "The three layers need different names.")
    if plan.get("style"):
        import style
        problems.extend(style.wrong(plan["style"]))
    for name in [*layers, *plan["tables"], gold["table"]]:
        need(simple.fullmatch(name), f"'{name}' is not a valid name for a layer or a table. Use letters without accents, numbers and _.")
    for name, table in plan["tables"].items():
        for column in [*table["key"], *table["required"]]:
            need(column in table["columns"], f"The table '{name}' has no column '{column}'.")
        for column, details in table["columns"].items():
            need(details["type"] in definitions.TYPES, f"The type of '{column}' has to be one of: {', '.join(definitions.TYPES)}.")
            need(plan["source"] in ("fabric", "connection") and "format" not in details or details["type"] not in ("date", "datetime") or details.get("format") in sources.DATE_FORMATS, f"The format of '{column}' has to be one of: {'  '.join(sources.DATE_FORMATS)}")
            need(details.get("decimal", ".") in (".", ","), f"The decimal mark of '{column}' has to be a point or a comma.")
    if not need(gold["main"] in plan["tables"], f"gold.main has to be one of the tables: {', '.join(plan['tables'])}."):
        return problems
    if not need(all(join["table"] in plan["tables"] and join["table"] != gold["main"] for join in gold["joins"]), "Each join has to name another table of the plan."):
        return problems
    joined, owner = [gold["main"]], {column: gold["main"] for column in plan["tables"][gold["main"]]["columns"]}  # where each column of the joined rows comes from: the first table that has it
    for join in gold["joins"]:
        start, other = join.get("from", gold["main"]), plan["tables"][join["table"]]
        if not need(join["table"] not in joined, f"'{join['table']}' is joined twice. Each table can be joined only once."):
            continue
        if not need(start in joined, f"The join of '{join['table']}' comes from '{start}', which has to be {gold['main']} or a table joined before it, higher in gold.joins."):
            continue
        need(plan["tables"][start]["columns"].get(join["main_column"], {}).get("type") == other["columns"].get(join["lookup_column"], {}).get("type", "?"), f"'{start}.{join['main_column']}' and '{join['table']}.{join['lookup_column']}' have to exist and have the same type.")
        need(owner.get(join["main_column"], start) == start, f"'{join['main_column']}' is also in '{owner.get(join['main_column'])}', which comes before '{start}': the join of '{join['table']}' would use that one. Give one of them another name in its columns.")
        need(other["key"] == [join["lookup_column"]], f"The key of '{join['table']}' has to be '{join['lookup_column']}'. If not, the join would repeat rows and the totals would be wrong.")
        joined.append(join["table"])
        owner |= {column: join["table"] for column in other["columns"] if column not in owner and column != join["lookup_column"]}
    columns = sources.all_columns(plan)
    need(gold["by"], "gold.by needs at least one column to group by.")
    need(gold.get("time", "day") in ("day", "month"), "gold.time has to be day or month. It is how the report draws the dates.")
    need(gold["measures"], "gold.measures needs at least one total.")
    for name in gold["by"]:
        need(name in columns, f"gold.by has '{name}', which is not in '{gold['main']}' or in the tables joined to it.")
    for measure in gold["measures"]:
        need(re.fullmatch(r"[^\r\n\t\[\]]{1,100}", measure.get("name", "")), "The name of a total can have up to 100 characters, without [ or ].")
        if need(measure.get("name") and ("sum" in measure) != ("count" in measure), "Each measure needs a name, and either sum or count.") and "sum" in measure:
            try:
                used = sources.columns_in(measure["sum"], columns)
            except SourceError as error:
                problems.append(str(error))
                continue
            for join in gold["joins"]:
                need(join["lookup_column"] not in used or join["lookup_column"] in owner, f"'{measure['name']}' uses '{join['lookup_column']}', which only finds each row of '{join['table']}' and does not get to gold. Write '{join['main_column']}', which has the same.")
    dated = any(columns.get(name, {}).get("type") in ("date", "datetime") for name in gold["by"])
    of_time = []
    if plan.get("focus") and not problems:
        import focus
        if wrong := focus.wrong(plan):
            return wrong
        of_time = focus.time_columns(plan)
    final = [*gold["by"], *([definitions.TEXTS[plan["language"]]["month"]] if dated and plan["language"] in definitions.TEXTS else []), *of_time, *(safe_name(measure.get("name", "")) for measure in gold["measures"])]
    twice = [name for name in dict.fromkeys(final) if final.count(name) > 1]
    need(not twice, f"Two columns or totals of the gold table have the same name: {', '.join(twice)}. Give one of them another name.")
    return problems or wrong_rules(plan)


def wrong_rules(plan):
    """What cannot be in the rules of a plan: the roles of the model, with what each one sees, and what each thing is. The rest of the plan has to be right already."""
    if not (rules := plan.get("rules")):
        return []
    problems, names, groups, totals = [], {}, definitions.groups_of(plan), [measure["name"] for measure in plan["gold"]["measures"]]

    def need(condition, problem):
        if not condition:
            problems.append(problem)
        return condition

    if not need(isinstance(rules, dict) and isinstance(rules.get("roles") or [], list) and isinstance(rules.get("describe") or {}, dict), 'rules has to be {"roles": [...], "describe": {...}}, or only one of the two.'):
        return problems
    need(rules.get("export") in (None, *definitions.EXPORT), f"rules.export says if the data can be taken out of the report. It can be: {', '.join(definitions.EXPORT)}.")
    problems += wrong_list(plan, rules)
    for role in rules.get("roles") or []:
        name = role.get("name") if isinstance(role, dict) else None
        if not need(isinstance(name, str) and name.strip(), "Each role needs a name: the one of the people who are in it, such as Kitchen."):
            continue
        need(re.fullmatch(ROLE, name) and name == name.strip(), f"'{name}' cannot be the name of a role: it has to be in one line, without commas or a space at its ends, and with 100 letters at most.")
        if not need(not role.get("list"), f"The role '{name}' looks at a list of people, and that is not written here. Do it with draft --by-person."):
            continue
        need(alike(name) not in names, f"Two roles have the same name, or almost: '{names.get(alike(name))}' and '{name}'.")
        names[alike(name)] = name
        column, values, hidden = role.get("column"), role.get("values") or [], role.get("hide") or []
        if not need(isinstance(values, list) and isinstance(hidden, list), f"The role '{name}' needs its values, and what it hides, in a list: [\"...\"]."):
            continue
        if not column:
            need(not values, f"The role '{name}' has values, and not the column that they are of. To let it see everything, take them out.")
        elif need(isinstance(column, str) and column in groups, f"The role '{name}' looks at '{column}', which is not a column of gold with groups. It can be: {', '.join(groups)}.") \
                and need(values, f"The role '{name}' needs at least one value of '{column}'. To let it see everything, take the column out."):
            for value in values:
                try:
                    definitions.dax_value(groups[column], value)
                except ValueError as error:
                    problems.append(f"The role '{name}' cannot look for that in '{column}': {error}.")
        for one in hidden:
            need(isinstance(one, str) and definitions.to_hide(plan, one), f"The role '{name}' hides '{one}', which is not a total or a column of gold. It can be: {', '.join([*totals, *groups])}.")
            need(one != column or not column, f"The role '{name}' hides '{one}', and it needs it to know which rows it sees.")
    texts, known = rules.get("describe") or {}, {"items": KINDS, "columns": groups, "measures": totals}
    need(set(texts) <= {"table", *known}, f"rules.describe can have: table, {', '.join(known)}.")
    need(isinstance(texts.get("table") or "", str), "rules.describe.table has to be a text.")
    for part, there in known.items():
        if not need(isinstance(texts.get(part) or {}, dict), f"rules.describe.{part} has to have each name with its text."):
            continue
        for name, about in (texts.get(part) or {}).items():
            need(name in there, f"rules.describe.{part} has '{name}', and there is none. It can be: {', '.join(plan['names'] if part == 'items' else there)}.")
            if need(isinstance(about or "", str), f"rules.describe.{part}.{name} has to be a text.") and part == "items":
                need(len(about or "") <= 256, f"What '{name}' is has {len(about or '')} letters, and Fabric takes 256 at most.")
    return problems


def wrong_list(plan, rules):
    """What cannot be in the rule of a list of people. The accounts are in the file of the person, and nowhere else: plan.json goes in the versions, and Git never forgets."""
    people, groups = rules.get("by_person"), definitions.groups_of(plan)
    if people is None:
        return []
    if not isinstance(people, dict) or set(people) != {"column", "table", "role", "from"} or not all(isinstance(one, str) and one.strip() for one in people.values()):
        return ["rules.by_person has to have four texts, and nothing else: column, table, role and from, which is where the file is. No account goes in it. Write it with draft --by-person and --list."]
    column, table, name, by = people["column"], people["table"], people["role"], [one for one, kind in groups.items() if kind in ("text", "integer")]
    return [problem for right, problem in (
        (not rules.get("roles"), "The plan has roles and a list of people, and it can only have one of the two. Write again the one that they want, with draft."),
        (column in groups, f"The list of people looks at '{column}', which is not a column of gold with groups. It can be: {', '.join(by)}."),
        (column not in groups or column in by, f"The list of people cannot look at '{column}', because it has {'dates' if groups.get(column) in ('date', 'datetime') else 'numbers with decimals'}. " + (f"It can be: {', '.join(by)}." if by else "Make roles instead: draft --role.")),
        (re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,99}", table) and table.lower() != plan["gold"]["table"].lower(), f"'{table}' cannot be the name of the table with the list: it has to begin with a letter, have only letters without accents, numbers and _, and not be the one of gold."),
        (re.fullmatch(ROLE, name) and name == name.strip(), f"'{name}' cannot be the name of a role: it has to be in one line, without commas or a space at its ends, and with 100 letters at most."),
        ("@" not in people["from"], "The place of the list has an @, and that can be the account of somebody: plan.json goes in the versions. Move the file to another folder, or give it another name."),
        (not re.match(r"\w{2,}:/", people["from"]), "The list of people has to be a file of this computer, a CSV or an Excel, and not an address of the web.")) if not right]


ROLE = r"[^,\r\n\t]{1,100}"  # the name of a role, as Fabric takes it
BRINGS = {"en": "Brings the data as it is, with a {}", "es": "Trae los datos tal como están, con un {}"}
PLAN = {
    "en": ["PLAN: {project}, in the workspace {workspace}", "| Step | What it does | What is created, and its name |",
           "Brings the data as it is, with a notebook", "Brings the data as it is, with a copy inside a pipeline", "Cleans it: repeated rows, empty rows and the type of each column", "Joins and adds up", "Gives names to the totals, for Power BI", "One page with the totals and their charts", "Runs everything again with one button",
           "lakehouse", "notebook", "pipeline", "tables", "table", "semantic model", "report",
           "**{0}** comes from {1}. Two rows are the same one if they have the same {2}. Rows without {3} are removed.", "value in every column", "any value",
           "**{0}**: each row of {1} is joined to its row of {2}.", "**{0}** = {1}", "number of rows", "Seen by: {0}. Dates in the report: by {1}.", "day", "month",
           "{0}, through the connection {1}", {"Lakehouse": "lakehouse", "Warehouse": "warehouse", "SQLDatabase": "SQL database"}, "in the {0} `{1}`, which already exists (nothing else is touched there)"],
    "es": ["PLAN: {project}, en el área de trabajo {workspace}", "| Paso | Qué hace | Qué se crea, y cómo se llama |",
           "Trae los datos tal como están, con un cuaderno", "Trae los datos tal como están, con una copia dentro de un pipeline", "Los limpia: filas repetidas, filas vacías y el tipo de cada columna", "Une y suma", "Pone nombre a los totales, para Power BI", "Una página con los totales y sus gráficos", "Lo repite todo con un botón",
           "lakehouse", "cuaderno", "pipeline", "tablas", "tabla", "modelo semántico", "informe",
           "**{0}** viene de {1}. Dos filas son la misma si tienen igual {2}. Se quitan las filas sin {3}.", "todas las columnas", "ningún dato",
           "**{0}**: a cada fila de {1} se le une su fila de {2}.", "**{0}** = {1}", "número de filas", "Se ve por: {0}. Fechas del informe: por {1}.", "día", "mes",
           "{0}, por la conexión {1}", {"Lakehouse": "lakehouse", "Warehouse": "almacén (warehouse)", "SQLDatabase": "base de datos SQL"}, "en el {0} `{1}`, que ya existe (no se toca nada más de allí)"],
}


ASK_NEEDS = "\nNext, if they have not said yet what they need: run route --lang en|es. It prints the four questions, word for word. Do not write them from memory."
AFTER = {"en": "Its own plan, with its names, when we get there", "es": "Su propio plan, con sus nombres, al llegar a ese paso"}


def needs_in(plan):
    """What the person said that they need. A project made before this was asked has the simplest answers."""
    who = {"Warehouse": "sql", "SQLDatabase": "app"}.get(plan.get("destination", {}).get("type"), "report")  # what is built says it better than an answer, and an older project has no answers
    return {**route.DEFAULT, **plan.get("needs", {}), "who": who, "code": "yes" if plan.get("load", "notebook") == "notebook" else "no"}


def hidden_columns(plan):
    """The columns of a joined table that gold cannot use, because a table before it has one with the same name."""
    gold, hidden = plan["gold"], []
    seen = set(plan["tables"].get(gold["main"], {}).get("columns", {}))
    for join in gold["joins"]:
        columns = set(plan["tables"].get(join["table"], {}).get("columns", {})) - {join["lookup_column"]}
        hidden += [f"{join['table']}.{column}" for column in plan["tables"].get(join["table"], {}).get("columns", {}) if column in columns and column in seen]
        seen |= columns
    return hidden


def calculation(plan, measure):
    """How the plan says a total: as it is written there or, if it has a condition or dates, in words, because that is not something that everybody reads."""
    try:
        return definitions.in_words(plan, measure["sum"]) if sources.conditional(measure["sum"]) else measure["sum"]
    except SourceError:  # what is wrong in it is said below, with FIX
        return measure["sum"]


def print_plan(plan, asks=False):
    """The plan as the person will read it, in their language and with every name. asks: there are questions that go before it."""
    names, layers, gold, copied = plan["names"], plan["layers"], plan["gold"], plan["load"] == "copy"
    title, head, notebook_load, copy_load, cleaning, adding, naming, drawing, repeating, lakehouse, notebook, pipe, tables, table, semantic, page, origin, every, anything, joined, total, count, seen, day, month, through, places, inside = PLAN[plan["language"] if plan["language"] in PLAN else "en"]

    def all_tables(layer):
        return f"{tables} " + ", ".join(f"`{layers[layer]}.{name}`" for name in plan["tables"])

    piece = names.get(LOADS.get(plan["load"]) or "pipeline")
    notebook_kind = {"copyjob": "Copy job", "dataflow": "Dataflow Gen2"}.get(plan["load"], notebook)
    if plan["load"] in SECOND:
        notebook_load = BRINGS[plan["language"] if plan["language"] in BRINGS else "en"].format(notebook_kind)
    print(f"\n{title.format(**plan)}\n\n{head}\n|---|---|---|")
    print(f"| 1. Bronze | {copy_load if copied else notebook_load} | {lakehouse} `{names['lakehouse']}`, {pipe if copied else notebook_kind} `{piece}`, {all_tables('bronze')} |")
    print(f"| 2. Silver | {cleaning} | {notebook} `{names['silver_notebook']}`, {all_tables('silver')} |")
    place, existing = places.get(plan["destination"]["type"]), plan["destination"]["existing"]
    print(f"| 3. Gold | {adding}: {', '.join(measure['name'] for measure in gold['measures'])} | {notebook} `{names['gold_notebook']}`, " + (f"{place} `{names.get('destination')}`, " if is_new(plan) else "")
          + f"{table} `{layers['gold']}.{gold['table']}`" + (f" {inside.format(place, existing)}" if existing else "") + " |")
    print(f"| 4. {semantic.capitalize()} | {naming} | {semantic} `{names['model']}` |")
    if plan.get("focus"):
        import focus_plan
        drawing = focus_plan.words_in(plan)["page"]
    print(f"| 5. {page.capitalize()} | {drawing} | {page} `{names['report']}` |")
    print(f"| 6. Pipeline | {repeating} | {pipe} `{names['pipeline']}` |")
    lang = plan["language"] if plan["language"] in PLAN else "en"
    for number, piece in enumerate(route.later(needs_in(plan)), 7):
        print(f"| {number}. {piece[lang]['name']} | {piece[lang]['need']}: {piece[lang]['tech']} | {AFTER[lang]} |")
    print()
    for name, spec in plan["tables"].items():
        where = re.split(r"[\\/]", spec["from"])[-1] if plan["source"] == "file" else spec["from"]
        print("- " + origin.format(name, through.format(where, plan["connection"]["name"]) if plan["source"] == "connection" else where, " + ".join(spec["key"]) or every, (" o " if plan["language"] == "es" else " or ").join([*spec["key"], *spec["required"]]) or anything))  # a row without its key cannot be found again: it goes
    for join in gold["joins"]:
        start = join.get("from", gold["main"])
        print("- " + joined.format(join["main_column"], start, join["table"])
              + (f" ({start}.{join['main_column']} = {join['table']}.{join['lookup_column']})" if join["main_column"] != join["lookup_column"] else ""))
    for measure in gold["measures"]:
        print("- " + total.format(measure["name"], calculation(plan, measure) if "sum" in measure else count))
    by = ", ".join(gold["by"])
    dated = any(column["type"] in ("date", "datetime") for name, column in sources.all_columns(plan).items() if name in gold["by"])
    print("- " + (seen.format(by, month if gold.get("time") == "month" else day) if dated else seen.split(".")[0].format(by) + "."))
    problems = validate(plan)
    if plan.get("focus") and not problems:
        print("\n".join("- " + line for line in focus_plan.in_plan(plan)))
        if out := focus_plan.out_of_page(plan):
            print(f"NOTE: the page has no room for {', '.join(out)}. They are in the model, for other reports, and in the page that says how each number is read. Say it to the person")
    if alone := [name for name in plan["tables"] if name != gold["main"] and name not in {join["table"] for join in gold["joins"]}]:
        print(f"ASK: how is {', '.join(alone)} joined to {gold['main']}, or to a table already joined to it? Until then it is loaded but not used")
    if hidden := hidden_columns(plan):
        print(f"NOTE: gold cannot use {', '.join(hidden)}: a table before it has a column with the same name. To use one, give it another name in tables.<table>.columns, keeping its original")
    print("\n" + ("\n".join(f"FIX: {problem}" for problem in problems) or (
        "The plan is not ready yet: the questions below, with ASK, go first. Nothing has been created yet.\nNext: ask them, write each answer in plan.json, and run plan. It says when it is ready, and prints the one to show." if asks else
        "The plan is ready. Nothing has been created yet.\nNext: copy to the person the table and the lines above word for word, with every name, and ask if it is right or if they want other names.")))
    return not problems


# ---------------------------------------------------------------- the project folder

def already_here(name):
    """The projects of the current folder with this name, and where they are: in one of its folders, or in the folder itself. The names are compared as
    the pieces will have them, because two projects with the same pieces cannot be in one workspace. It looks nowhere else. A copy in Production goes after its project."""
    found = []
    for file in [pathlib.Path("plan.json"), *sorted(pathlib.Path().glob("*/plan.json"))]:
        try:
            plan = json.loads(file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(plan, dict) and "tables" in plan and safe_name(name) in [safe_name(one) for one in (str(plan.get("project")), file.parent.name) if one]:
            copy = bool(plan.get("copy_of"))
            found.append((copy, (plan.get("project") or file.parent.name, (f"the folder {file.parent}" if file.parent.name else "the current folder, which is .") + ", which is its copy in Production" * copy, file.parent)))
    return [one for _, one in sorted(found, key=lambda one: one[0])]


def tests_of(folder):
    """The folder of the project in Tests, if this one has its copy in Production: its plan.json says it. None if it is not a copy."""
    try:
        plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return pathlib.Path(os.path.normpath(folder / str(plan["copy_of"]))) if isinstance(plan, dict) and plan.get("copy_of") else None


def productions_of(folder):
    """The folders that say that they are the copy in Production of a project, which are beside its own. There has to be only one."""
    here = folder.resolve()
    return [file.parent for file in sorted(here.parent.glob("*/plan.json")) if (tests := tests_of(file.parent)) and tests.resolve() == here]


def production_of(folder):
    """The folder with the copy in Production of a project. None if it has none."""
    here, found = folder.resolve(), productions_of(folder)
    if len(found) > 1:  # somebody copied it, and the copy says the same as the good one, and has the same ids inside
        stop(f"there are {len(found)} folders that say that they are the copy in Production of {here}: {' and '.join(map(str, found))}. Only one of them can be, and this guide does not know which. Nothing was changed. "
             f"ASK them which one is the good one, and to move the rest out of {here.parent}, to any other place of this computer. Then do this again.")
    return found[0] if found else None


def example_file(path, columns, language):
    """The file of the example, in this copy of the guide, that a path of a plan is. None if it is not one of them. Each version of the guide has its own
    folder, and the one that made the plan can be gone. So the file is known by what it has inside or, if it is not there any more, by the end of its path and
    its columns. Never by its name alone: it can be the one of a file of the person."""
    parts = re.split(r"[\\/]", path)
    mine, there = EXAMPLE / language / parts[-1], pathlib.Path(path)
    if not mine.is_file():
        return None
    inside = [file.read_bytes().replace(b"\r\n", b"\n") for file in (mine, there) if file.is_file()]
    if len(inside) == 2:
        return str(mine) if inside[0] == inside[1] else None
    same = parts[-5:-1] == ["skills", "new-project", "example", language] and {column.get("original", name) for name, column in columns.items()} <= set(sources.read(str(mine))["header"])
    return str(mine) if same else None


def still_there(path, columns, language):
    """A path of a plan or, if it is of the example of another version of the guide that is gone, the same file in this one."""
    return path if pathlib.Path(path).is_file() else example_file(path, columns, language) or path


def files_of(folder):
    """The files of a piece, by their place in its folder."""
    return plain({file.relative_to(folder).as_posix(): file.read_bytes() for file in sorted(folder.rglob("*")) if file.is_file() and file.name not in LITTER})


def plain(files):
    """The same files. The line endings of a text do not count: Fabric, Git or an editor change them."""
    for name, content in files.items():
        with contextlib.suppress(UnicodeDecodeError):  # an image stays as it is
            content.decode("utf-8")
            files[name] = content.replace(b"\r\n", b"\n")
    return files


def without_people(files):
    """The same files, without the people of the roles of a model. They are put in Fabric: they are not a change of the model, and their addresses are not kept here, nor in a copy of it."""
    for name, content in files.items():
        if name.startswith("definition/roles/"):
            files[name] = re.sub(rb"\n{3,}", b"\n\n", re.sub(rb"(?m)^\tmember\b.*(\n\t\t.*)*\n?", b"", content)).rstrip() + b"\n"
    return files


def mark(target):
    """What the files of a piece are like now: changes by hand are seen by it."""
    return hashlib.sha256(b"".join(files_of(target).values())).hexdigest()


def without_tags(name, content):
    """A file of a model without what Fabric writes in it by itself, when somebody edits the model in its own page: a tag in each table, column and total, notes for that page, and a newer level,
    which never goes down again. With one total changed there are twenty lines more, and nobody wrote them."""
    if not name.endswith(".tmdl"):
        return content
    return re.sub(rb"(?m)^(\s*compatibilityLevel: )\d+", rb"\g<1>1604", re.sub(rf"(?m)^(?:[ \t]*\n)?{TAGS}.*\n?".encode("utf-8"), b"", content))


def of_fabric(name):
    """If a file of a piece is one that Fabric writes in its own way, or by itself: it says nothing of what a person did."""
    return name in FABRICS or name.startswith(BASE_THEME)


def meaning(files, type, whole=False):
    """What a piece does, here or in Fabric: a JSON is the same in any order, and so are the files. None if one of them is missing. whole: with the lines that Fabric writes by itself in a model too,
    as the versions before 0.9.0 did it."""
    names = FILES[type] or sorted(name for name in files if not of_fabric(name))
    if any(name not in files for name in names):
        return None
    return hashlib.sha256(b"".join(json.dumps(json.loads(files[name]), sort_keys=True).encode("utf-8") if name.endswith((".json", ".pbism")) else files[name] if whole else without_tags(name, files[name]) for name in names)).hexdigest()


def is_it(going, run):
    """If a run of Fabric is the one of a mark of state.json."""
    return run["id"] == going["id"] or not going["id"] and run["id"] not in going["before"]


def item_of(plan, name):
    """The item that a step makes."""
    return (LOADS[plan["load"]] or "pipeline") if name == "bronze" else f"{name}_notebook" if name in ("silver", "gold") else name


def made_of(plan, step):
    """The part of the plan that a step has in what it makes. Where the data comes from is not in it: that changes with each load."""
    if step == "silver":
        part = {name: [spec.get("key"), spec.get("required"), spec["columns"]] for name, spec in plan["tables"].items()}
    else:  # gold, the model and the report have the same totals, groups and names
        part = [plan.get("language"), plan["gold"], {name: {column: [about.get("type"), about.get("original")] for column, about in spec["columns"].items()} for name, spec in plan["tables"].items()}]
        if step == "model" and (rules := definitions.rules_in_model(plan)):
            part.append(rules)
        if step == "report":  # a plan without them gives the same mark as before
            part += [[name, value] for name, value in (("style", plan.get("style")), ("export", (plan.get("rules") or {}).get("export"))) if value]
        if plan.get("focus"):  # gold only has the columns that come out of the date, and the model has no targets: with another one, only the report is another one
            import focus
            told = {name: value for name, value in plan["focus"].items() if name != "added"}
            if step == "model":
                told["kpis"] = [{name: value for name, value in kpi.items() if name != "target"} for kpi in told["kpis"]]
            part += [["focus", sorted(focus.time_columns(plan)) if step == "gold" else told]]
    return hashlib.sha256(json.dumps([plan["layers"], part], sort_keys=True).encode("utf-8")).hexdigest()


class Project:
    """A folder with plan.json (what was agreed), state.json (what exists in Fabric) and fabric/ (the files of each item).

    A command can be cut at any moment, or have to end before Fabric does. So state.json says what is being made (creating) and what is running
    (running) from before each order is given: the same command, again, goes on from there, and makes nothing twice."""

    going = cut = None  # what an earlier command left: a run of this step that nobody has seen the end of, and an item whose order can arrive late
    replace = False  # if the person said yes to writing over what somebody changed in Fabric
    deploys, given, theirs, born = False, {}, {}, ""  # if it is deploy who writes now, the files of the person that it brings from Tests, the ids of there, and where the data are born: see deploying
    data, seen, before, answers = {}, {}, {}, ()  # what a step knows before it begins: the files of this computer and, of Fabric, its piece, the runs that there were and what else it asked

    def __init__(self, folder):
        self.folder = pathlib.Path(folder)
        if not (self.folder / "plan.json").exists():
            here = [where for _, where, _ in already_here(self.folder.name)]
            stop(f"{self.folder} is not a project: it has no plan.json. " + (f"The project with that name is in {' or in '.join(here)}: do the same with it." if here
                 else "Check the folder, or make the project first with the new-project guide (/fabric-starter:new-project)."))
        try:
            self.plan = json.loads((self.folder / "plan.json").read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            stop(f"{self.folder / 'plan.json'} is not well written: {error}")
        missing = [part for part in ("workspace", "destination", "names", "layers", "tables", "gold") if not isinstance(self.plan, dict) or part not in self.plan]
        if missing:  # changed by hand
            stop(f"{self.folder / 'plan.json'} is not a plan of this guide: it has no {', '.join(missing)}. Undo the change by hand, or write it again with draft and --again.")
        if self.plan.get("source") == "file":
            for spec in self.plan["tables"].values():
                spec["from"] = still_there(spec["from"], spec["columns"], self.plan.get("language", "en"))
        state, self.asked = self.folder / "state.json", {}  # asked: when Fabric last said if each item was there
        try:
            self.state = json.loads(state.read_text(encoding="utf-8")) if state.exists() else {"items": {}, "done": [], "written": {}}
        except json.JSONDecodeError as error:
            stop(f"{state} is not well written: {error}. It is the list of what the project created in Fabric: undo the change by hand.")

    def save(self):
        """The whole file or nothing: if this is cut in the middle, the previous one is still good."""
        new = self.folder / "state.json.new"
        for wait in (0.2, 1, 3, None):
            try:
                definitions.write(new, self.state)
                return new.replace(self.folder / "state.json")
            except PermissionError:  # in Windows, while another program reads it
                if wait is None:
                    stop("state.json could not be written: another program of this computer has it open. Close it, and do this step again.")
                time.sleep(wait)

    def type(self, kind):
        return KINDS[kind] or self.plan["destination"]["type"]

    def name(self, kind):
        """The name of an item. The ones of the live data, of the care, of the star and of the report to print are not in the usual plan: live.py, care.py, star.py and paper.py give them their names."""
        if kind in MORE:
            part, field = MORE[kind]
            return self.state[part][field]
        if kind == "care_notebook":
            return self.state["care"]["notebook"]
        return self.state["live"][LIVE[kind]] if kind in LIVE else self.state["names"][kind]

    def path(self, kind):
        return f"{self.state['workspace']}.Workspace/{self.name(kind)}.{self.type(kind)}"

    def link(self, kind):
        item = self.state["items"].get(kind) or self.state["destination"]["id"]
        return f"https://app.fabric.microsoft.com/groups/{self.state['workspace_id']}/" + LINKS[self.type(kind)].format(item)

    def ids(self):
        """What its pieces have inside to find the others, {what it is: its id}: the workspace, each item, and the place of the result with its address. In another workspace
        they are others, and so is the one of a piece that somebody deleted and is made again."""
        place = self.state.get("destination") or {}
        found = {"workspace": self.state.get("workspace_id"), **self.state["items"], "place": place.get("id"), "address": place.get("url")}
        return {what: number for what, number in found.items() if number}

    def item(self, kind):
        """The same item, for the API."""
        return f"workspaces/{self.state['workspace_id']}/items/{self.state['items'][kind]}"

    def number(self, kind):
        """The id that Fabric gives to the item with this name."""
        if self.type(kind) not in BY_API:
            return fab("get", self.path(kind), "-q", "id")
        return next((one["id"] for one in connections.pages(f"workspaces/{self.state['workspace_id']}/items") if one["type"] == self.type(kind) and one["displayName"] == self.name(kind)), None)

    def exists(self, kind):
        if self.type(kind) in BY_API:
            there = self.number(kind)
            self.asked[kind] = time.time()
            return bool(there)
        answer = fab("exists", self.path(kind)).lower()
        if not answer.startswith(("true", "false")):  # any other answer is not a no: without a clear one, nothing is touched or forgotten
            stop(f"Fabric did not say if {self.path(kind)} exists. Nothing was changed. Try again.\n{answer[-600:]}")
        self.asked[kind] = time.time()
        return answer.startswith("true")

    def of_another_plan(self, step):
        """If a step was done, and the part of the plan that it has inside has changed since then. In a project that loads only what is new, silver is of apply."""
        return step in self.state["done"] and not (step == "silver" and "incremental" in self.state) and step in self.state.get("made", {}) and self.state["made"][step] != made_of(self.plan, step)

    def out_of_date(self):
        """The steps that were done before something that they need changed: the data of an earlier step (old), or the plan."""
        return [step for step in STEPS if step in self.state["done"] and (step in self.state.get("old", []) or self.of_another_plan(step) or step == "gold" and "first_load" not in self.state and self.not_in_gold())]

    def not_in_gold(self):
        """The totals of the plan that gold did not have the last time that its numbers were read: they came later, or somebody took them out of its notebook."""
        return [measure["name"] for measure in self.plan["gold"]["measures"] if "totals" in self.state and measure["name"] not in self.state["totals"]]

    def following(self):
        """The step that goes now, and why, if it was already done. None if the project is built."""
        done, old = self.state["done"], self.out_of_date()
        step = next((step for step in STEPS if step not in done or step in old), None)
        if step == "silver" and step in old and "pipeline" in done and not self.of_another_plan("silver") and not self.of_another_plan("gold"):
            return "pipeline", "again: it makes silver and gold with what bronze has now"
        return step, "again: it was done before the last change, and what it has is from then" if step in old else ""

    def stop_if_production(self):
        """Stop if this is the copy in Production. What its pieces are changes in Tests, and only deploy brings it: every order that writes a piece, or that changes plan.json, begins with this."""
        if self.plan.get("copy_of") and not self.deploys:
            stop(f"This is the copy in Production. Change it in Tests, and bring it here with deploy (/fabric-starter:to-production). Nothing was changed. The project of Tests is in {tests_of(self.folder)}")

    def rules_wait(self):
        """What to say when the rules of the plan are not the ones of the model that is in Fabric: somebody wrote them, and the person has not said yes to them yet.
        Empty if they are the same, or if there is no model."""
        if "model" not in self.state["done"] or definitions.rules_in_model(self.plan) == definitions.rules_in_model(self.state):
            return ""
        return "the rules of the plan (who sees what, and what each thing is) are not the ones that the model has. Show them with plan, and put them with apply after their yes"

    def keep_rules(self):
        """The rules that the model has inside from now on. What each item is does not go in the model, and it stays as it was."""
        rules, items = definitions.rules_in_model(self.plan), self.state.pop("rules", {}).get("describe", {}).get("items")
        if items:
            rules["describe"] = {**rules.get("describe", {}), "items": items}
        if rules:
            self.state["rules"] = rules

    def is_ours(self, kind):
        """True if the item exists and this project created it, False if it does not exist. If it is of somebody else, stop. It only asks."""
        mine = self.state["items"].get(kind)
        there, number = together(lambda: self.exists(kind), lambda: caught(lambda: self.number(kind)) if mine else None)
        if not there:
            if mine:
                self.not_renamed(kind)
            return False
        if isinstance(number, SystemExit):
            raise number
        if not mine or number != mine:
            self.of_somebody_else(kind)
        return True

    def of_somebody_else(self, kind):
        stop(f"{self.path(kind)} already exists and this project did not create it. It was not touched. " + ("Production needs a workspace without pieces with these names: an empty one is best." if self.plan.get("copy_of") else "Choose another name in plan.json."))

    def not_renamed(self, kind):
        """An item of this project is not there by its name. If it is there by its number, nobody deleted it: making another one would leave two."""
        now = caught(lambda: api("fabric", self.item(kind)))
        if not isinstance(now, SystemExit):
            stop(f"{self.name(kind)} is still in Fabric, but " + (f"it is called {now['displayName']} now" if now["displayName"] != self.name(kind) else f"the workspace is not called {self.state['workspace']} any more")
                 + f". It was not touched. Give it back its name in Fabric, and do this again. It is here: {self.link(kind)}")
        if "Fabric answered 404" not in str(now):
            raise now

    def ours(self, kind):
        """The same, and an item that does not exist any more is forgotten."""
        if not self.is_ours(kind):
            self.state["items"].pop(kind, None)
            return False
        return True

    def recover(self, minute=60):
        """If the last command was cut while it was creating an item, that item is ours too. Its order can still be on its way: it has a minute to arrive."""
        if not (kind := self.state.get("creating")):
            return
        rounds = max(0, minute - (time.time() - self.state.get("creating_since", 0))) // 20  # each one is a wait and a question
        if not (there := self.exists(kind)) and rounds:
            print(f"The last command was cut while it was creating {self.name(kind)}. Looking if it arrives. It takes one minute at most...", flush=True)
        while not there and rounds:
            time.sleep(10)
            there, rounds = self.exists(kind), rounds - 1
        if there:
            self.state["items"][kind] = self.number(kind)
        else:
            self.cut = kind
        self.state.pop("creating", None)
        self.state.pop("creating_since", None)
        self.save()

    def begin(self):
        """The first time, keep the names that were agreed. Later, they can only change for what does not exist yet."""
        agreed = {"workspace": self.plan["workspace"], "names": self.plan["names"], "layers": self.plan["layers"], "goes_to": self.plan["destination"]}
        if "workspace_id" in self.state:
            self.recover()
            other, made = [field for field, value in agreed.items() if self.state[field] != value], self.state["items"]
            if not other:
                return
            self.cut = None  # it had another name
            if made or self.state.get("tables"):
                if other != ["names"] or any(self.state["names"].get(kind) != self.plan["names"].get(kind) for kind in made):
                    stop("the names or the destination in plan.json are not the ones of the items that already exist. Put them back, or remove the project and build it again.")
                self.state["names"] = self.plan["names"]
                return self.save()
        if not (number := check(self.plan["workspace"])):
            sys.exit(1)
        self.state |= agreed | {"workspace_id": number}
        self.save()

    def create(self, kind, *args):
        """Run the fab command that makes an item that was not there a moment ago. If somebody has made one with its name since then, such as another
        person who does the same example in the same workspace, that one is not touched."""
        target = self.path(kind)
        if args[0] == "import" and kind != self.cut and time.time() - self.asked.get(kind, 0) > RECENT and self.exists(kind):  # it would write over it, without saying it
            self.of_somebody_else(kind)
        self.state |= {"creating": kind, "creating_since": time.time()}
        self.save()
        for attempt in range(20):
            code, text = self.send(kind, *args)
            taken = re.search("AlreadyExists|ItemDisplayNameAlreadyInUse", text)
            if not code or taken and kind == self.cut:  # the order of the command that was cut has arrived in the meantime
                break
            if taken:
                self.state.pop("creating_since", None)
                self.forget("creating")
                self.of_somebody_else(kind)
            if "ItemDisplayNameNotAvailableYet" not in text:
                self.recover(0)
                stop(f"could not create {target}.\n{text[-1200:]}")
            if not attempt:
                print("This name was deleted a moment ago and Fabric has not freed it yet. Waiting...", flush=True)
            in_time()
            time.sleep(20)
        else:
            self.recover(0)
            stop(f"Fabric has not freed the name {target} yet. Try again in a few minutes.")
        self.state["items"][kind] = self.number(kind)
        self.asked.clear()  # making one takes its time: what Fabric said before about the next one is old
        self.state.pop("creating", None)
        self.state.pop("creating_since", None)
        self.save()

    def files(self, kind):
        """The folder with the files of an item, on this computer."""
        return self.folder / "fabric" / f"{self.name(kind)}.{self.type(kind)}"

    def look_at(self, kinds):
        """How each piece is now in Fabric, asked all at the same time: its content (None if it cannot be read), and if it is there and is ours.
        If one of its names is of somebody else, or if writing on it could lose a change that nobody can see, it stops here, before anything is written."""
        kinds, there = list(kinds), [kind for kind in kinds if self.state["items"].get(kind)]
        found = together(*[functools.partial(self.in_fabric, kind) for kind in there], *[functools.partial(self.is_ours, kind) for kind in kinds])
        seen = {kind: (now, found[len(there) + kinds.index(kind)]) for now, kind in zip(found, there)}
        for kind, (now, mine) in seen.items():
            if not mine or now or self.type(kind) not in FILES or FILES[self.type(kind)] and not self.state.get("in_fabric", {}).get(kind):  # nobody can read a notebook with some sensitivity labels: that one never had a mark
                continue
            seen[kind] = self.in_fabric(kind), mine
            if not seen[kind][0] and not self.replace:
                stop(f"Fabric did not let this guide read {self.name(kind)}, so nobody knows if somebody changed it there, and writing on it could lose that. Nothing was changed. Do this again in a minute."
                     + ("" if FILES[self.type(kind)] else " If it goes on like this, ASK if somebody changed it. If nobody did, do this step with --replace.") + f" It is here: {self.link(kind)}")
        return {kind: (None, False) for kind in kinds} | seen

    def touched(self, kind):
        """If the person has changed the files of an item here. The ones that a command was writing when it was cut are not that."""
        target = self.files(kind)
        return target.exists() and mark(target) != self.state["written"].get(kind) and self.state.get("writing") != kind

    def sent(self, kind):
        """The mark of the files of an item when they were last uploaded, or brought from Fabric. A project of an earlier version only has the one of what the guide wrote."""
        return self.state.get("uploaded", {}).get(kind) or self.state["written"].get(kind)

    def would_lose(self, kind, now):
        """What writing on an item would lose. None: nothing. bring: a change that somebody made in Fabric, and that can come here. ask: the same, but its files here
        were changed too, or it is the report or the model, which do not come here, or this is the copy in Production. unknown: there is no mark of how the guide left it."""
        target, was = self.files(kind), self.state.get("in_fabric", {}).get(kind)
        if not now or now[0] == was or target.exists() and now[0] == meaning(files_of(target), self.type(kind)):
            return None
        return "unknown" if not was else "ask" if self.plan.get("copy_of") or not FILES[self.type(kind)] or target.exists() and mark(target) != self.sent(kind) else "bring"

    def changed_by_hand(self, kind, now):
        """If somebody changed a piece after the guide wrote it, in its files here or in Fabric. now: how it is there, as in_fabric gives it."""
        return self.touched(kind) or self.would_lose(kind, now) in ("bring", "ask")

    def ask_first(self, seen):
        """Before anything is written, stop if a change that somebody made in Fabric would be lost."""
        for kind, (now, mine) in seen.items():
            if self.plan.get("copy_of"):
                here = self.touched(kind)
                if not self.replace and (here or mine and self.would_lose(kind, now) == "ask"):
                    stop(f"{self.name(kind)} was changed in Production{', in its files of this computer' if here else ''}, after deploy put it there. Nothing was changed now. ASK what they want. To keep that change: make it in Tests too. "
                         f"Then, or if it can go: do deploy again with --replace. It saves first a copy of how it is now. It is here: {self.files(kind) if here else self.link(kind)}")
                continue
            if mine and not self.replace and ((other := self.reads_another(kind, now)) or self.would_lose(kind, now) == "ask"):
                stop(f"{self.name(kind)} was {'connected to another model' if other else 'changed'} in Fabric, after this guide wrote it. Nothing was changed now. " + (
                    f"Its files here were changed too, in {self.files(kind)}, and only one of the two can stay. ASK which one. The one of Fabric: delete that folder and do this step again, which brings it here. The one of this computer: do this step again with --replace. It saves first a copy of the other one."
                    if FILES[self.type(kind)] else "This step writes it whole, so what they did there would go. ASK what they want. To keep it as they have it: leave this step. To have it written by the guide: do this step again with --replace. It saves first a copy of how it is now.")
                    + f" It is here: {self.link(kind)}")
            if kind == "model" and self.touched(kind) and definitions.rules_in_model(self.plan) != definitions.rules_in_model(self.state):  # they would stay out, and everybody would see everything
                stop(f"the files of {self.name(kind)} were changed by hand, in {self.files(kind)}, and the rules of the plan are not in them. Nothing was changed. "
                     "ASK what they want. To have the model written by the guide, with its rules: keep a copy of what they changed, delete that folder, and do this again.")
            if kind == "gold_notebook" and (lacks := self.not_in_gold()) and (self.touched(kind) or not self.replace and self.would_lose(kind, now) == "bring"):  # theirs is the one that runs, and what came to the plan after their change is not in it
                theirs = (files_of(self.files(kind)) if self.touched(kind) else now[1]).get("notebook-content.py", b"").decode("utf-8")
                if lacks := [name for name in lacks if definitions.measure_column(self.plan, {"name": name}) not in re.findall(r"\w+", theirs)]:
                    self.changed_in_fabric(kind, now)
                    self.left_out(lacks, "in them. Nothing was changed in Fabric")

    def left_out(self, lacks, how):
        """Stop the step gold: its notebook was changed by hand, and it does not have some totals of the plan. how: where they are not, and what was done."""
        name, there = self.name("gold_notebook"), f"{', '.join(lacks)} {'is' if len(lacks) == 1 else 'are'} not {how}. "
        if self.plan.get("copy_of"):
            stop(f"the files of {name} were changed by hand in Tests, and {there}Do first its step gold in Tests, with the new-project guide (/fabric-starter:new-project): it says what to do. The project of Tests is in {tests_of(self.folder)}")
        stop(f"the files of {name} were changed by hand, in {self.files('gold_notebook')}, and {there}ASK what they want. To have the notebook written by the guide, with every total of plan.json: "
             "keep a copy of what they changed, delete that folder, and do this again. If they want their change too, put it then in the new files, and do this once more. To keep it as they have it: leave in plan.json only the totals that it has.")

    def changed_in_fabric(self, kind, *given):
        """A notebook or the pipeline that the person changed in Fabric itself, after the guide wrote it, is brought here.
        Then it counts as changed by hand, and writing it again does not lose the change. given: its content, if it was already asked for."""
        now = given[0] if given else self.in_fabric(kind) if self.state["items"].get(kind) else None
        if self.would_lose(kind, now) != "bring":
            return False
        target = self.files(kind)
        if not target.exists():
            definitions.platform(target, self.type(kind), self.name(kind))
        for name in FILES[self.type(kind)]:
            (target / name).write_bytes(now[1][name])
        self.state.setdefault("uploaded", {})[kind], self.state["in_fabric"][kind] = mark(target), now[0]
        self.save()
        print(f"{self.name(kind)} was changed in Fabric itself. The change is kept: it is now in {target}, and counts as a change by hand.", flush=True)
        return True

    def keep_copy(self, kind, files, why):
        """How an item was in Fabric, just before writing over it. It stays in the folder of the project, and nothing of this guide deletes it."""
        place = self.folder / "copies" / f"{self.name(kind)}.{self.type(kind)} {datetime.datetime.now():%Y-%m-%d %H.%M.%S}"
        for name, content in files.items():
            (place / name).parent.mkdir(parents=True, exist_ok=True)
            (place / name).write_bytes(content)
        print(f"{why} A copy of how it was is in {place}", flush=True)

    def in_fabric(self, kind):
        """The content of an item as Fabric has it: its mark, and its files. None if it cannot be read."""
        files, was = definition(self.item(kind)) if self.type(kind) in FILES else None, self.state.get("in_fabric", {}).get(kind)
        now = without_people(plain(files)) if files else None
        number = files and meaning(now, self.type(kind))
        if number and number != was == meaning(now, self.type(kind), whole=True):  # that mark is of a version before 0.9.0, and nobody has changed anything since then
            number = was
        return number and (number, files)

    def where_born(self):
        """The lakehouses of this same workspace that the data come from, and what finds, inside a piece, where it says that a table is in one of them. The project did not make those tables: its copy in
        Production reads the same ones. If it is the lakehouse of the project too, only the whole address of a table says which of the two things it is."""
        where, own, houses, ways = self.state.get("workspace_id"), self.state["items"].get("lakehouse"), set(), {}
        for name, spec in self.plan["tables"].items():
            source = self.state.get("sources", {}).get(name, {})
            if "path" in source and source["workspace_id"] == where:
                house = source["lakehouse_id"]
                address = f"{where}(?:@onelake.dfs.fabric.microsoft.com)?/{house}"
                ways |= dict.fromkeys([f"{address}/Tables/{re.escape(source['table'])}(?!\\w)"] if house == own else [address, rf'{where}"[^{{}}]*"artifactId"\s*:\s*"{house}', rf'{house}"[^{{}}]*"\w*(?i:workspace_?id)"\s*:\s*"{where}'])
                houses.add(house)
            houses |= {*re.findall(rf'{where}"[^"]*lakehouseId\s*=\s*"({GUID})', spec.get("query") or "")}  # through a connection: nothing finds these, and so they are not clear
        return houses, "|".join(ways)

    def unclear(self, files):
        """If a piece that brings the data has the id of one of those lakehouses in another place too. Then nobody can tell which of its ids are of there, and which ones are of the project."""
        houses, ways = self.where_born()
        rest = re.sub(ways or "(?!)", "", b"\n".join(files.values()).decode("utf-8", "ignore"))
        return any(house in rest and (house == self.state["items"].get("lakehouse") or self.state["workspace_id"] in rest) for house in houses)

    def these(self, files, ids, born="", reads="model"):
        """What writes in a folder these files as they are, {path: content}. Only what is of the project where they were is changed: the ids that they bring (`ids`, as ids() gave them there)
        are the ones of this project now, a report reads the model of this project (reads: which one), and a piece has the name that it has here. born: what finds where the data come from, which does not change."""
        def write(target):
            now = self.ids()
            for path, content in files.items():
                parts = re.split(f"({born})".encode("utf-8"), content) if born else [content]  # what it finds is in the odd places
                for what, number in sorted(ids.items(), key=lambda one: -len(one[1])):  # the address goes first: the one of a database has the id of the database inside
                    parts[::2] = [part.replace(number.encode("utf-8"), now.get(what, number).encode("utf-8")) for part in parts[::2]]
                if path not in (".platform", ".schedules"):  # its schedules are of the place where it was
                    (target / path).parent.mkdir(parents=True, exist_ok=True)
                    (target / path).write_bytes(b"".join(parts))
            if "definition.pbir" in files:
                definitions.report_reads(now[reads], target)
        return write

    def publish(self, kind, writer, *seen, read=True):
        """Write the files of an item and upload them. seen: how it is now, if look_at has already asked. read: if not, the one who runs it reads it
        again while it waits."""
        self.publish_all({kind: writer}, {kind: seen[0]} if seen else None, read)

    def publish_all(self, writers, seen=None, read=True, as_is=False):
        """Write the files of each item, with its own function, and upload them. What the person has changed by hand, here or in Fabric, is respected.
        What is already in Fabric goes all at the same time: almost all of that time is waiting. A new item goes alone, because state.json has to say
        which one is being made. An item that is as it has to be, here and in Fabric, is not uploaded again: an apply that was cut goes on where it was.
        as_is: it is upload_as_is who asks. It returns how many it wrote."""
        self.stop_if_production()
        seen = dict(seen or {kind: self.seen[kind] for kind in writers if kind in self.seen})
        seen |= self.look_at([kind for kind in writers if kind not in seen])
        if not as_is:
            self.ask_first(seen)
        done, same, there, marks = 0, 0, {}, {}
        roles = (self.state.get("rules") or {}).get("roles") and definitions.rules_in_model(self.plan).get("roles")

        def said(kind, how):
            nonlocal done
            done += 1
            if len(writers) > 1:
                print(f"  {done} of {len(writers)}: {self.name(kind)}, {how}", flush=True)
            if kind == "model" and roles and how in ("made", "written"):
                print(f"NOTE: {self.name(kind)} has roles, and it was {how} again. Look in Fabric that the people are still in theirs: in the workspace, More options (...) of the model, Security. It is here: {self.link(kind)}", flush=True)

        for kind, writer in writers.items():  # in their order: the pipeline needs the ids of the notebooks
            (now, mine), target = seen[kind], self.files(kind)
            whole = as_is or bool(self.plan.get("copy_of"))  # its files are the ones that it is given, and never the ones that there are here
            if whole and self.touched(kind) and mark(target) != self.sent(kind):
                self.keep_copy(kind, files_of(target), f"The files of {self.name(kind)} here had a change that was not in Fabric.")
            if not mine:
                self.state["items"].pop(kind, None)
            elif other := self.reads_another(kind, now):
                self.keep_copy(kind, now[1], f"{self.name(kind)} was connected to another model in Fabric, and it is written again now.")
            elif as_is:
                pass  # who asks has kept what there is
            elif (lost := self.would_lose(kind, now)) and (lost == "unknown" or self.replace):
                self.keep_copy(kind, now[1], f"This guide does not know if somebody changed {self.name(kind)} in Fabric, and it is written again now." if lost == "unknown" else f"{self.name(kind)} was changed in Fabric, and it is written again now.")
            elif self.replace and not now and self.type(kind) in FILES:
                print(f"NOTE: {self.name(kind)} is written again without a copy of how it was: Fabric did not let this guide read it.", flush=True)
            else:
                self.changed_in_fabric(kind, now)
            sent = self.sent(kind)
            if kind in self.given:
                writer = self.these(self.given[kind], self.theirs, self.born if kind in (*LOADS.values(), "pipeline") else "", READS.get(kind, "model"))
            if not whole and self.touched(kind):
                print(f"Using your changes in {target}", flush=True)
            else:
                self.state["writing"] = kind
                self.save()
                shutil.rmtree(target, ignore_errors=True)
                definitions.platform(target, KINDS[kind], self.name(kind))
                writer(target)
                self.state["written"][kind] = mark(target)
                self.state.pop("writing")
            for file in [file for file in target.rglob("*") if file.name in LITTER]:  # fab uploads everything that there is in the folder
                file.unlink()
            if kind == "report" and not as_is and kind not in self.given:
                check_layout(target)
            marks[kind] = mark(target)
            if mine and now and not other and (marks[kind] == sent and now[0] == self.state.get("in_fabric", {}).get(kind) or as_is and now[0] == meaning(files_of(target), self.type(kind)) and self.reads_its_model(kind, now)):
                if as_is:
                    self.keep_mark(kind, now, marks[kind])
                said(kind, "already as it has to be")
                same += 1
                continue
            self.state.get("in_fabric", {}).pop(kind, None)
            self.save()  # before uploading: if this is cut halfway, the next time these files are not taken for changes of the person
            order = ("import", self.path(kind), "-i", str(target), *(["--format", ".py"] if KINDS[kind] == "Notebook" else []), "-f")
            if mine:
                there[kind] = order
                continue
            self.create(kind, *order)
            self.keep_mark(kind, self.just_written(kind, read), marks[kind])
            said(kind, "made")
        failed = {}
        with ThreadPoolExecutor(max(1, len(there))) as pool:
            going = {pool.submit(self.upload, kind, order, read): kind for kind, order in there.items()}
            for one in as_completed(going):
                problem, now = one.result()
                if problem:
                    failed.setdefault(problem[-1200:], []).append(self.name(going[one]))
                else:
                    self.keep_mark(going[one], now, marks[going[one]])
                    said(going[one], "written")
        self.save()
        if failed:
            stop("could not write " + "\n".join(f"{', '.join(names)}: {problem}" for problem, names in failed.items()) + "\nThe other pieces are written. Do this step again: it goes on with the ones that are missing.")
        return len(writers) - same

    def reads_its_model(self, kind, now):
        """If a report reads its model, the one of the project or the one of the star. If that was deleted, and made again, it has another id. now: how the report is in Fabric, as in_fabric gives it."""
        return kind not in READS or self.state["items"].get(READS[kind], "").encode("utf-8") in now[1].get("definition.pbir", b"")

    def reads_another(self, kind, now):
        """If somebody connected the report to another model, in Fabric. If the one of the project was deleted, and made again, nobody did it: then its files here have the old one too,
        or the new one if the step was cut while it was writing it, and that one has no mark. In Production it is deploy who looks at it."""
        here = self.files(kind) / "definition.pbir"
        if kind not in READS or self.plan.get("copy_of") or not now or not here.exists() or not self.state.get("in_fabric", {}).get(kind) or self.state.get("writing") == kind:
            return False
        ours, there = (re.search(rb'semanticmodelid=([^;"]+)', file.lower()) for file in (here.read_bytes(), now[1].get("definition.pbir", b"")))
        return bool(ours and there) and there.group(1) not in (ours.group(1), self.state["items"].get(READS[kind], "").lower().encode("utf-8"))

    def upload_as_is(self, pieces, ids=None, by_hand=(), seen=None):
        """Upload these files to their pieces as they are, {kind: {path: content}}, and write down that it is what there is: in the folder fabric, and in the marks of state.json (written,
        uploaded, in_fabric and made). After it, status asks for nothing again, and nobody sees a change that nobody made. It returns how many it uploaded: a piece that is already like this
        stays as it is, so give it all the ones of that day.
        Before it: the lock and begin(), as every order; the plan that goes with these files, in project.plan and in plan.json; and a copy of what there is now, which is lost here and in Fabric.
        ids: the ones that the project had that day, as ids() gave them, because a piece that was made again since then has another one. by_hand: the pieces whose files have a change of the
        person, for the next steps to respect it. seen: how they are now, if look_at has already asked."""
        ids = ids or self.ids()
        written = self.publish_all({kind: self.these(pieces[kind], ids, reads=READS.get(kind, "model")) for kind in KINDS if kind in pieces}, seen, as_is=True)  # in this order, each one finds the ones that it needs already made
        for kind in by_hand:  # nobody takes these files for the ones of the guide
            self.state["written"].pop(kind, None)
        self.as_the_plan_says([step for step in ("silver", "gold", "model", "report") if item_of(self.plan, step) in pieces])
        return written

    def as_the_plan_says(self, steps=("silver", "gold", "model", "report")):
        """Write down that these steps, the ones of them that are done, have in Fabric what the plan of now says: status does not ask for them again."""
        self.state.setdefault("made", {}).update({step: made_of(self.plan, step) for step in steps if step in self.state["done"]})
        self.save()

    def send(self, kind, *order):
        """Run the order that makes or writes an item. How it ended and what Fabric said, as run gives it. The same words of an import, for an item that fab does not know, are a call to the API:
        its answer can come later, and then it waits for it."""
        if order[0] != "import" or self.type(kind) not in BY_API:
            return run(*order)
        target, mine = pathlib.Path(order[3]), self.state["items"].get(kind)
        parts = [{"path": name, "payload": base64.b64encode(content).decode(), "payloadType": "InlineBase64"} for name, content in files_of(target).items() if name != ".platform"]
        words = {"definition": {"parts": parts}} | ({} if mine else {"displayName": self.name(kind), "type": self.type(kind)})
        try:
            ended(f"{self.item(kind)}/updateDefinition" if mine else f"workspaces/{self.state['workspace_id']}/items", words)
        except SystemExit as error:
            return 1, str(error).removeprefix("STOPPED: ")
        return 0, ""

    def upload(self, kind, order, read=True):
        """Write on an item that already exists, and read it again. What went wrong, if something did, and what Fabric has now. It does not touch state.json."""
        for wait in (10, 20, 0):  # with several fab at once, one can find its sign-in busy. The same content twice leaves the same, so it can be sent again
            try:
                code, text = self.send(kind, *order)
                if not code:
                    return "", self.just_written(kind, read)
            except SystemExit as error:  # there is no connection. It is said when the others end
                return str(error).removeprefix("STOPPED: "), None
            if not wait or BUSY not in text:
                return text, None
            time.sleep(wait)

    def just_written(self, kind, read):
        """How Fabric has an item that was written now. A report comes back as it was sent, so nobody waits for it: it would be half a minute more. If that
        changed some day, the guide would see a change that nobody made: after --replace it is read, and it does not ask again. A model never comes back
        as it was sent: Fabric writes it in its own way. read: if not, somebody else reads it while it waits for something."""
        return (meaning(files_of(self.files(kind)), "Report"), {}) if self.type(kind) == "Report" and not self.replace else self.in_fabric(kind) if read else None

    def keep_mark(self, kind, now, sent=None):
        """What Fabric has just after writing an item: a change made there later is seen against it. sent: the mark of the files that were uploaded."""
        if sent:
            self.state.setdefault("uploaded", {})[kind] = sent
            if kind == "model":
                self.keep_rules()
        if now:
            self.state.setdefault("in_fabric", {})[kind] = now[0]
        else:  # not read: an old mark would see a change that nobody made
            self.state.get("in_fabric", {}).pop(kind, None)
        self.save()

    def notebook(self, layer, content, *args):
        """Upload a notebook, run it and return what it counted."""
        kind = f"{layer}_notebook"

        def publish():
            print(f"Writing the notebook, {self.name(kind)}. It takes about half a minute...", flush=True)
            self.publish(kind, lambda target: definitions.write(target / "notebook-content.py", content), read=False)
        self.do(layer, publish, f"Running the notebook. {ONE_NOTEBOOK}", *args)
        return self.numbers(layer)

    def numbers(self, layer):
        """What a notebook counted, as it left it in the lakehouse."""
        with tempfile.TemporaryDirectory() as temporary:
            code, text = run("cp", f"{self.path('lakehouse')}/Files/checks/{layer}.json", temporary, "-f")
            if code and "NotFound" in text:
                self.forget()  # the next command begins again
                stop(f"{self.name(f'{layer}_notebook')} ended without leaving its numbers. Usually, somebody cancelled it in Fabric: do this step again. If nobody did, look at its last cell, which writes them. It is here: {self.link(f'{layer}_notebook')}")
            if code:
                stop(f"the numbers of {layer} could not be read.\n{text[-1200:]}")
            return json.loads(pathlib.Path(temporary, f"{layer}.json").read_text(encoding="utf-8"))

    def first_look(self, name, *more):
        """What a step has to know before it changes anything, asked all at the same time: if the lakehouse is there and is ours, how its piece is now,
        and if something of the project is running. If an earlier command of this step left its run in Fabric, only about it: this one waits for it.
        more: other questions of the step. It returns if there is a lakehouse, and their answers."""
        kind, going = item_of(self.plan, name), self.state.get("running")
        loads = [one for one in ("pipeline", "bronze_notebook", "copy_job", "dataflow", "silver_notebook", "gold_notebook") if one in self.state["items"]] if name not in ("model", "report") else []
        if going and going["step"] == name and kind in loads:
            there, runs = together(lambda: self.is_ours("lakehouse"), lambda: self.runs_there(kind))
            self.going = self.left(runs) if there else self.forget()
            if self.going:
                return there, []
        there, runs, self.seen, *answers = together(lambda: self.is_ours("lakehouse"), lambda: together(*[functools.partial(self.runs_there, one) for one in loads]), lambda: self.look_at([kind]), *[functools.partial(caught, one) for one in more])  # if one of them failed, step says it: without the lakehouse, that is what has to be said
        self.ask_first(self.seen)
        self.before = dict(zip(loads, runs))
        if active := next((one for one, found in self.before.items() if any(run["status"] in WAITING for run in found[:5])), None):
            owner = going["step"] if going and going["kind"] == active else None
            stop(f"{self.name(active)} is running now in Fabric" + (f": the step {owner} started it, and its numbers have not been seen yet. Nothing was changed. Do first {owner}: it waits for it, and shows them."
                 if owner else ", and this step did not start it: it can be its schedule, or somebody there. Nothing was changed. Wait for it to end, some minutes, and do this step again.") + f" It is here: {self.link(active)}")
        return there, answers

    def seal(self, name):
        """What the numbers of a step depend on: the plan, the files of its piece and the ones of the person. With any other, they are not the ones of this step."""
        kind = item_of(self.plan, name)
        target = self.files(kind)
        data = {table: hashlib.sha256(found["content"]).hexdigest() for table, found in self.data.items()} if self.plan["source"] == "file" else {}
        plan = {part: about for part, about in self.plan.items() if part not in ("rules", "style", "focus", *(where for where, _ in MORE.values()))
                or (part, name) in (("rules", "model"), ("style", "report"), ("focus", "gold"), ("focus", "model"), ("focus", "report"))}  # each one is only of its steps, or of another guide
        return hashlib.sha256(json.dumps([plan, mark(target) if target.exists() else "", data], sort_keys=True).encode("utf-8")).hexdigest()

    def left(self, runs):
        """The run of this step that an earlier command started and did not see the end of. None if there is nothing to wait for: the step begins."""
        going = self.state["running"]
        now, active = self.find(going, runs), False
        if now:
            active = now["status"] in WAITING
            if going["of"] != self.seal(going["step"]):
                if active:
                    stop(f"{self.name(going['kind'])} is running now in Fabric since {moment(going['started'])}, and the plan or its files have changed after it started. Nothing was changed. "
                         f"Wait for it to end, some minutes, and do this step again. It is here: {self.link(going['kind'])}")
                now = None
        if not now or not active and time.time() - going["started"] > 3600:  # after an hour, it is no longer the same step again
            self.forget()
            return None
        goes_on("What this step started at", going["started"], active)
        return going

    def find(self, going, runs, cut=True):
        """A run as Fabric has it now. If its order was cut before its number came back, it is the one that was not there before it. It has a minute to arrive.
        None if it is not there."""
        rounds = max(0, 60 - (time.time() - going.get("ordered", 0))) // 20
        while True:
            mine = [one for one in runs if is_it(going, one)]
            if mine or going["id"] or not rounds:
                break
            if cut:
                print(f"The last command was cut while it was starting {self.name(going['kind'])}. Looking if it arrives. It takes one minute at most...", flush=True)
                cut = False
            time.sleep(10)
            runs, rounds = self.runs_there(going["kind"]), rounds - 1
        if mine and not going["id"]:
            going["id"] = mine[-1]["id"]
            self.save()
        return mine[-1] if mine else None

    def forget(self, mark="running", instead=None):
        self.state.pop(mark, None)
        if instead:
            self.state[mark] = instead
        self.save()

    def do(self, name, publish, said, *args, meanwhile=None, **facts):
        """The run of a step: write its piece, start it and wait for it. What an earlier command of this step started is only waited for.
        args: for the order that starts it. meanwhile: something else to ask while it runs. It returns its answer. facts: what the next command has to know."""
        kind = item_of(self.plan, name)
        if not self.going:
            in_time()
            after = {"bronze": ["silver", "gold"] + ["pipeline"] * (self.plan["load"] == "copy"), "silver": ["gold"]}.get(name, [])  # they have what there was before this. With a copy, bronze writes the pipeline, without the notebooks
            self.state["old"] = [step for step in STEPS if step in self.state.get("old", []) or step in self.state["done"] and step in (name, *after)]
            with ThreadPoolExecutor(1) as pool:
                pool.submit(self.clear_checks, kind)
                publish()
            in_time()
            print(said, flush=True)
            self.launch("running", kind, *args, step=name, of=self.seal(name), **facts)  # alone: with another fab at the same moment, this one can find its sign-in busy, and nobody would know if the order arrived
        with self.reading(kind), ThreadPoolExecutor(1) as pool:
            asked = pool.submit(meanwhile) if meanwhile else None
            self.finish()
            return asked.result() if asked else None

    @contextlib.contextmanager
    def reading(self, kind):
        """While this command waits for something else, read a piece as Fabric has kept it, if nobody has done it yet: a change that the person makes there
        later is seen against it."""
        if self.type(kind) not in FILES or kind in self.state.get("in_fabric", {}):
            yield
            return
        with ThreadPoolExecutor(1) as pool:
            now = pool.submit(or_else, functools.partial(self.in_fabric, kind), None)
            try:
                yield
            finally:
                self.keep_mark(kind, now.result())

    def launch(self, mark, kind, *args, **facts):
        """Start a run of an item. It is written down in this mark of state.json before the order, because its answer can be lost, and again with its number.
        args: for the order. facts: what the next command has to know."""
        was, now = self.state.get(mark), time.time()
        going = self.state[mark] = {"kind": kind, "id": None, "before": [one["id"] for one in self.before.get(kind, [])], "started": now, "ordered": now, **facts}
        self.save()
        if self.type(kind) in JOBS:
            code, text = run("api", "-A", "fabric", f"{self.item(kind)}/jobs/instances?jobType={JOBS[self.type(kind)]}", "-X", "post")
            code = code or not re.search(r'"status_code": 20\d', text)
        else:
            code, text, going["id"] = start(self.path(kind), *args)
        if code:
            if BUSY not in text:  # with this one, nobody knows if the order arrived: the next command looks for it
                self.forget(mark, was)
            self.deleted_in_fabric(kind, code, text)
            stop(f"{self.name(kind)} could not start.\n{text[-800:]}\nIt is here: {self.link(kind)}")
        self.save()
        if not going["id"] and not self.find(going, self.runs_there(kind), cut=False):
            stop(f"{self.name(kind)} was started, but Fabric does not show it yet. Do this step again in a minute. It is here: {self.link(kind)}")
        return going

    def finish(self):
        """Wait for the run of a step, saying how it goes, and stop if it did not end well."""
        import incremental
        going = self.state["running"]
        kind = going["kind"]
        one = self.wait(kind, going["id"], going["started"], "NEXT: do the same again. It waits for this same run, without starting another one, and then shows its numbers.",
                        functools.partial(incremental.pipeline_steps, self, going) if kind == "pipeline" else list)
        if one["status"] == "Completed":
            return
        self.forget()
        said = self.reason(kind) or (one.get("failureReason") or {}).get("message") or one["status"]
        if self.type(kind) == "Dataflow" and "Something went wrong" in said:  # that is all that Fabric says when it cannot write
            said += f"\nFabric gives no reason. The usual one is that the sign-in of the connection '{self.plan['second_connection']['name']}' has expired: {connections.PORTAL}, that connection, Settings, Edit credentials ('Editar credenciales' in Spanish)."
        stop(f"{self.name(kind)} did not finish well.\n{said}\nIt is here: {self.link(kind)}")

    def wait(self, kind, number, started, later, steps=list):
        """Wait for a run of an item. The ones that the Fabric CLI does not know how to run are looked for among all its runs."""
        among = lambda: next((run for run in self.runs(kind) if run["id"] == number), {"status": ""})  # an empty one is as no answer: it asks again
        return wait_for(self.item(kind), number, started, later, steps, among if self.type(kind) in JOBS else None)

    def runs(self, kind):
        return api("fabric", f"{self.item(kind)}/jobs/instances")["value"]

    def runs_there(self, kind):
        """The runs of an item, the last one first. None of them if the item is not in Fabric any more."""
        if kind not in self.state["items"]:
            return []
        found = caught(lambda: self.runs(kind))
        if isinstance(found, SystemExit):
            if "Fabric answered 404" not in str(found):
                raise found
            return []
        return found

    def deleted_in_fabric(self, kind, code, text):
        if code and ("NotFound" in text or "could not be found" in text):
            guide = "live-data" if kind in LIVE else "table-care" if kind == "care_notebook" else "better-model" if kind == "star_notebook" else "new-data" if "incremental" in self.state and kind != "pipeline" else None
            again = f"apply, of the {guide} guide" if guide else kind.split("_")[0]
            stop(f"{self.name(kind)} is not in Fabric any more: it was deleted there. Nothing was loaded. Make it again with the step {again}, and then load again.")

    def layers(self, kind):
        """The notebooks of a run. Each one leaves its numbers in the lakehouse or, if it fails, what went wrong."""
        return ("bronze", "silver", "gold") if kind == "pipeline" else (kind.split("_")[0],)

    def can_fail(self, kind):
        """The same ones, and the one of the model in a star, which is the last of the pipeline if there is one: it can leave written what went wrong too."""
        return (*self.layers(kind), *["star"] * (kind == "pipeline" and "star_notebook" in self.state["items"]))

    def clear_checks(self, kind, *more):
        """Before a run, delete the numbers of the last one, and what went wrong in it. If not, they would be taken for the ones of this one when it cannot even
        begin, or when somebody cancels it in Fabric, which can say then that it was completed. Of the pipeline, its step only reads the ones of gold. more: other
        files that go with them."""
        files = [f"{self.layers(kind)[-1]}.json", *(f"error_{layer}.txt" for layer in self.can_fail(kind)), *more]
        together(*[functools.partial(run, "rm", f"{self.path('lakehouse')}/Files/checks/{file}", "-f") for file in files])

    def reason(self, kind):
        """What went wrong, as the notebooks left it written."""
        found, layers = [], self.can_fail(kind)
        with tempfile.TemporaryDirectory() as temporary:
            answers = together(*[functools.partial(run, "cp", f"{self.path('lakehouse')}/Files/checks/error_{layer}.txt", temporary, "-f") for layer in layers])
            for layer, (code, _) in zip(layers, answers):
                if not code:
                    text = pathlib.Path(temporary, f"error_{layer}.txt").read_text(encoding="utf-8").strip()
                    found += [f"Reason in {layer}: {text}"] if text else []
        return "\n".join(found)


def system_language():
    """The language of this computer, as 'es' or 'fr', to propose it first. Empty if there is no way to know."""
    try:
        if sys.platform == "win32":
            import ctypes
            name = locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage())
        elif sys.platform == "darwin":
            name = subprocess.run(["defaults", "read", "-g", "AppleLocale"], capture_output=True, text=True).stdout
        else:
            name = next((os.environ[variable] for variable in ("LC_ALL", "LC_MESSAGES", "LANG") if os.environ.get(variable)), "")
    except OSError:
        name = ""
    found = re.match(r"[a-z]{2,3}(?=[_.-]|$)", (name or "").strip())
    return found.group() if found else ""


def check(workspace):
    """What is missing on this computer and in Fabric. If it is nothing, the id of the workspace, or True if they have not said which one."""
    problems, number = [], True

    def about():
        name = workspace_name(workspace)  # also from its id, or from the address of a page in it
        return name and (name, *together(lambda: run("get", f"{name}.Workspace", "-q", "."), lambda: caught(lambda: fab("ls", f"{name}.Workspace"))))

    print(f"Language of this computer: {system_language() or 'unknown'}")
    print(f"Python: {sys.version.split()[0]}", flush=True)
    try:
        if not shutil.which("fab"):
            problems.append("The Fabric CLI is missing. Run: pip install ms-fabric-cli")
        else:
            signed, found = together(lambda: run("auth", "status")[1], lambda: caught(about))
            if "Logged In: True" not in signed:
                problems.append("You are not signed in to Fabric. In the VS Code terminal, run: fab auth login")
            else:
                print("Fabric CLI: installed and signed in")
                if isinstance(found, SystemExit):
                    raise found
                if found:
                    name, (code, text), inside_ = found
                    if code and not re.search("NotFound|Forbidden|InsufficientPrivileges", text):
                        problems.append(f"Fabric did not say if the workspace '{name}' is there. Do this again.\n{text[-600:]}")
                    elif code:
                        problems.append(f"The workspace '{name}' does not exist or you cannot open it. Create it in https://app.fabric.microsoft.com")
                    elif not json.loads(text).get("capacityId"):
                        problems.append(f"The workspace '{name}' has no Fabric capacity. Start the free trial, or assign a capacity in the workspace settings")
                    elif isinstance(inside_, SystemExit):
                        raise inside_
                    else:
                        number = json.loads(text)["id"]
                        print(f"Workspace: {name}, with capacity")
                        items = [item for item in inside_.split("\n") if item.strip().endswith(tuple(f".{kind}" for kind in DESTINATIONS.values())) and "Staging" not in item]
                        print("Already in this workspace, and could be the destination:", ", ".join(map(str.strip, items[:30])) or "no lakehouse, warehouse or SQL database (other kinds of items are not listed here)")
    except SystemExit as error:  # there is no connection with Fabric, or no workspace with that id
        problems.append(str(error).removeprefix("STOPPED: "))
    print("\n".join(f"MISSING: {problem}" for problem in problems) or "Ready", flush=True)
    return not problems and number


@contextlib.contextmanager
def deploying(project, replace=False):
    """For deploy, and for nobody else: all that it does in the copy in Production goes inside this. There, the steps and the orders that write pieces stop, and in here they work: they are
    a part of deploy. It gives a dictionary, for the pieces that the person changed by hand in Tests: each one goes in it before its step, {kind: its files, as in_fabric gives them there},
    and its step uploads those files, with the ids of Production, and not the ones of the guide. replace: if they said yes to writing over what somebody changed in Production.
    While it has not ended well, state.json says it (deploying), and so does the status of that project."""
    import incremental
    if not project.plan.get("copy_of"):
        stop(f"{project.folder} is not the copy in Production: deploy does not write in it. Nothing was changed.")
    tests = Project(tests_of(project.folder))
    with incremental.one_at_a_time(project, "deploy"), part_of("deploy"):
        project.state["deploying"] = time.time()
        Project.deploys, Project.given, Project.theirs, Project.born, Project.replace = True, {}, tests.ids(), tests.where_born()[1], replace
        try:
            yield Project.given
        finally:
            Project.deploys, Project.given, Project.theirs, Project.born, Project.replace = False, {}, {}, "", False
        project.forget("deploying")


# ---------------------------------------------------------------- the steps

LOOKING = "Looking at what there is in Fabric now. It takes about half a minute, and longer if Fabric is busy..."


def read_here(plan):
    """The files and the web addresses of the plan, read on this computer. If one is not as the plan says, it stops before anything is made in Fabric."""
    found = {}
    for name, spec in plan["tables"].items() if plan["source"] in ("file", "web") else ():
        found[name] = table = sources.read(spec["from"])
        if table["header"] != [column.get("original", column_name) for column_name, column in spec["columns"].items()]:  # by the names in the file: the plan can give them others
            stop(f"the columns of {spec['from']} are not the ones in the plan. Run draft again, with --again.")
    return found


def read_there(spec):
    """A table of Fabric: where it is, and how many rows it has now."""
    source = fabric_table(spec["from"])
    return source, count_rows(source["lakehouse"], source["table"])


def bring(project):
    """The folders of the lakehouse for the data and for the numbers and, inside the first one, the files of the person."""
    files = f"{project.path('lakehouse')}/Files"

    def folder(name):
        code, text = run("mkdir", f"{files}/{name}")
        if code and "AlreadyExists" not in text:
            stop(f"could not make the folder {name} in the lakehouse.\n{text[-1200:]}")

    def upload(name):
        with tempfile.TemporaryDirectory() as temporary:
            file = pathlib.Path(temporary, f"{name}.csv")
            file.write_bytes(project.data[name]["content"])
            fab("cp", str(file), f"{files}/landing/{name}.csv", "-f")

    together(functools.partial(folder, "landing"), functools.partial(folder, "checks"))
    together(*[functools.partial(upload, name) for name in project.data if project.plan["source"] == "file"])


def write_bronze(project, places):
    """The piece that brings the data and, at the same time, what it needs in the lakehouse. places: where the connections of a dataflow are."""
    plan, state, kind = project.plan, project.state, item_of(project.plan, "bronze")

    def writer(target):
        if kind == "dataflow":
            about, mashup = definitions.dataflow(plan, state, places)
            definitions.write(target / "queryMetadata.json", about)
            definitions.write(target / "mashup.pq", mashup)
        elif kind == "copy_job":
            definitions.write(target / "copyjob-content.json", definitions.copy_job(plan, state))
        elif kind == "pipeline":
            definitions.write(target / "pipeline-content.json", definitions.pipeline(plan, state, False))
        else:
            definitions.write(target / "notebook-content.py", definitions.bronze_notebook(plan, state["sources"]))

    print(f"Writing {project.name(kind)}" + (f", and uploading {several(len(project.data), 'file')}" if plan["source"] == "file" else "") + ". It takes about half a minute...", flush=True)
    with ThreadPoolExecutor(1) as pool:
        ready = pool.submit(bring, project)
        project.publish(kind, writer, read=False)
        ready.result()


def bronze(project):
    plan, state, kind = project.plan, project.state, item_of(project.plan, "bronze")
    queries = {name: spec["query"] for name, spec in plan["tables"].items()} if plan["source"] == "connection" else {}
    copied, places, rows = queries and plan["load"] in ("copy", "copyjob"), {}, project.going["rows"] if project.going else {}
    if not project.going:
        if "lakehouse" not in state["items"]:
            print(f"Creating the lakehouse, {project.name('lakehouse')}...", flush=True)
            project.create("lakehouse", "mkdir", project.path("lakehouse"), "-P", "enableSchemas=true")
        state["sources"] = {name: {"file": f"{name}.csv", "delimiter": table["delimiter"], "encoding": table["encoding"]} for name, table in project.data.items()}
        rows = {name: len(table["rows"]) for name, table in project.data.items()}
        for name, (source, count) in zip(plan["tables"], project.answers):  # the tables of Fabric
            state["sources"][name], rows[name] = source, count
        if kind == "dataflow":
            print("Asking the source how many rows it has, and preparing the dataflow. It takes about two minutes...", flush=True)
            found = connections.count(state["workspace"], plan["connection"]["id"], queries, f"abfss://{state['workspace_id']}@onelake.dfs.fabric.microsoft.com/{state['items']['lakehouse']}/Tables/{plan['layers']['bronze']}", plan["second_connection"]["id"])
            rows, places = found["rows"], found["places"]
            if missing := [one["name"] for one in (plan["connection"], plan["second_connection"]) if one["id"] not in places]:
                stop(f"Fabric does not say where the connection {' or '.join(missing)} is. The person who runs this has to be able to use it.")
    counted = project.do("bronze", functools.partial(write_bronze, project, places),
                         f"Running the notebook. {ONE_NOTEBOOK}" if kind == "bronze_notebook" else f"Running the {'dataflow. It takes between one and five' if kind == 'dataflow' else 'copy. It takes between one and six'} minutes...",
                         meanwhile=functools.partial(connections.count, state["workspace"], plan["connection"]["id"], queries) if copied else None, rows=rows)  # the source says how many rows it has while the copy brings them
    layer, lakehouse, tables = plan["layers"]["bronze"], project.path("lakehouse"), list(plan["tables"])
    facts, columns, loaded = together(
        lambda: project.numbers("bronze") if kind == "bronze_notebook" else {},
        lambda: together(*[functools.partial(run, "table", "schema", f"{lakehouse}/Tables/{layer}/{name}", "--output_format", "json") for name in tables if queries and kind != "bronze_notebook"]),
        lambda: together(*[functools.partial(caught, functools.partial(count_rows, lakehouse, f"{layer}/{name}")) for name in tables]))
    rows |= counted["rows"] if counted else {name: table["in_the_source"] for name, table in facts.items() if "in_the_source" in table}
    for name, table in facts.items():
        if table.get("with_errors"):
            print(f"WARNING: {table['with_errors']} rows of {name} have something that Power Query cannot read. It was left empty")
    for name, (code, answer) in zip(tables, columns):  # a dataflow leaves out, without saying it, a column whose type it cannot write
        there = {field["name"] for field in json.loads(answer[answer.index("{"):])["result"]["data"]} if not code and "{" in answer else set()
        if missing := [column for column in plan["tables"][name]["columns"] if column not in there]:
            project.forget()
            stop(f"{name} arrived without {', '.join(missing)}. Nothing else was done. Bring it with a notebook (load = notebook), or take those columns out of the plan.")
    for name, count in zip(tables, loaded):
        if isinstance(count, SystemExit):
            raise count
        if None in (rows[name], count):
            print(f"{name}: loaded. The rows could not be counted from here: look at the next step")
        else:
            print(f"{name}: {rows[name]} rows in the source, {count} in {layer}. Match: {'yes' if rows[name] == count else 'NO, something is wrong'}")


def silver(project):
    for name, facts in project.notebook("silver", definitions.silver_notebook(project.plan)).items():
        print(f"{name}: {facts['rows_read']} rows read - {facts['repeated_removed']} repeated - {facts['empty_removed']} empty = {facts['rows_saved']} rows saved")
        if facts["of_them_same_key_but_different"]:
            print(f"  WARNING: {facts['of_them_same_key_but_different']} of the repeated ones had the same key but other values. Only one was kept. Ask if that is right")
        if facts["values_not_readable"]:
            print(f"  WARNING: values that did not fit their type and were left empty: {facts['values_not_readable']}")


def place(project, create=True):
    """Where the gold table goes: the lakehouse of the project, a new warehouse or database, or one that already exists.
    Without create it only asks, and does not touch state.json: None if it still has to be made."""
    plan, state = project.plan, project.state
    kind, existing = plan["destination"]["type"], plan["destination"]["existing"]
    if existing:
        target = f"{state['workspace']}.Workspace/{existing}.{kind}"
        if not fab("exists", target).lower().startswith("true"):
            stop(f"{target} does not exist, or you cannot open it. The destination has to be in the same workspace.")
    else:
        target = project.path("destination" if is_new(plan) else "lakehouse")
        if is_new(plan) and not (project.ours if create else project.is_ours)("destination"):
            if not create:
                return None
            in_time()
            print(f"Creating the destination, {state['names']['destination']}. It can take some minutes...", flush=True)
            project.create("destination", "mkdir", target)
    number, about = together(lambda: fab("get", target, "-q", "id") if existing else state["items"]["destination" if is_new(plan) else "lakehouse"], lambda: fab("get", target, "-q", "properties"))
    found = {"type": kind, "name": existing or state["names"]["destination" if is_new(plan) else "lakehouse"], "ours": not existing, "path": target, "workspace_id": state["workspace_id"], "id": number}
    for _ in range(30):  # a new one takes a moment to have its address
        about = json.loads(about)
        if kind == "Lakehouse":
            if "defaultSchema" not in about:
                stop(f"the lakehouse {found['name']} has no schemas, and this guide needs them. Choose another destination, or a new one.")
            return found
        server, database = (about.get("connectionString"), found["name"]) if kind == "Warehouse" else (about.get("serverFqdn", "").split(",")[0], about.get("databaseName"))
        if server and database:
            # a database that nobody has used for a while needs a minute to wake up: that is what the retries are for
            return found | {"url": f"jdbc:sqlserver://{server}:1433;database={{{database}}};encrypt=true;loginTimeout=180;connectRetryCount=8;connectRetryInterval=20"}
        in_time()
        time.sleep(10)
        about = fab("get", target, "-q", "properties")
    stop(f"{target} does not say its address yet. Try again in a few minutes.")


def is_there(project, table):
    """Ask the destination itself if it already has the table, and the schema. Anything but a clear no is a yes."""
    where, (schema, name) = project.state["destination"], table.split(".")
    if where["type"] == "Lakehouse":
        def found(path):
            answer = run("exists", path)[1]
            return not answer.lower().startswith("false") and "[NotFound]" not in answer
        return tuple(together(lambda: found(f"{where['path']}/Tables/{schema}/{name}"), lambda: found(f"{where['path']}/Tables/{schema}")))
    print(f"Asking {where['name']} if it already has a table called {table}. It takes about one minute...", flush=True)
    answer = run_once(project.state["workspace"], f"""import json\n\nurl = "{where['url']}"\n{definitions.SQL}\n\n\nnotebookutils.notebook.exit(json.dumps([sql("SELECT OBJECT_ID('{table}')"), sql("SELECT SCHEMA_ID('{schema}')")]))""")
    return answer[0] is not None, answer[1] is not None


def gold(project):
    plan, state = project.plan, project.state
    if not project.going:  # if not, all this was done before the run that this command waits for
        state["destination"], table = next(iter(project.answers), None) or place(project), f"{plan['layers']['gold']}.{plan['gold']['table']}"
        tables = state.setdefault("tables", [])
        if table not in tables:
            if plan["destination"]["existing"]:
                table_there, schema_there = is_there(project, table)
                if table_there:
                    stop(f"{plan['destination']['existing']} already has {table}, and this project did not create it. Nothing was changed. Choose another name for gold.table in plan.json.")
                if not schema_there:  # written down before it exists, so that it is not forgotten if the notebook fails
                    state["new_schemas"] = sorted({*state.get("new_schemas", []), plan["layers"]["gold"]})
            tables.append(table)
        project.save()
    if "incremental" in state:  # it loads only what is new: see incremental.py
        import incremental
        return incremental.step(project, "gold")
    facts = project.notebook("gold", definitions.gold_notebook(plan | {"incremental": {}}, state["destination"]))  # with a plan of new-data and no apply yet, silver keeps no history
    show(**{f"rows in {plan['layers']['silver']}": facts["rows_read"], f"rows in {plan['layers']['gold']}, one for each group": facts["rows_saved"]})
    for name, missing in facts["without_match"].items():
        print(f"rows without a match in {name}: {missing}")
    if facts["rows_added_by_the_joins"]:
        print(f"WARNING: the join repeated {facts['rows_added_by_the_joins']} rows. The totals are wrong")
    compare_gold(project, facts, sources.totals(plan))


def equal(one, *others):
    return all(math.isclose(one or 0, other or 0, rel_tol=1e-9, abs_tol=1e-6) for other in others)


def shown(total):
    """A total, as it is said: one with nothing to add up is empty, and not a zero."""
    return "empty" if total is None else round(total, 2)


def compare(name, values):
    print(f"{name}: " + ", ".join(f"{shown(total)} in {place}" for place, total in values.items()) + f". Match: {'yes' if equal(*values.values()) else 'NO, something is wrong'}")


def compare_gold(project, facts, outside=None, space=""):
    """Each total of gold next to the one of silver and, if it is known here, to what the files add up to (outside). The model is compared later with these of gold.
    If somebody changed by hand, in the notebook, how one of them is worked out, the number of the plan is no good for it. It is said, and what can be compared still is.
    A total that the notebook does not have is not compared: see not_in_gold."""
    plan, state, kind = project.plan, project.state, "gold_notebook"
    silver, gold, files = plan["layers"]["silver"], plan["layers"]["gold"], "the files, worked out here without Fabric"
    state["totals"], formulas, by_hand, checked = {}, None, [], []
    for measure in plan["gold"]["measures"]:
        column, name = definitions.measure_column(plan, measure), measure["name"]
        if column not in facts["totals_in_silver"] or column not in facts["totals_in_gold"]:
            continue
        values = {silver: facts["totals_in_silver"][column], gold: facts["totals_in_gold"][column]} | ({files: outside[name]} if outside else {})
        state["totals"][name] = values[gold]
        if equal(*values.values()):
            compare(space + name, values)
            continue
        if formulas is None:  # only now it is worth reading the notebook. If the plan has changed after the step gold, it has other formulas, and nobody changed them by hand
            of_now = (state.get("running") or {}).get("step") == "gold" or not project.of_another_plan("gold")
            there = or_else(functools.partial(project.in_fabric, kind), None) if of_now else None
            formulas = definitions.worked_out(plan, there[1]["notebook-content.py"].decode("utf-8")) if there else {}
        own = [place for place, as_planned in zip((silver, gold), formulas.get(column, ())) if not as_planned]
        rest = [place for place in values if place not in own]
        groups = [places for places in (rest, own) if len(places) > 1]
        for places in groups:
            compare(space + name, {place: values[place] for place in places})
        if own and rest:
            checked += [" with ".join(place.partition(",")[0] for place in places) for places in groups]
            by_hand.append(f"{name} is {shown(values[own[-1]])} in {own[-1]}, and with the plan it is {shown(values[rest[-1]])}. ")
    if by_hand:
        print(f"{space}NOTE: {project.name(kind)}, as it is in Fabric, was changed by hand: it does not work out its totals as plan.json says. {''.join(by_hand)}So the two cannot be compared, and only the person who changed it knows if it is right. "
              f"The rest is compared as always: {', and '.join([*dict.fromkeys(checked), f'the model with {gold}'])}. It is here: {project.link(kind)}")


def model(project):
    import incremental
    plan, state = project.plan, project.state
    before = state.get("running") or {}
    if before.get("step") != "model" or before["of"] != project.seal("model") or not project.seen.get("model", (None, True))[1]:  # if not, an earlier command wrote it, and had to end before the model had its totals
        print(f"Writing the model, {project.name('model')}, and asking it for its totals. It takes about one minute...", flush=True)
        in_time()
        project.publish("model", lambda target: definitions.model(plan, state, target), read=False)
        state["running"] = {"step": "model", "kind": "model", "started": time.time(), "of": project.seal("model")}
        project.save()
    else:
        print("The model is already written. Asking it for its totals...", flush=True)
    incremental.totals_now(project)
    names = [measure["name"] for measure in plan["gold"]["measures"]]
    with project.reading("model"):
        found, problem = ask_model(project, names)
    if problem:
        project.forget()
        stop(f"{problem}\nIf the table {plan['layers']['gold']}.{plan['gold']['table']} is in {state['destination']['name']}, sometimes it is the model that was left in a bad state: delete only the model in Fabric, {state['names']['model']}, and run this step again.")
    for name in names:
        compare(name, {"the model": found[name], plan["layers"]["gold"]: state["totals"][name]})
    if plan.get("focus"):
        import focus_plan
        focus_plan.check(project)


def ask_model(project, names):
    """The totals of the model that was written now, and what went wrong, if something did."""
    plan, state = project.plan, project.state
    base = f"groups/{state['workspace_id']}/datasets/{state['items']['model']}"
    query = "EVALUATE ROW(" + ", ".join(f'"m{number}", [{name}]' for number, name in enumerate(names)) + ")"
    if day := definitions.day_column(plan):  # how many days the report draws: a few, one point for each day
        query = query[:-1] + f', "days", DISTINCTCOUNT({day}))'
    while True:  # what is written in a warehouse or a database takes a moment to reach the copy that the model reads, and a new table, to be seen
        answer, found, problem = refresh(base, lambda: time_left() <= 0), {}, None
        if answer["status"] == "Unknown":
            in_time()
        if answer["status"] != "Completed":
            problem = f"the model could not read the table: {answer.get('serviceExceptionJson', answer['status'])}"
        else:
            row = api("powerbi", f"{base}/executeQueries", {"queries": [{"query": query}]})["results"][0]["tables"][0]["rows"][0]
            found = {name: row.get(f"[m{number}]") for number, name in enumerate(names)}  # an empty one does not come in the answer
            state["days"] = row.get("[days]")
        waited = time.time() - state["running"]["started"]  # also the time of the commands before this one: if each one began to count again, it would never say how it ended
        unseen = UNSEEN in (problem or "")
        if state["destination"]["type"] == "Lakehouse" and not unseen or not problem and all(equal(found[name], state["totals"][name]) for name in names) or waited > COPY_TAKES:
            return found, problem
        print(NOT_YET if unseen else f"The copy of {state['destination']['name']} that the model reads is not ready yet. Waiting...", flush=True)
        wait = 30 if waited < 120 else 60
        in_time(wait, "the model does not see its new table yet" if unseen else "the copy that the model reads is not ready yet")
        time.sleep(wait)


def refresh(base, enough=lambda: False):
    """Without a first refresh the model answers 'Cannot find table'. It also makes it look again at the table. enough: when to stop waiting for it.
    If there is one going on, such as the one of a command that was cut, that is the one it waits for."""
    asked = caught(lambda: api("powerbi", f"{base}/refreshes", {"type": "Full"}))
    if isinstance(asked, SystemExit) and "RefreshInProgress" not in str(asked):
        raise asked
    for _ in range(60):
        time.sleep(4)
        last = api("powerbi", f"{base}/refreshes?$top=1")["value"][0]
        if last["status"] != "Unknown" or enough():  # Unknown means it is still running
            break
    return last


def report(project):
    print(f"Writing the report, {project.name('report')}. It takes about half a minute...", flush=True)
    in_time()
    project.publish("report", lambda target: definitions.report(project.plan, project.state, target))
    if project.plan.get("focus"):
        import focus_plan
        return show(created=f"a report with {', '.join(focus_plan.in_page(project.plan))}, and a page that says how each number is read")
    names = [measure["name"] for measure in project.plan["gold"]["measures"]]
    show(created=f"a report with {', '.join(names[:4])}")
    if names[4:]:  # they are in gold and in the model, and match: without this line, nobody would know that the report does not show them
        print(f"NOTE: the report has room for four totals, the first ones in gold.measures. Not in it: {', '.join(names[4:])}. The model has them, for other reports. "
              "Say it, and ASK which four they want to see. To change them, put those first in gold.measures, and do gold, model and report again.")


def check_layout(target):
    """Fabric accepts a chart outside the page or on top of another one, and nobody sees it. Say it before uploading."""
    for page_file in (target / "definition" / "pages").glob("*/page.json"):
        page, placed = json.loads(page_file.read_text(encoding="utf-8")), []
        for file in sorted(page_file.parent.glob("visuals/*/visual.json")):
            visual = json.loads(file.read_text(encoding="utf-8"))
            name, box = visual["name"], visual["position"]
            if name != file.parent.name:
                stop(f"the name inside {file} is '{name}' and has to be '{file.parent.name}'.")
            if box["x"] < 0 or box["y"] < 0 or box["x"] + box["width"] > page["width"] or box["y"] + box["height"] > page["height"]:
                stop(f"'{name}' does not fit in the page, which is {page['width']} x {page['height']}. Move it, or make the page taller in {page_file}.")
            for other, area in placed:
                if box["x"] < area["x"] + area["width"] and area["x"] < box["x"] + box["width"] and box["y"] < area["y"] + area["height"] and area["y"] < box["y"] + box["height"]:
                    stop(f"'{name}' is on top of '{other}'. Move one of them.")
            placed.append((name, box))


def second_connection(name, load):
    """The other connection: the one with which a pipeline runs a Copy job, or a dataflow writes. It has the sign-in of the person, who creates it in Fabric."""
    found = connections.find(name)
    if load not in SECOND or found["connectionDetails"]["type"] != SECOND[load]:
        stop(f"the connection '{name}' is of type {found['connectionDetails']['type']}. " + (f"With load = {load} it has to be of type {SECOND[load]}." if load in SECOND else f"With load = {load} no other connection is needed."))
    return {"id": found["id"], "name": found["displayName"]}


def whole_chain(plan):
    """How long a pipeline takes. Measured until its numbers are here: between three and four minutes with notebooks or a copy. A Copy job and a dataflow take longer to start."""
    return "It takes between three and four minutes, and longer if Fabric is busy..." if plan["load"] in ("notebook", "copy") else "It takes between three and eight minutes..."


def pipeline(project):
    if project.plan["load"] == "copyjob" and not project.plan.get("second_connection"):
        stop("a pipeline needs a connection of type CopyJob to run a Copy job: it says with whose permission. See if they have one with: connections --search CopyJob. "
             f"To create it: connect \"{project.folder}\" --name \"<name>\" --type CopyJob --sign-in OAuth2. Then run this step again with --second \"<name>\".")
    if "incremental" in project.state:  # it loads only what is new: see incremental.py
        import incremental
        return incremental.step(project, "pipeline")

    def publish():
        print(f"Writing the pipeline, {project.name('pipeline')}. It takes about half a minute...", flush=True)
        project.publish("pipeline", lambda target: definitions.write(target / "pipeline-content.json", definitions.pipeline(project.plan, project.state, True)), read=False)
    project.do("pipeline", publish, f"Running the whole chain from the beginning. {whole_chain(project.plan)}")
    if "gold" in project.state.get("old", []):  # it has added up other data: the step model compares with these
        sums = project.numbers("gold")["totals_in_gold"]
        project.state["totals"] = {measure["name"]: sums[column] for column, measure in definitions.totals_of(project.plan).items() if column in sums}  # the others: see not_in_gold
    show(finished="the pipeline ran all its steps. It has no schedule: it runs only when somebody starts it"
         + (f". It reads the files that are already uploaded: {'a new one comes with deploy' if project.plan.get('copy_of') else 'for a new file, run bronze first'}" if project.plan["source"] == "file" else ""))


def unfinished(state):
    """What was left in the middle in a project that loads only what is new, and the command of that guide that goes on with it. None if there is nothing."""
    first, going = state.get("first_load"), state.get("loading")
    if state.get("applying"):
        return "the last apply was cut before it ended: some pieces are written and others are not. Run apply again: it goes on with the ones that are missing. After it, run makes the first load"
    if going and (going["id"] or not first):  # without its number, nobody knows if the order arrived
        return f"{'the first' if first else 'a'} load started at {moment(going['started'])}, and its numbers have not been seen yet. Do run: it waits for it if it goes on, and shows its numbers"
    if first and first["started"]:
        return "the first load did not finish, and the tables can be half done. Do run: " + ("it loads everything again" if first["full"] else "it goes on with what is missing, and then the first load is complete")
    if first and first["full"]:  # it is not the first one: they went back to a version, for example, or they changed the choices
        return "a full load is missing. The notebooks have changed, and nothing has been loaded with them yet. Do run: it loads everything again"
    if first:
        return "the first load is missing. The notebooks are ready, but nothing has been loaded with them yet. Do run: it makes the first load, which is complete"


def go_back(going):
    """How to end a back that was cut. going: what it wrote down in state.json."""
    return f"back --to {going['to']}, with the save-versions guide (/fabric-starter:save-versions): it goes on from where it was"


def print_later(project):
    """What the person asked for at the beginning, and another guide of this plugin adds."""
    done = {"new-data": "incremental" in project.state and not {"first_load", "applying"} & set(project.state), "live": "live" in project.state, "schedule": {"day": "pipeline", "min": "live_notebook"}.get(needs_in(project.plan)["fresh"]) in project.state.get("schedules", {}) or needs_in(project.plan)["fresh"] == "min" and "live_base" in project.state["items"], "care": "care_notebook" in project.state["items"]}
    for piece in route.later(needs_in(project.plan)):
        if project.plan.get("copy_of") and piece["id"] != "schedule":  # the others come with deploy
            continue
        text = piece[project.plan["language"]]
        print(f"asked for at the beginning, {'done' if done[piece['id']] else 'not done yet'}: {text['name']} ({text['tech']}), with /fabric-starter:{piece['guide']}")


def print_grow(project):
    """What can come now that the project is built: who sees what, what each thing is, its versions, Production, and other ways to look at the data."""
    rules, copies, items = project.state.get("rules") or {}, productions_of(project.folder), project.state["items"]
    there = {"who-sees": rules.get("roles"), "what-it-is": rules.get("describe"), "versions": (project.folder / ".git").exists(), "production": any((copy / "state.json").exists() for copy in copies),
             "style": project.plan.get("style"), "better-model": "star_model" in items, "print": "paper" in items}
    route.print_grow([name for name, found in there.items() if found], project.plan["language"])


def status(project):
    state, left, going, cut = project.state, unfinished(project.state), project.state.get("running"), project.state.get("back")
    following, why = project.following()
    waiting, copy = project.rules_wait(), project.plan.get("copy_of")
    deploy = copy and ("the last deploy did not finish. Do deploy again: it goes on from where it was" if "deploying" in state
                       else "nothing of it is in Fabric yet. Show them what deploy would do, with plan, and wait for their yes" if "workspace_id" not in state
                       else "it is not as its plan.json says. Show them what deploy would do, with plan, and wait for their yes" if following or waiting or "applying" in state else None)
    live = {"live_applying", "live_before", "live_remake", "live_running"} & set(state) or any(one.get("left") for one in state.get("live_files", []))
    show(project=project.plan["project"], language=project.plan["language"], workspace=project.plan["workspace"], **({"copy in Production of": tests_of(project.folder)} if copy else {}), steps_done=", ".join(state["done"]) or "none",
         next_step=f"going back to version {cut['to']} did not finish: some pieces are as that day, and others are not. Do {go_back(cut)}" if cut
         else f"with the to-production guide (/fabric-starter:to-production): {deploy}" if deploy
         else f"with the new-data guide (/fabric-starter:new-data): {left}" if left
         else f"{going['step']}. It started at {moment(going['started'])}, and its numbers have not been seen yet. Do it again: it goes on from where it was, and does nothing twice" if going
         else "with the live-data guide (/fabric-starter:live-data): the last thing that was done with the live data did not finish. Nothing is lost: its status says how to go on" if live
         else f"with the data-rules guide (/fabric-starter:data-rules): {waiting}" if waiting and following in ("model", None)
         else f"{following}. Nothing of it is in Fabric: show them the plan again, with plan, and wait for their yes" if "workspace_id" not in state
         else f"{following}, {why}" if why else following or "none, the project is built")
    if following and not why and not left and not going and not live and not copy and not cut and "workspace_id" in state:  # in a new conversation, nobody has told it yet
        route.print_piece(needs_in(project.plan), following, project.plan["language"])
    print_later(project)
    if not (following or left or going or live or waiting or copy or cut):
        print_grow(project)
    for kind in state["items"]:
        print(f"{project.name(kind)} ({project.type(kind)}): {project.link(kind)}")
    if existing := project.plan["destination"]["existing"]:
        print(f"{existing} ({project.type('destination')}), which is not of this project: " + (", ".join(state.get("tables", [])) or "nothing in it yet"))
    if state.get("live_shut"):
        import door
        print(f"\n{door.CLOSED}, with the live-data guide (/fabric-starter:live-data)")
    if "paper" in state["items"]:
        import paper
        if waiting := paper.waits(project):
            print(f"\n{waiting}, with the print-report guide (/fabric-starter:print-report)")
    if "star_model" in state["items"]:
        import star
        if waiting := star.changed_roles(project):
            print(f"\n{waiting}")


def only_files(origins, language):
    """A plan for some files that have no project, without totals, and their rows: to see what can be known with them."""
    import focus
    args = argparse.Namespace(origin=origins, lang=language, project="KPIs", workspace="", **dict.fromkeys(("connection", "to", "load", "second", "total", "by", "time", "needs")))
    plan, *_ = proposed(args, needs_of(None), say=False, totals=False)
    return plan, focus.rows_of(plan)


def kpis(args):
    """The approaches that fit some data or, with --focus, the KPIs of one: before there is a project, or for one that there is. It writes nothing."""
    import focus
    import focus_plan
    if bool(args.folder) == bool(args.origin):
        stop("say where the data is: the folder of a project or, with --from, its files.")
    if args.folder:
        project = Project(args.folder)
        plan, rows = project.plan, focus_plan.rows_there(project)
    else:
        plan, rows = only_files(args.origin, args.lang)
    if not args.focus or args.focus == "none":
        return focus_plan.table(plan, rows)
    focus_plan.details(plan, args.focus, args.column, rows)


def put_focus(project, args):
    """Put an approach in the plan of a project, or take it out: (what has to be asked). Nothing is written yet."""
    import focus
    import focus_plan
    project.stop_if_production()
    if args.focus == "none":
        focus.take_out(project.plan)
        return []
    if not (name := args.focus or (project.plan.get("focus") or {}).get("id")):
        stop("--kpi, --target and --column are of an approach, and this plan has none: say which one with --focus.")
    return focus_plan.choose(project.plan, name, args.kpi, args.target, args.column, focus_plan.rows_there(project))


def change_focus(project, args):
    """The same, and the plan is written. What is in Fabric waits for its steps."""
    doubts = put_focus(project, args)
    definitions.write(project.folder / "plan.json", project.plan)
    return doubts


def step(project, name):
    import incremental
    project.stop_if_production()
    state = project.state
    with incremental.one_at_a_time(project, name):
        pending = (state.get("running") or {}).get("step")
        needed = [other for other in STEPS[: STEPS.index(name)] if not (name == "pipeline" and other in ("model", "report"))]
        if missing := [other for other in needed if other not in state["done"] or other == pending]:
            stop(f"the step '{missing[0]}' goes first." + (" It was started, and its numbers have not been seen yet." if missing[0] == pending else ""))
        if problems := validate(project.plan):
            stop("the plan is not ready.\n" + "\n".join(f"FIX: {problem}" for problem in problems))
        if name in ("model", "report") and (left := unfinished(state)):  # gold can still be as it was before the last apply
            stop(f"the new-data guide (/fabric-starter:new-data) goes first: {left}. Nothing was changed.")
        old = [other for other in project.out_of_date() if name != "pipeline" or project.of_another_plan(other) or other not in state.get("old", [])]  # the pipeline makes the data of the others again, but with the notebooks that there are
        if first := next((other for other in needed if other in old), None):
            if first == "model" and (waiting := project.rules_wait()):
                stop(f"the data-rules guide (/fabric-starter:data-rules) goes first: {waiting}. Nothing was changed.")
            stop(f"the step '{first}' goes first: it was done before the last change, and what it has is from then. Nothing was changed.")
        if "incremental" in state and name in ("bronze", "silver"):
            incremental.step(project, name)  # it says what to do instead
        print(LOOKING, flush=True)
        project.data, project.going = read_here(project.plan) if name == "bronze" else {}, None  # what an earlier step of this same command waited for is not of this one
        project.begin()
        if "incremental" in state and name == "pipeline":  # it looks at all its pieces itself
            there = project.is_ours("lakehouse")
        else:
            there, project.answers = project.first_look(name, *([functools.partial(read_there, spec) for spec in project.plan["tables"].values()] if name == "bronze" and project.plan["source"] == "fabric"
                                                                else [functools.partial(place, project, create=False)] if name == "gold" else []))
        if not there:
            state["items"].pop("lakehouse", None)
            if name != "bronze":
                stop("the lakehouse of this project is not there any more. Remove the project and build it again.")
            state["done"] = []  # everything that was done was in it
        if failed := next((answer for answer in project.answers if isinstance(answer, SystemExit)), None):
            raise failed
        globals()[name](project)
        if name == "gold" and project.plan.get("focus"):
            import focus_plan
            focus_plan.seen_in_gold(project)
        if name == "gold" and (lacks := project.not_in_gold()):
            project.forget()  # the next command begins again
            project.left_out(lacks, "in the numbers that they leave, in their last cell. Gold was written again with them")
        state["done"] = [other for other in STEPS if other in state["done"] or other == name]
        state["old"] = [other for other in state.get("old", []) if other != name and not (name == "pipeline" and other in ("silver", "gold"))]
        if name in ("silver", "gold", "model", "report"):
            state.setdefault("made", {})[name] = made_of(project.plan, name)
        state.pop("running", None)
        project.save()
    following, why = project.following()
    show(open_it=project.link(name if name in KINDS else "destination" if name == "gold" and not (state["destination"]["ours"] and state["destination"]["type"] == "Lakehouse") else "lakehouse"),
         next_step=f"{following}{', ' * bool(why)}{why}. Show this result to the person first, and wait for their yes (unless they asked for every step in a row)" if following else "none, the project is built")
    if is_a_part():
        return
    if following:
        if not why:
            route.print_piece(needs_in(project.plan), following, project.plan["language"])
    else:
        print_later(project)
        if first := next(iter(route.later(needs_in(project.plan))), None):
            route.print_piece(needs_in(project.plan), first["id"], project.plan["language"])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check").add_argument("--workspace")
    seen = commands.add_parser("look")
    seen.add_argument("origin", nargs="*")
    seen.add_argument("--from", dest="chosen", nargs="+", default=[])
    seen.add_argument("--connection")
    seen.add_argument("--workspace")
    for name in ("connections", "connection-types"):
        commands.add_parser(name).add_argument("--search", nargs="+", default=[])
    link = commands.add_parser("connect")
    link.add_argument("folder")
    link.add_argument("--name", required=True)
    link.add_argument("--type", required=True)
    link.add_argument("--fields", nargs="*", default=[])
    link.add_argument("--sign-in", default="Anonymous")
    new = commands.add_parser("draft")
    new.add_argument("folder")
    new.add_argument("--project", required=True)
    new.add_argument("--again", action="store_true")
    new.add_argument("--workspace", required=True)
    new.add_argument("--from", dest="origin", nargs="+", required=True)
    new.add_argument("--connection")
    new.add_argument("--to")
    new.add_argument("--load", choices=list(LOADS))
    new.add_argument("--needs", nargs="+")
    new.add_argument("--second")
    new.add_argument("--total", nargs="+")
    new.add_argument("--by", nargs="+")
    new.add_argument("--time", choices=["day", "month"])
    new.add_argument("--lang", choices=list(definitions.TEXTS), default=system_language() if system_language() in definitions.TEXTS else "en")
    fits = commands.add_parser("kpis")
    fits.add_argument("folder", nargs="?")
    fits.add_argument("--from", dest="origin", nargs="+")
    fits.add_argument("--lang", choices=list(definitions.TEXTS), default=system_language() if system_language() in definitions.TEXTS else "en")
    for one in (new, fits):
        one.add_argument("--focus")
        one.add_argument("--column", nargs="+")
    new.add_argument("--kpi", nargs="+")
    new.add_argument("--target", nargs="+")
    begun = commands.add_parser("start")
    begun.add_argument("words", nargs="*")
    begun.add_argument("--again", action="store_true")
    begun.set_defaults(lang=system_language() if system_language() in definitions.TEXTS else "en")
    chosen = commands.add_parser("route")
    chosen.add_argument("--needs", nargs="*")
    chosen.add_argument("--lang", choices=list(definitions.TEXTS), default=system_language() if system_language() in definitions.TEXTS else "en")
    for name in ("plan", *STEPS, "status"):
        one = commands.add_parser(name)
        one.add_argument("folder")
        if name in ("plan", "pipeline"):
            one.add_argument("--second")
        if name == "plan":
            one.add_argument("--focus")
            for option in ("--kpi", "--target", "--column"):
                one.add_argument(option, nargs="+")
        if name in STEPS:
            one.add_argument("--replace", action="store_true")
    args = parser.parse_args()
    if args.command == "look":
        args.origin += args.chosen
    try:
        if args.command == "start":
            answers, strange = route.heard(args.words)
            if here := already_here(answers["project"]) if "project" in answers and not args.again else []:
                return print("\n".join(f"ALREADY HERE: {name}, in {where}." for name, where, _ in here)
                             + "\nASK before anything else: do they want to go on with it, or make a new one? Nothing was changed."
                             + f'\nTo go on with it, ask nothing else: status "{here[0][2]}". For a new one, ask for another name, and run start again with it.'
                             + ("" if any((folder / "state.json").exists() for _, _, folder in here) else " They can also keep this name, because nothing of that project is in Fabric: "
                                "then run start again with --again, and draft with --again too."))
            check(answers.get("workspace"))
            return route.print_start(answers, strange, answers.get("lang", args.lang))
        if getattr(args, "workspace", None) and args.command != "check":  # its name, also when they give its id or the address of a page in it
            args.workspace = workspace_name(args.workspace)
        if args.command == "check":
            sys.exit(not check(args.workspace))
        if args.command == "route":
            return route.print_questions(args.lang) if args.needs is None else route.print_map(needs_of(args.needs), args.lang, bool(args.needs))
        if args.command == "connections":
            return connections.search(args.search)
        if args.command == "connection-types":
            return connections.print_types(args.search)
        if args.command == "connect":
            if wrong := [field for field in args.fields if "=" not in field]:
                stop(f'write each field as "name=value": {", ".join(wrong)}')
            return connections.connect(args.folder, args.name, args.type, dict(field.split("=", 1) for field in args.fields), args.sign_in)
        if args.command == "look" and args.connection:
            if not args.workspace:
                stop("to look behind a connection, say also the workspace: --workspace. It is where the temporary notebook runs.")
            look_behind(args.workspace, args.connection, args.origin)
            if args.origin:
                print(ASK_NEEDS)
            return
        if args.command == "look" and not args.origin:
            stop("say what to look at: a file, a web address, a table in Fabric, or --connection.")
        if args.command == "look":
            example = [str(EXAMPLE / lang / file) for lang in ("es", "en") for file in EXAMPLES[lang]["files"]]
            for origin in (example if args.origin == ["example"] else args.origin):
                print_look(look(origin))
            if args.origin != ["example"]:
                return print(ASK_NEEDS)
            for lang, one in EXAMPLES.items():
                print(f"\nPropose these totals in {route.LANGUAGES[lang]}, by {', '.join(one['by'])}: " + " · ".join(f"{total['name']} = {total.get('sum', 'count')}" for total in one["measures"]))
            return
        if args.command == "draft":
            return draft(args)
        if args.command == "kpis":
            return kpis(args)
        project = Project(args.folder)
        if args.command == "status":
            return status(project)
        if getattr(args, "second", None):
            project.stop_if_production()
            project.plan["second_connection"] = second_connection(args.second, project.plan["load"])
            definitions.write(project.folder / "plan.json", project.plan)
        if args.command == "plan":
            doubts = change_focus(project, args) if args.focus or args.kpi or args.target or args.column else []
            ready = print_plan(project.plan, bool(doubts))
            if ready and (again := [name for name in STEPS if name in project.out_of_date()]) and (args.focus or args.kpi or args.target or args.column):
                print(f"NOTE: this project is already in Fabric, and nothing of it has changed yet. With their yes, these steps go again: {', '.join(again)}. The names, the places and the links stay the same")
            for doubt in doubts:
                print(f"ASK before anything else: {doubt}")
            sys.exit(not ready)
        if args.command == "model" and (waiting := project.rules_wait()):  # this step would put them without their yes
            stop(f"the data-rules guide (/fabric-starter:data-rules) goes first: {waiting}. Nothing was changed.")
        project.replace = args.replace
        step(project, args.command)
    except SourceError as error:
        stop(str(error))


if __name__ == "__main__":
    speak()
    main()
