import argparse
import json
import subprocess
import sys
from pathlib import Path


def run_cli(args: list[str]) -> str:
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode != 0:
        message = (
            result.stderr.strip()
            or result.stdout.strip()
            or "Databricks CLI command failed"
        )
        raise RuntimeError(message)
    return result.stdout


def workspace_list(path: str, profile: str) -> list[dict]:
    output = run_cli(
        ["databricks", "workspace", "list", path, "-o", "json", "--profile", profile]
    )
    return json.loads(output)


def export_notebook(workspace_path: str, local_file: Path, profile: str) -> None:
    local_file.parent.mkdir(parents=True, exist_ok=True)
    if local_file.exists():
        local_file.unlink()
    run_cli(
        [
            "databricks",
            "workspace",
            "export",
            workspace_path,
            "--file",
            str(local_file),
            "--format",
            "JUPYTER",
            "--profile",
            profile,
        ]
    )


def walk_and_export(
    workspace_root: str, local_root: Path, profile: str
) -> tuple[int, list[str]]:
    exported_count = 0
    failures: list[str] = []

    def walk(path: str) -> None:
        nonlocal exported_count
        for item in workspace_list(path, profile):
            object_type = item.get("object_type")
            item_path = item["path"]

            if object_type == "DIRECTORY":
                walk(item_path)
                continue

            if object_type != "NOTEBOOK":
                continue

            relative_path = item_path.removeprefix(f"{workspace_root}/")
            local_file = local_root / f"{relative_path}.ipynb"
            try:
                export_notebook(item_path, local_file, profile)
                exported_count += 1
                print(f"exported {item_path} -> {local_file}")
            except Exception as exc:
                failures.append(f"{item_path} -> {local_file}: {exc}")

    walk(workspace_root)
    return exported_count, failures


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export Databricks workspace notebooks to local .ipynb files."
    )
    parser.add_argument(
        "--workspace-root",
        required=True,
        help="Workspace directory to scan recursively.",
    )
    parser.add_argument(
        "--local-root", default=".", help="Local directory to write .ipynb files into."
    )
    parser.add_argument(
        "--profile", default="DEFAULT", help="Databricks CLI profile to use."
    )
    args = parser.parse_args()

    local_root = Path(args.local_root).resolve()
    exported_count, failures = walk_and_export(
        args.workspace_root.rstrip("/"), local_root, args.profile
    )

    print(f"TOTAL_NOTEBOOKS_EXPORTED={exported_count}")
    print(f"TOTAL_NOTEBOOKS_FAILED={len(failures)}")
    if failures:
        for failure in failures:
            print(f"FAILED {failure}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
