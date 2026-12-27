"""Look at a project made with the new-project guide and at its copy in Production, and plan the trip from one to the other. The commands are in ship.py, and none of these changes anything in Fabric."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "new-project" / "scripts"))  # the same code that built the project

import fabric  # noqa: E402
import ship  # noqa: E402

if __name__ == "__main__":
    fabric.speak()
    ship.main("look", "draft", "plan", "compare")
