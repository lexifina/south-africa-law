"""Restore letter case from pdftotext -raw (pypdf mis-cases some small-capital fonts).
usage: recase.py raw.txt outdir lines.json
Every line except schedule titles and all-capital display headings is located (whitespace removed, lower-cased)
in the raw text, following document order, and takes the raw text's characters. Prints counts."""
import sys, os, re, json
raw, out, lj = sys.argv[1:4]
D = json.load(open(lj, encoding='utf-8'))
heads = {re.sub(r'\s+', '', l[4]) for l in D if l[3] == 'run'}
keep = []
for pg in open(raw, encoding='utf-8').read().split('\f'):
    for l in pg.splitlines():
        s = re.sub(r'\s+', '', l)
        if not s or re.fullmatch(r'\d{1,3}', s) or s in heads: continue
        keep.append(s)
R = ''.join(keep); Rl = R.lower(); RW = set(open(raw, encoding='utf-8').read().split()); assert len(R) == len(Rl)
def order(f):
    if f == 'preamble.md': return (0, '')
    if f.startswith('section'): return (1, f)
    return (2, f)
fs = sorted((f for f in os.listdir(out) if f.endswith('.md') and f != 'README.md'), key=order)
cur = 0; tot = found = changed = 0; miss = []
for f in fs:
    p = os.path.join(out, f); L = open(p, encoding='utf-8').read().split('\n')
    for i, l in enumerate(L):
        if not l.strip(): continue
        pre = ''
        if i == 0:
            m = re.match(r'(# \d+[A-Z]?\. )(.*)', l)
            if not m: continue
            pre, l = m.group(1), m.group(2)
        elif l == l.upper() and l != l.lower(): continue
        tot += 1
        t = re.sub(r'\s+', '', l).lower()
        k = Rl.find(t, cur)
        if k < 0: k = Rl.find(t)
        if k < 0:
            miss.append((f, l[:50]))
            if any(w not in RW and w not in R for w in l.split()) and all(w.lower() in Rl for w in l.split()):
                L[i] = l.upper(); changed += 1  # display small capitals in a table header
            continue
        found += 1; cur = k + len(t)
        src = iter(R[k:k+len(t)])
        nl = ''.join(c if c.isspace() else next(src) for c in l)
        if nl != l: changed += 1
        L[i] = pre + nl
    open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
print(f'{found}/{tot} lines located in the raw text (case taken from it; {changed} re-cased); not located: {len(miss)}', miss[:3])
