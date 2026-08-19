#!/usr/bin/env python3
"""
Rasterize PDF pages to PNG for Telegram delivery.
Run with /usr/bin/python3 (system Python with PyMuPDF).

Usage:
  /usr/bin/python3 pdf-to-png.py <pdf_path> [dpi]

DPI defaults to 150 (good balance of quality and size).
Use 200 for high-quality, 100 for quick preview.

Output: <pdf_basename>-page<N>.png in same directory as PDF.
"""
import sys
import os
import pymupdf

def rasterize(pdf_path, dpi=150):
    if not os.path.exists(pdf_path):
        print(f"ERROR: {pdf_path} not found", file=sys.stderr)
        sys.exit(1)

    basename = os.path.splitext(pdf_path)[0]
    doc = pymupdf.open(pdf_path)

    print(f"PDF: {pdf_path} ({doc.page_count} pages)")
    print(f"DPI: {dpi}")

    png_paths = []
    for i in range(doc.page_count):
        pix = doc[i].get_pixmap(dpi=dpi)
        out = f"{basename}-page{i+1}.png"
        pix.save(out)
        png_paths.append(out)
        print(f"  {out}: {pix.width}x{pix.height}")

    doc.close()
    return png_paths

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: /usr/bin/python3 pdf-to-png.py <pdf_path> [dpi]")
        sys.exit(1)
    dpi = int(sys.argv[2]) if len(sys.argv) > 2 else 150
    rasterize(sys.argv[1], dpi)
