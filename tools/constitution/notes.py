"""Write constitution/constitution/notes.json: Schedule 6 transitional provisions spent by a fixed date in their own
words (30 April 1999), each checked to be present in schedule-06.md, and add one line to the folder README (stdlib).

    python -X utf8 tools/constitution/notes.py
"""
import json
from pathlib import Path
D = Path(__file__).resolve().parents[2] / 'constitution' / 'constitution'
SRC = 'https://www.justice.gov.za/legislation/constitution/SAConstitution-web-eng.pdf'
ITEMS = [
    ('Schedule 6, item 4(2)', 'must be regarded as having been elected under the new Constitution for a term that expires on 30 April 1999'),
    ('Schedule 6, item 4(3)', 'The National Assembly consists of 400 members for the duration of its term that expires on 30 April 1999'),
    ('Schedule 6, item 6(1)', 'No election of the National Assembly may be held before 30 April 1999'),
    ('Schedule 6, item 6(2)', 'Section 50(1) of the new Constitution is suspended until 30 April 1999.'),
    ('Schedule 6, item 9(2) and Annexure B', 'Until 30 April 1999, sections 84, 89, 90, 91, 93 and 96 of the new Constitution must be regarded to read as set out in Annexure B'),
    ('Schedule 6, item 10(2)', 'A provincial legislature as constituted in terms of subitem (1) must be regarded as having been elected under the new Constitution for a term that expires on 30 April 1999'),
    ('Schedule 6, item 10(3)', 'For the duration of its term that expires on 30 April 1999'),
]
s6 = (D / 'schedule-06.md').read_text('utf-8')
status = []
for prov, words in ITEMS:
    assert words in s6, prov
    status.append({'provision': prov, 'state': 'spent', 'by': 'own terms: "' + words + '"', 'date': '1999-04-30',
                   'source': SRC, 'basis': 'own terms; fixed date 1999-04-30 has passed'})
(D / 'notes.json').write_text(json.dumps({'status': status, 'notes': []}, ensure_ascii=False, indent=2) + '\n', 'utf-8', newline='\n')
LINE = '- `notes.json`: Schedule 6 transitional provisions spent on 30 April 1999 by their own terms (items 4(2)-(3), 6, 9(2), 10(2)-(3)).'
r = D / 'README.md'; t = r.read_text('utf-8')
if LINE not in t:
    r.write_text(t.rstrip('\n') + '\n\n' + LINE + '\n', 'utf-8', newline='\n')
print(f'{len(status)}/{len(ITEMS)} provisions found in schedule-06.md')
