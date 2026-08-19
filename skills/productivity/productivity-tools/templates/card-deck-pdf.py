#!/usr/bin/env python3
"""
Card-deck PDF template — dark-theme intelligence deliverable format.
Produces a cover page + content pages with rounded card containers, color-coded
accent bars, comparison tables, and page backgrounds via BaseDocTemplate.

Usage: python3 card-deck-pdf.py <output.pdf>

Customize the card content in the "BUILD STORY" section below.
Requires: reportlab (system Python: /usr/bin/python3)
           PyMuPDF for rasterization (pip install --break-system-packages PyMuPDF)
"""
import html, re
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    Flowable, PageBreak, NextPageTemplate,
    PageTemplate, BaseDocTemplate, Frame
)

OUT = "output.pdf"  # override via sys.argv[1] if needed

# ═══════════════════════════════════════════════════════════════
# PALETTE — customize per project
# ═══════════════════════════════════════════════════════════════
BG       = HexColor("#0d1117")  # page background (dark)
CARD_BG  = HexColor("#161b22")  # card background
CARD_BD  = HexColor("#30363d")  # card border
ACCENT   = HexColor("#58a6ff")  # blue — primary
ACCENT2  = HexColor("#f0883e")  # orange — secondary
ACCENT3  = HexColor("#3fb950")  # green — positive
DANGER   = HexColor("#f85149")  # red — warning/kill-shot
TEXT     = HexColor("#e6edf3")  # body text
MUTED    = HexColor("#8b949e")  # muted text
WHITE    = white
GOLD     = HexColor("#d29922")  # gold — commercials/financial

PW, PH = A4  # 595.27 x 841.89 pts

# ═══════════════════════════════════════════════════════════════
# STYLES
# ═══════════════════════════════════════════════════════════════
sCardHead = ParagraphStyle("CH", fontName="Helvetica-Bold", fontSize=13,
    textColor=ACCENT, leading=15, spaceAfter=4, alignment=TA_LEFT)

sCardBody = ParagraphStyle("CB", fontName="Helvetica", fontSize=8.5,
    textColor=TEXT, leading=11.5, spaceAfter=3, alignment=TA_LEFT)

sBullet = ParagraphStyle("BL", parent=sCardBody,
    leftIndent=10, bulletIndent=2, spaceAfter=2.5)

sQuote = ParagraphStyle("QT", fontName="Helvetica-Oblique", fontSize=9,
    textColor=GOLD, leading=12, spaceAfter=3, leftIndent=6, rightIndent=6)

sSmall = ParagraphStyle("SM", fontName="Helvetica", fontSize=7.5,
    textColor=MUTED, leading=9, alignment=TA_LEFT)

sTableCell = ParagraphStyle("TC", fontName="Helvetica", fontSize=7.5,
    textColor=TEXT, leading=10)

sTableHdr = ParagraphStyle("TH", fontName="Helvetica-Bold", fontSize=7.5,
    textColor=WHITE, leading=10)

sSectionLabel = ParagraphStyle("SL", fontName="Helvetica-Bold", fontSize=7,
    textColor=ACCENT2, leading=8, alignment=TA_LEFT, spaceAfter=1)

CW = PW - 2 * 15 * mm  # card width = page width minus margins

# ═══════════════════════════════════════════════════════════════
# CARD FLOWABLE — rounded container with accent bar
# ═══════════════════════════════════════════════════════════════
class Card(Flowable):
    def __init__(self, flowables, width, padding=12, bg=CARD_BG, border=CARD_BD, accent=ACCENT):
        Flowable.__init__(self)
        self.flowables = flowables
        self.width = width
        self.padding = padding
        self.bg = bg
        self.border = border
        self.accent = accent
        self._h = 0

    def wrap(self, availW, availH):
        w = self.width - 2 * self.padding
        total_h = self.padding
        for f in self.flowables:
            fw, fh = f.wrap(w, availH)
            total_h += fh + 2
        total_h += self.padding
        self._h = total_h
        return (self.width, total_h)

    def draw(self):
        c = self.canv
        r = 8  # corner radius
        # Card background
        c.setFillColor(self.bg)
        c.setStrokeColor(self.border)
        c.setLineWidth(0.6)
        c.roundRect(0, 0, self.width, self._h, r, fill=1, stroke=1)
        # Accent bar on left edge
        c.setFillColor(self.accent)
        c.roundRect(0, 0, 3, self._h, r, fill=1, stroke=0)
        c.rect(3, 0, 1.5, self._h, fill=1, stroke=0)
        # Draw inner flowables
        y = self._h - self.padding
        w = self.width - 2 * self.padding
        for f in self.flowables:
            fw, fh = f.wrap(w, 9999)
            y -= fh
            f.drawOn(c, self.padding, y)
            y -= 2

# ═══════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════
def md_inline(text):
    """Convert **bold** to <b>, escape HTML."""
    text = html.escape(text, quote=False)
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    return text

def make_card(title, section_label, flowables, accent=ACCENT):
    """Build a Card with section label + title + body flowables."""
    inner = []
    if section_label:
        inner.append(Paragraph(section_label, sSectionLabel))
    inner.append(Paragraph(title, sCardHead))
    inner.extend(flowables)
    return Card(inner, CW, padding=12, accent=accent)

def bullet_list(items):
    """Convert list of strings to bullet Paragraphs."""
    return [Paragraph(md_inline(item), sBullet, bulletText="▸") for item in items]

def make_table(header, rows, col_widths_pct, accent_color=ACCENT3):
    """
    Build a styled table for use inside cards.
    col_widths_pct: list of fractions summing to 1.0 (e.g. [0.15, 0.42, 0.43])
    """
    # CRITICAL: calculate inner width first to avoid negative width ValueError
    inner_w = CW - 24  # 24 = 2 * card padding (12 each side)
    col_widths = [inner_w * pct for pct in col_widths_pct]

    data = [[Paragraph(md_inline(c), sTableHdr) for c in header]]
    for r in rows:
        data.append([Paragraph(md_inline(c), sTableCell) for c in r])

    t = Table(data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#21262d")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("INNERGRID", (0, 0), (-1, -1), 0.3, CARD_BD),
        ("BOX", (0, 0), (-1, -1), 0.5, CARD_BD),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#0d1117"), HexColor("#161b22")]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("LINEBEFORE", (len(col_widths_pct) - 1, 0), (len(col_widths_pct) - 1, -1), 1.5, accent_color),
    ]))
    return t

# ═══════════════════════════════════════════════════════════════
# PAGE BACKGROUND CALLBACKS
# ═══════════════════════════════════════════════════════════════
def draw_cover(canv, doc):
    """Full-bleed cover page — customize title, subtitle, accent bars."""
    canv.setFillColor(BG)
    canv.rect(0, 0, PW, PH, fill=1, stroke=0)
    # Top accent bars
    canv.setFillColor(ACCENT)
    canv.rect(0, PH - 6, PW, 6, fill=1, stroke=0)
    canv.setFillColor(ACCENT2)
    canv.rect(0, PH - 10, PW, 3, fill=1, stroke=0)
    # Title
    canv.setFillColor(WHITE)
    canv.setFont("Helvetica-Bold", 28)
    canv.drawString(50, PH - 180, "DOCUMENT TITLE")
    canv.setFillColor(ACCENT)
    canv.setFont("Helvetica-Bold", 16)
    canv.drawString(50, PH - 210, "SUBTITLE")
    canv.setFillColor(MUTED)
    canv.setFont("Helvetica", 11)
    canv.drawString(50, PH - 235, "Audience / Context")
    # Divider
    canv.setStrokeColor(CARD_BD)
    canv.setLineWidth(0.8)
    canv.line(50, PH - 255, PW - 50, PH - 255)
    # Footer
    canv.setFillColor(MUTED)
    canv.setFont("Helvetica", 7.5)
    canv.drawString(50, 55, "Source reference line")
    canv.setFillColor(DANGER)
    canv.setFont("Helvetica-Bold", 8)
    canv.drawString(50, 28, "CONFIDENTIAL")
    canv.drawRightString(PW - 50, 28, "FRAMING NOTE")

def draw_content_bg(canv, doc):
    """Content page background — dark with top accent + page number."""
    canv.saveState()
    canv.setFillColor(BG)
    canv.rect(0, 0, PW, PH, fill=1, stroke=0)
    canv.setFillColor(ACCENT)
    canv.rect(0, PH - 3, PW, 3, fill=1, stroke=0)
    canv.setFillColor(MUTED)
    canv.setFont("Helvetica", 7)
    canv.drawRightString(PW - 15 * mm, 8 * mm, f"Page {canv.getPageNumber()}")
    canv.drawString(15 * mm, 8 * mm, "CONFIDENTIAL")
    canv.restoreState()

# ═══════════════════════════════════════════════════════════════
# BUILD STORY — customize cards here
# ═══════════════════════════════════════════════════════════════
story = []

# Switch from cover template to content template
story.append(NextPageTemplate('content'))
story.append(PageBreak())

# --- Page 1: Cards ---
story.append(make_card("SECTION TITLE", "01 / N", [
    Paragraph("Body text with <b>bold</b> inline formatting.", sCardBody),
    *bullet_list([
        "Bullet point one.",
        "Bullet point two with <b>bold</b>.",
    ]),
    Paragraph('"Quote text in gold italics."', sQuote),
], accent=ACCENT))
story.append(Spacer(1, 8))

story.append(make_card("COMPARISON TABLE", "02 / N", [
    make_table(
        ["Dimension", "Option A", "Option B"],
        [
            ["Scale", "Limited", "Unlimited"],
            ["Cost", "RM 1M", "RM 9M"],
        ],
        col_widths_pct=[0.15, 0.42, 0.43]
    ),
], accent=ACCENT3))

story.append(PageBreak())

# --- Page 2: More cards ---
story.append(make_card("KILL SHOT", "03 / N  ·  ⚠ WARNING", [
    Paragraph("Critical distinction text here.", sCardBody),
    Paragraph('"Punchy closing quote."', sQuote),
], accent=DANGER))

# ═══════════════════════════════════════════════════════════════
# BUILD PDF
# ═══════════════════════════════════════════════════════════════
doc = BaseDocTemplate(OUT, pagesize=A4,
    title="Card Deck",
    author="Generated",
    leftMargin=15 * mm, rightMargin=15 * mm,
    topMargin=15 * mm, bottomMargin=15 * mm)

frame = Frame(15 * mm, 15 * mm, PW - 30 * mm, PH - 30 * mm, id='content')

doc.addPageTemplates([
    PageTemplate(id='cover', frames=[Frame(0, 0, PW, PH, id='cover_frame')], onPage=draw_cover),
    PageTemplate(id='content', frames=[frame], onPage=draw_content_bg),
])

doc.build(story)
print(f"PDF written: {OUT}")

# ═══════════════════════════════════════════════════════════════
# RASTERIZE FOR TELEGRAM DELIVERY (uncomment if needed)
# ═══════════════════════════════════════════════════════════════
# import pymupdf
# doc2 = pymupdf.open(OUT)
# for i, page in enumerate(doc2):
#     pix = page.get_pixmap(dpi=200)
#     pix.save(f"page{i+1}.png")
#     print(f"page{i+1}.png: {pix.width}x{pix.height}")
# doc2.close()
