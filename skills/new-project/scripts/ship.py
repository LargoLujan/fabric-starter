"""From Tests to Production: the same project in another workspace, with its own pieces and its own data.

Production is another folder, beside the one of Tests, with the same plan.json for another workspace: its copy_of says of which project it is. Nothing is copied from one workspace to the
other. deploy builds there what there is in Tests, with the steps of always, so each piece is born with the ids of Production. What the person changed by hand in Tests travels too, with
those ids. What does not travel: the data, which come in again, who can see them, the people of each role, the schedules and the live data.

Which pieces have to travel is not a matter of what was done since the last time: each piece of Tests is looked at as it is now in Fabric, next to how it was when it travelled (from_tests, in
the state.json of Production). So a change that goes, and then comes back, leaves Production as it was.

Two totals can be the same while Production reads the data of Tests. So compare looks first at what each piece of Production has inside, and only then at the numbers.

Commands: look, draft, plan and compare, which change nothing in Fabric (production.py), and deploy (deploy.py).
"""
import argparse
import contextlib
import functools
import hashlib
import json
import pathlib
import re
import sys
import time
import urllib.parse

import build
import care
import connections
import definitions
import govern
import incremental
import sources
from fabric import api, caught, fab, in_time, moment, show, speak, stop, together
from sources import SourceError

PARTS = {"rules": "who sees what, or what each thing is (data-rules)", "incremental": "loading only what is new (new-data)", "care": "the care of the tables (table-care)"}  # what other guides add to a plan. state.json has each one as it is in Fabric
HERE = {"star": {"en": "the model in a star, with its report", "es": "el modelo en estrella, con su informe"}, "paper": {"en": "the report to print", "es": "el informe para imprimir"}}  # what this guide does not take to Production yet
OF_LOADS = ("bronze_notebook", "silver_notebook", "gold_notebook", "pipeline")  # in a project that loads only what is new, the new-data guide writes them
BRING = ("bronze_notebook", "copy_job", "dataflow", "pipeline")  # they say where the data come from
RUN_ALONE = ("pipeline", "care_notebook")  # the ones that can have a schedule. If somebody deletes one, its schedule goes with it, and comes back with it from the recycle bin
FINDS = {"model": ("place",), "report": ("model",), "pipeline": ("bronze_notebook", "copy_job", "dataflow", "silver_notebook", "gold_notebook"), "copy_job": ("lakehouse",), "dataflow": ("lakehouse",)}  # what each piece finds by its id, or at least one of them. The notebooks find the lakehouse by its name
LOOKS_AT = {"model": "it reads the gold table of Production", "report": "it reads the model of Production", "pipeline": "it starts the pieces of Production", "copy_job": "it writes in the lakehouse of Production", "dataflow": "it writes in the lakehouse of Production"}
PIECES = {  # in the order in which a person names them
    "lakehouse": {"en": "the lakehouse", "es": "el lakehouse"}, "destination": {"en": {"Warehouse": "the warehouse", "SQLDatabase": "the SQL database"}, "es": {"Warehouse": "el warehouse", "SQLDatabase": "la base de datos SQL"}},
    "copy_job": {"en": "the Copy job", "es": "el Copy job"}, "dataflow": {"en": "the dataflow", "es": "el dataflow"}, "bronze_notebook": {"en": "the bronze notebook", "es": "el cuaderno de bronze"},
    "silver_notebook": {"en": "the silver notebook", "es": "el cuaderno de silver"}, "gold_notebook": {"en": "the gold notebook", "es": "el cuaderno de gold"},
    "model": {"en": "the model", "es": "el modelo"}, "report": {"en": "the report", "es": "el informe"}, "pipeline": {"en": "the pipeline", "es": "el pipeline"},
    "care_notebook": {"en": "the notebook that looks after the tables", "es": "el cuaderno que cuida las tablas"},
}
PLAN = {
    "en": {"folder": "production", "and": "and", "numbers": "Zero One Two Three Four Five Six Seven Eight Nine Ten Eleven", "title": "FROM TESTS TO PRODUCTION: {project}", "head": "| What | In {workspace} |",
           "pieces": ("The pieces", "are created, with the same names"), "data": "The data", "file": "comes in again, from your files", "web": "comes in again, from the same address",
           "connection": "comes in again, through the same connection", "fabric": "comes in again, from the same tables of Fabric", "you": ("Access, and the schedule", "you set them up there"),
           "all": ("There is one piece: {1}.", "There are {0} pieces: {1}."), "files": ("This file comes in: {1}.", "These files come in: {1}."), "new": ("One piece is created: {1}.", "{0} pieces are created: {1}."),
           "change": ("One piece changes: {1}.", "{0} pieces change: {1}."), "about": ("This piece gets another description: {1}.", "These pieces get another description: {1}."), "stay": ("The other piece stays as it is.", "The other {0} pieces stay as they are."), "nothing": "Production is already like Tests. There is nothing to take there.",
           "hand": "What you changed by hand in Tests travels too: {1}.", "roles": "What each role lets people see travels inside the model: {1}. The people of each role do not.", "live": "The live data stays in Tests for now: its pieces do not travel.", "here": "In Tests for now, because this guide does not take it to Production yet: {1}.",
           "totals": "New totals: {1}.", "sums": "These totals are worked out in another way: {1}.", "without": "These totals go away: {1}.", "again": "Everything is loaded again there, because the way of loading has changed."},
    "es": {"folder": "producción", "and": "y", "numbers": "Cero Una Dos Tres Cuatro Cinco Seis Siete Ocho Nueve Diez Once", "title": "DE PRUEBAS A PRODUCCIÓN: {project}", "head": "| Qué | En {workspace} |",
           "pieces": ("Las piezas", "se crean, con el mismo nombre"), "data": "Los datos", "file": "entran otra vez, de tus ficheros", "web": "entran otra vez, de la misma dirección",
           "connection": "entran otra vez, por la misma conexión", "fabric": "entran otra vez, de las mismas tablas de Fabric", "you": ("Quién lo ve, y el horario", "los pones tú, allí"),
           "all": ("Hay una pieza: {1}.", "Las piezas son {0}: {1}."), "files": ("Entra este fichero: {1}.", "Entran estos ficheros: {1}."), "new": ("Se crea una pieza: {1}.", "Se crean {0} piezas: {1}."),
           "change": ("Cambia una pieza: {1}.", "Cambian {0} piezas: {1}."), "about": ("Esta pieza tiene otra descripción: {1}.", "Estas piezas tienen otra descripción: {1}."), "stay": ("La otra pieza se queda como está.", "Las otras {0} piezas se quedan como están."), "nothing": "Producción ya está como Pruebas. No hay nada que llevar.",
           "hand": "También viaja lo que cambiaste a mano en Pruebas: {1}.", "roles": "Lo que deja ver cada rol viaja dentro del modelo: {1}. Las personas de cada rol, no.", "live": "Los datos en directo se quedan en Pruebas, de momento: sus piezas no viajan.", "here": "En Pruebas de momento, porque esta guía todavía no lo lleva a Producción: {1}.",
           "totals": "Totales nuevos: {1}.", "sums": "Estos totales se calculan de otra manera: {1}.", "without": "Estos totales se van: {1}.", "again": "Allí se carga todo otra vez, porque ha cambiado la forma de cargar."},
}
CREATE = "They create it in Fabric (https://app.fabric.microsoft.com): Workspaces, New workspace, its name and, in Advanced, the same capacity as the one of Tests. Then, Apply. It stays empty: deploy makes what goes inside."
ALONE = "nothing of Tests is in Fabric any more. Nothing was changed, and Production stays as it is. To take a change there, build Tests again first, with the new-project guide (/fabric-starter:new-project) and its folder, {folder}: its plan is still in it."


# ---------------------------------------------------------------- the two folders

def pair(folder):
    """The project of Tests and its copy in Production, from the folder of either of them. None instead of the copy, if it has none yet."""
    here = build.Project(folder)
    there = build.tests_of(here.folder)
    if there and not (there / "plan.json").exists():
        stop(f"{here.folder} is the copy in Production of a project that is not in {there} any more. Nothing was changed. Put the two folders side by side again, with the names that they had.")
    copy = here.folder if there else build.production_of(here.folder)
    return (build.Project(there) if there else here), copy and build.Project(copy)


def both(folder):
    """The same, for what needs the two."""
    tests, project = pair(folder)
    if not project:
        stop(f"there is no copy in Production of {tests.folder} yet. Nothing was changed. ASK which workspace it goes to. {CREATE} Then, draft with its name.")
    if "workspace_id" not in tests.state:
        stop(ALONE.format(folder=tests.folder))
    return tests, project


def mark_of(file):
    """The mark of a file of the person, as the new-data guide writes it down. None if the file is not there any more."""
    return hashlib.sha256(sources.read(file)["content"]).hexdigest()[:12] if sources.exists(file) else None


def draft(folder, workspace, to):
    """The folder of Production, with its plan.json. The person has created the workspace before."""
    tests, project = pair(folder)
    if project and (project.state["items"] or project.state.get("tables") or "creating" in project.state):
        stop(f"{tests.folder} already has its copy in Production, in {project.folder}, for the workspace {project.state['workspace']}. Nothing was changed. To take a change there: plan, and then deploy.")
    if "workspace_id" not in tests.state:
        stop("nothing of this project is in Fabric yet. Nothing was changed. Build it first in its own workspace, with the new-project guide (/fabric-starter:new-project), and look at it.")
    name, plan, here = build.workspace_name(workspace), dict(tests.plan), tests.folder.resolve()
    if plan["destination"]["existing"] and not to:
        stop(f"in Tests, the result goes to {plan['destination']['existing']}, which was already there. Both workspaces would write to the same place. Nothing was changed. ASK where the one of Production goes: "
             "a new one, made for it (--to warehouse, or --to sqldatabase), its own lakehouse (--to lakehouse), or one that is already in the workspace of Production (--to \"Name.Warehouse\").")
    plan["destination"] = build.destination(to) if to else plan["destination"]
    plan["names"] = {kind: one for kind, one in plan["names"].items() if kind != "destination"}
    if build.is_new(plan):
        plan["names"]["destination"] = tests.plan["names"].get("destination") or f"{sources.safe_name(plan['project'])}_{'warehouse' if plan['destination']['type'] == 'Warehouse' else 'database'}"
    place = project.folder if project else here.with_name(f"{here.name} - {PLAN[plan['language'] if plan['language'] in PLAN else 'en']['folder']}")
    if place.exists() and not project:
        stop(f"{place} already exists, and it has no plan.json that says that it is the copy of this project. Nothing was changed. ASK them what it is. If somebody wrote in its plan.json, undo that change by hand. If it is another thing, they give it another name.")
    if name.lower() == plan["workspace"].lower() or (number := build.check(name)) == tests.state["workspace_id"]:
        stop(f"{name} is the workspace of Tests. Nothing was changed. Production needs another one. ASK for its name. {CREATE}")
    if not number:
        stop(f"Production cannot go to {name} yet: the lines with MISSING say why. Nothing was changed. {CREATE}")
    there, kept = build.inside(f"{name}.Workspace"), plan["destination"]["existing"]
    if taken := [one for kind, called in plan["names"].items() if (one := f"{called}.{build.KINDS[kind] or plan['destination']['type']}") in there]:
        stop(f"{name} already has pieces with the names of this project: {', '.join(taken)}. Nothing was changed, and nobody touched them. If they are the ones of its copy in Production, somebody moved one of the two folders, or gave it another name: "
             f"put them side by side again, with the names that they had. If not, Production needs a workspace without them. ASK for another one. {CREATE}")
    if kept and f"{kept}.{plan['destination']['type']}" not in there:
        stop(f"{kept}.{plan['destination']['type']} is not in {name}. Nothing was changed. The place of the result has to be in the workspace of Production. ASK for its name, or let deploy make a new one: --to warehouse, or --to sqldatabase.")
    if there and not kept:
        print(f"NOTE: {name} is not empty: it has {len(there)} piece(s) that are not of this project. Nobody touches them. An empty one is better: whoever enters a workspace sees everything that there is in it.")
    definitions.write(place / "plan.json", plan | {"workspace": name, "copy_of": f"../{here.name}"})
    (place / "state.json").unlink(missing_ok=True)  # nothing of it is in Fabric: it could only say that of another workspace
    show(folder_of_Production=place, next_step="plan. It says what is going to be there: nothing of it is in Fabric yet")


# ---------------------------------------------------------------- what has to travel

def aim(tests, project):
    """Give the two projects, in memory, the plan of what Tests has in Fabric. What another guide has only written in plan.json, and nobody has said yes to it, does not travel. Production keeps
    its workspace and the place of its result. It returns the parts that wait for a yes."""
    waiting = [part for part in PARTS if tests.plan.get(part) and (tests.rules_wait() if part == "rules" else tests.plan[part] != tests.state.get(part))]
    built = {part: tests.state[part] for part in PARTS if part in tests.state and (part != "care" or "care_notebook" in tests.state["items"])}
    tests.plan = {part: about for part, about in tests.plan.items() if part not in ("live", *HERE, *PARTS)} | built
    names = {kind: name for kind, name in tests.plan["names"].items() if kind != "destination"} | {kind: name for kind, name in project.plan["names"].items() if kind == "destination"}
    tables = dict(tests.plan["tables"])
    for name in {*tests.state.get("batches", {})} - {*tables}:  # the files of a table that is not in the plan any more do not travel
        del tests.state["batches"][name]
    for name, batches in tests.state.get("batches", {}).items():  # the first file that Tests loaded: the one of the person can have changed since then
        if mark_of(tables[name]["from"]) != batches[0]["sha"] and (first := tests.folder / "batches" / batches[0]["file"]).exists():
            tables[name] = tables[name] | {"from": str(first.resolve())}
    project.plan = tests.plan | {part: project.plan[part] for part in ("workspace", "copy_of", "destination")} | {"names": names, "tables": tables}
    if "care" in built:  # the tables of the live data stay in Tests
        project.plan["care"] = built["care"] | {"tables": {name: one for name, one in built["care"]["tables"].items() if name in care.tables_of(project)}}
    return waiting


def files_of(plan):
    """The mark of each file of the person that bronze is made with. None if the data do not come from files of this computer."""
    return {name: mark_of(spec["from"]) for name, spec in plan["tables"].items()} if plan["source"] == "file" else None


def without_ids(files, ids):
    """The files of a piece, with what each id is instead of the id: a piece says the same in the two workspaces."""
    for what, number in sorted(ids.items(), key=lambda one: -len(one[1])):  # the address goes first: it can have another one inside
        files = {path: content.replace(number.encode("utf-8"), what.encode("utf-8")) for path, content in files.items()}
    return files


def signs_of(tests, project):
    """What gives away, inside a piece, that it looks at the workspace of Tests, {what is written in it: what that is}: the ids of the project and of everything else that there is there, the
    name of the workspace, and the addresses of its data. In lower case. What the two workspaces share says nothing."""
    number, name = tests.state["workspace_id"], tests.state["workspace"]
    every, about = together(lambda: connections.pages(f"workspaces/{number}/items"), lambda: caught(lambda: fab("get", tests.path("lakehouse"), "-q", "properties")))
    signs = {written.lower(): what.replace("_", " ") for what, written in tests.ids().items() if what != "address"} | {one["id"].lower(): one["displayName"] for one in every}
    signs |= {written.lower(): "the name of its workspace" for one in (name, urllib.parse.quote(name)) for written in (f"//{one}@onelake", f"fabric.microsoft.com/{one}/")}
    signs |= {f"{area}.{place}.".lower(): "the name of its workspace" for one in every if one["type"] == "Lakehouse" for area in (name, f"`{name}`") for place in (one["displayName"], f"`{one['displayName']}`")}  # how Spark names a table of another workspace
    signs |= {host.lower(): "the address of its data" for host in re.findall(r'"connectionString": ?"([^"]+)"', str(about)) + re.findall("//([^:;/]+)", tests.ids().get("address", ""))}
    own = json.dumps(project.ids()).lower()
    return {written: what for written, what in signs.items() if written not in own}


def origin_of(project):
    """Where the data come from, in lower case: the tables of Fabric are in its state, and what is asked through a connection is in its plan."""
    return json.dumps([project.state.get("sources", {}), project.plan["tables"]]).lower()


def of_tests(kind, files, signs, project):
    """What a piece has inside of the workspace of Tests. The table of Fabric that the data come from can be there: that is where they are born, and what brings them looks at it."""
    text, origin = b"".join(files.values()).decode("utf-8", "ignore").lower(), origin_of(project) if kind in BRING else ""
    return sorted({what for written, what in signs.items() if written in text and written not in origin})


def without_star(files, number):
    """The pipeline of Tests as Production has it: the model in a star stays in Tests, and so does the step that makes its tables. Unless somebody has put another step after it: then they have to look at it."""
    content = json.loads(files["pipeline-content.json"])
    steps = content["properties"]["activities"]
    if star := next((one for one in steps if one.get("typeProperties", {}).get("notebookId") == number), None):
        if not any(before["activity"] == star["name"] for one in steps for before in one.get("dependsOn", [])):
            content["properties"]["activities"] = [one for one in steps if one is not star]
    return files | {"pipeline-content.json": json.dumps(content, indent=2, ensure_ascii=False).encode("utf-8")}


def texts_of(plan):
    """What each piece is, in words: {kind: its description}, as the data-rules guide puts it in Fabric. The ones of the model travel inside it."""
    return {kind: text for kind, text in ((plan.get("rules") or {}).get("describe") or {}).get("items", {}).items() if kind in PIECES}


def finds_its_own(kind, files, project):
    """If a piece of Production has inside the ids of Production that it needs to find the others."""
    text, needs = b"".join(files.values()).decode("utf-8", "ignore").lower(), [number.lower() for what, number in project.ids().items() if what in FINDS.get(kind, ())]
    return not needs or any(number in text for number in needs)


class Trip:
    """What there is in the two workspaces, and what has to go from one to the other. It only asks: nothing changes in Fabric, nor in the folders.
    given: the pieces that the person changed by hand in Tests, with their files. changes: the ones that deploy writes in Production, {kind: if it is new}. first: Tests loads only what is new,
    and Production does not yet, or it is still bringing the files of Tests. data: Production has not loaded the files of now. texts: the descriptions that are others now. waiting: what Tests
    has only written in its plan.
    replace: if they said yes to writing over what somebody changed in Production."""

    def __init__(self, tests, project, replace=False):
        self.tests, self.project, self.before = tests, project, project.plan
        tests.replace = project.replace = replace
        self.waiting, state = aim(tests, project), project.state
        if not state["items"] and project.plan["workspace"].lower() == tests.plan["workspace"].lower():
            stop(f"Production has the workspace of Tests in its plan.json, and it needs another one. Nothing was changed. ASK for its name. {CREATE} Then, draft with it.")
        if not state["items"]:  # nothing of it is in Fabric. These are the names that it is going to have, to ask if somebody uses them
            state |= {"workspace": project.plan["workspace"], "names": project.plan["names"]}
        kinds = [kind for kind in PIECES if kind in project.plan["names"] or kind in state["items"]]
        print("Looking at the pieces of the two workspaces. It takes about one minute...", flush=True)
        there, seen, self.signs = together(lambda: tests.look_at([kind for kind in PIECES if kind in tests.state["items"]]), lambda: project.look_at([kind for kind in kinds if kind != state.get("creating")]),
                                           lambda: signs_of(tests, project))
        for files in [now[1] for now, _ in there.values() if now]:
            files.pop(".schedules", None)  # Fabric keeps the schedules of a piece in its definition, and they do not travel
        self.there, self.seen, ids = there, dict.fromkeys(kinds, (None, False)) | seen, tests.ids()  # one that was being made when a deploy was cut: only the next deploy knows if it arrived
        self.given = {kind: now[1] for kind, (now, _) in there.items() if now and (tests.changed_by_hand(kind, now) or tests.sent(kind) != tests.state["written"].get(kind))}
        if (star := tests.state["items"].get("star_notebook")) and there.get("pipeline", [None])[0]:
            now = there["pipeline"][0]
            there["pipeline"] = ((now[0], without_star(now[1], star)), *there["pipeline"][1:])
            self.given |= {"pipeline": there["pipeline"][0][1]} if "pipeline" in self.given else {}
        self.marks = {kind: now and build.meaning(without_ids(now[1], ids), tests.type(kind)) for kind, (now, _) in there.items()}
        self.gone = [kind for kind in kinds if not self.seen[kind][1]]
        self.incremental, wanted, had = "incremental" in project.plan, texts_of(project.plan), {kind: text for kind, text in texts_of(state).items() if kind not in self.gone}  # one that is made again has none
        self.texts = {kind: wanted.get(kind, "") for kind in {**had, **wanted} if wanted.get(kind, "") != had.get(kind, "")}
        self.first = self.incremental and ("incremental" not in state or "bringing" in state)
        self.data = "incremental" not in state and (files := files_of(project.plan)) != state.get("files") and None not in (files or {}).values()
        self.changes = {kind: kind in self.gone for kind in kinds if kind in self.gone or self.is_another(kind)}
        if "care" in project.plan and "care_notebook" not in kinds:
            self.changes["care_notebook"] = True
        others = {*self.gone, *(["place"] if "destination" in self.gone else [])}
        for kind in [kind for kind in kinds if others & set(FINDS.get(kind, ()))]:  # it has inside the id of one that is going to be another
            self.changes.setdefault(kind, False)
        if "destination" in self.gone:
            self.changes.setdefault("gold_notebook", False)
        self.by_hand = [kind for kind, (now, mine) in self.seen.items() if mine and project.changed_by_hand(kind, now)]  # and this one, in Production
        for kind in self.by_hand if replace else ():
            self.changes.setdefault(kind, False)

    def is_another(self, kind):
        """If a piece of Production is not the one that Tests has now, or if it does not look at what is of Production."""
        now, state = self.seen[kind][0], self.project.state
        if kind in ("lakehouse", "destination"):
            return False
        if now and (of_tests(kind, now[1], self.signs, self.project) or not finds_its_own(kind, now[1], self.project)):
            return True
        if not self.marks.get(kind):  # nobody can read the one of Tests: then, what the plan says
            return self.project.of_another_plan(kind.removesuffix("_notebook"))
        return self.marks[kind] != state.get("from_tests", {}).get(kind)

    def loads_again(self):
        """If the new-data guide has to write its pieces in Production, all but gold. After it, everything is loaded again."""
        state = self.project.state
        kinds = ["bronze_notebook", "silver_notebook", *["pipeline"] * ("pipeline" in state["done"])]
        return self.incremental and (state.get("incremental") != self.project.plan["incremental"] or "applying" in state or any(kind in self.changes for kind in kinds))

    def wrote(self, *kinds):
        """These pieces are now like the ones of Tests. It is written down as soon as it is true: if deploy is cut, the next one does not do them again."""
        for kind in [kind for kind in kinds if kind in self.marks]:
            self.project.state.setdefault("from_tests", {})[kind] = self.marks[kind]
            self.changes.pop(kind, None)
        self.project.save()

    def kept_first(self):
        """What the person would lose if Production is deleted to build it again: deploy only brings back what Tests has."""
        project = self.project
        if more := [*apart(loaded(project), loaded(self.tests)), *waiting(project)]:
            return (f" First, keep in another place a copy of {project.folder / 'batches'}, because remove.py deletes it: {', '.join(more)} arrived only in Production, and {'has' if len(more) == 1 else 'have'} to be loaded there again after deploy, "
                    "with the new-data guide (/fabric-starter:new-data).")
        return " First, ASK if the source still has all its old rows: the ones that it does not keep are lost with Production." if "incremental" in project.state and project.plan["source"] != "file" else ""

    def wrong(self):
        """What has to be put right before, and the one thing to do. Production gets what is finished in Tests, which is what the person has looked at."""
        tests, project, plan, state, found = self.tests, self.project, self.project.plan, self.project.state, []
        if any(role.get("list") for role in definitions.rules_in_model(tests.state).get("roles", [])):  # each workspace has its own one, and no load of Production makes that table: the model would be born looking for something that is not there
            return ["In Tests, who sees what comes from a list of people, and that does not travel to Production yet: neither the list, nor the table with it. With roles, it does. ASK if roles are enough: draft --role of the data-rules guide (/fabric-starter:data-rules), with the folder of "
                    f"Tests, {tests.folder}. If not, Production waits."]
        old = [step for step in tests.out_of_date() if not (step == "report" and "report" in self.given)]  # they left it as they had it, instead of writing it again
        made = {step: {build.item_of(plan, step), {"bronze": "lakehouse", "gold": "destination"}.get(step)} for step in build.STEPS}
        again = [step for step in build.STEPS if step not in tests.state["done"] or step in old or any(not mine for kind, (_, mine) in self.there.items() if kind in made[step])]
        if "back" in tests.state:
            found.append(f"Tests is going back to an earlier version, and that did not end. Do it again, with the save-versions guide (/fabric-starter:save-versions) and the folder of Tests, {tests.folder}.")
        elif left := build.unfinished(tests.state):
            found.append(f"Tests is in the middle of a load. With the new-data guide (/fabric-starter:new-data) and the folder of Tests: {left}.")
        elif again or "running" in tests.state:
            found.append(f"Tests is not finished: its step {tests.state['running']['step'] if 'running' in tests.state else again[0]} is missing, or it was done before the last change. "
                         f"Do it first, with the new-project guide (/fabric-starter:new-project) and the folder of Tests, {tests.folder}, and look at its report.")
        for kind, files in self.given.items():
            if kind in ("gold_notebook", "model") and tests.plan["destination"] != plan["destination"]:
                found.append(f"{tests.name(kind)} was changed by hand in Tests, and it only works with the place of the result that there is there: in Production it is another one. ASK them if that change can go. If it can, its step in Tests, with --replace, writes it again without it. If not, Production needs a place of the same kind and with the same name.")
            if what := of_tests(kind, without_ids(files, {what: number for what, number in tests.ids().items() if not what.startswith("star_")}), self.signs, tests):  # what is of the star stays in Tests
                found.append(f"{tests.name(kind)} was changed by hand in Tests, and it looks at something of that workspace that does not travel: {', '.join(what)}. Production would read it from Tests. ASK them what it is for, and to take it out of there: {tests.link(kind)}")
            elif kind in BRING and tests.unclear(files):
                found.append(f"{tests.name(kind)} was changed by hand in Tests, and its data come from a lakehouse of that workspace. In Production that lakehouse is the same one, and the pieces of the project are others. This guide cannot tell, in that change, which ids are of one thing and which of the other. ASK them to write there the whole address of each table, as it was, and no other id of that lakehouse. Or to take the change out of there: {tests.link(kind)}")
        if "lakehouse" in self.gone and "lakehouse" in state["items"]:
            found.append(f"{project.name('lakehouse')} is not in Production any more: somebody deleted it. ASK them to look first in the recycle bin of the workspace {project.plan['workspace']}: it is there for a few days, and Restore brings it back with its data. Then, share it again if it was shared. "
                         f"If it is not there, its data are lost.{self.kept_first()} Delete the rest of Production with remove.py and its folder, {project.folder}. Then deploy builds it again.")
        elif state["items"] and state["workspace"] != plan["workspace"]:
            found.append(f"Production is in the workspace {state['workspace']}, and its plan.json says {plan['workspace']}. Write the first one back in {project.folder / 'plan.json'}. To have it in another one: delete Production, with remove.py and its folder.{self.kept_first()}")
        elif state["items"]:
            names = [{kind: name for kind, name in one["names"].items() if kind in state["items"]} for one in (plan, state)]
            was = {"other names": names[0] != names[1], "other layers": plan["layers"] != state["layers"], "another place of the result": plan["destination"] != state["goes_to"]}
            if any(was.values()):
                found.append(f"Production was built with {' and '.join(what for what in was if was[what])}.{self.kept_first()} To take the change there, delete Production with remove.py and its folder, {project.folder}. Then deploy builds it again.")
            if "incremental" in state and "incremental" not in plan:
                found.append(f"Production loads only what is new, and Tests does not yet. Do the same in Tests first, with the new-data guide (/fabric-starter:new-data) and its folder, {tests.folder}.")
        if self.first or "bronze" not in state["done"]:
            files = [spec["from"] for spec in plan["tables"].values()] if plan["source"] == "file" and "bronze" not in state["done"] else []
            files += [str(tests.folder / "batches" / batch["file"]) for batches in tests.state.get("batches", {}).values() for batch in batches[1:] if batch["loaded"]] if self.first else []
            found += [f"Production loads the same files, and this one is not there any more: {file}. Put it back." for file in files if not sources.exists(file)]
        return found + build.validate(plan) + (incremental.validate(plan) if self.incremental else []) + (care.validate(project) if "care" in plan else [])


# ---------------------------------------------------------------- the plan, as the person reads it

def called(kinds, plan):
    """The names of some pieces, as a person says them, and in their order."""
    lang = plan["language"] if plan["language"] in PLAN else "en"
    names = [PIECES[kind][lang] for kind in PIECES if kind in kinds]
    return [name[plan["destination"]["type"]] if isinstance(name, dict) else name for name in names]


def words(text, name, things):
    """A line of the plan about some things, with how many they are and their names. Some lines are other ones when it is only one."""
    line, number = text[name] if isinstance(text[name], str) else text[name][len(things) != 1], text["numbers"].split()[min(len(things), 11)]
    return line.format(number if line.startswith("{0}") else number.lower(), f" {text['and']} ".join([", ".join(things[:-1])] * (len(things) > 1) + things[-1:]))


def plan(folder, replace):
    """What there would be in Production after the next deploy. It changes nothing."""
    tests, project = both(folder)
    trip, now, new = Trip(tests, project, replace), project.plan, not project.state["items"]
    text, whole = PLAN[now["language"] if now["language"] in PLAN else "en"], [kind for kind in PIECES if kind in now["names"] or kind == "care_notebook" and "care" in now]
    was, sums = ({one["name"]: one.get("sum", "count") for one in some["gold"]["measures"]} for some in (trip.before, now))
    if new:
        lines = {"all": called(whole, now), "roles": list(roles_of(now))}
    else:
        lines = {"new": called([kind for kind in trip.changes if trip.changes[kind]], now), "change": called([kind for kind in trip.changes if not trip.changes[kind]], now), "about": called([kind for kind in trip.texts if not trip.changes.get(kind)], now), "stay": [""] * len({*whole} - {*trip.changes, *trip.texts}) * bool(trip.changes),
                 "again": [""] * (trip.loads_again() and not trip.first)}
        if "gold_notebook" in trip.changes:
            lines |= {"totals": [name for name in sums if name not in was], "sums": [name for name in sums if was.get(name, sums[name]) != sums[name]], "without": [name for name in was if name not in sums]}
    if now["source"] == "file" and (new or trip.first or trip.data):
        lines["files"] = [name for names in loaded(tests).values() for name in names.values()] if trip.incremental else [name_of(spec["from"]) for spec in now["tables"].values()]
    lines["hand"] = called([kind for kind in trip.given if kind in trip.changes], now)
    print("\n" + text["title"].format(**now) + "\n")
    if new:
        print(text["head"].format(**now) + "\n|---|---|\n" + "\n".join(f"| {one} | {other} |" for one, other in (text["pieces"], (text["data"], text[now["source"]]), text["you"])) + "\n")
    said, problems = [words(text, name, things) for name, things in lines.items() if things], trip.wrong()
    nothing = text["nothing"].partition(". ")[2] if trip.by_hand else text["nothing"]  # what somebody changed in Production is not like Tests, and a note says it
    print("\n".join(f"- {line}" for line in (said or [nothing] * (not problems)) + [text["live"]] * ("live" in tests.state)
                    + [text["here"].format("", f" {text['and']} ".join(HERE[part][now["language"] if now["language"] in PLAN else "en"] for part in HERE if part in tests.state))] * bool({*HERE} & {*tests.state})) + "\n")
    print_notes(trip, new)
    if problems:
        print("\n".join(f"FIX: {problem}" for problem in problems))
    elif said:
        print("The plan is ready. Nothing has been changed yet.\nNext: copy to the person the table and the lines above word for word, tell them what the notes say, and ask if you do it.")
    return not problems


def print_notes(trip, new):
    """What the person has to know before their yes, and that the pieces do not say."""
    tests, project, plan, state = trip.tests, trip.project, trip.project.plan, trip.project.state
    if "deploying" in state:
        print("NOTE: the last deploy did not finish. The same order goes on from where it was: if they already said yes to it, it needs no other one.")
    if trip.waiting:
        print(f"NOTE: this is written in the plan of Tests, and nobody has said yes to it there, so it does not travel: {'; '.join(PARTS[part] for part in trip.waiting)}.")
    for kind in trip.there:
        if tests.touched(kind) and build.mark(tests.files(kind)) != tests.sent(kind):
            print(f"NOTE: the files of {tests.name(kind)} on this computer have a change that is not in Fabric yet, so it does not travel. Its step puts it there, in Tests: {tests.files(kind)}")
    for kind, (now, mine) in trip.there.items():
        if mine and not now and tests.type(kind) in build.FILES:
            print(f"NOTE: Fabric did not let this guide read {tests.name(kind)} in Tests. Production gets the one that the plan says: if somebody changed it by hand, that does not travel.")
    for kind, (now, _) in trip.seen.items():
        if now and (what := of_tests(kind, now[1], trip.signs, project)):
            print(f"WARNING: {project.name(kind)}, in Production, has something of Tests inside: {', '.join(what)}. This deploy writes it again, with what is of Production.")
    for kind in trip.by_hand:
        print(f"{'NOTE' if project.replace or kind not in trip.changes else 'ASK'}: {project.name(kind)} was changed in Production after the last deploy. "
              + ("This one does not write it, so it stays like that, and not like the one of Tests. To have it like the one of Tests: plan and deploy with --replace." if kind not in trip.changes else "It is written again, as in Tests. A copy of how it is now is saved first." if project.replace
                 else "This one writes it again. To keep that change, it has to be made in Tests too. Then, or if it can go: deploy with --replace, which saves first a copy of how it is now.") + f" It is here: {project.link(kind)}")
    if trip.texts and not new:
        their_texts(trip)
    before, after = roles_of(state), roles_of(plan)
    for name in {**before, **after} if not new else ():
        if before.get(name) != after.get(name):
            print(f"WARNING: what the role {name} lets people see changes in Production too. Before: {before.get(name, 'there was no such role')}. After: "
                  + (after.get(name) or ("there is no such role, and its people see nothing" if after else "there are no roles, and whoever can open the report sees everything")) + ".")
    if trip.incremental and plan["source"] != "file" and (new or trip.loads_again()):
        print(f"WARNING: Production {'reads the source from its beginning' if new else 'loads everything again, and the rows that the source does not keep any more are lost there'}. ASK if the source still has all the old rows of: {', '.join(plan['tables'])}.")
    if dated := versions(tests) if new or trip.first else []:
        print(f"WARNING: {', '.join(dated)} keeps every version of its rows, with the date when each one arrived. In Production, all of them arrive today: what is seen by those dates is not the same as in Tests.")
    if (new or trip.data) and not trip.incremental and plan["source"] == "file" and not loaded(tests):
        print("NOTE: the files that there are now on this computer are not the ones that Tests loaded. Production loads the ones of now. To look at them before: in Tests, its steps again, from bronze.")
    if "incremental" in state and not trip.first and plan["source"] == "file" and (more := apart(loaded(tests), loaded(project) | {name: {mark: name} for name, mark in files_of(plan).items() if name not in state["sources"]})):  # the first file of a new table goes with it
        print(f"NOTE: Tests has loaded files that Production has not: {', '.join(more)}. The files do not travel any more: each workspace has its own. To have them in Production too, load them there, with the new-data guide.")
    for name in [project.name(kind) for kind in RUN_ALONE if kind in trip.gone and kind in state["items"]]:
        print(f"NOTE: somebody deleted {name} in Production. ASK them to look first in the recycle bin of the workspace {plan['workspace']}: it is there for a few days, and Restore brings it back with its schedule and its email. The one that deploy makes is new, and has neither.")
    for one, what, then in ((tests, "Tests", "A schedule does not travel: it is set in Production, and then the one of Tests is taken away. With the two, Fabric does the same work twice"),
                            *[(project, "Production", "Choose another moment to take the change")] * bool(trip.changes)):
        if there := schedules(one):
            print(f"NOTE: this runs by itself in {what}: {there}. {then}.")
    if not new and trip.changes:
        print("NOTE: a version of Tests, saved before with /fabric-starter:save-versions, is the way back. And it is better to do it when nobody is looking at the report of Production: until deploy ends, its numbers can be missing.")


def roles_of(plan):
    """What each role lets people see, in words."""
    return {role["name"]: (f"only {role['column']} = {', '.join(map(str, role['values']))}" if role["column"] else "everything") + (f", without {', '.join(role['hide'])}" if role["hide"] else "") for role in definitions.rules_in_model(plan).get("roles", [])}


def schedules(project):
    """What runs by itself in a workspace, and when, in words. Nothing if there is no schedule, or if its piece was deleted there."""
    found = {kind: caught(lambda kind=kind: care.schedules(project, kind)[1]) for kind in RUN_ALONE if kind in project.state["items"]}
    if problem := next((one for one in found.values() if isinstance(one, SystemExit) and "Fabric answered 404" not in str(one)), None):
        raise problem
    return "; ".join(f"{project.name(kind)}, {care.said(one)}" for kind, there in found.items() if not isinstance(there, SystemExit) for one in there)


def look(folder):
    """How the two workspaces are, and what has changed in Tests since the last deploy. It changes nothing."""
    tests, project = pair(folder)
    for name, one in (("TESTS", tests), ("PRODUCTION", project)):
        if one:
            totals, alone = asked(one) if "model" in one.state["done"] else {}, schedules(one)
            print("\n".join([f"{name}: the workspace {one.plan['workspace']}. Its folder: {one.folder}", f"  built: {', '.join(one.state['done']) or 'nothing yet'}" + (f". The last deploy ended at {moment(one.state['deployed'])}" if "deployed" in one.state else ""),
                             *([f"  its model did not say its totals. {str(totals).removeprefix('STOPPED: ').splitlines()[0]}"] if isinstance(totals, SystemExit) else [f"  {total}: {shown(value)}" for total, value in totals.items()]),
                             *([f"  it runs by itself: {alone}"] if alone else [])]) + "\n")
    if not project:
        return print(f"PRODUCTION: there is none yet. ASK which workspace it goes to. {CREATE}\nNext: draft, with its name")
    if "workspace_id" not in tests.state:
        return print("NOTE: " + ALONE.format(folder=tests.folder))
    trip = Trip(tests, project)
    if problems := trip.wrong():
        return print("\n".join(f"FIX: {problem}" for problem in problems))
    changes = called({**trip.changes, **trip.texts}, project.plan | {"language": "en"})
    print("Tests has changes that Production has not: " + ", ".join(changes) if changes else "The files are not the ones that Production has" if trip.data else "Tests has no changes that Production has not" if trip.by_hand else "Each piece of Production is like the one of Tests")
    for kind in trip.by_hand:
        print(f"NOTE: {project.name(kind)} was changed in Production after the last deploy, so it is not like the one of Tests. plan says what happens with that change. It is here: {project.link(kind)}")
    show(next_step="plan. It says what goes to Production" if changes or trip.data else "nothing. To look at Production piece by piece, and total by total: compare")


# ---------------------------------------------------------------- the trip

def deploy(folder, replace):
    """Production gets what there is in Tests. It is the same order the first time, the others and after a cut: it looks at what there is, and does only what is missing."""
    tests, project = both(folder)
    with incremental.one_at_a_time(tests, "deploy"), build.deploying(project, replace) as given:
        project.recover()
        trip, state = Trip(tests, project, replace), project.state
        if problems := trip.wrong():
            stop("the plan is not ready, and nothing was changed.\n" + "\n".join(f"FIX: {problem}" for problem in problems))
        project.ask_first({kind: trip.seen[kind] for kind in trip.changes if kind in trip.seen})
        if {*RUN_ALONE} & {*trip.changes} or trip.loads_again():  # it stays when the piece is written again, and goes with the piece if it has to be made anew
            state.setdefault("alone", schedules(project))
        if anew := [kind for kind in RUN_ALONE if kind in trip.gone and kind in state["items"]]:  # somebody deleted it there, and its schedule went with it: nobody can ask Fabric for it any more
            state["anew"] = [*dict.fromkeys(state.get("anew", []) + anew)]
        definitions.write(project.folder / "plan.json", project.plan)
        if "report" in trip.changes and trip.seen["report"][0] and not project.reads_its_model("report", trip.seen["report"][0]):
            state.get("in_fabric", {}).pop("report", None)  # somebody gave it another model, and that is not seen in its files. Without this mark it is written again, and a copy is kept
        if {"model", "report"} & {*trip.gone}:
            state.pop("deployed", None)  # another report, or another model behind it: nobody else sees it until it is shared again. What goes after the first deploy is said again
        for kind in {*trip.gone} & {*texts_of(state)}:  # if this is cut after making it again, the next deploy sees that its description is missing
            del state["rules"]["describe"]["items"][kind]
        project.save()
        whole = build.STEPS if project.plan["load"] != "notebook" or not trip.incremental else build.STEPS[:-1]  # then the pipeline is only made once, by the new-data guide: it takes some minutes less
        if "incremental" not in state:
            steps(trip, given, *whole)
        if trip.incremental:
            loads(trip, given)
            steps(trip, given, "gold", "model", "report")
        if "care_notebook" in trip.changes or "caring" in state:
            given |= {kind: files for kind, files in trip.given.items() if kind == "care_notebook"}
            care.apply(project.folder)
            trip.wrote("care_notebook")
        describe(trip)
        in_time(90)
        incremental.check_model(project)  # the report shows what has been loaded now
        if not is_right(tests, project):
            stop("Production is built, but this guide cannot say yet that it is right: the lines above say why.")
        now = schedules(project) if state.get("alone") or "anew" in state else ""
        for name in [project.name(kind) for kind in state.pop("anew", []) if f"{project.name(kind)}," not in now]:
            print(f"WARNING: somebody had deleted {name} in Production, and the one that is there now is new: it does not run by itself. If it had a schedule, set it again, with the table-care guide (/fabric-starter:table-care) "
                  "and the folder of Production, and the email that says that a load failed.")
        if lost := [one for one in state.pop("alone", "").split("; ") if one and f"{one.partition(',')[0]}," not in now]:
            print(f"WARNING: this ran by itself in Production before this deploy, and it does not any more: {'; '.join(lost)}. A schedule is lost if its piece was deleted and made again, or if somebody took it away. "
                  "Set it again, with the table-care guide (/fabric-starter:table-care) and the folder of Production, and the email that says that a load failed.")
        then = "" if "deployed" in state else what_next(tests, project)  # before it is written down: if this is cut, the next deploy says it
        state["deployed"] = time.time()
        project.save()
    show(open_it=project.link("report"))
    if then:
        print(then)


def steps(trip, given, *names):
    """The steps of these that Production needs: its piece is another one in Tests, or what it is made with has changed, or an earlier deploy left it in the middle."""
    project, state = trip.project, trip.project.state
    for name in names:
        kind = None if name == "bronze" and project.plan["load"] == "copy" else build.item_of(project.plan, name)  # with a copy, the pipeline is of its own step
        mine = not (trip.first and kind in OF_LOADS)  # if not, this is only the usual one, and the new-data guide writes it again just after
        if (mine and kind in trip.changes or name not in state["done"] or name in state.get("old", []) or project.of_another_plan(name)
                or (state.get("running") or {}).get("step") == name or name == "bronze" and trip.data):
            if mine and kind in trip.given:
                given[kind] = trip.given[kind]
            build.step(project, name)
            if name == "model" and "deployed" in state:  # its connection and the people of its roles stay, but if the model had to be made anew they do not
                print(f"NOTE: {project.name(kind)} was written again. If Production is shared already, look that it still reads with the identity of its workspace: if not, the others see no data. "
                      "The data-rules guide (/fabric-starter:data-rules), with the folder of Production, says how it reads now.", flush=True)
            if name == "bronze":
                state["files"] = files_of(project.plan)
            trip.wrote(*[kind] * mine)


def loads(trip, given):
    """What the new-data guide has in Tests: its notebooks and its pipeline, the files that arrived there after the first ones, and their load. The files, only the first time: from then on,
    each workspace has its own."""
    tests, project, state = trip.tests, trip.project, trip.project.state
    given |= {kind: now[1] for kind, (now, _) in trip.there.items() if now and (kind == "silver_notebook" or kind in OF_LOADS and kind in trip.given)}  # the silver of Tests has inside the totals of the day when it was written
    waits = lambda: "first_load" in state or "bringing" in state and any(not batch["loaded"] for batches in state.get("batches", {}).values() for batch in batches)
    if "loading" in state:  # an earlier command left it in Fabric
        incremental.load(project, False)
    if trip.loads_again():
        if "incremental" not in state:
            state["bringing"] = True
            project.save()
        incremental.apply(project.folder)
        trip.wrote(*[kind for kind in OF_LOADS if kind != "pipeline" or kind in state["items"]])
    for name, batches in tests.state.get("batches", {}).items() if "bringing" in state else ():
        here = [batch for batch in state["batches"][name] if not batch.get("left")]
        for batch in [batch for batch in batches if batch["loaded"]][len(here):]:
            if project.plan["incremental"]["tables"][name]["bronze"] == "overwrite" and waits():  # of several files that wait, this bronze only takes the last one
                incremental.load(project, False)
            in_time(60)
            incremental.arrive(project.folder, name, str(tests.folder / "batches" / batch["file"]), None)
            state["batches"][name][-1]["from"] = batch.get("from")  # the name that the person knows
            project.save()
    if "pipeline" not in state["done"]:
        build.step(project, "pipeline")  # it ends with the load
        trip.wrote("pipeline")
    elif waits():
        incremental.load(project, False)
    if state.pop("bringing", None):
        project.save()


def their_texts(trip):
    """The description that each piece of Production has now, {kind: text}, and which of the ones that this trip changes are of somebody who wrote them there. It says them."""
    project = trip.project
    there, mine = govern.descriptions_there(project), texts_of(project.state)
    theirs = [kind for kind, text in trip.texts.items() if there.get(kind, text) not in ("", text, mine.get(kind, ""))]
    for kind in theirs:
        print(f"NOTE: {project.name(kind)} has another description, which somebody wrote in Production. "
              + ("The one of Tests is written over it. A copy of how it is now is saved first." if project.replace else "It stays. To have the one of Tests: plan and deploy with --replace.") + f" It is here: {project.link(kind)}")
    return there, theirs


def describe(trip):
    """The descriptions of the pieces, which are not in their files. One that somebody wrote in Production stays, unless they said yes to writing over it: then a copy is saved first."""
    project, state = trip.project, trip.project.state
    there, theirs = their_texts(trip) if trip.texts else ({}, [])
    for kind, text in trip.texts.items():
        if kind in theirs:
            if not project.replace:
                continue
            project.keep_copy(kind, {"description.txt": there[kind].encode("utf-8")}, f"{project.name(kind)} had another description in Production.")
        if kind in state["items"] and there.get(kind) != text:  # Fabric can take a moment to list one that is new
            api("fabric", project.item(kind), {"description": text}, method="patch")
        state.setdefault("rules", {}).setdefault("describe", {}).setdefault("items", {})[kind] = text
        project.save()


def what_next(tests, project):
    """What goes after the first deploy, in its order. Almost all of it can only be done by the person."""
    there = schedules(tests)
    return ("\nNEXT, one thing at a time and in this order. Until the first one is done, nobody else sees the report of Production:\n"
            "  1. Who sees it: the five steps of share, with the data-rules guide (/fabric-starter:data-rules) and the folder of Production. The identity of the workspace of Tests is of no use there: each workspace has its own.\n"
            "  2. The badge and the contact, if they put them in Tests: they do not travel.\n"
            "  3. The schedule of Production, with the table-care guide (/fabric-starter:table-care) and its folder" + (f". And the one of Tests is taken away: {there}" if there else "") + ". With it, the email that says that a load failed: it is set pipeline by pipeline.\n"
            "  4. " + ("From today, each new file is loaded in Production, with the new-data guide (/fabric-starter:new-data) and its folder." if "batches" in project.state
                        else "A new version of a file comes with deploy: first it is loaded in Tests, and looked at." if project.plan["source"] == "file" else "New data comes with its schedule, or with its pipeline: there is nothing to upload.") + "\n"
            f"  5. The new link: {project.link('report')}. Somebody opens it with their own account, and only then they stop sharing the one of Tests.")


# ---------------------------------------------------------------- if Production is right

def compare(folder):
    """Production next to Tests, whenever they want to know it. It changes nothing."""
    tests, project = both(folder)
    if "report" not in project.state["done"]:
        stop(f"Production is not built yet, so there is nothing to compare. Nothing was changed. Do first plan and, with their yes, deploy. Its folder is {project.folder}")
    return is_right(tests, project)


def is_right(tests, project):
    """If each piece of Production looks at what is of Production, and if its totals are the ones that they have to be."""
    own = reads_its_own(tests, project)
    return same_totals(tests, project) and own


def reads_its_own(tests, project):
    """What each piece of Production has inside now, in Fabric: what it needs of its own workspace, and nothing of the one of Tests. With the same files the totals are the same, also when
    Production reads the data of Tests: only this tells one thing from the other."""
    kinds, good = [kind for kind in PIECES if kind in project.state["items"] and project.type(kind) in build.FILES], True
    print("Looking at what each piece of Production has inside. It takes about half a minute...", flush=True)
    signs, shortcuts, *found = together(functools.partial(signs_of, tests, project), lambda: caught(lambda: connections.pages(f"{project.item('lakehouse')}/shortcuts")), *[functools.partial(project.in_fabric, kind) for kind in kinds])
    print("\nWHERE PRODUCTION READS FROM, piece by piece")
    for kind, now in zip(kinds, found):
        looks_at, wrong = LOOKS_AT.get(kind, "it finds its lakehouse by its name, in its own workspace"), now and of_tests(kind, now[1], signs, project)
        if now and not wrong and finds_its_own(kind, now[1], project):
            print(f"  {project.name(kind)}: {looks_at}. It has nothing of Tests inside. Match: yes")
            continue
        good = False
        print(f"  {project.name(kind)}: " + ("Fabric did not let this guide read it, so nobody knows" if not now else f"it has something of Tests inside: {', '.join(wrong)}. Match: NO, something is wrong" if wrong
                                            else f"nothing in it says that {looks_at}. Match: NO, something is wrong") + f". It is here: {project.link(kind)}")
    if any(written in origin_of(project) for written in signs):
        print("  NOTE: the data come from a table that is in the workspace of Tests. They are born there, and this project did not make it. But if one day Tests is deleted, Production stops loading.")
    linked = [f"{one['path'].strip('/')}/{one['name']}" for one in shortcuts if (one["target"].get("oneLake") or {}).get("workspaceId") == tests.state["workspace_id"]] if isinstance(shortcuts, list) else []
    if linked:
        print(f"  {project.name('lakehouse')}: this is not in it, but in Tests, and Production reads it there through a shortcut: {', '.join(linked)}. Match: NO, something is wrong. "
              f"This guide did not make it, and deploy does not touch it. ASK them what it is for, and to delete it there: {project.link('lakehouse')}")
    elif isinstance(shortcuts, SystemExit):
        print("  NOTE: Fabric did not say if the lakehouse of Production has shortcuts to the data of Tests.")
    print("Do deploy again: it writes the pieces that are not right. If there is one that it could not read, do compare again in a minute." if not good
          else "When that shortcut is not there, do compare again." if linked else "No piece of Production reads the data of Tests.")
    return good and not linked


def asked(project):
    """The totals that the model of a project says now, which are the ones of its report: None for one that is empty, which does not come in its answer. An error instead, if it does not answer."""
    names = [measure["name"] for measure in project.plan["gold"]["measures"]]
    query = "EVALUATE ROW(" + ", ".join(f'"m{number}", [{name}]' for number, name in enumerate(names)) + ")"
    answer = caught(lambda: api("powerbi", f"groups/{project.state['workspace_id']}/datasets/{project.state['items'].get('model')}/executeQueries", {"queries": [{"query": query}]}))
    return answer if isinstance(answer, SystemExit) else {name: answer["results"][0]["tables"][0]["rows"][0].get(f"[m{number}]") for number, name in enumerate(names)}


def shown(total):
    """A total, as it is said. One that has nothing to add up is empty."""
    return "empty" if total is None else round(total, 2)


def name_of(origin):
    """The name of a file of the person, without its folder and, if it is an Excel one, without its sheet."""
    return pathlib.Path(origin.partition("#")[0]).name


def loaded(project):
    """The files that a workspace has loaded, {table: {the mark of each one: its name}}. None if the data do not come from files, or if nobody knows which ones."""
    plan, state = project.plan, project.state
    if plan["source"] != "file":
        return None
    if "batches" in state:
        return {name: {batch["sha"]: name_of(batch.get("from") or spec["from"]) for batch in state["batches"].get(name, []) if batch.get("loaded")} for name, spec in plan["tables"].items()}
    marks = state.get("files")
    if not marks:  # Tests, with the steps of always, does not write it down. They are the files of now if they add up to what it has
        with contextlib.suppress(SourceError):
            marks = all(build.equal(total, state.get("totals", {}).get(name)) for name, total in sources.totals(plan).items()) and files_of(plan)
    return {name: {mark: name_of(plan["tables"][name]["from"])} for name, mark in marks.items()} if marks else None


def waiting(project):
    """The files that arrived in a workspace and that nobody has seen loaded from here. If it loads by itself, they can be in its totals already."""
    return [name_of(batch.get("from") or project.plan["tables"][name]["from"]) for name, batches in project.state.get("batches", {}).items() for batch in batches if not batch.get("loaded") and not batch.get("left")]


def apart(one, other):
    """The names of the files that a workspace has loaded and the other one has not. Nothing if nobody knows it."""
    return [name for table, marks in one.items() for mark, name in marks.items() if mark not in other.get(table, {})] if one and other else []


def versions(project):
    """The tables that keep every version of their rows, with the date when each one arrived, and that have got something after the first load."""
    plan = project.plan
    return [name for name, choice in plan.get("incremental", {}).get("tables", {}).items() if choice["silver"] == "history" and (plan["source"] != "file" or len(project.state.get("batches", {}).get(name, [])) > 1)]


def same_totals(tests, project):
    """Total by total. With the same files, they have to be the same. When there is a reason for another number it says which one, and it looks if Production is what its own files add up to."""
    print("\nTHE TOTALS, as each report shows them now", flush=True)
    there, here = together(functools.partial(asked, tests), functools.partial(asked, project))
    for name, answer in (("Tests", there), ("Production", here)):
        if isinstance(answer, SystemExit):
            step = tests.following()[0] if name == "Tests" else None
            print(f"The model of {name} did not say its totals, so nobody knows if they are the same. " + (f"Tests is in the middle of a change: its step {step} is missing. Finish it, and do this again." if step
                                                                                                           else f"Do this again in a minute. {str(answer).removeprefix('STOPPED: ').splitlines()[0]}"))
            return False
    plan, state, reasons, good, files = project.plan, project.state, [], True, {"Tests": loaded(tests), "Production": loaded(project)}
    for one, other in (("Production", "Tests"), ("Tests", "Production")):
        if names := apart(files[one], files[other]):
            what, them = ("one file", "that file") if len(names) == 1 else (f"{len(names)} files", "those files")
            reasons.append(f"{one} has {what} more: {', '.join(names)}. The totals are not the same, and that is right. To compare them, load {them} in {other} too")
    for name, one in (("Tests", tests), ("Production", project)):
        if arrived := waiting(one):
            reasons.append(f"NOTE: {', '.join(arrived)} arrived in {name}, and this computer has not seen its load. If {name} loads by itself, it can be in its totals already. To know it: run, with the new-data guide (/fabric-starter:new-data) and its folder")
    if plan["source"] != "file":
        reasons.append("NOTE: each workspace reads the source when it loads. If something changed there between the two loads, the totals are not the same, and that is not a failure. To compare them, load both now")
    elif not files["Tests"]:
        reasons.append("NOTE: Tests has not loaded the files that there are now on this computer. To compare the two, do its steps again, from bronze, and then deploy")
    if any(build.made_of(tests.plan, step) != build.made_of(plan, step) for step in ("silver", "gold")):
        reasons.append("NOTE: Tests has changed after the last deploy, and Production has not. The plan says what would go there")
    if dated := versions(project):
        reasons.append(f"NOTE: {', '.join(dated)} keeps every version of its rows, with the date when each one arrived, and in Production those dates are others. If it is because of that, it is not a failure")
    same = {name: build.equal(there[name], here[name]) for name in there if name in here}
    for name in {**there, **here}:
        if name not in same:
            print(f"{name}: only in {'Tests. It goes to Production with the next deploy' if name in there else 'Production. The next deploy takes it away: it is not in Tests any more'}")
        elif same[name] or not reasons:
            build.compare(name, {"Tests": there[name], "Production": here[name]})
            good &= same[name]
        else:
            print(f"{name}: {shown(there[name])} in Tests, {shown(here[name])} in Production")
    if all(same.values()) or not reasons:
        if not good:
            print("With the same files, they have to be the same. If somebody changed something in Tests after the last deploy, look says what. If not, deploy looks at everything again")
        return good
    print("\n".join(reasons))
    own = None if waiting(project) else incremental.expected(project) if "incremental" in state else sources.totals(plan) if plan["source"] == "file" and files_of(plan) == state.get("files") else None
    wrong = [name for name, total in (own or {}).items() if not build.equal(here[name], total)]
    born = incremental.expected(tests) if wrong and "incremental" in tests.plan else None  # the same question, in Tests
    by_hand = [name for name in wrong if name in (born or {}) and name in there and not build.equal(there[name], born[name])]
    for name in [name for name in own or {} if name not in by_hand]:
        build.compare(f"{name}, in Production", {"its report": here[name], "its own files, worked out here without Fabric": own[name]})
    if by_hand:
        print(f"NOTE: {', '.join(by_hand)}: the report of Tests does not say what its own files add up to either. If somebody changed by hand how it is worked out, that is why, and this guide cannot know what it has to be in Production")
    return good and wrong == by_hand


def main(*commands):
    """commands: the ones that a launcher has. deploy is only in its own, which is not one of the commands that Claude can run without asking."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parsers = parser.add_subparsers(dest="command", required=True)
    for name in commands:
        parsers.add_parser(name).add_argument("folder")
    if "draft" in commands:
        parsers.choices["draft"].add_argument("--production", required=True)
        parsers.choices["draft"].add_argument("--to")
    for name in {"plan", "deploy"} & set(commands):
        parsers.choices[name].add_argument("--replace", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "draft":
            draft(args.folder, args.production, args.to)
        elif args.command == "deploy":
            deploy(args.folder, args.replace)
        elif args.command == "look":
            look(args.folder)
        else:
            sys.exit(not (plan(args.folder, args.replace) if args.command == "plan" else compare(args.folder)))
    except SourceError as error:
        stop(str(error))


if __name__ == "__main__":
    speak()
    main("look", "draft", "plan", "compare")
