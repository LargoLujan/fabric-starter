"""Data that keeps arriving: one more piece of a project made with new-project, with Spark Structured Streaming.

  live_data.py look FOLDER --from FILE|example      an example of what arrives: its columns, and the questions (changes nothing)
  live_data.py draft FOLDER --from FILE|example [--key ...] [--time COLUMN] [--window MINUTES] [--late MINUTES] [--every SECONDS]
                                 [--by ...] [--total "Sales=units * price" ...] [--raw yes|no] [--via files|eventstream|eventhouse] [--keep DAYS] [--hot DAYS]
                                                    write a proposal in plan.json, in its part "live"
  live_data.py plan FOLDER                          check that part and show what it will do (changes nothing)
  live_data.py apply FOLDER                         upload the notebook, send the file of the example of what arrives, and catch up with it
  live_data.py send FOLDER --file PATH | --example  one more file arrives, or its events are sent to the Eventstream. Nothing is loaded yet
  live_data.py run FOLDER [--full]                  catch up with what has arrived, and go off. --full makes silver and gold again
  live_data.py on FOLDER [--minutes N] [--idle N]   stay on: look for new files again and again. It goes off by itself
  live_data.py off FOLDER [--now]                   turn it off, and show the numbers. --now cancels it in Fabric, without numbers
  live_data.py pause FOLDER | resume FOLDER         with an Eventstream: close its way to bronze, or open it again where it was
  live_data.py status FOLDER                        whether it is on, and the numbers of the last time

It has its own tables, notebook and checkpoints: the usual load does not change, and neither does its report.
"""
import argparse
import contextlib
import datetime
import hashlib
import json
import pathlib
import re
import sys
import tempfile
import time

import build
import definitions
import door
import house
import incremental
import route
import sources
import streams
from fabric import fab, run, show, stop
from sources import SourceError

EXAMPLES = {"es": "ventas_directo", "en": "live_sales"}
WAITING = ("NotStarted", "InProgress")
PLAN = {
    "en": {"title": "LIVE DATA: {project}", "head": "| Step | What it does | Name |", "raw": "Keeps each event as it came", "silver": "Each event once, by {key}, with its types", "gold": "Adds up {totals} in windows of {window} minutes (time: {time}), by {by}",
           "gold_all": "Adds up {totals} in windows of {window} minutes (time: {time})", "notebook": "The notebook that does it, with one checkpoint for each step", "arrives": "What arrives: files in Files/landing/live of {lakehouse}",
           "late": "An event is waited for {late} minutes. If its window is closed when it comes, it stays in silver and is not added up in gold.",
           "off": "It is off, and uses nothing, until you ask for it: run catches up and goes off; on stays on the minutes you say, looking every {every} seconds, and goes off by itself.",
           "clean": "What arrives is cleaned directly: the only copy as it came is the files themselves.", "first": "The file of the example of what arrives, {file}, enters as the first one: its events count as real ones.", "door": "Takes the events that are sent to its address, one by one, and leaves them in bronze", "arrives_door": "What arrives: events that are sent to the Eventstream {stream}",
           "open": "The Eventstream stays open after this: while events come it uses capacity. pause closes its way to bronze, and what is sent waits, one day at most. The rest is off until you ask for it: run catches up and goes off; on stays on the minutes you say, and goes off by itself.",
           "lost": "What is not JSON is lost at the Eventstream, and Fabric does not say it. A value of another type is not lost: everything enters as text.",
           "key": "To send events from this computer, the guide reads the key of the Eventstream each time. It is not shown or saved.",
           "written": "What sends the events has to write its values as the file of the example does: {written}.", "comma": "{name} with a comma and in quotation marks, \"1,5\" (0.125, with a point, would be read as 125)", "or_iso": " or 2026-12-31T09:05:00",
           "bronze_house": "Keeps each event as it came", "silver_house": "Each event once, by {key}, with its types: an update policy cleans it when it enters, and a materialized view keeps the first one", "gold_house": "Adds up {totals} in windows of {window} minutes (time: {time}){by_words}, each time that somebody asks", "by_words": ", by {by}", "queries": "Some queries in KQL, ready to open and run", "door_house": "Takes the events that are sent to its address, one by one, and leaves them in the KQL database",
           "late_house": "No event comes too late: gold is added up each time, so a late one is in its window as soon as it enters.",
           "open_house": "There is nothing to turn on: the Eventhouse works while events come or somebody asks, and that uses capacity. When nothing happens, it stops by itself. pause closes the way in, and what is sent waits, one day at most.",
           "keep_house": "The events are kept {keep} days, and the ones of the last {hot} days are close at hand, for quick queries. After {keep} days they are deleted by themselves.",
           "same": "The usual load, its tables and its report do not change."},
    "es": {"title": "DATOS EN DIRECTO: {project}", "head": "| Paso | Qué hace | Nombre |", "raw": "Guarda cada evento tal como llegó", "silver": "Cada evento una sola vez, por {key}, con sus tipos", "gold": "Suma {totals} en tramos de {window} minutos (hora: {time}), por {by}",
           "gold_all": "Suma {totals} en tramos de {window} minutos (hora: {time})", "notebook": "El cuaderno que lo hace, con un punto de control (checkpoint) para cada paso", "arrives": "Lo que llega: ficheros en Files/landing/live de {lakehouse}",
           "late": "A un evento se le espera {late} minutos. Si al llegar su tramo ya está cerrado, queda en silver y no se suma en gold.",
           "off": "Está apagado, y no gasta, hasta que lo pidas: run se pone al día y se apaga; on se queda encendido los minutos que digas, mira cada {every} segundos y se apaga solo.",
           "clean": "Lo que llega se limpia directamente: la única copia tal como llegó son los propios ficheros.", "first": "El fichero de muestra, {file}, entra como el primero que llega: sus eventos cuentan como reales.", "door": "Recibe los eventos que se envían a su dirección, uno a uno, y los deja en bronze", "arrives_door": "Lo que llega: eventos que se envían al Eventstream {stream}",
           "open": "El Eventstream se queda abierto después de esto: mientras llegan eventos, gasta capacidad. pause cierra su paso a bronze, y lo que se envíe espera, un día como mucho. Lo demás está apagado hasta que lo pidas: run se pone al día y se apaga; on se queda encendido los minutos que digas y se apaga solo.",
           "lost": "Lo que no es JSON se pierde en el Eventstream, y Fabric no avisa. Un valor de otro tipo no se pierde: todo entra como texto.",
           "key": "Para enviar eventos desde este ordenador, la guía lee cada vez la clave del Eventstream. Ni la enseña ni la guarda.",
           "written": "Lo que envíe los eventos tiene que escribir sus valores como el fichero de muestra: {written}.", "comma": "{name} con coma y entre comillas, \"1,5\" (0.125, con punto, se leería como 125)", "or_iso": " o 2026-12-31T09:05:00",
           "bronze_house": "Guarda cada evento tal como llegó", "silver_house": "Cada evento una sola vez, por {key}, con sus tipos: una política de actualización (update policy) lo limpia al entrar, y una vista materializada se queda con el primero", "gold_house": "Suma {totals} en tramos de {window} minutos (hora: {time}){by_words}, cada vez que alguien pregunta", "by_words": ", por {by}", "queries": "Unas consultas en KQL, listas para abrir y ejecutar", "door_house": "Recibe los eventos que se envían a su dirección, uno a uno, y los deja en la base KQL",
           "late_house": "Ningún evento llega demasiado tarde: gold se suma cada vez, así que uno tardío está en su tramo en cuanto entra.",
           "open_house": "No hay nada que encender: el Eventhouse trabaja mientras llegan eventos o alguien pregunta, y eso gasta capacidad. Si no pasa nada, se para solo. pause cierra la entrada, y lo que se envíe espera, un día como mucho.",
           "keep_house": "Los eventos se guardan {keep} días, y los de los últimos {hot} días están a mano, para consultas rápidas. Pasados {keep} días se borran solos.",
           "same": "La carga de siempre, sus tablas y su informe no cambian."},
}


# ---------------------------------------------------------------- the plan

def example_of(project, number=1):
    lang = project.plan["language"]
    if not incremental.is_example(project.plan):
        stop("this project is not the example. Give a file with some of the events that will arrive.")
    file = build.EXAMPLE / lang / f"{EXAMPLES[lang]}_{number}.csv"
    return str(file) if file.exists() else None


def origin_of(project, origin):
    return example_of(project) if origin == "example" else origin


def lookups(plan, columns, key):
    """The tables of the project that a column of the events points to, with that column."""
    event = {"columns": columns, "key": key}
    return {name: column for name, spec in plan["tables"].items() if len(spec["key"]) == 1 and (column := build.pointer(event, name, spec))}


def times(columns):
    return [name for name, column in columns.items() if column["type"] == "datetime"]


def look(folder, origin):
    project = incremental.project_of(folder)
    plan, needs = project.plan, build.needs_in(project.plan)
    print(f"Project {plan['project']}. Language: {plan['language']}")
    if not origin:
        said = route.said(needs, "fresh", plan["language"])
        print(f'At the beginning they said how soon they need it: "{said}". Do not ask it again.' if "needs" in plan and needs["fresh"] in ("min", "live") else "ASK how soon they need to see a new row")
        return print("Then, with a file that has some of the events: look --from <file>, or --from example.")
    found = sources.look(origin_of(project, origin))
    build.print_look(found)
    moments = times(found["columns"])
    print("\n1. When did each event happen? " + (f"Columns with a date and a time: {', '.join(moments)}" + (". ASK which one" if len(moments) > 1 else "") if moments else "STOP HERE: no column has a date with its time, and the windows need one"))
    print("2. Which column never repeats? " + (f"{' + '.join(found['key'])}: an event that arrives twice counts once" if found["key"] else "ASK: without a key, an event that arrives twice would count twice"))
    points = lookups(plan, found["columns"], found["key"])
    print("3. Tables of the project that can add their columns: " + (", ".join(f"{name}, by {column}: {', '.join(other for other in plan['tables'][name]['columns'] if other not in plan['tables'][name]['key'])}" for name, column in points.items()) or "none"))
    if "needs" in plan and needs["fresh"] in ("min", "live"):
        print(f"At the beginning they said how soon they need it: \"{route.said(needs, 'fresh', plan['language'])}\". Do not ask it again. "
              + ("run, with a schedule of some minutes, and it goes off between one time and the next" if needs["fresh"] == "min" else "The proposal is eventhouse, if an application can send the events, or with the example. Without anything that sends them, files, and on while they look at it"))
        route.print_piece(needs, "live", plan["language"])
    else:
        print("ASK: how often do they need to see the numbers? Every hour or every day: run, when it is time. Every few seconds, while they look at it: on")
    print("ASK: windows of how many minutes, and how late can an event arrive? Proposal: windows of 5 minutes, and 10 minutes late")
    print("ASK: how do the events arrive? As files that something leaves in a folder (the simplest: files), or sent one by one by an application, a device or another service (eventstream). If they will ask many questions about the last minutes, among millions of events: a KQL database (eventhouse)")
    print("ASK: keep what arrives as it came before cleaning it (recommended), or clean it directly? Only with files: the other two always keep it")


def propose(plan, origin, found):
    """A choice for everything, so that the person corrects instead of starting from nothing."""
    columns = {name: {field: details[field] for field in ("original", "type", "decimal", "format") if field in details} for name, details in found["columns"].items()}
    path = pathlib.Path(origin.partition("#")[0])
    table = re.sub(r"_\d+$", "", sources.safe_name(path.stem.replace("*", "")))
    if table in plan["tables"]:
        table += "_directo" if plan["language"] == "es" else "_live"
    points = lookups(plan, columns, found["key"])
    texts = lambda spec: [name for name, column in spec["columns"].items() if column["type"] == "text" and name not in spec["key"]]
    by = [name for name in plan["gold"]["by"] if any(name in texts(plan["tables"][other]) for other in points)][-1:]  # the widest group that the project already uses
    measures = []
    for measure in plan["gold"]["measures"]:
        try:
            if "count" in measure or sources.parse(measure["sum"], columns) is not None:
                measures.append(measure)
        except SourceError:
            pass
    linked = {*points.values(), *found["key"]}
    if not measures:
        measures = [{"name": sources.safe_name(name).replace("_", " ").capitalize(), "sum": name} for name, column in columns.items() if column["type"] in ("integer", "decimal") and name not in linked][:2]
        measures.append({"name": definitions.TEXTS[plan["language"]]["rows"], "count": True})
    return {"table": table, "gold": f"{table}_{'tramos' if plan['language'] == 'es' else 'windows'}", "notebook": f"{sources.safe_name(plan['project'])}_4_{'directo' if plan['language'] == 'es' else 'live'}",
            "from": str(path.resolve()) + origin[len(str(path)):] if path.exists() else origin, "columns": columns, "key": found["key"], "time": next(iter(times(columns)), None), "window": 5, "late": 10, "every": 10, "raw": True, "via": "files", "stream": f"{sources.safe_name(plan['project'])}_5_{'eventos' if plan['language'] == 'es' else 'events'}",
            "house": f"{sources.safe_name(plan['project'])}_4_kql", "queries": f"{sources.safe_name(plan['project'])}_6_{'consultas' if plan['language'] == 'es' else 'queries'}", "keep": 365, "hot": 31,
            "by": by, "join": None, "measures": measures}


def join_of(plan, live):
    """The table that brings the columns of `by` that the events do not have."""
    outside = [name for name in live["by"] if name not in live["columns"]]
    if not outside:
        return None
    points = lookups(plan, live["columns"], live["key"])
    table = next((name for name in points if all(column in plan["tables"][name]["columns"] for column in outside)), None)
    return {"table": table, "main_column": points[table], "lookup_column": plan["tables"][table]["key"][0]} if table else None


def draft(folder, args):
    project = incremental.project_of(folder)
    plan, origin = project.plan, origin_of(project, args.origin)
    live = propose(plan, origin, sources.look(origin))
    for field in ("key", "time", "window", "late", "every", "by", "keep", "hot"):
        if getattr(args, field) is not None:
            live[field] = getattr(args, field)
    if args.via:
        live["via"] = args.via
    if args.raw:
        live["raw"] = args.raw == "yes"
    if args.total:
        totals = [[part.strip() for part in total.split("=", 1)] for total in args.total]
        if any(len(total) != 2 for total in totals):
            stop('write each total as "Name=calculation", for example "Sales=units * price" or "Orders=count".')
        live["measures"] = [{"name": name, "count": True} if sum_ == "count" else {"name": name, "sum": sum_} for name, sum_ in totals]
    live["join"] = join_of(plan, live)
    plan["live"] = live
    definitions.write(project.folder / "plan.json", plan)
    show(plan_written_in=project.folder / "plan.json")
    print_plan(plan, project.state)


def validate(plan, state=None):
    live, problems = plan.get("live"), []

    def need(condition, problem):
        if not condition:
            problems.append(problem)
        return condition

    if not need(isinstance(live, dict), "plan.json has no part live. Run draft first."):
        return problems
    simple = re.compile(r"[A-Za-z][A-Za-z0-9_]{0,99}")
    for name in (live["table"], live["gold"]):
        need(simple.fullmatch(name), f"'{name}' is not a valid name for a table. Use letters without accents, numbers and _.")
    used = {*(name.lower() for name in plan["tables"]), plan["gold"]["table"].lower()}
    need(live["table"].lower() not in used and live["gold"].lower() not in used, "The live tables need names that the project does not have yet.")
    need(live["table"].lower() != live["gold"].lower(), "live.table and live.gold need different names.")
    need(re.fullmatch(r"\w[\w -]{0,99}", live["notebook"]) and live["notebook"].lower() not in {name.lower() for name in plan["names"].values()}, "live.notebook needs a name that the project does not have yet.")
    columns = live["columns"]
    need(live.get("via", "files") in ("files", "eventstream", "eventhouse"), "live.via has to be files, eventstream or eventhouse.")
    if door.used(live):
        need(live["raw"], f"With an {live['via'].capitalize()}, live.raw has to be true: it always leaves what arrives in a table, and that table is bronze.")
        need(re.fullmatch(r"\w[\w -]{0,99}", live.get("stream") or "") and live["stream"].lower() not in {name.lower() for name in [*plan["names"].values(), live["notebook"]]}, "live.stream needs a name that the project does not have yet.")
        originals = [column["original"] for column in columns.values()]
        need(not any(set(name) & set("[]") for name in originals) and "_sent" not in originals and len({name.lower() for name in originals}) == len(originals),
             "With an Eventstream, the columns that arrive cannot have [ or ], be called _sent, or have two names that only differ in capital letters.")
        need(not {name.lower() for name in columns} & door.ADDED, "With an Eventstream, a column cannot be called EventProcessedUtcTime, PartitionId or EventEnqueuedUtcTime: Fabric adds those. Give it another name in live.columns.")
    if house.used(live):
        problems.extend(house.problems(plan))
        others = {name.lower() for name in [*plan["names"].values(), live["stream"]]}
        need(all(re.fullmatch(r"\w[\w -]{0,99}", live.get(field) or "") and live[field].lower() not in others for field in ("house", "queries")) and live["house"].lower() != live["queries"].lower(), "live.house and live.queries need names that the project does not have yet.")
    for name, column in columns.items():
        need(simple.fullmatch(name), f"'{name}' is not a valid name for a column.")
        need(column["type"] in definitions.TYPES, f"The type of '{name}' has to be one of: {', '.join(definitions.TYPES)}.")
        need(column["type"] not in ("date", "datetime") or column.get("format") in sources.DATE_FORMATS, f"The format of '{name}' has to be one of: {'  '.join(sources.DATE_FORMATS)}")
    need(live["key"] and all(name in columns for name in live["key"]), f"live.key has to be the column that never repeats: one of {', '.join(columns)}. Without it, an event that arrives twice would count twice.")
    need(columns.get(live["time"], {}).get("type") == "datetime", f"live.time has to be a column with a date and its time: {', '.join(times(columns)) or 'the events have none, and the windows need it'}.")
    for field, low, high in (("window", 1, 1440), ("late", 0, 10080), ("every", 5, 3600)):
        need(isinstance(live[field], int) and low <= live[field] <= high, f"live.{field} has to be a whole number from {low} to {high}.")
    if live["join"]:
        other = plan["tables"].get(live["join"]["table"])
        if need(other, f"live.join has to name a table of the project: {', '.join(plan['tables'])}."):
            need(other["key"] == [live["join"]["lookup_column"]], f"The key of {live['join']['table']} has to be {live['join']['lookup_column']}. If not, the join would repeat events.")
            need(columns.get(live["join"]["main_column"], {}).get("type") == other["columns"].get(live["join"]["lookup_column"], {}).get("type", "?"), f"{live['join']['main_column']} and {live['join']['table']}.{live['join']['lookup_column']} have to exist and have the same type.")
            known = streams.columns(plan)
        else:
            known = columns
    else:
        known = columns
    for name in live["by"]:
        need(name in known, f"live.by has '{name}', which is not in the events or in a table that they point to.")
        need(name != live["time"], f"live.by has '{name}', and the windows already come from it.")
    need(live["measures"], "live.measures needs at least one total.")
    for measure in live["measures"]:
        if need(measure.get("name") and ("sum" in measure) != ("count" in measure), "Each total needs a name, and either sum or count.") and "sum" in measure:
            try:
                sources.parse(measure["sum"], columns)
            except SourceError as error:
                problems.append(f"{error} In the live data, the totals use the columns of the events.")
    final = [*streams.words(plan), *live["by"], *(definitions.measure_column(plan, measure) for measure in live["measures"] if measure.get("name"))]
    need(len(set(final)) == len(final), "Two columns of the live gold table have the same name.")
    before = (state or {}).get("live")
    if before:
        made = lambda one, kind, field: one.get(field) if kind in state.get("items", {}) else None  # a name can still change while its item is not there
        fixed = lambda one: (one["table"], one["gold"], one["raw"], one.get("via", "files"), made(one, "live_notebook", "notebook"), made(one, "live_stream", "stream"), made(one, "live_house", "house"), made(one, "live_queries", "queries"),
                             {name: column["original"] for name, column in one["columns"].items()})
        need(fixed(before) == fixed(live), "The names of the live tables, of the notebook and of the Eventstream, the columns that arrive, live.via and live.raw cannot change once they are in Fabric. The rest can: the key, the time, the types, the windows, the totals.")
    return problems


def how_written(live, words):
    """The values that can be written in more than one way. An application writes them in its own, and then they are set aside, or read wrong."""
    found = []
    for name, column in live["columns"].items():
        form = sources.DATE_FORMATS.get(column.get("format"))
        if form:
            written = datetime.datetime(2026, 12, 31, 9, 5).strftime(form if isinstance(form, str) else form[0].replace("%z", "Z"))
            found.append(f"{name}: {written}" + (words["or_iso"] if house.used(live) and "T" not in written else ""))
        if column.get("decimal") == ",":
            found.append(words["comma"].format(name=name))
    return "; ".join(found)


def print_plan(plan, state=None, done=False):
    """The table of the plan, and what is wrong in it. done: it is already in Fabric, so there is nothing to approve."""
    problems = validate(plan, state)
    if "live" in plan and not any("valid name" in problem or "has to be a column" in problem for problem in problems):
        words, live, layers = PLAN.get(plan["language"], PLAN["en"]), plan["live"], plan["layers"]
        facts = {"key": " + ".join(live["key"]), "totals": ", ".join(measure["name"] for measure in live["measures"]), "by": ", ".join(live["by"]), "window": live["window"], "time": live["time"]}
        print(f"\n{words['title'].format(**plan)}\n\n{words['arrives_door'].format(**live) if door.used(live) else words['arrives'].format(**plan['names'])}\n\n{words['head']}\n|---|---|---|")
        lines = [*([("Eventstream", words["door"], live["stream"])] if door.used(live) else []), *([("Bronze", words["raw"], f"{layers['bronze']}.{live['table']}")] if live["raw"] else []), ("Silver", words["silver"].format(**facts), f"{layers['silver']}.{live['table']}"),
                 ("Gold", words["gold" if live["by"] else "gold_all"].format(**facts), f"{layers['gold']}.{live['gold']}"), ("Spark", words["notebook"], live["notebook"])]
        if house.used(live):
            inside = house.tables(live)
            facts["by_words"] = words["by_words"].format(**facts) if live["by"] else ""
            lines = [("Eventstream", words["door_house"], live["stream"]), *((step, words[f"{step.lower()}_house"].format(**facts), f"{live['house']}: {inside[step.lower()]}") for step in ("Bronze", "Silver", "Gold")), ("KQL", words["queries"], live["queries"])]
        for number, (step, what, name) in enumerate(lines, 1):
            print(f"| {number}. {step} | {what} | `{name}` |")
        print()
        way = ("late_house", "open_house", "keep_house", "lost", "key") if house.used(live) else ("late", "open", "lost", "key") if door.used(live) else ("late", "off")
        for line in (*way, *(() if live["raw"] else ("clean",)), *(() if done or (state or {}).get("live") else ("first",)), *(("written",) if how_written(live, words) else ()), "same"):
            print(words[line].format(**live, written=how_written(live, words), file=re.split(r"[\\\\/]", live["from"])[-1]))
    if done:
        return True
    print("\n" + ("\n".join(f"FIX: {problem}" for problem in problems) or "The plan is ready. Nothing has been changed yet.\nNext: copy to the person the table and the lines above word for word, and ask if it is right."))
    return not problems


# ---------------------------------------------------------------- in Fabric

def project_of(folder):
    project = incremental.project_of(folder)
    if "live" not in project.state or ("live_base" if house.used(project.state["live"]) else "live_notebook") not in project.state["items"]:
        stop("this project has no live data yet. Run draft, and then apply.")
    if door.used(project.state["live"]) and "live_stream" not in project.state["items"]:
        stop("the last apply did not finish: there is no Eventstream yet. Run apply again: it goes on from there.")
    return project


def agreed(project):
    if project.plan.get("live") != project.state["live"]:
        stop("the part live of plan.json has changed since apply. Run plan, and then apply.")


def running(project):
    """The run of the notebook that has not ended, if there is one: also one that somebody started in Fabric. Two at once would break the checkpoints."""
    if not project.state["items"].get("live_notebook"):
        return None
    return next((one for one in project.runs("live_notebook") if one["status"] in WAITING), None)


def free(project):
    if one := running(project):
        stop(f"the live data is on: it started at {one.get('startTimeUtc') or 'a moment ago'} (UTC). Nothing was done. Turn it off first with off, or wait: it goes off by itself.")


def apply(folder):
    project = incremental.project_of(folder)
    plan, state = project.plan, project.state
    if problems := validate(plan, state) + build.validate(plan):
        stop("the plan is not ready.\n" + "\n".join(f"FIX: {problem}" for problem in problems))
    project.begin()
    again = "live" in state and ("live_base" if house.used(plan["live"]) else "live_notebook") in state["items"]
    if again:
        free(project)
        if changed := incremental.by_hand(project, ["live_base" if house.used(plan["live"]) else "live_notebook"]):
            stop(f"{'the KQL database' if house.used(plan['live']) else 'the notebook'} was changed by hand, and this has to write it again: {', '.join(changed)}. Keep a copy of your changes somewhere else and delete that folder, or leave it as it is.")
    before = state.get("live")
    if house.used(plan["live"]) and again:
        before = state.get("live_before") or before  # a change that did not finish: silver is still as it was before it
        if house.reads_differently(before, plan["live"]) or state.get("live_remake"):
            state["live_before"] = before
    state["live"] = plan["live"]
    project.save()
    if house.used(plan["live"]):
        return apply_house(project)
    project.publish("live_notebook", lambda target: definitions.write(target / "notebook-content.py", streams.notebook(plan)))
    if door.used(plan["live"]):
        open_door(project)
    if not state.get("live_files") and not plan["live"]["from"].startswith("http"):
        upload(project, plan["live"]["from"])
    print("The live data is ready. It catches up now for the first time, and goes off.", flush=True)
    catch_up(project, full=again and before != plan["live"])
    show(open_it=project.link("live_notebook"))


def apply_house(project):
    """The KQL database first, and then the Eventstream that writes in it. With live_before in the state, silver has to be made
    again: it stays there until that ends well, so an apply that was cut does it whole the next time."""
    live, found = project.plan["live"], None
    if before := project.state.get("live_before"):
        with shut(project):
            print("Silver has to be made again: its old tables go first, and bronze stays...", flush=True)
            house.ask(project, orders=house.forget(before))
            house.build(project)
            found = clean_again(project)
            project.state.pop("live_before")
            project.save()
    else:
        house.build(project)
    open_door(project)
    if not project.state.get("live_files") and not live["from"].startswith("http"):
        upload(project, live["from"])
        found = None
    print("The live data is ready. These are its numbers now.", flush=True)
    count_house(project, found=found)
    show(open_it=project.link("live_queries"))


def reopen(project):
    """Open the way in that this guide closed. If it does not open, it says so, and the next command tries again."""
    status = door.switch(project, "Running")
    if status == "Running":
        project.state.pop("live_shut", None)
        project.save()
    else:
        print(f"WARNING: the Eventstream was closed for a moment, and it has not opened yet: it is {status}. What is sent waits, one day at most. Run resume in some minutes")


@contextlib.contextmanager
def shut(project):
    """With the way in closed: an event that entered in the middle could be left out. What is sent waits."""
    open_before = project.state["items"].get("live_stream") and (door.destination(project)["status"] == "Running" or project.state.get("live_shut"))
    if open_before:
        project.state["live_shut"] = True  # if this command is cut in the middle, the next one opens it again
        project.save()
        door.switch(project, "Paused")
    try:
        yield
    finally:
        if open_before:
            reopen(project)


def open_door(project):
    """The Eventstream is made once: nothing of what it does can change later, and making it again would change its address."""
    if not project.state["items"].get("live_stream") or not project.ours("live_stream"):
        project.publish("live_stream", lambda target: door.write(target, project.plan, project.state))
        print("The Eventstream is made. It takes between two and four minutes to start...", flush=True)
    status = door.destination(project)["status"]
    if status not in ("Running", "Paused"):
        status = door.wait_for(project, "Running")
    if status == "Paused" and project.state.get("live_shut"):
        reopen(project)
    if status not in ("Running", "Paused"):
        stop(f"the Eventstream has not started: its way to bronze is {status}. Run apply again in some minutes, or look at it here: {project.link('live_stream')}")


def upload(project, file):
    """A file of events, as what sends them would write it: JSON, one event in each line, with its own name. Spark never reads again a name that it has seen."""
    plan, state, live = project.plan, project.state, project.state["live"]
    found = sources.read(file)
    expected = [column["original"] for column in live["columns"].values()]
    if missing := [name for name in expected if name not in found["header"]]:
        stop(f"{file} does not have the columns of what arrives. Missing: {', '.join(missing)}. It has: {', '.join(found['header'])}. Nothing was uploaded.")
    events = [{name: value for name, value in zip(found["header"], row) if name in expected and value.strip()} for row in found["rows"]]
    content = ("\n".join(json.dumps(event, ensure_ascii=False) for event in events) + "\n").encode("utf-8")
    now = datetime.datetime.now(datetime.timezone.utc)
    name = f"{live['table']}__{now:%Y%m%dT%H%M%S%f}_{hashlib.sha256(content).hexdigest()[:8]}.json"
    if door.used(live):
        return through_door(project, name, file, events, content, now)
    landing = f"{project.path('lakehouse')}/Files/landing"
    for place in (landing, f"{landing}/live"):
        if not fab("exists", place).lower().startswith("true"):
            fab("mkdir", place)
    local = incremental.keep_copy(project, name, content)
    fab("cp", local, f"{landing}/live/{name}", "-f")
    state.setdefault("live_files", []).append({"file": name, "local": local, "from": str(file), "sent": now.isoformat()})
    project.save()
    show(uploaded=f"{name}, with {len(events)} events, to Files/landing/live of {plan['names']['lakehouse']}")


def through_door(project, name, file, events, content, now):
    """The same events, sent one by one to the Eventstream. Each one carries in _sent the name of its sending, to count them in bronze."""
    record = {"file": name, "local": incremental.keep_copy(project, name, content), "from": str(file), "sent": now.isoformat(), "events": 0}
    closed, before = door.destination(project)["status"] == "Paused", set() if house.used(project.state["live"]) else door.commits(project)

    def sent(number):
        if not record["events"]:
            project.state.setdefault("live_files", []).append(record)
        record["events"] = number
        project.save()

    door.send(project, [json.dumps(event | {"_sent": name}, ensure_ascii=False) for event in events], sent)
    show(sent=f"{len(events)} events to the Eventstream {project.state['live']['stream']}")
    if closed:
        return print("It is paused: they wait there, one day at most, until resume.")
    if house.used(project.state["live"]):
        project.state["live_sent"] = time.time()  # run gives them some seconds to enter
        return project.save()
    print("Waiting to see them enter in bronze...", flush=True)
    took = door.arrived(project, before)
    if took is None:
        print(f"WARNING: nothing new has entered in bronze in two minutes. Look at the Eventstream: {project.link('live_stream')}")
    else:
        show(in_bronze=f"yes, seen {took} seconds after they were sent. run counts them one by one")


def switch_door(folder, wanted):
    project = project_of(folder)
    if not door.used(project.state["live"]):
        stop("the events of this project arrive as files: there is no Eventstream to pause. To stop the notebook, use off.")
    print("It takes between one and three minutes...", flush=True)
    status = door.switch(project, wanted)
    if status != wanted:
        stop(f"it is still {status}. Look at it here: {project.link('live_stream')}")
    project.state.pop("live_shut", None)
    project.save()
    show(eventstream="paused. What is sent waits there, one day at most: after that it is lost. To let it in: resume" if wanted == "Paused" else "open again. What was waiting enters now, in a minute or two")


def door_state(project):
    """Whether the Eventstream is open, for the ones who come back later."""
    status = door.destination(project)["status"]
    return {"Running": "OPEN: what is sent enters in bronze in some seconds. While events come, it uses capacity. To close it: pause",
            "Paused": "paused: what is sent waits, one day at most. To let it in: resume"}.get(status, f"{status}. Look at it here: {project.link('live_stream')}")


def send(folder, file, example):
    project = project_of(folder)
    if example:
        sent = {pathlib.Path(one["from"]).name for one in project.state.get("live_files", [])}
        file = next((one for number in range(1, 10) if (one := example_of(project, number)) and pathlib.Path(one).name not in sent), None)
        if not file:
            stop("the example has no more files: all of them were sent.")
    if not file:
        stop("say the file that arrives, with --file, or --example.")
    upload(project, file)
    print("next step: " + ("it is on: it takes it by itself in some seconds" if running(project) else "nothing is loaded yet: run, or on"))


def clear_checks(project):
    for name in ("live.json", "live_now.json", "live_off.txt"):
        run("rm", f"{project.path('lakehouse')}/Files/checks/{name}", "-f")


def fetch(project, name):
    with tempfile.TemporaryDirectory() as temporary:
        code, _ = run("cp", f"{project.path('lakehouse')}/Files/checks/{name}", temporary, "-f")
        return None if code else json.loads(pathlib.Path(temporary, name).read_text(encoding="utf-8"))


def catch_up(project, full=False):
    clear_checks(project)
    print("Running the notebook. It takes between two and four minutes...", flush=True)
    incremental.run_job(project, "live_notebook", full)
    report(project, full=full)


def only_with_notebook(project):
    if house.used(project.state["live"]):
        stop("with an Eventhouse there is no notebook to turn on or off: it works when events come or when somebody asks, and stops by itself. To close the way in, use pause.")


def switch_on(folder, minutes, idle):
    project = project_of(folder)
    only_with_notebook(project)
    agreed(project)
    if not (1 <= minutes <= 60 and 1 <= idle <= 60):
        stop("minutes and idle go from 1 to 60. To have it on all day, the notebook is not the place: see the guide, 'On all day'.")
    project.begin()
    free(project)
    clear_checks(project)
    before = {one["id"] for one in project.runs("live_notebook")}
    fab("job", "start", project.path("live_notebook"), "-P", f"minutes:int={minutes},idle:int={idle}")
    for _ in range(30):
        time.sleep(4)
        new = next((one for one in project.runs("live_notebook") if one["id"] not in before), None)
        if new and new["status"] != "NotStarted":
            break
    if not new or new["status"] not in WAITING:
        stop(f"it did not start.\n{project.reason('live_notebook') or (new or {}).get('status', 'Fabric does not show it')}\nLook at it here: {project.link('live_notebook')}")
    project.state["live_on"] = {"id": new["id"], "minutes": minutes, "idle": idle}
    project.save()
    show(on=f"yes. It looks for {'new events in bronze' if door.used(project.state['live']) else 'new files'} every {project.state['live']['every']} seconds, and starts reading in about one minute",
         it_goes_off=f"by itself after {minutes} minutes, or before if nothing arrives for {idle}. Or now, with off", next_step="send, status, off", open_it=project.link("live_notebook"))


def ended(project, wait):
    """Wait until it is off. The last run, or None if it is still on."""
    for number in range(wait // 10 + 1):
        if number:
            time.sleep(10)
        if not running(project):
            return project.runs("live_notebook")[0]
    return None


def after(project, last):
    if last["status"] != "Completed":
        stop(f"the live data did not end well ({last['status']}).\n{project.reason('live_notebook') or (last.get('failureReason') or {}).get('message', '')}\n"
             f"Nothing is lost: what it had read is in its checkpoints, and run goes on from there. It is here: {project.link('live_notebook')}")
    report(project)


def switch_off(folder, now):
    project = project_of(folder)
    only_with_notebook(project)
    one = running(project)
    if not one:
        return print("It is already off. See the numbers of the last time with status.")
    if now:
        fab("job", "run-cancel", project.path("live_notebook"), "--id", one["id"], "--wait")
        return print("Cancelled in Fabric: it is off. Nothing is lost: run goes on from the last thing it wrote.")
    with tempfile.TemporaryDirectory() as temporary:
        file = pathlib.Path(temporary, "live_off.txt")
        file.write_text("off", encoding="utf-8")
        fab("cp", str(file), f"{project.path('lakehouse')}/Files/checks/live_off.txt", "-f")
    print("Asked to turn it off. It ends what it is doing, takes the last files and counts. It takes one or two minutes...", flush=True)
    last = ended(project, 420)
    if not last:
        stop("it is still on after seven minutes. Cancel it in Fabric with off --now: nothing is lost.")
    after(project, last)


def status(folder):
    project = project_of(folder)
    print_plan({**project.plan, "live": project.state["live"]}, done=True)
    if project.plan.get("live") != project.state["live"]:
        print("WARNING: plan.json has changed since apply. Run plan, and apply again to use it.")
    build.print_later(project)
    if project.state.get("live_before"):
        print("\nWARNING: the last change of the plan was cut before it ended. Nothing is lost. Run apply again: it ends it, and opens the Eventstream if this guide had closed it.")
    if door.used(project.state["live"]):
        print(f"\nThe Eventstream {project.state['live']['stream']} is {door_state(project)}\nopen the Eventstream: {project.link('live_stream')}")
    if house.used(project.state["live"]):
        print(f"\nThere is nothing to turn on or off. The numbers of now: run\nopen the queries: {project.link('live_queries')}\nopen the KQL database: {project.link('live_base')}")
        return
    if one := running(project):
        now = fetch(project, "live_now.json")
        print(f"\nIT IS ON since {one.get('startTimeUtc') or 'a moment ago'} (UTC). " + (f"At {now['moment']} silver had {now['events_in_silver']} events" if now else "It has not read anything yet"))
        return
    print("\nIt is off.")
    runs = project.runs("live_notebook")
    if runs and fetch(project, "live.json"):
        after(project, runs[0])
    elif runs:
        after(project, runs[0]) if runs[0]["status"] != "Completed" else print("The last time it was cut, so there are no numbers. Nothing is lost: run goes on from there.")


def expected(project):
    """The events that silver should have and their totals, worked out here from the files that were sent, without Fabric."""
    live, best = project.state["live"], {}
    files = project.state.get("live_files", [])
    if not files or not all(pathlib.Path(one["local"]).exists() for one in files):
        return None
    for one in files:
        latest = datetime.datetime.fromisoformat(one["sent"]).replace(tzinfo=None) + datetime.timedelta(days=1)
        found = []
        for line in pathlib.Path(one["local"]).read_text(encoding="utf-8").splitlines():
            event = json.loads(line)
            text = [(event.get(column["original"]) or "").strip(sources.SPACES) or None for column in live["columns"].values()]
            row = {name: sources.convert(value, column) for value, (name, column) in zip(text, live["columns"].items())}
            moment = row[live["time"]]
            if moment and moment.tzinfo:
                moment = moment.astimezone(datetime.timezone.utc).replace(tzinfo=None)
            if all(row[name] is not None for name in live["key"]) and moment and moment <= latest:
                found.append(([(value is not None, value or "") for value in text], row))
        for _, row in sorted(found, key=lambda pair: pair[0]):
            best.setdefault(tuple(row[name] for name in live["key"]), row)  # the first one that arrived stays
    totals = {}
    for measure in live["measures"]:
        tree = None if "count" in measure else sources.parse(measure["sum"], live["columns"])
        totals[measure["name"]] = sum(1 if tree is None else sources.value_of(tree, row) or 0 for row in best.values())
    return {"events": len(best), "totals": totals}


def report_door(project, arrived):
    """What was sent from here against what bronze has: an event can be lost before bronze, and the numbers of the layers would not show it."""
    old = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=project.state["live"].get("keep", 36500))
    sent = {one["file"]: one for one in project.state.get("live_files", []) if datetime.datetime.fromisoformat(one["sent"]) > old}  # an Eventhouse does not keep them for ever
    later = [name for name, one in sent.items() if name not in arrived["sent"] and datetime.datetime.fromisoformat(one["sent"]) > datetime.datetime.fromisoformat(arrived.get("counted", "9999-12-31T00:00:00+00:00"))]
    files = {name: one["events"] for name, one in sent.items() if name not in later}
    entered = {name: arrived["sent"].get(name, 0) for name in files}
    short = sum(max(0, files[name] - entered[name]) for name in files)
    twice = sum(max(0, entered[name] - files[name]) for name in files)
    others = arrived["events"] - sum(entered.values())
    if files:
        print(f"  Sent from here: {sum(files.values())}. Of those, in bronze: {sum(entered.values()) - twice}. " + ("Match: yes" if not short else f"WARNING: {short} were not in bronze when the notebook looked. If the Eventstream was paused, or they had just been sent, they are on their way: run counts them again. If not, they were lost there: look at its errors in Fabric"))
    if later:
        print(f"  Sent after these numbers: {sum(sent[name]['events'] for name in later)}. run counts them")
    if twice:
        print(f"  {twice} of them entered twice: an Eventstream can deliver an event again. They are among the repeated ones, and do not count twice")
    if others:
        print(f"  Sent from another place: {others}. How many were sent is only known there: {door.LOST[0].lower()}{door.LOST[1:]}")


def clean_again(project):
    """Silver, made again from everything that bronze has, with the way in closed. The numbers of the end come with it."""
    project.state["live_remake"] = True
    project.save()
    print("Cleaning again everything that bronze has. It takes some minutes...", flush=True)
    found = house.ask(project, house.counts(project.plan), [*house.outside(project), *house.remake(project.plan)])
    project.state.pop("live_remake")
    project.save()
    return found


def count_house(project, full=False, found=None):
    """The numbers of the KQL database, asked now. There is nothing to load: the events clean themselves when they enter."""
    plan, live, state = project.plan, project.state["live"], project.state
    if state.get("live_before"):
        stop("the last change of the plan did not finish. Run apply again: it goes on from there.")
    if not found:
        if state.get("live_shut") and not (full or state.get("live_remake")):
            reopen(project)
        if (wait := 30 - (time.time() - state.pop("live_sent", 0))) > 0:
            time.sleep(wait)
        if full or state.get("live_remake"):
            with shut(project):
                found = clean_again(project)
        else:
            print("Asking the KQL database. It takes one or two minutes...", flush=True)
            found = house.ask(project, house.counts(plan), house.outside(project))
    names = house.tables(live)
    one = lambda name: (found.get(name) or [{}])[0]
    aside = {row["_why"]: row["events"] for row in found.get("aside", [])}
    arrived, now = one("bronze")["events"], one("silver")["events"]
    repeated = one("valid")["events"] - one("keys")["Count"]
    print(f"\nARRIVED, and kept ({live['keep']} days): {arrived} events in the KQL database, through the Eventstream {live['stream']}")
    report_door(project, {"events": arrived, "sent": {row["sent"]: row["events"] for row in found.get("sent", [])}, "counted": datetime.datetime.now(datetime.timezone.utc).isoformat()})
    if door.destination(project)["status"] == "Paused":
        print("  The way in is closed: what is sent waits, one day at most. To let it in: resume")
    if one("failures").get("events"):
        print(f"  WARNING: {one('failures')['events']} time(s) the KQL database could not keep what the Eventstream gave it. The last one, at {one('failures')['failed_at']}: {str(one('failures')['why'])[:200]}")
    before = state.get("live_events", 0)
    print(f"\nSILVER, {names['silver']}: {now} events" + (f", {now - before} more than the last time" if now > before and before else ""))
    print(f"  {arrived} arrived = {now} in silver + {repeated} repeated + {sum(aside.values())} set aside. Match: {'yes' if arrived == now + repeated + sum(aside.values()) else 'NO, something is wrong'}")
    if aside:
        print(f"  Set aside, and still in {names['bronze']}: " + ", ".join(f"{number} {why}" for why, number in aside.items()))
    if one("changed")["Count"]:
        print(f"  WARNING: {one('changed')['Count']} keys arrived again with other values. The first one stays: an event is something that happened, and does not change. Ask if that is right")
    if unread := {name: number for name, number in one("unread").items() if number}:
        print(f"  WARNING: values that did not fit their type and were left empty: {unread}")
    if not one("health").get("IsHealthy", True):
        print(f"  WARNING: the materialized view is not well: {one('health')}")
    gold = one("gold")
    print(f"\nGOLD, {names['gold']}: {gold['windows']} windows of {live['window']} minutes. {gold['rows_']} rows, added up now")
    print("  Every window has the same events as silver. Match: yes" if (gold["events"] or 0) == now else f"  Match: NO, something is wrong: gold has {gold['events']} events and silver {now}")
    outside = expected(project)
    if outside and (outside["events"] != now or one("changed")["Count"]):
        print(f"  NOTE: what was sent from here has {outside['events']} different events, and silver has {now}: others arrived in another way, or some are waiting")
        outside = None
    for measure in live["measures"]:
        name = measure["name"]
        build.compare(f"  {name}", {names["silver"]: one("silver_totals")[name], **({"the files, worked out here without Fabric": outside["totals"][name]} if outside else {}), names["gold"]: one("gold_totals")[name]})
    state["live_events"] = now
    project.save()


def report(project, full=False):
    """What arrived, what entered and what was added up. Every number was counted again in the tables."""
    checks = fetch(project, "live.json")
    if checks is None:
        stop("the numbers are not there: it did not finish. Look at the notebook.")
    plan, live, arrived, silver, gold = project.plan, project.state["live"], checks["arrived"], checks["silver"], checks["gold"]
    names = f"{plan['layers']['silver']}.{live['table']}", f"{plan['layers']['gold']}.{live['gold']}"
    if on := checks.get("on"):
        print(f"\nIt was on {max(1, round(on['seconds_on'] / 60))} minute(s), and it went off because {on['why_off']}.")
    aside = sum(arrived["aside"].values())
    print(f"\nARRIVED, since the beginning: {arrived['events']} events " + (f"in bronze, through the Eventstream {live['stream']}" if door.used(live) else f"in {arrived['files']} file(s)"))
    if door.used(live):
        report_door(project, arrived)
    same = silver["now"] == silver["expected"] and arrived["events"] == silver["now"] + arrived["repeated"] + aside
    print(f"\nSILVER, {names[0]}: " + (f"made again: {silver['now']} events" if full else f"{silver['before']} events before + {silver['now'] - silver['before']} new = {silver['now']} now" if silver["now"] != silver["before"] else f"nothing new. {silver['now']} events"))
    print(f"  {arrived['events']} arrived = {silver['now']} in silver + {arrived['repeated']} repeated + {aside} set aside. Match: {'yes' if same else 'NO, something is wrong'}")
    if aside:
        where = f"{plan['layers']['bronze']}.{live['table']}" if live["raw"] else "the files"
        print(f"  Set aside, and still in {where}: " + ", ".join(f"{number} {why}" for why, number in arrived["aside"].items()))
    if arrived["same_key_other_values"]:
        print(f"  WARNING: {arrived['same_key_other_values']} keys arrived again with other values. The first one stays: an event is something that happened, and does not change. Ask if that is right")
    if arrived["not_readable"]:
        print(f"  WARNING: values that did not fit their type and were left empty: {arrived['not_readable']}")
    print(f"\nGOLD, {names[1]}: {gold['windows']} windows of {live['window']} minutes, {gold['open']} of them still open. {gold['rows']} rows")
    if gold["newest"] != "None":
        print(f"  The newest event is of {gold['newest']}. Minus {live['late']} minutes: the windows that ended by {gold['clock']} are closed")
    if gold["wrong_windows"]:
        print(f"  Match: NO, something is wrong in {gold['wrong_windows']} window(s): gold does not have the same events as silver, and it is not because they came late")
    elif gold["late"]:
        print(f"  {gold['late']} event(s) came when their window was already closed ({', '.join(gold['late_windows'])}): they are in silver and are not added up in gold. The other windows have the same events as silver. Match: yes")
    else:
        print("  Every window has the same events as silver. Match: yes")
    if gold["without_match"]:
        print(f"  {gold['without_match']} event(s) without a match in {live['join']['table']}: they are added up without its columns")
    outside = expected(project)
    if outside and outside["events"] != silver["now"]:
        print(f"  NOTE: what was sent from here has {outside['events']} different events, and silver has {silver['now']}: others arrived in another way, or some are waiting")
        outside = None
    for measure in live["measures"]:
        column, name = definitions.measure_column(plan, measure), measure["name"]
        values = {names[0]: checks["totals_in_silver"][column]}
        if outside:
            values["the files, worked out here without Fabric"] = outside["totals"][name]
        if gold["late"]:
            if outside:
                build.compare(f"  {name}", values)
            build.compare(f"  {name}, in the windows with nothing late", {names[0]: checks["totals_in_silver_same"][column], names[1]: checks["totals_in_gold_same"][column]})
            print(f"  {name}, whole: {round(checks['totals_in_silver'][column] or 0, 2)} in silver, {round(checks['totals_in_gold'][column] or 0, 2)} in gold. The difference is what came late")
        else:
            build.compare(f"  {name}", values | {names[1]: checks["totals_in_gold"][column]})
    if silver["now"] == silver["before"] and not full and not gold["wrong_windows"]:
        print("\nNOTHING NEW: no event entered silver this time.")
    if full:
        print("\nMade again from everything that arrived, all at once: an event that came late the first time can be added up now, because its window was not closed yet when it was read.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("look", "draft"):
        command = commands.add_parser(name)
        command.add_argument("folder")
        command.add_argument("--from", dest="origin", required=name == "draft")
    for field in ("window", "late", "every", "keep", "hot"):
        command.add_argument(f"--{field}", type=int)
    command.add_argument("--key", nargs="+")
    command.add_argument("--time")
    command.add_argument("--by", nargs="*")
    command.add_argument("--total", nargs="+")
    command.add_argument("--raw", choices=["yes", "no"])
    command.add_argument("--via", choices=["files", "eventstream", "eventhouse"])
    for name in ("plan", "apply", "status", "pause", "resume"):
        commands.add_parser(name).add_argument("folder")
    command = commands.add_parser("send")
    command.add_argument("folder")
    command.add_argument("--file")
    command.add_argument("--example", action="store_true")
    command = commands.add_parser("run")
    command.add_argument("folder")
    command.add_argument("--full", action="store_true")
    command = commands.add_parser("on")
    command.add_argument("folder")
    command.add_argument("--minutes", type=int, default=10)
    command.add_argument("--idle", type=int, default=5)
    command = commands.add_parser("off")
    command.add_argument("folder")
    command.add_argument("--now", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "look":
            return look(args.folder, args.origin)
        if args.command == "draft":
            return draft(args.folder, args)
        if args.command == "plan":
            project = incremental.project_of(args.folder)
            sys.exit(not print_plan(project.plan, project.state))
        if args.command == "apply":
            return apply(args.folder)
        if args.command == "send":
            return send(args.folder, args.file, args.example)
        if args.command == "on":
            return switch_on(args.folder, args.minutes, args.idle)
        if args.command == "off":
            return switch_off(args.folder, args.now)
        if args.command in ("pause", "resume"):
            return switch_door(args.folder, "Paused" if args.command == "pause" else "Running")
        if args.command == "status":
            return status(args.folder)
        project = project_of(args.folder)
        agreed(project)
        project.begin()
        if house.used(project.state["live"]):
            return count_house(project, args.full)
        free(project)
        catch_up(project, args.full)
    except SourceError as error:
        stop(str(error))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
