# Ateme Python Workflow

**Goal:** Consistent, testable, maintainable Python code across setup, feature delivery, bug fixing, and refactoring.

---

## CORE PRINCIPLES

- Smallest safe diff for requested behavior
- Match project conventions first; apply reference defaults where absent
- Preserve backward-compatible interfaces unless change explicitly requires a break

## STEP PROCESSING RULES

1. **READ CONTEXT**: Inspect existing package layout, `pyproject.toml`, `Makefile`/`tox.ini`, and entry points
2. **ALIGN STYLE**: Match project conventions first; if absent, apply reference defaults
3. **IMPLEMENT MINIMALLY**: Smallest safe diff for requested behavior
4. **VERIFY**: Run format/lint/type-check/test commands defined by the repo

---

## EXECUTION MENU

The interactive menu is defined in `SKILL.md` and shown before this file is loaded. Proceed directly with the user's selected option below.

---

## STYLE RULES AND ARCHITECTURE GUIDANCE

Load and enforce rules from `references/style-rules.md`.
Load architecture profile from `references/python-service-profile.md`.

If project rules conflict with this skill, project-specific rules win.

---

## [N] NEW PYTHON SERVICE BOOTSTRAP

1. Load `references/style-rules.md` and `references/python-service-profile.md`
2. Ask for: service name, purpose
3. Scaffold directory structure matching the project's existing layout convention
4. Create `pyproject.toml` with build-system, project metadata, and tool configuration matching sibling services
5. Create entry point (`__main__.py` or `main.py`) with minimal bootstrap
6. Create `Makefile` or `tox.ini` with standard targets matching project pattern
7. Create `Dockerfile` matching project's existing Docker pattern
8. Create `tests/conftest.py` with baseline fixtures
9. Run lint and type-check to verify scaffold

---

## [F] DELIVER FEATURE

1. Load `references/style-rules.md`
2. Identify the target module and its existing patterns
3. Add/extend code with proper typing, following existing project patterns
4. Add/update tests covering new behavior
5. Run format, lint, type-check, and test

---

## [B] FIX BUG

1. Load `references/style-rules.md`
2. Reproduce: identify the failing behavior and locate root cause
3. Write a test that captures the bug (red)
4. Apply minimal fix (green)
5. Verify no regressions: run tests
6. Run lint and type-check

---

## [A] AUDIT STYLE

1. Load `references/style-rules.md` and `references/python-service-profile.md`
2. **Run `scripts/python-audit.py`** from the project root to execute the structural audit automatically. Review its output for findings across:
   - Package layout alignment
   - Error handling (custom exceptions, proper propagation)
   - Typing coverage (mypy strictness, untyped code)
   - Test coverage and fixture patterns
   - Linting/formatting configuration
   - Dockerfile best practices
   - Dependency management (pinned vs floating, dev separation)
3. For findings the script cannot detect (code-level patterns, architecture), scan manually
4. Produce a gap report with severity and remediation per finding

---

## [C] CREATE NEW PACKAGE/MODULE

1. Load `references/style-rules.md`
2. Confirm module name, purpose, and placement within existing structure
3. Create module with `__init__.py` exposing public API
4. Add unit tests
5. Update imports at call sites
6. Run lint, type-check, and test

---

## [R] REFACTOR FOR CONSISTENCY

1. Load `references/style-rules.md` and `references/python-service-profile.md`
2. Identify inconsistencies with project conventions
3. Apply changes in logical, reviewable groups:
   - Naming normalization (snake_case, module names)
   - Import ordering
   - Dead code removal
4. Run lint, type-check, and test after each group
5. Report all files touched and rationale

---

## [Q] QUALITY GATE PASS

1. Load `references/style-rules.md`
2. **Run `scripts/python-quality-gate.sh`** from the project root to auto-detect tooling and run all gates.
3. Alternatively, detect project tooling manually from `pyproject.toml`, `tox.ini`, and `Makefile`
4. Fix all auto-fixable issues (formatting, import order)
5. Report remaining manual issues with file and line references
6. Verify coverage meets project threshold

---

## [X] RELIABILITY PASS

1. Load `references/style-rules.md` and `references/python-service-profile.md`
2. Audit:
   - **Shutdown handling:** graceful stop, signal handling, task cleanup
   - **Error propagation:** exceptions caught too broadly, swallowed errors
   - **Async safety:** unawaited coroutines, blocking calls in async context
   - **Resource management:** unclosed connections, missing context managers
3. Apply fixes with minimal surface area
4. Run tests

---

## [D] DRY-RUN SERVICE WIRING CHECK

Simulate a single feature addition and produce a checklist.

Required wiring areas by feature type:

- **API service:** entry point, route/handler, request/response models, storage/data access, configuration, tests
- **Worker/Operator:** entry point, core logic, configuration, client/adapter, tests
- **Shared library:** module boundary, public API in `__init__.py`, unit tests, call-site updates

Mark each as `Present`, `Missing`, or `Needs Update`. Report gaps with file-level remediation.
See `references/dry-run-service-check.md` for an example.

---

## OUTPUT CONTRACT

Every Python response must include:

1. **Style Alignment**: Which existing conventions were reused
2. **Architecture**: Module boundaries and typing impact
3. **Verification**: Checks run and pass/fail status

---

## DONE CRITERIA

- Existing conventions preserved or intentionally evolved with rationale
- Tests added/updated for behavior changes
- Format/lint/type-check/test checks pass
