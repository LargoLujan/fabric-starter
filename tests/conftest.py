"""Each test is a command that begins now, with all its time, and that never talks to the real Fabric, nor to the Git of this computer."""
import os
import pathlib
import re
import subprocess
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills/new-project/scripts"))
import fabric


def begin(monkeypatch, patience=510):
    monkeypatch.setattr(fabric, "BEGUN", fabric.time.time())
    monkeypatch.setattr(fabric, "PATIENCE", patience)
    monkeypatch.setattr(fabric, "NOW", {"said": fabric.BEGUN, "what": "it goes on", "since": fabric.BEGUN, "left": False, "later": fabric.AGAIN, "note": "", "order": None})


class Program(subprocess.Popen):
    """Every program that a test starts. Git only starts in a test that asks for it, with git among its arguments, and only on what is inside the folder of that test."""
    inside = None

    def __init__(self, args, *more, **others):
        words = [one.strip('"') for one in re.findall(r'"[^"]*"|\S+', args)] if isinstance(args, str) else [os.fspath(word) for word in ([args] if isinstance(args, os.PathLike) else args)]
        if pathlib.Path(words[0]).stem.lower() == "git":
            if not self.inside:
                pytest.fail(f"this test uses the Git of this computer: {args}")
            place = pathlib.Path(others.get("cwd") or os.getcwd(), *[words[number + 1] for number, word in enumerate(words) if word == "-C"]).resolve()
            if self.inside.resolve() not in (place, *place.parents):
                pytest.fail(f"this test uses Git outside its own folder, in {place}: {args}")
        super().__init__(args, *more, **others)


@pytest.fixture(autouse=True)
def a_new_command(tmp_path, monkeypatch):
    begin(monkeypatch)
    monkeypatch.setattr(fabric, "OPEN", tmp_path / "open")  # and not the notes of this computer
    monkeypatch.setattr(fabric, "run_now", lambda *words: pytest.fail(f"this test asks the real Fabric: {' '.join(words)}"))
    monkeypatch.setattr(subprocess, "Popen", Program)


@pytest.fixture
def git(a_new_command, tmp_path, monkeypatch):
    """A test with this one among its arguments has the real Git, for the repositories that it makes in tmp_path, which is what it gets. It is a Git that nobody has set up yet: without the
    name, the settings or the accounts of who runs the tests. It does not look for a repository above that folder, it asks nothing, and it cannot go out to the network."""
    for name in [name for name in os.environ if name.startswith(("GIT_", "GCM_"))]:
        monkeypatch.delenv(name)
    settings = tmp_path / "git settings"
    settings.write_text("", encoding="utf-8")
    for name, value in {"GIT_CONFIG_GLOBAL": settings, "GIT_CONFIG_NOSYSTEM": 1, "GIT_CEILING_DIRECTORIES": tmp_path, "GIT_TERMINAL_PROMPT": 0, "GCM_INTERACTIVE": "never", "GIT_ALLOW_PROTOCOL": "file"}.items():
        monkeypatch.setenv(name, str(value))
    monkeypatch.setattr(Program, "inside", tmp_path)
    return tmp_path
