<!-- rtk-instructions v2 -->
# RTK — Token-Optimized CLI

**rtk** is a CLI proxy that filters and compresses command outputs, saving 60-90% tokens.

## Rule

Always prefix shell commands with `rtk`:

```bash
# Instead of:              Use:
git status                 rtk git status
git log -10                rtk git log -10
cargo test                 rtk cargo test
docker ps                  rtk docker ps
kubectl get pods           rtk kubectl pods
```

## Meta commands (use directly)

```bash
rtk gain              # Token savings dashboard
rtk gain --history    # Per-command savings history
rtk discover          # Find missed rtk opportunities
rtk proxy <cmd>       # Run raw (no filtering) but track usage
```
<!-- /rtk-instructions -->

<!-- codegraph-instructions -->
## CodeGraph

This project has a CodeGraph MCP server configured. You must use `codegraph_*` tools instead of grep/read for structural code questions (symbol lookup, call graphs, impact analysis, tracing flows).

- Use `codegraph_context` as the first call for most questions
- Use `codegraph_trace` for flow/path questions (one call returns the whole path)
- Use `codegraph_search` instead of grep when looking up a symbol by name
- Use `codegraph_explore` instead of looping `codegraph_node` over many symbols
- If `.codegraph/` doesn't exist, ask the user to run `codegraph init -i`

## clang-format

Si un fichier `.clang-format` existe à la racine du projet, exécute `clang-format -i` sur chaque fichier C/C++ (.c, .cc, .cpp, .h, .hpp) que tu crées ou modifies, avant de terminer la tâche.
