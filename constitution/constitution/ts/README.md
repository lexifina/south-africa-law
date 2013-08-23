# Constitution of the Republic of South Africa, 1996: Xitsonga text

The Xitsonga text of the Constitution, as consolidated and published by the Department of Justice and Constitutional
Development: <https://www.justice.gov.za/legislation/constitution/SAConstitution-web-tso.pdf> (retrieved 2026-12-10; sha256 `8ec7c5cf171f7832851185eb1dc65ba9d6ee64fea110d0c7c3e1884be18d86ee`).

Version: as amended up to and including the Constitution Seventeenth Amendment Act of 2012, which came into operation
on 23 August 2013 (Proclamation R. 35 of 2013, Government Gazette 36774 of 22 August 2013). Later amendments are not
in this text: section 6 here is the text before the Eighteenth Amendment. The current English text is in the parent
folder; by section 240, if the texts are inconsistent, the English text prevails.

Layout as in the English folder: `preamble.md`, one file per section (`section-001.md` ... `section-243.md`, with
`section-230-a.md`), and one per schedule and Schedule 6 annexure. Schedule and annexure titles are printed in display
capitals. The amendment notes printed in the text are in `notes.json`, verbatim, by provision; Schedules 6A and 6B
(repealed) appear there only. Tables (section 37, Schedule 6, Schedule 7) are read row by row.

Check: 244 sections, the preamble and 12 schedule files, as in the English folder; every character of the
extracted text is in one file or in notes.json; 2546/2567 lines found verbatim in an independent extraction (the
others are table rows whose cells that extraction reads in another order). `python -X utf8
tools/constitution/languages.py SRC_DIR` recreates this folder.
