"""Delete from Fabric what this project created, by its id, and nothing else.

  remove.py FOLDER          list what would be deleted (changes nothing)
  remove.py FOLDER --yes    cancel what is running of it, and delete it
"""
import argparse
import functools
import json
import pathlib
import shutil
import tempfile
import time

import definitions
import incremental
from build import BY_API, WAITING, Project, is_there, production_of, tests_of
from connections import every
from fabric import api, caught, fab, in_time, or_else, run, run_once, speak, stop, together

# The pipeline goes before the notebooks that it starts: Fabric does not delete a piece while another one uses it
ORDER = ["paper", "star_report", "star_model", "care_notebook", "live_stream", "live_queries", "live_house", "live_notebook", "report", "model", "pipeline", "star_notebook", "gold_notebook", "silver_notebook", "bronze_notebook", "copy_job", "dataflow", "destination", "lakehouse"]


def stop_runs(project):
    """Cancel what is running of this project, and wait for it to end: a notebook that goes on would write its table again, after it was deleted.
    The pipeline goes first: it is the one that starts the others."""
    for kinds in (["pipeline"], ["star_notebook", "live_notebook", "care_notebook", "bronze_notebook", "copy_job", "dataflow", "silver_notebook", "gold_notebook"]):
        kinds = [kind for kind in kinds if kind in project.state["items"]]
        found = together(*[functools.partial(project.runs_there, kind) for kind in kinds])
        running = [(kind, run["id"]) for kind, runs in zip(kinds, found) for run in runs if run["status"] in WAITING]
        for kind, number in running:
            print(f"{project.name(kind)} is running now in Fabric. Cancelling it, and waiting for it to end...", flush=True)
            caught(lambda: api("fabric", f"{project.item(kind)}/jobs/instances/{number}/cancel", {}))  # if it has just ended, Fabric answers that it cannot
        for kind, number in running:
            project.wait(kind, number, time.time(), "NEXT: do the same again. It goes on from where it was.")


def let_go(project, target):
    """Take the dataflow out of the pipeline before deleting the pipeline: from the recycle bin it would still hold it, and Fabric would not delete the dataflow."""
    with tempfile.TemporaryDirectory() as temporary:
        folder = pathlib.Path(temporary, pathlib.PurePosixPath(target).name)
        definitions.platform(folder, "DataPipeline", project.state["names"]["pipeline"])
        definitions.write(folder / "pipeline-content.json", {"properties": {"activities": []}})
        fab("import", target, "-i", str(folder), "-f")


def made_by_hand(project, *models):
    """The names of the reports of the workspace that use a model of this project, and that it did not make. Fabric deletes them with the model, and it does not keep them in the
    recycle bin. models: only these ones. None: it could not be asked."""
    items = project.state["items"]
    models = [items[kind] for kind in models or ("model", "star_model") if kind in items]
    if not models:
        return []
    found = or_else(lambda: api("powerbi", f"groups/{project.state['workspace_id']}/reports")["value"], None)
    return found if found is None else sorted(" ".join(one["name"].split()) for one in found if one.get("datasetId") in models and one["id"] not in items.values())


def away(project, kind):
    """Delete an item that fab does not know. How it ended, as run gives it."""
    answer = caught(lambda: api("fabric", project.item(kind), method="delete"))
    return (1, str(answer)) if isinstance(answer, SystemExit) else (0, "")


def empty_destination(project):
    """In a destination that already existed, only the tables of this project go away, and the schema if it was new and is empty."""
    where, tables, schemas = project.state["destination"], project.state["tables"], project.state.get("new_schemas", [])
    if fab("exists", where["path"]).lower().startswith("false"):
        return print(f"{where['path']} is not there any more")
    if where["type"] == "Lakehouse":
        for table in tables:
            path = f"{where['path']}/Tables/{table.replace('.', '/')}"
            code, text = run("rm", path, "-f")
            if code and is_there(project, table)[0]:
                stop(f"could not delete {path}. Nothing else was deleted.\n{text[-600:]}")
        for schema in schemas:
            code, text = run("ls", f"{where['path']}/Tables/{schema}")
            if not code and not text:
                run("rm", f"{where['path']}/Tables/{schema}", "-f")
        return print(f"Deleted: {', '.join(tables)}, inside {where['path']}")
    instructions = [f"DROP TABLE IF EXISTS {table}" for table in tables] + [f"IF SCHEMA_ID('{schema}') IS NOT NULL AND NOT EXISTS (SELECT 1 FROM sys.objects WHERE schema_id = SCHEMA_ID('{schema}')) DROP SCHEMA {schema}" for schema in schemas]
    run_once(project.state["workspace"], f'import json\n\nurl = "{where["url"]}"\n{definitions.SQL}\n\n\nfor instruction in {json.dumps(instructions)}:\n    sql(instruction)\nnotebookutils.notebook.exit("true")')
    print(f"Deleted: {', '.join(tables)}, inside {where['path']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder")
    parser.add_argument("--yes", action="store_true")
    args = parser.parse_args()
    made = pathlib.Path(args.folder, "connection.json")
    if not pathlib.Path(args.folder, "plan.json").exists() and made.exists():  # only the connection was created
        connection = json.loads(made.read_text(encoding="utf-8"))
        if not args.yes:
            return print(f"This would delete from Fabric the connection {connection['name']}, which was created for this project.\nNothing was deleted. Add --yes to do it.")
        if any(one["id"] == connection["id"] for one in every()):
            api("fabric", f"connections/{connection['id']}", method="delete")
        made.unlink()
        return print(f"Deleted: the connection {connection['name']}")
    project = Project(args.folder)
    with incremental.one_at_a_time(project, "remove"):
        delete(project, args.yes)


def delete(project, yes):
    if "creating" in project.state:
        project.recover()
    items, made, versions = project.state["items"], project.folder / "connection.json", (project.folder / ".git").exists()
    held = project.state.get("deleted_by_hand")
    if held and "pipeline" not in items and project.exists("pipeline") and fab("get", project.path("pipeline"), "-q", "id") == held:
        items["pipeline"] = held  # the person restored it from the recycle bin: it is ours again
    copy = production_of(project.folder)
    copy = copy if copy and (copy / "state.json").exists() else None  # what it reads with the same connection would stop arriving
    connection = json.loads(made.read_text(encoding="utf-8")) if made.exists() and not copy else None
    borrowed = project.state.get("tables") if project.state.get("goes_to", {}).get("existing") else None
    if not items and not borrowed and not connection:
        if yes:  # what it was going to be called there. Without it, the project can begin again as if it was the first time
            (project.folder / "state.json").unlink(missing_ok=True)
        return print("This project has nothing in Fabric: it was not built, or it was deleted already. Nothing was deleted.")
    if not yes:
        if project.plan.get("copy_of"):
            print(f"WARNING: this is PRODUCTION, what people look at every day, and not a test. The project of Tests is in {tests_of(project.folder)}, and nothing of it is deleted. Say this first of all.\n")
        print("This would delete from Fabric:", *(project.path(kind) for kind in ORDER if kind in items), sep="\n")
        if whole := [project.path(kind) for kind in ("live_house", "destination", "lakehouse") if kind in items]:
            print(f"These go whole, with everything inside, also what somebody put there by hand: {', '.join(whole)}")
        others = made_by_hand(project)
        if others:
            print(f"WARNING: this project did not make {'this report' if len(others) == 1 else 'these reports'}, but Fabric deletes {'it' if len(others) == 1 else 'them'} with the model, and {'it does' if len(others) == 1 else 'they do'} not come back: "
                  f"{', '.join(others)}. Say {'its name' if len(others) == 1 else 'their names'}, and ask if somebody still needs {'it' if len(others) == 1 else 'them'}")
        elif others is None:
            print("It could not be checked if somebody made another report with this model. Fabric would delete it too, and it would not come back. ASK them to look in the workspace first")
        if borrowed:
            print(f"{', '.join(borrowed)}, inside {project.state['destination']['path']}. The rest of it is not touched")
        if connection:
            print(f"The connection {connection['name']}, which was created for this project")
        print(f"The workspace {project.plan['workspace']} stays" + (", and so does its identity, if somebody made one for it" if (project.state.get("rules") or {}).get("roles") else ""))
        if copy:
            print(f"Its copy in Production, in {copy}, stays as it is" + (f", and so does the connection {json.loads(made.read_text(encoding='utf-8'))['name']}, because it uses it" if made.exists() else ""))
        if versions:
            print(f"The versions that Git keeps in {project.folder} stay too, with the code of each piece")
        changed = [project.files(kind).name for kind in ORDER if kind in items and project.touched(kind)]
        print(f"And, on this computer, the folder {project.folder / 'fabric'}, with the files of each piece" + (f". These were changed by hand, and the changes would go too: {', '.join(changed)}. To keep them, copy that folder somewhere else first" if changed else ""))
        if (project.folder / "batches").exists():
            print(f"And the folder {project.folder / 'batches'}, with the copies of the files that arrived. If they do not have those files in another place, copy that folder somewhere else first")
        print("Nothing was deleted. Add --yes to do it.")
        return
    stop_runs(project)
    if borrowed:
        empty_destination(project)
        project.state["tables"] = []
        project.save()
    for kind in [kind for kind in ORDER if kind in items]:
        in_time()
        target, known, others = project.path(kind), items[kind], made_by_hand(project, kind) if kind in ("model", "star_model") else []
        if not project.ours(kind):
            if kind == "pipeline":
                project.state["deleted_by_hand"] = known
        else:
            if kind == "pipeline" and "dataflow" in items:
                let_go(project, target)
            code, text = away(project, kind) if project.type(kind) in BY_API else run("rm", target, "-f")
            if code and "ItemHasAssociations" in text:
                stop(f"Fabric does not delete {target}: something else uses it, or used it and is still in the recycle bin of the workspace. "
                     "If you deleted the pipeline of this project by hand, restore it from there and run this again: it goes on from here.")
            if code:
                stop(f"{target} was not deleted.\n{text[-600:]}")
            print("Deleted:", target)
            if others:
                print(f"Deleted with it, because Fabric takes them with their model: {', '.join(others)}")
        items.pop(kind, None)
        if kind == "live_house":  # its database goes with it
            items.pop("live_base", None)
        project.save()
    if connection:
        if any(one["id"] == connection["id"] for one in every()):
            api("fabric", f"connections/{connection['id']}", method="delete")
            print(f"Deleted: the connection {connection['name']}. To build the project again, create it again first")
        made.unlink()
    shutil.rmtree(project.folder / "fabric", ignore_errors=True)
    shutil.rmtree(project.folder / "batches", ignore_errors=True)  # the copies of the files that arrived, kept for the checks
    (project.folder / "state.json").unlink(missing_ok=True)
    print(f"Done. Nothing else was deleted. The plan stays in {project.folder / 'plan.json'}, in case you want to build it again."
          + (f" And {project.folder / 'copies'}, with what somebody changed in Fabric and was written over." if (project.folder / "copies").exists() else "")
          + (" And the versions that Git keeps, with the code of each piece." if versions else ""))


if __name__ == "__main__":
    speak()
    main()
