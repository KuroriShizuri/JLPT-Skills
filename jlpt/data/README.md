# Data — Tata Letak & Indeks Gabungan (v2.0.1)

Semua berkas di folder ini adalah **data** (bukan langkah kerja). Berkas
sumber disalin verbatim dari staging — isinya tidak diedit. Yang dibangun
oleh bundle hanyalah dua indeks gabungan (`vocab-combined-index.csv` dan
`grammar/grammar-index-combined.csv`); aturan pembangunannya ada di bawah.
Asal-usul + lisensi tiap sumber: `jlpt/references/sources.md` dan
`LICENSE-NOTES.md` di akar bundle.

## 1. Tata letak

```
jlpt/data/
├── vocab-n5-min.csv / vocab-n4-min.csv   # (lama, dipertahankan) elzup N5/N4 ringkas
├── vocab-combined-index.csv              # indeks gabungan (dibangun bundle, lihat §2)
├── giongo-onomatopoeia.txt             # 3.049 entri onomatope (baru di v2.0.1, Pomax nihongoresources, verbatim)
├── vocab/                                # kosakata per sumber, verbatim
│   ├── bluskyo-vocab-all.csv / .json     # 8.505 kata N1–N5 (CSV) / 8.138 entri (JSON)
│   ├── bluskyo-vocab-n1..n5-cleaned.csv  # per level: 3.475 / 1.846 / 1.835 / 649 / 700
│   ├── elzup-all.csv / elzup-all-min.csv # 7.972 kata (lengkap / ekspresi+bacaan saja)
│   ├── elzup-n1..n5.csv                  # per level: 2.699 / 1.748 / 2.139 / 668 / 718
│   ├── kaiwa-vocab-n1..n5.json           # 2.748 / 3.703 / 1.664 / 995 / 750 = 9.860
│   └── noken-vocab-lesson-01..25.json    # 991 kata N5, per bab Minna
├── kanji/
│   ├── bluskyo-kanji-all.csv / .json     # 2.211 kanji (N1 1.232 / N2 367 / N3 367 / N4 166 / N5 79)
│   ├── bluskyo-kanji-n1..n5.csv
│   └── kaiwa-kanji-strokes.json          # 2.061 data urutan goresan (jalur SVG KanjiVG)
├── grammar/
│   ├── grammar-index-combined.csv        # indeks gabungan (dibangun bundle, lihat §3)
│   ├── hanabira-grammar-n5..n1.json      # 828 pola (N5 136 / N4 124 / N3 132 / N2 191 / N1 245)
│   ├── hanabira-grammar-index.csv        # indeks turunan hanabira (pola → level)
│   ├── hanabira-grammar-mongodb-dump     # dump MongoDB lama hanabira (duplikat data JSON di atas)
│   ├── hanabira-reading/                 # 12 berkas, 246 soal bacaan (N3 210 + 36)
│   ├── hanabira-kanji/                   # 10 berkas MD kanji N3–N5
│   ├── jpnotes-index.json / .csv         # indeks 510 pola baru jpnotes (pelajaran 0–92)
├── minna/                                # kosakata + silabus bunpou Minna no Nihongo
│   ├── minna-no-ds.yaml                  # 2.692 entri, bab 1–50 (Shokyū I 1–25: 1.204; II 26–50: 1.488)
│   ├── minna-lesson-counts.csv           # hitungan kata per bab (22–79 per bab)
│   ├── minna-grammar-syllabus.csv        # silabus bunpou Bab 18 + 26–50, 93 pola (baru di v2.0.3, lihat §6)
│   └── k1ng440-vocab.json                # 2.156 kartu Minna (bab 1–50) + aksen nada + kalimat contoh
├── noken/                                # data N5 Minna (bonavida/noken, tanpa lisensi — non-komersial)
│   ├── lessons/lesson-01..25.json        # 25 pelajaran (pola + contoh)
│   ├── kanji/<kanji>.json                # 169 kanji (bacaan, arti, contoh, kanji pengecoh `similar`)
│   ├── reference/*.json                  # 10 topik (partikel, angka, kalender, keluarga, ...)
│   └── verbs.json                        # 156 verba (grup 1/2/3, bentuk ます/て/kamus/ない/た)
├── curriculum/kaiwa-live/                # kurikulum kaiwa.live (140 pelajaran + Minna 50)
│   ├── n1..n5-japanese-lessons.json      # 30 / 30 / 30 / 25 / 25 pelajaran
│   ├── n4/n5-minna-lessons.json          # 25 + 25 pelajaran Minna
│   └── n4/n5-minna-quiz.json             # bank kuis per bab Minna (25 + 25)
└── practice/                             # bank soal — lihat practice/README.md
    ├── jpnotes-questions/                # 19.382 soal, 275 berkas
    ├── dlut-banks/                       # 3.489 soal DLUT + 24 soal on-kun (9 bank DLUT + 1 bank on-kun)
    └── dlut-raw/                         # naskah ujian + catatan review DLUT
```

Keputusan tata letak: data MinnaNoDS + k1ng440 diletakkan di `minna/`
(bukan di dalam `vocab/`) karena keduanya terikat bab Minna 1–50, bukan
level JLPT — pemetaannya kata → bab → level ada di
`jlpt/references/minna-lesson-map.md`. Data noken dipisah di `noken/`
(kecuali kosakatanya yang juga disalin ke `vocab/` supaya indeks gabungan
punya satu tempat ambil) karena noken adalah satu paket pelajaran N5
yang utuh (pelajaran + kanji + verba + referensi).

## 2. Indeks kosakata gabungan (`vocab-combined-index.csv`)

Satu baris per pasangan (ekspresi, bacaan) yang unik. Kolom:

`expression | reading | meaning_en | level_bluskyo | level_elzup |
level_kaiwa | minna_lesson | noken_lesson | k1ng440_lesson | sources`

- **Dedup:** kunci (ekspresi, bacaan). Satu kata dengan dua bacaan
  (mis. 明日 あした / あす) tetap dua baris — itu data yang benar, bukan
  duplikat.
- **Arti Inggris** diambil dari sumber pertama yang punya (urutan: elzup
  → k1ng440 → MinnaNoDS → noken). Baris yang hanya ada di kaiwa.live
  (arti Uzbek) atau Bluskyo (tanpa kolom arti) dibiarkan kosong — jangan
  diisi dengan terjemahan karangan.
- **Level per sumber dipertahankan apa adanya** — kalau dua sumber tidak
  sepakat soal level satu kata, kedua level tercatat (kolom terpisah) dan
  tidak ada yang ditimpa. Contoh nyata: 私/わたくし tercatat Bluskyo N5,
  elzup N5, kaiwa N3;N4. Ada 600 baris yang level Bluskyo ≠ level elzup
  (keduanya terisi) — itu temuan cross-check, bukan kesalahan ketik.
- **Aturan level (diperbaiki 28 Nov 2026, v2.0.0):** `level_elzup` dan
  `level_bluskyo` diisi dari **file per-level sumbernya** (elzup
  `src/n5.csv`–`src/n1.csv`, Bluskyo `n5_vocab_cleaned.csv`–
  `n1_vocab_cleaned.csv`), memakai file level TERENDAH yang memuat kata
  itu (N5 paling awal). Alasannya: string tags elzup mencantumkan
  beberapa level sekaligus (2.331 dari 7.972 baris punya >1 tag
  `JLPT_N`), jadi mengambil tag pertama memberi level yang salah —
  penggabung awal memakai aturan itu dan 2.732 baris `level_elzup` +
  80 baris `level_bluskyo` harus diperbaiki (skrip:
  `tools/fix_vocab_levels.py`; verifikasi ulang 0 selisih terhadap
  file per-level; semua 718 baris `vocab-n5-min.csv` dan 668 baris
  `vocab-n4-min.csv` cocok). Sebelum perbaikan, hitungan "Bluskyo ≠
  elzup" adalah 1.630 baris — sebagian besar artefak aturan tag
  pertama, bukan konflik sumber yang sebenarnya (kini 600).
- **Pembersihan ringan** (hanya di indeks turunan ini, berkas sumber
  tidak disentuh): tanda kurung liar dihapus, awalan `(お)` dihapus,
  `(bacaan)` di akhir ekspresi dipindah ke kolom bacaan. 14 baris sumber
  yang kotor dibersihkan dengan cara ini; tidak ada baris yang dibuang.
- **Hitungan:** masuk 32.176 baris (Bluskyo 8.505 + elzup 7.972 +
  kaiwa.live 9.860 + MinnaNoDS 2.692 + noken 991 + k1ng440 2.156) →
  keluar **14.995 baris unik** (17.181 terhapus sebagai duplikat);
  8.798 baris didukung >1 sumber.

## 3. Indeks tata bahasa gabungan (`grammar/grammar-index-combined.csv`)

Satu baris per pola. Kolom:

`pola | level_sumber | sumber | level_bundle | catatan`

- **Sumber:** hanabira 828 pola + jpnotes 510 pola baru (pelajaran
  non-review; 43 judul rekap dari 5 pelajaran review tidak dimasukkan
  sebagai pola) → **993 baris** setelah gabung (beberapa pola ada di
  kedua sumber dan digabung jadi satu baris).
- **level_sumber** mencatat SEMUA level sumber apa adanya (mis.
  `hanabira:N1/N2; jpnotes:N3`) — berkas sumber tidak diedit, dan indeks
  ini pun tidak menyembunyikan perbedaan sumber.
- **level_bundle** adalah level FINAL hasil validasi (Opus/Sonnet 5.5)
  dan dipakai alat pemeriksa. Aturannya, berurutan:
  1. Kalau pola ada di daftar putusan bundle (§4), pakai level putusan.
  2. Kalau semua sumber sepakat, pakai level itu.
  3. Kalau sumber berbeda dan belum ada putusan, pakai level **tersulit**
     (angka N terkecil — konservatif: pola lebih cepat ditandai) dan tulis
     konfliknya di `catatan`. Ada **121 baris** seperti ini — semuanya
     ditandai, tidak ada yang diselesaikan diam-diam.
- **Entri putusan bundle yang tidak ada di data sumber** (4 baris,
  `sumber` = `putusan bundle`): させん dan ねえ (label `lisan/slang, di
  luar JLPT`), ぬ klasik (`N2`), こちらこそ (whitelist — `level_bundle`
  kosong, jangan ditandai).
- **Tidak masuk indeks grammar:** よくも〜 — itu adverbia/kosakata,
  bukan pola tata bahasa. もの sebagai kata benda biasa (mis.
  食べるもの) juga bukan pola — hanya ものだ/ものです/もんだ/たものだ
  yang ditandai (lihat catatan di baris ものだ).

## 4. Daftar putusan bundle (42 pola — level final di `level_bundle`)

| Pola | level_bundle | Sumber berbeda pendapat |
|---|---:|---|
| ざるを得ない | N2 | hanabira N1+N2, jpnotes N3 |
| かねる | N2 | hanabira N2, jpnotes N3 (bedakan dari かねない) |
| かねない | N2 | hanabira N2, jpnotes N3 (lawan arti かねる) |
| をめぐって | N2 | sepakat N2 |
| や否や | N1 | sepakat N1 |
| ずにはいられない | N3 | hanabira N2, jpnotes N3 |
| てはいけない | N5 | hanabira N4, jpnotes N5 |
| なくてもいい | N4 | hanabira N4, jpnotes N5 |
| なければならない | N5 | hanabira N4, jpnotes N5; Minna bab 17, JLPTsensei N5 |
| ようとする | N3 | jpnotes N3 |
| てたまらない | N2 | jpnotes N3 |
| さえ | N3 | hanabira N3 |
| さえ〜ば | N3 | hanabira N2, jpnotes N3 (entri terpisah dari さえ) |
| こそ | N3 | sepakat N3 (turunan: てこそ N2, こそすれ〜ない N1) |
| てこそ | N2 | hanabira N1+N2, jpnotes N1 |
| こそすれ | N1 | hanabira N1 |
| こちらこそ | whitelist | frasa sapaan; tidak ditandai |
| よくも | dihapus | kosakata/adverbia, bukan pola tata bahasa |
| させん | lisan/slang, di luar JLPT | ん-negation |
| さねえ | lisan/slang, di luar JLPT | ねえ-contraction |
| させぬ | N2 | ぬ-klasik (belum terverifikasi — tidak ada kolom sumber yang mendukung N2) |
| ものだ | N3 | hanabira N2+N3, jpnotes N3+N4 |
| べきだ | N3 | sepakat N3 |
| べし | N1 | edewakaru N1, elon.io N1; Bunpro belum terverifikasi langsung |
| てしかたがない | N3 | jpnotes N2; N3 menurut pengetahuan model, belum terverifikasi |
| てしょうがない | N3 | jpnotes N2 |
| てみる | N4 | hanabira N3/N4, jpnotes N4; Minna bab 40 |
| てほしい | N4 | hanabira N4; Minna bab 13 (kata ほしい); tidak ada baris indeks |
| らしい | N4 | hanabira N3, jpnotes N5 |
| おかげで | N4 | hanabira N3, jpnotes N3; Minna bab 19 (おかげさまで) |
| ようと思う | N4 | hanabira N3/N4; Minna bab 31 |
| ばよかった | N4 | hanabira N3, jpnotes N3; Minna bab 35 (bentuk 〜ば) |
| ところだ | N4 | jpnotes N4 |
| ずに | N3 | hanabira N3, jpnotes N3 |
| ても | N4 | hanabira N3/N4, jpnotes N4 |
| たら | N4 | jpnotes N5; Minna bab 25 |
| たがる | N4 | jpnotes N5; baris gabungan dipecah |
| たり | N4 | jpnotes N5 |
| なら | N4 | jpnotes N5; Minna bab 35 |
| んだ | N4 | jpnotes N5; Minna bab 26 (〜んです) |
| ばかりだ | N3 | hanabira N2; Bunpro N3 terverifikasi (judul halaman, 29 Nov 2026) |
| ないで | N4 | hanabira N3; Minna bab 34 |

**Spot-check (dilakukan sebelum rilis): 14/14 cocok** — ke-14 pola
sengketa (ざるを得ない, かねる, をめぐって, や否や, ずにはいられない,
てはいけない, なくてもいい, ようとする, てたまらない, さえ, さえ〜ば,
こそ, ものだ, べきだ) ditemukan di indeks dengan `level_bundle` yang
benar. Satu temuan saat spot-check: judul hanabira `Verbる や否や`
sempat tidak cocok karena label `Verbる` menempel — kunci normalisasi
diperbaiki (label `Verb`/`Noun` dibuang, varian pertama dipakai) dan
cek diulang sampai 14/14. Spot-check manual itu kini digantikan oleh
`tools/check_consistency.py` yang memeriksa **semua 42 pola** tabel
per-sumber secara otomatis (0 mismatch).

## 5. Yang TIDAK dibundel (dan alasannya)

- **Audio** (jpnotes ~10.446 mp3, k1ng440 3.718 mp3, kaiwa.live 373 mp3)
  dan **media** (SVG urutan goresan k1ng440 963 berkas, gambar hanabira)
  — biner, tidak pernah diunduh.
- **Deck .apkg / aplikasi** (k1ng440 deck ~55 MB, hifumi, noken,
  kaiwa.live, learnbot, Reikun, josephNg95) — aturan: tanpa aplikasi.
- **Kode sumber repo** (termasuk pipeline Python k1ng440 — hanya
  didokumentasikan sebagai pola) — tidak dijalankan, tidak disalin.
- **Mata pelajaran non-Jepang DLUT** (sejarah, komputer, dll.) dan
  **JSON tata bahasa Tionghoa/Korea hanabira** — di luar cakupan.
- **Database kosakata josephNg95** — memang tidak ada di repo aslinya.

## 6. Silabus bunpou Minna (`minna/minna-grammar-syllabus.csv`, baru di v2.0.3)

Satu baris per pola bunpou Shokyū II. Kolom:

`lesson | book | pattern | meaning_id | example_jp | example_reading | example_id | note`

- **Isi:** 93 pola, Bab 18 + 26–50 (1–7 pola per bab; Shokyū II Bab 26–50 +
  ことができる Bab 18 — Shokyū I Bab 1–25 lainnya sudah tercakup di indeks grammar dan `noken/lessons/`).
  Tiap pola punya satu contoh kalimat + romaji + terjemahan Indonesia.
- **Sumber pola per bab** (verifikasi, bukan salinan teks buku): daftar
  pola tiap bab dicek terhadap VNJPCLUB (diperiksa terhadap CD edisi
  ke-2) dan arsip Translation & Grammatical Notes edisi ke-1,
  didukung rencana ajar per bab (nihongokyoshi-net,
  tanosuke.com, FPT University). Daftar sumber lengkap:
  `jlpt/references/sources.md` §2. **Contoh kalimat disusun sendiri**
  mengikuti pola kalimat buku (bukan kutipan) — kecuali kalimat-kalimat
  kaiwa yang memang menjadi judul bab (Bab 31, 32, 34, 36, 37, 39, 40,
  45, 46, 47, 48), yang ditandai di kolom `note`.
- **Koreksi atas asumsi lama:** Bab 34 TIDAK memuat ～なければなりません
  (rencana ajar Bab 34 hanya: とおりに, あとで, ～て/～ないで,
  ～ないで) — pola itu tidak ada di tabel ini. Bab 38 adalah
  nominalisasi の (のは/のが/のを), BUKAN使役形 — kausatif itu Bab 48.
  ～そうです kesan (pengamatan langsung, Bab 43) dibedakan dari
  ～そうです kabar (dengar dari orang lain, Bab 47) di kolom `note`.
- **Celah diketahui:** ～ように tujuan ("supaya", Bab 36) belum ada di
  tabel ini — hanya empat pola ように Bab 36 (V-るようになる,
  V-ないようになる, V-るようにする, V-ないようにする); menambah baris
  (93→94) adalah keputusan isi terpisah.
- **Benih terverifikasi:** tabel Bab 26–38 cocok dengan hasil scan
  kamishibai di rekap 2026-11-29 §1.5 (～んです, 可能形, ～ています,
  ～てしまう, ～てある/～ておく, 意向形/つもり, ～ほうがいい,
  命令/禁止, ～ないで, ～ば/～なら, ～ように, 受身形, 名詞化) —
  tiap pola rekap ada di tabel pada babnya.
- **Pakai bersama `minna_lesson`:** alat MCP `minna_lesson` menjawab
  kata → nomor bab; tabel ini menjawab nomor bab → pola bunpou bab
  itu. Alur scan offline (seperti rekap §1.5): kata → bab
  (`minna_lesson` / kolom `minna_lesson` indeks gabungan) → pola bab
  ini → cocokkan ke teks. Detail alur dan contoh ada di
  `jlpt/references/minna-lesson-map.md` (§ Silabus bunpou per bab).
