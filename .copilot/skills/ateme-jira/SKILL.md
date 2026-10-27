---
name: ateme-jira
description: >-
  Inspect and manage Jira work items, sprints, projects, and boards with acli (Atlassian CLI),
  installed in a workspace-local `.ateme_agents`. Covers local bootstrap on Linux and Windows,
  Jira token file handling, work item search and inspection with JQL, sprint and project queries,
  and work item transitions.
license: Proprietary
compatibility: Requires shell access and network access to the target Atlassian Jira Cloud instance.
metadata:
  author: ateme
  version: "1.0"
---

## Reference files

Load on demand based on the task:

| File | Load when |
|------|-----------|
| [workflow.md](workflow.md) | Any Jira work item, sprint, project, or board task using `acli` |

## Key integration points

- `.ateme_agents/`: workspace-local bootstrap root for `acli`, config, logs, and token files
- `.ateme_agents/bin/acli`: mandatory local CLI binary to use in commands (do not rely on system `PATH`)
- `.ateme_agents/jira_token.txt`: user-provided Atlassian API token (a single line)
- `.ateme_agents/jira_email.txt`: user-provided Atlassian account email (a single line)
- `myateme.atlassian.net`: default Jira site — hardcoded, no configuration required
- `ACLI_CONFIG_DIR=$ATEME_AGENTS_DIR/acli-config`: env var that redirects all `acli` config to `.ateme_agents/`, keeping it isolated from any system-installed `acli` and its credentials
- `.git/info/exclude`: local-only ignore file to keep `.ateme_agents/` out of version control

## Instructions

1. **Show the menu immediately** — do NOT load any other files first.
2. After the user selects an option, load [workflow.md](workflow.md) and execute the corresponding steps.
3. If the user message already contains an explicit option token (`[E]`, `[A]`, `[I]`, `[S]`, `[P]`, or `[T]`), skip the menu, load [workflow.md](workflow.md), and run that option directly.
4. Always bootstrap the workspace-local `.ateme_agents` layout before any `acli` command.
5. Always use `.ateme_agents/bin/acli` and always set `ACLI_CONFIG_DIR` in execution snippets; do not rely on a system-installed `acli` or its stored credentials.
6. If `.ateme_agents/jira_token.txt` or `.ateme_agents/jira_email.txt` are missing or empty, stop and ask the user to create them.
7. Default the site to `myateme.atlassian.net` unless the user explicitly overrides it.

### GitHub Copilot (VS Code)

```json
{
	"header": "JiraSkillMenu",
	"allowFreeformInput": false,
	"options": [
		{ "label": "[🧰 E] Bootstrap acli Environment", "description": "Prepare .ateme_agents, download acli locally if missing, and set ACLI_CONFIG_DIR" },
		{ "label": "[🔐 A] Authenticate to Jira", "description": "Load token/email files and validate acli Jira auth against myateme.atlassian.net" },
		{ "label": "[🔍 I] Inspect Work Items", "description": "View a work item or search with JQL" },
		{ "label": "[🏃 S] Sprint Operations", "description": "View a sprint and list its work items" },
		{ "label": "[📁 P] Project & Board Queries", "description": "List or view Jira projects and boards" },
		{ "label": "[🔄 T] Transition Work Items", "description": "Move a work item to a different status" }
	]
}
```

### Claude Code

Use AskUserQuestion:

```json
{
	"header": "JiraSkillMenu",
	"allowFreeformInput": true,
	"question": "What would you like to do with Jira?\n[🧰 E] Bootstrap acli Environment — Prepare .ateme_agents and download acli locally if needed\n[🔐 A] Authenticate — Load token/email files and validate Jira access on myateme.atlassian.net\n[🔍 I] Inspect Work Items — View a work item or search with JQL\n[🏃 S] Sprint Operations — View a sprint and list its work items\n[📁 P] Project & Board Queries — List or view projects and boards\n[🔄 T] Transition Work Items — Move a work item to a different status",
	"options": [
		{ "label": "[🧰 E] Bootstrap acli Environment", "description": "Prepare .ateme_agents and download acli locally if needed" },
		{ "label": "[🔐 A] Authenticate to Jira", "description": "Load token/email files and validate acli Jira auth against myateme.atlassian.net" },
		{ "label": "[🔍 I] Inspect Work Items", "description": "View a work item or search with JQL" },
		{ "label": "[🏃 S] Sprint Operations", "description": "View a sprint and list its work items" },
		{ "label": "[📁 P] Project & Board Queries", "description": "List or view projects and boards" },
		{ "label": "[🔄 T] Transition Work Items", "description": "Move a work item to a different status" }
	],
	"multiSelect": false
}
```

## Edge cases

Load and enforce global instruction files (../../copilot-instructions.md, ../../CLAUDE.md) — they apply to every change.
