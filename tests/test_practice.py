"""The practice data of each approach, which is what somebody sees who has no files yet: invented, always the same, and the same story in the two languages."""
import hashlib
import json
import pathlib
import re
import sys

import pytest

import build
import focus
import focus_page
import practice
import sources
import style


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
        sizes, line = {one["name"]: (one["place"][3], *focus_page.span(plan, one, one["place"][2], False)) for one in focus_page.pieces(plan)}, style.high(1, style.make(plan["style"])["font"])
        assert not {name: size for name, size in sizes.items() if not size[1] - 1 <= size[0] <= size[2] + 12}, "a piece is too low to be read, or half empty"
        for one in focus_page.pieces(plan):  # what a list needs in Power BI, measured there, to show all of its rows: with less, the last ones are not seen, and nobody knows that they are there
            rows = 1 + focus_page.many(plan, one) + (focus_page.many(plan, one, 1) + 1 if one["kind"] == "statement" else 0) if one["kind"] in ("bars", "heat", "details", "statement") else 0
            needs = 74 + 20 * (rows - 0.2) if one["kind"] == "bars" else 100 / 3 * line + 32 + rows * (40 / 3 * line + 3) if rows else 0
            assert one["place"][3] >= needs, f"{name}: {one['title']}"
    assert totals["en"] == pytest.approx(totals["es"])
