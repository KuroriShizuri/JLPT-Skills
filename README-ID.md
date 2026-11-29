# JLPT-Skills v2.0.1

> Read the English version: [README.md](README.md)

Bundle skill + alat + data untuk memeriksa dan menyesuaikan teks bahasa
Jepang ke level JLPT target (N5–N1, default N4).

**Aturan paket ini: nol redirect, tanpa aplikasi.** Tidak ada satu pun
langkah yang membuka situs web siapa pun, dan tidak ada aplikasi yang
direkomendasikan. Yang ada di paket ini hanyalah: skill, alat (skrip +
CLI Rust + server MCP), data, dan dokumen. Semua alat bekerja offline,
tanpa akun, tanpa API key, tanpa jaringan.

## Isi paket

```
JLPT-Skills/
├── README.md                    # versi Bahasa Inggris (tampil default di GitHub)
├── README-ID.md                 # berkas ini (Bahasa Indonesia)
├── LICENSE-NOTES.md             # lisensi + aturan non-komersial semua data
├── jlpt/                        # skill jlpt (N5–N1, level = parameter)
│   ├── SKILL.md
│   ├── README-UNTUK-AGENT.txt
│   ├── references/
│   │   ├── level-n5.md
│   │   ├── level-n3.md
│   │   ├── level-n2-n1.md
│   │   ├── sources.md           # asal-usul data (satu-satunya berkas ber-URL)
│   │   ├── minna-lesson-map.md  # kata → bab Minna → level JLPT
│   │   └── jpnotes-lessons/     # 93 pelajaran jpnotes + 5 daftar + 31 panduan
│   ├── scripts/
│   │   └── metrik.py            # diagnostik utama (Python, --level N5-N1)
│   └── data/                    # lihat jlpt/data/README.md untuk hitungan lengkap
│       ├── vocab-n5-min.csv     # 718 kata N5 (elzup/jlpt-word-list)
│       ├── vocab-n4-min.csv     # 668 kata N4 (elzup/jlpt-word-list)
│       ├── vocab-combined-index.csv  # 14.995 kata unik, 6 sumber (dedup)
│       ├── vocab/               # kosakata per sumber (Bluskyo, elzup, kaiwa.live, noken)
│       ├── kanji/               # kanji Bluskyo 2.211 + goresan kaiwa.live 2.061
│       ├── grammar/             # indeks pola gabungan 993 pola + hanabira + jpnotes
│       ├── minna/               # MinnaNoDS 2.692 + k1ng440 2.156 + hitungan per bab + silabus bunpou 93 pola
│       ├── noken/               # pelajaran/kanji/verba/referensi N5 (205 berkas)
│       ├── curriculum/          # kurikulum kaiwa.live 140 pelajaran + Minna 50
│       └── practice/            # bank soal jpnotes 19.382 + DLUT 3.489 + on-kun 24 + desain latihan
├── humanizer-jepang/            # skill humanizer-jepang (N4, mendalam)
│   ├── SKILL.md
│   ├── README-UNTUK-AGENT.txt
│   ├── references/
│   │   ├── jlpt-n4-grammar.md
│   │   ├── jlpt-n3plus-flags.md
│   │   ├── ai-tells-jepang.md
│   │   └── sources.md
│   └── scripts/
│       └── metrik.py            # diagnostik N4
├── docs/
│   ├── flowchart.md             # alur kerja lengkap (Mermaid)
│   └── patterns.md              # pola & metode (gate Rust, alur belajar, kurikulum)
├── mcp/
│   ├── server.py                # server MCP stdio (stdlib saja)
│   ├── README.md
│   └── tests/smoke_test.py
└── tools/
    └── jlpt-check-rs/           # CLI Rust, port metrik.py (std-only)
        ├── Cargo.toml
        ├── src/main.rs
        ├── README.md
        └── tests/
            ├── golden/          # output Python yang direkam (7 vektor)
            ├── vectors/         # input uji yang dibundel (4 berkas)
            └── run_golden.sh
```

## Cara pasang (untuk Agent)

1. Ekstrak zip ini ke `~/workspace/custom-skills/` sehingga menjadi
   `~/workspace/custom-skills/jlpt/` dan
   `~/workspace/custom-skills/humanizer-jepang/`.
2. Baca `jlpt/SKILL.md` sampai habis, lalu `jlpt/references/sources.md`.
3. Uji metriknya:
   ```
   python3 ~/workspace/custom-skills/jlpt/scripts/metrik.py --level N4 <berkas-teks-jepang>
   ```
   atau bangun CLI Rust-nya (`tools/jlpt-check-rs/`, lihat README di
   dalamnya) dan pakai `jlpt-check --level N4 <berkas>`.
4. Server MCP (opsional): `python3 mcp/server.py` — alat `analyze`
   (semua sekaligus — pakai ini dulu), `check_text`, `vocab_level`,
   `minna_lesson`, `rewrite_guide`.
5. Laporkan hasilnya ke user: versi skill, hasil uji metrik pada contoh
   di SKILL.md, dan skill sudah siap dipakai atau belum.

## Prinsip inti

Kalibrasi level adalah humanizernya: teks AI kelihatan AI bukan karena
salah, tapi karena terlalu sempurna — tata bahasa N3–N1, kanji padat,
kalimat rapi semua. Skill ini memeriksa dan menurunkan teks ke level
target (default N4) dengan aturan yang sama untuk semua level N5–N1.

**Prinsip: optimal, bukan hemat.** Optimal = cepat + hemat + performa,
ketiganya sekaligus, TANPA trade-off. "Hemat" saja berarti potong
sana-sini (data dikecilin, cek dilewatin, tes dilemahkan) — itu
dilarang di repo ini. Efisiensi hanya dari cara yang tidak mengorbankan
kualitas: dict lookup (bukan scan), tool `analyze` sekali panggil,
Rust yang cepat, SKILL.md ramping + detail di references, golden-test
parity.

**Repo ini tentang bahasa — kualitas terjemahan dan ketepatan level
tidak bisa ditukar dengan kecepatan atau ukuran.** Tidak ada trade-off
akurasi di titik manapun: keputusan level harus bersumber (tabel
per-sumber), tulis ulang harus menjaga makna/angka/nama (4 janji
humanizer), tidak ada pola yang ditebak levelnya.

## Pengujian (v2.0.1)

- Python `metrik.py` (jlpt): uji-ai N5=4, N4=4, N3=0, N2=0, N1=0;
  uji-n4 N4=0, N5=0; kamishibai N4=19, N5=53, N3=4, N2=3, N1=3;
  teks N1 sintetis N2=3 (〜なり ×2 + 〜べし ×1), N1=0.
- Vektor positif palsu (U1–U3, ronde 4, v2.0.1): **58/58 lolos** (Python + Rust)
  (`bash tools/jlpt-check-rs/tests/run_false_positives.sh`).
- Python `metrik.py` (humanizer-jepang): uji-ai level 4 + naturalness
  1, skor 32 (`light_pass`); uji-n4 0/0/0; kamishibai level 19 +
  naturalness 13, skor 100 (`full_pass`). Temuan ke-13 kamishibai
  baru di v2.0.1: [P2 JA-WR-44] tanda baca tidak konsisten (kurung
  half-width `()` + full-width `（）` berdampingan — artefak ekstraksi,
  lihat Keterbatasan yang diketahui).
- Vektor naturalness (v2.0.1): **41/41 lolos** — vektor kontrol positif
  + negatif untuk 15 ID baru yang bisa dideteksi otomatis, kedua varian
  JA-WR-44 (curly quotes + kurung), JA-CV ritme seragam/beragam,
  negatif JA-TL-33 (label pembicara/daftar kanji/nama kanji), dan
  tell-word hanya-flag 地味/けれど
  (`bash tools/jlpt-check-rs/tests/run_naturalness_vectors.sh`).
- Metrik ritme (v2.0.1, benchmark yourbright): uji-ai CV 0,50 /
  period 35,7 / koma 0,00 / hiragana 0,52; uji-n4 CV 0,39 / 48,0 /
  0,33 / 0,75; uji-n1 CV 0,30 / 111,1 / 0,12 / 0,67; kamishibai CV 0,96
  / 19,2 / 0,56 / 0,59 (269 kalimat — satu-satunya korpus dengan ≥ 10
  kalimat, dan CV-nya di atas ambang 0,70, jadi tidak ada temuan
  [P1 JA-CV]). Angka identik dari ketiga alat (metrik.py humanizer,
  metrik.py jlpt, Rust `jlpt-check`, kunci `metrics` di MCP `analyze`).
  Teks pembelajar yang pendek jauh dari benchmark artikel BY DESIGN
  (kalimat pendek → perioda padat; kanji dibatasi N5+N4 → hiragana
  berat), jadi hanya CV yang pernah jadi temuan.
- Rust `jlpt-check`: **semua 7 vektor golden IDENTICAL** dengan Python
  (`bash tools/jlpt-check-rs/tests/run_golden.sh`); biner 553.312 byte.
  Input uji dibundel di `tests/vectors/`, jadi uji golden jalan dari
  fresh clone; vektor yang hilang gagal keras (exit 1), tidak pernah di-skip.
- MCP: smoke test lolos — **19/19 pemeriksaan** (`initialize`, `tools/list`, dan kelima alat
  (`analyze`, `check_text`, `vocab_level`, `minna_lesson`,
  `rewrite_guide`), termasuk `analyze` (level 4 + naturalness 3 +
  skor 88 pada teks uji) dan pesan error jelas untuk argumen salah.
- Konsistensi level: `tools/check_consistency.py` — 42 pola dicek di
  metrik.py jlpt, metrik.py humanizer-jepang, main.rs,
  `level-per-source.csv`, dan indeks tata bahasa gabungan:
  **0 mismatch**.
- Self-test agent (`docs/agent-self-test.md`): LOLOS putaran 2 —
  uji-ai = angka baru persis, uji-n4 = 0, teks campuran = routing
  benar + tulis ulang lolos 4 pemeriksaan kualitas (makna sama,
  angka/nama utuh, level N4, natural).

## Keterbatasan yang diketahui

- **Guard 〜なら:** なら yang diikuti な, ず, ぬ, atau ん dilewati
  (ならない, ならなかった, ならず, ならぬ, ならん), sehingga なら +
  なんでも dalam hiragana tidak terdeteksi (false negative), dan
  ならう / ならべる dalam hiragana bisa terdeteksi palsu.
  Lihat `jlpt/scripts/metrik.py` (`guard_nara`) dan
  `tools/jlpt-check-rs/src/main.rs` (`Guard::Nara`).
- **Guard 〜んだ:** bentuk lampau kata kerja む/ぶ/ぬ (読んだ) TIDAK
  ditandai. Sisa positif palsu: batang kata kerja yang ditulis hiragana
  dan berakhiran す/つ/う (すんだ, すすんだ, つつんだ, うんだ). Bentuk
  berkanji (住んだ, 済んだ, 産んだ) TIDAK ditandai — huruf sebelum んだ
  adalah kanji, di luar himpunan guard. "なんだ" ambigu antara 何だ
  (seruan, mis. 「なんだと!?」) dan な-adj + んだ penjelas; hitungan
  kamishibai N5 berubah 52→53 di v2.0.1 (てばかりいました kini ditandai), bukan karena なんだと.
- **Celah cakupan (bukan bug):** detektor belum punya entri untuk
  〜ために (Minna bab 42), 〜際に, dan 〜ず telanjang — ketiganya tidak
  pernah ditandai di level mana pun. Dicatat di sini supaya diamnya
  detektor tidak disalahartikan sebagai "teks ini bersih".
- **JA-WR-21 belum menghitung akhiran な** sebagai akhiran bentuk biasa
  (lihat `humanizer-jepang/references/ai-tells-jepang.md`).
- **Rust CLI tidak punya deteksi ID naturalness** (v2.0.1): ia hanya
  cermin alat level jlpt (paritas golden mengharuskannya — golden file
  berasal dari metrik.py jlpt yang tidak punya bagian naturalness).
  Keempat metrik ritme DICERMINKAN di Rust; ID naturalness hanya ada
  di metrik.py humanizer dan MCP `analyze` (fungsi yang sama).
  Mem-port 26 cek dengan tangan (std-only, tanpa crate regex) adalah
  kerja lanjutan yang mungkin, bukan dikerjakan di sini.
- **Batasan sisa JA-TL-33:** pemisah nama di prosa (ジョン・スミスは…)
  dan daftar paralel katakana (リンゴ・ミカン) masih tertandai — hanya
  label pembicara (ハガネ・テツ：) dan daftar/nama kanji yang dikecualikan.
- **JA-WR-44 pada teks kamishibai** adalah artefak ekstraksi: teks hasil
  ekstraksi mencampur kurung half-width `()` dan full-width `（）` dari
  PDF; naskah penulis belum tentu mencampurnya.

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
- **Soal bacaan on/kun (24, N4)** — disusun bundle dari buku-salah yang
  terverifikasi (rekap 2026-11-29 §3); format DLUT, teks Indonesia; on'yomi
  katakana / kun'yomi hiragana.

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
- **v2.0.1 — 21 ID lagi (JA-TL-24..JA-WR-44; taksonomi 23 → 44) + 4
  metrik ritme + deteksi tell-word** — dari tiga repo MIT lagi (hanya
  sumber pola/temuan; tidak ada kode yang disalin kecuali rumus metrik
  dan regex tell-word, ditulis ulang di `metrik.py` kami):
  - **tqkqt0/humanizer-jp** (40 pola, adaptasi Jepang dari
    blader/humanizer v2.9.1, MIT; upstream blader/humanizer MIT,
    Copyright (c) 2025 Siqi Chen, berdasarkan Wikipedia Signs of AI
    writing). https://github.com/tqkqt0/humanizer-jp
  - **gonta223/humanizer-ja** (20 pola + bagian "voice", MIT,
    Copyright (c) 2026 SuguruKun_ai).
    https://github.com/gonta223/humanizer-ja
  - **yourbright-jp/humanizer-jp** (empiris: 1.105 artikel manusia vs
    1.105 artikel Claude, topik sama; falsifikasi 32 terkonfirmasi /
    11 melemah / 12 direklasifikasi / 0 terbantah; MIT untuk kode).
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

## Riwayat versi

- **2.0.1 (29 November 2026): cek Bunpro + perbaikan detektor.** Semua 24 pola
  yang kolom Bunpro-nya "?" dicek satu persatu (16 nilai terisi, 8 tetap "?" —
  lihat `docs/bunpro-checks-v201.md`); 16 pola N2 via "level tersulit" dicek
  Bunpro (わけだ dan とは限らない pindah ke N3 atas Bunpro N3 terverifikasi);
  3 putusan diperbaiki atas bukti Bunpro terverifikasi (てしかたがない/
  てしょうがない N3→N2, なければならない N5→N4, おかげで N4→N3); guard ばかり
  diperluas (てばかりいる/います/いた/いました/いて/いない/いれば/てばかりで ikut ditandai; bentuk kamus + ばかりだ
  tetap tidak terdeteksi); guard たら diperluas (でたらめ tidak lagi ditandai
  palsu); entri batang てしかたが/てしょうが ditambahkan (てしかたがありません/
  てしょうがありません kini ditandai). **Perbaikan fix2 (Opus T1):**
  なければならない kembali N4 → N5 (Minna I Bab 17 + mayoritas N5 6 vs 2)
  — entri N4 dihapus, baris padanan di `level-n5.md` dihapus; pengecualian
  bundle-vs-hardest 27 → 29 (bersama T4). Hitungan kamishibai berubah karenanya
  (lihat Pengujian). **Naturalness (paruh kedua v2.0.1):** taksonomi 23 → 44 ID
  (21 ID baru JA-TL-24..JA-WR-44 dari tqkqt0/humanizer-jp,
  gonta223/humanizer-ja, yourbright-jp/humanizer-jp) + 6 perluasan ID lama
  + §E anti-tell dan prinsip pack + 4 metrik ritme (hanya CV yang pernah
  jadi temuan: [P1 JA-CV] di bawah 0,70 pada ≥ 10 kalimat; 3 lainnya hanya
  dilaporkan) + deteksi tell-word. Rumus skor dihitung ulang jujur:
  min(100, 8 × bobot), P1=4/P2=3/P3=1, ambang tetap — tetapi skor TIDAK
  sebanding antarversi (44 ID vs 23); angka baru dicatat di Pengujian di
  atas. Naturalness kamishibai 12 → 13 (satu temuan baru yang asli,
  JA-WR-44); dua jenis positif palsu yang ditemukan di kamishibai (label
  pembicara JA-TL-33, ♪/♫ JA-AI-43) diperbaiki, bukan dihitung. Rust CLI
  hanya mencerminkan 4 metrik (tanpa ID naturalness — lihat Keterbatasan
  yang diketahui).
  **Fix1 (29 November 2026, hari yang sama): riset sumber kedua + review EGM.**
  7 putusan lagi diperbaiki atas bukti sumber kedua (lihat
  `docs/bunpro-checks-v201.md` §C): たり N4→N5 (Minna I Bab 19 + 3 label N5;
  entri detektor dihapus, guard_tari dihapus), くせに / うちに / に決まって /
  気味 / っぱなし / っぽい N2→N3 (うちに atas Bunpro N3 terverifikasi, temuan
  review EGM; に決まって atas bukti tidak langsung — ditandai untuk Opus).
  3 putusan dipertahankan (ところだ N4, んだ N4, 一方だ N2). Duplikat seksi 6
  di `sources.md` dihapus; hitungan onomatope dikoreksi 3.050 → 3.049;
  `にあたって` di-uncomment di daftar N3PLUS Rust (bug laten — checker
  konsistensi menghitung entri yang dikomentari sebagai "ada", sudah
  diperbaiki). Hitungan kamishibai N3 5→4 (に決まって tidak lagi ditandai di
  N3); hitungan lain tidak berubah (lihat Pengujian).
- **2.0.0 (28 November 2026): semua data dibundel.** Indeks kosakata
  gabungan 14.995 kata unik (6 sumber, dedup ekspresi+bacaan), indeks
  tata bahasa gabungan 993 pola dengan kolom `level_bundle` (level
  final hasil validasi; tabel per-sumber 42 pola — semua berputusan
  bundle; 121 baris indeks dengan ≥2 level berbeda di `level_sumber`
  (konflik antar-sumber) ditandai per baris; spot-check 14/14; 8 pola diputuskan N2 lewat aturan "level tersulit" (つつある, にわたって, ものではない, ものなら, 一方だ, 次第, かと思うと, ないわけにはいかない) — Bunpro dicek di v2.0.1: わけだ dan とは限らない pindah ke N3 (lihat entri 2.0.1), dan 6 lagi (くせに, うちに, に決まって, 気味, っぱなし, っぽい) pindah ke N3 di fix1 atas riset kedua, data Minna penuh (MinnaNoDS 2.692 +
  k1ng440 2.156), pelajaran jpnotes 93 berkas, bank soal jpnotes
  19.382 + DLUT 3.489 + on-kun 24, kurikulum kaiwa.live, pola/metode di
  `docs/patterns.md`, desain latihan di `jlpt/data/practice/README.md`.
  Level batas diputuskan (Bunpro penentu kalau sumber berbeda,
  per-sumber di `jlpt/data/level-per-source.csv`); taksonomi naturalness
  geonwoo + routing P1/P2/P3 + tool MCP `analyze`; self-test agent lolos.
  Semua berkas sumber disalin verbatim; atribusi di bawah + di
  `LICENSE-NOTES.md` dan `jlpt/references/sources.md` §7.
- **1.1.0 (28 November 2026): nol redirect, tanpa aplikasi.** Semua
  pengecekan memakai alat dan data yang dibundel (CSV kosakata N5/N4,
  peta pelajaran Minna, CLI Rust `jlpt-check`, server MCP); semua
  langkah yang membuka situs web dan semua rekomendasi aplikasi
  dihapus; flowchart lengkap di `docs/flowchart.md`; pola batas level
  yang diperdebatkan ditandai NOTE di kode dan menunggu putusan Sonnet.
- 1.0.0 (28 November 2026): rilis awal — skill `jlpt` (N5–N1) +
  `humanizer-jepang` (N4), `metrik.py` level-aware, daftar sumber
  lengkap.
