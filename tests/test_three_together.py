"""Who sees what, versions and Production together, one after another on the same café: the story of stages 6 to 9 of the guide."""
import sys

import build
import definitions
import govern
import saves
from conftest import begin
from test_govern import Model
from test_ship import DAY_2, DAY_3, GOLD, Shop


def test_the_three_commands_one_after_another(git, tmp_path, monkeypatch, capsys):
    shop = Shop(tmp_path, monkeypatch, capsys)
    models = {coffee.area.number: Model(coffee, monkeypatch) for coffee in (shop.tests, shop.production)}
    monkeypatch.setattr(sys.modules["sempy.fabric"], "evaluate_dax", lambda dataset, dax_string, workspace=None, role=None: models[str(workspace)].evaluate_dax(dataset, dax_string, workspace, role))
    shop.there.reply("/roleAssignments", {"value": [{"id": "x", "principal": {"id": "x", "type": "User", "displayName": "Somebody"}, "role": "Admin"}]}, method="GET")
    shop.there.reply("/connections", {"value": [{"connectivityType": "Automatic", "connectionDetails": {"type": "AzureDataLakeStorage", "path": "https://somewhere"}}]}, method="GET")

    def run(main, folder, command, *more, code=0):
        begin(monkeypatch)
        monkeypatch.setattr(sys, "argv", ["x.py", command, str(folder), *more])
        capsys.readouterr()
        try:
            main()
            ended = 0
        except SystemExit as ending:
            ended = ending.code
        said = capsys.readouterr().out + (ended if isinstance(ended, str) else "")
        assert code in ("stops" if isinstance(ended, str) else int(ended or 0), None), said
        return said

    def rules(command, *more, folder=None, code=0):
        return run(govern.main, folder or shop.folder, command, *more, code=code)

    def versions(command, *more, folder=None, code=0):
        return run(lambda: saves.main("look", "save", "history", "show", "back"), folder or shop.folder, command, *more, code=code)

    # who sees what, in Tests, and a version of it
    rules("draft", "--role", "Cocina: Categoría = Comida", "Barra: Categoría = Bebida", "Gestoría: todo")
    rules("plan")
    rules("apply")
    rules("check")
    versions("save", "--message", "Todo funciona")
    # to Production
    shop.do("draft", "--production", "Producción")
    said = shop.do("plan")
    assert "Lo que deja ver cada rol viaja dentro del modelo: Cocina, Barra y Gestoría." in said
    shop.do("deploy")
    assert shop.production.totals() == DAY_2 and "No hay nada que llevar" in shop.do("plan")
    # in Production: who sees what
    assert "This is the copy in Production" in rules("look", folder=shop.copy)
    assert shop.other.number in rules("share", folder=shop.copy)
    assert rules("check", folder=shop.copy).count("Match: yes") >= 3
    for command, more in (("draft", ["--no-roles"]), ("apply", [])):
        assert "copy in Production" in rules(command, *more, folder=shop.copy, code="stops")
    versions("look", folder=shop.copy, code=None)
    versions("save", "--message", "x", folder=shop.copy, code=None)
    assert "copy in Production" in versions("back", "--to", "1", folder=shop.copy, code="stops")
    assert "No hay nada que llevar" in shop.do("plan")
    # the tax
    shop.tax()
    said = shop.do("plan")
    assert "- Cambian tres piezas: el cuaderno de gold, el modelo y el informe.\n- Las otras cuatro piezas se quedan como están." in said and "WARNING" not in said
    said = shop.do("deploy")
    assert "has roles, and it was written again" in said and "still reads with the identity" in said and shop.production.totals() == [*DAY_2, 20904.51]
    assert "how the model reads the data" in rules("look", folder=shop.copy)
    versions("save", "--message", "Ventas con IVA")
    # the third day, in Production
    shop.arrives(shop.copy, 3)
    assert "Production has one file more" in shop.do("compare") and shop.tests.totals() == [*DAY_2, 20904.51]
    # a bad change, and back
    good = shop.there.items[GOLD]["text"]
    shop.there.items[GOLD]["text"] = good.replace("(`unidades` * `precio`)", "(`unidades`)")
    shop.tests.run(full=True)
    said = shop.do("plan")
    assert "También viaja lo que cambiaste a mano en Pruebas: el cuaderno de gold." in said
    shop.do("deploy")
    assert shop.production.totals()[0] == DAY_3[1] and shop.tests.totals()[0] == DAY_2[1]
    history = versions("history")
    number = next(line.split()[0].strip(".:") for line in history.splitlines() if "Ventas con IVA" in line)
    versions("back", "--to", "".join(filter(str.isdigit, number)) or "2")
    assert shop.there.items[GOLD]["text"] == good
    said = shop.do("plan", code=1)
    assert "FIX: Tests is in the middle of a load." in said
    assert "FIX" in shop.do("deploy", code="stops")
    shop.load(None, "--full")
    said = shop.do("plan")
    assert "- Cambia una pieza: el cuaderno de gold." in said
    shop.do("deploy")
    assert shop.production.totals() == [*DAY_3, 21001.31] and shop.tests.totals() == [*DAY_2, 20904.51] and "No hay nada que llevar" in shop.do("plan")
    assert shop.do("compare").count("Match: yes") == 6 + 4
    # a role that changes in Tests
    rules("draft", "--role", "Cocina: Categoría = Comida", "Barra: Categoría = Bebida", "Gestoría: todo", "--hide", "Barra: Ventas")
    assert "nobody has said yes to it there, so it does not travel: who sees what" in shop.do("plan")
    rules("apply")
    assert "WARNING: what the role Barra lets people see changes in Production too." in shop.do("plan")
    shop.do("deploy")
    assert rules("check", folder=shop.copy).count("Match: yes") >= 3
    # what each thing is
    rules("draft", "--describe")
    rules("apply")
    said = shop.do("plan")
    assert "otra descripción" in said and "- Cambia una pieza: el modelo." in said
    shop.do("deploy")
    texts = {name: item.get("description") for name, item in shop.there.items.items()}
    assert all(texts.values()) and texts == {name: item.get("description") for name, item in shop.other.items.items()}, texts
    assert "No hay nada que llevar" in shop.do("plan") and "WITHOUT A DESCRIPTION: none" in rules("look", folder=shop.copy)
    assert shop.do("compare").count("Match: yes") == 6 + 4
    # going back that was cut
    state = shop.state(shop.folder)
    definitions.write(shop.folder / "state.json", state | {"back": {"to": 1}})
    shop.do("plan", code=1)
    shop.do("look", code=None)
    said = shop.do("deploy", code="stops")
    assert "save-versions guide" in said
    definitions.write(shop.folder / "state.json", state)
    begin(monkeypatch)
    monkeypatch.setattr(sys, "argv", ["build.py", "status", str(shop.copy)])
    capsys.readouterr()
    build.main()
    assert capsys.readouterr().out.strip()
