"""Recreate Schedule 6 Annexures A-D of the Constitution (constitution/constitution/schedule-06-annexure-*.md).

    python -X utf8 tools/constitution/append.py SRC_DIR

Downloads the Department of Justice consolidation (SAConstitution-web-eng.pdf) into SRC_DIR, converts it with
pdftotext -layout (poppler), and runs annex.py, which takes the text between the ANNEXURE A..D headings and
SCHEDULE 6A, drops running heads and page numbers, starts a new line at each item/paragraph number or quoted heading,
joins end-of-line hyphens, and checks that the files hold the source's words in order.
"""
import subprocess, sys, urllib.request
from pathlib import Path
T = Path(__file__).resolve().parent
URL = 'https://www.justice.gov.za/legislation/constitution/SAConstitution-web-eng.pdf'
src = Path(sys.argv[1]); src.mkdir(parents=True, exist_ok=True)
pdf = src / 'SAConstitution-web-eng.pdf'
if not pdf.exists():
    pdf.write_bytes(urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'}), timeout=300).read())
subprocess.run(['pdftotext', '-enc', 'UTF-8', '-layout', str(pdf), str(src / 'web-eng.txt')], check=True)
subprocess.run([sys.executable, '-X', 'utf8', str(T / 'annex.py'), str(src / 'web-eng.txt'), str(T.parents[1] / 'constitution' / 'constitution')], check=True)
