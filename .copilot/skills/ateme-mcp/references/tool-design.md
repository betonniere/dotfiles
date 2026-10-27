# Tool Design Guidelines

## Data access strategy — database first

- If the project has a database, tools should **query it directly** for read operations and data analysis
- Study existing queries in the codebase to understand the schema and common access patterns
- Identify the database(s) used (ClickHouse, Postgres, MySQL, MongoDB, SQLite, etc.) and their connection details (env vars, config files)
- Study the schema: tables, columns, relationships, key queries already in the codebase
- Use the same database driver the project already uses (e.g., `clickhouse-connect`, `pg`, `mysql2`, `database/sql`)
- Use API calls only for write operations that require business logic, validation, or side effects
- A single MCP server can mix both database queries and API calls depending on the tool

## High-value tool categories

Design tools that give the AI real insight and action — not thin 1:1 API wrappers.

| Category | Purpose | Examples |
|----------|---------|----------|
| **Summaries** | Aggregate status, health, or state across multiple entities | `get_system_overview`, `summarize_recent_activity` |
| **Analysis** | Compute, compare, or interpret domain data | `analyze_performance_trends`, `compare_configurations` |
| **Smart queries** | Domain-aware search with meaningful parameters | `find_anomalies`, `get_top_consumers` |
| **Domain operations** | Trigger meaningful business actions | `apply_configuration`, `start_processing_pipeline` |

## Anti-patterns

**Do NOT generate raw CRUD wrappers** (e.g., `get_user_by_id`, `list_items`, `create_record`) — those add no value over the AI reading the API spec directly. Every tool should answer a question or perform an action that requires domain knowledge.

**Do NOT recommend generic/off-the-shelf MCP servers** — skip these entirely:
- Generic infrastructure (Kubernetes, Docker, Terraform)
- CI/CD (GitLab, GitHub Actions)
- Databases (ClickHouse, Postgres, etc.)
- Cloud providers (AWS, GCP, Azure)
- Monitoring (Prometheus, Grafana)
- Git platforms

## Tool naming and schema conventions

- Tool names use `snake_case`
- Descriptions are concise and actionable, max 1024 chars
- Input schemas are flat where possible — avoid deep nesting
- Returns JSON stringified response as text content

## Mapping table format

Present tools to the user in this format before generating:

```
| Tool Name                  | Description                                  | Inputs                        | Data Source |
|----------------------------|----------------------------------------------|-------------------------------|-------------|
| get_system_overview        | Summarize system status across all components | —                             | database    |
| analyze_performance_trends | Analyze performance metrics over a time range | start_date, end_date, metric? | database    |
| compare_configurations     | Diff two configurations side by side          | config_id_a, config_id_b      | database    |
| apply_configuration        | Apply a validated configuration to a target   | config_id, target             | API         |
```
