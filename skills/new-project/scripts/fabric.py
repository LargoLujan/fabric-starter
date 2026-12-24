"""Talk to Fabric through its CLI: commands, the API, the rows of a table and notebooks that run once and disappear."""
import ctypes
import datetime
import hashlib
import html
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor

import definitions

BEGUN, PATIENCE = time.time(), int(os.environ.get("FABRIC_STARTER_PATIENCE", 510))  # seconds. Claude Code stops waiting for a command after ten minutes: each one ends a little before, and says how to go on
AT_ONCE = threading.BoundedSemaphore(6)  # how many fab at the same time: each one costs this computer a second or two, and then it waits for Fabric
ENDED = ("Completed", "Failed", "Cancelled", "Deduped")


def stop(message):
    sys.exit(f"STOPPED: {html.unescape(message)}")  # fab writes some errors for a web page, with &#x27; for an apostrophe


def show(**facts):
    for name, value in facts.items():
        print(f"{name.replace('_', ' ')}: {value}")


def several(number, one, more=None):
    """A number with its word: 1 row, 2 rows."""
    return f"{number} {one if number == 1 else more or one + 's'}"


def run_now(*args):
    fab = shutil.which("fab") or stop("the Fabric CLI is not installed. Run: pip install ms-fabric-cli")
    with AT_ONCE:
        done = subprocess.run([fab, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, env=os.environ | {"PYTHONUTF8": "1"})  # if not, in Windows fab fails when it has to write some characters
    return done.returncode, (done.stdout.strip() or done.stderr.strip()) if not done.returncode else (done.stderr + done.stdout).strip()


BUSY = "[UnexpectedError] 13"  # permission denied, of this computer: two fab at the same time want the same file of its sign-in
NO_ANSWER = re.compile(r"\[UnexpectedError\] (An unexpected error occurred: )?(HTTPS?Connection|\(.{1,6}Connection )")  # the question did not reach Fabric, or nobody answered it: no network, a proxy, too long
SIGNED_OUT = re.compile(r"^\[(AuthenticationFailed|Unauthorized)\]", re.MULTILINE)


def run(*args):
    """Sometimes an answer comes back empty, or the sign-in or the network do not answer. Ask again, but only what changes nothing: an order could have arrived.
    Without a connection or a sign-in it stops here, and says it: if not, it would look as if what was asked for did not exist."""
    reads = (args[0] in ("get", "ls", "exists", "export") or args[:2] in (("table", "schema"), ("auth", "status")) or args[0] == "api" and "-X" not in args and "-i" not in args
             or args[0] == "cp" and ".Workspace/" in args[1])  # a file that comes from Fabric
    for wait in (5, 15, 0):
        code, text = run_now(*args)
        if not code:
            return code, text
        if not wait or not ("Failed to get access token" in text or reads and (not text or "Expecting value" in text or BUSY in text or NO_ANSWER.search(text))):
            break
        time.sleep(wait)
    if NO_ANSWER.search(text):
        host, why = re.search(r"host='([^']+)'", html.unescape(text)), re.search(r"Caused by (\w+)", text)
        stop(f"there is no connection with Fabric: {host.group(1) if host else 'it'} does not answer{f' ({why.group(1)})' if why else ''}. It can be the network of this computer, or Fabric itself. "
             "Nothing is lost: when it is back, do this same step again.")
    if SIGNED_OUT.search(text):
        stop("Fabric does not accept your sign-in: it is probably too old. Open a terminal and run: fab auth login. Then do this same step again.")
    return code, text.replace(BUSY, f"{BUSY}: the Fabric CLI could not use one of its own files on this computer, probably because it is running twice at the same time. Wait for the other one to finish, and do this step again.")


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


def together(*questions):
    """The answers to several questions, asked at the same time: almost all of each one is waiting for Fabric. None of them writes in state.json."""
    with ThreadPoolExecutor(max(1, len(questions))) as pool:
        return [one.result() for one in [pool.submit(question) for question in questions]]


def or_else(question, instead):
    """The answer to a question or, if there is none, something else: one question without an answer does not stop what is running in Fabric."""
    try:
        return question()
    except SystemExit:
        return instead


def alive(process):
    """If a program of this computer is still running, by its number."""
    if os.name != "nt":
        try:
            os.kill(process, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            pass
        return True
    system = ctypes.WinDLL("kernel32", use_last_error=True)  # in Windows, os.kill would close it
    system.OpenProcess.restype = ctypes.c_void_p
    handle = system.OpenProcess(0x1000, False, process)  # only to ask how it is
    if not handle:
        return ctypes.get_last_error() == 5  # it exists, and it belongs to somebody else
    code = ctypes.c_ulong()
    system.GetExitCodeProcess(ctypes.c_void_p(handle), ctypes.byref(code))
    system.CloseHandle(ctypes.c_void_p(handle))
    return code.value == 259  # still active


def time_left():
    return PATIENCE - (time.time() - BEGUN)


def lasted(seconds):
    return f"{int(seconds) // 60} min {int(seconds) % 60} s" if seconds >= 60 else f"{int(seconds)} s"


def start(target, *args):
    """Start a run of an item, without waiting for it. What fab says, and the number of the run: with it, another command finds it again."""
    code, text = run("job", "start", target, *args)
    number = re.search(r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", text)
    return code, text, number.group() if number and not code else None


def wait_for(item, number, started, later="", steps=list):
    """Wait for a run, by its number, and return how it ended. It says each part that is done, or that it goes on: it never looks as if it had stopped.

    item: workspaces/ID/items/ID. started: when it started, for the minutes. steps: the parts that are done now.
    later: how to go on if this command has to end before the run does: the run goes on in Fabric. Without it, the command waits, twenty minutes at most."""
    how, said, last, heard = lambda: api("fabric", f"{item}/jobs/instances/{number}"), [], time.time(), time.time()
    while True:
        one, done = together(lambda: or_else(how, {"status": ""}), lambda: or_else(steps, []))
        if one["status"]:
            heard = time.time()
        elif time.time() - heard > 60:  # one question without an answer is nothing, but this is more than a minute
            try:
                one = how()
            except SystemExit as error:
                stop(f"Fabric has not answered for more than a minute. What was started goes on there.\n{str(error).removeprefix('STOPPED: ')}\n{later}")
        news = [step for step in done if step not in said]
        for step in news:
            print(f"  {step}", flush=True)
        said += news
        if one["status"] in ENDED or not later and time.time() - started > 1200:
            return one
        if later and time_left() <= 0:
            print(f"\nNOT FINISHED YET, and nothing is wrong: it goes on in Fabric. This command ends here because Claude Code stops waiting after ten minutes. {later}", flush=True)
            sys.exit(0)
        if news:
            last = time.time()
        elif time.time() - last >= 60:
            last = time.time()
            print(f"  {'waiting for Fabric to start it' if one['status'] == 'NotStarted' else 'it goes on'}: {lasted(last - started)}", flush=True)
        time.sleep(10)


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
            target = note.read_text(encoding="utf-8").partition("\n")[0]
            if not run("rm", target, "-f")[0] or "false" in run("exists", target)[1].lower():
                note.unlink(missing_ok=True)


def delete(note, target):
    if run("rm", target, "-f")[0] and "true" in run("exists", target)[1].lower():
        print(f"WARNING: the temporary notebook {target} could not be deleted. Delete it by hand")
    else:
        note.unlink(missing_ok=True)


def left_running(workspace, asked):
    """The notebook that asked the same for a command that ended before it did, if it is still running. If it ended, its answer can be old: it is asked again.
    One that has its command still waiting, in another window, is of that command: it deletes it at the end."""
    for note in OPEN.glob("*.txt"):
        target, _, facts = note.read_text(encoding="utf-8").partition("\n")
        facts = json.loads(facts or "{}")
        if facts.get("asked") == asked and target.startswith(f"{workspace}.Workspace/") and not alive(facts["command"]):
            now = or_else(lambda: api("fabric", f"{facts['item']}/jobs/instances/{facts['run']}"), {})
            if now.get("status") in ("NotStarted", "InProgress"):
                return note, target, facts


def run_once(workspace, code, again=False):
    """Run some code in Fabric in a notebook that is deleted at the end, and return what it answers.

    The answer is the exit value of the notebook, so it does not need a lakehouse. It takes about one minute.
    again: the command does nothing but ask this. If it has to end before the notebook does, the same command waits for the same notebook.
    """
    asked = hashlib.sha256(code.encode("utf-8")).hexdigest() if again else ""
    clear_old()
    OPEN.mkdir(exist_ok=True)
    if left := again and left_running(workspace, asked):
        note, target, facts = left
        print(f"The temporary notebook that asked the same at {datetime.datetime.fromtimestamp(facts['started']):%H:%M} goes on in Fabric. This command waits for it, without starting another one.", flush=True)
    else:
        name = f"fabric_starter_look_{uuid.uuid4().hex[:8]}"
        target, workspace_id, note = f"{workspace}.Workspace/{name}.Notebook", fab("get", f"{workspace}.Workspace", "-q", "id"), OPEN / f"{name}.txt"
        with tempfile.TemporaryDirectory() as temporary:
            folder = pathlib.Path(temporary, f"{name}.Notebook")
            definitions.platform(folder, "Notebook", name)
            definitions.write(folder / "notebook-content.py", definitions.notebook_file([code]))
            note.write_text(target, encoding="utf-8")
            try:
                fab("import", target, "-i", str(folder), "--format", ".py", "-f")
                item = f"workspaces/{workspace_id}/items/{fab('get', target, '-q', 'id')}"
                _, text, number = start(target)
                if not number:
                    stop(f"the notebook that looks at the source could not start.\n{text[-800:]}")
            except BaseException:
                delete(note, target)
                raise
        facts = {"asked": asked, "item": item, "run": number, "started": time.time()}
    note.write_text(f"{target}\n{json.dumps(facts | {'command': os.getpid()})}", encoding="utf-8")
    try:
        last = wait_for(facts["item"], facts["run"], facts["started"], "NEXT: do the same again now. While the notebook goes on, it waits for it, and does not start another one." if again else "")
        if last["status"] != "Completed":
            stop(f"the notebook that looks at the source did not finish: {(last.get('failureReason') or {}).get('message', last['status'])}")
        job = api("fabric", f"{facts['item'].replace('/items/', '/notebooks/')}/jobs/execute/instances/{facts['run']}?beta=true")
        answer = json.loads(job["properties"]["exitValue"])
    except BaseException as ending:
        if not (isinstance(ending, SystemExit) and ending.code == 0):  # with 0, only this command ends: the notebook goes on
            delete(note, target)
        raise
    delete(note, target)
    return answer
