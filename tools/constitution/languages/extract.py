"""Extract positioned, font-classified lines from a DoJ Constitution PDF.
usage: extract.py in.pdf out.json   -> [[page, y, x, cls, text], ...]
cls: run (running head), pg (page number), imp (Impact), bold, semi, num (BoldCond), body, other:<font>"""
import sys, json, re, pypdf
def cls_of(fn, fs, y=0):
    f = (fn or '').split('+')[-1]
    if f.endswith('Impact'): return 'imp'
    if f == 'SegoeUI-Bold': return 'imp' if fs >= 11 else 'bold' if fs >= 7.0 else 'semi'
    if f == 'SegoeUI' and fs < 5.5: return 'run'
    if f.startswith('SegoeUI') or f.startswith('TimesNewRoman'): return 'body'
    if f == 'MyriadPro-Bold': return 'bold'
    if f == 'MyriadPro-Semibold': return 'semi'
    if f == 'MyriadPro-BoldCond': return 'num'
    if f == 'MyriadPro-Regular' and (fs < 6.5 or y > 360): return 'run'
    if f == 'MyriadPro-Cond': return 'body'
    return 'other:' + f
r = pypdf.PdfReader(sys.argv[1]); out = []
for pi, p in enumerate(r.pages):
    runs = []
    def v(text, cm, tm, fd, fs):
        if not text.strip(): return
        x = tm[4]*cm[0]+tm[5]*cm[2]+cm[4]; y = tm[4]*cm[1]+tm[5]*cm[3]+cm[5]
        c = cls_of(fd.get('/BaseFont') if fd else None, fs*tm[0]*cm[0], y)
        if y > 378 and pi >= 4: c = 'run'
        if c == 'body' and y < 30 and re.fullmatch(r'\s*\d+\s*', text): c = 'pg'
        runs.append([pi+1, round(y, 1), round(x, 1), c, text])
    p.extract_text(visitor_text=v)
    # merge runs on the same baseline (within 1.5pt) into lines, keep order of first appearance by y desc, x asc
    lines = []
    for ru in sorted(runs, key=lambda t: (-t[1], t[2])):
        if lines and abs(lines[-1][1]-ru[1]) < 1.5 and lines[-1][3] in (ru[3], 'num') and ru[3] in ('body','num','semi') == (lines[-1][3] in ('body','num','semi')):
            L = lines[-1]; L[4] = L[4] + ' ' + ru[4]
            if L[3] == 'num': L[3] = 'num'
        elif lines and ru[3] in ('run', 'imp', 'bold') and lines[-1][3] == ru[3] and abs(lines[-1][1]-ru[1]) < 1.5:
            lines[-1][4] += ru[4]
        else:
            lines.append(list(ru))
    for L in lines: L[4] = re.sub(r'\s+', ' ', L[4]).strip()
    out += lines
import collections
ys = collections.Counter(L[1] for L in out if L[1] > 355 and L[0] > 4)
if ys:
    ty, n = ys.most_common(1)[0]
    if n > len(r.pages) / 3:
        for L in out:
            if L[0] > 4 and L[1] >= ty - 3.0 and L[3] != 'imp': L[3] = 'run'
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
