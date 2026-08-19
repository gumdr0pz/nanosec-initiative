---
name: powerpoint-ak
description: "Full PowerPoint reference: create, read, edit .pptx decks, slides, notes, templates."
version: 2.0.0
tags: [productivity, presentations, slides, office, pptx]
---

# PowerPoint (legacy support file)

Create, read, edit, and validate .pptx decks, using either an editing workflow or scratch creation with pptxgenjs.

## When to use

Trigger for any task that mentions: decks, slides, presentations, .pptx files, pitch decks, speaker notes, or combining/splitting slide files.

## Prerequisites

- `pip install "markitdown[pptx]" Pillow`
- `npm install -g pptxgenjs`
- LibreOffice (`soffice`) — auto-configured via `scripts/soffice.py` for sandboxed environments
- Poppler (`pdftoppm`) — for PDF-to-image conversion

## Reading

```bash
python -m markitdown deck.pptx
python scripts/thumbnail.py deck.pptx          # visual overview grid
python scripts/office/unpack.py deck.pptx o/  # raw XML
```

## Converting Slides to Images

```bash
python scripts/office/soffice.py --headless --convert-to pdf deck.pptx
pdftoppm -jpeg -r 150 deck.pdf slide         # slide-01.jpg, slide-02.jpg...
pdftoppm -jpeg -r 150 -f N -l N deck.pdf    # single slide N
```

## Creating from a Template (Editing Workflow)

1. Analyze template: `python scripts/thumbnail.py template.pptx`
2. Unpack: `python scripts/office/unpack.py template.pptx unpacked/`
3. Edit slide XML in `unpacked/ppt/slides/slideN.xml`
4. Clean: `python scripts/clean.py unpacked/`
5. Repack: `zip -r new.pptx unpacked/*`
6. Verify: `python scripts/thumbnail.py new.pptx`

## Creating from Scratch (pptxgenjs)

```javascript
const PptxGenJS = require("pptxgenjs");
const pptx = new PptxGenJS();
pptx.layout = "LAYOUT_16x9";

const slide = pptx.addSlide();
slide.addText("Hello World", { x: 0.5, y: 0.5, fontSize: 36, bold: true, color: "363636" });
slide.addImage({ path: "logo.png", x: 5, y: 0.5, w: 1.5, h: 1 });

pptx.writeFile({ fileName: "deck.pptx" });
```

See `references/pptxgenjs.md` for full API documentation, master slide configuration, chart types, and table formatting.

## Design Guidelines

### Color Palettes

| Theme | Primary | Secondary | Accent |
|-------|---------|-----------|--------|
| Midnight Executive | `#1E2761` | `#CADCFC` | `#FFFFFF` |
| Forest & Moss | `#2C5F2D` | `#97BC62` | `#F5F5F5` |
| Warm Terracotta | `#B85042` | `#E7E8D1` | `#A7BEAE` |
| Cherry Bold | `#990011` | `#FCF6F5` | `#2F3C7E` |

### Typography

| Element | Size |
|---------|------|
| Slide title | 36-44pt bold |
| Section header | 20-24pt bold |
| Body text | 14-16pt |
| Captions | 10-12pt muted |

Font pairings: Georgia + Calibri, Arial Black + Arial, Impact + Arial, Palatino + Garamond.

### Layout Rules

- 0.5" minimum margins
- 0.3-0.5" between content blocks
- Every slide needs a visual element — never text-only
- Two-column, icon+text rows, 2x2 grids, half-bleed images
- Large stat callouts (60-72pt with small labels)
- Timeline/process flows with numbered steps
- Icons in colored circles next to headers

### Anti-Patterns (Do NOT Do)

- Never repeat the same layout across all slides
- Never center body text (center titles only)
- Never default to blue — pick colors that match the topic
- Never create text-only slides
- Never use accent lines under titles (hallmark of AI slides)
- Never leave low-contrast text/icons on similar backgrounds
- Mix spacing randomly

## QA (Required)

### Content QA
```bash
python -m markitdown output.pptx | grep -iE "xxxx|lorem|ipsum|this.*(page|slide).*layout"
```
If grep returns results, fix before declaring success.

### Visual QA (Use Subagents)

Convert to images, then delegate:

```
Visually inspect these slides. Assume there ARE issues — find them.
Look for: overlapping elements, text overflow, elements too close (<0.3"),
uneven gaps, insufficient margins (<0.5"), misaligned columns,
low-contrast text/icons, text boxes too narrow, leftover placeholder content.
```

### Verification Loop
1. Generate → convert to images → inspect
2. List issues found
3. Fix
4. Re-verify affected slides
5. Repeat until a full pass reveals no new issues

## Dependencies

| Package | Install | Purpose |
|---------|---------|---------|
| markitdown[pptx] | `pip install "markitdown[pptx]"` | Text extraction |
| Pillow | `pip install Pillow` | Thumbnail grids |
| pptxgenjs | `npm install -g pptxgenjs` | Create from scratch |
| LibreOffice (`soffice`) | `apt/brew install libreoffice` | PDF conversion |
| Poppler (`pdftoppm`) | `apt/brew install poppler` | PDF → images |

For `soffice` auto-configuration on systems without it, use `scripts/soffice.py` which handles environment detection and fallback paths.
