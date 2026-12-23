"""Look after the tables of a project made with the new-project guide. The commands are in care.py."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "new-project" / "scripts"))  # the same code that built the project

import care  # noqa: E402

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    care.main()
