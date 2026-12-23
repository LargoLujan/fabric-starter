"""The Eventstream of the live data, without Fabric: what it is asked to do, how events are sent, and that its key stays in memory."""
import ast
import json
import pathlib
import sys
import urllib.error

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills/new-project/scripts"))
import build
import door
import live
import remove
import streams
from test_live import example, without_fabric  # noqa: F401  (the second one works by itself in each test)

SECRET = "c2VjcmV0LW9mLXRoZS1kb29y"


def with_door(tmp_path, monkeypatch, lang="es", **changes):
    project = example(tmp_path, monkeypatch, lang, via="eventstream", **changes)
    project.state |= {"live": project.plan["live"], "items": {"live_stream": "E", "live_notebook": "N", "lakehouse": "L"}}
    project.save()
    return project


class Service:
    """The Eventstream seen from outside: it keeps what it is sent, or answers with the errors it is told to."""

    def __init__(self, monkeypatch, errors=(), status="Running", debug="false"):
        self.requests, self.errors, self.status, self.writings = [], list(errors), status, {"0.json"}
        monkeypatch.setattr(door, "api", self.api)
        monkeypatch.setattr(door, "run", lambda *args: (0, debug) if args[:2] == ("config", "get") else (0, " ".join(self.writings)))
        monkeypatch.setattr(door.urllib.request, "urlopen", self.open)
        monkeypatch.setattr(door.time, "sleep", lambda seconds: None)

    def api(self, audience, path, *_):
        if path.endswith("/connection"):
            return {"fullyQualifiedNamespace": "Name.servicebus.windows.net", "eventHubName": "es_1", "accessKeys": {
                "primaryKey": SECRET, "primaryConnectionString": f"Endpoint=sb://name.servicebus.windows.net/;SharedAccessKeyName=key_1;SharedAccessKey={SECRET}==;EntityPath=es_1"}}
        return {"sources": [{"id": "S", "name": "app", "status": "Running"}], "destinations": [{"id": "D", "name": "bronze", "status": self.status}]}

    def open(self, request, timeout):
        if self.errors:
            raise self.errors.pop(0)
        self.requests.append(request)
        self.writings.add(f"{len(self.requests)}.json")
        return open(pathlib.Path(__file__), "rb")

    def events(self):
        return [json.loads(one["Body"]) for request in self.requests for one in json.loads(request.data)]


def answer(code):
    return urllib.error.HTTPError("u", code, "no", {}, None)


@pytest.mark.parametrize("lang", ["es", "en"])
def test_everything_enters_as_text_with_its_name(tmp_path, monkeypatch, lang):
    project = with_door(tmp_path, monkeypatch, lang)
    assert not live.validate(project.plan, project.state)
    made = door.topology(project.plan, "W", "L")
    text = made["operators"][0]["properties"]["query"]
    for name, column in project.plan["live"]["columns"].items():
        assert f"TRY_CAST([{column['original']}] AS nvarchar(max)) AS [{name}]" in text
    assert made["destinations"][0]["properties"]["deltaTable"] == project.plan["live"]["table"] and made["destinations"][0]["properties"]["schema"] == "bronze"
    names = {one["name"] for part in ("sources", "streams", "operators") for one in made[part]}
    assert all(node["name"] in names for part in ("streams", "operators", "destinations") for one in made[part] for node in one["inputNodes"])


def test_the_notebook_does_not_write_bronze(tmp_path, monkeypatch):
    project = with_door(tmp_path, monkeypatch)
    code = streams.notebook(project.plan)
    ast.parse("\n".join(line for line in code.splitlines() if not line.startswith("%")))
    assert "BY_EVENTSTREAM = True" in code
    project.plan["live"]["via"] = "files"
    assert "BY_EVENTSTREAM = False" in streams.notebook(project.plan)


@pytest.mark.parametrize("change, problem", [({"raw": False}, "live.raw has to be true"), ({"stream": "a/b"}, "live.stream needs"), ({"via": "kafka"}, "live.via has to be")])
def test_what_an_eventstream_cannot_do(tmp_path, monkeypatch, change, problem):
    project = with_door(tmp_path, monkeypatch)
    project.plan["live"] |= change
    assert any(problem in one for one in live.validate(project.plan))


@pytest.mark.parametrize("original", ["a]b", "_sent"])
def test_columns_that_an_eventstream_cannot_read(tmp_path, monkeypatch, original):
    project = with_door(tmp_path, monkeypatch)
    next(iter(project.plan["live"]["columns"].values()))["original"] = original
    assert any("the columns that arrive cannot" in one for one in live.validate(project.plan))


def test_a_column_with_a_name_that_fabric_adds(tmp_path, monkeypatch):
    project = with_door(tmp_path, monkeypatch)
    columns = project.plan["live"]["columns"]
    columns["PartitionId"] = dict(next(iter(columns.values())), original="Partition")
    assert any("Fabric adds those" in one for one in live.validate(project.plan))


def test_the_way_in_does_not_change_later(tmp_path, monkeypatch):
    project = with_door(tmp_path, monkeypatch)
    before = json.loads(json.dumps(project.state))
    project.plan["live"] = project.plan["live"] | {"via": "files"}
    assert any("live.via" in one for one in live.validate(project.plan, before))
    old = {name: value for name, value in project.plan["live"].items() if name not in ("via", "stream")}  # made before there were Eventstreams
    assert not live.validate(project.plan, {"live": old})


def test_the_events_are_sent_and_counted(tmp_path, monkeypatch, capsys):
    project, service = with_door(tmp_path, monkeypatch), Service(monkeypatch)
    live.upload(project, live.example_of(project))
    one = project.state["live_files"][0]
    assert one["events"] == 8 and [event["_sent"] for event in service.events()] == [one["file"]] * 8
    assert "in bronze: yes" in capsys.readouterr().out
    assert "_sent" not in pathlib.Path(one["local"]).read_text(encoding="utf-8")
    assert live.expected(project)["events"] == 8


def test_the_key_is_never_shown_or_kept(tmp_path, monkeypatch, capsys):
    project, service = with_door(tmp_path, monkeypatch), Service(monkeypatch)
    live.upload(project, live.example_of(project))
    service.errors = [answer(403)]
    with pytest.raises(SystemExit) as stopped:
        live.upload(project, live.example_of(project, 2))
    shown = "".join(capsys.readouterr()) + str(stopped.value)
    kept = "".join(file.read_text(encoding="utf-8", errors="ignore") for file in tmp_path.rglob("*") if file.is_file())
    for secret in (SECRET, "SharedAccess", "sig="):
        assert secret not in shown and secret not in kept
    assert SECRET not in service.requests[0].headers["Authorization"]


def test_it_does_not_ask_for_the_key_if_fab_writes_what_it_receives(tmp_path, monkeypatch):
    project, service = with_door(tmp_path, monkeypatch), Service(monkeypatch, debug="true")
    with pytest.raises(SystemExit, match="debug_enabled false"):
        live.upload(project, live.example_of(project))
    assert not service.requests and "live_files" not in project.state


def test_a_sending_without_an_answer_is_repeated(tmp_path, monkeypatch):
    project, service = with_door(tmp_path, monkeypatch), Service(monkeypatch, errors=[urllib.error.URLError("cut"), answer(503)])
    live.upload(project, live.example_of(project))
    assert len(service.events()) == 8


def test_a_long_file_goes_in_parts():
    lines = ["x" * 100] * 1200 + ["y" * 150_000] * 2
    parts = list(door.batches(lines))
    assert [line for part in parts for line in part] == lines
    assert all(len(part) <= door.BATCH and sum(map(len, part)) <= door.BATCH_BYTES for part in parts)


def test_paused_it_waits(tmp_path, monkeypatch, capsys):
    project = with_door(tmp_path, monkeypatch)
    Service(monkeypatch, status="Paused")
    live.upload(project, live.example_of(project))
    assert "one day at most" in capsys.readouterr().out


@pytest.mark.parametrize("in_bronze, words", [({"a": 8}, "Match: yes"), ({"a": 7}, "WARNING: 1 were not in bronze"), ({"a": 9}, "1 of them entered twice"), ({}, "WARNING: 8 were not in bronze")])
def test_what_was_sent_against_bronze(tmp_path, monkeypatch, capsys, in_bronze, words):
    project = with_door(tmp_path, monkeypatch)
    project.state["live_files"] = [{"file": "a", "events": 8, "sent": "2026-12-23T10:00:00+00:00"}]
    live.report_door(project, {"events": sum(in_bronze.values()) + 2, "sent": in_bronze, "counted": "2026-12-23T11:00:00+00:00"})
    shown = capsys.readouterr().out
    assert words in shown and "Sent from another place: 2" in shown


def test_what_was_sent_after_the_numbers_is_not_missing(tmp_path, monkeypatch, capsys):
    project = with_door(tmp_path, monkeypatch)
    project.state["live_files"] = [{"file": "a", "events": 8, "sent": "2026-12-23T10:00:00+00:00"}, {"file": "b", "events": 4, "sent": "2026-12-23T12:00:00+00:00"}]
    live.report_door(project, {"events": 8, "sent": {"a": 8}, "counted": "2026-12-23T11:00:00+00:00"})
    shown = capsys.readouterr().out
    assert "Match: yes" in shown and "WARNING" not in shown and "Sent after these numbers: 4" in shown


def test_the_eventstream_is_made_once(tmp_path, monkeypatch):
    project = with_door(tmp_path, monkeypatch)
    Service(monkeypatch)
    monkeypatch.setattr(build.Project, "ours", lambda self, kind: True)
    monkeypatch.setattr(build.Project, "publish", lambda *args: pytest.fail("it would change its address"))
    live.open_door(project)


def test_it_is_deleted_before_its_table(tmp_path, monkeypatch):
    project = with_door(tmp_path, monkeypatch)
    assert project.path("live_stream") == "w.Workspace/cafe_5_eventos.Eventstream"
    assert remove.ORDER.index("live_stream") < remove.ORDER.index("live_notebook") < remove.ORDER.index("lakehouse")


def test_two_fab_at_the_same_time_are_explained(monkeypatch):
    import fabric
    asked = []
    monkeypatch.setattr(fabric.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(fabric, "run_now", lambda *args: asked.append(args) or (1, fabric.BUSY))
    assert "running twice at the same time" in fabric.run("import", "x")[1] and len(asked) == 1  # it could have arrived
    monkeypatch.setattr(fabric, "run_now", lambda *args: asked.append(args) or ((1, fabric.BUSY) if len(asked) < 3 else (0, "true")))
    assert fabric.run("exists", "x") == (0, "true")


@pytest.mark.parametrize("lang, words", [("es", ["momento: 31/12/2026 09:05", "precio con coma y entre comillas"]), ("en", ["moment: 2026-12-31"])])
def test_the_plan_says_how_the_values_are_written(tmp_path, monkeypatch, capsys, lang, words):
    project = with_door(tmp_path, monkeypatch, lang)
    capsys.readouterr()
    live.print_plan(project.plan)
    shown = capsys.readouterr().out
    assert all(word in shown for word in words) and ("0.125" in shown) == (lang == "es")
