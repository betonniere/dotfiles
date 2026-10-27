# Ateme Python Style Rules

Use these defaults unless the target project has explicit conventions. Project-specific rules override this file.

## 0) Baseline

- Python 3.11+ with type annotations
- `setuptools` build system with `pyproject.toml`
- `pyproject.toml` and/or `requirements.txt` at each module root (or repo root as fallback)
- Linting via project tool (`pylint` or `ruff`)
- Formatting via project tool (`black` + `isort`, or `ruff format`)
- Type checking via `mypy`
- Testing via `pytest` with coverage enforcement

### Decision Order

1. Reuse existing project patterns.
2. Keep module boundaries aligned with existing dependency direction.
3. Prefer standard library + approved project dependencies.
4. Only then introduce new abstractions.

## 1) Python Authoring Rules

- Always use f-string formatted strings for interpolation.
- Write google style docstrings for functions and methods that explain purpose, parameters, and return values.
- Keep imports at the top of the file. Do not add imports inside functions unless there is a strong technical reason.
- Prefer precise type hints. Avoid `Any` when a narrower type can be stated.
- Prefer direct attribute access with proper typing over `getattr`-based access.
- Prefer explicit variable names over shortened forms when the full name improves readability.
- Keep code comments in English.

## 2) Package and File Organization

- Keep modules cohesive, with one primary responsibility.
- Separate adapters (HTTP clients, DB access) from core business logic.
- Entry points should only bootstrap and start — no business logic.
- Avoid circular imports; move shared contracts to lower-level modules.
- Use `__init__.py` to define public API of a package.

## 3) Error and Logging Conventions

- Define custom exception classes for domain-specific errors.
- Propagate errors with context — don't swallow exceptions silently.
- Log at appropriate levels: DEBUG for trace, INFO for operations, WARNING for recoverable issues, ERROR for failures, EXCEPTION to log exception stack.
- Never log and re-raise the same error without adding context.

## 4) Configuration and Environment

- Keep configuration centralized (dedicated settings module or config file).
- Validate required configuration early at startup with actionable error messages.
- Never hardcode secrets or connection strings — use environment variables.

## 5) Testing Rules

- Write unit tests against expected behavior, not implementation details.
- Prefer parametrized tests when the test perimeter stays the same.
- Name test functions so the expected behavior is clear from the function name.
- Add an assertion message that explains why the assertion must succeed.
- When a test contains multiple action phases, comment the blocks rather than each individual line.
- Use `conftest.py` fixtures for shared test setup.
- Use `pytest-mock` (`mocker` fixture) or `monkeypatch` for mocking.
- Keep tests focused: clear arrange/act/assert phases.
- Use `pytest-asyncio` for async test functions when the project uses async.

## 6) Quality Commands

- Formatting: run `make format` or the project-specific command, or fall back to `ruff format .`
- Linting: run `make lint` or the project-specific command, or fall back to `ruff check .`
- Type checking: run `make mypy` or the project-specific command, or fall back to `mypy . --explicit-package-bases`
- Unit tests: run `make test` or the project-specific command, or fall back to `pytest`. Prefer `--no-cov` for fast local runs.
- Fix all auto-fixable issues before manual review.
- Any `# noqa` or `# type: ignore` requires concise rationale.

## 7) Docker

- Multi-stage builds: builder stage for dependencies, slim/distroless runtime stage.
- Pin base image version.
- Run as non-root user in production.

## 8) Agentic AI Output Quality

- Prefer smallest responsible diff.
- Preserve existing naming and structure conventions.
- Add comments only when logic is non-obvious.
- Report files touched and why.
- State residual risk when checks are skipped or blocked.

## 9) Anti-Patterns to Block

- Fat entry points containing business logic
- Bare `except:` or `except Exception:` without re-raise or logging
- Mutable default arguments in function signatures
- Global mutable state without clear ownership
- Blocking calls (`time.sleep`, sync HTTP) inside async functions
- Hardcoded configuration values that should be environment-driven
- Tests that depend on execution order or external network access
