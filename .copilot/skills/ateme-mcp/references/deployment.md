# Deployment Integration

The MCP server **must integrate with the project's existing deployment workflow** — it is not a standalone artifact.

## Step 1: Detect the project's deployment model

Scan for:
- `Dockerfile`, `docker-compose.yml` → containerized deployment
- Helm charts (`Chart.yaml`, `values.yaml`) → Kubernetes / microservices
- CI/CD pipelines (`.gitlab-ci.yml`, `.github/workflows/`) → automated build & deploy
- Makefile, Taskfile, or scripts in `scripts/` or `deploy/`
- Monorepo structure (e.g., `services/`, `apps/`, `packages/`)

## Step 2: Mirror the project's patterns

The MCP server should look like any other service in the project:

- **Microservices / Kubernetes**: add a `Dockerfile`, Helm chart (or values override), and service manifest matching the project's conventions (base images, labels, resource limits, health probes)
- **Docker Compose**: add a service entry in the existing `docker-compose.yml` (or a dedicated override file)
- **CI/CD pipeline**: add build, test, and deploy stages following the project's pipeline structure — same runners, same registries, same deploy targets
- **Monorepo**: place the MCP server under the same directory convention as other services (e.g., `services/<project>-mcp-server/`)

## Step 3: Reuse project infrastructure

- Same base Docker image and build stages
- Same container registry and tagging strategy
- Same secrets management (Vault, K8s secrets, CI variables)
- Same network/namespace for accessing databases and internal APIs
- Same health check and readiness probe patterns

## Step 4: Present the deployment plan

Always present the deployment plan to the user before generating any deployment files:

- Detected deployment model
- Files to create or modify
- How the MCP server fits into the existing structure
