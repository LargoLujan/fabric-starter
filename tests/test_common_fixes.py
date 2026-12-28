"""Small faults of the code that all the guides share, found by reading it. Each test is the one that failed before its fix."""
import json

import pytest

import build
import definitions
import incremental
import sources
from test_steps import ROOT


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


def test_the_guide_of_new_data_knows_the_third_day():
    """Claude only uses what its guide says that there is: without this, nobody finds the file of the third day."""
    said = (ROOT / "skills/new-data/SKILL.md").read_text(encoding="utf-8").split("## The example")[1].split("\n## ")[0]
    days = [{lang: sources.read(str(build.EXAMPLE / lang / name)) for lang, name in day.items()} for day in (incremental.DAY_2, incremental.DAY_3)]
    assert '`arrive "<project folder>" --example 3`' in said and "with four new sales" in said
    for lang in ("es", "en"):
        before, new = (table[lang]["rows"] for table in days)
        assert len(new) == 4 and not {row[0] for row in new} & {row[0] for row in before}
