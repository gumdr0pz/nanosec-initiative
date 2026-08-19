#!/usr/bin/env python3
"""
Card-deck PDF template — dark theme, rounded cards, accent bars.
Reproduce with modifications for new card decks.

REQUIRES: /usr/bin/python3 (system Python with reportlab)

Usage:
  /usr/bin/python3 this_script.py

Key patterns:
- BaseDocTemplate with 2 PageTemplates (cover + content)
- Custom Card Flowable wraps content with rounded rect + accent bar
- Dark background drawn via onPage callback
- Comparison tables with red/green column accents
"""
import html, re
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    Paragraph, Spacer, Table, TableStyle, Flowable, PageBreak,
    PageTemplate, BaseDocTemplate, Frame
)

# === PALETTE (modify for brand/theming) ===
BG      = HexColor("#0d1117")
CARD_BG = HexColor("#161b22")
CARD_BD = HexColor("#30363d")
ACCENT  = HexColor("#58a6ff")  # blue
ACCENT2 = HexColor("#f0883e")  # orange
ACCENT3 = HexColor("#3fb950")  # green
DANGER  = HexColor("#f85149")  # red
GOLD    = HexColor("#d29922")
TEXT    = HexColor("#e6edf3")
MUTED   = HexColor("#8b949e")
WHITE   = white

PW, PH = A4
CW = PW - 2 * 15 * mm  # content width (margins = 15mm both sides)

# === STYLES ===
sHead = ParagraphStyle("H", fontName="Helvetica-Bold", fontSize=13,
    textColor=ACCENT, leading=15, spaceAfter=4)
sBody = ParagraphStyle("B", fontName="Helvetica", fontSize=8.5,
    textColor=TEXT, leading=11.5, spaceAfter=3)
sBullet = ParagraphStyle("BL", parent=sBody, leftIndent=10, bulletIndent=2, spaceAfter=2.5)
sQuote = ParagraphStyle("Q", fontName="Helvetica-Oblique", fontSize=9,
    textColor=GOLD, leading=12, spaceAfter=3, leftIndent=6, rightIndent=6)
sSmall = ParagraphStyle("S", fontName="Helvetica", fontSize=7.5, textColor=MUTED, leading=9)
sSectionLabel = ParagraphStyle("SL", fontName="Helvetica-Bold", fontSize=7,
    textColor=ACCENT2, leading=8, spaceAfter=1)
sCell = ParagraphStyle("TC", fontName="Helvetica", fontSize=7.5, textColor=TEXT, leading=10)
sCellHdr = ParagraphStyle("TH", fontName="Helvetica-Bold", fontSize=7.5, textColor=WHITE, leading=10)

# === CARD FLOWABLE ===
class Card(Flowable):
    """Rounded card with dark bg, border, and colored accent bar on left."""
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
        total = self.padding
        for f in self.flowables:
            fw, fh = f.wrap(w, availH)
            total += fh + 2
        total += self.padding
        self._h = total
        return (self.width, total)
    def draw(self):
        c = self.canv
        r = 8  # corner radius
        # Card background
        c.setFillColor(self.bg)
        c.setStrokeColor(self.border)
        c.setLineWidth(0.6)
        c.roundRect(0, 0, self.width, self._h, r, fill=1, stroke=1)
        # Accent bar (left edge)
        c.setFillColor(self.accent)
        c.roundRect(0, 0, 3, self._h, r, fill=1, stroke=0)
        c.setFillColor(self.accent)
        c.rect(3, 0, 1.5, self._h, fill=1, stroke=0)
        # Draw inner flowables top-down
        y = self._h - self.padding
        w = self.width - 2 * self.padding
        for f in self.flowables:
            fw, fh = f.wrap(w, 9999)
            y -= fh
            f.drawOn(c, self.padding, y)
            y -= 2

# === HELPERS ===
def md(text):
    """Escape HTML and convert **bold** to <b> tags."""
    text = html.escape(text, quote=False)
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)

def make_card(title, label, flowables, accent=ACCENT):
    """Build a Card with section label + title + content flowables."""
    inner = [Paragraph(label, sSectionLabel), Paragraph(title, sHead)] + flowables
    return Card(inner, CW, padding=12, accent=accent)

def bullets(items):
    """Return list of bulleted Paragraphs. UNPACK with *bullets(...) when passing to list."""
    return [Paragraph(md(item), sBullet, bulletText="▸") for item in items]

def comparison_table(headers, rows, col_ratios=None):
    """Build a table with header row. col_ratios: list of floats summing ~1.0."""
    iw = CW - 24  # inner width = card width - 2*padding
    if col_ratios:
        col_widths = [iw * r for r in col_ratios]
    else:
        col_widths = [iw / len(headers)] * len(headers)
    data = [[Paragraph(h, sCellHdr) for h in headers]]
    for row in rows:
        data.append([Paragraph(c, sCell) for c in row])
    t = Table(data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), HexColor("#21262d")),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("INNERGRID", (0,0), (-1,-1), 0.3, CARD_BD),
        ("BOX", (0,0), (-1,-1), 0.5, CARD_BD),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [HexColor("#0d1117"), HexColor("#161b22")]),
        ("TOPPADDING", (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ("LEFTPADDING", (0,0), (-1,-1), 5),
        ("RIGHTPADDING", (0,0), (-1,-1), 5),
    ]))
    return t

# === PAGE TEMPLATES ===
def draw_cover(canv, doc):
    """Full-bleed dark cover page. Customize title, subtitle, stats."""
    canv.setFillColor(BG)
    canv.rect(0, 0, PW, PH, fill=1, stroke=0)
    # Top accent bars
    canv.setFillColor(ACCENT)
    canv.rect(0, PH-6, PW, 6, fill=1, stroke=0)
    canv.setFillColor(ACCENT2)
    canv.rect(0, PH-10, PW, 3, fill=1, stroke=0)
    # Title
    canv.setFillColor(WHITE)
    canv.setFont("Helvetica-Bold", 28)
    canv.drawString(50, PH-180, "TITLE HERE")
    canv.setFillColor(ACCENT)
    canv.setFont("Helvetica-Bold", 16)
    canv.drawString(50, PH-210, "SUBTITLE HERE")
    canv.setFillColor(MUTED)
    canv.setFont("Helvetica", 11)
    canv.drawString(50, PH-235, "Context line here")
    # Footer
    canv.setFillColor(MUTED)
    canv.setFont("Helvetica", 7.5)
    canv.drawString(50, 50, "Source: ...")
    canv.setFillColor(DANGER)
    canv.setFont("Helvetica-Bold", 8)
    canv.drawString(50, 28, "CONFIDENTIAL")
    canv.drawRightString(PW-50, 28, "FRAMING LINE")

def draw_content_bg(canv, doc):
    """Dark background + page number for content pages."""
    canv.saveState()
    canv.setFillColor(BG)
    canv.rect(0, 0, PW, PH, fill=1, stroke=0)
    canv.setFillColor(ACCENT)
    canv.rect(0, PH-3, PW, 3, fill=1, stroke=0)
    canv.setFillColor(MUTED)
    canv.setFont("Helvetica", 7)
    canv.drawRightString(PW-15*mm, 8*mm, f"Card Deck  ·  Page {canv.getPageNumber()}")
    canv.drawString(15*mm, 8*mm, "CONFIDENTIAL")
    canv.restoreState()

# === BUILD ===
def build_card_deck(output_path, story_flowables):
    """
    story_flowables: list of (title, label, [flowables], accent_color) tuples
    or pre-built Card flowables interspersed with PageBreak() objects.
    """
    from reportlab.platypus import NextPageTemplate
    story = [NextPageTemplate('content'), PageBreak()]
    story.extend(story_flowables)

    doc = BaseDocTemplate(output_path, pagesize=A4,
        title="Card Deck", author="Aras Integrasi",
        leftMargin=15*mm, rightMargin=15*mm, topMargin=15*mm, bottomMargin=15*mm)
    frame = Frame(15*mm, 15*mm, PW-30*mm, PH-30*mm, id='content')
    doc.addPageTemplates([
        PageTemplate(id='cover', frames=[Frame(0,0,PW,PH,id='cf')], onPage=draw_cover),
        PageTemplate(id='content', frames=[frame], onPage=draw_content_bg),
    ])
    doc.build(story)

# === USAGE EXAMPLE ===
if __name__ == "__main__":
    OUT = "/tmp/card-deck-example.pdf"

    # Build cards
    cards = []
    cards.append(make_card("CARD TITLE", "01 / N", [
        Paragraph("Card body text here.", sBody),
        *bullets(["Point one", "Point two with **bold** text"]),
        Paragraph('"A quote."', sQuote),
    ], accent=ACCENT))
    cards.append(Spacer(1, 8))
    cards.append(make_card("SECOND CARD", "02 / N", [
        Paragraph("More content.", sBody),
    ], accent=ACCENT2))
    cards.append(PageBreak())
    cards.append(make_card("NEW PAGE CARD", "03 / N", [
        Paragraph("Page break before this card.", sBody),
    ], accent=DANGER))

    build_card_deck(OUT, cards)
    print(f"PDF: {OUT}")

    # Rasterize for Telegram
    import pymupdf
    doc = pymupdf.open(OUT)
    for i in range(doc.page_count):
        pix = doc[i].get_pixmap(dpi=150)
        pix.save(f"/tmp/card-deck-page{i+1}.png")
        print(f"PNG: /tmp/card-deck-page{i+1}.png")
    doc.close()
