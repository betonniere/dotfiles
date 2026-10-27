# Ateme GitLab Workflow

**Goal:** Work with GitLab merge requests, discussions, pipelines, jobs, and logs through `glab`, while keeping the operational footprint inside `.ateme_agents` at the workspace root whenever possible.

## CORE PRINCIPLES

- Use `glab` for GitLab interactions.
- Bootstrap `.ateme_agents` first so tokens, logs, and local binaries live in one workspace-local place.
- Never assume a GitLab token exists. If no token is already available through the environment or `glab` config, require `.ateme_agents/gitlab_token.txt`.
- Keep secrets out of Git. Add `.ateme_agents/` to `.git/info/exclude` for a repo-local ignore.
- Prefer read-only inspection first, then recovery actions, then Git write operations only when explicitly requested elsewhere.

## STEP PROCESSING RULES

1. **BOOTSTRAP**: Prepare `.ateme_agents`, PATH, config, and log folders.
2. **AUTHENTICATE**: Validate `glab` auth using env vars or `.ateme_agents/gitlab_token.txt`.
3. **INSPECT**: Read MR data, comments, discussions, pipelines, jobs, and logs.
4. **ACT**: Retry or cancel jobs/pipelines only when the task requires it.
5. **VERIFY**: Re-check pipeline/job state after any recovery action.

## SHARED VARIABLES

### Linux/macOS shell

```bash
export WORKSPACE_ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
export ATEME_AGENTS_DIR="$WORKSPACE_ROOT/.ateme_agents"
export ATEME_BIN_DIR="$ATEME_AGENTS_DIR/bin"
export GLAB_CONFIG_DIR="$ATEME_AGENTS_DIR/glab-config"
export ATEME_LOG_DIR="$ATEME_AGENTS_DIR/logs"
export GLAB_BIN="$ATEME_BIN_DIR/glab"
mkdir -p "$ATEME_BIN_DIR" "$GLAB_CONFIG_DIR" "$ATEME_LOG_DIR"
export PATH="$ATEME_BIN_DIR:$PATH"
printf '/.ateme_agents/\n' >> "$WORKSPACE_ROOT/.git/info/exclude"
```

### Windows PowerShell

```powershell
$WorkspaceRoot = (git rev-parse --show-toplevel) 2>$null
if (-not $WorkspaceRoot) { $WorkspaceRoot = (Get-Location).Path }
$AtemeAgentsDir = Join-Path $WorkspaceRoot ".ateme_agents"
$AtemeBinDir = Join-Path $AtemeAgentsDir "bin"
$GlabConfigDir = Join-Path $AtemeAgentsDir "glab-config"
$AtemeLogDir = Join-Path $AtemeAgentsDir "logs"
$GlabBin = Join-Path $AtemeBinDir "glab.exe"
New-Item -ItemType Directory -Force -Path $AtemeBinDir, $GlabConfigDir, $AtemeLogDir | Out-Null
$env:PATH = "$AtemeBinDir;$env:PATH"
Add-Content -Path (Join-Path $WorkspaceRoot ".git/info/exclude") -Value "/.ateme_agents/"
```

## [E] BOOTSTRAP GLAB ENVIRONMENT

### Linux: local-first install inside `.ateme_agents`

Use this path by default because it respects the workspace-local installation constraint.

```bash
export GLAB_VERSION="${GLAB_VERSION:-$(curl -fsSL "https://gitlab.com/api/v4/projects/gitlab-org%2Fcli/releases/permalink/latest" | sed -n 's/.*"tag_name":"v\([^"]*\)".*/\1/p' | head -n1)}"
if [ -z "$GLAB_VERSION" ]; then
  echo "Unable to resolve latest glab version." >&2
  exit 1
fi

export GLAB_ARCHIVE="$ATEME_AGENTS_DIR/glab_${GLAB_VERSION}_linux_amd64.tar.gz"
export GLAB_EXTRACT_DIR="$ATEME_AGENTS_DIR/glab_${GLAB_VERSION}_linux_amd64"
CURRENT_GLAB_VERSION="$("$GLAB_BIN" --version 2>/dev/null | sed -n 's/^glab version \([0-9.]*\).*/\1/p' | head -n1)"

if [ ! -x "$GLAB_BIN" ] || [ "$CURRENT_GLAB_VERSION" != "$GLAB_VERSION" ]; then
  curl -fsSL "https://gitlab.com/gitlab-org/cli/-/releases/v${GLAB_VERSION}/downloads/glab_${GLAB_VERSION}_linux_amd64.tar.gz" \
    -o "$GLAB_ARCHIVE"
  rm -rf "$GLAB_EXTRACT_DIR"
  mkdir -p "$GLAB_EXTRACT_DIR"
  tar -xzf "$GLAB_ARCHIVE" -C "$GLAB_EXTRACT_DIR"
  GLAB_SOURCE_BIN="$(find "$GLAB_EXTRACT_DIR" -type f -path '*/bin/glab' | head -n1)"
  if [ -z "$GLAB_SOURCE_BIN" ]; then
    echo "Unable to locate glab binary in extracted archive." >&2
    exit 1
  fi
  install "$GLAB_SOURCE_BIN" "$GLAB_BIN"
fi

"$GLAB_BIN" --version
```

Notes:

- This keeps `glab` under `.ateme_agents/bin`.
- `build-essential` cannot be installed inside `.ateme_agents`; it is an OS-level package set. Only request it if a later source build truly requires it.

### Windows equivalent

Use a local zip install so the binary still lives under `.ateme_agents`.

```powershell
$GlabVersion = if ($env:GLAB_VERSION) {
  $env:GLAB_VERSION
} else {
  $LatestRelease = Invoke-RestMethod -Uri "https://gitlab.com/api/v4/projects/gitlab-org%2Fcli/releases/permalink/latest"
  if (-not $LatestRelease.tag_name) {
    throw "Unable to resolve latest glab version."
  }
  $LatestRelease.tag_name.TrimStart('v')
}

$ZipPath = Join-Path $AtemeAgentsDir "glab_${GlabVersion}_windows_amd64.zip"
$ExtractDir = Join-Path $AtemeAgentsDir "glab_${GlabVersion}_windows_amd64"
$CurrentGlabVersion = ""

if (Test-Path $GlabBin) {
  $VersionOutput = & $GlabBin --version 2>$null
  if ($LASTEXITCODE -eq 0) {
    $Match = [regex]::Match(($VersionOutput | Out-String), 'glab(?: version)? ([0-9.]+)')
    if ($Match.Success) {
      $CurrentGlabVersion = $Match.Groups[1].Value
    }
  }
}

if (-not (Test-Path $GlabBin) -or $CurrentGlabVersion -ne $GlabVersion) {
  Invoke-WebRequest -Uri "https://gitlab.com/gitlab-org/cli/-/releases/v$GlabVersion/downloads/glab_${GlabVersion}_windows_amd64.zip" -OutFile $ZipPath
  Remove-Item $ExtractDir -Recurse -Force -ErrorAction SilentlyContinue
  Expand-Archive -Path $ZipPath -DestinationPath $ExtractDir -Force
  $GlabSourceBin = Get-ChildItem -Path $ExtractDir -Filter "glab.exe" -Recurse -File | Where-Object { $_.FullName -match '[\\/]bin[\\/]glab\.exe$' } | Select-Object -First 1
  if (-not $GlabSourceBin) {
    throw "Unable to locate glab.exe in extracted archive."
  }
  Copy-Item $GlabSourceBin.FullName $GlabBin -Force
}

& $GlabBin --version
```

## [A] AUTHENTICATE TO GITLAB

### Token policy

- Preferred sources, in order: `GITLAB_TOKEN` or `GITLAB_ACCESS_TOKEN`, existing `glab` auth config, then `.ateme_agents/gitlab_token.txt`.
- If no usable token exists, stop and ask the user to create `.ateme_agents/gitlab_token.txt` containing a GitLab personal access token on a single line.

### Linux/macOS shell

```bash
export GITLAB_HOST="${GITLAB_HOST:-gitlab.ateme.net}"
export TOKEN_FILE="$ATEME_AGENTS_DIR/gitlab_token.txt"

if [ -z "${GITLAB_TOKEN:-}${GITLAB_ACCESS_TOKEN:-}" ] && [ ! -s "$TOKEN_FILE" ]; then
  echo "Missing $TOKEN_FILE. Ask the user to create it with a GitLab personal access token." >&2
  exit 1
fi

"$GLAB_BIN" auth status --hostname "$GITLAB_HOST" || "$GLAB_BIN" auth login --hostname "$GITLAB_HOST" --stdin < "$TOKEN_FILE"
```

### Windows PowerShell

```powershell
$GitLabHost = if ($env:GITLAB_HOST) { $env:GITLAB_HOST } else { "gitlab.ateme.net" }
$TokenFile = Join-Path $AtemeAgentsDir "gitlab_token.txt"

if (-not $env:GITLAB_TOKEN -and -not $env:GITLAB_ACCESS_TOKEN -and -not (Test-Path $TokenFile)) {
  throw "Missing $TokenFile. Ask the user to create it with a GitLab personal access token."
}

& $GlabBin auth status --hostname $GitLabHost
if ($LASTEXITCODE -ne 0) {
  Get-Content $TokenFile | & $GlabBin auth login --hostname $GitLabHost --stdin
}

& $GlabBin auth status --hostname $GitLabHost
```

## [M] INSPECT MERGE REQUEST

### Resolve variables

```bash
export MR_REF="${MR_REF:-}"
export BRANCH_NAME="$(git rev-parse --abbrev-ref HEAD)"
```

### Common MR reads

```bash
"$GLAB_BIN" mr view "$MR_REF"
"$GLAB_BIN" mr view "$MR_REF" --comments
"$GLAB_BIN" api "projects/:id/merge_requests/:merge_request_iid/discussions"
"$GLAB_BIN" mr view "$MR_REF" --json iid,title,sourceBranch,targetBranch,sha,headPipeline
```

Usage notes:

- If `MR_REF` is omitted, `glab mr view` resolves the MR from the current branch when possible.
- Prefer `--json` or `glab api` for machine-readable follow-up steps.
- Use the discussions API when unresolved thread state matters more than flat comments.

## [P] INSPECT PIPELINES

### Pipeline directly associated with the MR

```bash
"$GLAB_BIN" mr view "$MR_REF" --json iid,sha,sourceBranch,headPipeline
"$GLAB_BIN" api "projects/:id/merge_requests/:merge_request_iid/pipelines"
```

### Pipeline by branch

```bash
"$GLAB_BIN" ci list --ref "$BRANCH_NAME"
```

### Pipeline by SHA when branch or MR lookup is ambiguous

```bash
export COMMIT_SHA="${COMMIT_SHA:-$(git rev-parse HEAD)}"
"$GLAB_BIN" api "projects/:id/pipelines?sha=$COMMIT_SHA"
```

## [J] INSPECT JOBS AND LOGS

### Jobs for a known pipeline

```bash
export PIPELINE_ID="<pipeline-id>"
"$GLAB_BIN" api "projects/:id/pipelines/$PIPELINE_ID/jobs"
```

### Human-readable job inspection

```bash
export JOB_ID="<job-id>"
"$GLAB_BIN" ci view "$JOB_ID"
"$GLAB_BIN" ci view "$JOB_ID" --log | tee "$ATEME_LOG_DIR/job-$JOB_ID.log"
```

### Typical drill-down flow

1. Resolve the MR.
2. Read the MR pipelines.
3. Pick the latest failed or running pipeline.
4. List pipeline jobs.
5. Open the failed job and capture its log under `.ateme_agents/logs/`.

## [R] CI RECOVERY ACTIONS

### Retry a failed job

```bash
export JOB_ID="<job-id>"
"$GLAB_BIN" api -X POST "projects/:id/jobs/$JOB_ID/retry"
```

### Cancel a running job

```bash
export JOB_ID="<job-id>"
"$GLAB_BIN" api -X POST "projects/:id/jobs/$JOB_ID/cancel"
```

### Retry an entire pipeline

```bash
export PIPELINE_ID="<pipeline-id>"
"$GLAB_BIN" api -X POST "projects/:id/pipelines/$PIPELINE_ID/retry"
```

### Re-check status after a recovery action

```bash
"$GLAB_BIN" ci list --ref "$BRANCH_NAME"
"$GLAB_BIN" api "projects/:id/pipelines/$PIPELINE_ID/jobs"
```

Operational notes:

- If the failure looks unrelated to the change, retry at most three times before reporting an external blocker.
- Preserve the failing logs under `.ateme_agents/logs/` before retriggering a job.
- The default host is `gitlab.ateme.net`; override `GITLAB_HOST` only when explicitly required.

## OUTPUT CONTRACT

Every GitLab response should include:

1. **Context**: Host, MR reference, branch, SHA, pipeline ID, or job ID actually used
2. **Action**: What `glab` command or API read/write was performed
3. **Result**: Current MR, pipeline, or job status
4. **Evidence**: Where the relevant log or JSON output was captured if persisted locally

## DONE CRITERIA

- `glab` is available from `.ateme_agents/bin` or another explicitly approved location
- Authentication is confirmed or the user has been asked to create `.ateme_agents/gitlab_token.txt`
- MR, pipeline, job, and log inspection commands are identified and executable for the requested scope
- Any retry or cancel action is followed by a fresh status check