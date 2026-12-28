"""The care of the tables, without Fabric: which tables, what is proposed for each one, the notebook, and the schedules."""
import argparse
import ast
import copy
import datetime
import json
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills/new-project/scripts"))
import build
import care
import remove
from test_live import example, without_fabric  # noqa: F401


def with_care(tmp_path, monkeypatch, lang="es", via="files"):
    project = example(tmp_path, monkeypatch, lang, via=via)
    project.state |= {"live": copy.deepcopy(project.plan["live"]), "workspace_id": "W", "items": {"lakehouse": "L", "live_notebook": "N", "pipeline": "P"}}
    project.plan["care"] = care.propose(project, 7, False)
    build.definitions.write(project.folder / "plan.json", project.plan)
    project.save()
    return project


@pytest.mark.parametrize("lang", ["es", "en"])
def test_each_layer_has_its_own_care(tmp_path, monkeypatch, lang):
    project = with_care(tmp_path, monkeypatch, lang)
    assert not care.validate(project)
    tables, live = project.plan["care"]["tables"], project.plan["live"]
    assert [name for name, one in tables.items() if one["vorder"]] == [f"gold/{project.plan['gold']['table']}"]
    assert {name for name, one in tables.items() if one["auto"]} == {f"silver/{live['table']}", f"gold/{live['gold']}"}
    ast.parse("\n".join(line for line in care.notebook(project.plan).splitlines() if not line.startswith("%")))


def test_the_tables_of_a_kql_database_are_not_ours_to_care(tmp_path, monkeypatch, capsys):
    project = with_care(tmp_path, monkeypatch, via="eventhouse")
    assert not any(project.plan["live"]["table"] in name for name in project.plan["care"]["tables"])
    assert care.print_plan(project) and "KQL" in capsys.readouterr().out


def test_gold_of_somebody_else_is_not_touched(tmp_path, monkeypatch, capsys):
    project = with_care(tmp_path, monkeypatch)
    project.plan["destination"] = {"type": "Lakehouse", "existing": "Other"}
    assert f"gold/{project.plan['gold']['table']}" not in care.tables_of(project)
    assert any("not of this project" in problem for problem in care.validate(project))


@pytest.mark.parametrize("change, said", [({"keep": 1}, "care.keep"), ({"few": 1}, "care.few"), ({"tables": {}}, "empty"), ({"notebook": "zz/8"}, "care.notebook")])
def test_what_does_not_fit_is_said(tmp_path, monkeypatch, change, said):
    project = with_care(tmp_path, monkeypatch)
    project.plan["care"] |= change
    assert any(said in problem for problem in care.validate(project))


class Fabric:
    def __init__(self, monkeypatch, there=()):
        self.there, self.calls = list(there), []
        monkeypatch.setattr(care, "api", self.api)
        monkeypatch.setattr(care, "time_zone", lambda: "Romance Standard Time")

    def api(self, audience, path, body=None, method="post"):
        if body is None and method == "post":
            return {"value": self.there}
        self.calls.append((method, path, body))
        if body:
            self.there = [{"id": "S", "enabled": True, **body}]
            return self.there[0]


def asked(**changes):
    return argparse.Namespace(**{"what": "live", "every": "day", "at": "03:30", "on": "Sunday", "hours": 1, "until": None, "zone": None, "minutes": 15, **changes})


def test_a_schedule_is_made_changed_and_deleted(tmp_path, monkeypatch):
    project, fabric = with_care(tmp_path, monkeypatch), Fabric(monkeypatch)
    care.schedule(project.folder, asked())
    care.schedule(project.folder, asked(every="week", on="Monday"))
    care.schedule(project.folder, asked(every="hours", hours=2))
    care.unschedule(project.folder, "live")
    assert [method for method, *_ in fabric.calls] == ["post", "patch", "patch", "delete"]
    kinds = [body["configuration"] for *_, body in fabric.calls if body]
    assert [one["type"] for one in kinds] == ["Daily", "Weekly", "Cron"] and kinds[2]["interval"] == 120
    assert datetime.datetime.fromisoformat(kinds[2]["startDateTime"]) > datetime.datetime.now()  # in the past, Fabric runs it at once
    assert "live_notebook" not in json.loads((project.folder / "state.json").read_text(encoding="utf-8"))["schedules"]


def test_a_schedule_of_somebody_else_stays(tmp_path, monkeypatch):
    other = {"id": "X", "enabled": True, "configuration": {"type": "Daily", "times": ["01:00"], "localTimeZoneId": "UTC", "endDateTime": "2027-01-01T00:00:00"}}
    project, fabric = with_care(tmp_path, monkeypatch), Fabric(monkeypatch, [other])
    with pytest.raises(SystemExit, match="did not make"):
        care.schedule(project.folder, asked())
    care.unschedule(project.folder, "live")
    assert not fabric.calls


@pytest.mark.parametrize("change", [{"at": "3:30"}, {"at": "24:00"}, {"on": "Domingo"}, {"every": "hours", "hours": 0}, {"until": "2020-01-01"}, {"until": "mañana"}])
def test_a_schedule_that_cannot_be(tmp_path, monkeypatch, change):
    project, fabric = with_care(tmp_path, monkeypatch), Fabric(monkeypatch)
    with pytest.raises(SystemExit):
        care.schedule(project.folder, asked(**change))
    assert not fabric.calls


def test_what_fails_now_is_told_apart_from_what_failed_before(tmp_path, monkeypatch, capsys):
    project = with_care(tmp_path, monkeypatch)
    Fabric(monkeypatch)
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    run = lambda status, why=None: {"status": status, "startTimeUtc": now, "endTimeUtc": now, "failureReason": {"message": why} if why else None}
    history = {"live_notebook": [run("Failed", "bad date"), run("Failed", "bad date"), run("Completed")], "pipeline": [run("Completed"), run("Failed", "no network")]}
    monkeypatch.setattr(build.Project, "runs", lambda self, kind: history[kind])
    care.runs(project.folder, 7)
    said = capsys.readouterr().out
    assert "failing now, 2 time(s) in a row. Why: bad date" in said and "it has worked since then. Why: no network" in said and "1 piece(s) failing now" in said


def test_one_file_is_not_several(capsys):
    one = {"files": 1, "small": 1, "bytes": 6144, "disk_bytes": 12288, "vorder": 0, "optimize": None, "vacuum": None}
    care.print_facts({"silver/a": one | {"disk_files": 2}, "silver/b": one | {"disk_files": 3}, "silver/c": one | {"disk_files": 1}})
    said = capsys.readouterr().out
    assert " 1 file, 6 KB " in said and " 2 files, 6 KB " in said and " nothing " in said


def test_the_notebook_goes_with_the_project():
    assert "care_notebook" in remove.ORDER and "care_notebook" in build.KINDS


def test_a_notebook_left_by_a_cut_command_goes_the_next_time(tmp_path, monkeypatch):
    import os
    import time

    import fabric
    monkeypatch.setattr(fabric, "OPEN", tmp_path)
    for name, age in (("old", 3600), ("new", 10)):
        (tmp_path / f"{name}.txt").write_text(f"w.Workspace/{name}.Notebook", encoding="utf-8")
        os.utime(tmp_path / f"{name}.txt", (time.time() - age,) * 2)
    asked = []
    monkeypatch.setattr(fabric, "run", lambda *words: asked.append(words) or (0, ""))
    fabric.clear_old()
    assert asked == [("rm", "w.Workspace/old.Notebook", "-f")] and [one.name for one in tmp_path.iterdir()] == ["new.txt"]


def test_a_run_that_has_not_ended_does_not_hide_a_failure(tmp_path, monkeypatch, capsys):
    project = with_care(tmp_path, monkeypatch)
    Fabric(monkeypatch)
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    history = [{"status": "InProgress", "startTimeUtc": now}, *({"status": "Failed", "startTimeUtc": now, "endTimeUtc": now, "failureReason": {"message": "bad date"}} for _ in range(2))]
    monkeypatch.setattr(build.Project, "runs", lambda self, kind: history if kind == "live_notebook" else [])
    care.runs(project.folder, 7)
    said = capsys.readouterr().out
    assert "failing now, 2 time(s) in a row. Why: bad date" in said and "it has worked since then" not in said


def test_who_can_have_turned_a_schedule_off_and_where_the_reason_of_a_notebook_is(tmp_path, monkeypatch, capsys):
    project = with_care(tmp_path, monkeypatch)
    Fabric(monkeypatch, [{"id": "X", "enabled": False, "configuration": {"type": "Daily", "times": ["05:00"], "localTimeZoneId": "UTC", "endDateTime": "2027-01-01T00:00:00"}}])
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    reasons = {"live_notebook": "System cancelled the Spark session due to statement execution failures", "pipeline": "Operation on target Gold failed: `precios` cannot be resolved"}
    monkeypatch.setattr(build.Project, "runs", lambda self, kind: [{"status": "Failed", "startTimeUtc": now, "endTimeUtc": now, "failureReason": {"message": reasons[kind]}}])
    care.runs(project.folder, 7)
    said = capsys.readouterr().out
    assert "It is OFF. WARNING: somebody turned it off, or Fabric did, which does it after many failures in a row" in said
    assert f"Why: {reasons['live_notebook']} (it says only that its code failed: the reason is in the line of the pipeline" in said and f"Why: {reasons['pipeline']}\n" in said


def test_the_time_zone_outside_windows(tmp_path, monkeypatch):
    def no_tzutil(*words, **more):
        raise FileNotFoundError

    monkeypatch.setattr(care.subprocess, "run", no_tzutil)
    monkeypatch.setenv("TZ", "Europe/Madrid")
    assert care.time_zone() == "Romance Standard Time"
    monkeypatch.setenv("TZ", "Mars/Base")
    assert care.time_zone() is None
    project, fabric = with_care(tmp_path, monkeypatch), Fabric(monkeypatch)
    monkeypatch.setattr(care, "time_zone", lambda: None)
    with pytest.raises(SystemExit, match="--zone"):
        care.schedule(project.folder, asked())
    care.schedule(project.folder, asked(zone="Tokyo Standard Time"))
    assert fabric.calls[0][2]["configuration"]["localTimeZoneId"] == "Tokyo Standard Time"
