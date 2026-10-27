# Python Service Profile

Use this profile to map implementation tasks to common patterns observed across Ateme Python projects. The target project may differ — always prefer its actual conventions over these defaults.

## Common Module Roles

| Module/Folder | Role |
|---|---|
| `__main__.py` or `main.py` | Entry point — bootstrap and start, no business logic |
| `core.py` or main service class | Service lifecycle — init, start, shutdown |
| Configuration module | Settings — environment-based, CLI args, or config file |
| API routes / handlers | HTTP endpoint definitions |
| `types/` or `models/` | Domain models and data transfer objects |
| `dao/` or `storage/` | Data access layer |
| `exceptions.py` | Custom exception hierarchy |
| `utils.py` | Shared utility functions |
| `tests/` or `test/` | pytest tests with `conftest.py` fixtures |
| `tests/data/` or `test/data/` | Test data and fixture files |

## Build and Tooling

Projects use `Makefile` and/or `tox.ini` as task runners with these common targets:

- **format**: auto-format code
- **lint**: static analysis
- **mypy** or **type-check**: type checking
- **test** or **tests**: pytest with coverage
- **deps**: compile/freeze dependencies
- **install-dev**: editable install with dev dependencies

Detect the project's tooling from `pyproject.toml`, `Makefile`, and `tox.ini`. Use whatever the project defines; fall back to `ruff`, `mypy`, and `pytest` when no project tooling exists.

## Virtual Environment

Each service typically has its own venv. Activate it before running any Python command. Populate from `pyproject.toml` or `requirements.txt` at the service root.

## Runtime Patterns

- Centralized process lifecycle: startup, run, shutdown
- Graceful shutdown on `SIGTERM`/`SIGINT`
- Async I/O for network-bound operations
- Health/readiness endpoints for Kubernetes probes

## Docker Build Pattern

- Multi-stage: builder installs dependencies, runtime stage copies the result
- Base images are pulled from the Ateme Nexus registry (`nexus-rennes.ateme.net:10443`)
- Builder base: `PYTHON_COMPILER_IMAGE` (e.g., `environment/python-compiler:<version>`)
- Runtime base: `PYTHON_DISTROLESS_BASE_IMAGE` (distroless) or `environment/base-image:<version>`
- Images are passed as `ARG` — never hardcode the full image reference in `FROM`
- Non-root user in production (UID 2000 convention)
- Pinned base image versions

## Decision Guide

When adding code:

1. Extend existing module if responsibility matches.
2. Create new module only if cohesion is improved.
3. Add configuration parameters only when runtime behavior needs configurability.
4. Update tests and tooling as part of the same change.
5. Update doc in README if available
