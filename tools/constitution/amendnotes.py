"""Add the official amendment notes of the Department of Justice consolidation to constitution/constitution/notes.json
("notes"): every bracketed note that records an amendment, insertion, substitution, renumbering or repeal, verbatim,
tied to the section (or Schedule item) under which it is printed (stdlib; needs pdftotext output).

    python -X utf8 tools/constitution/amendnotes.py SRC_DIR/web-eng.txt
"""
import json, re, sys
from pathlib import Path
D = Path(__file__).resolve().parents[2] / 'constitution' / 'constitution'
SRC = 'https://www.justice.gov.za/legislation/constitution/SAConstitution-web-eng.pdf'
L = open(sys.argv[1], encoding='utf-8').read().splitlines()
start = next(i for i, l in enumerate(L) if i > 140 and l.strip() == 'PREAMBLE')
KEY = re.compile(r'amended|substituted|inserted|added|repealed|deleted|renumbered')
sched, sec, buf, out = None, None, None, []
for l in L[start:]:
    s = l.strip()
    if buf is not None:
        if re.fullmatch(r'\d{1,3}', s) or not s:
            continue
        buf.append(s)
        if ']' in s:
            n = ' '.join(buf); buf = None
            n = n[:n.index(']') + 1]
            if KEY.search(n):
                where = (f'Schedule {sched}, item {sec}' if sec else f'Schedule {sched}') if sched else (f's. {sec}' if sec else 'Preamble')
                out.append({'provision': where, 'note': n, 'source': SRC})
        continue
    m = re.fullmatch(r'SCHEDULE (\d+[A-Z]?)', s)
    if m:
        sched, sec = m.group(1), None; continue
    if s == 'INDEX':
        break
    m = re.match(r'^(\d+[A-Z]?)\.\s', s)
    if m:
        sec = m.group(1)
    if s.startswith('['):
        buf = [s]
        if ']' in s:
            buf = None
            n = s[:s.index(']') + 1]
            if KEY.search(n):
                where = (f'Schedule {sched}, item {sec}' if sec else f'Schedule {sched}') if sched else (f's. {sec}' if sec else 'Preamble')
                out.append({'provision': where, 'note': n, 'source': SRC})
p = D / 'notes.json'
d = json.loads(p.read_text('utf-8'))
d['notes'] = out
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', 'utf-8', newline='\n')
LINE = '- `notes.json` "notes": the amendment notes printed in the Department of Justice consolidation, verbatim, by provision.'
r = D / 'README.md'; t = r.read_text('utf-8')
if LINE not in t:
    r.write_text(t.rstrip('\n') + '\n' + LINE + '\n', 'utf-8', newline='\n')
print(len(out), 'notes')
