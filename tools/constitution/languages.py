"""Recreate the texts of the Constitution in the ten official languages other than English
(constitution/constitution/<code>/), from the Department of Justice and Constitutional Development consolidations.

    python -X utf8 tools/constitution/languages.py SRC_DIR [REPO_DIR]

Needs pypdf and pdftotext (poppler or xpdf). For each language it downloads SAConstitution-web-<lang>.pdf into
SRC_DIR (unless present), then:
  extract.py  reads every text run with its page position and font (pypdf) and groups runs into lines;
  split.py    splits the line stream into preamble.md, section-NNN.md and schedule-*.md as in the English folder,
              by page position (the margin subsection numbers are misplaced in plain text extraction), and puts
              the printed amendment notes in notes.json;
  recase.py   takes letter case from pdftotext -raw (pypdf mis-cases some small-capital fonts);
  verify.py   checks the files against pdftotext -raw and the character count of the line stream;
and writes the folder's README.md. Prints the checks for each language.
"""
import hashlib, json, os, re, subprocess, sys, urllib.request
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'languages')
SRC = sys.argv[1]; REPO = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = 'https://www.justice.gov.za/legislation/constitution/SAConstitution-web-{}.pdf'
LANGS = [('afr', 'af', 'Afrikaans'), ('nde', 'nr', 'isiNdebele'), ('sep', 'nso', 'Sepedi'), ('set', 'tn', 'Setswana'),
         ('sot', 'st', 'Sesotho'), ('swa', 'ss', 'siSwati'), ('tso', 'ts', 'Xitsonga'), ('ven', 've', 'Tshivenda'),
         ('xho', 'xh', 'isiXhosa'), ('zul', 'zu', 'isiZulu')]
RETRIEVED = '2026-12-10'
README = """# Constitution of the Republic of South Africa, 1996: {name} text

The {name} text of the Constitution, as consolidated and published by the Department of Justice and Constitutional
Development: <{url}> (retrieved {ret}; sha256 `{sha}`).

Version: as amended up to and including the Constitution Seventeenth Amendment Act of 2012, which came into operation
on 23 August 2013 (Proclamation R. 35 of 2013, Government Gazette 36774 of 22 August 2013). Later amendments are not
in this text: section 6 here is the text before the Eighteenth Amendment. The current English text is in the parent
folder; by section 240, if the texts are inconsistent, the English text prevails.

Layout as in the English folder: `preamble.md`, one file per section (`section-001.md` ... `section-243.md`, with
`section-230-a.md`), and one per schedule and Schedule 6 annexure. Schedule and annexure titles are printed in display
capitals. The amendment notes printed in the text are in `notes.json`, verbatim, by provision; Schedules 6A and 6B
(repealed) appear there only. Tables (section 37, Schedule 6, Schedule 7) are read row by row.

Check: {nsec} sections, the preamble and {nsch} schedule files, as in the English folder; every character of the
extracted text is in one file or in notes.json; {found} lines found verbatim in an independent extraction (the
others are table rows whose cells that extraction reads in another order). `python -X utf8
tools/constitution/languages.py SRC_DIR` recreates this folder.
"""
def run(*a):
    r = subprocess.run([sys.executable, '-X', 'utf8', *a], capture_output=True, text=True, encoding='utf-8')
    if r.returncode: sys.exit(r.stderr)
    return r.stdout.strip()
os.makedirs(SRC, exist_ok=True)
for lang, code, name in LANGS:
    url = BASE.format(lang); pdf = os.path.join(SRC, lang + '.pdf')
    if not os.path.exists(pdf):
        with urllib.request.urlopen(url, timeout=120) as r, open(pdf, 'wb') as f: f.write(r.read())
    sha = hashlib.sha256(open(pdf, 'rb').read()).hexdigest()
    w = os.path.join(SRC, 'work-' + lang); os.makedirs(w, exist_ok=True)
    raw = os.path.join(w, 'raw.txt'); lj = os.path.join(w, 'lines.json'); rec = os.path.join(w, 'record.json')
    subprocess.run(['pdftotext', '-raw', '-enc', 'UTF-8', pdf, raw], check=True)
    out = os.path.join(REPO, 'constitution', 'constitution', code)
    run(os.path.join(T, 'extract.py'), pdf, lj)
    s1 = run(os.path.join(T, 'split.py'), lj, out, rec)
    s2 = run(os.path.join(T, 'recase.py'), raw, out, lj)
    s3 = run(os.path.join(T, 'verify.py'), raw, out, lj, rec)
    n = json.load(open(os.path.join(out, 'notes.json'), encoding='utf-8'))
    n = {'status': [], 'notes': [dict(x, source=url) for x in n['notes']]}
    json.dump(n, open(os.path.join(out, 'notes.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=2)
    open(os.path.join(out, 'notes.json'), 'a', encoding='utf-8', newline='\n').write('\n')
    fs = [f for f in os.listdir(out) if f.endswith('.md') and f != 'README.md']
    found = re.search(r'(\d+/\d+) lines located', s2).group(1)
    open(os.path.join(out, 'README.md'), 'w', encoding='utf-8', newline='\n').write(README.format(
        name=name, url=url, ret=RETRIEVED, sha=sha, nsec=sum(f.startswith('section') for f in fs),
        nsch=sum(f.startswith('schedule') for f in fs), found=found))
    print(code, '|', s1, '|', s2.split(';')[0], '|', ' / '.join(l for l in s3.splitlines() if not l.startswith('  ')))
