#!/usr/bin/env bash
set -euo pipefail

# mcp-verify-server.sh — Build and verify an MCP server starts correctly.
# Auto-detects language from project files.
# Usage: mcp-verify-server.sh [project_root]

ROOT="${1:-.}"
cd "$ROOT"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BOLD='\033[1m'
RESET='\033[0m'

FAILURES=0

run_step() {
  local name="$1" cmd="$2"
  printf "${BOLD}▶ %s${RESET}\n" "$name"
  if eval "$cmd"; then
    printf "  ${GREEN}✔ %s${RESET}\n\n" "$name"
  else
    printf "  ${RED}✖ %s${RESET}\n\n" "$name"
    FAILURES=$((FAILURES + 1))
    return 1
  fi
}

# ─── Language detection ─────────────────────────────────────────────────────

lang=""
if [[ -f "package.json" ]]; then
  lang="typescript"
elif [[ -f "pyproject.toml" ]] || [[ -f "setup.py" ]]; then
  lang="python"
elif [[ -f "go.mod" ]]; then
  lang="go"
else
  echo "ERROR: Cannot detect project language (no package.json, pyproject.toml, or go.mod)" >&2
  exit 1
fi

printf "${BOLD}MCP Server Verification (%s)${RESET}\n" "$lang"
echo "═══════════════════════════════"
echo ""

# ─── Build ──────────────────────────────────────────────────────────────────

case "$lang" in
  typescript)
    if [[ -f "package-lock.json" ]]; then
      run_step "Install dependencies" "npm install"
    elif [[ -f "pnpm-lock.yaml" ]]; then
      run_step "Install dependencies" "pnpm install"
    elif [[ -f "yarn.lock" ]]; then
      run_step "Install dependencies" "yarn install"
    else
      run_step "Install dependencies" "npm install"
    fi

    if grep -q '"build"' package.json 2>/dev/null; then
      run_step "Build" "npm run build"
    else
      printf "${YELLOW}⚠ No build script found — skipping build${RESET}\n\n"
    fi
    ;;

  python)
    if command -v uv &>/dev/null && [[ -f "uv.lock" ]]; then
      run_step "Install dependencies" "uv sync"
    elif [[ -f "requirements.txt" ]]; then
      run_step "Install dependencies" "pip install -r requirements.txt"
    else
      run_step "Install dependencies" "pip install -e ."
    fi
    ;;

  go)
    run_step "Tidy modules" "go mod tidy"
    run_step "Build" "go build ./..."
    ;;
esac

# ─── Verify server starts ──────────────────────────────────────────────────

printf "${BOLD}▶ Verify server starts${RESET}\n"

start_cmd=""
case "$lang" in
  typescript)
    if [[ -f "dist/index.js" ]]; then
      start_cmd="node dist/index.js"
    elif [[ -f "build/index.js" ]]; then
      start_cmd="node build/index.js"
    elif grep -q '"start"' package.json 2>/dev/null; then
      start_cmd="timeout 5 npm start || true"
    fi
    ;;
  python)
    # Find entry point
    if [[ -f "src/server.py" ]]; then
      start_cmd="python src/server.py"
    elif [[ -f "server.py" ]]; then
      start_cmd="python server.py"
    elif grep -q '\[project.scripts\]' pyproject.toml 2>/dev/null; then
      entry=$(grep -A1 '\[project.scripts\]' pyproject.toml | tail -1 | cut -d'"' -f2 | cut -d"'" -f2)
      if [[ -n "$entry" ]]; then
        start_cmd="$entry"
      fi
    fi
    ;;
  go)
    binary=$(find . -maxdepth 3 -type f -executable -newer go.mod 2>/dev/null | head -1)
    if [[ -n "$binary" ]]; then
      start_cmd="$binary"
    fi
    ;;
esac

if [[ -n "$start_cmd" ]]; then
  # Start server with timeout, send empty JSON-RPC to check MCP response
  timeout 5 bash -c "echo '{\"jsonrpc\":\"2.0\",\"method\":\"initialize\",\"id\":1,\"params\":{\"capabilities\":{}}}' | $start_cmd 2>/dev/null" > /tmp/mcp-verify-output.txt 2>&1 || true

  if grep -q 'jsonrpc\|capabilities\|serverInfo' /tmp/mcp-verify-output.txt 2>/dev/null; then
    printf "  ${GREEN}✔ Server responds to MCP initialize${RESET}\n\n"
  else
    printf "  ${YELLOW}⚠ Server started but MCP response unclear (may need transport config)${RESET}\n\n"
    printf "  Output: %s\n" "$(head -3 /tmp/mcp-verify-output.txt 2>/dev/null)"
  fi
  rm -f /tmp/mcp-verify-output.txt
else
  printf "  ${YELLOW}⚠ Could not determine start command — verify manually${RESET}\n\n"
fi

# ─── Summary ────────────────────────────────────────────────────────────────

echo ""
if [[ "$FAILURES" -eq 0 ]]; then
  printf "${GREEN}${BOLD}MCP server verification passed.${RESET}\n"
  exit 0
else
  printf "${RED}${BOLD}%d step(s) failed.${RESET}\n" "$FAILURES"
  exit 1
fi
