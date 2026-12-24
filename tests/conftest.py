"""Each test is a command that begins now, with all its time, and that never talks to the real Fabric."""
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills/new-project/scripts"))
import fabric


def begin(monkeypatch, patience=510):
    monkeypatch.setattr(fabric, "BEGUN", fabric.time.time())
    monkeypatch.setattr(fabric, "PATIENCE", patience)
    monkeypatch.setattr(fabric, "NOW", {"said": fabric.BEGUN, "what": "it goes on", "since": fabric.BEGUN, "left": False, "later": fabric.AGAIN, "note": ""})


@pytest.fixture(autouse=True)
def a_new_command(tmp_path, monkeypatch):
    begin(monkeypatch)
    monkeypatch.setattr(fabric, "OPEN", tmp_path / "open")  # and not the notes of this computer
    monkeypatch.setattr(fabric, "run_now", lambda *words: pytest.fail(f"this test asks the real Fabric: {' '.join(words)}"))
