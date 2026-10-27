# MCP Server Patterns — Common

Patterns shared across all languages (TypeScript, Python, Go).

---

## HTTP client wrapper

Every generated server should include a thin HTTP client that:

1. Prepends the base URL (from env var or OpenAPI `servers[0].url`)
2. Attaches auth headers (from env vars)
3. Sets `Content-Type: application/json` for POST/PUT/PATCH
4. Parses JSON responses
5. Returns meaningful errors (HTTP status + body snippet on failure)

## Auth handler

Map authentication schemes to env vars read at startup. Never hardcode credentials. Use descriptive env var names (e.g., `API_TOKEN`, `DB_PASSWORD`, `SERVICE_API_KEY`).
