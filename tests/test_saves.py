"""Versions of a project: save one, see what changed, go back, and upload them. With the real Git, in the folder of each test, and with the coffee, whose numbers come out of its files."""
import sys

import pytest

import build
import saves
from test_apply_run import load
from test_coffee import until_the_second_day


def order(folder, *words, monkeypatch=None, capsys=None):
    """What an order prints, as the person runs it."""
    from conftest import begin
    begin(monkeypatch)
    monkeypatch.setattr(sys, "argv", ["versions.py", words[0], str(folder), *words[1:]])
    capsys.readouterr()
    saves.main("look", "save", "history", "show", "back", "upload")
    return capsys.readouterr().out


def test_try(git, tmp_path, monkeypatch, capsys):
    folder, there, coffee = until_the_second_day(tmp_path, monkeypatch)
    said = [order(folder, "look", monkeypatch=monkeypatch, capsys=capsys)]
    said.append(order(folder, "save", "--message", "Todo funciona: 19.004,1", monkeypatch=monkeypatch, capsys=capsys))
    said.append(order(folder, "look", monkeypatch=monkeypatch, capsys=capsys))
    gold, right = there.items["cafe_3_gold.Notebook"], '["total_ventas", "(`unidades` * `precio`)"]'
    gold["text"] = gold["text"].replace(right, '["total_ventas", "(`unidades` * `precio` * 1.10)"]')
    coffee.run(full=True)
    said.append(str(coffee.totals()))
    said.append(order(folder, "look", monkeypatch=monkeypatch, capsys=capsys))
    said.append(order(folder, "back", "--to", "1", monkeypatch=monkeypatch, capsys=capsys))
    said.append(str(coffee.totals()))
    load(folder, "--full", monkeypatch=monkeypatch)
    said.append(capsys.readouterr().out)
    said.append(str(coffee.totals()))
    said.append(order(folder, "history", monkeypatch=monkeypatch, capsys=capsys))
    said.append(order(folder, "show", "--version", "2", monkeypatch=monkeypatch, capsys=capsys))
    said.append(order(folder, "look", monkeypatch=monkeypatch, capsys=capsys))
    said.append(order(folder, "upload", monkeypatch=monkeypatch, capsys=capsys))
    print("\n=====\n".join(said))
