# Dry-Run Service Wiring Check

Use this checklist before marking a feature task complete. Walk through each row and verify nothing is missing.

## Checklist Template

| # | Area | Status |
|---|------|--------|
| 1 | API contract — route/schema definition updated | ☐ |
| 2 | Domain model — new or updated data structures | ☐ |
| 3 | Handler/controller — endpoint or business logic implementation | ☐ |
| 4 | Data access — storage/query layer (if DB interaction needed) | ☐ |
| 5 | Configuration — new settings or env vars (if needed) | ☐ |
| 6 | Tests — unit tests covering happy path and error cases | ☐ |
| 7 | Fixtures — shared test setup in `conftest.py` (if needed) | ☐ |
| 8 | Dependencies — `pyproject.toml` / `requirements.txt` (if needed) | ☐ |
| 9 | Quality gates — format, lint, type-check, and test all pass | ☐ |
| 10 | Documentation — README or API docs updated | ☐ |

## Remediation

Implement the missing items, then run the project's format, lint, type-check, and test commands before marking complete.
