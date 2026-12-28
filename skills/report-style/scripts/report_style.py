"""Give the reports of a project made with the new-project guide their colors and their letter. The commands are in dress.py."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "new-project" / "scripts"))  # the same code that built the project

import fabric  # noqa: E402
import dress  # noqa: E402

if __name__ == "__main__":
    fabric.speak()
    dress.main()
