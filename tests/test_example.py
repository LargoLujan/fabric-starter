"""A project made from the example by another version of the guide. Each version has its own folder, and the previous one can be gone after an update."""
import shutil

import pytest

import build
import definitions
import incremental
from test_live_steps import do, with_live
from test_steps import built, state_of, step


def with_another_version(tmp_path, monkeypatch, make, gone):
    """What another copy of the guide makes, in its own folder. gone: that folder is not there any more."""
    now, before = build.EXAMPLE, tmp_path / "plugins" / "fabric-starter" / "0.7.0" / "skills" / "new-project" / "example"
    shutil.copytree(now, before)
    monkeypatch.setattr(build, "EXAMPLE", before)
    found = make()
    monkeypatch.setattr(build, "EXAMPLE", now)
    if gone:
        shutil.rmtree(tmp_path / "plugins")
    return found


@pytest.mark.parametrize("gone", [False, True])
@pytest.mark.parametrize("lang, second", [("es", "ventas_dia_2.csv"), ("en", "sales_day_2.csv")])
def test_the_second_day_arrives_after_an_update(tmp_path, monkeypatch, capsys, lang, second, gone):
    folder, there = with_another_version(tmp_path, monkeypatch, lambda: built(tmp_path, monkeypatch, "model", lang=lang), gone)
    assert "0.7.0" in (folder / "plan.json").read_text(encoding="utf-8")
    project = build.Project(folder)
    assert incremental.is_example(project.plan)
    project.state["incremental"] = project.plan["incremental"] = incremental.propose(project.plan)
    project.save()
    definitions.write(folder / "plan.json", project.plan)
    capsys.readouterr()
    incremental.arrive(folder, None, None, True)
    main = project.plan["gold"]["main"]
    assert "with 7 rows" in capsys.readouterr().out and state_of(folder)["batches"][main][-1]["from"].endswith(second)


def test_the_guide_goes_on_after_an_update(tmp_path, monkeypatch, capsys):
    folder, there = with_another_version(tmp_path, monkeypatch, lambda: built(tmp_path, monkeypatch, "gold"), True)
    capsys.readouterr()
    for name in ("bronze", "silver", "gold", "model"):  # bronze and gold read the files again
        step(folder, name, monkeypatch=monkeypatch)
    said = capsys.readouterr().out
    assert said.count("Match: yes") == 6 and said.count("18751.9 in the files, worked out here without Fabric") == 1


@pytest.mark.parametrize("gone", [False, True])
def test_the_live_data_go_on_after_an_update(tmp_path, monkeypatch, capsys, gone):
    folder, there = with_another_version(tmp_path, monkeypatch, lambda: with_live(tmp_path, monkeypatch, "files"), gone)
    do(folder, "apply", monkeypatch=monkeypatch)  # the first file of what arrives is of the example too
    do(folder, "send", "--example", monkeypatch=monkeypatch)
    do(folder, "run", monkeypatch=monkeypatch)
    assert "11 in silver" in capsys.readouterr().out and len(state_of(folder)["live_files"]) == 2


@pytest.mark.parametrize("where, inside, gone", [
    ("mine", "Id venta;Fecha;Id producto;Unidades;Precio\n1;01/12/2026;1;2;1,5\n", False),
    ("mine", None, True),  # the name alone says nothing
    ("example/es", "Id venta;Fecha;Id producto;Unidades;Precio\n1;01/12/2026;1;2;1,5\n", False),
    ("example/es", None, True),
    ("skills/new-project/example/es", "Id venta;Fecha;Id producto;Unidades;Precio\n1;01/12/2026;1;2;1,5\n", False),
])
def test_the_files_of_somebody_are_not_the_example(tmp_path, where, inside, gone):
    file = tmp_path / where / "ventas.csv"
    file.parent.mkdir(parents=True)
    file.write_text(inside or (build.EXAMPLE / "es" / "ventas.csv").read_text(encoding="utf-8"), encoding="utf-8")
    columns = build.sources.look(str(file))["columns"]
    if gone:
        file.unlink()
    assert build.example_file(str(file), columns, "es") is None and build.still_there(str(file), columns, "es") == str(file)


def test_the_same_file_in_any_folder_is_the_example(tmp_path):
    inside = (build.EXAMPLE / "es" / "ventas.csv").read_bytes()
    columns = build.sources.look(str(build.EXAMPLE / "es" / "ventas.csv"))["columns"]
    (tmp_path / "ventas.csv").write_bytes(inside.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))  # git writes it like this in some computers
    assert build.example_file(str(tmp_path / "ventas.csv"), columns, "es") == str(build.EXAMPLE / "es" / "ventas.csv")
    gone = r"C:\Users\x\.claude\plugins\cache\fabric-starter\fabric-starter\0.7.0\skills\new-project\example\es\ventas.csv"
    assert build.example_file(gone, columns, "es") and build.example_file(gone, dict(list(columns.items())[:-1]), "es")  # the plan can leave a column out
    assert not build.example_file(gone, columns, "en") and not build.example_file(gone, columns | {"color": {"original": "Color"}}, "es") and not build.example_file(gone.replace("example", "other"), columns, "es")
