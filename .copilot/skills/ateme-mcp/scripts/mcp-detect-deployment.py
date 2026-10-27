#!/usr/bin/env python3
"""mcp-detect-deployment.py — Detect deployment model for an MCP server project.

Scans for Docker, Helm, and CI configuration to determine deployment strategy.
Usage: mcp-detect-deployment.py [project_root]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
BOLD = "\033[1m"
CYAN = "\033[0;36m"
GREEN = "\033[0;32m"
YELLOW = "\033[1;33m"
RESET = "\033[0m"

findings: list[tuple[str, str, str]] = []  # (category, detail, files)


def check_file(path: Path) -> bool:
    return path.exists() and path.is_file()


def glob_any(*patterns: str) -> list[Path]:
    matched: list[Path] = []
    for pat in patterns:
        matched.extend(ROOT.rglob(pat))
    return matched


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


# ─── Docker ─────────────────────────────────────────────────────────────────

dockerfiles = glob_any("Dockerfile", "Dockerfile.*", "*.dockerfile")
compose_files = glob_any("docker-compose*.yml", "docker-compose*.yaml",
                         "compose*.yml", "compose*.yaml")

if dockerfiles:
    names = ", ".join(str(f.relative_to(ROOT)) for f in dockerfiles[:3])
    findings.append(("Docker", "Dockerfile found", names))
    # Check for multi-stage
    for df in dockerfiles:
        content = read(df)
        stages = re.findall(r"^FROM\s+", content, re.MULTILINE)
        if len(stages) > 1:
            findings.append(("Docker", f"Multi-stage build ({len(stages)} stages)",
                             str(df.relative_to(ROOT))))

if compose_files:
    names = ", ".join(str(f.relative_to(ROOT)) for f in compose_files[:3])
    findings.append(("Docker Compose", "Compose file found", names))

# ─── Helm ───────────────────────────────────────────────────────────────────

chart_yaml = glob_any("Chart.yaml", "Chart.yml")
helm_values = glob_any("values.yaml", "values.yml")
helm_templates = glob_any("templates/*.yaml", "templates/*.yml")

if chart_yaml:
    names = ", ".join(str(f.relative_to(ROOT)) for f in chart_yaml[:3])
    findings.append(("Helm", "Chart.yaml found", names))
    for cy in chart_yaml:
        content = read(cy)
        ver = re.search(r"version:\s*(.+)", content)
        if ver:
            findings.append(("Helm", f"Chart version: {ver.group(1).strip()}",
                             str(cy.relative_to(ROOT))))

if helm_templates:
    findings.append(("Helm", f"{len(helm_templates)} template file(s)", "templates/"))

# ─── CI/CD ──────────────────────────────────────────────────────────────────

gitlab_ci = ROOT / ".gitlab-ci.yml"
github_ci = glob_any(".github/workflows/*.yml", ".github/workflows/*.yaml")

if check_file(gitlab_ci):
    content = read(gitlab_ci)
    findings.append(("CI", "GitLab CI detected", ".gitlab-ci.yml"))
    if re.search(r"docker\s+build|kaniko|buildah", content):
        findings.append(("CI", "Container build stage found", ".gitlab-ci.yml"))
    if re.search(r"helm\s+(upgrade|install|push)", content):
        findings.append(("CI", "Helm deploy stage found", ".gitlab-ci.yml"))

if github_ci:
    names = ", ".join(str(f.relative_to(ROOT)) for f in github_ci[:3])
    findings.append(("CI", "GitHub Actions detected", names))

# ─── Kubernetes (raw manifests) ─────────────────────────────────────────────

k8s_files = glob_any("k8s/*.yaml", "k8s/*.yml", "deploy/*.yaml", "deploy/*.yml",
                      "kubernetes/*.yaml", "kubernetes/*.yml")
for kf in k8s_files[:5]:
    content = read(kf)
    if "kind:" in content:
        kind = re.search(r"kind:\s*(\w+)", content)
        if kind:
            findings.append(("Kubernetes", f"{kind.group(1)} manifest",
                             str(kf.relative_to(ROOT))))

# ─── Makefile targets ───────────────────────────────────────────────────────

makefile = ROOT / "Makefile"
if check_file(makefile):
    content = read(makefile)
    deploy_targets = re.findall(r"^(deploy|release|push|publish|docker[-_]build|helm[-_]push)[:\s]",
                                 content, re.MULTILINE)
    if deploy_targets:
        findings.append(("Makefile", f"Deploy targets: {', '.join(deploy_targets)}", "Makefile"))

# ─── Output ─────────────────────────────────────────────────────────────────

print()
print(f"{BOLD}{CYAN}Deployment Model Detection{RESET}")
print("════════════════════════")
print()

if not findings:
    print(f"{YELLOW}No deployment configuration detected.{RESET}")
    print("Recommendation: Start with stdio transport for local use,")
    print("then add Dockerfile + Helm chart when deploying to cluster.")
    sys.exit(0)

print("| Category | Detail | File(s) |")
print("|----------|--------|---------|")
for cat, detail, files in findings:
    print(f"| {cat} | {detail} | {files} |")

# Determine deployment model
models: list[str] = []
cats = {f[0] for f in findings}
if "Helm" in cats:
    models.append("Helm chart deployment")
if "Docker" in cats and "Helm" not in cats:
    models.append("Docker-only deployment")
if "Docker Compose" in cats:
    models.append("Docker Compose (dev/local)")
if "Kubernetes" in cats and "Helm" not in cats:
    models.append("Raw Kubernetes manifests")

print()
print(f"{BOLD}Detected model:{RESET} {', '.join(models) if models else 'stdio-only (no container config)'}")
print(f"{GREEN}Use this info for deployment reference (see references/deployment.md).{RESET}")
