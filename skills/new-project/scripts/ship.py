"""From Tests to Production: the same project in another workspace, with its own pieces and its own data.

Production is another folder, beside the one of Tests, with the same plan.json for another workspace: its copy_of says of which project it is. Nothing is copied from one workspace to the
other. deploy builds there what there is in Tests, with the steps of always, so each piece is born with the ids of Production. What the person changed by hand in Tests travels too, with
those ids. What does not travel: the data, which come in again, who can see them, the people of each role, the schedules and the live data.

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
import tempfile
import time
import urllib.parse

import build
import care
import definitions
import incremental
import sources
from fabric import api, caught, in_time, show, speak, stop, time_left, together
from sources import SourceError

FOLDER = {"en": "production", "es": "producción"}
PARTS = ("rules", "incremental", "care")  # what the other guides add to a plan. state.json has each one as it is in Fabric
PIECES = {  # as a person calls them, and in the order in which they are named
    "lakehouse": {"en": "the lakehouse", "es": "el lakehouse"}, "destination": {"en": "the {}", "es": "{}"},
    "copy_job": {"en": "the copy job", "es": "el Copy job"}, "dataflow": {"en": "the dataflow", "es": "el dataflow"},
    "bronze_notebook": {"en": "the bronze notebook", "es": "el cuaderno de bronze"}, "silver_notebook": {"en": "the silver notebook", "es": "el cuaderno de silver"},
    "gold_notebook": {"en": "the gold notebook", "es": "el cuaderno de gold"}, "model": {"en": "the model", "es": "el modelo"}, "report": {"en": "the report", "es": "el informe"},
    "pipeline": {"en": "the pipeline", "es": "el pipeline"}, "care_notebook": {"en": "the notebook that looks after the tables", "es": "el cuaderno que cuida las tablas"},
}
OWN = {"model": ("workspace", "place"), "report": ("model",), "pipeline": ("bronze_notebook", "copy_job", "dataflow", "silver_notebook", "gold_notebook"), "gold_notebook": ("address",)}  # what each piece has inside, to find the others
SAID = {"model": "it reads the gold table of Production", "report": "it reads the model of Production", "pipeline": "it starts the notebooks of Production"}
OF_LOADS = ("bronze_notebook", "silver_notebook", "gold_notebook", "pipeline")  # in a project that loads only what is new, the new-data guide writes them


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
        stop(f"there is no copy in Production of {tests.folder} yet. Nothing was changed. ASK which workspace it goes to: they create it in Fabric, empty, and say its name. Then, draft.")
    return tests, project


def mark_of(file):
    """The mark of a file of the person, as the new-data guide writes it down. None if the file is not there any more."""
    return hashlib.sha256(sources.read(file)["content"]).hexdigest()[:12] if sources.exists(file) else None


def draft(folder, workspace, to):
    """The folder of Production, with its plan.json. The person has created the workspace before."""
    tests, project = pair(folder)
    if project and (project.folder / "state.json").exists():
        stop(f"{tests.folder} already has its copy in Production, in {project.folder}, for the workspace {project.plan['workspace']}. Nothing was changed. To take a change there: plan, and then deploy.")
    if "workspace_id" not in tests.state:
        stop("nothing of this project is in Fabric yet. Nothing was changed. Build it first in its own workspace, with the new-project guide (/fabric-starter:new-project), and look at it.")
    name, plan, here = build.workspace_name(workspace), dict(tests.plan), tests.folder.resolve()
    if name.lower() == plan["workspace"].lower():
        stop(f"{name} is the workspace of Tests. Nothing was changed. Production needs another one: ASK them to create it in Fabric, empty, and to say its name.")
    if plan["destination"]["existing"] and not to:
        stop(f"in Tests, the result goes to {plan['destination']['existing']}, which was already there. Both workspaces would write to the same place. Nothing was changed. ASK where the one of Production goes: "
             "a new one, made for it (--to warehouse, or --to sqldatabase), its own lakehouse (--to lakehouse), or one that is already in the workspace of Production (--to \"Name.Warehouse\").")
    if to:
        plan["destination"] = build.destination(to)
    plan["names"] = {kind: one for kind, one in plan["names"].items() if kind != "destination" or build.is_new(plan)}
    if build.is_new(plan):
        plan["names"].setdefault("destination", f"{sources.safe_name(plan['project'])}_{'warehouse' if plan['destination']['type'] == 'Warehouse' else 'database'}")
    place = project.folder if project else here.with_name(f"{here.name} - {FOLDER[plan['language']]}")
    if place.exists() and not project:
        stop(f"{place} already exists, and it is not the copy of this project. Nothing was changed. ASK them what it is, and to give it another name.")
    if not (number := build.check(name)):
        sys.exit(1)
    if number == tests.state["workspace_id"]:
        stop(f"{name} is the workspace of Tests. Nothing was changed. Production needs another one: ASK them to create it in Fabric, empty, and to say its name.")
    there = build.inside(f"{name}.Workspace")
    if taken := [f"{one}.{build.KINDS[kind] or plan['destination']['type']}" for kind, one in plan["names"].items() if f"{one}.{build.KINDS[kind] or plan['destination']['type']}" in there]:
        stop(f"{name} already has pieces with the names of this project: {', '.join(taken)}. Nothing was changed. Production needs a workspace without them. ASK them to create an empty one, and to say its name.")
    if there:
        print(f"NOTE: {name} is not empty: it has {len(there)} pieces that are not of this project. Nobody touches them. An empty one is better: who enters a workspace sees everything in it.")
    definitions.write(place / "plan.json", plan | {"workspace": name, "copy_of": f"../{here.name}"})
    show(folder_of_Production=place, next_step="plan: it says what is created there. Nothing is in Fabric yet")


# ---------------------------------------------------------------- what has to travel

def aim(tests, project):
    """Give the two projects, in memory, the plan of what Tests has in Fabric. What another guide has only written in plan.json, and nobody has said yes to it, does not travel. Production keeps
    its workspace and the place of its result. It returns the parts that wait for a yes."""
    waiting = [part for part in PARTS if tests.plan.get(part) and (tests.rules_wait() if part == "rules" else tests.plan[part] != tests.state.get(part))]
    built = {part: tests.state[part] for part in PARTS if part in tests.state and (part != "care" or "care_notebook" in tests.state["items"])}
    tests.plan = {part: about for part, about in tests.plan.items() if part not in ("live", *PARTS)} | built
    names = {kind: name for kind, name in tests.plan["names"].items() if kind != "destination"} | {kind: name for kind, name in project.plan["names"].items() if kind == "destination"}
    tables = dict(tests.plan["tables"])
    for name, batches in tests.state.get("batches", {}).items():  # the first file of Tests: the one that they had can have changed since then
        if mark_of(tables[name]["from"]) != batches[0]["sha"] and (first := tests.folder / "batches" / batches[0]["file"]).exists():
            tables[name] = tables[name] | {"from": str(first.resolve())}
    project.plan = tests.plan | {part: project.plan[part] for part in ("workspace", "copy_of", "destination")} | {"names": names, "tables": tables}
    if "care" in built:  # the tables of the live data stay in Tests
        project.plan["care"] = built["care"] | {"tables": {name: one for name, one in built["care"]["tables"].items() if name in care.tables_of(project)}}
    return waiting


def brings(plan):
    """What bronze is made with: where its data come from and, if they are files of this computer, what each one has inside."""
    files = {name: mark_of(spec["from"]) for name, spec in plan["tables"].items()} if plan["source"] == "file" else {}
    tables = {name: {field: about for field, about in spec.items() if field != "from" or not files} for name, spec in plan["tables"].items()}
    return {"plan": hashlib.sha256(json.dumps([plan["load"], plan.get("connection"), plan.get("second_connection"), tables], sort_keys=True).encode("utf-8")).hexdigest(), "files": files}


class Trip:
    """What there is in the two workspaces, and what has to go from one to the other. It only asks: nothing changes in Fabric nor in the folders.
    given: the pieces that the person changed by hand in Tests, with their files. changes: what deploy writes in Production, {kind: if it is new}. first: Production does not load only what
    is new yet, and Tests does. wrong: what has to be put right before."""

    def __init__(self, tests, project):
        self.tests, self.project, self.before = tests, project, project.plan
        self.waiting, state = aim(tests, project), project.state
        if "workspace" not in state:  # nothing of it is in Fabric: the names that it is going to have, only to ask for them
            state |= {"workspace": project.plan["workspace"], "names": project.plan["names"]}
        self.first = "incremental" in project.plan and ("incremental" not in state or "bringing" in state)
        print("Looking at the pieces of the two workspaces. It takes about one minute...", flush=True)
        kinds = [kind for kind in PIECES if kind in project.plan["names"] or kind in state["items"]]
        self.there, self.seen = together(lambda: tests.look_at([kind for kind in PIECES if kind in tests.state["items"] and tests.type(kind) in build.FILES]), lambda: project.look_at(kinds))
        self.given = {kind: now[1] for kind, (now, _) in self.there.items() if now and tests.changed_by_hand(kind, now)}
        gone = [kind for kind in kinds if not self.seen[kind][1]]
        if "lakehouse" in gone and "lakehouse" in state["items"]:
            stop(f"the lakehouse of Production, {project.name('lakehouse')}, is not in Fabric any more, and its data was in it. Nothing was changed. If they deleted it, delete the rest too, with the remove command and the folder of Production, "
                 "and then deploy builds it again.")
        self.data = "incremental" not in project.plan and state.get("brought") != (now := brings(project.plan)) and None not in now["files"].values()
        self.changes = {kind: kind in gone for kind in kinds if kind in gone or self.is_another(kind)} | ({"care_notebook": True} if "care" in project.plan and "care_notebook" not in kinds else {})
        if "pipeline" in kinds and any(kind in gone for kind in ("bronze_notebook", "copy_job", "dataflow", "silver_notebook", "gold_notebook")):
            self.changes.setdefault("pipeline", False)  # it has their ids inside
        if "report" in kinds and "report" not in gone and ("model" in gone or not project.reads_its_model("report", self.seen["report"][0])):
            self.changes["report"] = False

    def is_another(self, kind):
        """If what deploy would put in a piece is not what it has now."""
        project, state, step = self.project, self.project.state, {"copy_job": "bronze", "dataflow": "bronze"}.get(kind, kind.removesuffix("_notebook"))
        usual = self.first and kind in OF_LOADS  # the steps of always go first, and then the ones of new-data write it again
        if kind in ("lakehouse", "destination"):
            return False
        if kind == "care_notebook" and state["care"] != project.plan["care"]:
            return True
        if kind in self.given and not usual:
            return self.differs(kind, project.these(self.given[kind], self.tests.ids()))
        if kind in OF_LOADS and "incremental" in project.plan and not usual:
            return self.differs(kind, incremental.writers(project, pipeline=True)[kind])
        return kind in state.get("by_hand", []) and not usual or kind != "care_notebook" and (step not in state["done"] or project.of_another_plan(step))

    def differs(self, kind, writer):
        """If the files that a writer leaves are not the last ones that were uploaded."""
        with tempfile.TemporaryDirectory() as temporary:
            target = pathlib.Path(temporary)
            definitions.platform(target, build.KINDS[kind], self.project.name(kind))
            writer(target)
            return build.mark(target) != self.project.sent(kind)


# ---------------------------------------------------------------- the trip

def deploy(folder, replace):
    """Production gets what there is in Tests. It is the same order the first time, the others and after a cut: it looks at what there is, and does only what is missing."""
    tests, project = both(folder)
    with incremental.one_at_a_time(tests, "deploy"), build.deploying(project, replace) as given:
        trip, state = Trip(tests, project), project.state
        project.ask_first({kind: trip.seen[kind] for kind in trip.changes if kind in trip.seen})
        definitions.write(project.folder / "plan.json", project.plan)
        state["by_hand"] = sorted({*state.get("by_hand", []), *trip.given})
        given |= {kind: files for kind, files in trip.given.items() if not (trip.first and kind in OF_LOADS)}
        if "incremental" not in state:
            steps(trip, *build.STEPS)
        if "incremental" in project.plan:
            given |= trip.given
            loads(trip)
            steps(trip, "gold", "model", "report")
        if "care_notebook" in trip.changes or "caring" in state:
            care.apply(project.folder)
        in_time(60)
        build.refresh(f"groups/{state['workspace_id']}/datasets/{state['items']['model']}", lambda: time_left() < 45)  # so that the report shows what was loaded now
        if not is_right(tests, project):
            stop("Production is not as it has to be yet. Look at the lines above with NO, something is wrong.")
        state |= {"by_hand": sorted(trip.given), "deployed": time.time()}
        project.save()


def steps(trip, *names):
    """The steps of these that Production needs: what goes in its piece has changed, or what it is made with, or an earlier deploy left it in the middle."""
    project, state = trip.project, trip.project.state
    for name in names:
        kind = None if name == "bronze" and project.plan["load"] == "copy" else build.item_of(project.plan, name)  # with a copy, the pipeline is of its own step
        if kind in trip.changes or name not in state["done"] or name in state.get("old", []) or (state.get("running") or {}).get("step") == name or name == "bronze" and trip.data:
            build.step(project, name)
            trip.changes.pop(kind, None)
            if name == "bronze":
                state["brought"] = brings(project.plan)
                project.save()


def loads(trip):
    """What the new-data guide has in Tests: its notebooks and its pipeline, the files that arrived there, and their load. The files only the first time: from then on, each workspace has its own."""
    tests, project, state = trip.tests, trip.project, trip.project.state
    if "loading" in state:  # an earlier command left it in Fabric
        incremental.load(project, False)
    if trip.first or "applying" in state or state["incremental"] != project.plan["incremental"] or any(kind in trip.changes for kind in OF_LOADS if kind != "gold_notebook"):
        if trip.first:
            state["bringing"] = True
            project.save()
        incremental.apply(project.folder)
        for kind in OF_LOADS:
            trip.changes.pop(kind, None)
    waits = lambda: "first_load" in state or any(not batch["loaded"] for batches in state.get("batches", {}).values() for batch in batches)
    if "bringing" in state:
        for name, batches in tests.state.get("batches", {}).items():
            here = [batch for batch in state["batches"][name] if not batch.get("left")]
            for batch in [batch for batch in batches if batch["loaded"]][len(here):]:
                if project.plan["incremental"]["tables"][name]["bronze"] == "overwrite" and waits():  # of the files that wait, bronze would only take the last one
                    incremental.load(project, False)
                in_time(60)
                incremental.arrive(project.folder, name, str(tests.folder / "batches" / batch["file"]), None)
    if waits():
        incremental.load(project, False)
    state.pop("bringing", None)
    project.save()


# ---------------------------------------------------------------- if Production is right

def compare(folder):
    """Production next to Tests, whenever they want to know it. It changes nothing."""
    tests, project = both(folder)
    if not {"model", "report"} <= set(project.state["done"]):
        stop(f"Production is not built yet, so there is nothing to compare. Nothing was changed. Do first plan and, with their yes, deploy. Its folder is {project.folder}")
    return is_right(tests, project)


def is_right(tests, project):
    """If each piece of Production looks at what is of Production, and if its totals are the ones that they have to be."""
    own = reads_its_own(tests, project)
    return same_totals(tests, project) and own


def reads_its_own(tests, project):
    """What each piece of Production has inside now, in Fabric: the ids of its own workspace, and none of the one of Tests. With the same files the totals are the same, also when Production
    reads the data of Tests: only this tells one thing from the other."""
    kinds = [kind for kind in PIECES if kind in project.state["items"] and project.type(kind) in build.FILES]
    print("Looking at what each piece of Production has inside. It takes about half a minute...", flush=True)
    every, *found = together(lambda: caught(lambda: api("fabric", f"workspaces/{tests.state['workspace_id']}/items")["value"]), *[functools.partial(project.in_fabric, kind) for kind in kinds])
    theirs, mine, area = tests.ids(), project.ids(), tests.state["workspace"]
    marks = {number.lower(): what.removesuffix("_notebook") for what, number in theirs.items()} | {host: "the address of its data" for host in re.findall(r"//([^:;/]+)", theirs.get("address", "").lower())}
    marks |= {one["id"].lower(): one["displayName"] for one in ([] if isinstance(every, SystemExit) else every) if one["id"].lower() not in marks}  # also what the person made there by hand
    marks |= {mark: "its name" for name in (area.lower(), urllib.parse.quote(area).lower()) for mark in (f"//{name}@onelake", f"onelake.dfs.fabric.microsoft.com/{name}/", f"{name}.workspace/")}
    origin, right, unread = json.dumps(project.state.get("sources", {})).lower(), True, []
    print("\nWHERE PRODUCTION READS FROM, piece by piece")
    for kind, now in zip(kinds, found):
        text = b"".join(now[1].values()).decode("utf-8", "ignore").lower() if now else ""
        wrong = sorted({what for mark, what in marks.items() if mark in text and not (mark in origin and kind in ("bronze_notebook", "copy_job", "dataflow", "pipeline"))})
        needs = [what in mine and mine[what].lower() in text for what in OWN.get(kind, ()) if what in mine]
        if not now:
            unread.append(project.name(kind))
            print(f"  {project.name(kind)}: Fabric did not let this guide read it, so nobody knows. It is here: {project.link(kind)}")
        elif wrong or needs and not (any(needs) if kind == "pipeline" else all(needs)):
            right = False
            print(f"  {project.name(kind)}: " + (f"it has inside {', '.join(wrong)}, of the workspace of Tests" if wrong else f"it does not look at {SAID.get(kind, 'its own data')}") + f". Match: NO, something is wrong. It is here: {project.link(kind)}")
        else:
            print(f"  {project.name(kind)}: {SAID.get(kind, 'it finds its lakehouse by its name, in its own workspace')}, and nothing of Tests. Match: yes")
    if any(mark in origin for mark in marks):
        print("  NOTE: the data come from a table that is in the workspace of Tests. That is where they are born, and not something that this project made. But if Tests is deleted one day, Production stops loading.")
    print("No piece of Production reads the data of Tests." if right and not unread else f"{', '.join(unread)} could not be read. Do compare again in a minute." if right else "Production is not right: do deploy again. If it stops because somebody changed a piece there, it says what to do.")
    return right and not unread


def asked(project):
    """The totals that the model of a project says now, which are the ones of its report. An error instead, if it does not answer."""
    names = [measure["name"] for measure in project.plan["gold"]["measures"]]
    query = "EVALUATE ROW(" + ", ".join(f'"m{number}", [{name}]' for number, name in enumerate(names)) + ")"
    answer = caught(lambda: api("powerbi", f"groups/{project.state['workspace_id']}/datasets/{project.state['items'].get('model')}/executeQueries", {"queries": [{"query": query}]}))
    return answer if isinstance(answer, SystemExit) else {name: answer["results"][0]["tables"][0]["rows"][0][f"[m{number}]"] for number, name in enumerate(names)}


def loaded(project):
    """The files that a workspace has loaded, {table: {the mark of each one: its name}}. None if the data do not come from files, or if nobody wrote it down."""
    plan, state = project.plan, project.state
    if plan["source"] != "file":
        return None
    if "incremental" in state:
        return {name: {batch["sha"]: pathlib.Path(batch.get("from") or plan["tables"][name]["from"]).name for batch in state.get("batches", {}).get(name, []) if batch.get("loaded")} for name in plan["tables"]}
    marks = state.get("brought", {}).get("files")
    if not marks and state.get("totals"):  # Tests, with the steps of always. They are the ones of now if they add up to what it has
        with contextlib.suppress(SourceError):
            if all(build.equal(total, state["totals"].get(name)) for name, total in sources.totals(plan).items()):
                marks = brings(plan)["files"]
    return marks and {name: {mark: pathlib.Path(plan["tables"][name]["from"]).name} for name, mark in marks.items()}


def same_totals(tests, project):
    """Total by total. With the same files they have to be the same. If one of the two has a file that the other one has not, they are not, and that is right: it says which one."""
    print("\nTHE TOTALS, as each report shows them now", flush=True)
    there, here = together(functools.partial(asked, tests), functools.partial(asked, project))
    if wrong := next(((name, one) for name, one in (("Tests", there), ("Production", here)) if isinstance(one, SystemExit)), None):
        left = tests.following()[0] if wrong[0] == "Tests" else None
        print(f"The model of {wrong[0]} did not answer, so the totals could not be compared. " + (f"Tests is in the middle of a change: its step {left} is missing. Finish it, and do compare again." if left else f"Do compare again in a minute.\n{wrong[1]}"))
        return False
    files = [loaded(one) for one in (tests, project)]
    more, known = [], None not in files
    for (one, those), (other, these) in ((("Production", files[1]), ("Tests", files[0])), (("Tests", files[0]), ("Production", files[1]))) if known else ():
        names = [files[0].get(table, {}).get(mark, name) for table, marks in those.items() for mark, name in marks.items() if mark not in these.get(table, {})]
        if names:
            more.append(one)
            print(f"{one} has {'one file' if len(names) == 1 else f'{len(names)} files'} more: {', '.join(names)}. The totals are not the same, and that is right. To compare them, load {'that file' if len(names) == 1 else 'those files'} in {other} too")
    right = True
    for name in [name for name in there if name in here]:
        same = build.equal(there[name], here[name])
        if same or known and not more and not versions(project):
            build.compare(name, {"Tests": there[name], "Production": here[name]})
            right &= same
        else:
            print(f"{name}: {round(there[name] or 0, 2)} in Tests, {round(here[name] or 0, 2)} in Production")
            more = more or ["nobody knows"]
    for name in there.keys() ^ here.keys():
        print(f"{name}: only in {'Tests. It goes to Production with the next deploy' if name in there else 'Production. The next deploy takes it away, because it is not in Tests any more'}")
    outside = incremental.expected(project) if more and "incremental" in project.state else None
    for name in [name for name in outside or {} if name in here]:
        same = build.equal(outside[name], here[name])
        build.compare(f"{name}, in Production", {"its report": here[name], "its own files, worked out here without Fabric": outside[name]})
        right &= same
    if more == ["nobody knows"]:
        print("NOTE: " + (f"{', '.join(versions(project))} keeps every version of its rows, with the date when each one was loaded, and in Production those dates are others. So the totals can be other ones, and that is not a failure." if known
                          else "Tests has not loaded the files that there are now on this computer. Do its step bronze again, and the ones that come after it, and compare again: then they have to be the same." if project.plan["source"] == "file"
                          else "each workspace reads its source when it loads. If something changed there between the two loads, the totals are not the same, and that is not a failure. Load both now, and compare again: then they have to be the same."))
    return right


def versions(project):
    """The tables that keep every version of their rows, if they have more than one: the date of each version is the one of its load."""
    plan = project.plan
    return [name for name, choice in plan.get("incremental", {}).get("tables", {}).items() if choice["silver"] == "history" and (plan["source"] != "file" or len(project.state.get("batches", {}).get(name, [])) > 1)]


def main(*commands):
    """commands: the ones that a launcher has. deploy is only in its own, which is not one of the commands that Claude has allowed."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parsers = parser.add_subparsers(dest="command", required=True)
    for name in commands:
        parsers.add_parser(name).add_argument("folder")
    if "draft" in commands:
        parsers.choices["draft"].add_argument("--production", required=True)
        parsers.choices["draft"].add_argument("--to")
    if "deploy" in commands:
        parsers.choices["deploy"].add_argument("--replace", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "draft":
            draft(args.folder, args.production, args.to)
        elif args.command == "compare":
            sys.exit(not compare(args.folder))
        elif args.command == "deploy":
            deploy(args.folder, args.replace)
    except SourceError as error:
        stop(str(error))


if __name__ == "__main__":
    speak()
    main("look", "draft", "plan", "compare")
