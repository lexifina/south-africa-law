"""Recreate act/1993/200/: the Constitution of the Republic of South Africa Act 200 of 1993 (the interim Constitution,
repealed 1997), as amended by Acts 2, 3, 13, 14, 29 and 24 of 1994; its sections are continued in part by Schedule 6
of the 1996 Constitution.

    python -X utf8 tools/constitution/interim.py SRC_DIR

Downloads the South African Government's consolidated text (gov.za) into SRC_DIR, turns the HTML into text lines (tags
dropped, entities decoded, one line per block), and runs interim_split.py (one file per section: '# s. N', the chapter
heading where a chapter starts, the section heading and text; Schedules 1-7; the Memorandum of Agreement of 19 April
1994; the chapter 'Quick Index' lists are left out) and interim_check.py (every file line found in the source, in
order; every source line left out is an index entry or a heading held as '# ...').
"""
import html, re, subprocess, sys, urllib.request
from pathlib import Path
T = Path(__file__).resolve().parent
URL = 'https://www.gov.za/documents/constitution/constitution-republic-south-africa-act-200-1993-repealed-28-jan-1994'
src = Path(sys.argv[1]).resolve(); src.mkdir(parents=True, exist_ok=True)
page = src / 'interim-1994.html'
if not page.exists():
    page.write_bytes(urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'}), timeout=300).read())
t = page.read_text(encoding='utf-8', errors='replace')
t = re.sub(r'<(script|style)\b.*?</\1>', ' ', t, flags=re.S)
t = html.unescape(re.sub(r'<[^>]+>', '\n', t))
(src / 'interim-1994.txt').write_text('\n'.join(l.strip() for l in t.split('\n') if l.strip()), encoding='utf-8')
out = T.parents[1] / 'act' / '1993' / '200'
subprocess.run([sys.executable, '-X', 'utf8', str(T / 'interim_split.py'), str(src / 'interim-1994.txt'), str(out)], check=True)
subprocess.run([sys.executable, '-X', 'utf8', str(T / 'interim_check.py'), str(src / 'interim-1994.txt'), str(out)], check=True, cwd=T)
