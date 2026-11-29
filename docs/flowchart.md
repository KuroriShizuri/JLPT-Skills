# Flowchart — Alur Kerja JLPT-Skills v2.0.1

Alur lengkap pemakaian skill `jlpt` + `humanizer-jepang`. Semua langkah
offline, memakai alat dan data yang dibundel — tidak ada langkah yang
membuka situs web dan tidak ada aplikasi yang dipakai.

Versi ringkas flowchart ini juga ada di `jlpt/SKILL.md` dan
`humanizer-jepang/SKILL.md` ("Alur kerja — ringkas"). Berkas ini adalah
versi lengkapnya, dengan semua cabang dan lapisan routing (§1c).

## 1. Diagram utama

```mermaid
flowchart TD
    START([Mulai]) --> IN1[Teks masuk\nJepang / Indonesia / Inggris]
    IN1 --> IN2{Tentukan level target}
    IN2 -->|Sudah diketahui| LV[Level = N5/N4/N3/N2/N1\ndefault N4]
    IN2 -->|Tidak diketahui| LV0[Mulai dari N4\nbiarkan metrik yang bicara]
    LV0 --> LV
    LV --> TY{Jenis teks?}
    TY -->|Narasi| NAR[Narasi: semua aturan berlaku\n+ nada konsisten]
    TY -->|Dialog| DIA[Dialog: aturan berlaku\n+ suara tokoh boleh kasar\nお前 / ぞ / な / plain form\n+ bentuk di atas level boleh\nbila suara karakter + user setuju]
    NAR --> DET
    DIA --> DET

    subgraph DET[Deteksi — semua alat dibundel]
        D1[metrik.py / jlpt-check / MCP check_text\n--level TARGET]
        D1 --> D2{Pola di atas level?}
        D2 -->|Ya| D2A[Catat: pola + lokasi kalimat\ncek level_bundle di\ngrammar-index-combined.csv]
        D2 -->|Tidak| D3
        D2A --> D3[Kata di atas level?\nIndeks gabungan + CSV N5/N4\n+ peta Minna / YAML Minna]
        D3 -->|Ya| D3A[Catat: kata + level per sumber\n+ apakah kosakata cerita?\nSumber tidak sepakat → catat keduanya]
        D3 -->|Tidak| D4
        D3A --> D4[Kanji di atas level?\nrasio kanji + data kanji Bluskyo\n+ goresan kaiwa.live]
        D4 -->|Ya| D4A[Catat: kanji → tulis hiragana]
        D4 -->|Tidak| D5
        D4A --> D5["Naturalness? (taksonomi JA-*\nlihat §1c) — humanizer metrik.py\nbagian naturalness / MCP analyze"]
        D5 -->|Ya| D5A[Catat: ID taksonomi + prioritas\nP1/P2/P3 + lokasi]
        D5 -->|Tidak| D6
        D5A --> D6[Substansi benar?\nangka / nama / fakta vs sumber]
        D6 -->|Salah| D6A[LAPOR sebagai poin konfirmasi\nJANGAN diam-diam dibetulkan]
        D6 -->|Benar| OUT
        D6A --> OUT
    end

    OUT --> F{Ada temuan?}
    F -->|Tidak ada| REP[Laporkan metrik\n+ teks siap]
    F -->|Ada| SPLIT[Pisah temuan per jenis]

    %% Routing (§1c): temuan diklasifikasikan (LEVEL / JA-*) lalu dirutekan
    %% P1 → perbaiki langsung, P2 → perbaiki dengan konteks,
    %% P3 → audit/flag ke manusia. Urutan tulis ulang: LEVEL dulu (R1–R3),
    %% lalu naturalness (R4) P1→P2→P3.
    SPLIT --> RT["Routing — klasifikasi temuan\nLEVEL / JA-* + prioritas P1/P2/P3\n(lihat §1c)"]

    RT --> G1[Temuan TATA BAHASA]
    RT --> G2[Temuan KOSAKATA]
    RT --> G3[Temuan KANJI]
    RT --> G4[Temuan NATURALNESS / TELL AI]

    subgraph RW[Tulis ulang — Langkah 2-4 SKILL.md]
        G1 --> R1[Ganti pola dengan padanan selevel\natau pecah jadi 2 kalimat\npenjelasan pola: jpnotes-lessons/]
        G2 --> R2[Ganti kata selevel\natau jelaskan dengan kalimat selevel\natau PERTAHANKAN bila kosakata cerita]
        G3 --> R3[Kanji di atas level → hiragana\nkata yang biasa hiragana tetap hiragana]
        G4 --> R4["Hapus 私は berlebih\nvariasi akhir kalimat\npecah kalimat >60 karakter\nkurangi penghubung formal\n— SETELAH level, urutan P1→P2→P3 (§1c)"]
    end

    R1 --> VER
    R2 --> VER
    R3 --> VER
    R4 --> VER

    VER[Verifikasi ulang\nmetrik.py / jlpt-check / check_text] --> V1{"Temuan di atas level = 0?\n(sengaja dipertahankan\ntidak dihitung)"}
    V1 -->|Ya| READ[Baca ulang sebagai pembelajar\nlevel target — Langkah 5]
    V1 -->|Tidak| CNT{Putaran ke berapa?}
    CNT -->|< 3| SPLIT
    CNT -->|>= 3| HUMAN[Keputusan manusia\nsederhanakan makna / pecah kalimat /\npertahankan penyimpangan + catat alasan]
    HUMAN --> READ

    READ --> ROK{Informasi hilang?\nAngka/nama berubah?}
    ROK -->|Ya| HUMAN
    ROK -->|Tidak| REP

    REP --> PRAC[Latihan — dari data yang dibundel]

    subgraph PRAC[Latihan — bank soal dibundel]
        P1[Buat kuis dari temuan tadi\n5 soal per pola yang salah\n+ ambil soal selevel dari\njpnotes-questions / dlut-banks]
        P1 --> P2[Soal kosakata dari\nvocab-combined-index.csv\nkata → bacaan/arti, arti → kata]
        P2 --> P3[Soal tata bahasa dari\nindeks pola gabungan\npilihan ganda gaya JLPT + 1 isian\npengecoh dari pola yang tertukar]
        P3 --> P4[Spaced repetition SM-2\ninterval 1 → 1 → 3 → 7 → 14 → 30 hari\nsoal salah masuk buku-salah]
        P4 --> P5[Produksi: tulis 5-10 kalimat bebas\npakai pola yang baru dipelajari]
        P5 --> P6[Periksa kalimat bebas itu\nkembali ke DETEKSI]
        P6 --> P7[Ujian tiruan per level\nmock-1 / mock-2 jpnotes\nMoji-Goi + Dokkai + Choukai]
        P7 --> DET
    end

    P6 --> DET
    REP --> DONE([Selesai — teks + laporan metrik\n+ daftar latihan])

    style START fill:#1a6b3c,stroke:#0d3d22,color:#fff
    style DONE fill:#1a6b3c,stroke:#0d3d22,color:#fff
    style HUMAN fill:#8a6d00,stroke:#5c4a00,color:#fff
    style D6A fill:#8a1a1a,stroke:#5c0000,color:#fff
```

## 1b. Langkah lookup data (detail D2–D4)

Lookup dilakukan terhadap data yang dibundel, dengan urutan ini:

1. **Pola → level_bundle.** Cari pola di
   `jlpt/data/grammar/grammar-index-combined.csv` — pakai kolom
   `level_bundle` (level final hasil validasi), BUKAN `level_sumber`.
   Kalau `level_bundle` kosong (contoh: こちらこそ — whitelist), pola
   itu tidak ditandai. Kalau barisnya mencatat konflik antar-sumber
   yang belum diputuskan, sebutkan konfliknya saat melapor.
2. **Kata → level per sumber.** Cari kata di
   `jlpt/data/vocab-combined-index.csv` (kunci: ekspresi + bacaan).
   Kolom `level_bluskyo`, `level_elzup`, `level_kaiwa`,
   `minna_lesson`, `noken_lesson`, `k1ng440_lesson` menunjukkan tiap
   sumber secara terpisah — kalau sumber tidak sepakat (ada 1.630 kata
   yang level Bluskyo ≠ level elzup), catat kedua levelnya, jangan
   memilih satu secara diam-diam. Untuk N5/N4, CSV ringkas
   `vocab-n5-min.csv` / `vocab-n4-min.csv` tetap bisa dipakai langsung.
3. **Kata → bab Minna.** Cari kata di `jlpt/data/minna/minna-no-ds.yaml`
   (kolom `minna_lesson` di indeks gabungan) — bab 1–25 ≈ N5, bab
   26–50 ≈ N4. Peta lengkap: `jlpt/references/minna-lesson-map.md`.
4. **Kanji → level + goresan.** Cek level kanji di
   `jlpt/data/kanji/bluskyo-kanji-all.csv`; urutan goresan ada di
   `jlpt/data/kanji/kaiwa-kanji-strokes.json`; detail per kanji N5
   (bacaan, arti, kanji pengecoh) ada di `jlpt/data/noken/kanji/`.
5. **Penjelasan pola.** Kalau pola butuh penjelasan, baca pelajaran
   jpnotes di `jlpt/references/jpnotes-lessons/` (nomor pelajaran dari
   kolom `refs` soal, atau dari `jlpt/data/grammar/jpnotes-index.csv`)
   dan entri hanabira di `jlpt/data/grammar/hanabira-grammar-n*.json`.

## 1c. Lapisan routing — naturalness + level (satu alur, bukan dua)

Lapisan ini berdiri DI DEPAN pipeline di atas: agent membaca input,
mengklasifikasikan, merutekan prioritas, menulis ulang, memverifikasi —
tanpa menunggu instruksi langkah demi langkah dari user. Node-node di
bawah ini sama dengan node A1/A2/E/H/I/J di versi ringkas
`jlpt/SKILL.md` dan `humanizer-jepang/SKILL.md`.

### A1. Klasifikasi input — KAPAN: selalu, langkah pertama. APA:
tentukan dua hal dari permintaan user (atau dari teksnya bila tidak
disebut):

1. **Jenis teks:** narasi / dialog / laporan (lihat §3 untuk aturan
   per jenis — dialog membolehkan suara tokoh kasar DAN bentuk di atas
   level bila suara karakter (dengan persetujuan user; dicatat sebagai
   sengaja dipertahankan), narasi menuntut nada konsisten).
2. **Target level:** N5–N1. **Default N4** bila tidak
   disebut.

### A2. Pemilihan cabang — KAPAN: setelah A1. APA: petakan permintaan
ke TEPAT SATU jalur (decision-complete — tidak ada kombinasi yang
jatuh ke dua jalur atau ke jalan buntu):

| Permintaan user | Cabang aktif | Jalur |
|---|---|---|
| "buat lebih natural" (tanpa menyebut level) | Naturalness saja | A1 → E (hanya JA-*) → H → I (naturalness saja) → J → G/L/M |
| "buat sesuai JLPT/N4" (tanpa menyebut natural) | Level saja | A1 → E (hanya LEVEL) → H → I (level saja) → J → G/L/M |
| Keduanya disebut | Keduanya, berurutan | A1 → E (LEVEL + JA-*) → H → I (LEVEL dulu, lalu naturalness P1→P2→P3) → J → G/L/M |
| Tidak disebut apa-apa | Default: N4 + naturalness | A1 (default N4) → E (LEVEL + JA-*) → H → I (LEVEL dulu, lalu naturalness) → J → G/L/M |

Kalau permintaan tidak cocok dengan satu pun baris di atas, tanyakan
SATU pertanyaan klarifikasi — jangan menebak.

### E. Klasifikasi temuan — KAPAN: setelah deteksi (DET). APA: setiap
temuan mendapat SATU ID kategorinya:

- **LEVEL** — pola/kata/kanji di atas target (dari `metrik.py` /
  `jlpt-check` / MCP `check_text` atau `analyze`). Level per pola
  diambil dari `level_bundle` di `grammar-index-combined.csv`, bukan
  dari ingatan.
- **JA-\*** — temuan naturalness, ID dari taksonomi definitif di
  `humanizer-jepang/references/ai-tells-jepang.md` §F (adopsi
  geonwoo-japanese-humanizer; ID di sini HARUS sama dengan di §F dan
  di penjelasan temuan `metrik.py`):

| Kategori | ID (prioritas) |
|---|---|
| 翻訳調 translationese | JA-TL-01 (P2), JA-TL-02 (P3), JA-TL-03 (P2), JA-TL-04 (P1), JA-TL-06 (P3) |
| 冗長表現 redundansi | JA-TL-05 (P1), JA-RB-19 (P1) |
| 係り受け kalimat panjang/rantai | JA-TL-07 (P2), JA-WR-08 (P1), JA-WR-09 (P1), JA-WR-10 (P2) |
| AI風構成 struktur-AI | JA-AI-11 (P2), JA-AI-12 (P3), JA-AI-13 (P2), JA-AI-14 (P2), JA-AI-15 (P3) |
| post-editese | JA-MT-16 (P3), JA-MT-17 (P3), JA-MT-18 (P2), JA-MT-22 (P2) |
| Terjemahan ahli | JA-SP-23 (P2) |
| Tingkat tinggi | JA-LLM-20 (P3) |
| 文体混在 campur gaya | JA-WR-21 (P1) |

Bobot skor: P1=4, P2=3, P3=1. Yang terdeteksi OTOMATIS oleh
`humanizer-jepang/scripts/metrik.py`: JA-TL-03/04/05/06, JA-WR-08/09/21,
JA-AI-11/12/14, JA-RB-19. Sisanya (JA-TL-01/02/07, JA-WR-10, JA-AI-13/15,
JA-MT-16/17/18/22, JA-SP-23, JA-LLM-20) HANYA dinilai manusia/agent
dengan membaca teks — skrip tidak menandainya.

### H. Routing prioritas — KAPAN: setelah E. APA: tiap temuan dirutekan
menurut prioritasnya:

- **P1 — perbaiki langsung.** Perbaikan permukaan yang aman (mis.
  ことができる → できる, satukan 敬体/常体, pecah kalimat >100
  karakter). Tidak butuh konteks tambahan.
- **P2 — perbaiki dengan konteks.** Perlu membaca kalimat/paragraf
  sekitarnya dulu (mis. pasif → aktif hanya kalau subjek jelas;
  konektor formulaik disisakan 1–2, sisanya dilebur).
- **P3 — audit / flag ke manusia.** Penilaian tingkat tinggi
  (simplification, normalisation, fokus paragraf, kata abstrak
  menumpuk). Agent TIDAK memperbaiki sendiri — laporkan dengan ID
  kategori + alasan, dan biarkan manusia memutuskan.

### I. Tulis ulang — KAPAN: setelah H. APA: urutan perbaikan SELALU
**LEVEL dulu, lalu naturalness P1→P2→P3.** Alasannya: perbaikan level
bersifat struktural (mengganti pola bisa mengubah susunan kalimat),
sementara perbaikan naturalness bersifat permukaan dan aman terhadap
level — kerjakan naturalness dulu berarti mengulang pekerjaan setelah
level berubah. P3 tidak ditulis ulang oleh agent (lihat H).

### J. Verifikasi ulang — KAPAN: setelah I. APA: jalankan lagi
`metrik.py` / `jlpt-check` / MCP `analyze` pada teks hasil tulis ulang.
Temuan di atas level = 0 (temuan "sengaja dipertahankan" tidak
dihitung sebagai temuan terbuka) DAN skor naturalness turun → lanjut ke
praktik/produksi (G/L/M). Masih ada temuan → kembali ke SPLIT, putaran
berikutnya. **Maksimal 3 putaran** → putaran ke-3 belum bersih berarti
keputusan manusia (lihat §5 butir 2).

### Contoh alur lengkap — teks AI, target N4

Teks masuk (narasi, target N4 — campuran masalah level + naturalness):
temuan dari `analyze` = LEVEL-N2 〜ざるを得ません 1×, LEVEL-N3 〜べきだ 1×,
LEVEL-N3 〜ようとする 1×, JA-TL-05 (P1) 1×, JA-AI-11 (P2, さらに:2) 1×,
JA-WR-21 (P1, 敬体 5×/常体 2×) 1×; `rewrite_priority_score` 88
(full_pass).

- **A1:** narasi, target N4 (disebut user). **A2:** keduanya disebut →
  jalur keduanya berurutan. **E:** 3 temuan LEVEL + 3 temuan JA-\*.
  **H:** P1 = JA-TL-05, JA-WR-21; P2 = JA-AI-11; LEVEL = perbaiki
  langsung dengan padanan selevel.
- **I (LEVEL dulu):** 〜べきだ → 〜たほうがいい, 〜ようとする →
  〜てみました, 〜ざるを得ませんでした → 〜なければなりませんでした.
  **I (naturalness):** ことができる → できる (P1), satukan ke 敬体
  (P1), hapus さらに kedua + このように (P2).
- **J:** verifikasi ulang — level 0, naturalness 0, skor 0. Satu
  putaran. Lanjut ke latihan (G) dan produksi (M). Transkrip lengkap
  alur ini (termasuk pemeriksaan kualitas tulis ulang: makna sama,
  angka/nama utuh, level sesuai target, kedengaran natural) ada di
  `docs/agent-self-test.md`.

## 2. Cabang per level target

| Level | Yang dicek | Yang diizinkan | Alat |
|---|---|---|---|
| N5 | Pola N4 + pola N3+ + kata N3+ | Bentuk dasar: です/ます, bentuk て, 〜たい, 〜ましょう, 〜ませんか, partikel dasar | `metrik.py --level N5`, indeks gabungan, CSV N5/N4, peta Minna bab 1–25, bank soal N5 |
| N4 | Pola N3+ + kata N3+ | N5 + semua pola N4 | `metrik.py --level N4`, indeks gabungan, CSV N5/N4, peta Minna bab 1–38, bank soal N4 + Minna 26–36 (dlut) |
| N3 | Pola N2 | N5+N4 + pola N3 | `metrik.py --level N3`, indeks pola gabungan, daftar `level-n3.md`, pelajaran jpnotes 35–58 |
| N2 | Pola N1 | N5–N3 + pola N2 | `metrik.py --level N2`, indeks pola gabungan, daftar `level-n2-n1.md`, pelajaran jpnotes 59–75 |
| N1 | Bentuk kuno / non-JLPT saja | Hampir semua pola JLPT | `metrik.py --level N1`, indeks pola gabungan, daftar `level-n2-n1.md`, pelajaran jpnotes 76–92 |

## 3. Cabang per jenis teks

### Narasi
- Semua aturan berlaku penuh.
- Nada konsisten (です/ます atau bentuk biasa, jangan campur acak).
- Penghubung formal maksimal satu per paragraf.
- Kalimat panjang (>60 karakter) dipecah.

### Dialog
- Semua aturan tata bahasa dan kosakata tetap berlaku, KECUALI
  pengecualian suara karakter di bawah.
- **Suara tokoh boleh kasar:** お前, 〜ぞ, 〜な, bentuk biasa,
  interjeksi (はっ, ちっ, ふうっ) — ini karakter, bukan pelanggaran.
- **Pengecualian suara karakter:** bentuk di atas level di dialog BOLEH
  dipertahankan bila itu ciri karakter (misalnya 〜させん, 〜ものだ,
  〜こそ di dialog N4), dengan 3 syarat: di dialog, user menyetujui
  eksplisit, dicatat sebagai "sengaja dipertahankan" beserta lokasinya
  — bukan 0 temuan yang dipaksakan.
- Yang tetap dilarang di dialog: kosakata umum di atas level yang bukan
  ciri karakter. よくも〜 bukan pola tata bahasa (itu kosakata/adverbia) —
  tidak ditandai sebagai temuan level.
- Romaji (bila ada): konsisten — sokuon っ ditulis sebagai konsonan
  ganda, bukan huruf っ yang tertinggal. Sinkronkan dengan versi kanji
  mengikuti Langkah 7 di SKILL.md.

## 4. Cabang per jenis temuan

| Jenis temuan | Perbaikan | Kalau tidak ada padanan |
|---|---|---|
| Tata bahasa di atas level | Ganti pola dengan padanan selevel (daftar di `references/`) | Pecah jadi dua kalimat pendek selevel; di dialog: pertahankan bila suara karakter (user setuju, catat sebagai sengaja dipertahankan) |
| Kosakata di atas level | Ganti kata selevel (cek CSV / peta Minna) | Jelaskan dengan kalimat selevel; atau pertahankan bila kosakata cerita |
| Kanji di atas level | Tulis hiragana | — |
| Ritme / tell AI | Hapus 私は berlebih, variasi akhir kalimat, pecah kalimat panjang, kurangi penghubung formal | — |
| Substansi salah | **LAPOR sebagai poin konfirmasi** — jangan dibetulkan diam-diam | — |
| Pola batas level (putusan final) | Level sudah FINAL (validasi Opus 5.5 + Sonnet 5.5, penentu Bunpro). Kalau sumber berbeda, lihat kolom per-sumber di `jlpt/data/level-per-source.csv` dan sebutkan konfliknya saat melapor | Jangan ubah level tanpa validasi baru |

## 5. Aturan loop dan berhenti

1. **Verifikasi ulang wajib** setelah setiap penulisan ulang.
2. **Maksimal 3 putaran** tanpa bertanya ke user. Putaran ke-3 belum
   bersih → keputusan manusia (sederhanakan makna / pecah kalimat /
   pertahankan penyimpangan + catat alasan).
3. **Loop berhenti** kalau temuan di atas level = 0 (temuan
   "sengaja dipertahankan" tidak dihitung sebagai temuan terbuka), atau
   manusia memutuskan penyimpangan dipertahankan dengan alasan tercatat.
4. **Latihan selalu mengikuti perbaikan** — kuis dibuat dari temuan
   yang baru saja diperbaiki, bukan dari daftar acak. Soal diambil dari
   bank soal yang dibundel (`jpnotes-questions/`, `dlut-banks/`) pada
   level target; pengulangan memakai SM-2 (interval 1 → 1 → 3 → 7 →
   14 → 30 hari); soal yang salah masuk buku-salah dan diulang sampai
   benar. Desain lengkap: `jlpt/data/practice/README.md`.
5. **Produksi selalu diperiksa ulang** — kalimat bebas yang ditulis
   pada langkah produksi kembali masuk ke deteksi.
6. **Ujian tiruan menutup satu blok** — setelah satu blok pelajaran
   selesai, kerjakan mock-1 / mock-2 level itu (tiga seksi resmi);
   hasilnya menentukan Next Best Action berikutnya (satu tugas
   terpenting, bukan daftar panjang).

## 6. Pemetaan alat ke langkah

| Langkah | Alat yang dibundel |
|---|---|
| Deteksi pola + statistik | `jlpt/scripts/metrik.py`, `tools/jlpt-check-rs` (biner `jlpt-check`), MCP `check_text` |
| Deteksi naturalness + skor prioritas | `humanizer-jepang/scripts/metrik.py`, MCP `analyze` (bagian naturalness) |
| Semua sekaligus (level + naturalness + statistik) | MCP `analyze` — satu panggilan; pakai ini dulu, tool terpisah hanya bila butuh detail satu aspek |
| Cek level pola | `jlpt/data/grammar/grammar-index-combined.csv` (kolom `level_bundle`), MCP `vocab_level` |
| Cek level kata | `jlpt/data/vocab-combined-index.csv`, `jlpt/data/vocab-n5-min.csv`, `jlpt/data/vocab-n4-min.csv`, MCP `vocab_level` |
| Cek bab Minna kata | `jlpt/data/minna/minna-no-ds.yaml`, `jlpt/references/minna-lesson-map.md`, MCP `minna_lesson` |
| Cek level kanji + goresan | `jlpt/data/kanji/bluskyo-kanji-all.csv`, `jlpt/data/kanji/kaiwa-kanji-strokes.json`, `jlpt/data/noken/kanji/` |
| Penjelasan pola | `jlpt/references/jpnotes-lessons/`, `jlpt/data/grammar/hanabira-grammar-n*.json` |
| Panduan tulis ulang per level | MCP `rewrite_guide`, `jlpt/references/level-*.md` |
| Latihan (kuis/drill) | `jlpt/data/practice/jpnotes-questions/` (19.382 soal), `jlpt/data/practice/dlut-banks/` (3.489 soal), desain di `jlpt/data/practice/README.md` |
| Kurikulum + pola metode | `jlpt/data/curriculum/kaiwa-live/`, `docs/patterns.md` |
| Semua di atas, tanpa jaringan | Ya — tidak ada alat yang butuh internet, akun, atau API key |
