"""Tiny helpers for generating Colab notebooks from Python source."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRIVE_ROOT = "/content/drive/MyDrive/claude/vo-studio"


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(True)}


def code(text: str) -> dict:
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip("\n").splitlines(True)}


def check_syntax(cells: list) -> None:
    """Fail early if a code cell is not valid Python (shell `!` and magic `%` lines are skipped)."""
    for i, cell in enumerate(cells):
        if cell["cell_type"] != "code":
            continue
        src = "".join(line if not line.lstrip().startswith(("!", "%")) else "\n" for line in cell["source"])
        try:
            compile(src, f"<cell {i}>", "exec")
        except SyntaxError as e:
            raise SystemExit(f"cell {i} has a syntax error: {e}") from e


def write_notebook(cells: list, out: Path, gpu: bool = True) -> None:
    check_syntax(cells)
    meta = {"kernelspec": {"name": "python3", "display_name": "Python 3"}, "language_info": {"name": "python"},
            "colab": {"provenance": []}}
    if gpu:
        meta["accelerator"] = "GPU"
        meta["colab"]["gpuType"] = "T4"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"cells": cells, "metadata": meta, "nbformat": 4, "nbformat_minor": 0},
                              ensure_ascii=False, indent=1))
    print(f"wrote {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}")
