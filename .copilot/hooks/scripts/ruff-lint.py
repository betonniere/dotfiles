#!/usr/bin/env python3
"""PostToolUse hook: run ruff on any Python file modified by the agent.

Reads JSON from stdin (Claude/Copilot hook contract), extracts the file path(s)
from the tool input, filters to .py files, and runs ruff check.
Outputs a systemMessage JSON so the agent sees linting results and can fix them.
"""

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

LOG_FILE = Path(__file__).parent.parent / "hooks.log"


def _log(message: str) -> None:
    """Append a timestamped entry to the shared hooks log file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(f"{timestamp} [ruff] {message}\n")

FILE_EDIT_TOOLS = {"replace_string_in_file", "create_file", "multi_replace_string_in_file", "edit_notebook_file"}

RUFF_CANDIDATES = [
    "ruff",
    "/mtt/.venv/bin/ruff",
    str(Path.home() / ".local/bin/ruff"),
]


def extract_paths(tool_data: dict) -> list[str]:
    """Return all file paths referenced in the tool input."""
    tool_name = tool_data.get("tool_name", "")
    tool_input = tool_data.get("tool_input", {})
    paths: list[str] = []

    if tool_name not in FILE_EDIT_TOOLS:
        return paths

    if tool_name == "multi_replace_string_in_file":
        for replacement in tool_input.get("replacements", []):
            fp = replacement.get("filePath", "")
            if fp:
                paths.append(fp)
    else:
        fp = tool_input.get("filePath", "")
        if fp:
            paths.append(fp)

    return paths


def find_ruff_config() -> Path | None:
    """Return a ruff config file at the project root (cwd), or None."""
    cwd = Path.cwd()
    for name in ("ruff.toml", ".ruff.toml"):
        p = cwd / name
        if p.is_file():
            return p
    pyproject = cwd / "pyproject.toml"
    if pyproject.is_file() and "[tool.ruff]" in pyproject.read_text(encoding="utf-8"):
        return pyproject
    return None


def find_ruff() -> str | None:
    """Return the first ruff executable found, or None."""
    for candidate in RUFF_CANDIDATES:
        try:
            subprocess.run(
                [candidate, "--version"],
                capture_output=True,
                check=True,
            )
            return candidate
        except (FileNotFoundError, subprocess.CalledProcessError):
            continue
    return None


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except Exception:
        sys.exit(0)

    all_paths = extract_paths(data)
    py_files = [p for p in all_paths if p.endswith(".py") and Path(p).is_file()]

    if not py_files:
        sys.exit(0)

    ruff = find_ruff()
    if not ruff:
        _log("ruff not found, skipping")
        sys.exit(0)

    _log(f"checking {len(py_files)} file(s): {', '.join(py_files)}")

    config = find_ruff_config()
    config_args = ["--config", str(config)] if config else []
    if config:
        _log(f"using config: {config}")

    result = subprocess.run(
        [ruff, "check", "--output-format=concise"] + config_args + py_files,
        capture_output=True,
        text=True,
    )

    output = result.stdout.strip()
    if not output:
        output = result.stderr.strip()

    if result.returncode != 0 and output:
        _log(f"issues found (rc={result.returncode}):\n{output}")
        print(json.dumps({"systemMessage": f"[ruff] Issues in modified file(s):\n{output}"}))
    else:
        _log("no issues found")

    sys.exit(0)


if __name__ == "__main__":
    main()
