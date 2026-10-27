# MCP Server Patterns — Python

**SDK**: `mcp` (FastMCP high-level API)
**Schema**: Python type hints + Pydantic
**Transport**: stdio (default) or streamable-http

---

## Project structure

```
<name>-mcp-server/
├── pyproject.toml
├── src/
│   └── <name>_mcp_server/
│       ├── __init__.py
│       ├── __main__.py   # Entry: `python -m <name>_mcp_server`
│       ├── server.py     # FastMCP instance + tool registration
│       ├── config.py     # Base URL, env vars
│       ├── client.py     # HTTP client (httpx)
│       ├── auth.py       # Auth header construction
│       └── tools/
│           ├── __init__.py
│           └── <tag>.py  # One file per OpenAPI tag
└── README.md
```

## Minimal server

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("<project>-mcp-server")


@mcp.tool()
def get_system_overview() -> str:
    """Aggregate system status across all components."""
    result = db.execute("SELECT ...")
    return json.dumps(result)


if __name__ == "__main__":
    mcp.run()
```

## Async tool with context

```python
from mcp.server.fastmcp import Context, FastMCP
from mcp.server.session import ServerSession

mcp = FastMCP("<project>-mcp-server")


@mcp.tool()
async def search_items(query: str, ctx: Context[ServerSession, None]) -> str:
    """Search items with progress reporting."""
    await ctx.info(f"Searching for: {query}")
    import httpx
    async with httpx.AsyncClient() as client:
        res = await client.get(
            f"{BASE_URL}/items/search",
            params={"q": query},
            headers=get_auth_headers(),
        )
        res.raise_for_status()
        return res.text
```

## pyproject.toml essentials

```toml
[project]
name = "<project>-mcp-server"
version = "1.0.0"
requires-python = ">=3.11"
dependencies = [
    "mcp[cli]>=1.0.0",
    "httpx>=0.27.0",
]

[project.scripts]
"<project>-mcp-server" = "<name>_mcp_server:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```
