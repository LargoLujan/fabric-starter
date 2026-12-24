"""The live data, without Fabric: the choices, the code of the notebook and what silver must have."""
import ast
import datetime
import json
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills/new-project/scripts"))
import build
import definitions
import fabric
import live
import streams


def example(tmp_path, monkeypatch, lang="es", **changes):
    """A project of the example that is in Fabric until gold, and its proposal for the live data."""
    folder = tmp_path / "cafe"
    monkeypatch.setattr(sys, "argv", ["build.py", "draft", str(folder), "--project", "Cafe", "--workspace", "w", "--from", "example", "--lang", lang])
    build.main()
    project = build.Project(folder)
    project.state |= {"done": ["bronze", "silver", "gold"], "names": project.plan["names"], "workspace": "w", "workspace_id": "W"}
    project.save()
    origin = live.example_of(project)
    project.plan["live"] = live.propose(project.plan, origin, live.sources.look(origin)) | changes
    project.plan["live"]["join"] = live.join_of(project.plan, project.plan["live"])
    return project


@pytest.fixture(autouse=True)
def without_fabric(monkeypatch):
    """Nothing talks to Fabric, and each file is sent one second after the one before: in a fast computer two could have the same time."""
    clock = datetime.datetime(2026, 12, 23, 9, 0, tzinfo=datetime.timezone.utc)

    class Clock(datetime.datetime):
        @classmethod
        def now(cls, tz=None):
            nonlocal clock
            clock += datetime.timedelta(seconds=1)
            return clock if tz else clock.replace(tzinfo=None)

    monkeypatch.setattr(live.datetime, "datetime", Clock)
    monkeypatch.setattr(fabric, "run_now", lambda *args: (0, "true"))


def sent(project, *numbers):
    """The files of the example, as upload writes them, without Fabric."""
    project.state["live"] = project.plan["live"]
    for number in numbers:
        live.upload(project, live.example_of(project, number))


@pytest.mark.parametrize("lang, table, time, by, total", [("es", "ventas_directo", "momento", "categoria", "Ventas"), ("en", "live_sales", "moment", "category", "Revenue")])
def test_the_proposal_for_the_example(tmp_path, monkeypatch, lang, table, time, by, total):
    project = example(tmp_path, monkeypatch, lang)
    found = project.plan["live"]
    assert not live.validate(project.plan)
    assert (found["table"], found["time"], found["by"], found["measures"][0]["name"]) == (table, time, [by], total)
    assert found["join"]["table"] in project.plan["tables"] and found["raw"] and len(found["key"]) == 1


@pytest.mark.parametrize("raw", [True, False])
@pytest.mark.parametrize("by", [[], ["categoria"], ["producto", "id_producto"]])
def test_the_notebook_can_be_read(tmp_path, monkeypatch, raw, by):
    text = streams.notebook(example(tmp_path, monkeypatch, raw=raw, by=by).plan)
    ast.parse("\n".join(line for line in text.splitlines() if not line.startswith("# ")))
    assert ("to_bronze]" in text) and f"RAW = {raw}" in text and "\nnull" not in text


@pytest.mark.parametrize("change, problem", [
    ({"key": []}, "live.key has to be"), ({"time": "unidades"}, "live.time has to be"), ({"time": None}, "live.time has to be"), ({"window": 0}, "live.window"), ({"late": -1}, "live.late"),
    ({"every": 1}, "live.every"), ({"by": ["nothing"]}, "live.by has 'nothing'"), ({"by": ["momento"]}, "already come from it"), ({"table": "ventas"}, "does not have yet"), ({"measures": []}, "at least one total"),
    ({"notebook": "cafe_1_bronze"}, "live.notebook"), ({"measures": [{"name": "x", "sum": "categoria"}]}, "use the columns of the events"),
])
def test_choices_that_do_not_work_are_refused(tmp_path, monkeypatch, change, problem):
    assert any(problem in found for found in live.validate(example(tmp_path, monkeypatch, **change).plan))


def test_what_cannot_change_once_it_is_in_fabric(tmp_path, monkeypatch):
    project = example(tmp_path, monkeypatch)
    before = {"live": json.loads(json.dumps(project.plan["live"])), "items": {"live_notebook": "N"}}
    project.plan["live"] |= {"window": 15, "late": 30}
    assert not live.validate(project.plan, before)
    project.plan["live"]["raw"] = False
    assert any("cannot change" in found for found in live.validate(project.plan, before))


def test_the_events_worked_out_here(tmp_path, monkeypatch):
    project = example(tmp_path, monkeypatch)
    sent(project, 1)
    assert live.expected(project)["events"] == 8
    sent(project, 2, 3)
    found = live.expected(project)
    assert found["events"] == 14  # 16 arrived: one repeated and one without its time
    assert round(found["totals"]["Ventas"], 2) == round(2*1.5 + 2*2.2 + 1.8 + 3*1.5 + 4.5 + 1.5 + 4*2.2 + 2*1.8 + 5*1.5 + 2*4.5 + 2*1.5 + 10*1.5 + 3*2.2 + 2*1.8, 2)
    names = [one["file"] for one in project.state["live_files"]]
    assert names == sorted(names) and len(set(names)) == 3  # the names say in which order they arrived


def test_the_first_one_stays_and_the_future_does_not_enter(tmp_path, monkeypatch):
    project = example(tmp_path, monkeypatch)
    sent(project, 1)
    file = tmp_path / "more.csv"
    file.write_text("Unidades;Id venta;Momento;Id producto;Precio;Otra\n99;1001;01/12/2026 09:00;1;1,5;x\n1;2000;01/12/2999 09:00;1;1,5;x\n1;2001;01/12/2026 09:30;1;1,5;x\n", encoding="utf-8")
    live.upload(project, str(file))  # other order and one column more: each value goes with its name
    found = live.expected(project)
    assert found["events"] == 9 and found["totals"]["Unidades vendidas"] == 16 + 1


def test_a_file_with_other_columns_is_not_uploaded(tmp_path, monkeypatch):
    project = example(tmp_path, monkeypatch)
    sent(project)
    (tmp_path / "other.csv").write_text("a;b\n1;2\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="Nothing was uploaded"):
        live.upload(project, str(tmp_path / "other.csv"))


def test_only_one_at_a_time(tmp_path, monkeypatch):
    project = example(tmp_path, monkeypatch)
    project.state |= {"live": project.plan["live"], "items": {"live_notebook": "N"}}
    monkeypatch.setattr(project, "runs", lambda kind: [{"id": "1", "status": "Completed"}, {"id": "2", "status": "InProgress"}], raising=False)
    with pytest.raises(SystemExit, match="is on"):
        live.free(project)


CHECKS = {
    "arrived": {"files": 3, "events": 16, "aside": {"without a time that can be read": 1}, "repeated": 1, "same_key_other_values": 0, "not_readable": {}},
    "silver": {"before": 11, "now": 14, "expected": 14},
    "gold": {"rows_before": 6, "rows": 8, "windows": 5, "open": 3, "newest": "2026-12-01 09:20:00", "clock": "2026-12-01 09:10:00", "late": 1, "late_windows": ["2026-12-01 09:00"], "wrong_windows": 0, "without_match": 0},
    "totals_in_silver": {"total_ventas": 72.8, "total_unidades_vendidas": 40}, "totals_in_gold": {"total_ventas": 57.8, "total_unidades_vendidas": 30},
    "totals_in_silver_same": {"total_ventas": 60, "total_unidades_vendidas": 20}, "totals_in_gold_same": {"total_ventas": 60, "total_unidades_vendidas": 20},
}


def test_the_report_tells_late_from_wrong(tmp_path, monkeypatch, capsys):
    project = example(tmp_path, monkeypatch)
    sent(project, 1, 2, 3)
    checks = json.loads(json.dumps(CHECKS))
    outside = live.expected(project)["totals"]
    checks["totals_in_silver"] = {definitions.measure_column(project.plan, measure): outside[measure["name"]] for measure in project.plan["live"]["measures"]}
    monkeypatch.setattr(live, "fetch", lambda project, name: checks)
    live.report(project)
    text = capsys.readouterr().out
    assert "1 event(s) came when their window was already closed" in text and "NO, something is wrong" not in text
    checks["gold"]["wrong_windows"] = 1
    live.report(project)
    assert "NO, something is wrong in 1 window(s)" in capsys.readouterr().out


def test_each_checkpoint_goes_with_its_table():
    """Making everything again: first the checkpoint and then its table, and gold before silver. In another order, a cut in the middle would count twice."""
    line = next(line for line in streams.STREAMS.splitlines() if line.startswith("    for place in ("))
    assert [line.index(part) for part in ("/gold", "GOLD_TABLE", "/silver", "SILVER_TABLE")] == sorted(line.index(part) for part in ("/gold", "GOLD_TABLE", "/silver", "SILVER_TABLE"))
    assert streams.STREAMS.count('"checkpointLocation", f"{CHECKPOINTS}/') == 3


def test_delete_turns_it_off_first(tmp_path, monkeypatch):
    import remove
    project = example(tmp_path, monkeypatch)
    project.state |= {"live": project.plan["live"], "items": {"live_notebook": "N", "lakehouse": "L"}}
    project.save()
    done = []
    monkeypatch.setattr(remove.Project, "ours", lambda self, kind: True)
    monkeypatch.setattr(remove.Project, "runs", lambda self, kind: [{"id": "7", "status": "InProgress"}, {"id": "6", "status": "Completed"}])
    monkeypatch.setattr(remove, "fab", lambda *args: done.append(args[:2]) or "")
    monkeypatch.setattr(remove, "run", lambda *args: (done.append((args[0], args[1])), (0, ""))[1])
    monkeypatch.setattr(sys, "argv", ["remove.py", str(tmp_path / "cafe"), "--yes"])
    remove.main()
    assert done == [("job", "run-cancel"), ("rm", "w.Workspace/cafe_4_directo.Notebook"), ("rm", "w.Workspace/cafe_data.Lakehouse")]


def test_a_reading_without_an_answer_is_asked_again(monkeypatch):
    answers = [(1, ""), (0, "true")]
    monkeypatch.setattr(fabric, "run_now", lambda *args: answers.pop(0))
    monkeypatch.setattr(fabric.time, "sleep", lambda seconds: None)
    assert fabric.run("exists", "x") == (0, "true")
    answers[:] = [(1, ""), (0, "true")]
    assert fabric.run("rm", "x") == (1, "")  # an order is never sent twice
