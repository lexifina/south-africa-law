"""Check act/1993/200 files line by line against the gov.za text (lines in order). Prints the source lines that are in
no file; they should be only the chapter index entries ('Quick Index to Sections' blocks) and 'Schedule N' headings
(held as '# Schedule N'), plus the section numbers held in '# s. N'.
    python interim_check.py SOURCE.txt DIR"""
import os, re, sys
src, d = sys.argv[1], sys.argv[2]
L = open(src, encoding='utf8').read().split('\n')
start = next(i for i, l in enumerate(L) if l.startswith('CONSTITUTION OF THE REPUBLIC OF SOUTH AFRICA ACT 200 OF 1993'))
end = next(i for i in range(start, len(L)) if L[i].strip() == 'Share this page')
L = L[start:end]
key = lambda f: (0 if f.startswith('front') else 1 if f.startswith('section') else 2 if f.startswith('schedule') else 3, f)
got = []
for f in sorted(os.listdir(d), key=key):
    t = open(os.path.join(d, f), encoding='utf8').read().rstrip('\n').split('\n')
    sec = re.match(r'section-0*(\d+[a-z]?)', f)
    k = 0
    for l in t:
        if re.match(r'# (s\. |Schedule \d+$|Memorandum of Agreement)', l):
            continue
        k += 1
        # the section number is held in the '# s. N' line: the title line may carry it in the source
        got.append((l, sec.group(1).upper() + ' ' + l) if sec and k <= 5 else (l,))
j = 0; skipped = []; prev = ''
for l in L:
    if re.fullmatch(r'\d+[A-Z]?', prev):
        prev = '#'; skipped.append('IDX ' + l); continue
    prev = l
    if j < len(got) and l in got[j]:
        j += 1
    else:
        skipped.append(l)
print('file lines', len(got), 'matched in order', j, 'source lines', len(L), 'not in files', len(skipped))
from interim_variants import INDEX_VARIANTS
titles = {mm.group(1) for mm in (re.match(r'^\d+[A-Z]? (\S.*)$', x) for x in L) if mm}
other = [l for l in skipped if not (l[4:] in INDEX_VARIANTS or l in INDEX_VARIANTS or l in titles or l.startswith('IDX ') or re.fullmatch(r'\d+[A-Z]?( \S.*)?', l) or l.lower().startswith('quick index to sections') or re.fullmatch(r'Schedule \d', l))]
print('skipped lines that are not index entries / schedule headings:', len(other))
print('first unmatched file line:', got[j][:100] if j < len(got) else None)
for l in other[:40]: print('  ', l[:120])
