---
name: productivity-tools
description: "Class-level umbrella for productivity services: Google Workspace, Notion, Airtable, Microsoft PowerPoint. Navigate all four from one loaded skill."
version: 3.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [productivity, google, gmail, calendar, drive, sheets, docs, notion, airtable, powerpoint, slides, presentations, office]
    related_skills: [himalaya]
---

# Productivity Tools

Navigate Google Workspace, Notion, Airtable, and Microsoft PowerPoint from one class-level skill. This umbrella covers the full surface of file-based and cloud-based productivity services that agents commonly interact with.

## When to load this skill

- User mentions email, Calendar, Drive, Sheets, Docs, contacts, or any Google service → use the **Google Workspace** section
- User mentions Notion, notes, databases, wikis, or Notion API → use the **Notion** section
- User mentions Airtable, bases, tables, records, or spreadsheets-as-databases → use the **Airtable** section
- User mentions PowerPoint, slides, presentations, .pptx, pitch decks → use the **PowerPoint** section

---

## Google Workspace

Gmail, Calendar, Drive, Contacts, Sheets, and Docs through Hermes-managed OAuth and a thin CLI wrapper.

### Prerequisites
- OAuth client secret JSON from Google Cloud Console
- Token at `~/.hermes/google_token.json` (auto-refreshes)

### Quick-start script
```bash
GAPI="python ${HERMES_HOME:-$HOME/.hermes}/skills/productivity/productivity-tools/scripts/google_api.py"
$GAPI --check   # verify auth
```

| Service | Common commands |
|---------|-----------------|
| **Gmail** | `$GAPI gmail search "is:unread" --max 10` (read), `$GAPI gmail send --to a@b.c --subject "S" --body "B"` (send), `$GAPI gmail reply MSG_ID --body "B"` |
| **Calendar** | `$GAPI calendar list`, `$GAPI calendar create --summary "X" --start 2026-03-01T10:00:00-06:00 --end ...` |
| **Drive** | `$GAPI drive search "report" --max 10`, `$GAPI drive upload /path/to/file.pdf`, `$GAPI drive download FILE_ID` |
| **Sheets** | `$GAPI sheets create --title "Q4"`, `$GAPI sheets get ID "Sheet1!A1:D10"`, `$GAPI sheets update ID "A1:B2" --values '[["A","B"]]'` |
| **Docs** | `$GAPI docs create --title "Notes"`, `$GAPI docs append DOC_ID --text "more"` |

### Detailed workflow
For full setup, OAuth scope triage, troubleshooting, and per-service command reference, load the Google-specific support file:
```
skill_view(name="productivity-tools", file_path="references/google-workspace.md")
```

---

## Notion

Notion API via `ntn` CLI (preferred on macOS/Linux) or raw `curl` (cross-platform fallback).

### Prerequisites
- `NOTION_API_KEY` (integration token, starts with `ntn_` or `secret_`)
- `ntn` CLI installed via `curl -fsSL https://ntn.dev | bash` (optional; macOS/Linux only)

### Quick mapping

| Task | `ntn` CLI | `curl` fallback |
|------|-----------|-----------------|
| Search | `ntn api v1/search query="title"` | `curl -s -X POST .../v1/search` |
| Read page (agent-friendly) | `ntn api v1/pages/{id}/markdown` | `curl -s .../v1/pages/{id}/markdown` |
| Create from Markdown | `ntn api v1/pages parent... markdown="# ..."` | `curl -s -X POST .../v1/pages` with `"markdown"` field |
| Query database | `ntn api v1/data_sources/{id}/query -X POST ...` | same |
| Upload file | `ntn files create < photo.png` | 3-step HTTP flow |

### Detailed workflow
For setup wizard, full API command reference, property types, Workers, and OAuth credential steps, load:
```
skill_view(name="productivity-tools", file_path="references/notion.md")
```

---

## Airtable

Airtable REST API via `curl`. No SDK, no OAuth — just a personal access token.

### Prerequisites
- `AIRTABLE_API_KEY` (PAT, starts with `pat...`; legacy `key...` deprecated Feb 2024)
- Token scoped to each base you need (add bases at https://airtable.com/create/tokens)

### Quick mapping

| Task | Terminal command |
|------|-----------------|
| List bases | `curl -s "https://api.airtable.com/v0/meta/bases" -H "Authorization: Bearer $AIRTABLE_API_KEY"` |
| List schema | `curl -s "https://api.airtable.com/v0/meta/bases/$BASE_ID/tables" -H "..."` |
| List records | `curl -s "https://api.airtable.com/v0/$BASE_ID/$TABLE?maxRecords=10" -H "..."` |
| Filter | `curl -s "$URL?filterByFormula=$ENC&maxRecords=20" -H "..."` where ENC = `urllib.parse.quote("{Status}='Todo'")` |
| Create | `curl -s -X POST "$URL" -H "..." -H "Content-Type: application/json" -d '{"fields":{"Name":"X","Status":"Todo"}}'` |
| Update (PATCH) | same endpoint with `-X PATCH` and the `rec...` id |
| Upsert | `PATCH /v0/$BASE_ID/$TABLE` with `"performUpsert":{"fieldsToMergeOn":["Email"]}` |
| Delete | `-X DELETE ".../$TABLE/$RECORD_ID"` |
| Batch | max 10 records per create/delete call |

### Pitfalls
- `filterByFormula` MUST be URL-encoded — use Python `urllib.parse.quote`, never hand-escape
- Max 5 req/sec per base
- Empty fields omitted from responses — check schema first, not presence
- `typecast: true` auto-creates missing select options

---

## PowerPoint

Create, read, edit, and validate .pptx decks.

### Prerequisites
- `pip install "markitdown[pptx]" Pillow`
- `npm install -g pptxgenjs` (for creating from scratch)
- LibreOffice (`soffice`) + Poppler (`pdftoppm`) for PDF conversion and slide images

### Quick mapping

| Task | Command / approach |
|------|-------------------|
| Extract text | `python -m markitdown deck.pptx` |
| Edit from template | Unpack → manipulate XML → repack (see `references/powerpoint.md`) |
| Create from scratch | `pptxgenjs` Node API (see `references/powerpoint.md`) |
| Convert to images | `soffice --headless --convert-to pdf deck.pptx && pdftoppm -jpeg -r 150 deck.pdf slide` |

### Detailed workflow
For full editing pipeline, design guidelines, QA checklist, color palettes, typography, and common anti-patterns, load:
```
skill_view(name="productivity-tools", file_path="references/powerpoint.md")
```

---

---

## Section E: PDF & Document Processing

Markdown-to-PDF conversion and natural-language PDF editing.

### Markdown → PDF Conversion

Convert structured Markdown into styled PDFs — even on hosts without pandoc, wkhtmltopdf, or LibreOffice.

When to use:
- User wants a "PDF version" of a dossier, spec, or analysis
- Host is missing `pandoc`, `wkhtmltopdf`, `weasyprint`, or `libreoffice`
- Need batch conversion of multiple `.md` files

Preferred path: `pandoc input.md -o output.pdf --template=eisvogel`

Python + reportlab fallback (no root):
```bash
python3 -m venv /tmp/venv-convert
/tmp/venv-convert/bin/pip install reportlab markdown
```

Key script structure (reportlab):
- Title page with centered role name + brand accent `#1976d2`
- HTML-subset markdown parser: bold `**`, italic `*`, code `` ` ``, headers `##`-`####`
- Bullet list flowables, horizontal rules via `HRFlowable`, A4 page size with 15mm margins
- **Markdown tables:** parse pipe-delimited `| col | col |` rows (skip separator rows matching `^[-:]+$`) → reportlab `Table` flowables with `TableStyle` — dark header background, white header text, alternating row backgrounds (`ROWBACKGROUNDS`), thin inner grid. Use `Paragraph` wrappers in cells so `**bold**` inline formatting renders inside table cells. Set explicit `colWidths` summing to page width minus margins.
- **Style collision fix:** use `BodyTextCustom` instead of `BodyText` (already defined)

### PDF → Image Rasterization (PyMuPDF)

When `pdftoppm` (Poppler) is unavailable, use PyMuPDF (`pip install --break-system-packages PyMuPDF` on PEP 668 hosts):
```python
import pymupdf  # was `import fitz`
doc = pymupdf.open("file.pdf")
for i, page in enumerate(doc):
    pix = page.get_pixmap(dpi=200)
    pix.save(f"page{i+1}.png")
```
Use cases: visual QA of generated PDFs, or **Telegram delivery fallback** when PDFs sent via `MEDIA:` don't render for the user (see Pitfalls below).

Batch conversion:
```python
from pathlib import Path
for md_path in sorted(Path("/tmp/jds").glob("*.md")):
    pdf_path = OUTPUT_DIR / f"{md_path.stem}.pdf"
    convert_md_to_pdf(md_path, pdf_path)
```

Pitfalls:
| Pitfall | Fix |
|---------|-----|
| pip blocked by PEP 668 | Create fresh `python3 -m venv`, OR `pip install --break-system-packages` for system-level libs |
| npm global install fails | Skip npm; use Python venv |
| BodyText KeyError | Use `BodyTextCustom` |
| No `zip` command | Use `tar -czf` |
| Font fallback ugly | Use ASCII subset or embed DejaVuSans |
| Links lost in PDF | Wrap in `<link href="...">` |
| **PDF not visible in Telegram** | **ALWAYS rasterize to PNG at 200 DPI via PyMuPDF first** — don't send the PDF and wait for the user to say "can't see it". Send each page as a photo via `MEDIA:page.png`, then optionally also send the PDF as a downloadable attachment |
| **DOCX not visible in Telegram** | Same as PDF — Telegram does not preview .docx inline. Rasterize the equivalent PDF to PNG and send as photos |
| **Tables render as plain text** | Use reportlab `Table` flowables with `Paragraph` cell wrappers, not raw strings — see `references/pdf-document-processing.md` |
| **python-docx `AttributeError: 'color' has no setter`** | Use `run.font.color.rgb = RGBColor(r,g,b)` — NOT `run.font.color = ...`. The `color` property is read-only; set `.rgb` on it |
| **reportlab import errors** | `PageTemplate`, `BaseDocTemplate`, `Frame` all import from `reportlab.platypus` (NOT `reportlab.platypus.doctemplate` or `reportlab.lib.frames`) |
| **reportlab Table negative width** | When tables are inside custom `Flowable` containers, calculate `inner_w = container_width - 2*padding` first, then distribute percentages across `inner_w`. Subtracting padding per-column causes negative widths → `ValueError` |

### Natural-Language PDF Editing (nano_pdf)

```bash
uv pip install nano_pdf
nano-pdf edit <file.pdf> <page_number> "<instruction>"
```

Key notes:
- Page numbers may be 0-based or 1-based — retry with ±1
- Always verify output size or inspect after editing
- Best for text changes; complex layout may need different approach

### Card-Deck PDF Pattern (reportlab + BaseDocTemplate)

For intelligence deliverables, talking-point cards, and proposal decks — a dark-theme card layout with color-coded accent bars per section. Uses `BaseDocTemplate` with multiple `PageTemplate`s (cover page vs content pages), custom `Flowable` subclasses for rounded card containers, and `onPage` canvas callbacks for backgrounds.

Key components:
- Custom `Card(Flowable)` — wraps inner flowables in a rounded-rect container with accent bar
- `BaseDocTemplate` with separate `PageTemplate` for cover (full-bleed canvas drawing) vs content (framed cards)
- `NextPageTemplate` + `PageBreak` to switch between cover and content
- Color-coded accents per section type (blue/orange/green/red/gold)

For a complete card-deck template script, see:
```
skill_view(name="productivity-tools", file_path="templates/card-deck-pdf.py")
```

### Markdown → DOCX (python-docx)

Convert structured Markdown into editable Word documents using `python-docx`.

When to use:
- User wants an editable document they can modify in Word/Google Docs
- User asks for a "Word document" or "document I can consume"
- PDF is not sufficient (user needs to edit content)

Key script structure:
- `Document()` with custom section margins (`Cm()`)
- `add_md_runs(paragraph, text)` — parse `**bold**` markers into styled runs
- Pipe-delimited markdown tables → `doc.add_table()` with `Table Grid` style, shaded header cells via `OxmlElement("w:shd")`, alternating row backgrounds
- Horizontal rules via `w:pBdr` XML element
- Bullet lists via `doc.add_paragraph(style="List Bullet")`

**Critical pitfall:** In python-docx, color assignment requires `run.font.color.rgb = RGBColor(...)` — NOT `run.font.color = RGBColor(...)`. The `color` property has no setter; you must set `.rgb` on it. This error is silent until runtime.

### Full script template

For a complete, copy-paste-ready reportlab markdown-to-PDF script (with table parsing, styled headers, centered title block, bullet lists, and PyMuPDF rasterization fallback), see:
```
skill_view(name="productivity-tools", file_path="references/pdf-document-processing.md")
```

### Document tool decision tree

| Task | Tool |
|------|------|
| Markdown → PDF | reportlab fallback (pandoc if available) |
| Markdown → DOCX | python-docx (see references/pdf-document-processing.md) |
| Card-deck / talking points PDF | reportlab + BaseDocTemplate (see templates/card-deck-pdf.py) |
| Batch 10+ files | reportlab + Python loop |
| Edit PDF text | nano-pdf |
| Create from scratch | Markdown → PDF or DOCX |
| Unicode-heavy | pandoc + XeLaTeX |

---

## Decision Tree

| User says... | Section to use |
|--------------|-----------------|
| "Send an email / read Gmail / manage Calendar" | Google Workspace |
| "Write to Notion / query database / add page" | Notion |
| "Update Airtable / create record / filter table" | Airtable |
| "Build a deck / slides / pitch deck / .pptx" | PowerPoint |
| "PDF version / Markdown to PDF / edit PDF" | PDF & Document Processing |
| "Which productivity tool should I use?" | Ask: tabular data → Airtable; notes/wikis → Notion; email/calendar → Google; slides → PowerPoint; PDF → Section E |

## Pitfalls (cross-cutting)
1. **Never send email, create calendar events, delete Drive files, or modify databases without confirming with the user.** Show recipients, content, scope, and ask for approval.
2. **Respect rate limits.** Google: standard API quotas; Airtable: 5 req/sec per base; Notion: ~3 req/sec average.
3. **Always check auth before first use.** Store tokens in `~/.hermes/.env` under standard variable names.
4. **URL-encode query parameters.** Use Python stdlib, never manual escaping.
5. **For slides, always QA visually.** Subagent review catches layout, overflow, and contrast issues that text extraction misses.
