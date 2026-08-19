---
name: document-generation
description: "Generate PDF and DOCX documents from markdown, intel assessments, or structured data. Includes card-deck PDF format, dark-theme rendering, PyMuPDF rasterization for Telegram delivery, and python-docx generation."
version: 1.0.0
author: Aura (agent)
metadata:
  hermes:
    tags: [pdf, docx, reportlab, python-docx, pymupdf, telegram, document, card-deck]
    related_skills: [loop-engineering, productivity-tools]
---

# document-generation

## Description

Generate polished PDF and DOCX documents from markdown sources, intel assessments, or structured data. Two output formats: standard documents (reports, profiles) and card-deck PDFs (pitch materials, comparison sheets). All work runs on system Python (`/usr/bin/python3`) which has reportlab, python-docx, PyMuPDF, and Pillow installed.

## CRITICAL DELIVERY RULE — Telegram First

**The user CANNOT view PDF or DOCX files sent via `MEDIA:` in Telegram.** They will ask repeatedly "I can't see it" / "Where is it?" if you only send the file. This caused 4+ repeated requests in a single session.

**Mandatory delivery sequence:**
1. Rasterize PDF to PNG at 150–200 DPI using PyMuPDF
2. Send each page as a photo via `send_message` with `MEDIA:/path.png`
3. THEN attach the source PDF/DOCX as a secondary file

```python
import pymupdf
doc = pymupdf.open("output.pdf")
for i in range(doc.page_count):
    pix = doc[i].get_pixmap(dpi=150)  # 150 for speed, 200 for quality
    pix.save(f"output-page{i+1}.png")
doc.close()
```

Send PNGs first, file second. No exceptions.

## Interpreter

ALL document work uses `/usr/bin/python3` (system Python), NOT the Hermes venv. The Hermes venv lacks reportlab and python-docx. System Python has them via `--break-system-packages`.

## PDF Generation — reportlab

### Standard Document (reports, profiles)
- Use `SimpleDocTemplate` with A4, 20mm margins
- Parse markdown: H1/H2/H3 → heading styles, `|table|` → `Table`, `- bullet` → bulleted paragraphs, `---` → `HRFlowable`
- Inline bold: `re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)` after `html.escape()`
- Shaded table rows: `("ROWBACKGROUNDS", (0,1), (-1,-1), [white, HexColor("#f7f8fa")])`

### Card-Deck PDF (pitch materials, comparisons)
- Dark theme: BG `#0d1117`, cards `#161b22`, borders `#30363d`
- Custom `Card` Flowable class wraps content with rounded corners + colored accent bar
- Use `BaseDocTemplate` with `PageTemplate` for cover page + content pages
- Cover page drawn via `onPage` callback (full-bleed background, title, stats)
- Content pages: `Frame` with dark background drawn via `onPage`

See `templates/card-deck-pdf-template.py` for the full reusable pattern.

### reportlab Pitfalls (hit this session)

| Pitfall | Fix |
|---------|-----|
| `from reportlab.platypus.doctemplates import ...` → ModuleNotFoundError | Use `from reportlab.platypus import PageTemplate, BaseDocTemplate, Frame` |
| `from reportlab.lib.frames import Frame` → ModuleNotFoundError | Use `from reportlab.platypus import Frame` |
| `run.font.color = RGBColor(...)` → AttributeError | Use `run.font.color.rgb = RGBColor(...)` — Font.color has no setter |
| Table column widths go negative → ValueError | Calculate inner width as `CW - 2*padding` then distribute by ratio. Never subtract padding twice. |
| `bl([...])` passed as list inside list → AttributeError | Unpack with `*bl([...])` when passing to another list of flowables |
| CoverPage Flowable too large for frame | Use `PageTemplate` with full-page `Frame(0,0,PW,PH)` for cover, separate template for content |

## DOCX Generation — python-docx

### Standard Document
- `from docx import Document` — already installed on system Python
- `doc.styles["Normal"]` → set base font (Calibri 10.5pt)
- Markdown bold: split on `**...**` pattern, add runs with `.bold = True`
- Tables: `doc.add_table(rows=1, cols=n)`, style `"Table Grid"`, set cell background via XML (`w:shd` element)
- Horizontal rule: insert `w:pBdr` with `w:bottom` element via OxmlElement

### python-docx Pitfalls

| Pitfall | Fix |
|---------|-----|
| `run.font.color = RGBColor(...)` → AttributeError | Use `run.font.color.rgb = RGBColor(...)` — same pattern as reportlab |
| Cell background not obvious API | Use `set_cell_bg()` helper that injects `w:shd` OxmlElement into `tcPr` |

## PyMuPDF — PDF Rasterization & Text Extraction

```python
import pymupdf  # NOT 'fitz' — fitz is deprecated alias

# Rasterize
doc = pymupdf.open("file.pdf")
for i in range(doc.page_count):
    pix = doc[i].get_pixmap(dpi=150)
    pix.save(f"page{i+1}.png")

# Extract text
for page in doc:
    print(page.get_text())
```

### PyMuPDF Pitfalls
| Pitfall | Fix |
|---------|-----|
| `import fitz` → deprecation warning | Use `import pymupdf` |
| Not in Hermes venv | Run via `/usr/bin/python3` or install with `--break-system-packages` |
| `execute_code` sandbox → `ModuleNotFoundError: No module named 'pymupdf'` | The execute_code sandbox uses a separate Python without pymupdf. Write the script with `write_file` then run it via `terminal` with `/usr/bin/python3 /tmp/script.py`. Never call pymupdf/reportlab/python-docx from execute_code. |
| `datetime.utcnow()` → deprecation | Use `datetime.now(timezone.utc)` |

## Resources

- `templates/card-deck-pdf-template.py` — Full dark-theme card-deck PDF generator with Card flowable, comparison tables, cover page, multi-template layout. Reproduce with modifications.
- `references/reportlab-docx-pitfalls.md` — Comprehensive pitfall reference for reportlab and python-docx, with import paths, attribute setter patterns, and table width calculations.
- `scripts/pdf-to-png.py` — Statically re-runnable rasterization script. Takes PDF path + DPI, outputs PNGs.
- `references/short-form-prose-compression.md` — Content-shaping craft for abstracts / talk summaries / BLUF briefs under word caps. The iterative-compression workflow (cut redundancy not content, preserve insight + honesty line, text-before-PDF). Read this BEFORE drafting any short-form prose deliverable, not just the rendering.
