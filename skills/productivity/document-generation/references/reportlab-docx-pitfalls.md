# reportlab & python-docx Pitfalls

Comprehensive pitfall reference for PDF/DOCX generation. All items hit during real sessions.

## reportlab Import Paths

| Wrong | Right |
|-------|-------|
| `from reportlab.platypus.doctemplates import PageTemplate, BaseDocTemplate` | `from reportlab.platypus import PageTemplate, BaseDocTemplate` |
| `from reportlab.lib.frames import Frame` | `from reportlab.platypus import Frame` |
| `import fitz` (PyMuPDF) | `import pymupdf` (fitz is deprecated alias, still works but warns) |

## Font Color Setting

Both reportlab and python-docx use the same pattern:

| Wrong | Right |
|-------|-------|
| `run.font.color = RGBColor(...)` (reportlab) | `run.font.color.rgb = RGBColor(...)` |
| `run.font.color = RGBColor(...)` (python-docx) | `run.font.color.rgb = RGBColor(...)` |

The `Font` object's `color` property has no setter. You must access `.rgb` on the Color object.

## Table Column Widths

### Negative width error
`ValueError: flowable given negative availWidth` occurs when column widths are calculated by subtracting padding multiple times.

**Wrong:**
```python
col_widths = [CW*0.15 - 24, CW*0.42 - 24, CW*0.43 - 24]
```

**Right:**
```python
inner_w = CW - 24  # subtract padding ONCE
col_widths = [inner_w*0.15, inner_w*0.42, inner_w*0.43]
```

When inside a Card flowable with `padding=12`, the available width is `CW - 2*12 = CW - 24`. Distribute from that inner width, never subtract again.

### Table identity error on negative width
When column widths go negative, reportlab throws a confusing `TypeError: '>' not supported between instances of 'NoneType' and 'NoneType'` inside `_listCellGeom`. The root cause is still the negative width — fix the widths, not the comparison.

## List Unpacking in Flowable Lists

`bullets()` returns a list of Paragraph objects. When passing into another list of flowables (e.g., inside a Card constructor), you MUST unpack:

**Wrong (list inside list → AttributeError: 'list' object has no attribute 'wrap'):**
```python
Card([..., bullets(["a", "b"]), ...], ...)
```

**Right:**
```python
Card([..., *bullets(["a", "b"]), ...], ...)
```

## Cover Page Layout

### Flowable too large for frame
`LayoutError: Flowable too large on page` occurs when using a full-page `CoverPage` Flowable inside the default content frame (which has margins).

**Fix:** Use `BaseDocTemplate` with two `PageTemplate` objects:
1. Cover template: `Frame(0, 0, PW, PH)` (full page, no margins)
2. Content template: `Frame(15*mm, 15*mm, PW-30*mm, PH-30*mm)` (with margins)

Use `NextPageTemplate('content')` + `PageBreak()` to switch from cover to content.

## SimpleDocTemplate vs BaseDocTemplate

- `SimpleDocTemplate`: single frame, single page template. Fine for standard documents.
- `BaseDocTemplate`: multiple `PageTemplate` objects. Required for cover pages with different layouts, or when you need `onPage` callbacks for full-bleed backgrounds.

## python-docx Cell Background

No direct API. Must inject XML:
```python
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def set_cell_bg(cell, color_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color_hex)
    tcPr.append(shd)
```

## python-docx Horizontal Rule

No direct API. Inject `w:pBdr` with `w:bottom`:
```python
p = doc.add_paragraph()
pPr = p._p.get_or_add_pPr()
pbdr = OxmlElement("w:pBdr")
bottom = OxmlElement("w:bottom")
bottom.set(qn("w:val"), "single")
bottom.set(qn("w:sz"), "6")
bottom.set(qn("w:space"), "1")
bottom.set(qn("w:color"), "D0D3D9")
pbdr.append(bottom)
pPr.append(pbdr)
```

## PyMuPDF Notes

- Package name is `pymupdf`, not `fitz`. `import pymupdf` is the non-deprecated form.
- Not available in Hermes venv. Run via `/usr/bin/python3` or install with `pip install --break-system-packages PyMuPDF`.
- `datetime.utcnow()` is deprecated. Use `datetime.now(timezone.utc)`.
