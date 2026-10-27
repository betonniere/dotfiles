#!/usr/bin/env python3
"""PostToolUse hook: run robocop and robot --dryrun on any Robot Framework file modified by the agent.

Reads JSON from stdin (Claude/Copilot hook contract), extracts the file path(s)
from the tool input, filters to .robot / .resource files, runs robocop for
style checks, and robot --dryrun for syntax validation.
Outputs a systemMessage JSON so the agent sees issues and can fix them.
"""

import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

LOG_FILE = Path(__file__).parent.parent / "hooks.log"


def _log(message: str) -> None:
    """Append a timestamped entry to the shared hooks log file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(f"{timestamp} [robocop] {message}\n")

ROBOT_EXTENSIONS = {".robot", ".resource"}
FILE_EDIT_TOOLS = {"replace_string_in_file", "create_file", "multi_replace_string_in_file"}

ROBOCOP_CANDIDATES = [
    "robocop",
    "/mtt/.venv/bin/robocop",
    str(Path.home() / ".local/bin/robocop"),
]

ROBOT_CANDIDATES = [
    "robot",
    "/mtt/.venv/bin/robot",
    str(Path.home() / ".local/bin/robot"),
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


def find_robocop() -> str | None:
    """Return the first robocop executable found, or None."""
    for candidate in ROBOCOP_CANDIDATES:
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


def find_robot() -> str | None:
    """Return the first robot executable found, or None."""
    for candidate in ROBOT_CANDIDATES:
        try:
            # robot --version exits with code 251 (not 0), so just check it runs
            result = subprocess.run(
                [candidate, "--version"],
                capture_output=True,
            )
            if result.returncode in (0, 251):
                return candidate
        except FileNotFoundError:
            continue
    return None


def run_dryrun(robot: str, files: list[str]) -> str:
    """Run robot --dryrun and return real syntax error messages, or empty string.

    Robot --dryrun exit code = number of failed tests (not error type), so RC
    alone cannot distinguish syntax errors from missing-keyword failures.
    Instead, the error message lines are parsed: lines matching known
    env-related patterns (keyword/variable not found) are discarded; remaining
    failure messages are real syntax errors (missing END, invalid blocks, etc.).
    """
    # Noise patterns: failures expected without full env context
    _noise = re.compile(
        r"No keyword with name .* found"
        r"|Variable '\$\{.+?\}' not found"
        r"|Replacing variables from setting .* failed"
        r"|Several failures occurred"
        r"|\d+ test.*, \d+ passed.*, \d+ failed"
    )

    result = subprocess.run(
        [
            robot, "--dryrun",
            "--output", "NONE",
            "--log", "NONE",
            "--report", "NONE",
        ] + files,
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        return ""

    # Collect error message lines that appear after a "| FAIL |" line
    syntax_errors: list[str] = []
    lines = result.stdout.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if "| FAIL |" in line:
            # Next non-empty line(s) until separator or another test are error messages
            i += 1
            while i < len(lines):
                msg = lines[i].strip()
                if not msg or re.match(r"^[-=]+$", msg):
                    break
                if not _noise.search(msg):
                    syntax_errors.append(msg)
                i += 1
        else:
            i += 1

    return "\n".join(syntax_errors)


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except Exception:
        sys.exit(0)

    all_paths = extract_paths(data)
    robot_files = [
        p for p in all_paths if Path(p).suffix in ROBOT_EXTENSIONS and Path(p).is_file()
    ]

    if not robot_files:
        sys.exit(0)

    robocop = find_robocop()
    if not robocop:
        _log("robocop not found, skipping")
        sys.exit(0)

    _log(f"checking {len(robot_files)} file(s): {', '.join(robot_files)}")

    messages: list[str] = []

    # --- robocop style check ---
    result = subprocess.run(
        [robocop, "check"] + robot_files,
        capture_output=True,
        text=True,
    )
    # Exit code 1 = lint issues found; 2+ = robocop execution error (e.g. bad config)
    # Only surface actual lint issues to avoid noisy config-error messages.
    if result.returncode == 1:
        output = result.stdout.strip() or result.stderr.strip()
        if output:
            _log(f"robocop issues found (rc=1):\n{output}")
            messages.append(f"[robocop] Style issues:\n{output}")
    else:
        _log(f"robocop: no style issues (rc={result.returncode})")

    # --- robot --dryrun syntax check ---
    robot = find_robot()
    if not robot:
        _log("robot not found, skipping dryrun")
    else:
        dryrun_errors = run_dryrun(robot, robot_files)
        if dryrun_errors:
            _log(f"dryrun syntax errors:\n{dryrun_errors}")
            messages.append(f"[robot --dryrun] Syntax errors:\n{dryrun_errors}")
        else:
            _log("dryrun: no syntax errors")

    if messages:
        print(json.dumps({"systemMessage": "\n\n".join(messages)}))

    sys.exit(0)


if __name__ == "__main__":
    main()
