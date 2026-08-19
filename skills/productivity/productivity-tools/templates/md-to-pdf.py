#!/usr/bin/env python3
"""
Markdown-to-PDF converter using reportlab.
Handles: centered title blocks, H1-H3 headers, justified body paragraphs,
bullet lists, pipe-delimited markdown tables (styled), horizontal rules,
and inline **bold** formatting. No pandoc/wkhtmltopdf/LibreOffice required.

Usage: python3 md-to-pdf.py <input.md> <output.pdf>
"""
import re, html, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)

# --- Args ---
SRC = sys.argv[1] if len(sys.argv) > 1 else "input.md"
OUT = sys.argv[2] if len(sys.argv) > 2 else "output.pdf"

# --- Read source ---
with open(SRC, "r", encoding="utf-8") as f:
    lines = f.read().split("\n")

# --- Color palette (customize per project) ---
DARK   = HexColor("#1a1a2e")
ACCENT = HexColor("#16213e")
RULE   = HexColor("#0f3460")
LIGHT  = HexColor("#e9ecef")
MUTED  = HexColor("#495057")
HDRBG  = HexColor("#16213e")

# --- Styles ---
styles = getSampleStyleSheet()

sTitle = ParagraphStyle("TitleX", parent=styles["Title"],
    fontName="Helvetica-Bold", fontSize=11, textColor=MUTED,
    alignment=TA_CENTER, spaceAfter=2, leading=14)

sName = ParagraphStyle("NameX", parent=styles["Title"],
    fontName="Helvetica-Bold", fontSize=22, textColor=DARK,
    alignment=TA_CENTER, spaceAfter=2, leading=26)

sRole = ParagraphStyle("RoleX", parent=styles["Normal"],
    fontName="Helvetica-Bold", fontSize=12, textColor=RULE,
    alignment=TA_CENTER, spaceAfter=1, leading=15)

sOrg = ParagraphStyle("OrgX", parent=styles["Normal"],
    fontName="Helvetica", fontSize=11, textColor=MUTED,
    alignment=TA_CENTER, spaceAfter=1, leading=14)

sConf = ParagraphStyle("ConfX", parent=styles["Normal"],
    fontName="Helvetica-Oblique", fontSize=8.5, textColor=HexColor("#c0392b"),
    alignment=TA_CENTER, spaceAfter=6, leading=11)

sH2 = ParagraphStyle("H2X", parent=styles["Heading2"],
    fontName="Helvetica-Bold", fontSize=13, textColor=ACCENT,
    spaceBefore=10, spaceAfter=4, leading=16)

sH3 = ParagraphStyle("H3X", parent=styles["Heading3"],
    fontName="Helvetica-Bold", fontSize=11, textColor=RULE,
    spaceBefore=8, spaceAfter=2, leading=14)

sBody = ParagraphStyle("BodyX", parent=styles["Normal"],
    fontName="Helvetica", fontSize=10, textColor=black,
    alignment=TA_JUSTIFY, spaceAfter=4, leading=14)

sBullet = ParagraphStyle("BulletX", parent=sBody,
    leftIndent=16, bulletIndent=6, spaceAfter=3, leading=14)

sCell = ParagraphStyle("CellX", parent=styles["Normal"],
    fontName="Helvetica", fontSize=8.5, textColor=black, leading=11)

sCellHdr = ParagraphStyle("CellHdrX", parent=sCell,
    fontName="Helvetica-Bold", textColor=white, fontSize=8.5, leading=11)

# --- Helpers ---
def md_inline(text):
    """Convert **bold** to <b>, escape everything else."""
    text = html.escape(text, quote=False)
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    return text

def make_table(header, rows, col_widths=None):
    """Build a styled reportlab Table from parsed markdown table rows."""
    data = [[Paragraph(md_inline(c), sCellHdr) for c in header]]
    for r in rows:
        data.append([Paragraph(md_inline(c), sCell) for c in r])
    if not col_widths:
        n = len(header)
        col_widths = [(170*mm)/n]*n
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), HDRBG),
        ("TEXTCOLOR",   (0,0), (-1,0), white),
        ("VALIGN",      (0,0), (-1,-1), "TOP"),
        ("ALIGN",       (0,0), (-1,-1), "LEFT"),
        ("INNERGRID",   (0,0), (-1,-1), 0.4, HexColor("#cccccc")),
        ("BOX",         (0,0), (-1,-1), 0.6, MUTED),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [white, HexColor("#f7f8fa")]),
        ("TOPPADDING",    (0,0), (-1,-1), 4),
        ("BOTTOMPADDING",  (0,0), (-1,-1), 4),
        ("LEFTPADDING",   (0,0), (-1,-1), 6),
        ("RIGHTPADDING",  (0,0), (-1,-1), 6),
    ]))
    return t

# --- Line-by-line parser with flush state machine ---
story = []
i = 0
para_buffer = []
table_header = None
table_rows = []

def flush_table():
    global table_header, table_rows
    if table_header is not None:
        # Auto-detect column widths by column count
        ncols = len(table_header)
        if ncols == 4:
            cw = [20*mm, 32*mm, 40*mm, 78*mm]
        elif ncols == 3:
            cw = [42*mm, 78*mm, 50*mm]
        else:
            cw = [(170*mm)/ncols]*ncols
        story.append(make_table(table_header, table_rows, cw))
        story.append(Spacer(1, 6))
    table_header = None
    table_rows = []

def flush_para():
    global para_buffer
    if para_buffer:
        text = " ".join(para_buffer).strip()
        if text:
            story.append(Paragraph(md_inline(text), sBody))
        para_buffer = []
    story.append(Spacer(1, 2))

while i < len(lines):
    line = lines[i]
    stripped = line.strip()

    # Skip empty lines
    if not stripped:
        if table_header is None:
            flush_para()
        i += 1
        continue

    # Horizontal rule
    if stripped in ("---", "***"):
        flush_table()
        flush_para()
        story.append(Spacer(1, 4))
        story.append(HRFlowable(width="100%", thickness=0.8,
                                color=HexColor("#d0d3d9"),
                                spaceBefore=2, spaceAfter=2))
        i += 1
        continue

    # H1
    if stripped.startswith("# ") and not stripped.startswith("## "):
        flush_table()
        flush_para()
        story.append(Paragraph(md_inline(stripped[2:]), sTitle))
        i += 1
        continue

    # H2
    if stripped.startswith("## "):
        flush_table()
        flush_para()
        story.append(Paragraph(md_inline(stripped[3:]), sH2))
        i += 1
        continue

    # H3
    if stripped.startswith("### "):
        flush_table()
        flush_para()
        story.append(Paragraph(md_inline(stripped[4:]), sH3))
        i += 1
        continue

    # Table row (pipe-delimited)
    if stripped.startswith("|"):
        flush_para()
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        # Skip separator rows: |---|---|
        if all(re.match(r'^[-:]+$', c) for c in cells if c):
            i += 1
            continue
        if table_header is None:
            table_header = cells
        else:
            table_rows.append(cells)
        i += 1
        continue
    else:
        flush_table()

    # Bullet lists
    if stripped.startswith("- ") or stripped.startswith("* "):
        flush_para()
        story.append(Paragraph(md_inline(stripped[2:]), sBullet, bulletText="•"))
        i += 1
        continue

    # Regular paragraph text (buffered)
    para_buffer.append(stripped)
    i += 1

# Flush remaining content
flush_table()
flush_para()

# --- Build PDF ---
doc = SimpleDocTemplate(OUT, pagesize=A4,
    leftMargin=20*mm, rightMargin=20*mm,
    topMargin=16*mm, bottomMargin=16*mm,
    title="Document",
    author="Generated")

doc.build(story)
print(f"PDF written: {OUT}")
print(f"Pages: {doc.page}")
