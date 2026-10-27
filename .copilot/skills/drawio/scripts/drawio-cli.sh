#!/usr/bin/env bash
set -euo pipefail

# drawio-cli.sh — Locate draw.io CLI, export diagrams, and open results (cross-platform).
# Usage:
#   drawio-cli.sh locate              — Find and print draw.io CLI path
#   drawio-cli.sh export <input> <format> [output]  — Export diagram
#   drawio-cli.sh open <file>         — Open file with platform-appropriate viewer

RED='\033[0;31m'
GREEN='\033[0;32m'
BOLD='\033[1m'
RESET='\033[0m'

detect_platform() {
  if grep -qi 'microsoft\|WSL' /proc/version 2>/dev/null; then
    echo "wsl2"
  elif [[ "$(uname)" == "Darwin" ]]; then
    echo "macos"
  elif [[ "$(uname)" == "Linux" ]]; then
    echo "linux"
  else
    echo "windows"
  fi
}

locate_cli() {
  local platform
  platform=$(detect_platform)

  # Check PATH first
  if command -v drawio &>/dev/null; then
    command -v drawio
    return 0
  fi

  case "$platform" in
    wsl2)
      local candidates=(
        "/mnt/c/Program Files/draw.io/draw.io.exe"
      )
      # Try per-user paths
      for user_dir in /mnt/c/Users/*/; do
        candidates+=("${user_dir}AppData/Local/Programs/draw.io/draw.io.exe")
      done
      for cmd in "${candidates[@]}"; do
        if [[ -f "$cmd" ]]; then
          echo "$cmd"
          return 0
        fi
      done
      ;;
    macos)
      local mac_path="/Applications/draw.io.app/Contents/MacOS/draw.io"
      if [[ -f "$mac_path" ]]; then
        echo "$mac_path"
        return 0
      fi
      ;;
    linux)
      # Check common locations
      for cmd in /usr/bin/drawio /snap/bin/drawio /usr/local/bin/drawio; do
        if [[ -f "$cmd" ]]; then
          echo "$cmd"
          return 0
        fi
      done
      ;;
  esac

  echo ""
  return 1
}

do_export() {
  local input="$1"
  local format="$2"
  local output="${3:-}"

  if [[ ! -f "$input" ]]; then
    echo "ERROR: Input file '$input' not found." >&2
    exit 1
  fi

  # Validate format before checking CLI availability
  case "$format" in
    png|svg|pdf|jpg) ;;
    *)
      echo "ERROR: Unsupported format '$format'. Use: png, svg, pdf, jpg" >&2
      exit 1
      ;;
  esac

  local cli
  cli=$(locate_cli) || true
  if [[ -z "$cli" ]]; then
    printf "${RED}ERROR: draw.io CLI not found. Install draw.io Desktop.${RESET}\n" >&2
    echo "Keep the .drawio file — it can be opened manually once draw.io is installed." >&2
    exit 1
  fi

  # Default output name
  if [[ -z "$output" ]]; then
    output="${input%.drawio}.$format"
  fi

  # Build export command
  local embed_flag=""
  case "$format" in
    png|svg|pdf) embed_flag="-e" ;;
    jpg) embed_flag="" ;;
  esac

  printf "Exporting %s → %s (%s)...\n" "$input" "$output" "$format"

  local platform
  platform=$(detect_platform)

  if [[ "$platform" == "wsl2" ]]; then
    # Convert paths for Windows executable
    local win_input win_output
    win_input=$(wslpath -w "$input")
    win_output=$(wslpath -w "$output")
    "$cli" -x -f "$format" $embed_flag -b 10 -o "$win_output" "$win_input"
  else
    "$cli" -x -f "$format" $embed_flag -b 10 -o "$output" "$input"
  fi

  if [[ -f "$output" ]]; then
    printf "${GREEN}✔ Exported: %s${RESET}\n" "$output"
  else
    printf "${RED}✖ Export failed — check input XML validity${RESET}\n" >&2
    exit 1
  fi
}

do_open() {
  local file="$1"

  if [[ ! -f "$file" ]]; then
    echo "ERROR: File '$file' not found." >&2
    exit 1
  fi

  local platform
  platform=$(detect_platform)

  case "$platform" in
    macos)
      open "$file"
      ;;
    linux)
      xdg-open "$file" 2>/dev/null &
      ;;
    wsl2)
      local win_path
      win_path=$(wslpath -w "$file")
      cmd.exe /c start "" "$win_path" 2>/dev/null
      ;;
    *)
      echo "Cannot auto-open on this platform. File: $(realpath "$file")"
      ;;
  esac
}

# ─── Main dispatch ──────────────────────────────────────────────────────────

if [[ $# -lt 1 ]]; then
  echo "Usage:"
  echo "  drawio-cli.sh locate                        — Find draw.io CLI"
  echo "  drawio-cli.sh export <input> <fmt> [output]  — Export diagram"
  echo "  drawio-cli.sh open <file>                    — Open result"
  exit 1
fi

case "$1" in
  locate)
    cli=$(locate_cli) || true
    if [[ -n "$cli" ]]; then
      printf "${GREEN}Found: %s${RESET}\n" "$cli"
      printf "Platform: %s\n" "$(detect_platform)"
    else
      printf "${RED}draw.io CLI not found.${RESET}\n" >&2
      printf "Install draw.io Desktop from https://github.com/jgraph/drawio-desktop/releases\n"
      exit 1
    fi
    ;;
  export)
    if [[ $# -lt 3 ]]; then
      echo "Usage: drawio-cli.sh export <input.drawio> <format> [output]" >&2
      exit 1
    fi
    do_export "$2" "$3" "${4:-}"
    ;;
  open)
    if [[ $# -lt 2 ]]; then
      echo "Usage: drawio-cli.sh open <file>" >&2
      exit 1
    fi
    do_open "$2"
    ;;
  *)
    echo "Unknown command: $1" >&2
    echo "Commands: locate, export, open" >&2
    exit 1
    ;;
esac
