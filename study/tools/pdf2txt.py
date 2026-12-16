"""Extract per-page text from a PDF: writes <out_dir>/page_NNNN.txt (1-based PDF page index)."""
import sys
from pathlib import Path
from pypdf import PdfReader
src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
r = PdfReader(str(src))
for i, p in enumerate(r.pages, 1):
    (out / f"page_{i:04d}.txt").write_text(p.extract_text() or "")
print(len(r.pages), "pages")
