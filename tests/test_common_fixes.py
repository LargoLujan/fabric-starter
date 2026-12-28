"""Small faults of the code that all the guides share, found by reading it. Each test is the one that failed before its fix."""
import json

import pytest

import build
import definitions


@pytest.mark.parametrize("name, text, said", [
    ("plan.json", "{", " is not well written: "),
    ("plan.json", "{}", " is not a plan of this guide: it has no workspace"),
    ("state.json", "{", " is not well written: "),
])
def test_a_file_that_cannot_be_read_says_its_folder(tmp_path, name, text, said):
    """With Tests and Production there are two of each, and the person has to know which one to put right."""
    folder = tmp_path / "Ventas café - producción"
    definitions.write(folder / "plan.json", dict.fromkeys(("workspace", "destination", "names", "layers", "tables", "gold"), {}))
    (folder / name).write_text(text, encoding="utf-8")
    with pytest.raises(SystemExit) as stopped:
        build.Project(folder)
    assert f"{folder / name}{said}" in str(stopped.value)
