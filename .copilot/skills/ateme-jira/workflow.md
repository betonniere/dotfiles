# Ateme Jira Workflow

**Goal:** Work with Jira work items, sprints, projects, and boards through `acli` (Atlassian CLI), while keeping the operational footprint inside `.ateme_agents` at the workspace root.

## CORE PRINCIPLES

- Use `.ateme_agents/bin/acli` for all Atlassian CLI interactions — never the system-installed `acli`.
- Always set `ACLI_CONFIG_DIR` to `.ateme_agents/acli-config` so credentials and configuration are fully isolated from any system-level `acli` installation.
- Bootstrap `.ateme_agents` first so tokens, logs, and local binaries live in one workspace-local place.
- Never assume Jira credentials exist. Require two files: `jira_token.txt` and `jira_email.txt`.
- Default the site to `myateme.atlassian.net` unless the user explicitly overrides it.
- Keep secrets out of Git. Add `.ateme_agents/` to `.git/info/exclude` for a repo-local ignore.
- Prefer read-only inspection; write operations (transitions, comments) only when explicitly requested.

## STEP PROCESSING RULES

1. **BOOTSTRAP**: Prepare `.ateme_agents`, set `ACLI_CONFIG_DIR`, download `acli` locally if needed.
2. **AUTHENTICATE**: Validate `acli jira auth status` using the two credential files and the default site.
3. **INSPECT**: Read work item data, comments, sprint details, project and board lists.
4. **ACT**: Transition or comment on work items only when the task requires it.
5. **VERIFY**: Re-check work item status after any write action.

## SHARED VARIABLES

### Linux/macOS shell

```bash
export WORKSPACE_ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
export ATEME_AGENTS_DIR="$WORKSPACE_ROOT/.ateme_agents"
export ATEME_BIN_DIR="$ATEME_AGENTS_DIR/bin"
export ACLI_CONFIG_DIR="$ATEME_AGENTS_DIR/acli-config"
export ATEME_LOG_DIR="$ATEME_AGENTS_DIR/logs"
export ACLI_BIN="$ATEME_BIN_DIR/acli"
mkdir -p "$ATEME_BIN_DIR" "$ACLI_CONFIG_DIR" "$ATEME_LOG_DIR"
export PATH="$ATEME_BIN_DIR:$PATH"
printf '/.ateme_agents/\n' >> "$WORKSPACE_ROOT/.git/info/exclude"
```

### Windows PowerShell

```powershell
$WorkspaceRoot = (git rev-parse --show-toplevel) 2>$null
if (-not $WorkspaceRoot) { $WorkspaceRoot = (Get-Location).Path }
$AtemeAgentsDir = Join-Path $WorkspaceRoot ".ateme_agents"
$AtemeBinDir = Join-Path $AtemeAgentsDir "bin"
$env:ACLI_CONFIG_DIR = Join-Path $AtemeAgentsDir "acli-config"
$AtemeLogDir = Join-Path $AtemeAgentsDir "logs"
$AcliBin = Join-Path $AtemeBinDir "acli.exe"
New-Item -ItemType Directory -Force -Path $AtemeBinDir, $env:ACLI_CONFIG_DIR, $AtemeLogDir | Out-Null
$env:PATH = "$AtemeBinDir;$env:PATH"
Add-Content -Path (Join-Path $WorkspaceRoot ".git/info/exclude") -Value "/.ateme_agents/"
```

## [E] BOOTSTRAP ACLI ENVIRONMENT

### Linux: local-first install inside `.ateme_agents`

Use this path by default — it respects the workspace-local installation constraint and keeps the binary isolated from any system-installed `acli`.

```bash
if [ ! -x "$ACLI_BIN" ]; then
  # Detect architecture
  ACLI_ARCH="amd64"
  [ "$(uname -m)" = "aarch64" ] && ACLI_ARCH="arm64"

  curl -fsSL "https://acli.atlassian.com/linux/latest/acli_linux_${ACLI_ARCH}/acli" \
    -o "$ACLI_BIN"
  chmod +x "$ACLI_BIN"
fi

ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" --version
```

Notes:

- The direct binary URL (`acli_linux_amd64/acli`) always resolves to the latest stable release.
- No root access is required; the binary lives entirely under `.ateme_agents/bin`.
- Always prefix commands with `ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR"` (or export it) to guarantee isolation.

### Windows equivalent

```powershell
if (-not (Test-Path $AcliBin)) {
  $Arch = if ([System.Runtime.InteropServices.RuntimeInformation]::ProcessArchitecture -eq "Arm64") { "arm64" } else { "amd64" }
  Invoke-WebRequest -Uri "https://acli.atlassian.com/windows/latest/acli_windows_${Arch}/acli.exe" -OutFile $AcliBin
}

& $AcliBin --version
```

## [A] AUTHENTICATE TO JIRA

### Token policy

Two credential files are required — stop and request them from the user if any is missing or empty:

| File | Content |
|------|------|
| `.ateme_agents/jira_token.txt` | Atlassian API token (one line) |
| `.ateme_agents/jira_email.txt` | Atlassian account email (one line) |

The site is always `myateme.atlassian.net` unless the user explicitly specifies another value.

The API token can be generated at <https://id.atlassian.com/manage-profile/security/api-tokens>.

### Linux/macOS shell

```bash
export JIRA_TOKEN_FILE="$ATEME_AGENTS_DIR/jira_token.txt"
export JIRA_EMAIL_FILE="$ATEME_AGENTS_DIR/jira_email.txt"
export JIRA_SITE="${JIRA_SITE:-myateme.atlassian.net}"

if [ ! -s "$JIRA_TOKEN_FILE" ] || [ ! -s "$JIRA_EMAIL_FILE" ]; then
  echo "Missing credential file(s). Ask the user to create:" >&2
  echo "  $JIRA_TOKEN_FILE  — Atlassian API token" >&2
  echo "  $JIRA_EMAIL_FILE  — Atlassian account email" >&2
  exit 1
fi

export JIRA_EMAIL="$(cat "$JIRA_EMAIL_FILE")"

# Log in (idempotent: re-runs if auth is already valid will just succeed)
ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira auth login \
  --site "$JIRA_SITE" \
  --email "$JIRA_EMAIL" \
  --token < "$JIRA_TOKEN_FILE"

# Verify
ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira auth status
```

### Windows PowerShell

```powershell
$TokenFile = Join-Path $AtemeAgentsDir "jira_token.txt"
$EmailFile = Join-Path $AtemeAgentsDir "jira_email.txt"
$JiraSite  = if ($env:JIRA_SITE) { $env:JIRA_SITE } else { "myateme.atlassian.net" }

foreach ($f in @($TokenFile, $EmailFile)) {
  if (-not (Test-Path $f) -or (Get-Content $f -Raw).Trim() -eq "") {
    throw "Missing or empty $f — please create it with the required credential."
  }
}

$JiraEmail = (Get-Content $EmailFile -Raw).Trim()

Get-Content $TokenFile | & $AcliBin jira auth login --site $JiraSite --email $JiraEmail --token

& $AcliBin jira auth status
```

## [I] INSPECT WORK ITEMS

### Resolve a single work item

```bash
export WORK_ITEM_KEY="${WORK_ITEM_KEY:-}"   # e.g. TEAM-123

ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira workitem view "$WORK_ITEM_KEY"
ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira workitem view "$WORK_ITEM_KEY" --json
ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira workitem view "$WORK_ITEM_KEY" --fields '*all'
```

### List comments on a work item

```bash
ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira workitem comment list "$WORK_ITEM_KEY"
```

### Search with JQL

```bash
export JQL_QUERY="${JQL_QUERY:-project = TEAM AND status != Done ORDER BY updated DESC}"

ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira workitem search \
  --jql "$JQL_QUERY" \
  --fields "key,summary,status,assignee,priority" \
  --json | tee "$ATEME_LOG_DIR/jira-search.json"
```

Useful JQL patterns:

```bash
# All open items assigned to me
"assignee = currentUser() AND statusCategory != Done ORDER BY updated DESC"

# Items in a specific sprint
"sprint = 'Sprint 42' AND project = TEAM"

# Recently updated items in a project
"project = TEAM AND updated >= -7d ORDER BY updated DESC"

# Items by label or component
"project = TEAM AND labels = 'backend' ORDER BY priority DESC"
```

### Count results only

```bash
ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira workitem search \
  --jql "$JQL_QUERY" \
  --count
```

## [S] SPRINT OPERATIONS

### View a sprint

```bash
export BOARD_ID="${BOARD_ID:-}"    # numeric board ID
export SPRINT_ID="${SPRINT_ID:-}"  # numeric sprint ID

ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira sprint view "$SPRINT_ID"
```

### List sprints on a board

```bash
ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira board list-sprints "$BOARD_ID"
```

### List work items in a sprint

```bash
ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira sprint list-workitems "$SPRINT_ID" \
  --json | tee "$ATEME_LOG_DIR/sprint-$SPRINT_ID-items.json"
```

### Typical sprint drill-down flow

1. Identify the board: `acli jira board search --json` or `acli jira project view PROJECT-KEY`.
2. List sprints on the board to find the active one.
3. List work items in the sprint.
4. View individual work items of interest.

## [P] PROJECT & BOARD QUERIES

### List all visible projects

```bash
ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira project list --json \
  | tee "$ATEME_LOG_DIR/projects.json"
```

### View a specific project

```bash
export PROJECT_KEY="${PROJECT_KEY:-}"   # e.g. TEAM

ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira project view "$PROJECT_KEY"
```

### Search boards

```bash
ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira board search --json \
  | tee "$ATEME_LOG_DIR/boards.json"
```

### Get board details and its projects

```bash
ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira board get "$BOARD_ID"
ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira board list-projects "$BOARD_ID"
```

## [T] TRANSITION WORK ITEMS

### Transition a single work item

```bash
export WORK_ITEM_KEY="${WORK_ITEM_KEY:-}"   # e.g. TEAM-123
export TARGET_STATUS="${TARGET_STATUS:-}"   # e.g. "In Progress", "Done", "To Do"

ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira workitem transition \
  --key "$WORK_ITEM_KEY" \
  --status "$TARGET_STATUS" \
  --yes
```

### Transition multiple work items with JQL

```bash
ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira workitem transition \
  --jql "$JQL_QUERY" \
  --status "$TARGET_STATUS" \
  --yes
```

### Verify after transition

```bash
ACLI_CONFIG_DIR="$ACLI_CONFIG_DIR" "$ACLI_BIN" jira workitem view "$WORK_ITEM_KEY" \
  --fields "key,summary,status"
```

Operational notes:

- Always confirm the target status name exactly as Jira expects it (case-sensitive). Use `acli jira workitem view KEY --fields status` to read the current value first.
- Use `--yes` to bypass interactive confirmation in non-interactive contexts (e.g., CI).
- Prefer read-only inspection before any transition to confirm scope.

## OUTPUT CONTRACT

Every Jira response should include:

1. **Context**: Site, work item key, project, sprint, or board ID actually used
2. **Action**: What `acli` command was executed
3. **Result**: Current work item, sprint, or project state
4. **Evidence**: Where the relevant JSON output was captured if persisted locally under `.ateme_agents/logs/`

## DONE CRITERIA

- `acli` is available from `.ateme_agents/bin` and `ACLI_CONFIG_DIR` points to `.ateme_agents/acli-config`
- Authentication is confirmed via `acli jira auth status` or the user has been asked to create the three credential files
- Work item, sprint, project, and board commands are identified and executable for the requested scope
- Any transition action is followed by a fresh status check
