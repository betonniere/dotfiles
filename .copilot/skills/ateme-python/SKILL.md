---
name: ateme-python
description: >-
  Ateme Python implementation guidance. Use when editing Python files and you need
  common Ateme Python-specific coding conventions. Covers project structure, testing,
  type checking, formatting, linting, and Docker builds. When there are project-specific
  rules, prefer them over this skill.
license: Proprietary
compatibility: Requires Python 3.11+.
metadata:
  applyTo: "**/*.py"
  author: ateme
  version: "2.0"
---

## Reference files

Load on demand based on the task:

| File | Load when |
|------|-----------|
| [style-rules.md](references/style-rules.md) | Any Python implementation — coding conventions, testing, and quality rules |
| [python-service-profile.md](references/python-service-profile.md) | Architecture decisions, project layout, common module roles — these are common patterns; the target project may differ |
| [dry-run-service-check.md](references/dry-run-service-check.md) | Validating service wiring completeness |

## Scripts

Reusable scripts to avoid regenerating logic on each call. Run from the target project root.

| Script | Purpose | Usage |
|--------|---------|-------|
| [python-quality-gate.sh](scripts/python-quality-gate.sh) | Run format, lint, type-check, test gates with Make/tox fallback | `bash <skill>/scripts/python-quality-gate.sh [project_root]` |
| [python-audit.py](scripts/python-audit.py) | Structural audit: layout, config, typing, errors, tests, Dockerfile, deps | `python3 <skill>/scripts/python-audit.py [project_root]` |

**Toolchain detection cascade (quality gate):** For each gate (format, lint, type-check, test), the script checks in order: 1) `Makefile` target → 2) `tox.ini` env → 3) direct tool (ruff, mypy, pytest, etc.). This accommodates project-specific setups: bare `pytest` without tox, custom Makefile wrappers, or project-specific test runners. If none is found, the gate is skipped with a warning.

## Key integration points

- `pyproject.toml` and/or `requirements.txt`: project metadata and dependencies (at module root or repo root)
- `__main__.py` or `main.py`: service entry point — bootstrap and start only
- `tests/` or `test/`: pytest tests with `conftest.py` fixtures
- `Makefile` or `tox.ini`: `format`, `lint`, `mypy` or `type-check`, `test` targets
- `Dockerfile`: multi-stage build (builder + runtime)

## Instructions

1. **Show the menu immediately** — do NOT load any other files first.
2. After the user selects an option, load [workflow.md](workflow.md) and execute the corresponding steps.
3. If the user message already contains an explicit option token (`[N]`, `[F]`, `[B]`, `[A]`, `[C]`, `[R]`, `[Q]`, `[X]`, or `[D]`), skip the menu, load [workflow.md](workflow.md), and run that option directly.
4. Do not treat editor/workspace/system context alone as a skip-menu signal.
5. Load reference files only when the selected workflow step requires them.

### GitHub Copilot (VS Code)

```json
{
  "header": "PythonSkillMenu",
  "allowFreeformInput": false,
  "options": [
    { "label": "[🆕 N] New Python Service Bootstrap", "description": "Scaffold a new service with standard structure" },
    { "label": "[✨ F] Deliver Feature", "description": "Add or extend a feature" },
    { "label": "[🐛 B] Fix Bug", "description": "Diagnose and patch existing runtime or logic issues" },
    { "label": "[🔍 A] Audit Style", "description": "Identify conventions and quality gaps" },
    { "label": "[📦 C] Create New Package/Module", "description": "Add focused module aligned to project boundaries" },
    { "label": "[🔧 R] Refactor for Consistency", "description": "Normalize code and module organization" },
    { "label": "[✅ Q] Quality Gate Pass", "description": "Apply/verify lint, format, type-check, and test expectations" },
    { "label": "[🛡️ X] Reliability Pass", "description": "Improve shutdown, error handling, and async safety" },
    { "label": "[🔬 D] Dry-Run Service Wiring Check", "description": "Simulate feature wiring and validate required files" }
  ]
}
```

### Claude Code

Use AskUserQuestion:

```json
{
  "header": "PythonSkillMenu",
  "allowFreeformInput": true,
  "question": "What would you like to do with your Python service?\n[🆕 N] New Service Bootstrap — Scaffold a new service\n[✨ F] Deliver Feature — Add or extend a feature\n[🐛 B] Fix Bug — Diagnose and patch runtime/logic issues\n[🔍 A] Audit Style — Identify conventions and quality gaps\n[📦 C] Create Module — Add focused module\n[🔧 R] Refactor — Normalize code and organization\n[✅ Q] Quality Gate — Apply/verify lint, format, type-check, test\n[🛡️ X] Reliability Pass — Improve shutdown, error handling, async safety\n[🔬 D] Dry-Run Check — Simulate feature wiring",
  "options": [
    { "label": "[🆕 N] New Python Service Bootstrap", "description": "Scaffold a new service with standard structure" },
    { "label": "[✨ F] Deliver Feature", "description": "Add or extend a feature" },
    { "label": "[🐛 B] Fix Bug", "description": "Diagnose and patch existing runtime or logic issues" },
    { "label": "[🔍 A] Audit Style", "description": "Identify conventions and quality gaps" }
  ],
  "multiSelect": false
}
```

## Boundary

This skill intentionally excludes repository-specific command lines, service paths, framework choices, and validation sequences. Those belong in workspace or project instructions so they remain authoritative for each repo.

## Edge cases

Load and enforce global instruction files (../../copilot-instructions.md, ../../CLAUDE.md) — they apply to every change.
