# JLPT-Skills v2.0.0

> Baca versi Bahasa Indonesia: [README-ID.md](README-ID.md)

A skill + tools + data bundle for checking and adjusting Japanese text to a
target JLPT level (N5–N1, default N4).

**This bundle's rule: zero redirects, no apps.** No step opens anyone's
website, and no app is recommended. The bundle contains only: skills, tools
(scripts + Rust CLI + MCP server), data, and documents. All tools work
offline, with no account, no API key, and no network.

## Contents

```
JLPT-Skills/
├── README.md                    # this file (English; shown by default on GitHub)
├── README-ID.md                 # Bahasa Indonesia version
├── LICENSE-NOTES.md             # licenses + non-commercial rules for all data
├── jlpt/                        # jlpt skill (N5–N1, level = parameter)
│   ├── SKILL.md
│   ├── README-UNTUK-AGENT.txt
│   ├── references/
│   │   ├── level-n5.md
│   │   ├── level-n3.md
│   │   ├── level-n2-n1.md
│   │   ├── sources.md           # data provenance (the only file with URLs)
│   │   ├── minna-lesson-map.md  # word → Minna lesson → JLPT level
│   │   └── jpnotes-lessons/     # 93 jpnotes lessons + 5 lists + 31 guides
│   ├── scripts/
│   │   └── metrik.py            # main diagnostic (Python, --level N5-N1)
│   └── data/                    # see jlpt/data/README.md for full counts
│       ├── vocab-n5-min.csv     # 718 N5 words (elzup/jlpt-word-list)
│       ├── vocab-n4-min.csv     # 668 N4 words (elzup/jlpt-word-list)
│       ├── vocab-combined-index.csv  # 14,995 unique words, 6 sources (deduped)
│       ├── vocab/               # vocabulary per source (Bluskyo, elzup, kaiwa.live, noken)
│       ├── kanji/               # Bluskyo kanji 2,211 + kaiwa.live strokes 2,061
│       ├── grammar/             # combined grammar index 993 patterns + hanabira + jpnotes
│       ├── minna/               # MinnaNoDS 2,692 + k1ng440 2,156 + per-lesson counts
│       ├── noken/               # N5 lessons/kanji/verbs/references (205 files)
│       ├── curriculum/          # kaiwa.live curriculum 140 lessons + Minna 50
│       └── practice/            # jpnotes question bank 19,382 + DLUT 3,489 + exercise design
├── humanizer-jepang/            # humanizer-jepang skill (N4, in depth)
│   ├── SKILL.md
│   ├── README-UNTUK-AGENT.txt
│   ├── references/
│   │   ├── jlpt-n4-grammar.md
│   │   ├── jlpt-n3plus-flags.md
│   │   ├── ai-tells-jepang.md
│   │   └── sources.md
│   └── scripts/
│       └── metrik.py            # N4 diagnostic
├── docs/
│   ├── flowchart.md             # full workflow (Mermaid)
│   └── patterns.md              # patterns & methods (Rust gate, learning flow, curriculum)
├── mcp/
│   ├── server.py                # MCP stdio server (stdlib only)
│   ├── README.md
│   └── tests/smoke_test.py
└── tools/
    └── jlpt-check-rs/           # Rust CLI, a port of metrik.py (std-only)
        ├── Cargo.toml
        ├── src/main.rs
        ├── README.md
        └── tests/
            ├── golden/          # recorded Python output (7 vectors)
            └── run_golden.sh
```

## Installation (for the agent)

1. Extract this zip into `~/workspace/custom-skills/` so it becomes
   `~/workspace/custom-skills/jlpt/` and
   `~/workspace/custom-skills/humanizer-jepang/`.
2. Read `jlpt/SKILL.md` to the end, then `jlpt/references/sources.md`.
3. Test the metrics:
   ```
   python3 ~/workspace/custom-skills/jlpt/scripts/metrik.py --level N4 <japanese-text-file>
   ```
   or build the Rust CLI (`tools/jlpt-check-rs/`, see its README) and use
   `jlpt-check --level N4 <file>`.
4. MCP server (optional): `python3 mcp/server.py` — the `analyze` tool
   (everything at once — use this first), `check_text`, `vocab_level`,
   `minna_lesson`, `rewrite_guide`.
5. Report the results to the user: the skill version, the metric test results
   on the examples in SKILL.md, and whether the skill is ready to use.

## Core principles

Level calibration is the humanizer: AI text reads as AI not because it is
wrong, but because it is too perfect — N3–N1 grammar, dense kanji,
uniformly neat sentences. This skill checks and lowers text to the target
level (default N4) with the same rules for all levels N5–N1.

**Principle: optimal, not cheap.** Optimal = fast + economical + performant,
all three at once, with NO trade-offs. "Cheap" alone means cutting corners
(shrinking data, skipping checks, weakening tests) — that is forbidden in
this repo. Efficiency only from means that sacrifice nothing: dict lookup
(not scanning), the `analyze` tool in a single call, fast Rust, a lean
SKILL.md + details in references, golden-test parity.

**This repo is about language — translation quality and level accuracy
cannot be traded for speed or size.** No accuracy trade-off anywhere: level
decisions must be sourced (the per-source table), rewrites must preserve
meaning/numbers/names (the humanizer's 4 promises), no pattern's level is
guessed.

## Testing (v2.0.0)

- Python `metrik.py` (jlpt): uji-ai N5=4, N4=4, N3=0, N2=0, N1=0;
  uji-n4 N4=0, N5=0; kamishibai N4=17, N5=52, N3=5, N2=3, N1=3;
  synthetic N1 text N2=3 (native 〜なり ×2 + 〜べし ×1), N1=0.
- False-positive vectors (U1–U3, round 4): **24/24 pass** (Python + Rust)
  (`bash tools/jlpt-check-rs/tests/run_false_positives.sh`).
- Python `metrik.py` (humanizer-jepang): uji-ai level 4 + naturalness
  1, score 32 (`light_pass`); uji-n4 0/0/0; kamishibai level 17 +
  naturalness 12, score 100 (`full_pass`).
- Rust `jlpt-check`: **all 7 golden vectors IDENTICAL** to Python
  (`bash tools/jlpt-check-rs/tests/run_golden.sh`); binary 545,080 bytes.
- MCP: smoke test passes — **19/19 checks** (`initialize`, `tools/list`, and all five tools
  (`analyze`, `check_text`, `vocab_level`, `minna_lesson`,
  `rewrite_guide`), including `analyze` (level 4 + naturalness 3 +
  score 88 on the test text) and clear error messages for wrong arguments.
- Level consistency: `tools/check_consistency.py` — 42 patterns checked
  across jlpt metrik.py, humanizer-jepang metrik.py, main.rs,
  `level-per-source.csv`, and the combined grammar index:
  **0 mismatches**.
- Agent self-test (`docs/agent-self-test.md`): PASSED round 2 —
  uji-ai = exact new numbers, uji-n4 = 0, mixed text = correct routing
  + rewrite passes all 4 quality checks (same meaning, numbers/names
  intact, N4 level, natural).

## Known limitations

- **〜なら guard:** なら followed by な, ず, ぬ, or ん is skipped
  (ならない, ならなかった, ならず, ならぬ, ならん), so なら +
  なんでも written in hiragana is NOT detected (false negative), and
  ならう / ならべる written in hiragana can be falsely detected.
  See `jlpt/scripts/metrik.py` (`guard_nara`) and
  `tools/jlpt-check-rs/src/main.rs` (`Guard::Nara`).
- **〜んだ guard:** past-tense む/ぶ/ぬ verbs (読んだ) are NOT flagged.
  Remaining false positives: hiragana-written verb stems ending in
  す/つ/う (すんだ, すすんだ, つつんだ, うんだ). Kanji-written forms
  (住んだ, 済んだ, 産んだ) are NOT flagged — the character before んだ
  is kanji, outside the guard set. "なんだ" is ambiguous between 何だ
  (exclamation, e.g. 「なんだと!?」) and な-adjective + explanatory んだ;
  the kamishibai N5 count (52) is unchanged.
- **Coverage gaps (not bugs):** the detector has no entries for
  〜ために (Minna lesson 42), 〜際に, and bare 〜ず — they are never
  flagged at any level. Noted here so nobody mistakes silence for
  "this text is clean".
- **JA-WR-21 does not yet count な endings** as plain-form endings
  (see `humanizer-jepang/references/ai-tells-jepang.md`).

## Sources & Attribution

JLPT-Skills is a free, non-commercial, open-source learning bundle. All data below
is used for education only, with attribution. Where a source's terms are stricter
than the others, the strictest terms apply to that source's content.

### Vocabulary & kanji

- **Minna no Nihongo vocabulary (Shokyū I & II, 50 lessons, 2,692 entries)** — by
  vitto4 (MinnaNoDS). Word selection and translations © **3A Corporation**; use
  only in conjunction with the Minna no Nihongo textbooks, not as a substitute;
  no commercial use. https://github.com/vitto4/MinnaNoDS
- **JLPT word lists (N1–N5, 7,972 words)** — by elzup (MIT); data from
  chyyran/jlpt-anki-decks, based on tanos.co.uk.
  https://github.com/elzup/jlpt-word-list
- **JLPT vocabulary & kanji (8,505 words / 2,211 kanji)** — by Bluskyo (repo MIT);
  data from tanos.co.uk, licensed CC-BY by Jonathan Waller.
  https://github.com/Bluskyo/JLPT_Vocabulary
- **JLPT vocabulary (9,860 words) & kanji strokes (2,061)** — from kaiwa.live by
  Farhodoff (MIT per README badge). https://github.com/Farhodoff/kaiwa.live
- **Minna no Nihongo deck data (2,156 words, 50 lessons)** — by k1ng440 (code MIT;
  deck CC BY-SA 4.0). Sources: JMdict/EDRDG (CC BY-SA 4.0), KanjiVG
  (CC BY-SA 3.0), Tatoeba (CC BY 2.0 FR), kanjium (CC0), Minna no Nihongo
  © 3A Corporation. https://github.com/k1ng440/minna-no-nihongo-anki
- **N5 vocabulary (991 words, 25 lessons)** — from Noken by bonavida (no license
  file in repo; used with attribution, non-commercial).
  https://github.com/bonavida/noken

### Grammar

- **Japanese grammar notes N5–N1 (93 lessons, 553 points)** — by Ralphbupt /
  jpnotes.dev (content CC BY-NC 4.0; credit jpnotes.dev).
  https://github.com/Ralphbupt/japanese-grammar — https://jpnotes.dev/
- **Grammar data (828 JLPT points: N5 136, N4 124, N3 132, N2 191, N1 245)** —
  from hanabira.org by tristcoil (MIT). https://github.com/tristcoil/hanabira.org

### Practice questions

- **Practice questions (19,382, N5–N1)** — by Ralphbupt / jpnotes.dev
  (CC BY-NC 4.0). https://github.com/Ralphbupt/japanese-grammar
- **Question banks (3,489 questions, Minna 26–36 + exams)** — from the DLUT
  multi-subject quiz platform by tianxingleo (code Apache-2.0; question content
  © 3A Corporation et al., fair use for study only, not commercial).
  https://github.com/tianxingleo/dlut-nihongo-quiz

### Humanizer (naturalness)

- **Japanese humanizer — AI-tell taxonomy, priority system, academic
  evidence** — by geonwoo-jeong (MIT, 5 stars). Taxonomy of AI tells
  (23 IDs adopted, with evidence grades + P1/P2/P3 priorities),
  quick-rules, and 28 academic sources on natural Japanese and
  translationese. Plugin packaging (Claude Code / Codex / Cursor)
  NOT taken — only the content. https://github.com/geonwoo-jeong/japanese-humanizer

### Methods & design (no content copied)

- **Japanese-learning MCP design** (tools, SM-2 quizzes, graded reading) — by
  sandraschi / learnbot-mcp (MIT). https://github.com/sandraschi/learnbot-mcp
- **Reikun semantic dictionary** (data model & API design; JMdict + KANJIDIC2) —
  by AnkS4 (Apache-2.0). https://github.com/AnkS4/Reikun
- **Hifumi flashcards companion** (MPL-2.0) — by vitto4; dataset via MinnaNoDS.
  https://github.com/vitto4/hifumi
- **Minna no Nihongo web app** — by josephNg95 (no license; vocabulary database
  not included in that repo). https://github.com/josephNg95/minna_no_nihongo
- **Rust port method** (record → port → gate) — rust-anything by erkamyaman
  (MIT/Apache-2.0). https://github.com/erkamyaman/rust-anything
- **Topic index** — https://github.com/topics/jlpt-n5 (46 repos; descriptions
  only, no content taken).

### Minna no Nihongo / 3A Corporation notice

The Minna no Nihongo vocabulary and question data in this bundle is a study
companion to the books, not a replacement for them. The word selection and
translations are the sole property of 3A Corporation; the data shall only be
used in conjunction with — and not as a substitute for — the Minna no Nihongo
Shokyū I & II textbooks, and no commercial use is admissible. If 3A Corporation
or any rights holder requests removal, the affected data will be removed promptly.

## Version history

- **2.0.0 (28 November 2026): all data bundled.** Combined vocabulary
  index 14,995 unique words (6 sources, deduped by expression+reading),
  combined grammar index 993 patterns with a `level_bundle` column (final
  level; per-source table of 42 patterns — all with a bundle decision;
 121 index rows with ≥2 different levels in `level_sumber`
  (cross-source conflicts) flagged per row; 14/14 spot-check), 16 patterns decided N2 via the "hardest level" rule (くせに + 15 patterns: わけだ, うちに, つつある, とは限らない, にわたって, に決まって, ものではない, ものなら, 一方だ, 次第, 気味, かと思うと, っぱなし, っぽい, ないわけにはいかない) — Bunpro not yet checked, to be reviewed in a later round; full Minna data (MinnaNoDS 2,692 + k1ng440 2,156), jpnotes
  lessons 93 files, question banks jpnotes 19,382 + DLUT 3,489, kaiwa.live
  curriculum, patterns/methods in `docs/patterns.md`, exercise design in
  `jlpt/data/practice/README.md`. Boundary levels decided (Bunpro decides
  when sources differ, per-source in `jlpt/data/level-per-source.csv`);
  geonwoo naturalness taxonomy + P1/P2/P3 routing + MCP `analyze` tool;
  agent self-test passed. All source files copied verbatim; attribution
  below + in `LICENSE-NOTES.md` and `jlpt/references/sources.md` §7.
- **1.1.0 (28 November 2026): zero redirects, no apps.** All checks use
  bundled tools and data (N5/N4 vocabulary CSVs, Minna lesson map, Rust
  CLI `jlpt-check`, MCP server); all steps that open a website and all app
  recommendations removed; full flowchart in `docs/flowchart.md`; disputed
  boundary-level patterns flagged NOTE in code pending a bundle decision.
- 1.0.0 (28 November 2026): initial release — `jlpt` skill (N5–N1) +
  `humanizer-jepang` (N4), level-aware `metrik.py`, full source list.
