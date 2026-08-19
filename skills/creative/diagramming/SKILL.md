---
name: diagramming
description: "Create diagrams and visual artifacts — Excalidraw hand-drawn JSON, SVG/HTML architecture diagrams, and throwaway HTML sketch mockups."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [diagrams, excalidraw, architecture, sketch, svg, html, mockups, visualization]
    related_skills: [p5js, manim-video, design-md]
---

# Diagramming

Create diagrams and visual artifacts with three complementary techniques:
- **Excalidraw** for quick, collaborative hand-drawn diagrams
- **Architecture diagrams** for professional dark-themed SVG/HTML tech diagrams
- **Sketch** for throwaway HTML mockups and visual exploration

## Excalidraw Diagrams

Create diagrams by writing standard Excalidraw element JSON and saving as `.excalidraw` files. These files can be drag-and-dropped onto [excalidraw.com](https://excalidraw.com).

### Workflow

1. Write standard Excalidraw element JSON and save with `write_file` to a `.excalidraw` file
2. Optionally upload to excalidraw.com using the bundled script

### Saving

Wrap elements array in the standard `.excalidraw` envelope:

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "hermes-agent",
  "elements": [ ... ],
  "appState": { "viewBackgroundColor": "#ffffff" }
}
```

### Upload for a Shareable Link

```bash
python3 scripts/excalidraw_upload.py ~/diagrams/my_diagram.excalidraw
```
Requires `pip install cryptography`.

### Key Gotchas

- **Container binding** for labeled shapes: shape has `boundElements`, text has `containerId` pointing back
- Never use `"label": {"text": "..."}` — it is not valid Excalidraw and will be silently ignored
- Draw z-order: background → shape → its bound text → its arrows → next shape
- Minimum fontSize: 14; body labels should be ≥16; titles ≥20

### Element Types

| Type | Key properties |
|------|----------------|
| Rectangle | `type`, `id`, `x`, `y`, `width`, `height`, `roundness`, `backgroundColor`, `fillStyle` |
| Ellipse | same, plus `width`/`height` define bounding box |
| Diamond | same pattern |
| Text | `text`, `fontSize`, `fontFamily: 1`, `textAlign`, `verticalAlign`, `originalText`, `autoResize` |
| Arrow | `points`, `endArrowhead`, `strokeStyle` (`"solid"`/`"dashed"`/`"dotted"`), `startBinding`, `endBinding` |

### Arrow Bindings

Use `startBinding` / `endBinding` with `fixedPoint` to snap arrows to shapes.

### Colors

See `references/excalidraw_colors.md` for full palette. Quick fills:
- Light Blue `#a5d8ff` (Primary)
- Light Green `#b2f2bb` (Success)
- Light Orange `#ffd8a8` (Warning/External)
- Light Purple `#d0bfff` (Processing/Special)
- Light Red `#ffc9c9` (Error)
- Light Yellow `#fff3bf` (Notes)
- Light Teal `#c3fae8` (Storage)

### Dark Mode

See `references/excalidraw_dark.md`. Adjust `viewBackgroundColor` and stroke colors.

### Examples
See `references/excalidraw_examples.md` for large-scale patterns.

---

## Architecture Diagrams

Generate professional, dark-themed technical architecture diagrams as standalone HTML files with inline SVG. No rendering libraries needed — write HTML and open it in a browser.

### When to use
- Software system architecture (frontend / backend / database layers)
- Cloud infrastructure (VPC, regions, subnets, managed services)
- Microservice / service-mesh topology
- Database + API map, deployment diagrams

### When NOT to use
Not for physics, chemistry, math, biology, hardware, floor plans, narrative journeys, or animated explainers.

### Design System

Color semantic mapping:

| Component Type | Fill (rgba) | Stroke (Hex) |
| --- | --- | --- |
| Frontend | `rgba(8, 51, 68, 0.4)` | `#22d3ee` (cyan-400) |
| Backend | `rgba(6, 78, 59, 0.4)` | `#34d399` (emerald-400) |
| Database | `rgba(76, 29, 149, 0.4)` | `#a78bfa` (violet-400) |
| AWS/Cloud | `rgba(120, 53, 15, 0.3)` | `#fbbf24` (amber-400) |
| Security | `rgba(136, 19, 55, 0.4)` | `#fb7185` (rose-400) |
| Message Bus | `rgba(251, 146, 60, 0.3)` | `#fb923c` (orange-400) |
| External | `rgba(30, 41, 59, 0.5)` | `#94a3b8` (slate-400) |

Typography: JetBrains Mono via Google Fonts. Background: slate-950 (`#020617`) with 40px grid pattern.

### Output
- Single self-contained `.html` file with inline CSS/SVG
- Save to a user-specified path or default `./[project]-architecture.html`
- Open with `xdg-open` (Linux) or `open` (macOS)

### Template
Load the full HTML template for exact structure:
```
skill_view(name="diagramming", file_path="templates/architecture_template.html")
```

---

## Throwaway HTML Sketch Mockups

When the user wants to compare design directions before committing — generate 2-3 interactive variants as disposable HTML files.

### When NOT to use
- Production components → use `design-md` or build properly
- Polished one-off HTML artifact → `claude-design`
- Locked design → just build it

### Method

```
intake → variants → head-to-head → pick winner
```

1. Intake (if needed): feel, references, core action
2. Produce 2-3 variants at once — each a complete standalone HTML file
3. Each variant takes a **different design stance** (density, emphasis, aesthetic, layout, grounding)
4. Verify variants visually with `browser_vision` before delivering

### Variant Structure

```
sketches/
├── 001-<stance>/
│   ├── index.html  (single self-contained file, inline CSS, realistic fake content)
│   └── README.md   (design stance, key choices, trade-offs, best-for)
```

Each variant must be:
- Self-contained HTML with inline `<style>`
- Realistic content (actual sentences and names, not lorem ipsum)
- Interactive: clickable links, real hovers, at least one state transition
- Named by stance, not by number

### CSS Reset for Fast Starts

```html
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
                 "Helvetica Neue", Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
    color: #1a1a1a; background: #fafafa; line-height: 1.5;
  }
</style>
```

### Interactivity Bar
Minimum: one meaningful state transition, one clickable primary action, one hover affordance.

### Comparison Table

Present variants with a head-to-head table comparing dimensions (density, action visibility, scan-ability, feel) and a brief opinion before deferring to the user.

### Attribution
Sketch workflow adapted from the GSD (Get Shit Done) project — MIT © 2025 Lex Christopherson.

## References

| File | Contents |
|------|----------|
| `references/excalidraw_colors.md` | Full Excalidraw color palette |
| `references/excalidraw_dark.md` | Dark-mode diagram styling |
| `references/excalidraw_examples.md` | Large-scale diagram patterns |
| `templates/architecture_template.html` | Full HTML template for architecture diagrams |

## Pitfalls

1. **Excalidraw label binding** — never use `"label"` on shapes; always use container binding with `containerId`
2. **Excalidraw z-order** — array order equals z-order; emit shape → text → arrows, not all shapes then all texts
3. **Architecture legend** — MUST be placed outside all boundary boxes; calculate lowest Y of all boundaries and place ≥20px below
4. **Sketch naming** — name variants by stance (e.g. "calm-editorial") not by number; numbers for ordering only
5. **Verification** — always `browser_vision` each sketch variant before delivery; catches silent font/load failures
