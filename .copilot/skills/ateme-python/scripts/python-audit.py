#!/usr/bin/env python3
"""python-audit.py — Structural audit for Python projects against Ateme conventions.

Scans package layout, typing coverage, error handling, test patterns,
Dockerfile, dependency management, and tooling config.
Usage: python-audit.py [project_root]
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")

has_pyproject = (ROOT / "pyproject.toml").exists()
has_setup_py = (ROOT / "setup.py").exists()
has_setup_cfg = (ROOT / "setup.cfg").exists()

if not (has_pyproject or has_setup_py or has_setup_cfg):
    print("ERROR: No Python project found (no pyproject.toml, setup.py, or setup.cfg).", file=sys.stderr)
    sys.exit(1)

RED = "\033[0;31m"
GREEN = "\033[0;32m"
YELLOW = "\033[1;33m"
BOLD = "\033[1m"
RESET = "\033[0m"

FINDINGS: list[tuple[str, str, str, str]] = []


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def py_files(exclude_tests: bool = False) -> list[Path]:
    files = sorted(ROOT.rglob("*.py"))
    files = [f for f in files if ".venv" not in f.parts
             and "venv" not in f.parts
             and "__pycache__" not in f.parts
             and "node_modules" not in f.parts
             and ".tox" not in f.parts]
    if exclude_tests:
        files = [f for f in files if "test" not in f.parts
                 and not f.name.startswith("test_")
                 and f.name != "conftest.py"]
    return files


def finding(cat: str, check: str, detail: str, remediation: str) -> None:
    FINDINGS.append((cat, check, detail, remediation))
    print(f"  {RED}✖{RESET} [{cat}] {check}: {detail}")


def ok(cat: str, check: str) -> None:
    print(f"  {GREEN}✔{RESET} [{cat}] {check}")


# ─── 1. Package Layout ─────────────────────────────────────────────────────

print(f"\n{BOLD}Package Layout{RESET}")

src_dir = ROOT / "src"
# Find packages (dirs with __init__.py)
packages = sorted({f.parent for f in ROOT.rglob("__init__.py")
                    if ".venv" not in f.parts and "venv" not in f.parts
                    and ".tox" not in f.parts})

if packages:
    ok("Layout", f"{len(packages)} package(s) with __init__.py found")
else:
    finding("Layout", "No packages with __init__.py",
            "No __init__.py files found in project",
            "Add __init__.py to Python packages")

# Check for entry point
entry_points = list(ROOT.rglob("__main__.py")) + [ROOT / "main.py"]
entry_exists = any(f.exists() for f in entry_points
                   if ".venv" not in f.parts and "venv" not in f.parts)
if entry_exists:
    ok("Layout", "Entry point found (__main__.py or main.py)")

# ─── 2. pyproject.toml ─────────────────────────────────────────────────────

print(f"\n{BOLD}Project Configuration{RESET}")

if has_pyproject:
    content = read(ROOT / "pyproject.toml")
    ok("Config", "pyproject.toml exists")

    if "[build-system]" in content:
        ok("Config", "[build-system] section present")
    else:
        finding("Config", "Missing [build-system]",
                "pyproject.toml has no [build-system] section",
                "Add [build-system] with requires and build-backend")

    if "[project]" in content:
        ok("Config", "[project] section present")
        if 'name' not in content.split("[project]")[1].split("[")[0]:
            finding("Config", "Missing project name",
                    "[project] section has no name field",
                    "Add name = \"<project>\" to [project]")
    else:
        finding("Config", "Missing [project]",
                "pyproject.toml has no [project] section",
                "Add [project] with name, version, and dependencies")

    # Tool configs
    for tool in ["ruff", "mypy", "pytest"]:
        if f"[tool.{tool}]" in content:
            ok("Config", f"[tool.{tool}] configured")
elif has_setup_py:
    finding("Config", "Legacy setup.py",
            "Project uses setup.py instead of pyproject.toml",
            "Migrate to pyproject.toml")
elif has_setup_cfg:
    finding("Config", "Legacy setup.cfg",
            "Project uses setup.cfg instead of pyproject.toml",
            "Migrate to pyproject.toml")

# ─── 3. Makefile / tox.ini ──────────────────────────────────────────────────

print(f"\n{BOLD}Build Tooling{RESET}")

makefile = ROOT / "Makefile"
tox_ini = ROOT / "tox.ini"

if makefile.exists():
    content = read(makefile)
    for target in ["test", "lint"]:
        if re.search(rf"^{target}\s*:", content, re.MULTILINE):
            ok("Build", f"Makefile target '{target}' present")
        else:
            finding("Build", f"Missing Makefile target '{target}'",
                    f"No '{target}' target in Makefile",
                    f"Add '{target}:' target")
    for target in ["format", "mypy", "type-check"]:
        if re.search(rf"^{target}\s*:", content, re.MULTILINE):
            ok("Build", f"Makefile target '{target}' present")
elif tox_ini.exists():
    ok("Build", "tox.ini exists")
else:
    finding("Build", "No Makefile or tox.ini",
            "No build orchestration file found",
            "Create Makefile or tox.ini with test, lint, format targets")

# ─── 4. Dockerfile ──────────────────────────────────────────────────────────

print(f"\n{BOLD}Dockerfile{RESET}")

dockerfile = ROOT / "Dockerfile"
if dockerfile.exists():
    content = read(dockerfile)
    from_count = len(re.findall(r"^FROM\s+", content, re.MULTILINE))
    if from_count >= 2:
        ok("Docker", f"Multi-stage Dockerfile ({from_count} stages)")
    else:
        finding("Docker", "Single-stage Dockerfile",
                "Dockerfile has only 1 FROM stage",
                "Use multi-stage build (builder + runtime)")
    # Check for root user
    if not re.search(r"^USER\s+\S+", content, re.MULTILINE):
        finding("Docker", "No USER directive",
                "Container runs as root by default",
                "Add USER directive for non-root execution")
else:
    print(f"  {YELLOW}⚠{RESET} [Docker] No Dockerfile (may not be needed)")

# ─── 5. Error Handling ─────────────────────────────────────────────────────

print(f"\n{BOLD}Error Handling{RESET}")

bare_except = 0
broad_except = 0
for f in py_files(exclude_tests=True):
    content = read(f)
    for i, line in enumerate(content.splitlines(), 1):
        stripped = line.strip()
        if stripped == "except:":
            bare_except += 1
        elif re.match(r"except\s+Exception\s*:", stripped):
            broad_except += 1

if bare_except > 0:
    finding("Errors", "Bare except clauses",
            f"{bare_except} bare 'except:' clause(s)",
            "Catch specific exceptions instead of bare except")
else:
    ok("Errors", "No bare except clauses")

if broad_except > 3:
    finding("Errors", "Broad Exception catches",
            f"{broad_except} 'except Exception:' clause(s)",
            "Consider catching more specific exception types")

# ─── 6. Typing Coverage ────────────────────────────────────────────────────

print(f"\n{BOLD}Typing Coverage{RESET}")

total_funcs = 0
untyped_funcs = 0
for f in py_files(exclude_tests=True):
    content = read(f)
    try:
        tree = ast.parse(content, filename=str(f))
    except SyntaxError:
        continue
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            total_funcs += 1
            if node.returns is None:
                # Check if any arg has annotation
                has_any_annotation = any(
                    a.annotation is not None
                    for a in node.args.args + node.args.posonlyargs + node.args.kwonlyargs
                )
                if not has_any_annotation:
                    untyped_funcs += 1

if total_funcs > 0:
    pct = (1 - untyped_funcs / total_funcs) * 100
    if untyped_funcs == 0:
        ok("Typing", f"All {total_funcs} functions have type annotations")
    elif pct >= 80:
        ok("Typing", f"{pct:.0f}% typed ({total_funcs - untyped_funcs}/{total_funcs})")
    else:
        finding("Typing", "Low type annotation coverage",
                f"{untyped_funcs}/{total_funcs} functions without annotations ({pct:.0f}% covered)",
                "Add return type and parameter type annotations")

# ─── 7. Test Coverage ──────────────────────────────────────────────────────

print(f"\n{BOLD}Test Coverage{RESET}")

tests_dir = ROOT / "tests"
if tests_dir.is_dir():
    ok("Tests", "tests/ directory exists")
    conftest = tests_dir / "conftest.py"
    if conftest.exists():
        ok("Tests", "conftest.py with shared fixtures exists")
    else:
        finding("Tests", "No conftest.py",
                "tests/ has no conftest.py for shared fixtures",
                "Create tests/conftest.py with baseline fixtures")
    test_files = list(tests_dir.rglob("test_*.py"))
    if test_files:
        ok("Tests", f"{len(test_files)} test file(s) found")
    else:
        finding("Tests", "No test files",
                "tests/ directory exists but has no test_*.py files",
                "Add test files for project modules")
else:
    # Check for test files alongside source
    test_files = [f for f in ROOT.rglob("test_*.py")
                  if ".venv" not in f.parts and "venv" not in f.parts]
    if test_files:
        ok("Tests", f"{len(test_files)} test file(s) found (co-located)")
    else:
        finding("Tests", "No tests directory or test files",
                "No tests/ directory or test_*.py files found",
                "Create tests/ directory with test files")

# ─── 8. Dependency Management ──────────────────────────────────────────────

print(f"\n{BOLD}Dependency Management{RESET}")

req_txt = ROOT / "requirements.txt"
req_dev = ROOT / "requirements-dev.txt"
if has_pyproject:
    content = read(ROOT / "pyproject.toml")
    if "dependencies" in content:
        ok("Deps", "Dependencies declared in pyproject.toml")
    if "optional-dependencies" in content:
        ok("Deps", "Optional/dev dependencies separated")
    elif req_dev.exists():
        ok("Deps", "Dev dependencies in requirements-dev.txt")
    if req_txt.exists():
        finding("Deps", "Redundant requirements.txt",
                "Both pyproject.toml and requirements.txt exist",
                "Consolidate dependencies in pyproject.toml")
elif req_txt.exists():
    ok("Deps", "requirements.txt exists")
    content = read(req_txt)
    unpinned = [l for l in content.splitlines()
                if l.strip() and not l.startswith("#") and "==" not in l and ">=" not in l]
    if unpinned:
        finding("Deps", "Unpinned dependencies",
                f"{len(unpinned)} dependency(ies) without version pin",
                "Pin versions with == or >= constraints")

# ─── Summary ────────────────────────────────────────────────────────────────

print()
if not FINDINGS:
    print(f"{GREEN}{BOLD}Audit Results — STATUS: PASS{RESET}")
else:
    print(f"{RED}{BOLD}Audit Results — STATUS: FAIL ({len(FINDINGS)} finding(s)){RESET}")
    print()
    print("| Category | Check | Detail | Remediation |")
    print("|----------|-------|--------|-------------|")
    for cat, check, detail, rem in FINDINGS:
        print(f"| {cat} | {check} | {detail} | {rem} |")

print()
sys.exit(0 if not FINDINGS else 1)
