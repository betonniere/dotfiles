---
name: ateme-gitlab
description: >-
  Inspect GitLab merge requests, discussions, pipelines, jobs, and CI logs with glab,
  using a workspace-local .ateme_agents toolchain. Covers local bootstrap on Linux,
  a Windows equivalent, GitLab token file handling, MR review retrieval, pipeline lookup,
  job log inspection, and CI recovery actions.
license: Proprietary
compatibility: Requires Git, shell access, and network access to the target GitLab instance.
metadata:
  applyTo: "**/.gitlab-ci.yml"
  author: ateme
  version: "1.0"
---

## Reference files

Load on demand based on the task:

| File | Load when |
|------|-----------|
| [workflow.md](workflow.md) | Any GitLab MR, pipeline, job, or CI-log task using `glab` |

## Key integration points

- `.ateme_agents/`: workspace-local bootstrap root for `glab`, config, logs, and the token file
- `.ateme_agents/bin/glab`: mandatory local CLI binary to use in commands (do not rely on system `PATH`)
- `.ateme_agents/gitlab_token.txt`: user-provided personal access token when no GitLab token is already configured
- `gitlab.ateme.net`: default GitLab host for authentication and API operations
- `.git/info/exclude`: local-only ignore file to keep `.ateme_agents/` out of version control
- `origin` or other GitLab remotes: instance discovery for `glab`
- `.gitlab-ci.yml`: pipeline and job behavior reference when diagnosing failures

## Instructions

1. **Show the menu immediately** — do NOT load any other files first.
2. After the user selects an option, load [workflow.md](workflow.md) and execute the corresponding steps.
3. If the user message already contains an explicit option token (`[E]`, `[A]`, `[M]`, `[P]`, `[J]`, or `[R]`), skip the menu, load [workflow.md](workflow.md), and run that option directly.
4. Always bootstrap the workspace-local `.ateme_agents` layout before any `glab` command.
5. Always use `.ateme_agents/bin/glab` in execution snippets; do not rely on a system-installed `glab`.
6. Default the host to `gitlab.ateme.net` unless the user explicitly overrides it.
7. If `.ateme_agents/gitlab_token.txt` is missing or empty and no usable GitLab token is already present in the environment, stop and ask the user to create that file.

### GitHub Copilot (VS Code)

```json
{
	"header": "GitLabSkillMenu",
	"allowFreeformInput": false,
	"options": [
		{ "label": "[🧰 E] Bootstrap glab Environment", "description": "Prepare .ateme_agents, verify glab, and install it locally if missing" },
		{ "label": "[🔐 A] Authenticate to GitLab", "description": "Load token from .ateme_agents/gitlab_token.txt and validate glab auth" },
		{ "label": "[📝 M] Inspect Merge Request", "description": "Show MR metadata, comments, and unresolved discussions" },
		{ "label": "[🚦 P] Inspect Pipelines", "description": "Find the pipeline tied to an MR, branch, or SHA" },
		{ "label": "[🧪 J] Inspect Jobs and Logs", "description": "List jobs for a pipeline and fetch logs for failed jobs" },
		{ "label": "[🔁 R] CI Recovery Actions", "description": "Retry or cancel jobs/pipelines and re-check status" }
	]
}
```

### Claude Code

Use AskUserQuestion:

```json
{
	"header": "GitLabSkillMenu",
	"allowFreeformInput": true,
	"question": "What would you like to do with GitLab?\n[🧰 E] Bootstrap glab Environment — Prepare .ateme_agents and install glab locally if needed\n[🔐 A] Authenticate — Load token file and validate GitLab access\n[📝 M] Inspect Merge Request — Show MR details, comments, and discussions\n[🚦 P] Inspect Pipelines — Find pipelines tied to an MR, branch, or SHA\n[🧪 J] Inspect Jobs and Logs — List jobs and read logs\n[🔁 R] CI Recovery — Retry or cancel failing jobs and re-check status",
	"options": [
		{ "label": "[🧰 E] Bootstrap glab Environment", "description": "Prepare .ateme_agents, verify glab, and install it locally if missing" },
		{ "label": "[🔐 A] Authenticate to GitLab", "description": "Load token from .ateme_agents/gitlab_token.txt and validate glab auth" },
		{ "label": "[📝 M] Inspect Merge Request", "description": "Show MR metadata, comments, and unresolved discussions" },
		{ "label": "[🚦 P] Inspect Pipelines", "description": "Find the pipeline tied to an MR, branch, or SHA" }
	],
	"multiSelect": false
}
```
## Edge cases

Load and enforce global instruction files (../../copilot-instructions.md, ../../CLAUDE.md) — they apply to every change.
