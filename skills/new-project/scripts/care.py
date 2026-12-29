"""Look after the tables of a project made with new-project: small files, old files, V-Order, schedules, and what failed.

  care.py look FOLDER                      how the tables are now: files, sizes, last care (changes nothing)
  care.py draft FOLDER [--keep DAYS] [--all]  write a proposal in plan.json, in its part "care". --all: also the tables that do not need it yet
  care.py plan FOLDER                      check that part and show what it will do (changes nothing)
  care.py apply FOLDER                     upload the notebook and run it once, with the numbers before and after
  care.py run FOLDER                       run it again. If it ends before the notebook does, the same command again goes on waiting for it
  care.py schedule FOLDER --what care|load|live --every day|week|hours|minutes --at HH:MM [--on Sunday] [--hours N] [--minutes N] [--until YYYY-MM-DD]
                                           Fabric runs it by itself
  care.py unschedule FOLDER --what care|load|live
  care.py runs FOLDER [--days N]           the runs of everything in the project, what failed and why, and the schedules (changes nothing)
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

import build
import definitions
import door
import house
import incremental
import live as live_data
import route
from fabric import api, moment, run_once, several, show, speak, stop, wait_for

SMALL = 128  # MB: a file under this is small. Under it, Spark opens many files to read little
WHAT = {"care": "care_notebook", "load": "pipeline", "live": "live_notebook"}
JOBS = {"Notebook": "RunNotebook", "DataPipeline": "Pipeline"}
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MOST = 20  # Fabric keeps no more schedules than these for one item
PLAN = {
    "en": {"title": "CARE OF THE TABLES: {project}", "head": "| Table | Join its small files | V-Order | Delete what is not used |", "yes": "yes", "no": "no", "always": "by itself when it has many, and here", "days": "after {keep} days",
           "join": "Joining the small files (OPTIMIZE) does not change any row. A table with few files is left as it is.",
           "vorder": "V-Order writes the files in the order that Power BI reads best. Writing takes a little longer: that is why it is only in gold. A table of a single file gets it with its next load.",
           "vacuum": "Deleting what is not used (VACUUM) frees space, and has no way back: a version of a table from more than {keep} days ago cannot be read or restored any more.",
           "live": "The live data reads bronze where it left it. If it is off for more than {keep} days, it could need a file that is not there any more: then, run --full.",
           "notebook": "The notebook that does it: {name}. It runs once now. For Fabric to run it by itself, schedule.", "house": "The KQL database looks after itself: Fabric joins its files, and its events go after {keep} days.", "other": "Gold is in {kind}: Fabric looks after its files by itself.", "away": "Gold is in {name}, which is not of this project: its tables are not touched."},
    "es": {"title": "CUIDADO DE LAS TABLAS: {project}", "head": "| Tabla | Juntar sus ficheros pequeños | V-Order | Borrar lo que no se usa |", "yes": "sí", "no": "no", "always": "ella sola cuando tiene muchos, y aquí", "days": "a los {keep} días",
           "join": "Juntar los ficheros pequeños (OPTIMIZE) no cambia ninguna fila. Una tabla con pocos ficheros se queda como está.",
           "vorder": "V-Order escribe los ficheros en el orden en que mejor los lee Power BI. Escribir tarda un poco más: por eso va solo en gold. Una tabla de un solo fichero lo recibe con su próxima carga.",
           "vacuum": "Borrar lo que no se usa (VACUUM) libera espacio, y no tiene vuelta atrás: una versión de una tabla de hace más de {keep} días ya no se puede leer ni recuperar.",
           "live": "Los datos en directo leen bronze desde donde lo dejaron. Si están apagados más de {keep} días, podrían necesitar un fichero que ya no está: entonces, run --full.",
           "notebook": "El cuaderno que lo hace: {name}. Se ejecuta una vez ahora. Para que Fabric lo ejecute solo, schedule.", "house": "La base KQL se cuida sola: Fabric junta sus ficheros, y sus eventos se van a los {keep} días.", "other": "Gold está en {kind}: Fabric cuida de sus ficheros solo.", "away": "Gold está en {name}, que no es de este proyecto: sus tablas no se tocan."},
}

FACTS = r'''
from concurrent.futures import ThreadPoolExecutor

from delta.tables import DeltaTable
from pyspark.sql import DataFrame


def in_use(path):
    """The files that make the table now: how many, how big, how many with V-Order, and the rows deleted that are still inside."""
    log = spark._jvm.org.apache.spark.sql.delta.DeltaLog.forTable(spark._jsparkSession, path)
    files = DataFrame(log.update(False, spark._jvm.scala.Option.empty(), spark._jvm.scala.Option.empty()).allFiles().toDF(), spark)
    found = files.agg(F.count(F.lit(1)).alias("files"), F.sum("size").alias("bytes"), F.sum((F.col("size") < SMALL).cast("int")).alias("small"),
                      F.sum((F.lower(F.col("tags")["VORDER"]) == "true").cast("int")).alias("vorder"), F.sum(F.col("deletionVector").isNotNull().cast("int")).alias("marked")).first()
    return {name: value or 0 for name, value in found.asDict().items()}


def on_disk(folder):
    """All the files of data in its folder, also the ones that no version uses now."""
    count = size = 0
    for one in notebookutils.fs.ls(folder):
        if one.isDir and one.name != "_delta_log":
            inside = on_disk(one.path)
            count, size = count + inside[0], size + inside[1]
        elif one.name.endswith(".parquet"):
            count, size = count + 1, size + one.size
    return count, size


def facts(path):
    history = DeltaTable.forPath(spark, path).history().select("timestamp", "operation").collect()
    last = lambda start: next((str(one["timestamp"])[:16] for one in history if (one["operation"] or "").startswith(start)), None)  # an Eventstream does not say what it did
    files, size = on_disk(path)
    return in_use(path) | {"disk_files": files, "disk_bytes": size, "versions": len(history), "optimize": last("OPTIMIZE"), "vacuum": last("VACUUM END"),
                           "properties": {name: value for name, value in spark.sql(f"DESCRIBE DETAIL delta.`{path}`").first()["properties"].items() if name.startswith("delta.")}}
'''

LOOK = '''
try:
    there = [name for name in TABLES if DeltaTable.isDeltaTable(spark, f"{base}/Tables/{name}")]
    with ThreadPoolExecutor(4) as several:
        checks = dict(zip(there, several.map(lambda name: facts(f"{base}/Tables/{name}"), there)))
except Exception as error:  # said in the answer: of a notebook that fails, Fabric only says that it failed
    checks = {"_error": f"{type(error).__name__}: {str(error)[:600]}"}
'''

CARE = r'''
def needs(now, wanted):
    """Joining is worth it with many small files, with rows deleted that are still inside, or to give V-Order to files without it.
    OPTIMIZE never writes again a file that is alone: that one gets its V-Order when the table is written, from the property."""
    return now["small"] >= FEW or now["marked"] > 0 or wanted["vorder"] and now["files"] > 1 and now["vorder"] < now["files"]


# this notebook decides when joining is worth it. Without the first line, OPTIMIZE would leave the small files as they are until there are 50
spark.conf.set("spark.microsoft.delta.optimize.fast.enabled", "false")
spark.conf.set("spark.databricks.delta.optimize.minFileSize", str(SMALL))

failed = []


def look_after(name, wanted):
    path = f"{base}/Tables/{name}"
    if not DeltaTable.isDeltaTable(spark, path):
        return
    table, before = f"delta.`{path}`", facts(path)
    result = {"before": before, "rows_before": spark.read.format("delta").load(path).count(), "did": []}
    try:
        properties = {"delta.parquet.vorder.enabled": "true"} if wanted["vorder"] else {}
        properties |= {"delta.autoOptimize.autoCompact": "true"} if wanted["auto"] else {}
        if missing := {key: value for key, value in properties.items() if before["properties"].get(key) != value}:
            spark.sql(f"ALTER TABLE {table} SET TBLPROPERTIES ({', '.join(f'{chr(39)}{key}{chr(39)} = {chr(39)}{value}{chr(39)}' for key, value in missing.items())})")
            result["did"].append("properties")
        if wanted["join"] and needs(before, wanted):
            spark.sql(f"OPTIMIZE {table}" + (" VORDER" if wanted["vorder"] else ""))
            result["did"].append("optimize")
        if wanted["clean"]:
            spark.sql(f"VACUUM {table} RETAIN {KEEP * 24} HOURS")
            result["did"].append("vacuum")
            ended = next((one for one in DeltaTable.forPath(spark, path).history(3).select("operation", "operationMetrics").collect() if one["operation"] == "VACUUM END"), None)
            result["deleted"] = int((ended["operationMetrics"] or {}).get("numDeletedFiles", 0)) if ended else None  # the number of Delta: what it says at the start counts folders too
    except Exception as error:
        kind = str(error)
        result["error"] = kind[:500]
        if "Concurrent" not in kind:  # something else was writing: the next time. Any other reason is a failure, and Fabric has to show it
            failed.append(name)
    result |= {"after": facts(path), "rows_after": spark.read.format("delta").load(path).count()}
    checks[name] = result


with ThreadPoolExecutor(4) as several:  # four tables at the same time
    for one in [several.submit(look_after, name, wanted) for name, wanted in TABLES.items()]:
        one.result()
'''
ENDING = r'''
if failed:
    raise RuntimeError("Not looked after: " + "; ".join(f"{name}: {checks[name]['error']}" for name in failed))
'''


# ---------------------------------------------------------------- the plan

def tables_of(project):
    """Every table of the project that is in its lakehouse, with its layer."""
    plan, layers = project.plan, project.plan["layers"]
    found = {f"{layers[layer]}/{name}": layer for layer in ("bronze", "silver") for name in plan["tables"]}
    if plan["destination"]["type"] == "Lakehouse" and not plan["destination"]["existing"]:
        found[f"{layers['gold']}/{plan['gold']['table']}"] = "gold"
        star = (project.state.get("star") or {}).get("tables")  # the ones that the model in a star reads. They are next to the one of always
        found |= {f"{layers['gold']}/{name}": "gold" for name in (star["fact"], *star["dims"].values(), star["calendar"])} if star else {}
    live = project.state.get("live")
    if live and not house.used(live):
        found |= {f"{layers['bronze']}/{live['table']}": "live bronze"} if live["raw"] else {}
        found |= {f"{layers['silver']}/{live['table']}": "live silver", f"{layers['gold']}/{live['gold']}": "live gold"}
    return found


def config(names, few=8, keep=7):
    return f"SMALL, FEW, KEEP = {SMALL} * 1024 * 1024, {few}, {keep}  # bytes of a small file, how many are many, days that the old versions stay\nTABLES = " + re.sub(r'": (true|false)\b', lambda one: '": ' + one.group(1).title(), json.dumps(names, indent=4, ensure_ascii=False))


def ask(project):
    """How the tables are now, from a notebook that is deleted at the end."""
    names = list(tables_of(project))
    base = f"abfss://{project.state['workspace_id']}@onelake.dfs.fabric.microsoft.com/{project.state['items']['lakehouse']}"
    code = f"import json\nfrom pyspark.sql import functions as F\nbase, checks = {json.dumps(base)}, {{}}\n{config(names)}\n{FACTS}\n{LOOK}\nnotebookutils.notebook.exit(json.dumps(checks))"
    print("A temporary notebook looks at the tables. It takes about two minutes...", flush=True)
    found = run_once(project.plan["workspace"], code)
    if "_error" in found:
        stop(f"the tables could not be looked at. {found['_error']}")
    return found


def size(number):
    return f"{number / 1024 / 1024:.1f} MB" if number >= 100 * 1024 else f"{number / 1024:.0f} KB"


def print_facts(now):
    print(f"\n{'table':42} {'files':>6} {'small':>6} {'size':>10} {'not used now':>22}  V-Order  last joined (UTC)  last cleaned (UTC)")
    for name, one in now.items():
        old, bytes_ = one["disk_files"] - one["files"], one["disk_bytes"] - one["bytes"]
        unused = f"{several(old, 'file')}, {size(bytes_)}" if old > 0 else "nothing"
        print(f"{name:42} {one['files']:>6} {one['small']:>6} {size(one['bytes']):>10} {unused:>22}  {'yes' if one['files'] and one['vorder'] == one['files'] else 'some' if one['vorder'] else 'no':7}  {one['optimize'] or 'never':17}  {one['vacuum'] or 'never'}")


def look(folder):
    project = incremental.project_of(folder)
    now = ask(project)
    needs = build.needs_in(project.plan)
    if any(piece["id"] == "schedule" for piece in route.later(needs)):
        print(f"At the beginning they said how soon they need the data: \"{route.said(needs, 'fresh', project.plan['language'])}\". If it has no schedule yet, offer it: --what {'load' if needs['fresh'] == 'day' else 'live'}")
        route.print_piece(needs, "schedule", project.plan["language"])
    print_facts(now)
    print(f"\nsmall: under {SMALL} MB. One or two small files are normal in a small table: the problem is many of them")
    print("not used now: files of older versions, or left over from a load. They let you go back to an earlier version, and they take up space until they are deleted")
    print("ASK: how many days back would they need to go, if a load goes wrong? Proposal: 7, which is the least that Fabric recommends")
    print("ASK: who runs it: Fabric by itself, one day a week at night, or they do, when they want?")


def propose(project, keep, everything):
    kinds = tables_of(project)
    return {"notebook": f"{build.safe_name(project.plan['project'])}_8_{'cuidado' if project.plan['language'] == 'es' else 'care'}", "keep": keep, "few": 2 if everything else 8,
            "tables": {name: {"join": True, "vorder": layer == "gold", "auto": layer in ("live silver", "live gold"), "clean": True} for name, layer in kinds.items()}}


def draft(folder, keep, everything):
    project = incremental.project_of(folder)
    project.stop_if_production()
    project.plan["care"] = propose(project, keep, everything)
    definitions.write(project.folder / "plan.json", project.plan)
    show(plan_written_in=project.folder / "plan.json")
    print_plan(project)


def validate(project):
    care, problems = project.plan.get("care"), []
    if not isinstance(care, dict):
        return ["plan.json has no part care. Run draft first."]
    if not isinstance(care["keep"], int) or not 7 <= care["keep"] <= 3650:
        problems.append("care.keep has to be a whole number of days, 7 or more. With less, Fabric could delete a file that something is still reading.")
    if not isinstance(care["few"], int) or care["few"] < 2:
        problems.append("care.few has to be 2 or more: one file alone cannot be joined to any other.")
    if wrong := set(care["tables"]) - set(tables_of(project)):
        problems.append(f"care.tables has tables that are not of this project: {', '.join(sorted(wrong))}.")
    if not care["tables"]:
        problems.append("care.tables is empty.")
    if any(set(one) != {"join", "vorder", "auto", "clean"} or not all(isinstance(value, bool) for value in one.values()) for one in care["tables"].values()):
        problems.append("Each table of care.tables needs join, vorder, auto and clean, with true or false.")
    others = {name.lower() for name in project.plan["names"].values()} | {str((project.state.get("live") or {}).get(field, "")).lower() for field in ("notebook", "stream", "house", "queries")}
    if not re.fullmatch(r"\w[\w -]{0,99}", care["notebook"]) or care["notebook"].lower() in others:
        problems.append("care.notebook needs a name that the project does not have yet.")
    if "care_notebook" in project.state["items"] and project.state["care"]["notebook"] != care["notebook"]:
        problems.append("care.notebook cannot change once it is in Fabric.")
    return problems


def print_plan(project):
    plan, problems = project.plan, validate(project)
    if isinstance(plan.get("care"), dict):
        care, words = plan["care"], PLAN.get(plan["language"], PLAN["en"])
        answer = lambda value: words["yes" if value else "no"]
        print("\n" + words["title"].format(project=plan["project"]) + "\n\n" + words["head"] + "\n|---|---|---|---|")
        for name, one in care["tables"].items():
            print(f"| {name} | {words['always'] if one['auto'] and one['join'] else answer(one['join'])} | {answer(one['vorder'])} | {words['days'].format(**care) if one['clean'] else words['no']} |")
        live, to = project.state.get("live"), plan["destination"]
        lines = ["join", *(["vorder"] if any(one["vorder"] for one in care["tables"].values()) else []), "vacuum", *(["live"] if live and not house.used(live) else [])]
        print("\n" + "\n".join(f"- {words[line].format(**care)}" for line in lines))
        if to["existing"]:
            print(f"- {words['away'].format(name=to['existing'])}")
        elif to["type"] != "Lakehouse":
            print(f"- {words['other'].format(kind=to['type'])}")
        if live and house.used(live):
            print(f"- {words['house'].format(keep=live['keep'])}")
        print(f"- {words['notebook'].format(name=care['notebook'])}")
    print("\n" + ("\n".join(f"FIX: {problem}" for problem in problems) or "The plan is ready. Nothing has been changed yet.\nNext: copy to the person the table and the lines above word for word, and ask if it is right."))
    return not problems


# ---------------------------------------------------------------- in Fabric

def notebook(plan):
    care = plan["care"]
    return definitions.notebook(plan, "care", [config(care["tables"], care["few"], care["keep"]), FACTS, CARE, definitions.END % "care", ENDING])


def applied(folder):
    project = incremental.project_of(folder)
    if "care_notebook" not in project.state["items"]:
        stop("this project has no notebook that looks after its tables yet. Run draft, and then apply.")
    return project


def apply(folder):
    project = incremental.project_of(folder)
    project.stop_if_production()
    with incremental.one_at_a_time(project, "apply"):
        if problems := validate(project):
            stop("the plan is not ready.\n" + "\n".join(f"FIX: {problem}" for problem in problems))
        project.begin()
        if going(project):
            if project.state["care"] != project.plan["care"]:
                stop("the previous care is still running in Fabric, with other choices. Do run: it waits for it and shows its numbers. Then, apply again.")
            return go(project)
        seen = None
        if "care_notebook" in project.state["items"]:
            print("Looking at the notebook that is in Fabric now, to not lose any change made there...", flush=True)
            seen = project.look_at(["care_notebook"])
            if changed := incremental.by_hand(project, ["care_notebook"], seen):
                stop(f"the notebook was changed by hand, and this has to write it again: {', '.join(changed)}. Keep a copy of your changes somewhere else and delete that folder, or leave it as it is.")
        project.state["care"] = project.plan["care"]
        project.save()
        print("Writing the notebook. It takes about one minute...", flush=True)
        project.publish("care_notebook", lambda target: definitions.write(target / "notebook-content.py", notebook(project.plan)), *(seen.values() if seen else []))
        go(project)


def going(project):
    """The run that another command started, and did not see the end of, if Fabric still has it. It says when it started, too."""
    mine, project.before = project.state.get("caring"), {"care_notebook": project.runs_there("care_notebook")}
    return mine and project.find(mine, project.before["care_notebook"]) and mine


def go(project):
    """Run the notebook, or wait for the run that another command left in Fabric, and show its numbers."""
    kind = "care_notebook"
    if mine := going(project):
        print(f"The care that started at {moment(mine['started'])} was not seen to its end. This command waits for it if it goes on, without starting another one, and shows its numbers.", flush=True)
    else:
        print("Looking after the tables. It takes between two and six minutes...", flush=True)
        project.clear_checks(kind)
        mine = project.launch("caring", kind)
    one = wait_for(project.item(kind), mine["id"], mine["started"],
                   "NEXT: do run. It waits for this same care, without starting another one, and shows its numbers.")
    project.forget("caring")
    if one["status"] != "Completed":
        stop(f"{project.name(kind)} did not finish well.\n{project.reason(kind) or (one.get('failureReason') or {}).get('message') or one['status']}\nIt is here: {project.link(kind)}")
    report(project)


def report(project):
    found = live_data.fetch(project, "care.json")
    if not found:
        stop(f"the notebook left no numbers. Look at it here: {project.link('care_notebook')}")
    found = {name: found[name] for name in project.state["care"]["tables"] if name in found}
    print_facts({name: one["after"] for name, one in found.items()})
    print("\nWHAT CHANGED")
    for name, one in found.items():
        before, after = one["before"], one["after"]
        did = []
        if "optimize" in one["did"]:
            did.append(f"{before['files']} files joined into {after['files']}" if after["files"] != before["files"] else "its files were written again" if after["vorder"] != before["vorder"] or after["marked"] != before["marked"] else "nothing to join")
        elif project.state["care"]["tables"].get(name, {}).get("join"):
            did.append(f"few files ({before['files']}): not joined")
        if after["vorder"] > before["vorder"]:
            did.append("now with V-Order")
        elif project.state["care"]["tables"].get(name, {}).get("vorder") and after["vorder"] < after["files"]:
            did.append("V-Order comes with its next load")
        if "vacuum" in one["did"]:
            gone = one.get("deleted")
            did.append("cleaned" if gone is None else f"{gone} old files deleted" if gone else "no old file to delete yet")
        if "error" in one:
            did.append(f"WARNING: not finished, something else was writing in it. The next time: {one['error'][:200]}")
        same = one["rows_before"] == one["rows_after"]
        print(f"  {name}: {'; '.join(did)}. Rows: {one['rows_before']} before, {one['rows_after']} after. Match: {'yes' if same else 'NO, unless something was loading at the same time'}")
    show(open_it=project.link("care_notebook"))


# ---------------------------------------------------------------- schedules and failures

ZONES = {  # the names that Windows gives to the time zones of other computers
    "Europe/Madrid": "Romance Standard Time", "Europe/Paris": "Romance Standard Time", "Europe/Brussels": "Romance Standard Time", "Atlantic/Canary": "GMT Standard Time", "Europe/London": "GMT Standard Time", "Europe/Lisbon": "GMT Standard Time",
    "Europe/Dublin": "GMT Standard Time", "Europe/Berlin": "W. Europe Standard Time", "Europe/Rome": "W. Europe Standard Time", "Europe/Amsterdam": "W. Europe Standard Time", "Europe/Zurich": "W. Europe Standard Time", "Europe/Vienna": "W. Europe Standard Time",
    "Europe/Stockholm": "W. Europe Standard Time", "Europe/Warsaw": "Central European Standard Time", "Europe/Athens": "GTB Standard Time", "Europe/Helsinki": "FLE Standard Time", "America/New_York": "Eastern Standard Time", "America/Toronto": "Eastern Standard Time",
    "America/Chicago": "Central Standard Time", "America/Denver": "Mountain Standard Time", "America/Los_Angeles": "Pacific Standard Time", "America/Mexico_City": "Central Standard Time (Mexico)", "America/Bogota": "SA Pacific Standard Time", "America/Lima": "SA Pacific Standard Time",
    "America/Santiago": "Pacific SA Standard Time", "America/Argentina/Buenos_Aires": "Argentina Standard Time", "America/Sao_Paulo": "E. South America Standard Time", "America/Caracas": "Venezuela Standard Time", "Asia/Kolkata": "India Standard Time", "Asia/Calcutta": "India Standard Time",
    "Asia/Tokyo": "Tokyo Standard Time", "Asia/Singapore": "Singapore Standard Time", "Asia/Dubai": "Arabian Standard Time", "Australia/Sydney": "AUS Eastern Standard Time", "Etc/UTC": "UTC", "UTC": "UTC"}


def time_zone():
    """The time zone of this computer with the name that Windows gives it, which is the one Fabric asks for. None if it is not known."""
    try:
        return subprocess.run(["tzutil", "/g"], capture_output=True, text=True, timeout=10).stdout.strip().split("_dstoff")[0] or None
    except (OSError, subprocess.SubprocessError):
        place = os.environ.get("TZ") or os.path.realpath("/etc/localtime").split("zoneinfo/")[-1]
        return ZONES.get(place.lstrip(":"))


def schedules(project, kind):
    path = f"workspaces/{project.state['workspace_id']}/items/{project.state['items'][kind]}/jobs/{JOBS[project.type(kind)]}/schedules"
    return path, api("fabric", path).get("value", [])


def said(one):
    """A schedule in words."""
    config = one["configuration"]
    times = ", ".join(config.get("times", []))
    when = {"Daily": f"every day at {times}", "Weekly": f"every {', '.join(config.get('weekdays', []))} at {times}", "Cron": f"every {config.get('interval', 0)} minutes" if config.get("interval", 0) < 60 else f"every {config['interval'] / 60:g} hour(s)"}.get(config["type"], config["type"])
    return f"{when} ({config['localTimeZoneId']}), until {config['endDateTime'][:10]}" + ("" if one["enabled"] else ". It is OFF")


def target(project, what):
    kind = WHAT[what]
    if kind not in project.state["items"]:
        stop({"care": "run apply first: there is no notebook yet.", "load": "the project has no pipeline. Build it with the new-project guide, step pipeline.", "live": "the project has no live notebook to schedule" + (": an Eventhouse needs none, its events clean themselves." if "live_base" in project.state["items"] else ".")}[what])
    return kind


def schedule(folder, args):
    project = incremental.project_of(folder)
    kind = target(project, args.what)
    if args.every != "minutes" and not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", args.at or ""):
        stop("write the hour as HH:MM, for example 03:30.")
    if args.on not in DAYS:
        stop(f"--on has to be one of: {', '.join(DAYS)}.")
    if args.every == "hours" and not 1 <= args.hours <= 24:
        stop("--hours goes from 1 to 24.")
    if args.every == "minutes" and (args.what != "live" or not 10 <= args.minutes <= 59):
        stop("every some minutes is for the live data (--what live), and --minutes goes from 10 to 59: each run needs a few minutes to turn on, catch up and switch itself off, and two at once would break its checkpoints. For the others, --every hours.")
    zone = args.zone or time_zone()
    if not zone:
        stop('the time zone of this computer is not known. Ask where they are, and say it with --zone and the name that Windows gives it, such as --zone "Romance Standard Time" for Madrid.')
    now = datetime.datetime.now().replace(microsecond=0)
    try:
        until = datetime.datetime.strptime(f"{args.until} 23:59", "%Y-%m-%d %H:%M") if args.until else now.replace(hour=23, minute=59, second=0) + datetime.timedelta(days=365)
    except ValueError:
        stop("write --until as YYYY-MM-DD.")
    if until <= now:
        stop("--until has to be later than today.")
    with incremental.one_at_a_time(project, "schedule"):
        path, there = schedules(project, kind)
        mine = project.state.get("schedules", {}).get(kind)
        if others := [one for one in there if one["id"] != mine]:
            stop(f"{project.name(kind)} already has a schedule that this guide did not make: {'; '.join(map(said, others))}. Two would run it twice. Change it in Fabric, or delete it there first: {project.link(kind)}")
        start = now
        if args.every == "minutes":
            start = now + datetime.timedelta(minutes=args.minutes)
        if args.every == "hours":  # a start in the past runs it at once: the first one, at the next --at
            start = now.replace(hour=int(args.at[:2]), minute=int(args.at[3:]), second=0)
            start += datetime.timedelta(days=start <= now)
        config = {"startDateTime": start.isoformat(), "endDateTime": until.isoformat(), "localTimeZoneId": zone}
        config |= {"day": {"type": "Daily", "times": [args.at]}, "week": {"type": "Weekly", "weekdays": [args.on], "times": [args.at]}, "hours": {"type": "Cron", "interval": args.hours * 60}, "minutes": {"type": "Cron", "interval": args.minutes}}[args.every]
        if any(one["id"] == mine for one in there):
            made = api("fabric", f"{path}/{mine}", {"enabled": True, "configuration": config}, method="patch")
        else:
            made = api("fabric", path, {"enabled": True, "configuration": config})
        project.state.setdefault("schedules", {})[kind] = made["id"]
        project.save()
    show(scheduled=f"{project.name(kind)}, {said(made)}", first_time=start.strftime("%Y-%m-%d %H:%M") if args.every in ("hours", "minutes") else "the next time that hour comes")
    print("It runs with the sign-in of the person who made it. If it fails, nobody is told until they set it up in Fabric: "
          f"open {project.link(kind)}, Schedule ('Programación' in Spanish), and write who gets the email in its part of failure notifications ('Notificaciones de error'). ASK if they want to do it now")
    build.print_later(project)


def unschedule(folder, what):
    project = incremental.project_of(folder)
    kind = target(project, what)
    with incremental.one_at_a_time(project, "unschedule"):
        path, there = schedules(project, kind)
        mine = project.state.get("schedules", {}).pop(kind, None)
        if not mine or not any(one["id"] == mine for one in there):
            project.save()
            return print("There is no schedule made by this guide." + (f" There is another one, made in Fabric: {'; '.join(map(said, there))}" if there else ""))
        api("fabric", f"{path}/{mine}", method="delete")
        project.save()
    show(schedule=f"deleted. {project.name(kind)} runs only when somebody asks")


def why(run, most):
    """What Fabric says of a run that failed. Of a notebook, it can be only that Spark was cancelled."""
    message = ((run.get("failureReason") or {}).get("message") or "Fabric does not say it")[:most]
    return message + (" (it says only that its code failed: the reason is in the line of the pipeline that started it, or inside the notebook)" if "cancelled the Spark session" in message else "")


def runs(folder, days):
    project = incremental.project_of(folder)
    since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S")
    wrong = 0
    print(f"The runs of the last {days} days. The hours are UTC\n")
    for kind in project.state["items"]:
        if project.type(kind) not in ("Notebook", "DataPipeline", "CopyJob", "Dataflow"):
            continue
        found = [one for one in project.runs(kind) if (one.get("startTimeUtc") or "9999") >= since]
        failed = [one for one in found if one["status"] == "Failed"]
        ended = [one for one in found if one["status"] in ("Completed", "Failed")]  # one that is running, or that somebody cancelled, does not say if it works
        in_a_row = next((number for number, one in enumerate(ended) if one["status"] != "Failed"), len(ended))
        minutes = [seconds / 60 for one in found if one["status"] == "Completed" and (seconds := lasted(one)) is not None]
        print(f"{project.name(kind)}: {several(len(found), 'run')}, {len(failed)} failed" + (f". One takes {sum(minutes) / len(minutes):.1f} minutes, the longest {max(minutes):.1f}" if minutes else ""))
        if found:
            print(f"  the last one: {found[0]['status']}, {(found[0].get('startTimeUtc') or 'not started')[:16]}")
        if in_a_row:
            wrong += 1
            print(f"  WARNING: it is failing now, {in_a_row} time(s) in a row. Why: {why(ended[0], 600)}\n  open it: {project.link(kind)}")
        elif failed:
            print(f"  it failed on {(failed[0].get('startTimeUtc') or '')[:16]}, and it has worked since then. Why: {why(failed[0], 300)}")
        if project.type(kind) in JOBS:
            for one in schedules(project, kind)[1]:
                print(f"  schedule: {said(one)}" + ("" if one["enabled"] else ". WARNING: somebody turned it off, or Fabric did, which does it after many failures in a row. If it is failing, mend it first. Then make it again"))
    if live := project.state.get("live"):
        if door.used(live):
            print(f"{live['stream']}: {door.destination(project)['status']}")
    print("\n" + (f"{wrong} piece(s) failing now." if wrong else "Nothing is failing now."))


def lasted(one):
    try:
        start, end = (datetime.datetime.fromisoformat(one[field][:19]) for field in ("startTimeUtc", "endTimeUtc"))
        return (end - start).total_seconds()
    except (KeyError, TypeError, ValueError):
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("look", "draft", "plan", "apply", "run", "schedule", "unschedule", "runs"):
        commands.add_parser(name).add_argument("folder")
    commands.choices["draft"].add_argument("--keep", type=int, default=7)
    commands.choices["draft"].add_argument("--all", action="store_true")
    for name in ("schedule", "unschedule"):
        commands.choices[name].add_argument("--what", choices=list(WHAT), default="care")
    commands.choices["schedule"].add_argument("--every", choices=["day", "week", "hours", "minutes"], required=True)
    commands.choices["schedule"].add_argument("--minutes", type=int, default=15)
    commands.choices["schedule"].add_argument("--at")
    commands.choices["schedule"].add_argument("--on", default="Sunday")
    commands.choices["schedule"].add_argument("--hours", type=int, default=1)
    commands.choices["schedule"].add_argument("--until")
    commands.choices["schedule"].add_argument("--zone")
    commands.choices["runs"].add_argument("--days", type=int, default=7)
    args = parser.parse_args()
    if args.command == "look":
        look(args.folder)
    elif args.command == "draft":
        draft(args.folder, args.keep, args.all)
    elif args.command == "plan":
        sys.exit(not print_plan(incremental.project_of(args.folder)))
    elif args.command == "apply":
        apply(args.folder)
    elif args.command == "run":
        project = applied(args.folder)
        with incremental.one_at_a_time(project, "care"):
            go(project)
    elif args.command == "schedule":
        schedule(args.folder, args)
    elif args.command == "unschedule":
        unschedule(args.folder, args.what)
    else:
        runs(args.folder, args.days)


if __name__ == "__main__":
    speak()
    main()
