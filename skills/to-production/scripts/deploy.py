"""Take a project made with the new-project guide from Tests to Production, after the person said yes to its plan. The command is in ship.py. It is the only one that writes in Production."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "new-project" / "scripts"))  # the same code that built the project

import fabric  # noqa: E402
import ship  # noqa: E402

if __name__ == "__main__":
    fabric.speak()
    ship.main("deploy")
