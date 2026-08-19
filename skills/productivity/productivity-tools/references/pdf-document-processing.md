# PDF & Document Processing — Reference

Session-derived patterns for markdown-to-PDF conversion with reportlab and PDF rasterization with PyMuPDF.

## Environment notes (this host)

- System Python: `/usr/bin/python3` (3.11+) — has `reportlab` and `Pillow` pre-installed at system level
- PEP 668 enforced: use `--break-system-packages` for system-level installs, or create a venv
- `pypdf` + `reportlab` live on system Python, NOT the Hermes venv — run doc/PDF work with `/usr/bin/python3`
- Poppler (`pdftoppm`, `pdftotext`) NOT installed — use PyMuPDF for rasterization instead
- PyMuPDF install: `/usr/bin/python3 -m pip install --break-system-packages PyMuPDF`

## Markdown → PDF with reportlab (full script pattern)

The script below handles:
- Centered title block (title, name, role, organisation, confidential marker)
- H1/H2/H3 headers with distinct styles
- Justified body paragraphs
- Bullet lists with `bulletText="•"`
- **Pipe-delimited markdown tables** → styled reportlab `Table` flowables (dark header, alternating rows, `Paragraph` cell wrappers for inline bold)
- Horizontal rules via `HRFlowable`
- Inline `**bold**` → `<b>` conversion with HTML escaping

### Key techniques

1. **Table parsing**: Detect lines starting with `|`, split on `|`, strip. Skip separator rows where all cells match `^[-:]+$`. First data row becomes header; rest become body rows.
2. **Paragraph cell wrappers**: Wrap every cell content in `Paragraph(md_inline(cell), cell_style)` so `**bold**` renders inside table cells. Using raw strings loses inline formatting.
3. **Table styling**: `TableStyle` with `BACKGROUND` for header row, `ROWBACKGROUNDS` for alternating body rows, `INNERGRID` for thin borders, `BOX` for outer border.
4. **Column widths**: Set explicit `colWidths` summing to page width minus margins (e.g., 170mm for A4 with 20mm margins). Different tables may need different width distributions — detect by column count.
5. **Flush pattern**: Use a line-by-line state machine with `flush_table()` and `flush_para()` to handle interleaved tables, paragraphs, and headers correctly.

### Script template

See `templates/md-to-pdf.py` for the full copy-paste-ready script. Key structure:

```python
#!/usr/bin/env python3
import re, html
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)

# --- Color palette ---
DARK   = HexColor("#1a1a2e")
ACCENT = HexColor("#16213e")
RULE   = HexColor("#0f3460")
MUTED  = HexColor("#495057")
HDRBG  = HexColor("#16213e")

# --- Styles (sample) ---
sName = ParagraphStyle("NameX", parent=styles["Title"],
    fontName="Helvetica-Bold", fontSize=22, textColor=DARK,
    alignment=TA_CENTER, spaceAfter=2, leading=26)
sCell = ParagraphStyle("CellX", parent=styles["Normal"],
    fontName="Helvetica", fontSize=8.5, textColor=black, leading=11)
sCellHdr = ParagraphStyle("CellHdrX", parent=sCell,
    fontName="Helvetica-Bold", textColor=white)

# --- Inline markdown converter ---
def md_inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    return text

# --- Table builder ---
def make_table(header, rows, col_widths):
    data = [[Paragraph(md_inline(c), sCellHdr) for c in header]]
    for r in rows:
        data.append([Paragraph(md_inline(c), sCell) for c in r])
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), HDRBG),
        ("TEXTCOLOR",   (0,0), (-1,0), white),
        ("VALIGN",      (0,0), (-1,-1), "TOP"),
        ("INNERGRID",   (0,0), (-1,-1), 0.4, HexColor("#cccccc")),
        ("BOX",         (0,0), (-1,-1), 0.6, MUTED),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [white, HexColor("#f7f8fa")]),
        ("TOPPADDING",    (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",  (0,0), (-1,-1), 4),
        ("LEFTPADDING",   (0,0), (-1,-1), 6),
        ("RIGHTPADDING",  (0,0), (-1,-1), 6),
    ]))
    return t

# --- Line-by-line parser with flush_table / flush_para state machine ---
# Detects: # / ## / ### headers, | table rows, - bullets, --- horizontal rules,
#           blank lines, and regular paragraph text (buffered across line breaks)
```

## PDF → PNG rasterization (PyMuPDF)

Use when:
- `pdftoppm` (Poppler) is not installed
- PDFs sent via Telegram `MEDIA:` don't render for the user — rasterize to images and send as photos
- Visual QA of generated PDFs

```python
import pymupdf  # pip install --break-system-packages PyMuPDF
doc = pymupdf.open("file.pdf")
for i, page in enumerate(doc):
    pix = page.get_pixmap(dpi=200)  # 200 DPI = crisp on mobile
    pix.save(f"page{i+1}.png")
    print(f"page{i+1}.png: {pix.width}x{pix.height}")
doc.close()
```

200 DPI produces ~1654×2339 px for A4 — renders crisply as Telegram photos. Send each page:
```
send_message(message="MEDIA:/path/to/page1.png", target="telegram")
```

## Telegram delivery decision tree

| Situation | Action |
|-----------|--------|
| Delivering ANY document to Telegram | **ALWAYS rasterize to PNG first** — don't send the file and wait for "can't see it" |
| PDF not visible / user reports "can't see file" | Rasterize to PNG at 200 DPI via PyMuPDF, send each page as photo via `MEDIA:page.png` |
| DOCX not visible in Telegram | Same fix — Telegram does not preview .docx inline. Rasterize equivalent PDF to PNG |
| Multi-page document, user wants the file | Send both: PNG pages (immediate view) + PDF attachment (downloadable copy) |

**Key lesson:** On this user's Telegram, PDF and DOCX files sent via `MEDIA:` frequently don't render inline. Default to rasterizing and sending page images. If the user explicitly asks for the file itself, send both images + file attachment.

---

## Markdown → DOCX with python-docx

Convert structured Markdown into editable Word documents. Use `/usr/bin/python3` (system Python has `python-docx` pre-installed).

### Critical pitfall: font color assignment

```python
# WRONG — raises AttributeError at runtime
run.font.color = RGBColor(0x1a, 0x1a, 0x2e)

# CORRECT — set .rgb on the color property
run.font.color.rgb = RGBColor(0x1a, 0x1a, 0x2e)
```

The `font.color` property is read-only; you must set `.rgb` on it. This error is silent until the line executes.

### Key techniques

1. **Inline bold parsing**: `add_md_runs(paragraph, text)` — split on `**...**`, add bold/plain runs accordingly.
2. **Table cell shading**: Use `OxmlElement("w:shd")` with `qn("w:fill")` for header backgrounds and alternating rows.
3. **Horizontal rules**: `OxmlElement("w:pBdr")` with a `w:bottom` element.
4. **Bullet lists**: `doc.add_paragraph(style="List Bullet")` then `add_md_runs()`.
5. **Page margins**: `section.top_margin = Cm(1.6)` etc.
6. **Table style**: Use `"Table Grid"` built-in style for borders, then override cell shading.

### Script structure

```python
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()
for section in doc.sections:
    section.top_margin = Cm(1.6)
    section.bottom_margin = Cm(1.6)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)

style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(10.5)

def set_cell_bg(cell, color_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color_hex)
    tcPr.append(shd)

def add_md_runs(paragraph, text):
    parts = re.split(r'(\*\*.+?\*\*)', text)
    for part in parts:
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        else:
            paragraph.add_run(part)

# Parse markdown line-by-line (same flush_table/flush_para state machine as PDF)
# For tables: doc.add_table(rows=1, cols=n), style="Table Grid",
#   shade header cells, alternate body row shading via set_cell_bg

doc.save("output.docx")
```

---

## Card-Deck PDF Pattern (reportlab advanced)

For intelligence deliverables, talking-point cards, and proposal decks. Uses `BaseDocTemplate` with multiple `PageTemplate`s and custom `Flowable` subclasses.

### Import paths (gotcha-prone)

```python
# CORRECT imports
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    Flowable, PageBreak, NextPageTemplate,
    PageTemplate, BaseDocTemplate, Frame  # ALL from reportlab.platypus
)

# WRONG — these modules don't exist:
# from reportlab.platypus.doctemplate import ...  # ModuleNotFoundError
# from reportlab.lib.frames import ...           # ModuleNotFoundError
```

### Custom Flowable card container

```python
class Card(Flowable):
    def __init__(self, flowables, width, padding=12, bg=CARD_BG, border=CARD_BD, accent=ACCENT):
        Flowable.__init__(self)
        self.flowables = flowables
        self.width = width
        self.padding = padding
        self.bg = bg; self.border = border; self.accent = accent
        self._h = 0

    def wrap(self, availW, availH):
        w = self.width - 2*self.padding
        total_h = self.padding
        for f in self.flowables:
            fw, fh = f.wrap(w, availH)
            total_h += fh + 2
        total_h += self.padding
        self._h = total_h
        return (self.width, total_h)

    def draw(self):
        c = self.canv
        c.setFillColor(self.bg)
        c.setStrokeColor(self.border)
        c.setLineWidth(0.6)
        c.roundRect(0, 0, self.width, self._h, 8, fill=1, stroke=1)
        # Accent bar on left edge
        c.setFillColor(self.accent)
        c.roundRect(0, 0, 3, self._h, 8, fill=1, stroke=0)
        # Draw inner flowables top-to-bottom
        y = self._h - self.padding
        w = self.width - 2*self.padding
        for f in self.flowables:
            fw, fh = f.wrap(w, 9999)
            y -= fh
            f.drawOn(c, self.padding, y)
            y -= 2
```

### Table width inside cards (negative width gotcha)

When placing a `Table` inside a `Card` Flowable, the table's own padding is added on top of the card's padding. If you calculate column widths as `card_width * pct - card_padding`, you get negative widths → `ValueError`.

```python
# WRONG — causes negative width ValueError
col_widths = [CW * 0.15 - 24, CW * 0.42 - 24, CW * 0.43 - 24]

# CORRECT — calculate inner width once, distribute across it
inner_w = CW - 24  # CW is card width, 24 = 2 * card padding (12 each side)
col_widths = [inner_w * 0.15, inner_w * 0.42, inner_w * 0.43]
```

### BaseDocTemplate with cover + content pages

```python
doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=15*mm, rightMargin=15*mm,
    topMargin=15*mm, bottomMargin=15*mm)

frame = Frame(15*mm, 15*mm, PW - 30*mm, PH - 30*mm, id='content')

doc.addPageTemplates([
    PageTemplate(id='cover', frames=[Frame(0, 0, PW, PH, id='cover_frame')], onPage=draw_cover),
    PageTemplate(id='content', frames=[frame], onPage=draw_content_bg),
])

# Story: start on cover template (blank content, drawn by onPage), switch to content
story = [NextPageTemplate('content'), PageBreak()]
# ... add Card flowables ...
story.append(PageBreak())  # between card groups

doc.build(story)
```

### onPage callbacks for dark backgrounds

```python
def draw_content_bg(canv, doc):
    canv.saveState()
    canv.setFillColor(BG)  # dark background
    canv.rect(0, 0, PW, PH, fill=1, stroke=0)
    canv.setFillColor(ACCENT)
    canv.rect(0, PH - 3, PW, 3, fill=1, stroke=0)  # top accent bar
    canv.setFillColor(MUTED)
    canv.setFont("Helvetica", 7)
    canv.drawRightString(PW - 15*mm, 8*mm, f"Page {canv.getPageNumber()}")
    canv.drawString(15*mm, 8*mm, "CONFIDENTIAL")
    canv.restoreState()
```

For a complete card-deck template script, see `templates/card-deck-pdf.py`.
