"""Execute checked-in notebooks without storing outputs in the repository."""

from pathlib import Path

import nbformat
from nbclient import NotebookClient


def main() -> None:
    notebooks = sorted(Path("examples").glob("*.ipynb"))
    if not notebooks:
        raise SystemExit("No example notebooks found.")
    for path in notebooks:
        notebook = nbformat.read(path, as_version=4)
        nbformat.validate(notebook)
        NotebookClient(
            notebook, kernel_name="python3", timeout=60, resources={"metadata": {"path": str(path.parent)}},
        ).execute()
        print(f"Executed {path}")


if __name__ == "__main__":
    main()
