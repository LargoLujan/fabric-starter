"""What the other guides do when the project has a model in a star: the pipeline that fails in its tables, the versions, the roles, and the way to Production, where the star does not go yet."""
import json

import pytest

import build
import care
import definitions
import govern
from conftest import begin
from test_saves import say  # noqa: F401  what the guide of the versions says: a fixture
from test_ship import PIPELINE, Shop
from test_star import DAY_2, RULES, Models, cleaned, do, made, pieces, star_of, stopped, written
from test_steps import step


def test_the_pipeline_fails_in_the_star(tmp_path, monkeypatch):
    """Its notebook is the last one: what went wrong in it is said as with the others, and what went wrong the last time is not."""
    folder, there, _ = star_of(tmp_path, monkeypatch, steps=build.STEPS)
    assert do(folder, "apply", monkeypatch=monkeypatch)
    there.story, there.checks["error_star.txt"], api = ["Failed"], "what went wrong the last time", there.api
    with pytest.raises(SystemExit) as ending:
        step(folder, "pipeline", monkeypatch=monkeypatch)
    assert "cafe_pipeline did not finish well" in ending.value.code and "the last time" not in ending.value.code

    def fails(audience, path):
        there.checks["error_star.txt"] = "AnalysisException: no such column"
        return api(audience, path)
    monkeypatch.setattr(there, "api", fails)
    with pytest.raises(SystemExit, match="cafe_pipeline did not finish well.\nReason in star: AnalysisException: no such column"):
        step(folder, "pipeline", monkeypatch=monkeypatch)


def test_somebody_deleted_its_notebook(tmp_path, monkeypatch):
    folder, there, _ = star_of(tmp_path, monkeypatch)
    assert do(folder, "apply", monkeypatch=monkeypatch)
    del there.items[pieces(folder)[0]]
    assert "cafe_7_estrella is not in Fabric any more: it was deleted there. Nothing was loaded. Make it again with the step apply, of the better-model guide" in stopped(folder, "run", monkeypatch=monkeypatch)


@pytest.mark.parametrize("to", ["lakehouse", "mine.Lakehouse"])
def test_its_tables_are_looked_after_as_the_one_of_gold(tmp_path, monkeypatch, to):
    """They are read by a model too, so they are written for it. In a lakehouse of somebody else, none of them."""
    folder, _, _ = star_of(tmp_path, monkeypatch, to=to)
    before = care.tables_of(build.Project(folder))
    assert do(folder, "apply", monkeypatch=monkeypatch)
    project = build.Project(folder)
    new = {name: layer for name, layer in care.tables_of(project).items() if name not in before}
    assert new == (dict.fromkeys([f"gold/{name}" for name in ("fact_ventas", "dim_productos", "dim_calendario")], "gold") if to == "lakehouse" else {}), new
    if new:
        assert all(care.propose(project, 7, False)["tables"][name]["vorder"] for name in new)


def test_a_star_that_is_half_done_goes_first(say, tmp_path, monkeypatch):  # noqa: F811
    folder, there, _ = star_of(tmp_path, monkeypatch, steps=build.STEPS)
    assert "Version 1, saved" in say(folder, "save", "--message", "Uno")
    definitions.write(folder / "state.json", written(folder, "state") | {"star_left": True})
    assert "the last apply was cut before it ended. Do first apply, with the better-model guide (/fabric-starter:better-model)" in say(folder, "back", "--to", "1") and not there.said("import")


def test_new_roles_in_the_model_of_always(tmp_path, monkeypatch, capsys):
    """Whoever puts them there does not have to remember that there is another model that shows the same."""
    folder, there, _ = star_of(tmp_path, monkeypatch)
    assert do(folder, "apply", monkeypatch=monkeypatch)
    definitions.write(folder / "plan.json", written(folder, "plan") | {"rules": RULES})
    old = "cafe_modelo_estrella still has what there was before. Remake the star: do apply again, of the better-model guide (/fabric-starter:better-model)"
    for then in (True, False):
        begin(monkeypatch)
        capsys.readouterr()
        govern.apply(folder)
        assert (old in capsys.readouterr().out) == then
        assert do(folder, "apply", monkeypatch=monkeypatch)


def star_in(shop, *files):
    """A star in Tests. files: the ones that arrived after the first ones."""
    folder, there = shop.folder, shop.there
    assert do(folder, "draft", monkeypatch=shop.monkeypatch)
    project, usual = build.Project(folder), there.says
    rows = cleaned(project.plan, *files)
    spark, name = made(project.plan, rows, project.state), f"{project.plan['star']['model']}.SemanticModel"
    there.leaves["star"], models = spark.checks, Models(project.plan, rows, spark)

    def says(method, audience, path, body):
        """The coffee answers for the usual model, and only its totals."""
        query = body["queries"][0]["query"] if path.endswith("/executeQueries") else ""
        of_the_star = name in there.items and there.items[name]["id"] in path
        return {"results": [{"tables": [{"rows": models.answer(of_the_star, query)}]}]} if query and of_the_star else usual(method, audience, path, body)
    shop.monkeypatch.setattr(there, "says", says)
    assert do(folder, "apply", monkeypatch=shop.monkeypatch)


@pytest.mark.parametrize("days", [0, 2])
def test_the_star_stays_in_tests(tmp_path, monkeypatch, capsys, days):
    """Its tables are made at the end of the pipeline of Tests, and the one of Production does not have it: for Production nothing has changed, and nothing has to be loaded there again."""
    shop = Shop(tmp_path, monkeypatch, capsys, days=days)
    shop.to_production()
    star_in(shop, *[str(build.EXAMPLE / "es" / DAY_2["es"])] * (days == 2))
    pipeline, activities = shop.there.items[PIPELINE], lambda area: [one["name"] for one in json.loads(area.items[PIPELINE]["text"])["properties"]["activities"]]
    assert activities(shop.there) == ["Bronze", "Silver", "Gold", "Star"] and "No hay nada que llevar" in shop.do("plan")
    theirs = json.loads(pipeline["text"])
    theirs["properties"]["description"] = "mine"  # and what somebody changes in it by hand, travels without the star
    pipeline["text"] = json.dumps(theirs)
    plan, _ = shop.trip()
    assert "- Cambia una pieza: el pipeline." in plan and "- También viaja lo que cambiaste a mano en Pruebas: el pipeline." in plan
    assert activities(shop.other) == ["Bronze", "Silver", "Gold"] and '"mine"' in shop.other.items[PIPELINE]["text"] and not [name for name in shop.other.items if "estrella" in name] and "No hay nada que llevar" in shop.do("plan")
    theirs["properties"]["activities"].append({"name": "Mine", "type": "Wait", "dependsOn": [{"activity": "Star", "dependencyConditions": ["Succeeded"]}], "typeProperties": {"waitTimeInSeconds": 1}})
    pipeline["text"] = json.dumps(theirs)  # but something that goes after the star would have Production start the one of Tests
    assert "FIX: ventas_cafe_pipeline was changed by hand in Tests, and it looks at something of that workspace that does not travel: ventas_cafe_7_estrella. Production would read it from Tests." in shop.do("plan", code=1)


def test_production_after_the_star(tmp_path, monkeypatch, capsys):
    shop = Shop(tmp_path, monkeypatch, capsys, days=0)
    star_in(shop)
    plan, said = shop.to_production()
    assert "- En Pruebas de momento, porque esta guía todavía no lo lleva a Producción: el modelo en estrella, con su informe." in plan and "No piece of Production reads the data of Tests." in said and not [name for name in shop.other.items if "estrella" in name]
