# MCP Server Workflow

**Goal:** Create, extend, and manage a production-ready MCP server for a project.

---

## CORE PRINCIPLES

- One MCP server per project — all tools in a single `<project>-mcp-server`
- Each tool does one thing well — clear name, clear purpose
- Authentication via environment variables, never hardcoded
- Generated code must be readable and editable — not a black box
- The MCP server integrates with the project's deployment workflow

## STEP PROCESSING RULES

1. **UNDERSTAND**: Determine what the server should do
2. **PLAN**: Define tools, inputs/outputs, and grouping
3. **GENERATE**: Scaffold the MCP server with tool implementations
4. **VERIFY**: Build, test, and deploy

---

## EXECUTION MENU

The interactive menu is defined in `SKILL.md` and shown before this file is loaded. Proceed directly with the user's selected option below.

---

## [G] GENERATE MCP SERVER

### Step 1: Determine the input source

Ask the user (if not already clear):

1. **From project analysis** — scan the workspace to identify APIs, services, databases, or automations worth exposing as tools
2. **From requirements** — the user describes what tools they want

For project analysis: scan for database schemas, API routes (including OpenAPI specs as a discovery aid), domain services, data models, and business logic. Load [references/tool-design.md](references/tool-design.md) for tool design guidelines.

For custom requirements: ask the user to describe the tools (name, purpose, inputs, outputs) and clarify ambiguities.

### Step 2: Plan the tool mapping

Load [references/tool-design.md](references/tool-design.md).

1. List tools grouped by category (service, domain area, or logical group)
2. Present the mapping table to the user for review (see reference for format)
3. Ask if any tools should be excluded, renamed, or added

### Step 3: Choose the implementation language

Ask the user which language to use (if not already specified):

- **TypeScript** — `@modelcontextprotocol/server` v2, Zod v4, Node.js
- **Python** — `mcp` (FastMCP), type hints + Pydantic, uv/pip
- **Go** — `github.com/modelcontextprotocol/go-sdk/mcp`, struct tags

Default to TypeScript if the user has no preference.

### Step 4: Scaffold the project

Load the language-specific reference:

- **TypeScript** → [references/mcp-patterns-typescript.md](references/mcp-patterns-typescript.md)
- **Python** → [references/mcp-patterns-python.md](references/mcp-patterns-python.md)
- **Go** → [references/mcp-patterns-go.md](references/mcp-patterns-go.md)

Generate these modules:

1. Entry point — server creation + transport
2. Config — env vars for base URL, DB connection, settings
3. Database client (priority) — connection pool, query helper, same driver as project
4. HTTP client (if needed) — thin wrapper: base URL, auth headers, JSON content-type, error reporting
5. Auth (if needed) — env var based, descriptive names (`API_TOKEN`, `DB_PASSWORD`)
6. Tool modules — one file per logical group, handlers per Step 2 plan
7. Tool registry — imports and registers all tools
8. README — server name, env vars, build/run, tools table

### Step 5: Align with project deployment

Load [references/deployment.md](references/deployment.md). **Run `scripts/mcp-detect-deployment.py`** from the project root to auto-detect the deployment model. Use its output to generate matching artifacts (Dockerfile, Helm chart, CI stages, docker-compose entry). Present the plan before generating.

### Step 6: Build and verify

**Run `scripts/mcp-verify-server.sh`** from the MCP server directory to auto-detect language, build, and verify the server starts correctly. Alternatively, run manually:

- **TypeScript**: present dependencies for approval → `npm install` → `npm run build` → verify server starts
- **Python**: present dependencies for approval → `uv sync` or `pip install -e .` → verify server starts
- **Go**: `go mod tidy` → `go build ./...` → verify binary runs

### Step 7: Test

Write tests following the project's conventions:

1. **Unit tests** — mock DB/HTTP clients, verify query construction, response format, error cases
2. **Integration tests** (if feasible) — test against real or test database/API with fixtures

Run all tests and fix failures.

### Step 8: Next steps

Ask if the user wants packaging ([P] workflow).

---

## [A] ADD TOOLS

### Step 1: Locate the existing MCP server and its language

### Step 2: Plan new tools

Load [references/tool-design.md](references/tool-design.md). Define new tools, compare with existing to avoid duplicates, present additions for confirmation.

### Step 3: Generate new tool files

Add tool handlers, update registry, update README.

### Step 4: Build, test, verify

Same as [G] Steps 6–7.

---

## [U] UPDATE SERVER

### Step 1: Locate the server and determine the change source

### Step 2: Compute the diff

Compare source with existing tools: added, removed, modified, renamed. Present to user.

### Step 3: Apply changes

- **Added**: generate new handlers
- **Removed**: ask before deleting
- **Modified**: update input schema and handler
- **Renamed**: update name and registration

### Step 4: Build, test, verify

Same as [G] Steps 6–7. Update/add/remove tests to match changes.

---

## [P] PACKAGE FOR DISTRIBUTION

These MCP servers are **client-facing** — they ship as part of the project, consumed by end users.

### Step 1: Validate build

- **TypeScript**: `npm run build` succeeds
- **Python**: `uv build` or `pip install -e .` succeeds
- **Go**: `go build ./...` succeeds

### Step 2: Run tests

Run the full test suite. Fix any failures.

### Step 3: Generate deployment artifacts

If not created during [G], load [references/deployment.md](references/deployment.md) and generate now.

### Step 4: Generate client configuration

Create a client-facing config documenting how end users connect:

1. Connection details — transport type (stdio, SSE, HTTP), command or URL
2. Required environment variables
3. Available tools with descriptions
4. Include in the project's README or docs

### Step 5: Output summary

- Package name and version
- Required environment variables
- How to run (command, Docker, Helm)
- Test results
- Deployment artifacts and locations
- Client configuration for end users

---

## [D] DISCOVER MCP OPPORTUNITIES

### Step 1: Analyze the project's domain

Scan the workspace to understand what the project **does**, not what it's built with:

1. APIs the project exposes (routes, handlers, OpenAPI specs)
2. Domain services and business logic modules
3. Data models and entity relationships
4. README, docs, architecture diagrams

### Step 2: Identify tools

Load [references/tool-design.md](references/tool-design.md). Design high-value tools grouped by category (summaries, analysis, smart queries, domain operations). Note which use database vs API.

### Step 3: Present recommendations

Output a structured report:

1. **Project overview** — what the project does
2. **Server name** — `<project>-mcp-server`
3. **Tool table** with categories, names, descriptions, data sources
4. **Impact** — what the AI could do with these tools that it can't today

### Step 4: Offer next steps

- **Generate** → hand off to [G] with identified tools
- **Explore** a category in more detail
- **Refine** the tool list before generating
