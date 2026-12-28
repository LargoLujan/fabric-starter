"""What the steps give to the orders that come after them: a copy in Production, which only deploy changes, and files that go to Fabric as they are."""
import json
import re
import sys
import uuid

import pytest

import build
import care
import definitions
import fabric
import incremental
import live
import remove
import route
from conftest import begin
from test_apply_run import leaves
from test_same_as_before import whole
from test_steps import deletes, every_cut, every_end, state_of, step

COPY = "STOPPED: This is the copy in Production. Change it in Tests, and bring it here with deploy (/fabric-starter:to-production). Nothing was changed."
PAGE = "definition/pages/main/page.json"
ITEMS = {"report": "cafe_report.Report", "gold_notebook": "cafe_3_gold.Notebook", "model": "cafe_model.SemanticModel", "pipeline": "cafe_pipeline.DataPipeline"}


def two(tmp_path, monkeypatch, **more):
    """A project that is done in Tests, and what deploy finds: another workspace, which is empty, and a folder with the same plan for it."""
    folder, there = whole(tmp_path, monkeypatch, number=str(uuid.uuid4()), **more)
    other, copy = there.also("p"), tmp_path / "cafe - p"
    definitions.write(copy / "plan.json", build.Project(folder).plan | {"workspace": "p", "copy_of": "../cafe"})
    there.orders.clear()
    return folder, copy, there, other


def deploy(folder, copy, by_hand=(), replace=False, more=lambda project: None):
    """What deploy does, in short: the plan of Tests, and each step that is not as it says. by_hand: the pieces that the person changed there. more: what goes after the steps."""
    tests, project = build.Project(folder), build.Project(copy)
    with build.deploying(project, replace) as given:
        project.plan = tests.plan | {"workspace": project.plan["workspace"], "copy_of": project.plan["copy_of"]}
        definitions.write(copy / "plan.json", project.plan)
        given |= {kind: tests.in_fabric(kind)[1] for kind in by_hand}
        for name in build.STEPS:
            if name not in project.state["done"] or project.of_another_plan(name) or build.item_of(project.plan, name) in given or project.state.get("running", {}).get("step") == name:
                build.step(project, name)
        more(project)
    return project


def another_total(folder, *areas, name="Ventas con IVA"):
    """The person adds a total in Tests: gold, the model and the report have it inside."""
    plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
    plan["gold"]["measures"].append({"name": name, "sum": f"{plan['gold']['measures'][0]['sum']} * 1.1"})
    definitions.write(folder / "plan.json", plan)
    for area in areas:
        for totals in ("totals_in_silver", "totals_in_gold"):
            area.leaves["gold"][totals] = area.leaves["gold"][totals] | {"total_ventas_con_iva": 20627.09}
        area.model = area.model | {"[m3]": 20627.09}


def each_one_with_its_ids(folder, copy, there, other):
    """No piece of a workspace has inside an id of the other one, and all the ones of a project are in its pieces."""
    ids = {area: build.Project(place).ids() for area, place in ((there, folder), (other, copy))}
    for area, another in ((there, other), (other, there)):
        inside = b"".join(content for item in area.items.values() for content in item.get("sent", {}).values()).decode("utf-8")
        assert not [what for what, number in ids[another].items() if number in inside]
        assert {what for what, number in ids[area].items() if number in inside} >= {"workspace", "bronze_notebook", "silver_notebook", "gold_notebook", "model", "place", "address" if "address" in ids[area] else "lakehouse"}


def everything(folder):
    """What there is in a folder, byte by byte."""
    return {file.relative_to(folder).as_posix(): file.read_bytes() for file in folder.rglob("*") if file.is_file()}


def said_by(command, folder, *more, monkeypatch):
    """A command of a guide, as the person runs it, and what it says when it stops."""
    begin(monkeypatch, fabric.PATIENCE)
    monkeypatch.setattr(sys, "argv", ["guide.py", *more[:1], str(folder), *more[1:]])
    with pytest.raises(SystemExit) as ending:
        command()
    return str(ending.value)


# ---------------------------------------------------------------- the copy in Production

WRITE = [*[(build.main, name) for name in build.STEPS], (build.main, "report", "--replace"), (build.main, "pipeline", "--second", "Mine"), (build.main, "plan", "--second", "Mine"),
         (incremental.main, "draft"), (incremental.main, "apply"), (care.main, "draft"), (care.main, "apply"), (live.main, "draft", "--from", "example"), (live.main, "apply")]


def test_what_writes_pieces_stops_in_production(tmp_path, monkeypatch):
    folder, copy, there, other = two(tmp_path, monkeypatch)
    deploy(folder, copy)
    other.orders.clear()
    before, calls, project = everything(copy), len(there.calls), build.Project(copy)
    for main, *words in WRITE:
        assert said_by(main, copy, *words, monkeypatch=monkeypatch) == f"{COPY} The project of Tests is in {folder}", words
        assert everything(copy) == before and not other.orders and len(there.calls) == calls, words
    for write in (lambda: project.publish("report", lambda target: None), lambda: project.upload_as_is({"report": {PAGE: b"{}"}}), project.stop_if_production):  # an order that forgets to ask
        with pytest.raises(SystemExit, match=re.escape(COPY)):
            write()
    assert everything(copy) == before and not other.orders
    with pytest.raises(SystemExit, match="is not the copy in Production: deploy does not write in it. Nothing was changed"):
        with build.deploying(build.Project(folder)):
            pass
    build.Project(folder).stop_if_production()  # in Tests, nothing stops


def test_the_plan_of_a_copy_is_not_drafted_again(tmp_path, monkeypatch):
    folder, copy, _, _ = two(tmp_path, monkeypatch)  # nothing of it is in Fabric yet
    before = everything(copy)
    said = said_by(build.main, copy, "draft", "--project", "Cafe", "--workspace", "p", "--from", "example", "--lang", "es", "--again", monkeypatch=monkeypatch)
    assert "has the plan of a copy in Production" in said and everything(copy) == before


def test_deploy_builds_in_production_what_there_is_in_tests(tmp_path, monkeypatch, capsys):
    folder, copy, there, other = two(tmp_path, monkeypatch)
    capsys.readouterr()
    build.status(build.Project(copy))
    said = capsys.readouterr().out
    assert f"copy in Production of: {folder}\n" in said and "next step: with the to-production guide (/fabric-starter:to-production): nothing of it is in Fabric yet" in said
    deploy(folder, copy)
    said = capsys.readouterr().out
    assert said.count("Match: yes") == 8 and "next step" not in said and "NEXT" not in said and "for a new file, run bronze first" not in said  # each step does not send to the following one: deploy does them
    state = state_of(copy)
    assert state["done"] == build.STEPS and "deploying" not in state and state["workspace_id"] == other.number and not there.orders  # and nothing of Tests was touched
    assert sorted(other.items) == sorted(there.items) and not {item["id"] for item in other.items.values()} & {item["id"] for item in there.items.values()}
    each_one_with_its_ids(folder, copy, there, other)
    build.status(build.Project(copy))
    assert "next step: none, the project is built" in capsys.readouterr().out


def test_a_change_of_tests_travels(tmp_path, monkeypatch, capsys):
    folder, copy, there, other = two(tmp_path, monkeypatch)
    deploy(folder, copy)
    another_total(folder, there, other)
    for name in ("gold", "model", "report"):
        step(folder, name, monkeypatch=monkeypatch)
    before = everything(copy)
    other.orders.clear()
    capsys.readouterr()
    deploy(folder, copy)
    assert other.said("import") == ["cafe_3_gold.Notebook", "cafe_model.SemanticModel", "cafe_report.Report"] and "Ventas con IVA: 20627.09 in the model, 20627.09 in gold. Match: yes" in capsys.readouterr().out
    assert {name.split("/")[1] for name, content in everything(copy).items() if before.get(name) != content and "/" in name} == {"cafe_3_gold.Notebook", "cafe_model.SemanticModel", "cafe_report.Report"}
    definitions.write(copy / "plan.json", json.loads(before["plan.json"]))  # somebody writes in the plan of Production
    build.status(build.Project(copy))
    assert "next step: with the to-production guide (/fabric-starter:to-production): it is not as its plan.json says" in capsys.readouterr().out


def test_a_change_that_goes_back_in_tests_goes_back_in_production(tmp_path, monkeypatch, capsys):
    """Each step looks at what its piece has inside, and not at what was done after the last deploy: with the plan of before, again, Production is as it was."""
    folder, copy, there, other = two(tmp_path, monkeypatch)
    deploy(folder, copy)
    first, totals, plan = {name: item["sent"] for name, item in other.items.items() if "sent" in item}, state_of(copy)["totals"], (folder / "plan.json").read_bytes()
    numbers = [(area, dict(area.leaves["gold"]), area.model) for area in (there, other)]
    another_total(folder, there, other)
    for name in ("gold", "model", "report"):
        step(folder, name, monkeypatch=monkeypatch)
    deploy(folder, copy)
    assert {name for name, files in first.items() if files != other.items[name]["sent"]} == {ITEMS["gold_notebook"], ITEMS["model"], ITEMS["report"]} and len(state_of(copy)["totals"]) == len(totals) + 1
    (folder / "plan.json").write_bytes(plan)
    for area, gold, model in numbers:
        area.leaves["gold"], area.model = gold, model
    for name in ("gold", "model", "report"):
        step(folder, name, monkeypatch=monkeypatch)
    deploy(folder, copy)
    assert {name: item["sent"] for name, item in other.items.items() if "sent" in item} == first and state_of(copy)["totals"] == totals and not build.Project(copy).out_of_date()
    other.orders.clear()
    deploy(folder, copy)
    assert not other.said("import") and "NO, something is wrong" not in capsys.readouterr().out


def test_who_sees_what_travels_with_the_model(tmp_path, monkeypatch, capsys):
    """The people of each role do not: they are put in Fabric, in each workspace."""
    kitchen, counter = ({"name": name, "column": "categoria", "values": [value]} for name, value in (("Cocina", "Comida"), ("Barra", "Bebida")))
    folder, copy, there, other = two(tmp_path, monkeypatch, rules={"roles": [kitchen]})
    note = "NOTE: cafe_model has roles, and it was written again. Look in Fabric that the people are still in theirs"
    capsys.readouterr()
    deploy(folder, copy)
    assert note not in capsys.readouterr().out and state_of(copy)["rules"] == state_of(folder)["rules"]  # it is new: there is nobody in them yet
    definitions.write(folder / "plan.json", json.loads((folder / "plan.json").read_text(encoding="utf-8")) | {"rules": {"roles": [kitchen, counter]}})
    build.step(build.Project(folder), "model")
    other.orders.clear()
    capsys.readouterr()
    deploy(folder, copy)
    said, roles = capsys.readouterr().out, {path: content for path, content in other.items[ITEMS["model"]]["sent"].items() if "roles/" in path}
    assert other.said("import") == [ITEMS["model"]] and said.count(note) == 1 and [role["name"] for role in state_of(copy)["rules"]["roles"]] == ["Cocina", "Barra"]
    assert sorted(roles) == ["definition/roles/barra.tmdl", "definition/roles/cocina.tmdl"] and roles == {path: content for path, content in there.items[ITEMS["model"]]["sent"].items() if "roles/" in path}


def test_what_the_person_changed_in_tests_travels_too(tmp_path, monkeypatch, capsys):
    """The pieces as somebody left them in the workspace of Tests, with the ids of Production: also the first time, when there is still nothing there."""
    folder, copy, there, other = two(tmp_path, monkeypatch)
    page = {"displayName": "Mi página"}
    there.items["cafe_report.Report"]["files"] |= {PAGE: json.dumps(page).encode("utf-8"), ".platform": b"{}"}
    there.items["cafe_3_gold.Notebook"]["text"] += "\n# mine\n"
    there.items["cafe_pipeline.DataPipeline"]["text"] = there.items["cafe_pipeline.DataPipeline"]["text"].replace('"Gold"', '"My gold"')
    deploy(folder, copy, ["report", "gold_notebook", "pipeline"])
    sent = {kind: other.items[ITEMS[kind]]["sent"] for kind in ("report", "gold_notebook", "pipeline")}
    assert json.loads(sent["report"][PAGE]) == page and b"# mine" in sent["gold_notebook"]["notebook-content.py"] and b"My gold" in sent["pipeline"]["pipeline-content.json"]
    assert json.loads(sent["report"][".platform"])["metadata"]["displayName"] == "cafe_report" and b"Data Source" not in sent["report"]["definition.pbir"]  # its name and its model are the ones of here
    each_one_with_its_ids(folder, copy, there, other)
    project = build.Project(copy)
    assert all(project.state["written"][kind] == project.state["uploaded"][kind] == build.mark(project.files(kind)) for kind in sent) and not project.given and not project.theirs
    other.orders.clear()
    capsys.readouterr()
    deploy(folder, copy, ["report"])
    assert not other.said("import")  # it is already there
    with build.deploying(project):  # and now it is the one of the guide again
        build.step(project, "report")
    assert other.said("import") == ["cafe_report.Report"] and "Using your changes" not in capsys.readouterr().out and json.loads(other.items["cafe_report.Report"]["sent"][PAGE]) != page


@pytest.mark.parametrize("by_hand", [[], ["gold_notebook"]])
@pytest.mark.parametrize("to", ["warehouse", "sqldatabase"])
def test_a_result_that_is_not_in_the_lakehouse(tmp_path, monkeypatch, to, by_hand):
    """Its address is another one in Production, and the one of a database has inside the id of the database too."""
    folder, copy, there, other = two(tmp_path, monkeypatch, to=to)
    there.items["cafe_3_gold.Notebook"]["text"] += "\n# mine\n"
    deploy(folder, copy, by_hand)
    each_one_with_its_ids(folder, copy, there, other)
    gold = other.items["cafe_3_gold.Notebook"]["text"]
    assert build.Project(copy).ids()["address"] in gold and build.Project(folder).ids()["address"] not in gold and there.number not in gold and gold.endswith("# mine\n") == bool(by_hand)


def test_what_the_person_changed_in_a_project_that_loads_only_what_is_new(tmp_path, monkeypatch, capsys):
    """Its notebooks are the ones of apply. So they go in the dictionary after the first steps, which make the usual ones."""
    folder, copy, there, other = two(tmp_path, monkeypatch)
    incremental.draft(folder, None, [])
    incremental.apply(folder)
    there.items["cafe_3_gold.Notebook"]["text"] += "\n# mine\n"

    def more(project):
        other.leaves = leaves(project.plan)
        project.given["gold_notebook"] = build.Project(folder).in_fabric("gold_notebook")[1]
        incremental.apply(copy)
        incremental.load(project, False)
    deploy(folder, copy, more=more)
    each_one_with_its_ids(folder, copy, there, other)
    mine, theirs = (area.items["cafe_3_gold.Notebook"]["text"] for area in (other, there))
    assert mine != theirs and mine.replace(other.number, there.number).replace(other.items["cafe_data.Lakehouse"]["id"], there.items["cafe_data.Lakehouse"]["id"]) == theirs and "# mine" in mine
    assert "NO, something is wrong" not in capsys.readouterr().out and "first_load" not in state_of(copy) and not build.Project(copy).out_of_date()


@pytest.mark.parametrize("name, kind", [("gold", "gold_notebook"), ("model", "model"), ("report", "report")])
@pytest.mark.parametrize("where", ["in Fabric", "here"])
def test_what_somebody_changed_in_production_is_asked(tmp_path, monkeypatch, capsys, name, kind, where):
    folder, copy, there, other = two(tmp_path, monkeypatch)
    deploy(folder, copy)
    item, project = other.items[ITEMS[kind]], build.Project(copy)
    file = {"gold_notebook": "notebook-content.py", "model": "definition/model.tmdl", "report": PAGE}[kind]
    if where == "here":
        (project.files(kind) / file).write_text("# mine", encoding="utf-8")
    elif kind == "gold_notebook":
        item["text"] = "# mine"
    else:
        item["files"][file] = b'{"mine": 1}'
    other.orders.clear()
    before, changed = everything(copy), {kind: {**{path: content for path, content in item["sent"].items()}}} if kind == "report" else None

    def again(replace=False):
        project = build.Project(copy)
        with build.deploying(project, replace):
            build.step(project, name)
    with pytest.raises(SystemExit, match=f"{ITEMS[kind].partition('.')[0]} was changed in Production.*, after deploy put it there. Nothing was changed now. ASK what they want. To keep that change: make it in Tests too. Then, or if it can go: do deploy again with --replace.") as ending:
        again()
    assert "and not only this step" not in str(ending.value) and str(ending.value).endswith(str(project.files(kind)) if where == "here" else project.link(kind))
    assert not other.said("import") and {path: content for path, content in everything(copy).items() if path != "state.json"} == {path: content for path, content in before.items() if path != "state.json"}
    capsys.readouterr()
    again(replace=True)
    kept = [content for path, content in everything(copy).items() if path.startswith("copies/") and path.endswith(file)]
    assert len(kept) == 1 and b"mine" in kept[0] and other.said("import") == [ITEMS[kind]] * (where == "in Fabric") and b"mine" not in b"".join(item["sent"].values())  # if it was only here, Fabric has the good one
    assert b"mine" not in (project.files(kind) / file).read_bytes()
    again()
    assert not project.replace and "Using your changes" not in capsys.readouterr().out


def test_an_order_that_opens_the_project_again_inside_deploy(tmp_path, monkeypatch, capsys):
    """new-data and table-care open the folder that they get. What they write in state.json is there for deploy, which goes on with it."""
    folder, copy, there, other = two(tmp_path, monkeypatch)
    incremental.draft(folder, None, [])

    def more(project):
        other.leaves = leaves(project.plan)
        project.state["seen by deploy"] = True
        incremental.apply(copy)
        assert project.state["incremental"] == project.plan["incremental"] and project.state["first_load"] and project.state["seen by deploy"] and "deploying" in project.state
        incremental.load(project, False)
        care.draft(copy, 7, False)
        assert incremental.TAKEN[(copy / "loading.lock").resolve()][1] is project
        with pytest.raises(SystemExit, match="When it is solved, do deploy again, and not only this step"):
            incremental.arrive(copy, "ventas", str(folder / "plan.json"), None)
        project.state["and after"] = True
    deploy(folder, copy, more=more)
    state = state_of(copy)
    assert state["incremental"] and "first_load" not in state and state["seen by deploy"] and state["and after"] and "deploying" not in state and not (copy / "loading.lock").exists() and not incremental.TAKEN
    capsys.readouterr()
    incremental.arrive(copy, None, None, True)  # and Production goes on by itself: its files, its loads and its state
    assert "with 7 rows, to Files/landing/new of cafe_data" in capsys.readouterr().out and [batch["loaded"] for batch in state_of(copy)["batches"]["ventas"]] == [True, False]
    begin(monkeypatch)
    monkeypatch.setattr(sys, "argv", ["load.py", "run", str(copy)])
    incremental.main()
    assert "NO, something is wrong" not in capsys.readouterr().out and len(state_of(folder).get("batches", {})) == 0
    assert not [name for name in there.files if "landing/new" in name] and [name for name in other.files if "landing/new" in name]


def test_deploy_cut_at_any_moment_goes_on(tmp_path, monkeypatch, capsys):
    folder, copy, there, other = two(tmp_path, monkeypatch)
    deploy(folder, copy)
    another_total(folder, there, other)
    for said, where in every_cut(copy, there, "late", lambda: deploy(folder, copy), monkeypatch, capsys):
        state = state_of(copy)
        assert state["done"] == build.STEPS and not {"deploying", "running", "creating", "writing"} & set(state) and state["made"]["report"] == build.made_of(build.Project(folder).plan, "report"), where
        assert sorted(other.items) == sorted(there.items) and not there.orders and "NO, something is wrong" not in said, where


def test_without_time_deploy_says_to_do_deploy_again(tmp_path, monkeypatch, capsys):
    folder, copy, there, other = two(tmp_path, monkeypatch)
    deploy(folder, copy)
    another_total(folder, there, other)
    begun = []

    def command():
        begin(monkeypatch)
        begun.append("deploying" in state_of(copy))
        deploy(folder, copy)
    for first, said, where in every_end(copy, there, command, monkeypatch, capsys):
        assert "NEXT: do deploy again. It goes on from where it was, and does nothing twice." in first and "do this step again" not in first, where
        assert state_of(copy)["done"] == build.STEPS and "deploying" not in state_of(copy), where
    assert True in begun  # the ones that were cut say so: status looks at it


def test_status_says_that_deploy_did_not_finish(tmp_path, monkeypatch, capsys):
    folder, copy, there, other = two(tmp_path, monkeypatch)
    other.failing["cafe_2_silver.Notebook"] = "[Error] it could not"
    with pytest.raises(SystemExit, match="When it is solved, do deploy again, and not only this step"):
        deploy(folder, copy)
    capsys.readouterr()
    build.status(build.Project(copy))
    assert "next step: with the to-production guide (/fabric-starter:to-production): the last deploy did not finish. Do deploy again: it goes on from where it was" in capsys.readouterr().out
    assert not build.Project.deploys and not fabric.NOW["order"]
    deploy(folder, copy)
    assert state_of(copy)["done"] == build.STEPS


def test_the_project_goes_before_its_copy(tmp_path, monkeypatch, capsys):
    folder, copy, _, _ = two(tmp_path, monkeypatch)
    folder.rename(tmp_path / "zeta")
    monkeypatch.chdir(tmp_path)
    assert [(name, where) for name, where, _ in build.already_here("Cafe")] == [("Cafe", "the folder zeta"), ("Cafe", "the folder cafe - p, which is its copy in Production")]


def test_status_says_what_can_come_after_a_project_that_is_built(tmp_path, monkeypatch, capsys):
    folder, copy, there, other = two(tmp_path, monkeypatch, rules={"describe": {"measures": {"Ventas": "Unidades por precio"}}})

    def after(folder):
        capsys.readouterr()
        build.status(build.Project(folder))
        return [line.removeprefix("from here, ").partition(".")[0] for line in capsys.readouterr().out.splitlines() if line.startswith("from here, ")]
    better = [f"if they want it: {piece['es']['name']}" for piece in route.ROUTE["grow"][4:]]  # what makes it better goes after what looks after it
    assert better and after(folder) == ["if they want it: Quién ve qué", "done: Orden y confianza", "if they want it: Tus versiones", "if they want it: De pruebas a producción", *better] and not after(copy)
    deploy(folder, copy)
    definitions.write(folder / ".git" / "HEAD", {"ref": "main"})
    assert after(folder) == ["if they want it: Quién ve qué", "done: Orden y confianza", "done: Tus versiones", "done: De pruebas a producción", *better] and not after(copy)
    another_total(folder)
    assert not after(folder)  # first, what is not finished
    assert build.production_of(folder) == copy and build.tests_of(copy) == folder and build.tests_of(folder) is build.production_of(copy) is None
    monkeypatch.chdir(folder)
    assert build.production_of(build.Project(".").folder) == copy


def test_a_plan_that_is_not_one_is_of_nobody(tmp_path):
    for name, text in {"one": "{", "two": "[1]", "three": '{"copy_of": true}', "four": '{"copy_of": ""}'}.items():
        (tmp_path / name).mkdir()
        (tmp_path / name / "plan.json").write_text(text, encoding="utf-8")
        assert build.production_of(tmp_path / name) is None and (build.tests_of(tmp_path / name) is None or name == "three")
    assert build.tests_of(tmp_path / "nothing") is None


def test_deleting_the_copy_says_first_that_it_is_production(tmp_path, monkeypatch, capsys):
    folder, copy, there, other = two(tmp_path, monkeypatch)
    deploy(folder, copy)
    before = everything(folder)
    capsys.readouterr()
    deletes(folder, monkeypatch)
    said = capsys.readouterr().out
    assert "PRODUCTION" not in said and f"\nThe workspace w stays\nIts copy in Production, in {copy}, stays as it is\nAnd, on this computer" in said
    deletes(copy, monkeypatch)
    said = capsys.readouterr().out
    assert said.startswith(f"WARNING: this is PRODUCTION, what people look at every day, and not a test. The project of Tests is in {folder}, and nothing of it is deleted.") and "\np.Workspace/cafe_report.Report\n" in said
    assert "\nThe workspace p stays\n" in said and "Its copy" not in said and len(other.items) == 7
    deletes(copy, monkeypatch, "--yes")
    assert not other.items and len(there.items) == 7 and everything(folder) == before and (copy / "plan.json").exists() and not (copy / "state.json").exists()
    deploy(folder, copy)  # and it can be made again
    assert state_of(copy)["done"] == build.STEPS and sorted(other.items) == sorted(there.items)


def test_the_connection_that_production_uses_is_not_deleted_with_tests(tmp_path, monkeypatch, capsys):
    folder, copy, there, other = two(tmp_path, monkeypatch, rules={"roles": [{"name": "Cocina", "column": "categoria", "values": ["Comida"]}]})
    made, mine = folder / "connection.json", {"id": "C", "name": "the sales"}
    definitions.write(made, mine)
    monkeypatch.setattr(remove, "every", lambda: [mine])
    there.reply("connections/C", method="DELETE")
    deletes(folder, monkeypatch)
    said = capsys.readouterr().out
    assert "The connection the sales, which was created for this project" in said and "The workspace w stays, and so does its identity, if somebody made one for it" in said  # the copy is only a plan
    deploy(folder, copy)
    capsys.readouterr()
    deletes(folder, monkeypatch)
    assert f"Its copy in Production, in {copy}, stays as it is, and so does the connection the sales, because it uses it" in capsys.readouterr().out
    deletes(folder, monkeypatch, "--yes")
    assert not there.items and len(other.items) == 7 and made.exists() and not [call for call in there.calls if call[0] == "DELETE"]
    deletes(copy, monkeypatch, "--yes")
    capsys.readouterr()
    deletes(folder, monkeypatch, "--yes")  # now nobody uses it
    assert "Deleted: the connection the sales" in capsys.readouterr().out and not made.exists() and [call[1] for call in there.calls if call[0] == "DELETE"] == ["connections/C"]


def test_deleting_a_project_leaves_its_versions(tmp_path, monkeypatch, capsys):
    folder, there = whole(tmp_path, monkeypatch)
    deletes(folder, monkeypatch)
    assert "Git" not in capsys.readouterr().out
    definitions.write(folder / ".git" / "HEAD", {"ref": "main"})
    deletes(folder, monkeypatch)
    assert f"The versions that Git keeps in {folder} stay too, with the code of each piece\nAnd, on this computer, the folder" in capsys.readouterr().out
    deletes(folder, monkeypatch, "--yes")
    assert not there.items and (folder / ".git" / "HEAD").exists() and "And the versions that Git keeps, with the code of each piece." in capsys.readouterr().out


# ---------------------------------------------------------------- files that go up as they are

def another_version(tmp_path, monkeypatch, capsys):
    """A project with a change that was made after its first version, and the files and the plan of that version. What somebody goes back to."""
    folder, there = whole(tmp_path, monkeypatch, rules={"roles": [{"name": "Cocina", "column": "categoria", "values": ["Comida"]}]})
    project = build.Project(folder)
    first, plan = {kind: project.in_fabric(kind)[1] for kind in ITEMS}, project.plan
    another_total(folder, there)
    for name in ("gold", "model", "report"):
        step(folder, name, monkeypatch=monkeypatch)
    there.orders.clear()
    capsys.readouterr()
    return folder, there, first, plan


def go_back(folder, pieces, plan, **more):
    """What an order that goes back does, in short: the plan of that version, and its files. How many it uploaded, and the project."""
    project = build.Project(folder)
    with incremental.one_at_a_time(project, "back"):
        project.begin()
        project.plan = plan
        definitions.write(folder / "plan.json", plan)
        return project.upload_as_is(pieces, **more), project


def as_it_was(folder, there, first, plan, where=""):
    """After going back, Fabric has the first version, state.json agrees with it, and nobody asks for anything."""
    project = build.Project(folder)
    assert {kind: project.in_fabric(kind)[0] for kind in ITEMS if kind != "model"} == {kind: build.meaning(first[kind], project.type(kind)) for kind in ITEMS if kind != "model"}, where  # a model comes back in its own way
    assert not project.out_of_date() and project.following() == (None, "") and not project.rules_wait(), where
    for kind, (now, mine) in project.look_at(ITEMS).items():
        assert mine and not project.changed_by_hand(kind, now) and project.would_lose(kind, now) is None and now[0] == project.state["in_fabric"][kind], (kind, where)
        assert project.state["written"][kind] == project.state["uploaded"][kind] == build.mark(project.files(kind)), (kind, where)


def test_files_that_go_up_as_they_are(tmp_path, monkeypatch, capsys):
    folder, there, first, plan = another_version(tmp_path, monkeypatch, capsys)
    before = state_of(folder)
    changed, project = go_back(folder, first, plan)
    said = capsys.readouterr().out
    assert changed == 3 and sorted(there.said("import")) == ["cafe_3_gold.Notebook", "cafe_model.SemanticModel", "cafe_report.Report"] and "cafe_pipeline, already as it has to be" in said  # the pipeline did not change
    assert said.count("NOTE: cafe_model has roles, and it was written again") == 1 and "Using your changes" not in said and not (folder / "copies").exists()
    as_it_was(folder, there, first, plan)
    assert state_of(folder)["items"] == before["items"] and project.state == state_of(folder)
    build.status(build.Project(folder))
    assert "next step: none, the project is built" in capsys.readouterr().out
    there.orders.clear()
    assert go_back(folder, first, plan)[0] == 0 and not there.said("import")  # again, and nothing goes up
    for name in ("gold", "model", "report"):
        step(folder, name, monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert "Using your changes" not in said and "changed in Fabric" not in said and not (folder / "copies").exists()  # the steps go on as always
    assert there.items["cafe_3_gold.Notebook"]["sent"]["notebook-content.py"] == first["gold_notebook"]["notebook-content.py"]


def test_what_somebody_changed_after_that_version_goes_without_asking(tmp_path, monkeypatch, capsys):
    """Who goes back has just kept what there is: it is not asked, and it is not brought here either."""
    folder, there, first, plan = another_version(tmp_path, monkeypatch, capsys)
    there.items["cafe_3_gold.Notebook"]["text"] += "\n# IVA"
    there.items["cafe_report.Report"]["files"][PAGE] = b'{"mine": 1}'
    go_back(folder, first, plan)
    said = capsys.readouterr().out
    assert "ASK" not in said and "was changed in Fabric" not in said and not (folder / "copies").exists()
    as_it_was(folder, there, first, plan)


def test_a_change_of_here_that_was_never_in_fabric_is_kept(tmp_path, monkeypatch, capsys):
    folder, there, first, plan = another_version(tmp_path, monkeypatch, capsys)
    file = build.Project(folder).files("gold_notebook") / "notebook-content.py"
    file.write_text("# mine", encoding="utf-8")
    go_back(folder, first, plan)
    assert "The files of cafe_3_gold here had a change that was not in Fabric. A copy of how it was is in " in capsys.readouterr().out
    assert [content for path, content in everything(folder).items() if path.startswith("copies/") and path.endswith(".py")] == [b"# mine"]
    as_it_was(folder, there, first, plan)


def test_a_piece_of_that_version_with_a_change_of_the_person(tmp_path, monkeypatch, capsys):
    """The next step respects it, as it did then."""
    folder, there, first, plan = another_version(tmp_path, monkeypatch, capsys)
    first["gold_notebook"] = {"notebook-content.py": first["gold_notebook"]["notebook-content.py"] + b"\n# mine\n"}
    _, project = go_back(folder, first, plan, by_hand=["gold_notebook"])
    assert project.touched("gold_notebook") and not project.touched("report") and project.would_lose("gold_notebook", project.in_fabric("gold_notebook")) is None and project.following() == (None, "")
    assert project.changed_by_hand("gold_notebook", project.in_fabric("gold_notebook")) and not project.changed_by_hand("report", project.in_fabric("report"))
    there.orders.clear()
    capsys.readouterr()
    step(folder, "gold", monkeypatch=monkeypatch)
    assert "Using your changes" in capsys.readouterr().out and not there.said("import") and there.items["cafe_3_gold.Notebook"]["text"].endswith("# mine\n")


@pytest.mark.parametrize("kind, reader, too", [("report", None, []), ("gold_notebook", "pipeline", []), ("model", "report", []), ("model", "report", ["report"])])
def test_a_piece_that_is_not_there_any_more_is_made_again(tmp_path, monkeypatch, capsys, kind, reader, too):
    """It has another id, and the piece that uses it has to know it, although nothing else of that one has changed."""
    folder, there, first, plan = another_version(tmp_path, monkeypatch, capsys)
    ids = build.Project(folder).ids()
    for gone in (kind, *too):  # nobody has written if Fabric deletes a report with its model
        del there.items[ITEMS[gone]]
    for said, where in every_cut(folder, there, "after", lambda: go_back(folder, first, plan, ids=ids), monkeypatch, capsys):
        now, state = there.items[ITEMS[kind]]["id"], state_of(folder)
        assert now == state["items"][kind] != ids[kind] and build.Project(folder).following() == (None, ""), where
        if reader:
            used = b"".join(there.items[ITEMS[reader]]["sent"].values())
            assert now.encode("utf-8") in used and ids[kind].encode("utf-8") not in used and state["uploaded"][reader] == build.mark(folder / "fabric" / ITEMS[reader]), where


def test_only_the_plan_goes_back(tmp_path, monkeypatch, capsys):
    """Some pieces are the same with the two plans, and nobody has to upload them for state.json to agree."""
    folder, there, first, plan = another_version(tmp_path, monkeypatch, capsys)
    _, project = go_back(folder, {"gold_notebook": first["gold_notebook"]}, plan)
    assert project.following()[0] == "model"
    project.as_the_plan_says()
    assert project.following() == (None, "") and build.Project(folder).following() == (None, "")


@pytest.mark.parametrize("how", ["after", "late"])
def test_files_that_were_cut_at_any_moment(tmp_path, monkeypatch, capsys, how):
    folder, there, first, plan = another_version(tmp_path, monkeypatch, capsys)
    for said, where in every_cut(folder, there, how, lambda: go_back(folder, first, plan, by_hand=["report"]), monkeypatch, capsys):
        project = build.Project(folder)
        assert project.touched("report") and "Using your changes" not in said and "ASK" not in said and not (folder / "copies").exists(), where
        project.state["written"]["report"] = project.state["uploaded"]["report"]
        project.save()
        as_it_was(folder, there, first, plan, where)
