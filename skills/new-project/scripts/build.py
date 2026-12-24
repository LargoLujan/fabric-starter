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
  build.py plan FOLDER                                  check plan.json and show it (changes nothing)
  build.py bronze|silver|gold|model|report|pipeline FOLDER      the steps, in this order
  build.py status FOLDER                                what exists and where (changes nothing)

--from accepts CSV, Excel, JSON and Parquet files (several that are the same table with a *: "sales_*.csv"), web addresses of a CSV, tables in Fabric written as
"workspace/lakehouse/schema/table", or the word example. With --connection, the names that look gives,
or a file that ends in .pq with a Power Query query. To delete everything there is remove.py.
Needs the Fabric CLI (fab), already signed in.
"""
import argparse
import datetime
import functools
import hashlib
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
from fabric import BUSY, api, count_rows, fab, run, run_once, several, show, stop, together
from sources import SourceError, safe_name

EXAMPLE = pathlib.Path(__file__).resolve().parents[1] / "example"
EXAMPLES = {
    "en": {"files": ["sales.csv", "products.csv"], "by": ["date", "product", "category"], "measures": [{"name": "Revenue", "sum": "units * price"}, {"name": "Units sold", "sum": "units"}]},
    "es": {"files": ["ventas.csv", "productos.csv"], "by": ["fecha", "producto", "categoria"], "measures": [{"name": "Ventas", "sum": "unidades * precio"}, {"name": "Unidades vendidas", "sum": "unidades"}]},
}
STEPS = ["bronze", "silver", "gold", "model", "report", "pipeline"]
KINDS = {"lakehouse": "Lakehouse", "destination": None, "bronze_notebook": "Notebook", "copy_job": "CopyJob", "dataflow": "Dataflow", "silver_notebook": "Notebook", "gold_notebook": "Notebook", "pipeline": "DataPipeline", "model": "SemanticModel", "report": "Report", "care_notebook": "Notebook", "live_notebook": "Notebook", "live_stream": "Eventstream", "live_house": "Eventhouse", "live_base": "KQLDatabase", "live_queries": "KQLQueryset"}
LIVE = {"live_notebook": "notebook", "live_stream": "stream", "live_house": "house", "live_base": "house", "live_queries": "queries"}  # the items of the live data, and the part of state["live"] with the name of each one
LINKS = {"Lakehouse": "lakehouses/{}", "Warehouse": "warehouses/{}", "SQLDatabase": "sqldatabases/{}", "Notebook": "synapsenotebooks/{}", "DataPipeline": "pipelines/{}", "CopyJob": "copyjobs/{}", "Dataflow": "dataflows-gen2/{}", "SemanticModel": "datasets/{}/details", "Report": "reports/{}", "Eventstream": "eventstreams/{}", "Eventhouse": "eventhouses/{}", "KQLDatabase": "databases/{}", "KQLQueryset": "queryworkbenches/{}"}
DESTINATIONS = {"lakehouse": "Lakehouse", "warehouse": "Warehouse", "sqldatabase": "SQLDatabase"}
LOADS = {"notebook": "bronze_notebook", "copy": None, "copyjob": "copy_job", "dataflow": "dataflow"}  # the ways of bringing the data, and the item that each one needs. A copy is part of the pipeline
SECOND = {"copyjob": "CopyJob", "dataflow": "Lakehouse"}  # the type of the other connection that they need, and it has the sign-in of the person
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
    needs = needs_of(args.needs)
    if needs["code"] == "no" and args.load in (None, "notebook") and not any(kind_of(origin) == "web" for origin in args.origin if origin != "example"):
        stop("they said without code, and a notebook is code. Say the way with --load: copy (from files and tables in Fabric), copyjob or dataflow. 'How to bring it' says which ones fit the source. Only if they have changed their mind, after you told them why, write code=yes.")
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
        else:
            print_look(found)
    main = max(tables, key=lambda name: facts[name]["rows"] or 0)
    columns, joins, reached = tables[main]["columns"], [], [main]
    for start in reached:  # it grows while it is read: a table joined to the main one can point to another one, like sales → products → categories
        for name, table in tables.items():
            if name not in reached and len(table["key"]) == 1 and (column := pointer(tables[start], name, table)):
                joins.append({"table": name, **({} if start == main else {"from": start}), "main_column": column, "lookup_column": table["key"][0]})
                reached.append(name)
    renamed, first = repeated(tables, facts, main, joins, args.lang)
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
        plan["gold"] |= {"by": example["by"], "measures": example["measures"]}
    else:
        linked = {join["main_column"] for join in joins} | {join["lookup_column"] for join in joins} | set(tables[main]["key"])
        every = {name: facts[table]["columns"][name] for table in [main, *(join["table"] for join in joins)] for name in tables[table]["columns"]}
        dates = [name for name, column in every.items() if column["type"] in ("date", "datetime")][:1]
        groups = [name for name, column in every.items() if column["type"] == "text" and name not in linked and 1 < column.get("different", 2) <= 50 and column.get("empty", 0) <= (facts[main]["rows"] or 0) * 0.2][:2]
        numbers = [name for name, column in columns.items() if column["type"] in ("integer", "decimal") and name not in linked and not CODES.fullmatch(name)][:2]
        days = every[dates[0]].get("different", 1000) if dates else 0
        plan["gold"] |= {"by": dates + groups, "time": "month" if days > 100 else "day", "measures": [{"name": definitions.label(plan, name), "sum": name} for name in numbers] + [{"name": definitions.TEXTS[args.lang]["rows"], "count": True}]}
    if args.total:
        totals = [[part.strip() for part in total.split("=", 1)] for total in args.total]
        if any(len(total) != 2 for total in totals):
            stop('write each total as "Name=calculation", for example "Sales=units * price" or "Orders=count".')
        totals = [[name, sum_ if sum_ == "count" else re.sub(r"[A-Za-z_]\w*", lambda word: first.get(word.group(0), word.group(0)), sum_)] for name, sum_ in totals]
        plan["gold"]["measures"] = [{"name": name, "count": True} if sum_ == "count" else {"name": name, "sum": sum_} for name, sum_ in totals]
    plan["gold"] |= {field: value for field, value in (("by", args.by), ("time", args.time)) if value}
    for measure in plan["gold"]["measures"]:  # a row without the number to add up is of no use. A gap in any other column is not a reason to lose a row
        if "sum" in measure:
            for column in sources.columns_in(measure["sum"], sources.all_columns(plan)):
                if column in columns and column not in tables[main]["required"] and 0 < facts[main]["columns"][column].get("empty", 0) <= (facts[main]["rows"] or 0) * 0.05:
                    tables[main]["required"].append(column)
    definitions.write(folder / "plan.json", plan)
    print()
    show(plan_written_in=folder / "plan.json")
    asks = []
    for name, found in facts.items():
        asks += [f"in {name}, {note[5:]}" for note in found.get("notes", []) if note.startswith("ASK")]  # the other notes were said when the source was looked at
        if not found["key"] and not any("is it the key" in note for column in found["columns"].values() for note in column["notes"]):
            asks.append(f"in {name}, which column cannot repeat? Put it in its key in plan.json, or leave it empty if only identical rows are repeated")
        asks += [f"in {name}, column {column}: {note[5:]}" for column, details in found["columns"].items() for note in details["notes"] if note.startswith("ASK")]
    print_plan(plan, bool(asks))
    for column in dict.fromkeys(column for _, column in renamed):
        print(f"NOTE: {column} is in more than one table, so it has the name of its table: "
              + ", ".join(f"{new_name} in {name}" for (name, old), new_name in renamed.items() if old == column) + ". Say it to the person")
    for ask in asks:
        print(f"ASK before anything else: {ask}")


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
            need(isinstance(table.get("opens"), dict), f"'{name}' cannot come with a copy: {table.get('opens') or 'write the plan again with draft'}. It is a limit of this guide or of the copies, and a notebook can bring it: load = notebook.")
    need(plan["destination"]["type"] in DESTINATIONS.values(), f"destination.type has to be one of: {', '.join(DESTINATIONS.values())}.")
    expected = set(KINDS) - {*LIVE, "care_notebook"} - ({item for item in LOADS.values() if item} - {LOADS.get(plan["load"])}) - (set() if is_new(plan) else {"destination"})
    need(set(names) == expected, f"names has to have exactly: {', '.join(sorted(expected))}.")
    for kind, name in names.items():
        need(simple.fullmatch(name) if kind in ("lakehouse", "destination") else re.fullmatch(r"\w[\w -]{0,99}", name), f"'{name}' is not a valid name for the {kind}. Use letters, numbers and _.")
    notebooks = [name.lower() for kind, name in names.items() if kind.endswith("_notebook")]
    need(len(set(notebooks)) == len(notebooks), "The notebooks need different names.")
    layers = list(plan["layers"].values())
    need(len({layer.lower() for layer in layers}) == 3, "The three layers need different names.")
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
                sources.parse(measure["sum"], columns)
            except SourceError as error:
                problems.append(str(error))
    dated = any(columns.get(name, {}).get("type") in ("date", "datetime") for name in gold["by"])
    final = [*gold["by"], *([definitions.TEXTS[plan["language"]]["month"]] if dated and plan["language"] in definitions.TEXTS else []), *(safe_name(measure.get("name", "")) for measure in gold["measures"])]
    need(len(set(final)) == len(final), "Two columns or totals of the gold table have the same name.")
    return problems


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
    who = {"Warehouse": "sql", "SQLDatabase": "app"}.get(plan.get("destination", {}).get("type"), "report")  # what is built says it better than an answer, and a project of before has no answers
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
        print("- " + total.format(measure["name"], measure.get("sum", count)))
    by = ", ".join(gold["by"])
    dated = any(column["type"] in ("date", "datetime") for name, column in sources.all_columns(plan).items() if name in gold["by"])
    print("- " + (seen.format(by, month if gold.get("time") == "month" else day) if dated else seen.split(".")[0].format(by) + "."))
    if alone := [name for name in plan["tables"] if name != gold["main"] and name not in {join["table"] for join in gold["joins"]}]:
        print(f"ASK: how is {', '.join(alone)} joined to {gold['main']}, or to a table already joined to it? Until then it is loaded but not used")
    if hidden := hidden_columns(plan):
        print(f"NOTE: gold cannot use {', '.join(hidden)}: a table before it has a column with the same name. To use one, give it another name in tables.<table>.columns, keeping its original")
    problems = validate(plan)
    print("\n" + ("\n".join(f"FIX: {problem}" for problem in problems) or (
        "The plan is not ready yet: the questions below, with ASK, go first. Nothing has been created yet.\nNext: ask them, write each answer in plan.json, and run plan. It says when it is ready, and prints the one to show." if asks else
        "The plan is ready. Nothing has been created yet.\nNext: copy to the person the table and the lines above word for word, with every name, and ask if it is right or if they want other names.")))
    return not problems


# ---------------------------------------------------------------- the project folder

def mark(target):
    """What the files of a piece are like now: changes by hand are seen by it."""
    return hashlib.sha256(b"".join(file.read_bytes() for file in sorted(target.rglob("*")) if file.is_file())).hexdigest()


class Project:
    """A folder with plan.json (what was agreed), state.json (what exists in Fabric) and fabric/ (the files of each item)."""

    def __init__(self, folder):
        self.folder = pathlib.Path(folder)
        if not (self.folder / "plan.json").exists():
            stop(f"{self.folder} is not a project: it has no plan.json. Check the folder, or make the project first with the new-project guide (/fabric-starter:new-project).")
        try:
            self.plan = json.loads((self.folder / "plan.json").read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            stop(f"plan.json is not well written: {error}")
        missing = [part for part in ("workspace", "destination", "names", "layers", "tables", "gold") if not isinstance(self.plan, dict) or part not in self.plan]
        if missing:  # changed by hand
            stop(f"plan.json is not a plan of this guide: it has no {', '.join(missing)}. Undo the change by hand, or write it again with draft.")
        state = self.folder / "state.json"
        try:
            self.state = json.loads(state.read_text(encoding="utf-8")) if state.exists() else {"items": {}, "done": [], "written": {}}
        except json.JSONDecodeError as error:
            stop(f"state.json is not well written: {error}. It is the list of what the project created in Fabric: undo the change by hand.")

    def save(self):
        definitions.write(self.folder / "state.json", self.state)

    def type(self, kind):
        return KINDS[kind] or self.plan["destination"]["type"]

    def name(self, kind):
        """The name of an item. The ones of the live data and of the care are not in the plan of always: live.py and care.py give them their names."""
        if kind == "care_notebook":
            return self.state["care"]["notebook"]
        return self.state["live"][LIVE[kind]] if kind in LIVE else self.state["names"][kind]

    def path(self, kind):
        return f"{self.state['workspace']}.Workspace/{self.name(kind)}.{self.type(kind)}"

    def link(self, kind):
        item = self.state["items"].get(kind) or self.state["destination"]["id"]
        return f"https://app.fabric.microsoft.com/groups/{self.state['workspace_id']}/" + LINKS[self.type(kind)].format(item)

    def exists(self, kind):
        answer = fab("exists", self.path(kind)).lower()
        if not answer.startswith(("true", "false")):  # any other answer is not a no: without a clear one, nothing is touched or forgotten
            stop(f"Fabric did not say if {self.path(kind)} exists. Nothing was changed. Try again.\n{answer[-600:]}")
        return answer.startswith("true")

    def is_ours(self, kind):
        """True if the item exists and this project created it, False if it does not exist. If it is of somebody else, stop. It only asks."""
        if not self.exists(kind):
            return False
        if fab("get", self.path(kind), "-q", "id") != self.state["items"].get(kind):
            stop(f"{self.path(kind)} already exists and this project did not create it. Nothing was changed. Choose another name in plan.json.")
        return True

    def ours(self, kind):
        """The same, and an item that does not exist any more is forgotten."""
        if not self.is_ours(kind):
            self.state["items"].pop(kind, None)
            return False
        return True

    def recover(self):
        """If the last run was cut while it was creating an item, that item is ours too."""
        kind = self.state.get("creating")
        if kind and self.exists(kind):
            self.state["items"][kind] = fab("get", self.path(kind), "-q", "id")
        self.state.pop("creating", None)
        self.save()

    def begin(self):
        """The first time, keep the names that were agreed. Later, say it if they have changed."""
        agreed = {"workspace": self.plan["workspace"], "names": self.plan["names"], "layers": self.plan["layers"], "goes_to": self.plan["destination"]}
        if "workspace_id" in self.state:
            if any(self.state[field] != value for field, value in agreed.items()):
                stop("the names or the destination in plan.json are not the ones of the items that already exist. Put them back, or remove the project and build it again.")
            return self.recover()
        if not check(self.plan["workspace"]):
            sys.exit(1)
        self.state |= agreed | {"workspace_id": fab("get", f"{self.plan['workspace']}.Workspace", "-q", "id")}
        self.save()

    def create(self, kind, *args):
        """Run the fab command that creates or updates an item, without ever touching one that is not ours."""
        target, there = self.path(kind), self.ours(kind)
        if not there:
            self.state["creating"] = kind
            self.save()
        for attempt in range(20):
            code, text = run(*args)
            if not code:
                break
            if "ItemDisplayNameNotAvailableYet" not in text:
                self.recover()
                stop(f"could not create {target}.\n{text[-1200:]}")
            if not attempt:
                print("This name was deleted a moment ago and Fabric has not freed it yet. Waiting...", flush=True)
            time.sleep(20)
        else:
            self.recover()
            stop(f"Fabric has not freed the name {target} yet. Try again in a few minutes.")
        if not there:  # writing on an item does not change its id
            self.state["items"][kind] = fab("get", target, "-q", "id")
        self.state.pop("creating", None)
        self.save()

    def look_at(self, kinds):
        """How each piece is now in Fabric, asked all at the same time: its content (None if it cannot be read), and if it is there and is ours."""
        there = [kind for kind in kinds if self.state["items"].get(kind)]
        found = together(*[functools.partial(self.in_fabric, kind) for kind in there], *[functools.partial(self.is_ours, kind) for kind in there])
        seen = {kind: (found[number], found[number + len(there)]) for number, kind in enumerate(there)}
        for kind, (now, mine) in seen.items():
            if mine and now is None and self.state.get("in_fabric", {}).get(kind):  # it could be read before: without it, a change made there would be lost
                seen[kind] = self.in_fabric(kind), mine
        return {kind: (None, False) for kind in kinds} | seen

    def changed_in_fabric(self, kind, *given):
        """A notebook or the pipeline that the person changed in Fabric itself, after the guide wrote it, is brought here.
        Then it counts as changed by hand, and writing it again does not lose the change. given: its content, if it was already asked for."""
        target = self.folder / "fabric" / f"{self.name(kind)}.{self.type(kind)}"
        seen = self.state.get("in_fabric", {}).get(kind)
        if not seen or not self.state["items"].get(kind) or not target.exists() or mark(target) != self.state["written"].get(kind):  # changed here by hand: that one goes
            return False
        now = given[0] if given else self.in_fabric(kind)
        if now is None or now[0] == seen:  # not there any more (it is written again), or as the guide left it
            return False
        for name, text in now[1].items():
            (target / name).write_bytes(text.encode("utf-8"))
        print(f"{self.name(kind)} was changed in Fabric itself. The change is kept: it is now in {target}, and counts as a change by hand.", flush=True)
        return True

    def in_fabric(self, kind):
        """The content of an item as Fabric has it: its mark, and the text of each of its files. None if it cannot be read."""
        names = {"Notebook": ["notebook-content.py"], "DataPipeline": ["pipeline-content.json"], "CopyJob": ["copyjob-content.json"], "Dataflow": ["mashup.pq", "queryMetadata.json"]}.get(KINDS.get(kind))
        if not names:
            return None
        with tempfile.TemporaryDirectory() as temporary:
            code, _ = run("export", self.path(kind), "-o", temporary, *(["--format", ".py"] if KINDS[kind] == "Notebook" else []), "-f")
            found = {name: next(pathlib.Path(temporary).rglob(name), None) for name in names}
            if code or None in found.values():
                return None
            texts = {name: file.read_text(encoding="utf-8").replace("\r\n", "\n") for name, file in found.items()}
        canonical = "".join(json.dumps(json.loads(text), sort_keys=True) if name.endswith(".json") else text for name, text in texts.items())
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest(), texts

    def publish(self, kind, writer, *seen):
        """Write the files of an item and upload them. seen: how it is now, if look_at has already asked."""
        self.publish_all({kind: writer}, {kind: seen[0]} if seen else None)

    def publish_all(self, writers, seen=None):
        """Write the files of each item, with its own function, and upload them. What the person has changed by hand, here or in Fabric, is respected.
        What is already in Fabric goes all at the same time: almost all of that time is waiting. A new item goes alone, because state.json has to say
        which one is being made. An item that is as it has to be, here and in Fabric, is not uploaded again: an apply that was cut goes on where it was.
        It returns how many it wrote."""
        seen, done, same, there = seen or self.look_at(writers), 0, 0, {}

        def said(kind, how):
            nonlocal done
            done += 1
            if len(writers) > 1:
                print(f"  {done} of {len(writers)}: {self.name(kind)}, {how}", flush=True)

        for kind, writer in writers.items():  # in their order: the pipeline needs the ids of the notebooks
            (now, mine), target = seen[kind], self.folder / "fabric" / f"{self.name(kind)}.{self.type(kind)}"
            if not mine:
                self.state["items"].pop(kind, None)
            self.changed_in_fabric(kind, now)
            before = self.state["written"].get(kind) if target.exists() else None
            if target.exists() and mark(target) != before:
                print(f"Using your changes in {target}", flush=True)
                before = None
            else:
                shutil.rmtree(target, ignore_errors=True)
                definitions.platform(target, KINDS[kind], self.name(kind))
                writer(target)
                self.state["written"][kind] = mark(target)
            if kind == "report":
                check_layout(target)
            if mine and now and before == self.state["written"][kind] and now[0] == self.state.get("in_fabric", {}).get(kind):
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
            self.keep_mark(kind, self.in_fabric(kind))
            said(kind, "made")
        failed = {}
        with ThreadPoolExecutor(max(1, len(there))) as pool:
            going = {pool.submit(self.upload, kind, order): kind for kind, order in there.items()}
            for one in as_completed(going):
                problem, now = one.result()
                if problem:
                    failed.setdefault(problem[-1200:], []).append(self.name(going[one]))
                else:
                    self.keep_mark(going[one], now)
                    said(going[one], "written")
        self.save()
        if failed:
            stop("could not write " + "\n".join(f"{', '.join(names)}: {problem}" for problem, names in failed.items()) + "\nThe other pieces are written. Do this step again: it goes on with the ones that are missing.")
        return len(writers) - same

    def upload(self, kind, order):
        """Write on an item that already exists, and read it again. What went wrong, if something did, and what Fabric has now. It does not touch state.json."""
        for wait in (10, 20, 0):  # with several fab at once, one can find its sign-in busy. The same content twice leaves the same, so it can be sent again
            try:
                code, text = run(*order)
                if not code:
                    return "", self.in_fabric(kind)
            except SystemExit as error:  # there is no connection. It is said when the others end
                return str(error).removeprefix("STOPPED: "), None
            if not wait or BUSY not in text:
                return text, None
            time.sleep(wait)

    def keep_mark(self, kind, now):
        """What Fabric has just after writing an item: a change made there later is seen against it."""
        if now:
            self.state.setdefault("in_fabric", {})[kind] = now[0]
        else:  # not read: an old mark would see a change that nobody made
            self.state.get("in_fabric", {}).pop(kind, None)
        self.save()

    def notebook(self, layer, content):
        """Upload a notebook, run it and return what it counted."""
        kind = f"{layer}_notebook"
        self.publish(kind, lambda target: definitions.write(target / "notebook-content.py", content))
        print(f"Running the notebook. {ONE_NOTEBOOK}", flush=True)
        self.run_job(kind)
        with tempfile.TemporaryDirectory() as temporary:
            fab("cp", f"{self.path('lakehouse')}/Files/checks/{layer}.json", temporary, "-f")
            return json.loads(next(pathlib.Path(temporary).rglob("*.json")).read_text(encoding="utf-8"))

    def run_job(self, kind):
        if self.type(kind) in ("CopyJob", "Dataflow"):
            return self.run_item(kind)
        code, text = run("job", "run", self.path(kind), "--timeout", "1800")
        self.deleted_in_fabric(kind, code, text)
        if code or "Failed" in text:
            stop(f"{self.name(kind)} did not finish well.\n{self.reason(kind) or self.last_failure(kind) or text[-800:]}\nIt is here: {self.link(kind)}")

    def runs(self, kind):
        return api("fabric", f"workspaces/{self.state['workspace_id']}/items/{self.state['items'][kind]}/jobs/instances")["value"]

    def last_failure(self, kind):
        """What Fabric itself says of the last run: a copy leaves no reason of its own in the lakehouse."""
        try:
            return ((self.runs(kind) or [{}])[0].get("failureReason") or {}).get("message", "")
        except SystemExit:
            return ""

    def run_item(self, kind):
        """Run an item that the Fabric CLI does not know how to run, and wait for it."""
        before = {one["id"] for one in self.runs(kind)}
        code, text = run("api", "-A", "fabric", f"workspaces/{self.state['workspace_id']}/items/{self.state['items'][kind]}/jobs/instances?jobType={'Refresh' if self.type(kind) == 'Dataflow' else 'Execute'}", "-X", "post")
        self.deleted_in_fabric(kind, code, text)
        if code or not re.search(r'"status_code": 20\d', text):
            stop(f"{self.name(kind)} could not start.\n{text[-800:]}")
        for _ in range(360):  # one hour
            time.sleep(10)
            try:
                now = self.runs(kind)
            except SystemExit:  # one question without an answer does not stop what is running
                continue
            if new := [one for one in now if one["id"] not in before]:
                if new[0]["status"] == "Completed":
                    return
                if new[0]["status"] in ("Failed", "Cancelled", "Deduped"):
                    said = (new[0].get("failureReason") or {}).get("message") or new[0]["status"]
                    if self.type(kind) == "Dataflow" and "Something went wrong" in said:  # that is all that Fabric says when it cannot write
                        said += f"\nFabric gives no reason. The usual one is that the sign-in of the connection '{self.plan['second_connection']['name']}' has expired: {connections.PORTAL}, that connection, Settings, Edit credentials ('Editar credenciales' in Spanish)."
                    stop(f"{self.name(kind)} did not finish well: {said}\nIt is here: {self.link(kind)}")
        stop(f"{self.name(kind)} has been running for an hour. Look at it here: {self.link(kind)}")

    def deleted_in_fabric(self, kind, code, text):
        if code and ("NotFound" in text or "could not be found" in text):
            again = "pipeline" if kind == "pipeline" else "apply, of the new-data guide" if "incremental" in self.state else kind.split("_")[0]
            stop(f"{self.name(kind)} is not in Fabric any more: it was deleted there. Nothing was loaded. Make it again with the step {again}, and then load again.")

    def reason(self, kind):
        """What went wrong, as the notebooks left it written. The pipeline can fail in any of them."""
        found = []
        with tempfile.TemporaryDirectory() as temporary:
            for layer in ("bronze", "silver", "gold") if kind == "pipeline" else (kind.split("_")[0],):
                if not run("cp", f"{self.path('lakehouse')}/Files/checks/error_{layer}.txt", temporary, "-f")[0]:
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
    problems = []
    print(f"Language of this computer: {system_language() or 'unknown'}")
    print(f"Python: {sys.version.split()[0]}")
    try:
        if not shutil.which("fab"):
            problems.append("The Fabric CLI is missing. Run: pip install ms-fabric-cli")
        elif "Logged In: True" not in run("auth", "status")[1]:
            problems.append("You are not signed in to Fabric. Run in a terminal: fab auth login")
        else:
            print("Fabric CLI: installed and signed in")
            if workspace := workspace_name(workspace):  # also from its id, or from the address of a page in it
                code, text = run("get", f"{workspace}.Workspace", "-q", ".")
                if code and not re.search("NotFound|Forbidden|InsufficientPrivileges", text):
                    problems.append(f"Fabric did not say if the workspace '{workspace}' is there. Do this again.\n{text[-600:]}")
                elif code:
                    problems.append(f"The workspace '{workspace}' does not exist or you cannot open it. Create it in https://app.fabric.microsoft.com")
                elif not json.loads(text).get("capacityId"):
                    problems.append(f"The workspace '{workspace}' has no Fabric capacity. Start the free trial, or assign a capacity in the workspace settings")
                else:
                    print(f"Workspace: {workspace}, with capacity")
                    items = [item for item in fab("ls", f"{workspace}.Workspace").split("\n") if item.strip().endswith(tuple(f".{kind}" for kind in DESTINATIONS.values())) and "Staging" not in item]
                    print("Already in this workspace, and could be the destination:", ", ".join(map(str.strip, items[:30])) or "no lakehouse, warehouse or SQL database (other kinds of items are not listed here)")
    except SystemExit as error:  # there is no connection with Fabric, or no workspace with that id
        problems.append(str(error).removeprefix("STOPPED: "))
    print("\n".join(f"MISSING: {problem}" for problem in problems) or "Ready")
    return not problems


# ---------------------------------------------------------------- the steps

def bronze(project):
    if "incremental" in project.state:  # it loads only what is new: see incremental.py
        import incremental
        return incremental.step(project, "bronze")
    plan, state = project.plan, project.state
    if not project.ours("lakehouse"):
        project.create("lakehouse", "mkdir", project.path("lakehouse"), "-P", "enableSchemas=true")
    files = f"{project.path('lakehouse')}/Files"
    for folder in ("landing", "checks"):
        if not fab("exists", f"{files}/{folder}").lower().startswith("true"):
            fab("mkdir", f"{files}/{folder}")
    state["sources"], rows = {}, {}
    for name, spec in plan["tables"].items():
        if plan["source"] == "connection":
            continue
        if plan["source"] == "fabric":
            state["sources"][name] = source = fabric_table(spec["from"])
            rows[name] = count_rows(source["lakehouse"], source["table"])
            continue
        table = sources.read(spec["from"])
        if table["header"] != [column.get("original", column_name) for column_name, column in spec["columns"].items()]:  # by the names in the file: the plan can give them others
            stop(f"the columns of {spec['from']} are not the ones in the plan. Run draft again.")
        rows[name] = len(table["rows"])
        state["sources"][name] = {"file": f"{name}.csv", "delimiter": table["delimiter"], "encoding": table["encoding"]}
        if plan["source"] == "file":
            with tempfile.TemporaryDirectory() as temporary:
                file = pathlib.Path(temporary, f"{name}.csv")
                file.write_bytes(table["content"])
                fab("cp", str(file), f"{files}/landing/{name}.csv", "-f")
    project.save()
    if plan["load"] == "notebook":
        facts = project.notebook("bronze", definitions.bronze_notebook(plan, state["sources"]))
        rows |= {name: table["in_the_source"] for name, table in facts.items() if "in_the_source" in table}
        for name, table in facts.items():
            if table.get("with_errors"):
                print(f"WARNING: {table['with_errors']} rows of {name} have something that Power Query cannot read. It was left empty")
    elif plan["load"] == "dataflow":
        bronze_schema = f"abfss://{state['workspace_id']}@onelake.dfs.fabric.microsoft.com/{state['items']['lakehouse']}/Tables/{plan['layers']['bronze']}"
        print("Asking the source how many rows it has, and preparing the dataflow. It takes about two minutes...", flush=True)
        found = connections.count(state["workspace"], plan["connection"]["id"], {name: spec["query"] for name, spec in plan["tables"].items()}, bronze_schema, plan["second_connection"]["id"])
        rows |= found["rows"]
        if missing := [one["name"] for one in (plan["connection"], plan["second_connection"]) if one["id"] not in found["places"]]:
            stop(f"Fabric does not say where the connection {' or '.join(missing)} is. The person who runs this has to be able to use it.")

        def write_dataflow(target):
            about, mashup = definitions.dataflow(plan, state, found["places"])
            definitions.write(target / "queryMetadata.json", about)
            definitions.write(target / "mashup.pq", mashup)
        project.publish("dataflow", write_dataflow)
        print("Running the dataflow. It takes between one and five minutes...", flush=True)
        project.run_job("dataflow")
    else:
        if plan["load"] == "copyjob":
            project.publish("copy_job", lambda target: definitions.write(target / "copyjob-content.json", definitions.copy_job(plan, state)))
        else:
            publish_pipeline(project, with_notebooks=False)
        with ThreadPoolExecutor(1) as pool:  # the source says how many rows it has while the copy brings them
            counted = pool.submit(connections.count, state["workspace"], plan["connection"]["id"], {name: spec["query"] for name, spec in plan["tables"].items()}) if plan["source"] == "connection" else None
            print("Running the copy. It takes between one and six minutes...", flush=True)
            project.run_job(LOADS[plan["load"]] or "pipeline")
            rows |= counted.result()["rows"] if counted else {}
    for name in plan["tables"]:
        if plan["source"] == "connection" and plan["load"] != "notebook":  # a dataflow leaves out, without saying it, a column whose type it cannot write
            code, answer = run("table", "schema", f"{project.path('lakehouse')}/Tables/{plan['layers']['bronze']}/{name}", "--output_format", "json")
            there = {field["name"] for field in json.loads(answer[answer.index("{"):])["result"]["data"]} if not code and "{" in answer else set()
            if missing := [column for column in plan["tables"][name]["columns"] if column not in there]:
                stop(f"{name} arrived without {', '.join(missing)}. Nothing else was done. Bring it with a notebook (load = notebook), or take those columns out of the plan.")
        loaded = count_rows(project.path("lakehouse"), f"{plan['layers']['bronze']}/{name}")
        if None in (rows[name], loaded):
            print(f"{name}: loaded. The rows could not be counted from here: look at the next step")
        else:
            print(f"{name}: {rows[name]} rows in the source, {loaded} in {plan['layers']['bronze']}. Match: {'yes' if rows[name] == loaded else 'NO, something is wrong'}")


def silver(project):
    if "incremental" in project.state:  # it loads only what is new: see incremental.py
        import incremental
        return incremental.step(project, "silver")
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
            print(f"Creating the destination, {state['names']['destination']}. It can take some minutes...", flush=True)
            project.create("destination", "mkdir", target)
    found = {"type": kind, "name": existing or state["names"]["destination" if is_new(plan) else "lakehouse"], "ours": not existing, "path": target, "workspace_id": state["workspace_id"], "id": fab("get", target, "-q", "id")}
    for _ in range(30):  # a new one takes a moment to have its address
        about = json.loads(fab("get", target, "-q", "properties"))
        if kind == "Lakehouse":
            if "defaultSchema" not in about:
                stop(f"the lakehouse {found['name']} has no schemas, and this guide needs them. Choose another destination, or a new one.")
            return found
        server, database = (about.get("connectionString"), found["name"]) if kind == "Warehouse" else (about.get("serverFqdn", "").split(",")[0], about.get("databaseName"))
        if server and database:
            # a database that nobody has used for a while needs a minute to wake up: that is what the retries are for
            return found | {"url": f"jdbc:sqlserver://{server}:1433;database={{{database}}};encrypt=true;loginTimeout=180;connectRetryCount=8;connectRetryInterval=20"}
        time.sleep(10)
    stop(f"{target} does not say its address yet. Try again in a few minutes.")


def is_there(project, table):
    """Ask the destination itself if it already has the table, and the schema. Anything but a clear no is a yes."""
    where, (schema, name) = project.state["destination"], table.split(".")
    if where["type"] == "Lakehouse":
        def found(path):
            answer = run("exists", path)[1]
            return not answer.lower().startswith("false") and "[NotFound]" not in answer
        return found(f"{where['path']}/Tables/{schema}/{name}"), found(f"{where['path']}/Tables/{schema}")
    print(f"Asking {where['name']} if it already has a table called {table}. It takes about one minute...", flush=True)
    answer = run_once(project.state["workspace"], f"""import json\n\nurl = "{where['url']}"\n{definitions.SQL}\n\n\nnotebookutils.notebook.exit(json.dumps([sql("SELECT OBJECT_ID('{table}')"), sql("SELECT SCHEMA_ID('{schema}')")]))""")
    return answer[0] is not None, answer[1] is not None


def gold(project):
    plan, state = project.plan, project.state
    state["destination"], table = place(project), f"{plan['layers']['gold']}.{plan['gold']['table']}"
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
    outside = sources.totals(plan)
    project.state["totals"] = {}
    for measure in plan["gold"]["measures"]:
        column, name = definitions.measure_column(plan, measure), measure["name"]
        values = {plan["layers"]["silver"]: facts["totals_in_silver"][column], plan["layers"]["gold"]: facts["totals_in_gold"][column]}
        if outside:
            values["the files, worked out here without Fabric"] = outside[name]
        project.state["totals"][name] = facts["totals_in_gold"][column]
        compare(name, values)


def equal(one, other):
    return math.isclose(one or 0, other or 0, rel_tol=1e-9, abs_tol=1e-6)


def compare(name, values):
    numbers = [value or 0 for value in values.values()]
    same = all(equal(number, numbers[0]) for number in numbers)
    print(f"{name}: " + ", ".join(f"{round(number, 2)} in {place}" for place, number in zip(values, numbers)) + f". Match: {'yes' if same else 'NO, something is wrong'}")


def model(project):
    plan, state = project.plan, project.state
    project.publish("model", lambda target: definitions.model(plan, state, target))
    base = f"groups/{state['workspace_id']}/datasets/{state['items']['model']}"
    names = [measure["name"] for measure in plan["gold"]["measures"]]
    query = "EVALUATE ROW(" + ", ".join(f'"m{number}", [{name}]' for number, name in enumerate(names)) + ")"
    if day := definitions.day_column(plan):  # how many days the report draws: a few, one point for each day
        query = query[:-1] + f', "days", DISTINCTCOUNT({day}))'
    for wait in (0, 30, 30, 60, 60, 120, 120):  # what is written in a warehouse or a database takes a moment to reach the copy that the model reads
        time.sleep(wait)
        answer, problem = refresh(base), None
        if answer["status"] != "Completed":
            problem = f"the model could not read the table: {answer.get('serviceExceptionJson', answer['status'])}"
        else:
            row = api("powerbi", f"{base}/executeQueries", {"queries": [{"query": query}]})["results"][0]["tables"][0]["rows"][0]
            found = {name: row[f"[m{number}]"] for number, name in enumerate(names)}
            state["days"] = row.get("[days]")
        if state["destination"]["type"] == "Lakehouse" or not problem and all(equal(found[name], state["totals"][name]) for name in names):
            break
        print(f"The copy of {state['destination']['name']} that the model reads is not ready yet. Waiting...", flush=True)
    if problem:
        stop(f"{problem}\nIf the table {plan['layers']['gold']}.{plan['gold']['table']} is in {state['destination']['name']}, sometimes it is the model that was left in a bad state: delete only the model in Fabric, {state['names']['model']}, and run this step again.")
    for name in names:
        compare(name, {"the model": found[name], plan["layers"]["gold"]: state["totals"][name]})


def refresh(base, enough=lambda: False):
    """Without a first refresh the model answers 'Cannot find table'. It also makes it look again at the table. enough: when to stop waiting for it."""
    api("powerbi", f"{base}/refreshes", {"type": "Full"})
    for _ in range(60):
        time.sleep(4)
        last = api("powerbi", f"{base}/refreshes?$top=1")["value"][0]
        if last["status"] != "Unknown" or enough():  # Unknown means it is still running
            break
    return last


def report(project):
    project.publish("report", lambda target: definitions.report(project.plan, project.state, target))
    show(created=f"a report with {', '.join(measure['name'] for measure in project.plan['gold']['measures'][:4])}")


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


def publish_pipeline(project, with_notebooks):
    content = definitions.pipeline(project.plan, project.state, with_notebooks)
    project.publish("pipeline", lambda target: definitions.write(target / "pipeline-content.json", content))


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
    publish_pipeline(project, with_notebooks=True)
    print(f"Running the whole chain from the beginning. {whole_chain(project.plan)}", flush=True)
    project.run_job("pipeline")
    show(finished="the pipeline ran all its steps. It has no schedule: it runs only when somebody starts it" + (". It reads the files that are already uploaded: for a new file, run bronze first" if project.plan["source"] == "file" else ""))


def unfinished(state):
    """What was left in the middle in a project that loads only what is new, and the command of that guide that goes on with it. None if there is nothing."""
    first, going = state.get("first_load"), state.get("loading")
    if state.get("applying"):
        return "the last apply was cut before it ended: some pieces are written and others are not. Run apply again: it goes on with the ones that are missing. After it, run makes the first load"
    if going:
        return f"{'the first' if first else 'a'} load started at {datetime.datetime.fromtimestamp(going['started']):%H:%M}, and its numbers have not been seen yet. Do run: it waits for it if it goes on, and shows its numbers"
    if first and first["started"]:
        return "the first load did not finish, and the tables can be half done. Do run: " + ("it loads everything again" if first["full"] else "it goes on with what is missing, and then the first load is complete")
    if first:
        return "the first load is missing. The notebooks are ready, but nothing has been loaded with them yet. Do run: " + ("it loads everything again, because the notebooks have changed" if first["full"] else "it makes the first load, which is complete")


def print_later(project):
    """What the person asked for at the beginning, and another guide of this plugin adds."""
    done = {"new-data": "incremental" in project.state and not {"first_load", "applying"} & set(project.state), "live": "live" in project.state, "schedule": {"day": "pipeline", "min": "live_notebook"}.get(needs_in(project.plan)["fresh"]) in project.state.get("schedules", {}) or needs_in(project.plan)["fresh"] == "min" and "live_base" in project.state["items"], "care": "care_notebook" in project.state["items"]}
    for piece in route.later(needs_in(project.plan)):
        text = piece[project.plan["language"]]
        print(f"asked for at the beginning, {'done' if done[piece['id']] else 'not done yet'}: {text['name']} ({text['tech']}), with /fabric-starter:{piece['guide']}")


def status(project):
    state, left = project.state, unfinished(project.state)
    show(workspace=project.plan["workspace"], steps_done=", ".join(state["done"]) or "none",
         next_step=f"with the new-data guide (/fabric-starter:new-data): {left}" if left else next((step for step in STEPS if step not in state["done"]), "none, the project is built"))
    print_later(project)
    for kind in state["items"]:
        print(f"{project.name(kind)} ({project.type(kind)}): {project.link(kind)}")
    if existing := project.plan["destination"]["existing"]:
        print(f"{existing} ({project.type('destination')}), which is not of this project: " + (", ".join(state.get("tables", [])) or "nothing in it yet"))


def step(project, name):
    needed = [other for other in STEPS[: STEPS.index(name)] if not (name == "pipeline" and other in ("model", "report"))]
    if missing := [other for other in needed if other not in project.state["done"]]:
        stop(f"the step '{missing[0]}' goes first.")
    if problems := validate(project.plan):
        stop("the plan is not ready.\n" + "\n".join(f"FIX: {problem}" for problem in problems))
    project.begin()
    if name != "bronze" and not project.ours("lakehouse"):
        stop("the lakehouse of this project is not there any more. Remove the project and build it again.")
    globals()[name](project)
    state = project.state
    state["done"] = [other for other in STEPS if other in state["done"] or other == name]
    project.save()
    show(open_it=project.link(name if name in KINDS else "destination" if name == "gold" and not (state["destination"]["ours"] and state["destination"]["type"] == "Lakehouse") else "lakehouse"),
         next_step=next((f"{other}. Show this result to the person first, and wait for their yes (unless they asked for every step in a row)" for other in STEPS if other not in state["done"]), "none, the project is built"))
    if following := next((other for other in STEPS if other not in state["done"]), None):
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
    begun = commands.add_parser("start")
    begun.add_argument("words", nargs="*")
    begun.set_defaults(lang=system_language() if system_language() in definitions.TEXTS else "en")
    chosen = commands.add_parser("route")
    chosen.add_argument("--needs", nargs="*")
    chosen.add_argument("--lang", choices=list(definitions.TEXTS), default=system_language() if system_language() in definitions.TEXTS else "en")
    for name in ("plan", *STEPS, "status"):
        one = commands.add_parser(name)
        one.add_argument("folder")
        if name in ("plan", "pipeline"):
            one.add_argument("--second")
    args = parser.parse_args()
    if args.command == "look":
        args.origin += args.chosen
    try:
        if args.command == "start":
            answers, strange = route.heard(args.words)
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
            return print("" if args.origin == ["example"] else ASK_NEEDS)
        if args.command == "draft":
            return draft(args)
        project = Project(args.folder)
        if args.command == "status":
            return status(project)
        if getattr(args, "second", None):
            project.plan["second_connection"] = second_connection(args.second, project.plan["load"])
            definitions.write(project.folder / "plan.json", project.plan)
        if args.command == "plan":
            sys.exit(not print_plan(project.plan))
        step(project, args.command)
    except SourceError as error:
        stop(str(error))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
