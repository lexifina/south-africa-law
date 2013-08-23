"""Split a DoJ language consolidation of the Constitution into one Markdown file per provision.
usage: split.py lines.json outdir record.json
lines.json from extract.py. Writes preamble.md, section-NNN.md (sections listed in eng-sections.txt, the English
files' order), schedule-*.md and notes.json (the printed amendment notes, verbatim, by provision) to outdir, and to
record.json the first/last stream lines and the headings dropped (chapter and part headings), for verify.py.
Sections start at a margin line with the expected number that follows a margin heading; the heading lines are taken
by page position, so the source's misplaced margin subsection numbers do not matter. Schedule and annexure titles
are printed in display capitals and are written in capitals. Schedules 6A and 6B (repealed) keep only their notes."""
import sys, json, re, os
D = json.load(open(sys.argv[1], encoding='utf-8'))
out = sys.argv[2]; os.makedirs(out, exist_ok=True)
D = [l for l in D if l[3] not in ('run', 'pg')] , D
D, ALL = D
import collections
mins = collections.defaultdict(list)
for l in D:
    if l[3] in ('body', 'semi', 'num') and l[1] > 40: mins[l[0]].append(l[2])
top = [m for m, c in collections.Counter(min(v) for v in mins.values()).most_common(2)]
def pmarg(p):
    m = min(mins.get(p, [0]))
    c = [t for t in top if t <= m + 1]
    return max(c) if c else m
marg = {p: pmarg(p) for p in set(l[0] for l in D)}
for l in D: l[2] = round(l[2] - marg[l[0]], 1)
runheads = {}
for l in ALL:
    if l[3] == 'run': runheads.setdefault(l[0], l[4])
# regions by Impact headings
imps = [i for i, l in enumerate(D) if l[3] == 'imp' and l[0] > 4]
c1 = next(n for n, i in enumerate(imps) if re.search(r'\b1$', D[i][4]) and re.search(r'\b2$', D[imps[n+1]][4]))
chap = imps[c1:c1+14]
assert [re.search(r'(\d+)$', D[i][4]).group(1) for i in chap] == [str(n) for n in range(1, 15)], [D[i][4] for i in chap]
pre = imps[c1-1]
sch, labels = [], []
for i in imps[c1+14:]:
    m = re.search(r'(\d+[A-Za-z]?|\b[A-Da-d])$', D[i][4])
    if m or len(labels) == 14:
        sch.append(i); labels.append(m.group(1).upper() if m else D[i][4])
    if len(labels) == 15: break
keys = ['01', '01a', '02', '03', '04', '05', '06', '06-annexure-a', '06-annexure-b', '06-annexure-c', '06-annexure-d', '06a', '06b', '07', 'index']
assert labels[:14] == ['1', '1A', '2', '3', '4', '5', '6', 'A', 'B', 'C', 'D', '6A', '6B', '7'], labels
ENG = [l.strip() for l in open(os.path.join(os.path.dirname(__file__), 'eng-sections.txt'))]
PARA = re.compile(r'^(\(\d+[A-Z]?\)|\([a-z]{1,5}\)|\([A-Z]{1,3}\)|[“"‘]|•|\d+[A-Z]?\.\s)')
files, notes, order = {}, [], []
def paras(lines):
    ps, px, note, x0, prevsemi_ = [], None, False, None, False
    for l in lines:
        t, x = l[4], l[2]
        if note:
            ps[-1] += ' ' + t; note = not t.endswith((']', '.)')); continue
        if t.startswith('['):
            ps.append(t); note = not t.endswith((']', '.)')); px = None; continue
        if not ps or px is None or PARA.match(t) or x < px - 2 or abs(x - x0) < 1 or l[3] == 'semi' or prevsemi_ or ps[-1].startswith('['):
            ps.append(t); x0 = x
        else:
            ps[-1] += ' ' + t
        px = x; prevsemi_ = l[3] == 'semi'
    return ps
def emit(key, title, lines, prov):
    body, ns = [], []
    for p in paras(lines):
        (ns if p.startswith('[') else body).append(p)
    files[key] = '# ' + title + '\n' + '\n'.join(body) + '\n'
    for n in ns: notes.append({'provision': prov, 'note': n})
    order.append(key)
# preamble
DROP = []
emit('preamble', D[pre][4].upper(), D[pre+1:chap[0]], 'preamble')
# sections
seclines = []
for idx in range(chap[0], sch[0]):
    l = D[idx]
    if l[3] == 'imp': DROP.append(l); continue
    if l[3] == 'bold' and (abs(l[2]) > 1.5 or D[idx-1][3] in ('imp', 'bold')): DROP.append(l); continue
    seclines.append(l)
innote, isnote = False, []
for l in seclines:
    t = l[4]
    isnote.append(innote or t.startswith('['))
    innote = (innote or t.startswith('[')) and not t.endswith((']', '.)'))
SNUM = re.compile(r'^(\d+[A-Z](?=[\s.])|\d+(?=\s?\.)|\d+(?=\s+\())\s?\.?(\s|$)')
def ishead(j):
    l = seclines[j]
    return not isnote[j] and abs(l[2]) < 1.5 and not re.match(r'^[\(\[\d“"•]', l[4])
def prevreal(j):
    j -= 1
    while j >= 0 and isnote[j]: j -= 1
    return j
starts, k = [], 0
for j, l in enumerate(seclines):
    if k < len(ENG) and not isnote[j] and abs(l[2]) < 1.5 and prevreal(j) >= 0 and ishead(prevreal(j)):
        m = SNUM.match(l[4])
        if m and m.group(1) == ENG[k]:
            h = prevreal(j)
            while h > 0 and ishead(h - 1): h -= 1
            gap = lambda q: 99 if q == 0 or seclines[q-1][0] != seclines[q][0] else seclines[q-1][1] - seclines[q][1]
            while h < prevreal(j) and gap(h) < 14: h += 1
            starts.append((ENG[k], h, j)); k += 1
assert k == len(ENG), ('sections found', k, ENG[k] if k < len(ENG) else None)
for n, (num, h, j) in enumerate(starts):
    end = starts[n+1][1] if n + 1 < len(starts) else len(seclines)
    hl = [l for jj, l in enumerate(seclines[h:j], h) if not isnote[jj]]
    head = ' '.join(l[4] for l in hl)
    pre_notes = [l for jj, l in enumerate(seclines[h:j], h) if isnote[jj]]
    l0 = list(seclines[j]); l0[4] = SNUM.sub('', l0[4]).strip(); l0[3] = 'body'
    lines = pre_notes + ([l0] if l0[4] else []) + seclines[j+1:end]
    fn = 'section-' + (num[:-1].zfill(3) + '-' + num[-1].lower() if num[-1].isalpha() else num.zfill(3))
    emit(fn, f'{num}. {head}', lines, f's. {num}')
# schedules
for n, i in enumerate(sch[:-1]):
    key = keys[n]; end = sch[n+1]
    lines = D[i+1:end]
    if key in ('06a', '06b'):
        DROP.append(D[i])
        for p in paras(lines):
            if p.startswith('['): notes.append({'provision': 'schedule ' + labels[n], 'note': p})
            else: DROP.append([0, 0, 0, 'imp', p])
        continue
    nb = 1
    while key != '07' and nb < len(lines) and lines[nb][3] == 'bold' and lines[nb][0] == lines[nb-1][0] and lines[nb-1][1] - lines[nb][1] < 12: nb += 1
    title = D[i][4].upper() + ': ' + ' '.join(l[4].upper() for l in lines[:nb])
    assert all(l[3] == 'bold' for l in lines[:nb]), key
    body = [[l[0], l[1], l[2], 'semi', l[4].upper()] if l[3] == 'bold' else l for l in lines[nb:]]
    emit('schedule-' + key, title, body, 'schedule ' + labels[n])
for k in order:
    open(os.path.join(out, k + '.md'), 'w', encoding='utf-8', newline='\n').write(files[k])
json.dump({'notes': notes}, open(os.path.join(out, 'notes.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=2)
open(os.path.join(out, 'notes.json'), 'a', encoding='utf-8', newline='\n').write('\n')
if len(sys.argv) > 3: json.dump({'pre': D[pre], 'end': D[sch[-1]], 'drop': DROP, 'dots_added': [n for n, h, j in starts if '.' not in SNUM.match(seclines[j][4]).group(0)]}, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False)
print(len(order), 'files;', len(notes), 'notes;', sum(1 for k in order if k.startswith('section')), 'sections')
