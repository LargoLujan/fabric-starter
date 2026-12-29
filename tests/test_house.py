"""The Eventhouse of the live data, without Fabric: what is written in the KQL database, what is asked, and when silver is made again."""
import copy
import datetime
import json
import pathlib
import re
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills/new-project/scripts"))
import door
import house
import live
import remove
import sources
from test_live import example, without_fabric  # noqa: F401


def with_house(tmp_path, monkeypatch, lang="es", **changes):
    project = example(tmp_path, monkeypatch, lang, via="eventhouse", **changes)
    project.state |= {"live": copy.deepcopy(project.plan["live"]), "items": {"live_stream": "E", "live_house": "H", "live_base": "B", "live_queries": "Q", "lakehouse": "L"}}
    project.save()
    return project


@pytest.mark.parametrize("lang", ["es", "en"])
def test_the_database_and_its_door_fit(tmp_path, monkeypatch, lang):
    project = with_house(tmp_path, monkeypatch, lang)
    plan, names = project.plan, house.tables(project.plan["live"])
    assert not live.validate(plan, project.state)
    script = house.schema(plan)
    assert script.count("{") == script.count("}") and script.count("(") == script.count(")")
    where = door.topology(plan, "W", "B")["destinations"][0]
    assert where["type"] == "Eventhouse" and where["properties"]["tableName"] == names["bronze"] and where["properties"]["dataIngestionMode"] == "ProcessedIngestion"
    made = re.search(rf"table {names['bronze']} \((.*)\)", script).group(1)
    given = re.findall(r"AS \[(\w+)\]", door.query(plan))
    assert re.findall(r"(\w+)'?\]?: string", made) == given


def test_only_commands_that_a_definition_accepts(tmp_path, monkeypatch):
    script = house.schema(with_house(tmp_path, monkeypatch).plan)
    allowed = r"\.create-merge table|\.create-or-alter function|\.create-or-alter materialized-view|\.alter table \S+ policy (update|ingestionbatching)"
    assert all(re.match(allowed, line) for line in script.splitlines() if line.startswith("."))


def test_a_division_by_zero_is_empty():
    tree = sources.parse("units / price", {"units": {"type": "integer"}, "price": {"type": "decimal"}})
    assert house.to_kql(tree) == "iff(['price'] == 0, real(null), todouble(['units']) / ['price'])"


def test_silver_is_made_again_only_when_it_reads_differently(tmp_path, monkeypatch):
    project = with_house(tmp_path, monkeypatch)
    now = copy.deepcopy(project.plan["live"])
    now["window"] = 15
    assert not house.reads_differently(project.plan["live"], now)
    now["columns"]["precio"]["decimal"] = "."
    assert house.reads_differently(project.plan["live"], now)
    orders = house.remake(project.plan)
    assert [order.split()[0] for order in orders] == [".drop", ".clear", ".create-or-alter", ".set-or-append"]
    assert not any(house.tables(now)["bronze"] in order for order in [*orders, *house.forget(now)])


def test_a_remake_that_fails_is_done_the_next_time(tmp_path, monkeypatch):
    project, asked = with_house(tmp_path, monkeypatch), []
    monkeypatch.setattr(door, "destination", lambda project: {"status": "Paused"})

    def fails(project, questions=None, orders=()):
        asked.append(list(orders))
        raise SystemExit(1)

    monkeypatch.setattr(house, "ask", fails)
    for full in (True, False):
        with pytest.raises(SystemExit):
            live.count_house(project, full)
    assert asked[0] and asked[0] == asked[1] and project.state["live_remake"]


@pytest.mark.parametrize("change, said", [({"keep": 10, "hot": 20}, "live.hot"), ({"keep": 0}, "live.keep"), ({"raw": False}, "live.raw"), ({"house": "zz a", "queries": "zz A"}, "live.house")])
def test_what_does_not_fit_is_said(tmp_path, monkeypatch, change, said):
    project = with_house(tmp_path, monkeypatch, **change)
    assert any(said in problem for problem in live.validate(project.plan))


def test_no_notebook_to_turn_on_or_off(tmp_path, monkeypatch):
    project = with_house(tmp_path, monkeypatch)
    for order in (lambda: live.switch_on(project.folder, 5, 5), lambda: live.switch_off(project.folder, False)):
        with pytest.raises(SystemExit, match="no notebook to turn on or off"):
            order()


def test_the_queries_use_the_tables_of_the_project(tmp_path, monkeypatch):
    plan = with_house(tmp_path, monkeypatch).plan
    made = json.dumps(house.queryset(plan, "https://u", "zz_kql"), ensure_ascii=False)
    assert "{gold}" not in made and house.tables(plan["live"])["gold"] in made


def test_the_database_goes_with_its_eventhouse():
    assert remove.ORDER.index("live_stream") < remove.ORDER.index("live_house") and "live_base" not in remove.ORDER


def test_the_list_of_what_would_be_deleted_says_that_the_eventhouse_goes_whole(tmp_path, monkeypatch, capsys):
    project = with_house(tmp_path, monkeypatch)
    remove.delete(project, False)
    whole = ", ".join(project.path(kind) for kind in ("live_house", "lakehouse"))
    assert ".Eventhouse, " in whole and f"These go whole, with everything inside, also what somebody put there by hand: {whole}\n" in capsys.readouterr().out


def test_no_name_is_a_word_that_kql_keeps_for_itself(tmp_path, monkeypatch):
    """These stopped a query in Fabric: KQL wants them inside brackets."""
    plan = with_house(tmp_path, monkeypatch).plan
    written = house.schema(plan) + "\n".join(text for _, text in house.counts(plan).values())
    assert not re.findall(r"\b(?:first|last|by|in|of|to|with|on|step|top|table|database|tables)\s*=(?![=~])", re.sub(r"'[^'\n]*'", "", written.replace("kind=delta", "")))


def test_a_change_closes_the_way_in_only_once(tmp_path, monkeypatch):
    project = with_house(tmp_path, monkeypatch)
    before = copy.deepcopy(project.state["live"])
    project.plan["live"]["columns"]["unidades"]["type"] = "decimal"
    project.state |= {"live": copy.deepcopy(project.plan["live"]), "live_before": before, "live_files": [{}]}
    door_is, did = ["Running"], []
    monkeypatch.setattr(door, "destination", lambda project: {"status": door_is[0]})
    monkeypatch.setattr(door, "switch", lambda project, wanted: (door_is.__setitem__(0, wanted), did.append(wanted)) and wanted)
    monkeypatch.setattr(house, "ask", lambda project, questions=None, orders=(): did.append("asked" if questions else "dropped") or {"numbers": 1})
    monkeypatch.setattr(house, "build", lambda project: did.append("built"))
    monkeypatch.setattr(live, "open_door", lambda project: None)
    monkeypatch.setattr(type(project), "link", lambda self, piece: "link")
    monkeypatch.setattr(live, "count_house", lambda project, full=False, found=None: did.append(found))
    live.apply_house(project)
    assert did == ["Paused", "dropped", "built", "asked", "Running", {"numbers": 1}] and not {"live_remake", "live_before", "live_shut"} & set(project.state)


def test_a_command_cut_with_the_way_in_closed_opens_it_the_next_time(tmp_path, monkeypatch):
    project = with_house(tmp_path, monkeypatch)
    project.state["live_shut"] = True
    did = []
    monkeypatch.setattr(door, "destination", lambda project: {"status": "Paused"})
    monkeypatch.setattr(door, "switch", lambda project, wanted: did.append(wanted) or wanted)
    with live.shut(project):
        pass
    assert did[-1] == "Running" and "live_shut" not in project.state


def test_an_apply_cut_in_the_middle_is_done_whole_the_next_time(tmp_path, monkeypatch, capsys):
    project = with_house(tmp_path, monkeypatch)
    old = copy.deepcopy(project.state["live"])
    project.plan["live"]["columns"]["unidades"] |= {"type": "decimal"}
    live.definitions.write(project.folder / "plan.json", project.plan)
    dropped, fail = [], [True]

    def ask(project, questions=None, orders=()):
        if not questions:
            dropped.append(orders)
            if fail[0]:
                raise SystemExit(1)
        return {"numbers": 1}

    monkeypatch.setattr(live.incremental, "by_hand", lambda project, kinds: [])
    monkeypatch.setattr(live, "free", lambda project: None)
    monkeypatch.setattr(type(project), "begin", lambda self: None)
    monkeypatch.setattr(type(project), "link", lambda self, piece: "link")
    monkeypatch.setattr(door, "destination", lambda project: {"status": "Running"})
    monkeypatch.setattr(door, "switch", lambda project, wanted: wanted)
    monkeypatch.setattr(house, "ask", ask)
    monkeypatch.setattr(house, "build", lambda project: None)
    for step in ("open_door", "upload"):
        monkeypatch.setattr(live, step, lambda *words: None)
    monkeypatch.setattr(live, "count_house", lambda project, full=False, found=None: None)
    with pytest.raises(SystemExit):
        live.apply(project.folder)
    kept = json.loads((project.folder / "state.json").read_text(encoding="utf-8"))
    assert kept["live_before"] == old and kept["live"] != old
    monkeypatch.setattr(live, "door_state", lambda project: "paused")
    live.status(project.folder)
    assert "Run apply again" in capsys.readouterr().out
    fail[0] = False
    live.apply(project.folder)
    assert dropped[0] == dropped[1] == house.forget(old)
    assert "live_before" not in json.loads((project.folder / "state.json").read_text(encoding="utf-8"))


def test_the_numbers_are_one_query(tmp_path, monkeypatch):
    project = with_house(tmp_path, monkeypatch)
    monkeypatch.setattr(house, "address", lambda project: "u")
    monkeypatch.setattr(type(project), "name", lambda self, kind: "n")
    monkeypatch.setattr(house, "run_once", lambda workspace, code: {"numbers": [{"_name": "sent", "_found": '{"sent":"a","events":2}'}, {"_name": "sent", "_found": '{"sent":"b","events":1}'}], "health": []})
    assert house.ask(project)["sent"] == [{"sent": "a", "events": 2}, {"sent": "b", "events": 1}]
    assert house.counts(project.plan)["numbers"][1].count("_name = ") == 11


def test_the_history_is_looked_at_in_the_table_and_not_in_the_plan(tmp_path, monkeypatch):
    """In the plan it can be there before new-data makes it: then the table has no column _current, and asking for it is an error."""
    project = with_house(tmp_path, monkeypatch)
    now = house.schema(project.plan)
    assert "external_table('productos') | where column_ifexists('_current', true) | project ['id_producto'] = ['id_producto'], ['categoria']" in now
    project.plan["incremental"] = live.incremental.propose(project.plan)
    project.plan["incremental"]["tables"]["productos"]["silver"] = "history"
    assert house.schema(project.plan) == now


def test_a_join_that_gives_nothing_is_not_written(tmp_path, monkeypatch):
    project = with_house(tmp_path, monkeypatch, by=[])
    assert house.lookup(project.plan) == ""


def test_the_totals_have_no_tail_and_the_queries_open(tmp_path, monkeypatch):
    project = with_house(tmp_path, monkeypatch)
    totals = house.sums(project.plan)
    assert totals["Ventas"].startswith("round(sum(") and totals["Unidades"] == "sum(['unidades'])" and totals["Líneas de venta"] == "count()"
    assert live.build.LINKS["KQLQueryset"] == "queryworkbenches/{}"  # with /querysets/ in the middle, Fabric answers with an error


@pytest.mark.parametrize("form", list(sources.DATE_FORMATS))
def test_every_format_of_date_is_read_or_said(form):
    """as_moment reads year, month and day with - or /, and an hour of 24. What it cannot read is not left empty in silence."""
    live = {"keep": 30, "hot": 7, "columns": {"at": {"type": "datetime", "format": form}}}
    said = house.problems({"live": live})
    if form in sources.NAMED or form in house.UNREAD:
        assert said and "at" in said[0]
    else:
        forms = sources.DATE_FORMATS[form]
        written = datetime.datetime(2026, 12, 31, 9, 5, 7).strftime(forms if isinstance(forms, str) else forms[0].replace("%z", "Z"))
        pattern = r"^(\d{1,4})[-/](\d{1,2})[-/](\d{1,4})(?:[T ](\d{1,2}):(\d{2})(?::(\d{2}(?:\.\d+)?))?)?$"
        assert not said and (re.match(pattern, written) or "T" in written) and pattern in house.HELPERS and form[0] in house.ORDERS
