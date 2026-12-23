"""Data that keeps arriving: one more piece of a project made with new-project, with Spark Structured Streaming.

  live_data.py look FOLDER --from FILE|example      an example of what arrives: its columns, and the questions (changes nothing)
  live_data.py draft FOLDER --from FILE|example [--key ...] [--time COLUMN] [--window MINUTES] [--late MINUTES] [--every SECONDS]
                                 [--by ...] [--total "Sales=units * price" ...] [--raw yes|no]      write a proposal in plan.json, in its part "live"
  live_data.py plan FOLDER                          check that part and show what it will do (changes nothing)
  live_data.py apply FOLDER                         upload the notebook, send the file of the example of what arrives, and catch up with it
  live_data.py send FOLDER --file PATH | --example  one more file arrives. It is uploaded, not loaded yet
  live_data.py run FOLDER [--full]                  catch up with what has arrived, and go off. --full makes silver and gold again
  live_data.py on FOLDER [--minutes N] [--idle N]   stay on: look for new files again and again. It goes off by itself
  live_data.py off FOLDER [--now]                   turn it off, and show the numbers. --now cancels it in Fabric, without numbers
  live_data.py status FOLDER                        whether it is on, and the numbers of the last time

It has its own tables, notebook and checkpoints: the load of always does not change, and neither does its report.
"""
import argparse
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
import incremental
import sources
import streams
from fabric import fab, run, show, stop
from sources import SourceError

EXAMPLES = {"es": "ventas_directo", "en": "live_sales"}
WAITING = ("NotStarted", "InProgress")
PLAN = {
    "en": {"title": "LIVE DATA: {project}", "head": "| Step | What it does | Name |", "raw": "Keeps each event as it came", "silver": "Each event once, by {key}, with its types", "gold": "Adds up {totals} in windows of {window} minutes of {time}, by {by}",
           "gold_all": "Adds up {totals} in windows of {window} minutes of {time}", "notebook": "The notebook that does it, with one checkpoint for each step", "arrives": "What arrives: files in Files/landing/live of {lakehouse}",
           "late": "An event is waited for {late} minutes. If its window is closed when it comes, it stays in silver and is not added up in gold.",
           "off": "It is off, and uses nothing, until you ask for it: run catches up and goes off; on stays on the minutes you say, looking every {every} seconds, and goes off by itself.",
           "clean": "What arrives is cleaned directly: the only copy as it came is the files themselves.", "first": "The file of the example of what arrives, {file}, enters as the first one: its events count as real ones.", "same": "The load of always, its tables and its report do not change."},
    "es": {"title": "DATOS EN DIRECTO: {project}", "head": "| Paso | Qué hace | Nombre |", "raw": "Guarda cada evento tal como llegó", "silver": "Cada evento una sola vez, por {key}, con sus tipos", "gold": "Suma {totals} en tramos de {window} minutos de {time}, por {by}",
           "gold_all": "Suma {totals} en tramos de {window} minutos de {time}", "notebook": "El cuaderno que lo hace, con un punto de control (checkpoint) para cada paso", "arrives": "Lo que llega: ficheros en Files/landing/live de {lakehouse}",
           "late": "A un evento se le espera {late} minutos. Si al llegar su tramo ya está cerrado, queda en silver y no se suma en gold.",
           "off": "Está apagado, y no gasta, hasta que lo pidas: run se pone al día y se apaga; on se queda encendido los minutos que digas, mira cada {every} segundos y se apaga solo.",
           "clean": "Lo que llega se limpia directamente: la única copia tal como llegó son los propios ficheros.", "first": "El fichero de muestra, {file}, entra como el primero que llega: sus eventos cuentan como reales.", "same": "La carga de siempre, sus tablas y su informe no cambian."},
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
    plan, found = project.plan, sources.look(origin_of(project, origin))
    print(f"Project {plan['project']}. Language: {plan['language']}")
    build.print_look(found)
    moments = times(found["columns"])
    print("\n1. When did each event happen? " + (f"Columns with a date and a time: {', '.join(moments)}" + (". ASK which one" if len(moments) > 1 else "") if moments else "STOP HERE: no column has a date with its time, and the windows need one"))
    print("2. Which column never repeats? " + (f"{' + '.join(found['key'])}: an event that arrives twice counts once" if found["key"] else "ASK: without a key, an event that arrives twice would count twice"))
    points = lookups(plan, found["columns"], found["key"])
    print("3. Tables of the project that can add their columns: " + (", ".join(f"{name}, by {column}: {', '.join(other for other in plan['tables'][name]['columns'] if other not in plan['tables'][name]['key'])}" for name, column in points.items()) or "none"))
    print("ASK: how often do they need to see the numbers? Every hour or every day: run, when it is time. Every few seconds, while they look at it: on")
    print("ASK: windows of how many minutes, and how late can an event arrive? Proposal: windows of 5 minutes, and 10 minutes late")
    print("ASK: keep what arrives as it came before cleaning it (recommended), or clean it directly?")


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
            "from": str(path.resolve()) + origin[len(str(path)):] if path.exists() else origin, "columns": columns, "key": found["key"], "time": next(iter(times(columns)), None), "window": 5, "late": 10, "every": 10, "raw": True,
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
    for field in ("key", "time", "window", "late", "every", "by"):
        if getattr(args, field) is not None:
            live[field] = getattr(args, field)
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
        fixed = lambda one: (one["table"], one["gold"], one["notebook"], one["raw"], {name: column["original"] for name, column in one["columns"].items()})
        need(fixed(before) == fixed(live), "The names of the live tables and of the notebook, the columns that arrive and live.raw cannot change once they are in Fabric. The rest can: the key, the time, the types, the windows, the totals.")
    return problems


def print_plan(plan, state=None, done=False):
    """The table of the plan, and what is wrong in it. done: it is already in Fabric, so there is nothing to approve."""
    problems = validate(plan, state)
    if "live" in plan and not any("valid name" in problem or "has to be a column" in problem for problem in problems):
        words, live, layers = PLAN.get(plan["language"], PLAN["en"]), plan["live"], plan["layers"]
        facts = {"key": " + ".join(live["key"]), "totals": ", ".join(measure["name"] for measure in live["measures"]), "by": ", ".join(live["by"]), "window": live["window"], "time": live["time"]}
        print(f"\n{words['title'].format(**plan)}\n\n{words['arrives'].format(**plan['names'])}\n\n{words['head']}\n|---|---|---|")
        lines = [*([("Bronze", words["raw"], f"{layers['bronze']}.{live['table']}")] if live["raw"] else []), ("Silver", words["silver"].format(**facts), f"{layers['silver']}.{live['table']}"),
                 ("Gold", words["gold" if live["by"] else "gold_all"].format(**facts), f"{layers['gold']}.{live['gold']}"), ("Spark", words["notebook"], live["notebook"])]
        for number, (step, what, name) in enumerate(lines, 1):
            print(f"| {number}. {step} | {what} | `{name}` |")
        print()
        for line in ("late", "off", *(() if live["raw"] else ("clean",)), *(() if done or (state or {}).get("live") else ("first",)), "same"):
            print(words[line].format(**live, file=re.split(r"[\\\\/]", live["from"])[-1]))
    if done:
        return True
    print("\n" + ("\n".join(f"FIX: {problem}" for problem in problems) or "The plan is ready. Nothing has been changed yet.\nNext: copy to the person the table and the lines above word for word, and ask if it is right."))
    return not problems


# ---------------------------------------------------------------- in Fabric

def project_of(folder):
    project = incremental.project_of(folder)
    if "live" not in project.state or "live_notebook" not in project.state["items"]:
        stop("this project has no live data yet. Run draft, and then apply.")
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
    again = "live" in state and "live_notebook" in state["items"]
    if again:
        free(project)
        if changed := incremental.by_hand(project, ["live_notebook"]):
            stop(f"the notebook was changed by hand, and this has to write it again: {', '.join(changed)}. Keep a copy of your changes somewhere else and delete that folder, or leave it as it is.")
    before = state.get("live")
    state["live"] = plan["live"]
    project.save()
    project.publish("live_notebook", lambda target: definitions.write(target / "notebook-content.py", streams.notebook(plan)))
    if not state.get("live_files") and not plan["live"]["from"].startswith("http"):
        upload(project, plan["live"]["from"])
    print("The live data is ready. It catches up now for the first time, and goes off.", flush=True)
    catch_up(project, full=again and before != plan["live"])
    show(open_it=project.link("live_notebook"))


def upload(project, file):
    """A file of events, as what sends them would write it: JSON, one event in each line, with its own name. Spark never reads again a name that it has seen."""
    plan, state, live = project.plan, project.state, project.state["live"]
    found = sources.read(file)
    expected = [column["original"] for column in live["columns"].values()]
    if missing := [name for name in expected if name not in found["header"]]:
        stop(f"{file} does not have the columns of what arrives. Missing: {', '.join(missing)}. It has: {', '.join(found['header'])}. Nothing was uploaded.")
    lines = [json.dumps({name: value for name, value in zip(found["header"], row) if name in expected and value.strip()}, ensure_ascii=False) for row in found["rows"]]
    content = ("\n".join(lines) + "\n").encode("utf-8")
    now = datetime.datetime.now(datetime.timezone.utc)
    name = f"{live['table']}__{now:%Y%m%dT%H%M%S%f}_{hashlib.sha256(content).hexdigest()[:8]}.json"
    landing = f"{project.path('lakehouse')}/Files/landing"
    for place in (landing, f"{landing}/live"):
        if not fab("exists", place).lower().startswith("true"):
            fab("mkdir", place)
    local = incremental.keep_copy(project, name, content)
    fab("cp", local, f"{landing}/live/{name}", "-f")
    state.setdefault("live_files", []).append({"file": name, "local": local, "from": str(file), "sent": now.isoformat()})
    project.save()
    show(uploaded=f"{name}, with {len(lines)} events, to Files/landing/live of {plan['names']['lakehouse']}")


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


def switch_on(folder, minutes, idle):
    project = project_of(folder)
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
    show(on=f"yes. It looks for new files every {project.state['live']['every']} seconds, and starts reading in about one minute",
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
    print(f"\nARRIVED, since the beginning: {arrived['events']} events in {arrived['files']} file(s)")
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
        print(f"  NOTE: the files sent from here have {outside['events']} different events, and silver has {silver['now']}: others arrived in another way, or some are waiting")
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
        command.add_argument("--from", dest="origin", required=True)
    for field in ("window", "late", "every"):
        command.add_argument(f"--{field}", type=int)
    command.add_argument("--key", nargs="+")
    command.add_argument("--time")
    command.add_argument("--by", nargs="*")
    command.add_argument("--total", nargs="+")
    command.add_argument("--raw", choices=["yes", "no"])
    for name in ("plan", "apply", "status"):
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
        if args.command == "status":
            return status(args.folder)
        project = project_of(args.folder)
        agreed(project)
        project.begin()
        free(project)
        catch_up(project, args.full)
    except SourceError as error:
        stop(str(error))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
