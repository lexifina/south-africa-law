"""Check split files against an independent extraction (pdftotext -raw) of the same PDF.
usage: verify.py raw.txt outdir lines.json split-record.json
Each Markdown line (heading parts and every paragraph) must occur, whitespace removed and case folded, in the raw
text with running heads and page numbers removed. Also checks that the characters of the pypdf line stream
from the preamble to the index equal those of the files plus notes.json."""
import sys, os, re, json
raw, out, lj = sys.argv[1:4]
D = json.load(open(lj, encoding='utf-8'))
heads = {re.sub(r'\s+', '', l[4]) for l in D if l[3] == 'run'}
pages = open(raw, encoding='utf-8').read().split('\f')
keep = []
for pg in pages:
    for l in pg.splitlines():
        s = re.sub(r'\s+', ' ', l).strip()
        if not s or re.fullmatch(r'\d{1,3}', s) or re.sub(r'\s+', '', s) in heads: continue
        keep.append(s)
N = lambda t: re.sub(r'\s+|:', '', t).casefold()
src = N(''.join(keep))
srcall = N(''.join(pages))
ok = bad = 0; fails = []
fs = sorted(f for f in os.listdir(out) if f.endswith('.md') and f != 'README.md')
for f in fs:
    L = open(os.path.join(out, f), encoding='utf-8').read().splitlines()
    parts = []
    m = re.match(r'# (\d+[A-Z]?)\. (.*)', L[0])
    parts += [m.group(1), m.group(2)] if m else re.split(r': ', L[0][2:])
    miss = [p for p in parts if p.strip() and N(p) not in srcall]
    parts = L[1:]
    miss += [p for p in parts if p.strip() and N(p) not in src]
    tokmiss = [t for p in miss for t in p.split() if N(t) not in src]
    if miss: bad += 1; fails.append((f, len(miss), 'table rows, words all found' if not tokmiss else 'MISSING ' + ' '.join(tokmiss[:5])))
    else: ok += 1
print(f'{ok}/{len(fs)} files: every line found in the raw extraction')
for x in fails[:8]: print('  FAIL', x)
# character completeness vs the pypdf line stream
pos = lambda m: next(i for i, l in enumerate(D) if (l[0], l[1], l[3], l[4]) == (m[0], m[1], m[3], m[4]))
X = json.load(open(sys.argv[4], encoding='utf-8'))
body = ''.join(l[4] for l in D[pos(X['pre']):pos(X['end'])] if l[3] not in ('run', 'pg'))
import collections
notes = json.load(open(os.path.join(out, 'notes.json'), encoding='utf-8'))['notes']
files = ''.join(open(os.path.join(out, f), encoding='utf-8').read() for f in fs) + ''.join(n['note'] for n in notes) + ''.join(l[4] for l in X['drop'])
a = collections.Counter(N(body)); b = collections.Counter(N(re.sub(r'^# ', '', files, flags=re.M)))
if X.get('dots_added'):  # headings are written 'N. Title'; these sections print no dot after the number
    b['.'] -= len(X['dots_added']); print('section numbers printed without a dot:', ', '.join(X['dots_added']))
print('chars: stream', sum(a.values()), 'files+notes+dropped headings', sum(b.values()), 'equal' if a == b else 'DIFFER',
      '| dropped:', dict(collections.Counter(l[3] for l in X['drop'])))
if a != b: print('  stream-only', dict((a - b).most_common(6)), 'files-only', dict((b - a).most_common(6)))
