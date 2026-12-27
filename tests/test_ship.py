"""From Tests to Production, without Fabric: the story of the coffee as the guide and the video tell it, and everything that can go wrong on the way."""
import sys

import pytest

import build
import ship
from coffee import Coffee
from conftest import begin
from test_coffee import TAX, until_the_second_day
from test_production import each_one_with_its_ids
from test_steps import state_of

COMMANDS = ("look", "draft", "plan", "compare", "deploy")
NAMES = {"es": ("Pruebas", "Producción", "producción"), "en": ("Tests", "Production", "production")}


def do(command, folder, *more, monkeypatch):
    """A command as Claude writes it, each one with all its time."""
    begin(monkeypatch)
    monkeypatch.setattr(sys, "argv", ["production.py", command, str(folder), *more])
    ship.main(*COMMANDS)


@pytest.mark.parametrize("lang", ["es", "en"])
def test_the_coffee_goes_to_production(tmp_path, monkeypatch, capsys, lang):
    folder, there, tests = until_the_second_day(tmp_path, monkeypatch, lang=lang)
    other, copy = there.also("p"), tmp_path / f"cafe - {NAMES[lang][2]}"
    do("draft", folder, "--production", "p", monkeypatch=monkeypatch)
    production = Coffee(copy, other)
    do("deploy", folder, monkeypatch=monkeypatch)
    assert production.totals() == tests.totals()
    each_one_with_its_ids(folder, copy, there, other)
    capsys.readouterr()
    with pytest.raises(SystemExit) as ending:
        do("compare", copy, monkeypatch=monkeypatch)
    assert not ending.value.code and "Match: NO" not in capsys.readouterr().out
