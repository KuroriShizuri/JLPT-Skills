# JLPT-Skills v2.0.1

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
│       ├── minna/               # MinnaNoDS 2,692 + k1ng440 2,156 + per-lesson counts + grammar syllabus 93 patterns
│       ├── noken/               # N5 lessons/kanji/verbs/references (205 files)
│       ├── curriculum/          # kaiwa.live curriculum 140 lessons + Minna 50
│       └── practice/            # jpnotes question bank 19,382 + DLUT 3,489 + on-kun 24 + exercise design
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
            ├── vectors/         # bundled test inputs (4 files)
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

## Testing (v2.0.1)

- Python `metrik.py` (jlpt): uji-ai N5=4, N4=4, N3=0, N2=0, N1=0;
  uji-n4 N4=0, N5=0; kamishibai N4=19, N5=53, N3=4, N2=3, N1=3;
  synthetic N1 text N2=3 (native 〜なり ×2 + 〜べし ×1), N1=0.
- False-positive vectors (U1–U3, round 4, v2.0.1): **58/58 pass** (Python + Rust)
  (`bash tools/jlpt-check-rs/tests/run_false_positives.sh`).
- Python `metrik.py` (humanizer-jepang): uji-ai level 4 + naturalness
  1, score 32 (`light_pass`); uji-n4 0/0/0; kamishibai level 19 +
  naturalness 13, score 100 (`full_pass`). The 13th kamishibai finding
  is new in v2.0.1: [P2 JA-WR-44] punctuation inconsistency (half-width
  `()` + full-width `（）` coexisting — an extraction artifact, see
  Known limitations).
- Naturalness vectors (v2.0.1): **41/41 pass** — positive + negative
  control vectors for all 15 auto-detectable new IDs, both JA-WR-44
  variants (curly quotes + brackets), JA-CV uniform/varied rhythm,
  JA-TL-33 speaker-label/kanji-list/kanji-name negatives, and the
  flag-only tell-words 地味/けれど
  (`bash tools/jlpt-check-rs/tests/run_naturalness_vectors.sh`).
- Rhythm metrics (v2.0.1, yourbright benchmarks): uji-ai CV 0.50 /
  period 35.7 / comma 0.00 / hiragana 0.52; uji-n4 CV 0.39 / 48.0 /
  0.33 / 0.75; uji-n1 CV 0.30 / 111.1 / 0.12 / 0.67; kamishibai CV 0.96
  / 19.2 / 0.56 / 0.59 (269 sentences — the only corpus with ≥ 10
  sentences, and its CV is above the 0.70 gate, so no [P1 JA-CV]
  finding). Identical numbers from all three tools (humanizer
  `metrik.py`, jlpt `metrik.py`, Rust `jlpt-check`, MCP `analyze`
  `metrics` key). Short learner texts are far from the article
  benchmarks BY DESIGN (short sentences → dense periods; kanji capped
  at N5+N4 → hiragana-heavy), so only CV is ever a finding.
- Rust `jlpt-check`: **all 7 golden vectors IDENTICAL** to Python
  (`bash tools/jlpt-check-rs/tests/run_golden.sh`); binary 553,312 bytes.
  Test inputs are bundled in `tests/vectors/`, so the golden test runs
  from a fresh clone; a missing vector fails loudly (exit 1), never skips.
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
  the kamishibai N5 count changed 52→53 in v2.0.1 (てばかりいました now flagged), not because of なんだと.
- **Coverage gaps (not bugs):** the detector has no entries for
  〜ために (Minna lesson 42), 〜際に, and bare 〜ず — they are never
  flagged at any level. Noted here so nobody mistakes silence for
  "this text is clean".
- **JA-WR-21 does not yet count な endings** as plain-form endings
  (see `humanizer-jepang/references/ai-tells-jepang.md`).
- **Rust CLI has no naturalness ID detection** (v2.0.1): it mirrors only
  the jlpt level tool (golden parity requires it — golden files come
  from jlpt `metrik.py`, which has no naturalness section). The 4 rhythm
  metrics ARE mirrored in Rust; naturalness IDs live only in humanizer
  `metrik.py` and MCP `analyze` (same function). Porting the 26 checks
  by hand (std-only, no regex crate) is possible later work, not done
  here.
- **JA-TL-33 residual limitation:** prose name separators (ジョン・スミスは…)
  and katakana parallel lists (リンゴ・ミカン) still fire — only speaker
  labels (ハガネ・テツ：) and kanji lists/names are excluded.
- **JA-WR-44 on the kamishibai text** is an extraction artifact: the
  extracted text mixes half-width `()` and full-width `（）` from the
  PDF; the author's manuscript does not necessarily mix them.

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
- **On/kun reading questions (24, N4)** — bundle-authored from the verified
  wrong-book (rekap 2026-11-29 §3); DLUT format, Indonesian text; on'yomi in
  katakana / kun'yomi in hiragana.

### Learning resources & onomatopoeia

- **Atesoe's Compiled Resources — curated list of 51 Japanese-learning
  resources in 12 categories** (essential tools, kana, hiragana, katakana,
  kanji, vocabulary, grammar, listening, reading, onomatopoeia, other tools,
  English course) — reference only; the full list is in
  `docs/docs-resource-list-atesoe.md`. No license file in the source repo;
  used with attribution, non-commercial. The listed sites, apps, and decks
  are NOT bundled and NOT steps — only the onomatopoeia data below was taken.
  https://github.com/atesoe/atesoe.github.io
- **Japanese onomatopoeia (3,049 entries)** — raw table from the Pomax
  nihongoresources project, bundled verbatim at
  `jlpt/data/giongo-onomatopoeia.txt` (TSV: hiragana, katakana, translation,
  applies to, more specifically). A new category for the bundle — no
  onomatopoeia data existed before.
  https://github.com/Pomax/nihongoresources.com/blob/master/giongo.txt

### Humanizer (naturalness)

- **Japanese humanizer — AI-tell taxonomy, priority system, academic
  evidence** — by geonwoo-jeong (MIT, 5 stars). Taxonomy of AI tells
  (23 IDs adopted, with evidence grades + P1/P2/P3 priorities),
  quick-rules, and 28 academic sources on natural Japanese and
  translationese. Plugin packaging (Claude Code / Codex / Cursor)
  NOT taken — only the content. https://github.com/geonwoo-jeong/japanese-humanizer
- **v2.0.1 — 21 more IDs (JA-TL-24..JA-WR-44; taxonomy 23 → 44) + 4
  rhythm metrics + tell-word detection** — from three more MIT repos
  (pattern/finding sources only; no code copied except the metric
  formulas and tell-word regexes, re-implemented in our own
  `metrik.py`):
  - **tqkqt0/humanizer-jp** (40 patterns, Japanese adaptation of
    blader/humanizer v2.9.1, MIT; upstream blader/humanizer MIT,
    Copyright (c) 2025 Siqi Chen, based on Wikipedia Signs of AI
    writing). https://github.com/tqkqt0/humanizer-jp
  - **gonta223/humanizer-ja** (20 patterns + "voice" section, MIT,
    Copyright (c) 2026 SuguruKun_ai).
    https://github.com/gonta223/humanizer-ja
  - **yourbright-jp/humanizer-jp** (empirical: 1,105 human articles vs
    1,105 Claude articles, same topics; falsification 32 confirmed /
    11 weakened / 12 reclassified / 0 refuted; MIT for code).
    https://github.com/yourbright-jp/humanizer-jp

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

- **2.0.1 (29 November 2026): Bunpro checks + detector fixes + naturalness
  cross-check.** All 24 patterns whose Bunpro column was "?" checked one
  by one (16 values filled, 8 remain "?" — see
  `docs/bunpro-checks-v201.md`); all 16 "hardest level" N2 patterns
  checked against Bunpro (わけだ and とは限らない moved to N3 on verified
  Bunpro N3); 3 bundle decisions corrected on verified Bunpro evidence
  (てしかたがない/てしょうがない N3→N2, なければならない N5→N4, おかげで
  N4→N3); ばかり guard extended (てばかりいる/います/いた/いました/いて/いない/いれば and てばかりで now flagged;
  dictionary-form + ばかりだ still not detected); たら guard extended
  (でたらめ no longer falsely flagged); polite-form stems てしかたが/てしょうが
  added (てしかたがありません/てしょうがありません now flagged).
  **Fix2 (Opus T1):** なければならない returned N4 → N5 (Minna I Book 1
  Lesson 17 + 6-vs-2 majority for N5) — N4 detector entries removed,
  padanan row removed from `level-n5.md`; bundle-vs-hardest exceptions
  27 → 29 (with T4). Kamishibai
  counts changed accordingly (see Testing). **Naturalness (second half of
  v2.0.1):** taxonomy 23 → 44 IDs (21 new IDs JA-TL-24..JA-WR-44 from
  tqkqt0/humanizer-jp, gonta223/humanizer-ja, yourbright-jp/humanizer-jp)
  + 6 extensions to old IDs + §E anti-tells and the pack principle + 4
  rhythm metrics (only CV is ever a finding: [P1 JA-CV] below 0.70 on
  ≥ 10 sentences; the other 3 are reported only) + tell-word detection.
  Score formula re-derived honestly: min(100, 8 × weight), P1=4/P2=3/P3=1,
  thresholds unchanged — but scores are NOT comparable across versions
  (44 IDs vs 23); new numbers recorded in Testing above. Kamishibai
  naturalness 12 → 13 (one genuine new finding, JA-WR-44); the two
  false-positive types found on kamishibai (JA-TL-33 speaker labels,
  JA-AI-43 ♪/♫) were fixed, not counted. Rust CLI mirrors the 4 metrics
  only (no naturalness IDs — see Known limitations).
  **Fix1 (29 November 2026, same day): second-source research + EGM review.**
  7 more decisions corrected on second-source evidence (see
  `docs/bunpro-checks-v201.md` §C): たり N4→N5 (Minna I ch. 19 + 3 N5
  labels; detector entry removed, guard_tari removed), くせに / うちに /
  に決まって / 気味 / っぱなし / っぽい N2→N3 (うちに on verified Bunpro
  N3, found by EGM review; に決まって on indirect evidence — flagged for
  Opus). 3 decisions kept (ところだ N4, んだ N4, 一方だ N2). Duplicate
  section 6 in `sources.md` removed; onomatopoeia count corrected 3,050 →
  3,049; `にあたって` uncommented in the Rust N3PLUS list (latent bug — the
  consistency checker counted commented-out entries as present, fixed).
  Kamishibai N3 count 5→4 (に決まって no longer flagged at N3); all other
  counts unchanged (see Testing).
- **2.0.0 (28 November 2026): all data bundled.** Combined vocabulary
  index 14,995 unique words (6 sources, deduped by expression+reading),
  combined grammar index 993 patterns with a `level_bundle` column (final
  level; per-source table of 42 patterns — all with a bundle decision;
 121 index rows with ≥2 different levels in `level_sumber`
  (cross-source conflicts) flagged per row; 14/14 spot-check), 8 patterns decided N2 via the "hardest level" rule (つつある, にわたって, ものではない, ものなら, 一方だ, 次第, かと思うと, ないわけにはいかない) — Bunpro checked in v2.0.1: わけだ and とは限らない moved to N3 on verified Bunpro N3, and 6 more (くせに, うちに, に決まって, 気味, っぱなし, っぽい) moved to N3 in fix1 on second-source evidence (see 2.0.1 entry); full Minna data (MinnaNoDS 2,692 + k1ng440 2,156), jpnotes
  lessons 93 files, question banks jpnotes 19,382 + DLUT 3,489 + on-kun 24, kaiwa.live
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
