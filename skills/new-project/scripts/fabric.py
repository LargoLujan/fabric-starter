"""Talk to Fabric through its CLI: commands, the API, the rows of a table and notebooks that run once and disappear."""
import base64
import ctypes
import datetime
import functools
import hashlib
import html
import io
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
QUIET, LAST_MINUTE = 50, 60  # seconds: the longest that a command says nothing, and what is left after its patience for an order to Fabric that is taking long
AGAIN = "NEXT: do the same again. It goes on from where it was, and does nothing twice."
NOW = {"said": BEGUN, "what": "it goes on", "since": BEGUN, "left": False, "later": AGAIN, "note": ""}  # when this command last said something, and what to say if it is quiet for too long. If it has said that it ends before its work does, and what it says then


def stop(message):
    sys.exit(f"STOPPED: {html.unescape(message)}")  # fab writes some errors for a web page, with &#x27; for an apostrophe


def show(**facts):
    for name, value in facts.items():
        print(f"{name.replace('_', ' ')}: {value}")


class Screen(io.TextIOWrapper):
    """What the person sees. It notes when something was last said."""

    def write(self, text):
        NOW["said"] = time.time()
        return super().write(text)


def speak():
    """Only for a script that somebody runs, and not for its tests. What it prints goes out line by line, in UTF-8. And it is watched: it never spends
    a whole minute without a word, and it ends before Claude Code stops waiting for it, also if Fabric does not answer."""
    sys.stdout = Screen(sys.stdout.detach(), encoding="utf-8", line_buffering=True)
    sys.stderr.reconfigure(encoding="utf-8")  # what stops a command goes there, with the names of the person in it
    clock = threading.Event()

    def watch():
        while not clock.wait(5):
            words, over = overdue(time.time())
            if words:
                print(words, flush=True)
            if over:  # as if somebody had cut it: what is half done is in state.json, and the same command goes on from there
                os._exit(0)
    threading.Thread(target=watch, daemon=True).start()


def overdue(now):
    """What a command that is quiet has to say now, if it is time, and if it has to end."""
    if now - BEGUN >= PATIENCE + LAST_MINUTE:
        return "" if NOW["left"] else unfinished("Fabric is taking its time, and what is done is kept"), True
    return f"  {NOW['what']}: {lasted(now - NOW['since'])}" if now - NOW["said"] >= QUIET else "", False


def unfinished(what, later=None):
    return f"\nNOT FINISHED YET, and nothing is wrong: {what}. This command ends here because Claude Code stops waiting after ten minutes. {later or NOW['later']}{NOW['note']}"


def if_it_ends(**words):
    """What to say if this command has to end before its work does. later: how to go on, when it is not the same command again. note: what the person has to know until then."""
    NOW.update(words)


def leave(what, later=None):
    """End this command before its work ends. If two things go on at once, only the first one says it."""
    if not NOW["left"]:
        NOW["left"] = True
        print(unfinished(what, later), flush=True)
    sys.exit(0)


def in_time(seconds=0, what="what is done is kept"):
    """Before something that cannot be left in the middle: without this much time for it, the command ends here, and the same one goes on from this point."""
    if time_left() < seconds:
        leave(what)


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
    A file or a folder can be sent, or deleted, again: twice leaves the same.
    Without a connection or a sign-in it stops here, and says it: if not, it would look as if what was asked for did not exist."""
    reads = (args[0] in ("get", "ls", "exists") or args[:2] in (("table", "schema"), ("auth", "status")) or args[0] == "api" and "-X" not in args and "-i" not in args
             or args[0] == "cp" and ".Workspace/" in args[1])  # a file that comes from Fabric
    same = reads or args[0] == "cp" or args[0] in ("mkdir", "rm") and "/Files/" in args[1] or args[0] == "api" and args[3].endswith(("/refreshes", "/executeQueries", "/getDefinition"))  # a refresh that is already going on is not started twice
    for wait in (5, 15, 0):
        code, text = run_now(*args)
        if not code:
            return code, text
        if not wait or not ("Failed to get access token" in text or same and (BUSY in text or NO_ANSWER.search(text)) or reads and (not text or "Expecting value" in text)):
            break
        time.sleep(wait)
    if NO_ANSWER.search(text):
        host, why = re.search(r"host='([^']+)'", html.unescape(text)), re.search(r"Caused by (\w+)", text)
        stop(f"there is no connection with Fabric: {host.group(1) if host else 'it'} does not answer{f' ({why.group(1)})' if why else ''}. It can be the network of this computer, or Fabric itself. "
             "Nothing is lost: when it is back, do this same step again.")
    if SIGNED_OUT.search(text):
        stop("Fabric does not accept your sign-in: it is probably too old. In the VS Code terminal, run: fab auth login. Then do this same step again.")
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


def definition(item):
    """The files that Fabric keeps of an item, by their place. None if it does not give them. fab export asks for the same, but then it sleeps for twenty
    seconds before it looks if they are ready."""
    def ask(path, *more):
        code, text = run("api", "-A", "fabric", path, *more)
        return json.loads(text) if not code else {"status_code": 0}
    answer = ask(f"{item}/getDefinition", "-X", "post", "--show_headers")
    if answer["status_code"] == 202:  # it is preparing them
        place = "operations/" + {name.lower(): value for name, value in answer["headers"].items()}["x-ms-operation-id"]
        for _ in range(30):
            now = ask(place)
            if now["status_code"] != 200 or now["text"]["status"] not in ("NotStarted", "Running"):
                break
            time.sleep(2)
        answer = ask(f"{place}/result")
    return {part["path"]: base64.b64decode(part["payload"]) for part in answer["text"]["definition"]["parts"]} if answer["status_code"] == 200 else None


def together(*questions):
    """The answers to several questions, asked at the same time: almost all of each one is waiting for Fabric. None of them writes in state.json."""
    with ThreadPoolExecutor(max(1, len(questions))) as pool:
        return [one.result() for one in [pool.submit(question) for question in questions]]


def caught(question):
    """The answer to a question or, if there is none, its error: the ones of the same moment can still be read."""
    try:
        return question()
    except SystemExit as error:
        if not error.code:  # it is not an error: the time of this command is over
            raise
        return error


def or_else(question, instead):
    """The answer to a question or, if there is none, something else: one question without an answer does not stop what is running in Fabric."""
    answer = caught(question)
    return instead if isinstance(answer, SystemExit) else answer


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


def moment(seconds):
    """When something was, as a person says it: the hour and, if it was not today, the day."""
    then = datetime.datetime.fromtimestamp(seconds)
    return f"{then:%H:%M}" if then.date() == datetime.date.today() else f"{then:%H:%M} on {then:%Y-%m-%d}"


def goes_on(what, started, active):
    """What a command says when it waits for the run that an earlier one started, instead of starting another."""
    print(f"{what} {moment(started)} " + ("goes on in Fabric. This command waits for it, without starting another one, and then shows its numbers." if active
          else "ended in Fabric when no command was waiting for it. These are its numbers."), flush=True)


def start(target, *args):
    """Start a run of an item, without waiting for it. What fab says, and the number of the run: with it, another command finds it again."""
    code, text = run("job", "start", target, *args)
    number = re.search(r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", text)
    return code, text, number.group() if number and not code else None


def wait_for(item, number, started, later, steps=list, how=None, until=ENDED):
    """Wait for a run, by its number, and return how it ended. It says each part that is done, or that it goes on: it never looks as if it had stopped.

    item: workspaces/ID/items/ID. started: when it started, for the minutes. steps: the parts that are done now. how: another way to ask for the run.
    later: how to go on if this command has to end before the run does: the run goes on in Fabric. until: how it has to be, to stop waiting."""
    how, said, last, heard = how or (lambda: api("fabric", f"{item}/jobs/instances/{number}")), [], time.time(), time.time()
    NOW["since"] = started
    while True:
        one, done = together(lambda: or_else(how, {"status": ""}), lambda: or_else(steps, []))
        if one["status"]:
            heard, NOW["what"] = time.time(), "waiting for Fabric to start it" if one["status"] == "NotStarted" else "it goes on"
        elif time.time() - heard > 60:  # one question without an answer is nothing, but this is more than a minute
            try:
                one = how()
            except SystemExit as error:
                stop(f"Fabric has not answered for more than a minute. What was started goes on there.\n{str(error).removeprefix('STOPPED: ')}\n{later}")
        news = [step for step in done if step not in said]
        for step in news:
            print(f"  {step}", flush=True)
        said += news
        if one["status"] in until:
            NOW["what"] = "it goes on"
            return one
        if time_left() <= 0:
            leave("it goes on in Fabric", later)
        last = time.time() if news else max(last, NOW["said"])  # the one who watches this command could have said it already
        if time.time() - last >= 60:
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
        together(*[functools.partial(fab, "cp", f"{log}/{name}", temporary, "-f") for name in commits])
        for name in commits:
            for action in map(json.loads, filter(None, pathlib.Path(temporary, name).read_text(encoding="utf-8").splitlines())):
                if "add" in action:
                    rows = json.loads(action["add"].get("stats") or "{}").get("numRecords")
                    files[action["add"]["path"]] = None if rows is None else rows - (action["add"].get("deletionVector") or {}).get("cardinality", 0)
                if "remove" in action:
                    files.pop(action["remove"]["path"], None)
    return None if None in files.values() else sum(files.values())


OPEN = pathlib.Path(tempfile.gettempdir(), "fabric_starter_open")  # the temporary notebooks of this computer that are not deleted yet


def write_note(note, target, facts):
    note.write_text(f"{target}\n{json.dumps(facts)}", encoding="utf-8")


def read_note(note):
    target, _, facts = note.read_text(encoding="utf-8").partition("\n")
    return target, json.loads(facts or "{}")


def clear_old():
    """Delete the temporary notebooks that a command cut in the middle left behind. Only the ones of this computer, and not the ones of a command that can still be running."""
    for note in OPEN.glob("*.txt") if OPEN.exists() else []:
        (target, facts), old = read_note(note), time.time() - note.stat().st_mtime > 1800
        cut = "command" in facts and "run" not in facts and not alive(facts["command"])  # before the number of its run came back
        if cut and not old and "item" in facts and (runs := or_else(lambda: api("fabric", f"{facts['item']}/jobs/instances")["value"], [])):
            write_note(note, target, facts | {"run": runs[0]["id"]})  # it did start: the same question can still wait for it
        elif (cut or old) and (not run("rm", target, "-f")[0] or old and "false" in run("exists", target)[1].lower()):
            note.unlink(missing_ok=True)


def delete(note, target):
    """A temporary notebook that has done its work, or that failed."""
    if run("rm", target, "-f")[0] and "true" in run("exists", target)[1].lower():
        print(f"WARNING: the temporary notebook {target} could not be deleted. Delete it by hand")
    else:
        note.unlink(missing_ok=True)


def left_running(workspace, asked, old=0):
    """The notebook that asked the same for a command that ended before it did, if it is still running. If it ended, its answer can be old: it is asked again.
    old: unless it was asked less than these seconds ago. One that has its command still waiting, in another window, is of that command: it deletes it at the end."""
    for note in OPEN.glob("*.txt"):
        target, facts = read_note(note)
        if facts.get("asked") != asked or "run" not in facts or not target.startswith(f"{workspace}.Workspace/") or alive(facts["command"]):
            continue
        now = caught(lambda: api("fabric", f"{facts['item']}/jobs/instances/{facts['run']}"))
        if isinstance(now, SystemExit):
            if "Fabric answered 404" in str(now):  # it was deleted, and only its note stayed
                note.unlink(missing_ok=True)
            continue
        ended = now["status"] == "Completed" and time.time() - facts["started"] < old
        if ended or now["status"] in ("NotStarted", "InProgress"):
            return note, target, facts, ended
        delete(note, target)  # nobody wants its answer any more


def run_once(workspace, code, old=0):
    """Run some code in Fabric in a notebook that is deleted at the end, and return what it answers.

    The answer is the exit value of the notebook, so it does not need a lakehouse. It takes about one minute.
    If this command has to end before the notebook does, the same command waits for the same notebook. old: or reads its answer, if it ended
    when nobody was waiting and it was asked less than these seconds ago.
    """
    asked = hashlib.sha256(code.encode("utf-8")).hexdigest()
    clear_old()
    OPEN.mkdir(exist_ok=True)
    if left := left_running(workspace, asked, old):
        note, target, facts, ended = left
        print(f"The temporary notebook that asked the same at {moment(facts['started'])} "
              + ("ended in Fabric when no command was waiting for it. This is its answer." if ended else "goes on in Fabric. This command waits for it, without starting another one."), flush=True)
    else:
        name, facts = f"fabric_starter_look_{uuid.uuid4().hex[:8]}", {"asked": asked, "command": os.getpid(), "started": time.time()}
        target, workspace_id, note = f"{workspace}.Workspace/{name}.Notebook", fab("get", f"{workspace}.Workspace", "-q", "id"), OPEN / f"{name}.txt"
        with tempfile.TemporaryDirectory() as temporary:
            folder = pathlib.Path(temporary, f"{name}.Notebook")
            definitions.platform(folder, "Notebook", name)
            definitions.write(folder / "notebook-content.py", definitions.notebook_file([code]))
            write_note(note, target, facts)
            try:
                fab("import", target, "-i", str(folder), "--format", ".py", "-f")
                facts["item"] = f"workspaces/{workspace_id}/items/{fab('get', target, '-q', 'id')}"
                write_note(note, target, facts)
                _, text, number = start(target)
                if not number:
                    stop(f"the notebook that looks at the source could not start.\n{text[-800:]}")
            except BaseException:
                delete(note, target)
                raise
        facts |= {"run": number, "started": time.time()}
    write_note(note, target, facts | {"command": os.getpid()})
    try:
        last = wait_for(facts["item"], facts["run"], facts["started"], "NEXT: do the same again now. While the notebook goes on, it waits for it, and does not start another one.")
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
