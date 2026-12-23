"""Talk to Fabric through its CLI: commands, the API, the rows of a table and notebooks that run once and disappear."""
import html
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

import definitions


def stop(message):
    sys.exit(f"STOPPED: {html.unescape(message)}")  # fab writes some errors for a web page, with &#x27; for an apostrophe


def show(**facts):
    for name, value in facts.items():
        print(f"{name.replace('_', ' ')}: {value}")


def run_now(*args):
    fab = shutil.which("fab") or stop("the Fabric CLI is not installed. Run: pip install ms-fabric-cli")
    done = subprocess.run([fab, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, env=os.environ | {"PYTHONUTF8": "1"})  # if not, in Windows fab fails when it has to write some characters
    return done.returncode, (done.stdout.strip() or done.stderr.strip()) if not done.returncode else (done.stderr + done.stdout).strip()


BUSY = "[UnexpectedError] 13"  # permission denied, of this computer: two fab at the same time want the same file of its sign-in


def run(*args):
    """Sometimes an answer comes back empty, or the sign-in does not answer. Ask again, but only what changes nothing: an order could have arrived."""
    reads = args[0] in ("get", "ls", "exists", "export") or args[:2] == ("table", "schema") or args[0] == "api" and "-X" not in args and "-i" not in args
    for wait in (5, 15, 0):
        code, text = run_now(*args)
        if not code or not wait or not ("Failed to get access token" in text or reads and (not text or "Expecting value" in text or BUSY in text)):
            return code, text.replace(BUSY, f"{BUSY}: the Fabric CLI could not use one of its own files on this computer, probably because it is running twice at the same time. Wait for the other one to finish, and do this step again.") if code else text
        time.sleep(wait)


def fab(*args):
    code, text = run(*args)
    return text if not code else stop(f"fab {args[0]} failed.\n{text[-1200:]}")


def api(audience, path, body=None, method="post"):
    with tempfile.TemporaryDirectory() as folder:
        args = ["api", "-A", audience, path]
        if body is not None:
            file = pathlib.Path(folder, "body.json")
            file.write_text(json.dumps(body), encoding="utf-8")
            args += ["-i", str(file)]
        if body is not None or method != "post":
            args += ["-X", method]
        answer = json.loads(fab(*args))
    if answer["status_code"] >= 400:
        stop(f"Fabric answered {answer['status_code']}.\n{json.dumps(answer['text'])[:1000]}")
    return answer["text"]


def count_rows(lakehouse, table):
    """The rows of a table, read from its own log and not from a notebook. None if the log is too long to read it here."""
    log = f"{lakehouse}/Tables/{table}/_delta_log"
    names = fab("ls", log).split()
    commits = sorted(name for name in names if name.endswith(".json"))
    if len(commits) > 10 or any(name.endswith(".parquet") for name in names):
        return None
    files = {}
    with tempfile.TemporaryDirectory() as temporary:
        for name in commits:
            fab("cp", f"{log}/{name}", temporary, "-f")
            for action in map(json.loads, filter(None, pathlib.Path(temporary, name).read_text(encoding="utf-8").splitlines())):
                if "add" in action:
                    rows = json.loads(action["add"].get("stats") or "{}").get("numRecords")
                    files[action["add"]["path"]] = None if rows is None else rows - (action["add"].get("deletionVector") or {}).get("cardinality", 0)
                if "remove" in action:
                    files.pop(action["remove"]["path"], None)
    return None if None in files.values() else sum(files.values())


OPEN = pathlib.Path(tempfile.gettempdir(), "fabric_starter_open")  # the temporary notebooks of this computer that are not deleted yet


def clear_old():
    """Delete the temporary notebooks that a command cut in the middle left behind. Only the ones of this computer, and not the ones of a command that can still be running."""
    for note in OPEN.glob("*.txt") if OPEN.exists() else []:
        if time.time() - note.stat().st_mtime > 1800:
            target = note.read_text(encoding="utf-8")
            if not run("rm", target, "-f")[0] or "false" in run("exists", target)[1].lower():
                note.unlink(missing_ok=True)


def run_once(workspace, code):
    """Run some code in Fabric in a notebook that is deleted at the end, and return what it answers.

    The answer is the exit value of the notebook, so it does not need a lakehouse. It takes about one minute.
    """
    name = f"fabric_starter_look_{uuid.uuid4().hex[:8]}"
    target, workspace_id = f"{workspace}.Workspace/{name}.Notebook", fab("get", f"{workspace}.Workspace", "-q", "id")
    clear_old()
    OPEN.mkdir(exist_ok=True)
    note = OPEN / f"{name}.txt"
    with tempfile.TemporaryDirectory() as temporary:
        folder = pathlib.Path(temporary, f"{name}.Notebook")
        definitions.platform(folder, "Notebook", name)
        definitions.write(folder / "notebook-content.py", definitions.notebook_file([code]))
        note.write_text(target, encoding="utf-8")
        try:
            fab("import", target, "-i", str(folder), "--format", ".py", "-f")
            notebook_id = fab("get", target, "-q", "id")
            code, text = run("job", "run", target, "--timeout", "1200")
            runs = api("fabric", f"workspaces/{workspace_id}/items/{notebook_id}/jobs/instances")["value"]
            if not runs:
                stop(f"the notebook that looks at the source could not start.\n{text[-800:]}")
            last = runs[0]
            if last["status"] != "Completed":
                stop(f"the notebook that looks at the source did not finish: {(last.get('failureReason') or {}).get('message', last['status'])}")
            job = api("fabric", f"workspaces/{workspace_id}/notebooks/{notebook_id}/jobs/execute/instances/{last['id']}?beta=true")
            return json.loads(job["properties"]["exitValue"])
        finally:
            if run("rm", target, "-f")[0] and "true" in run("exists", target)[1].lower():
                print(f"WARNING: the temporary notebook {target} could not be deleted. Delete it by hand")
            else:
                note.unlink(missing_ok=True)
