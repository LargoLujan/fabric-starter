"""The commands of the live data, with a Fabric that lives in memory: the three ways in, and what the same command does if the one before was cut."""
import contextlib
import json
import pathlib
import shutil
import sys
import types

import pytest

import build
import definitions
import door
import fabric
import live
from conftest import begin
from test_steps import Cut, built, every_cut, every_end, state_of

LEFT_OVER = {"live_applying", "live_running", "live_full", "live_off", "live_shut", "live_before", "live_remake", "live_made", "running", "creating", "creating_since"}


def do(folder, command, *more, monkeypatch):
    """A command of the guide, as the person runs it."""
    begin(monkeypatch, fabric.PATIENCE)
    monkeypatch.setattr(sys, "argv", ["live_data.py", command, str(folder), *more])
    live.main()


def with_live(tmp_path, monkeypatch, via, *done):
    """The example until gold, with the plan of its live data, and the commands of it that are done. What the notebook or the database counts comes from what really arrived."""
    folder, there = built(tmp_path, monkeypatch, "model")
    project = build.Project(folder)
    origin = live.example_of(project)
    project.plan["live"] = live.propose(project.plan, origin, live.sources.look(origin)) | {"via": via}
    project.plan["live"]["join"] = live.join_of(project.plan, project.plan["live"])
    definitions.write(folder / "plan.json", project.plan)

    def arrived():
        """Every event that is there, with the name of its file or of its sending."""
        if via != "files":
            return [(event["_sent"], event) for event in there.base.bronze]
        return [(name, json.loads(line)) for name, text in there.read.items() for line in text.decode("utf-8").splitlines()]

    def counted():
        now, totals = arrived(), live.expected(build.Project(folder))["totals"]
        good = [event for _, event in now if event.get("Momento")]
        different = len({event["Id venta"] for event in good})
        sums = {definitions.measure_column(project.plan, measure): totals[measure["name"]] for measure in project.plan["live"]["measures"]}
        return {"arrived": {"files": len({name for name, _ in now}), "events": len(now), "aside": {"without a time that can be read": len(now) - len(good)} if len(now) > len(good) else {}, "repeated": len(good) - different, "same_key_other_values": 0,
                            "not_readable": {}, "sent": {name: sum(one == name for one, _ in now) for name, _ in now}, "counted": "2999-01-01T00:00:00+00:00"},
                "silver": {"before": 0, "now": different, "expected": different},
                "gold": {"rows": 6, "windows": 4, "open": 1, "newest": "None", "clock": "None", "late": 0, "late_windows": [], "wrong_windows": 0, "without_match": 0}, "totals_in_silver": sums, "totals_in_gold": sums}

    def numbers():
        """What the KQL database says: of bronze and of silver, each one from what it has."""
        now, file = counted(), tmp_path / "in silver.json"
        file.write_text("\n".join(map(json.dumps, there.base.view)), encoding="utf-8")
        silver = live.expected(types.SimpleNamespace(state={"live": project.plan["live"], "live_files": [{"local": str(file), "sent": "2999-01-01T00:00:00+00:00"}]}))
        every = {"bronze": {"events": now["arrived"]["events"]}, "valid": {"events": now["silver"]["now"] + now["arrived"]["repeated"]}, "keys": {"Count": now["silver"]["now"]}, "changed": {"Count": 0}, "silver": {"events": silver["events"]},
                 "silver_totals": silver["totals"], "gold": {"rows_": 6, "windows": 4, "events": silver["events"]}, "gold_totals": silver["totals"]}
        rows = [(name, facts) for name, facts in every.items()] + [("sent", {"sent": name, "events": number}) for name, number in now["arrived"]["sent"].items()] + [("aside", {"_why": why, "events": number}) for why, number in now["arrived"]["aside"].items()]
        return {"numbers": [{"_name": name, "_found": json.dumps(facts)} for name, facts in rows]}

    there.leaves, there.answer = {"live": counted}, lambda code: there.base.ask(code, numbers)
    monkeypatch.setattr(door.urllib.request, "urlopen", lambda request, timeout: contextlib.nullcontext(fabric.run_now("post", request.data.decode("utf-8"))))
    for command in done:
        do(folder, *command.split(), monkeypatch=monkeypatch)
    there.orders.clear()
    return folder, there


def runs_of(there):
    return [one["status"] for one in there.runs.get(there.items.get("cafe_4_directo.Notebook", {}).get("id"), [])]


def in_the_folder(there):
    """The files that arrived, without the ones that nobody looks at."""
    return {name: text for name, text in there.files.items() if name.startswith("landing/live/") and not name.rpartition("/")[2].startswith("_")}


def as_it_should(folder, there, said, where, events, notebooks=()):
    """After any command: the same items here and in Fabric, nothing half done, each event once and every number equal."""
    project = build.Project(folder)
    assert not LEFT_OVER & set(project.state), where
    late = {name for name in there.items if name.startswith("fabric_starter_look_")}  # a temporary notebook whose order arrived after everything: it is written down, and deleted later
    assert {project.path(kind).split("/")[1]: number for kind, number in project.state["items"].items()} == {name: item["id"] for name, item in there.items.items() if name not in late}, where
    assert not late or " late " in where and late <= {f"{note.stem}.Notebook" for note in fabric.OPEN.glob("*.txt")}, where
    assert "NO, something is wrong" not in said and not any(one.get("left") for one in project.state["live_files"]), where
    assert there.way_in[-1] == "Running" and there.read == in_the_folder(there), where  # each file was whole from the moment that it was there
    if there.base.rows is not None:  # silver has everything that bronze has, and nothing twice
        entered = sorted(event["Id venta"] for event in there.base.bronze if event.get("Momento"))
        assert [sorted(event["Id venta"] for event in table) for table in (there.base.rows, there.base.view)] == [entered] * 2 and len(there.base.bronze) == len(there.events), where
    if notebooks != ():
        assert runs_of(there) == notebooks, where
    if events:
        assert f"{events} in silver + 0 repeated + 0 set aside. Match: yes" in said, where


@pytest.mark.parametrize("via, how", [("files", "after"), ("files", "late"), ("files", "halfway"), ("eventstream", "before"), ("eventstream", "after"), ("eventhouse", "after"), ("eventhouse", "late")])
def test_an_apply_that_was_cut(tmp_path, monkeypatch, capsys, via, how):
    folder, there = with_live(tmp_path, monkeypatch, via)
    for said, where in every_cut(folder, there, how, lambda: do(folder, "apply", monkeypatch=monkeypatch), monkeypatch, capsys):
        sent_twice = via != "files" and len(there.events) == 16  # its answer was lost, so it was sent again: silver has it once
        as_it_should(folder, there, said, where, 0 if sent_twice else 8, ["Completed"] if via != "eventhouse" else [])
        assert len(state_of(folder)["live_files"]) == 1 and (via != "files" or len(in_the_folder(there)) == 1), where


@pytest.mark.parametrize("via", ["files", "eventstream", "eventhouse"])
def test_the_live_data_from_the_beginning_to_the_end(tmp_path, monkeypatch, capsys, via):
    folder, there = with_live(tmp_path, monkeypatch, via)
    capsys.readouterr()
    do(folder, "apply", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert said.startswith(build.LOOKING) and "8 in silver + 0 repeated" in said and "open it: https://" in said, said
    do(folder, "send", "--example", monkeypatch=monkeypatch)  # an Eventhouse works by itself: there is nothing to load, or to turn on
    assert ("next step: run, which shows the numbers. The events enter by themselves" if via == "eventhouse" else "nothing is loaded yet: run, or on") in capsys.readouterr().out
    do(folder, "run", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    as_it_should(folder, there, said, said, 0)
    assert said.startswith(live.incremental.LOOKING) and said.count("Match: yes") >= 4
    if via == "eventhouse":
        do(folder, "run", "--full", monkeypatch=monkeypatch)
        assert [what for order, what, *_ in there.orders if order == "way in"] == ["pause", "resume"] and "NO, something is wrong" not in capsys.readouterr().out
    else:
        there.story = ["NotStarted", "InProgress"]
        do(folder, "on", "--minutes", "5", monkeypatch=monkeypatch)
        assert "on: yes" in capsys.readouterr().out
        do(folder, "status", monkeypatch=monkeypatch)
        assert "IT IS ON" in capsys.readouterr().out
        there.story = ["InProgress", "Completed"]
        do(folder, "off", monkeypatch=monkeypatch)
        assert "SILVER, silver.ventas_directo" in capsys.readouterr().out and "landing" in "".join(there.files) and "checks/live_off.txt" in there.files
        do(folder, "status", monkeypatch=monkeypatch)
        assert "It is off." in capsys.readouterr().out
    if via != "files":
        do(folder, "pause", monkeypatch=monkeypatch)
        do(folder, "send", "--example", monkeypatch=monkeypatch)
        assert "It is paused: they wait there" in (said := capsys.readouterr().out) and "next step: resume, to let them in" in said and "nothing is loaded yet" not in said
        do(folder, "resume", monkeypatch=monkeypatch)
        assert "open again" in capsys.readouterr().out
    as_it_should(folder, there, "", "", 0, ["Completed"] * 3 if via != "eventhouse" else [])


@pytest.mark.parametrize("via, more, how", [("files", [], "after"), ("files", ["--full"], "late"), ("eventhouse", [], "after"), ("eventhouse", ["--full"], "before"), ("eventhouse", ["--full"], "after"), ("eventhouse", ["--full"], "late")])
def test_a_run_that_was_cut(tmp_path, monkeypatch, capsys, via, more, how):
    folder, there = with_live(tmp_path, monkeypatch, via, "apply", "send --example")
    for said, where in every_cut(folder, there, how, lambda: do(folder, "run", *more, monkeypatch=monkeypatch), monkeypatch, capsys):
        as_it_should(folder, there, said, where, 0, ["Completed"] * 2 if via != "eventhouse" else [])
        assert said.count("Match: yes") >= 4 and "GOLD" in said, where
        if more and via == "eventhouse":  # silver was made again, and after that the way in was opened
            assert any(".set-or-append" in code for code in there.asked), where


@pytest.mark.parametrize("how", ["after", "late"])
def test_on_that_was_cut(tmp_path, monkeypatch, capsys, how):
    folder, there = with_live(tmp_path, monkeypatch, "eventstream", "apply")
    for said, where in every_cut(folder, there, how, lambda: do(folder, "on", monkeypatch=monkeypatch), monkeypatch, capsys, ["NotStarted", "InProgress"]):
        assert "on: yes" in said and runs_of(there) == ["InProgress", "Completed"] and state_of(folder)["live_on"]["seen"], where


def test_off_that_was_cut(tmp_path, monkeypatch, capsys, how="after"):
    folder, there = with_live(tmp_path, monkeypatch, "files", "apply")
    there.story = ["NotStarted", "InProgress"]
    do(folder, "on", monkeypatch=monkeypatch)
    for said, where in every_cut(folder, there, how, lambda: do(folder, "off", monkeypatch=monkeypatch), monkeypatch, capsys, ["InProgress", "Completed"]):
        as_it_should(folder, there, said, where, 0, ["Completed"] * 2)
        assert "8 in silver" in said and "Match: yes" in said, where


@pytest.mark.parametrize("via, how", [("files", "before"), ("files", "after"), ("files", "halfway"), ("eventstream", "before"), ("eventstream", "after")])
def test_a_send_that_was_cut(tmp_path, monkeypatch, capsys, via, how):
    """The same command again finishes the same file, and does not go on with the next one of the example."""
    folder, there = with_live(tmp_path, monkeypatch, via, "apply")
    second = len(live.sources.read(live.example_of(build.Project(folder), 2))["rows"])
    for said, where in every_cut(folder, there, how, lambda: do(folder, "send", "--example", monkeypatch=monkeypatch), monkeypatch, capsys):
        files = state_of(folder)["live_files"]
        assert "nothing is loaded yet: run" in said and not any(one.get("left") for one in files), where
        if len(files) == 2:  # if not, it was cut when everything had been sent, and the next one goes
            assert files[1]["from"].endswith("_2.csv"), where
        elif "was not sent whole" in said:
            pytest.fail(where)
        if via == "files":
            assert there.read == in_the_folder(there) and len(there.read) == len(files), where
        else:
            assert files[1]["events"] == second and {event["_sent"] for event in there.events} == {one["file"] for one in files}, where


@pytest.mark.parametrize("via, order", [("files", "apply"), ("eventstream", "apply"), ("eventhouse", "apply"), ("eventhouse", "apply with a change"), ("files", "run"), ("eventstream", "run --full"), ("eventhouse", "run"), ("eventhouse", "run --full"),
                                        ("files", "on"), ("eventstream", "off"), ("eventstream", "pause"), ("eventhouse", "resume")])
def test_without_time_a_command_ends_by_itself_and_the_same_one_goes_on(tmp_path, monkeypatch, capsys, via, order):
    before, story = {"apply": [], "apply with a change": ["apply", "send --example"], "off": ["apply"], "resume": ["apply", "pause"]}.get(order, ["apply", "send --example"]), ["NotStarted", "InProgress", "Completed"]
    folder, there = with_live(tmp_path, monkeypatch, via, *before)
    if order == "apply with a change":
        plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
        plan["live"]["columns"]["unidades"]["type"] = "decimal"
        definitions.write(folder / "plan.json", plan)
    if order in ("on", "off"):
        story = there.story = ["NotStarted", "InProgress"]
    if order == "off":
        do(folder, "on", monkeypatch=monkeypatch)
        story = ["InProgress", "Completed"]
    there.asked = []
    for first, said, where in every_end(folder, there, lambda: do(folder, *order.split()[:1 if "change" in order else None], monkeypatch=monkeypatch), monkeypatch, capsys, story):
        if order in ("on", "pause"):
            assert (f"{order}: yes" if order == "on" else "eventstream: paused") in said and there.way_in[-1] == ("Paused" if order == "pause" else "Running") and runs_of(there) in (["InProgress", "Completed"], ["Completed"]), where
            continue
        as_it_should(folder, there, said, where, 8 if order == "apply" else 0, () if via == "eventhouse" else ["Completed"] * (1 if order == "apply" else 2))
        assert ("SILVER" in said) == (order != "resume"), where
        if via == "eventhouse" and order != "resume":
            assert len([code for code in there.asked if ".set-or-append" in code]) == (order in ("run --full", "apply with a change")), where  # once, however many commands it takes


def ids(there, via):
    return [event["Id venta"] for event in (there.events if via != "files" else [json.loads(line) for text in there.read.values() for line in text.decode("utf-8").splitlines()])]


@pytest.mark.parametrize("via", ["files", "eventstream", "eventhouse"])
def test_a_file_that_changed_after_its_send_was_cut(tmp_path, monkeypatch, capsys, via):
    """An export that always has the same name: what was left in the middle is finished, and what the file has now goes too."""
    folder, there = with_live(tmp_path, monkeypatch, via, "apply")
    second, third = (pathlib.Path(live.example_of(build.Project(folder), number)) for number in (2, 3))
    export = tmp_path / "export.csv"
    shutil.copy(second, export)

    def cut(*words):
        if words[0] == ("cp" if via == "files" else "post"):
            raise Cut
        return there.run_now(*words)
    monkeypatch.setattr(fabric, "run_now", cut)
    with pytest.raises(Cut):
        do(folder, "send", "--file", str(export), monkeypatch=monkeypatch)
    monkeypatch.setattr(fabric, "run_now", there.run_now)
    do(folder, "status", monkeypatch=monkeypatch)
    assert f"{export} was not sent whole. Send something again, that file or another one: it finishes it first" in capsys.readouterr().out
    shutil.copy(third, export)
    if via == "eventstream":  # and there is no time for both: the first one is waited for, and then it is the same command again, and not run
        arrived = door.arrived
        monkeypatch.setattr(door, "arrived", lambda project, before: fabric.leave("what is done is kept"))
        with pytest.raises(SystemExit) as ending:
            do(folder, "send", "--file", str(export), monkeypatch=monkeypatch)
        assert ending.value.code == 0 and fabric.AGAIN in (said := capsys.readouterr().out) and "NEXT: run" not in said and ids(there, via)[8:] == ["1009", "1008", "1010", "1011"]
        monkeypatch.setattr(door, "arrived", arrived)
    do(folder, "send", "--file", str(export), monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert ids(there, via)[8:] == ["1009", "1008", "1010", "1011", "1012", "1013", "1014", "1015"] and (via == "eventstream" or f"This finishes it, and then sends {export}, as it is now." in said), said
    do(folder, "run", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "was not sent whole" not in said and "16 arrived = 14 in silver + 1 repeated + 1 set aside. Match: yes" in said, said


def test_an_example_that_was_cut_goes_before_the_next_one(tmp_path, monkeypatch, capsys):
    folder, there = with_live(tmp_path, monkeypatch, "files", "apply")
    for wanted in (["1009", "1008", "1010", "1011"], ["1012", "1013", "1014", "1015"]):
        monkeypatch.setattr(fabric, "run_now", lambda *words: there.run_now(*words) if words[0] != "mv" else (1, "[UnexpectedError] it could not"))
        with pytest.raises(SystemExit, match="could not get its name there, so nothing reads it yet. Do this again: it finishes it"):
            do(folder, "send", "--example", monkeypatch=monkeypatch)
        assert not set(wanted[2:]) & set(ids(there, "files"))
        monkeypatch.setattr(fabric, "run_now", there.run_now)
        do(folder, "send", "--example", monkeypatch=monkeypatch)
        assert ids(there, "files")[-4:] == wanted and "and then sends" not in capsys.readouterr().out
    assert not [name for name in there.files if name.rpartition("/")[2].startswith("_")]  # what was left with the other name is not there any more
    with pytest.raises(SystemExit, match="the example has no more files"):
        do(folder, "send", "--example", monkeypatch=monkeypatch)


def with_time_until(monkeypatch, order):
    """The time of the commands is over when one of these orders arrives."""
    real = fabric.run_now

    def run_now(*words):
        if any(word.endswith(order) for word in words):
            monkeypatch.setattr(fabric, "PATIENCE", 0)
        return real(*words)
    monkeypatch.setattr(fabric, "run_now", run_now)


def test_a_command_without_time_and_the_next_one(tmp_path, monkeypatch, capsys):
    folder, there = with_live(tmp_path, monkeypatch, "files", "apply")
    there.story = ["InProgress"]
    with_time_until(monkeypatch, "start")
    with pytest.raises(SystemExit) as ending:
        do(folder, "run", monkeypatch=monkeypatch)
    assert ending.value.code == 0 and "It waits for this same run, without starting another one" in capsys.readouterr().out
    monkeypatch.setattr(fabric, "PATIENCE", 510)

    do(folder, "status", monkeypatch=monkeypatch)
    assert "It is catching up: an earlier command started it at" in capsys.readouterr().out
    with pytest.raises(SystemExit, match="Do first run: it waits for it, and shows them"):
        do(folder, "on", monkeypatch=monkeypatch)
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    changed = json.loads(json.dumps(plan))
    changed["live"]["window"] = 15
    definitions.write(folder / "plan.json", changed)
    with pytest.raises(SystemExit, match="Wait for it to end, some minutes, and do apply again"):  # run would say that the plan has changed
        do(folder, "apply", monkeypatch=monkeypatch)
    definitions.write(folder / "plan.json", plan)
    assert there.said("job") == ["cafe_4_directo.Notebook"] and not there.said("import")

    there.story = ["InProgress", "Completed"]
    capsys.readouterr()
    do(folder, "run", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "goes on in Fabric. This command waits for it, without starting another one" in said and "If something arrived after that, run takes it" in said and runs_of(there) == ["Completed"] * 2
    do(folder, "run", monkeypatch=monkeypatch)  # and now it is another one
    assert "goes on in Fabric" not in capsys.readouterr().out and len(runs_of(there)) == 3


def test_a_run_that_ended_when_nobody_was_waiting(tmp_path, monkeypatch, capsys):
    folder, there = with_live(tmp_path, monkeypatch, "files", "apply")
    there.story = ["InProgress"]
    with_time_until(monkeypatch, "start")

    def cut_run():
        with pytest.raises(SystemExit):
            do(folder, "run", monkeypatch=monkeypatch)
        monkeypatch.setattr(fabric, "PATIENCE", 510)
        there.runs[there.items["cafe_4_directo.Notebook"]["id"]][0]["status"] = "Completed"
        there.checks["live.json"] = json.dumps(there.leaves["live"]())
        there.story = ["Completed"]
        capsys.readouterr()

    cut_run()
    do(folder, "run", monkeypatch=monkeypatch)
    assert "ended in Fabric when no command was waiting for it. These are its numbers." in capsys.readouterr().out and len(runs_of(there)) == 2
    monkeypatch.setattr(fabric, "PATIENCE", 510)
    there.story = ["InProgress"]
    cut_run()
    do(folder, "send", "--example", monkeypatch=monkeypatch)
    capsys.readouterr()
    do(folder, "run", monkeypatch=monkeypatch)  # with something new, the earlier numbers are not enough
    assert "ended in Fabric" not in capsys.readouterr().out and len(runs_of(there)) == 4


@pytest.mark.parametrize("via, how", [("files", "after"), ("eventhouse", "before"), ("eventhouse", "after")])
def test_a_change_of_the_plan_that_was_cut(tmp_path, monkeypatch, capsys, via, how):
    """Silver and gold are made again with it, in whatever moment the first apply was cut."""
    folder, there = with_live(tmp_path, monkeypatch, via, "apply")
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    plan["live"]["window"], plan["live"]["columns"]["unidades"]["type"] = 15, "decimal"
    definitions.write(folder / "plan.json", plan)
    for said, where in every_cut(folder, there, how, lambda: do(folder, "apply", monkeypatch=monkeypatch), monkeypatch, capsys):
        as_it_should(folder, there, said, where, 8, ["Completed"] * 2 if via == "files" else [])
        assert state_of(folder)["live"] == plan["live"], where
        if via == "files":
            assert "WINDOW, LATE, EVERY = 15" in there.items["cafe_4_directo.Notebook"]["text"] and any(order[0] == "job" and "full:bool=true" in order for order in there.orders), where
        else:
            assert ["set-or-append" in code for code in there.asked if "drop table" in code or "set-or-append" in code][-1], where  # the previous tables go first


def test_what_waits_for_the_change_of_the_plan(tmp_path, monkeypatch, capsys):
    folder, there = with_live(tmp_path, monkeypatch, "files", "apply")
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    plan["live"]["window"] = 15
    definitions.write(folder / "plan.json", plan)
    with_time_until(monkeypatch, "/getDefinition")
    with pytest.raises(SystemExit) as ending:
        do(folder, "apply", monkeypatch=monkeypatch)
    assert ending.value.code == 0 and "It goes on from where it was, and does nothing twice" in capsys.readouterr().out
    monkeypatch.setattr(fabric, "PATIENCE", 510)
    for command in ("run", "on"):
        with pytest.raises(SystemExit, match="the last apply did not finish. Run apply again"):
            do(folder, command, monkeypatch=monkeypatch)
    do(folder, "status", monkeypatch=monkeypatch)
    assert "WARNING: the last apply did not finish. Nothing is lost. Run apply again" in capsys.readouterr().out
    monkeypatch.setattr(fabric, "run_now", there.run_now)
    there.story = ["Failed"]
    with pytest.raises(SystemExit, match="did not end well"):
        do(folder, "apply", monkeypatch=monkeypatch)
    with pytest.raises(SystemExit, match="have to be made again with it. Do first run"):
        do(folder, "on", monkeypatch=monkeypatch)
    there.story, there.orders = ["Completed"], []
    do(folder, "run", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "made again" in said and [order[2:] for order in there.orders if order[0] == "job"] == [("-P", "full:bool=true")] and "live_full" not in state_of(folder), f"{there.orders} {said}"


def test_the_way_in_stays_closed_while_silver_is_made_again(tmp_path, monkeypatch, capsys):
    folder, there = with_live(tmp_path, monkeypatch, "eventhouse", "apply")
    there.story = ["InProgress"]
    with_time_until(monkeypatch, "start")
    with pytest.raises(SystemExit) as ending:
        do(folder, "run", "--full", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert ending.value.code == 0 and "Until then the way in of the events is closed: what is sent waits, one day at most" in said and there.way_in == ["Paused"] and state_of(folder)["live_shut"]
    monkeypatch.setattr(fabric, "PATIENCE", 510)
    monkeypatch.setattr(fabric, "alive", lambda process: False)
    do(folder, "status", monkeypatch=monkeypatch)
    assert "silver was being made again, and that did not finish. Nothing is lost: bronze has everything. Do run" in capsys.readouterr().out
    build.status(build.Project(folder))  # the one of the first guide, for who comes back another day
    assert "next step: with the live-data guide (/fabric-starter:live-data): the last thing" in capsys.readouterr().out
    run = next(runs[0] for number, runs in there.runs.items() if any(item["id"] == number for name, item in there.items.items() if name.startswith("fabric_starter_look_")))
    run["status"], there.story, there.orders = "Completed", ["Completed"], []
    do(folder, "run", monkeypatch=monkeypatch)  # without --full: what is half done is finished first. Nobody was waiting when it ended, and it is not done again
    said = capsys.readouterr().out
    assert "This is its answer" in said and not there.said("import") and there.way_in == ["Running"] and "NO, something is wrong" not in said
    as_it_should(folder, there, said, said, 8, [])
    do(folder, "status", monkeypatch=monkeypatch)
    build.status(build.Project(folder))
    assert "WARNING" not in (said := capsys.readouterr().out) and "with the live-data guide" not in said


@pytest.mark.parametrize("name, command", [("cafe_5_eventos.Eventstream", "apply"), ("cafe_4_kql.Eventhouse", "apply"), ("cafe_4_kql.KQLDatabase", "apply")])
def test_a_piece_with_another_name_is_not_made_twice(tmp_path, monkeypatch, name, command):
    folder, there = with_live(tmp_path, monkeypatch, "eventhouse", "apply")
    there.items[f"zz another.{name.split('.')[1]}"] = there.items.pop(name)
    with pytest.raises(SystemExit, match=f"{name.split('.')[0]} is still in Fabric, but it is called zz another now. Nothing was changed. Give it back its name in Fabric, and do this again"):
        do(folder, command, monkeypatch=monkeypatch)
    assert name not in there.items and name.split(".")[0] in state_of(folder)["live"].values()


NETWORK = "[UnexpectedError] HTTPSConnectionPool(host='api.fabric.microsoft.com', port=443): Max retries exceeded (Caused by NameResolutionError())"


@pytest.mark.parametrize("order", ["run --full", "apply"])
@pytest.mark.parametrize("why", ["no network when silver is made", "no network after closing it", "it does not open", "it does not close", "the database fails"])
def test_a_command_that_stops_does_not_leave_the_way_in_closed_in_silence(tmp_path, monkeypatch, capsys, order, why):
    """It opens it before it stops. If it cannot, that is the last thing that it says, and both status too, until somebody opens it."""
    folder, there = with_live(tmp_path, monkeypatch, "eventhouse", "apply", "send --example")
    if order == "apply":
        plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
        plan["live"]["columns"]["unidades"]["type"] = "decimal"
        definitions.write(folder / "plan.json", plan)
    down = []

    def run_now(*words):
        closed, text = ("way in", "pause") in there.orders, " ".join(words)
        if why == "no network after closing it" and closed or why == "no network when silver is made" and closed and words[0] == "import" and "fabric_starter_look_" in text:
            down.append(True)
        if down:
            return 1, NETWORK
        if why == "it does not open" and "/resume" in text:
            return 0, json.dumps({"status_code": 400, "text": {"errorCode": "OperationNotSupported"}})
        answer = there.run_now(*words)
        if why == "it does not close" and "/pause" in text:
            there.way_in = ["Failed"]
        return answer
    monkeypatch.setattr(fabric, "run_now", run_now)
    there.base.failing = ".set-or-append" if why == "the database fails" else None
    monkeypatch.setattr(fabric.time, "sleep", lambda seconds: None)
    capsys.readouterr()
    with pytest.raises(SystemExit) as ending:
        do(folder, *order.split(), monkeypatch=monkeypatch)
    said, still, state = str(ending.value.code), there.way_in[-1] != "Running", state_of(folder)
    assert said.startswith("STOPPED: ") and still == ("live_shut" in state) == (said.splitlines()[-1] == door.CLOSED), said
    assert still == (why not in ("the database fails", "it does not close")), said  # with these two it could open it again
    assert ("Silver was not touched" in said) == (why == "it does not close") and not (why == "it does not close" and any(".drop" in code for code in there.asked)), said

    monkeypatch.setattr(fabric, "run_now", there.run_now)
    there.base.failing = None
    capsys.readouterr()
    do(folder, "status", monkeypatch=monkeypatch)
    assert (capsys.readouterr().out.rstrip().endswith(door.CLOSED)) == still
    build.status(build.Project(folder))
    assert (capsys.readouterr().out.rstrip().endswith(f"{door.CLOSED}, with the live-data guide (/fabric-starter:live-data)")) == still
    if still:
        do(folder, "send", "--example", monkeypatch=monkeypatch)  # another command that does not open it
        assert capsys.readouterr().out.rstrip().endswith(door.CLOSED)
        do(folder, "resume", monkeypatch=monkeypatch)
        assert "open again" in (said := capsys.readouterr().out) and "WARNING" not in said and "live_shut" not in state_of(folder)
    do(folder, *order.split(), monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    as_it_should(folder, there, said, said, 0)
    assert "WARNING" not in said


def test_fabric_takes_one_order_at_a_time(tmp_path, monkeypatch):
    """While the Eventstream opens or closes, any other order is refused: it waits for it to be quiet."""
    folder, there = with_live(tmp_path, monkeypatch, "eventstream", "apply")
    project = build.Project(folder)
    for now, wanted, asked in ((["Resuming", "Resuming", "Running"], "Paused", ["pause"]), (["Pausing", "Paused"], "Running", ["resume"]), (["Pausing", "Paused"], "Paused", []), (["Resuming", "Running"], "Running", [])):
        there.way_in, there.orders = list(now), []
        api = there.api
        monkeypatch.setattr(there, "api", lambda audience, path: api(audience, path) if not path.endswith(("/pause", "/resume")) or there.way_in[0] in ("Running", "Paused") else pytest.fail(f"{path} while it is {there.way_in}"))
        assert door.switch(project, wanted) == wanted and [what for order, what, *_ in there.orders if order == "way in"] == asked
        monkeypatch.setattr(there, "api", api)


@pytest.mark.parametrize("order", ["run --full", "apply"])
def test_silver_is_not_made_again_only_because_the_way_in_was_opening(tmp_path, monkeypatch, capsys, order):
    folder, there = with_live(tmp_path, monkeypatch, "eventhouse", "apply", "send --example")
    if order == "apply":
        plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
        plan["live"]["columns"]["unidades"]["type"] = "decimal"
        definitions.write(folder / "plan.json", plan)
    with_time_until(monkeypatch, "resume")
    api = there.api

    def slow(audience, path):
        answer = api(audience, path)
        if path.endswith("/resume"):
            there.way_in = ["Resuming"]
        return answer
    monkeypatch.setattr(there, "api", slow)
    capsys.readouterr()
    monkeypatch.setattr(door, "in_time", lambda *words, **more: fabric.leave("the Eventstream goes on with it in Fabric") if there.way_in == ["Resuming"] else None)
    with pytest.raises(SystemExit) as ending:
        do(folder, *order.split(), monkeypatch=monkeypatch)
    times = lambda: len([code for code in there.asked if ".set-or-append" in code])
    assert ending.value.code == 0 and live.WAITS in capsys.readouterr().out and state_of(folder)["live_shut"] and times() == 1
    there.way_in, there.story = ["Running"], ["InProgress"]
    there.flow()
    monkeypatch.setattr(there, "api", api)
    monkeypatch.setattr(fabric, "PATIENCE", 510)
    monkeypatch.setattr(door, "in_time", fabric.in_time)
    with_time_until(monkeypatch, "start")  # the second one opens it, and has to end before the numbers come
    with pytest.raises(SystemExit) as ending:
        do(folder, *order.split(), monkeypatch=monkeypatch)
    assert ending.value.code == 0 and live.WAITS not in capsys.readouterr().out and "live_shut" not in state_of(folder)
    monkeypatch.setattr(fabric, "PATIENCE", 510)
    monkeypatch.setattr(fabric, "run_now", there.run_now)
    monkeypatch.setattr(fabric, "alive", lambda process: False)
    next(runs[0] for number, runs in there.runs.items() if any(item["id"] == number for name, item in there.items.items() if name.startswith("fabric_starter_look_")))["status"], there.story = "Completed", ["Completed"]
    do(folder, *order.split(), monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    as_it_should(folder, there, said, said, 0)
    assert times() == 1 and ("Silver was already made again" in said) == (order != "apply"), said
    do(folder, "run", "--full", monkeypatch=monkeypatch)  # with its numbers seen, it is another one
    assert times() == 2 and "made again" not in capsys.readouterr().out


@pytest.mark.parametrize("mark", [True, None])
def test_a_change_that_an_earlier_version_left_in_the_middle(tmp_path, monkeypatch, capsys, mark):
    """That version wrote live_remake = true before it had touched anything: its silver and its database are still the old ones."""
    folder, there = with_live(tmp_path, monkeypatch, "eventhouse", "apply", "send --example")
    project = build.Project(folder)
    old = json.loads(json.dumps(project.plan["live"]))
    project.plan["live"]["columns"]["unidades"]["type"] = "decimal"
    definitions.write(folder / "plan.json", project.plan)
    project.state |= {"live": project.plan["live"], "live_before": old, "live_shut": True} | ({"live_remake": True} if mark else {})
    project.save()
    there.way_in, there.asked = ["Paused"], []
    capsys.readouterr()
    do(folder, "apply", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    as_it_should(folder, there, said, said, 0)
    assert "cafe_4_kql.KQLDatabase" in there.said("import") and any(".drop table" in code for code in there.asked)


def test_status_says_that_the_database_is_of_an_earlier_version(tmp_path, monkeypatch, capsys):
    folder, there = with_live(tmp_path, monkeypatch, "eventhouse", "apply")
    do(folder, "status", monkeypatch=monkeypatch)
    assert "NOTE" not in capsys.readouterr().out
    schema = live.house.schema
    monkeypatch.setattr(live.house, "schema", lambda plan: schema(plan) + "\n// more")
    do(folder, "status", monkeypatch=monkeypatch)
    assert "the KQL database is not as this guide writes it now" in (said := capsys.readouterr().out) and "Run apply: it brings it up to date, and loses nothing" in said
    do(folder, "apply", monkeypatch=monkeypatch)
    capsys.readouterr()
    do(folder, "status", monkeypatch=monkeypatch)
    assert "NOTE" not in capsys.readouterr().out


def test_events_that_wait_to_enter_are_not_sent_again(tmp_path, monkeypatch, capsys):
    folder, there = with_live(tmp_path, monkeypatch, "eventstream", "apply")
    monkeypatch.setattr(door, "arrived", lambda project, before: fabric.leave("what is done is kept"))
    with pytest.raises(SystemExit) as ending:
        do(folder, "send", "--example", monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert ending.value.code == 0 and "What was sent is not sent again. NEXT: run." in said and "do the same again" not in said
