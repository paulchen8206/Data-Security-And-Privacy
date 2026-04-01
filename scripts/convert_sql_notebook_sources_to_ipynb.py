import json
import re
from pathlib import Path


def split_cells(text: str) -> list[str]:
    return re.split(r"^\s*-- COMMAND ----------\s*\n?", text, flags=re.MULTILINE)


def normalize_magic(lines: list[str]) -> list[str]:
    normalized: list[str] = []
    for line in lines:
        if line.startswith("-- MAGIC "):
            normalized.append(line[len("-- MAGIC ") :])
        elif line.strip() == "-- MAGIC":
            normalized.append("")
        else:
            normalized.append(line)
    return normalized


def convert_sql_notebook_source(sql_path: Path) -> Path:
    text = sql_path.read_text(encoding="utf-8")
    raw_chunks = split_cells(text)
    cells = []

    for i, chunk in enumerate(raw_chunks):
        lines = chunk.splitlines()
        if i == 0 and lines and lines[0].strip() == "-- Databricks notebook source":
            lines = lines[1:]

        while lines and not lines[0].strip():
            lines.pop(0)
        while lines and not lines[-1].strip():
            lines.pop()
        if not lines:
            continue

        lines = normalize_magic(lines)
        first_nonempty = next((line.strip() for line in lines if line.strip()), "")

        if first_nonempty.startswith("%md"):
            markdown_lines: list[str] = []
            skipped_magic = False
            for line in lines:
                if not skipped_magic and line.strip().startswith("%md"):
                    skipped_magic = True
                    continue
                markdown_lines.append(line)
            cell = {
                "cell_type": "markdown",
                "metadata": {"language": "markdown"},
                "source": [line + "\n" for line in markdown_lines],
            }
        elif first_nonempty.startswith("%python"):
            python_lines: list[str] = []
            skipped_magic = False
            for line in lines:
                if not skipped_magic and line.strip().startswith("%python"):
                    skipped_magic = True
                    continue
                python_lines.append(line)
            cell = {
                "cell_type": "code",
                "metadata": {"language": "python"},
                "execution_count": None,
                "outputs": [],
                "source": [line + "\n" for line in python_lines],
            }
        else:
            cell = {
                "cell_type": "code",
                "metadata": {"language": "sql"},
                "execution_count": None,
                "outputs": [],
                "source": [line + "\n" for line in lines],
            }

        cells.append(cell)

    notebook = {
        "cells": cells,
        "metadata": {"language_info": {"name": "sql"}},
        "nbformat": 4,
        "nbformat_minor": 5,
    }

    ipynb_path = sql_path.with_suffix(".ipynb")
    ipynb_path.write_text(json.dumps(notebook, indent=2) + "\n", encoding="utf-8")
    sql_path.unlink()
    return ipynb_path


def main() -> None:
    root = Path("code")
    converted: list[tuple[Path, Path]] = []

    for sql_path in sorted(root.rglob("*.sql")):
        text = sql_path.read_text(encoding="utf-8")
        if not text.lstrip().startswith("-- Databricks notebook source"):
            continue
        ipynb_path = convert_sql_notebook_source(sql_path)
        converted.append((sql_path, ipynb_path))

    print(f"CONVERTED_COUNT={len(converted)}")
    for sql_path, ipynb_path in converted:
        print(f"{sql_path} -> {ipynb_path}")


if __name__ == "__main__":
    main()
