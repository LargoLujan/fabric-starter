"""A Fabric that lives in memory: the few commands of its CLI that the scripts use, answered as the real one answers them."""
import base64
import json
import math
import pathlib
import re
import uuid

import fabric
from conftest import begin

FILES = {"Notebook": "notebook-content.py", "DataPipeline": "pipeline-content.json"}  # the report and the model have several, and they are kept in "files"
REFUSED = {403: {"errorCode": "InsufficientPrivileges", "message": "The caller does not have sufficient permissions to perform this operation"},
           404: {"errorCode": "ItemNotFound"}, 429: {"errorCode": "RequestBlocked", "message": "Request is blocked by the upstream service"}}


def kept(name, files, workspace):
    """What Fabric keeps of a piece that has several files. It gives back a report as it came, but for its model. A model, in its own way: the same, if it comes like that."""
    if name.endswith(".SemanticModel"):
        return {path: content.replace(b"'", b"").rstrip(b"\n") + b"\n\n" for path, content in files.items()}
    return files | {"definition.pbir": re.sub(rb'"(Data Source=[^;]*;)?semanticmodelid=', f'"Data Source={workspace};semanticmodelid='.encode("utf-8"), files["definition.pbir"])}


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
    each file, which is what it had the first time that its name was there: Spark does not look at the same name twice. The same of the files of new-data.
    given: the pieces whose files it was asked for. sent, in an item: its files as they were sent, byte by byte.
    workspace and number: its name and its id. also makes another workspace, with everything of its own: what is made in one is not in the other. areas: all of them.
    calls: what its API was asked, in order: (method, address, body). reply: what it answers to something, instead of the usual, such as a 403 or a 429.
    model: the row that the semantic model answers. Or a function, which gets the DAX of the question and gives its rows."""

    def __init__(self, monkeypatch, workspace="w", number="W"):
        self.areas, self.calls, self.replies = [], [], []
        self.empty(workspace, number)
        monkeypatch.setattr(fabric, "run_now", self.run_now)
        self.wait = fabric.time.sleep
        monkeypatch.setattr(fabric.time, "sleep", self.sleep)
        begin(monkeypatch)

    def empty(self, workspace, number):
        """A workspace with nothing in it."""
        self.workspace, self.items, self.runs, self.orders, self.story, self.checks, self.there, self.failing, self.clock = workspace, {}, {}, [], ["Completed"], {}, {}, {}, 0.0
        self.rows, self.files, self.read, self.leaves, self.given = {}, {}, {}, {}, []
        self.way_in, self.events, self.sendings, self.asked, self.answer, self.base = ["Running"], [], 0, [], lambda code: {}, Database()
        self.number = number
        self.areas.append(self)

    def also(self, workspace, number=None):
        """Another workspace of the same Fabric, and it is empty. What its notebooks count and what its model answers are the same as here, until the test says something else: they are the same
        notebooks. Its orders are its own, and the calls to the API are all together. For addresses that are not mixed up, give another number to the first one too, before anything is made in it."""
        other = object.__new__(type(self))
        other.areas, other.calls, other.replies, other.wait = self.areas, self.calls, self.replies, self.wait
        other.empty(workspace, number or str(uuid.uuid4()))
        other.leaves, other.rows, other.model, other.steps, other.answer = dict(self.leaves), dict(self.rows), self.model, self.steps, self.answer
        return other

    def reply(self, where, text=None, method=None, status=200, headers=None, times=math.inf):
        """What the API answers from now on when the address has these words, whatever the workspace. text: also a function, which gets the body of the question. method: only to this one, such as GET.
        times: only so many, and then the usual. The last reply that was given goes first."""
        self.replies.insert(0, {"where": where, "text": REFUSED.get(status, {}) if text is None else text, "method": method, "status": status, "headers": headers or {}, "times": times})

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

    def area(self, workspace=None, number=None):
        """The workspace with this name, or with this number. If there is only one, it is that one, whatever the order says."""
        return self if len(self.areas) < 2 else next((area for area in self.areas if workspace == area.workspace or number == area.number), None)

    def run_now(self, *words):
        """What fab answers. Each workspace does what is for it, and the first one what is for none."""
        if words[0] == "api":
            return self.asks(*words)
        named = next((found for word in words[1:] if (found := re.match(r"([^/\\]+)\.Workspace(/|$)", word))), None)
        area = self.area(workspace=named.group(1)) if named else self
        if area:
            return area.does(*words)
        return (0, "false") if words[0] == "exists" else (1, f"[NotFound] The Workspace '{named.group(1)}.Workspace' could not be found")

    def asks(self, *words):
        """What fab api answers: the number of the answer, its text and, if they are asked for, its headers. With a 403 or a 429 it ends well too: it is an answer like any other.
        The real one asks some of them again by itself, when a 429 says how long to wait."""
        path, method, body = words[3], words[words.index("-X") + 1].upper() if "-X" in words else "GET", words[words.index("-i") + 1] if "-i" in words else None
        if body is not None:
            body = json.loads(body if body.startswith("{") else pathlib.Path(body).read_text(encoding="utf-8"))
        self.calls.append((method, path, body))
        found = re.search(r"(?:workspaces|groups)/([^/?]+)", path)
        area, status, headers = self.area(number=found.group(1)) if found else self, 200, {}
        if said := next((one for one in self.replies if one["where"] in path and one["method"] in (None, method) and one["times"] > 0), None):
            said["times"] -= 1
            status, headers, text = said["status"], said["headers"], said["text"](body) if callable(said["text"]) else said["text"]
        elif not area:
            status, text = 404, {"errorCode": "WorkspaceNotFound"}
        else:
            try:
                text = area.says(method, words[2], path, body)
            except KeyError:
                status, text = 404, REFUSED[404]
            except ValueError as error:
                status, text = 400, {"errorCode": str(error)}
            except IndexError:
                raise AssertionError(f"this Fabric does not know what to answer to {method} {path}: tell it with reply") from None
        return 0, json.dumps({"status_code": status, **({"headers": headers} if "--show_headers" in words else {}), "text": text})

    def says(self, method, audience, path, body):
        """The usual answer. What only needs the address is in api, and here is the rest: a question to the model, when the test has a function for it, the description of an item and its schedules."""
        if callable(self.model) and path.endswith("executeQueries"):
            rows = self.model(body["queries"][0]["query"])
            return {"results": [{"tables": [{"rows": [{name: value for name, value in row.items() if value is not None} for row in (rows if isinstance(rows, list) else [rows])]}]}]}  # what is empty does not come
        if method == "POST" and re.fullmatch("workspaces/[^/]+/items", path):  # an item that fab does not know, made with its files
            name = f"{body['displayName']}.{body['type']}"
            if body["type"] == "PaginatedReport" and "format" in body["definition"]:
                raise ValueError("InvalidDefinitionFormat")  # its page says to send PaginatedReportDefinition, and this is what the real one answered to it in December 2026
            if name in self.items:
                raise ValueError("ItemDisplayNameAlreadyInUse")
            self.make(name)
            return self.written(name, body)
        if "/schedules" not in path and method not in ("PATCH", "DELETE") and not path.endswith("/updateDefinition"):
            return self.api(audience, path)
        name = {item["id"]: name for name, item in self.items.items()}[path.split("/")[3]]
        if path.endswith("/updateDefinition"):
            return self.written(name, body)
        if method == "DELETE" and "/schedules" not in path:
            self.orders.append(("delete", name))
            return "(Empty)" if self.items.pop(name) else None
        if "/schedules" not in path:
            assert method == "PATCH" and list(body) == ["description"], f"this Fabric does not know how to do {method} {path} {body}: tell it with reply"
            self.items[name] |= body
            return self.about(name)
        there, number = self.items[name].setdefault("schedules", {}), path.partition("/schedules")[2].strip("/")
        if method == "GET":
            return {"value": list(there.values())}
        if method == "DELETE":
            return "(Empty)" if there.pop(number) else None
        number = number or str(uuid.uuid4())
        there[number] = there.get(number, {}) | body | {"id": number}
        return there[number]

    def written(self, name, body):
        """The files that somebody gives to the API for an item stay in it, as the ones of an import. Fabric gives a paginated report back as it came."""
        self.orders.append(("definition", name))
        self.items[name]["sent"] = self.items[name]["files"] = {part["path"]: base64.b64decode(part["payload"]) for part in body["definition"]["parts"]}
        return self.about(name)

    def reports_of(self, model):
        """The names of the reports that use this model. Each one has its number in its own files or, if a test made it by hand, in "model"."""
        written = lambda item: item.get("model") or (item.get("files") or {}).get("definition.pbir", b"").decode("utf-8")  # noqa: E731
        return [name for name, item in self.items.items() if name.endswith(".Report") and model and model in written(item)]

    def about(self, name):
        """What the API says of an item."""
        kind = name.rpartition(".")
        return {"id": self.items[name]["id"], "displayName": kind[0], "type": kind[2], "description": self.items[name].get("description", ""), "workspaceId": self.number}

    def does(self, *words):
        order, target = words[0], words[1] if len(words) > 1 else ""
        name = target.split("/", 1)[1] if "/" in target else ""
        item, file = self.items.get(name), target.partition("/Files/")[2]
        if order == "auth":
            return 0, "Logged In: True"
        if order == "exists" and "/Tables/" in target and target.count("/") > 3 and target.rpartition("/")[0] not in self.there:  # a table whose schema is not there
            return 1, f"[NotFound] The path '{target}' could not be found"
        if order == "exists":
            return 0, "true" if item or target in self.there or file in self.files or target == f"{self.workspace}.Workspace" else "false"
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
            return 0, json.dumps({"id": self.number, "capacityId": "C"}) if words[-1] == "." else self.number
        if order == "get" and not item:
            return 1, "[NotFound] The requested item could not be found"
        if order == "get":
            server, database = ("server", "base") if self.number == "W" else (f"server-{self.number[:8]}", f"base-{item['id']}")  # the real one gives another address in each workspace, and a database has its id in its name
            return 0, item["id"] if words[-1] == "id" else json.dumps({"defaultSchema": "dbo", "connectionString": server, "serverFqdn": f"{server},1433", "databaseName": database})
        if order == "job":
            started = words[2].split("/", 1)[1]
            self.orders.append((order, started, *words[3:]))
            if started not in self.items:
                return 1, "[NotFound] The requested item could not be found"
            number = self.running(started, "NotStarted")
            self.runs[self.items[started]["id"]][0]["full"] = "full:bool=true" in words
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
            item["sent"] = {file.relative_to(folder).as_posix(): file.read_bytes() for file in folder.rglob("*") if file.is_file()}
            if name.endswith((".Report", ".SemanticModel")):
                item["files"] = kept(name, item["sent"], self.workspace)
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
        if order == "rm" and item and "/" not in name and any(item["id"] in one["text"] for other, one in self.items.items() if other.endswith(".DataPipeline")):  # a pipeline holds what it starts
            return 1, "[ItemHasAssociations] The item can't be deleted"
        if order == "rm":
            self.checks.pop(target.rpartition("/")[2], None)
            self.files.pop(file, None)
            gone = (self.items.pop(name, None) or {}).get("id")
            self.runs.pop(gone, None)
            for report in self.reports_of(gone) if name.endswith(".SemanticModel") else []:  # a model takes with it the reports that use it, also the ones that somebody made by hand
                self.items.pop(report)
        return 0, "done"

    def api(self, audience, path):
        if audience == "powerbi":
            if path.endswith("executeQueries"):
                return {"results": [{"tables": [{"rows": [self.model]}]}]}
            if path.endswith("/reports"):
                return {"value": [{"id": self.items[name]["id"], "name": name.rpartition(".")[0], "datasetId": item["id"]} for model, item in self.items.items() if model.endswith(".SemanticModel") for name in self.reports_of(item["id"])]}
            if path == "availableFeatures":  # the example of its page, which says nothing about the license
                return {"features": [{"name": "embedTrial", "state": "Enabled", "extendedState": "Enabled", "additionalInfo": {"usage": 65}}]}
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
            return {"properties": {"queryServiceUri": "https://u", "databasesItemIds": [item["id"] for name, item in self.items.items() if name.endswith(".KQLDatabase")]}}
        if "/jobs/execute/instances/" in path:
            return {"properties": {"exitValue": json.dumps(self.runs[path.split("/")[3]][0]["answer"])}}
        if "/instances?jobType=" in path:  # the ones that the CLI does not know how to run: its answer has no number
            self.runs.setdefault(path.split("/")[3], []).insert(0, {"id": str(uuid.uuid4()), "status": "NotStarted"})
            return {}
        if path.endswith("queryactivityruns"):
            return {"value": [{"activityName": name, "status": "Succeeded", "durationInMs": 61000} for name in self.steps]}
        if path == "workspaces" or re.fullmatch("workspaces/[^/]+", path):
            areas = [{"id": area.number, "displayName": area.workspace, "type": "Workspace", "capacityId": "C"} for area in self.areas if path == "workspaces" or area is self]
            return {"value": areas} if path == "workspaces" else areas[0]
        if re.fullmatch("workspaces/[^/]+/items", path):
            return {"value": [self.about(name) for name in self.items]}
        number = path.split("/")[3]
        name = {item["id"]: name for name, item in self.items.items()}[number]  # if it was deleted, its runs went with it
        if path.count("/") == 3:  # the item itself, by its number
            return self.about(name)
        if path.endswith("/getDefinition"):
            self.given.append(name)
            files = self.items[name].get("files") or {FILES[name.rpartition(".")[2]]: self.items[name]["text"].encode("utf-8")}
            return {"definition": {"parts": [{"path": file, "payload": base64.b64encode(content.replace(b"\n", b"\r\n")).decode("ascii")} for file, content in reversed(files.items())]}}  # in its own order
        runs = self.runs.get(number, [])
        if path.endswith("/instances"):
            return {"value": runs}
        if path.endswith("/cancel"):  # it takes a moment
            self.orders.append(("cancel", name))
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
