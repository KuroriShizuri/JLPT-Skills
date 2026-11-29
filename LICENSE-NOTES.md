# LICENSE-NOTES — JLPT-Skills full-content scrape

Staging: `~/workspace/jlpt-scrape-full/` (scraped 2026-11-28).
This file states the terms under which the scraped content is held and may be
used. It is the basis for the attribution section in the JLPT-Skills repo README.

## Use

- **Non-commercial, educational, open-source use only.** JLPT-Skills is a free,
  open-source learning bundle. No part of the scraped content may be sold, put
  behind a paywall, or used in a paid product or course.
- **Attribution is mandatory.** Every source is cited in the repo README
  (see `ATTRIBUTION-README-BLOCK.md` for the exact block). The per-file
  provenance is in `MANIFEST-FULL.md`.
- **Respect the strictest upstream terms.** Where sources disagree, the most
  restrictive applicable term wins for that source's content.

## The Minna no Nihongo / 3A Corporation note (read this first)

The Minna no Nihongo vocabulary in this scrape comes from two places:

1. **vitto4/MinnaNoDS** (`minnanods/minna-no-ds.yaml`, 2,692 entries, 50 lessons).
2. **tianxingleo/dlut-nihongo-quiz** (question banks built on Minna lessons 26–36,
   plus exam/homework material) and **k1ng440/minna-no-nihongo-anki**
   (deck data whose ordering/lesson grouping follows Minna).

The author's own warning in the MinnaNoDS README (quoted verbatim):

> The selection of words and their respective translations are the sole property
> of 3A Corporation. This dataset and subsequent projects that depend on it shall
> only be used *in conjunction with* — and not *as a substitute for* — the books;
> so as to not cause any financial harm to the IP owners. No commercial use of
> this file shall be admissible.

And from the dlut-nihongo-quiz README (translated from the original Chinese):

> Question content is copyrighted by the original publishers (Minna no Nihongo,
> 3A Corporation / スリーエーネットワーク, DLUT course material, public question
> banks). This project uses it only for study, exchange and personal review
> (fair use), not for any commercial purpose. If a rights holder objects, the
> content will be removed within 48 hours of confirmation.

**What this means for JLPT-Skills:**

- The Minna vocabulary/question data in the bundle is a **study companion to the
  books**, not a replacement for them. Users are expected to own or use the
  Minna no Nihongo Shokyū I & II textbooks alongside it.
- The grammar-syllabus table (`jlpt/data/minna/minna-grammar-syllabus.csv`,
  new in v2.0.3) is a **bundle-authored compilation**: lesson-by-lesson
  pattern names verified against public lesson lists, with original example
  sentences written to follow the textbook sentence patterns — it is not
  copied textbook text, except the kaiwa chapter-title sentences (Bab 31,
  32, 34, 36, 37, 39, 40, 45, 46, 47, 48), which are quoted as chapter
  titles and marked in the note column.
- **No commercial use** of the Minna-derived data, ever.
- If 3A Corporation or any rights holder asks for removal, the affected data is
  removed promptly (same 48-hour standard the dlut repo states).
- The dataset *structure* (YAML schema, lesson mapping) is vitto4's own work;
  the *word selection and translations* are 3A's.

## License map (per source)

| Source | License / terms |
|---|---|
| vitto4/MinnaNoDS | No license (deliberate). Content © 3A Corporation; use with the books only; no commercial use. |
| elzup/jlpt-word-list | MIT (repo). Data via chyyran/jlpt-anki-decks, based on tanos.co.uk. |
| Bluskyo/JLPT_Vocabulary | Repo MIT. Data CC-BY (tanos.co.uk, Jonathan Waller). |
| Ralphbupt/japanese-grammar (jpnotes.dev) | Content CC BY-NC 4.0 (credit jpnotes.dev); code MIT. |
| tristcoil/hanabira.org | MIT. |
| tianxingleo/dlut-nihongo-quiz | Code Apache-2.0. Questions © original publishers; fair use, study/review only; not commercial. |
| bonavida/noken | No license file. Used with attribution, non-commercial. |
| k1ng440/minna-no-nihongo-anki | Code MIT. Deck data CC BY-SA 4.0 (EDRDG/JMdict); KanjiVG CC BY-SA 3.0; Tatoeba CC BY 2.0 FR; kanjium CC0; Minna © 3A Corporation. |
| sandraschi/learnbot-mcp | MIT. |
| Farhodoff/kaiwa.live | MIT per README badge (no LICENSE file in repo). |
| vitto4/hifumi | MPL-2.0. |
| josephNg95/minna_no_nihongo | No license. Vocabulary database not in the repo. |
| AnkS4/Reikun | Apache-2.0. Data: JMdict + KANJIDIC2 (EDRDG). |
| github.com/topics/jlpt-n5 | Index page only (no content taken). |

## Share-alike notes

- CC BY-SA content (k1ng440 deck data via JMdict/EDRDG, KanjiVG) must stay
  under the same share-alike terms if redistributed — keep the attribution
  and the CC BY-SA notice with it.
- CC BY-NC content (jpnotes) must not be used commercially — consistent with
  the non-commercial rule above.
- MIT / Apache-2.0 / MPL-2.0 content: keep the license notices with the files.

## What is NOT in this scrape

- No audio, images, or binaries (.mp3, .svg media, .apkg, .apk).
- No application source code (per the bundle rule: skills, tools, MCP, data —
  no apps). The k1ng440 `src/*.py` files are included only as a pipeline
  specification reference and were never executed.
