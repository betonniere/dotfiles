---
name: ateme-mcp
description: >-
  Create, extend, and manage MCP servers for a project — from an OpenAPI spec, from project
  analysis, or from custom requirements. Supports TypeScript, Python, and Go. Covers tool design,
  scaffolding, testing, deployment integration, and client configuration.
license: Proprietary
compatibility: Requires Node.js (TypeScript), Python/uv (Python), or Go toolchain depending on chosen language.
metadata:
  applyTo: "**/mcp.json"
  author: ateme
  version: "1.0"
---

## Reference files

Load on demand based on the task:

| File | Load when |
|------|-----------|
| [mcp-patterns-typescript.md](references/mcp-patterns-typescript.md) | TypeScript MCP server implementation |
| [mcp-patterns-python.md](references/mcp-patterns-python.md) | Python MCP server implementation |
| [mcp-patterns-go.md](references/mcp-patterns-go.md) | Go MCP server implementation |
| [tool-design.md](references/tool-design.md) | Tool planning — design guidelines, anti-patterns, naming conventions |
| [deployment.md](references/deployment.md) | Deployment integration — aligning with project infrastructure |

## Scripts

Reusable scripts to avoid regenerating logic on each call. Run from the target project root.

| Script | Purpose | Usage |
|--------|---------|-------|
| [mcp-detect-deployment.py](scripts/mcp-detect-deployment.py) | Detect project deployment model (Docker/Helm/CI) | `python3 <skill>/scripts/mcp-detect-deployment.py [project_root]` |
| [mcp-verify-server.sh](scripts/mcp-verify-server.sh) | Build and verify MCP server starts (TS/Py/Go) | `bash <skill>/scripts/mcp-verify-server.sh [project_root]` |

## Key integration points

- OpenAPI specs (discovery input only): `openapi.yaml`, `swagger.json`
- TypeScript: `package.json` with `@modelcontextprotocol/server`
- Python: `pyproject.toml` with `mcp` (FastMCP)
- Go: `go.mod` with `github.com/modelcontextprotocol/go-sdk`

## Instructions

1. **Show the menu immediately** — do NOT load any other files first.
2. After the user selects an option, load [workflow.md](workflow.md) and execute the corresponding steps.
3. If the user message already contains an explicit option token (`[G]`, `[A]`, `[U]`, `[P]`, or `[D]`), skip the menu, load [workflow.md](workflow.md), and run that option directly.
4. Do not treat editor/workspace/system context alone as a skip-menu signal.
5. Load reference files only when the selected workflow step requires them.

### GitHub Copilot (VS Code)

```json
{
  "header": "MCPSkillMenu",
  "allowFreeformInput": false,
  "options": [
    { "label": "[🆕 G] Generate MCP Server", "description": "Scaffold a new MCP server from spec, analysis, or requirements" },
    { "label": "[➕ A] Add Tools", "description": "Add new tools to an existing MCP server" },
    { "label": "[🔄 U] Update Server", "description": "Sync server with spec changes or new requirements" },
    { "label": "[📦 P] Package for Distribution", "description": "Validate, test, and package for deployment" },
    { "label": "[🔬 D] Discover MCP Opportunities", "description": "Analyze the project and recommend custom MCP tools" }
  ]
}
```

### Claude Code

Use AskUserQuestion:

```json
{
  "header": "MCPSkillMenu",
  "allowFreeformInput": true,
  "question": "What would you like to do with your MCP server?\n[🆕 G] Generate — Scaffold a new MCP server\n[➕ A] Add Tools — Add tools to an existing server\n[🔄 U] Update — Sync with changes\n[📦 P] Package — Validate, test, package for deployment\n[🔬 D] Discover — Analyze project and recommend tools",
  "options": [
    { "label": "[🆕 G] Generate MCP Server", "description": "Scaffold a new MCP server from spec, analysis, or requirements" },
    { "label": "[➕ A] Add Tools", "description": "Add new tools to an existing MCP server" },
    { "label": "[🔄 U] Update Server", "description": "Sync server with spec changes or new requirements" },
    { "label": "[🔬 D] Discover MCP Opportunities", "description": "Analyze the project and recommend custom MCP tools" }
  ],
  "multiSelect": false
}
```

## Edge cases

Load and enforce global instruction files (../../copilot-instructions.md, ../../CLAUDE.md) — they apply to every change.
