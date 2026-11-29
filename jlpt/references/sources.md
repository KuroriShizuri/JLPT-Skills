# Sumber — Daftar Asal-Usul Data (Sitasi Saja)

Berkas ini adalah **satu-satunya** berkas di paket ini yang boleh memuat
URL — dan URL di sini adalah **sitasi asal-usul data, bukan langkah
kerja**. Tidak ada satu pun URL di bawah ini yang boleh dipakai sebagai
langkah ("buka situs ini", "pakai demo web ini", "install aplikasi ini").
Semua pengecekan dilakukan dengan alat dan data yang dibundel; lihat
`SKILL.md` ("Alat yang dibundel").

Semua sumber di bawah ini gratis. Tidak ada yang berbayar, tidak ada
yang butuh kartu kredit.

## 1. Kosakata yang dibundel

### elzup/jlpt-word-list — data N5/N4 di `jlpt/data/`
- Repo: https://github.com/elzup/jlpt-word-list
- Lisensi: MIT. Bintang: 102.
- Isi: daftar kata JLPT N1–N5 (per level, `src/n5.csv` … `src/n1.csv`,
  kolom `expression,reading,meaning,tags`). Data asli dari deck Anki
  chyyran/jlpt-anki-decks, berbasis tanos.co.uk.
- Yang dibundel di paket ini: `data/vocab-n5-min.csv` (718 kata, dari
  `src/n5.csv`, 55.931 B) dan `data/vocab-n4-min.csv` (668 kata, dari
  `src/n4.csv`, 42.190 B). Diambil 28 November 2026, apa adanya,
  tanpa diubah isinya.
- Verifikasi saat pengambilan: 尊敬 dan 期待 ada di daftar N3; 任務
  dan 兵士 ada di daftar N1; 剣 tidak ada di daftar N5–N1 mana pun
  (bukti bahwa "tidak ada di daftar" bukan berarti "di atas level" —
  lihat aturan 3 di `SKILL.md`).

### Bluskyo/JLPT_Vocabulary — sumber data acuan
- Repo: https://github.com/Bluskyo/JLPT_Vocabulary
- Data: tanos.co.uk (https://www.tanos.co.uk/jlpt/), lisensi CC-BY
  oleh Jonathan Waller. Lisensi repo: MIT. Bintang: ~30.
- Peran: sumber data acuan kosakata dan kanji N1–N5 untuk
  `humanizer-jepang`. **v2.0.0: kini dibundel** — `jlpt/data/vocab/`
  (8.505 kata + per level) dan `jlpt/data/kanji/` (2.211 kanji + per
  level). Lihat §7.

### Halaman topik jlpt-n5 — direktori penemuan
- URL: https://github.com/topics/jlpt-n5
- Isi (saat dibaca 28 November 2026): 46 repositori publik dengan tag
  jlpt-n5 — dataset JSON kanji/kosakata terstruktur per level, materi
  N5–N1 gratis, 802 kata N5 + tautan jisho.org untuk 233 kanji, kamus
  frekuensi JIDict N1–N5 Jepang–Indonesia, aplikasi JLPT Path (N5 &
  N4), situs belajar berbasis Minna no Nihongo.
- Peran: dipakai saat riset untuk menemukan sumber-sumber di atas.
  Bukan langkah kerja.

## 2. Peta pelajaran Minna (data kini dibundel — v2.0.0, lihat §7)

### vitto4/MinnaNoDS — sumber pemetaan kata → bab Minna
- Repo: https://github.com/vitto4/MinnaNoDS
- Isi: semua kosakata Minna no Nihongo Shokyū I & II (50 bab) dalam
  satu file YAML (`minna-no-ds.yaml`); tiap kata punya `id: [bab,
  nomor]`, `kanji`, `kana`, `romaji`, `meaning` (Inggris/Prancis).
  Bintang: 19.
- **Tidak ada lisensi** (sengaja, oleh author): isi kosakata adalah
  milik 3A Corporation; dataset hanya boleh dipakai **bersamaan
  dengan bukunya, bukan sebagai pengganti buku**, dan **tidak untuk
  penggunaan komersial**.
- Peran di paket ini: **v2.0.0: file YAML-nya kini dibundel** di
  `jlpt/data/minna/minna-no-ds.yaml` (2.692 entri, bab 1–50) — lihat
  §7. Yang dibundel juga adalah pola pencariannya di
  `references/minna-lesson-map.md` (kata → nomor bab → perkiraan level
  JLPT). Untuk memeriksa sebuah kata terhadap dataset aslinya, pengguna
  memakai data yang dibundel atau bukunya sendiri.

### k1ng440/minna-no-nihongo-anki — sumber data deck
- Repo: https://github.com/k1ng440/minna-no-nihongo-anki
- Isi: generator deck Anki Minna yang diperkaya — 2.156 kata Minna
  bab 1–50, audio asli (edge-tts), aksen nada (kanjium), SVG urutan
  goresan KanjiVG, kalimat contoh Tatoeba, kartu kuis 4 opsi per bab,
  deck ~55 MB. Kode MIT; deck CC BY-SA 4.0.
- Peran: sitasi sumber data deck. **v2.0.0: `vocab.json`-nya kini
  dibundel** di `jlpt/data/minna/k1ng440-vocab.json` (2.156 kartu, bab
  1–50) — lihat §7. Deck `.apkg`-nya **tidak dibundel** dan **tidak
  dibangun ulang** di paket ini (pipeline-nya butuh Ollama/edge-tts/
  jaringan — di luar cakupan). Pola pipeline-nya
  (scrape → fetch → clean → enrich → audio → build) didokumentasikan
  di `references/minna-lesson-map.md` sebagai pola alat saja.

### Silabus bunpou Minna Bab 18 + 26–50 — kompilasi bundle (baru di v2.0.3)
- Berkas: `jlpt/data/minna/minna-grammar-syllabus.csv` (93 pola,
  Bab 18 + 26–50, tiap pola + contoh + romaji + terjemahan).
- **Sifat berkas:** kompilasi bundle — nama pola per bab diverifikasi
  terhadap sumber di bawah; contoh kalimat disusun sendiri mengikuti
  pola kalimat buku (bukan kutipan teks buku). Bukan salinan isi buku.
- Sumber verifikasi daftar pola per bab:
  - VNJPCLUB, "Minna no Nihongo – Study 50 Lessons of 第2版 Online"
    (diperiksa terhadap CD edisi ke-2) —
    https://www.vnjpclub.com/en/minna-no-nihongo/
  - Arsip "Minna No Nihongo II Trans" (Translation & Grammatical Notes
    edisi ke-1, © 1998 3A Corporation; tautan arsip dihapus — rujukan teks saja)
  - tanosuke.com, "「みんなの日本語Ⅱ」の26～50課の学習目標と学習項目
    （文型）" — https://tanosuke.com/minanonihongo-goal-2
  - nihongokyoshi-net.com, "【教案】みんなの日本語初級２：第３４課" —
    https://nihongokyoshi-net.com/2018/02/17/minnano-nihongo-lesson34/
  - FPT University, "Ngữ pháp Mina no Nihongo – Bài 31 đến 40"
    (penjelasan tata bahasa Bab 31–40) —
    https://tailieu123.net/ngu-phap-mina-no-nihongo-bai-31-den-40-12277/
  - learnjapaneseaz.com, "Minna No Nihongo Lesson 26 Grammar" —
    https://learnjapaneseaz.com/minna-no-nihongo-lesson-26-grammar.html
- Peran: menutup gap §2.4 rekap 2026-11-29 (data Minna hanya kosakata).
  Dipakai bersama alat `minna_lesson` (kata → bab) untuk scan bunpou
  per bab secara offline — lihat `references/minna-lesson-map.md`
  (§ Silabus bunpou per bab) dan `jlpt/data/README.md` §6.

## 3. Tata bahasa — asal-usul daftar pola

### hanabira.org
- URL: https://hanabira.org/japanese/grammar-downloads
- Repo: https://github.com/tristcoil/hanabira.org (MIT)
- Isi: 828 pola tata bahasa (N5 136, N4 124, N3 132, N2 191, N1 245),
  PDF per level dan CSV, gratis.
- Peran: sumber utama daftar pola per level di `references/` dan di
  `scripts/metrik.py`. Daftarnya sudah disalin ke dalam skill sebagai
  tabel pola — yang dipakai skill adalah salinan itu, bukan situsnya.

### jpnotes.dev (Ralphbupt/japanese-grammar)
- Repo: https://github.com/Ralphbupt/japanese-grammar
- Situs: https://jpnotes.dev
- Isi: catatan tata bahasa JLPT gratis N5–N1 — 93 pelajaran, 553 pola
  terukur dari `index.json` (klaim repo 420+; 510 setelah mengeluarkan
  43 judul rekap/review), 4000+ soal latihan, deck Anki per level. Konten
  CC BY-NC 4.0; kode MIT. Bintang: 13.
- Peran: **Bunpro adalah penentu** kalau dua sumber berbeda pendapat
  soal level sebuah pola. Nomor pelajaran jpnotes adalah sumber
  pendukung — level jpnotes adalah level PELAJARAN, bukan level
  per pola, jadi tidak bisa memutuskan sendiri. Daftar pola skill ini
  tidak diambil mentah dari situsnya; nomor pelajarannya dipakai
  sebagai rujukan klasifikasi, dan semua putusan tercatat per sumber
  di `jlpt/data/level-per-source.csv`.

### edewakaru dan elon.io (dasar putusan 〜べし = N1)
- **edewakaru** — halaman "〜べし｜JLPT N1" menaruh 〜べし di N1.
- **elon.io** — menaruh 〜べし di level N1.
- Peran: dua sumber independen ini adalah dasar putusan bundle N1
  untuk 〜べし (lihat `jlpt/data/level-per-source.csv`). Bunpro
  diduga N1 tetapi belum terverifikasi langsung (Bunpro memblokir
  crawler), jadi kolom Bunpro untuk 〜べし berisi `?`.

## 4. Pola alur belajar

### learnbot-mcp (sandraschi/learnbot-mcp)
- Dokumen: https://github.com/sandraschi/learnbot-mcp/blob/master/docs/JAPANESE_LEARNING.md
- Isi: lingkungan belajar bahasa Jepang spektrum penuh — empat
  keterampilan (membaca, menulis, berbicara, mendengarkan) + kanji +
  tata bahasa. Data yang dibundel learnbot (untuk referensi jumlah):
  JMdict/EDICT2 214 ribu entri; kosakata JLPT 8 ribu (710 N5 + 666 N4
  + 2103 N3 + …); kanji jouyou 13 ribu; kalimat Tatoeba 278 ribu;
  600 soal latihan JLPT.
- Peran: **hanya polanya yang diadopsi** (cek → tulis ulang → latih →
  produksi). Servernya tidak diinstal (butuh Ollama) dan tidak dipakai.
  Angka jumlah kosakatanya (8 ribu) adalah isi dataset bundelnya,
  bukan total resmi kosakata JLPT — jangan dikutip sebagai angka resmi.

### erkamyaman/rust-anything — metode port Rust
- Repo: https://github.com/erkamyaman/rust-anything
- Lisensi: MIT/Apache-2.0. Bintang: 11.020.
- Isi: metode port alat Python ke Rust — rekam output Python sebagai
  golden file pada vektor uji, port sedikit demi sedikit, kunci dengan
  diff output Rust vs golden file.
- Peran: metode yang dipakai untuk membangun `tools/jlpt-check-rs/`.
  Tidak di-vendor ke paket ini; lihat
  `tools/jlpt-check-rs/README.md`.

## 5. Yang TIDAK dipakai sebagai langkah (hanya asal-usul, bila ada)

Sumber-sumber di bawah ini ditemukan saat riset dan **sengaja tidak
dipakai sebagai langkah kerja** — tidak ada situs yang dibuka, tidak ada
aplikasi yang direkomendasikan. Mereka dicatat di sini supaya jelas
bahwa mereka sudah dipertimbangkan dan ditolak sebagai langkah:

- **Reikun** (AnkS4/Reikun, Apache-2.0; kamus semantik + asisten
  membaca, data JMdict + KANJIDIC2, ~219 ribu entri, penjelasan tata
  bahasa terkalibrasi JLPT N5–N1): tidak diinstal (butuh Docker +
  Qdrant + LLM API key) dan demo web-nya **tidak dipakai sebagai
  langkah** sejak v1.1.0. Konsepnya (kamus + penjelasan terkalibrasi
  level) menginspirasi alat MCP `vocab_level`.
- **hifumi** (vitto4/hifumi, MPL-2.0; aplikasi flashcard Minna I & II,
  memakai dataset MinnaNoDS): aplikasi — dikeluarkan dari bundle
  (aturan: tanpa aplikasi). Pola latihannya (flashcard per bab Minna)
  menginspirasi langkah latihan di `SKILL.md`.
- **dlut-nihongo-quiz** (tianxingleo/dlut-nihongo-quiz, Apache-2.0;
  aplikasi kuis, 963 soal Minna bab 26–36 — 686 kosakata + 277 tata
  bahasa — plus soal ujian 2021/2024): aplikasi — dikeluarkan dari
  bundle. **v2.0.0: bank soalnya kini dibundel** di
  `jlpt/data/practice/dlut-banks/` (3.489 soal, 9 bank DLUT + 1 bank on-kun) + materi mentah
  di `jlpt/data/practice/dlut-raw/` — lihat §7. Isi soal © penerbit
  asli, belajar pribadi saja, non-komersial.
- **noken** (bonavida/noken; situs belajar JLPT mengikuti Minna,
  N5 saja; konten JSON per pelajaran, kuis + flashcard Leitner):
  situs — dikeluarkan dari bundle. **v2.0.0: datanya kini dibundel**
  di `jlpt/data/noken/` (25 pelajaran, 169 kanji, 156 verba, 10
  referensi) + kosakata di `jlpt/data/vocab/` (991 kata) — lihat §7.
  Tidak ada file lisensi yang terlihat, jadi dipakai dengan atribusi,
  non-komersial.
- **kaiwa.live** (Farhodoff/kaiwa.live, MIT; platform belajar AI —
  140 pelajaran N5–N1, Minna 50 pelajaran dengan 1.135 kata + 144
  pola, AI speaking coach suara, mock exam, 5.000+ flashcard SM-2):
  platform/aplikasi — dikeluarkan dari bundle. **v2.0.0: datanya kini
  dibundel** — kosakata 9.860 kata di `jlpt/data/vocab/`, data urutan
  goresan 2.061 kanji di `jlpt/data/kanji/`, kurikulum di
  `jlpt/data/curriculum/kaiwa-live/` — lihat §7.

## 7. v2.0.0 — data yang kini dibundel (28 November 2026)

Sejak v2.0.0, data-data di bawah ini **dibundel sebagai berkas** (disalin
verbatim dari staging; tidak diedit isinya). Yang dibangun oleh bundle
hanyalah dua indeks gabungan — `jlpt/data/vocab-combined-index.csv`
(14.995 baris unik dari 32.176 baris sumber) dan
`jlpt/data/grammar/grammar-index-combined.csv` (993 pola; kolom
`level_bundle` memakai level final hasil validasi — lihat
`jlpt/data/README.md` §3–4). Tata letak lengkap + hitungan per berkas
ada di `jlpt/data/README.md`.

### Kosakata & kanji

- **Minna no Nihongo (Shokyū I & II, 50 bab, 2.692 entri)** — vitto4 /
  MinnaNoDS, `jlpt/data/minna/minna-no-ds.yaml`. Pilihan kata dan
  terjemahan © **3A Corporation**; pakai hanya bersama buku Minna no
  Nihongo, bukan sebagai pengganti; non-komersial.
  https://github.com/vitto4/MinnaNoDS
- **JLPT word lists (N1–N5, 7.972 kata)** — elzup (MIT); data dari
  chyyran/jlpt-anki-decks, berbasis tanos.co.uk.
  `jlpt/data/vocab/elzup-all.csv` (+ per level + versi ringkas).
  https://github.com/elzup/jlpt-word-list
- **JLPT vocabulary & kanji (8.505 kata / 2.211 kanji)** — Bluskyo
  (repo MIT); data tanos.co.uk, CC-BY oleh Jonathan Waller.
  `jlpt/data/vocab/bluskyo-vocab-*.csv` (+ JSON) dan
  `jlpt/data/kanji/bluskyo-kanji-*.csv` (+ JSON).
  https://github.com/Bluskyo/JLPT_Vocabulary
- **JLPT vocabulary (9.860 kata) & kanji strokes (2.061)** — kaiwa.live
  oleh Farhodoff (MIT menurut lencana README; tidak ada berkas LICENSE
  di repo). `jlpt/data/vocab/kaiwa-vocab-n*.json`,
  `jlpt/data/kanji/kaiwa-kanji-strokes.json`, kurikulum di
  `jlpt/data/curriculum/kaiwa-live/`.
  https://github.com/Farhodoff/kaiwa.live
- **Minna no Nihongo deck data (2.156 kata, 50 bab)** — k1ng440 (kode
  MIT; deck CC BY-SA 4.0). Sumber: JMdict/EDRDG (CC BY-SA 4.0),
  KanjiVG (CC BY-SA 3.0), Tatoeba (CC BY 2.0 FR), kanjium (CC0), Minna
  no Nihongo © 3A Corporation. `jlpt/data/minna/k1ng440-vocab.json`.
  https://github.com/k1ng440/minna-no-nihongo-anki
- **N5 vocabulary (991 kata, 25 bab)** — Noken oleh bonavida (tidak ada
  file lisensi di repo; dipakai dengan atribusi, non-komersial).
  `jlpt/data/vocab/noken-vocab-lesson-*.json` + paket pelajaran lengkap
  di `jlpt/data/noken/`. https://github.com/bonavida/noken

### Tata bahasa

- **Japanese grammar notes N5–N1 (93 pelajaran, 553 poin)** —
  Ralphbupt / jpnotes.dev (konten CC BY-NC 4.0; kredit jpnotes.dev).
  Pelajaran di `jlpt/references/jpnotes-lessons/` (93 berkas + 5 daftar
  per level + 31 panduan), indeks di
  `jlpt/data/grammar/jpnotes-index.json` / `.csv`.
  https://github.com/Ralphbupt/japanese-grammar — https://jpnotes.dev/
- **Grammar data (828 pola JLPT: N5 136, N4 124, N3 132, N2 191,
  N1 245)** — hanabira.org oleh tristcoil (MIT).
  `jlpt/data/grammar/hanabira-grammar-n*.json` (+ indeks turunan,
  246 soal bacaan, 10 berkas kanji).
  https://github.com/tristcoil/hanabira.org

### Bank soal

- **Practice questions (19.382, N5–N1)** — Ralphbupt / jpnotes.dev
  (CC BY-NC 4.0). `jlpt/data/practice/jpnotes-questions/` (275 berkas).
  https://github.com/Ralphbupt/japanese-grammar
- **Question banks (3.489 soal, Minna 26–36 + ujian)** — platform kuis
  multi-mata-kuliah DLUT oleh tianxingleo (kode Apache-2.0; isi soal ©
  3A Corporation dkk., fair use untuk belajar saja, non-komersial).
  `jlpt/data/practice/dlut-banks/` (9 bank DLUT + 1 bank on-kun) +
  `jlpt/data/practice/dlut-raw/`.
  https://github.com/tianxingleo/dlut-nihongo-quiz
- **Soal bacaan on/kun (24 soal, N4)** — disusun bundle (baru di v2.0.3),
  format DLUT, teks Indonesia. Dari buku-salah yang terverifikasi
  (rekap 2026-11-29 §3): 手 → シュ, 後ろ → うしろ, 店員 → テンイン.
  `jlpt/data/practice/dlut-banks/on-kun-reading-question-bank.json` +
  `jlpt/data/practice/wrong-book-onkun.json`.

### Metode & desain (tidak ada konten yang disalin)

- **Japanese-learning MCP design** (alat, kuis SM-2, bacaan berlevel)
  — sandraschi / learnbot-mcp (MIT).
  https://github.com/sandraschi/learnbot-mcp
- **Reikun semantic dictionary** (model data & desain API; JMdict +
  KANJIDIC2) — AnkS4 (Apache-2.0). https://github.com/AnkS4/Reikun
- **Hifumi flashcards companion** (MPL-2.0) — vitto4; dataset via
  MinnaNoDS. https://github.com/vitto4/hifumi
- **Minna no Nihongo web app** — josephNg95 (tanpa lisensi; database
  kosakata tidak termasuk di repo itu).
  https://github.com/josephNg95/minna_no_nihongo
- **Rust port method** (record → port → gate) — rust-anything oleh
  erkamyaman (MIT/Apache-2.0).
  https://github.com/erkamyaman/rust-anything
- **Topic index** — https://github.com/topics/jlpt-n5 (46 repo;
  deskripsi saja, tidak ada konten yang diambil).

### Pemberitahuan Minna no Nihongo / 3A Corporation

Data kosakata dan soal Minna no Nihongo di bundle ini adalah pendamping
belajar buku, bukan penggantinya. Pilihan kata dan terjemahannya adalah
milik 3A Corporation semata; data hanya boleh dipakai bersamaan dengan —
dan bukan sebagai pengganti — buku Minna no Nihongo Shokyū I & II, dan
tidak ada penggunaan komersial yang dibolehkan. Kalau 3A Corporation
atau pemegang hak lain meminta penghapusan, data yang terdampak akan
dihapus segera.

## 6. Yang TIDAK dipakai — dan alasannya

- **Alat humanizer GitHub** (fromleda/text-humanizer,
  anasu1/text-humanizer, lynote-ai/humanize-text): pipeline pengacak
  lintas bahasa (DeepSeek → Mandarin → Turki/Finlandia → kembali)
  untuk lolos detektor AI. Butuh API key DeepSeek (berbayar), tidak
  mengkalibrasi level JLPT, hasilnya tidak bisa dipertanggungjawabkan
  sebagai tulisan pembelajar. Jangan pasang.
- **Parallel Search** (Threads @tukang_e.ayy): premisnya salah —
  Muse sudah punya pencarian web bawaan. Tidak dipasang.
- **Sci-Hub:** dinonaktifkan secara default di paper-search-mcp.
  Jangan diaktifkan.
## 8. v2.0.1 — data yang kini dibundel (29 November 2026)

### Atesoe's Compiled Resources — daftar sumber + data onomatope
- Repo: https://github.com/atesoe/atesoe.github.io
- Isi: daftar kurasi 51 sumber belajar bahasa Jepang dalam 12 kategori
  (alat esensial, kana, hiragana, katakana, kanji, kosakata, tata bahasa,
  listening, reading, onomatope, alat lain, kursus bahasa Inggris).
  Daftarnya dibundel sebagai dokumen referensi saja di
  `docs/docs-resource-list-atesoe.md` — situs, aplikasi, dan deck yang
  terdaftar TIDAK dibundel dan TIDAK dipakai sebagai langkah.
- Tidak ada file lisensi di repo sumber; dipakai dengan atribusi,
  non-komersial.
- Yang dibundel sebagai data: **onomatope Jepang (3.049 entri)** — tabel
  mentah dari proyek Pomax nihongoresources, disalin verbatim ke
  `jlpt/data/giongo-onomatopoeia.txt` (TSV: hiragana, katakana,
  translation, applies to, more specifically). Kategori baru di bundle —
  sebelumnya tidak ada data onomatope.
  https://github.com/Pomax/nihongoresources.com/blob/master/giongo.txt
- Yang TIDAK diambil dari daftar ini: 6 deck Anki (biner, dari AnkiWeb),
  2 deck dari Mega (host terenkripsi, biner), 7 video (bukan data),
  34 layanan web / paywall / halaman interaktif (bukan data yang bisa
  diunduh), 1 PDF buku tata bahasa Tae Kim (dokumen biner, di luar
  cakupan detektor).
