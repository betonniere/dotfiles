#!/usr/bin/env bash
set -euo pipefail

# python-quality-gate.sh — Run format, lint, type-check, and test quality gates.
# Detects project tooling from pyproject.toml/Makefile/tox.ini, falls back to ruff/mypy/pytest.
# Usage: python-quality-gate.sh [project_root]

ROOT="${1:-.}"
cd "$ROOT"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BOLD='\033[1m'
RESET='\033[0m'

FAILURES=0

run_gate() {
  local name="$1" cmd="$2"
  printf "${BOLD}▶ %s${RESET}\n" "$name"
  if eval "$cmd"; then
    printf "  ${GREEN}✔ %s passed${RESET}\n\n" "$name"
  else
    printf "  ${RED}✖ %s failed${RESET}\n\n" "$name"
    FAILURES=$((FAILURES + 1))
  fi
}

has_make_target() {
  [[ -f Makefile ]] && make -n "$1" &>/dev/null
}

has_tox_env() {
  [[ -f tox.ini ]] && grep -q "^\[testenv:$1\]" tox.ini 2>/dev/null
}

echo "Python Quality Gate"
echo "═══════════════════"
echo ""

# Detect Python project
if [[ ! -f "pyproject.toml" ]] && [[ ! -f "setup.py" ]] && [[ ! -f "setup.cfg" ]]; then
  echo "ERROR: No Python project found in $(pwd)" >&2
  exit 1
fi

# Format
if has_make_target "format"; then
  run_gate "Format" "make format"
elif has_tox_env "format"; then
  run_gate "Format" "tox -e format"
elif command -v ruff &>/dev/null; then
  run_gate "Format" "ruff format ."
elif command -v black &>/dev/null; then
  run_gate "Format" "black . && isort ."
else
  printf "${YELLOW}⚠ No formatter found — skipping format${RESET}\n\n"
fi

# Lint
if has_make_target "lint"; then
  run_gate "Lint" "make lint"
elif has_tox_env "lint"; then
  run_gate "Lint" "tox -e lint"
elif command -v ruff &>/dev/null; then
  run_gate "Lint" "ruff check . --fix"
elif command -v pylint &>/dev/null; then
  run_gate "Lint" "pylint --recursive=y ."
else
  printf "${YELLOW}⚠ No linter found — skipping lint${RESET}\n\n"
fi

# Type check
if has_make_target "mypy"; then
  run_gate "Type check" "make mypy"
elif has_make_target "type-check"; then
  run_gate "Type check" "make type-check"
elif has_tox_env "mypy"; then
  run_gate "Type check" "tox -e mypy"
elif command -v mypy &>/dev/null; then
  run_gate "Type check" "mypy . --explicit-package-bases"
else
  printf "${YELLOW}⚠ mypy not found — skipping type check${RESET}\n\n"
fi

# Test
if has_make_target "test"; then
  run_gate "Test" "make test"
elif has_make_target "tests"; then
  run_gate "Test" "make tests"
elif has_tox_env "py"; then
  run_gate "Test" "tox"
elif command -v pytest &>/dev/null; then
  run_gate "Test" "pytest --no-cov"
else
  printf "${YELLOW}⚠ pytest not found — skipping tests${RESET}\n\n"
fi

# ─── Summary ────────────────────────────────────────────────────────────────

echo ""
if [[ "$FAILURES" -eq 0 ]]; then
  printf "${GREEN}${BOLD}All quality gates passed.${RESET}\n"
  exit 0
else
  printf "${RED}${BOLD}%d quality gate(s) failed.${RESET}\n" "$FAILURES"
  exit 1
fi
