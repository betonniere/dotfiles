---
name: drawio
applyTo: "**/*.drawio"
description: Always use when user asks to create, generate, draw, or design a diagram, flowchart, architecture diagram, ER diagram, sequence diagram, class diagram, network diagram, mockup, wireframe, or UI sketch, or mentions draw.io, drawio, drawoi, .drawio files, or diagram export to PNG/SVG/PDF.
---

# Draw.io Diagram Skill

Generate draw.io diagrams as native `.drawio` files. Optionally export to PNG, SVG, or PDF with embedded diagram XML (so the exported file remains editable in draw.io).

## Reference files

Load on demand based on task:

| File | When to load |
|------|-------------|
| [xml-reference.md](references/xml-reference.md) | Any diagram — XML structure, edges, containers, layers, tags, metadata, dark mode |
| [style-reference.md](references/style-reference.md) | Shape types, style properties, edge styles, perimeters, color palettes, HTML labels |
| [mermaid-reference.md](references/mermaid-reference.md) | Mermaid diagram syntax for all 26 diagram types (used with the MCP tool server) |
| [cli-and-export.md](references/cli-and-export.md) | CLI location, export commands, opening files, troubleshooting |

## Scripts

Reusable scripts to avoid regenerating logic on each call.

| Script | Purpose | Usage |
|--------|---------|-------|
| [drawio-cli.sh](scripts/drawio-cli.sh) | Locate CLI, export diagrams, open results (cross-platform) | `bash <skill>/scripts/drawio-cli.sh locate\|export\|open` |

Use `drawio-cli.sh locate` instead of manually searching for the CLI path. Use `drawio-cli.sh export <input> <format> [output]` instead of constructing the export command. Use `drawio-cli.sh open <file>` for platform-aware file opening.

## How to create a diagram

1. **Load `references/xml-reference.md`** — follow its reasoning budget rules.
2. **Generate draw.io XML** in mxGraphModel format.
3. **Write the XML** to a `.drawio` file in the current working directory.
4. **If export requested** (png, svg, pdf): **run `scripts/drawio-cli.sh export <input.drawio> <format>`** to locate the CLI and export with embedded diagram XML, then delete the source `.drawio` file. If CLI not found, keep the `.drawio` file and tell the user.
5. **Open the result** — **run `scripts/drawio-cli.sh open <file>`** for platform-aware opening. If open command fails, print the file path.

## Choosing the output format

Check the user's request for a format preference:

- `/drawio create a flowchart` → `flowchart.drawio`
- `/drawio png flowchart for login` → `login-flow.drawio.png`
- `/drawio svg: ER diagram` → `er-diagram.drawio.svg`

If no format mentioned, write the `.drawio` file and open it.

## File naming

- Descriptive, lowercase, hyphen-separated: `login-flow`, `database-schema`
- Export uses double extensions: `name.drawio.png` (signals embedded XML)
- After successful export, delete the intermediate `.drawio` file

## XML essentials

Every diagram must have this structure:

```xml
<mxGraphModel adaptiveColors="auto">
  <root>
    <mxCell id="0"/>
    <mxCell id="1" parent="0"/>
    <!-- Diagram cells go here with parent="1" -->
  </root>
</mxGraphModel>
```

**CRITICAL rules:**
- Every edge must have `<mxGeometry relative="1" as="geometry" />` as a child — no self-closing edge cells.
- Never use double hyphens (`--`) inside XML comments.
- Escape special characters: `&amp;`, `&lt;`, `&gt;`, `&quot;`
- Use unique `id` values for each `mxCell`
- Edge labels: do NOT wrap in HTML to reduce font size — default 11px is already smaller than vertices.

See `references/xml-reference.md` for full edge routing, containers, dark mode, and grid rules.

## Edge cases

Load and enforce global instruction files (../../copilot-instructions.md, ../../CLAUDE.md) — they apply to every change.
