# Latihan — Bank Soal & Desain Latihan (v2.0.0)

Bank soal yang dibundel + cara memakainya. Semua soal offline, dari data
yang dibundel; tidak ada soal yang dibuat oleh model AI. Asal-usul lengkap
ada di `jlpt/references/sources.md` dan `LICENSE-NOTES.md` di akar bundle.

## 1. Isi folder ini

```
practice/
├── README.md                  # berkas ini (desain latihan)
├── jpnotes-questions/         # 19.382 soal, 275 berkas (jpnotes.dev, CC BY-NC 4.0)
│   ├── N5/ … N1/              # per level: lesson01–92, moji-goi-*, dokkai-*, choukai-*, mock-1/, mock-2/
│   ├── exam-grammar/          # soal tata bahasa gaya ujian, per level
│   ├── grammar-audio/         # soal + sumber audio (soal saja yang dipakai; audio tidak dibundel)
│   ├── kanji/                 # soal kanji N4–N5
│   ├── vocab-list/            # daftar kata per level (+ src/)
│   ├── words/                 # entri kata per level (kunci: bacaan)
│   └── grammar-list-map.json  # pemetaan daftar pola → soal
└── dlut-banks/                # 3.489 soal DLUT + 24 soal on-kun (9 bank DLUT + 1 bank on-kun) (platform kuis DLUT, kode Apache-2.0;
│                              # isi soal © penerbit asli — belajar pribadi saja, non-komersial)
│   ├── japanese2-question-bank.json            # 963 soal, Minna bab 26–36 (686 kosakata + 277 tata bahasa)
│   ├── japanese1-midterm-question-bank.json    # 644 soal
│   ├── japanese1-final-question-bank.json      # 764 soal
│   ├── japanese3-question-bank.json            # 738 soal
│   ├── japanese3-classroom-grammar-question-bank.json  # 42 soal
│   ├── japanese3-classroom-words-question-bank.json    # 37 soal
│   ├── japanese3-final-vocabulary-question-bank.json   # 92 soal
│   ├── japanese3-homework-question-bank.json           # 110 soal (isian partikel, bab 47–50)
│   ├── japanese-2024-question-bank.json                # 99 soal
│   └── on-kun-reading-question-bank.json       # 24 soal, bacaan kanji dalam kata (baru di v2.0.3, lihat §2)
├── wrong-book-onkun.json      # 3 entri buku-salah on/kun (baru di v2.0.3, lihat §3)
└── dlut-raw/                  # materi mentah DLUT: naskah ujian 2021/2024, catatan
    review, daftar kosakata bab 37–43 & 47–50, pekerjaan rumah bab 47–50
```

Total bank soal: jpnotes 19.382 + DLUT 3.489 + on-kun 24 = **22.895**.

Hitungan soal jpnotes (metode hitung: panjang list per berkas; untuk
berkas dict, panjang list di kunci `questions`/`items`/`data`, kalau tidak
ada pakai jumlah kunci):

| Kelompok | Soal |
|---|---:|
| N5 | 729 |
| N4 | 793 |
| N3 | 1.003 |
| N2 | 1.258 |
| N1 | 1.044 |
| exam-grammar | 839 |
| grammar-audio | 1.036 |
| kanji | 260 |
| vocab-list | 2.535 |
| words | 8.275 |
| grammar-list-map | 5 |
| **Total** | **19.382** |

Catatan: kelompok `words` dan `vocab-list` adalah entri daftar kata
(bukan soal pilihan ganda) — dipakai untuk drill arti ↔ kata, bukan kuis
berformat ujian. Soal choukai (listening) tidak punya audio di bundle ini;
pakai stem-nya sebagai latihan membaca.

## 2. Format soal

**jpnotes** — satu soal pilihan ganda: `id`, `type` (bunpou / kanji /
dll.), `refs` (mis. `lesson01#1` — menunjuk ke pelajaran di
`jlpt/references/jpnotes-lessons/`), `difficulty`, `stem` (teks soal,
tanda `(　)` = isian), `options` (4), `answer` (indeks), `full` (kalimat
lengkap), `kj` (versi kanji), `tr` (terjemahan Inggris/Tionghoa), `why`
(penjelasan: petunjuk + aturan + kenapa jawaban benar). Soal moji-goi
punya tambahan `wrong` — penjelasan per opsi yang salah.

**dlut** — satu soal: `id`, `category`, `groupId`/`groupTitle` (mis.
bab 26), `stem`, `options[]` (`{key, text}` A–D), `answerKey`,
`answerText`, `translation`, `explanation` (kenapa benar DAN kenapa tiap
opsi salah — "wrong-option notes"), `grammarPoints[]`, `tags[]`,
`source {file, group, position}`, `status` (`ready` / `needs_review` —
soal yang jawabannya diperdebatkan ditandai di UI; jangan pakai soal
`needs_review` sebagai kunci jawaban), `subType` (mis. `kana-to-kanji` /
`kanji-to-kana`), `headword`.

Jenis soal dlut: `single` (pilihan ganda 4 opsi — satu-satunya jenis di
bank Japanese 2 / Minna 26–36), `multi` (jawaban >1 huruf), `judgement`
(benar/salah, tanpa opsi), `fill` (isian; PR Japanese 3 memakai isian
partikel, nomor soal asli dipertahankan).

**Bank on-kun (baru di v2.0.3)** — `dlut-banks/on-kun-reading-question-bank.json`,
24 soal tipe kuis 2 (bacaan kanji di dalam kata). Format field-nya
persis DLUT (`id`, `category`, `groupId`/`groupTitle`, `stem`, `options[]`,
`answerKey`, `answerText`, `translation`, `explanation`, `grammarPoints[]`,
`tags[]`, `source`, `status`, `subType`, `headword`), dengan dua perbedaan
yang didokumentasikan: (1) teks soal/penjelasan berbahasa **Indonesia**
(bank DLUT memakai Tionghoa); (2) `category` baru `on-kun-reading`,
dengan 3 grup (`ok-te` 手, `ok-ushiro` 後ろ, `ok-tenin` 店員), masing-masing
8 soal (4 `kanji-to-kana` + 4 `kana-to-kanji`). **Konvensi aksara kuis 2:**
on'yomi ditulis **katakana**, kun'yomi ditulis **hiragana** — jawaban yang
benar bacaannya tapi salah aksaranya tetap salah (itu inti latihannya:
店員 = テンイン, bukan てんいん). Soal disusun dari buku-salah yang
terverifikasi (`wrong-book-onkun.json`, sumber tiap soal), bukan hasil
scrape — `source.file` tiap soal menunjuk ke entri buku-salah asalnya.

## 3. Desain pengulang (SM-2)

Dua pola digabung — pakai pola dlut untuk penjadwalan, pola learnbot
untuk pemisahan langkah.

**Penjadwalan (dlut):** interval hari `[1, 1, 3, 7, 14, 30]`; faktor
kemudahan (EF) naik/turun dari hasil jawab; interval dijepit 1–365 hari.
Soal yang lemah diprioritaskan dengan skor `wrongCount*3 + (1-rate)*10`,
ambil 8 teratas. Aturan buku-salah (wrong-book): soal yang pernah salah
masuk buku-salah dan diulang sampai benar.

**Berkas buku-salah (baru di v2.0.3)** — `wrong-book-onkun.json`: 3 entri
pertama buku-salah, dari kesalahan nyata kuis kanji (rekap 2026-11-29 §3).
Satu entri: `id`, `kanji`, `salah`, `benar`, `benar_kana`, `jenis_bacaan`
(on'yomi / kun'yomi), `penjelasan`, `kata_on[]`, `kata_kun[]`,
`soal_terkait[]` (id soal di bank on-kun), `sumber`. Isinya: 手 → シュ
(bukan ゲン — ゲン itu on'yomi 言); 後ろ → うしろ (bukan ゴ — ごろ adalah
頃, "sekitar" waktu); 店員 → テンイン katakana (店 = テン, bukan てん hiragana). Entri
baru ditambahkan dengan skema yang sama; soal terkaitnya wajib ada di
bank sebelum entri dipakai sebagai kunci jawaban.

**Pisah ambil dan catat (learnbot):** ambil soal yang jatuh tempo dan
catat hasil jawab adalah dua langkah terpisah — jangan mencampur
pemilihan soal dengan pencatatan skor, supaya jadwal tidak rusak oleh
soal yang hanya dilihat sekilas.

**Mode kuis (dlut):** `sequential` (urut) / `random` (acak) / `wrong`
(hanya yang pernah salah) / `untouched` (belum pernah) / `tag` (per
topik) / `weakness` (per kelemahan) / `exam` (simulasi ujian). Sesi
menyimpan: soal yang dijawab, yang salah, waktu, dan bisa dilanjutkan
(resume snapshot).

## 4. Desain distraktor (pengecoh)

Pengecoh yang baik menguji satu kesalahan spesifik — bukan opsi acak.

**Dari dlut (kana ↔ kanji):** tiap headword dibuat DUA soal — kana →
bentuk tulis dan bentuk tulis → kana — masing-masing 4 opsi yang unik
dengan satu jawaban benar. Pengecohnya adalah bentuk tulis yang bunyinya
mirip tapi kanjinya salah (mis. 送れます vs 遅れます untuk おくれます),
atau bentuk yang memakai kanji tidak umum. Penjelasan soal selalu
menyebut bacaan tiap opsi yang salah.

**Dari noken (N5, Minna):**

- **Kanji yang mudah tertukar:** tiap entri kanji punya daftar `similar`
  — kanji yang menurut buku mudah dikacaukan — dan daftar itu yang
  menjadi pengecoh kuis kanji.
- **Isian partikel (particle cloze):** kalimat dengan partikel yang
  dihilangkan; pengecohnya partikel lain yang secara tata bahasa masuk
  akal di posisi itu tapi salah maknanya.
- **Drill konjugasi & angka:** bentuk ます/て/kamus/ない/た dari satu
  verba (data verba lengkap di `jlpt/data/noken/verbs.json`), dan bacaan
  angka (mis. 何人 → なんにん, bukan なんじん).
- **Flashcard Leitner + peringkat pelajaran terlemah:** kartu diulang
  per kotak Leitner; pelajaran dengan skor terendah naik ke atas daftar
  latihan berikutnya.

**Aturan umum membuat soal dari temuan (dipakai flowchart):** 5 soal per
pola yang salah — 3 pilihan ganda gaya JLPT (1 benar + 3 pengecoh yang
masing-masing mewakili satu kesalahan umum) + 1 isian + 1 soal yang
memakai pola itu dalam kalimat bebas yang ditulis pelajar sendiri.
Soal kosakata: kata → bacaan/arti dan arti → kata, dari
`jlpt/data/vocab-combined-index.csv`.

## 5. Alur latihan (practice loop)

1. **Dari temuan, bukan acak.** Kuis dibuat dari pola/kata yang baru saja
   diperbaiki (flowchart langkah PRAC) — bukan dari daftar acak.
2. **Satu pola → satu set.** Ikuti Next Best Action: satu pola yang salah
   → satu set 5 soal untuk pola itu dulu, baru pola berikut.
3. **Naik level dengan `lesson_differentiate`.** Kuasai satu pelajaran di
   level target, lalu naikkan pelajarannya satu level (soal yang sama,
   level lebih tinggi) dan kerjakan lagi.
4. **Produksi ditutup dengan deteksi.** Kalimat bebas yang ditulis pada
   langkah produksi kembali masuk ke deteksi (metrik) — loop menutup di
   sana, bukan di skor kuis.
5. **Ujian tiruan (mock):** tiap level punya `mock-1/` dan `mock-2/`
   (jpnotes) dengan tiga seksi resmi — Moji/Goi (kosakata/kanji), Dokkai
   (membaca), Choukai (mendengarkan, tanpa audio di bundle ini). Pakai
   sebagai simulasi waktu ujian setelah satu blok pelajaran selesai,
   bukan sebagai latihan harian.
