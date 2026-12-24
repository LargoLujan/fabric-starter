"""Load only what is new in a project made with the new-project guide. The commands are in incremental.py."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "new-project" / "scripts"))  # the same code that built the project

import fabric  # noqa: E402
import incremental  # noqa: E402

if __name__ == "__main__":
    fabric.speak()
    incremental.main()
