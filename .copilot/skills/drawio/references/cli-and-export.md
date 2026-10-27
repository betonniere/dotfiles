# draw.io CLI & Export Reference

## Locating the CLI

Detect the environment, then locate the CLI:

### WSL2

Detected when `/proc/version` contains `microsoft` or `WSL`:

```bash
grep -qi microsoft /proc/version 2>/dev/null && echo "WSL2"
```

Use the Windows draw.io Desktop executable:

```bash
DRAWIO_CMD=`/mnt/c/Program Files/draw.io/draw.io.exe`
# Per-user fallback:
`/mnt/c/Users/$WIN_USER/AppData/Local/Programs/draw.io/draw.io.exe`
```

### macOS

```bash
/Applications/draw.io.app/Contents/MacOS/draw.io
```

### Linux (native)

```bash
drawio   # typically on PATH via snap/apt/flatpak
```

### Windows (native, non-WSL2)

```
"C:\Program Files\draw.io\draw.io.exe"
```

Use `which drawio` (or `where drawio` on Windows) to check PATH first.

## Export command

```bash
drawio -x -f <format> -e -b 10 -o <output> <input.drawio>
```

Key flags:
- `-x` / `--export`: export mode
- `-f` / `--format`: png, svg, pdf, jpg
- `-e` / `--embed-diagram`: embed diagram XML (PNG, SVG, PDF only)
- `-o` / `--output`: output file path
- `-b` / `--border`: border width (default: 0)
- `-t` / `--transparent`: transparent background (PNG only)
- `-s` / `--scale`: scale diagram size
- `--width` / `--height`: fit into dimensions (preserves aspect ratio)
- `-a` / `--all-pages`: export all pages (PDF only)
- `-p` / `--page-index`: select page (1-based)

### Supported export formats

| Format | Embed XML | Notes |
|--------|-----------|-------|
| `png` | Yes (`-e`) | Viewable everywhere, editable in draw.io |
| `svg` | Yes (`-e`) | Scalable, editable in draw.io |
| `pdf` | Yes (`-e`) | Printable, editable in draw.io |
| `jpg` | No | Lossy, no embedded XML support |

## Opening the result

| Environment | Command |
|-------------|---------|
| macOS | `open <file>` |
| Linux (native) | `xdg-open <file>` |
| WSL2 | `cmd.exe /c start "" "$(wslpath -w <file>)"` |
| Windows | `start <file>` |

**WSL2 notes:** `wslpath -w <file>` converts WSL path to Windows path. The empty `""` after `start` prevents filename being treated as window title.

## Troubleshooting

| Problem | Cause | Solution |
|---------|-------|----------|
| CLI not found | Desktop app not installed | Keep `.drawio` file, tell user to install draw.io desktop |
| Empty/corrupt export | Invalid XML (double hyphens in comments, unescaped chars) | Validate XML well-formedness before writing |
| Diagram looks blank | Missing root cells `id="0"` and `id="1"` | Ensure basic mxGraphModel structure is complete |
| Edges not rendering | Self-closing edge mxCell (no child mxGeometry) | Every edge needs `<mxGeometry relative="1" as="geometry" />` |
| File won't open | Incorrect path or missing file association | Print absolute file path for manual open |
