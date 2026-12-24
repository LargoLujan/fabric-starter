"""A Fabric that lives in memory: the few commands of its CLI that the scripts use, answered as the real one answers them."""
import json
import pathlib
import re
import uuid

import fabric
from conftest import begin

FILES = {"Notebook": "notebook-content.py", "DataPipeline": "pipeline-content.json"}  # the report and the model have several, and they are kept in "files"


def kept(name, files):
    """What Fabric keeps of a piece that has several files. It gives back a report as it came, but for its model. A model, in its own way."""
    if name.endswith(".SemanticModel"):
        return {path: content.replace(b"'", b"") + b"\n" for path, content in files.items()}
    return files | {"definition.pbir": files["definition.pbir"].replace(b"semanticmodelid=", b"Data Source=w;semanticmodelid=")}


class Database:
    """The KQL database of the live data, which has what its orders leave in it: silver can be half made. What enters bronze enters rows too, if it is there.
    The view has only what enters rows after it was made. failing: a piece of the order that it cannot do."""

    def __init__(self):
        self.bronze, self.rows, self.view, self.failing = [], None, None, None

    def define(self):
        """What its definition does: it makes what is missing, and does not touch what is there."""
        self.rows, self.view = [] if self.rows is None else self.rows, [] if self.view is None else self.view

    def enter(self, events, bronze=True):
        for table in (self.bronze if bronze else None, self.rows, self.view if self.rows is not None else None):
            if table is not None:
                table += [event for event in events if table is self.bronze or event.get("Momento")]

    def order(self, text):
        if self.failing and self.failing in text:
            raise ValueError(f"400 to {text}: it could not")
        if text.startswith(".drop materialized-view"):
            self.view = None
        elif text.startswith(".drop table"):
            self.rows = None
        elif self.rows is None and not text.startswith(".create-or-alter external"):
            raise ValueError(f"400 to {text}: the table is not there")
        elif text.startswith(".clear table"):
            self.rows = []
        elif text.startswith(".create-or-alter materialized-view"):
            self.define()
        elif text.startswith(".set-or-append"):
            self.enter(list(self.bronze), bronze=False)

    def ask(self, code, numbers):
        """What the notebook that speaks with it answers. numbers: what to say to its questions."""
        orders, questions = (json.loads(json.loads(found)) for found in re.findall(r'json\.loads\((".*")\)', code))
        try:
            for order in orders:
                self.order(order)
        except ValueError as error:
            return {"_error": str(error)}
        return numbers() if questions else {}


class FakeFabric:
    """items: {"cafe_2_silver.Notebook": {"id", "text"}}. story: what each question about a run answers, one after another; the last one stays.
    rows: the ones of each table, {"bronze/ventas": 371}. files: what was uploaded. leaves: what a notebook counts when it ends.
    Of the live data. way_in: how the Eventstream answers that it is, one after another too. events: the ones that it was sent, which wait there while it is
    closed. base: where they enter. asked: the code of the temporary notebooks, and answer: what each one does and says. read: what a notebook that never stops looking at the folder has read of
    each file, which is what it had the first time that its name was there: Spark does not look at the same name twice. The same of the files of new-data."""

    def __init__(self, monkeypatch, workspace="w"):
        self.workspace, self.items, self.runs, self.orders, self.story, self.checks, self.there, self.failing, self.clock = workspace, {}, {}, [], ["Completed"], {}, {}, {}, 0.0
        self.rows, self.files, self.read, self.leaves, self.exports = {}, {}, {}, {}, []
        self.way_in, self.events, self.sendings, self.asked, self.answer, self.base = ["Running"], [], 0, [], lambda code: {}, Database()
        monkeypatch.setattr(fabric, "run_now", self.run_now)
        self.wait = fabric.time.sleep
        monkeypatch.setattr(fabric.time, "sleep", self.sleep)
        begin(monkeypatch)

    def sleep(self, seconds):
        self.clock += seconds
        if seconds < 3:  # not for Fabric, but for this computer: in Windows, another program can have state.json open for a moment
            self.wait(seconds)

    def make(self, name, text=None):
        self.items[name] = {"id": str(uuid.uuid4()), "text": text or ("{}" if name.endswith(".DataPipeline") else "")}
        return self.items[name]["id"]

    def put(self, path, content):
        """A file of the lakehouse, by what goes after /Files/. A notebook sees it at once, unless its name is one of those that nobody looks at."""
        self.files[path] = content
        if path.startswith(("landing/live/", "landing/new/")) and not path.rpartition("/")[2].startswith(("_", ".")):
            self.read.setdefault(path, content)

    def flow(self):
        """What waits in the Eventstream enters, if it is open."""
        if self.way_in[-1] == "Running":
            self.base.enter(json.loads(json.dumps(self.events[len(self.base.bronze):])))

    def running(self, name, status="InProgress"):
        """A run that nobody of this computer started, such as the one of a schedule."""
        number = str(uuid.uuid4())
        self.runs.setdefault(self.items[name]["id"], []).insert(0, {"id": number, "status": status})
        return number

    def run_now(self, *words):
        order, target = words[0], words[1] if len(words) > 1 else ""
        name = target.split("/", 1)[1] if "/" in target else ""
        item, file = self.items.get(name), target.partition("/Files/")[2]
        if order == "auth":
            return 0, "Logged In: True"
        if order == "exists" and "/Tables/" in target and target.count("/") > 3 and target.rpartition("/")[0] not in self.there:  # a table whose schema is not there
            return 1, f"[NotFound] The path '{target}' could not be found"
        if order == "exists":
            return 0, "true" if item or target in self.there or file in self.files else "false"
        if order == "ls":
            return 0, "\n".join(f"{number:020}.json" for number in range(1 + self.sendings)) if name.endswith("/_delta_log") else "\n".join(self.items)
        if order == "config":
            return 0, "false"
        if order == "post":  # events that somebody sends to the Eventstream, which is not a command of the CLI
            self.events += [json.loads(one["Body"]) for one in json.loads(target)]
            self.sendings += 1
            self.flow()
            return 0, ""
        if order == "get" and not name:
            return 0, json.dumps({"id": "W", "capacityId": "C"}) if words[-1] == "." else "W"
        if order in ("get", "export") and not item:
            return 1, "[NotFound] The requested item could not be found"
        if order == "get":
            return 0, item["id"] if words[-1] == "id" else json.dumps({"defaultSchema": "dbo", "connectionString": "server", "serverFqdn": "server,1433", "databaseName": "base"})
        if order == "export":
            self.exports.append(name)
            for path, content in (item.get("files") or {FILES[name.rpartition(".")[2]]: item["text"].encode("utf-8")}).items():
                file = pathlib.Path(words[words.index("-o") + 1], name, path)
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(content.replace(b"\n", b"\r\n"))
            return 0, "exported"
        if order == "job":
            started = words[2].split("/", 1)[1]
            self.orders.append((order, started, *words[3:]))
            if started not in self.items:
                return 1, "[NotFound] The requested item could not be found"
            number = self.running(started, "NotStarted")
            if started.startswith("fabric_starter_look_"):  # a temporary notebook: it does its work, whoever is waiting for it
                self.asked.append(self.items[started]["text"])
                self.runs[self.items[started]["id"]][0]["answer"] = self.answer(self.asked[-1])
            return 0, f"Job instance '{number}' created"
        self.orders.append((order, name or target, *words[2:]))
        if order == "rm" and not file and any(run["status"] not in fabric.ENDED for runs in self.runs.values() for run in runs):
            self.orders.append(("rm too soon", name))  # what is still running would write it again
        if order == "import":
            if problem := self.failing.pop(name, None):
                return 1, problem
            text = next((file.read_text(encoding="utf-8") for file in pathlib.Path(words[words.index("-i") + 1]).glob("*-content.*")), "")
            if name.endswith(".Eventstream") and name not in self.items:
                self.way_in = ["Creating", "Creating", "Running"]
            if name.endswith(".Eventhouse") and name not in self.items:  # it brings a database with its name
                self.make(name.replace(".Eventhouse", ".KQLDatabase"))
            item = self.items.setdefault(name, {"id": str(uuid.uuid4())})
            item["text"], folder = text, pathlib.Path(words[words.index("-i") + 1])
            if name.endswith((".Report", ".SemanticModel")):
                item["files"] = kept(name, {file.relative_to(folder).as_posix(): file.read_bytes() for file in folder.rglob("*") if file.is_file()})
            if name.endswith(".KQLDatabase"):
                self.base.define()
            return 0, f"'{name}' imported"
        if order == "cp" and "/Files/checks/" in target:
            layer = target.rpartition("/")[2]
            if layer not in self.checks:
                return 1, "[NotFound] it is not there"
            pathlib.Path(words[2], layer).write_text(self.checks[layer], encoding="utf-8")
            return 0, "copied"
        if order == "cp" and "/_delta_log/" in target:
            rows = self.rows[target.split("/Tables/")[1].split("/_delta_log")[0]]
            pathlib.Path(words[2], target.rpartition("/")[2]).write_text(json.dumps({"add": {"path": "a", "stats": json.dumps({"numRecords": rows})}}), encoding="utf-8")
            return 0, "copied"
        if order == "cp" and ".Workspace/" in target:
            if not self.files.get(file):  # an empty one cannot be copied either
                return 1, "[NotFound] it is not there"
            pathlib.Path(words[2], target.rpartition("/")[2]).write_bytes(self.files[file])
            return 0, "copied"
        if order == "cp":  # first it makes it, empty, and then it fills it
            for content in (b"", pathlib.Path(target).read_bytes()):
                self.put(words[2].partition("/Files/")[2], content)
        if order == "mv":
            if file not in self.files:
                return 1, "[NotFound] it is not there"
            self.put(words[2].partition("/Files/")[2], self.files.pop(file))
        if order == "mkdir" and "/" not in name:
            if item:
                return 1, "[AlreadyExists] An item with the same name exists"
            self.make(name)
        elif order == "mkdir":
            if target in self.there:
                return 1, "Creating a new Directory...\n[PathAlreadyExists] The specified path already exists"
            self.there[target] = True
        if order == "rm" and (not item if "/" not in name else "/Tables/" in target and target not in self.there):
            return 1, "[NotFound] The requested item could not be found"
        if order == "rm":
            self.checks.pop(target.rpartition("/")[2], None)
            self.files.pop(file, None)
            self.runs.pop((self.items.pop(name, None) or {}).get("id"), None)
        if order == "api":
            try:
                return 0, json.dumps({"status_code": 200, "text": self.api(words[2], words[3])})
            except KeyError:
                return 0, json.dumps({"status_code": 404, "text": {"errorCode": "ItemNotFound"}})
        return 0, "done"

    def api(self, audience, path):
        if audience == "powerbi":
            if path.endswith("executeQueries"):
                return {"results": [{"tables": [{"rows": [self.model]}]}]}
            return {"value": [{"status": "Completed"}]}
        if path.endswith("/topology"):
            return {"sources": [{"id": "S", "name": "app"}], "destinations": [{"id": "D", "name": "bronze", "status": self.way_in.pop(0) if len(self.way_in) > 1 else self.way_in[0]}]}
        if path.endswith(("/pause", "/resume")):
            self.orders.append(("way in", path.rpartition("/")[2]))
            self.way_in = ["Pausing", "Paused"] if path.endswith("/pause") else ["Resuming", "Running"]
            self.flow()
            return {}
        if path.endswith("/connection"):
            return {"fullyQualifiedNamespace": "n.servicebus.windows.net", "eventHubName": "e", "accessKeys": {"primaryConnectionString": "SharedAccessKeyName=k;SharedAccessKey=YQ=="}}
        if "/eventhouses/" in path:
            name = next(name for name, item in self.items.items() if item["id"] == path.rpartition("/")[2])
            return {"properties": {"queryServiceUri": "https://u", "databasesItemIds": [self.items[name.replace(".Eventhouse", ".KQLDatabase")]["id"]]}}
        if "/jobs/execute/instances/" in path:
            return {"properties": {"exitValue": json.dumps(self.runs[path.split("/")[3]][0]["answer"])}}
        if "/instances?jobType=" in path:  # the ones that the CLI does not know how to run: its answer has no number
            self.runs.setdefault(path.split("/")[3], []).insert(0, {"id": str(uuid.uuid4()), "status": "NotStarted"})
            return {}
        if path.endswith("queryactivityruns"):
            return {"value": [{"activityName": name, "status": "Succeeded", "durationInMs": 61000} for name in self.steps]}
        if not any(item["id"] == path.split("/")[3] for item in self.items.values()):  # it was deleted, and its runs with it
            raise KeyError(path)
        if path.count("/") == 3:  # the item itself, by its number
            return {"id": path.split("/")[3], "displayName": next(name for name, item in self.items.items() if item["id"] == path.split("/")[3]).rpartition(".")[0]}
        runs = self.runs.get(path.split("/")[3], [])
        if path.endswith("/instances"):
            return {"value": runs}
        if path.endswith("/cancel"):  # it takes a moment
            self.orders.append(("cancel", next(name for name, item in self.items.items() if item["id"] == path.split("/")[3])))
            next(run for run in runs if run["id"] == path.split("/")[-2])["status"], self.story = "Cancelling", ["InProgress", "Cancelled"]
            return {}
        one = next(run for run in runs if run["id"] == path.rpartition("/")[2])
        one["status"] = self.story.pop(0) if len(self.story) > 1 else self.story[0]
        if one["status"] == "Completed":
            self.checks |= {f"{layer}.json": json.dumps(facts() if callable(facts) else facts) for layer, facts in self.leaves.items()}
        return one

    steps, model = ["Bronze", "Silver", "Gold"], {}

    def said(self, order):
        """The names of what was done with one order."""
        return [name for kind, name, *_ in self.orders if kind == order]
