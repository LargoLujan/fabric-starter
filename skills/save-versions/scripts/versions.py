"""Save versions of a project made with the new-project guide, and see what has changed. The commands are in saves.py."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "new-project" / "scripts"))  # the same code that built the project

import fabric  # noqa: E402
import saves  # noqa: E402

if __name__ == "__main__":
    fabric.speak()
    saves.main("look", "save", "history", "show")
