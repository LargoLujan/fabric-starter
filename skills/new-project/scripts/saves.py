"""Versions of a project made with new-project, with Git, on this computer: save one, see what has changed, and go back to it.

  versions.py look FOLDER                    what has changed in Fabric since the last version, line by line (changes nothing)
  versions.py save FOLDER --message TEXT     save a version: the code of each piece as Fabric has it now, and the plan (changes nothing in Fabric)
  versions.py history FOLDER                 the versions that there are, and the pieces that each one changed (changes nothing)
  versions.py show FOLDER --version N        what that version changed, line by line (changes nothing)
  restore.py back FOLDER --to N              save how it is now, and put the code of version N back in Fabric. No piece is deleted, and the data does not change
  upload.py upload FOLDER [--to ADDRESS]     upload the versions to a private repository, such as one of GitHub. Without an address: what the person does first

A version is a commit of Git in the folder of the project: fabric/, with the files of each piece as Fabric gave them that day, and plan.json. The data, the permissions, the
people of each role and the schedules are not in it. Nothing is saved with something that looks like a password, a key or an email address.
"""
import argparse
import datetime
import difflib
import functools
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

import build
import definitions
import incremental
from fabric import api, caught, leave, or_else, several, speak, stop, time_left, together

BRANCH, LIST = "refs/heads/main", "fabric/pieces.json"  # the list says which piece each folder is, and the ids that they had that day: another version needs them to go back
SIGNED = "fabric-starter", "fabric-starter@localhost"  # who signs every version: nobody. A new computer has no name in Git, and the one of the person would go to the cloud with their email
NOT_IN_IT = "the data, the permissions, the people of each role and the schedules"
IN_FOLDER = {  # two files that Git needs in the folder of the project
    ".gitignore": b"# In the versions there is only the plan and the code of each piece. The data, the copies and the list of what is in Fabric stay on this computer.\n"
                  b"# The folder fabric is in them too, as Fabric has it: the save-versions guide puts it there.\n/*\n!/.gitignore\n!/.gitattributes\n!/plan.json\n",
    ".gitattributes": b"# Git does not change how the lines end\n* -text\n"}
MESSAGES = {"en": ("How it was before going back to version {}", "Back to version {}"), "es": ("Como estaba antes de volver a la versión {}", "Vuelve a la versión {}")}
PARTS = {"gold": "its totals, and how they are grouped", "tables": "its tables: where they come from, their columns and their keys", "rules": "who sees what, and what each thing is", "incremental": "how only what is new is loaded",
         "live": "the live data", "care": "the care of the tables", "focus": "what the report tells, with its KPIs", "style": "the colors of the report", "star": "the model in a star", "paper": "the report to print", "needs": "what they asked for at the beginning", "destination": "where gold is", "names": "the names of the pieces", "load": "how the data is brought"}
LATER = ("live_notebook", "care_notebook")  # they run by themselves, and no load needs them
LAYERS = {"bronze_notebook": "bronze", "copy_job": "bronze", "dataflow": "bronze", "silver_notebook": "silver", "gold_notebook": "gold"}  # the pieces that make the data, and what each one makes
SHOWN, WIDE = 20, 160  # the lines of a piece that are shown, and the letters of a line: of a longer one, only around what is different
HIDDEN = "(not shown: it looks like it has a password, a key or an email address)"


# ---------------------------------------------------------------- Git

SETTINGS = [word for setting in (f"user.name={SIGNED[0]}", f"user.email={SIGNED[1]}", "core.hooksPath=/dev/null", "core.longPaths=true", "core.quotePath=false", "core.protectNTFS=false", "core.fsmonitor=false",
                                 "i18n.logOutputEncoding=UTF-8", "push.gpgSign=false") for word in ("-c", setting)]
OF_ANOTHER = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE", "GIT_PREFIX")  # what a program that uses Git leaves around


def git(folder, *order, given=b"", outside=False, **around):
    """Run Git on the versions of a project: its number, what it says, in bytes, and its errors. It never works on the repository of a folder above, nor with what this computer has for
    others, such as hooks or the name of the person. outside: it talks to another computer, and there can be a window waiting for the person. around: what only this order needs."""
    program = shutil.which("git") or stop("Git is not on this computer, or this window does not know it yet. Nothing was done. In the terminal of VS Code, run: winget install Git.Git (on a Mac: xcode-select --install). "
                                          "Then close VS Code, open it again, and do this again.")
    going = subprocess.Popen([program, "-C", str(folder), "--git-dir=.git", *SETTINGS, *order], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             env={name: value for name, value in os.environ.items() if name not in OF_ANOTHER} | {"LC_ALL": "C"} | around)
    try:
        said, wrong = going.communicate(given, timeout=max(1, time_left()) if outside else None)
    except subprocess.TimeoutExpired:  # its window stays open: the person can still sign in, and the next time it is not asked again
        leave("nobody has signed in yet in the window that opened, or the network is slow. Nothing was uploaded", "NEXT: when they have signed in, do the same again.")
    return going.returncode, said, wrong.decode("utf-8", "replace").strip()


def read(folder, names):
    """Several files of the versions, asked at once: "version:path". Each one as it was saved, or None if it is not there."""
    code, said, wrong = git(folder, "cat-file", "--batch", given="".join(f"{name}\n" for name in names).encode("utf-8"))
    if code:
        stop(f"Git cannot read the versions of this project, in {folder}. Nothing was changed. If that folder is still arriving, such as with OneDrive, wait for it, and do this again. Git says:\n{wrong[-600:]}")
    found, at = [], 0
    for _ in names:
        end = said.index(b"\n", at)
        size = said[at:end].rsplit(b" ", 1)[1]
        found.append(said[end + 1:end + 1 + int(size)] if size.isdigit() else None)
        at = end + 1 + (int(size) + 1 if size.isdigit() else 0)
    return found


def versions(folder):
    """The versions of a project, from the first one, each with its number. Nothing if there are none. It stops if its folder has a repository that this guide did not make: that one is of the person."""
    if not (place := folder / ".git").exists() or place.is_dir() and not (place / "HEAD").exists() and not [*place.glob("refs/heads/*")]:  # the second one, of a first version that was cut
        return []
    listed = read(folder, [f"{BRANCH}:{LIST}"])  # if Git cannot do anything here, such as with a mistake in its settings, it stops
    code, said, _ = git(folder, "log", "--first-parent", "--reverse", "--format=%H%x00%ct%x00%B%x01", BRANCH)
    if code and not git(folder, "for-each-ref", "--count=1")[1]:  # Git was put here, and nothing was saved with it
        return []
    if code or listed == [None]:
        stop(f"{folder} already has a repository of Git, and this guide did not make it. It was not touched. Its versions go on with Git, as until now. To have versions of this guide too: copy the project, without its folder .git, to another folder.")
    found = [record.strip("\n").split("\0") for record in said.decode("utf-8", "replace").split("\x01")[:-1]]
    return [{"number": number, "id": one, "when": int(when), "message": HIDDEN if leaks(name := " ".join(message.split())) else name} for number, (one, when, message) in enumerate(found, 1)]  # another program gives any name


def opened(folder, *some):
    """The same versions, with what they have inside: the plan, the pieces, {kind: its folder, its files and if a person changed it by hand}, and the ids of that day."""
    asked = read(folder, [f"{one['id']}:{path}" for one in some for path in (LIST, "plan.json")])
    for one, listed, plan in zip(some, asked[::2], asked[1::2]):
        one |= {"ids": {}, "pieces": {}, "pending": [], "applied": {}, **inside(listed), "plan": plan or b""}
    names = [(one, kind, path) for one in some for kind, piece in one["pieces"].items() for path in piece["files"]]
    for (one, kind, path), content in zip(names, read(folder, [f"{one['id']}:fabric/{one['pieces'][kind]['folder']}/{path}" for one, kind, path in names])):
        if not isinstance(files := one["pieces"][kind]["files"], dict):
            files = one["pieces"][kind]["files"] = {}
        if content is not None:
            files[path] = content
    return some


def inside(content):
    """A JSON of a version. Nothing if it is not one: somebody can have saved it with another program."""
    try:
        found = json.loads(content or b"{}")
    except ValueError:
        return {}
    return found if isinstance(found, dict) else {}


def commit(folder, now, message, first):
    """Save a version, in one order of Git: it is there whole, or there is nothing. now: the plan, the pieces and the ids, as opened gives them. first: if there is no other one."""
    def data(content):
        return b"data %d\n%s\n" % (len(content), content)

    if first:
        for order in (("init", "--quiet", "--template="), ("symbolic-ref", "HEAD", BRANCH), ("config", "user.name", SIGNED[0]), ("config", "user.email", SIGNED[1])):  # also for a version that the person saves with another program
            code, _, wrong = git(folder, *order, GIT_DEFAULT_HASH="sha1", GIT_DEFAULT_REF_FORMAT="files", GIT_DEFAULT_REF_STORAGE_FORMAT="files")  # as until now, with any Git (the last two are the same, before and now): an empty repository of GitHub is of the same kind, and settle reads HEAD
            if code:
                stop(f"Git could not begin in {folder}. Nothing was saved.\n{wrong[-600:]}")
    for name, content in IN_FOLDER.items():
        if not (folder / name).exists():
            (folder / name).write_bytes(content)
    listed = {"about": "Which piece each folder is, and the ids that everything had in Fabric that day. The save-versions guide needs this file to go back to this version.", "ids": now["ids"], "pending": now["pending"],
              "applied": now["applied"], "pieces": {kind: {"folder": piece["folder"], "by_hand": piece["by_hand"], "files": sorted(piece["files"])} for kind, piece in now["pieces"].items()}}
    files = {**{name: (folder / name).read_bytes() for name in IN_FOLDER}, "plan.json": now["plan"], LIST: json.dumps(listed, indent=2, ensure_ascii=False).encode("utf-8") + b"\n",
             **{f"fabric/{piece['folder']}/{path}": content for piece in now["pieces"].values() for path, content in piece["files"].items()}}
    order = f"commit {BRANCH}\ncommitter {SIGNED[0]} <{SIGNED[1]}> {int(time.time())} {datetime.datetime.now().astimezone():%z}\n".encode() + data(message.encode("utf-8")) + (b"" if first else f"from {BRANCH}^0\n".encode()) + b"deleteall\n"
    for path, content in files.items():
        order += b"M 100644 inline %s\n" % json.dumps(path, ensure_ascii=False).encode("utf-8") + data(content)
    code, _, wrong = git(folder, "fast-import", "--quiet", "--done", given=order + b"done\n")
    if code:
        stop(f"Git could not save the version. Nothing was changed.\n{wrong[-600:]}")
    settle(folder, now)


def settle(folder, last):
    """For any other program that looks at the folder with Git, such as VS Code, there is nothing left to save, and nothing to undo: the files of fabric that there are here are the ones of this
    guide, and Fabric can give them written in another way. last: the last version."""
    if (folder / ".git" / "HEAD").read_text(encoding="utf-8").strip() != f"ref: {BRANCH}":
        return  # they are in another branch, and what is there is theirs
    new, paths = folder / ".git" / "index.new", [LIST, *[f"fabric/{piece['folder']}/{path}" for piece in last["pieces"].values() for path in piece["files"]]]
    for old in (new, new.with_name("index.new.lock")):  # of a command that was cut
        old.unlink(missing_ok=True)
    git(folder, "read-tree", BRANCH, GIT_INDEX_FILE=str(new.resolve()))
    git(folder, "update-index", "-z", "--skip-worktree", "--stdin", given="".join(f"{path}\0" for path in paths).encode("utf-8"), GIT_INDEX_FILE=str(new.resolve()))
    try:
        new.replace(folder / ".git" / "index")
    except OSError:  # another program is reading it: the next version does it. No version needs it
        pass


# ---------------------------------------------------------------- what cannot be in a version

NAMES = r"(?:password|passwd|pwd|contrase[ñn]a|secret|clave[_-]?(?:api|secreta|acceso)|(?:api|access|account|shared|subscription)[_-]?key|token)"
VALUE = r"""[rbfu]?(["'])(?!\s*\1)[^"'{}<>]{3,}\1"""  # a text that is written there. With braces it is only the place of one
INSIDE = r"""\{\s*(?:"type"\s*:\s*"\w+"\s*,\s*)?"(?:value|defaultValue)"\s*:\s*(?!"@)"""  # what a parameter of a pipeline has before its value. With @, it is taken from another place
LEAKS = [(what, re.compile(pattern, re.IGNORECASE if any_case else 0)) for what, any_case, pattern in (
    ("a private key", False, r"-----BEGIN [A-Z ]*PRIVATE KEY"),
    ("a key", False, r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b|\bgh[pousr]_\w{20,}|\bgithub_pat_\w{20,}|\bglpat-[\w-]{20,}|\bxox[abprs]-[\w-]{10,}|\bsk-[\w-]{20,}|\bsk_(?:live|test)_\w{16,}|\bAIza[\w-]{30,}|\beyJ[\w-]{10,}\.eyJ[\w-]{10,}"
                     r"|[\w~.-]{3}\dQ~[\w~.-]{30,}|\w{76}AZDO\w{4}|(?<![A-Za-z0-9+/=])[A-Za-z0-9+/]{86}=="),
    ("a password or a key", True, rf"""{NAMES}\d*["']?\s*[:=]\s*(?:{INSIDE})?{VALUE}"""),  # password = "..." and "password": "..."
    ("a password or a key", True, rf"""\b(?:option|set\w*|put|add)\(\s*["'][\w. -]{{0,40}}{NAMES}["']\s*,\s*{VALUE}"""),  # .option("password", "...")
    ("a password or a key", True, r"""\bclave\w*\s*=\s*["'](?=[^"']*\d)(?=[^"']*[a-z])[^"'\s{}<>]{6,}["']"""),  # in Spanish it is a password too, and the key of a table: that one has no numbers
    ("a password or a key", True, r"""(?:password|passwd|pwd|contrase[ñn]a)\s*[:=]\s*(?=\S*\d)(?=\S*[a-z])[^\s"'(){}\[\].]{6,}(?=[\s,;"']|$)"""),  # in a comment, or in a text: password: ...
    ("a password or a key", True, rf"""[;?&"'][\w. -]{{0,40}}(?:{NAMES}|\bsig)=[^;&"'\s{{}}<>]{{4,}}|[?&](?:key|code)=[^;&"'\s{{}}<>]{{16,}}"""),  # the ones of a connection and of an address
    ("a password or a key", False, r"""://[^/\s:@"'{}]+:[^/\s@"'{}]+@|\bBearer [\w.~+/=-]{16,}|["']Basic [A-Za-z0-9+/]{8,}={0,2}["']"""),
    ("an email address", False, r"(?<![\w.%+/@-])[\w.%+-]+(?:@|%40)[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b"))]


def leaks(text):
    """What a line has that cannot be in a version, or be shown. Nothing if it is clean."""
    text = re.sub(r'\\+"', '"', text)  # a JSON inside another one, such as what a step of the pipeline sends
    return next((what for what, pattern in LEAKS if pattern.search(text)), None)


def cells(text):
    """Where each line of a notebook is, as the person sees it in Fabric: its cell, and its line there. Nothing for the lines that Fabric writes for itself, and that nobody sees."""
    cell, line, places = 0, 0, []
    for one in text.split("\n"):
        if mark := re.fullmatch(r"# (.*?)\s*\*{20}", one):
            inside = mark.group(1) != "METADATA"
            cell, line = cell + inside, -1 if inside else None  # after its mark, a cell has an empty line
        elif line is not None:
            line += 1
        places.append(f"cell {cell}, line {line}" if cell and line and line > 0 else None)
    return places


def lines_of(name, content):
    """The lines of a file, each with its place. Nothing if it is not a text."""
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        return []
    return list(zip(cells(text), text.split("\n"))) if name.endswith("notebook-content.py") else [(f"line {number}", line) for number, line in enumerate(text.split("\n"), 1)]


def leaks_in(name, content):
    """What a file has that cannot be in a version: the number of each line, its place and what it looks like. In a JSON, the value of a parameter is in the lines below its name."""
    lines = lines_of(name, content)
    for number, (place, line) in enumerate(lines, 1):
        if what := leaks(line + "".join(below for _, below in lines[number:number + 2] if name.endswith(".json") and line.endswith("{"))):
            yield number, place, what


def check(project, now, message=""):
    """Stop if something that would be saved looks like a password, a key or an email address: Git never forgets. It says where, and never what."""
    found = [f"the name of the version: it has {what}. Give it another name"] if (what := leaks(message)) else []
    places = {"plan.json": ("plan.json", {"plan.json": now["plan"]}), **{kind: (piece["folder"].rsplit(".", 1)[0], piece["files"]) for kind, piece in now["pieces"].items()}}
    links = {}
    for kind, (piece, files) in places.items():
        for path, content in files.items():
            for number, place, what in leaks_in(path, content):
                where = [piece, *([] if path.endswith(("notebook-content.py", piece)) else [path]), place or f"line {number} of its file"]
                found.append(f"{', '.join(where)}: it looks like {what}")
                if kind in project.state["items"]:
                    links[piece] = project.link(kind)
    if found:
        stop("nothing was saved, and nothing was changed. There is something that cannot be in a version, because Git never forgets it. It is not shown here.\n" + "\n".join(f"FIX: {one}" for one in found[:20])
             + (f"\nAnd {len(found) - 20} more." if len(found) > 20 else "") + "".join(f"\n{piece} is here: {link}" for piece, link in links.items())
             + "\nThe person takes it out there, and does this again. A password or a key goes in a connection of Fabric, or in Azure Key Vault, and never in a notebook. If somebody else could see it, first change it where it is used.")


# ---------------------------------------------------------------- how it is now, and what is different

def project_of(folder):
    """A project with something in Fabric. After it is removed, its versions are still in its folder, and history and show go on with them."""
    project = build.Project(folder)
    if not pieces_of(project):
        stop("nothing of this project is in Fabric" + (": it was removed, or this folder is only a copy of its versions, without the list of what is in Fabric (state.json). To go on with it, use its whole folder, from the other computer or from a backup. "
             "Its versions are here: history and show go on" if versions(project.folder) else " yet, so there is nothing to save. Build it first, with the new-project guide (/fabric-starter:new-project)") + ".")
    return project


def pieces_of(project):
    """The pieces with something written inside. A lakehouse, a warehouse and a database only have data."""
    return [kind for kind in build.KINDS if kind in project.state["items"] and kind not in ("lakehouse", "destination")]


def as_it_is(project, *more):
    """How the project is now, as a version has it, how look_at saw its pieces, and the answers to more questions, asked at the same time."""
    kinds = pieces_of(project)
    print(f"Looking at the {several(len(kinds), 'piece')} that {'is' if len(kinds) == 1 else 'are'} in Fabric now. It takes about half a minute...", flush=True)
    project.replace = True  # what cannot be read is said here, in other words
    seen, *answers = together(lambda: project.look_at(kinds), *more)
    project.replace = False
    now = {"ids": project.ids(), "plan": (project.folder / "plan.json").read_bytes(), "pending": [step for step in build.STEPS if project.of_another_plan(step)], "applied": applied(project.state),
           "pieces": {kind: piece_of(project, kind, found) for kind, (found, mine) in seen.items() if mine}, "not_read": [kind for kind, (found, mine) in seen.items() if mine and not found]}
    if lost := next((kind for kind in now["not_read"] if project.type(kind) in build.FILES and project.state.get("in_fabric", {}).get(kind)), None):  # it could be read until now
        stop(f"Fabric did not let this guide read {project.name(lost)} now, and without it a version is not complete. Nothing was saved, and nothing was changed. Do this again in a minute. It is here: {project.link(lost)}")
    return now, seen, *answers


def applied(state):
    """A mark of what each one of the other guides has put in Fabric. The plan cannot say it: it can have something that waits for their yes."""
    return {part: hashlib.sha256(json.dumps(content, sort_keys=True).encode("utf-8")).hexdigest()[:20] for part, content in {"rules": definitions.rules_in_model(state), **{part: state.get(part) for part in ("incremental", "live", "care", "star", "paper")}}.items() if content}


def piece_of(project, kind, found):
    """A piece as a version has it: its folder, its files and who wrote it. found: how it is in Fabric, as in_fabric gives it. An Eventstream, a KQL database, or a notebook with a sensitivity
    label cannot be read, and they go as this guide wrote them. Fabric can give a schedule with the code, and it stays out: going back would put the one of that day."""
    lost = found and project.would_lose(kind, found)
    by_hand = "in Fabric" if lost in ("bring", "ask") else "unknown" if lost else "here" if found and project.sent(kind) != project.state["written"].get(kind) else ""
    files = found[1] if found else build.files_of(project.files(kind)) if project.files(kind).exists() else {}
    return {"folder": f"{project.name(kind)}.{project.type(kind)}", "files": {path: content for path, content in files.items() if path != ".schedules"}, "by_hand": by_hand}


def name_of(piece):
    return piece["folder"].rsplit(".", 1)[0]


def with_ids(files, old, new):
    """The files of a day, with the ids of another one: a piece that was deleted and made again has another id, and that is not a change of what it does."""
    for what, number in sorted(old.items(), key=lambda one: -len(one[1])):
        if new.get(what, number) != number:
            files = {path: content.replace(number.encode("utf-8"), new[what].encode("utf-8")) for path, content in files.items()}
    return files


def different(before, now):
    """The pieces that are not the same in two versions, and how: changed, new or gone."""
    found = {}
    for kind in build.KINDS:
        one, other = before["pieces"].get(kind), now["pieces"].get(kind)
        if one and other:
            type = other["folder"].rsplit(".", 1)[1]
            type = type if type in build.FILES else "Report"  # of the ones that Fabric does not give back, every file
            if build.meaning(with_ids(one["files"], before["ids"], now["ids"]), type) != build.meaning(other["files"], type):
                found[kind] = "changed"
        elif one or other:
            found[kind] = "new" if other else "gone"
    return found


def parts(before, now):
    """The parts of the plan that are not the same in two versions."""
    one, other = inside(before["plan"]), inside(now["plan"])
    return [part for part in dict.fromkeys((*one, *other)) if one.get(part) != other.get(part)]


def short(line, start=0):
    """A line, or only its part from a place, if it is long. Never one with something that cannot be shown."""
    line = line.rstrip().expandtabs(4)
    if leaks(line):
        return HIDDEN
    return f"{'...' * bool(start)}{line[start:start + WIDE]}{'...' * (len(line) > start + WIDE)}" if len(line) > WIDE else line


def in_lines(name, before, now):
    """What is different in a text: (the place, how it was and how it is). Without the lines that are empty, or that only Fabric reads."""
    its_own = rf"{build.TAGS}|\s*compatibilityLevel:" if name.endswith(".tmdl") else "(?!)"
    old, new = ([(place, line) for place, line in lines_of(name, content) if place and line.strip() and not re.match(its_own, line)] for content in (before, now))
    found = []
    for how, a, b, c, d in difflib.SequenceMatcher(None, [line for _, line in old], [line for _, line in new], False).get_opcodes():
        for number in range(max(b - a, d - c)) if how != "equal" else ():
            was, is_now = old[a + number] if a + number < b else None, new[c + number] if c + number < d else None
            found.append(((is_now or was)[0], was and was[1], is_now and is_now[1]))
    return found


def in_places(type, before, now):
    """Where a pipeline or a report is different, as the person finds it in Fabric: nobody writes its files by hand."""
    if type == "DataPipeline":
        one, other = ({step.get("name"): step for step in inside(files.get("pipeline-content.json")).get("properties", {}).get("activities", [])} for files in (before, now))
        found = [f"step {name}: {'gone' if name not in other else 'new' if name not in one else 'changed'}" for name in dict.fromkeys((*one, *other)) if one.get(name) != other.get(name)]
        return found or ["its settings"]
    found = []
    for path in sorted({*before, *now}):
        if build.of_fabric(path) or before.get(path) == now.get(path) or path in before and path in now and path.endswith((".json", ".pbism")) and inside(before[path]) == inside(now[path]):
            continue
        how, page = "gone" if path not in now else "new" if path not in before else "changed", re.match(r"definition/pages/([^/]+)/", path)
        if not page:
            found.append(f"{'its colors, ' * ('/RegisteredResources/' in path and path.endswith('.json'))}{path.rsplit('/', 1)[1].rsplit('.', 1)[0]}: {how}")
            continue
        title = next((inside(files[name]).get("displayName") for files in (now, before) if (name := f"definition/pages/{page.group(1)}/page.json") in files), page.group(1))
        chart = inside(now.get(path) or before[path]).get("visual", {}).get("visualType") if "/visuals/" in path else None
        found.append(f"page {title}, {chart or 'the page itself'}: {how}")
    return list(dict.fromkeys(found))


def print_changes(before, now):
    """What is different between two versions, or between one and what there is now. It returns the pieces and the parts of the plan."""
    pieces, plan = different(before, now), parts(before, now)
    for kind, how in pieces.items():
        piece = (now if how != "gone" else before)["pieces"][kind]
        name, type = piece["folder"].rsplit(".", 1)
        if how != "changed":
            print(f"\n{name} ({type}): " + ("new: it was not there before" if how == "new" else "it is not in Fabric any more: somebody deleted it"))
            continue
        who = {"in Fabric": "it was changed in Fabric itself, by hand", "here": "it was changed by hand", "": "this guide wrote it again"}.get(piece["by_hand"], "it is not known who changed it")
        old, new = with_ids(before["pieces"][kind]["files"], before["ids"], now["ids"]), piece["files"]
        if type in ("DataPipeline", "Report", "CopyJob"):
            print(f"\n{name} ({type}): {who}\n" + "\n".join(f"  {short(place)}" for place in in_places(type, old, new)[:SHOWN]))
            continue
        lines = [(path, *one) for path in sorted({*old, *new}) if not build.of_fabric(path) and old.get(path) != new.get(path) for one in in_lines(path, old.get(path, b""), new.get(path, b""))]
        print(f"\n{name} ({type}): {who}. " + (several(len(lines), "line") if lines else "Not its code: only what Fabric keeps about it, such as its lakehouse or its environment"))
        for path, place, was, is_now in lines[:SHOWN]:
            start = max(0, len(os.path.commonprefix([was, is_now])) - WIDE // 2) if was and is_now else 0
            print(f"  {place if type == 'Notebook' else f'{path}, {place}'}" + "".join(f"\n    {word} {short(line, start)}" for word, line in (("before:", was), ("now:   ", is_now)) if line is not None))
        if len(lines) > SHOWN:
            print(f"  and {len(lines) - SHOWN} more")
    if plan:
        print("\nThe plan is different too: " + "; ".join(PARTS.get(part, part) for part in plan))
    return pieces, plan


def what_changed(before, now):
    """The names of what is different between two versions."""
    return ", ".join([name_of((now if kind in now["pieces"] else before)["pieces"][kind]) for kind in different(before, now)] + ["the plan"] * bool(parts(before, now))) or "nothing"


def called(one):
    return f"version {one['number']}, \"{one['message']}\", of {datetime.datetime.fromtimestamp(one['when']):%Y-%m-%d %H:%M}"


def kept(project, now, message, last):
    """Save how it is now, if it is not what the last version has. It returns the version that has it, and if it is new. last: the one until now, opened. None if there is none."""
    changed = different(last, now) if last else {}
    if last and not changed and not parts(last, now):
        settle(project.folder, last)  # a command that was cut just after saving it did not do it
        return last, False
    if last and last["ids"] == now["ids"]:  # what is the same stays as it was written: Fabric can give it in another order, and that would look like a change
        now = now | {"pieces": {kind: piece if kind in changed else piece | {"files": last["pieces"][kind]["files"]} for kind, piece in now["pieces"].items()}}
    commit(project.folder, now, message, not last)
    return now | {"number": last["number"] + 1 if last else 1, "message": message, "when": time.time()}, True


# ---------------------------------------------------------------- the orders

def look(folder):
    project = project_of(folder)
    every, names = versions(project.folder), [project.name(kind) for kind in pieces_of(project)]
    if going := project.state.get("back"):
        return print(f"NOT FINISHED YET: going back to version {going['to']} was cut before it ended. Some pieces are as that day, and others are not. Nothing is lost.\nNEXT: {build.go_back(going)}. It needs no new yes")
    if not every:
        git(project.folder, "--version")  # if it is not on this computer, it is said now
        print(f"This project has no versions yet. The first one would have the code of its {several(len(names), 'piece')}, as Fabric has it now, and the plan: what was agreed at the beginning.\n{', '.join(names)}")
        print(f"It is saved here, in the folder of the project, on this computer. Nothing changes in Fabric. Not in it: {NOT_IN_IT}.")
        print(joined_to_git(project), end="")
        return print("ASK: what name do they want for it? One that they will understand in some months, such as: everything works, with the main total")
    now, _, joined = as_it_is(project, lambda: joined_to_git(project))
    last, = opened(project.folder, every[-1])
    changed, plan = different(last, now), parts(last, now)
    if not changed and not plan:
        print(f"\nNothing has changed since {called(last)}: the {several(len(names), 'piece')} and the plan are the same.")
    else:
        what = ([f"{several(len(changed), 'piece')} of {len({*last['pieces'], *now['pieces']})}"] if changed else []) + (["the plan"] if plan else [])
        print(f"\nSINCE {called(last)}: {' and '.join(what)} {'is' if len(changed) + bool(plan) == 1 else 'are'} different")
        print_changes(last, now)
        if same := [name_of(piece) for kind, piece in now["pieces"].items() if kind not in changed]:
            print(f"\nThe same as in version {last['number']}: {', '.join(same)}")
        if hands := [kind for kind in changed if now["pieces"].get(kind, {}).get("by_hand") == "in Fabric"]:
            print("Who did it is not known here. " + ("Fabric says it, in the notebook itself, in the button History. " if any(project.type(kind) == "Notebook" for kind in hands) else "The people who can change the workspace know it. ")
                  + "  ".join(f"{project.name(kind)}: {project.link(kind)}" for kind in hands))
    unread(project, now)
    print(f"Not compared, because a version does not have it: {NOT_IN_IT}.")
    print(joined, end="")
    not_loaded(project)
    if problem := half_done(project.state):
        print(f"NEXT: {problem} Until then, no version can be saved.")
    elif changed or plan:
        print("ASK: do they want to save it as a new version (save)" + (f", or to go back to version {last['number']} (back)?" if not project.plan.get("copy_of") else "? This is the copy in Production: to go back, they do it in Tests, and deploy brings it here."))


def unread(project, now):
    if now["not_read"]:
        print(f"NOTE: Fabric does not give these to be read, so they go as this guide wrote them: {', '.join(project.name(kind) for kind in now['not_read'])}. If somebody changed one of them in Fabric, it is not seen here.")


def not_loaded(project):
    """If the data that there is was made with the code of before: they went back another day, for example, and nobody loaded it again."""
    left, (step, why) = build.unfinished(project.state), project.following()
    if (left or why) and not project.plan.get("copy_of"):
        print("NOTE: the data was not made with this code yet, so the report can show other numbers. ASK if they want to do it now, with the "
              + (f"new-data guide (/fabric-starter:new-data): {left}" if left else f"new-project guide (/fabric-starter:new-project): the step {step}, {why}"))


def joined_to_git(project):
    """If somebody joined the workspace to Git in Fabric itself, which is another way of having versions. Nothing if it is not, or if nobody can tell."""
    try:
        found = or_else(lambda: api("fabric", f"workspaces/{project.state['workspace_id']}/git/connection"), {})
    except ValueError:  # an answer that is not one
        return ""
    place = found.get("gitProviderDetails") or {}
    if not str(found.get("gitConnectionState")).startswith("Connected") or not place.get("repositoryName"):
        return ""
    return (f"NOTE: this workspace is joined to Git in Fabric itself too: {place.get('gitProviderType')}, repository {place['repositoryName']}, branch {place.get('branchName')}. "
            "That is another way, with its own button in Fabric, and these versions do not touch it. Never use that repository for these ones: they would get in the way of each other.\n")


def save(folder, message):
    message = " ".join(message.split())
    if not message:
        stop("a version needs a name. ASK: what name do they want for it?")
    project = project_of(folder)
    with incremental.one_at_a_time(project, "save"):
        if problem := half_done(project.state):
            stop(f"{problem} Nothing was saved: a version of now would have some pieces of before, and others of after.")
        if problems := build.validate(project.plan):
            stop("the plan is not ready, so nothing was saved.\n" + "\n".join(f"FIX: {one}" for one in problems))
        project.begin()
        now, seen = as_it_is(project)
        check(project, now, message)
        every = versions(project.folder)
        last = opened(project.folder, every[-1])[0] if every else None
        one, new = kept(project, now, message, last)
        for kind, (found, mine) in seen.items():  # what somebody changed in Fabric is the good one from now on: the next steps respect it
            if mine and found:
                project.changed_in_fabric(kind, found)
        if not new:
            return print(f"\nNothing has changed since {called(last)}, so there is nothing to save." if last["message"] != message else f"\nVersion {one['number']} is already saved: \"{message}\". Nothing has changed since then.")
        print(f"\nVersion {one['number']}, saved: {several(len(now['pieces']), 'piece')} and the plan. \"{message}\"")
        if last:
            print(f"What it changes: {what_changed(last, now)}")
        else:
            print(f"It is in {project.folder}, which is now a repository of Git. Nothing has changed in Fabric. It is signed by {SIGNED[0]}, {SIGNED[1]}, which is nobody: their name and their email are not in it.")
        if now["pending"]:
            print(f"NOTE: the plan has something that is not in Fabric yet ({', '.join(now['pending'])}). The version has both as they are now.")
        unread(project, now)
        print(f"Not in it: {NOT_IN_IT}. They stay in Fabric, as they were.")
        remind(project.folder)


def half_done(state):
    """What another order left in the middle: some pieces are written, and others are not. Nothing if there is nothing."""
    order = "apply, with the new-data guide (/fabric-starter:new-data)" if state.get("applying") else "apply, with the live-data guide (/fabric-starter:live-data)" if state.get("live_applying") \
        else "deploy, with the to-production guide (/fabric-starter:to-production)" if "deploying" in state else "apply, with the better-model guide (/fabric-starter:better-model)" if state.get("star_left") else None
    return order and f"the last {order.split(',')[0]} was cut before it ended. Do first {order}: it goes on from where it was."


def history(folder):
    project = build.Project(folder)
    every = versions(project.folder) or stop("this project has no versions yet.")
    opened(project.folder, *every)
    print(f"THE VERSIONS OF {project.plan['project']}")
    for before, one in zip([None, *every], every):
        print(f"{one['number']} · {datetime.datetime.fromtimestamp(one['when']):%Y-%m-%d %H:%M} · {one['message']}\n    " + (f"changed: {what_changed(before, one)}" if before else f"the first one: {several(len(one['pieces']), 'piece')} and the plan"))
    print(f"\nIf something has changed in Fabric since the last one, look says it. Not in any of them: {NOT_IN_IT}.")
    remind(project.folder)


def the_one(every, number):
    return next((one for one in every if one["number"] == number), None) or stop(f"there is no version {number}. " + (f"There {'is' if len(every) == 1 else 'are'} {several(len(every), 'version')}: see them with history." if every else "This project has no versions yet."))


def show(folder, number):
    project = build.Project(folder)
    every = versions(project.folder)
    one = the_one(every, number)
    before = every[number - 2] if number > 1 else None
    opened(project.folder, *[each for each in (before, one) if each])
    print(f"V{called(one)[1:]}\nIn Git: {one['id']}")
    if not before:
        return print(f"It is the first one: {', '.join(name_of(piece) for piece in one['pieces'].values())}, and the plan.")
    print(f"What it changed, from version {number - 1}:")
    if print_changes(before, one) == ({}, []):
        print("\nNothing.")


# ---------------------------------------------------------------- going back

def other_way(project, one):
    """What that day was not as it is now, and going back cannot change: each thing has its own order. The live data and the care are not one of them if they did not exist that day: they stay."""
    state, now, plan, then, there = project.state, project.plan, inside(one["plan"]), one["applied"], applied(project.state)
    different = {"incremental": then.get("incremental") != there.get("incremental"), "rules": then.get("rules") != there.get("rules") or items_of(plan) not in (items_of(state), items_of(now)),
                 **{part: part in then and then[part] != there.get(part) for part in ("live", "care", "star", "paper")},
                 "names": plan["layers"] != state["layers"] or any(plan["names"].get(kind) != state["names"].get(kind) for kind in state["items"]),
                 "destination": plan["workspace"] != state["workspace"] or plan["destination"] != state["goes_to"], "load": any(plan.get(part) != now.get(part) for part in ("source", "load", "connection"))}
    guides = {"incremental": "new-data", "rules": "data-rules", "live": "live-data", "care": "table-care", "star": "better-model", "paper": "print-report"}
    return [PARTS[part] + (f" (/fabric-starter:{guides[part]})" if part in guides else "") for part, other in different.items() if other]


def whole(one):
    """If a version has all that is needed to go back to it: somebody can have saved it with another program."""
    return bool(one["pieces"]) and {"workspace", "destination", "names", "layers", "tables", "gold"} <= set(inside(one["plan"]))


def items_of(plan):
    """What the rules say that each piece is, in a plan or in what there is in Fabric. It is not inside any piece."""
    about = ((plan.get("rules") or {}).get("describe") or {}).get("items") or {}
    return {name: text for name, text in about.items() if text}


def back(folder, number):
    """What there is now is saved first, so nothing is lost. And what this order is doing is written down before it is done: the same one, again, goes on from there."""
    project = project_of(folder)
    project.stop_if_production()
    state, where = project.state, project.folder
    with incremental.one_at_a_time(project, "back"):
        every = versions(where)
        (there, last), going = opened(where, the_one(every, number), every[-1]), state.get("back")
        if going and going["to"] != number:
            stop(f"going back to version {going['to']} was cut before it ended. Nothing was done now. Do first back --to {going['to']}: it goes on from where it was. Then, back --to {number}.")
        if problem := half_done(state):
            stop(f"{problem} Nothing was changed.")
        if not whole(there):
            stop(f"version {number} is not a whole one: another program saved it, and it has no plan or no pieces. Nothing was changed.")
        if not going and (others := other_way(project, there)):  # once it has begun, nothing else can have changed it
            good = [str(one["number"]) for one in opened(where, *every) if one["number"] != number and whole(one) and not other_way(project, one)]
            stop(f"since version {number}, more than the code has changed: {'; '.join(others)}. Going back does not change that: each thing has its own order. Nothing was changed." + (f" They can go back to: {', '.join(good)}." if good else ""))
        if problems := build.validate(plan := inside(there["plan"])):
            stop(f"the plan of version {number} is not a good one, so nothing was changed.\n" + "\n".join(f"FIX: {one}" for one in problems))
        project.begin()
        now, seen, running = as_it_is(project, lambda: running_now(project))
        pieces = {kind: piece for kind, piece in there["pieces"].items() if kind in (going or {"pieces": state["items"]})["pieces"] or kind in state["items"]}
        closed = [kind for kind in pieces if kind in now["not_read"] or project.type(kind) not in build.FILES]  # nobody can read them, so nobody knows what would be lost
        changed = [kind for kind, how in different(there, now).items() if how != "new" and kind in pieces and kind not in closed]
        if going:  # since the cut, somebody can have changed a piece: how it is now is not in the last version, nor in the one that they go back to
            later = {kind: found for kind in changed if (found := (seen.get(kind) or [None])[0]) and (kind not in last["pieces"] or found[0] != build.meaning(last["pieces"][kind]["files"], project.type(kind)))}
            changed = list(dict.fromkeys([*going["pieces"], *later]))
        if running and (running not in LATER or running in changed):
            stop(f"{project.name(running)} is running now in Fabric, and a piece cannot change in the middle of it. Nothing was changed. Wait for it to end, some minutes, and do this again. It is here: {project.link(running)}")
        if not going and not changed and not parts(there, now):
            return print(f"\nIt is already as in version {number}: nothing was changed, and nothing was saved.")
        check(project, now)
        if going:
            for kind, found in later.items():
                project.keep_copy(kind, found[1], f"NOTE: {project.name(kind)} is not as it was when this was cut.")
            going["pieces"] = changed
        else:
            last, new = kept(project, now, MESSAGES[project.plan["language"]][0].format(number), last)
            print("\n" + (f"Version {last['number']}, saved: how it is now, before going back." if new else f"How it is now is already saved: it is version {last['number']}."), flush=True)
            going = state["back"] = {"to": number, "before": last["number"], "pieces": changed, "gone": [kind for kind in changed if not seen[kind][1]], "rules": state.get("rules", {})}
            project.save()
        write_plan(project, there["plan"], {part: project.plan[part] for part in ("live", "care", "star", "paper", "second_connection") if part in project.plan and (part not in plan or part in applied(state) and part not in there["applied"])})
        print(f"Putting the code of version {number} back in Fabric. Only what is different is written. It takes about half a minute for each piece...", flush=True)
        by_hand = [kind for kind in pieces if kind not in closed and pieces[kind]["by_hand"] in ("in Fabric", "here")]
        project.upload_as_is({kind: piece["files"] for kind, piece in pieces.items() if kind not in closed}, there["ids"], by_hand, seen)
        for step in there["pending"]:  # that day, the plan already had something that was not in Fabric
            state["made"][step] = "not in Fabric yet"
        state.pop("rules", None)  # uploading the model writes down the ones of the plan, and some of them can be waiting for their yes, as that day
        state |= {"rules": going["rules"]} if going["rules"] else {}
        finish(project, there, last, now, seen, by_hand, closed)


def write_plan(project, content, later):
    """Put the plan of another day in the place of the one of now, whole or not at all, and work with it from here on. later: the parts that came after that day, which stay."""
    new = project.folder / "plan.json.new"
    if later:
        definitions.write(new, json.loads(content) | later)
    else:
        new.write_bytes(content)
    for wait in (0.2, 1, 3, None):
        try:
            new.replace(project.folder / "plan.json")
            break
        except PermissionError:  # in Windows, while another program reads it, such as OneDrive
            if wait is None:
                stop("plan.json could not be written: another program of this computer has it open. Close it, and do this again: it goes on from where it was.")
            time.sleep(wait)
    project.plan = build.Project(project.folder).plan
    project.begin()


def running_now(project):
    """A piece that is running now in Fabric: what it reads cannot change in the middle. The ones of the load go first."""
    others = [kind for kind in LATER if kind in project.state["items"]]
    load, *runs = together(lambda: incremental.busy(project), *[functools.partial(project.runs_there, kind) for kind in others])
    return load or next((kind for kind, found in zip(others, runs) if any(one["status"] in build.WAITING for one in found[:5])), None)


def finish(project, there, last, now, seen, by_hand, closed):
    """After the pieces are uploaded: read again the ones that were written, save the version, and say what is missing for the report to be as that day."""
    state, going, number, before, tables = project.state, project.state["back"], there["number"], there["pieces"], inside(now["plan"]).get("tables", {})
    kinds = [kind for kind in now["pieces"] | dict.fromkeys(going["pieces"]) if kind in state["items"]]
    written = [kind for kind in kinds if kind in before and kind not in closed and (not (seen.get(kind) or [None])[0] or state.get("in_fabric", {}).get(kind) != seen[kind][0][0])]
    again = dict(zip(written, together(*[functools.partial(project.in_fabric, kind) for kind in written])))
    if lost := next((kind for kind, found in again.items() if not found), None):
        stop(f"{project.name(lost)} is written, and Fabric did not let this guide read it again to check it. Do this again in a minute: it goes on from where it was. It is here: {project.link(lost)}")
    after = {"ids": project.ids(), "plan": (project.folder / "plan.json").read_bytes(), "pending": there["pending"], "applied": applied(state), "pieces": {kind: piece_of(project, kind, again[kind]) if kind in again else now["pieces"][kind] for kind in kinds}}
    last, _ = kept(project, after, MESSAGES[project.plan["language"]][1].format(number), last)
    wrong = [kind for kind in different(there, after) if kind in before and kind in kinds and kind not in closed]
    good = ", ".join(project.name(kind) for kind in going["pieces"] if kind not in wrong)
    print(f"Version {last['number']}, saved: back to version {number}.\n")
    print("DONE: " + (f"in Fabric, as in version {number}, and read again there: {good}" if good else f"the code of version {number} is written in Fabric" if going["pieces"] else "the plan. No piece was different") + ". No piece was deleted.")
    for kinds, text in (
            (wrong, "WARNING: Fabric does not give this back as it was sent, so it is not the same as that day. Look at it there"),
            ([kind for kind in closed if kind in different(there, now)], f"NOTE: this was not touched, and it is not as in version {number}: Fabric does not let this guide read it, so nobody knows what would be lost"),
            ([kind for kind in now["pieces"] if kind not in before], f"NOTE: newer than version {number}, and still there as it was"),
            (going["gone"], "NOTE: somebody had deleted this in Fabric, and it is made again. This is not back: its permissions and, if it had them, its description and its schedule"),
            ([kind for kind in by_hand if kind in going["pieces"]], f"NOTE: in version {number}, a person had changed this by hand, and it is back with that change")):
        if kinds:
            print(f"{text}: " + ", ".join(f"{project.name(kind)} ({project.link(kind)})" for kind in kinds))
    if moved := [name for name, spec in project.plan["tables"].items() if name in tables and tables[name]["from"] != spec["from"]]:
        print(f"NOTE: the plan of version {number} takes the data of {', '.join(moved)} from another place than a moment ago, such as an older file. Look at it with them before the step bronze.")
    for kind in going["gone"]:
        state.get("schedules", {}).pop(kind, None)  # the one that this guide made went with it
    print(f"How it was a moment ago is not lost: it is version {going['before']}.")
    load_again(project, going["pieces"])
    project.forget("back")


def load_again(project, pieces):
    """The code is back, and the data is not: what makes it again. It is written down in the state too, so that another day status says it."""
    plan, state, only_new = project.plan, project.state, "incremental" in project.state
    layers = [layer for layer in ("bronze", "silver", "gold") if layer in {LAYERS.get(kind) for kind in pieces} or layer == "bronze" and plan["load"] == "copy" and "pipeline" in pieces]
    if not layers:
        project.forget("back")  # it has ended. The question that comes now is only to see the numbers, and without an answer nothing is half done
        if "model" in pieces and "report" in state["items"] and {measure["name"] for measure in plan["gold"]["measures"]} <= set(state.get("totals", {})):
            if wrong := caught(lambda: incremental.check_model(project)):
                print(f"NOTE: nobody could ask the model for its totals now, so they were not checked. {str(wrong).removeprefix('STOPPED: ')}")
        if "live_notebook" in pieces:
            print("NOTE: the live data that has already come stays as the other code left it.")
        return print("NEXT: nothing has to be loaded again: what makes the data has not changed. Open the report, and look at it" + (f": {project.link('report')}" if "report" in state["items"] else ", when there is one"))
    print("The data has not changed: it is not in a version. Until it is loaded again, the report shows the numbers of the other code.")
    whole = "a full load: run --full, of the new-data guide (/fabric-starter:new-data)" if only_new else f"everything again: the step {'pipeline' if 'pipeline' in state['done'] else layers[0]}, of the new-project guide (/fabric-starter:new-project)"
    if plan["source"] != "file":  # with files, every one that was loaded is still in the lakehouse
        place = {"web": "a web address, or an API", "fabric": "another table of Fabric"}.get(plan["source"]) or f"the connection {plan['connection']['name']}"
        print(f"WARNING: {', '.join(plan['tables'])}: {'they come' if len(plan['tables']) > 1 else 'it comes'} from {place}. Loading everything again only brings what is still there today: if the old rows are not there any more, they are lost here too.")
        if layers == ["gold"]:
            state["old"] = [step for step in build.STEPS if step in {*state.get("old", []), "gold"}]
            return print("It is not needed: only gold is back, and gold is made from silver, without reading that place.\nNEXT: ASK if they want to do it now: the step gold, of the new-project guide (/fabric-starter:new-project). It writes gold again, whole.")
        if only_new:
            return print(f"NEXT: ASK if that place keeps all its old rows. If it does: {whole}. If it does not, or they do not know it, no full load: the rows that are already here stay as the other code left them, and only the new ones come with this one.")
    if only_new:
        state.pop("loading", None)  # the last load, if nobody saw its numbers, is not the one of this code
        if state.get("first_load", {"started": True})["started"]:  # if not, the first one is still missing, and it is complete
            state["first_load"] = {"full": True, "started": False}  # as after an apply that writes the notebooks again: a normal load does not touch what is already there
        if "bronze" in layers:
            print("NOTE: the files that bronze already has are not read again. If the change was about what bronze brings, give those files again, with arrive.")
    else:
        state["old"] = [step for step in build.STEPS if step in state["done"] and (step in state.get("old", []) or step in (("silver", "gold") if "pipeline" in state["done"] else build.STEPS[build.STEPS.index(layers[0]):3]) or step == "model" in pieces)]
    print(f"NEXT: ASK if they want to do it now: {whole}." + (" A normal load looks for new rows and, if there are none, it leaves gold as it is." if only_new else ""))


# ---------------------------------------------------------------- a copy in the cloud

THERE = "refs/remotes/origin/main"  # the last version that is known to be in their repository
REFUSED = r"could not read (?:Username|Password)|terminal prompts disabled|Authentication failed|returned error: 40[134]|[Nn]ot found|[Aa]ccess denied|TF40\d{4}"  # there is somebody there, and it does not say more


def home(folder):
    """The address of the repository where the versions go. Empty if there is none."""
    return git(folder, "config", "--get", "remote.origin.url")[1].decode("utf-8", "replace").strip()


def remind(folder):
    """After each version, if the others are in the cloud too."""
    if where := home(folder):
        known = not git(folder, "rev-parse", "--verify", "--quiet", THERE)[0]
        if missing := int(git(folder, "rev-list", "--count", "--first-parent", BRANCH, *([f"^{THERE}"] if known else []))[1] or 0):
            print(f"ASK: {several(missing, 'version')} {'is' if missing == 1 else 'are'} not in their repository yet, {shown(where)}. Do they want to upload {'it' if missing == 1 else 'them'} now?")


def shown(text):
    """What Git says, without what somebody could have written before the @ of an address, and without any other line that cannot be shown."""
    return "\n".join(line for line in re.sub(r"//[^/@\s]*@", "//", text[-1200:]).splitlines() if not leaks(line))


def address_of(text):
    """The address of a repository, as Git needs it, out of what the person has copied. Never one with a password or a key inside: it would stay written in this computer."""
    text = re.sub(r"^git@github\.com:", "https://github.com/", text.strip().strip("<>\"'"))
    text = text if "://" in text else f"https://{text}"
    before, _, rest = text.partition("://")[2].partition("/")
    name, _, server = before.rpartition("@")
    if leaks(text) not in (None, "an email address") or name and not (server == "dev.azure.com" and rest.startswith(f"{name}/")):  # Azure DevOps writes the name of the organization there
        stop("that address has a user, a password or a key inside. It is not shown here, and nothing was done. Only the address of the page of the repository is needed. The password goes in the window that opens, and never in the chat. "
             "If it was a real password or a key, they change it: it has been written in this chat.")
    if not text.startswith("https://") or "." not in server or not rest:
        stop("that is not the address of a repository: it begins with https://. They open the page of the repository in the browser, and copy its address from there. Nothing was done.")
    path = re.split(r"[?#]", rest)[0].strip("/")
    if server.lower() in ("github.com", "www.github.com"):
        server, path = "github.com", "/".join(path.split("/")[:2]).removesuffix(".git")
        if "/" not in path:
            stop("that is the address of a person or of an organization in GitHub, and not the one of a repository. They open the page of the repository in the browser, and copy its address, which is like this: https://github.com/their-user/the-repository. Nothing was done.")
    return f"https://{server}/{path}"


def is_public(folder, address):
    """If anybody can read a repository: it is asked without any account, as somebody from outside, and in its address: many people tell their Git to go to GitHub with a key of theirs
    instead (insteadOf), which opens the private ones too. It stops if nobody can tell."""
    code, _, wrong = git(folder, "-c", "credential.helper=", "-c", f"http.{address}.extraHeader=", "-c", f"url.{address}.insteadOf={address}", "ls-remote", address, outside=True, GIT_ASKPASS="", GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never")
    if code and not re.search(REFUSED, wrong):
        stop(f"nobody could tell if the repository is private, so nothing was uploaded. Look at the connection, and do this again.\n{shown(wrong)}")
    return not code


def there_now(folder, address):
    """What a repository has now, {branch or tag: its version in Git}. The first time, Git opens a window for the person to sign in."""
    code, said, wrong = git(folder, "ls-remote", "--quiet", address, outside=True, GIT_TERMINAL_PROMPT="0")
    if not code:
        return {name: one for one, name in (line.split("\t") for line in said.decode("utf-8", "replace").splitlines())}
    if re.search(r"could not read|terminal prompts disabled", wrong):
        if os.environ.get("GCM_INTERACTIVE", "").lower() in ("never", "false", "0"):  # the PowerShell of Claude Code sets it: no window can open from there. It is not taken away: the person opens it
            print("Not uploaded yet, and nothing is wrong: this computer does not know who they are there, and the window to sign in cannot be opened from Claude.\n"
                  "ASK them to open it themselves, only this time. In the terminal of VS Code, they run this line:\n\n"
                  f"{'git credential-manager github login' if address.startswith('https://github.com/') else 'git ls-remote ' + address}\n\n"
                  "A window opens, and they sign in there, with the account that made the repository. The password goes there, and never in the chat. When they say that it is done, do this again. "
                  "If the terminal does not know that command, they install Git again (winget install Git.Git), which brings it.")
            sys.exit(0)
        stop("nobody has signed in: the window was closed, or this computer has no program that opens it. Nothing was uploaded. Do this again, and they sign in there. If no window opens: on Windows, they install Git again "
             "(winget install Git.Git), which brings it. On a Mac or on Linux, they install Git Credential Manager, as its page says: https://github.com/git-ecosystem/git-credential-manager (on a Mac with Homebrew: brew install --cask git-credential-manager)")
    if re.search(REFUSED, wrong):
        stop("that repository does not exist, or the account that signed in cannot use it. Nothing was uploaded. Two things to look at: that the address is the one of the page of the repository, and that the account of the window is the one that made it."
             + (" If no window opened, this computer already had an account of GitHub, and Git uses it without asking. To add the right one, they run this in the terminal of VS Code, and sign in: git credential-manager github login. "
                "Then, do this again: a window asks which one to use, up to three times." if address.startswith("https://github.com/") else ""))
    stop(f"the repository did not answer. Nothing was uploaded. Look at the connection, and do this again.\n{shown(wrong)}")


def not_ours(folder, new):
    """What cannot go to the cloud in the versions that are not there yet: somebody could have saved one with another program. One sentence for each thing, without its value."""
    def lines(*order):
        return git(folder, *order, *new)[1].decode("utf-8", "replace").splitlines()

    found = [f"the name of a version has {what}" for name in lines("log", "--format=%B") if (what := leaks(name))]
    if set(lines("log", "--format=%an%x00%ae%n%cn%x00%ce")) != {"\0".join(SIGNED)}:
        found.append("some version was saved with another program, and it is signed with the name and the email address of a person")
    files = [one.split(" ", 1) for one in lines("rev-list", "--objects") if not one.endswith(" ") and " " in one]  # also the folders, which have nothing to read
    found += [f"the name of a file has {what}" for _, path in files if (what := leaks(path))]
    if others := sorted({path for _, path in files if path not in (*IN_FOLDER, "plan.json") and path.partition("/")[0] != "fabric"}):
        found.append(f"some version has files that this guide does not save: {', '.join(map(short, others[:5]))}")
    for (_, path), content in zip(files, read(folder, [number for number, _ in files])):
        found += [f"{path}, {place or 'a line that is not seen in Fabric'}: it looks like {what}" for _, place, what in leaks_in(path, content or b"")]
    return list(dict.fromkeys(found))


def upload(folder, to):
    """The person makes the repository, and signs in: this order only sends what is missing, and never writes over anything."""
    project = build.Project(folder)
    where, every = project.folder, versions(project.folder)
    if not every:
        stop("this project has no versions yet, so there is nothing to upload. Save the first one (save).")
    signed = f"Each version is signed by {SIGNED[0]}, {SIGNED[1]}, which is nobody: their name and their email are not in it."
    if not (to or home(where)):
        print(f"{several(len(every), 'version')} of this project {'is' if len(every) == 1 else 'are'} only on this computer. To have them in GitHub too, the person makes there an empty and private repository. It is free, and it is done once:")
        print("1. Open https://github.com and sign in. Without an account: button Sign up, and they confirm their email\n2. At the top on the right: + > New repository. It is also here: https://github.com/new\n3. Repository name: a short one, such as the one of the project\n"
              "4. Private. This matters: in the versions people can read how their tables are called, where they come from and, if they come from files, the name of their user on this computer\n"
              "5. Nothing else: without README, without .gitignore and without license\n6. Create repository, and copy the address of the page")
        print(f"What goes there: the code of each version, and the plan. Not the data, and not state.json, the list of what is in Fabric: it is not a full backup. {signed}")
        print("If the project is of a company: they ask first where its code can be kept. Another repository is good too, such as one of Azure DevOps.")
        return print("ASK: what is the address of the repository?")
    address = address_of(to or home(where))
    with incremental.one_at_a_time(project, "upload"):
        print(f"Looking at {address}...", flush=True)
        if is_public(where, address):
            stop(f"{address} is public: anybody can read it. Nothing was uploaded. They make it private: in its page, Settings > General > Danger Zone, at the bottom > Change visibility > Change to private. Then, do this again.")
        print("It is not public. If a window opens, the person signs in there, with the account that made the repository. The password goes there, and never in the chat.", flush=True)
        known, there = git(where, "rev-parse", BRANCH)[1].decode().strip(), there_now(where, address)
        last = there.get(BRANCH)
        if there and (not last or git(where, "merge-base", "--is-ancestor", last, BRANCH)[0]):
            stop(f"{address} is not empty, and it has something that is not in these versions: another project, a README, or what somebody wrote there. Nothing was uploaded, and nothing was changed there. "
                 "They make another repository, empty, without README, without .gitignore and without license. Then, do this again with its address.")
        new = [BRANCH, *([f"^{last}"] if last else [])]
        if last != known and (problems := not_ours(where, new)):
            stop("nothing was uploaded: there is something that cannot go to the cloud. It is not shown here.\n" + "\n".join(f"FIX: {problem}" for problem in problems[:20])
                 + "\nWhat is in a version stays in it for ever. ASK what they want: to leave the versions only on this computer, or to begin again. To begin again, they take the folder .git out of the folder of the project, keep it in another place, and save a new first version.")
        if home(where) != address:
            git(where, "update-ref", "-d", THERE)  # what is known is of another repository
        for name, value in (("remote.origin.url", address), ("remote.origin.fetch", "+refs/heads/*:refs/remotes/origin/*"), ("branch.main.remote", "origin"), ("branch.main.merge", BRANCH)):
            git(where, "config", name, value)
        print(signed, flush=True)
        if last != known:
            code, _, wrong = git(where, "push", "--quiet", "--no-follow-tags", address, f"{BRANCH}:{BRANCH}", outside=True, GIT_TERMINAL_PROMPT="0")
            if code and re.search("algorithm|object format", wrong):  # GitHub lets them choose it
                stop(f"{address} was made with SHA-256, and these versions need SHA-1, the one that GitHub leaves chosen. It cannot be changed later. Nothing was uploaded. They make another repository, empty, and leave SHA-1. Then, do this again with its address.")
            if code:
                stop("the account that signed in can see that repository, and it cannot write in it. Nothing was uploaded. The one who made the repository gives it permission to write (in its page, Settings > Collaborators), or they sign in with the account that made it."
                     if re.search(REFUSED, wrong) else f"the versions could not be uploaded. The ones of this computer are as they were. Do this again.\n{shown(wrong)}")
            if there_now(where, address).get(BRANCH) != known:
                stop(f"{address} does not have the last version after uploading it. The ones of this computer are as they were. Do this again.")
        git(where, "update-ref", THERE, known)
        count = int(git(where, "rev-list", "--count", "--first-parent", *new)[1] or 0)
        print(f"\n{'Uploaded: ' + several(count, 'version') if count else 'All the versions were already there'}. The last one there is version {len(every)}, \"{every[-1]['message']}\", the same as on this computer. Match: yes")
        if not last:
            print("It is not a full backup: it does not have the data, nor the list of what is in Fabric. To go on with this project on another computer, its whole folder is needed: they keep it in their usual backup too.\n"
                  "Saving a version does not upload it. From now on, this guide says it after each one that is only on this computer.")
        print(f"NEXT: they open the page again, and look at it: {address}")


def main(*allowed):
    """allowed: the orders of the script that somebody runs. The delicate ones have their own, so that Claude Code asks before it runs them."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in allowed:
        commands.add_parser(name).add_argument("folder")
    for name, option, about in (("save", "--message", {"required": True}), ("show", "--version", {"type": int, "required": True}), ("back", "--to", {"type": int, "required": True}), ("upload", "--to", {})):
        if name in allowed:
            commands.choices[name].add_argument(option, **about)
    args = parser.parse_args()
    if args.command == "look":
        look(args.folder)
    elif args.command == "save":
        save(args.folder, args.message)
    elif args.command == "history":
        history(args.folder)
    elif args.command == "show":
        show(args.folder, args.version)
    elif args.command == "back":
        back(args.folder, args.to)
    else:
        upload(args.folder, args.to)


if __name__ == "__main__":
    speak()
    main("look", "save", "history", "show", "back", "upload")
