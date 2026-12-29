"""The practice data of each approach, which is what somebody sees who has no files yet: invented, always the same, and the same story in the two languages."""
import hashlib
import json
import pathlib
import re
import sys

import pytest

import build
import focus
import practice
import sources


def test_there_is_practice_data_of_every_approach():
    assert list(practice.MADE) == list(focus.ALL) == list(focus.AREAS)


@pytest.mark.parametrize("lang", ("en", "es"))
def test_no_text_is_cut_in_the_pictures_of_the_guide(lang):
    """The page of each approach, as images/draw.py leaves it. A drawing cuts what does not fit, and in the report it would go to another line or be cut too."""
    pictures = sorted((pathlib.Path(__file__).parents[1] / "images").glob(f"approach-*-{lang}.svg"))
    assert len(pictures) == len(focus.ALL)
    assert {one.name: found for one in pictures if (found := re.findall(r">([^<>]*…)<", one.read_text(encoding="utf-8")))} == {}


@pytest.mark.parametrize("name", focus.AREAS)
def test_the_practice_data_goes_through_the_guide(tmp_path, monkeypatch, capsys, name):
    """From the file to the plan, as the person does it: nothing to ask, every KPI of the approach comes out, it is the first one that the guide recommends, and the totals are the same ones in the two languages."""
    totals = {}
    for language in ("en", "es"):
        place = practice.file(name, language, tmp_path)
        first = hashlib.sha256(place.read_bytes()).hexdigest()
        assert hashlib.sha256(practice.file(name, language, tmp_path).read_bytes()).hexdigest() == first  # nothing in it is by chance
        monkeypatch.setattr(sys, "argv", ["build.py", "draft", str(tmp_path / language), "--project", "p", "--workspace", "w", "--lang", language, "--from", str(place), "--focus", name, "--kpi", *focus.ALL[name]["kpis"]])
        build.main()
        said = capsys.readouterr().out
        assert "The plan is ready." in said and "ASK" not in said and "FIX" not in said, said
        plan = json.loads((tmp_path / language / "plan.json").read_text(encoding="utf-8"))
        assert [kpi["id"] for kpi in plan["focus"]["kpis"]] == list(focus.ALL[name]["kpis"])
        rows, found = focus.rows_of(plan), sources.totals(plan)
        totals[language] = {one: found[called] for one, called in plan["focus"]["totals"].items()}
        assert focus.ranking({**plan, "gold": {**plan["gold"], "measures": [], "by": []}}, rows)[0][0] == name
        numbers = focus.Numbers(plan, rows, today=practice.LAST)
        assert all(numbers.value(kpi) is not None for kpi in focus.kpis(plan))
    assert totals["en"] == pytest.approx(totals["es"])
