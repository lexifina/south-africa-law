"""Split the gov.za consolidated text of the Constitution of the Republic of South Africa Act 200 of 1993 (one text
line per HTML block, as written by interim.py) into one file per section, Schedule and the Memorandum.
    python interim_split.py TEXT OUTDIR"""
import os, re, sys
L = open(sys.argv[1], encoding='utf8').read().split('\n')
out = sys.argv[2]
start = next(i for i, l in enumerate(L) if l.startswith('CONSTITUTION OF THE REPUBLIC OF SOUTH AFRICA ACT 200 OF 1993'))
memo = max(i for i, l in enumerate(L) if l.startswith('MEMORANDUM OF AGREEMENT FOR RECONCILIATION'))
end = next(i for i in range(memo, len(L)) if L[i].strip() == 'Share this page')
L = L[start:end]
files, cur, name = [], [], 'front-matter'
# index entries whose wording differs from the section heading (and Chapter 11's index entry for Chapter 11A)
INDEX_VARIANTS = {'Powers, privileges and immunities of Parliament and benefits of members',
                  'Composition of provincial legislative', 'Duration and dissolution of provincial legislature',
                  'Powers, privileges and immunities of provincial legislature and benefits of members',
                  'CHAPTER 11A', 'A Volkstaat Council', 'Transitional arrangements: Pensions of political office-bearers'}
# chapter index entries without numbers are section titles: lines equal to a 'N Title' line's title
titles = {mm.group(1) for mm in (re.match(r'^\d+[A-Z]? (\S.*)$', x) for x in L) if mm}
order = []
def flush():
    if cur:
        files.append((name, cur[:]))
quick = False
held = []
exp = 1
i = 0
while i < len(L):
    l = L[i]
    if l.lower().startswith('quick index to sections'):
        quick = True; i += 1; continue
    m = re.match(r'^(\d+)([A-Z]?) (\S.*)$', l)
    if quick:
        nxt = L[i + 1] if i + 1 < len(L) else ''
        if re.fullmatch(r'\d+[A-Z]?', l):
            i += 2; continue
        if m and not (int(m.group(1)) == exp and not m.group(2) and not re.match(r'^\d+[A-Z]?( |$)', nxt)):
            i += 1; continue
        if not m:
            if l not in titles and l not in INDEX_VARIANTS:
                held.append(l)
            i += 1; continue
    if m and int(m.group(1)) in (exp, exp - 1) and (m.group(2) or int(m.group(1)) == exp) and not l.startswith(m.group(1) + ' of '):
        quick = False
        flush(); n = int(m.group(1)); exp = n + 1
        name = 'section-%03d%s' % (n, m.group(2).lower())
        cur = ['# s. %d%s' % (n, m.group(2))] + held + [m.group(3)]; held.clear(); order.append(name); i += 1; continue
    ms = re.match(r'^Schedule (\d+)$', l)
    if ms and exp > 250:
        flush(); name = 'schedule-%02d' % int(ms.group(1)); cur = ['# Schedule %s' % ms.group(1)]; i += 1; continue
    if l.startswith('MEMORANDUM OF AGREEMENT FOR RECONCILIATION'):
        flush(); name = 'memorandum'; cur = ['# Memorandum of Agreement (19 April 1994)', l]; i += 1; continue
    if re.match(r'^CHAPTER \d+[A-Z]?( [A-Z ]+)?$', l) and name.startswith('section'):
        # a chapter heading and its title line open the next section's file
        pend = [l] if ' ' in l[8:] else [l, L[i + 1]]; i += len(pend); quick = False
        while i < len(L) and (not L[i].strip() or L[i].startswith('[Chapter')):
            if L[i].strip():
                pend.append(L[i])
            i += 1
        held.extend(pend); continue
    if held and name.startswith('section') and cur and len(cur) == 2 and False:
        pass
    cur.append(l); i += 1
flush()
os.makedirs(out, exist_ok=True)
seen = set()
for n, c in files:
    assert n not in seen, n; seen.add(n)
    open(os.path.join(out, n + '.md'), 'w', encoding='utf8', newline='\n').write('\n'.join(c).strip() + '\n')
secs = [n for n, _ in files if n.startswith('section')]
print(len(files), 'files', len(secs), 'sections', secs[:2], secs[-2:], [n for n, _ in files if not n.startswith('section')])
