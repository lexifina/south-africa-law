"""Write Schedule 6 Annexures A-D of the Constitution from the Department of Justice consolidation (pdftotext -layout).
usage: annex.py <web-eng.txt> <outdir>   (called by append.py)"""
import re, sys, os
L = open(sys.argv[1], encoding='utf-8').read().splitlines()
out = sys.argv[2]
start = {k: next(i for i, l in enumerate(L) if l.strip() == f'ANNEXURE {k}') for k in 'ABCD'}
end6a = next(i for i, l in enumerate(L) if l.strip() == 'SCHEDULE 6A' and i > start['D'])
bounds = [(k, start[k], ([start[x] for x in 'ABCD' if start[x] > start[k]] or [end6a])[0]) for k in 'ABCD']
NEW = re.compile(r'^(\d+[A-Z]?\.|\(\d+[A-Z]?\)|\([a-z]{1,4}\)|“\d+[A-Z]?\.|“\(\d+[A-Z]?\)|“\([a-z]{1,4}\)|“[A-Z][^.;:,]{0,60}$|\[)')
src_words, file_words = [], []
for k, a, b in bounds:
    paras = []
    for l in L[a + 1:b]:
        s = l.strip()
        if not s or re.fullmatch(r'\d{1,3}', s) or s == f'Annexure {k}' or re.fullmatch(r'Annexure [A-D]', s):
            continue
        src_words += s.split()
        if not paras or NEW.match(s):
            paras.append(s)
        else:
            paras[-1] = paras[-1][:-1] + s if paras[-1].endswith('-') and paras[-1][-2:-1].isalpha() and s[:1].islower() else paras[-1] + ' ' + s
    title = paras.pop(0)
    text = f'# Schedule 6, Annexure {k}\n\n{title}\n\n' + '\n'.join(paras) + '\n'
    open(os.path.join(out, f'schedule-06-annexure-{k.lower()}.md'), 'w', encoding='utf-8', newline='\n').write(text)
    fw = text.split('\n', 2)[2].split()
    file_words += fw
    print(k, len(paras), 'paragraphs', len(fw), 'words')
j = lambda w: re.sub(r'-', '', ''.join(w))
print('word stream equal (hyphen-joins aside):', j(src_words) == j(file_words), len(src_words), len(file_words))
