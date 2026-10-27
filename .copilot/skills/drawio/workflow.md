# Draw.io Diagram Workflow

**Goal:** Generate, export, and open draw.io diagrams from natural-language requests.

---

## CORE PRINCIPLES

- Output native `.drawio` files by default; export only when the user requests a specific format
- Embed diagram XML in exported PNG/SVG/PDF so the file remains editable
- Use `scripts/drawio-cli.sh` for CLI location, export, and open — never hardcode paths

## STEP PROCESSING RULES

1. **IDENTIFY FORMAT**: Parse the user request for an explicit format (png, svg, pdf) or default to `.drawio`
2. **LOAD REFERENCES**: Load `references/xml-reference.md`; optionally load `references/style-reference.md` or `references/mermaid-reference.md` based on task
3. **GENERATE XML**: Build mxGraphModel XML following the rules in SKILL.md and xml-reference
4. **WRITE FILE**: Save to a descriptive, lowercase, hyphen-separated `.drawio` filename
5. **EXPORT** (if requested): Run `scripts/drawio-cli.sh export <input> <format>`, then delete the intermediate `.drawio`
6. **OPEN RESULT**: Run `scripts/drawio-cli.sh open <file>` for platform-aware opening

---

## [C] CREATE DIAGRAM

1. Load `references/xml-reference.md` — follow its reasoning budget rules
2. Determine diagram type from user request (flowchart, sequence, ER, architecture, etc.)
3. Generate draw.io XML in mxGraphModel format with proper structure, unique IDs, and edge geometry
4. Write to `<name>.drawio` in the current working directory
5. If export format requested, run `scripts/drawio-cli.sh export <name>.drawio <format>`
6. Run `scripts/drawio-cli.sh open <result-file>`

## [E] EXPORT EXISTING DIAGRAM

1. Verify the `.drawio` file exists
2. Run `scripts/drawio-cli.sh export <input.drawio> <format> [output]`
3. If CLI not found, keep the `.drawio` file and inform the user
4. On success, open the exported file with `scripts/drawio-cli.sh open`

## [S] STYLE / THEME GUIDANCE

1. Load `references/style-reference.md`
2. Apply requested theme, colors, or shape styles to diagram XML
3. Follow dark-mode rules from `references/xml-reference.md` when applicable

## [M] MERMAID CONVERSION

1. Load `references/mermaid-reference.md`
2. Convert user's Mermaid syntax to draw.io XML, or use the MCP `open_drawio_mermaid` tool if available
3. Save and optionally export the result

---

## Edge Cases

- If draw.io CLI is not installed, keep the `.drawio` file and tell the user to install draw.io Desktop
- Never use `shadow="1"` on `<mxGraphModel>` — it breaks CLI export; set `shadow=1` on individual cell styles instead
- Always include `<mxGeometry relative="1" as="geometry" />` as a child of every edge cell
- Escape `&`, `<`, `>`, `"` in XML content; never use `--` inside XML comments
