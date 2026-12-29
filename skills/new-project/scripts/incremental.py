"""Load only what is new: the second step of a project made with new-project.

  load.py look FOLDER            each table, and the three questions that decide how to write it (changes nothing)
  load.py draft FOLDER [--gold overwrite|merge] [--set "table.field=value" ...]
                                 write a proposal in plan.json, in its part "incremental" (local only)
  load.py plan FOLDER            check that part and show what each layer will do (changes nothing)
  load.py apply FOLDER           rewrite the notebooks (and the pipeline). It loads nothing
  load.py arrive FOLDER --table NAME --file PATH     a new file arrives: it is uploaded, not loaded yet
  load.py arrive FOLDER --example [3]                the second day of the example, or the third one
  load.py run FOLDER [--full]    load what is new, layer by layer, and show the numbers. The first one after apply is complete. --full loads everything again.
                                 If it ends before the load does, the same command again goes on waiting for it
  load.py status FOLDER          what each table does, and the files that arrived

The fields of a table: new (files, watermark or all), watermark (a column), deletes (none, full or flag), flag (a column),
bronze (append or overwrite) and silver (merge, append, overwrite or history). Gold is overwrite or merge.
history keeps every version of each row (SCD type 2): a change closes the version that was valid and opens a new one, with
_valid_from, _valid_to and _current. Gold joins each row of the main table with the version valid on its date.
For an API, since_in_address is the part of its address that asks only for what is new: "updated_since={since}", where {since}
is the last value of the watermark ({since_date}: only its date). The rows are filtered again after they arrive.
"""
import argparse
import contextlib
import csv
import datetime
import functools
import io
import hashlib
import json
import os
import pathlib
import re
import sys
import tempfile
import time
import uuid

import build
import changes
import definitions
import route
import sources
from fabric import alive, api, fab, goes_on, is_a_part, lasted, moment, run, several, show, speak, stop, time_left, together, wait_for
from sources import SourceError

FIELDS = {"new": ("files", "watermark", "all"), "deletes": ("none", "full", "flag"), "bronze": ("append", "overwrite"), "silver": ("merge", "append", "overwrite", "history")}
DAY_2 = {"es": "ventas_dia_2.csv", "en": "sales_day_2.csv"}
DAY_3 = {"es": "ventas_dia_3.csv", "en": "sales_day_3.csv"}
CHANGING = re.compile(r".*(modif|updat|chang|cambi|actualiz|last|ultim|version|stamp|edit).*")
PLAN = {
    "en": {"title": "LOADING ONLY WHAT IS NEW: {project}", "head": "| Table | What is new | Bronze | Silver | Rows deleted in the source |",
           "files": "each file that arrives", "watermark": "rows with {0} above the last one", "all": "everything, each time",
           "append": "append", "overwrite": "overwrite", "merge": "merge by {0}", "silver_append": "append", "history": "keep the history by {0} (SCD type 2)",
           "none": "not seen", "full": "deleted too: each batch is the whole source", "flag": "deleted when {0} says so",
           "gold": "Gold, {0}: {1}", "gold_overwrite": "overwrite, only when silver changed", "gold_merge": "merge: only the days that changed are added up again, by {0}",
           "first": "The first load is complete. From then on, each load brings only what is new.", "address": "{0}: the address asks the source only for what is new: {1}",
           "kept": "{0} keeps the history: a change closes the version that was valid and opens a new one. Nothing is deleted.", "kept_gone": "A row deleted in the source closes its last version.",
           "kept_utc": "_valid_from and _valid_to, the dates of each version, are in UTC and not in the local time: around midnight, a change can count for the day before or after.",
           "kept_mark": "_valid_from and _valid_to, the dates of each version, are the ones of {0}, as the source writes them.",
           "only_new": "WARNING: {1} only grows with new rows. If a row that is already here changes, that change will not be seen, and no load will give an error. A column with the date of the last change is better, if {0} has one.",
           "if_new": "WARNING: if {1} stays the same when a row of {0} is corrected, that change will not be seen, and no load will give an error. A column with the date of the last change is better, if there is one.",
           "one_day": "WARNING: {1} is a date without time. Rows of {0} that arrive later on the same day as the last load will not be seen. A date with time is better, if there is one.",
           "kept_gold": "Gold joins each row of {1} with the version of {0} that was valid on its {2}: what changes today does not change the days before. The first version of each row counts since always.",
           "kept_now": "Gold uses the versions of {0} that are valid now: gold is not seen by a date of {1}.", "kept_full": "they close their version: each batch is the whole source", "kept_flag": "they close their version when {0} says so"},
    "es": {"title": "CARGAR SOLO LO NUEVO: {project}", "head": "| Tabla | Qué es nuevo | Bronze | Silver | Filas borradas en el origen |",
           "files": "cada fichero que llega", "watermark": "las filas con {0} por encima de la última", "all": "todo, cada vez",
           "append": "añadir (append)", "overwrite": "reescribir (overwrite)", "merge": "actualizar por {0} (merge)", "silver_append": "añadir (append)", "history": "guardar el historial por {0} (SCD tipo 2)",
           "none": "no se ven", "full": "también se borran: cada lote es el origen entero", "flag": "se borran cuando lo dice {0}",
           "gold": "Gold, {0}: {1}", "gold_overwrite": "reescribir (overwrite), solo cuando silver cambió", "gold_merge": "actualizar (merge): solo se vuelven a sumar los días que cambiaron, por {0}",
           "first": "La primera carga es completa. Desde entonces, cada carga trae solo lo nuevo.", "address": "{0}: la dirección pide al origen solo lo nuevo: {1}",
           "kept": "{0} guarda el historial: un cambio cierra la versión que valía y abre otra nueva. No se borra nada.", "kept_gone": "Una fila borrada en el origen cierra su última versión.",
           "kept_utc": "_valid_from y _valid_to, las fechas de cada versión, van en hora UTC y no en la hora local: cerca de la medianoche, un cambio puede contar para el día anterior o para el siguiente.",
           "kept_mark": "_valid_from y _valid_to, las fechas de cada versión, son las de {0}, tal como las escribe el origen.",
           "only_new": "AVISO: {1} solo crece con filas nuevas. Si cambia una fila que ya está aquí, ese cambio no se verá, y ninguna carga dará error. Es mejor una columna con la fecha del último cambio, si {0} la tiene.",
           "if_new": "AVISO: si {1} no cambia cuando se corrige una fila de {0}, esa corrección no se verá, y ninguna carga dará error. Es mejor una columna con la fecha del último cambio, si la hay.",
           "one_day": "AVISO: {1} es una fecha sin hora. Las filas de {0} que lleguen más tarde el mismo día de la última carga no se verán. Es mejor una fecha con hora, si la hay.",
           "kept_gold": "Gold une cada fila de {1} con la versión de {0} que valía en su {2}: lo que cambia hoy no cambia los días de antes. La primera versión de cada fila vale desde siempre.",
           "kept_now": "Gold usa las versiones de {0} que valen ahora: gold no se ve por una fecha de {1}.", "kept_full": "cierran su versión: cada lote es el origen entero", "kept_flag": "cierran su versión cuando lo dice {0}"},
}


# ---------------------------------------------------------------- the plan

def date_column(plan):
    """The column of dates that gold is grouped by, if it is in the main table: the one that says which days changed."""
    columns, main = sources.all_columns(plan), plan["tables"][plan["gold"]["main"]]["columns"]
    return next((name for name in plan["gold"]["by"] if name in main and columns[name]["type"] in ("date", "datetime")), None)


def candidates(spec):
    """Columns that could be a watermark: numbers and dates. The ones whose name speaks of changes, first."""
    found = [name for name, column in spec["columns"].items() if column["type"] in ("integer", "date", "datetime")]
    return sorted(found, key=lambda name: (not CHANGING.fullmatch(name), spec["columns"][name]["type"] == "integer"))


def propose(plan):
    """A choice for every table, so that the person corrects instead of starting from nothing. It starts from what they said about their data, if they were asked."""
    tables, change = {}, build.needs_in(plan)["change"]
    for name, spec in plan["tables"].items():
        main = name == plan["gold"]["main"]
        if plan["source"] in ("file", "web"):
            new, mark = "files", None
        else:
            changing = [column for column in candidates(spec) if CHANGING.fullmatch(column)]
            new, mark = ("watermark", changing[0]) if changing and plan["load"] == "notebook" else ("all", None)
        bronze = "overwrite" if new == "all" or (not main and not (plan["load"] == "copy" and plan["source"] == "file")) else "append"
        tables[name] = {"new": new, "watermark": mark, "deletes": "none", "flag": None, "bronze": bronze, "silver": "merge" if spec["key"] else "overwrite"}
        if change == "new" and main and bronze == "append":
            tables[name]["silver"] = "append"
        if change == "hist" and not main and spec["key"]:  # what changes and has to be remembered is what the main table points to: a product, a customer
            tables[name] |= {"silver": "history", "bronze": bronze if new == "all" else "append"}  # with every batch in bronze, the history can be made again
    return {"tables": tables, "gold": "overwrite"}


def validate(plan):
    """Everything that can be wrong in the part incremental of a plan, said before anything is changed."""
    inc, problems = plan.get("incremental"), []

    def need(condition, problem):
        if not condition:
            problems.append(problem)
        return condition

    if not need(isinstance(inc, dict) and isinstance(inc.get("tables"), dict), "plan.json has no part incremental. Run draft first."):
        return problems
    need(plan["load"] != "copyjob", "This project brings its data with a Copy job, and this guide only loads what is new with a notebook, or with a copy in the pipeline that brings everything each time. "
         "The Copy job itself can bring only what is new: it is set in Fabric, in its page, with 'Incremental copy'. To do it with this guide, make the project again with load = notebook.")
    need(set(inc["tables"]) == set(plan["tables"]), f"incremental.tables has to have exactly: {', '.join(plan['tables'])}.")
    for name in [name for name in inc["tables"] if name in plan["tables"]]:
        spec, choice = plan["tables"][name], inc["tables"][name]
        for field, allowed in FIELDS.items():
            need(choice.get(field) in allowed, f"{name}.{field} has to be one of: {', '.join(allowed)}.")
        new, bronze, silver, deletes = (choice.get(field) for field in ("new", "bronze", "silver", "deletes"))
        if new == "files":
            need(plan["source"] in ("file", "web"), f"{name}: new can be files only when the data comes from files or a web address.")
        if new == "watermark":
            need(plan["source"] in ("fabric", "connection"), f"{name}: a watermark is for tables in Fabric and connections. Files come as batches: new = files.")
            need(plan["load"] == "notebook", f"{name}: a copy in a pipeline does not keep a watermark. With a copy, new = all, or bring the data with a notebook.")
            need(bronze == "append", f"{name}: with a watermark, bronze keeps what arrived and reads its last value from there: bronze = append.")
            mark = choice.get("watermark")
            if need(mark in spec["columns"], f"{name}.watermark has to be one of its columns: {', '.join(candidates(spec)) or 'it has no column of numbers or dates'}."):
                column = spec["columns"][mark]
                if need(column["type"] in ("integer", "date", "datetime"), f"{name}.watermark has to be a column of numbers or dates, one that only grows."):
                    need(column.get("format", "yyyy").startswith("yyyy"), f"{name}: {mark} comes written as {column.get('format')}, and in that order a text does not go from the oldest to the newest. Choose another column.")
        if address := choice.get("since_in_address"):
            web = spec.get("web")
            if need(plan["source"] == "connection" and web, f"{name}: since_in_address is for the address of an API, in a web connection, that answers with JSON."
                    + (" This table was looked at before the guide kept the parts of its address: look at it again in a new project." if plan["source"] == "connection" else "")):
                part, equal, value = address.partition("=")
                need(equal and part.strip() and ("{since}" in value or "{since_date}" in value), f'{name}.since_in_address is a part of the address with {{since}} where the last value goes, like "updated_since={{since}}".')
                need(part.strip() not in web["asked"] and part.strip() != (web.get("pages") or {}).get("name"), f"{name}: the address already has {part.strip()}.")
                need(new == "watermark", f"{name}: since_in_address needs a watermark: the address asks for what is above its last value.")
        if new == "all":
            need(bronze == "overwrite", f"{name}: if everything comes each time, bronze rewrites it. Adding it would keep a whole copy each time.")
        if plan["load"] == "copy" and plan["source"] == "file":
            need(bronze == "append", f"{name}: with a copy in the pipeline, the files that arrive are added: bronze = append.")
        if plan["load"] in ("copy", "dataflow") and plan["source"] in ("fabric", "connection"):
            need(new == "all", f"{name}: here a {plan['load']} reads the whole table: new = all. To bring only what is new, load = notebook.")
        if silver in ("merge", "history"):
            need(spec["key"], f"{name}: {silver} needs a key, the column that does not repeat. Without one, silver = overwrite, or append if its rows never change.")
        if deletes != "none":
            need(silver in ("merge", "history"), f"{name}: to delete rows, silver has to be merge, or history.")
        if deletes == "full":
            need(new in ("files", "all"), f"{name}: deletes = full means that each batch is the whole source. With a watermark only the new rows come: use flag. Or load everything again now and then with --full, if the source still has its old rows. In a table that keeps its history, that does not find the deleted ones.")
        if deletes == "flag":
            need(choice.get("flag") in spec["columns"], f"{name}.flag has to be the column that marks the deleted rows: one of {', '.join(spec['columns'])}.")
        if silver == "overwrite" and bronze == "overwrite" and new == "files" and deletes == "none":
            problems.append(f"{name}: with bronze and silver rewritten, silver would keep only the last file. Use silver = merge, or bronze = append.")
    if need(inc.get("gold") in ("overwrite", "merge"), "incremental.gold has to be overwrite or merge."):
        if inc["gold"] == "merge":
            need(date_column(plan), f"gold = merge recalculates the days that changed: gold has to be seen by a date of {plan['gold']['main']}. If not, gold = overwrite.")
            main = inc["tables"].get(plan["gold"]["main"], {})
            need(main.get("silver") != "overwrite", f"gold = merge needs to know what changed in {plan['gold']['main']}: its silver cannot be overwrite.")
    return problems


def print_plan(plan, done=False):
    """What each layer will do, in the language of the project, with every name. done: the project already works like this."""
    words, inc = PLAN.get(plan["language"], PLAN["en"]), plan["incremental"]
    print(f"\n{words['title'].format(**plan)}\n\n{words['head']}\n|---|---|---|---|---|")
    tables = {name: choice for name, choice in inc["tables"].items() if name in plan["tables"]}  # validate says which ones are not there any more
    for name, choice in tables.items():
        spec = plan["tables"][name]
        new = words[choice["new"]].format(choice.get("watermark"))
        silver = (words[choice["silver"]].format(" + ".join(spec["key"])) if choice["silver"] in ("merge", "history")
                  else words["silver_append" if choice["silver"] == "append" else "overwrite"])
        deletes = words[f"kept_{choice['deletes']}" if choice["silver"] == "history" and choice["deletes"] != "none" else choice["deletes"]].format(choice.get("flag"))
        print(f"| {name} | {new} | {words[choice['bronze']]} | {silver} | {deletes} |")
    for name, choice in tables.items():
        spec, mark = plan["tables"][name], choice.get("watermark") if choice["new"] == "watermark" else None
        kind = spec["columns"].get(mark, {}).get("type")
        if choice["silver"] == "history":
            print(words["kept"].format(name) + (" " + words["kept_gone"] if choice["deletes"] != "none" else ""))
            print(words["kept_mark"].format(mark) if kind in ("date", "datetime") else words["kept_utc"])
            if name != plan["gold"]["main"]:
                print(words["kept_gold"].format(name, plan["gold"]["main"], date_column(plan)) if date_column(plan) else words["kept_now"].format(name, plan["gold"]["main"]))
        if choice.get("since_in_address"):
            print(words["address"].format(name, choice["since_in_address"]))
        if kind == "date":
            print(words["one_day"].format(name, mark))
        if kind and (build.needs_in(plan)["change"] in ("fix", "hist") or choice["silver"] == "history"):  # what changes has to be above the watermark, or it never arrives
            if mark in spec["key"] or kind == "integer" and build.CODES.fullmatch(mark):
                print(words["only_new"].format(name, mark))
            elif not CHANGING.fullmatch(mark):
                print(words["if_new"].format(name, mark))
    gold = words["gold_merge"].format(date_column(plan)) if inc["gold"] == "merge" else words["gold_overwrite"]
    print(f"\n{words['gold'].format(plan['layers']['gold'] + '.' + plan['gold']['table'], gold)}\n{words['first']}")
    problems = validate(plan)
    print("\n" + ("\n".join(f"FIX: {problem}" for problem in problems) or ("This is how the project loads now." if done else "The plan is ready. Nothing has been changed yet.\nNext: copy to the person the table and the lines above word for word, and ask if it is right.")))
    return not problems


# ---------------------------------------------------------------- the commands

def project_of(folder, applied=False):
    project = build.Project(folder)
    if missing := [step for step in ("bronze", "silver", "gold") if step not in project.state.get("done", [])]:
        stop(f"this project does not have its {missing[0]} in Fabric: it was not built yet, or it was deleted. Build it with the new-project guide, at least until gold.")
    gold = project.plan["gold"]
    if gone := next((name for name in (gold["main"], *(join["table"] for join in gold["joins"])) if name not in project.plan["tables"]), None):
        stop(f"in plan.json, gold uses {gone}, which is not in tables any more. Nothing was changed. If it has another name now, write it in gold too. If they do not want it, take out of gold its join and its columns.")
    if applied and project.state.get("applying"):
        stop("the last apply was cut before it ended: some pieces are written and others are not. Run apply again: it goes on with the ones that are missing.")
    if applied and "incremental" not in project.state:
        stop("the notebooks still rewrite everything. Run apply first, and then run.")
    return project


def changed_since_apply(project):
    """If the notebooks do not do what plan.json says now: other choices, or a table that came, went or has another name."""
    applied = project.state["incremental"]
    return project.plan.get("incremental") != applied or set(project.plan["tables"]) != set(applied["tables"])


def look(folder):
    """The facts that answer the three questions, table by table, and what the proposal would be."""
    project = project_of(folder)
    plan, proposal = project.plan, propose(project.plan)
    print(f"Project {plan['project']}: the data comes from {plan['source']} with a {plan['load']}, gold goes to the {plan['destination']['type']}. Language: {plan['language']}")
    change = build.needs_in(plan)["change"]
    if "needs" in plan and change == "all":
        print("At the beginning they said that everything is loaded each time, and now they want more. ASK what happens to their data: only new rows, rows that change, or rows that change and whose old values they want to keep")
    elif "needs" in plan:
        print(f"At the beginning they said about their data: \"{route.said(plan['needs'], 'change', plan['language'])}\". Do not ask it again: the proposals below follow it. " + {
            "new": "The rows of the main table are only added. If the same row can come twice, silver = merge is safer: say it.",
            "fix": "A row that changes keeps its latest version.",
            "hist": "The joined tables with a key keep every version. ASK only which ones matter, if there are several" + ("" if any(name != plan["gold"]["main"] and spec["key"] for name, spec in plan["tables"].items()) else ". Here no table is joined with a key: ASK if they want the history of the main table, silver = history"),
        }[change])
        route.print_piece(build.needs_in(plan), "new-data", plan["language"])
    for name, spec in plan["tables"].items():
        via = {join["table"]: join.get("from", plan["gold"]["main"]) for join in plan["gold"]["joins"]}
        role = "the main table, the one that gold adds up" if name == plan["gold"]["main"] else f"joined to {via[name]}" if name in via else "not joined to anything yet"
        print(f"\n{name} ({role}), from {spec['from']}")
        print(f"  1. Key: {' + '.join(spec['key'])}. Merge is possible" if spec["key"] else "  1. Key: none. Without a key there is no merge: overwrite, or append if its rows never change")
        if plan["source"] in ("file", "web"):
            print("  2. What is new: from files, each file that arrives is a batch. ASK: does each file bring only what is new or changed, or everything again?")
        else:
            found = ", ".join(f"{column} ({spec['columns'][column]['type']})" for column in candidates(spec))
            print("  2. What is new: " + (f"ASK: which column grows each time a row is added or changed? Candidates: {found}. An id only grows with new rows, not with changes"
                                          if found else "no column of numbers or dates: everything is read each time") + (". With a copy in the pipeline, everything is read each time" if plan["load"] == "copy" else ""))
        print("  3. ASK: can rows be deleted in the source? If yes: does each batch bring everything (then deletes = full), or does a column mark them (deletes = flag)?")
        if spec["key"]:
            print("  If a row can change, ASK: keep the version it had before? Then silver = history (SCD type 2): silver keeps every version with its dates"
                  + (f", and gold puts each row of {plan['gold']['main']} with the version valid on its date. Useful when the old rows must keep what they had then, like the category of a product" if name != plan["gold"]["main"] else ""))
        if spec.get("web"):
            print("  The address of an API can ask only for what is new, if it has a part for that, like updated_since=... ASK: does it have one? Then since_in_address, with {since} where the last value goes")
        choice = proposal["tables"][name]
        print(f"  Proposal: bronze {choice['bronze']}, silver {choice['silver']}" + (f", watermark {choice['watermark']}" if choice["watermark"] else ""))
    date = date_column(plan)
    print(f"\nGold {plan['layers']['gold']}.{plan['gold']['table']}: proposal overwrite, only when silver changed: it is small."
          + (f" Merge is possible: it adds up again only the days of {date} that changed. ASK: overwrite or merge?" if date else " Merge is not possible: gold is not seen by a date of the main table."))
    if is_example(plan):
        print(f"The example has a second day: arrive --example uploads {DAY_2[plan['language']]}, with new sales and one sale corrected.")


def draft(folder, gold, settings):
    project = project_of(folder)
    project.stop_if_production()
    plan = project.plan
    inc = propose(plan)
    inc["gold"] = gold or inc["gold"]
    for setting in settings:
        target, _, value = setting.partition("=")
        table, _, field = target.rpartition(".")
        if table not in inc["tables"] or field not in ("new", "watermark", "deletes", "flag", "bronze", "silver", "since_in_address") or not _:
            stop(f'write each setting as "table.field=value", with one of the tables ({", ".join(inc["tables"])}) and one of the fields: new, watermark, deletes, flag, bronze, silver, since_in_address.')
        inc["tables"][table][field] = value.strip() or None
        if field == "watermark" and value.strip():
            inc["tables"][table] |= {"new": "watermark", "bronze": "append"}
        if field == "flag" and value.strip():
            inc["tables"][table]["deletes"] = "flag"
    plan["incremental"] = inc
    definitions.write(project.folder / "plan.json", plan)
    show(plan_written_in=project.folder / "plan.json")
    print_plan(plan)


mark = build.mark


def by_hand(project, kinds, seen=None):
    """The pieces that the person changed by hand: rewriting them would lose those changes. seen: how they are in Fabric, if look_at has already asked.
    In the copy in Production there are none: it stops if somebody changed one there, or deploy writes over it, if they said yes."""
    found, seen = [], seen or project.seen
    if project.plan.get("copy_of"):
        project.ask_first({kind: seen[kind] for kind in kinds if kind in seen})
        return found
    for kind in kinds:
        project.changed_in_fabric(kind, *([seen[kind][0]] if kind in seen else []))
        if project.touched(kind):
            found.append(str(project.folder / "fabric" / f"{project.name(kind)}.{project.type(kind)}"))
    return found


def writers(project, pipeline=False):
    """What each piece has to say, in their order: the pipeline goes the last one, because it needs the ids of the notebooks. pipeline: also if there is none yet."""
    plan, state = project.plan, project.state
    found = {"bronze_notebook": lambda target: definitions.write(target / "notebook-content.py", changes.bronze_notebook(plan, state.get("sources", {})))} if plan["load"] == "notebook" else {}
    found["silver_notebook"] = lambda target: definitions.write(target / "notebook-content.py", changes.silver_notebook(plan))
    found["gold_notebook"] = lambda target: definitions.write(target / "notebook-content.py", changes.gold_notebook(plan, state["destination"]))
    if pipeline or "pipeline" in state["done"]:
        found["pipeline"] = lambda target: definitions.write(target / "pipeline-content.json", changes.pipeline(plan, state, True))
    return found


def register_stage(project):
    """A warehouse or a database that is not of the project gets one more table of ours, for a moment: it is written down first."""
    plan, state = project.plan, project.state
    if plan["incremental"]["gold"] == "merge" and plan["destination"]["existing"] and state["destination"]["type"] != "Lakehouse":
        passage = changes.stage(plan)
        if passage not in state.setdefault("tables", []):  # written down before it exists, so that remove.py deletes it
            if build.is_there(project, passage)[0]:
                stop(f"{plan['destination']['existing']} already has a table called {passage}, and this project did not create it. Nothing was changed. Choose another name for gold.table in plan.json.")
            state["tables"].append(passage)
    project.save()


def publish(project, pieces, seen=None, where=None):
    """Write and upload the notebooks, and the pipeline if there is one. Nothing runs yet. seen and where: what apply has already asked.
    It returns how many pieces it wrote: the ones that are as they have to be are not written again."""
    project.state["destination"] = where or build.place(project)
    register_stage(project)
    written = project.publish_all(pieces, seen)
    project.state.setdefault("made", {}).update({step: build.made_of(project.plan, step) for step in ("silver", "gold")})
    return written


def waiting_folder(project):
    """The folder of the lakehouse where the new files arrive."""
    folder = f"{project.path('lakehouse')}/Files/landing/new"
    if not fab("exists", folder).lower().startswith("true"):
        fab("mkdir", folder)
    return folder


def first_batches(project):
    """The files that bronze has now: the first batch of each table, for the checks made here."""
    batches = project.state.setdefault("batches", {})
    for name, spec in project.plan["tables"].items():
        if name not in batches and sources.exists(spec["from"]):
            content = sources.read(spec["from"])["content"]
            batches[name] = [{"file": f"{name}.csv", "sha": hashlib.sha256(content).hexdigest()[:12], "local": keep_copy(project, f"{name}.csv", content), "loaded": True}]


def new_tables(plan, known):
    """The tables that came to the plan after the step bronze, which wrote down where each one comes from (known): it is found out here, before anything is changed. A connection needs nothing."""
    found = {}
    for name, spec in plan["tables"].items():
        if name in known or plan["source"] == "connection":
            continue
        found[name] = build.read_there(spec)[0] if plan["source"] == "fabric" else sources.read(spec["from"])
        if plan["source"] != "fabric" and (said := sources.left_out(found[name])):
            print(said)
        if plan["source"] != "fabric" and found[name]["header"] != (names := [column.get("original", "?") for column in spec["columns"].values()]):
            stop(f"{spec['from']} does not have the columns that plan.json says for {name}. It has: {', '.join(found[name]['header'])}. The plan says: {', '.join(names)}. Nothing was changed. "
                 f"Write in tables.{name}.columns the ones of the file, in their order, each one with its name there as original. Then do apply again.")
    return found


def print_left_behind(project):
    """A table with another name in the plan is a new one, and only its first file comes with it. If its other files do not arrive again, the totals go down, and everything seems right."""
    tables, batches = project.plan["tables"], project.state.get("batches", {})
    for old, name in [(old, name) for old in batches if old not in tables for name in tables if name in batches and batches[name][0]["sha"] == batches[old][0]["sha"]]:
        if missing := [batch["local"] for batch in batches[old] if batch["sha"] not in {one["sha"] for one in batches[name]}]:
            print(f"NOTE: {name} begins with the same file as {old}, which is not in plan.json any more. If it is the same table with another name, {several(len(missing), 'more file')} of it {'is' if len(missing) == 1 else 'are'} missing. "
                  f"Before run, do arrive with {'it' if len(missing) == 1 else 'each one, in this order'}, for {name}: {', '.join(missing)}")


def apply(folder):
    """Write the notebooks and the pipeline. It loads nothing: the first load is of run, and so neither of them passes the ten minutes that a command has."""
    project = project_of(folder)
    project.stop_if_production()
    plan, state = project.plan, project.state
    with one_at_a_time(project, "apply"):
        if problems := validate(plan) + build.validate(plan):
            stop("the plan is not ready.\n" + "\n".join(f"FIX: {problem}" for problem in problems))
        if plan["load"] != "notebook" and "pipeline" not in state["done"]:
            stop("with a copy or a dataflow, the new data goes to bronze in the pipeline, and this project has no pipeline yet. Build it first with the new-project guide: the step pipeline.")
        came = new_tables(plan, state.setdefault("sources", {}))
        pieces = writers(project)
        kinds = list(pieces)
        project.begin()
        print(f"Looking at the {len(kinds)} pieces that are in Fabric now, to not lose any change made there. It takes about one minute...", flush=True)
        seen, running, where, landing = together(lambda: project.look_at(kinds), lambda: busy(project), lambda: build.place(project, create=False),
                                                 lambda: waiting_folder(project) if plan["source"] in ("file", "web") else None)
        if running:
            stop(f"{project.name(running)} is running now in Fabric, and its notebooks cannot change in the middle of a load. Nothing was changed. Wait for it to end, some minutes, and apply again. It is here: {project.link(running)}")
        if changed := by_hand(project, kinds, seen):
            stop("these pieces were changed by hand, and loading only what is new has to write them again: " + ", ".join(changed)
                 + ". Keep a copy of your changes somewhere else and delete that folder, or leave the project as it is.")
        for name, found in came.items():
            state["sources"][name] = found if plan["source"] == "fabric" else {"file": f"{name}.csv", "delimiter": found["delimiter"], "encoding": found["encoding"]}
            if plan["source"] == "file":  # its first file waits there, as any other that arrives
                state.setdefault("batches", {})[name] = [arrival(project, name, plan["tables"][name]["from"], found["content"])]
        while half := halfway(project):  # also the one of an apply, or of an arrive, that was cut
            print(f"Uploading {pathlib.Path(half['from']).name}. The next load takes it...", flush=True)
            put_whole(project, half, landing)
        if plan["source"] == "file":
            first_batches(project)
        # everything again if something was loaded with the notebooks that apply wrote before: with other choices, those rows are not the ones that these would leave
        before = state.get("first_load")
        everything = "incremental" in state and (not before or before["full"] or before["started"])
        pending = "incremental" not in state or before or state.get("applying")
        state["applying"] = True  # with some pieces written and others not, nothing can be loaded
        project.save()
        print(f"Writing the {len(kinds)} pieces. It takes between one and two minutes...", flush=True)
        new = publish(project, pieces, seen, where) or pending
        state["incremental"] = plan["incremental"]
        if new:
            state["first_load"] = {"full": bool(everything), "started": False}
            state.pop("loading", None)  # the previous load, if its numbers were not seen, is not the one of these notebooks
        state.pop("applying", None)
        project.save()
    if not new:
        print("\nThe notebooks were already like this. Nothing was changed, and nothing has to be loaded again.")
        return show(open_it=project.link("silver_notebook"), next_step="run, when something new arrives. To load everything again: run --full")
    print("\nThe notebooks now load only what is new. Nothing has been loaded with them yet.")
    if "star_model" in state["items"]:
        import star
        if waiting := star.another_history(project):
            print(f"NOTE: {waiting} After the load: apply again, of the better-model guide (/fabric-starter:better-model). Until then, the pipeline stops there, at the end, with everything else loaded")
    show(open_it=project.link("silver_notebook"), next_step="run. " + ("It loads everything again, because the notebooks have changed" if everything else "It makes the first load, which is complete: it is the starting point") + ". It takes between three and five minutes")
    print_left_behind(project)


def keep_copy(project, name, content):
    """A copy of each file on this computer, in the project folder: the checks work out the totals from them."""
    target = project.folder / "batches" / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    return str(target.resolve())


def arrival(project, table, file, content):
    """What state.json says of a file of a table before it goes to the lakehouse. Its name there says when it came, which is the order in which the files are loaded."""
    sha = hashlib.sha256(content).hexdigest()[:12]
    name = f"{table}__{datetime.datetime.now(datetime.timezone.utc):%Y%m%dT%H%M%S}_{sha}.csv"
    return {"file": name, "sha": sha, "local": keep_copy(project, name, content), "from": file, "loaded": False, "left": True}  # until it is whole there


def put_whole(project, record, place):
    """Put a file in a folder of the lakehouse that a load can be reading at this moment, whole or not at all. fab makes the file empty and then fills it, and
    Spark never looks again at a name that it has seen, also if it was empty. So it goes up with a name that nobody looks at, and then it gets its own, which
    only changes its name. record: what state.json says of the file. If this is cut in the middle, the next time goes on from there."""
    old, there = record.get("hidden"), lambda: fab("exists", f"{place}/{record['file']}").lower().startswith("true")
    if old:
        run("rm", f"{place}/{old}", "-f")  # first of all: a fab that goes on without its command cannot give it its name after this
    if not old or not there():
        record["hidden"] = f"_{uuid.uuid4().hex[:8]}_{record['file']}"
        project.save()
        fab("cp", record["local"], f"{place}/{record['hidden']}", "-f")
        code, text = run("mv", f"{place}/{record['hidden']}", f"{place}/{record['file']}", "-f")
        if code and not there():
            stop(f"{record['file']} is in Fabric, and it could not get its name there, so nothing reads it yet. Do this again: it finishes it.\n{text[-600:]}")
    record.pop("hidden", None)
    record.pop("left", None)
    record["arrived"] = time.time()
    project.save()


def halfway(project):
    """The file that an earlier arrive did not put there whole, because it was cut."""
    return next((batch for batches in project.state.get("batches", {}).values() for batch in batches if batch.get("left")), None)


def is_example(plan):
    """If the project is the one of the example, also when another version of the guide made it."""
    return plan["source"] == "file" and all(build.example_file(spec["from"], spec["columns"], plan["language"]) for spec in plan["tables"].values())


def arrive(folder, table, file, example):
    """A new file of a table: it is uploaded, and the next load takes it. example: the one of the second day of the example, or 3, the one of the third."""
    project = project_of(folder, applied=True)
    plan = project.plan
    if plan["source"] != "file":
        stop("only files arrive. With a web address, a table in Fabric or a connection, run reads the source itself: just run it.")
    if example:
        if not is_example(plan):
            stop("this project is not the example. Say which file arrives, and for which table: --table and --file.")
        table, file = plan["gold"]["main"], str(build.EXAMPLE / plan["language"] / (DAY_3 if example == 3 else DAY_2)[plan["language"]])
    if table not in plan["tables"] or not file:
        stop(f"say the table, one of: {', '.join(plan['tables'])}, and the file that arrives.")
    if table not in project.state["sources"]:
        stop(f"{table} is new in plan.json, and the notebooks do not know it yet. Nothing was uploaded. Run plan, and then apply, which uploads its first file.")
    found = sources.read(file)
    spec = plan["tables"][table]
    expected = [column.get("original", name) for name, column in spec["columns"].items()]  # by the names in the file: the plan can give them others
    if found["header"] != expected:
        def plain(name):
            return " ".join(name.split()).lower()
        where = {plain(name): number for number, name in enumerate(found["header"])}
        if len(where) == len(found["header"]) and sorted(where) == sorted(plain(name) for name in expected):  # the same columns in another order: put as the first file had them
            order = [where[plain(name)] for name in expected]
            found = {**found, "header": expected, "rows": [[row[number] if number < len(row) else "" for number in order] for row in found["rows"]]}
        else:
            missing = [name for name in expected if plain(name) not in where]
            extra = [name for name in found["header"] if plain(name) not in {plain(other) for other in expected}]
            stop(f"{file} does not have the columns of {table}." + (f" Missing: {', '.join(missing)}." if missing else "") + (f" Not in {table}: {', '.join(extra)}." if extra else "")
                 + f" {table} has: {', '.join(expected)}. Nothing was uploaded.")
    out = io.StringIO()  # with the delimiter that bronze reads, whatever the one of this file
    csv.writer(out, delimiter=project.state["sources"][table]["delimiter"], lineterminator="\n").writerows([found["header"], *found["rows"]])
    content = out.getvalue().encode("utf-8")
    with one_at_a_time(project, "arrive"):
        batches, sha, half = project.state.setdefault("batches", {}).setdefault(table, []), hashlib.sha256(content).hexdigest()[:12], halfway(project)
        again, older = bool(half) and half in batches and half["sha"] == sha, []  # the same command, after it was cut
        if half:
            print(f"The last time, {half['from']} was not uploaded whole. This finishes it{'' if again else f', and then uploads {file}'}.", flush=True)
            put_whole(project, half, waiting_folder(project))
        if not again:
            if batches and batches[-1]["sha"] == sha:
                return print(f"{file} is the same as the last file of {table}, {batches[-1]['file']}. It was not uploaded again: there is nothing new.")
            older, place = [batch["file"] for batch in batches if batch["sha"] == sha], waiting_folder(project)
            batches.append(arrival(project, table, str(pathlib.Path(file).resolve()), content))
            put_whole(project, batches[-1], place)
    show(uploaded=f"{batches[-1]['file']}, with {several(len(found['rows']), 'row')}, to Files/landing/new of {project.state['names']['lakehouse']}", next_step="nothing is loaded yet: run")
    if said := sources.left_out(found):
        print(said)
    if older:  # right if the source sent the same again; if not, its rows put back what newer files changed
        print(f"NOTE: it is the same as {older[-1]}, which arrived before newer files. Its rows will replace what they changed. ASK if that is right before run.")


# ---------------------------------------------------------------- a load and its numbers

def read_checks(project, layers):
    with tempfile.TemporaryDirectory() as temporary:
        def read(layer):
            code, _ = run("cp", f"{project.path('lakehouse')}/Files/checks/{layer}.json", temporary, "-f")
            return json.loads(pathlib.Path(temporary, f"{layer}.json").read_text(encoding="utf-8")) if not code else None
        return dict(zip(layers, together(*[functools.partial(read, layer) for layer in layers])))


def totals_now(project):
    """The totals of the gold table, as its last run left them: a schedule can have loaded after the last time that this computer looked, and the model is compared with them."""
    if found := read_checks(project, ["gold"])["gold"]:
        columns = {measure["name"]: definitions.measure_column(project.plan, measure) for measure in project.plan["gold"]["measures"]}
        project.state["totals"] = project.state.get("totals", {}) | {name: found["totals_in_gold"][column] for name, column in columns.items() if column in found["totals_in_gold"]}


def busy(project):
    """The piece of the load that is running now in Fabric: a load that was cut here goes on there, and a schedule starts its own."""
    kinds = [kind for kind in ("pipeline", "bronze_notebook", "silver_notebook", "gold_notebook") if kind in project.state["items"]]
    project.before = dict(zip(kinds, together(*[functools.partial(project.runs_there, kind) for kind in kinds])))
    return next((kind for kind, found in project.before.items() if any(one["status"] in build.WAITING for one in found[:5])), None)


TAKEN = {}  # the locks of this command, with what was cut before it, and the project that has it: a step of build.py can end with a load
WITHOUT_NUMBERS = ("apply", "arrive", "report", "send", "on", "pause", "resume", "schedule", "unschedule", "remove", "save", "back", "upload")
LOOKING = "Looking at what is running in Fabric now. It takes less than half a minute, and longer if Fabric is busy..."


@contextlib.contextmanager
def one_at_a_time(project, what):
    """One command of a project at a time, if it writes in state.json: two loads at once would read the numbers of each other, and apply changes the notebooks
    of the load. It says which one was cut on this computer, if the last one was. An order inside another one, such as an apply inside deploy, has the same lock. If it
    has opened the project again, both know the same of it: what it does with state.json is there for the one of outside when it ends."""
    lock, state = project.folder / "loading.lock", project.folder / "state.json"
    place = lock.resolve()
    if place in TAKEN:
        cut, outside = TAKEN[place]
        if outside is project:
            yield cut
            return
        copy_state(outside, project)
        TAKEN[place] = cut, project
        try:
            yield cut
        finally:
            TAKEN[place] = cut, outside
            copy_state(project, outside)
        return
    there = lock.read_text(encoding="utf-8").split() if lock.exists() else []
    other = (there + ["load"])[1] if there else None
    if there and time.time() - lock.stat().st_mtime < 3600 and alive(int(there[0])):  # no command waits one hour
        stop(f"another {other} of this project started at {moment(lock.stat().st_mtime)} and has not finished. Nothing was done. Wait for it to end{'' if other in WITHOUT_NUMBERS else ' and look at its numbers'}."
             f" If there is no other window with it, delete {lock} and do this again.")
    lock.unlink(missing_ok=True)
    try:
        with lock.open("x", encoding="utf-8") as mine:  # the lock goes first: asking Fabric takes some seconds, and another one could start in them
            mine.write(f"{os.getpid()} {what}\n")
    except FileExistsError:
        stop("another command of this project has just started. Nothing was done. Wait for it to end, and do this again.")
    TAKEN[place] = other, project
    try:
        if state.exists():  # another command could write in it after this one read it, and before this lock. The same dictionary, which already has other names
            now = json.loads(state.read_text(encoding="utf-8"))
            project.state.clear()
            project.state.update(now)
        if (going := project.state.get("back")) and what not in ("back", "upload", "remove"):  # some pieces are as another day, and others are not
            stop(f"going back to version {going['to']} was cut before it ended. Nothing was done now. Do first {build.go_back(going)}")
        yield other
    finally:
        del TAKEN[place]
        lock.unlink(missing_ok=True)


def copy_state(one, other):
    """What one object of a project knows, for another one of the same project. The same dictionary, which already has other names."""
    known = dict(one.state)
    other.state.clear()
    other.state.update(known)


def left(project, full):
    """The load that an earlier command started, if nobody has seen its numbers. None if it is not there, or if it ended and this is not the same command
    again: an hour has passed, a file arrived later, or this one asks for more."""
    if not (going := project.state.get("loading")):
        return None
    now = project.find(going, project.runs_there(going["kind"]))
    active = now and (now["status"] in build.WAITING or going["then"])  # without a pipeline, some layers can still be missing
    if not now or not active and (later(project, going) or time.time() - going["started"] > 3600 or full and not going["full"]):
        if now and now["status"] == "Completed" and project.state.pop("first_load", None):  # it is done: what is missing is only what came after it
            project.state.pop("old", None)
        project.forget("loading")
        return None
    goes_on("The load that started at", going["started"], active)
    return going


def later(project, going):
    """The files that arrived after a load started, and that are not in bronze yet."""
    return [batch["file"] for batches in project.state.get("batches", {}).values() for batch in batches if batch.get("arrived", 0) > going["started"] and not batch.get("loaded")]


def load(project, full):
    """Run the load, with the pipeline if there is one, and show what each layer did. A load that another command started, and did not see
    the end of, is not started again: this one waits for it and shows its numbers."""
    state = project.state
    with one_at_a_time(project, "load") as cut:
        print(LOOKING, flush=True)
        going, first = left(project, full), state.get("first_load")
        if not going:
            if kind := busy(project):
                stop(f"{project.name(kind)} is running now in Fabric: a load that was cut on this computer goes on there, or its schedule started it. Nothing was done. Wait for it to end, some minutes, and then the same command again. It is here: {project.link(kind)}")
            if cut == "load":
                print("The last load was cut on this computer before its numbers were shown. In Fabric there is nothing running, so this one goes on.", flush=True)
            if first:
                print("This load brings everything again, because the notebooks have changed: it is the new starting point." if first["full"]
                      else "The first load did not finish. This one goes on with what is missing, and then it is complete: it is the starting point." if first["started"]  # what it finished is not loaded again
                      else "This first load is complete: it is the starting point.", flush=True)
        load_once(project, full or bool(first and first["full"]), going)
        if first:
            show(open_it=project.link("silver_notebook"))
        if going and full and not going["full"]:
            print("\nNOTE: these are the numbers of the load that was already running, which brought only what is new. To load everything again: run --full, once more.")
        elif going and (files := later(project, going)):
            print(f"\nNOTE: {', '.join(files)} arrived after that load started, and it did not take {'it' if len(files) == 1 else 'them'}. Do run, once more.")
        if half := halfway(project):
            print(f"\nNOTE: {half['from']} was not uploaded whole, because that arrive was cut. Do an arrive again, of that file or of another one: it finishes it first.")


def begin_run(project, kind, full, then, **facts):
    """Start a run of the load in Fabric. then: the layers that go after it, without a pipeline."""
    if "first_load" in project.state:  # before the order: if its answer does not come back, it can be running
        project.state["first_load"]["started"] = True
    return project.launch("loading", kind, *(["-P", "full:bool=true"] if full else []), full=full, then=then, **facts)


def pipeline_steps(project, going):
    """The steps that the pipeline has done until now, as Fabric says them: each copy and each layer, and how long it took."""
    since, until = (datetime.datetime.fromtimestamp(moment, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") for moment in (going["started"] - 3600, time.time() + 86400))
    found = api("fabric", f"workspaces/{project.state['workspace_id']}/datapipelines/pipelineruns/{going['id']}/queryactivityruns",
                {"filters": [], "orderBy": [{"orderBy": "ActivityRunStart", "order": "ASC"}], "lastUpdatedAfter": since, "lastUpdatedBefore": until})
    return [f"{one['activityName']}: " + (f"done, {lasted((one.get('durationInMs') or 0) / 1000)}" if one["status"] == "Succeeded" else "it failed") for one in found.get("value", []) if one.get("status") in ("Succeeded", "Failed")]


def wait(project, going):
    """Wait for a run of the load, saying what it does, and stop if it did not end well."""
    kind = going["kind"]
    one = wait_for(project.item(kind), going["id"], going["started"],
                   "NEXT: do the same again. It waits for this same load, without starting another one, and then shows its numbers.",
                   functools.partial(pipeline_steps, project, going) if kind == "pipeline" else list)
    if one["status"] != "Completed":
        project.forget("loading")
        stop(f"{project.name(kind)} did not finish well.\n{project.reason(kind) or (one.get('failureReason') or {}).get('message') or one['status']}\nIt is here: {project.link(kind)}")


def load_once(project, full, going=None):
    """going: the run that another command left in Fabric."""
    plan, state = project.plan, project.state
    layers = [*(["bronze"] if plan["load"] == "notebook" else []), "silver", "gold"]
    if not going:
        project.clear_checks("pipeline", "bronze.json", "silver.json")
        if "pipeline" in state["done"]:
            print(f"Running the pipeline. {build.whole_chain(plan)}", flush=True)
            going = begin_run(project, "pipeline", full, [])
        elif plan["load"] != "notebook":
            stop("with a copy or a dataflow, bronze is in the pipeline, and this project has no pipeline yet. Build it first with the new-project guide: the step pipeline.")
        else:
            print(f"Running {layers[0]}. {build.ONE_NOTEBOOK}", flush=True)
            going = begin_run(project, f"{layers[0]}_notebook", full, layers[1:])
    while True:
        wait(project, going)
        if not going["then"]:
            break
        print(f"Running {going['then'][0]}. {build.ONE_NOTEBOOK}", flush=True)
        going = begin_run(project, f"{going['then'][0]}_notebook", going["full"], going["then"][1:], started=going["started"])
    checks = read_checks(project, layers)
    state.pop("loading", None)  # it ended, and its numbers are here
    project.save()
    if missing := [layer for layer, found in checks.items() if found is None]:
        stop(f"the numbers of {', '.join(missing)} are not there: the load did not finish. Look at the notebooks.")
    report(project, checks, going["full"])
    lacks, behind = project.not_in_gold(), project.of_another_plan("gold")
    if (lacks or behind) and not is_a_part():
        print(f"\nNOTE: gold is not as plan.json says{': it does not have ' + ', '.join(lacks) if lacks else ''}.{' Its step was done before the last change, and what it has is from then.' if behind else ''} "
              "This load is done, and it does not have to be repeated.\nNEXT: "
              + ("deploy, with the to-production guide (/fabric-starter:to-production)." if plan.get("copy_of") else "ASK if they want to do it now: the step gold, of the new-project guide (/fabric-starter:new-project)."))


def report_history(name, facts, full):
    """The numbers of a table of silver that keeps the history. Whether something changed."""
    if facts["first"]:
        how = "loaded everything again, as asked: the history was made again from every batch of bronze" if full else "first load, complete"
        print(f"  {name}: {how}: {several(facts['rows_read'], 'row')} read from bronze = {several(facts['rows_after'], 'version')}, {facts['current_after']} of them valid now"
              + (f" ({facts['deleted_in_the_source']} closed because the row was deleted in the source)" if facts["deleted_in_the_source"] else ""))
        return True
    if facts.get("history_kept"):
        print(f"  {name}: loaded everything again, as asked, but bronze no longer has every batch that its history came from: the history stays, and the last batch of bronze was compared with it")
    if not facts["rows_read"]:
        print(f"  {name}: nothing new in bronze. Nothing changed")
        return False
    same = facts["rows_before"] + facts["inserted"] == facts["rows_after"]
    print(f"  {name}: {several(facts['rows_read'], 'row')} came from bronze. {several(facts['inserted'], 'new version (a new row or a changed one)', 'new versions (new rows or changed ones)')}, {several(facts['updated'], 'version')} closed"
          + (f", {facts['deleted_in_the_source']} of them because the row was deleted in the source" if facts["deleted_in_the_source"] else "")
          + f". Nothing is deleted: {several(facts['rows_before'], 'version')} before + {facts['inserted']} = {facts['rows_after']} now, {facts['current_after']} of them valid now. Match: {'yes' if same else 'NO, something is wrong'}")
    return bool(facts["inserted"] or facts["updated"])


def report(project, checks, full):
    plan, state = project.plan, project.state
    nothing = True
    print("\nBRONZE")
    for name in plan["tables"]:
        facts = (checks.get("bronze") or {}).get(name)
        if facts is None and plan["source"] != "file":
            print(f"  {name}: the copy read it whole again")
            nothing = False
            continue
        if facts is None:  # with a copy, silver says which files bronze took
            copied = checks["silver"][name].get("files_copied", [])
            print(f"  {name}: the copy added {several(len(copied), 'file')}{': ' + ', '.join(copied) if copied else ''}")
            mark_loaded(state, name, copied + checks["silver"][name].get("in_bronze", []))
            nothing &= not copied
            continue
        if facts["new"] == "files":
            mark_loaded(state, name, facts["files"] + facts.get("in_bronze", []))
            if not facts["files"]:
                print(f"  {name}: no new file. Nothing changed" + (f" ({several(len(facts['files_already_in_bronze']), 'file')} already in bronze, not loaded again)" if facts["files_already_in_bronze"] else ""))
                continue
        nothing &= not facts["rows_added"] and facts["mode"] == "append"
        what = f"{', '.join(facts['files'])}: " if facts.get("files") else (f"rows with {facts['watermark']} above {facts['watermark_before']}: " if facts.get("watermark_before") else "")
        if facts["mode"] == "append":
            same = facts["rows_before"] + facts["rows_added"] == facts["rows_after"]
            print(f"  {name}: {what}{several(facts['rows_before'], 'row')} before + {facts['rows_added']} added = {facts['rows_after']} now. Match: {'yes' if same else 'NO, something is wrong'}")
        else:
            print(f"  {name}: {what}rewritten with {several(facts['rows_added'], 'row')} (it had {facts['rows_before']})")
        if facts.get("watermark_before") and "first_load" in state and not full:  # the first load is complete, and here it can say that it adds nothing
            print(f"  {name}: bronze already had its rows up to there, from before, and they are not brought again. Silver and gold, below, are made again with all of them")
        if facts.get("replaced"):
            print(f"  {name}: the {several(facts['replaced'], 'row')} that the first guide loaded {'was' if facts['replaced'] == 1 else 'were'} replaced by this first batch, which has the same data")
        if facts.get("files_not_loaded"):
            print(f"  WARNING: {name} rewrites bronze, so only the last file counts. Not loaded: {', '.join(facts['files_not_loaded'])}")
        if facts.get("in_the_source") is not None and facts["in_the_source"] != facts["rows_added"]:
            print(f"  WARNING: the source said {several(facts['in_the_source'], 'row')} and {facts['rows_added']} arrived")
        if facts.get("with_errors"):
            print(f"  WARNING: {several(facts['with_errors'], 'row')} of {name} with something that Power Query cannot read. It was left empty")
    print("\nSILVER")
    for name, facts in checks["silver"].items():
        if facts["mode"] == "history":
            nothing &= not report_history(name, facts, full)
        elif facts["first"] or facts.get("rewritten"):
            how = "loaded everything again, as asked" if full else "first load, complete" if facts["first"] else "something arrived, so it was rewritten from all of bronze (overwrite)"
            print(f"  {name}: {how}: {several(facts['rows_read'], 'row')} read from bronze - {several(facts['repeated_removed'], 'repeated or older version', 'repeated or older versions')} of the same row"
                  f" - {facts['empty_removed']} empty - {facts['gone']} without a value they need or marked as deleted = {several(facts['rows_after'], 'row')}")
            nothing = False
        elif not facts["rows_read"]:
            print(f"  {name}: nothing new in bronze. Nothing changed")
        else:
            nothing &= not facts["inserted"] + facts["updated"] + facts["deleted"]
            same = facts["rows_before"] + facts["inserted"] - facts["deleted"] == facts["rows_after"]
            out = facts["repeated_removed"] + facts["empty_removed"] + facts["gone"]
            equal = facts["rows_read"] - out - facts["inserted"] - facts["updated"]  # of the ones that came. A row can also be deleted because it did not come: that one does not count here
            out -= 0 if plan["incremental"]["tables"][name]["deletes"] == "full" else facts["deleted"]  # it came to say that it goes, and it is in the ones deleted
            others = [f"{several(equal, 'was', 'were')} already the same"] * (equal > 0) + [f"{out} left out: repeated, empty, without a value they need or marked as deleted"] * (out > 0)
            print(f"  {name}: {several(facts['rows_read'], 'row')} came from bronze. {facts['inserted']} added, {facts['updated']} changed, {facts['deleted']} deleted"
                  + (f" ({', '.join(others)})" if others else "")
                  + f". {several(facts['rows_before'], 'row')} before, {facts['rows_after']} now. Match: {'yes' if same else 'NO, something is wrong'}")
        if facts.get("same_key_other_values_in_one_batch"):
            print(f"  WARNING: in one same batch, {several(facts['same_key_other_values_in_one_batch'], 'key')} came twice with other values. Only one was kept. Ask if that is right")
        if facts.get("values_not_readable"):
            print(f"  WARNING: values that did not fit their type and were left empty: {facts['values_not_readable']}")
    gold = checks["gold"]
    print("\nGOLD")
    if gold["why_everything"]:
        print(f"  added up again entirely ({gold['why_everything']}): {several(gold['rows_saved'], 'row')}, one for each {', '.join(plan['gold']['by'])}")
        nothing = False
    elif not gold["days_changed"]:
        print("  nothing changed in silver: gold was not touched")
    else:
        rows = gold["rows"]
        print(f"  {several(gold['days_changed'], 'day')} added up again: {several(rows['inserted'], 'row')} added, {rows['changed']} changed, {rows['deleted']} deleted, {rows['same']} the same. {several(gold['rows_saved'], 'row')} in gold, one for each {', '.join(plan['gold']['by'])}")
        nothing = False
    if gold["rows_added_by_the_joins"]:
        print(f"  WARNING: the join repeated {several(gold['rows_added_by_the_joins'], 'row')}. The totals are wrong")
    for name, missing in (gold.get("without_match") or {}).items():
        if missing:
            kept = plan["incremental"]["tables"].get(name, {}).get("silver") == "history"
            print(f"  {several(missing, 'row')} of {plan['gold']['main']} without a match in {name}: {'it is' if missing == 1 else 'they are'} added up without its columns"
                  + (". With history, that includes the rows dated after theirs was deleted in the source" if kept else ""))
    build.compare_gold(project, gold, expected(project), "  ")
    main = checks["silver"].get(plan["gold"]["main"], {})
    if main.get("compare") and main["rows_read"]:
        compare = main["compare"]
        print(f"\nTHE THREE WAYS, with {plan['gold']['main']}: what each one would leave in silver, starting from what was there just before this load")
        for measure in [None, *(name for name in changes.main_sums(plan) if name in compare["before"])]:  # silver adds up the totals that the plan had when apply wrote its notebook
            field = "rows" if measure is None else measure
            label = "rows" if measure is None else measure
            before, arrived, after = (compare[part][field] or 0 for part in ("before", "arrived", "after"))
            print(f"  {label}: append {round(before + arrived, 2)} · merge (what was done) {round(after, 2)} · overwrite with what arrived {round(arrived, 2)}")
        if plan["incremental"]["tables"][plan["gold"]["main"]]["deletes"] == "full":
            print("  Here each batch is the whole source: overwrite with what arrived leaves the same as merge.")
        else:
            print("  Overwrite from all of bronze would leave the same as merge, but going through every row again.")
    if state.pop("first_load", None):  # it is complete, also if nobody can ask the model now: silver and gold have what bronze has
        state.pop("old", None)
    project.save()
    if "model" in state["done"] and not project.of_another_plan("model") and not project.not_in_gold():  # if not, it does not know the totals of now, or gold does not: their steps go after this
        check_model(project, seen=True)
    if nothing:
        print("\nNOTHING CHANGED: this load found nothing new, and nothing was written again.")


def mark_loaded(state, name, files):
    for batch in state.get("batches", {}).get(name, []):
        if batch["file"] in files:
            batch["loaded"] = True
            batch.pop("left", None)  # it was there, whole, and the command that put it there was cut before it knew
            batch.pop("hidden", None)


def expected(project):
    """The totals that silver should have, worked out here from the files that were loaded. None if not every file is here."""
    plan, every = project.plan, sources.all_columns(project.plan)
    tables = tables_here(project, {column for measure in plan["gold"]["measures"] if "sum" in measure for column in sources.columns_in(measure["sum"], every)})
    return tables and sources.totals(plan, tables)


def tables_here(project, used):
    """The rows that each table of silver should have, worked out here from the files that were loaded. None if not every file is here, or if one of the columns that are going to be used
    has history: each row goes with the version of its date, which the files alone do not say."""
    plan, state = project.plan, project.state
    if plan["source"] != "file" or not state.get("batches"):
        return None
    if any(choice["silver"] == "history" and name != plan["gold"]["main"] and used & set(plan["tables"][name]["columns"]) for name, choice in plan["incremental"]["tables"].items()):
        return None
    tables = {}
    for name, spec in plan["tables"].items():
        files = [batch["local"] for batch in state["batches"].get(name, []) if batch.get("loaded")]
        if not files or not all(pathlib.Path(file).exists() for file in files):
            return None
        choice = plan["incremental"]["tables"][name]
        if choice["silver"] == "append":
            rows = [row for file in files for row in sources.clean(file, spec)]
        elif choice["deletes"] == "full" or choice["silver"] == choice["bronze"] == "overwrite":
            rows = sources.clean(files[-1], spec)
        else:
            rows = sources.clean(files, spec)
        if choice["deletes"] == "flag":
            rows = [row for row in rows if str(row.get(choice["flag"]) or "").strip().lower() not in changes.FLAGGED]
        tables[name] = rows
    return tables


def check_model(project, seen=False):
    """The report reads the model: ask it for its totals after the load. seen: the ones of gold were read a moment ago."""
    if not seen:
        totals_now(project)
    state, names = project.state, [measure["name"] for measure in project.plan["gold"]["measures"]]
    base = f"groups/{state['workspace_id']}/datasets/{state['items']['model']}"
    query = "EVALUATE ROW(" + ", ".join(f'"m{number}", [{name}]' for number, name in enumerate(names)) + ")"
    print("\nAsking the model, which is what the report shows...", flush=True)
    for wait in (0, 30, 60, 120):  # a warehouse or a database takes a moment to reach the copy that the model reads
        if time_left() < wait + 60:
            return print("NOTE: there was no time to wait for the model in this command. " + (
                f"Do {'the same' if is_a_part() else 'run'} again in a few minutes: it finds nothing new, and asks the model for its totals" if is_a_part() or "incremental" in state else "Look at the report in a few minutes"))
        if wait:
            print(f"  it does not have the new totals yet. Asking again in {wait} seconds...", flush=True)
            time.sleep(wait)
        if build.refresh(base, lambda: time_left() < 30)["status"] != "Completed":
            continue
        row = api("powerbi", f"{base}/executeQueries", {"queries": [{"query": query}]})["results"][0]["tables"][0]["rows"][0]
        found = {name: row.get(f"[m{number}]") for number, name in enumerate(names)}  # an empty one does not come in the answer
        if all(build.equal(found[name], state["totals"][name]) for name in names):
            break
    else:
        return print("WARNING: the model did not show the new totals yet. Look at the report in a few minutes")
    print("\nMODEL (what the report shows)")
    for name in names:
        build.compare(f"  {name}", {"the model": found[name], project.plan["layers"]["gold"]: state["totals"][name]})
    if project.plan.get("focus") and not project.of_another_plan("model"):  # if not, the model still has the KPIs of before
        import focus_plan
        focus_plan.check(project)


def step(project, name):
    """A step of build.py in a project that already loads only what is new."""
    if name in ("bronze", "silver"):
        stop("this project loads only what is new, with the new-data guide (/fabric-starter:new-data). A new file: arrive, and then run. New data in any other source: run.")
    if problems := validate(project.plan) + build.validate(project.plan):
        stop("the plan is not ready.\n" + "\n".join(f"FIX: {problem}" for problem in problems))
    if project.plan["incremental"] != project.state["incremental"]:
        stop("the part incremental of plan.json has changed since apply. Run plan, and then apply.")
    if name == "pipeline":
        going = project.state.get("loading")
        if going and going["kind"] != "pipeline":  # it is of the notebooks alone, one after another
            stop("a load of this project started, and its numbers have not been seen yet. The pipeline was not made. Do first run, with the new-data guide (/fabric-starter:new-data): it waits for it, and shows them. Then do this step again.")
        if not going:  # if there is one to wait for, its notebooks do not change in the middle of it
            pieces = writers(project, pipeline=True)
            kinds = list(pieces)
            seen, running, where = together(lambda: project.look_at(kinds), lambda: busy(project), lambda: build.place(project, create=False))
            if running:
                stop(f"{project.name(running)} is running now in Fabric, and its notebooks cannot change in the middle of a load. Nothing was changed. Wait for it to end, some minutes, and do this step again. It is here: {project.link(running)}")
            print(f"Writing the {len(kinds)} pieces. It takes between one and two minutes...", flush=True)
            publish(project, pieces, seen, where)
            project.state["done"] = [step for step in build.STEPS if step in project.state["done"] or step == "pipeline"]  # now it is there, and the load goes with it
            project.save()
        return load(project, full=False)
    # gold, after a change of its totals: it is written again whole, with the notebook that only adds up what changes
    if not project.going:
        register_stage(project)
    facts = project.notebook("gold", changes.gold_notebook(project.plan, project.state["destination"]), "-P", "full:bool=true")
    build.compare_gold(project, facts)


def status(folder):
    project = project_of(folder)
    plan, state = project.plan, project.state
    if "incremental" in state:
        print_plan({**plan, "incremental": state["incremental"]}, done=True)
    else:
        print("This project rewrites everything in each load. To load only what is new: look, draft, plan, apply, run.")
    if left := build.unfinished(state):
        print(f"NEXT: {left}.")
    if "incremental" not in state:
        return build.print_later(project)
    for name, batches in state.get("batches", {}).items():
        print(f"{name}: " + ", ".join(f"{batch['file']}{'' if batch.get('loaded') else ' (not uploaded whole)' if batch.get('left') else ' (waiting)'}" for batch in batches))
    if half := halfway(project):
        print(f"WARNING: {half['from']} was not uploaded whole, because that arrive was cut. Do an arrive again, of that file or of another one: it finishes it first.")
    if changed_since_apply(project):
        print("WARNING: plan.json has changed since apply. Run plan, and apply again to use it.")
    build.print_later(project)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("look", "plan", "apply", "status"):
        commands.add_parser(name).add_argument("folder")
    proposal = commands.add_parser("draft")
    proposal.add_argument("folder")
    proposal.add_argument("--gold", choices=["overwrite", "merge"])
    proposal.add_argument("--set", dest="settings", nargs="+", default=[])
    new = commands.add_parser("arrive")
    new.add_argument("folder")
    new.add_argument("--table")
    new.add_argument("--file")
    new.add_argument("--example", nargs="?", type=int, const=2, choices=(2, 3), metavar="DAY")
    load_ = commands.add_parser("run")
    load_.add_argument("folder")
    load_.add_argument("--full", action="store_true")
    words = sys.argv[1:]
    if "--example" in words[:-1] and words[words.index("--example") + 1] not in ("2", "3"):  # what goes after it is not the day: it is the second one, as always
        words.insert(words.index("--example") + 1, "2")
    args = parser.parse_args(words)
    try:
        if args.command == "look":
            return look(args.folder)
        if args.command == "draft":
            return draft(args.folder, args.gold, args.settings)
        if args.command == "plan":
            sys.exit(not print_plan(project_of(args.folder).plan))
        if args.command == "apply":
            return apply(args.folder)
        if args.command == "arrive":
            return arrive(args.folder, args.table, args.file, args.example)
        if args.command == "status":
            return status(args.folder)
        project = project_of(args.folder, applied=True)
        if changed_since_apply(project):
            stop("plan.json has changed since apply. Run plan, and then apply, to use the new choices.")
        with one_at_a_time(project, "load"):
            project.begin()
            load(project, args.full)
    except SourceError as error:
        stop(str(error))


if __name__ == "__main__":
    speak()
    main()
